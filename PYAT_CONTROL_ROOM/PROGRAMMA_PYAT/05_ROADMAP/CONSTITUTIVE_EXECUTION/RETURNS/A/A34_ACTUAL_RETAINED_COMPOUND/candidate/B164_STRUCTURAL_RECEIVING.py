"""Receive independently qualified experimental outcome readings against B163.

This is conditional conjecture discrimination, not an experiment executor or
causal certification. Baseline and receiving evidence are separately replayed.
A receipt explicitly warrants the same hypothetical assignment interpretation
for the measured subset of arms; unmeasured or conflicted cells impose no fact.
"""
from dataclasses import asdict, dataclass, replace
from B163_STRUCTURAL_EXPERIMENT import Plan, replay


@dataclass(frozen=True)
class Binding:
    experiment: str
    predicted_probe: str
    receiving_probe: str
    warrant: str


@dataclass(frozen=True)
class Receipt:
    plan: str
    inquiry: object
    snapshot: str
    observation_pin: str
    experiments: tuple[str, ...]
    bindings: tuple[Binding, ...]
    joint_warrant: str


@dataclass(frozen=True)
class Result:
    receipt: Receipt
    readings: tuple
    candidates: tuple
    surviving: tuple[str, ...]
    status: str
    grade: str
    identity: str


def _text(v):
    return type(v) is str and bool(v.strip()) and len(v) <= 4096


def _bind(planned, receipt, labels, admitted, hold):
    if (type(planned) is not Plan or type(receipt) is not Receipt or receipt not in admitted
            or receipt.plan != planned.identity or not _text(receipt.joint_warrant)
            or type(receipt.experiments) is not tuple or not receipt.experiments
            or any(type(x) is not str for x in receipt.experiments)
            or len(set(receipt.experiments)) != len(receipt.experiments)
            or type(receipt.bindings) is not tuple):
        raise hold('unadmitted or invalid structural experiment receipt')
    arms = {e.key: (i, e.probes) for i, e in enumerate(planned.design.experiments)}
    if not set(receipt.experiments) <= set(arms):
        raise hold('unplanned measured experiment')
    expected = {(k, p) for k in receipt.experiments for p in arms[k][1]}
    if len(receipt.bindings) != len(expected) or len(labels) != len(expected):
        raise hold('incomplete or excessive receiving probe census')
    seen, received, readings = set(), set(), []
    for b in receipt.bindings:
        if (type(b) is not Binding or b not in admitted or not _text(b.warrant)
                or any(type(v) is not str for v in (b.experiment, b.predicted_probe, b.receiving_probe))
                or (b.experiment, b.predicted_probe) not in expected
                or (b.experiment, b.predicted_probe) in seen
                or b.receiving_probe not in labels or b.receiving_probe in received):
            raise hold('unadmitted, duplicate or unbound outcome correspondence')
        label = labels[b.receiving_probe]
        if label not in ('SUPPORTED_ONLY', 'COUNTERSUPPORTED_ONLY', 'UNRESOLVED', 'CONFLICTED'):
            raise hold('unknown receiving evidence grade')
        seen.add((b.experiment, b.predicted_probe)); received.add(b.receiving_probe)
        i, probes = arms[b.experiment]
        readings.append((i, probes.index(b.predicted_probe), b.experiment, b.predicted_probe, b.receiving_probe, label))
    return tuple(sorted(readings))


def _contract(support, readings):
    """Filter joint outcome vectors, not individual-arm marginals or witnesses."""
    constraints = tuple((i, j, label == 'SUPPORTED_ONLY') for i, j, _, _, _, label in readings
                        if label in ('SUPPORTED_ONLY', 'COUNTERSUPPORTED_ONLY'))
    candidates, surviving = [], []
    for name, baseline_fits, rows in support:
        compatible = tuple((v, w) for v, w in rows if all(v[i][j] == value for i, j, value in constraints))
        if not baseline_fits:
            status = 'BASELINE_INCOMPATIBLE'
        elif not compatible:
            status = 'RECEIVED_OUTCOME_INCOMPATIBLE'
        else:
            status = 'REMAINS_COMPATIBLE'; surviving.append(name)
        # Counts are distinct outcome vectors, never assignment counts.
        candidates.append((name, baseline_fits, len(rows), len(compatible), compatible, status))
    if not any(fits for _, fits, _ in support):
        status = 'NO_INITIAL_COMPATIBLE_MECHANISM'
    elif not surviving:
        status = 'ALL_MODELED_MECHANISMS_DEFEATED'
    elif len(surviving) == 1:
        status = 'ONE_REMAINING_WITHIN_DESIGN'
    else:
        status = 'MULTIPLE_REMAIN_WITHIN_DESIGN'
    return tuple(candidates), tuple(surviving), status


def receive(planned, baseline, baseline_fabric, receipt, receiving_fabric, *, baseline_admitted, admitted):
    from B155_OBSERVATION_SCIENCE import ScienceHold
    from B162_STRUCTURAL_ABDUCTION import _probe
    from UNIVERSAL_EVIDENCE_INTERFACE import digest
    if type(baseline_admitted) is not tuple or type(admitted) is not tuple:
        raise ScienceHold('independent baseline and receiving admissions required')
    replay(planned, baseline, baseline_fabric, admitted=baseline_admitted)
    if type(receipt) is not Receipt or receipt not in admitted or receipt.plan != planned.identity:
        raise ScienceHold('unadmitted or unrelated experimental receipt')
    observation = _probe(receipt.inquiry, receiving_fabric, admitted)
    if receipt.snapshot != observation['snapshot'] or receipt.observation_pin != digest(observation):
        raise ScienceHold('changed independently received experiment observations')
    labels = dict(observation['concepts'])
    readings = _bind(planned, receipt, labels, admitted, ScienceHold)
    candidates, surviving, status = _contract(planned.outcome_support, readings)
    r = Result(receipt, readings, candidates, surviving, status,
               'CONDITIONAL_MECHANISM_COMPATIBILITY_NOT_CAUSAL_IDENTIFICATION', '')
    return replace(r, identity=digest({k: v for k, v in asdict(r).items() if k != 'identity'}))


def verify(result, planned, baseline, baseline_fabric, receiving_fabric, *, baseline_admitted, admitted):
    from B155_OBSERVATION_SCIENCE import ScienceHold
    if type(result) is not Result or result != receive(planned, baseline, baseline_fabric,
            result.receipt, receiving_fabric, baseline_admitted=baseline_admitted, admitted=admitted):
        raise ScienceHold('changed conditional experimental receiving result')
    return result
