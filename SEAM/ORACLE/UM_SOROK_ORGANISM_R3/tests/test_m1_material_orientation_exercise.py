"""Exact option selection and historical material orientation exercise.
Controlled component court, not a native household life. The historical
form and modal world-owner standing are mocked only at their ports.
"""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.types import stable_id
from um_sorok_organism.ambient_sensory import orientation_alternatives
from um_sorok_organism.historical_formation import (
    annotate_project_free_formation_exercises,project_free_formation_source_rows,
    qualified_exercised_occurrence,project_free_exercise_option_basis)
from um_sorok_organism.operative_witness import freeze_operative_witness
from um_sorok_organism.modality_history import SURFACE_FIELD,SOUND_FIELD
from um_sorok_organism.slow_recurrence import possible_symbolic_participations
from types import SimpleNamespace

class MaterialOrientationExercise(unittest.TestCase):
    def setUp(self):
        self.aid='nadia';self.clock=4;self.feature='ambient_feature_example'
        self.sign='own-orientation';self.fid='exploratory'
        self.form={'id':self.fid,'actor':self.aid,'kind':'PRACTICE','origin':['earlier'],
                   'enables':['ORIENT'],'historical_formation':{'event':'earlier','qualified_operations':['ORIENT']}}
        self.actor={'id':self.aid,'forms':{self.fid:self.form}}
        self.cue={'kind':'ambient_feature_present','ambient_feature_ref':self.feature,
                  'id':stable_id('ambient_access',{'actor':self.aid,'clock':self.clock,'feature':self.feature}),
                  'ambient_quality':'blue face','modality':'visual','ordinary_surface_object_ref':'tile'}
        self.situated={'actor':self.aid,'clock':self.clock,'recruited':[self.form],'accessible_cues':[self.cue]}
        self.alt=orientation_alternatives(SimpleNamespace(actor=self.aid,clock=self.clock),
            SimpleNamespace(actor=self.aid,world_clock=self.clock,cues=[self.cue]))[0]
        self.options=[{'action':'ORIENT','basis':[self.fid],'practical_alternatives':[self.alt]}]
    def nominate(self):
        annotate_project_free_formation_exercises(self.actor,self.situated,self.options,'home')
        return self.alt['historical_form_exercise_choices'][0]
    def freeze(self,row):
        return freeze_operative_witness(self.aid,self.clock,self.options,'ORIENT',
            {'task':'actor_attempt','practical_option_id':self.alt['option_id'],'historical_form_exercise_ref':row['id']},
            'CONTROLLED_COMPONENT',[])
    def history(self):
        row=self.nominate();w=self.freeze(row)
        ev='own-event';ex='own-experience';clock=self.clock+1
        ep={'actor':self.aid,'id':stable_id('personally_lived_genesis_episode',{'actor':self.aid,'event':ev,'experience':ex}),
            'clock':clock,'event_ref':ev,'experience_ref':ex,'location':'home','actor_felt_attempt':'ORIENT',
            'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','selected_project_refs':[],
            'selected_practical_option_ref':self.alt['option_id'],'received_sign_refs':[self.sign],
            'personally_perceived_sign_sources':[{'source_actor':self.aid,'kind':'performed_orient','cue_ref':self.sign}]}
        modal={'actor':self.aid,'event':ev,'experience_ref':ex,'clock':clock,'location':'home',
               'ambient_feature_ref':self.feature,'received_sign_ref':self.sign,'modality':'visual',
               'ordinary_surface_object_ref':'tile','ordinary_surface_features':{'color':'blue'},
               'ambient_quality':'blue face','not_recognition_or_object_history_known':True}
        modal['id']=stable_id('received_oriented_material_surface',modal)
        path={'event':ev,'experience_ref':ex,'own_action':'ORIENT','selected_project_refs':[],
              'practical_option_ref':self.alt['option_id'],'received_cue_refs':[self.sign],
              'pre_world_operative_policy_witness_analytic_only':w,SURFACE_FIELD:modal}
        part={'actor':self.aid,'event_ref':ev,'experience_ref':ex,'own_attempted_operation':'ORIENT',
              'own_status':'PERFORMED','received_cue_refs':[self.sign]}
        self.actor.update(evidence_paths=[path],lived_genesis_episodes=[ep],participation_history=[part])
        return path,ep,part,modal
    def read(self,allow=True):
        return project_free_formation_source_rows(self.actor,self.form,'home',6,
            allow_material_orientation=allow)
    def test_particular_issued_feature_and_form_are_frozen(self):
        q=self.nominate();w=self.freeze(q)
        self.assertEqual(w['historical_form_exercise'],q)
        self.assertEqual(q['ambient_orientation_feature_ref'],self.feature)
        self.assertEqual(q['ambient_orientation_access_ref'],self.cue['id'])
        self.assertEqual(w['recruited_ground_refs_at_choice'],[self.fid])
    def test_wrong_feature_foreign_option_or_dormant_form_not_nominated(self):
        for key,value in [('ambient_feature_ref','ambient_feature_other'),('actor','other'),
                          ('as_of_clock',3),('option_id','invented')]:
            alt={**self.alt,key:value}
            self.assertIsNone(project_free_exercise_option_basis(alt,self.aid,self.clock,'ORIENT'))
        self.situated['recruited']=[]
        annotate_project_free_formation_exercises(self.actor,self.situated,self.options,'home')
        self.assertNotIn('historical_form_exercise_choices',self.alt)
    def test_plain_ambient_or_retargeted_option_not_elected(self):
        self.cue.pop('ordinary_surface_object_ref')
        annotate_project_free_formation_exercises(self.actor,self.situated,self.options,'home')
        self.assertNotIn('historical_form_exercise_choices',self.alt)
        self.cue['material_sound_cue_ref']='sound';q=self.nominate()
        self.alt['world_request']['material_object_ref']='ambient_feature_other'
        with self.assertRaisesRegex(ValueError,'OPERATIVE_UNISSUED_PROJECT_FREE_FORM_EXERCISE'):
            self.freeze(q)
    def test_exact_receipt_and_independent_performance_and_consumer_opt_in(self):
        path,ep,part,modal=self.history()
        with patch('um_sorok_organism.historical_formation.performed_episode',return_value=True):
            q,=self.read()
            self.assertEqual(q['material_orientation_receipt']['receipt_ref'],modal['id'])
            self.assertEqual([],self.read(False))
            for key,value in [('selection_source','RESEARCH_REQUESTED'),('selected_practical_option_ref','wrong')]:
                old=ep[key];ep[key]=value;self.assertEqual([],self.read());ep[key]=old
            part['own_status']='BLOCKED';self.assertEqual([],self.read());part['own_status']='PERFORMED'
            path.pop(SURFACE_FIELD);self.assertEqual([],self.read())
    def test_world_modal_reader_mandatory_and_object_cannot_change(self):
        path,ep,part,modal=self.history()
        world={'public_history':[{'actor':self.aid,'clock':5,'action':'ORIENT','status':'PERFORMED',
                                 'primary_occurrence_cue_ref':self.sign,'object_ref':self.feature}]}
        actual={'receipt_ref':modal['id'],'received_sign_ref':self.sign}
        with patch('um_sorok_organism.historical_formation.performed_episode',return_value=True), \
             patch('um_sorok_organism.historical_formation.historical_form_standing',return_value=True), \
             patch('um_sorok_organism.modality_history.qualified_oriented_material_surface',return_value=actual) as m:
            q,=self.read()
            self.assertIsNotNone(qualified_exercised_occurrence(world,self.actor,q))
            m.return_value=None
            self.assertIsNone(qualified_exercised_occurrence(world,self.actor,q))
            m.return_value=actual;world['public_history'][0]['object_ref']='ambient_feature_other'
            self.assertIsNone(qualified_exercised_occurrence(world,self.actor,q))
    def test_generic_mediation_ingress_reaches_existing_consumer(self):
        f={'reconstitutive_current_witness':{'kind':'RECEIVED_OTHER_SIGN'},
           'received_signs':[{'kind':'performed_sing','source_actor':'mother','ref':'song'}],
           'reconstitutive_source_links':['relation'],'retained_prior_episode_dependency':True,
           'retained_current_receipt_dependency':True}
        a={'id':self.aid,'forms':{'m':{'historical_formation':f}}}
        e={'actor':self.aid,'status':'PERFORMED','participated':True,'ref':'x'}
        with patch('um_sorok_organism.slow_recurrence.symbolic_participation_sources',return_value=[{'id':'offer'}]) as r:
            self.assertEqual(possible_symbolic_participations(a,e,'event'),[{'id':'offer'}])
            r.assert_called_once_with(a,'event','x',arrivals=())
            e['participated']=False
            self.assertEqual(possible_symbolic_participations(a,e,'event'),[])
