"""Immutable local evidence. Positions survive repeated marks."""
from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
from fractions import Fraction
from hashlib import sha256
import json

from .base import Field, Move, Result


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def plain(x):
    if is_dataclass(x):
        return {f.name: plain(getattr(x, f.name)) for f in fields(x)}
    if isinstance(x, Fraction):
        return {'ratio': [x.numerator, x.denominator]}
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    return x


def encode(x):
    return json.dumps(plain(x), ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False).encode()


def digest(x):
    return sha256(encode(x)).hexdigest()


def form(items):
    numbers = {}
    return tuple(numbers.setdefault(x, len(numbers)) for x in items)


def distinct(items):
    return tuple(dict.fromkeys(items))


def valid_tuple(items, typ):
    return type(items) is tuple and all(type(x) is typ for x in items)


@dataclass(frozen=True, slots=True)
class Mark:
    at: int
    who: str
    ref: int
    slot: int
    word: str


@dataclass(frozen=True, slots=True)
class Use:
    source: Rule
    offset: int
    lo: int
    hi: int
    # The issued segment of a joint movement may be just its last position.
    first: int = 0

    @property
    def cut_slots(self):
        return self.source.slots[self.first + self.lo:self.first + self.hi]


@dataclass(frozen=True, slots=True)
class Rule:
    place: str
    pattern: tuple[int, ...]
    slots: tuple[int, ...]
    roles: tuple[int, ...]
    parts: tuple[Use, ...] = ()

    @property
    def key(self):
        return self.place, self.pattern

    def dependence(self):
        return (self.pattern, self.slots, self.roles,
                tuple((p.source.dependence(), p.offset, p.lo, p.hi, p.first)
                      for p in self.parts))

    def apply(self, items):
        return tuple(items[i] for i in self.slots)


@dataclass(frozen=True)
class View(Field):
    # A link is a consumed physical path, not a list of visible neighbours.
    track: str = ''
    moves: tuple[tuple[int, int], ...] = ()
    access: tuple[int, ...] = ()
    budget: int = 48
    load: int = 1
    outward: bool = True
    at: int = 0
    who: str = ''
    links: tuple[tuple[Mark, ...], ...] = ()

    ticks: int = 0
    held: int = 0
    rest: int = 0
    local: tuple[str, ...] = ()
    intervals: tuple[int, ...] = ()
    seen: tuple[int, ...] = ()
    echo: tuple[int, ...] = ()
    sites: tuple[View, ...] = ()
    silent: int = 0
    attend: tuple = ()
    observed: tuple = ()
    anchors: tuple | None = None
    sync: tuple = ()
    focal: tuple = ()

    @property
    def free(self):
        if self.ticks:
            return min(self.budget, self.ticks - self.held - self.rest)
        return self.budget

    @property
    def shape(self):
        return form(self.matter)

    @property
    def key(self):
        return self.place, self.shape

    def check(self):
        need(self.at == 0 and not self.who and not self.links, 'bound view')
        need(type(self.place) is str and self.place and type(self.track) is str, 'site')
        for words in (self.milieu, self.matter, self.beside, self.pulse):
            need(valid_tuple(words, str) and all(words), 'marks')
        need(not self.pulse, 'unbound impulse')
        need(self.handles is None or valid_tuple(self.handles, str), 'reach')
        need(type(self.outward) is bool, 'projection')
        need(type(self.budget) is int and self.budget >= 0 and
             type(self.load) is int and self.load > 0, 'bounds')
        for points in (self.x, self.y, self.sample, self.access):
            need(valid_tuple(points, int), 'points')
        need(len(self.x) == len(self.y) and
             (not self.x or len(self.x) == len(self.matter)), 'extent')
        need(type(self.silent) is int and self.silent >= 0, 'debit')
        need(not self.observed, 'bound observation')
        for seq in (self.attend, self.sync, self.focal):
            need(valid_tuple(seq, int), 'indices')
        need(not self.attend or (not self.outward and not self.moves and not self.sites
             and all(0 <= i < len(self.matter) for i in self.attend)), 'span')
        need(all(0<=i<len(self.matter) for i in self.focal), 'focal extent')
        need(self.anchors is None or valid_tuple(self.anchors, str), 'anchors')
        need(all(i > 0 for i in self.sync) and all(i >= 0 for i in self.echo), 'phase')
        need(len(set(self.access)) == len(self.access), 'duplicate access')
        need(all(type(x) is int and x >= 0 for x in (self.ticks, self.held, self.rest))
             and self.ticks >= self.held + self.rest, 'time')
        for seq, typ in ((self.intervals, int), (self.local, str), (self.seen, int), (self.echo, int),
                         (self.sites, View)):
            need(valid_tuple(seq, typ), 'sequence')
        need(all(i > 0 for i in self.intervals) and all(self.local) and
             len(set(self.local)) == len(self.local) and
             len(set(self.seen)) == len(self.seen), 'channels')
        need(not self.echo or len(self.echo) == len(self.seen), 'replies')
        if self.sites:
            need(len(self.sites) > 1 and not any((self.access, self.moves, self.matter,
                 self.sample, self.track, self.beside, self.intervals, self.seen))
                 and self.handles is None, 'field')
            need(len({(u.place,u.matter,u.milieu,u.held,u.rest) for u in self.sites}) == len(self.sites), 'duplicate')
            for u in self.sites:
                need(not (u.sites or u.attend)
                     and u.outward == self.outward and u.budget <= self.budget
                     and u.ticks == self.ticks,
                     'different cut')
                u.check()
        need(type(self.moves) is tuple, 'edges')
        for edge in self.moves:
            need(valid_tuple(edge, int) and len(edge) == 2 and
                 -1 <= edge[0] < len(self.matter) and
                 0 <= edge[1] < len(self.matter), 'edge')
        need(not self.moves or self.track, 'missing track')


