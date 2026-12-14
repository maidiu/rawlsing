"""Actual incumbent exercise reader and new formation offer/standing functions.
Controlled actor records, standing/receiving ports; not a native life settlement.
"""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import historical_formation as hf


def scenario():
    b={'actor':'a','event':'origin','activity_refs':['job'],'qualified_operations':['WORK'],
       'received_signs':[{'ref':'acq','kind':'demonstration','source_actor':'teacher','tags':['craft']}],
       'source_form_refs':['learning']}
    f={'id':'skill','actor':'a','origin':['origin'],'content':'Making useful things','enables':['WORK'],'historical_formation':b}
    link={'source':'skill','target':'job','relation':'RECRUITS_ACTIVITY','evidence':deepcopy(b)}
    p={'id':'job','means':['WORK'],'operational_history':[],'lived_attempt_history':[]}
    a={'id':'a','forms':{'skill':f},'activity_links':[link],'projects':[p],
       'lived_genesis_episodes':[],'evidence_paths':[],'participation_history':[]}
    purpose='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
    for i,label in ((2,'unpaid'),(3,'released'),(4,'released')):
        ev='ev'+str(i);ex='ex'+str(i);sign='s'+str(i);option='option'+str(i)
        cue={'ref':sign,'kind':'performed_work','source_actor':'a','tags':['work',label]}
        e={'id':hf.stable_id('personally_lived_genesis_episode',{'actor':'a','event':ev,'experience':ex}),
           'actor':'a','event_ref':ev,'experience_ref':ex,'clock':i,'location':'shop','actor_felt_attempt':'WORK',
           'selected_project_refs':['job'],'selected_practical_option_ref':option,
           'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','received_sign_refs':[sign],
           'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_work','source_actor':'a'}]}
        a['lived_genesis_episodes'].append(e)
        a['evidence_paths'].append({'event':ev,'experience_ref':ex,'own_action':'WORK','selected_project_refs':['job'],
            'practical_option_ref':option,'purpose_status':purpose,'received_cue_refs':[sign],
            'lived_affect_signs_analytic_only':[cue,{'ref':'not-received','kind':'private','source_actor':'other','tags':['secret']}],
            'pre_event_formed_course_sources_analytic_only':[{'actor':'a','source_form_ref':'skill','project_ref':'job','operation':'WORK',
                'formation_digest':hf.digest(b),'link_digest':hf.digest(link),'at_choice_clock':i-1,'not_policy_reason_or_self_knowledge':True}]})
        a['participation_history'].append({'actor':'a','event_ref':ev,'experience_ref':ex,'own_attempted_operation':'WORK','own_status':'PERFORMED'})
        p['operational_history'].append({'event':ev,'project':'job','operation':'WORK','performed_status':'PERFORMED',
                                         'selected_at_actor_attempt':True,'intent_attribution':purpose})
        p['lived_attempt_history'].append({'event':ev,'project':'job','attempted_operation':'WORK','felt':'SOMATIC_ATTEMPT_ONLY',
                                            'accessible_cue_refs':[sign]})
    a['lived_genesis_episodes'].append({'actor':'a','event_ref':'new','experience_ref':'new-ex','clock':6,'location':'shop'})
    x={'actor':'a','ref':'new-ex','clock':6,'location':'shop','status':'PERFORMED','participated':True,'own_practical_selection':True}
    return a,f,x


def receipt(a,use):
    prior=[{'ref':use['episode_ref'],'event':use['event_ref'],'experience_ref':use['experience_ref']}]
    return {'event':'new','experience_ref':'new-ex','source_form_refs':['skill'],'exercised_form_source_refs':['skill'],
            'exercised_formation_uses':[deepcopy(use)],'selected_exercised_formation_use_refs':{'skill':use['id']},
            'prior_episodes':prior,'retained_prior_episode_dependency':True,
            'explicit_prior_episode_witnesses':hf._explicit_prior_witnesses(a,prior,retain_participation=True)}


