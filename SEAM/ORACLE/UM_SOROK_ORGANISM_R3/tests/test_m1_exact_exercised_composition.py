"""Component discriminators for common plural exercised ancestry.

The offer and earlier owner readers are controlled here, not native life.
The same carrier and admission-source/standing predicates execute.
"""
from copy import deepcopy
import unittest
from unittest.mock import patch
from modern_generation_port_r28 import bind_exact_exercised_ingredients
from um_sorok_organism.historical_formation import (
    _exact_exercised_ingredient_map, _exact_exercised_ingredient_rows,
    _exact_composition_receiving, _world_exact_composition_receiving, _world_exact_composition_receiving_ref,
    _exact_composition_standing, qualified_exercised_composition_world_refs,
    _world_exact_received_other_occurrences)
from um_sorok_organism.types import digest


class ExactExercisedComposition(unittest.TestCase):
    def setUp(self):
        self.refs=['surface','rhythm']
        self.rows=[{'source_form_ref':f,'prior_episode_ref':p,'actual_use_ref':u,
            'actual_use_occurrence_ref':'occ-'+u,'actual_receiving_occurrence_ref':'receiving','exercised_operation':op,
            'actual_use_kind':'EXPLICIT_PROJECT_FREE_FORM_EXERCISE',
            'optional_historical_ingredient_not_current_permission_or_self_account':True}
            for f,p,u,op in [('surface','e1','u1','ORIENT'),('rhythm','e2','u2','SING')]]
        self.forms={f:{'id':f,'actor':'a','historical_formation':{'event':'origin-'+f}} for f in self.refs}
        self.packet={'actor':{'id':'a'},'experience':{'own_action':'REST','location':'home',
            'own_practical_selection':{'selected_project_refs':[]}},
            'actor_forms':self.forms,'historically_exercised_formation_sources':self.rows}
        self.c={'kind':'ADD_FORM','form':{'id':'quiet','enables':['REST'],'scope':{'locations':['home']},
            'tendencies':[{'action':'REST','polarity':'APPROACH'},{'action':'REST','polarity':'WITHHOLD'}]},
            'formation_basis':{'experience_ref':'x3','cue_refs':['rest']}}
        self.v={'additional_ingredient_matches':[{'source_form_ref':'rhythm','actual_use_ref':'u2'}]}
        self.ep={'id':'e3','event_ref':'ev3','experience_ref':'x3','actor':'a','clock':9,
            'location':'home','actor_felt_attempt':'REST','selected_project_refs':[],
            'selected_addressed_party_ref':None,'received_sign_refs':['rest'],
            'personally_perceived_sign_sources':[{'kind':'performed_rest','source_actor':'a','cue_ref':'rest'}]}
        self.path={'event':'ev3','experience_ref':'x3','received_cue_refs':['rest']}
        self.actor={'id':'a','forms':self.forms,'evidence_paths':[self.path]}
        self.uses=[{'id':u,'source_form_ref':f,'episode_ref':p,'event_ref':'ev-'+p,
            'operation':op,'as_of_clock':9,'location':'home'} for f,p,u,op in
            [('surface','e1','u1','ORIENT'),('rhythm','e2','u2','SING')]]
        patcher=patch('um_sorok_organism.historical_formation._receiving_exercise',return_value=self.ep)
        self.mock=patcher.start();self.addCleanup(patcher.stop)
        self.f={'event':'ev3','experience_ref':'x3','received_signs':[{'ref':'rest'}],
            'source_form_refs':self.refs,'exercised_form_source_refs':self.refs,
            'exact_exercised_form_use_refs':{'surface':'u1','rhythm':'u2'},
            'exact_exercised_world_occurrence_refs':{'surface':'occ-u1','rhythm':'occ-u2'},
            'exercised_formation_uses':self.uses,'prior_episodes':[{'ref':'e1'},{'ref':'e2'}],
            'retained_prior_episode_dependency':True,'retained_current_receipt_dependency':True,
            'qualified_operations':['REST']}
        self.f['exact_exercised_formation_receiving_receipt']=_exact_composition_receiving(self.actor,self.f)
        self.world={'public_history':[{'primary_occurrence_cue_ref':'rest','actor':'a','clock':9,
                                        'action':'REST','status':'PERFORMED'}]}
        self.f['exact_receiving_world_occurrence_ref']=_world_exact_composition_receiving_ref(
            self.world,self.actor,self.f,self.f['exact_exercised_formation_receiving_receipt'])
    def bind(self):
        return bind_exact_exercised_ingredients(self.c,self.rows[0],self.v,self.packet)
    def test_common_carrier_exact_plural_and_opposed_tendencies(self):
        out=self.bind();self.assertIsNotNone(out)
        self.assertEqual(out['formation_basis']['exact_exercised_form_use_refs'],{'surface':'u1','rhythm':'u2'})
        self.assertEqual(out['formation_basis']['prior_episode_refs'],['e1','e2'])
        self.assertEqual(out['form']['tendencies'],self.c['form']['tendencies'])
        self.assertEqual(len(out['source_links']),2)
        self.assertNotIn('exact_exercised_form_use_refs',self.c['formation_basis'])
    def test_no_fallback_when_named_source_missing_or_ambiguous(self):
        self.v['additional_ingredient_matches'][0]['actual_use_ref']='forged'
        self.assertIsNone(self.bind())
        self.v['additional_ingredient_matches'][0]['actual_use_ref']='u2'
        self.rows.append(deepcopy(self.rows[1]))
        self.assertIsNone(self.bind())
    def test_foreign_source_or_imported_means_refused(self):
        self.forms['rhythm']['actor']='b';self.assertIsNone(self.bind())
        self.forms['rhythm']['actor']='a'
        self.c['form']['enables']=['SING'];self.assertIsNone(self.bind())
    def test_exact_material_ingredient_not_legacy_single_offer(self):
        self.rows[0]['requires_exact_ingredient_binding']=True
        self.assertIsNone(bind_exact_exercised_ingredients(self.c,self.rows[0],{},self.packet))
        self.assertIsNotNone(self.bind())
    def test_exact_native_reader_does_not_substitute_latest(self):
        b=self.f;later={**self.uses[0],'id':'later'}
        with patch('um_sorok_organism.historical_formation._formation_ingredients',
                   side_effect=lambda a,f,*args,**kw: [later,self.uses[0]] if f['id']=='surface' else [self.uses[1]]):
            self.assertEqual(_exact_exercised_ingredient_rows(self.actor,b,self.ep,['e1','e2']),self.uses)
            self.assertIsNone(_exact_exercised_ingredient_rows(self.actor,b,self.ep,['e1','e2','unused']))
        with patch('um_sorok_organism.historical_formation._formation_ingredients',
                   side_effect=lambda a,f,*args,**kw: [later] if f['id']=='surface' else [self.uses[1]]):
            self.assertIsNone(_exact_exercised_ingredient_rows(self.actor,b,self.ep,['e1','e2']))
    def test_receiving_world_and_historical_projection_both_required(self):
        receipt=self.f['exact_exercised_formation_receiving_receipt']
        self.assertTrue(_world_exact_composition_receiving(self.world,self.actor,self.f,receipt))
        self.assertTrue(_exact_composition_standing(self.actor,self.f))
        self.actor['qualified_exercised_composition_world_refs']=[]
        self.assertFalse(_exact_composition_standing(self.actor,self.f))
        self.actor['qualified_exercised_composition_world_refs']=[digest(self.f)]
        self.assertTrue(_exact_composition_standing(self.actor,self.f))
        self.world['public_history'][0]['status']='BLOCKED'
        self.assertFalse(_world_exact_composition_receiving(self.world,self.actor,self.f,receipt))
    def test_each_source_independently_required_no_sibling_retirement(self):
        self.actor['forms']['quiet']={'id':'quiet','historical_formation':self.f}
        with patch('um_sorok_organism.historical_formation.historical_form_standing',return_value=True), \
             patch('um_sorok_organism.historical_formation.qualified_exercised_occurrence',side_effect=lambda w,a,u: {'id':'occ-'+u['id']}) as q:
            self.assertEqual(qualified_exercised_composition_world_refs(self.world,self.actor),[digest(self.f)])
            q.side_effect=lambda w,a,u: None if u['id']=='u2' else {'id':'occ-'+u['id']}
            self.assertEqual(qualified_exercised_composition_world_refs(self.world,self.actor),[])
            self.assertIn('surface',self.actor['forms']);self.assertIn('rhythm',self.actor['forms'])
    def test_exact_claims_must_be_distinct_and_exhaustive(self):
        self.assertEqual(_exact_exercised_ingredient_map(self.f),{'surface':'u1','rhythm':'u2'})
        self.f['exact_exercised_form_use_refs']['rhythm']='u1'
        self.assertIsNone(_exact_exercised_ingredient_map(self.f))
        self.assertFalse(_exact_composition_standing(self.actor,self.f))

    def test_exact_single_is_the_same_route_and_tendency_only(self):
        self.v['additional_ingredient_matches']=[]
        self.c['form']['enables']=[]
        out=self.bind();self.assertIsNotNone(out)
        self.assertEqual(out['formation_basis']['exact_exercised_form_use_refs'],{'surface':'u1'})
        self.assertEqual(out['form']['enables'],[])
        self.assertEqual(len(out['form']['tendencies']),2)
    def test_same_germinal_carrier_constructs_opposed_local_relations(self):
        self.c['form']['enables']=[];self.c['form']['tendencies']=[]
        self.v['ingredient_relations']=[{'source_form_ref':'surface','relation':'SUPPORTS'},
                                         {'source_form_ref':'rhythm','relation':'INHIBITS'}]
        out=self.bind();self.assertIsNotNone(out)
        self.assertEqual(out['source_links'],[{**q,'direction':'FROM_NEW_FORM'} for q in self.v['ingredient_relations']])
        self.v['ingredient_relations'][1]['source_form_ref']='unreceived'
        self.assertIsNone(self.bind())
    def test_same_status_but_changed_actual_world_occurrence_refused(self):
        r=self.f['exact_exercised_formation_receiving_receipt']
        self.world['public_history'][0]['outcome']='different material effect'
        self.assertFalse(_world_exact_composition_receiving(self.world,self.actor,self.f,r))
        self.world['public_history'][0].pop('outcome')
        self.assertTrue(_world_exact_composition_receiving(self.world,self.actor,self.f,r))
        self.rows[1]['actual_receiving_occurrence_ref']='different-receiving'
        self.assertIsNone(self.bind())

    def test_independent_other_world_receipt_is_constitutive_if_selected(self):
        self.ep['received_sign_refs'].append('other-song')
        self.ep['personally_perceived_sign_sources'].append(
            {'cue_ref':'other-song','source_actor':'b','kind':'performed_sing'})
        self.path['received_cue_refs'].append('other-song')
        self.f['received_signs'].append({'ref':'other-song'})
        self.world['cues']=[{'id':'other-song','source_actor':'b','kind':'performed_sing','clock':8}]
        self.world['public_history'].append({'primary_occurrence_cue_ref':'other-song','actor':'b',
            'clock':8,'action':'SING','status':'PERFORMED'})
        receiving=_exact_composition_receiving(self.actor,self.f)
        self.f['exact_exercised_formation_receiving_receipt']=receiving
        self.f['exact_receiving_world_occurrence_ref']=_world_exact_composition_receiving_ref(self.world,self.actor,self.f,receiving)
        self.assertFalse(_world_exact_composition_receiving(self.world,self.actor,self.f,receiving))
        claims=_world_exact_received_other_occurrences(self.world,self.actor,self.f)
        self.assertEqual(set(claims),{'other-song'})
        self.f['exact_received_other_occurrence_refs']=claims
        self.assertTrue(_exact_composition_standing(self.actor,self.f))
        self.assertTrue(_world_exact_composition_receiving(self.world,self.actor,self.f,receiving))
        self.world['public_history'][-1]['actor']='c'
        self.assertFalse(_world_exact_composition_receiving(self.world,self.actor,self.f,receiving))
        self.f['received_signs'].pop()
        self.f.pop('exact_received_other_occurrence_refs')
        self.assertTrue(_world_exact_composition_receiving(self.world,self.actor,self.f,receiving))
    def test_carrier_only_binds_selected_independent_occurrences(self):
        for q in self.rows:q['available_received_other_occurrence_refs']={'song':'other-occ','look':'other-look'}
        self.c['formation_basis']['cue_refs'].append('song')
        out=self.bind();self.assertIsNotNone(out)
        self.assertEqual(out['formation_basis']['exact_received_other_occurrence_refs'],{'song':'other-occ'})
        self.rows[1]['available_received_other_occurrence_refs']={'song':'forged'}
        self.assertIsNone(self.bind())
