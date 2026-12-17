"""Sharp event identification over finite count or rational probability laws.

Inputs are qualified constraints on a common estimand, never a respondent join.
A variable is a source-interpreted state, possibly an entire response pattern.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
from math import prod
from typing import Hashable
import z3 as z


@dataclass(frozen=True)
class Basis:
    target: str
    time: str
    measure: str
    alignment: str
    # A finite frame needs actual common membership and count, never just N.
    frame: tuple[str, int] | None = None

    def __post_init__(self):
        if not all((self.target, self.time, self.measure, self.alignment)):
            raise ValueError("unqualified target")
        if self.frame is not None and (not self.frame[0] or
                type(self.frame[1]) is not int or self.frame[1] <= 0):
            raise ValueError("finite membership")


@dataclass(frozen=True)
class Event:
    axes: tuple[str, ...]
    cells: frozenset[tuple[Hashable, ...]]


def match(**values):
    return Event(tuple(values), frozenset([tuple(values.values())]))


@dataclass(frozen=True)
class Bound:
    basis: Basis
    source: str
    event: Event
    lo: F
    hi: F
    given: Event = match()


@dataclass(frozen=True)
class Range:
    lower: F | None
    upper: F | None
    may_be_undefined: bool
    # Projections of extremal feasible laws. Never label these observations.
    witnesses: tuple
    cells: int
    sources: tuple

    def decide(self, threshold):
        if self.may_be_undefined:
            return "CONDITION_CAN_BE_EMPTY"
        if self.lower >= threshold:
            return "ROBUST_YES"
        if self.upper < threshold:
            return "ROBUST_NO"
        return "DISCRIMINATING_EVIDENCE_NEEDED"


class Inconsistent(ValueError):
    pass


class Held(RuntimeError):
    pass


def bags(domains, scopes):
    """Min-fill elimination. Each separator is contained in a later bag."""
    graph = {a: set() for a in domains}
    for scope in scopes:
        for a in scope:
            graph[a].update(scope - {a})
    out = []
    while graph:
        def cost(a):
            n = graph[a]
            return (sum(j not in graph[i] for i, j in combinations(n, 2)),
                    prod(len(domains[i]) for i in n), a)
        a = min(graph, key=cost)
        n = graph.pop(a)
        out.append((a, *sorted(n)))
        for i in n:
            graph[i].remove(a)
            graph[i].update(n - {i})
    return out


def rational(v):
    return F(v.as_long()) if z.is_int_value(v) else F(v.numerator_as_long(), v.denominator_as_long())


def _system(domains, basis, bounds, questions, cell_budget, *, point=None, reserved=()):
    """Compile local tables once for a specified set of projections."""
    domains = {k: tuple(v) for k, v in domains.items()}
    if not domains or any(not v or len(set(v)) != len(v) for v in domains.values()):
        raise ValueError("invalid state domains")
    def scope(e):
        if len(set(e.axes)) != len(e.axes) or not domains.keys() >= set(e.axes):
            raise ValueError("invalid axes")
        for c in e.cells:
            if len(c) != len(e.axes) or any(x not in domains[a] for a, x in zip(e.axes, c)):
                raise ValueError("invalid cell")
        return set(e.axes)

    scopes = [scope(x) for x in questions]
    for b in bounds:
        if b.basis != basis or not b.source:
            raise ValueError("unaligned evidence")
        if any(type(x) not in (F, int) for x in (b.lo, b.hi)) or not 0 <= b.lo <= b.hi <= 1:
            raise ValueError("exact probability interval required")
        scopes.append(scope(b.event) | scope(b.given))
    order = bags(domains, scopes)
    size = sum(prod(len(domains[a]) for a in bag) for bag in order)
    if size > cell_budget:
        raise Held(f"unsearched: {size} local cells exceed budget")
    tables = {}
    conditions = []
    integer = basis.frame is not None
    total = z.IntVal(basis.frame[1]) if integer else z.Real("scale")
    if not integer:
        conditions.append(total >= 1)
    def find(s):
        return next(k for k in tables if s.issubset(k))
    def projection(bag, axes):
        result = {}
        ix = [bag.index(a) for a in axes]
        for cell, x in tables[bag].items():
            result.setdefault(tuple(cell[i] for i in ix), []).append(x)
        return {k: z.Sum(v) for k, v in result.items()}
    # Reverse elimination builds a junction forest. Add the eliminated axis
    # even for nonmaximal bags here so separators always have a parent.
    for i, bag in enumerate(reversed(order)):
        sep = bag[1:]
        parent = find(set(sep)) if sep else None
        make = z.FreshInt if integer else z.FreshReal
        tables[bag] = t = {c: make(f"b{i}_{j}") for j, c in
                           enumerate(product(*(domains[a] for a in bag)))}
        conditions.extend(v >= 0 for v in t.values())
        if reserved:
            # Reserve these full rows before gluing the residual integer
            # tables. Shared local cells must pay the entire multiplicity.
            if not integer:
                raise ValueError("row reservation requires finite counts")
            for c,v in t.items():
                conditions.append(v>=z.Sum([z.If(z.And(*(row[a]==domains[a].index(x)
                    for a,x in zip(bag,c))),1,0) for row in reserved]))
        if point is not None:
            # A consistent choice of one positive row per bag can occur
            # together in an extension by gluing those rows first.
            conditions.append(z.Or(*(z.And(v>0,*(point[a]==domains[a].index(x)
                for a,x in zip(bag,c))) for c,v in t.items())))
        if parent is None:
            conditions.append(z.Sum(list(t.values())) == total)
        else:
            l, r = projection(bag, sep), projection(parent, sep)
            conditions.extend(l[k] == r[k] for k in l)

    def mass(s, *events):
        bag = find(s)
        tests = [(tuple(bag.index(a) for a in e.axes), e.cells) for e in events]
        return z.Sum([v for c, v in tables[bag].items()
                      if all(tuple(c[i] for i in ix) in cells for ix, cells in tests)] + [z.IntVal(0)])
    for b, s in zip(bounds, scopes[len(questions):]):
        n, d = mass(s, b.event, b.given), mass(s, b.given)
        for a, sign in ((F(b.lo), 1), (F(b.hi), -1)):
            conditions.append(sign * a.denominator*n >= sign * a.numerator*d)
    def marginal(axes):
        return projection(find(set(axes)), axes)
    return conditions, marginal, mass, size, total


def identify(domains, basis, bounds, event, given=match(), *, cell_budget=65536,
             timeout_ms=10000):
    """Bound P(event | given). Restrictions are inclusive, conditional bounds
    are vacuous on empty conditioning cells. Supply positivity separately.
    """
    bounds = tuple(bounds)
    integer = basis.frame is not None
    joint = tuple(dict.fromkeys(event.axes + given.axes))
    questions = (Event(joint, frozenset()), event, given)
    conditions, marginal, mass, size, total = _system(domains,basis,bounds,questions,cell_budget)
    scope = set(joint)
    n, d = mass(scope, event, given), mass(scope, given)
    solver = z.Solver()
    solver.set(timeout=timeout_ms)
    solver.add(*conditions)
    def feasible(*assumptions):
        flag = solver.check(*assumptions)
        if flag == z.unknown:
            raise Held(solver.reason_unknown())
        return flag == z.sat
    if not feasible():
        raise Inconsistent("no common law")
    empty = feasible(d == 0)
    sources = tuple(dict.fromkeys(b.source for b in bounds))
    if not feasible(d > 0):
        return Range(None, None, True, (), size, sources)

    def extreme(sign):
        # Rational measures use Charnes-Cooper scaling. Integer tables
        # require fractional optimization without relaxing a single count.
        q = F(0)
        opt = z.Optimize()
        opt.set(timeout=timeout_ms)
        opt.add(*conditions, d >= 1 if integer else d == 1)
        while True:
            opt.push()
            objective = sign * (q.denominator*n - q.numerator*d)
            handle = opt.maximize(objective)
            if opt.check() != z.sat:
                raise Held(opt.reason_unknown())
            model = opt.model()
            val = lambda x: rational(model.eval(x))
            if val(objective) != rational(handle.upper()):
                raise Held("uncertified extremum")
            new = val(n) / val(d)
            opt.pop()
            if not integer or new == q:
                axes = tuple(sorted(scope))
                w = {k: val(v)/val(total) for k, v in marginal(axes).items()
                     if val(v)}
                return new, (axes, w)
            q = new
    lo, left = extreme(-1)
    hi, right = extreme(1)
    return Range(lo, hi, empty, (left, right), size, sources)


@dataclass(frozen=True)
class Separation:
    # Two feasible target tables giving different decisions despite identical
    # proposed observations. Empty if no such pair can exist.
    example: dict
    conflict: tuple
    selected: tuple | None
    rejected: tuple
    cells: int


def separate(domains, basis, bounds, focus, decision, offers, *, cell_budget=65536,
             timeout_ms=10000):
    """First sufficient single projection in supplied cost order.

    decision is a pure function of the focus count table returning a Z3
    expression. Each trial only needs bags for focus, offer and evidence.
    A solver timeout or a cell cap cannot certify insufficiency or optimality.
    """
    return separate_each(domains,basis,bounds,focus,lambda t:(decision(t),),offers,
                         cell_budget=cell_budget,timeout_ms=timeout_ms)[0]


def separate_each(domains,basis,bounds,focus,decisions,offers,*,cell_budget=65536,
                  timeout_ms=10000,package_budget=None):
    """Share the compatible laws across decisions on the same focus.
    One witness can defeat many claims. One unsatisfiable disjunction can
    certify all remaining claims. Each claim keeps its own cheapest job.
    """
    if not basis.frame:
        raise Held("finite common frame required")
    bounds = tuple(bounds)
    domains = {a:tuple(v) for a,v in domains.items()}
    focus = tuple(focus)
    peak = 0
    offers = tuple(map(tuple,offers))
    if not all(offers):
        raise ValueError("empty candidate measurement")
    if package_budget is not None:
        return _packages(domains,basis,bounds,focus,decisions,offers,
                         cell_budget,timeout_ms,package_budget)
    for offer in ((), *offers):
        questions = tuple(Event(a,frozenset()) for a in (focus,offer))
        solver = z.Solver()
        solver.set(timeout=timeout_ms)
        def copy():
            conditions, marginal, _, size, _ = _system(
                domains,basis,bounds,questions,cell_budget//2)
            solver.add(*conditions)
            t = marginal(focus)
            return t, tuple(decisions(t)), marginal(offer), size
        x, dx, a, size = copy()
        y, dy, b, _ = copy()
        peak = max(peak,2*size)
        def sat(*args):
            result = solver.check(*args)
            if result == z.unknown:
                raise Held(solver.reason_unknown())
            return result == z.sat
        if not offer:
            if not sat():
                raise Inconsistent("no common law")
            model = solver.model()
            example = {k:n for k,v in x.items() if (n:=model.eval(v).as_long())}
            pending = set(range(len(dx)))
            answers = [None]*len(dx)
            conflicts = [()]*len(dx)
            rejected = [[] for _ in dx]
        if not dx or len(dx)!=len(answers) or len(dy)!=len(answers):
            raise ValueError("fixed nonempty decision sequence required")
        solver.add(*(a[k]==b[k] for k in a))
        differences = [l!=r for l,r in zip(dx,dy)]
        differences = [z.BoolVal(v) if type(v) is bool else v for v in differences]
        undecided = pending.copy()
        while undecided and sat(z.Or(*(differences[i] for i in undecided))):
            model = solver.model()
            def witness(t):
                return {k:n for k,v in t.items() if (n:=model.eval(v).as_long())}
            pair = witness(x),witness(y)
            common = witness(a)
            changed = {i for i in undecided if z.is_true(model.eval(differences[i]))}
            if not changed:
                raise Held("unresolved witness")
            for i in changed:
                if offer:
                    rejected[i].append((offer,common,pair))
                else:
                    conflicts[i] = pair
            undecided -= changed
        for i in undecided:
            answers[i] = Separation(example,conflicts[i],offer,tuple(rejected[i]),peak)
        pending -= undecided
        if not pending:
            break
    for i in pending:
        answers[i] = Separation(example,conflicts[i],None,tuple(rejected[i]),peak)
    return tuple(answers)


@dataclass(frozen=True)
class Envelope:
    lower: F
    upper: F
    # Each extremum is a limit. Only attained ends have a witness.
    witnesses: tuple
    sources: tuple


def supported_range(domains,basis,bounds,event,given,required,*,cell_budget=65536,
                    timeout_ms=10000):
    """Conditional envelope under simultaneous strict support requirements.

    Continuous calibrated laws only. Convex mixing of an extremizer with
    any strictly feasible law proves sharpness, not endpoint attainment.
    """
    if basis.frame:
        raise Held("strict-support closure requires divisible model mass")
    bounds = tuple(bounds)
    domains = {a:tuple(v) for a,v in domains.items()}
    scope = set(event.axes) | set(given.axes)
    axes = tuple(sorted(scope))
    questions = (Event(axes,frozenset()),event,given,*required)
    constraints, marginal, mass, _, total = _system(domains,basis,bounds,questions,cell_budget)
    solver = z.Solver()
    solver.set(timeout=timeout_ms)
    n,d = mass(scope,event,given),mass(scope,given)
    solver.add(*constraints,total==1,d>0,*(mass(set(e.axes),e)>0 for e in questions[3:]))
    def feasible(*args):
        flag = solver.check(*args)
        if flag==z.unknown:
            raise Held(solver.reason_unknown())
        return flag==z.sat
    if not feasible():
        raise Inconsistent("no common law supports the requested prefixes")
    limits = identify(domains,basis,bounds,event,given,cell_budget=cell_budget,
                      timeout_ms=timeout_ms)
    def attain(q):
        if not feasible(q.denominator*n==q.numerator*d):
            return None
        model = solver.model()
        return axes,{c:p for c,x in marginal(axes).items() if (p:=rational(model.eval(x)))}
    return Envelope(limits.lower,limits.upper,tuple(map(attain,(limits.lower,limits.upper))),
                    limits.sources)


def separating_sets(solver,agreed,witness,budget):
    """Minimal equalities excluding every model of the disagreement."""
    from mastra.field import minimal_hits
    failures,proved = [],set()
    tests = 0
    def finish(sets):
        return tuple(failures),sets,tests
    while True:
        candidates = minimal_hits([difference for difference,_ in failures],budget)
        if candidates is None:
            return finish(None)
        pending = next((keys for keys in candidates if keys not in proved),None)
        if pending is None:
            return finish(candidates)
        if tests>=budget:
            return finish(None)
        tests += 1
        outcome = solver.check(*(agreed[i] for i in pending))
        if outcome==z.unknown:
            raise Held("unresolved separation")
        if outcome==z.unsat:
            proved.add(pending)
            continue
        model = solver.model()
        def true(t):
            return z.is_true(model.eval(t,model_completion=True))
        difference = frozenset(i for i,x in enumerate(agreed) if not true(x))
        # Remove incidental disagreements before expanding the transversal.
        for i in sorted(difference):
            if i not in difference:
                continue
            trial = solver.check(*(x for j,x in enumerate(agreed)
                                   if j==i or j not in difference))
            if trial==z.sat:
                model = solver.model()
                difference = frozenset(j for j,x in enumerate(agreed) if not true(x))
        witnesses = witness(model)
        failures.append((difference,witnesses))
        if not difference:
            return finish(())



@dataclass(frozen=True)
class Packages:
    example: dict
    offers: tuple
    packages: tuple
    rejected: tuple
    cells: int
    tests: int

    @property
    def selected(self):
        return self.packages[0] if self.packages else None


def _packages(domains,basis,bounds,focus,decisions,offers,cell_budget,timeout_ms,budget):
    if type(budget) is not int or budget<1:
        raise ValueError("positive separation budget required")
    offers = tuple(dict.fromkeys(offers))
    questions = tuple(Event(a,frozenset()) for a in (focus,*offers))
    solver = z.Solver()
    solver.set(timeout=timeout_ms)
    def copy():
        constraints,marginal,_,size,_ = _system(domains,basis,bounds,questions,cell_budget//2)
        solver.add(*constraints)
        t = marginal(focus)
        return t,tuple(decisions(t)),tuple(map(marginal,offers)),size
    x,dx,a,size = copy()
    y,dy,b,_ = copy()
    if not dx or len(dx)!=len(dy):
        raise ValueError("fixed nonempty decision sequence required")
    result = solver.check()
    if result==z.unknown:
        raise Held(solver.reason_unknown())
    if result==z.unsat:
        raise Inconsistent("no common law")
    def counts(t,m):
        return {k:n for k,v in t.items() if (n:=m.eval(v).as_long())}
    example = counts(x,solver.model())
    agreed = tuple(z.And(*(l[k]==r[k] for k in l)) for l,r in zip(a,b))
    def witness(model):
        return tuple((counts(t,model),tuple(counts(u,model) for u in margins))
                     for t,margins in ((x,a),(y,b)))
    proofs = []
    for left,right in zip(dx,dy):
        solver.push()
        solver.add(left!=right)
        rejected,sets,tests = separating_sets(solver,agreed,witness,budget)
        solver.pop()
        if sets is None:
            raise Held("incomplete margin search")
        packages = tuple(tuple(offers[i] for i in sorted(keys)) for keys in sets)
        proofs.append(Packages(example,offers,packages,rejected,2*size,tests))
    return tuple(proofs)


@dataclass(frozen=True)
class TwoStage:
    first: tuple
    continuations: tuple
    # One first answer for which each continuation still allows disagreement.
    obstruction: tuple
    cells: int


def two_stage(domains,basis,bounds,questions,first,continuations,*,
              cell_budget=65536,timeout_ms=10000):
    """Can the second measurement depend on the answer to the first?

    Each (focus, decisions) uses the separate_each count interface. A
    strategy must settle the whole vector in at most one remaining job.
    No enumeration of first answers or probability over possible responses.
    """
    first,continuations = tuple(first),tuple(dict.fromkeys(map(tuple,continuations)))
    questions,bounds = tuple(questions),tuple(bounds)
    if not basis.frame or not first or not questions or not all(continuations):
        raise Held("finite frame and explicit measurements required")
    solver = z.Solver()
    solver.set(timeout=timeout_ms)
    shared = None
    pairs = []
    used = 0
    for second in continuations or ((),):
        scopes = tuple(Event(tuple(a),frozenset()) for a in
                       (first,second,*(f for f,_ in questions)))
        per_copy = (cell_budget-used)//2
        def copy():
            nonlocal shared,used
            rules,margin,_,size,_ = _system(domains,basis,bounds,scopes,per_copy)
            used += size
            solver.add(*rules)
            initial = margin(first)
            if shared is None:
                shared = initial
            else:
                solver.add(*(v==shared[k] for k,v in initial.items()))
            tables = tuple(margin(tuple(f)) for f,_ in questions)
            labels = tuple(value for t,(_,fn) in zip(tables,questions) for value in fn(t))
            return tables,labels,margin(second)
        left = copy()
        right = copy()
        x,dx,a = left
        y,dy,b = right
        if not dx or len(dx)!=len(dy):
            raise ValueError("fixed nonempty decision vector required")
        solver.add(*(v==b[k] for k,v in a.items()))
        if not pairs:
            state = solver.check()
            if state==z.unknown:
                raise Held(solver.reason_unknown())
            if state==z.unsat:
                raise Inconsistent("no compatible first answer")
        solver.add(z.Or(*(u!=v for u,v in zip(dx,dy))))
        pairs.append((second,a,x,y))
    state = solver.check()
    if state==z.unknown:
        raise Held(solver.reason_unknown())
    if state==z.unsat:
        return TwoStage(first,continuations,(),used)
    model = solver.model()
    def counts(t):
        return {k:n for k,v in t.items() if (n:=model.eval(v).as_long())}
    evidence = tuple((q,counts(a),tuple(map(counts,x)),tuple(map(counts,y)))
                     for q,a,x,y in pairs)
    return TwoStage(first,continuations,(counts(shared),evidence),used)


def sparse_completion(domains,basis,bounds,*,cell_budget=65536):
    """One compatible integer law, solely for proposing tests.

    Glue positive local counts by separator, splitting only at count
    boundaries. Never expand the common frame into individual records.
    """
    if not basis.frame:
        raise Held("finite cohort required")
    domains = {k:tuple(v) for k,v in domains.items()}
    bounds = tuple(bounds)
    rules,marginal,_,size,_ = _system(domains,basis,bounds,(),cell_budget)
    solver = z.Solver()
    solver.set(timeout=10000)
    solver.add(*rules)
    answer = solver.check()
    if answer==z.unknown:
        raise Held(solver.reason_unknown())
    if answer==z.unsat:
        raise Inconsistent("no common law")
    model = solver.model()
    order = bags(domains,[set(b.event.axes+b.given.axes) for b in bounds])
    rows = [({},basis.frame[1])]
    for bag in reversed(order):
        bins = {}
        for cell,v in marginal(bag).items():
            n = model.eval(v).as_long()
            if n:
                bins.setdefault(cell[1:],[]).append((cell[0],n))
        joined = []
        for row,n in rows:
            options = bins[tuple(row[a] for a in bag[1:])]
            while n:
                state,k = options.pop()
                take = min(n,k)
                joined.append(({**row,bag[0]:state},take))
                if k>take:
                    options.append((state,k-take))
                n -= take
        rows = joined
    return tuple(rows),size
