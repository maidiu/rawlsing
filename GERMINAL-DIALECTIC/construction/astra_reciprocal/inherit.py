"""Rerun the untouched predecessor with the extended participant, in this process."""
import runpy
import sys
from pathlib import Path

from reciprocal import Participant

root = Path(__file__).resolve().parents[1] / 'astra_r102'
if str(root) not in sys.path:
    sys.path.insert(0, str(root))
import person
import world

if __name__ == '__main__':
    person.Person = world.Person = Participant
    runpy.run_path(str(root / 'verify.py'), run_name='__main__')
