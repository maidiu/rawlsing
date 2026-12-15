"""Actual acquired practice -> distinct performed activity -> optional new end -> trial -> undertaking."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.ordinary_course_formation import (FORMED_SOURCE,ordinary_course_end_standing,
    ordinary_course_world_standing,ordinary_project_world_available)


class FormedEnd(unittest.TestCase):
    def arm(self,db,mode):
        s={'stage':'origin'};formed=mode=='takeup'
        def policy(task,p):
            stage=s['stage']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if p.get('actor',{}).get('id') not in (None,'a'):
                return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
            if task=='actor_attempt':
                if stage=='exercise':
                    choices=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[])
                             if q['source_form_ref']=='practice-power' and o['operation']=='PRACTICE']
                    self.assertEqual(len(choices),1);o,q=choices[0];result={'task':task,'practical_option_id':o['option_id']}
                    if mode!='unelected':result['historical_form_exercise_ref']=q['id']
                    return result
                if stage=='trial':
                    rows=[q for q in p.get('possible_end_trials',[]) if q['possible_end_ref']==s.get('end')]
                    self.assertEqual(len(rows),int(formed))
                    if rows:return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                    return {'task':task,'action':'WAIT'}
                if stage=='project':
                    rows=[q for q in p['practical_options'] if q.get('project_id')==s.get('project') and q['operation']=='PRACTICE'] if formed else []
                    self.assertEqual(len(rows),int(formed))
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                return {'task':task,'action':'PRACTICE'}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if stage=='origin':
                sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_practice' and c.get('source_actor')=='a')
                cs=[{'kind':'ADD_FORM','form':{'id':'practice-power','kind':'PRACTICE','access':'tacit','content':'There is pleasure in finding a movement.',
                    'cues':[sign['kind']],'enables':['PRACTICE'],'scope':{'locations':['home']}},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            if stage=='focal':
                rows=[q for q in p.get('historically_possible_ordinary_course_ends',[]) if q['source'].get('source_kind')==FORMED_SOURCE]
                self.assertEqual(len(rows),int(mode!='unelected'))
                if rows and (formed or mode=='forge'):
                    s['basis']=deepcopy(rows[0]);cs=[{'kind':'NOTICE_POSSIBLE_END','possible_object':'Find a movement to return to in the evening.',
                        'possible_means':['PRACTICE'],'cue_terms':[],'perceived_cue_ref':rows[0]['perceived_cue_ref'],'ordinary_course_end_basis':deepcopy(rows[0])}]
                    if mode=='forge':cs[0]['ordinary_course_end_basis']['source']['exercise_use']['id']='invented'
            if stage=='takeup':
                rows=[q for q in p.get('historically_possible_ordinary_course_takeups',[]) if q['possible_end_ref']==s.get('end')]
                self.assertEqual(len(rows),int(formed));cs=rows
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def reopen():return ConstitutiveRuntime(str(db),semantic=svc)
        r=reopen()
        try:
            r.ledger.initialize(blank_world(),[newborn('a','A'),adult('b','B')])
            for stage in ('origin','exercise','focal'):
                s['stage']=stage
                if mode=='forge' and stage=='focal':
                    snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    with self.assertRaisesRegex(ValueError,'ORDINARY_COURSE_END_NOT_ISSUED'):r.step('a')
                    self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.ledger.events()))
                    return
                out=r.step('a');self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'))
            a=r.ledger.actor('a')[1];w=r.ledger.world()[1];self.assertFalse(a['projects'])
            self.assertEqual(len(a['possible_ends']),int(formed))
            if formed:
                end=a['possible_ends'][0];s['end']=end['id'];b=end['ordinary_course_end_basis']
                self.assertTrue(ordinary_course_world_standing(w,a,b))
                self.assertNotEqual(b['source']['exercise_use']['episode_ref'],b['focal_episode_ref'])
                self.assertEqual(b['source']['exercise_use']['semantic_substance_at_choice']['content'],'There is pleasure in finding a movement.')
                cut=deepcopy(a);path=next(x for x in cut['evidence_paths'] if x['event']==b['source']['exercise_use']['event_ref'])
                path['pre_world_operative_policy_witness_analytic_only'].pop('historical_form_exercise')
                self.assertTrue(historical_form_standing(cut,cut['forms']['practice-power']))
                self.assertFalse(ordinary_course_end_standing(cut,b))
                cut=deepcopy(w);cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=b['source']['world_occurrence']['own_sign_ref']]
                self.assertTrue(ordinary_course_end_standing(a,b));self.assertFalse(ordinary_course_world_standing(cut,a,b))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            for stage,op in (('trial','PRACTICE' if formed else 'WAIT'),('takeup','PRACTICE')):
                s['stage']=stage;out=r.step('a');self.assertEqual((out['attempt'],out['status']),(op,'PERFORMED'))
            a=r.ledger.actor('a')[1];w=r.ledger.world()[1];self.assertEqual(len(a['projects']),int(formed))
            if formed:
                project=a['projects'][0];s['project']=project['id'];self.assertTrue(ordinary_project_world_available(w,a,project,'home',w['clock']))
                self.assertEqual(project['possible_end_ref'],s['end'])
                cut=deepcopy(a);cut['forms'].pop('practice-power')
                self.assertFalse(ordinary_project_world_available(w,cut,project,'home',w['clock']))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            s['stage']='project';out=r.step('a');self.assertEqual((out['attempt'],out['status']),('PRACTICE' if formed else 'WAIT','PERFORMED'))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_actual_form_generates_optional_new_end_and_undertaking(self):
        for mode in ('takeup','unelected','decline','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
