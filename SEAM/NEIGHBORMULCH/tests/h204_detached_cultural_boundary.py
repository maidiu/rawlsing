"""H204 actual cultural history, objective context seal and due material delivery.

Uses the already existing H127 shared-owner proposal, no new clock machinery.
A refused external notice cannot advance time, but independent circulation
still occurs if the world later reaches the same due boundary lawfully.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h130_ordinary_cultural_series import repeated,model
from tests.test_h155_particular_material_contexts import proposal
from tests.test_h38_m2_institutional_supply import contract,HALL,WORK
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,digest
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,elapsed_drop_in_result

class CulturalBoundary(unittest.TestCase):
    def test_exact_history_sealed_without_deferring_independent_delivery(self):
        final=[]
        for attended in (False,True):
            with self.subTest(attended=attended),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w=repeated();w['sites']['hall']['stock']=4;w['sites']['workshop']['stock']=0
                    w['accounts'].update(workshop_steward=10.,hall_board=0.)
                    w['institutional_supply_contracts']=[contract('ordinary-input',HALL,WORK,
                        units=2,first=12,last=12,interval=2)]
                    r.ledger.initialize(w,[adult(a,a.upper()) for a in ('a','b','c')])
                    r.background(4);first=drop_in_ref('evening',4)
                    if attended:
                        self.assertEqual(r.step('a',requested_action='SING',object_ref=first)['status'],'PERFORMED')
                    r.background(7-r.ledger.world()[1]['clock']);r.background(4)
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],11)
                    history=elapsed_drop_in_result(w,'evening',first,'home','SING')
                    p=proposal(w,'home',[{'kind':'ELAPSED_DROP_IN_RESULT','program_ref':'evening',
                        'window_ref':first,'activity':'SING','max_age':4,'minimum':1,'maximum':1},
                        {'kind':'ACTIVE_PUBLIC_DROP_IN','program_ref':'evening','activity':'SING'}])
                    old=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    result=r.offer_contingent_world_notice(p)
                    if attended:
                        self.assertEqual(result['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                        event=r.ledger.latest_event()
                        self.assertEqual(event['kind'],'SOURCEFREE_CONTINGENT_WORLD_NOTICE')
                        receipt=event['envelope']['payload']['contingent_context_receipt_analyst_only']
                        self.assertEqual(receipt['proposal_hash'],digest(p))
                        self.assertEqual(receipt['at_world_clock'],11)
                        self.assertEqual(receipt['qualified_context_digest'],digest(receipt['qualified_context_analyst_only']))
                        self.assertEqual(receipt['qualified_context_analyst_only'][0]['basis'],history)
                        self.assertEqual(r.ledger.actors(),old[1])
                        cue=r.ledger.world()[1]['cues'][-1]
                        self.assertNotIn('qualified_context_analyst_only',cue)
                        self.assertNotIn('actual_performed_count',cue)
                    else:
                        self.assertEqual(result['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),old)
                        self.assertEqual(r.ledger.world()[1]['sites']['workshop']['stock'],0)
                        r.background(1)
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],12)
                    self.assertEqual(w['sites']['workshop']['stock'],2)
                    self.assertEqual(w['sites']['hall']['stock'],2)
                    self.assertEqual(len(w['institutional_supply_history']),1)
                    self.assertEqual(w['institutional_supply_history'][0]['clock'],12)
                    self.assertEqual(elapsed_drop_in_result(w,'evening',first,'home','SING'),history)
                    final.append((w['sites']['workshop']['stock'],w['sites']['hall']['stock'],
                        w['accounts']['workshop_steward'],w['accounts']['hall_board']))
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(len(final),2)
        if len(final)==2:self.assertEqual(final[0],final[1])
