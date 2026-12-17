"""Compare structural intervention predictions with modeled material courses.

A domain adapter for B163 Boolean experiments, not a universal ontology.
No experiment is enacted; no B164 empirical receipt is fabricated.
"""
from dataclasses import dataclass
from B163_STRUCTURAL_EXPERIMENT import Plan, replay
from C174_MATERIAL_SITUATED_RECIPIENT import Demand, read
from C115_BECOMING_FORMATIONS import require, episode_id


@dataclass(frozen=True)
class Binding:
    experiment: str
    probe: str
    demand: Demand
    warrant: str


@dataclass(frozen=True)
class Comparison:
    plan_id: str
    bindings: tuple
    warrant: str


def _text(x):
    return type(x) is str and 0 < len(x.strip()) <= 4096


def modeled_cell(case, demand):
    """Existence witness versus exhaustively blocked exact conjunction."""
    if case is None:
        return None, 'UNSEARCHED_HISTORY'
    if case.withdrawal_absent:
        return None, 'INTERVENTION_NOT_PRESENT_IN_MODEL'
    courses = tuple(c for c in case.courses if c.activities == demand.activities)
    if len(courses) != 1:
        return None, case.state
    c = courses[0]
    if c.known:
        return True, 'KNOWN_MODELED_ROUTE'
    if c.exhaustive and c.state == 'BLOCKED_IN_MODEL':
        return False, 'EXHAUSTIVELY_BLOCKED_MODELED_ROUTE'
    return None, c.state


def compare_vectors(support, cells):
    """Compare full outcome vectors on one case; unknown cells constrain nothing."""
    constraints = tuple((i,j,value) for i,j,value,_ in cells if value is not None)
    result = []
    for name, fits, rows in support:
        matches = tuple((v,w) for v,w in rows if all(v[i][j] == x for i,j,x in constraints))
        status = ('BASELINE_INCOMPATIBLE' if not fits else
                  'NO_MODELED_DISCRIMINATION' if not constraints else
                  'JOINT_MODELED_COMPATIBILITY' if matches else 'JOINT_MODELED_CONTRADICTION')
        result.append((name,status,len(rows),len(matches),matches))
    return tuple(result)


def compare(planned, record, fabric, comparison, *, scientific_admitted, admitted):
    require(type(scientific_admitted) is tuple and type(admitted) is tuple
            and type(planned) is Plan and planned in scientific_admitted
            and type(comparison) is Comparison and comparison in admitted
            and comparison.plan_id == planned.identity and _text(comparison.warrant)
            and type(comparison.bindings) is tuple and 1 <= len(comparison.bindings) <= 96,
            'unadmitted structural/material comparison')
    replay(planned,record,fabric,admitted=scientific_admitted)
    expected = tuple((e.key,p) for e in planned.design.experiments for p in e.probes)
    require(len(expected)==len(set(expected))==len(comparison.bindings), 'incomplete comparison cell census')
    lookup = {}
    demands = []
    for b in comparison.bindings:
        require(type(b) is Binding and b in admitted and _text(b.warrant)
                and (b.experiment,b.probe) in expected and (b.experiment,b.probe) not in lookup
                and type(b.demand) is Demand and b.demand in admitted
                and b.demand.need is None and bool(b.demand.activities), 'unbound material probe correspondence')
        lookup[b.experiment,b.probe] = b
        if b.demand not in demands:
            demands.append(b.demand)
    h = demands[0].history
    require(len(demands)<=32 and all(d.history==h for d in demands), 'mixed or excessive conditional histories')
    readings = tuple(read(d,admitted=admitted) for d in demands)
    by_read = []
    reference = None
    for d,r in zip(demands,readings):
        require(r.demand==d, 'changed material demand')
        index = {episode_id(c.episode):c for c in r.cases}
        require(len(index)==len(r.cases), 'ambiguous material census')
        if r.family_state == 'COMPLETE_BOUNDED_FORWARD_HISTORY':
            identity = {k:(c.episode,c.material_history,c.recipe_history,c.historical_uncertainty) for k,c in index.items()}
            if reference is None:
                reference = identity
            else:
                require(reference==identity, 'different material history witnesses')
        else:
            require(not index, 'partial history cannot define comparison census')
        by_read.append(index)
    cases = []
    for eid,identity in (reference or {}).items():
        cells = []
        for i,e in enumerate(planned.design.experiments):
            for j,p in enumerate(e.probes):
                b = lookup[e.key,p]
                value,status = modeled_cell(by_read[demands.index(b.demand)].get(eid),b.demand)
                cells.append((i,j,value,status))
        cases.append(dict(episode=eid,history=identity,cells=tuple(cells),
                          rivals=compare_vectors(planned.outcome_support,cells)))
    return dict(comparison=comparison,readings=readings,cases=tuple(cases),
                state='NO_COMPLETE_HISTORY_CENSUS' if reference is None else
                      'PARTIAL_MODELED_COMPARISON' if any(x[2] is None for c in cases for x in c['cells']) or
                        any(r.state!='COMPLETE_BOUNDED_MATERIAL_OFFERS' for r in readings) else 'COMPLETE_BOUNDED_MODELED_COMPARISON',
                grade='CONDITIONAL_MODEL_TO_MODEL_COMPARISON_NOT_EMPIRICAL_RECEIPT',
                selected=None, actual_history=None, receipt=None)
