"""Qualified conditional experiment discrimination on B162 rival mechanisms.

No experiment is performed. A common hypothetical baseline assignment is
retained across all arms of a proposed package; this is an explicit modeling
assumption, not an inference that separately observed people are identical.
"""
from dataclasses import asdict, dataclass, replace
from itertools import combinations, product
import json


@dataclass(frozen=True)
class Arm:
    rival: str
    node: str
    warrant: str


@dataclass(frozen=True)
class Experiment:
    key: str
    setting: bool
    probes: tuple[str, ...]
    arms: tuple[Arm, ...]
    warrant: str


@dataclass(frozen=True)
class Design:
    abduction: str
    experiments: tuple[Experiment, ...]
    warrant: str  # cross-rival intervention and shared-input package interpretation


@dataclass(frozen=True)
class Plan:
    design: Design
    snapshot: str
    outcome_support: tuple
    pair_packages: tuple
    all_rival_packages: tuple
    assignments: int
    visits: int
    node_cap: int
    assignment_cap: int
    work_cap: int
    row_cap: int
    grade: str
    identity: str


def _text(v):
    return type(v) is str and bool(v.strip()) and len(v) <= 4096


def _validate(design, models, probes, admitted, hold):
    if (type(design) is not Design or design not in admitted or not _text(design.warrant)
            or type(design.experiments) is not tuple or not 1 <= len(design.experiments) <= 6):
        raise hold('unadmitted bounded structural experiment design')
    known = {name: set(inputs) | {n for n, _ in eq} for name, inputs, eq, _ in models}
    keys = set()
    for e in design.experiments:
        if (type(e) is not Experiment or e not in admitted or not _text(e.key) or e.key in keys
                or type(e.setting) is not bool or not _text(e.warrant)
                or type(e.probes) is not tuple or not e.probes or any(type(p) is not str or p not in probes for p in e.probes)
                or len(set(e.probes)) != len(e.probes) or type(e.arms) is not tuple or len(e.arms) != len(known)):
            raise hold('unadmitted or invalid conditional experiment')
        keys.add(e.key)
        seen = set()
        for a in e.arms:
            if (type(a) is not Arm or a not in admitted or not _text(a.warrant)
                    or type(a.rival) is not str or a.rival not in known or a.rival in seen
                    or type(a.node) is not str or a.node not in known[a.rival]):
                raise hold('unadmitted or unbound rival intervention mapping')
            seen.add(a.rival)


def _kernel(models, labels, design, *, evaluate, hold, work_cap, row_cap):
    """Enumerate full conditional outcome vectors before projecting packages."""
    required = {k: v == 'SUPPORTED_ONLY' for k, v in labels.items()
                if v in ('SUPPORTED_ONLY', 'COUNTERSUPPORTED_ONLY')}
    support = []
    visits = assignments = total_rows = 0
    for name, inputs, eq, outputs in models:
        output = dict(outputs)
        arms = tuple((next(a.node for a in e.arms if a.rival == name), e.setting, e.probes)
                     for e in design.experiments)
        rows = {}
        def run(assignment, intervention=None):
            nonlocal visits
            visits += 1 + len(eq)
            if visits > work_cap:
                raise hold('unsearched structural experiment work budget')
            values = dict(zip(inputs, assignment))
            if intervention is not None and intervention[0] in values:
                values[intervention[0]] = intervention[1]
            for node, expr in eq:
                values[node] = intervention[1] if intervention is not None and node == intervention[0] else evaluate(expr, values)
            return {k: values[n] for k, n in output.items()}
        compatible = 0
        for assignment in product((False, True), repeat=len(inputs)):
            assignments += 1
            base = run(assignment)
            if any(base[k] != v for k, v in required.items()):
                continue
            compatible += 1
            vector = []
            for node, setting, probes in arms:
                after = run(assignment, (node, setting))
                vector.append(tuple(after[p] for p in probes))
            vector = tuple(vector)
            if vector not in rows:
                total_rows += 1
                if total_rows > row_cap:
                    raise hold('unsearched structural experiment outcome budget')
                rows[vector] = tuple(zip(inputs, assignment))
        support.append((name, compatible, tuple(sorted(rows.items()))))
    return tuple(support), assignments, visits


def _packages(support, experiments):
    live = tuple((n, tuple(v for v, _ in rows)) for n, fits, rows in support if fits)
    pair_indices = tuple(combinations(range(len(live)), 2))
    minimal = {ij: [] for ij in pair_indices}
    global_minimal = []
    if not pair_indices:
        return (), ()
    for size in range(1, len(experiments) + 1):
        for subset in combinations(range(len(experiments)), size):
            selected = set(subset)
            projection = tuple({tuple(v[i] for i in subset) for v in rows} for _, rows in live)
            separated = []
            for ij in pair_indices:
                i, j = ij
                if projection[i].isdisjoint(projection[j]):
                    separated.append(ij)
                    if not any(set(x) <= selected for x in minimal[ij]):
                        minimal[ij].append(subset)
            if len(separated) == len(pair_indices) and not any(set(x) <= selected for x in global_minimal):
                global_minimal.append(subset)
    def keys(x):
        return tuple(experiments[i].key for i in x)
    return (tuple((live[i][0], live[j][0], tuple(keys(x) for x in minimal[i, j])) for i, j in pair_indices),
            tuple(keys(x) for x in global_minimal))


def plan(record, fabric, design, *, admitted, node_cap=1024, assignment_cap=32768,
         work_cap=2000000, row_cap=32768):
    from B162_STRUCTURAL_ABDUCTION import verify, _compile, _eval
    from B155_OBSERVATION_SCIENCE import ScienceHold
    from UNIVERSAL_EVIDENCE_INTERFACE import digest
    if (type(admitted) is not tuple or type(work_cap) is not int or not 1 <= work_cap <= 10000000
            or type(row_cap) is not int or not 1 <= row_cap <= 32768):
        raise ScienceHold('invalid structural experiment budget')
    verify(record, fabric, admitted=admitted, node_cap=node_cap, assignment_cap=assignment_cap)
    if type(design) is not Design or design.abduction != record.identity:
        raise ScienceHold('unrelated structural experiment design')
    labels = dict(record.probe_labels)
    models = _compile(json.loads(record.packet), labels, node_cap)
    _validate(design, models, labels, admitted, ScienceHold)
    support, assignments, visits = _kernel(models, labels, design, evaluate=_eval,
                                           hold=ScienceHold, work_cap=work_cap, row_cap=row_cap)
    actual = tuple((json.loads(c)['name'], json.loads(c)['compatible']) for c in record.candidates)
    if actual != tuple((n, fits) for n, fits, _ in support):
        raise ScienceHold('structural baseline compatibility changed')
    pairs, all_packages = _packages(support, design.experiments)
    p = Plan(design, record.snapshot, support, pairs, all_packages, assignments, visits,
             node_cap, assignment_cap, work_cap, row_cap,
             'CONDITIONAL_SHARED_INPUT_INTERVENTION_PREDICTIONS_NOT_ACTUAL_CAUSAL_EFFECT_OR_RIGHT', '')
    return replace(p, identity=digest({k: v for k, v in asdict(p).items() if k != 'identity'}))


def replay(planned, record, fabric, *, admitted):
    from B155_OBSERVATION_SCIENCE import ScienceHold
    if type(planned) is not Plan or planned != plan(record, fabric, planned.design, admitted=admitted,
            node_cap=planned.node_cap, assignment_cap=planned.assignment_cap, work_cap=planned.work_cap,
            row_cap=planned.row_cap):
        raise ScienceHold('changed conditional structural experiment plan')
    return planned
