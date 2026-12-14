"""Constructed receipts; no claim of native settlement or actual symbolic appropriation."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import historical_formation as hf
from test_hb_lxvii_acquisition_ingredients import scenario, receipt


def freeze(a,clock):
    return hf.freeze_formation_courses(a,{'clock':clock,'candidate_actions':[{'action':'WORK',
        'project_courses':[{'project_id':'job','recruitment_basis':['FORM_LINK:skill']}]}]})[0]


def signs(a,i,ref,kind,source,tags):
    p=a['evidence_paths'][i];e=a['lived_genesis_episodes'][i]
    p['received_cue_refs'].append(ref);e['received_sign_refs'].append(ref)
    p['lived_affect_signs_analytic_only'].append({'ref':ref,'kind':kind,'source_actor':source,'tags':tags})
    e['personally_perceived_sign_sources'].append({'cue_ref':ref,'kind':kind,'source_actor':source})


def offers(a,x):
    with patch.object(hf,'historical_form_standing_reader',return_value=lambda f:True),patch.object(hf,'_receiving_exercise',return_value=None),patch.object(hf,'_formation_ingredients',side_effect=lambda owner,form,location,clock,**kw:hf.exercised_formation_source_rows(owner,form,location,clock)):
        return hf.possible_exercised_formation_sources(a,x,'new')


class ExerciseSubstance(unittest.TestCase):
    def test_context_is_not_the_own_act_or_hidden_world(self):
        a,f,x=scenario()
        for p in a['evidence_paths']:p['lived_affect_signs_analytic_only'][0]['tags']=['work']
        signs(a,0,'payment-claim','spoken_receipt','employer',['unpaid'])
        signs(a,1,'payment-release','received_payment','employer',['released'])
        signs(a,2,'different-release','received_payment','employer',['released'])
        before=deepcopy(a);qs=offers(a,x)
        self.assertEqual(len(qs),2)
        self.assertEqual({tuple(q['historical_ingredient']['exercise_anchor_sign_refs']) for q in qs},{('s2',),('s4',)})
        self.assertEqual({s['kind'] for q in qs for s in q['historical_ingredient']['exercise_received_signs']},{'performed_work','spoken_receipt','received_payment'})
        self.assertNotIn('secret',str(qs));self.assertEqual(a,before)
        a['evidence_paths'][0]['lived_affect_signs_analytic_only'][-1]['source_actor']='unreceived'
        u=hf.exercised_formation_source_rows(a,f,'shop',6)[-1]
        self.assertEqual([q['ref'] for q in hf._exercise_received_features(a,u)],['s2'])

    def test_as_of_semantic_substance_not_current_content(self):
        a,f,x=scenario()
        for i,label in enumerate(('I can make things for others','This is how I earn a living','This is how I earn a living')):
            f['content']=label
            a['evidence_paths'][i]['pre_event_formed_course_sources_analytic_only']=[freeze(a,i+1)]
            a['evidence_paths'][i]['lived_affect_signs_analytic_only'][0]['tags']=['work']
        f['content']='A later meaning';qs=offers(a,x)
        self.assertEqual([q['meaning_hypothesis'] for q in qs],['This is how I earn a living','I can make things for others'])
        self.assertTrue(all('semantic_substance_at_exercise' in q['historical_ingredient'] for q in qs))
        u=hf.exercised_formation_source_rows(a,f,'shop',6)[-1];r=receipt(a,u)
        self.assertTrue(hf.exercised_formation_uses_standing(a,r))
        f['content']='A still later meaning';self.assertTrue(hf.exercised_formation_uses_standing(a,r))
        a['evidence_paths'][0]['pre_event_formed_course_sources_analytic_only'][0]['semantic_substance_at_choice']['content']='Replacement'
        self.assertFalse(hf.exercised_formation_uses_standing(a,r))

    def test_context_cut_distinct_from_skill_and_exercise(self):
        a,f,x=scenario();signs(a,0,'help','performed_help','colleague',['mutual provision'])
        old=hf.exercised_formation_source_rows(a,f,'shop',6)[-1];r=receipt(a,old);before=deepcopy(a)
        self.assertTrue(hf.exercised_formation_uses_standing(a,r))
        a['evidence_paths'][0]['lived_affect_signs_analytic_only'][-1]['tags']=['different']
        self.assertIn(old,hf.exercised_formation_source_rows(a,f,'shop',6))
        self.assertFalse(hf.exercised_formation_uses_standing(a,r));self.assertEqual(a['forms'],before['forms'])
        self.assertTrue(hf.exercised_formation_uses_standing(before,r))

    def test_legacy_not_reconstructed_and_malformed_witness_refused(self):
        a,f,x=scenario();u=hf.exercised_formation_source_rows(a,f,'shop',6)[-1]
        i=hf._exercise_ingredient_offer(a,f,u)
        self.assertEqual(i['semantic_substance_at_exercise_status'],'UNRECORDED_LEGACY_USE')
        self.assertNotIn('semantic_substance_at_exercise',i)
        w=freeze(a,1);w['semantic_substance_at_choice']['not_a_conscious_self_account']=False
        a['evidence_paths'][0]['pre_event_formed_course_sources_analytic_only']=[w]
        self.assertEqual(len(hf.exercised_formation_source_rows(a,f,'shop',6)),2)
        self.assertEqual(len(a['forms']),1)


if __name__=='__main__':unittest.main()
