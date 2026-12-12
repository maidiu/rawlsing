"""HA XLV: bounded synthetic first-reader ancestry court, NOT native life.

Vocal qualification is stubbed to isolate the cultural branch. Existing world,
bodily, actor-policy and admission rules are not replaced. Actual lived regression
and compatibility on current C remain incumbent receiving obligations.
"""
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from copy import deepcopy
from um_sorok_organism.types import stable_id
from um_sorok_organism.cultural_mediation import (
    _reference_ancestry, cultural_object_alternatives, ACQUIRED, SUSPENDED)
from um_sorok_organism.unintended_goods import possible_cross_object_significance


def fixture():
    aid, old, newer = 'b', 'x', 'y'
    demo = {'actor':aid,'object_ref':old,'event_ref':'d','experience_ref':'dx',
            'clock':1,'heard_source_actor':'a','received_public_sign_ref':'ds',
            'public_sound_actually_heard':True,'object_materially_present':True}
    demo['id']=stable_id('personally_heard_object_reference',
                         {'actor':aid,'event':'d','cue':'ds','object':old})
    enc={'actor':aid,'event_ref':'i','experience_ref':'ix','material_object_ref':old,
         'perceived_cue_ref':'is','personally_attempted_operation':'INSPECT'}
    enc['id']=stable_id('object_experience',{'actor':aid,'event':'i','cue':'is','object':old})
    rec={'actor':aid,'object_ref':old,'particular_speaker_ref':'a',
         'source_demonstration_ref':demo['id'],'source_investigation_ref':'is',
         'source_event_refs':['d','i'],'origin_clock':2,'location':'home','status':ACQUIRED}
    rec['id']=stable_id('situated_public_object_reference',
            {'actor':aid,'demonstration':demo['id'],'investigation':'i','object':old})
    a={'id':aid,'cultural_reference_practices':[rec],'cultural_demonstrations':[demo],
       'object_encounters':[enc,{'id':'fixture:current','actor':aid,'event_ref':'n',
          'experience_ref':'nx','material_object_ref':newer,'perceived_cue_ref':'ns',
          'personally_attempted_operation':'INSPECT'}],
       'evidence_paths':[{'event':'d','experience_ref':'dx','received_cue_refs':['ds']},
          {'event':'i','experience_ref':'ix','received_cue_refs':['is']},
          {'event':'unrelated','experience_ref':'u','received_cue_refs':['u']}],
       'lived_genesis_episodes':[{'actor':aid,'event_ref':'i','experience_ref':'ix',
          'personally_perceived_sign_sources':[{'cue_ref':'is','kind':'performed_inspect',
                                               'source_actor':aid}]}],
       'possible_ends':[]}
    exp={'actor':aid,'clock':5,'participated':True,'status':'PERFORMED',
         'own_action':'INSPECT','ref':'nx','own_practical_selection':{
         'status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','world_request':{
         'operation':'INSPECT','material_object_ref':newer}},
         'perceived_cues':[{'id':'ns','kind':'performed_inspect','source_actor':aid,
                            'material_object_ref':newer}]}
    return a, exp


class CulturalFirstReaderAncestry(unittest.TestCase):
    def test_exact_source_cuts_and_independent_current_qualification(self):
        cases={'intact':(1,1,1),'demo_cut':(0,0,0),'inspect_cut':(0,0,0),
               'demo_path_cut':(0,0,0),'inspect_path_cut':(0,0,0),
               'episode_cut':(0,0,0),'unrelated_cut':(1,1,1),
               'forged_id':(0,0,0),'suspended':(1,0,0),
               'wrong_speaker':(0,0,0),'no_current_receipt':(1,0,1)}
        access=SimpleNamespace(cues=[{'kind':'material_object_present',
                                      'material_object_ref':'x'}],location='home')
        vocal={'vocal_coordination_practice_ref':'fixture:valid-vocal',
               'source_event_refs':['v1','v2'],'source_aggregate_refs':['v-dose']}
        for mode,expected in cases.items():
            with self.subTest(mode=mode):
                a,e=fixture()
                if mode=='demo_cut':a['cultural_demonstrations']=[]
                if mode=='inspect_cut':a['object_encounters'].pop(0)
                if mode=='demo_path_cut':a['evidence_paths'].pop(0)
                if mode=='inspect_path_cut':a['evidence_paths'].pop(1)
                if mode=='episode_cut':a['lived_genesis_episodes']=[]
                if mode=='unrelated_cut':a['evidence_paths'].pop(2)
                if mode=='forged_id':a['cultural_reference_practices'][0]['id']='forged'
                if mode=='suspended':a['cultural_reference_practices'][0]['status']=SUSPENDED
                if mode=='wrong_speaker':a['cultural_demonstrations'][0]['heard_source_actor']='c'
                if mode=='no_current_receipt':e['perceived_cues']=[]
                before=deepcopy((a,e)); c=SimpleNamespace(**a,actor='b',clock=5)
                with patch('um_sorok_organism.cultural_mediation.ordinary_expressive_opportunity',
                           return_value=vocal):
                    actual=(int(bool(_reference_ancestry(a,'b',a['cultural_reference_practices'][0]['id'],5))),
                            len(possible_cross_object_significance(a,e,'n')),
                            len(cultural_object_alternatives(c,access,{'action':'SPEAK'})))
                self.assertEqual(actual,expected)
                self.assertEqual((a,e),before)


if __name__=='__main__':unittest.main()
