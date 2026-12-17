"""Consequence-directed inquiry over C67's learned material constitutions.
Reuse actual Field options and preserve joint phase outcomes, not guessed odds.
"""
from dataclasses import dataclass
from itertools import combinations
from C67_MATERIAL_DISCOVERY import (
    Discovery, DiscoveryHold, Ledger, Schedule, discover, field_family, _nat)


@dataclass(frozen=True)
class Demand:
    key: str
    activities: tuple[str, ...]
    withdrawals: tuple[tuple[str, ...], ...]
    warrant: str


@dataclass(frozen=True)
class ConsequenceScope:
    schedule: Schedule
    demands: tuple[Demand, ...]
    warrant: str


@dataclass(frozen=True)
class Access:
    ledger: Ledger  # independently known occurrence and opening stock
    phases: tuple[str, ...]
    warrant: str  # independently warranted access, NOT an observation


@dataclass(frozen=True)
class Case:
    recipes: tuple
    scope: tuple
    signature: tuple
    routes: tuple


@dataclass(frozen=True)
class MaterialRead:
    discovery: Discovery
    scope: ConsequenceScope
    cases: tuple[Case, ...]
    state: str


def read_material(result, scope, *, admitted, route_budget=128, cut_budget=2048, **limits):
    if (type(scope) is not ConsequenceScope or scope not in admitted or not scope.warrant
            or not scope.demands or len({d.key for d in scope.demands}) != len(scope.demands)
            or not _nat(route_budget) or not route_budget or not _nat(cut_budget) or not cut_budget):
        raise DiscoveryHold('unadmitted consequence scope or invalid budgets')
    keys = {o.key for o in scope.schedule.opportunities}
    controls = {v for o in scope.schedule.opportunities for v in o.veto}
    for d in scope.demands:
        if (type(d) is not Demand or d not in admitted or not d.key or not d.warrant
                or not d.activities or len(set(d.activities)) != len(d.activities)
                or not set(d.activities) <= keys or not d.withdrawals or () not in d.withdrawals
                or len({frozenset(w) for w in d.withdrawals}) != len(d.withdrawals)
                or any(len(set(w)) != len(w) or not set(w) <= controls for w in d.withdrawals)):
            raise DiscoveryHold('unbound demand or independently warranted control')
    cases = []
    unknown = False
    for recipes, f in field_family(result, scope.schedule, admitted=admitted, **limits):
        sig, routes = [], []
        for d in scope.demands:
            readings = []
            for w in d.withdrawals:
                o = f.options(d.activities, withdrawn=w, budget=route_budget, cut_budget=cut_budget)
                if (not o.exhaustive or o.state not in ('FEASIBLE', 'BLOCKED_IN_MODEL')
                        or (o.state == 'FEASIBLE' and o.cuts is None)):
                    unknown = True
                cuts = None if o.cuts is None else tuple(sorted(tuple(sorted(c)) for c in o.cuts))
                readings.append((w, o.state, cuts))
                routes.append((d.key, w, o))
            sig.append((d.key, tuple(readings)))
        cases.append(Case(recipes, f.scope, tuple(sig), tuple(routes)))
    state = ('NO_COMPATIBLE_CONSTITUTION' if not cases else 'UNSEARCHED' if unknown
             else 'DETERMINATE_CONSEQUENCE' if len({c.signature for c in cases}) == 1
             else 'PLURAL_CONSEQUENCE')
    return MaterialRead(result, scope, tuple(cases), state)


def _phase_band(row, recipes):
    """Exact joint support in coordinates (after debit, subsequent gain).
    The closing observation is their sum, not an independent marginal.
    """
    n = dict(row.occurrences)
    u = sum(n.get(r.practice, 0)*r.uses for r in recipes if r.resource == row.resource)
    y = sum(n.get(r.practice, 0)*r.yields for r in recipes if r.resource == row.resource)
    lo = max(0, row.opening - u - row.external_debit[1])
    hi = row.opening - u - row.external_debit[0]
    gl, gh = y + row.external_credit[0], y + row.external_credit[1]
    if row.after_debit is not None:
        lo, hi = max(lo, row.after_debit), min(hi, row.after_debit)
    if row.closing is not None:
        lo, hi = max(lo, row.closing-gh), min(hi, row.closing-gl)
    if lo > hi:
        raise DiscoveryHold('learned recipe contradicts admitted observation window')
    return lo, hi, gl, gh


