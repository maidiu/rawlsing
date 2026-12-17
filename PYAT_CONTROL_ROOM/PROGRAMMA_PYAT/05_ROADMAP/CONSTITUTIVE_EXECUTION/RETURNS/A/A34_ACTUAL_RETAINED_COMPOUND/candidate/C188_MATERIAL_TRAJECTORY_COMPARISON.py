"""Whole-path material/structural comparison over C124 and U06 (D64 ABI).

A modeled history is not evidence of occurrence. Explicit correspondence maps
are premises. No probability, selection, causal identification or new solver.
"""
from dataclasses import dataclass, fields
import json


@dataclass(frozen=True)
class Cell:
    name: str
    time: str
    field: str
    key: str | None
    warrant: str


@dataclass(frozen=True)
class LineageCell:
    name: str
    time: str
    anchor_time: str
    relation: str
    projection: str
    warrant: str


@dataclass(frozen=True)
class Mapping:
    cell: str
    variable: str
    meanings: tuple  # canonical material value -> canonical structural value
    warrant: str


@dataclass(frozen=True)
class Rival:
    account: object
    persistent: tuple
    baseline: tuple  # (time, variable, canonical value), modeled premise only
    interventions: tuple  # same shape, hypothetical schedule only
    mappings: tuple
    warrant: str


@dataclass(frozen=True)
class TemporalRival:
    name: str
    stages: tuple  # independently admitted D63 TemporalStage records
    transitions: tuple  # independently admitted D63 TemporalTransition records
    baseline: tuple
    interventions: tuple
    mappings: tuple
    warrant: str


@dataclass(frozen=True)
class Inquiry:
    history: object
    times: tuple
    cells: tuple
    rivals: tuple
    warrant: str
    max_worlds: int = 4096
    pair_budget: int = 1000000


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _text(s):
    return type(s) is str and 0 < len(s.strip()) <= 4096


def _token(s):
    _require(type(s) is str and len(s.encode()) <= 16384, 'bounded canonical value required')
    try:
        value = json.loads(s)
        from UNIVERSAL_EVIDENCE_INTERFACE import canonical
        valid = canonical(value) == s
    except (ValueError, TypeError, RecursionError):
        valid = False
    _require(valid, 'noncanonical correspondence value')
    return s


def _routes(family, episode_id):
    """Use C124's exact traversed predecessor, never combine level siblings."""
    stages = family.history.stages
    _require(len(family.levels) == len(stages) + 1 and stages, 'incomplete material history census')
    indices = []
    for level in family.levels:
        rows = {episode_id(e): e for e in level}
        _require(len(rows) == len(level), 'duplicate material episode identity')
        indices.append(rows)
    prefix = []
    for i, stage in enumerate(stages):
        _require(stage.parent_id in indices[i], 'missing traversed predecessor')
        prefix.append(indices[i][stage.parent_id])
    result = []
    for eid, e in indices[-1].items():
        route = (*prefix, e)
        _require(all(b.history and b.history[:-1] == a.history for a, b in zip(route, route[1:])),
                 'material route is not one nested history')
        result.append((eid, route))
    return tuple(result)


# This is a C115 Episode adapter, not the universal ontology. Any currently
# represented material field may be projected via an explicit correspondence.
# The keyed adapter intentionally refuses absence instead of imputing zero.
def _project(episode, cell):
    from UNIVERSAL_EVIDENCE_INTERFACE import canonical
    _require(cell.field in {f.name for f in fields(episode)}, 'unknown material episode field')
    value = getattr(episode, cell.field)
    if cell.key is not None:
        _require(type(value) is tuple and all(type(r) is tuple and len(r) >= 2 and type(r[0]) is str for r in value),
                 'keyed material field must contain identity rows')
        index = {r[0]: r[1] if len(r) == 2 else r[1:] for r in value}
        _require(len(index) == len(value), 'ambiguous material identity')
        if cell.key not in index:
            return None
        value = index[cell.key]
    try:
        return canonical(value)
    except (TypeError, ValueError, RecursionError):
        return None  # explicit unsupported representation, not a negative fact


