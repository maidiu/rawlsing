import unittest
from um_sorok_organism.historical_formation import (
    attach_comparison_formation_offers, attach_compared_formed_exercises,
    require_issued_private_integration)
from um_sorok_organism.types import canonical,copy

PAIR='historically_possible_compared_formed_exercises'
PRIVATE='historically_exercised_private_integration_sources'
A='acquisition_apprehension_ancestry'
B='prior_comparison_reconstitution_forms'

def size(x):return len(canonical(x).encode('utf-8'))

class ComparisonBudget(unittest.TestCase):
    def setUp(self):
        self.packet={'experience':{'id':'current'},'precedent':'intact'}
        self.pair={'basis_ref':'pair','actual_exercises':[{'id':'first'},{'id':'second'}]}
        self.private={'id':'private','receiving':{'project_ref':'project','own_sign_refs':['sign']},'actual_private_articulation':'é'}

    def test_both_base_rows_precede_optional_ancestry(self):
        expected={**self.packet,PAIR:[self.pair],PRIVATE:[self.private]}
        pairs=[{**self.pair,A:['x'*1000]}];privates=[{**self.private,B:['y'*1000]}]
        before=copy([self.packet,pairs,privates])
        self.assertEqual(attach_comparison_formation_offers(self.packet,pairs,privates,raw_cap=size(expected)),expected)
        self.assertEqual([self.packet,pairs,privates],before)
        full={**self.packet,PAIR:pairs,PRIVATE:privates}
        self.assertEqual(attach_comparison_formation_offers(self.packet,pairs,privates,raw_cap=size(full)),full)

    def test_oversize_source_skipped_not_truncated_and_unissued_ref_refused(self):
        big={**self.private,'id':'too-big','actual_private_articulation':'é'*1000}
        expected={**self.packet,PRIVATE:[self.private]}
        out=attach_comparison_formation_offers(self.packet,[],[big,self.private],raw_cap=size(expected))
        self.assertEqual(out,expected)
        def candidate(ref):return {'kind':'ADD_FORM','formation_basis':{'exercised_private_integration_source_ref':ref}}
        require_issued_private_integration([candidate('private')],out[PRIVATE])
        with self.assertRaisesRegex(ValueError,'UNISSUED_EXERCISED_PRIVATE_INTEGRATION'):
            require_issued_private_integration([candidate('too-big')],out[PRIVATE])
        self.assertEqual(attach_comparison_formation_offers(self.packet,[],[self.private],raw_cap=size(expected)-1),self.packet)

    def test_pair_wrapper_and_existing_owner_key(self):
        pairs=[{**self.pair,A:['one']}]
        self.assertEqual(attach_compared_formed_exercises(self.packet,pairs),attach_comparison_formation_offers(self.packet,pairs,[]))
        prior={**self.packet,PAIR:[self.pair]}
        self.assertEqual(attach_comparison_formation_offers(prior,pairs,[self.private]),{**prior,PRIVATE:[self.private]})

if __name__=='__main__':unittest.main()
