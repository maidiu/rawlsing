"""Candidate generation on one admitted S04 projection. No row recovery.

A state is kept as canonical JSON, preserving the owner's typed distinctions.
The predictor is an exploratory challenger, never a substitute distribution.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from math import comb
from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next.pre553_s04_general_joint_algebra import S04ProjectionAnswer
from mastra.families import Held


@dataclass(frozen=True)
class Pattern:
    predictors: tuple
    loss: F
    # Each populated branch, including singletons. One cell can challenge a rule.
    counts: dict


@dataclass(frozen=True)
class Forecast:
    target: int
    receipt: object
    baseline: Pattern
    best: Pattern
    visited: tuple
    remaining_by_order: dict
    # Within-sample deletion sensitivity, NOT independent validation.
    gain: F


def cells(answer):
    if type(answer) is not S04ProjectionAnswer:
        raise TypeError("S04 projection required")
    m = answer.material()
    if m["state"] != "OBSERVED_FULL_CASE_SUPPORT":
        raise Held(m["state"])
    return [(tuple(map(canonical_json, c["output_states"])), c["raw_count"])
            for c in m["complete_output_cells"]]


def partition(rows, target, axes, k):
    """Laplace-smoothed leave-one-out multiclass Brier. O(positive cells)."""
    bins = defaultdict(Counter)
    for row, n in rows:
        bins[tuple(row[i] for i in axes)][row[target]] += n
    cost = F()
    total = 0
    for counts in bins.values():
        n = sum(counts.values())
        total += n
        denom = n - 1 + k
        squares = sum((x+1)**2 for x in counts.values()) + k - len(counts)
        for x in counts.values():
            # Withhold one case of the true class before scoring its forecast.
            cost += x * F(denom**2 - 2*x*denom + squares - 2*x - 1, denom**2)
    return Pattern(axes, cost/total, dict(bins))


def forecast(answer, target, predictors, *, budget, max_order=None):
    """Interleave orders, retaining zero-gain and unvisited dispositions."""
    rows = cells(answer)
    width = len(rows[0][0])
    if (type(target) is not int or not 0 <= target < width or
            any(type(i) is not int or not 0 <= i < width or i == target for i in predictors)
            or len(set(predictors)) != len(predictors) or budget < 0):
        raise ValueError("invalid predictor/target or budget")
    k = len({r[target] for r, _ in rows})
    positive = [(r,n) for r,n in rows if n]
    best = base = partition(positive,target,(),k)
    pending = {i: comb(len(predictors), i) for i in range(1,len(predictors)+1)}
    streams = {i: combinations(predictors,i) for i in pending if max_order is None or i <= max_order}
    visited = []
    while streams and len(visited) < budget:
        for i in tuple(streams):
            axes = next(streams[i], None)
            if axes is None:
                del streams[i]
                continue
            p = partition(positive,target,axes,k)
            pending[i] -= 1
            visited.append((axes,p.loss))
            if (p.loss,len(axes),axes) < (best.loss,len(best.predictors),best.predictors):
                best = p
            if len(visited) == budget:
                break
    return Forecast(target, answer.ref, base, best, tuple(visited), pending, base.loss-best.loss)


def exceptions(answer, forecast):
    """Each class below the branch mode, with intact branch ancestry."""
    if forecast.receipt != answer.ref:
        raise ValueError("forecast from different observation")
    for values, counts in forecast.best.counts.items():
        for y, n in counts.items():
            if n < max(counts.values()):
                yield dict(zip(forecast.best.predictors,values)), y, n


def incidence(workspace,axis,given):
    """Simultaneous incidence and multiplicity for admitted whole selections.

    Never decompose ordered/repeated acts as if they were set choices.
    Support fractions denominator is people, not selections.
    """
    from rawlsing_next.pre553_s04_general_joint_algebra import S04Projection
    answer = workspace.query(S04Projection((axis,),given))
    topology = workspace._material["full_query_target_topology"]["components"][axis]["topology"]
    if topology not in ("UNORDERED_MULTISELECT_SET","MULTISELECT","UNORDERED_MULTISELECT"):
        raise Held("option incidence requires selection topology")
    m = answer.material()
    if m["state"]!="OBSERVED_FULL_CASE_SUPPORT":
        raise Held(m["state"])
    people, mentions = Counter(), Counter()
    for cell in m["complete_output_cells"]:
        pattern = cell["output_states"][0]
        if not isinstance(pattern,list):
            raise Held("no explicit selection pattern")
        n = cell["raw_count"]
        for option,k in Counter(map(canonical_json,pattern)).items():
            people[option] += n
            mentions[option] += k*n
    return answer,people,mentions


@dataclass(frozen=True)
class Boundary:
    receipt: object
    targets: tuple
    context: tuple
    predictors: tuple
    tolerance: F
    cases: int
    # Each member is (predictor indices, minimum count in error).
    sufficient: tuple
    insufficient: tuple
    new_counts: int
    # None iff every subset has been classified by monotonicity.
    unfinished: tuple | None


def determinants(answer, targets, predictors, *, context=(), tolerance=F(0),
                 budget=128, numerical=None):
    """Find both frontiers of modal prediction on a fixed measured extent.

    Whole output configurations are the classes. 'sufficient' means only
    that the empirical minimum misclassification fraction meets tolerance.
    This is neither probabilistic sufficiency nor a validation estimate.
    """
    all_rows = cells(answer)
    width = len(all_rows[0][0])
    targets,predictors,context = tuple(targets),tuple(predictors),tuple(context)
    indices = targets+predictors+tuple(i for i,v in context)
    if (not targets or any(type(i) is not int or not 0<=i<width for i in indices)
            or len(set(indices))!=len(indices) or type(tolerance) is not F
            or not 0<=tolerance<1 or type(budget) is not int or budget<0):
        raise ValueError("disjoint roles, exact tolerance and finite budget required")
    rows = [(r,tuple(r[i] for i in targets),n) for r,n in all_rows
            if n and all(r[i]==v for i,v in context)]
    total = sum(n for r,y,n in rows)
    if not total:
        raise Held("empty determinant extent")
    cache = numerical if numerical is not None else {}
    used = 0
    def error(keys):
        nonlocal used
        name = ("modal",answer.ref,targets,context,keys)
        if name not in cache:
            if used>=budget:
                return None
            bins = defaultdict(Counter)
            for row,y,n in rows:
                bins[tuple(row[i] for i in keys)][y] += n
            cache[name] = total-sum(max(c.values()) for c in bins.values())
            used += 1
        return cache[name]

    limit = total*tolerance
    good,bad,todo = monotone_boundary(predictors,error,lambda cost:cost<=limit)
    return Boundary(answer.ref,targets,context,predictors,tolerance,total,good,bad,used,todo)


def monotone_boundary(predictors, evaluate, passes):
    """Minimal passes, maximal failures, unfinished seed on oracle limit.

    Requires upward-closed success over subsets of the ordered indices.
    None from evaluate means unknown. Never treat that as a failure.
    """
    import z3 as z
    choose = {i:z.Bool(f"take_{i}") for i in predictors}
    solver = z.Solver()
    solver.set(timeout=10000)
    good,bad = [],[]
    def finish(todo):
        return tuple(good),tuple(bad),todo
    seed = predictors
    while True:
        keys = seed
        cost = evaluate(keys)
        if cost is None:
            return finish(seed)
        ok = passes(cost)
        for i in predictors:
            if (i in keys)!=ok:
                continue
            trial = tuple(j for j in predictors if (j in keys) != (j==i))
            e = evaluate(trial)
            if e is None:
                return finish(seed)
            if passes(e)==ok:
                keys,cost = trial,e
        if ok:
            good.append((keys,cost))
            solver.add(z.Or(*(z.Not(choose[i]) for i in keys)))
        else:
            bad.append((keys,cost))
            solver.add(z.Or(*(choose[i] for i in predictors if i not in keys)))
        state = solver.check()
        if state==z.unsat:
            return finish(None)
        if state==z.unknown:
            raise Held(solver.reason_unknown())
        model = solver.model()
        seed = tuple(i for i,x in choose.items() if z.is_true(model.eval(x)))


@dataclass(frozen=True)
class FamilyBoundary:
    sources: tuple
    meanings: tuple
    targets: tuple
    predictors: tuple
    context: tuple
    tolerance: F
    # Only certified extrema are exported. A conflict interrupts the proof.
    sufficient: tuple
    insufficient: tuple
    conflict_axes: tuple | None
    separation: object
    tested: int
    seed_cells: int
    seed_rows: int


def _modal_decision(table,targets,predictors,context,tolerance):
    import z3 as z
    groups = defaultdict(list)
    stop = len(targets)+len(predictors)
    for c,n in table.items():
        if c[stop:]==tuple(v for _,v in context):
            groups[c[len(targets):stop]].append(n)
    def largest(values):
        best = values[0]
        for v in values[1:]:
            best = z.If(best>=v,best,v)
        return best
    total = z.Sum([n for g in groups.values() for n in g])
    hits = z.Sum([largest(g) for g in groups.values()])
    return (total-hits)*tolerance.denominator<=total*tolerance.numerator


def _pair_challenge(domains,basis,bounds,targets,context,cell_budget):
    """Two different target configurations coexisting in one completion."""
    import z3 as z
    from mastra.families import _system
    domains = {a:tuple(v) for a,v in domains.items()}
    rows = tuple({a:z.FreshInt("profile") for a in domains} for _ in range(2))
    rules,_,_,_,_ = _system(domains,basis,bounds,(),cell_budget,reserved=rows)
    solver = z.Solver()
    solver.set(timeout=10000)
    solver.add(*rules)
    for row in rows:
        solver.add(*(z.And(0<=x,x<len(domains[a])) for a,x in row.items()))
        solver.add(*(row[a]==domains[a].index(v) for a,v in context))
    l,r = rows
    solver.add(z.Or(*(l[a]!=r[a] for a in targets)))
    def challenged(keys):
        result = solver.check(*(l[a]==r[a] for a in keys))
        if result==z.unknown:
            raise Held(solver.reason_unknown())
        return result==z.sat
    return challenged


def family_boundary(study,targets,predictors,*,offers,context=(),tolerance=F(0),
                    budget=256,cell_budget=65536):
    """Certify the entire modal boundary without a single wide observation.

    One sparse completion proposes an antichain. If *any* other law has
    a different boundary, monotonicity forces disagreement on a minimal
    success or maximal failure of the proposal. Test only those scopes.
    """
    from math import prod
    from mastra.families import sparse_completion,separate

    targets,predictors,context = tuple(targets),tuple(predictors),tuple(context)
    fixed = tuple(a for a,_ in context)
    axes = targets+predictors+fixed
    study._roles(axes)
    if (not targets or type(tolerance) is not F or not 0<=tolerance<1
            or type(budget) is not int or budget<1):
        raise ValueError("targets, exact tolerance and positive budget required")
    basis,domains,bounds = study.evidence()
    if not set(axes)<=domains.keys() or any(v not in domains[a] for a,v in context):
        raise Held("outside retained domains")
    if context and not any(set(fixed)<=set(panel) for panel in study.panels):
        raise Held("unmeasured context support")
    menu = tuple(dict.fromkeys(map(tuple,offers)))
    for offer in menu:
        study._roles(offer)
        if not offer or not set(offer)<=domains.keys():
            raise Held("unbound predictor measurement")
    def cost(names):
        return prod(len(domains[a]) for a in names)
    menu = tuple(sorted(menu,key=cost))
    rows,size = sparse_completion(domains,basis,bounds,cell_budget=cell_budget)
    selected = [(row,n) for row,n in rows if all(row[a]==v for a,v in context)]
    total = sum(n for _,n in selected)
    if not total:
        raise Held("empty determinant extent")
    cache = {}
    def error(keys):
        if keys not in cache:
            if len(cache)>=budget:
                raise Held("incomplete candidate boundary")
            bins = defaultdict(Counter)
            for row,n in selected:
                bins[tuple(row[a] for a in keys)][tuple(row[a] for a in targets)] += n
            cache[keys] = total-sum(max(g.values()) for g in bins.values())
        return cache[keys]
    good,bad,_ = monotone_boundary(predictors,error,lambda n:n<=total*tolerance)
    def finish(yes,no,focus=None,proof=None):
        return FamilyBoundary(tuple(dict.fromkeys(b.source for b in bounds)),
            tuple(study.meanings[a] for a in axes),targets,predictors,context,tolerance,
            yes,no,focus,proof,len(cache),size,len(rows))
    challenge = None
    for keys,loss in sorted((*good,*bad),key=lambda pair:cost(pair[0])):
        focus = targets+keys+fixed
        if any(set(focus)<=set(panel) for panel in study.panels):
            continue
        if not loss:
            if challenge is None:
                challenge = _pair_challenge(domains,basis,bounds,targets,context,cell_budget)
            if not challenge(keys):
                continue
        def decision(t):
            return _modal_decision(t,targets,keys,context,tolerance)
        proof = separate(domains,basis,bounds,focus,decision,menu,cell_budget=cell_budget)
        if proof.conflict:
            return finish(None,None,focus,proof)
    # Counts of errors in a seed need not be identified at a nonzero tolerance.
    return finish(tuple(k for k,_ in good),tuple(k for k,_ in bad))


def learn_boundary(study,targets,predictors,*,offers,jobs=0,issuer=None,**kw):
    """Challenge a sparse proposal. Recompute after each discriminating answer."""
    from mastra.rivals import _receive
    if type(jobs) is not int or jobs<0:
        raise ValueError("nonnegative measurement budget required")
    targets,predictors,offers = tuple(targets),tuple(predictors),tuple(map(tuple,offers))
    kw["context"] = tuple(kw.get("context",()))
    trail = []
    while True:
        boundary = family_boundary(study,targets,predictors,offers=offers,**kw)
        trail.append(boundary)
        if not boundary.separation or not boundary.separation.selected:
            return tuple(trail)
        received,fresh = _receive(study,boundary.separation.selected,issuer if jobs else None)
        if not received:
            return tuple(trail)
        jobs -= fresh


@dataclass(frozen=True)
class RuleInquiry:
    targets: tuple
    predictors: tuple
    context: tuple
    offers: tuple
    sources: tuple
    readings: tuple
    # Pairs of required input values and required population tables.
    minimal: tuple
    conflicts: tuple
    cells: int
    tests: int


def shared_rules(study,targets,predictors,*,context=(),offers=(),budget=128,cell_budget=65536):
    """Find all minimal combinations identifying one exact prediction rule.

    A rule may use a future table's answer and the focal case's predictors.
    Two compatible laws need not be the same, even at zero modal error.
    """
    import z3 as z
    from mastra.families import _system,Event,Inconsistent,separating_sets

    targets,predictors,context = tuple(targets),tuple(predictors),tuple(context)
    fixed = tuple(a for a,v in context)
    axes = targets+predictors+fixed
    study._roles(axes)
    if not targets or type(budget) is not int or budget<1:
        raise ValueError("targets and a positive search budget required")
    offers = tuple(dict.fromkeys(map(tuple,offers)))
    basis,domains,bounds = study.evidence()
    if (not basis.frame or not set(axes)<=domains.keys()
            or any(v not in domains[a] for a,v in context)):
        raise Held("unbound rule context")
    for offer in offers:
        study._roles(offer)
        if not offer or not set(offer)<=domains.keys():
            raise Held("unknown rule measurement")
    questions = tuple(Event(o,frozenset()) for o in offers)
    solver = z.Solver()
    solver.set(timeout=10000)

    def copy():
        row = {a:z.FreshInt("case") for a in domains}
        rules,marginal,_,size,_ = _system(domains,basis,bounds,questions,
                                          cell_budget//2,point=row)
        solver.add(*rules)
        solver.add(*(row[a]==domains[a].index(v) for a,v in context))
        return row,tuple(map(marginal,offers)),size

    l,left,size = copy()
    r,right,_ = copy()
    state = solver.check()
    if state==z.unknown:
        raise Held(solver.reason_unknown())
    if state==z.unsat:
        if context:
            raise Held("no compatible supported context")
        raise Inconsistent("no common law")
    solver.add(z.Or(*(l[a]!=r[a] for a in targets)))
    agreed = tuple(l[a]==r[a] for a in predictors)+tuple(
        z.And(*(p[c]==q[c] for c in p)) for p,q in zip(left,right))
    def witness(m):
        return tuple((tuple(domains[a][m.eval(row[a]).as_long()] for a in axes),
                      tuple({c:n for c,v in t.items() if (n:=m.eval(v).as_long())}
                            for t in tables)) for row,tables in ((l,left),(r,right)))
    conflicts,proved,tests = separating_sets(solver,agreed,witness,budget)
    if proved is None:
        raise Held("incomplete rule search")
    minimal = tuple((tuple(a for i,a in enumerate(predictors) if i in keys),
                     tuple(o for i,o in enumerate(offers,len(predictors)) if i in keys))
                    for keys in proved)
    readings = tuple((a,study.refs[a],study.meanings[a]) for a in
                     dict.fromkeys((*axes,*(a for o in offers for a in o))))
    return RuleInquiry(targets,predictors,context,offers,tuple(dict.fromkeys(
        b.source for b in bounds)),readings,minimal,conflicts,2*size,tests)


def learn_rule(study,targets,predictors,*,context=(),offers=(),jobs=0,issuer=None,
               budget=128,cell_budget=65536):
    """Acquire until a common rule is identified or no sufficient offer remains."""
    from math import prod
    from mastra.rivals import _receive

    if type(jobs) is not int or jobs<0:
        raise ValueError("nonnegative job budget required")
    targets,predictors = tuple(targets),tuple(predictors)
    context,offers = tuple(context),tuple(map(tuple,offers))
    trail = []
    while True:
        result = shared_rules(study,targets,predictors,context=context,offers=offers,
                              budget=budget,cell_budget=cell_budget)
        if not result.minimal or any(not tables for keys,tables in result.minimal):
            return (*trail,(result,None))
        _,domains,_ = study.evidence()
        def cost(names):
            return prod(len(domains[a]) for a in names)
        package = min((tables for keys,tables in result.minimal),
                      key=lambda p:(sum(map(cost,p)),len(p),p))
        request = min(package,key=cost)
        trail.append((result,request))
        received,fresh = _receive(study,request,issuer if jobs else None)
        if not received:
            return tuple(trail)
        jobs -= fresh