# These are projections of the existing relation record, not social categories.
_RELATION_PROJECTIONS = frozenset(('count','ids','rows','kinds','bearers','controllers',
                                    'activities','resources','exercised','unresolved','lineage'))


def _relation_index(episode):
    rows = episode.relations
    _require(type(rows) is tuple and all(type(r) is tuple and len(r) == 6 and _text(r[0]) and _text(r[1])
             and all(type(v) is tuple and all(_text(x) for x in v) and len(set(v)) == len(v) for v in r[2:])
             for r in rows), 'changed material relation representation')
    index = {r[0]:r for r in rows}
    _require(len(index) == len(rows),'duplicate material relation identity')
    return index


def _lineage_profile(route, cell, positions):
    from UNIVERSAL_EVIDENCE_INTERFACE import canonical
    from C115_BECOMING_FORMATIONS import compile_lineage
    start,end = positions[cell.anchor_time],positions[cell.time]
    first = _relation_index(route[start]); last = first
    if cell.relation not in first:
        return None,dict(state='UNBOUND_ANCHOR_RELATION',anchor=cell.relation,descendants=(),trace=())
    active = {cell.relation}; trace = []
    for i in range(start+1,end+1):
        prior = route[i-1]; now = route[i]; last = _relation_index(now)
        _require(type(now.lineage) is tuple and all(type(row) is tuple and len(row) == 4 for row in now.lineage),
                 'changed material lineage representation')
        raw = [dict(before=list(a),after=list(b),account=w) for a,b,_,w in now.lineage]
        _require(compile_lineage(prior.relations,now.relations,raw) == now.lineage,'changed material lineage classification')
        matched = tuple(row for row in now.lineage if active.intersection(row[0]))
        # No reattachment by spelling after dissolution. Fusion retains all parents.
        active = {k for row in matched for k in row[1]}
        trace.append((i,matched,tuple(sorted(active))))
    rows = tuple(last[k] for k in sorted(active)); kind = cell.projection
    if kind == 'count': value = len(rows)
    elif kind == 'ids': value = tuple(r[0] for r in rows)
    elif kind == 'rows': value = rows
    elif kind == 'lineage': value = tuple(trace)
    elif kind in ('exercised','unresolved'):
        chosen = set(route[end].schedule if kind == 'exercised' else route[end].unresolved)
        value = tuple((r[0],tuple(k for k in r[4] if k in chosen)) for r in rows)
    else:
        i = {'kinds':1,'bearers':2,'controllers':3,'activities':4,'resources':5}[kind]
        value = tuple((r[0],r[i]) for r in rows)
    audit = dict(state='DESCENDANTS_RETAINED' if rows else 'DISSOLVED_IN_MODELED_HISTORY',anchor=cell.relation,
                 anchor_row=first[cell.relation],descendants=rows,trace=tuple(trace))
    return canonical(value),audit


def _cell_identity(c):
    return (type(c).__name__,c.time,c.anchor_time,c.relation,c.projection) if type(c) is LineageCell else ('Cell',c.time,c.field,c.key)


def _valid_cell(c, inquiry, admitted):
    if type(c) not in (Cell,LineageCell) or c not in admitted or not _text(c.name) or c.time not in inquiry.times or not _text(c.warrant):
        return False
    if type(c) is Cell:
        return _text(c.field) and (c.key is None or _text(c.key))
    return (c.anchor_time in inquiry.times and inquiry.times.index(c.anchor_time)<=inquiry.times.index(c.time)
            and _text(c.relation) and c.projection in _RELATION_PROJECTIONS)


