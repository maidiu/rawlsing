"""Candidate generation on one admitted S04 projection. No row recovery.

A state is kept as canonical JSON, preserving the owner's typed distinctions.
The predictor is an exploratory challenger, never a substitute distribution.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from math import comb
from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next.pre553_s04_general_joint_algebra import S04ProjectionAnswer
from mastra.families import Held


@dataclass(frozen=True)
class Pattern:
    predictors: tuple
    loss: F
    # Each populated branch, including singletons. One cell can challenge a rule.
    counts: dict


@dataclass(frozen=True)
class Forecast:
    target: int
    receipt: object
    baseline: Pattern
    best: Pattern
    visited: tuple
    remaining_by_order: dict
    # Within-sample deletion sensitivity, NOT independent validation.
    gain: F


def cells(answer):
    if type(answer) is not S04ProjectionAnswer:
        raise TypeError("S04 projection required")
    m = answer.material()
    if m["state"] != "OBSERVED_FULL_CASE_SUPPORT":
        raise Held(m["state"])
    return [(tuple(map(canonical_json, c["output_states"])), c["raw_count"])
            for c in m["complete_output_cells"]]


def partition(rows, target, axes, k):
    """Laplace-smoothed leave-one-out multiclass Brier. O(positive cells)."""
    bins = defaultdict(Counter)
    for row, n in rows:
        bins[tuple(row[i] for i in axes)][row[target]] += n
    cost = F()
    total = 0
    for counts in bins.values():
        n = sum(counts.values())
        total += n
        denom = n - 1 + k
        squares = sum((x+1)**2 for x in counts.values()) + k - len(counts)
        for x in counts.values():
            # Withhold one case of the true class before scoring its forecast.
            cost += x * F(denom**2 - 2*x*denom + squares - 2*x - 1, denom**2)
    return Pattern(axes, cost/total, dict(bins))


def forecast(answer, target, predictors, *, budget, max_order=None):
    """Interleave orders, retaining zero-gain and unvisited dispositions."""
    rows = cells(answer)
    width = len(rows[0][0])
    if (type(target) is not int or not 0 <= target < width or
            any(type(i) is not int or not 0 <= i < width or i == target for i in predictors)
            or len(set(predictors)) != len(predictors) or budget < 0):
        raise ValueError("invalid predictor/target or budget")
    k = len({r[target] for r, _ in rows})
    positive = [(r,n) for r,n in rows if n]
    best = base = partition(positive,target,(),k)
    pending = {i: comb(len(predictors), i) for i in range(1,len(predictors)+1)}
    streams = {i: combinations(predictors,i) for i in pending if max_order is None or i <= max_order}
    visited = []
    while streams and len(visited) < budget:
        for i in tuple(streams):
            axes = next(streams[i], None)
            if axes is None:
                del streams[i]
                continue
            p = partition(positive,target,axes,k)
            pending[i] -= 1
            visited.append((axes,p.loss))
            if (p.loss,len(axes),axes) < (best.loss,len(best.predictors),best.predictors):
                best = p
            if len(visited) == budget:
                break
    return Forecast(target, answer.ref, base, best, tuple(visited), pending, base.loss-best.loss)


def exceptions(answer, forecast):
    """Each class below the branch mode, with intact branch ancestry."""
    if forecast.receipt != answer.ref:
        raise ValueError("forecast from different observation")
    for values, counts in forecast.best.counts.items():
        for y, n in counts.items():
            if n < max(counts.values()):
                yield dict(zip(forecast.best.predictors,values)), y, n


def incidence(workspace,axis,given):
    """Simultaneous incidence and multiplicity for admitted whole selections.

    Never decompose ordered/repeated acts as if they were set choices.
    Support fractions denominator is people, not selections.
    """
    from rawlsing_next.pre553_s04_general_joint_algebra import S04Projection
    answer = workspace.query(S04Projection((axis,),given))
    topology = workspace._material["full_query_target_topology"]["components"][axis]["topology"]
    if topology not in ("UNORDERED_MULTISELECT_SET","MULTISELECT","UNORDERED_MULTISELECT"):
        raise Held("option incidence requires selection topology")
    m = answer.material()
    if m["state"]!="OBSERVED_FULL_CASE_SUPPORT":
        raise Held(m["state"])
    people, mentions = Counter(), Counter()
    for cell in m["complete_output_cells"]:
        pattern = cell["output_states"][0]
        if not isinstance(pattern,list):
            raise Held("no explicit selection pattern")
        n = cell["raw_count"]
        for option,k in Counter(map(canonical_json,pattern)).items():
            people[option] += n
            mentions[option] += k*n
    return answer,people,mentions
