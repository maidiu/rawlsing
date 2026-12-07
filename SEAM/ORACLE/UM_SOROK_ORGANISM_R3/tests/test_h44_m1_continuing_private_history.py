"""Attributed A-G24 developmental/private-memory and access courts."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[4]
for p in (root/'WORKER_RETURNS'/'SOROK-P6-ONE-LIVING-HOUSE-R1',root/'SEAM'/'NEIGHBORMULCH',root/'SEAM'/'NEIGHBORMULCH'/'tests'):
    sys.path.insert(0,str(p))
from h44_ag24_life_probe import WholeLife
from h44_ag24_access_probe import DurableAccess
from h45_detached_arrangement_formation import *
from h46_detached_residential_selector import *
