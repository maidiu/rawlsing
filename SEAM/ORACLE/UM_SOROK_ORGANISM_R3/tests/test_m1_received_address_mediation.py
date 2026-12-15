"""Component contrasts with the native world lexical reader, mocked actor owner."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.types import digest,stable_id
from um_sorok_organism.slow_recurrence import (
    _symbolic_mediator_family,_received_address_mediator_source,
    _world_received_address_mediation_standing)

class AddressMediation(unittest.TestCase):
    def setUp(self):
        self.words="You may rest."
        self.q={'kind':'RECEIVED_ADDRESS_FROM_OTHER','id':'address','sign_ref':'speech',
            'other_ref':'b','clock':3,'location':'home','words_digest':digest(self.words)}
        self.path={'event':'e','experience_ref':'x','addressed_self_expression_analytic_only':[self.q]}
        self.f={'actor':'a','event':'e','experience_ref':'x','received_signs':[
            {'kind':'performed_speak','source_actor':'b','ref':'speech'}],
            'reconstitutive_current_witness':{'kind':'RECEIVED_OTHER_SIGN',
                'path_digest':digest(self.path),'received_sign_refs':['speech']},
            'reconstitutive_source_links':['link'],'retained_prior_episode_dependency':True,
            'retained_current_receipt_dependency':True,'qualified_operations':[]}
        self.form={'origin':['e'],'kind':'MEDIATOR','enables':[],'historical_formation':self.f}
        self.owner={'id':'a','forms':{'m':self.form},'evidence_paths':[self.path]}
        self.patcher=patch('um_sorok_organism.historical_private_self._addressed_expression_standing',return_value=True)
        self.patcher.start();self.addCleanup(self.patcher.stop)
        self.source=_received_address_mediator_source(self.owner,self.form,4)
        self.b={'mediator_ref':'m','historical_mediation_source':self.source}
        address=stable_id('voluntary_lexical_address',{'cue':'speech','actor':'b','recipient':'a'})
        self.world={'cues':[{'id':'speech','kind':'performed_speak','source_actor':'b',
            'clock':3,'location':'home','last_access_clock':3,'modality':'auditory',
            'utterance_grade':'SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE','utterance_cue_ref':'speech',
            'voluntary_addressed_party_ref':'a','voluntary_address_ref':address,
            'spoken_text':self.words,'utterance_text_hash':digest(self.words)}],
            'public_history':[{'primary_occurrence_cue_ref':'speech','actor':'b','target':'a',
                'action':'SPEAK','status':'PERFORMED','clock':3,'utterance_cue_ref':'speech',
                'utterance_text_hash':digest(self.words),'utterance_grade':'SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE',
                'voluntary_address_ref':address}]}
    def standing(self,world=None):
        return _world_received_address_mediation_standing(
            self.world if world is None else world,self.owner,self.b,{'occurrence_clock':4})
    def test_actual_address_stands_without_current_audibility(self):
        self.world['clock']=20
        self.assertTrue(self.standing())
    def test_other_occurrence_or_content_cut_refused(self):
        for key,value in [('target','c'),('actor','c'),('status','BLOCKED'),('utterance_text_hash','forged')]:
            w=deepcopy(self.world);w['public_history'][0][key]=value
            self.assertFalse(self.standing(w),key)
        w=deepcopy(self.world);w['cues']=[]
        self.assertFalse(self.standing(w))
        w=deepcopy(self.world);w['public_history']*=2
        self.assertFalse(self.standing(w))
    def test_receipt_cut_or_forged_source_refused(self):
        self.path['addressed_self_expression_analytic_only']=[]
        self.assertFalse(self.standing())
    def test_same_clock_not_earlier_and_self_address_refused(self):
        self.assertIsNone(_received_address_mediator_source(self.owner,self.form,3))
        self.f['received_signs'][0]['source_actor']='a'
        self.assertIsNone(_received_address_mediator_source(self.owner,self.form,4))
    def test_malformed_nomination_not_crash(self):
        for bad in (None,[],{'received_signs':None,'reconstitutive_current_witness':{'kind':'RECEIVED_OTHER_SIGN'}},
            {'received_signs':[None],'reconstitutive_current_witness':{'kind':'RECEIVED_OTHER_SIGN'}}):
            self.assertIsNone(_symbolic_mediator_family(bad))
        self.assertEqual(_symbolic_mediator_family({'symbolic_recognition_basis':{}}),'ISSUED_SYMBOLIC_RECOGNITION')

    def test_native_addressed_observation_is_lived_but_not_own_attempt(self):
        ep={'id':'observed','clock':3,'location':'home','actor_felt_attempt':None,
            'received_relief':[],'selection_source':'NO_OWN_SELECTED_ATTEMPT',
            'received_address_not_own_attempt_or_bodily_relief':True,
            'observed_address_receipts':[{'receipt_ref':'address','sign_ref':'speech',
                'other_ref':'b','receipt_digest':digest(self.q)}]}
        self.f['reconstitutive_current_witness']={'kind':'LIVED_EPISODE','witness':{
            'episode_ref':'observed','episode_digest':digest(ep),'path_digest':digest(self.path)}}
        with patch('um_sorok_organism.expectation_afterlife._lived_receipt',return_value=(self.path,ep)), \
                patch('um_sorok_organism.historical_formation.explicit_current_formation_standing',return_value=True):
            source=_received_address_mediator_source(self.owner,self.form,4)
            self.assertEqual(source['observed_episode_ref'],'observed')
            self.b['historical_mediation_source']=source
            self.assertTrue(self.standing())
            ep['actor_felt_attempt']='SPEAK'
            self.assertIsNone(_received_address_mediator_source(self.owner,self.form,4))
