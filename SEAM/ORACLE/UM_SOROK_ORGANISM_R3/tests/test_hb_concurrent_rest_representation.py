"""HB XXXVIII: concurrent trace carrier gates and native boundary court."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.types import adult, stable_id
from um_sorok_organism.private_activity_carrier import (
    carrier_for_rows,rest_nomination,rest_selection,rest_marker,rest_path,rest_packet)
from um_sorok_organism.reflective_regulation import (
    offer_nondeclarative_representations,perform_nondeclarative_representation,
    nondeclarative_representation_standing)
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection


class RestCarrier(unittest.TestCase):
    def test_carrier_and_nomination(self):
        w={'carrier_operation':'WAIT'};r={'carrier_operation':'REST'}
        self.assertEqual(carrier_for_rows([w,w]),'WAIT')
        self.assertEqual(carrier_for_rows([r]),'REST')
        for rows,comp in (([r,r],None),([r,w],None),([r],{}),([],None),([{}],None)):
            self.assertIsNone(carrier_for_rows(rows,comp))
        n={'task':'actor_attempt','action':'REST','nondeclarative_rehearsal_id':'r'}
        self.assertTrue(rest_nomination(n))
        for k,v in (('project_id','p'),('nondeclarative_companion_id','x'),
                    ('private_rehearsal_content','words'),('action','WAIT')):
            self.assertFalse(rest_nomination({**n,k:v}))

    def test_actual_native_boundary_with_controlled_source_gate(self):
        # Synthetic retained receipt, source predicate deliberately controlled.
        # Not an actual developmental run or evidence of true early acquisition.
        a=adult('a','A');a['traces']=[{'id':'trace','nondeclarative_source':{
            'actor':'a','trace_ref':'trace','event_ref':'old','form_ref':'f','clock':1}}]
        with patch('um_sorok_organism.reflective_regulation._nondeclarative_source_standing',return_value=True):
            w=offer_nondeclarative_representations(a,10,'home',['WAIT','REST'])
            r=offer_nondeclarative_representations(a,10,'home',['WAIT','REST'],carrier_operation='REST')
            self.assertEqual(len(r),1);self.assertNotEqual(w[0]['rehearsal_id'],r[0]['rehearsal_id'])
            self.assertEqual(offer_nondeclarative_representations(a,10,'home',['WAIT'],carrier_operation='REST'),[])
            sel={'actor':'a','as_of_clock':10,'status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','option_id':'rest-option','selected_project_refs':[],
                 'world_request':{'operation':'REST','addressed_party_ref':None,'material_object_ref':None},
                 'private_rehearsal':{'nondeclarative_options':r}}
            event='now';ex='x';x={'actor':'a','ref':ex,'clock':11,'location':'home','own_action':'REST',
                'status':'PERFORMED','participated':True,'own_practical_selection':sel}
            path={'event':event,'experience_ref':ex,'own_action':'REST',
                  'purpose_status':'ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE','selected_project_refs':[],
                  'nondeclarative_representation_analytic_only':[r[0]['rehearsal_id']],
                  'practical_option_ref':'rest-option',
                  'concurrent_nondeclarative_carrier_analytic_only':rest_marker(sel)}
            ep={'id':stable_id('personally_lived_genesis_episode',{'actor':'a','event':event,'experience':ex}),
                'actor':'a','event_ref':event,'experience_ref':ex,'clock':11,'location':'home',
                'actor_felt_attempt':'REST','selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',
                'selected_project_refs':[],'selected_practical_option_ref':'rest-option','selected_possible_end_trial_ref':None,
                'selected_addressed_party_ref':None,'selected_material_object_ref':None}
            a['evidence_paths']=[path];a['lived_genesis_episodes']=[ep]
            a['participation_history']=[{'actor':'a','event_ref':event,'experience_ref':ex,
                'own_attempted_operation':'REST','own_status':'PERFORMED'}]
            before=deepcopy(a)
            self.assertIsNone(perform_nondeclarative_representation(a,{**x,'status':'BLOCKED'},event,sel,a['body']))
            self.assertEqual(a,before)
            rec=perform_nondeclarative_representation(a,x,event,sel,a['body'])
            self.assertEqual(rec['concurrent_carrier_operation'],'REST')
            self.assertTrue(nondeclarative_representation_standing(a,rec))
            self.assertTrue(rest_packet({'experience':x,'evidence_path':path},rec))
            for cut in ('marker','participation','purpose','selection','option','object'):
                b=deepcopy(a)
                if cut=='marker':b['evidence_paths'][0].pop('concurrent_nondeclarative_carrier_analytic_only')
                if cut=='participation':b['participation_history'][0]['own_status']='BLOCKED'
                if cut=='purpose':b['evidence_paths'][0]['selected_project_refs']=['p']
                if cut=='selection':b['lived_genesis_episodes'][0]['selection_source']='INJECTED'
                if cut=='option':b['lived_genesis_episodes'][0]['selected_practical_option_ref']='wrong'
                if cut=='object':b['evidence_paths'][0]['concurrent_nondeclarative_carrier_analytic_only']['world_request']['material_object_ref']='o'
                self.assertFalse(nondeclarative_representation_standing(b,rec),cut)
            with patch('um_sorok_organism.reflective_regulation._nondeclarative_source_standing',return_value=False):
                self.assertFalse(nondeclarative_representation_standing(a,rec))
            packet={'actor':{'id':'a'},'options':[{'action':'REST'}],
                    'accessible':{'actor':'a','world_clock':10,'location':'home'},'situated':{'actor':'a','clock':10},
                    'nondeclarative_rest_options':r,'requesting_actor':None}
            answer={'task':'actor_attempt','selection':{'roster':'nondeclarative_rest_options','index':0}}
            self.assertEqual(expand_actor_attempt_selection(packet,answer),
                {'task':'actor_attempt','action':'REST','nondeclarative_rehearsal_id':r[0]['rehearsal_id']})
            for bad in ({**packet,'requesting_actor':'b'},{**packet,'options':[{'action':'WAIT'}]},
                        {**packet,'nondeclarative_rest_options':r+r}):
                with self.assertRaises(ValueError):expand_actor_attempt_selection(bad,answer)


    def test_conditional_current_and_live_principal(self):
        from modern_generation_port_r28 import ConditionalPolicy,policy_check
        from um_sorok_organism.inference_handoffs import expand_live_principal_selection
        from um_sorok_organism.private_activity_carrier import attach_rest_options
        row={'actor':'a','as_of_clock':10,'location':'home','rehearsal_id':'issued-rest',
             'carrier_operation':'REST','not_current_perception_or_inner_speech':True,
             'source':{'actor':'a','trace_ref':'trace','form_ref':'f','event_ref':'old','clock':1}}
        packet={'actor':{'id':'a'},'accessible':{'actor':'a','world_clock':10,'location':'home'},
                'situated':{'actor':'a','clock':10},'requesting_actor':None,
                'options':[{'action':'REST'},{'action':'WAIT'}],'nondeclarative_rest_options':[row]}
        rule={'carrier_operation':'REST','primary':{'trace_ref':'trace'}}
        policy={'nondeclarative_representation':rule,'actions':[{'action':'WAIT'}]}
        policy_check(policy)
        expected={'task':'actor_attempt','action':'REST','nondeclarative_rehearsal_id':'issued-rest'}
        def run(p):return ConditionalPolicy({'a':policy}).propose('actor_attempt',p)
        self.assertEqual(run(packet),expected)
        selection={'roster':'nondeclarative_rest_options','index':0}
        self.assertEqual(expand_actor_attempt_selection(packet,{'task':'actor_attempt','selection':selection}),expected)
        result=expand_live_principal_selection({'principal':'a','principal_packet':packet,'peer_tips':{}},
            {'principal_selection':{'selection':selection},'principal_policy':{'formation':{'base':'NONE','rules':[]}}})
        self.assertEqual(ConditionalPolicy(result['policies']).propose('actor_attempt',packet),expected)
        for cut in ('stale','foreign','duplicate','addressed','target','unissued'):
            p=deepcopy(packet)
            if cut=='stale':p['nondeclarative_rest_options'][0]['as_of_clock']=9
            if cut=='foreign':p['nondeclarative_rest_options'][0]['source']['actor']='b'
            if cut=='duplicate':p['nondeclarative_rest_options']*=2
            if cut=='addressed':p['requesting_actor']='b'
            if cut=='target':p['options'][0]['practical_alternatives']=[{'project_id':None,
                'world_request':{'operation':'REST','addressed_party_ref':None,'material_object_ref':'chair'}}]
            if cut=='unissued':p['nondeclarative_rest_options']=[]
            self.assertEqual(run(p),{'task':'actor_attempt','action':'WAIT'},cut)
        with self.assertRaises(ValueError):
            policy_check({'nondeclarative_representation':{**rule,'companion':{'form_ref':'f'}}})
        base={k:v for k,v in packet.items() if k!='nondeclarative_rest_options'}
        self.assertIs(attach_rest_options(base,[row],raw_cap=1),base)
        self.assertEqual(attach_rest_options(base,[row]),packet)
