"""A-G20 cumulative owner rebase: same affect and motif transform in two lives."""
import sys,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(root/'WORKER_RETURNS'/'SOROK-P6-ONE-LIVING-HOUSE-R1'))
sys.path.insert(0,str(root/'SEAM'/'NEIGHBORMULCH'))
import h38_ag20_probe

class MutableAffectiveMotif(unittest.TestCase):
    def test_actual_mutable_affect_and_motif(self):
        h38_ag20_probe.Compound().test_compound()
