"""Owner rebase of HARMONIZER-A AG17's actual eight-arm historical comparison."""
import unittest
from h34_ag17_probe import run

class ActualPrivateComparison(unittest.TestCase):
    def test_eight_actual_courses(self):
        run()
