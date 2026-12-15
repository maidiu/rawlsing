"""World-qualified ordinary vocal end, trial and subsequent takeup component court."""
from copy import deepcopy
from unittest.mock import patch
import unittest
from test_ha_ci_vocal_receipt import life
from um_sorok_organism.types import stable_id
from um_sorok_organism.psychic_genesis import (
    possible_contrast_end, admit_contrast_end, ordinary_productive_vocal_end_standing,
    possible_productive_vocal_takeups)
from um_sorok_organism.prospective_horizon import record_possible_end_trial
from um_sorok_organism.social_vocal_development import _vocal_practice_view


def solo(actor,clock,trial=None):
    aid=actor['id'];event=f'solo:{clock}';exp=f'solo-exp:{clock}';sign=f'solo-sign:{clock}'
    option=f'solo-option:{clock}';trial_ref=trial['trial_id'] if trial else None
    actor['lived_genesis_episodes'].append({'actor':aid,'event_ref':event,'experience_ref':exp,
        'id':stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':exp}),
        'clock':clock,'location':'home','actor_felt_attempt':'SING',
        'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',
        'selected_project_refs':[],'selected_practical_option_ref':option,
        'selected_possible_end_trial_ref':trial_ref,'received_sign_refs':[sign],
        'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_sing','source_actor':aid}]})
    actor['evidence_paths'].append({'event':event,'experience_ref':exp,'own_action':'SING',
        'practical_option_ref':option,'selected_project_refs':[],
        'provisional_end_trial_ref_analytic_only':trial_ref,'received_cue_refs':[sign],
        'lived_affect_signs_analytic_only':[{'ref':sign,'kind':'performed_sing','source_actor':aid,'tags':['sing']}]})
    actor['participation_history'].append({'actor':aid,'event_ref':event,'experience_ref':exp,
        'own_attempted_operation':'SING','own_status':'PERFORMED','experienced_clock':clock})
    selection={'actor':aid,'status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','selected_project_refs':[],
        'option_id':option,'world_request':{'operation':'SING','addressed_party_ref':None,'material_object_ref':None}}
    if trial:selection['possible_end_trial']=trial
    return event,{'actor':aid,'ref':exp,'clock':clock,'location':'home','own_action':'SING',
        'status':'PERFORMED','participated':True,'felt_enactment':{'attempted_operation':'SING'},
        'own_practical_selection':selection,'perceived_cues':[{'id':sign,'kind':'performed_sing',
        'source_actor':aid,'tags':['sing']}]}


def settlement(world,actor,ref):
    return {'ref':ref} if ref in world['settled'] else None


class VocalWorldLifecycle(unittest.TestCase):
    def test_world_cut_at_offer_admission_trial_and_takeup(self):
        a=life();world={'settled':['period','later']};cut={'settled':['later']}
        event,experience=solo(a,6);before=deepcopy(a)
        with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness',side_effect=settlement):
            proposal,=possible_contrast_end(a,experience,event,world=world)
            self.assertEqual(possible_contrast_end(a,experience,event,world=cut),[])
            with self.assertRaisesRegex(ValueError,'GENESIS_NO_DISTINCT_LIVED_CONTRAST'):
                admit_contrast_end(a,experience,event,proposal,world=cut)
            self.assertEqual(a,before)
            admit_contrast_end(a,experience,event,proposal,world=world)
            end,=a['possible_ends'];self.assertEqual(end['source_event_refs'],['turn:1','turn:2',event])
            self.assertEqual(end['status'],'POSSIBLE_NOT_ACQUIRED_MOTIVE')
            self.assertTrue(ordinary_productive_vocal_end_standing(_vocal_practice_view(a,world),end,7))
            self.assertFalse(ordinary_productive_vocal_end_standing(_vocal_practice_view(a,cut),end,7))
            trial={'actor':a['id'],'possible_end_ref':end['id'],'operation':'SING',
                   'origin_event':end['origin_event'],'trial_id':'selected-trial'}
            tev,tex=solo(a,7,trial);req={'kind':'RECORD_POSSIBLE_END_TRIAL','trial':trial}
            before=deepcopy(a)
            with self.assertRaisesRegex(ValueError,'ORDINARY_VOCAL_END_TRIAL_UNQUALIFIED_HISTORY'):
                record_possible_end_trial(a,tex,tev,req,world=cut)
            self.assertEqual(a,before)
            record_possible_end_trial(a,tex,tev,req,world=world)
            lev,lex=solo(a,8);before=deepcopy(a)
            takeup,=possible_productive_vocal_takeups(a,lex,lev,world=world)
            self.assertEqual(takeup['productive_vocal_takeup_basis']['source_event_refs'],
                             ['turn:1','turn:2',event,tev,lev])
            for altered in ({'settled':['period']},{'settled':['later']},{'settled':[]}):
                self.assertEqual(possible_productive_vocal_takeups(a,lex,lev,world=altered),[])
                self.assertEqual(possible_productive_vocal_takeups(a,lex,lev,world=world),[takeup])
            self.assertEqual(a,before)

    def test_nonformation_and_legacy_local_read_conserved(self):
        a=life();event,experience=solo(a,6);before=deepcopy(a)
        with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness',side_effect=settlement):
            self.assertEqual(possible_contrast_end(a,experience,event,world={'settled':['period','later']}),
                             possible_contrast_end(a,experience,event))
            self.assertEqual(possible_productive_vocal_takeups(a,experience,event,world={'settled':['period','later']}),[])
        self.assertEqual(a,before);self.assertEqual(a['possible_ends'],[])


if __name__=='__main__':unittest.main()
