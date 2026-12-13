"""Distinct personally received signs may qualify different higher-order affects.
Synthetic direct-source fixture; no inferred actual affect or new permission.
"""
import unittest
from copy import deepcopy
from um_sorok_organism.types import stable_id
from um_sorok_organism.expectation_afterlife import possible_lived_affects
from test_hb_direct_affect_ancestry import make

def encounter(n=3):
    a,ids=make(2);ev,ex='new-event','new-experience'
    cues=[{'id':'new-sign-'+str(i),'kind':'performed_rest' if i==0 else 'received_expression'} for i in range(n)]
    refs=[c['id'] for c in cues]
    p={'event':ev,'experience_ref':ex,'received_cue_refs':refs,
       'lived_affect_signs_analytic_only':[{'ref':c['id'],'kind':c['kind'],'source_actor':'a','tags':['quiet']} for c in cues],
       'pre_event_affective_recruitment_analytic_only':ids}
    e={'id':stable_id('personally_lived_genesis_episode',{'actor':'a','event':ev,'experience':ex}),
       'actor':'a','event_ref':ev,'experience_ref':ex,'clock':3,'location':'home','received_sign_refs':refs,
       'personally_perceived_sign_sources':[{'cue_ref':c['id'],'kind':c['kind'],'source_actor':'a'} for c in cues]}
    a['evidence_paths'].append(p);a['lived_genesis_episodes'].append(e)
    return a,ids,{'actor':'a','ref':ex,'perceived_cues':cues},ev

class HBAlternateAffectReceipt(unittest.TestCase):
    def test_distinct_receipts_and_parent_opportunities(self):
        a,ids,ex,ev=encounter()
        # This court exercises only RECEIVED_SIGN, not a synthetic recovery
        # offer: avoid asking a recovery helper to interpret bare fixture.
        ex['perceived_cues'][0]['kind']='received_expression'
        a['evidence_paths'][-1]['lived_affect_signs_analytic_only'][0]['kind']='received_expression'
        a['lived_genesis_episodes'][-1]['personally_perceived_sign_sources'][0]['kind']='received_expression'
        sel={'recruited':[a['forms'][fid] for fid in ids]}
        snap=deepcopy(a);rows=possible_lived_affects(a,ex,ev,sel)
        pair=lambda b:(b['object_affect_ref'],b['current_cue_ref'])
        self.assertEqual(len(rows),9)
        self.assertEqual([pair(b) for b in rows if b['object_affect_ref']],[
            (ids[1],'new-sign-0'),(ids[0],'new-sign-0'),
            (ids[1],'new-sign-1'),(ids[0],'new-sign-1'),
            (ids[1],'new-sign-2'),(ids[0],'new-sign-2')])
        self.assertEqual(a,snap)
        rows=possible_lived_affects(a,ex,ev,{'recruited':[]})
        self.assertEqual(len(rows),3);self.assertTrue(all(b['object_affect_ref'] is None for b in rows))
        # Cut only a later personally received sign, not the whole episode.
        a['evidence_paths'][-1]['received_cue_refs'].remove('new-sign-2')
        rows=possible_lived_affects(a,ex,ev,sel)
        self.assertEqual(len(rows),6)
        self.assertFalse(any(b['current_cue_ref']=='new-sign-2' for b in rows))

if __name__=='__main__':unittest.main()
