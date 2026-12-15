"""One reciprocal history reader supplies both ordinary expressive possibilities."""
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch
import unittest
from test_ha_c_ordinary_vocal_source import two_sources
from um_sorok_organism.types import stable_id, GRADE
from um_sorok_organism.modality_history import FIELD, conserve_received_modalities
from um_sorok_organism.social_vocal_development import (
    _vocal_practice_view, _ordinary_turn_receipt, open_vocal_turn_standing,
    qualified_ordinary_vocal_ancestry, ordinary_expressive_opportunity,
    ordinary_vocal_self_exercise)


def life():
    a,t=two_sources();aid=a['id'];a.update(lived_genesis_episodes=[],participation_history=[],
        vocal_turn_experiences=[],vocal_coordination_practices=[],possible_ends=[])
    for index,clock,age,period,other in [(1,3,180,'period','mother'),(2,5,194,'later','father')]:
        event=f'turn:{index}';exp=f'exp:{index}';sign=f'sign:{index}';option=f'option:{index}'
        row={**t,'clock':clock,'age_days':age,'event_ref':event,'experience_ref':exp,
             'ordinary_preproject_vocal_basis_ref':period,'independently_responding_other_ref':other,
             'personally_received_response_sign_ref':sign,'childs_own_attempted_operation':'SIGNAL',
             'id':stable_id('social_vocal_turn',{'actor':aid,'event':event,'sign':sign,'other':other})}
        a['vocal_turn_experiences'].append(row)
        a['lived_genesis_episodes'].append({'actor':aid,'event_ref':event,'experience_ref':exp,
            'id':stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':exp}),
            'clock':clock,'location':'home','actor_felt_attempt':'SIGNAL',
            'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',
            'selected_addressed_party_ref':other,'selected_project_refs':[],
            'selected_practical_option_ref':option,'received_sign_refs':[sign],
            'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_signal','source_actor':aid}]})
        a['evidence_paths'].append({'event':event,'experience_ref':exp,'own_action':'SIGNAL',
            'practical_option_ref':option,'selected_project_refs':[],'received_cue_refs':[sign],
            'lived_affect_signs_analytic_only':[{'ref':sign,'kind':'performed_signal','source_actor':aid}]})
        conserve_received_modalities(a,{'actor':aid,'ref':exp,'perceived_cues':[{'id':sign,'modality':'auditory'}]},
                                      event,a['evidence_paths'][-1])
        a['participation_history'].append({'actor':aid,'event_ref':event,'experience_ref':exp,
            'id':stable_id('participation',{'actor':aid,'event':event,'experience':exp,'operation':'SIGNAL'}),
            'experienced_clock':clock,'own_attempted_operation':'SIGNAL','own_status':'PERFORMED',
            'own_selected_addressed_party_ref':other,'reciprocated_partner_actor_visible':other,
            'joint_participation_perceived':True,'received_cue_refs':[sign]})
    first,last=a['vocal_turn_experiences']
    a['vocal_coordination_practices']=[{'actor':aid,'source_route':t['source_route'],
        'id':stable_id('sourcequalified_vocal_coordination',{'actor':aid,'earlier':first['id'],'later':last['id']}),
        'origin_earlier_turn_ref':first['id'],'origin_later_turn_ref':last['id'],
        'origin_event':last['event_ref'],'earlier_source_other_ref':'mother','source_other_ref':'father',
        'ordinary_basis_refs':['period','later'],'grade':GRADE,
        'no_word_semantics_or_syntactic_mastery_claim':True,'not_independent_scientific_maturation_law':True,
        'expressive_capacity_before':.1,'expressive_capacity_after':.17,'sourcefree_capacity_increment':.07}]
    return a


def read(a,present=(),location='home',clock=6):
    c=SimpleNamespace(**a,actor=a['id'],body={'available':['SING','SPEAK']})
    access=SimpleNamespace(actor=a['id'],world_clock=clock,location=location,
                           cues=[{'kind':'coactor_present','source_actor':q} for q in present])
    return (qualified_ordinary_vocal_ancestry(a,location,clock),
            ordinary_expressive_opportunity(c,access),ordinary_vocal_self_exercise(c,access))


