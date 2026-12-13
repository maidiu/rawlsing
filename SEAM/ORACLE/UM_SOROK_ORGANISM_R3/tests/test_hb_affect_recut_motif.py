"""HB XXVII: current mixed-source forwarding in iterative affect ancestry.

Controlled child basis validator, exact ancestry and historical receipt bodies.
No actual motif admission, mixed-family recursion or native cache performance.
"""
import unittest,sys
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.types import stable_id
from um_sorok_organism.expectation_afterlife import lived_affect_standing


def history(n):
    a={'id':'a','forms':{},'evidence_paths':[],'lived_genesis_episodes':[]}
    expected={};ids=[];parent=None
    for i in range(1,n+1):
        ev,ex,sign='ev'+str(i),'ex'+str(i),'sign'+str(i)
        b={'actor':'a','clock':i,'location':'home','current_event_ref':ev,'current_experience_ref':ex,
           'source_kind':'RECEIVED_SIGN','current_cue_ref':sign,'private_comparison_ref':None,
           'object_affect_ref':parent,'cue_terms':['quiet']}
        if i==n//2:
            b['source_kind']='EXERCISED_LIVED_AFFECT_MOTIF'
            b['exercised_lived_affect_motif_source']={'motif_ref':'exact-motif'}
        if i==n//2+1:
            b['source_kind']='OWN_SELECTED_HOUSEHOLD_COURSE'
            b['own_household_cargo_course']={'id':'exact-household-course'}
        a['evidence_paths'].append({'event':ev,'experience_ref':ex})
        a['lived_genesis_episodes'].append({'id':stable_id('personally_lived_genesis_episode',
            {'actor':'a','event':ev,'experience':ex}),'actor':'a','event_ref':ev,'experience_ref':ex,'clock':i})
        fid=stable_id('lived_form_affect',{'actor':'a','basis':b})
        rec={'id':fid,'actor':'a','basis':b,'depth':i,'personal_sense':'Particular meaning.','course_orientation':'NO_DIRECT_TENDENCY'}
        a['forms'][fid]={'id':fid,'actor':'a','kind':'MEDIATOR','origin':[ev],'enables':[],
            'cues':b['cue_terms'],'scope':{'locations':['home']},'content':rec['personal_sense'],'lived_affect':rec}
        expected[ev]=deepcopy(b);ids.append(fid);parent=fid
    a['qualified_household_cargo_course_refs']=['exact-household-course']
    return a,expected,ids


class HBAffectRecutMotif(unittest.TestCase):
    def test_long_chain_preserves_mixed_arguments(self):
        for case in ('intact','motif_cut','household_cut','middle_receipt_cut','wrong_depth','excluded'):
            with self.subTest(case=case):
                a,expected,ids=history(420);calls=[];excluded=frozenset()
                if case=='household_cut':a['qualified_household_cargo_course_refs']=[]
                elif case=='middle_receipt_cut':a['evidence_paths']=[p for p in a['evidence_paths'] if p['event']!='ev200']
                elif case=='wrong_depth':a['forms'][ids[200]]['lived_affect']['depth']=999
                elif case=='excluded':excluded=frozenset([ids[100]])
                def basis(owner,receipt,kind,sign,comparison,parent,household,motif,address,interruption,particular_practice):
                    if any(x is not None for x in (address,interruption,particular_practice)):return None
                    b=expected[receipt[1]['event_ref']];calls.append(b['current_event_ref'])
                    if (kind,sign,comparison,parent,household,motif)!=(b['source_kind'],b['current_cue_ref'],
                        b['private_comparison_ref'],b['object_affect_ref'],b.get('own_household_cargo_course'),
                        (b.get('exercised_lived_affect_motif_source') or {}).get('motif_ref')):return None
                    if case=='motif_cut' and motif=='exact-motif':return None
                    return deepcopy(b)
                snap=deepcopy(a);limit=sys.getrecursionlimit()
                try:
                    sys.setrecursionlimit(300)
                    with patch('um_sorok_organism.expectation_afterlife._lived_affect_basis',side_effect=basis):
                        self.assertEqual(lived_affect_standing(a,a['forms'][ids[-1]],seen=excluded),case=='intact')
                finally:sys.setrecursionlimit(limit)
                if case=='intact':self.assertEqual(calls,list(expected))
                self.assertEqual(a,snap)

if __name__=='__main__':unittest.main()
