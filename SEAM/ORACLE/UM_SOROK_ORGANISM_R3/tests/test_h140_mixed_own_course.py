"""H140: actual mixed-resolution life with precise missing time and no invented episodes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY,read_actor_lived_course
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from tests.test_h122_open_ordinary_life import model

class MixedOwnCourse(unittest.TestCase):
    def test_actual_mixed_life_and_separate_other(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                r.ledger.initialize(w,[adult('a','A'),adult('b','B','workshop')])
                r.step('a',requested_action='REST')
                p=r.background(3)['period']
                r.step('b',requested_action='WAIT')
                r.cue(location='workshop',description='An objective sign.')
                r.step('a',requested_action='PRACTICE')
                snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                a=read_actor_lived_course(r.ledger,'a',0,7)
                b=read_actor_lived_course(r.ledger,'b',0,7)
                self.assertEqual(a['clock_units_by_resolution'],{'OWN_DETAILED_RECEIPT':2,
                    'QUALIFIED_OWN_AGGREGATE':3,'UNMODELED_OR_NO_QUALIFIED_OWN_RECEIPT':2})
                self.assertEqual(b['clock_units_by_resolution'],{'OWN_DETAILED_RECEIPT':1,
                    'UNMODELED_OR_NO_QUALIFIED_OWN_RECEIPT':6})
                self.assertEqual([q['own_attempted_operation'] for q in a['timeline'] if q['kind']=='OWN_DETAILED_RECEIPT'],['REST','PRACTICE'])
                ag=next(q for q in a['timeline'] if q['kind']=='QUALIFIED_OWN_AGGREGATE')
                self.assertEqual(ag['period_ref'],p['id'])
                self.assertNotIn('perceived_signs',ag)
                partial=read_actor_lived_course(r.ledger,'a',2,4)
                self.assertEqual(partial['clock_units_by_resolution'],{'UNRESOLVED_PARTIAL_AGGREGATE':2})
                self.assertNotIn('own_bodily_boundaries_analyst_only',partial['timeline'][0])
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                with self.assertRaises(ValueError):read_actor_lived_course(r.ledger,'a',0,8)
                with self.assertRaises(ValueError):read_actor_lived_course(r.ledger,'a',0,7,maximum_segments=1)
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual(read_actor_lived_course(r.ledger,'a',0,7),a)
                self.assertEqual(read_actor_lived_course(r.ledger,'b',0,7),b)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
