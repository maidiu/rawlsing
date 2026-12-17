"""Universal finite structural accounts, intervention prediction and abduction.

Variables, domains, mechanisms and values are arbitrary canonical data. The
module separates observational compatibility from action-intervention
prediction; it does not claim causal identification from regularities alone.
Generated courts only; no original-source right or fixed social ontology.
"""
from dataclasses import dataclass, field
from itertools import product
from UNIVERSAL_EVIDENCE_INTERFACE import Entity, EvidenceFabric, canonical, digest


def _val(value):
    return value if type(value) is str and value.startswith('"') else canonical(value)


def _decode(text):
    import json
    return json.loads(text)


def _domain(value_list):
    rows = tuple(sorted(set(_val(v) for v in value_list)))
    if not rows:
        raise ValueError('nonempty finite variable domain required')
    return rows


@dataclass(frozen=True)
class Equation:
    target: str
    parents: tuple = ()
    table: tuple = ()

    def __post_init__(self):
        if type(self.target) is not str or not self.target:
            raise ValueError('equation target required')
        if type(self.parents) is not tuple or any(type(p) is not str or not p for p in self.parents):
            raise ValueError('equation parents must be variable names')
        if len(set(self.parents)) != len(self.parents):
            raise ValueError('duplicate parent variable')
        if type(self.table) is not tuple or not self.table:
            raise ValueError('complete finite mechanism table required')
        rows = []
        for row in self.table:
            if type(row) is not tuple or len(row) != 2:
                raise ValueError('table row must be input tuple and output')
            inputs, output = row
            if type(inputs) is not tuple or len(inputs) != len(self.parents):
                raise ValueError('mechanism row arity mismatch')
            rows.append((tuple(_val(i) for i in inputs), _val(output)))
        if len(dict(rows)) != len(rows):
            raise ValueError('duplicate mechanism row')
        object.__setattr__(self, 'table', tuple(sorted(rows)))

    def data(self):
        return {'target': self.target, 'parents': self.parents,
                'table': [[list(i), o] for i, o in self.table]}


@dataclass(frozen=True)
class StructuralAccount:
    name: str
    domains: tuple
    equations: tuple
    description: str = ''
    id: str = field(init=False)

    def __post_init__(self):
        if type(self.name) is not str or not self.name:
            raise ValueError('account name required')
        if type(self.domains) is not tuple or not self.domains:
            raise ValueError('variable domains required')
        dom = {}
        for pair in self.domains:
            if type(pair) is not tuple or len(pair) != 2:
                raise ValueError('domain row must be variable and values')
            var, values = pair
            if type(var) is not str or not var or var in dom:
                raise ValueError('unique variable name required')
            if type(values) is not tuple or not values:
                raise ValueError('domain values must be tuple')
            dom[var] = _domain(values)
        if len(dom) > 256:
            raise ValueError('variable boundary exceeded')
        eqs = {}
        for eq in self.equations:
            if type(eq) is not Equation or eq.target not in dom or eq.target in eqs:
                raise ValueError('unique typed equation per target required')
            if any(p not in dom for p in eq.parents):
                raise ValueError('unknown parent variable')
            expected = tuple(product(*(dom[p] for p in eq.parents)))
            given = {tuple(i): o for i, o in eq.table}
            if len(given) != len(expected) or set(given) != set(expected):
                raise ValueError('incomplete mechanism table; no inferred default')
            if any(o not in dom[eq.target] for o in given.values()):
                raise ValueError('mechanism output outside target domain')
            eqs[eq.target] = eq
        order = []
        remaining = set(eqs)
        while remaining:
            ready = sorted(t for t in remaining
                           if all(p in order or p not in eqs for p in eqs[t].parents))
            if not ready:
                raise ValueError('cyclic or unresolved structural account')
            for t in ready:
                order.append(t)
                remaining.remove(t)
        exogenous = tuple(sorted(set(dom) - set(eqs)))
        if not exogenous:
            raise ValueError('account requires at least one exogenous variable')
        object.__setattr__(self, 'domains', tuple((k, dom[k]) for k in sorted(dom)))
        object.__setattr__(self, 'equations', tuple(eqs[t] for t in sorted(eqs)))
        object.__setattr__(self, '_domain_map', dom)
        object.__setattr__(self, '_eq_map', eqs)
        object.__setattr__(self, '_order', tuple(order))
        object.__setattr__(self, '_exogenous', exogenous)
        object.__setattr__(self, 'id', digest({'name': self.name, 'domains': self.domains,
                                               'equations': [e.data() for e in self.equations],
                                               'description': self.description}))

    def data(self):
        return {'name': self.name, 'domains': self.domains,
                'equations': [e.data() for e in self.equations],
                'description': self.description}


