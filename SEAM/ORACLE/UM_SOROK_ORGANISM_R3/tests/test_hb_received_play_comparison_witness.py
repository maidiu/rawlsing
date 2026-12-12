"""HB XXV comparison-source join; no actual selected comparison.

The deeper material standing result is controlled. The source witness and
received-memory dispatch are native functions. No access transitions used.
"""
import unittest
from copy import deepcopy
from unittest.mock import patch
from test_hb_received_play_reflection import fixture
from um_sorok_organism.types import stable_id
from um_sorok_organism.reflective_regulation import (
    _historical_material_investment_object,_comparison_source_witness)

class HBReceivedPlayComparisonWitness(unittest.TestCase):
    def test_typed_received_variant_preserves_memory_only_base(self):
        for case in ('intact','base_only','past_clock','wrong_location','wrong_event','wrong_exp',
                     'wrong_cue','forged_object','mixed_variant','wrong_id','cut_ancestry',
                     'ordinary_substitution','foreign_actor','unrelated_memory'):
            with self.subTest(case=case):
                a,m,r=fixture();w=m['received_event_memory']
                with patch('um_sorok_organism.material_investments.material_investment_standing',return_value=True):
                    obj=_historical_material_investment_object(a,m,r['id'])
                self.assertIsNotNone(obj)
                o={'actor':'a','as_of_clock':20,'location':'elsewhere','memory_ref':m['id'],
                   'memory_event_ref':m['origin'][0],'memory_experience_ref':m['experience'],
                   'historical_received_cue_refs':[w['sign_ref']],'affect_ref':None,
                   'possible_means':['REFLECT'],'comparison_source_location':w['location'],
                   'received_event_memory':deepcopy(w),'material_investment_object':obj}
                if case=='base_only':o.pop('material_investment_object')
                elif case=='past_clock':o['as_of_clock']=11
                elif case=='wrong_location':o['comparison_source_location']='wrong'
                elif case=='wrong_event':o['memory_event_ref']='wrong'
                elif case=='wrong_exp':o['memory_experience_ref']='wrong'
                elif case=='wrong_cue':o['historical_received_cue_refs']=['wrong']
                elif case=='forged_object':obj['investment_digest']='forged'
                elif case=='mixed_variant':o['relation_object']={}
                elif case=='ordinary_substitution':m.pop('received_event_memory');o.pop('received_event_memory')
                elif case=='foreign_actor':o['actor']='other'
                elif case=='unrelated_memory':o['memory_ref']='other'
                o['rehearsal_id']=stable_id('private_rehearsal_option',o) if case!='wrong_id' else 'forged'
                snap=deepcopy(a)
                with patch('um_sorok_organism.material_investments.material_investment_standing',
                           return_value=case!='cut_ancestry'):
                    result=_comparison_source_witness(a,'a',o)
                if case in ('intact','base_only'):
                    self.assertEqual(result['option'],o)
                    self.assertIsNone(result['episode_digest'])
                else:self.assertIsNone(result)
                self.assertEqual(a,snap)

if __name__=='__main__':unittest.main()
