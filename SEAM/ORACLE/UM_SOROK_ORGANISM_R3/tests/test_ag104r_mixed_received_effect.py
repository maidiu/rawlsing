"""Actual received care/feeding is a lived effect, not self-authored action."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import blank_world,adult,newborn
from um_sorok_organism.ordinary_life import read_actor_lived_course,_own_detailed_course_receipt
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from test_h122_open_ordinary_life import model

class MixedReceivedEffect(unittest.TestCase):
    def test_actual_care_and_feeding_are_not_child_attempts(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model));r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w=blank_world();w['sites']['home']['food']=4
                r.ledger.initialize(w,[adult('giver','Giver'),newborn('child','Child'),newborn('other','Other','workshop')])
                self.assertEqual(r.step('giver',requested_action='CARE',target='child')['status'],'PERFORMED')
                self.assertEqual(r.step('giver',requested_action='FEED',target='child')['status'],'PERFORMED')
                w=r.ledger.world()[1];child=r.ledger.actor('child')[1];snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                course=read_actor_lived_course(r.ledger,'child',0,2)
                rows=[q for q in course['timeline'] if q['kind']=='OWN_DETAILED_RECEIPT']
                self.assertEqual([q['undergone_effect_kind'] for q in rows],['RECEIVED_CARE','RECEIVED_FEEDING'])
                for q in rows:
                    self.assertIsNone(q['own_attempted_operation']);self.assertFalse(q['own_independent_selection_receipt'])
                giver=read_actor_lived_course(r.ledger,'giver',0,2)
                self.assertEqual([q['own_attempted_operation'] for q in giver['timeline']],['CARE','FEED'])
                self.assertFalse(any(q.get('undergone_effect_kind') for q in read_actor_lived_course(r.ledger,'other',0,2)['timeline']))
                for row,key in zip(rows,('social_reproductive_labor','material_feeding_events')):
                    e=next(e for e in r.ledger.events() if e['id']==row['ledger_event_ref']);bad=deepcopy(w);bad[key]=[]
                    with self.assertRaisesRegex(ValueError,'LIVED_COURSE_RECEIVED_EFFECT_MISMATCH'):_own_detailed_course_receipt(child,e,bad)
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual(read_actor_lived_course(r.ledger,'child',0,2),course);self.assertTrue(r.verify()['valid'])
            finally:r.close()
