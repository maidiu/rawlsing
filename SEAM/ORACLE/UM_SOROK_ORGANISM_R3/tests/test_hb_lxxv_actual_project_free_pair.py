"""HA LXXXIV receipt fixture adapted to the single HB exact-pair contract."""
from copy import deepcopy
from unittest.mock import patch
import unittest
from um_sorok_organism import historical_formation as hf
from um_sorok_organism import reflective_regulation as rr
from test_ha_lxxxii_private_integration import scenario


def pair_scenario():
    a=scenario();f={'id':'power','actor':'a','origin':['acquisition'],'content':'present meaning',
        'historical_formation':{'event':'acquisition','qualified_operations':['PRACTICE']}}
    a['forms']={'power':f}
    for i,site,meaning in ((1,'home','for company'),(2,'shop','alone')):
        event='origin'+str(i);ex='x-'+event;sign='s-'+event;clock=i+1;op='PRACTICE'
        opt=hf.stable_id('practical_option',{'actor':'a','clock':clock-1,'action':op,'project_ref':None})
        use={'actor':'a','as_of_clock':clock-1,'location':site,'operation':op,'option_ref':opt,
            'source_form_ref':'power','source_form_origin':['acquisition'],'formation_digest':hf.digest(f['historical_formation']),
            'not_a_causal_self_explanation':True,'semantic_substance_at_choice':{'content':meaning,'kind':'MEDIATOR','not_a_conscious_self_account':True}}
        path={'event':event,'experience_ref':ex,'own_action':op,'selected_project_refs':[],'practical_option_ref':opt,
            'received_cue_refs':[sign],'lived_affect_signs_analytic_only':[{'ref':sign,'kind':'performed_practice','source_actor':'a','tags':[meaning]}],
            'pre_world_operative_policy_witness_analytic_only':{'actor':'a','as_of_clock':clock-1,'chosen_operation':op,
                'policy_path':'SEMANTIC_EXPLICIT_PROJECT_FREE_FORM_EXERCISE_NOT_CAUSAL_PROOF','selected_project_refs':[],
                'recruited_ground_refs_at_choice':['power'],'affected_option_refs':[opt],
                'other_coexisting_currents_not_overwritten':True,'not_actor_self_knowledge':True,'not_objective_world_cause':True,
                'historical_form_exercise':{'id':hf.stable_id('project_free_formation_exercise',use),**use}}}
        ep={'id':hf.stable_id('personally_lived_genesis_episode',{'actor':'a','event':event,'experience':ex}),
            'actor':'a','event_ref':event,'experience_ref':ex,'clock':clock,'location':site,'actor_felt_attempt':op,
            'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','selected_project_refs':[],
            'selected_practical_option_ref':opt,'received_sign_refs':[sign],
            'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_practice','source_actor':'a'}]}
        a['lived_genesis_episodes'].append(ep);a['evidence_paths'].append(path)
        a['participation_history'].append({'actor':'a','event_ref':event,'experience_ref':ex,'own_attempted_operation':op,
            'own_status':'PERFORMED','received_cue_refs':[sign]})
    return a


def read(a):
    r=a['memories'][0]['private_rehearsals'][0]
    return hf.possible_compared_formed_exercises(a,{'actor':'a','status':'PERFORMED','location':'home','ref':'x-private'},'private',r)


class ActualProjectFreePair(unittest.TestCase):
    def setUp(self):
        for module,name,fn in ((rr,'private_comparison_standing',lambda a,aid,r:not r.get('cut_origin')),
            (hf,'historical_form_standing_reader',lambda a:lambda f:True),
            (hf,'exercised_formation_source_rows',lambda *a,**kw:[])):
            p=patch.object(module,name,side_effect=fn);p.start();self.addCleanup(p.stop)

    def test_actual_receipt_readers_and_historical_substance(self):
        a=pair_scenario();before=deepcopy(a);q=read(a);self.assertEqual(len(q),1);row=q[0]
        self.assertEqual(row['source_form_ref'],'power')
        self.assertEqual([u['location'] for u in row['actual_exercises']],['home','shop'])
        self.assertEqual([u['semantic_substance_at_choice']['content'] for u in row['actual_exercises']],['for company','alone'])
        self.assertEqual(a,before)
        a['forms']['power']['content']='changed now';self.assertEqual(read(a),q)
        for cut in (lambda z:z['participation_history'][0].update(own_status='BLOCKED'),
            lambda z:z['participation_history'][2].update(own_status='BLOCKED'),lambda z:z['participation_history'][3].update(own_status='BLOCKED'),
            lambda z:z['evidence_paths'][2].pop('pre_world_operative_policy_witness_analytic_only'),
            lambda z:z['evidence_paths'][3].update(received_cue_refs=[]),
            lambda z:z['lived_genesis_episodes'][0].update(selection_source='REQUESTED_CONTROL'),
            lambda z:z['lived_genesis_episodes'][2].update(selection_source='REQUESTED_CONTROL'),
            lambda z:z['lived_genesis_episodes'][3].update(selected_practical_option_ref='wrong'),
            lambda z:z['forms']['power'].update(actor='b'),
            lambda z:z['memories'][0]['private_rehearsals'][0].update(cut_origin=True),
            lambda z:z['memories'][0]['private_rehearsals'][0].update(realization_mode='LEGACY'),
            lambda z:z['lived_genesis_episodes'].append(deepcopy(z['lived_genesis_episodes'][2]))):
            z=deepcopy(a);cut(z);self.assertEqual(read(z),[]);self.assertEqual(read(a),q)

    def test_legacy_no_invented_as_of_meaning(self):
        a=pair_scenario();q=read(a)[0]
        use=a['evidence_paths'][2]['pre_world_operative_policy_witness_analytic_only']['historical_form_exercise']
        use.pop('semantic_substance_at_choice');use['id']=hf.stable_id('project_free_formation_exercise',{k:v for k,v in use.items() if k!='id'})
        r=read(a)[0];self.assertNotEqual(r['basis_ref'],q['basis_ref'])
        self.assertNotIn('semantic_substance_at_choice',r['actual_exercises'][0])


if __name__=='__main__':unittest.main()
