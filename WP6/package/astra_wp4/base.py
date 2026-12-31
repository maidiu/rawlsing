"""Bind the isolated export and refuse mixed origins."""
from pathlib import Path
import sys

_root = Path(__file__).resolve().parents[1].joinpath('base')
_names = {
    'astra_reopen': ('nucleus', 'surfaces'),
    'astra_reciprocal': ('material',),
    'astra_r102': ('person', 'germ', 'ruh', 'relation'),
}
_paths = sys.path[:]
try:
    sys.path[:0] = [str(_root.joinpath(d)) for d in _names]
    from nucleus import History, Participant as Origin, Participation
    from germ import Center, Gate, View as Field, Motion as Move, Receipt, Result
    from person import Attempt
    from relation import solve
    for d, names in _names.items():
        for n in names:
            if Path(sys.modules[n].__file__).resolve() != _root.joinpath(d,n + '.py'):
                raise ImportError(n)
finally:
    sys.path[:] = _paths
