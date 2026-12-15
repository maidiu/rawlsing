"""Same-operation formation requires two actual, distinct elected uses."""
from copy import deepcopy
import unittest
from um_sorok_organism.types import stable_id,digest
from um_sorok_organism.historical_formation import (
    _formation_ingredients,_project_free_receiving_basis,_explicit_prior_witnesses,
    _explicit_current_witness,exercised_formation_uses_standing,
    project_free_formation_source_rows)


def history():
    form={'id':'pause','actor':'a','kind':'PRACTICE','content':'Quiet.','origin':['origin'],
          'historical_formation':{'event':'origin','qualified_operations':['REST']}}
    a={'id':'a','forms':{'pause':form},'lived_genesis_episodes':[],
       'evidence_paths':[],'participation_history':[]}
    for ev,clock,loc,op in [('away',2,'elsewhere','REST'),('earlier',3,'home','REST'),('later',5,'home','REST')]:
        ex='ex-'+ev;sign='sign-'+ev
        opt=stable_id('practical_option',{'actor':'a','clock':clock-1,'action':op,'project_ref':None})
        b={'actor':'a','as_of_clock':clock-1,'location':loc,'operation':op,'option_ref':opt,
           'source_form_ref':'pause','source_form_origin':['origin'],'formation_digest':digest(form['historical_formation']),
           'not_a_causal_self_explanation':True,'semantic_substance_at_choice':{'content':'Quiet.','kind':'PRACTICE','not_a_conscious_self_account':True}}
        use={'id':stable_id('project_free_formation_exercise',b),**b}
        a['evidence_paths'].append({'event':ev,'experience_ref':ex,'own_action':op,'selected_project_refs':[],
            'practical_option_ref':opt,'received_cue_refs':[sign],
            'pre_world_operative_policy_witness_analytic_only':{'historical_form_exercise':use,
                'policy_path':'SEMANTIC_EXPLICIT_PROJECT_FREE_FORM_EXERCISE_NOT_CAUSAL_PROOF',
                'actor':'a','as_of_clock':clock-1,'chosen_operation':op,'selected_project_refs':[],
                'recruited_ground_refs_at_choice':['pause'],'affected_option_refs':[opt],
                'other_coexisting_currents_not_overwritten':True,'not_actor_self_knowledge':True,'not_objective_world_cause':True}})
        a['participation_history'].append({'actor':'a','event_ref':ev,'experience_ref':ex,
            'own_attempted_operation':op,'own_status':'PERFORMED','received_cue_refs':[sign]})
        a['lived_genesis_episodes'].append({'id':stable_id('personally_lived_genesis_episode',{'actor':'a','event':ev,'experience':ex}),
            'actor':'a','event_ref':ev,'experience_ref':ex,'clock':clock,'location':loc,'actor_felt_attempt':op,
            'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','selected_project_refs':[],
            'selected_practical_option_ref':opt,'received_sign_refs':[sign],
            'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_rest','source_actor':'a'}]})
    return a


def offered(a,op='REST',event='later'):
    return _formation_ingredients(a,a['forms']['pause'],'home',5,cross=True,
            receiving_operation=op,receiving_event=event)


def descendant(a):
    prior,=offered(a)
    f={'event':'later','experience_ref':'ex-later','received_signs':[{'ref':'sign-later'}],
       'source_form_refs':['pause'],'exercised_form_source_refs':['pause'],'exercised_formation_uses':[prior],
       'selected_exercised_formation_use_refs':{'pause':prior['id']},
       'prior_episodes':[{'ref':prior['episode_ref'],'event':'earlier','experience_ref':'ex-earlier'}],
       'qualified_operations':['REST'],'activity_refs':[],
       'retained_prior_episode_dependency':True,'retained_current_receipt_dependency':True}
    f['explicit_prior_episode_witnesses']=_explicit_prior_witnesses(a,f['prior_episodes'],retain_participation=True)
    f['explicit_current_receipt_witness']=_explicit_current_witness(a,f)
    f['project_free_formation_receiving_receipt']=_project_free_receiving_basis(a,f,[prior])
    return f


class RepeatedFormation(unittest.TestCase):
    def test_two_uses_not_same_operation_alone(self):
        a=history();before=deepcopy(a)
        self.assertEqual([u['event_ref'] for u in offered(a)],['earlier'])
        self.assertEqual(offered(a,event=None),[])
        self.assertEqual(offered(a,event='not-this-event'),[])
        self.assertEqual([u['event_ref'] for u in offered(a,op='ORIENT')],['earlier','away'])
        self.assertEqual(a,before)
        f=descendant(a);prior=f['exercised_formation_uses'][0]
        current=f['project_free_formation_receiving_receipt']['repeated_operation_receipts'][prior['id']]
        self.assertEqual(current['event_ref'],'later');self.assertNotEqual(current['id'],prior['id'])
        self.assertEqual(current['semantic_substance_at_choice'],prior['semantic_substance_at_choice'])
        self.assertTrue(exercised_formation_uses_standing(a,f))

    def test_current_and_earlier_receipts_indispensable(self):
        a=history();f=descendant(a)
        for ev in ('earlier','later'):
            for field in ('election','settlement','sign','episode','path','external','foreign_site','addressed'):
                with self.subTest(event=ev,field=field):
                    cut=deepcopy(a)
                    p=next(q for q in cut['evidence_paths'] if q['event']==ev)
                    e=next(q for q in cut['lived_genesis_episodes'] if q['event_ref']==ev)
                    part=next(q for q in cut['participation_history'] if q['event_ref']==ev)
                    if field=='election':p['pre_world_operative_policy_witness_analytic_only'].pop('historical_form_exercise')
                    elif field=='settlement':part['own_status']='PARTIAL'
                    elif field=='sign':part['received_cue_refs']=[]
                    elif field=='episode':cut['lived_genesis_episodes'].remove(e)
                    elif field=='path':cut['evidence_paths'].remove(p)
                    elif field=='external':e['selection_source']='EXTERNAL_REQUEST'
                    elif field=='foreign_site':e['location']='elsewhere'
                    else:e['selected_addressed_party_ref']='other'
                    self.assertEqual(offered(cut),[])
                    self.assertFalse(exercised_formation_uses_standing(cut,f))
                    self.assertTrue(exercised_formation_uses_standing(a,f))
        for k in ('selected_exercised_formation_use_refs','retained_prior_episode_dependency',
                  'retained_current_receipt_dependency','explicit_current_receipt_witness'):
            cut=deepcopy(f);cut.pop(k);self.assertFalse(exercised_formation_uses_standing(a,cut),k)
        cut=deepcopy(f);cut['project_free_formation_receiving_receipt'].pop('repeated_operation_receipts')
        self.assertFalse(exercised_formation_uses_standing(a,cut))


if __name__=='__main__':unittest.main()