class AcquisitionIngredients(unittest.TestCase):
    def offers(self,a,x):
        with patch.object(hf,'historical_form_standing_reader',return_value=lambda f:True),patch.object(hf,'_receiving_exercise',return_value=None),patch.object(hf,'_formation_ingredients',side_effect=lambda owner,form,location,clock,**kw:hf.exercised_formation_source_rows(owner,form,location,clock)):
            return hf.possible_exercised_formation_sources(a,x,'new')

    def test_same_skill_distinct_actual_receipt_not_event_count(self):
        a,f,x=scenario();before=deepcopy(a);rows=hf.exercised_formation_source_rows(a,f,'shop',6)
        self.assertEqual([u['event_ref'] for u in rows],['ev4','ev3','ev2'])
        offers=self.offers(a,x);self.assertEqual(len(offers),2)
        self.assertEqual([q['historical_ingredient']['exercise_use_ref'] for q in offers],[rows[0]['id'],rows[2]['id']])
        self.assertEqual([q['historical_ingredient']['exercise_received_signs'][0]['tags'][-1] for q in offers],['released','unpaid'])
        for q in offers:
            self.assertEqual(q['meaning_hypothesis'],f['content'])
            self.assertEqual(q['historical_ingredient']['acquisition_received_signs'],f['historical_formation']['received_signs'])
            self.assertNotIn('secret',str(q))
        self.assertEqual(a,before)
        a['evidence_paths'][0]['lived_affect_signs_analytic_only'][0]['tags']=['released','work']
        self.assertEqual(len(self.offers(a,x)),1)

    def test_explicit_older_use_and_standing_no_replacement(self):
        a,f,x=scenario();rows=hf.exercised_formation_source_rows(a,f,'shop',6)
        self.assertEqual(hf._select_formation_use(rows),rows[0]);self.assertEqual(hf._select_formation_use(rows,rows[-1]['id']),rows[-1])
        self.assertIsNone(hf._select_formation_use(rows,'forged'));self.assertIsNone(hf._select_formation_use(rows+[rows[-1]],rows[-1]['id']))
        old=receipt(a,rows[-1]);recent=receipt(a,rows[0]);self.assertTrue(hf.exercised_formation_uses_standing(a,old));self.assertTrue(hf.exercised_formation_uses_standing(a,recent))
        before=deepcopy(a);a['evidence_paths'][0]['lived_affect_signs_analytic_only'][0]['tags']=['released','work']
        self.assertFalse(hf.exercised_formation_uses_standing(a,old));self.assertTrue(hf.exercised_formation_uses_standing(a,recent));self.assertEqual(a['forms'],before['forms'])
        self.assertTrue(hf.exercised_formation_uses_standing(before,old))
        wrong=deepcopy(old);wrong['selected_exercised_formation_use_refs']['skill']=rows[0]['id'];self.assertFalse(hf.exercised_formation_uses_standing(before,wrong))
        wrong=deepcopy(old);wrong.pop('retained_prior_episode_dependency');self.assertFalse(hf.exercised_formation_uses_standing(before,wrong))

    def test_source_cut_block_and_foreign_sign(self):
        a,f,x=scenario();old=hf.exercised_formation_source_rows(a,f,'shop',6)[-1];b=receipt(a,old)
        for field in ('pre_event_formed_course_sources_analytic_only','received_cue_refs','lived_affect_signs_analytic_only'):
            bad=deepcopy(a);bad['evidence_paths'][0].pop(field);self.assertFalse(hf.exercised_formation_uses_standing(bad,b),field)
        bad=deepcopy(a);bad['participation_history'][0]['own_status']='BLOCKED';self.assertFalse(hf.exercised_formation_uses_standing(bad,b));self.assertEqual(len(self.offers(bad,x)),1)
        bad=deepcopy(a);bad['evidence_paths'][0]['lived_affect_signs_analytic_only'][0]['source_actor']='other';self.assertEqual(hf._exercise_received_features(bad,old),[])
        bad=deepcopy(a);bad['evidence_paths'].append(deepcopy(bad['evidence_paths'][0]));self.assertEqual(hf._exercise_received_features(bad,old),[])
        self.assertTrue(hf.exercised_formation_uses_standing(a,b))

    def test_bounded_offer_no_forced_semantic_difference(self):
        l=[{'id':i} for i in range(10)];c=[{'id':20,'source_location':'home'}];v=[{'id':30},{'id':31}]
        self.assertEqual(hf._bounded_formation_ingredient_offers(l,[],[]),l[:8]);r=hf._bounded_formation_ingredient_offers(l,c,v)
        self.assertEqual(len(r),8);self.assertIn(c[0],r);self.assertTrue(all(q in r for q in v))
        a,f,x=scenario();self.assertEqual(self.offers(a,{**x,'status':'BLOCKED'}),[])
        self.assertEqual(self.offers(a,{**x,'own_practical_selection':False}),[])
        self.assertEqual(len(a['forms']),1)


if __name__=='__main__':unittest.main()
