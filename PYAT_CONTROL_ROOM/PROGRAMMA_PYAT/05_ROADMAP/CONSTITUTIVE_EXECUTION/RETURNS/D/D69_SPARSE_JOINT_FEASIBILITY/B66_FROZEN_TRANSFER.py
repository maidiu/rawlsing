from dataclasses import dataclass
from fractions import Fraction as F

@dataclass(frozen=True)
class Hypothesis:
    condition: tuple
    event: tuple
    rival: tuple
    p: F
    q: F
    direction: int
    training_n: int
    training_y: int
    internal_supported: int
    internal_replicated: int


@dataclass(frozen=True)
class Frozen:
    frame: str
    digest: str
    domains: tuple
    hypotheses: tuple
    grade: str='FROZEN_EXPLORATORY_PREDICTIONS'


def _state(v):
    if type(v) not in (int,str): raise ValueError('freeze supports exact integer/string states')
    return [type(v).__name__,v]
