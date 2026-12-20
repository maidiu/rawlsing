"""Attributed A-G22 courts, now joined to actual M1 H40 and M2 H43."""
import sys, unittest
from pathlib import Path
root=Path(__file__).resolve().parents[4]
for path in (root/'WORKER_RETURNS'/'SOROK-P6-ONE-LIVING-HOUSE-R1',root/'SEAM'/'NEIGHBORMULCH',root/'SEAM'/'NEIGHBORMULCH'/'tests'):
    sys.path.insert(0,str(path))
import h41_ag22_bridge_probe, h41_ag22_culture_probe

def load_tests(loader, tests, pattern):
    for mod in (h41_ag22_bridge_probe,h41_ag22_culture_probe):
        tests.addTests(loader.loadTestsFromModule(mod))
    return tests
