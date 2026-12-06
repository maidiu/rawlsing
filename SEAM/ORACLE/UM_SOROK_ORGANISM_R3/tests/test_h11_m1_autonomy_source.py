"""Source qualification and candidate-specific survival independent of hidden stocks."""
import unittest
from copy import deepcopy
from types import SimpleNamespace
from um_sorok_organism.types import stable_id
from um_sorok_organism.historical_witnessed_autonomy import (
    received_witnessed_autonomy,possible_autonomy_formation,qualify_autonomy_formation,
    autonomy_basis_available)


def setup():
    a={'id':'mother','evidence_paths':[],'participation_history':[],'lived_genesis_episodes':[]}
    for i,op in enumerate(('CARE','FEED'),1):
        ev='e'+str(i);ex='x'+str(i)
        e={'id':stable_id('personally_lived_genesis_episode',{'actor':'mother','event':ev,'experience':ex}),
           'actor':'mother','event_ref':ev,'experience_ref':ex,'clock':i,'location':'home',
           'actor_felt_attempt':op,'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',
           'selected_addressed_party_ref':'nadia','unfinished_own_activity':False}
        p={'event':ev,'experience_ref':ex,'own_action':op}
        h={'id':stable_id('participation',{'actor':'mother','event':ev,'experience':ex,'operation':op}),
           'actor':'mother','event_ref':ev,'experience_ref':ex,'own_status':'PERFORMED',
           'own_attempted_operation':op,'own_selected_addressed_party_ref':'nadia'}
        a['lived_genesis_episodes'].append(e);a['evidence_paths'].append(p);a['participation_history'].append(h)
    x={'actor':'mother','ref':'x3','clock':3,'location':'home','perceived_cues':[
        {'id':'eat','kind':'performed_eat','source_actor':'nadia','clock':3,'location':'home','modality':'visual','private_to':None},
        {'id':'present','kind':'coactor_present','source_actor':'nadia'}]}
    s={'actor':'nadia','action':'EAT','status':'PERFORMED','primary_occurrence_cue_ref':'eat',
       'selected_self_meal_receipt':{'food_source':'GIVER_HELD_FOOD','pool_before':100}}
    return a,x,s


def receipt(a,x,s):
    basis=received_witnessed_autonomy(a,x,'e3',s)
    a['evidence_paths'].append({'event':'e3','experience_ref':'x3','received_cue_refs':['eat','present'],
        'witnessed_autonomy_basis_analytic_only':basis})
    return basis


class AutonomySource(unittest.TestCase):
    def test_hidden_material_source_does_not_change_qualification(self):
        a,x,s=setup();b=received_witnessed_autonomy(a,x,'e3',s)
        self.assertIsNotNone(b)
        s['selected_self_meal_receipt']={'food_source':'SHARED_SITE_FOOD','pool_before':1}
        self.assertEqual(b,received_witnessed_autonomy(a,x,'e3',s))
        s.pop('selected_self_meal_receipt');self.assertEqual(b,received_witnessed_autonomy(a,x,'e3',s))
        receipt(a,x,s);o=possible_autonomy_formation(a,x,'e3')[0]
        self.assertEqual({r['operation'] for r in o['prior_exercised_care']},{'CARE','FEED'})
        self.assertNotIn('food_source',str(o));self.assertNotIn('pool_before',str(o))

    def test_selection_severance_and_no_unselected_source_dependency(self):
        a,x,s=setup();b=receipt(a,x,s)
        c={'witnessed_autonomy_basis_ref':b['id'],'new_undertaking':{'means':['CARE'],'addressed_party_ref':'nadia'}}
        f={'kind':'RELATIONAL_INVESTMENT','enables':['CARE'],'cues':['nadia'],'scope':{'locations':['home'],'counterpart':'nadia'}}
        formation={'received_signs':[{'ref':'eat'},{'ref':'present'}],
                   'prior_episodes':[{'ref':a['lived_genesis_episodes'][0]['id']}]}
        selected=qualify_autonomy_formation(a,x,'e3',c,f,formation)
        access=SimpleNamespace(location='home',cues=[{'kind':'coactor_present','source_actor':'nadia'}])
        self.assertTrue(autonomy_basis_available(a,access,selected))
        broken=deepcopy(a);broken['participation_history'].pop(1)
        self.assertTrue(autonomy_basis_available(broken,access,selected))
        broken['participation_history'].pop(0)
        self.assertFalse(autonomy_basis_available(broken,access,selected))
        self.assertFalse(autonomy_basis_available(a,SimpleNamespace(location='home',cues=[]),selected))
        self.assertFalse(autonomy_basis_available(a,SimpleNamespace(location='elsewhere',cues=access.cues),selected))
        c['new_undertaking']['addressed_party_ref']='other'
        with self.assertRaisesRegex(ValueError,'AUTONOMY_FORMATION_UNQUALIFIED_MEANS'):
            qualify_autonomy_formation(a,x,'e3',c,f,formation)

    def test_denied_action_and_unreceived_or_injected_history_not_offered(self):
        for mode in ('blocked','wrong_ref','unseen','injected','foreign'):
            with self.subTest(mode=mode):
                a,x,s=setup()
                if mode=='blocked':s['status']='BLOCKED'
                if mode=='wrong_ref':s['primary_occurrence_cue_ref']='invented'
                if mode=='unseen':x['perceived_cues'].pop(1)
                if mode=='injected':
                    for e in a['lived_genesis_episodes']:e['selection_source']='RESEARCH_INJECTED'
                if mode=='foreign':
                    for e in a['lived_genesis_episodes']:e['selected_addressed_party_ref']='other'
                self.assertIsNone(received_witnessed_autonomy(a,x,'e3',s))

if __name__=='__main__':unittest.main()
