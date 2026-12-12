"""Direct affect-parent ancestry beyond Python stack depth.

Synthetic exact-shaped receipts, native basis/readers. Not an actual lived
organism or evidence that psychological depth should increase monotonically.
"""
import unittest,sys
from copy import deepcopy
from um_sorok_organism.types import stable_id
from um_sorok_organism.expectation_afterlife import (
    _lived_receipt,_lived_affect_basis,lived_affect_standing)

def make(n):
    a={'id':'a','forms':{},'evidence_paths':[],'lived_genesis_episodes':[]}
    ids=[];parent=None
    for i in range(1,n+1):
        ev,ex,sign='event'+str(i),'experience'+str(i),'sign'+str(i)
        p={'event':ev,'experience_ref':ex,'received_cue_refs':[sign],
           'lived_affect_signs_analytic_only':[{'ref':sign,'kind':'performed_rest','source_actor':'a','tags':['quiet']}],
           'pre_event_affective_recruitment_analytic_only':[parent] if parent else []}
        e={'id':stable_id('personally_lived_genesis_episode',{'actor':'a','event':ev,'experience':ex}),
           'actor':'a','event_ref':ev,'experience_ref':ex,'clock':i,'location':'home',
           'received_sign_refs':[sign],
           'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_rest','source_actor':'a'}]}
        a['evidence_paths'].append(p);a['lived_genesis_episodes'].append(e)
        b=_lived_affect_basis(a,_lived_receipt(a,ev,ex),'RECEIVED_SIGN',sign=sign,parent=parent)
        if b is None:raise AssertionError('fixture source not qualified')
        fid=stable_id('lived_form_affect',{'actor':'a','basis':b})
        rec={'id':fid,'actor':'a','basis':b,'depth':i,'affect_name':'particular affect',
             'personal_sense':'This particular received moment matters.',
             'course_orientation':'NO_DIRECT_TENDENCY'}
        a['forms'][fid]={'id':fid,'actor':'a','kind':'MEDIATOR','origin':[ev],
            'enables':[],'cues':b['cue_terms'],'scope':{'locations':['home']},
            'content':rec['personal_sense'],'lived_affect':rec}
        ids.append(fid);parent=fid
    return a,ids

class HBDirectAffectAncestry(unittest.TestCase):
    def test_beyond_interpreter_depth_without_source_erasure(self):
        # Deterministic court independent of unusual host recursion settings.
        old=sys.getrecursionlimit()
        try:
            sys.setrecursionlimit(300)
            a,ids=make(420);tip=a['forms'][ids[-1]];snap=deepcopy(a)
            self.assertTrue(lived_affect_standing(a,tip))
            self.assertEqual(a,snap)
            self.assertFalse(lived_affect_standing(a,tip,seen=frozenset([ids[10]])))
            cut=deepcopy(a)
            cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!='event211']
            self.assertFalse(lived_affect_standing(cut,cut['forms'][ids[-1]]))
            self.assertTrue(lived_affect_standing(cut,cut['forms'][ids[209]]))
            self.assertTrue(lived_affect_standing(a,tip))
            cut=deepcopy(a);cut['forms'][ids[210]]['lived_affect']['depth']+=1
            self.assertFalse(lived_affect_standing(cut,cut['forms'][ids[-1]]))
            cut=deepcopy(a);del cut['forms'][ids[210]]
            self.assertFalse(lived_affect_standing(cut,cut['forms'][ids[-1]]))
        finally:sys.setrecursionlimit(old)

if __name__=='__main__':unittest.main()
