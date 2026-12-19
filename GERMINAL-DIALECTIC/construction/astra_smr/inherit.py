"""Rerun the untouched predecessor with the extended participant, in this process."""
import runpy
import sys
from pathlib import Path

from interval import Participant
import person
import world

if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1] / 'astra_r102'
    person.Person = world.Person = Participant
    sys.path.insert(0, str(root))
    runpy.run_path(str(root / 'verify.py'), run_name='__main__')
