"""One same-ledger life, through independent entrance, birth, care and renewed activity.

Source-free conditional construction, NOT a real respondent, scientific
calibration, unrestricted person, or independently received full organism.
Requested operations are explicitly injected; the later focal activity and
possible-end trial use the actor's own existing policy interface.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from tests.test_h142_later_entrants import public_setting
from tests.test_h137_originary_world import packet
from tests.test_existing_family_continuity_r62 import pathway
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import newborn
from um_sorok_organism.historical_parent_bridge import BIRTH_BODY_MODEL_POLICY,BIRTH_CARE_MODEL_POLICY
from um_sorok_organism.ordinary_mobility import _authority
from um_sorok_organism.material_objects import OPEN_EXPLORATION_POLICY,ordinary_object_state
from um_sorok_organism.ordinary_life import read_actor_lived_course,gestational_course
from um_sorok_organism.ordinary_occasions import drop_in_ref,personally_lived_drop_in_participation
from um_sorok_organism.semantics import HeuristicSemanticProvider,CallbackLLMProvider,ValidatingSemanticService

class NativeOrdinaryRecursiveLife(unittest.TestCase):
    def arm(self,elect,admit):
        fallback=HeuristicSemanticProvider();contexts={};issued=[]
        stage={'focal':False,'trial':False,'takeup':False,'recruit':False,'routine':False,'formation':False,'later':False};selected=[];offers=[];elections=[];routine_offers=[]
        def policy(task,p):
            if task=='adult_constructor':
                contexts[p['actor_id']]=deepcopy(p['originary_material_context'])
                result=fallback.propose(task,p)
                c=p['originary_material_context']
                result['projects']=[{'id':'course-'+p['actor_id'],
                    'object':'Look after scarce food' if c['own_material_opening']['food']<3 else 'Explore surroundings',
                    'means':['EAT'] if c['own_material_opening']['food']<3 else ['INSPECT'],
                    'priority':.5,'status':'active'}]
                return result
            if task=='family_pathway_selection':return {'task':task,'pathway_id':'retained'}
            if task=='prospective_course_election':
                rows=[q['option'] for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['actor']=='nadia' and q['option']['operation']=='PRACTICE']
                self.assertEqual(len(rows),1);elections.extend(deepcopy(rows))
                return {'task':task,'selected_option_ids':[rows[0]['option_id']] if elect else []}
            if task=='actor_attempt':
                if p['actor']['id']=='nadia':
                    if stage['later']:
                        rows=[q for q in p['options'] if q.get('action')=='PRACTICE' and 'garden_play' in q.get('basis',[])]
                        return {'task':task,'action':'PRACTICE' if rows else 'WAIT'}
                    if stage['recruit']:
                        rows=[q for q in p.get('practical_options',[]) if q.get('project_id') and q['operation']=='PRACTICE'
                            and q.get('world_request',{}).get('addressed_party_ref') is None
                            and q.get('world_request',{}).get('material_object_ref') is None]
                        if rows:
                            selected.append(rows[0]);return {'task':task,'action':'PRACTICE','practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if stage['trial']:
                        rows=[q for q in p.get('possible_end_trials',[]) if q.get('ordinary_course_basis_ref')]
                        if rows:return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                        return {'task':task,'action':'WAIT'}
                    if stage['takeup'] or stage['focal']:return {'task':task,'action':'PRACTICE'}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p.get('actor',{}).get('id')=='nadia' and stage['routine']:
                    rows=[q for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['operation']=='PRACTICE']
                    routine_offers.extend(deepcopy(rows))
                    if rows:return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':rows[0]['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.}]}
                if p.get('actor',{}).get('id')=='nadia' and stage['formation']:
                    rows=[q for q in p.get('historically_possible_aggregate_practice_formations',[]) if q['source_operation']=='PRACTICE'];offers.extend(deepcopy(rows))
                    if rows and admit:
                        q=rows[0];e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['id']==q['current_sign_ref'])
                        return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'garden_play','kind':'PRACTICE','content':'Familiar garden movement opens another way to play','cues':[sign['kind']],'enables':['PRACTICE'],'scope':{'locations':[q['location']]},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':[],'aggregate_practice_basis_ref':q['id'],'aggregate_recruitment_mode':'INHABITED_LOCAL_CONTEXT'}}]}
                if stage['takeup']:
                    rows=p.get('historically_possible_ordinary_course_takeups',[])
                    return {'task':task,'candidates':rows[:1] if p.get('actor',{}).get('id')=='nadia' else []}
                if stage['focal']:
                    bases=[q for q in p.get('historically_possible_ordinary_course_ends',[])
                        if q['actor']=='nadia' and q['source'].get('source_kind')=='PERSONALLY_LIVED_DROP_IN']
                    if bases:
                        q=bases[0];issued.append(q)
                        return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                            'possible_object':'Try this movement again','possible_means':['PRACTICE'],
                            'cue_terms':[],'perceived_cue_ref':q['perceived_cue_ref'],
                            'ordinary_course_end_basis':q}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            return fallback.propose(task,p)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        with TemporaryDirectory() as d:
            db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                s=public_setting()
                handling=s['ordinary_objects']['tile']['ordinary_handling']
                handling.update(participants=[],handling_policy=OPEN_EXPLORATION_POLICY)
                s['ordinary_route_network']['edges'].append({'id':'nurse-to-garden',
                    'origin':'workshop','destination':'garden','first_clock':0,'last_clock':20,'modes':['ACTOR']})
                r.initialize_antecedent_adult('mother','Mother',packet('mother'),
                    other_adults=[('father','Father',packet('father')),('nurse','Nurse',packet('nurse'))],
                    originary_material_setting=s)
                w0=r.ledger.world()[1]
                self.assertEqual(set(contexts),{'mother','father','nurse'})
                self.assertNotEqual(r.ledger.actor('mother')[1]['projects'],r.ledger.actor('father')[1]['projects'])
                self.assertNotIn('nadia',r.ledger.actors())
                p=pathway();p.update(intersection_site='garden',birth_clock=6,
                    gestational_birth_model={'policy':BIRTH_BODY_MODEL_POLICY,'source_ref':'conditional modeled reserve',
                        'reference_maternal_nutrition':.95,'sensitivity':.5,'maximum_reduction':.2},
                    postnatal_care_authority={'policy':BIRTH_CARE_MODEL_POLICY,'source_ref':'explicit nonparent guardianship',
                        'caregivers':['nurse'],'duration_clock_units':35,'max_age_days':300})
                sid=r.register_family_pathways('mother',[p])['source_seal_id']
                r.step('father',requested_action='TURN_OBJECT',object_ref='tile')
                r.step('mother',requested_action='MOVE',object_ref='garden')
                r.select_family_intersection(sid)
                r.step('father',requested_action='CARE',target='mother')
                r.admit_family_conception()
                r.background(3)
                self.assertNotIn('nadia',r.ledger.actors())
                r.realize_family_birth()
                w=r.ledger.world()[1];a=r.ledger.actor('nadia')[1]
                baseline=newborn('nadia','Nadia','garden')
                self.assertLess(a['body']['nutrition'],baseline['body']['nutrition'])
                self.assertEqual({k:v for k,v in a.items() if k!='body'},
                    {k:v for k,v in baseline.items() if k!='body'})
                self.assertEqual(_authority(w,'nadia')['caregivers'],['nurse'])
                self.assertEqual(gestational_course(w,r.ledger.events())['unmodeled_clock_units'],0)
                self.assertEqual(w['ordinary_occasion_charters'],w0['ordinary_occasion_charters'])
                self.assertEqual(r.step('nurse',requested_action='MOVE',object_ref='garden')['status'],'PERFORMED')
                self.assertEqual(r.step('nurse',requested_action='CARE',target='nadia')['status'],'PERFORMED')
                self.assertEqual(r.step('nadia',requested_action='PRACTICE',object_ref=drop_in_ref('garden_practice'))['status'],'PERFORMED')
                stage['focal']=True
                self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                stage['focal']=False
                a=r.ledger.actor('nadia')[1]
                self.assertTrue(issued)
                end=next(q for q in a['possible_ends'] if q.get('ordinary_course_end_basis'))
                self.assertFalse(a['projects'])
                self.assertTrue(r.verify()['valid'])
                snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                stage['trial']=True
                trial=r.step('nadia')
                self.assertEqual(trial['attempt'],'PRACTICE')
                self.assertEqual(trial['status'],'PERFORMED')
                w=r.ledger.world()[1];a=r.ledger.actor('nadia')[1]
                current=next(q for q in a['possible_ends'] if q['id']==end['id'])
                self.assertTrue(current['trial_history']);self.assertFalse(a['projects'])
                stage['trial']=False
                stage['takeup']=True
                self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                stage['takeup']=False
                a=r.ledger.actor('nadia')[1]
                self.assertEqual(len(a['projects']),1)
                project=a['projects'][0]
                self.assertTrue(project['takeup_evidence']['ordinary_course_takeup_basis']['prior_trial_ref'])
                self.assertEqual(next(q for q in a['possible_ends'] if q['id']==end['id'])['status'],'TAKEN_UP_AS_PRACTICAL_PROJECT')
                from um_sorok_organism.routine_sources import acquired_routine_processes
                from um_sorok_organism.mediated_efficacy import settled_aggregate_practice_witness
                from um_sorok_organism.constitution import materialize,compose,actor_access
                from um_sorok_organism.historical_formation import historical_form_standing
                # The actual recruited project first becomes a repeated own course.
                r.step('nadia',requested_action='REST');r.step('nadia',requested_action='REST')
                stage.update(recruit=True,routine=True)
                for i in range(3):
                    x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED'))
                    self.assertEqual(selected[-1]['project_id'],project['id'])
                stage.update(recruit=False,routine=False)
                self.assertEqual(len(routine_offers),1)
                a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                proc,=[q for q in acquired_routine_processes(w) if q['actor']=='nadia'];self.assertEqual(proc['routine_project_ref'],project['id'])
                # The already formed child chooses whether this ordinary period occurs.
                r.step('nadia',requested_action='REST')
                w=r.ledger.world()[1];n=len(a['practice_exposures']);pub=deepcopy(w['public_history'])
                from um_sorok_organism.release_course_election import ordinary_own_course_options
                own=r.ledger.actor('nadia')[1]
                self.assertEqual(len(ordinary_own_course_options(w,own,2)),1)
                for cut in ('occurrence','takeup'):
                    ww,aa=deepcopy(w),deepcopy(own)
                    if cut=='occurrence':ww['ordinary_occasion_history']=[]
                    else:next(p for p in aa['projects'] if p['id']==project['id'])['takeup_evidence'].pop('ordinary_course_takeup_basis')
                    self.assertEqual(ordinary_own_course_options(ww,aa,2),[],cut)
                period=r.background(2,[],electing_actor_ids=['nadia'])['period']
                a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1];self.assertEqual(w['public_history'],pub)
                self.assertEqual(len(elections),1);new=a['practice_exposures'][n:];self.assertEqual(len(new),int(elect))
                if elect:
                    q,=new
                    self.assertEqual(q.get('practice_project_ref'),project['id'],'native receipt lacks typed ordinary project anchor')
                    self.assertGreater(q.get('modeled_practice_hours',0),0)
                    self.assertIsNotNone(settled_aggregate_practice_witness(w,a,q['id']))
                r.step('nadia',requested_action='REST');r.step('nadia',requested_action='REST')
                stage.update(recruit=True,formation=True)
                x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED'))
                stage.update(recruit=False,formation=False)
                self.assertEqual(bool(offers),elect)
                a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                self.assertEqual('garden_play' in a['forms'],elect and admit)
                if elect and admit:
                    f=a['forms']['garden_play'];self.assertTrue(historical_form_standing(materialize(a,w),f))
                    # A native course derives from actual cultural participation; source removal is not memory erasure.
                    for cut in ('registry','allocation','cultural_occurrence','project_takeup'):
                        z=deepcopy(w);actor=deepcopy(a)
                        if cut=='registry':z['routine_source_registry'].pop(proc['source_ref'])
                        elif cut=='allocation':z['historical_time_allocations']=[]
                        elif cut=='cultural_occurrence':z['ordinary_occasion_history']=[]
                        else:next(p for p in actor['projects'] if p['id']==project['id'])['takeup_evidence'].pop('ordinary_course_takeup_basis')
                        self.assertIsNone(settled_aggregate_practice_witness(z,actor,q['id']),cut)
                        c=materialize(actor,z);self.assertIn('garden_play',c.forms);self.assertFalse(historical_form_standing(c,c.forms['garden_play']),cut)
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                r.step('nadia',requested_action='WAIT');stage['later']=True
                x=r.step('nadia');self.assertEqual(x['attempt'],'PRACTICE' if elect and admit else 'WAIT')
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_native_ordinary_project_recursively_forms(self):
        for elect,admit in ((True,True),(True,False),(False,False)):
            with self.subTest(elect=elect,admit=admit):self.arm(elect,admit)
