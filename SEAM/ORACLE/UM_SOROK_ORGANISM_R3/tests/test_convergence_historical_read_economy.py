"""Conserve exact qualification while removing duplicate proof work."""
from collections import Counter
from copy import deepcopy
import unittest
from unittest.mock import patch
from um_sorok_organism import historical_formation as hf,relational_metabolism as rm
from um_sorok_organism.types import stable_id


class HistoricalReadEconomy(unittest.TestCase):
    def test_nested_owner_reads_reuse_only_completed_canonical_ancestors(self):
        owner={'id':'a','forms':{x:{'id':x,'historical_formation':{'source_form_refs':[]}} for x in ('root','a','b')}}
        forms=owner['forms']; forms['root']['historical_formation']['source_form_refs']=['a','b']
        calls=Counter()
        def local(o,f):
            calls[f['id']]+=1
            if f['id']=='root':
                return hf.historical_form_standing(o,o['forms']['a']) and hf.historical_form_standing_reader(o)(o['forms']['a'])
            return not f.get('severed')
        with patch.object(hf,'_local_historical_form_standing',side_effect=local):
            self.assertTrue(hf.historical_form_standing(owner,forms['root']))
            self.assertEqual(calls,Counter(root=1,a=1,b=1))
            # Independent copy with identical actor and form identities, not the
            # same exact owner snapshot, cannot borrow the earlier verdict.
            cut=deepcopy(owner);cut['forms']['a']['severed']=True
            self.assertFalse(hf.historical_form_standing(cut,cut['forms']['root']))
            self.assertTrue(hf.historical_form_standing(owner,forms['root']))
            read=hf.historical_form_standing_reader(owner)
            self.assertTrue(read(forms['a']))
            self.assertFalse(read({**forms['a'],'severed':True}))
        self.assertIsNone(hf._standing_read_scope.get())

    def test_cycle_does_not_turn_into_completed_proof(self):
        a={'id':'a','forms':{x:{'id':x} for x in ('root','other')}}
        def local(owner,f):
            target='other' if f['id']=='root' else 'root'
            return hf.historical_form_standing(owner,owner['forms'][target])
        with patch.object(hf,'_local_historical_form_standing',side_effect=local):
            self.assertFalse(hf.historical_form_standing(a,a['forms']['root']))
        self.assertIsNone(hf._standing_read_scope.get())
        with patch.object(hf,'_local_historical_form_standing',side_effect=ValueError('test')):
            with self.assertRaises(ValueError):hf.historical_form_standing(a,a['forms']['root'])
        self.assertIsNone(hf._standing_read_scope.get())

    def test_receipt_filter_preserves_exact_matches_and_duplicates(self):
        def make(n):
            data={'actor':'a','event_ref':str(n),'experience_ref':str(n),'direct_form_refs':[],'received_cue_refs':[]}
            row={'id':stable_id('situated_coactivation',data),**data}
            return {'event':str(n),'experience_ref':str(n),'situated_coactivation_analytic_only':row}
        paths=[make(n) for n in range(100)];a={'id':'a','evidence_paths':paths};ref=paths[50]['situated_coactivation_analytic_only']['id']
        def old():return [r for p in a['evidence_paths'] if (r:=rm._coactivation_receipt(a,p)) and r['id']==ref]
        expect=old();before=deepcopy(a)
        with patch.object(rm,'_coactivation_receipt',wraps=rm._coactivation_receipt) as verify:
            self.assertEqual(rm._coactivation_receipts_for_ref(a,ref),expect)
            self.assertEqual(verify.call_count,1)
        self.assertEqual(a,before)
        paths.append(deepcopy(paths[50]));self.assertEqual(len(rm._coactivation_receipts_for_ref(a,ref)),2)
        paths[-1]['event']='forged';self.assertEqual(rm._coactivation_receipts_for_ref(a,ref),old())
        paths[50]['event']='removed';self.assertEqual(rm._coactivation_receipts_for_ref(a,ref),[])

if __name__=='__main__':unittest.main()
