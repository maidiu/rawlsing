"""Attributed A-G23 pair court on H42 actual care and H41 maturation."""
import sys,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[4]
for p in (root/'WORKER_RETURNS'/'SOROK-P6-ONE-LIVING-HOUSE-R1',root/'SEAM'/'NEIGHBORMULCH',root/'SEAM'/'NEIGHBORMULCH'/'tests'):
    sys.path.insert(0,str(p))
from h43_ag23_pair_probe import PluralMotifs
