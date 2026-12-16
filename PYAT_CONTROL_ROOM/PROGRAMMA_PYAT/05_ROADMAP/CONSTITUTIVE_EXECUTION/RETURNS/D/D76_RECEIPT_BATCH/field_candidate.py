"""Historical alternatives under supplied, independent, finite institution rules.

All results are conditional on the supplied opportunity set. A course is a
conjunction of dated activities. There is no propensity or encounter model.
"""
from collections import Counter
from copy import copy
from dataclasses import asdict, dataclass, field, replace
from hashlib import sha256
from json import dumps
from types import MappingProxyType
from itertools import chain
from typing import Mapping
import z3 as z
from mastra.families import Held


@dataclass(frozen=True)
class Activity:
    key: str
    at: int
    parties: tuple[str, ...]
    source: str
    uses: Mapping[str, int] = field(default_factory=dict)
    yields: Mapping[str, int] = field(default_factory=dict)
    requires: Mapping[str, int] = field(default_factory=dict)
    burdens: Mapping[str, int] = field(default_factory=dict)
    veto: tuple[str, ...] = ()
    # One controller can withhold this activity. A legally protected route
    # need have no veto, even if the same institution supplies it.
    admitted: bool | None = True
    admission_known_at: int = 0
    excludes: tuple[str, ...] = ()


@dataclass(frozen=True)
class Record:
    """Evidence about particular decisions through an inclusive activity tick."""
    scope: tuple
    through: int
    decisions: tuple[tuple[str, bool], ...]
    source: str


@dataclass(frozen=True)
class Prefix:
    record: Record
    # A compatible completion, not an assertion of unobserved events.
    occurred: frozenset
    remaining: tuple


@dataclass(frozen=True)
class Route:
    activities: frozenset
    burdens: dict
    vetoes: frozenset
    unresolved: frozenset
    dependencies: tuple


@dataclass(frozen=True)
class Options:
    state: str
    routes: tuple[Route, ...]
    exhaustive: bool
    # Minimal coalitions whose joint withdrawal cuts ALL optimistic routes.
    cuts: tuple | None
    scope: tuple


def minimal_hits(edges, budget):
    """Incremental transversal with subsumption. Empty edge is immune."""
    candidates = {frozenset()}
    for edge in sorted(set(edges), key=len):
        next_sets = set()
        for c in candidates:
            additions = (c,) if c & edge else (c | {v} for v in edge)
            for a in additions:
                if any(k <= a for k in next_sets):
                    continue
                next_sets = {k for k in next_sets if not a < k}
                next_sets.add(a)
                if len(next_sets) > budget:
                    return None
        candidates = next_sets
    return tuple(sorted(candidates, key=lambda c: (len(c), sorted(c))))


class Field:
    """One supplied site/history edition. No missing activity is inferred.

    Initial stocks, renewals and permission predicates are scenario premises.
    Record unavoidable events via committed. Units are explicitly named per
    resource, bearer and arena by the caller. Outputs mature next period.
    """
    def __init__(self, site, edition, as_of, stocks, activities, *, committed=()):
        activities = tuple(activities)
        committed = tuple(committed)
        body = [stocks, [asdict(a) for a in activities],sorted(committed)]
        self.scope = (site, edition, as_of, sha256(dumps(body,sort_keys=True).encode()).hexdigest())
        if not site or not edition:
            raise ValueError("site and history edition required")
        self.rules = {}
        for a in activities:
            if not a.key or not a.source or not a.parties or a.key in self.rules:
                raise ValueError("unbound or duplicate activity")
            if a.admitted is not None and type(a.admitted) is not bool:
                raise ValueError("admission")
            self.rules[a.key] = replace(a, **{k:MappingProxyType(dict(getattr(a,k)))
                                              for k in ("uses","yields","requires","burdens")})
        if not self.rules:
            raise ValueError("no supplied scope")
        self.rules = MappingProxyType(self.rules)
        self.initial = MappingProxyType(dict(stocks))
        self.prefix = None
        self.obligations = self.committed = frozenset(committed)
        if not self.committed <= self.rules.keys():
            raise ValueError("unbound commitment")
        inputs = [stocks] + [v for a in self.rules.values()
                             for v in (a.uses, a.yields, a.requires, a.burdens)]
        if any(type(x) is not int or x < 0 for m in inputs for x in m.values()):
            raise ValueError("nonnegative integral units required")
        resources = set(chain.from_iterable(m for a in self.rules.values()
                                            for m in (a.uses, a.yields, a.requires)))
        if resources - stocks.keys():
            raise ValueError("unknown initial stock cannot default to zero")
        self.choices = x = {k: z.Bool(f"activity_{i}") for i, k in enumerate(self.rules)}
        self.unknown = set()
        self.solver = z.Solver()
        self.solver.set(timeout=10000)
        add = self.solver.add
        for k, a in self.rules.items():
            if a.admission_known_at > as_of or a.admitted is None:
                self.unknown.add(k)
            elif not a.admitted:
                add(z.Not(x[k]))
            if k in self.committed:
                add(x[k])
            for j in a.excludes:
                add(z.Not(z.And(x[k], x[j])))
        balances = dict(stocks)
        self._updates = []
        dated = {}
        for a in self.rules.values():
            dated.setdefault(a.at, []).append(a)
        for t in sorted(dated):
            now = dated[t]
            for a in now:
                for r, amount in a.requires.items():
                    add(z.Implies(x[a.key], balances[r] >= amount))
            spending, gaining = {}, {}
            for a in now:
                for r, amount in a.uses.items():
                    spending.setdefault(r, []).append((a.key, amount))
                for r, amount in a.yields.items():
                    gaining.setdefault(r, []).append((a.key, amount))
            for r in set(chain.from_iterable([*a.uses, *a.yields] for a in now)):
                spend = sum(z.If(x[k], amount, 0) for k, amount in spending.get(r, ()))
                gain = sum(z.If(x[k], amount, 0) for k, amount in gaining.get(r, ()))
                if not isinstance(spend, int):
                    add(balances[r] >= spend)
                balances[r] = balances[r] - spend + gain
                self._updates.append((t,r,balances[r]))
        if not self._sat():
            raise ValueError("inconsistent supplied history")

    def _sat(self, *assumptions):
        result = self.solver.check(*assumptions)
        if result == z.unknown:
            raise Held(self.solver.reason_unknown())
        return result == z.sat

    def capacity(self, demands, *, withdrawn=()):
        """Simultaneous reach of position-specific demands, ignoring prevalence.

        A role offers a disjunction of acceptable courses. A course requires
        all its named activities. Optimise the number jointly supportable,
        with no selection law over feasible beneficiaries.
        """
        if not demands or any(not paths or any(not path for path in paths)
                              for paths in demands.values()):
            raise ValueError("nonempty role alternatives required")
        reached = {name:z.Or(*(z.And(*(self.choices[k] for k in path)) for path in paths))
                   for name,paths in demands.items()}
        revoked = {k for k,a in self.rules.items()
                   if k not in self.committed and set(withdrawn).intersection(a.veto)}
        def maximum(blocked):
            restrictions = [z.Not(self.choices[k]) for k in blocked]
            if not self._sat(*restrictions):
                return None
            low,high = 0,len(reached)
            while low<high:
                n = (low+high+1)//2
                if self._sat(*restrictions,z.AtLeast(*reached.values(),n)):
                    low = n
                else:
                    high = n-1
            return low
        conservative = maximum(revoked | self.unknown)
        optimistic = maximum(revoked) if self.unknown else conservative
        return conservative,optimistic
