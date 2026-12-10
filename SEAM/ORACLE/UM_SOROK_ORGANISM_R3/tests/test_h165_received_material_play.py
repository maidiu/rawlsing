"""H165: the same object acquires different visible states in independently
lived activity. Reception is neither ownership nor common motive."""
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from tests.test_h162_material_play import play_world
from tests.test_h130_ordinary_cultural_series import model
from um_sorok_organism.types import adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import (drop_in_ref,read_personally_received_cultural_contacts,
    personally_lived_drop_in_participation,history)

class ReceivedMaterialPlay(unittest.TestCase):
    def test_actual_other_turns_are_distinct_personal_material_receipts(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                r.ledger.initialize(play_world(),[adult('a','A'),adult('b','B'),adult('c','C','workshop')])
                r.background(4);ref=drop_in_ref('evening',4)
                for aid in ('a','b'):
                    self.assertEqual(r.step(aid,requested_action='TURN_OBJECT',object_ref=ref)['status'],'PERFORMED')
                w=r.ledger.world()[1]
                a=read_personally_received_cultural_contacts(r.ledger,'a',0,6)['contacts']
                b=read_personally_received_cultural_contacts(r.ledger,'b',0,6)['contacts']
                self.assertEqual([(q['other_as_received'],q['clock']) for q in a],[('b',6)])
                self.assertEqual([(q['other_as_received'],q['clock']) for q in b],[('a',5)])
                self.assertEqual(a[0]['received_material_change']['surface_as_received']['hue'],'red')
                self.assertEqual(b[0]['received_material_change']['surface_as_received']['hue'],'blue')
                for contact,other in ((a[0],'b'),(b[0],'a')):
                    q=contact['received_material_change']
                    self.assertEqual(q['object_ref_as_received'],'tile')
                    self.assertEqual(q['act_ref_as_received'],history(w)[4][ref][other]['ordinary_object_act_ref'])
                    self.assertTrue(contact['not_shared_intention_affiliation_or_relation_formation'])
                self.assertFalse(read_personally_received_cultural_contacts(r.ledger,'c',0,6)['contacts'])
                self.assertEqual(len(a[0]['prior_own_lived_participation_refs']),1)
                self.assertFalse(b[0]['prior_own_lived_participation_refs'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual(read_personally_received_cultural_contacts(r.ledger,'a',0,6)['contacts'],a)
                self.assertEqual(read_personally_received_cultural_contacts(r.ledger,'b',0,6)['contacts'],b)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