def _compare(profiles, vectors, complete, budget):
    """Same whole-vector comparison for all possible histories, no marginals."""
    rows = []
    used = 0
    required = len(profiles) * len(vectors)
    for eid, coordinates in profiles:
        known = tuple((i, v) for i, v in enumerate(coordinates) if v is not None)
        if len(vectors) > budget - used:
            state = 'UNSEARCHED_JOINT_COMPARISON_BUDGET'
            matches = None
        else:
            used += len(vectors)
            matches = tuple(i for i, (v, _) in enumerate(vectors)
                            if all(v[j] == x for j, x in known))
            if complete and not vectors:
                state = 'BASELINE_TRAJECTORY_INCOMPATIBLE'
            elif not known:
                state = 'NO_MAPPED_MATERIAL_CELLS'
            elif matches:
                state = ('COMPATIBLE_WHOLE_PATH_WITNESS' if len(known) == len(coordinates)
                         else 'PARTIALLY_MAPPED_PATH_WITNESS')
            else:
                state = 'WHOLE_PATH_MODELED_CONTRADICTION' if complete else 'UNSEARCHED_STRUCTURAL_PATHS'
        rows.append(dict(episode=eid, mapped=coordinates, state=state, matching_vectors=matches))
    return tuple(rows), used, required


def _assignments(rows, account, times):
    from UNIVERSAL_STRUCTURAL_EXPLANATION import canonical_assignment, _clean_assignment
    _require(type(rows) is tuple and len(rows) <= 4096, 'bounded explicit assignment tuple required')
    out = {}
    for row in rows:
        _require(type(row) is tuple and len(row) == 3, 'invalid time assignment')
        time, var, value = row
        _require(time in times and var in account._domain_map and var not in out.get(time, {}),
                 'unknown or duplicate time assignment')
        out.setdefault(time, {})[var] = _token(value)
    wrapped = {time: canonical_assignment(v) for time, v in out.items()}
    for v in wrapped.values():
        _clean_assignment(account, v, 'declared trajectory premise')
    return wrapped


def _fresh_account(a):
    from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralAccount, structural_account_from_data
    _require(type(a) is StructuralAccount, 'typed structural account required')
    rebuilt = structural_account_from_data(a.data(), expected_id=a.id)
    _require(rebuilt == a, 'changed structural account identity')
    return rebuilt


def _temporal_account(rival, times, admitted):
    from UNIVERSAL_STRUCTURAL_EXPLANATION import TemporalStage, TemporalTransition, compose_temporal_account
    from UNIVERSAL_EVIDENCE_INTERFACE import CanonicalValue
    _require(_text(rival.name) and type(rival.stages) is tuple and len(rival.stages) == len(times)
             and all(type(s) is TemporalStage and s in admitted and s.account in admitted for s in rival.stages)
             and tuple(s.label for s in rival.stages) == times and type(rival.transitions) is tuple
             and len(rival.transitions) <= 4096, 'unadmitted or mismatched temporal stages')
    stages = tuple(TemporalStage(s.label, _fresh_account(s.account)) for s in rival.stages)
    transitions = []
    for t in rival.transitions:
        _require(type(t) is TemporalTransition and t in admitted, 'unadmitted temporal transition')
        fresh = TemporalTransition(t.target,t.parents,tuple((tuple(CanonicalValue(v) for v in inputs),CanonicalValue(out))
                                                           for inputs,out in t.table))
        _require(fresh == t, 'changed temporal transition identity')
        transitions.append(fresh)
    return compose_temporal_account(rival.name, stages, tuple(transitions))


def _temporal_assignments(rows, composition, times):
    from UNIVERSAL_STRUCTURAL_EXPLANATION import TemporalCoordinate, canonical_assignment, _clean_assignment
    _require(type(rows) is tuple and len(rows) <= 4096, 'bounded explicit assignment tuple required')
    out = {}
    for row in rows:
        _require(type(row) is tuple and len(row) == 3, 'invalid time assignment')
        time,var,value = row
        _require(time in times, 'unknown temporal stage')
        name = composition.name(TemporalCoordinate(time,var))
        _require(name not in out, 'duplicate temporal assignment')
        out[name] = _token(value)
    return _clean_assignment(composition.account,canonical_assignment(out),'declared temporal premise')


