"""H158: a shared possible occasion qualifies against actual material and
capacity conditions, without granting a place or exposing analyst state."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h157_material_cultural_availability import world,model
from tests.test_h155_particular_material_contexts import proposal
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice
from um_sorok_organism.ordinary_occasions import drop_in_ref,history

class MaterialOccasionPredicate(unittest.TestCase):
    def test_calendar_material_capacity_and_receipt_are_distinct(self):
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            try:
                r.ledger.initialize(world(),[adult(a,a.upper()) for a in ('a','b','c')])
                calendar={'kind':'ACTIVE_PUBLIC_DROP_IN','program_ref':'evening','activity':'SING'}
                material={'kind':'AVAILABLE_MATERIAL_DROP_IN','program_ref':'evening','activity':'SING','object_ref':'tile'}
                def p(pred):
                    return proposal(r.ledger.world()[1],'home',[pred])
                def verdict(pred):
                    return qualify_contingent_world_notice(r.ledger.world()[1],r.ledger.actors(),p(pred))
                good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                self.assertEqual(verdict(material)['status'],bad)
                r.background(4)
                first=drop_in_ref('evening',4);second=drop_in_ref('evening',11)
                x=verdict(material)
                self.assertEqual(x['status'],good)
                self.assertEqual(x['qualified_context_analyst_only'][0]['basis']['remaining_places'],1)
                self.assertEqual(verdict({**material,'object_ref':'missing'})['status'],bad)
                self.assertEqual(r.step('a',requested_action='SING',object_ref=first)['status'],'PERFORMED')
                self.assertEqual(verdict(calendar)['status'],good)
                self.assertEqual(verdict(material)['status'],bad)
                self.assertEqual(r.step('a',requested_action='CARRY_OBJECT',target='workshop',object_ref='tile')['status'],'PERFORMED')
                r.background(1);r.background(4)
                self.assertEqual(verdict(calendar)['status'],good)
                self.assertEqual(verdict(material)['status'],bad)
                snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                self.assertEqual(r.offer_contingent_world_notice(p(material))['status'],bad)
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                self.assertEqual(r.step('a',requested_action='CARRY_OBJECT',target='home',object_ref='tile')['status'],'PERFORMED')
                self.assertEqual(verdict(material)['status'],good)
                actors=r.ledger.actors();before=deepcopy(history(r.ledger.world()[1])[4])
                self.assertEqual(r.offer_contingent_world_notice(p(material))['status'],'ADMITTED_SOURCEFREE_NOTICE_ONLY')
                self.assertEqual(r.ledger.actors(),actors)
                self.assertEqual(history(r.ledger.world()[1])[4],before)
                cue=r.ledger.world()[1]['cues'][-1]
                for key in ('remaining_places','material_context_receipt','qualified_context_analyst_only'):
                    self.assertNotIn(key,cue)
                self.assertEqual(r.step('b',requested_action='SING',object_ref=second)['status'],'PERFORMED')
                self.assertEqual(verdict(material)['status'],bad)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
