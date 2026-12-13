"""Actor-local receipt source tests; synthetic witnesses, not world execution."""
from copy import deepcopy
import unittest
from um_sorok_organism.types import stable_id
from um_sorok_organism.modality_history import conserve_received_modalities
from um_sorok_organism.material_investments import (
    retain_personal_object_encounter,possible_material_play_end_bases,material_play_end_standing)


class MaterialPlayOrigin(unittest.TestCase):
    def witness(self):
        a={'id':'a','evidence_paths':[],'object_encounters':[],
           'participation_history':[],'lived_genesis_episodes':[]}
        def event(ev,ex,source,face,own):
            cue={'id':'cue:'+ev,'source_actor':source,'kind':'performed_turn_object',
                 'material_object_ref':'tile','modality':'visual',
                 'ordinary_object_act_ref':'act:'+ev,'material_surface_features':{'hue':face}}
            exp={'actor':'a','ref':ex,'perceived_cues':[cue],
                 'felt_enactment':{'attempted_operation':'TURN_OBJECT'} if own else None}
            path={'event':ev,'experience_ref':ex,'received_cue_refs':[cue['id']],
                  'lived_affect_signs_analytic_only':[{'ref':cue['id'],
                  'kind':cue['kind'],'source_actor':source}]}
            a['evidence_paths'].append(path)
            conserve_received_modalities(a,exp,ev,path)
            retain_personal_object_encounter(a,exp,ev)
            if own:
                a['participation_history'].append({'id':stable_id('participation',{
                    'actor':'a','event':ev,'experience':ex,'operation':'TURN_OBJECT'}),
                    'actor':'a','event_ref':ev,'experience_ref':ex,'experienced_clock':5,
                    'own_attempted_operation':'TURN_OBJECT','own_status':'PERFORMED',
                    'received_cue_refs':[cue['id']]})
                a['lived_genesis_episodes'].append({'id':stable_id('personally_lived_genesis_episode',{
                    'actor':'a','event':ev,'experience':ex}),
                    'actor':'a','event_ref':ev,'experience_ref':ex,'clock':5,
                    'actor_felt_attempt':'TURN_OBJECT','unfinished_own_activity':False,
                    'received_sign_refs':[cue['id']]})
            return exp
        event('own','ex:own','a','blue',True)
        exp=event('other','ex:other','b','red',False)
        return a,exp

    def test_witnessing_without_fabricated_own_participation(self):
        a,exp=self.witness();bases=possible_material_play_end_bases(a,exp,'other')
        self.assertEqual(len(bases),1);b=bases[0]
        self.assertEqual(b['other_as_received'],'b')
        self.assertEqual(len(a['lived_genesis_episodes']),1)
        end={'origin_material_object_ref':'tile','origin_event':'other',
             'experience_ref':'ex:other','actor_perceived_cue_ref':'cue:other',
             'possible_means':['TURN_OBJECT'],'material_play_end_basis':b}
        self.assertTrue(material_play_end_standing(a,end))
        for key in ('object_encounters','evidence_paths','participation_history','lived_genesis_episodes'):
            with self.subTest(key=key):
                cut=deepcopy(a);cut[key]=[]
                self.assertFalse(material_play_end_standing(cut,end))
        for mode in ('origin','means','basis','duplicate'):
            with self.subTest(mode=mode):
                bad=deepcopy(end);owner=deepcopy(a)
                if mode=='origin':bad['actor_perceived_cue_ref']='cue:own'
                elif mode=='means':bad['possible_means']=['REPAIR']
                elif mode=='basis':bad['material_play_end_basis']['other_as_received']='c'
                else:owner['object_encounters'].append(deepcopy(owner['object_encounters'][0]))
                self.assertFalse(material_play_end_standing(owner,bad))

    def test_no_prior_own_performance_or_same_variation(self):
        a,exp=self.witness()
        for key in ('own_status','received_cue_refs'):
            cut=deepcopy(a);cut['participation_history'][0][key]='BLOCKED' if key=='own_status' else []
            self.assertFalse(possible_material_play_end_bases(cut,exp,'other'))
        a['object_encounters'][-1]['received_material_variation']['surface']={'hue':'blue'}
        self.assertFalse(possible_material_play_end_bases(a,exp,'other'))
