"""Exact current preproject projection with controlled settlement port."""
from copy import deepcopy
from unittest.mock import patch
import unittest
from um_sorok_organism.mediated_efficacy import projected_preproject_practice


def fixture():
    exercise={'id':'exercise','actor':'nadia','operation':'SIGNAL','encounter_location':'home',
              'attempt_status_analyst_receipt':'PERFORMED','felt_attempt':True,
              'participation_configuration':'NO_PERCEIVED_JOINT_PARTICIPATION',
              'actor_selected_preproject_exercise':True,'event_clock':1,'event_ref':'event',
              'experience_ref':'experience','preproject_option_ref':'option'}
    path={'event':'event','experience_ref':'experience','own_action':'SIGNAL','practical_option_ref':'option'}
    practice={'id':'period','actor':'nadia','operation':'SIGNAL','location':'home','start_clock':1,
              'preproject_exercise_ref':'exercise','anchor_actual_event_ref':'event',
              'anchor_actual_experience_ref':'experience'}
    return {'id':'nadia','role':'child','power_exercises':[exercise],'evidence_paths':[path],
            'practice_exposures':[practice,{'id':'unrelated','operation':'REPAIR'}]}


class PreprojectProjection(unittest.TestCase):
    def test_two_independent_sources_and_no_history_mutation(self):
        a=fixture();before=deepcopy(a)
        with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness',return_value={'period_ref':'p'}) as read:
            self.assertEqual(projected_preproject_practice({},a),{'rows':a['practice_exposures'],'qualified_refs':['period']})
            read.assert_called_once_with({},a,'period')
        with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness',return_value=None):
            self.assertEqual(projected_preproject_practice({},a),{'rows':[a['practice_exposures'][1]],'qualified_refs':[]})
        self.assertEqual(a,before)

    def test_actor_anchor_cuts_do_not_reach_world_port(self):
        a=fixture()
        for key,value in [('actor_selected_preproject_exercise',False),('attempt_status_analyst_receipt','PARTIAL'),('event_clock',2),('encounter_location','away'),('actor','other')]:
            q=deepcopy(a);q['power_exercises'][0][key]=value
            with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness') as read:
                self.assertEqual(projected_preproject_practice({},q)['qualified_refs'],[]);read.assert_not_called()
        for key,value in [('anchor_actual_event_ref','forged'),('anchor_actual_experience_ref','forged'),('id',None)]:
            q=deepcopy(a);q['practice_exposures'][0][key]=value
            with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness') as read:
                self.assertEqual(projected_preproject_practice({},q)['qualified_refs'],[]);read.assert_not_called()
        q=deepcopy(a);q['practice_exposures'].append(deepcopy(q['practice_exposures'][0]))
        with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness') as read:
            self.assertEqual(projected_preproject_practice({},q)['qualified_refs'],[]);read.assert_not_called()
        q=deepcopy(a);q['evidence_paths']=[]
        with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness') as read:
            self.assertEqual(projected_preproject_practice({},q)['qualified_refs'],[]);read.assert_not_called()

    def test_adult_and_other_practice_conserved(self):
        a=fixture();a['role']='adult'
        with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness') as read:
            self.assertEqual(projected_preproject_practice({},a),{'rows':a['practice_exposures'],'qualified_refs':[]});read.assert_not_called()


if __name__=='__main__':unittest.main()