def _disjoint(a, b, row, phases):
    x, y, g, h = a; u, v, i, j = b
    if phases == ('after_debit',):
        return max(x,u) > min(y,v)
    if phases == ('closing',):
        if row.closing is not None:
            return False
        return max(x+g,u+i) > min(y+h,v+j)
    if phases == ('after_debit','closing'):
        # Both measurements unavailable so there is no pre-known closing;
        # the two joint supports intersect iff both debit and gain overlap.
        return max(x,u) > min(y,v) or max(g,i) > min(h,j)
    raise DiscoveryHold('unbound phase projection')


@dataclass(frozen=True)
class QuestionPlan:
    material: MaterialRead
    access: tuple[Access, ...]
    state: str
    packages: tuple  # each is a minimal set of (ledger key, phase)
    unresolved_pair: tuple | None
    considered_pairs: int
    # Each pair is separated only if every permitted answer distinguishes it.


def _minimal(sets):
    out = []
    for s in sorted(set(sets), key=lambda x:(len(x), sorted(x))):
        if not any(q <= s for q in out):
            out.append(s)
    return tuple(out)


def questions(result, scope, access, *, admitted, pair_budget=65536, package_budget=2048,
              route_budget=128, cut_budget=2048, **limits):
    """Discover minimal jointly sufficient observations of consequential rivals.
    Distinct windows may have correlated nuisance flows; disjoint support in
    at least one window suffices regardless. Failure to find a separating
    package is only relative to this window-local discrimination instrument.
    """
    access = tuple(access)
    if (not _nat(pair_budget) or not pair_budget or not _nat(package_budget) or not package_budget
            or len({a.ledger.key for a in access}) != len(access)):
        raise DiscoveryHold('ambiguous access or invalid inquiry budgets')
    for a in access:
        if (type(a) is not Access or a not in admitted or not a.warrant or a.ledger not in result.evidence
                or a.ledger.opening is None or not a.phases or len(set(a.phases)) != len(a.phases)
                or any(k not in ('after_debit','closing') or getattr(a.ledger,k) is not None for k in a.phases)):
            raise DiscoveryHold('unadmitted measurement access or already known phase')
    m = read_material(result, scope, admitted=admitted, route_budget=route_budget,
                      cut_budget=cut_budget, **limits)
    if m.state != 'PLURAL_CONSEQUENCE':
        return QuestionPlan(m,access,m.state, ((),) if m.state=='DETERMINATE_CONSEQUENCE' else (),None,0)
    bands = tuple(tuple(_phase_band(a.ledger,c.recipes) for a in access) for c in m.cases)
    packages = (frozenset(),)
    considered = 0
    for i,j in combinations(range(len(m.cases)),2):
        if m.cases[i].signature == m.cases[j].signature:
            continue
        if considered >= pair_budget:
            return QuestionPlan(m,access,'UNSEARCHED',(),None,considered)
        considered += 1
        choices = []
        for k,a in enumerate(access):
            names = tuple(x for x in ('after_debit','closing') if x in a.phases)
            for size in range(1,len(names)+1):
                for phases in combinations(names,size):
                    if _disjoint(bands[i][k],bands[j][k],a.ledger,phases):
                        choices.append(frozenset((a.ledger.key,p) for p in phases))
        if not choices:
            return QuestionPlan(m,access,'UNSEPARATED_BY_WINDOW_LOCAL_OFFERS',(),(i,j),considered)
        # Conjunction over consequential pairs, disjunction over witnesses.
        next_sets = []
        for p in packages:
            for q in _minimal(choices):
                t = p | q
                if any(s <= t for s in next_sets):
                    continue
                next_sets = [s for s in next_sets if not t < s]
                next_sets.append(t)
                if len(next_sets) > package_budget:
                    return QuestionPlan(m,access,'UNSEARCHED',(),None,considered)
        packages = _minimal(next_sets)
    return QuestionPlan(m,access,'SUFFICIENT_WINDOW_LOCAL_PACKAGES',
                        tuple(tuple(sorted(p)) for p in packages),None,considered)
