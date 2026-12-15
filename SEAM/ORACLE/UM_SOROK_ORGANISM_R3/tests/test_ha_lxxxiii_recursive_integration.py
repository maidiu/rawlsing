"""Common bounded projection, using actual private integration reader and controlled source standing."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import historical_formation as hf
from um_sorok_organism import reflective_regulation as rr
from test_ha_lxxxii_private_integration import scenario,rows
from test_ha_lxxx_apprehension_ancestry import source,derived

class RecursiveIntegration(unittest.TestCase):
    def test_product_as_later_acquired_substance(self):
        owner=scenario()
        with patch.object(rr,'private_comparison_standing',return_value=True):
            u=rows(owner)[0]
        f=source('mixed')
        f['historical_formation'].update(exercised_private_integration_source_ref=u['id'],
            exercised_private_integration_use=u)
        child=derived('child',['mixed'],'I used this way of relating things.')
        owner['forms']={'mixed':f,'child':child}
        before=deepcopy(owner)
        p=hf._exercised_apprehension_ancestry_offer(owner,child)
        self.assertEqual(len(p['sources']),2)
        cultural,integration=p['sources']
        self.assertEqual(cultural['source_kind'],'ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION')
        self.assertEqual(integration['source_kind'],'ACTUALLY_EXERCISED_PRIVATE_INTEGRATION')
        self.assertEqual(integration['actual_private_articulation'],u['actual_private_articulation'])
        self.assertEqual(integration['compared_source_events'],['origin1','origin2'])
        self.assertEqual(integration['receiving_operation'],'PRACTICE')
        self.assertEqual(integration['mediating_exercise_ref'],'use-child-mixed')
        self.assertEqual(integration['semantic_substance_at_mediation']['content'],'I used this way of relating things.')
        self.assertFalse(p['additional_ancestry_not_projected'])
        self.assertEqual(owner,before)
        f['content']='A later change of interpretation'
        self.assertEqual(hf._exercised_apprehension_ancestry_offer(owner,child),p)
        z=deepcopy(owner);z['forms']['mixed']['historical_formation'].pop('exercised_private_integration_use')
        self.assertEqual(hf._exercised_apprehension_ancestry_offer(z,z['forms']['child'])['sources'],[cultural])
        z=deepcopy(owner);z['forms']['child']['historical_formation']['exercised_formation_uses']=[]
        self.assertIsNone(hf._exercised_apprehension_ancestry_offer(z,z['forms']['child']))

    def test_joint_budget_and_legacy_mediation(self):
        a=scenario()
        with patch.object(rr,'private_comparison_standing',return_value=True):
            u=rows(a)[0]
        fs={str(i):source(str(i)) for i in range(4)}
        fs['3']['historical_formation'].update(exercised_private_integration_source_ref=u['id'],
            exercised_private_integration_use=u)
        f=derived('root',list(fs));fs['root']=f
        p=hf._exercised_apprehension_ancestry_offer({'forms':fs},f)
        self.assertEqual(len(p['sources']),4)
        self.assertTrue(p['additional_ancestry_not_projected'])
        self.assertTrue(all(q['semantic_substance_at_mediation_status']=='UNRECORDED_LEGACY_USE' for q in p['sources']))
        # Both acquisition routes can fit if earlier source count is lower.
        f=derived('root',['3']);fs['root']=f
        p=hf._exercised_apprehension_ancestry_offer({'forms':fs},f)
        self.assertEqual(len(p['sources']),2)
        self.assertFalse(p['additional_ancestry_not_projected'])
