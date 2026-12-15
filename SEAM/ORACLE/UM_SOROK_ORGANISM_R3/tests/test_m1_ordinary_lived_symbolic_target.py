"""Component court: ordinary historical target; mocked native actor receipt readers."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.slow_recurrence import (
    _ordinary_lived_symbolic_target,_world_ordinary_symbolic_target_standing)

class OrdinaryLivedTarget(unittest.TestCase):
    def setUp(self):
        self.ep={'id':'ep','event_ref':'e','experience_ref':'x','actor':'a','clock':2,
            'location':'home','selected_project_refs':[],'selected_addressed_party_ref':None,
            'actor_felt_attempt':'REST','received_sign_refs':['rest'],
            'personally_perceived_sign_sources':[{'kind':'performed_rest','source_actor':'a','cue_ref':'rest'}]}
        self.formation={'actor':'a','event':'e','experience_ref':'x','qualified_operations':['REST'],
            'received_signs':[{'ref':'rest'}],'retained_current_receipt_dependency':True,
            'explicit_current_receipt_witness':{'kind':'LIVED_EPISODE','witness':{'episode_ref':'ep'}}}
        self.form={'id':'p','actor':'a','origin':['e'],'kind':'TENSION','historical_formation':self.formation}
        self.owner={'id':'a','forms':{'p':self.form}}
        self.r=patch('um_sorok_organism.historical_formation._receiving_exercise',return_value=self.ep)
        self.s=patch('um_sorok_organism.historical_formation.explicit_current_formation_standing',return_value=True)
        self.rmock=self.r.start();self.smock=self.s.start();self.addCleanup(self.r.stop);self.addCleanup(self.s.stop)
        self.origin=_ordinary_lived_symbolic_target(self.owner,self.form,'home',3)
        self.b={'target_ref':'p','ordinary_lived_target_origin':self.origin,
                'historical_mediation_source':{'clock':3}}
        self.world={'public_history':[{'primary_occurrence_cue_ref':'rest','actor':'a','action':'REST',
                                      'status':'PERFORMED','clock':2}]}
    def read(self,site='home',before=3):
        return _ordinary_lived_symbolic_target(self.owner,self.form,site,before)
    def test_ordinary_prior_own_formation_has_world_basis(self):
        self.assertIsNotNone(self.origin)
        self.assertTrue(_world_ordinary_symbolic_target_standing(self.world,self.owner,self.b))
    def test_severed_origin_or_other_actor_cannot_stand(self):
        for key,value in [('actor','b'),('status','PARTIAL'),('clock',3)]:
            w=deepcopy(self.world);w['public_history'][0][key]=value
            self.assertFalse(_world_ordinary_symbolic_target_standing(w,self.owner,self.b))
        self.smock.return_value=False
        self.assertIsNone(self.read())
    def test_project_or_other_target_not_reclassified(self):
        self.ep['selected_project_refs']=['job']
        self.assertIsNone(self.read())
        self.ep['selected_project_refs']=[]
        self.ep['selected_addressed_party_ref']='b'
        self.assertIsNone(self.read())
    def test_actual_earlier_location_and_received_sign_required(self):
        self.assertIsNone(self.read(before=2))
        self.assertIsNone(self.read(site='hall'))
        self.formation['received_signs']=[{'ref':'other'}]
        self.assertIsNone(self.read())
    def test_specialized_owner_never_bypassed(self):
        for field in ('recurrent_configuration_basis','aggregate_practice_basis','symbolic_participation_basis'):
            self.formation[field]={}
            self.assertIsNone(self.read())
            del self.formation[field]
