"""H130: finite recurring ordinary cultural availability, not daily participation."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h122_open_ordinary_life import habitat,model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import (DROP_IN_SERIES_POLICY,occasion_terms,history,
    drop_in_ref,next_boundary,active_drop_in_ref)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

def repeated():
    w=habitat(1);p=w['ordinary_occasion_charters']['evening']
    p.update(policy=DROP_IN_SERIES_POLICY,start=4,end=7,series_interval=7,series_occurrences=3)
    w['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(p)
    w['public_notices'][0]['public_text']='Three weekly singing opportunities; one place in each window.'
    return w

class OrdinaryCulturalSeries(unittest.TestCase):
    def test_capacity_resets_only_for_new_actual_window_and_absent_life(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                r.ledger.initialize(repeated(),[adult(a,a.upper()) for a in ('a','b','c')])
                first,second,third=[drop_in_ref('evening',t) for t in (4,11,18)]
                w=r.ledger.world()[1];self.assertEqual(next_boundary(w,30)['at'],4)
                r.background(4)
                w=r.ledger.world()[1];self.assertEqual(active_drop_in_ref(w['ordinary_occasion_charters']['evening'],4),first)
                p={'offer_id':'open','at_world_clock':4,'location':'home','kind':'ordinary_contact',
                    'tags':['song'],'description':'A singing opportunity.','required_actor_locations':{},
                    'required_context':[{'kind':'ACTIVE_PUBLIC_DROP_IN','program_ref':'evening','activity':'SING'}]}
                v=qualify_contingent_world_notice(w,r.ledger.actors(),p)
                self.assertEqual(v['qualified_context_analyst_only'][0]['basis']['active_window_ref'],first)
                self.assertEqual(r.step('a',requested_action='SING',object_ref=first)['status'],'PERFORMED')
                self.assertEqual(r.step('b',requested_action='SING',object_ref=first)['status'],'BLOCKED')
                self.assertEqual(r.step('a',requested_action='SING',object_ref=second)['status'],'BLOCKED')
                r.background(4);w=r.ledger.world()[1];self.assertEqual(w['clock'],11)
                self.assertEqual(r.step('a',requested_action='SING',object_ref=second)['status'],'PERFORMED')
                r.background(2);r.background(4);w=r.ledger.world()[1]
                self.assertEqual(w['clock'],18);self.assertEqual(next_boundary(w,30)['at'],21)
                # Third window passes with no scripted attendance or refusal.
                r.background(3)
                w=r.ledger.world()[1];acts=history(w)[-1]
                self.assertEqual(set(acts),{first,second})
                self.assertEqual(set(acts[first]),{'a'});self.assertEqual(set(acts[second]),{'a'})
                self.assertNotIn(third,acts)
                self.assertEqual(len(w['ordinary_occasion_history']),2)
                for mode in ('clock','notice','schedule'):
                    bad=deepcopy(w)
                    if mode=='clock':bad['ordinary_occasion_history'][1]['offer_ref']=first
                    if mode=='notice':bad['public_notices'][0]['ordinary_occasion_terms']['series_interval']=8
                    if mode=='schedule':bad['ordinary_occasion_charters']['evening']['series_occurrences']=2
                    with self.assertRaises(ValueError):history(bad)
                self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
