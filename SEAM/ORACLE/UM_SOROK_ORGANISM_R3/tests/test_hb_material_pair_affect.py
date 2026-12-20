"""HB XXVI: exact material-pair receiving after a qualified comparison.

The comparison and full investment ancestry are controlled at this boundary.
Actual prior receipt and received-memory sign qualification are not mocked.
"""
import unittest
from copy import deepcopy
from unittest.mock import patch
from test_hb_received_play_reflection import fixture
from um_sorok_organism.types import stable_id,digest
from um_sorok_organism.reflective_regulation import _historical_received_play_investment_object
from um_sorok_organism.expectation_afterlife import _material_comparison_affect_basis


def paired():
    a,m,r=fixture()
    with patch('um_sorok_organism.material_investments.material_investment_standing',return_value=True):
        obj=_historical_received_play_investment_object(a,m,r,r['material_play_reconstitution_basis'])
    received={'memory_ref':m['id'],'memory_event_ref':m['origin'][0],
        'memory_experience_ref':m['experience'],'received_event_memory':deepcopy(m['received_event_memory']),
        'material_investment_object':obj}
    ev,ex,sign='earlier','earlier-exp','earlier-sign'
    a['evidence_paths'].append({'event':ev,'experience_ref':ex,
        'lived_affect_signs_analytic_only':[{'ref':sign,'kind':'performed_inspect','source_actor':'a','tags':['play','old']}]})
    a['lived_genesis_episodes'].append({'id':stable_id('personally_lived_genesis_episode',
        {'actor':'a','event':ev,'experience':ex}),'actor':'a','event_ref':ev,'experience_ref':ex,'clock':4})
    own={'memory_ref':'earlier-memory','memory_event_ref':ev,'memory_experience_ref':ex,
         'material_investment_object':{'investment_ref':'earlier-investment','material_object_ref':'tile',
            'investment_digest':'controlled-prior-digest','origin_inspection':{'event_ref':ev,'experience_ref':ex,
             'clock':4,'sign_ref':sign,'operation':'INSPECT'}}}
    return a,own,received


class HBMaterialPairAffect(unittest.TestCase):
    def test_distinct_concerns_remain_a_pair(self):
        for case in ('pair','reverse','single_own','single_received','different_object','duplicate_investment',
                     'no_shared_terms','old_cut','received_cut','wrong_memory_origin','future_origin',
                     'dual_anchor','own_with_received_memory','wrong_kind','wrong_actor','no_objects'):
            with self.subTest(case=case):
                a,own,received=paired();x=own['material_investment_object'];y=received['material_investment_object']
                if case=='different_object':y['material_object_ref']='other'
                elif case=='duplicate_investment':y['investment_ref']=x['investment_ref']
                elif case=='no_shared_terms':a['evidence_paths'][-1]['lived_affect_signs_analytic_only'][0]['tags']=['old']
                elif case=='old_cut':a['evidence_paths'].pop()
                elif case=='received_cut':a['evidence_paths'].pop(0)
                elif case=='wrong_memory_origin':own['memory_event_ref']='other'
                elif case=='future_origin':x['origin_inspection']['clock']=21
                elif case=='dual_anchor':x['origin_own_material_play']=deepcopy(x['origin_inspection'])
                elif case=='own_with_received_memory':own['received_event_memory']=deepcopy(received['received_event_memory'])
                elif case=='wrong_kind':a['evidence_paths'][-1]['lived_affect_signs_analytic_only'][0]['kind']='performed_turn_object'
                elif case=='wrong_actor':a['evidence_paths'][-1]['lived_affect_signs_analytic_only'][0]['source_actor']='b'
                opts=[own,received]
                if case=='reverse':opts.reverse()
                elif case=='single_own':opts=[own,{}]
                elif case=='single_received':opts=[{},received]
                elif case=='no_objects':opts=[{},{}]
                rec={'comparison_sources':[{'option':q} for q in opts]};base={'source_kind':'PRIVATE_COMPARISON'}
                snap=deepcopy((a,opts));result=_material_comparison_affect_basis(a,{'clock':20},rec,opts,base)
                if case in ('pair','reverse'):
                    expected=[q['material_investment_object'] for q in opts]
                    self.assertEqual(result['material_investment_objects'],expected)
                    self.assertEqual(result['material_affect_scope'],{'material_object_ref':'tile',
                        'paired_investment_refs':[q['investment_ref'] for q in expected]})
                    self.assertEqual(result['cue_terms'],['play'])
                    self.assertTrue(result['not_resolution_of_material_orientations'])
                    self.assertNotIn('material_investment_object',result)
                elif case in ('single_own','single_received'):
                    self.assertEqual(result['material_investment_object'],x if case=='single_own' else y)
                    self.assertNotIn('material_investment_objects',result)
                    self.assertEqual(result['cue_terms'],['old','play'] if case=='single_own' else ['play'])
                else:
                    self.assertIsNone(result)
                    self.assertEqual(base,{'source_kind':'PRIVATE_COMPARISON'})
                self.assertEqual((a,opts),snap)

if __name__=='__main__':unittest.main()
