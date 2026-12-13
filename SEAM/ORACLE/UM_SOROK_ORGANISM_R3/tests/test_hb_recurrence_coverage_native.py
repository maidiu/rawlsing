"""Native-receipt fixture court for qualified recurrence observation coverage."""
from copy import deepcopy
import unittest
from tests.test_hb_native_recurrence_receipts import fixture
from um_sorok_organism.slow_recurrence import situated_recurrence_context


class RecurrenceCoverageNativeCourt(unittest.TestCase):
    def test_missing_family_not_changed_configuration(self):
        actor, experience = fixture()
        baseline, = situated_recurrence_context(actor, experience, 'e14')
        self.assertIs(baseline['current_matches'], False)
        for family in ('historical_pressure_context_analytic_only',
                       'situated_coactivation_analytic_only'):
            with self.subTest(family=family):
                cut = deepcopy(actor)
                cut['evidence_paths'][-1].pop(family)
                before = deepcopy(cut)
                result, = situated_recurrence_context(cut, experience, 'e14')
                self.assertIsNone(result['current_matches'])
                self.assertEqual(result['current_comparison_status'],
                                 'DIFFERENT_RECEIPT_FAMILY_COVERAGE_NOT_PSYCHIC_CONTRAST')
                self.assertEqual(result['prior_support'], baseline['prior_support'])
                self.assertEqual(cut, before)


if __name__ == '__main__':
    unittest.main()
