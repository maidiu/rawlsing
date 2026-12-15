"""Synthetic life receipts; controlled incumbent comparison-standing port."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import historical_formation as hf
from um_sorok_organism import reflective_regulation as rr


def scenario(op='PRACTICE'):
    actor={'id':'a','memories':[],'evidence_paths':[],'lived_genesis_episodes':[],'participation_history':[]}
    for event,action,clock in [('private','WAIT',5),('later',op,8)]:
        ex='x-'+event;sign='s-'+event;opt='o-'+event
        ep={'id':hf.stable_id('personally_lived_genesis_episode',{'actor':'a','event':event,'experience':ex}),
            'actor':'a','event_ref':event,'experience_ref':ex,'clock':clock,'location':'home','actor_felt_attempt':action,
            'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','selected_project_refs':[],
            'selected_practical_option_ref':opt,'received_sign_refs':[sign],
            'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_'+action.lower(),'source_actor':'a'}]}
        actor['lived_genesis_episodes'].append(ep)
        actor['evidence_paths'].append({'event':event,'experience_ref':ex,'own_action':action,'practical_option_ref':opt,
             'received_cue_refs':[sign],'selected_project_refs':[]})
        actor['participation_history'].append({'actor':'a','event_ref':event,'experience_ref':ex,
             'own_attempted_operation':action,'own_status':'PERFORMED'})
    opts=[{'option':{'rehearsal_id':'r'+str(i),'as_of_clock':4,'memory_event_ref':'origin'+str(i)}} for i in (1,2)]
    rec={'id':hf.stable_id('private_rehearsal',{'actor':'a','event':'private','option':'r1'}),
         'actor':'a','event_ref':'private','experience_ref':'x-private','clock':5,'location':'home',
         'realization_mode':'ACTOR_LIMITED_SELF_LANGUAGE','imagined_content':'There is another way to relate these experiences.',
         'comparison_sources':opts}
    actor['memories']=[{'id':'m','status':'ACTOR_ACCESSIBLE','private_rehearsals':[rec]}]
    return actor


def rows(a):return hf.exercised_private_integration_sources(a,'later','x-later')

class PrivateIntegration(unittest.TestCase):
    def setUp(self):
        p=patch.object(rr,'private_comparison_standing',side_effect=lambda a,aid,r:not r.get('cut_origin'))
        p.start();self.addCleanup(p.stop)
    def test_actual_source_and_receiving(self):
        for op in ('PRACTICE','REST','WORK','PLAY'):
            a=scenario(op);before=deepcopy(a);rs=rows(a);self.assertEqual(len(rs),1);u=rs[0]
            self.assertEqual(u['receiving']['operation'],op);self.assertEqual(u['comparison_witness']['source_events'],['origin1','origin2'])
            self.assertEqual(u['comparison_witness']['interval_witness']['own_status'],'PERFORMED')
            b={'event':'later','experience_ref':'x-later','prior_episodes':[{'ref':u['comparison_episode_ref']}],
                'retained_prior_episode_dependency':True,'received_signs':[{'ref':'s-later'}],
                'qualified_operations':[op],'exercised_private_integration_source_ref':u['id'],'exercised_private_integration_use':u}
            self.assertTrue(hf.private_integration_formation_standing(a,b));self.assertEqual(a,before)
            cuts=[lambda z:z['memories'].clear(),lambda z:z['memories'][0]['private_rehearsals'][0].update(cut_origin=True),
                lambda z:z['memories'][0]['private_rehearsals'][0].update(realization_mode='LEGACY'),
                lambda z:z['participation_history'][0].update(own_status='BLOCKED'),
                lambda z:z['participation_history'][1].update(own_status='BLOCKED'),
                lambda z:z['lived_genesis_episodes'][0].update(selection_source='REQUESTED_CONTROL'),
                lambda z:z['lived_genesis_episodes'][0].update(location='away'),
                lambda z:z['lived_genesis_episodes'][1].update(selection_source='REQUESTED_CONTROL'),
                lambda z:z['lived_genesis_episodes'][1].update(selected_project_refs=['job']),
                lambda z:z['lived_genesis_episodes'][1].update(selected_addressed_party_ref='b'),
                lambda z:z['lived_genesis_episodes'][1].update(selected_material_object_ref='obj'),
                lambda z:z['lived_genesis_episodes'][1].update(selected_possible_end_trial_ref='trial'),
                lambda z:z['evidence_paths'][1].update(practical_option_ref='other'),
                lambda z:z['evidence_paths'][1].update(received_cue_refs=[]),
                lambda z:z['lived_genesis_episodes'][1]['personally_perceived_sign_sources'][0].update(source_actor='b'),
                lambda z:z['evidence_paths'].append(deepcopy(z['evidence_paths'][1])),
                lambda z:z['memories'].append(deepcopy(z['memories'][0]))]
            for cut in cuts:
                z=deepcopy(a);cut(z);self.assertEqual(rows(z),[]);self.assertFalse(hf.private_integration_formation_standing(z,b));self.assertTrue(hf.private_integration_formation_standing(a,b))
            z=deepcopy(a);z['memories'][0]['status']='INACCESSIBLE';self.assertEqual(rows(z),rs)
            z=deepcopy(a);z['memories'][0]['private_rehearsals'][0]['imagined_content']='Changed';self.assertNotEqual(rows(z),rs);self.assertFalse(hf.private_integration_formation_standing(z,b))
            for key,val in [('prior_episodes',[]),('received_signs',[{'ref':'foreign'}]),('retained_prior_episode_dependency',False),('qualified_operations',['WAIT'])]:
                self.assertFalse(hf.private_integration_formation_standing(a,{**b,key:val}))
            self.assertEqual(a,before)
    def test_nonformation_and_issued_boundary(self):
        a=scenario();rs=rows(a);self.assertTrue(hf.private_integration_formation_standing(a,{}));self.assertIsNone(hf.require_issued_private_integration([],rs))
        for kind in ('ADD_FORM','DIFFERENTIATE'):
            c={'kind':kind,'formation_basis':{'exercised_private_integration_source_ref':rs[0]['id']}}
            hf.require_issued_private_integration([c],rs)
            with self.assertRaisesRegex(ValueError,'UNISSUED_EXERCISED_PRIVATE_INTEGRATION'):hf.require_issued_private_integration([c],[])
            for val in ('fake',[],None):
                bad=deepcopy(c);bad['formation_basis']['exercised_private_integration_source_ref']=val
                with self.assertRaisesRegex(ValueError,'UNISSUED_EXERCISED_PRIVATE_INTEGRATION'):hf.require_issued_private_integration([bad],rs)
        self.assertEqual(rows(scenario('WAIT')),[])
