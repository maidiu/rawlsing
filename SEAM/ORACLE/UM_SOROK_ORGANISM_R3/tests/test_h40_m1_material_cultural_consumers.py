"""Owner adoption of M2 H43's attributed actual selected-action consumers.

The original detached fixtures are preserved byte-for-byte. Discover these
courts on the common unittest path instead of silently losing their execution.
"""
import importlib
import sys
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(root / 'WORKER_RETURNS' / 'SOROK-P6-ONE-LIVING-HOUSE-R1'))
sys.path.insert(0, str(root / 'SEAM' / 'NEIGHBORMULCH'))
sys.path.insert(0, str(root / 'SEAM' / 'NEIGHBORMULCH' / 'tests'))


def load_tests(loader, tests, pattern):
    for name in ('h36_detached_surface_history', 'h36_detached_whole_ordinary_life',
                 'h41_detached_cultural_recruitment', 'h43_detached_cultural_household',
                 'h39_detached_dependent_selector', 'h40_detached_household_selector',
                 'h42_detached_care_selector'):
        tests.addTests(loader.loadTestsFromModule(importlib.import_module(name)))
    return tests