@dataclass(frozen=True, slots=True)
class Opening:
    rule: Rule
    center: int
    witnesses: tuple[int, ...]
    basis: tuple[int, ...]
    cues: tuple[str, ...]
    previous: int
    reach: int
    misses: int
    missed: tuple[int, ...]
    gap: int
    proved: tuple[int, ...]
    distance: Fraction | None
    rate: Fraction | None
    closed: bool
    reversed: bool = False
    yield_ratio: Fraction = Fraction(1)
    tentative: bool = False


@dataclass(frozen=True, slots=True)
class Bid:
    opening: Opening
    slots: tuple[int, ...]
    parents: tuple[int, ...]
    sub: Use | None = None


@dataclass(frozen=True, slots=True)
class Trace:
    center: int
    evidence: tuple
    opposed: tuple
    pending: tuple
    pressure: Fraction
    falls: tuple
    gaps: tuple
    matched: tuple
    returns: tuple
    joined: tuple
    costs: tuple
    effort: int


@dataclass(frozen=True)
class Motion(Move):
    paths: tuple[tuple[Mark, ...], ...] = ()
    alternatives: tuple[Rule, ...] = ()
    cuts: tuple[tuple[int, int, int], ...] = ()
    bids: tuple[Bid, ...] = ()
    chosen: Bid | None = None
    openings: tuple[Opening, ...] = ()
    complete: bool = False
    frame: View | None = None
    traces: tuple[Trace, ...] = ()
    contour: tuple[int, ...] = ()
    shock: int = 0
    focus: int = 0
    discrepancy: int = 0
    withheld: tuple = ()
    prior: tuple = ()


def consequence(r):
    return tuple((k, (b > a) - (b < a)) for k, a, b in r.result.changes if a != b)


def changed(r):
    return bool(r.issued and any(a != b for _, a, b in r.result.changes))


def check_result(y, m, v):
    need(type(y) is Result and type(y.made) is bool and
         valid_tuple(y.strain, int) and valid_tuple(y.after, int), 'result')
    need(len(y.strain) in (0, 3), 'strain shape')
    need(len(v.sample) == len(y.after), 'sample shape')
    need(not y.made or (m.effort > 0 and m.target), 'empty exercise')
    need(type(y.changes) is tuple, 'difference')
    names = set()
    for c in y.changes:
        need(type(c) is tuple and len(c) == 3 and type(c[0]) is str
             and c[0] and c[0] not in names
             and all(type(z) is int for z in c[1:]), 'difference')
        names.add(c[0])
    need(set(v.local) <= names, 'missing channel')