def _plan(rival, cells, times, admitted):
    from UNIVERSAL_STRUCTURAL_EXPLANATION import TemporalCoordinate
    _require(type(rival) in (Rival,TemporalRival) and rival in admitted and _text(rival.warrant)
             and type(rival.mappings) is tuple and len(rival.mappings) == len(cells), 'unadmitted structural trajectory rival')
    dynamic = type(rival) is TemporalRival
    if dynamic:
        composition = _temporal_account(rival,times,admitted)
        rebuilt = composition.account
    else:
        _require(rival.account in admitted, 'unadmitted structural account')
        rebuilt = _fresh_account(rival.account)
    by_cell = {c.name:c for c in cells}
    maps = {}
    names = set(by_cell)
    for m in rival.mappings:
        _require(type(m) is Mapping and m in admitted and m.cell in names and m.cell not in maps
                 and _text(m.variable) and _text(m.warrant) and type(m.meanings) is tuple
                 and 1 <= len(m.meanings) <= 256, 'unadmitted material trajectory correspondence')
        variable = composition.name(TemporalCoordinate(by_cell[m.cell].time,m.variable)) if dynamic else m.variable
        _require(variable in rebuilt._domain_map, 'unknown structural outcome variable')
        table = {}
        for pair in m.meanings:
            _require(type(pair) is tuple and len(pair) == 2, 'invalid correspondence pair')
            left, right = map(_token, pair)
            _require(left not in table, 'ambiguous material meaning')
            table[left] = right  # out-of-domain value is modeled resistance, not a missing mapping
        maps[m.cell] = (variable, table)
    if dynamic:
        return (rebuilt,_temporal_assignments(rival.baseline,composition,times),
                _temporal_assignments(rival.interventions,composition,times),tuple(maps[c.name] for c in cells))
    return (rebuilt, _assignments(rival.baseline, rebuilt, times),
            _assignments(rival.interventions, rebuilt, times), tuple(maps[c.name] for c in cells))


def _predict(account, baseline, actions, cells, maps, times, persistent, cap):
    from UNIVERSAL_TRAJECTORY_STRUCTURE import abduce_trajectory
    from UNIVERSAL_STRUCTURAL_EXPLANATION import _clean_assignment, _evaluate
    explanation = abduce_trajectory(account, baseline, times, persistent=persistent, max_worlds=cap)
    schedule = {t: _clean_assignment(account, a, 'intervention') for t, a in actions.items()}
    vectors = {}
    for path in explanation.paths:
        by_time = {t: _evaluate(account, dict(w), schedule.get(t, {})) for t, w in path.assignments}
        vector = tuple(by_time[c.time][var] for c, (var, _) in zip(cells, maps))
        vectors.setdefault(vector, []).append(path)
    return explanation, tuple((v, tuple(w)) for v, w in sorted(vectors.items()))


def _predict_temporal(account, baseline, actions, maps, cap):
    """Use the D63 composed account; each path retains its actual joint roots."""
    from UNIVERSAL_STRUCTURAL_EXPLANATION import abduce, canonical_assignment, _evaluate
    explanation = abduce(account,canonical_assignment(baseline),max_worlds=cap)
    vectors = {}
    for world in explanation.compatible_exogenous:
        outcomes = _evaluate(account,dict(world),actions)
        vector = tuple(outcomes[var] for var,_ in maps)
        vectors.setdefault(vector,[]).append(world)
    return explanation,tuple((v,tuple(w)) for v,w in sorted(vectors.items()))


