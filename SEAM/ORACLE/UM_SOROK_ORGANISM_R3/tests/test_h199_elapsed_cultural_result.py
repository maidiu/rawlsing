"""H199: a later independent worldly sign depends on actual prior cultural activity.

The external sourcefree candidate, not an automatic institution or psyche,
proposes the later sign. Empty charter capacity is not a person's refusal.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h130_ordinary_cultural_series import repeated,model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import (drop_in_ref,history,elapsed_drop_in_result,
    personally_lived_drop_in_participation)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

def proposal(w,site,requirements):
    return {'offer_id':'particular-context','at_world_clock':w['clock'],'location':site,
        'kind':'ordinary_contact','tags':['ordinary'],'description':'A sign from nearby.',
        'required_actor_locations':{},'required_context':requirements}

class ElapsedCulturalResult(unittest.TestCase):
    def test_later_notice_qualified_by_actual_earlier_window(self):
        for attended in (False,True):
            with self.subTest(attended=attended),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    r.ledger.initialize(repeated(),[adult(a,a.upper()) for a in ('a','b','c')])
                    first=drop_in_ref('evening',4);second=drop_in_ref('evening',11)
                    pred={'kind':'ELAPSED_DROP_IN_RESULT','program_ref':'evening',
                        'window_ref':first,'activity':'SING','max_age':4,'minimum':0,'maximum':0}
                    def verdict(w,q,site='home'):
                        return qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,site,[q]))
                    good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                    r.background(4)
                    w=r.ledger.world()[1]
                    self.assertEqual(verdict(w,pred)['status'],bad)
                    if attended:
                        self.assertEqual(r.step('a',requested_action='SING',object_ref=first)['status'],'PERFORMED')
                    r.background(7-r.ledger.world()[1]['clock'])
                    w=r.ledger.world()[1]
                    actual=elapsed_drop_in_result(w,'evening',first,'home','SING')
                    self.assertEqual(actual['actual_performed_count'],int(attended))
                    self.assertEqual(actual['unfilled_chartered_places'],1-int(attended))
                    self.assertEqual(len(actual['performed_receipts']),int(attended))
                    self.assertTrue(actual['not_continuous_feasibility_or_personal_absence_or_refusal'])
                    self.assertEqual(verdict(w,pred)['status'],bad if attended else good)
                    self.assertEqual(verdict(w,{**pred,'minimum':1,'maximum':1})['status'],good if attended else bad)
                    self.assertEqual(verdict(w,{**pred,'window_ref':second})['status'],bad)
                    self.assertEqual(verdict(w,pred,'workshop')['status'],bad)
                    for q in ({**pred,'minimum':True},{**pred,'maximum':33},{**pred,'max_age':-1}):
                        with self.assertRaises(ValueError):verdict(w,q)
                    altered=deepcopy(w)
                    altered['public_notices'][0]['effective_from']=5
                    if attended:
                        with self.assertRaises(ValueError):elapsed_drop_in_result(altered,'evening',first,'home','SING')
                    else:self.assertIsNone(elapsed_drop_in_result(altered,'evening',first,'home','SING'))
                    if attended:
                        corrupted=deepcopy(w);corrupted['ordinary_occasion_history']=[]
                        with self.assertRaises(ValueError):elapsed_drop_in_result(corrupted,'evening',first,'home','SING')
                    # A second real opening is independently possible; no
                    # prior result allocates a place or dictates a new act.
                    r.background(4)
                    w=r.ledger.world()[1];before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    p=proposal(w,'home',[pred,{'kind':'ACTIVE_PUBLIC_DROP_IN','program_ref':'evening','activity':'SING'}])
                    v=r.offer_contingent_world_notice(p)
                    self.assertEqual(v['status'],bad if attended else 'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                    if attended:
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                    else:
                        self.assertEqual(r.ledger.actors(),before[1])
                        cue=r.ledger.world()[1]['cues'][-1]
                        self.assertNotIn('qualified_context_analyst_only',cue)
                        self.assertNotIn('actual_performed_count',cue)
                    self.assertEqual(r.step('b',requested_action='SING',object_ref=second)['status'],'PERFORMED')
                    w=r.ledger.world()[1]
                    self.assertEqual(elapsed_drop_in_result(w,'evening',first,'home','SING'),actual)
                    self.assertEqual(verdict(w,pred)['status'],bad)  # aged out
                    self.assertEqual(set(history(w)[4][second]),{'b'})
                    self.assertEqual(personally_lived_drop_in_participation(w,r.ledger.actor('c')[1],'evening'),[])
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
