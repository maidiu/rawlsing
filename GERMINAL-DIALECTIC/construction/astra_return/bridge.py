"""Bind the continuing household to the next participant in this process."""
from pathlib import Path
import sys

PREVIOUS = Path(__file__).resolve().parent.parent / 'astra_reciprocal'
sys.path.insert(0, str(PREVIOUS))
import reciprocal
import return_kernel

Participant = return_kernel.Participant
reciprocal.Participant = Participant
from return_to_work import continuation, subsequent, M, R, PAGE, DESK, FAC
from household import Participant as Resident

if Resident is not Participant:
    raise RuntimeError('household already bound to another participant')
