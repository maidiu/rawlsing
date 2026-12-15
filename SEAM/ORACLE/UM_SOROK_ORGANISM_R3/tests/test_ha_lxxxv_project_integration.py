"""Project course extension on synthetic historical receipts, comparison standing controlled."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import historical_formation as hf
from um_sorok_organism import reflective_regulation as rr
from test_ha_lxxxii_private_integration import scenario,rows


def project_scenario(op):
    a=scenario(op);ep=a['lived_genesis_episodes'][1];p=a['evidence_paths'][1];pid='job'
    purpose='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
    opt=hf.stable_id('practical_option',{'actor':'a','clock':7,'action':op,'project_ref':pid,
        'expected_difference':None,'addressed_party_ref':None})
    ep.update(selected_project_refs=[pid],selected_practical_option_ref=opt)
    p.update(purpose_status=purpose,selected_project_refs=[pid],practical_option_ref=opt)
    a['projects']=[{'id':pid,'means':[op],'operational_history':[{'event':'later','project':pid,'operation':op,
        'performed_status':'PERFORMED','selected_at_actor_attempt':True,'intent_attribution':purpose}],
        'lived_attempt_history':[{'event':'later','project':pid,'attempted_operation':op,
            'felt':'SOMATIC_ATTEMPT_ONLY','accessible_cue_refs':['s-later']}]}]
    return a

class ProjectIntegration(unittest.TestCase):
    def setUp(self):
        p=patch.object(rr,'private_comparison_standing',return_value=True);p.start();self.addCleanup(p.stop)
    def test_same_prior_articulation_distinct_actual_project(self):
        for op in ('WORK','PRACTICE','REST','PLAY'):
            a=project_scenario(op);before=deepcopy(a);u=rows(a)[0];self.assertEqual(u['receiving']['project_receipt']['project_ref'],'job')
            self.assertNotIn('project_receipt',rows(scenario(op))[0]['receiving'])
            b={'event':'later','experience_ref':'x-later','prior_episodes':[{'ref':u['comparison_episode_ref']}],
                'retained_prior_episode_dependency':True,'received_signs':[{'ref':'s-later'}],'qualified_operations':[op],
                'activity_refs':['job'],'exercised_private_integration_source_ref':u['id'],'exercised_private_integration_use':u}
            self.assertTrue(hf.private_integration_formation_standing(a,b));self.assertTrue(hf.private_integration_formation_standing(a,{**b,'activity_refs':[]}));self.assertFalse(hf.private_integration_formation_standing(a,{**b,'activity_refs':['other']}))
            for cut in (lambda z:z['projects'].clear(),lambda z:z['projects'].append(deepcopy(z['projects'][0])),
                lambda z:z['projects'][0]['operational_history'].clear(),lambda z:z['projects'][0]['operational_history'][0].update(performed_status='PARTIAL'),
                lambda z:z['projects'][0]['operational_history'][0].update(selected_at_actor_attempt=False),lambda z:z['projects'][0]['lived_attempt_history'].clear(),
                lambda z:z['projects'][0]['lived_attempt_history'][0].update(accessible_cue_refs=[]),lambda z:z['evidence_paths'][1].update(purpose_status='NO_ACTOR_AUTHORED_ATTEMPT'),
                lambda z:z['evidence_paths'][1].update(selected_project_refs=[]),lambda z:z['lived_genesis_episodes'][1].update(selected_project_refs=['job','other']),
                lambda z:z['lived_genesis_episodes'][1].update(selected_addressed_party_ref='b'),lambda z:z['lived_genesis_episodes'][1].update(selected_practical_option_ref='fake'),
                lambda z:z['participation_history'][1].update(own_status='BLOCKED')):
                z=deepcopy(a);cut(z);self.assertEqual(rows(z),[]);self.assertFalse(hf.private_integration_formation_standing(z,b));self.assertTrue(hf.private_integration_formation_standing(a,b))
            z=deepcopy(a);z['projects'][0]['means']=[];z['projects'][0]['status']='inactive';self.assertEqual(rows(z),[u]);self.assertTrue(hf.private_integration_formation_standing(z,b))
            bad=deepcopy(b);bad['exercised_private_integration_use']['receiving']['project_receipt']={};self.assertFalse(hf.private_integration_formation_standing(a,bad))
            f={'id':'formed','historical_formation':b};a['forms']={'formed':f};r=hf._exercised_apprehension_ancestry_offer(a,f)['sources'][0];self.assertEqual(r['receiving_project_ref'],'job');a.pop('forms')
            self.assertEqual(a,before)
