"""HARMONIZER-B H31 attributed court, rebased on H36 and M2 H39."""
import sys, unittest
from pathlib import Path
root=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(root/'WORKER_RETURNS'/'SOROK-P6-ONE-LIVING-HOUSE-R1'))
sys.path.insert(0,str(root/'SEAM'/'NEIGHBORMULCH'))
import h37_h31b_probe

class DirectAdultReconstitution(unittest.TestCase):
    def test_two_historical_entrances(self):
        h37_h31b_probe.Court().test_entrances()
