"""Native source producer: actual settled ordinary practice, no fake daily events."""
import unittest,tempfile
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import newborn,blank_world
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.ordinary_course_formation import supported_own_practice_sources

class OrdinaryCourseFormationSources(unittest.TestCase):
    def test_actual_supported_practice_is_personal_and_not_an_episode(self):
        from tests.test_early_ordinary_practice_r66 import EarlyOrdinaryPractice
        with tempfile.TemporaryDirectory() as d:
            fixture=EarlyOrdinaryPractice();stage={'action':'SIGNAL'}
            rt=fixture.runtime(Path(d)/'practice.db',stage)
            try:
                w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                rt.ledger.initialize(w,[newborn('nadia','Nadia')])
                rt.step('nadia')
                proc=fixture.source(rt,'SIGNAL',fixture.anchor(rt,'SIGNAL'),100)
                rt.background(100,[proc]);stage['action']='PRACTICE'
                rt.step('nadia')
                proc=fixture.source(rt,'PRACTICE',fixture.anchor(rt,'PRACTICE'),20)
                before=fixture.child(rt);period=rt.background(20,[proc])['period']
                w=rt.ledger.world()[1];a=fixture.child(rt)
                sources=supported_own_practice_sources(w,a,period['id'],'PRACTICE')
                self.assertEqual(len(sources),1)
                self.assertEqual(a['lived_genesis_episodes'],before['lived_genesis_episodes'])
                self.assertEqual(a['possible_ends'],before['possible_ends'])
                self.assertEqual(supported_own_practice_sources(w,a,period['id'],'SING'),[])
                fake=deepcopy(a);fake['practice_exposures']=[]
                self.assertEqual(supported_own_practice_sources(w,fake,period['id'],'PRACTICE'),[])
                fake=deepcopy(a);fake['practice_exposures'][-1]['location']='workshop'
                self.assertEqual(supported_own_practice_sources(w,fake,period['id'],'PRACTICE'),[])
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
