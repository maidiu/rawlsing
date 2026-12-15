"""Detached discovery of defeasible report implications and public routes.

No inferred institution, exposure, population estimate or source admission.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from json import loads

from mastra.families import Held
from mastra.predict import cells
from mastra.rivals import _positions


@dataclass(frozen=True)
class Contrast:
    position: tuple
    cases: int
    successes: int
    covered: int
    marked: int

    @property
    def exception_rate(self):
        return Fraction(self.successes-self.covered, self.successes) if self.successes else None

    @property
    def reverse(self):
        return Fraction(self.covered, self.marked) if self.marked else None


@dataclass(frozen=True)
class Break:
    outcome: str
    markers: tuple
    root: Contrast
    local: Contrast
    parents: tuple


@dataclass(frozen=True)
class SearchResult:
    axes: tuple
    receipt: object
    readings: tuple
    positions: tuple
    tolerance: Fraction
    breaks: tuple
    # Counts refer to directed disjunctions, not independent tests.
    considered: int
    subsumed: int
    unvisited: int
    atlas: object


def discover_breaks(study, panel, *, tolerance, budget=256, extent_budget=128):
    """Find minimal near-necessary alternatives that fail inside a position.

    Search all non-position outcomes in round-robin order within each arity.
    Supersets of a pooled cover cannot be *minimal* pooled covers. No
    predictor-score cut or majority-only descent. All counts are full-case.
    """
    axes = tuple(panel)
    positions = tuple(study.positions)
    if (type(tolerance) is not Fraction or not 0 <= tolerance < 1 or
            type(budget) is not int or budget < 1 or type(extent_budget) is not int
            or extent_budget < 1 or axes not in study.panels or not positions
            or not set(positions) <= set(axes)):
        raise ValueError("learned panel, positions, finite budgets and exact tolerance required")
    study._roles(axes)
    targets = tuple(a for a in axes if a not in positions)
    if len(targets) < 2:
        raise ValueError("need at least two report axes")
    answer = study.panels[axes].receipt
    rows = cells(answer)
    for a in targets:
        study._partition(a, {row[axes.index(a)] for row,n in rows})
    # One bit per observed full cell. Bits stand for weighted-by-count
    # configurations, not respondent identities.
    support = [(dict(zip(axes,c)), n) for c,n in rows if n]
    positive = {a:sum(1 << i for i,(c,n) in enumerate(support)
                      if c[a] in study.meanings[a].positive) for a in targets}

    def mass(mask):
        total = 0
        while mask:
            bit = mask & -mask
            total += support[bit.bit_length()-1][1]
            mask ^= bit
        return total

    # All outcomes share the same extent search. Event counts on the
    # atlas refer only to its explicitly named anchor.
    anchor = targets[0]
    atlas,names = _positions(study,axes,anchor,loads(min(study.meanings[anchor].positive)),
                             positions,extent_budget)
    contexts = {}
    def extent(pos):
        if pos not in contexts:
            contexts[pos] = sum(1 << i for i,(c,n) in enumerate(support)
                                if all(c[k]==v for k,v in pos))
        return contexts[pos]
    locations = tuple(tuple((names[j],v) for j,v in m.generator) for m in atlas.motifs)
    minima = defaultdict(list)
    found = []
    seen = skipped = 0
    size = len(targets)
    opportunity = size * (2**(size-1)-1)

    def candidates():
        for arity in range(1,size):
            streams = {a:combinations([b for b in targets if b!=a],arity) for a in targets}
            for group in zip(*streams.values()):
                yield from zip(targets, group)

    for a,markers in candidates():
        if seen+skipped >= budget:
            break
        if any(prev.issubset(markers) for prev in minima[a]):
            skipped += 1
            continue
        seen += 1
        marked = 0
        for b in markers:
            marked |= positive[b]

        def measure(pos):
            mask = extent(pos)
            success = mask & positive[a]
            return Contrast(pos,mass(mask),mass(success),mass(success & marked),mass(mask & marked))

        root = measure(())
        if not root.successes or root.exception_rate > tolerance:
            continue
        minima[a].append(frozenset(markers))
        if root.covered == root.successes:
            continue
        for pos in locations:
            if not pos:
                continue
            local = measure(pos)
            if not local.successes or local.exception_rate <= tolerance:
                continue
            # A deleted literal may give an extent already named differently.
            parents = []
            for i in range(len(pos)):
                parent = pos[:i]+pos[i+1:]
                parents.append(measure(parent))
            if all(p.exception_rate <= tolerance for p in parents):
                found.append(Break(a,markers,root,local,tuple(parents)))
    if study._read(axes)["answer"].ref != answer.ref:
        raise Held("discovery grounds changed")
    return SearchResult(axes,answer.ref,tuple(study.meanings[a] for a in axes),
                        positions,tolerance,tuple(found),seen,skipped,
                        opportunity-seen-skipped,atlas)
