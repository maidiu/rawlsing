"""Universal time-indexed structural trajectories, persistence and interventions.

Uses arbitrary finite StructuralAccount equations over an explicitly ordered
time tuple. Persistent exogenous variables retain one background value across
times; explicit interventions override a variable at their time. No clock or
domain ontology is assumed and no probability is inferred.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from UNIVERSAL_STRUCTURAL_EXPLANATION import (
    StructuralAccount, abduce, entity_observations, _clean_assignment, _evaluate,
)
from UNIVERSAL_EVIDENCE_INTERFACE import EvidenceFabric, canonical


@dataclass(frozen=True)
class TrajectoryPath:
    assignments: tuple


@dataclass(frozen=True)
class TrajectoryExplanation:
    account_id: str
    times: tuple
    persistent: tuple
    paths: tuple
    worlds_checked: int
    complete: bool
    status: str


@dataclass(frozen=True)
class TrajectoryOutcome:
    account_id: str
    outcome: str
    times: tuple
    sequences: tuple
    compatible_paths: int
    complete: bool
    status: str


def _times(times):
    if type(times) is not tuple or not times or any(type(t) is not str or not t for t in times):
        raise ValueError('explicit nonempty ordered time tuple required')
    if len(set(times)) != len(times):
        raise ValueError('time labels must be unique')
    return times


def _persistent(account, persistent):
    if type(persistent) is not tuple or any(type(v) is not str for v in persistent):
        raise ValueError('persistent variables must be tuple of names')
    if len(set(persistent)) != len(persistent):
        raise ValueError('duplicate persistent variable')
    if not set(persistent) <= set(account._exogenous):
        raise ValueError('persistent variables must be exogenous')
    return tuple(sorted(persistent))


def _schedule(account, times, interventions):
    raw = {} if interventions is None else interventions
    if type(raw) is not dict:
        raise ValueError('interventions must be mapping by time')
    out = {}
    for t, acts in raw.items():
        if t not in times:
            raise ValueError('intervention time not in trajectory times')
        out[t] = _clean_assignment(account, acts, 'intervention')
    return out


def abduce_trajectory(account, observations, times, *, persistent=(),
                      interventions=None, max_worlds=4096):
    if type(account) is not StructuralAccount:
        raise ValueError('StructuralAccount required')
    times = _times(times)
    persistent = _persistent(account, persistent)
    if type(observations) is not dict or not set(observations) <= set(times):
        raise ValueError('observations must be dict keyed by declared times')
    if type(max_worlds) is not int or not 1 <= max_worlds <= 1048576:
        raise ValueError('bounded max_worlds required')
    schedule = _schedule(account, times, interventions)
    checked = 0
    complete = True
    by_time = []
    for t in times:
        result = abduce(account, observations.get(t, {}), interventions=schedule.get(t, {}),
                        max_worlds=max_worlds)
        checked += result.worlds_checked
        if not result.complete:
            complete = False
        if result.complete and not result.compatible_exogenous:
            return TrajectoryExplanation(account.id, times, persistent, (), checked,
                                         True, 'INCOMPATIBLE')
        groups = defaultdict(list)
        for world in result.compatible_exogenous:
            row = dict(world)
            signature = tuple((p, row[p]) for p in persistent)
            groups[signature].append(tuple(sorted((v, x) for v, x in row.items()
                                                  if v not in persistent)))
        by_time.append(groups)
    common = set(by_time[0])
    for groups in by_time[1:]:
        common &= set(groups)
    if not common:
        return TrajectoryExplanation(account.id, times, persistent, (), checked,
                                     complete, 'INCOMPATIBLE' if complete else 'BOUNDED_SEARCH_INCOMPLETE')
    paths = []
    bounded = False
    for signature in sorted(common):
        choices = [by_time[i][signature] for i in range(len(times))]
        for combo in product(*choices):
            if len(paths) >= max_worlds:
                bounded = True
                break
            rows = []
            for t, extras in zip(times, combo):
                exog = dict(signature)
                exog.update(dict(extras))
                rows.append((t, tuple(sorted(exog.items()))))
            paths.append(TrajectoryPath(tuple(rows)))
        if bounded:
            break
    if bounded:
        complete = False
    status = 'COMPATIBLE_TRAJECTORIES' if complete and paths else (
        'BOUNDED_SEARCH_INCOMPLETE' if not complete else 'INCOMPATIBLE')
    return TrajectoryExplanation(account.id, times, persistent, tuple(paths),
                                 checked, complete, status)


def trajectory_observations(fabric, entity, times, *, context=None):
    if type(fabric) is not EvidenceFabric:
        raise ValueError('EvidenceFabric required')
    times = _times(times)
    return {t: entity_observations(fabric, entity, at=t, context=context) for t in times}


def trajectory_intervention_bounds(account, observations, times, interventions, outcome, *,
                                   persistent=(), max_worlds=4096):
    if type(account) is not StructuralAccount or outcome not in account._domain_map:
        raise ValueError('StructuralAccount and declared outcome required')
    times = _times(times)
    schedule = _schedule(account, times, interventions)
    explanation = abduce_trajectory(account, observations, times, persistent=persistent,
                                    interventions={}, max_worlds=max_worlds)
    if explanation.complete and not explanation.paths:
        return TrajectoryOutcome(account.id, outcome, times, (), 0, True, 'INCOMPATIBLE')
    counts = Counter()
    for path in explanation.paths:
        exog_by_time = {t: dict(rows) for t, rows in path.assignments}
        sequence = tuple(_evaluate(account, exog_by_time[t], schedule.get(t, {}))[outcome]
                         for t in times)
        counts[sequence] += 1
    rows = tuple(sorted(counts.items()))
    return TrajectoryOutcome(account.id, outcome, times, rows, len(explanation.paths),
                             explanation.complete,
                             'EXACT_COMPATIBLE_TRAJECTORIES' if explanation.complete
                             else 'BOUNDED_SEARCH_INCOMPLETE')
