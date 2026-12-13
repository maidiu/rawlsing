"""HB XXV: exact received-memory and material encounter join.

Controlled full investment ancestry, real received-event witness and sign
readers. Synthetic source-shaped fixture, not an independently lived history.
"""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.types import digest,stable_id
from um_sorok_organism.reflective_regulation import (
    _received_event_memory_witness,_historical_received_play_investment_object,
    received_play_reflection_sign)


def fixture():
    ev,ex,sign,obj='event','experience','sign','tile'
    s={'ref':sign,'kind':'performed_turn_object','source_actor':'b','tags':['play']}
    receipt={'actor':'a','event_ref':ev,'experience_ref':ex,'clock':12,'location':'home',
        'signs':[deepcopy(s)],'no_own_attempt_or_other_mind_inferred':True}
    path={'event':ev,'experience_ref':ex,'own_action':None,'purpose_status':'NO_ACTOR_AUTHORED_ATTEMPT',
        'practical_option_ref':None,'received_event_source_analytic_only':receipt,
        'received_cue_refs':[sign],'lived_affect_signs_analytic_only':[deepcopy(s)]}
    variation={'source_actor_as_received':'b','act_ref':'act','surface':{'mark':'blue'},
        'modality':'visual','not_own_act_or_other_motive_inferred':True}
    q={'id':stable_id('object_experience',{'actor':'a','event':ev,'cue':sign,'object':obj}),
        'actor':'a','event_ref':ev,'experience_ref':ex,'material_object_ref':obj,
        'perceived_cue_ref':sign,'source_kind':s['kind'],'personally_attempted_operation':None,
        'received_material_variation':variation}
    later={'encounter_ref':q['id'],'encounter_digest':digest(q),'event_ref':ev,'experience_ref':ex,
        'own_attempt_as_felt':None,'received_material_variation':deepcopy(variation)}
    b={'actor':'a','material_object_ref':obj,'origin_event':ev,'origin_experience_ref':ex,
        'later_other_encounter':later,'other_as_received':'b'}
    r={'id':'investment','actor':'a','material_object_ref':obj,'origin_event':ev,'experience_ref':ex,
        'source_personal_encounter_refs':[q['id']],'material_play_reconstitution_basis':b}
    m={'id':'memory','origin':[ev],'experience':ex,'content':'The surface changed while I watched.',
        'cue_terms':['play'],'status':'ACTOR_ACCESSIBLE'}
    a={'id':'a','evidence_paths':[path],'object_encounters':[q],'material_investments':[r],
        'memories':[m],'lived_genesis_episodes':[]}
    m['received_event_memory']=_received_event_memory_witness(a,'a',m,sign)
    return a,m,r


class HBReceivedPlayReflection(unittest.TestCase):
    def test_exact_material_join(self):
        for case in ('intact','away','no_memory','forged_content','wrong_sign','wrong_other','own_attempt',
                     'wrong_object','missing_encounter','duplicate_encounter','cut_path','ambiguous_path',
                     'wrong_cue','missing_source_ref','different_variation','cut_ancestry'):
            with self.subTest(case=case):
                a,m,r=fixture();b=r['material_play_reconstitution_basis'];q=a['object_encounters'][0]
                if case=='away':a['location']='elsewhere'
                elif case=='no_memory':m.pop('received_event_memory')
                elif case=='forged_content':m['content']='invented'
                elif case=='wrong_sign':m['received_event_memory']['sign_ref']='unrelated'
                elif case=='wrong_other':b['other_as_received']='c'
                elif case=='own_attempt':q['personally_attempted_operation']='TURN_OBJECT'
                elif case=='wrong_object':q['material_object_ref']='different'
                elif case=='missing_encounter':a['object_encounters']=[]
                elif case=='duplicate_encounter':a['object_encounters'].append(deepcopy(q))
                elif case=='cut_path':a['evidence_paths']=[]
                elif case=='ambiguous_path':a['evidence_paths'].append(deepcopy(a['evidence_paths'][0]))
                elif case=='wrong_cue':m['cue_terms']=['unrelated']
                elif case=='missing_source_ref':r['source_personal_encounter_refs']=[]
                elif case=='different_variation':q['received_material_variation']['surface']={'mark':'red'}
                snap=deepcopy(a)
                with patch('um_sorok_organism.material_investments.material_investment_standing',
                           return_value=case!='cut_ancestry'):
                    result=_historical_received_play_investment_object(a,m,r,b)
                if case in ('intact','away'):
                    self.assertEqual(result['investment_digest'],digest(r))
                    self.assertEqual(result['origin_received_material_play']['source_actor'],'b')
                    self.assertNotIn('origin_inspection',result)
                    self.assertNotIn('origin_own_material_play',result)
                    self.assertNotIn('surface',result['origin_received_material_play'])
                else:self.assertIsNone(result)
                self.assertEqual(a,snap)

    def test_receiving_sign(self):
        for case in ('intact','wrong_memory','wrong_origin_clock','wrong_source','forged_option',
                     'cut_sign','duplicate_memory','altered_content'):
            with self.subTest(case=case):
                a,m,r=fixture()
                with patch('um_sorok_organism.material_investments.material_investment_standing',return_value=True):
                    obj=_historical_received_play_investment_object(a,m,r,r['material_play_reconstitution_basis'])
                origin=obj['origin_received_material_play'];o={'memory_ref':m['id'],
                    'received_event_memory':deepcopy(m['received_event_memory'])}
                if case=='wrong_memory':o['memory_ref']='different'
                elif case=='wrong_origin_clock':origin['clock']+=1
                elif case=='wrong_source':origin['source_actor']='c'
                elif case=='forged_option':o['received_event_memory']['sign_ref']='different'
                elif case=='cut_sign':a['evidence_paths'][0]['received_cue_refs']=[]
                elif case=='duplicate_memory':a['memories'].append(deepcopy(m))
                elif case=='altered_content':m['content']='invented'
                snap=deepcopy(a);result=received_play_reflection_sign(a,'a',o,origin)
                if case=='intact':self.assertEqual(result,a['evidence_paths'][0]['lived_affect_signs_analytic_only'][0])
                else:self.assertIsNone(result)
                self.assertEqual(a,snap)

if __name__=='__main__':unittest.main()
