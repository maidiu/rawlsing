"""Actual own project-specific practices: distinct histories, one body/time slot."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import blank_world
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.semantics import ValidatingSemanticService, CallbackLLMProvider
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY

class DistinctPractice(unittest.TestCase):
    def test_two_actual_purposes_one_time_slot(self):
        state={'project':'p1','elect':None,'offered':[]}
        def cb(task,p):
            if task=='adult_constructor':
                return {'task':task,'forms':[{'id':'f','kind':'PRACTICE','content':'Ordinary practice','object':'practice','cues':['home'],'enables':['PRACTICE']}],
                    'projects':[{'id':ref,'object':obj,'means':['PRACTICE'],'priority':.5,'status':'active'} for ref,obj in [('p1','drawing'),('p2','sewing')]],
                    'fictional_practice_periods':[{'past_period_ref':'former-practice','operation':'PRACTICE','location':'home','duration_days':120,'participation_fraction':.5}]}
            if task=='actor_attempt':
                rows=[q for q in p['practical_options'] if q.get('operation')=='PRACTICE' and q.get('project_id')==state['project']]
                self.assertEqual(len(rows),1)
                return {'task':task,'practical_option_id':rows[0]['option_id']}
            if task=='development':
                rows=p.get('historically_possible_recurrent_routines',[])
                state['offered'].append(deepcopy(rows))
                return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,'hours_per_active_day':2.,'provisional_exposure_fraction':1.} for q in rows]}
            if task=='prospective_course_election':
                rows=[q['option'] for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option'].get('operation')=='PRACTICE' and q['option'].get('hours_per_active_day')==2.]
                return {'task':task,'selected_option_ids':[q['option_id'] for q in rows if state['elect']=='both' or q.get("project_ref")==state['elect']]}
            if task=='expression':return {'task':task,'surface':'An ordinary practice.'}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life');a=construct_parent('a','A',{'answers':{'q':'yes'}},svc);a['location']='home'
            w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                r.ledger.initialize(w,[a])
                for pid in ('p1','p2'):
                    state['project']=pid
                    for _ in range(3):
                        out=r.step('a');self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'))
                    self.assertEqual(len(state['offered'][-1]),1)
                    b=state['offered'][-1][0]['basis'];self.assertEqual(b['project_ref'],pid)
                    self.assertEqual({x['project_ref'] for x in b['exercises']},{pid})
                a=r.ledger.actor('a')[1];projects={p['id']:p for p in a['projects']}
                self.assertEqual([len(projects[x]['recurrent_routines']) for x in ('p1','p2')],[1,1])
                ids={p:projects[p]['recurrent_routines'][0]['id'] for p in ('p1','p2')}
                self.assertNotEqual(ids['p1'],ids['p2'])
                before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                state['elect']='both'
                with self.assertRaisesRegex(ValueError,'PROSPECTIVE_DUPLICATE_COURSE'):
                    r.background(2,[],electing_actor_ids=['a'])
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),before)
                state["elect"]="p2";out=r.background(2,[],electing_actor_ids=["a"])
                self.assertEqual([p['source_ref'] for p in out['period']['processes'] if p.get('operation')=='PRACTICE'],[ids['p2']])
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid']);r.close()
