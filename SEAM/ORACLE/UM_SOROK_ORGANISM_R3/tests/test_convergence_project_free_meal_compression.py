"""Project-free nourishment is an ordinary own course, not an invented project."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,copy
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider
from um_sorok_organism.routine_sources import ADULT_TRIAL_CLASS,adult_trial_course_options
from um_sorok_organism.prospective_course_selection import prospective_course_packet


class ProjectFreeMealCompression(unittest.TestCase):
    def test_actual_own_choice_then_bounded_election(self):
        for explicit in (False,True):
            with self.subTest(explicit=explicit),TemporaryDirectory() as d:
                stage={'choose':False,'elect':False}
                def policy(task,p):
                    if task=='actor_attempt':
                        rows=[q for q in p['practical_options'] if q['operation']=='EAT'
                              and q['project_id'] is None
                              and (q.get('selected_self_meal_source')=='SHARED_SITE_FOOD' if explicit
                                   else not q.get('selected_self_meal_source'))]
                        return {'task':task,'practical_option_id':rows[0]['option_id']} if stage['choose'] and rows else {'task':task,'action':'WAIT'}
                    if task=='prospective_course_election':
                        rows=[q['option'] for q in p['options'] if q['scope']=='ORDINARY_OWN'
                              and q['option']['operation']=='EAT'
                              and q['option']['source_grade']==ADULT_TRIAL_CLASS
                              and q['option']['supply_origin']=='SHARED_SITE_FOOD'
                              and q['option']['hours_per_active_day']==.5]
                        return {'task':task,'selected_option_ids':[rows[0]['option_id']] if stage['elect'] and rows else []}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(policy))
                db=str(Path(d)/'life');rt=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w=blank_world();a=adult('a','A');a['body']['nutrition']=.25
                    rt.ledger.initialize(w,[a])
                    rt.step('a',requested_action='EAT');rt.step('a',requested_action='WAIT')
                    w=rt.ledger.world()[1];a=rt.ledger.actor('a')[1]
                    self.assertFalse([q for q in adult_trial_course_options(w,a,2) if q['operation']=='EAT'])
                    if explicit:
                        # The existing mutual-aid pool is a second actual source;
                        # it is not used by the selected household course.
                        v,w=rt.ledger.world();versions,actors=rt.ledger.actors_with_versions()
                        w['sites']['home']['mutual_aid_food']=3
                        rt.ledger.commit(rt.world_id,v,w,actors,versions,'TEST_FIXTURE',None,{'fixture':'second food pool'})
                    stage['choose']=True
                    res=rt.step('a');self.assertEqual((res['attempt'],res['status']),('EAT','PERFORMED'))
                    w=rt.ledger.world()[1];a=rt.ledger.actor('a')[1]
                    self.assertFalse(a['projects'])
                    opts=[q for q in adult_trial_course_options(w,a,2) if q['operation']=='EAT']
                    self.assertEqual(len(opts),2)
                    self.assertTrue(all(q['project_ref'] is None and q['supply_origin']=='SHARED_SITE_FOOD' for q in opts))
                    if explicit:
                        self.assertEqual(w['public_history'][-1]['outcome'],'ATE_FOOD')
                        self.assertNotIn('selected_self_meal_receipt',w['public_history'][-1])
                    ep=opts[0]['adult_trial_basis']['episode_ref']
                    x=copy(a);x['lived_genesis_episodes']=[e for e in x['lived_genesis_episodes'] if e['id']!=ep]
                    self.assertFalse([q for q in adult_trial_course_options(w,x,2) if q['operation']=='EAT'])
                    x=copy(w);x['sites']['home']['food']=0
                    self.assertFalse([q for q in adult_trial_course_options(x,a,2) if q['operation']=='EAT' and q['supply_origin']=='SHARED_SITE_FOOD'])
                    self.assertTrue(any(q['option']['operation']=='EAT' for q in prospective_course_packet(w,a,2)['options']))
                    stage['elect']=True
                    history=copy(w['public_history']);episodes=copy(a['lived_genesis_episodes'])
                    before=w['sites']['home']['food']
                    rt.background(2,[],electing_actor_ids=['a'])
                    w=rt.ledger.world()[1];a=rt.ledger.actor('a')[1]
                    self.assertTrue(w.get('material_self_meal_periods'))
                    self.assertLess(w['sites']['home']['food'],before)
                    self.assertGreaterEqual(w['sites']['home']['food'],0)
                    self.assertEqual(w['public_history'],history)
                    self.assertEqual(a['lived_genesis_episodes'],episodes)
                    self.assertFalse(a['projects'])
                    self.assertTrue(rt.verify()['valid'])
                    snap=(rt.ledger.world(),rt.ledger.actors())
                finally:rt.close()
                rt=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((rt.ledger.world(),rt.ledger.actors()),snap)
                finally:rt.close()
