"""Component contrasts: nonverbal receipt and independent occurrence."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.slow_recurrence import (
    _symbolic_mediator_family,_received_nonverbal_mediator_source,
    _world_received_nonverbal_mediation_standing)

class NonverbalMediation(unittest.TestCase):
    def setUp(self):
        self.receipt={'sign_kind':'performed_sing','source_actor':'b','clock':3,
                      'location':'home','path_digest':'path'}
        self.formation={'actor':'a','event':'e','experience_ref':'x','qualified_operations':[],
            'received_signs':[{'ref':'song','kind':'performed_sing','source_actor':'b'}],
            'reconstitutive_current_witness':{'kind':'RECEIVED_OTHER_SIGN','path_digest':'path',
                'received_sign_refs':['song']},'reconstitutive_source_links':['link'],
            'retained_prior_episode_dependency':True,'retained_current_receipt_dependency':True}
        self.form={'origin':['e'],'kind':'MEDIATOR','enables':[],'historical_formation':self.formation}
        self.owner={'id':'a','forms':{'m':self.form}}
        p=patch('um_sorok_organism.reflective_regulation._received_event_memory_witness',return_value=self.receipt)
        q=patch('um_sorok_organism.historical_formation.explicit_current_formation_standing',return_value=True)
        self.p=p.start();self.q=q.start();self.addCleanup(p.stop);self.addCleanup(q.stop)
        self.source=_received_nonverbal_mediator_source(self.owner,self.form,4)
        self.b={'mediator_ref':'m','historical_mediation_source':self.source}
        self.world={'clock':20,'cues':[{'id':'song','kind':'performed_sing','source_actor':'b','clock':3,
            'location':'home','modality':'auditory'}],
            'public_history':[{'primary_occurrence_cue_ref':'song','actor':'b','clock':3,
                'action':'SING','status':'PERFORMED'}]}
    def standing(self,world=None):
        return _world_received_nonverbal_mediation_standing(
            self.world if world is None else world,self.owner,self.b,{'occurrence_clock':4})
    def test_nonverbal_retained_actual_occurrence_stands(self):
        self.assertEqual(self.source['kind'],'RECEIVED_NONVERBAL_RECONSTITUTION')
        self.assertTrue(self.standing())
    def test_no_current_access_or_other_intention_inferred(self):
        self.assertNotIn('received_words',self.source)
        self.assertTrue(self.source['not_assent_truth_or_actor_self_account'])
        self.assertIsNone(_received_nonverbal_mediator_source(self.owner,self.form,3))
    def test_severed_personal_source_refused(self):
        self.p.return_value=None
        self.assertFalse(self.standing())
    def test_severed_world_or_wrong_act_refused(self):
        for key,value in [('actor','c'),('action','REST'),('status','BLOCKED'),('clock',4)]:
            w=deepcopy(self.world);w['public_history'][0][key]=value
            self.assertFalse(self.standing(w))
        w=deepcopy(self.world);w['cues'][0]['private_to']='c'
        self.assertFalse(self.standing(w))
    def test_unqualified_care_or_mere_presence_not_nomination(self):
        for kind in ('performed_care','coactor_present','public_notice_visible'):
            self.formation['received_signs'][0]['kind']=kind
            self.assertIsNone(_symbolic_mediator_family(self.formation))