def read(inquiry, *, admitted):
    from C124_FORWARD_RECIPIENT import History, replay, material_histories
    from C115_BECOMING_FORMATIONS import episode_id
    _require(type(admitted) is tuple and type(inquiry) is Inquiry and inquiry in admitted
             and type(inquiry.history) is History and inquiry.history in admitted and _text(inquiry.warrant)
             and type(inquiry.times) is tuple and len(inquiry.times) == len(inquiry.history.stages) + 1
             and all(_text(t) for t in inquiry.times) and len(set(inquiry.times)) == len(inquiry.times)
             and type(inquiry.cells) is tuple and 1 <= len(inquiry.cells) <= 256
             and type(inquiry.rivals) is tuple and 2 <= len(inquiry.rivals) <= 8
             and type(inquiry.max_worlds) is int and 1 <= inquiry.max_worlds <= 32768
             and type(inquiry.pair_budget) is int and 1 <= inquiry.pair_budget <= 2000000,
             'unadmitted or invalid material trajectory inquiry')
    cells = inquiry.cells
    _require(all(_valid_cell(c,inquiry,admitted) for c in cells) and len({c.name for c in cells}) == len(cells)
             and len({_cell_identity(c) for c in cells}) == len(cells), 'ambiguous material trajectory cells')
    plans = tuple(_plan(r, cells, inquiry.times, admitted) for r in inquiry.rivals)
    _require(len({p[0].id for p in plans}) == len(plans), 'duplicate structural rival')
    family, pairs = replay(inquiry.history, admitted=admitted)
    if family.state != 'COMPLETE_BOUNDED_FORWARD_HISTORY':
        return dict(state=family.state, family=family, paths=(), rivals=(), selected=None, actual_history=None)
    paths = _routes(family, episode_id)
    census = tuple(episode_id(e) for e, _ in pairs)
    _require(len(census) == len(set(census)) and set(census) == {eid for eid, _ in paths}, 'changed owner terminal census')
    challenge = dict(material_histories(family))
    _require(set(challenge) == set(census), 'changed independent material challenge census')
    positions = {t: i for i, t in enumerate(inquiry.times)}
    profiles = []; lineage_audit = []
    for eid,route in paths:
        values = []
        for c in cells:
            if type(c) is LineageCell:
                token,audit = _lineage_profile(route,c,positions)
                lineage_audit.append((eid,c.name,audit));values.append(token)
            else:
                values.append(_project(route[positions[c.time]],c))
        profiles.append((eid,tuple(values)))
    profiles = tuple(profiles)
    results = []
    used = 0
    for rival, (account, baseline, actions, maps) in zip(inquiry.rivals, plans):
        if type(rival) is TemporalRival:
            exp,vectors = _predict_temporal(account,baseline,actions,maps,inquiry.max_worlds)
        else:
            exp,vectors = _predict(account, baseline, actions, cells, maps, inquiry.times, rival.persistent, inquiry.max_worlds)
        mapped = tuple((eid, tuple(table.get(v) for v, (_, table) in zip(profile, maps))) for eid, profile in profiles)
        rows, cost, needed = _compare(mapped, vectors, exp.complete, inquiry.pair_budget - used)
        used += cost
        results.append(dict(rival=rival, explanation=exp, vectors=vectors, paths=rows, pair_checks=cost,
                            pair_checks_required=needed))
    complete = all(x['explanation'].complete and x['pair_checks'] == x['pair_checks_required']
                   and all(None not in r['mapped'] for r in x['paths']) for x in results)
    return dict(state='COMPLETE_BOUNDED_MATERIAL_TRAJECTORY_COMPARISON' if complete else 'PARTIAL_MATERIAL_TRAJECTORY_COMPARISON',
                inquiry=inquiry, family=family, paths=paths, profiles=profiles, challenges=tuple(challenge.items()),
                rivals=tuple(results), lineage_audit=tuple(lineage_audit), pair_checks=used, selected=None, actual_history=None, probability=None,
                grade='CONDITIONAL_MODEL_TO_MODEL_TRAJECTORIES_NOT_EMPIRICAL_IDENTIFICATION')
