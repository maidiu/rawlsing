"""Actual acquired practice -> distinct performed activity -> optional new end -> trial -> undertaking."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.mediated_efficacy import settled_aggregate_practice_witness
from um_sorok_organism.ordinary_course_formation import (FORMED_SOURCE,ordinary_course_end_standing,
    ordinary_course_world_standing,ordinary_project_world_available)


class FormedEnd(unittest.TestCase):
    def arm(self,db,mode):
        s={'stage':'origin'};social=mode.startswith('social_');rhythm=mode=='rhythm' or social;formed=mode=='takeup' or rhythm
        def policy(task,p):
            stage=s['stage']
            if task=='prospective_course_election':
                rows=[q['option'] for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option'].get('project_ref')==s.get('project') and q['option'].get('operation')=='PRACTICE']
                return {'task':task,'selected_option_ids':[q['option_id'] for q in rows]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if p.get('actor',{}).get('id')=='b' and stage.startswith('reciprocal_'):
                if task=='actor_attempt':
                    if stage=='reciprocal_exercise':
                        choices=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[])
                                 if q['source_form_ref']=='other-own-practice' and o['operation']=='PRACTICE']
                        self.assertEqual(len(choices),1);o,q=choices[0]
                        return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                    if stage=='reciprocal_trial':
                        rows=[q for q in p.get('possible_end_trials',[]) if q['possible_end_ref']==s['other_end']]
                        self.assertEqual(len(rows),1);return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                    if stage=='reciprocal_project':
                        rows=[q for q in p['practical_options'] if q.get('project_id')==s['other_project'] and q['operation']=='PRACTICE']
                        self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':'PRACTICE' if stage!='reciprocal_rest' else 'REST'}
                if task=='development':
                    e=p['experience'];cs=[]
                    if stage=='reciprocal_origin':
                        sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_practice' and c.get('source_actor')=='b')
                        cs=[{'kind':'ADD_FORM','form':{'id':'other-own-practice','kind':'PRACTICE','content':'Restful hand movements after work.',
                            'cues':[sign['kind']],'enables':['PRACTICE'],'scope':{'locations':['home']},'access':'tacit'},
                            'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
                    if stage=='reciprocal_focal':
                        rows=[q for q in p.get('historically_possible_ordinary_course_ends',[]) if q['source'].get('source_form_ref')=='other-own-practice'
                              and q.get('intervening_other_activity',{}).get('personal_receipt',{}).get('receipt',{}).get('sign_ref')==s['outward_sign']]
                        self.assertEqual(len(rows),1);q=rows[0];other=q['intervening_other_activity']['personal_receipt']['receipt']
                        self.assertEqual(other['source_actor'],'a');self.assertEqual(other['actor'],'b')
                        self.assertNotIn('social-rhythm-form',str(q));self.assertNotIn('attending-to-making',str(q))
                        cs=[{'kind':'NOTICE_POSSIBLE_END','possible_object':'Make room for a pause near the younger person’s movement.',
                            'possible_means':['PRACTICE'],'cue_terms':[],'perceived_cue_ref':q['perceived_cue_ref'],'ordinary_course_end_basis':q}]
                    if stage=='reciprocal_takeup':
                        cs=[q for q in p.get('historically_possible_ordinary_course_takeups',[]) if q['possible_end_ref']==s['other_end']]
                        self.assertEqual(len(cs),1)
                    return {'task':task,'candidates':cs}
            if p.get('actor',{}).get('id')=='b' and stage=='other_produces' and task=='actor_attempt' and mode!='social_no_production':
                rows=[q for q in p['practical_options'] if q.get('project_id')=='produce' and q['operation']=='MAKE_OBJECT']
                self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
            if p.get('actor',{}).get('id') not in (None,'a'):
                return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
            if task=='actor_attempt':
                if stage=='joint_course_exercise':
                    choices=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[])
                             if q['source_form_ref']=='social-rhythm-form' and o['operation']=='PRACTICE']
                    self.assertEqual(len(choices),1);o,q=choices[0]
                    return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                if stage=='joint_course_further':return {'task':task,'action':'ORIENT'}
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
                if stage=='rest':return {'task':task,'action':'REST'}
                if stage=='project':
                    rows=[q for q in p['practical_options'] if q.get('project_id')==s.get('project') and q['operation']=='PRACTICE'] if formed else []
                    self.assertEqual(len(rows),int(formed))
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                return {'task':task,'action':'PRACTICE'}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if stage=='joint_course_formation':
                rows=[q for q in p.get('historically_possible_aggregate_practice_formations',[]) if q['practice_ref']==s['second_practice']]
                self.assertEqual(len(rows),1);q=rows[0];origin=q['joint_ordinary_course_origin']
                self.assertEqual(origin['other_as_received'],'b');self.assertEqual(origin['other_received_operation'],'performed_make_object')
                self.assertEqual(origin['end_ref'],s['end']);s['joint_origin']=deepcopy(origin)
                cs=[{'kind':'ADD_FORM','form':{'id':'social-rhythm-form','kind':'PRACTICE','content':'A movement may recur beside another’s making.',
                    'cues':['performed_practice'],'enables':['PRACTICE'],'scope':{'locations':['home']},'access':'tacit'},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],'prior_episode_refs':[q['prior_episode_ref']],
                    'source_form_refs':[],'aggregate_practice_basis_ref':q['id'],'aggregate_recruitment_mode':'INHABITED_LOCAL_CONTEXT'}}]
            if stage=='joint_course_further':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='social-rhythm-form']
                self.assertEqual(len(rows),1);q=rows[0];ingredient=q['historical_ingredient']
                ancestry=ingredient['acquisition_apprehension_ancestry']['sources']
                joint=[x for x in ancestry if x['source_kind']=='JOINTLY_CONSTITUTED_ORDINARY_COURSE']
                self.assertEqual(len(joint),1);self.assertEqual(joint[0]['joint_ordinary_course_origin'],s['joint_origin'])
                sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_orient' and c.get('source_actor')=='a')
                cs=[{'kind':'ADD_FORM','form':{'id':'attending-to-making','kind':'PRACTICE','content':'Attend to the movement that another’s making occasions.',
                    'cues':[sign['kind']],'enables':['ORIENT'],'scope':{'locations':['home']},'access':'tacit'},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[q['prior_episode_ref']],
                    'source_form_refs':[q['source_form_ref']],'exercised_form_source_refs':[q['source_form_ref']],
                    'exercised_formation_use_refs':[ingredient['exercise_use_ref']],'retain_named_prior_episode_witnesses':True,
                    'retain_current_receipt_witness':True}}]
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
            if stage=='renewed_end':
                rows=[q for q in p.get('historically_possible_ordinary_course_ends',[]) if q['source'].get('practice_ref')==s['practice']]
                plain=[q for q in rows if 'intervening_other_activity' not in q];self.assertEqual(len(plain),1)
                joint=[q for q in rows if q.get('intervening_other_activity',{}).get('personal_receipt',{}).get('receipt',{}).get('sign_kind')=='performed_make_object']
                self.assertEqual(len(joint),int(social and mode!='social_no_production'))
                chosen=joint[0] if mode in ('social_rhythm','social_reciprocal') else plain[0]
                cs=[{'kind':'NOTICE_POSSIBLE_END','possible_object':('Return to a movement of my own alongside the making I received.' if mode in ('social_rhythm','social_reciprocal') else 'Find a different movement for a quiet morning.'),
                    'possible_means':['PRACTICE'],'cue_terms':[],'perceived_cue_ref':chosen['perceived_cue_ref'],'ordinary_course_end_basis':chosen}]
            if stage=='takeup':
                rows=[q for q in p.get('historically_possible_ordinary_course_takeups',[]) if q['possible_end_ref']==s.get('end')]
                self.assertEqual(len(rows),int(formed));cs=rows
            if stage=='project' and rhythm:
                cs=[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.} for q in p.get('historically_possible_recurrent_routines',[])]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def reopen():return ConstitutiveRuntime(str(db),semantic=svc)
        r=reopen()
        try:
            w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
            b=adult('b','B');b['projects']=[{'id':'produce','object':'make a thing','means':['MAKE_OBJECT'],'status':'active','priority':.5}] if social else []
            if mode=='social_reciprocal':
                b['forms']['adult-practice-seed']={'id':'adult-practice-seed','actor':'b','kind':'PRACTICE','content':'Existing ordinary hand practice.',
                    'enables':['PRACTICE'],'origin':['sourcefree-fictional-adult-fixture'],'cues':[],'always_recruitable':True,'scope':{},'access':'tacit','lifecycle':'ACTIVE','strength':.5}
            r.ledger.initialize(w,[newborn('a','A'),b])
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
            if rhythm:
                for _ in range(2):
                    s['stage']='rest';r.step('a')
                    s['stage']='project';out=r.step('a');self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'))
                a=r.ledger.actor('a')[1];project=a['projects'][0];self.assertEqual(len(project['recurrent_routines']),1)
                ref=project['recurrent_routines'][0]['id']
                s['stage']='rest';r.step('a')
                period=r.background(2,[],electing_actor_ids=['a'])['period']
                self.assertIn(ref,[p['source_ref'] for p in period['processes']])
                a=r.ledger.actor('a')[1];w=r.ledger.world()[1];rows=[q for q in a['practice_exposures'] if q.get('source_ref')==ref]
                self.assertEqual(len(rows),1);pr=rows[0]['id']
                self.assertIsNotNone(settled_aggregate_practice_witness(w,a,pr))
                cut=deepcopy(a);cut['forms'].pop('practice-power')
                self.assertIsNone(settled_aggregate_practice_witness(w,cut,pr))
                b=a['possible_ends'][0]['ordinary_course_end_basis']
                cut=deepcopy(w);cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=b['source']['world_occurrence']['own_sign_ref']]
                self.assertIsNone(settled_aggregate_practice_witness(cut,a,pr))
                s['practice']=pr
                r.close();r=reopen()
                if social:
                    s['stage']='other_produces';before=r.ledger.world()[1]['sites']['home']['stock'];z=r.step('b')
                    self.assertEqual((z['attempt'],z['status']),('WAIT' if mode=='social_no_production' else 'MAKE_OBJECT','PERFORMED'))
                    self.assertEqual(r.ledger.world()[1]['sites']['home']['stock'],before-(0 if mode=='social_no_production' else 2))
                s['stage']='rest';r.step('a')
                s['stage']='renewed_end';out=r.step('a');self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'))
                a=r.ledger.actor('a')[1];w=r.ledger.world()[1]
                ends=[e for e in a['possible_ends'] if e.get('ordinary_course_end_basis',{}).get('source',{}).get('practice_ref')==pr]
                self.assertEqual(len(ends),1);e=ends[0];s['end']=e['id']
                self.assertTrue(ordinary_course_world_standing(w,a,e['ordinary_course_end_basis']))
                self.assertEqual(len(a['projects']),1)
                s['stage']='trial';out=r.step('a');self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'))
                s['stage']='rest';r.step('a')
                s['stage']='takeup';out=r.step('a');self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'))
                a=r.ledger.actor('a')[1];w=r.ledger.world()[1];self.assertEqual(len(a['projects']),2)
                q=next(q for q in a['projects'] if q['possible_end_ref']==s['end'])
                self.assertTrue(ordinary_project_world_available(w,a,q,'home',w['clock']))
                cut=deepcopy(a);cut['forms'].pop('practice-power')
                self.assertFalse(ordinary_project_world_available(w,cut,q,'home',w['clock']))
                cut=deepcopy(w);cut['public_history']=[x for x in cut['public_history'] if x.get('primary_occurrence_cue_ref')!=b['source']['world_occurrence']['own_sign_ref']]
                self.assertFalse(ordinary_project_world_available(cut,a,q,'home',w['clock']))
                s['project']=q['id']
                for _ in range(3):
                    s['stage']='rest';r.step('a')
                    s['stage']='project';out=r.step('a');self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'))
                a=r.ledger.actor('a')[1];q=next(q for q in a['projects'] if q['id']==s['project'])
                self.assertEqual(len(q['recurrent_routines']),1);ref2=q['recurrent_routines'][0]['id']
                s['stage']='rest';r.step('a')
                period=r.background(2,[],electing_actor_ids=['a'])['period']
                self.assertIn(ref2,[p['source_ref'] for p in period['processes']]);self.assertNotIn(ref,[p['source_ref'] for p in period['processes']])
                a=r.ledger.actor('a')[1];w=r.ledger.world()[1]
                rows=[q for q in a['practice_exposures'] if q.get('source_ref')==ref2];self.assertEqual(len(rows),1);pr2=rows[0]['id']
                self.assertIsNotNone(settled_aggregate_practice_witness(w,a,pr2))
                cut=deepcopy(a);cut['practice_exposures']=[x for x in cut['practice_exposures'] if x['id']!=pr]
                self.assertIsNone(settled_aggregate_practice_witness(w,cut,pr2))
                cut=deepcopy(a);cut['forms'].pop('practice-power')
                self.assertIsNone(settled_aggregate_practice_witness(w,cut,pr2))
                cut=deepcopy(w);cut['public_history']=[x for x in cut['public_history'] if x.get('primary_occurrence_cue_ref')!=b['source']['world_occurrence']['own_sign_ref']]
                self.assertIsNone(settled_aggregate_practice_witness(cut,a,pr2))
                if mode in ('social_rhythm','social_reciprocal'):
                    other=e['ordinary_course_end_basis']['intervening_other_activity']['personal_receipt']['receipt']
                    cut=deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=other['event_ref']]
                    self.assertIsNone(settled_aggregate_practice_witness(w,cut,pr2));self.assertIsNotNone(settled_aggregate_practice_witness(w,cut,pr))
                    cut=deepcopy(w);cut['material_claims']=[q for q in cut['material_claims'] if q.get('kind')!='OBJECT_PRODUCED']
                    self.assertIsNone(settled_aggregate_practice_witness(cut,a,pr2));self.assertIsNotNone(settled_aggregate_practice_witness(cut,a,pr))
                self.assertNotEqual(pr,pr2)
                self.assertTrue(rows[0]['individual_microevents_not_invented'])
                snap=(r.ledger.world(),r.ledger.actors());r.close();r=reopen()
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                self.assertIsNotNone(settled_aggregate_practice_witness(r.ledger.world()[1],r.ledger.actor('a')[1],pr2))
                if mode in ('social_rhythm','social_reciprocal'):
                    from um_sorok_organism.historical_formation import world_qualified_formation_view
                    s['second_practice']=pr2
                    if mode=='social_reciprocal':
                        for stage,op in (('reciprocal_rest','REST'),('reciprocal_origin','PRACTICE'),('reciprocal_exercise','PRACTICE')):
                            s['stage']=stage;z=r.step('b');self.assertEqual((z['attempt'],z['status']),(op,'PERFORMED'))
                    for stage,op in (('joint_course_formation','PRACTICE'),('rest','REST'),('joint_course_exercise','PRACTICE'),('joint_course_further','ORIENT')):
                        s['stage']=stage;z=r.step('a');self.assertEqual((z['attempt'],z['status']),(op,'PERFORMED'))
                        if stage=='joint_course_exercise':s['outward_sign']=r.ledger.world()[1]['public_history'][-1]['primary_occurrence_cue_ref']
                    a=r.ledger.actor('a')[1];w=r.ledger.world()[1]
                    f=a['forms']['attending-to-making'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                    cut=deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=other['event_ref']]
                    self.assertFalse(historical_form_standing(cut,cut['forms']['social-rhythm-form']))
                    self.assertFalse(historical_form_standing(cut,cut['forms']['attending-to-making']))
                    cut=deepcopy(w);cut['material_claims']=[q for q in cut['material_claims'] if q.get('kind')!='OBJECT_PRODUCED']
                    self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))
                    if mode=='social_reciprocal':
                        s['stage']='reciprocal_focal';z=r.step('b');self.assertEqual((z['attempt'],z['status']),('PRACTICE','PERFORMED'))
                        b=r.ledger.actor('b')[1];self.assertEqual(len(b['possible_ends']),1);end=b['possible_ends'][0];s['other_end']=end['id']
                        for stage,op in (('reciprocal_trial','PRACTICE'),('reciprocal_rest','REST'),('reciprocal_takeup','PRACTICE')):
                            s['stage']=stage;z=r.step('b');self.assertEqual((z['attempt'],z['status']),(op,'PERFORMED'))
                        b=r.ledger.actor('b')[1];w=r.ledger.world()[1];q=next(q for q in b['projects'] if q.get('possible_end_ref')==s['other_end']);s['other_project']=q['id']
                        self.assertTrue(ordinary_project_world_available(w,b,q,'home',w['clock']))
                        cut=deepcopy(b);ref=end['ordinary_course_end_basis']['intervening_other_activity']['personal_receipt']['receipt']['event_ref']
                        cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=ref]
                        self.assertFalse(ordinary_project_world_available(w,cut,q,'home',w['clock']))
                        cut=deepcopy(w);cut['public_history']=[p for p in cut['public_history'] if p.get('primary_occurrence_cue_ref')!=s['outward_sign']]
                        self.assertFalse(ordinary_project_world_available(cut,b,q,'home',w['clock']))
                        self.assertIsNotNone(settled_aggregate_practice_witness(cut,a,pr2))
                        self.assertTrue(r.verify()['valid']);r.close();r=reopen()
                        s['stage']='reciprocal_project';z=r.step('b');self.assertEqual((z['attempt'],z['status']),('PRACTICE','PERFORMED'))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_formed_end_becomes_settled_rhythm(self):
        with TemporaryDirectory() as d:self.arm(Path(d)/'life','rhythm')

    def test_actual_form_generates_optional_new_end_and_undertaking(self):
        for mode in ('takeup','unelected','decline','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_other_actual_production_jointly_constitutes_second_rhythm(self):
        for mode in ("social_rhythm","social_decline","social_no_production"):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/"life",mode)

    def test_reciprocal_independent_other_acquires_own_end_from_outward_exercise(self):
        with TemporaryDirectory() as d:self.arm(Path(d)/"life","social_reciprocal")
