"""Project-free semantic-use receipt contrasts, with constructed settlement rows."""
import unittest
from copy import deepcopy
from um_sorok_organism.historical_formation import (
    annotate_project_free_formation_exercises, project_free_formation_source_rows)
from um_sorok_organism.types import stable_id


def fixture(content='practice as mutual care', legacy=False):
    f={'id':'f','actor':'a','kind':'PRACTICAL','content':content,'origin':['genesis'],
       'enables':['PRACTICE'],'historical_formation':{'event':'genesis','qualified_operations':['PRACTICE']}}
    a={'id':'a','forms':{'f':f},'evidence_paths':[],'participation_history':[],'lived_genesis_episodes':[]}
    opt=stable_id('practical_option',{'actor':'a','clock':4,'action':'PRACTICE','project_ref':None})
    alt={'actor':'a','as_of_clock':4,'operation':'PRACTICE','project_id':None,
         'binding_status':'UNATTRIBUTED_OPERATION','grounds_status':'EXPLORATORY_OR_UNRESOLVED_PROJECT_END',
         'world_request':{'operation':'PRACTICE','addressed_party_ref':None,'material_object_ref':None},'option_id':opt}
    opts=[{'action':'PRACTICE','basis':['f'],'practical_alternatives':[alt]}]
    situated={'actor':'a','clock':4,'recruited':[deepcopy(f)]}
    annotate_project_free_formation_exercises(a,situated,opts,'workshop')
    q=deepcopy(alt['historical_form_exercise_choices'][0])
    if legacy:
        q.pop('semantic_substance_at_choice',None)
        q['id']=stable_id('project_free_formation_exercise',{k:v for k,v in q.items() if k!='id'})
    w={'policy_path':'SEMANTIC_EXPLICIT_PROJECT_FREE_FORM_EXERCISE_NOT_CAUSAL_PROOF',
       'actor':'a','as_of_clock':4,'chosen_operation':'PRACTICE','selected_project_refs':[],
       'recruited_ground_refs_at_choice':['f'],'affected_option_refs':[opt],
       'other_coexisting_currents_not_overwritten':True,'not_actor_self_knowledge':True,
       'not_objective_world_cause':True,'historical_form_exercise':q}
    ep={'id':stable_id('personally_lived_genesis_episode',{'actor':'a','event':'use','experience':'x'}),
        'event_ref':'use','experience_ref':'x','actor':'a','clock':5,'location':'workshop',
        'actor_felt_attempt':'PRACTICE','selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',
        'selected_project_refs':[],'selected_practical_option_ref':opt,'received_sign_refs':['s'],
        'personally_perceived_sign_sources':[{'source_actor':'a','kind':'performed_practice','cue_ref':'s'}]}
    a['lived_genesis_episodes'].append(ep)
    a['evidence_paths'].append({'event':'use','experience_ref':'x','selected_project_refs':[],
        'own_action':'PRACTICE','practical_option_ref':opt,'received_cue_refs':['s'],
        'pre_world_operative_policy_witness_analytic_only':w})
    a['participation_history'].append({'actor':'a','event_ref':'use','experience_ref':'x',
        'own_attempted_operation':'PRACTICE','own_status':'PERFORMED','received_cue_refs':['s']})
    return a,q


def read(a):return project_free_formation_source_rows(a,a['forms']['f'],'workshop',8)


class ProjectFreeSubstance(unittest.TestCase):
    def test_meaning_at_use_not_current_reconstruction(self):
        a,q=fixture();before=deepcopy(a);u=read(a)[0]
        self.assertEqual(u['semantic_substance_at_choice']['content'],'practice as mutual care')
        self.assertEqual(u['semantic_substance_at_choice'],q['semantic_substance_at_choice'])
        self.assertEqual(a,before)
        a['forms']['f']['content']='practice as solitary achievement'
        self.assertEqual(read(a),[u])
        b,_=fixture('practice as solitary achievement')
        self.assertNotEqual(read(b)[0]['id'],u['id'])
        self.assertNotEqual(read(b)[0]['semantic_substance_at_choice'],u['semantic_substance_at_choice'])

    def test_historical_substitution_and_restoration(self):
        a,q=fixture();u=read(a)[0];original=deepcopy(q)
        q['semantic_substance_at_choice']['content']='different retained meaning'
        self.assertEqual(read(a),[])
        q['id']=stable_id('project_free_formation_exercise',{k:v for k,v in q.items() if k!='id'})
        self.assertNotEqual(read(a)[0]['id'],u['id'])
        self.assertNotIn(u,read(a))
        q.clear();q.update(original);self.assertEqual(read(a),[u])

    def test_invalid_semantic_shape_even_with_recomputed_id(self):
        for bad in (None,{}, {'content':'','kind':'PRACTICAL','not_a_conscious_self_account':True},
                    {'content':'meaning','kind':'PRACTICAL','not_a_conscious_self_account':False}):
            a,q=fixture();q['semantic_substance_at_choice']=bad
            q['id']=stable_id('project_free_formation_exercise',{k:v for k,v in q.items() if k!='id'})
            self.assertEqual(read(a),[])

    def test_legacy_no_invented_meaning(self):
        a,q=fixture(legacy=True);u=read(a)[0]
        self.assertNotIn('semantic_substance_at_choice',u)
        a['forms']['f']['content']='later meaning';self.assertEqual(read(a),[u])

    def test_no_elected_or_performed_use_no_ingredient(self):
        for cut in ('election','performed','sign','location','source','duplicate'):
            a,q=fixture();u=read(a)[0]
            if cut=='election':a['evidence_paths'][0].pop('pre_world_operative_policy_witness_analytic_only')
            if cut=='performed':a['participation_history'][0]['own_status']='BLOCKED'
            if cut=='sign':a['evidence_paths'][0]['received_cue_refs']=[]
            if cut=='location':a['lived_genesis_episodes'][0]['location']='home'
            if cut=='source':a['forms']['f']['historical_formation']['event']='different'
            if cut=='duplicate':a['evidence_paths'].append(deepcopy(a['evidence_paths'][0]))
            self.assertEqual(read(a),[],cut)
            self.assertEqual(u['source_form_ref'],'f')


if __name__=='__main__':unittest.main()
