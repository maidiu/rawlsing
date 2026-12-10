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
from um_sorok_organism.ordinary_occasions import (DROP_IN_SERIES_POLICY,OPEN_ROSTER_POLICY,occasion_terms,
    drop_in_ref,personally_lived_drop_in_participation,history)
from um_sorok_organism.semantics import HeuristicSemanticProvider,CallbackLLMProvider,ValidatingSemanticService

class ContinuingLifePluralMaterialInvestment(unittest.TestCase):
    def test_single_life_recruits_opposed_material_investments_after_independent_change(self):
        fallback=HeuristicSemanticProvider();contexts={};issued=[]
        stage={'focal':False,'trial':False,'takeup':False,'recruit':False,'play':None,'invest':False};selected=[];play_choices=[];received=[]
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
            if task=='actor_attempt':
                if p['actor']['id']=='nadia':
                    if stage['play']:
                        rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
                            and q['operation']==stage['play'] and q.get('occasion_notice_ref')=='garden_play_notice']
                        if rows:
                            play_choices.append(rows[0]);return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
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
                if stage['invest'] and p.get('actor',{}).get('id')=='nadia':
                    rows=[q for q in p['historically_possible_material_meanings'] if q['material_object_ref']=='tile']
                    if rows:
                        course=rows[0]['own_received_material_variation_course']
                        if len(course)>=2:
                            received.extend(course)
                            return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':'tile',
                                'orientation':direction,'material_variation_basis':[q['encounter_ref'] for q in course]}
                                for direction in ('SUSTAIN','WITHHOLD')]}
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
                play={'id':'garden_play','policy':DROP_IN_SERIES_POLICY,'source_ref':'garden material play charter',
                    'site':'garden','activity':'TURN_OBJECT','activity_object_ref':'tile','participants':[],
                    'places':2,'start':13,'end':19,'series_interval':8,'series_occurrences':2,'public_notice_ref':'garden_play_notice',
                    'eligibility_policy':OPEN_ROSTER_POLICY}
                s['ordinary_occasions'][play['id']]=play
                s['public_notices'].append({'id':'garden_play_notice','location':'garden','public':True,
                    'public_text':'An invitation to turn the tile in the garden','effective_from':0,
                    'effective_until':27,'ordinary_occasion_terms':occasion_terms(play)})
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
                stage['recruit']=True
                recruited=r.step('nadia')
                self.assertEqual((recruited['attempt'],recruited['status']),('PRACTICE','PERFORMED'))
                self.assertEqual(selected[0]['project_id'],project['id'])
                stage['recruit']=False
                # Same independently existing object and open charter predate
                # birth; neither was a reason preinstalled in the newborn.
                stage['play']='TURN_OBJECT'
                self.assertEqual(r.plan('nadia').action,'WAIT')
                self.assertFalse(play_choices)
                stage['play']='INSPECT'
                read=r.step('nadia')
                self.assertEqual((read['attempt'],read['status']),('INSPECT','PERFORMED'))
                self.assertEqual(play_choices[-1]['occasion_basis'],'VISIBLE_PUBLIC_NOTICE_NOT_YET_READ')
                stage['play']='TURN_OBJECT'
                turn=r.step('nadia')
                self.assertEqual((turn['attempt'],turn['status']),('TURN_OBJECT','PERFORMED'))
                self.assertEqual(play_choices[-1]['occasion_basis'],'OWN_INSPECTED_PUBLIC_TERMS')
                stage['play']=None
                w=r.ledger.world()[1];a=r.ledger.actor('nadia')[1]
                tile=w['material_objects']['tile']
                self.assertEqual(ordinary_object_state(w,tile)['face'],0)
                self.assertEqual([q['participant'] for q in tile['ordinary_handling_history']],['father','nadia'])
                self.assertEqual(len(personally_lived_drop_in_participation(w,a,'garden_practice')),1)
                self.assertEqual(len(personally_lived_drop_in_participation(w,a,'garden_play')),1)
                row=history(w)[4][drop_in_ref('garden_play',13)]['nadia']
                self.assertEqual(row['ordinary_object_act_ref'],tile['ordinary_handling_history'][-1]['id'])
                self.assertEqual(len(a['projects']),1)
                self.assertFalse(a['material_investments'])
                # The prior father turn predates her existence. Only her
                # own act and the nurse's later independent change qualify.
                stage['invest']=True
                self.assertEqual(r.step('nurse',requested_action='TURN_OBJECT',object_ref=drop_in_ref('garden_play',13))['status'],'PERFORMED')
                stage['invest']=False
                a=r.ledger.actor('nadia')[1]
                self.assertEqual([q['received_material_variation']['source_actor_as_received'] for q in received],['nadia','nurse'])
                self.assertEqual({q['orientation'] for q in a['material_investments']},{'SUSTAIN','WITHHOLD'})
                self.assertEqual(len(a['projects']),1)
                self.assertEqual(a['projects'][0]['id'],project['id'])
                before=deepcopy(a['material_investments'])
                self.assertEqual(r.step('nadia',requested_action='REST')['status'],'PERFORMED')
                while r.ledger.world()[1]['clock']<21:
                    from um_sorok_organism.ordinary_occasions import next_boundary
                    w=r.ledger.world()[1];now=w['clock'];cut=next_boundary(w,21-now)
                    r.background((cut['at'] if cut else 21)-now,[])
                stage['play']='TURN_OBJECT'
                self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                stage['play']=None
                w=r.ledger.world()[1];a=r.ledger.actor('nadia')[1];tile=w['material_objects']['tile']
                self.assertEqual(a['material_investments'],before)
                self.assertEqual(play_choices[-1]['acquired_object_orientations'],['SUSTAIN','WITHHOLD'])
                self.assertTrue(play_choices[-1]['opposed_object_orientation_unresolved'])
                self.assertEqual(len(a['projects']),1)
                self.assertEqual([q['participant'] for q in tile['ordinary_handling_history']],['father','nadia','nurse','nadia'])
                self.assertEqual(len(personally_lived_drop_in_participation(w,a,'garden_play')),2)
                self.assertEqual(set(history(w)[4][drop_in_ref('garden_play',21)]),{'nadia'})
                timeline=read_actor_lived_course(r.ledger,'nadia',0,w['clock'])['timeline']
                self.assertEqual(timeline[0],{'kind':'NOT_YET_AN_ACTOR','start_clock':0,'end_clock':6})
                care=next(q for q in timeline if q.get('undergone_effect_kind')=='RECEIVED_CARE')
                self.assertIsNone(care['own_attempted_operation'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
