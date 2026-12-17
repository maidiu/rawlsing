"""P07 comparison plus separately hypothesized trajectories. No linkage."""
from dataclasses import dataclass
from fractions import Fraction as F
from rawlsing_next.pre553_empirical_objects import canonical_json
from mastra.families import Basis, Bound, Event, Held, identify, match


@dataclass(frozen=True)
class Regime:
    before: str
    after: str
    allowed: frozenset
    warrant: str


def _anchors(compare,premise,times,left,right,regimes):
    receipt = compare()
    movement = receipt["movement"]
    if movement is None:
        raise Held(receipt["state"])
    if not premise or left not in times or right not in times or list(times).index(left)>=list(times).index(right):
        raise ValueError("explicit path hypothesis and ordered anchor mapping required")
    basis = Basis(receipt["use_ref"]["content_hash"],canonical_json(list(times)),
                  "modeled mass calibrated to raw sample",premise)
    bs = []
    for position in movement["positions"]:
        for cell in position["cells"]:
            state = canonical_json([position["position"],cell["repertoire"]])
            for name,axis in [("left",left),("right",right)]:
                weight = F(*cell[name+"_joint"]["$exact_fraction"])
                bs.append(Bound(basis,receipt["receipt_hash"],match(**{axis:state}),weight,weight))
    edges = list(zip(times,list(times)[1:]))
    if [(r.before,r.after) for r in regimes]!=edges:
        raise ValueError("missing regime, no automatic continuity")
    for r in regimes:
        bs.append(Bound(basis,r.warrant,Event((r.before,r.after),r.allowed),1,1))
    return receipt,basis,bs


def backfill(compare, *, premise, times, left, right, regimes, event,
             given=match(), cell_budget=65536):
    """Conditional model sensitivity, including pre-anchor and rupture times.

    compare is the live P07 owner invocation, not its saved output. The
    imposed endpoint masses are descriptive calibrations. A caller supplies
    the ordered domains, time mapping, transition support and premise.
    """
    receipt,basis,bs = _anchors(compare,premise,times,left,right,regimes)
    outcome = identify(times,basis,bs,event,given,cell_budget=cell_budget)
    if compare()!=receipt:
        raise Held("changed temporal comparison")
    return dict(grade="HYPOTHETICAL_PATH_FAMILY",premise=premise,anchors=(left,right),
                comparison=receipt,answer=outcome,observed_transitions=None,interpolation=None)


@dataclass(frozen=True)
class Setting:
    """A supplied association of a path class to an independent model.
    A branch describes a complete alternative application of the field.
    """
    scope: tuple
    condition: Event
    courses: tuple
    warrant: str


@dataclass(frozen=True)
class Guarantee:
    value: F
    # Primal randomized courses and a least favourable conditional
    # distribution over historical settings giving a matching upper bound.
    lottery: tuple
    adverse: tuple
    success_by_setting: tuple
    columns: int
    populations: int


