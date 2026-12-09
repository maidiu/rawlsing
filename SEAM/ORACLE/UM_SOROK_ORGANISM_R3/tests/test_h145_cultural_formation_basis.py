"""Actual culturally situated activity can qualify later optional ordinary formation."""
from tempfile import TemporaryDirectory
from pathlib import Path
from copy import deepcopy
import unittest
from tests.test_h122_open_ordinary_life import habitat
from um_sorok_organism.types import adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref
from um_sorok_organism.ordinary_course_formation import (possible_ordinary_course_end_bases,
    ordinary_course_world_standing,supported_own_cultural_sources)

class CulturalFormationBasis(unittest.TestCase):
    def test_actual_prior_attendance_and_independently_selected_focal_activity(self):
        stage={'action':'WAIT'};experience={}
        def policy(task,p):
            if task=='actor_attempt':return {'task':task,'action':stage['action']}
            if task=='development':
                q=p.get('experience')
                if q and q.get('actor')=='a' and q.get('own_action')=='SING':
                    experience.clear();experience.update(deepcopy(q))
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
            try:
                r.ledger.initialize(habitat(),[adult(a,a.upper()) for a in ('a','b','c')])
                r.background(4)
                self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening'))['status'],'PERFORMED')
                stage['action']='SING'
                self.assertEqual(r.step('a')['status'],'PERFORMED')
                w=r.ledger.world()[1];a=r.ledger.actor('a')[1]
                event_ref=next(q['event_ref'] for q in a['lived_genesis_episodes'] if q['experience_ref']==experience['ref'])
                sources=supported_own_cultural_sources(w,a,'SING')
                self.assertEqual(len(sources),1)
                bases=possible_ordinary_course_end_bases(w,a,experience,event_ref)
                self.assertEqual(len(bases),1)
                self.assertEqual(bases[0]['source'],sources[0])
                self.assertTrue(ordinary_course_world_standing(w,a,bases[0]))
                self.assertFalse(supported_own_cultural_sources(w,r.ledger.actor('b')[1],'SING'))
                bad=deepcopy(a);bad['participation_history']=[]
                self.assertFalse(ordinary_course_world_standing(w,bad,bases[0]))
                self.assertFalse(a['possible_ends'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
