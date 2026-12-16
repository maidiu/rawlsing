from dataclasses import dataclass
from fractions import Fraction as F
from typing import Hashable


@dataclass(frozen=True)
class Basis:
    target: str
    time: str
    measure: str
    alignment: str
    # A finite frame needs actual common membership and count, never just N.
    frame: tuple[str, int] | None = None

    def __post_init__(self):
        if not all((self.target, self.time, self.measure, self.alignment)):
            raise ValueError("unqualified target")
        if self.frame is not None and (not self.frame[0] or
                type(self.frame[1]) is not int or self.frame[1] <= 0):
            raise ValueError("finite membership")


@dataclass(frozen=True)
class Event:
    axes: tuple[str, ...]
    cells: frozenset[tuple[Hashable, ...]]


def match(**values):
    return Event(tuple(values), frozenset([tuple(values.values())]))


@dataclass(frozen=True)
class Bound:
    basis: Basis
    source: str
    event: Event
    lo: F
    hi: F
    given: Event = match()
