"""Isolated class substitution of astra_engage_iii.Participant into graduated astra_reopen kernel groups."""
import importlib
import inspect
import json
from pathlib import Path
import sys

D = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(D / 'astra_reopen'), str(D)]
import nucleus
from astra_engage_iii import Participant

if (
    Participant is nucleus.Participant
    or Path(inspect.getfile(Participant)).resolve() != D / 'astra_engage_iii/participant_p3.py'
    or Path(nucleus.__file__).resolve() != D / 'astra_reopen/nucleus.py'
):
    raise RuntimeError('SUBSTITUTION_ORIGIN')
nucleus.Participant = Participant
(group,) = sys.argv[1:]
if group not in ('inherit_all', 'regression', 'priority', 'confront'):
    raise ValueError(group)
target = importlib.import_module(group)
if group == 'inherit_all':
    target.PRELUDE += (
        f"; sys.path.insert(0,{str(D)!r}); from astra_engage_iii import Participant; "
        "nucleus.Participant=departure.Participant=return_kernel.Participant=Participant; "
        "import inspect; from pathlib import Path; "
        f"Path(inspect.getfile(Participant)).resolve()==Path({str(D/'astra_engage_iii/participant_p3.py')!r}) "
        "or sys.exit('bad origin')"
    )
elif target.nucleus.Participant is not Participant:
    raise RuntimeError('HARNESS_LOADED_CONTROL')
value = target.run()
if nucleus.Participant is not Participant:
    raise RuntimeError('HARNESS_REPLACED_CANDIDATE')
print(json.dumps(value, sort_keys=True, allow_nan=False))