def guarantee(compare, horizon, settings, *, premise, times, left, right, regimes,
              lottery_warrant, given=match(), withdrawn=(), cell_budget=65536,
              course_budget=256, population_budget=256, timeout_ms=10000):
    """Best worst-case conditional reach under hypothetical path laws.

    No timetable is chosen for use. Every course must be possible on all
    histories surviving calibration, even those outside the queried group.
    """
    from dataclasses import replace
    import z3 as z
    from mastra.families import _system, Inconsistent, rational
    from mastra.plans import Courses, _check
    from mastra.horizon import Horizon

    times = {a:tuple(v) for a,v in times.items()}
    settings,regimes,withdrawn = tuple(settings),tuple(regimes),frozenset(withdrawn)
    if (not lottery_warrant or len(settings)!=len(horizon.fields)
            or type(population_budget) is not int or population_budget<1
            or type(timeout_ms) is not int or timeout_ms<1):
        raise Held("bounded matched historical question required")
    for s,f in zip(settings,horizon.fields):
        if (s.scope!=f.scope or not s.warrant or not s.courses or
                any(not p or not set(p)<=f.rules.keys() for p in s.courses)):
            raise Held("unmatched historical setting")
    receipt,basis,bs = _anchors(compare,premise,times,left,right,regimes)
    events = tuple(s.condition for s in settings)
    joins = [set(e.axes)|set(given.axes) for e in events]
    questions = (given,*events,*(Event(tuple(sorted(j)),frozenset()) for j in joins))
    point = {a:z.FreshInt("state") for a in times}
    # Support check is separate from optimizing mass. A strict choice of
    # representative row must not perturb the closed calibration LP.
    family,_,mass,size,_ = _system(times,basis,bs,questions,cell_budget)
    support,_,_,_,_ = _system(times,basis,bs,questions,cell_budget,point=point)
    solver = z.Solver()
    solver.set(timeout=timeout_ms)
    solver.add(*support)
    if not _check(solver):
        raise Inconsistent("no compatible historical law")
    def possible(test):
        solver.push()
        try:
            solver.add(test)
            return _check(solver)
        finally:
            solver.pop()
    def occurs(e):
        return z.Or(*(z.And(*(point[a]==times[a].index(v) for a,v in zip(e.axes,c)))
                      for c in e.cells))
    membership = tuple(occurs(e) for e in events)
    if possible(z.Sum([z.If(x,1,0) for x in membership])!=1):
        raise Held("gap or overlap on a possible historical path")
    live = tuple(i for i,x in enumerate(membership) if possible(x))
    d = mass(set(given.axes),given)
    check = z.Solver()
    check.set(timeout=timeout_ms)
    check.add(*family,d==0)
    empty = _check(check)
    def result(answer):
        if compare()!=receipt:
            raise Held("changed temporal comparison")
        return dict(grade="HYPOTHETICAL_ROBUST_REACH",comparison=receipt,premise=premise,
                    times=times,anchors=(left,right),regimes=regimes,settings=settings,
                    history=horizon.scope,lottery_warrant=lottery_warrant,withdrawn=withdrawn,
                    given=given,may_be_undefined=empty,live=live,local_cells=size,answer=answer,
                    observed_transitions=None,selected_law=None)
    if not possible(occurs(given)):
        return result(None)
    # Drop only globally impossible settings. Conditioning on a later result
    # must never tell an office which earlier action to choose.
    world = horizon
    if len(live)!=len(settings):
        _,offices,news,warrant = horizon.scope
        world = Horizon([horizon.fields[i] for i in live],dict(offices),
                        [replace(n,contents=tuple(n.contents[i] for i in live)) for n in news],
                        correspondence=warrant)
    pool = Courses(world,withdrawn=withdrawn,budget=course_budget,timeout_ms=timeout_ms)
    hit = [z.If(z.Or(*(z.And(*(row[k] for k in p)) for p in settings[i].courses)),
                z.RealVal(1),z.RealVal(0)) for i,row in zip(live,world.rows)]
    weights = [mass(joins[i],given,events[i]) for i in live]

    def worst(rates):
        # Scaled path mass makes this conditional optimization linear.
        # Lexicographic tie breaking selects a projected extreme point.
        lp = z.Optimize()
        lp.set(timeout=timeout_ms)
        lp.add(*family,d==1)
        obj = z.Sum([z.RealVal(q)*w for q,w in zip(rates,weights)])
        handles = [lp.minimize(t) for t in (obj,*weights)]
        if lp.check()!=z.sat:
            raise Held("historical optimum unavailable")
        values = tuple(rational(lp.model().eval(t)) for t in (obj,*weights))
        if values!=tuple(rational(t.lower()) for t in handles):
            raise Held("uncertified historical optimum")
        return values[0],values[1:]

    competitors = []
    scores = []
    _,law = worst([0]*len(live))
    for _ in range(population_budget):
        competitors.append(law)
        scores.append(z.Sum([z.RealVal(p)*h for p,h in zip(law,hit)]))
        optimum = pool._maximize((),scores,z.RealVal(1))
        rates = tuple(sum((q for q,rows in optimum.mixture
                           if any(set(p)<=rows[j] for p in settings[i].courses)),F())
                      for j,i in enumerate(live))
        lower,law = worst(rates)
        if lower==optimum.value:
            adverse = tuple(sum(p*competitors[i][j] for i,p in optimum.scores)
                            for j in range(len(live)))
            return result(Guarantee(lower,optimum.mixture,adverse,rates,
                                    len(pool.columns),len(competitors)))
        if lower>optimum.value or law in competitors:
            raise Held("inconsistent historical separation")
    raise Held("population budget exhausted before certification")