class ReciprocalVocalReceipt(unittest.TestCase):
    def test_shared_history_distinct_present_company(self):
        a=life();before=deepcopy(a)
        self.assertTrue(all(open_vocal_turn_standing(a,t) for t in a['vocal_turn_experiences']))
        rows,speech,sing=read(a,['mother']);self.assertEqual(len(rows),1)
        self.assertEqual((speech['action'],sing['action']),('SPEAK','SING'))
        self.assertEqual(speech['source_event_refs'],sing['source_event_refs'])
        self.assertIsNotNone(read(a,['father'])[1])
        self.assertIsNone(read(a,['unrelated'])[1]);self.assertIsNotNone(read(a,[])[2])
        self.assertEqual(read(a,[],location='away'),([],None,None))
        self.assertEqual(read(a,['mother'],clock=5),([],None,None))
        self.assertEqual(a,before)

    def test_each_receipt_source_cut_and_restoration(self):
        a=life();expected=read(a,['mother']);before=deepcopy(a)
        for index in (0,1):
            cuts=[('lived_genesis_episodes',index,'selection_source','REQUESTED_CONTROL'),
                  ('lived_genesis_episodes',index,'selected_addressed_party_ref','unrelated'),
                  ('lived_genesis_episodes',index,'received_sign_refs',[]),
                  ('lived_genesis_episodes',index,'personally_perceived_sign_sources',[]),
                  ('lived_genesis_episodes',index,'selected_project_refs',['other']),
                  ('lived_genesis_episodes',index,'id','forged'),
                  ('evidence_paths',index+1,'practical_option_ref','unissued'),
                  ('evidence_paths',index+1,'received_cue_refs',[]),
                  ('evidence_paths',index+1,FIELD,None),
                  ('evidence_paths',index+1,'lived_affect_signs_analytic_only',[]),
                  ('participation_history',index,'own_status','PARTIAL'),
                  ('participation_history',index,'joint_participation_perceived',False),
                  ('participation_history',index,'reciprocated_partner_actor_visible','unrelated'),
                  ('participation_history',index,'received_cue_refs',[])]
            for collection,i,k,v in cuts:
                z=deepcopy(a);z[collection][i][k]=v
                self.assertIsNone(_ordinary_turn_receipt(z,z['vocal_turn_experiences'][index]),(collection,k))
                self.assertEqual(read(z,['mother']),([],None,None),(collection,k))
                self.assertEqual(read(a,['mother']),expected)
        for collection,index in [('lived_genesis_episodes',0),('evidence_paths',1),
                                 ('participation_history',0),('vocal_coordination_practices',0)]:
            z=deepcopy(a);z[collection].append(deepcopy(z[collection][index]))
            self.assertEqual(read(z,['mother']),([],None,None),collection)
        self.assertEqual(a,before)

    def test_exact_auditory_sign_and_bounded_acquisition(self):
        a=life();before=deepcopy(a)
        for field,value in [('grade','UNKNOWN'),('expressive_capacity_after',.18),
                            ('sourcefree_capacity_increment',.071),('expressive_capacity_before',True),
                            ('no_word_semantics_or_syntactic_mastery_claim',False),
                            ('not_independent_scientific_maturation_law',False)]:
            z=deepcopy(a);z['vocal_coordination_practices'][0][field]=value
            self.assertEqual(read(z,['mother']),([],None,None),field)
        z=deepcopy(a);p=z['evidence_paths'][1];turn=z['vocal_turn_experiences'][0]
        p.pop(FIELD);p['received_cue_refs'].append('unrelated-sound')
        conserve_received_modalities(z,{'actor':z['id'],'ref':turn['experience_ref'],
            'perceived_cues':[{'id':turn['personally_received_response_sign_ref'],'modality':'visual'},
                              {'id':'unrelated-sound','modality':'auditory'}]},turn['event_ref'],p)
        self.assertEqual(read(z,['mother']),([],None,None))
        z=deepcopy(a);second=deepcopy(z['vocal_coordination_practices'][0]);second['id']='other-acquisition'
        z['vocal_coordination_practices'].append(second)
        self.assertEqual(read(z,['mother']),([],None,None))
        self.assertEqual(a,before)

    def test_world_source_and_acquisition_identity_are_separate(self):
        a=life();before=deepcopy(a)
        with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness',return_value={'ref':'settled'}):
            self.assertEqual(read(_vocal_practice_view(a,{}),['mother']),read(a,['mother']))
        with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness',side_effect=lambda w,x,r:{'ref':r} if r=='later' else None):
            self.assertEqual(read(_vocal_practice_view(a,{}),['mother']),([],None,None))
        z=deepcopy(a);z['vocal_coordination_practices'][0]['id']='forged'
        self.assertEqual(read(z,['mother']),([],None,None));self.assertEqual(a,before)


if __name__=='__main__':unittest.main()
