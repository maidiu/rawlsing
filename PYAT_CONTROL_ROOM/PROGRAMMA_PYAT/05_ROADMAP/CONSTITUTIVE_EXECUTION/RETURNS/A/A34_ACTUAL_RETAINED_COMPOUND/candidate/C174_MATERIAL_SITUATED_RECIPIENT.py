"""Internal situated material offers from exact C124 conditional histories.

Reads the terminal Field's alternative courses, not events after its close.
No survey law, person allocation, event execution, source/actor/world grant.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require, episode_id
from C124_FORWARD_RECIPIENT import History, replay, formation_contexts


@dataclass(frozen=True)
class Demand:
    history: History
    bearer: str
    warrant: str
    activities: tuple = ()  # conjunction; enabling activities may involve other bearers
    need: str | None = None  # exact claim identity, alternative courses from owner
    withdrawn: tuple = ()
    query_budget: int = 256
    route_budget: int = 128
    cut_budget: int = 2048


@dataclass(frozen=True)
class Practice:
    key: str
    at: int
    parties: tuple
    veto: tuple
    uses: tuple
    yields: tuple
    requires: tuple
    burdens: tuple
    exclusions: tuple
    source: str
    admission: bool | None
    admission_known_at: int
    unresolved: bool


@dataclass(frozen=True)
class Route:
    activities: tuple
    burdens: tuple
    vetoes: tuple
    unresolved: tuple
    dependencies: tuple
    practices: tuple


@dataclass(frozen=True)
class Course:
    activities: tuple
    state: str
    exhaustive: bool
    routes: tuple = ()
    cuts: tuple | None = None
    exercised_in_episode: bool = False

    @property
    def known(self):
        return any(not r.unresolved for r in self.routes)

    @property
    def possible(self):
        return bool(self.routes)


@dataclass(frozen=True)
class Case:
    episode: object
    state: str
    courses: tuple
    material_history: tuple
    recipe_history: tuple
    historical_uncertainty: bool
    withdrawal_present: tuple
    withdrawal_absent: tuple
    attained_in_episode: bool | None = None


@dataclass(frozen=True)
class Reading:
    demand: Demand
    family_state: str
    state: str
    cases: tuple
    logical_courses: int
    visited: int
    owner_calls: int
    grade: str = 'INTERNAL_CONDITIONAL_MATERIAL_OFFERS_NOT_FUTURE_EVENTS'
    selected: None = None
    route_probability: None = None
    actual_history: None = None
    issued: None = None


def _text(v):
    return type(v) is str and bool(v.strip())


def _names(v):
    return type(v) is tuple and all(_text(x) for x in v) and len(v) == len(set(v))


def _owner_course(field, activities, withdrawn, demand):
    from mastra.families import Held
    try:
        o = field.options(activities, withdrawn=withdrawn,
                          budget=demand.route_budget, cut_budget=demand.cut_budget)
    except Held:
        return Course(activities, 'OWNER_HOLD', False)
    require(o.scope == field.scope and type(o.exhaustive) is bool,
            'changed owner material scope')
    require(all(set(activities) <= set(r.activities) <= set(field.rules) for r in o.routes),
            'owner route omits requested material activities')
    def practice(k):
        a = field.rules[k]
        return Practice(k, a.at, a.parties, a.veto, tuple(sorted(a.uses.items())),
                        tuple(sorted(a.yields.items())), tuple(sorted(a.requires.items())),
                        tuple(sorted(a.burdens.items())), a.excludes, a.source,
                        a.admitted, a.admission_known_at, k in field.unknown)
    routes = tuple(Route(tuple(sorted(r.activities)), tuple(sorted(r.burdens.items())),
                         tuple(sorted(r.vetoes)), tuple(sorted(r.unresolved)), tuple(r.dependencies),
                         tuple(practice(k) for k in sorted(r.activities))) for r in o.routes)
    known = any(not r.unresolved for r in routes)
    expected = ('FEASIBLE' if known else 'UNSEARCHED' if not o.exhaustive else
                'CONTINGENT' if routes else 'BLOCKED_IN_MODEL')
    require(o.state == expected, 'inconsistent owner options state')
    cuts = None if o.cuts is None else tuple(tuple(sorted(c)) for c in o.cuts)
    return Course(activities, o.state, o.exhaustive, routes, cuts)


def read(demand, *, admitted):
    """One bounded read over every exact terminal episode, conserving unknowns.

    Logical query budget charges each requested course per episode. Reuse
    only identical conjunctions on the same live owner object during this
    operation. No reconstruction from an exported Field or a caller's menu.
    """
    require(type(admitted) is tuple and type(demand) is Demand and demand in admitted
            and type(demand.history) is History and demand.history in admitted
            and _text(demand.bearer) and _text(demand.warrant)
            and _names(demand.activities) and _names(demand.withdrawn)
            and ((demand.need is None and bool(demand.activities)) or
                 (_text(demand.need) and not demand.activities))
            and all(type(n) is int and 1 <= n <= lim for n, lim in
                    ((demand.query_budget, 4096), (demand.route_budget, 512), (demand.cut_budget, 8192))),
            'unadmitted or invalid situated material demand')
    family, pairs = replay(demand.history, admitted=admitted)
    if family.state != 'COMPLETE_BOUNDED_FORWARD_HISTORY':
        return Reading(demand, family.state, family.state, (), 0, 0, 0)
    ids = tuple(episode_id(e) for e, f in pairs)
    contexts = tuple(formation_contexts(family))
    ctx = dict(contexts)
    require(len(ids) == len(set(ids)) == len(contexts) == len(ctx) and set(ids) == set(ctx)
            and all(e.scope == f.scope for e, f in pairs), 'changed terminal episode census or scope')
    controls = {v for _, f in pairs for a in f.rules.values() for v in a.veto}
    require(set(demand.withdrawn) <= controls, 'unbound controller intervention')
    cases = []; cache = {}; total = visited = owner_calls = 0
    partial = False
    for (e, f), eid in zip(pairs, ids):
        c = ctx[eid]
        require(c['parent'] == eid and c['grade'] == 'INDEPENDENT_CHALLENGES_ON_MODELED_PATH__NOT_OCCURRENCE',
                'unbound historical material context')
        local = {v for a in f.rules.values() for v in a.veto}
        present = tuple(x for x in demand.withdrawn if x in local)
        absent = tuple(x for x in demand.withdrawn if x not in local)
        uncertainty = bool(e.prior_unresolved or e.unresolved or e.access_contingent)
        def case(state, courses=(), attained=None):
            return Case(e, state, courses, c['material_history'], c['recipe_history'],
                        uncertainty, present, absent, attained)
        if demand.bearer not in e.roster:
            cases.append(case('BEARER_NOT_PRESENT_IN_MODEL')); continue
        attained = None
        if demand.need is not None:
            matches = tuple((b, p) for k, b, p in e.claims if k == demand.need)
            require(len(matches) <= 1, 'ambiguous modeled need identity')
            if not matches:
                cases.append(case('NEED_NOT_PRESENT_IN_MODEL')); continue
            b, paths = matches[0]
            if b != demand.bearer:
                cases.append(case('NEED_BOUND_TO_OTHER_BEARER')); continue
            attained = demand.need in e.attained
            if not paths:
                cases.append(case('UNPROVIDED_MODELED_NEED', attained=attained)); continue
        else:
            paths = (demand.activities,)
        results = []
        for path in paths:
            require(_names(path) and bool(path), 'invalid modeled course')
            total += 1
            missing = tuple(x for x in path if x not in f.rules)
            if missing:
                results.append(Course(path, 'ACTIVITY_NOT_PRESENT_IN_MODEL', True)); continue
            if not any(demand.bearer in f.rules[x].parties for x in path):
                results.append(Course(path, 'NO_BEARER_PARTICIPATION_ANCHOR', True)); continue
            if visited >= demand.query_budget:
                results.append(Course(path, 'UNSEARCHED_QUERY_BUDGET', False,
                                      exercised_in_episode=set(path)<=set(e.schedule))); partial = True; continue
            visited += 1
            ident = (id(f), tuple(sorted(path)), tuple(sorted(present)))
            if ident not in cache:
                owner_calls += 1
                cache[ident] = _owner_course(f, ident[1], present, demand)
            value = cache[ident]
            results.append(Course(path, value.state, value.exhaustive, value.routes, value.cuts,
                                  set(path)<=set(e.schedule)))
            partial |= not value.exhaustive
        state = 'COURSES_READ' if all(x.exhaustive for x in results) else 'PARTIAL_COURSES'
        cases.append(case(state, tuple(results), attained=attained))
    return Reading(demand, family.state, 'PARTIAL_MATERIAL_OFFERS' if partial else
                   'COMPLETE_BOUNDED_MATERIAL_OFFERS', tuple(cases), total, visited, owner_calls)
