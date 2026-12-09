"""Actual aggregate-origin end, trial, uptake, own routine and native aggregate receipt."""
import json,sys,tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import newborn,blank_world
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.mediated_efficacy import settled_aggregate_practice_witness
from um_sorok_organism.release_course_election import ordinary_own_course_options
from um_sorok_organism.ordinary_course_formation import ordinary_course_world_standing
from tests.test_ag104r_h133_ordinary_end import JoinedOrdinaryCourse
T=unittest.TestCase();fixture=JoinedOrdinaryCourse()
def arm(mode,repaired):
    ctl={'stage':'signal','project':None,'offers':[],'new_offers':[],'elections':[]}
    def model(task,p):
        stage=ctl['stage']
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        if task=='prospective_course_election':
            rows=[q['option'] for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='PRACTICE'];ctl['elections'].append(len(rows))
            return {'task':task,'selected_option_ids':[q['option_id'] for q in rows] if mode!='no_elect' else []}
        if task=='actor_attempt':
            if stage=='trial':
                rows=[q for q in p['possible_end_trials'] if q.get('ordinary_course_basis_ref')]
                return {'task':task,'possible_end_trial_id':rows[0]['trial_id']} if rows else {'task':task,'action':'WAIT'}
            if stage in ('train','next_formation'):
                rows=[q for q in p['practical_options'] if q.get('project_id')==ctl['project'] and q['operation']=='PRACTICE' and q.get('world_request',{}).get('addressed_party_ref') is None and q.get('world_request',{}).get('material_object_ref') is None]
                return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
            return {'task':task,'action':{'signal':'SIGNAL','initial':'PRACTICE','notice':'PRACTICE','takeup':'PRACTICE'}.get(stage,'WAIT')}
        if task=='development':
            if stage=='notice':
                rows=p.get('historically_possible_ordinary_course_ends',[]);T.assertTrue(rows);q=rows[0];T.assertNotIn('source_kind',q['source'])
                return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','possible_object':'Explore recurring movement','possible_means':['PRACTICE'],'cue_terms':[],'perceived_cue_ref':q['perceived_cue_ref'],'ordinary_course_end_basis':q}]}
            if stage=='takeup':return {'task':task,'candidates':p.get('historically_possible_ordinary_course_takeups',[])[:1]}
            if stage=='train':
                rows=[q for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['project_ref']==ctl['project'] and q['basis']['operation']=='PRACTICE'];ctl['offers'].extend(deepcopy(rows))
                if rows and mode!='decline_routine':return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':rows[0]['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.}]}
            if stage=='next_formation':
                rows=[q for q in p.get('historically_possible_aggregate_practice_formations',[]) if q['source_operation']=='PRACTICE' and q.get('practice_ref')==ctl.get('new_receipt')];ctl['new_offers'].extend(deepcopy(rows))
                if rows and mode!='decline_formation':
                    q=rows[0];e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['id']==q['current_sign_ref'])
                    return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'new_aggregate_form','kind':'PRACTICE','content':'Familiar movement opens another way to play','cues':[sign['kind']],'enables':['PRACTICE'],'scope':{'locations':[q['location']]},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':[],'aggregate_practice_basis_ref':q['id'],'aggregate_recruitment_mode':'INHABITED_LOCAL_CONTEXT'}}]}
            return {'task':task,'candidates':[]}
        raise AssertionError(task)
    with tempfile.TemporaryDirectory() as d:
        db=str(Path(d)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(model));rt=ConstitutiveRuntime(db,semantic=svc)
        try:
            w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY;rt.ledger.initialize(w,[newborn('nadia','Nadia')]);T.assertEqual(rt.step('nadia')['status'],'PERFORMED');rt.background(100,[fixture.source(rt,'SIGNAL',fixture.anchor(rt,'SIGNAL'),100)]);ctl['stage']='initial';T.assertEqual(rt.step('nadia')['status'],'PERFORMED');rt.background(20,[fixture.source(rt,'PRACTICE',fixture.anchor(rt,'PRACTICE'),20)]);ctl['stage']='notice';T.assertEqual(rt.step('nadia')['status'],'PERFORMED');ctl['stage']='quiet';T.assertEqual(rt.step('nadia')['attempt'],'WAIT');ctl['stage']='trial';T.assertEqual(rt.step('nadia')['attempt'],'PRACTICE');ctl['stage']='takeup';T.assertEqual(rt.step('nadia')['status'],'PERFORMED');a=fixture.child(rt);T.assertEqual(len(a['projects']),1);project=a['projects'][0];ctl['project']=project['id'];end=next(q for q in a['possible_ends'] if q['id']==project['possible_end_ref']);basis=end['ordinary_course_end_basis'];T.assertTrue(ordinary_course_world_standing(rt.ledger.world()[1],a,basis));T.assertNotIn('source_kind',basis['source'])
            ctl['stage']='quiet';rt.step('nadia',requested_action='REST');rt.step('nadia',requested_action='REST');ctl['stage']='train'
            for _ in range(2 if mode=='underexercise' else 3):x=rt.step('nadia');T.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED'))
            ctl['stage']='quiet';a=fixture.child(rt);w=rt.ledger.world()[1];routines=[q for q in acquired_routine_processes(w) if q.get('routine_project_ref')==project['id']];T.assertEqual(len(routines),int(mode not in ('decline_routine','underexercise')));rt.step('nadia',requested_action='REST');a=fixture.child(rt);w=rt.ledger.world()[1];options=ordinary_own_course_options(w,a,2);T.assertEqual(len(options),len(routines));n=len(a['practice_exposures']);pub=deepcopy(w['public_history']);result=rt.background(2,[],electing_actor_ids=['nadia']);a=fixture.child(rt);w=rt.ledger.world()[1];T.assertEqual(w['public_history'],pub);fresh=a['practice_exposures'][n:];T.assertEqual(len(fresh),int(bool(options) and mode!='no_elect'))
            qualified=False;anchor=False
            if fresh:
                q=fresh[0];ctl['new_receipt']=q['id'];anchor=q.get('practice_project_ref')==project['id'];qualified=settled_aggregate_practice_witness(w,a,q['id']) is not None;T.assertEqual(anchor,repaired);T.assertEqual(qualified,repaired)
            T.assertTrue(rt.verify()['valid']);snap=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=ConstitutiveRuntime(db,semantic=svc);T.assertEqual((rt.ledger.world(),rt.ledger.actors()),snap)
            ctl['stage']='quiet';rt.step('nadia',requested_action='REST');rt.step('nadia',requested_action='REST');ctl['stage']='next_formation';x=rt.step('nadia');T.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED'));a=fixture.child(rt);T.assertEqual(bool(ctl['new_offers']),qualified);T.assertEqual('new_aggregate_form' in a['forms'],qualified and mode!='decline_formation');T.assertTrue(rt.verify()['valid'])
            return {'mode':mode,'routine':bool(routines),'option':bool(options),'actual_native_receipt':bool(fresh),'qualified_project_anchor':anchor,'qualified_aggregate':qualified,'later_offer':bool(ctl['new_offers']),'later_formed':'new_aggregate_form' in a['forms']}
        finally:rt.close()
print(json.dumps([arm(mode,sys.argv[1]=='repaired') for mode in ('accept','no_elect','decline_routine','underexercise','decline_formation')],sort_keys=True,indent=2))
