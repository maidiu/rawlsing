"""Existing HB comparison witness to HA private-integration ingredient projection."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import historical_formation as hf


def state():
    pair={'id':'pair','kind':'COMPARED_FORM_EXERCISES','form_ref':'practice','comparison_ref':'rec',
          'uses':[{'id':'u1','event_ref':'earlier','episode_ref':'e1','location':'home','operation':'REST',
                   'as_of_clock':8,'semantic_substance_at_choice':{'content':'mutual provision','kind':'PRACTICAL','not_a_conscious_self_account':True}},
                  {'id':'u2','event_ref':'later','episode_ref':'e2','location':'work','operation':'REST','as_of_clock':8}]}
    f={'id':'new','historical_formation':{'event':'compare','private_comparison_ref':'rec',
        'compared_formed_exercise_ref':'pair','reconstitutive_target_witnesses':[pair]}}
    a={'forms':{'new':f,'unrelated':{'id':'unrelated','historical_formation':{'event':'compare'}}}}
    q={'id':'ha-use','comparison_event_ref':'compare','comparison_ref':'rec','receiving':{'operation':'PRACTICE'}}
    return a,q


class PrivateIntegrationBridge(unittest.TestCase):
    def test_both_exact_uses_and_unknown_preserved(self):
        a,q=state();before=deepcopy((a,q))
        with patch.object(hf,'historical_form_standing_reader',return_value=lambda f:True):
            out=hf.enrich_private_integration_comparison_sources(a,[q])[0]
        row=out['prior_comparison_reconstitution_forms'][0]
        self.assertEqual(out['id'],q['id']);self.assertEqual(row['source_form_ref'],'new')
        self.assertEqual([u['id'] for u in row['actual_exercises']],['u1','u2'])
        self.assertEqual(row['actual_exercises'][0]['semantic_substance_at_exercise']['content'],'mutual provision')
        self.assertEqual(row['actual_exercises'][1]['semantic_substance_at_exercise_status'],'UNRECORDED_LEGACY_USE')
        self.assertEqual((a,q),before)

    def test_only_actual_standing_matching_prior_relation(self):
        for cut in ('noform','wrongcomparison','wrongpair','wrongkind','loststanding'):
            a,q=state();f=a['forms']['new'];b=f['historical_formation']
            if cut=='noform':a['forms'].pop('new')
            if cut=='wrongcomparison':b['private_comparison_ref']='different'
            if cut=='wrongpair':b['compared_formed_exercise_ref']='other'
            if cut=='wrongkind':b['reconstitutive_target_witnesses'][0]['kind']='OTHER'
            with patch.object(hf,'historical_form_standing_reader',return_value=lambda f:cut!='loststanding'):
                self.assertEqual(hf.enrich_private_integration_comparison_sources(a,[q]),[q],cut)

    def test_only_selected_source_projects_after_receiving_formation(self):
        a,q=state();self.assertEqual(hf._prior_comparison_pair_ancestry(a,q,[]),[])
        self.assertEqual(hf._prior_comparison_pair_ancestry(a,q,['unrelated']),[])
        self.assertEqual(len(hf._prior_comparison_pair_ancestry(a,q,['new'])),1)
        a['forms']['new']['historical_formation']['reconstitutive_target_witnesses'][0]['uses'][0]['semantic_substance_at_choice']['content']='x'*600
        row=hf._prior_comparison_pair_ancestry(a,q,['new'])[0]['actual_exercises'][0]
        self.assertEqual(len(row['semantic_substance_at_exercise']['content']),512);self.assertTrue(row['meaning_excerpt'])


if __name__=='__main__':unittest.main()
