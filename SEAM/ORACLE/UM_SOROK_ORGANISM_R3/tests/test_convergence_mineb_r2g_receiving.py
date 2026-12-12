"""MINE-B wider controlled histories, including own-current-receipt standing."""
import json
import unittest
from test_convergence_mineb_r2e_receiving import MineBReceiving as _MineBReceiving
class MineBWiderReceiving(unittest.TestCase):
    run_court=_MineBReceiving.run_court
    def test_interruption_response(self):
        self.run_court("hb187_interruption.py")
    def test_retained_course_reentry(self):
        self.run_court("hb188_reentry.py")
    def test_reciprocal_formation(self):
        self.run_court("hb189_reciprocal_formation.py")
    def test_own_current_receipt(self):
        self.run_court("mineb_own_receipt_court.py")
del _MineBReceiving
