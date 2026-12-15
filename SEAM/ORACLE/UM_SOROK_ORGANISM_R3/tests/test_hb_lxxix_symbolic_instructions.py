import copy
import unittest
from um_sorok_organism.model_provider import symbolic_development_instructions


class SymbolicDevelopmentInstructions(unittest.TestCase):
    def test_no_unissued_family(self):
        for packet in ({}, {'historically_possible_recurrent_formations': []},
                       {'historically_possible_symbolic_recognitions': {'id':'invalid'}},
                       {'historically_possible_symbolic_participations': None}):
            self.assertEqual(symbolic_development_instructions(packet), '')

    def test_exact_candidate_family(self):
        families=(('recurrent_formations','recurrent_configuration_basis_ref'),
                  ('symbolic_recognitions','symbolic_recognition_basis_ref'),
                  ('symbolic_participations','symbolic_participation_basis_ref'))
        for family,field in families:
            rules=symbolic_development_instructions({'historically_possible_'+family:[{'id':'issued'}]})
            self.assertIn(field,rules)
            self.assertIn('ADD_FORM',rules)
            for other,other_field in families:
                if other!=family:self.assertNotIn(other_field,rules)

    def test_recognition_preserves_no_means_and_recursive_source(self):
        rules=symbolic_development_instructions({'historically_possible_symbolic_recognitions':[{}]})
        for fragment in ('retain_current_receipt_witness true','MEDIATOR','FROM_NEW_FORM',
                         'ACTUALLY_FORMED_SYMBOLIC_PARTICIPATION','enables []','No synonym assumption'):
            self.assertIn(fragment,rules)

    def test_combined_rules_once_no_payload_or_mutation(self):
        packet={'historically_possible_'+key:[{'id':'secret-payload-marker'}]*2 for key in
                ('recurrent_formations','symbolic_recognitions','symbolic_participations')}
        original=copy.deepcopy(packet)
        rules=symbolic_development_instructions(packet)
        self.assertEqual(packet,original)
        self.assertNotIn('secret-payload-marker',rules)
        for field in ('recurrent_configuration_basis_ref','symbolic_recognition_basis_ref',
                      'symbolic_participation_basis_ref'):
            self.assertEqual(rules.count(field),1)
        self.assertIn('[mediator_ref,target_ref]',rules)
        self.assertIn('retain_named_prior_episode_witnesses true',rules)


if __name__=='__main__':unittest.main()
