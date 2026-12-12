"""H235: actual household feeding plus existing shared-owner sign retention."""
import unittest
from tests import test_h227_household_nourishment_reception as native

class ExistingSecondaryConsumer(unittest.TestCase):
    def test_actual_anonymous_tactile_receipt_not_bare_projection(self):
        native.HouseholdNourishmentReception().matched_course(joined=True)

    def test_actual_responsive_feeding_receipt_retains_signal_as_own_act(self):
        native.HouseholdNourishmentReception().matched_course(joined=True,responsive=True)
