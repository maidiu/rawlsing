"""H235: actual household feeding plus existing shared-owner sign retention."""
import unittest
from tests import test_h227_household_nourishment_reception as native

class ExistingSecondaryConsumer(unittest.TestCase):
    def test_actual_anonymous_tactile_receipt_not_bare_projection(self):
        native.HouseholdNourishmentReception().matched_course(joined=True)