def _evaluate(account, exogenous_assignment, interventions):
    values = {}
    for var in sorted(account._domain_map):
        if var in interventions:
            value = interventions[var]
            if value not in account._domain_map[var]:
                normalized = _val(value)
                if normalized in account._domain_map[var]:
                    value = normalized
            if value not in account._domain_map[var]:
                raise ValueError('intervention outside variable domain')
            values[var] = value
    for var, value in exogenous_assignment.items():
        if var not in account._domain_map or var in account._eq_map:
            raise ValueError('exogenous assignment must name exogenous variables')
        if value not in account._domain_map[var]:
            raise ValueError('exogenous value outside domain')
        if var not in interventions:
            values[var] = value
    for var in account._order:
        if var in interventions:
            continue
        eq = account._eq_map[var]
        key = tuple(values[p] for p in eq.parents)
        mapping = {tuple(i): o for i, o in eq.table}
        values[var] = mapping[key]
    if any(v not in values for v in account._domain_map):
        raise ValueError('incomplete assignment in evaluation')
    return values


def _clean_assignment(account, mapping, label):
    out = {}
    for var, value in sorted(mapping.items()):
        if var not in account._domain_map:
            raise ValueError(label + ' references unknown variable: ' + str(var))
        val = _val(value)
        if val not in account._domain_map[var]:
            raise ValueError(label + ' value outside domain: ' + var)
        out[var] = val
    return out


@dataclass(frozen=True)
class ExplanationSet:
    account_id: str
    compatible_exogenous: tuple
    worlds_checked: int
    complete: bool
    status: str


def abduce(account, observations, *, interventions=None, max_worlds=4096):
    if type(account) is not StructuralAccount:
        raise ValueError('StructuralAccount required')
    if type(max_worlds) is not int or not 1 <= max_worlds <= 1048576:
        raise ValueError('bounded max_worlds required')
    obs = _clean_assignment(account, observations, 'observation')
    acts = _clean_assignment(account, interventions or {}, 'intervention')
    exogenous = account._exogenous
    domains = [account._domain_map[v] for v in exogenous]
    total = 1
    for d in domains:
        total *= len(d)
        if total > 1048576:
            raise ValueError('exogenous space exceeds explicit search boundary')
    checked = 0
    compatible = []
    complete = True
    for combo in product(*domains):
        if checked >= max_worlds:
            complete = False
            break
        checked += 1
        assignment = dict(zip(exogenous, combo))
        model = _evaluate(account, assignment, acts)
        if all(model[v] == value for v, value in obs.items()):
            compatible.append(tuple(sorted(assignment.items())))
            if len(compatible) > max_worlds:
                compatible = compatible[:max_worlds]
                complete = False
                break
    if not complete:
        status = 'BOUNDED_SEARCH_INCOMPLETE'
    elif compatible:
        status = 'COMPATIBLE_WORLDS'
    else:
        status = 'INCOMPATIBLE'
    return ExplanationSet(account.id, tuple(compatible), checked, complete, status)


@dataclass(frozen=True)
class OutcomeBounds:
    account_id: str
    outcome: str
    possible_values: tuple
    counts: tuple
    compatible_worlds: int
    complete: bool
    status: str


def intervention_bounds(account, observations, interventions, outcome, *, max_worlds=4096):
    if type(account) is not StructuralAccount:
        raise ValueError('StructuralAccount required')
    if outcome not in account._domain_map:
        raise ValueError('outcome variable must be declared')
    background = abduce(account, observations, max_worlds=max_worlds)
    if not background.compatible_exogenous and background.complete:
        return OutcomeBounds(account.id, outcome, (), (), 0, background.complete, 'INCOMPATIBLE')
    acts = _clean_assignment(account, interventions, 'intervention')
    from collections import Counter
    counts = Counter()
    for world in background.compatible_exogenous:
        assignment = dict(world)
        values = _evaluate(account, assignment, acts)
        counts[values[outcome]] += 1
    values = tuple(sorted(counts))
    rows = tuple((v, counts[v]) for v in values)
    return OutcomeBounds(account.id, outcome, values, rows, sum(counts.values()),
                         background.complete,
                         'EXACT_COMPATIBLE_WORLDS' if background.complete else 'BOUNDED_SEARCH_INCOMPLETE')


def entity_observations(fabric, entity, *, at=None, context=None):
    if type(fabric) is not EvidenceFabric or type(entity) is not Entity:
        raise ValueError('EvidenceFabric and Entity required')
    at_text = None if at is None else (at if type(at) is str else canonical(at))
    wanted = {k: canonical(v) for k, v in (context or {}).items()}
    out = {}
    for o in fabric.query(subject=entity, status='ASSERTED'):
        if at_text is not None and o.at != at_text:
            continue
        if wanted and any(dict(o.context).get(k) != v for k, v in wanted.items()):
            continue
        if o.predicate in out and out[o.predicate] != o.value_json:
            raise ValueError('conflicting retained observations for variable: ' + o.predicate)
        out[o.predicate] = o.value_json
    return out


def account_from_observations(account, fabric, entity, *, at=None, context=None):
    return abduce(account, entity_observations(fabric, entity, at=at, context=context))
