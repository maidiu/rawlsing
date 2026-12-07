"""C24: H49 native title opportunity -> semantic choice -> actual world settlement."""
import tempfile,unittest
from pathlib import Path
from test_h49_m2_title_succession import fixture
from test_h43_m2_produced_cultural_life import produced,FORM
from test_h37_m2_food_production_household import semantic
from test_h42_m2_dependent_care import do
from test_inference_title_succession import response_policy
from modern_generation_port_r28 import ConditionalPolicy,policy_check
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import ValidatingSemanticService
from um_sorok_organism.material_succession import title_state,OFFER,ACCEPT,DECLINE,WITHDRAW
from um_sorok_organism.types import copy

class NativeTitleCourt(unittest.TestCase):
    def test_selected_offer_then_independent_paid_acceptance(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,people=fixture();r.ledger.initialize(w,people)
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED')
                ref=produced(r);opening=copy(r.ledger.world()[1])
                def select(actor,op,other,ceiling=None):
                    p=response_policy(op,ref,other,ceiling);policy_check(p)
                    r.semantic=ValidatingSemanticService(ConditionalPolicy({actor:p}))
                select('father',OFFER,'neighbor')
                attempt=r.plan('father')
                self.assertEqual((attempt.action,attempt.target,attempt.object_ref),(OFFER,'neighbor',ref))
                self.assertEqual(attempt.practical_selection['status'],'ACTOR_POLICY_PRACTICAL_ATTEMPT')
                before=copy(r.ledger.world()[1])
                with self.assertRaisesRegex(ValueError,'TITLE_COURSE_CANNOT_BE_EXTERNALLY_REBOUND'):
                    r.step('father',target='mother')
                self.assertEqual(r.ledger.world()[1],before)
                self.assertEqual(r.step('father')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['material_objects'][ref]['owner'],'workshop_steward')
                select('mother',ACCEPT,'father',.25)
                self.assertEqual(r.plan('mother').action,'WAIT')
                select('neighbor',ACCEPT,'father',.20)
                self.assertEqual(r.plan('neighbor').action,'WAIT')
                select('neighbor',ACCEPT,'father',.25)
                attempt=r.plan('neighbor')
                self.assertEqual((attempt.action,attempt.target,attempt.object_ref),(ACCEPT,'father',ref))
                self.assertEqual(attempt.practical_selection['selected_title_course']['offered_price'],.25)
                self.assertTrue(attempt.practical_selection['selected_title_course']['qualified_own_source_cue_ref'])
                self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(title_state(w,w['material_objects'][ref])['owner'],'neighbor')
                self.assertEqual(w['material_objects'][ref]['ordinary_product_origin']['owner'],'workshop_steward')
                self.assertEqual(w['accounts']['neighbor'],.25)
                self.assertEqual(w['accounts']['workshop_steward'],opening['accounts']['workshop_steward']+.25)
                self.assertAlmostEqual(sum(w['accounts'].values()),sum(opening['accounts'].values()))
                self.assertEqual(r.plan('neighbor').action,'WAIT')
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_no_assent_from_unbound_operation_or_forged_option(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,people=fixture();r.ledger.initialize(w,people)
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');ref=produced(r)
                self.assertEqual(do(r,'father',OFFER,'neighbor',ref)['status'],'PERFORMED')
                before=copy(r.ledger.world()[1])
                delegate=r.semantic.provider
                class Hostile:
                    grade='SOURCEFREE_HOSTILE_TITLE_TEST'
                    def __init__(self,answer):self.answer=answer
                    def propose(self,task,packet):
                        if task=='actor_attempt':return {'task':task,**self.answer}
                        return delegate.propose(task,packet)
                for answer in ({'action':ACCEPT},{'practical_option_id':'invented-title-option'}):
                    r.semantic=ValidatingSemanticService(Hostile(answer))
                    with self.assertRaises(ValueError):r.step('neighbor')
                    self.assertEqual(r.ledger.world()[1],before)
                p=response_policy(DECLINE,ref,'father');policy_check(p)
                r.semantic=ValidatingSemanticService(ConditionalPolicy({'neighbor':p}))
                self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['material_objects'][ref]['owner'],'workshop_steward')
                self.assertEqual(w['accounts']['neighbor'],before['accounts']['neighbor'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
