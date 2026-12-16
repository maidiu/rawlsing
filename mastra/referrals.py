"""From independently modeled routes to tests of necessary report patterns.

The payer of a fee, the holder of a veto and the subject reporting an
activity need not coincide. A reporting implication must be separately
supplied. An unmarked alternative can defeat the entire reporting test.
"""
from dataclasses import dataclass, field, replace
from json import loads
from fractions import Fraction as F
from math import prod
import z3 as z

from mastra.families import Held, separate_each
from mastra.field import minimal_hits
from mastra.predict import cells
from mastra.rivals import _receive, _positions


@dataclass(frozen=True)
class Report:
    axis: str
    target: object
    reading: object
    # What a report refers to and the separately warranted implication.
    subject: str
    period: str
    warrant: str


@dataclass(frozen=True)
class Search:
    panel: tuple
    predictors: tuple
    readings: tuple
    # Warrant to apply the reporting limit separately in each position.
    warrant: str
    budget: int = 128


@dataclass(frozen=True)
class Account:
    name: str
    scope: tuple
    basis_ref: object
    demand: tuple
    success: Report
    # Each activity entails a positive report under this hypothesis.
    markers: tuple
    # Maximum tolerated incompatible fraction among reported successes.
    tolerance: F
    warrant: str
    # Optional measured location, exact canonical state per position axis.
    position: tuple = ()
    search: Search | None = None


@dataclass(frozen=True)
class Test:
    account: Account
    access: object
    # Each minimal set is a disjunction of reports. All are required.
    clauses: tuple
    known_clauses: tuple
    unavailable: tuple
    focus: tuple
    conclusion: str
    proof: object = None
    observation: object = None
    atlas: object = None
    # Local tests in the order of atlas.motifs[1:]. The root is pooled.
    branches: tuple = ()


@dataclass(frozen=True)
class Revision:
    grounds: tuple
    tests: tuple
    request: tuple | None
    held: tuple
    # Cumulative domain cells charged to fresh acquisitions in this call.
    # Replaying identical evidence can have a different acquisition cost.
    spent: int = field(default=0,compare=False)
    deferred: tuple = ()
    # Provisional fresh jobs, recomputed on every return.
    plan: tuple = ()
    pilots: tuple = ()


def _marker_status(study,r,domains):
    if not all((r.axis,r.subject,r.period,r.warrant)):
        raise Held("unqualified report implication")
    if r.axis not in study.refs:
        return "ABSENT_ITEM"
    if study.refs[r.axis]!=r.target or study.meanings[r.axis]!=r.reading:
        raise Held("report identity or interpretation changed")
    if r.axis not in domains:
        try:
            study._read((r.axis,))
        except Held as exc:
            return str(exc)
        return "NOT_IN_LEARNED_PANELS"
    m = r.reading
    if (not m.positive or not m.negative or m.positive & m.negative
            or not m.positive|m.negative <= set(domains[r.axis])):
        raise Held("invalid report polarity")
    # States outside the two sets remain unevaluable.
    return None


def _test(study,field,account,evidence,offers,route_budget,package_budget=None,questions=None):
    basis,domains,bs = evidence
    a = account
    if (not a.warrant or not a.name or a.scope!=field.scope or a.basis_ref!=study.basis_ref
            or type(a.tolerance) is not F or not 0<=a.tolerance<1):
        raise Held("unbound account or reporting tolerance")
    pos = dict(a.position)
    if (len(pos)!=len(a.position) or not pos.keys()<=set(study.positions)
            or any(v not in domains.get(k,()) for k,v in pos.items())):
        raise Held("unbound position")
    access = field.options(a.demand,budget=route_budget)
    markers = {}
    reports = {}
    for k,r in a.markers:
        if k not in field.rules or reports.setdefault(r.axis,r)!=r:
            raise Held("incoherent activity correspondence")
        markers.setdefault(k,set()).add(r.axis)
    if a.success.axis in reports:
        raise Held("circular success report")
    missing = {}
    def finish(label,clauses=(),known=(),focus=(),proof=None,obs=None):
        return Test(a,access,clauses,known,tuple(missing.items()),focus,label,proof,obs)
    if not access.exhaustive:
        return finish("UNSEARCHED_ROUTES")
    if access.state!="FEASIBLE":
        return finish(access.state)
    routes = [(route,set().union(*(markers.get(k,()) for k in route.activities)))
              for route in access.routes]
    relevant = set().union(*(m for _,m in routes))
    for r in (a.success,*(reports[k] for k in sorted(relevant))):
        reason = _marker_status(study,r,domains)
        if reason:
            missing[r.axis] = reason
    if a.success.axis in missing:
        return finish("NO_SUCCESS_REPORT")
    # Any feasible course contains a minimal one. Additional actions can
    # add reporting obligations but cannot erase those on the subcourse.
    def clauses(known_only):
        # Missing items cannot deny an activity. Nor can a route with
        # missing required markers certify full reporting support.
        return minimal_hits([frozenset(m-missing.keys()) for route,m in routes
                             if not known_only or (not route.unresolved and
                                                   not (m & missing.keys()))],2048)
    all_c,known = clauses(False),clauses(True)
    if all_c is None or known is None:
        return finish("UNSEARCHED_CLAUSES")
    if not known:
        return finish("NO_NECESSARY_REPORT")
    if missing and not all_c and known==(frozenset(),):
        return finish("MISSING_REPORT")
    names = sorted(set().union(*known,*all_c))
    atlas = None
    locations = [a.position]
    predictors = tuple(pos)
    if a.search:
        q = a.search
        predictors = q.predictors
        if (pos or not q.warrant or not set(predictors)<=set(study.positions)
                or not set((*predictors,a.success.axis))<=set(q.panel)
                or q.panel not in study.panels or len(a.success.reading.positive)!=1
                or q.readings!=tuple(study.meanings[k] for k in predictors)):
            raise Held("unbound conditional reporting scope")
        atlas,by_index = _positions(study,q.panel,a.success.axis,
                                    loads(next(iter(a.success.reading.positive))),
                                    predictors,q.budget)
        locations.extend(tuple((by_index[j],v) for j,v in m.generator)
                         for m in atlas.motifs[1:])
    focus = (*predictors,a.success.axis,*names)
    study._roles(focus)
    offset = len(predictors)
    def flag(c):
        if c[offset] not in a.success.reading.positive:
            return None
        values = dict(zip(names,c[offset+1:]))
        # A certain conflict needs explicit denials covering every possible
        # route. For a clean pass even a known route must have all markers.
        def denied(clause):
            return all(values[k] in reports[k].reading.negative for k in clause)
        def unsupported(clause):
            return all(values[k] not in reports[k].reading.positive for k in clause)
        return (any(map(denied,all_c)),any(map(unsupported,known)))

    filters = [tuple((focus.index(k),v) for k,v in location) for location in locations]

    def counts(table):
        totals = [[0,0,0] for _ in locations]
        for c,n in table.items():
            flags = flag(c)
            if flags is None:
                continue
            for t,where in zip(totals,filters):
                if all(c[i]==v for i,v in where):
                    t[0] += n
                    if flags[0]:
                        t[1] += n
                    if flags[1]:
                        t[2] += n
        return tuple(tuple(t) for t in totals)

    def classify(totals):
        success,low,high = totals
        allowed = a.tolerance.numerator*success
        return z.If(success==0,0,z.If(low*a.tolerance.denominator>allowed,1,
                    z.If(high*a.tolerance.denominator<=allowed,2,3)))

    def labels(table):
        return tuple(map(classify,counts(table)))
    proofs = separate_each(domains,basis,bs,focus,labels,offers,package_budget=package_budget)
    if questions is not None and any(p.selected!=() for p in proofs):
        questions.append((focus,labels))
    example = counts(proofs[0].example)
    seen = [None]*len(locations)
    for panel in study.panels.values():
        if set(focus)<=set(panel.axes):
            ix = tuple(panel.axes.index(k) for k in focus)
            table = {}
            for row,n in cells(panel.receipt):
                key = tuple(row[i] for i in ix)
                table[key] = table.get(key,0)+n
            counter = tuple((c,n) for c,n in table.items() if n and flag(c) and flag(c)[0])
            for j,(summary,where) in enumerate(zip(counts(table),filters)):
                seen[j] = panel.receipt.ref,summary,tuple(
                    (c,n) for c,n in counter if all(c[i]==v for i,v in where))
            break
    tests = []
    for j,sep in enumerate(proofs):
        if sep.selected is None:
            label = "NO_SUFFICIENT_OFFER"
        elif sep.selected:
            label = "UNRESOLVED"
        else:
            label = ("NO_REPORTED_SUCCESS","CONTRADICTED","NOT_CONTRADICTED",
                     "REPORT_OR_ACCESS_UNRESOLVED")[z.simplify(classify(example[j])).as_long()]
        test = finish(label,all_c,known,focus,sep,seen[j])
        if j:
            test = replace(test,account=replace(a,position=locations[j],search=None))
        tests.append(test)
    return replace(tests[0],atlas=atlas,branches=tuple(tests[1:]))


def _portfolio(pending, candidates, cost, jobs, remaining, *, packages=False):
    """Exact maximum decision coverage by containment, then jobs, then cells.

    Order the selected jobs by immediate coverage. A fresh answer can change
    the entire problem, so only the first of these jobs is requested.
    """
    if not candidates or not jobs:
        return ()
    axes = [set(q) for q in candidates]
    sizes = [cost(q)[0] for q in candidates]
    choose = [z.FreshBool("measure") for q in candidates]
    n = z.Sum([z.If(x,1,0) for x in choose])
    cells = z.Sum([z.If(x,c,0) for x,c in zip(choose,sizes)])
    if packages:
        by_query = dict(zip(candidates,choose))
        settled = [z.Or(*(z.And(*(by_query.get(q,False) for q in bundle))
                          for bundle in alternatives)) for alternatives in pending]
    else:
        settled = [z.Or(*(x for x,a in zip(choose,axes) if a.issuperset(p))) for p in pending]
    covered = z.Sum([z.If(v,1,0) for v in settled])
    opt = z.Optimize()
    opt.set(timeout=10000)
    opt.add(n<=jobs)
    if remaining is not None:
        opt.add(cells<=remaining)
    # Combine bounded integral priorities into one exact objective.
    score = (covered*(len(candidates)+1)-n)*(sum(sizes)+1)-cells
    best = opt.maximize(score)
    if opt.check()!=z.sat or not z.eq(best.lower(),best.upper()):
        raise Held("measurement plan not certified")
    model = opt.model()
    return tuple(q for q,x in zip(candidates,choose) if z.is_true(model.eval(x)))


def confront(study,accounts,*,offers,issuer=None,jobs=0,route_budget=128,cover=False,
             fresh_cells=None,package_budget=None,adaptive=False):
    """Test competing field accounts. Buy the smallest individually decisive
    observation first, then reopen every implication with the new evidence.
    With cover=True prefer retained answers, then a single offered joint
    containing every currently selected measurement on this common frame.
    fresh_cells caps the sum of nominal joint sizes of fresh jobs, including
    rejected returns. Retained projections are free against this cap.
    With cover=True and multiple jobs, maximize decision coverage by
    containment over the remaining budget, then minimize jobs and cells.
    """
    if adaptive and package_budget is None:
        raise ValueError("adaptive planning needs a package budget")
    if package_budget is not None and (type(package_budget) is not int or package_budget<1):
        raise ValueError("positive package search budget required")
    accounts,offers = tuple(accounts),tuple(map(tuple,offers))
    if (not accounts or type(jobs) is not int or jobs<0 or (jobs and issuer is None)):
        raise ValueError("supply accounts and finite authorized job budget")
    if fresh_cells is not None and (type(fresh_cells) is not int or fresh_cells<0):
        raise ValueError("nonnegative fresh cell budget required")
    spent = 0
    history = []
    held = {}
    while True:
        evidence = study.evidence()
        domains = evidence[1]
        menu = []
        for q in offers:
            if not q or any(k not in domains for k in q):
                held[q] = "OUTSIDE_LEARNED_FRAME"
            elif q not in held:
                study._roles(q)
                menu.append(q)
        cost = lambda q:(prod(len(domains[x]) for x in q),len(q))
        menu.sort(key=cost)
        questions,pilots = [],[]
        tests = tuple(_test(study,field,a,evidence,menu,route_budget,package_budget,questions) for field,a in accounts)
        pending = [t.proof.selected for root in tests for t in (root,*root.branches)
                   if t.conclusion=="UNRESOLVED"]
        request = None if package_budget is not None else min(pending,key=cost,default=None)
        deferred,plan = [],()
        if package_budget is not None and any(
                t.conclusion in ("UNRESOLVED","NO_SUFFICIENT_OFFER")
                for root in tests for t in (root,*root.branches)):
            # An already retained margin can resolve the actual case even
            # when it does not separate all possible decision disagreements.
            request = next((q for q in menu if not any(
                set(q)<=set(axes) for axes in study.panels)
                and study.project(q)["answer"] is not None),None)
        if package_budget is not None and pending and request is None:
            alternatives = [t.proof.packages for root in tests for t in (root,*root.branches)
                            if t.conclusion=="UNRESOLVED"]
            relevant = {q for choices in alternatives for bundle in choices for q in bundle}
            candidates = [q for q in dict.fromkeys(menu) if q in relevant]
            remaining = None if fresh_cells is None else fresh_cells-spent
            deferred = [(q,cost(q)[0]) for q in candidates
                        if remaining is not None and cost(q)[0]>remaining]
            plan = _portfolio(alternatives,candidates,cost,jobs,remaining,packages=True)
            request = plan[0] if plan else None
            if adaptive and jobs==2 and not all(
                    any(set(bundle)<=set(plan) for bundle in choices) for choices in alternatives):
                from mastra.families import two_stage
                for first in dict.fromkeys(menu):
                    if remaining is not None and cost(first)[0]>remaining:
                        continue
                    seconds = tuple(q for q in menu if q!=first and
                        (remaining is None or cost(q)[0]+cost(first)[0]<=remaining))
                    if not seconds:
                        continue
                    proof = two_stage(domains,evidence[0],evidence[2],questions,first,seconds)
                    pilots.append(proof)
                    if not proof.obstruction:
                        request,plan = first,(first,)
                        break
        elif package_budget is None and pending and (cover or fresh_cells is not None):
            # An offered joint settles at least the decisions whose selected
            # axes it contains. A favourable answer can settle more.
            def coverage(q):
                axes = set(q)
                return sum(axes.issuperset(p) for p in pending)
            candidates = [q for q in dict.fromkeys(menu) if coverage(q)]
            if cover:
                candidates.sort(key=lambda q:-coverage(q))  # stable cell cost ties
            request = None
            affordable = []
            for q in candidates:
                if study.project(q)["answer"] is not None:
                    request = q
                    break
                if fresh_cells is not None and spent+cost(q)[0]>fresh_cells:
                    deferred.append((q,cost(q)[0]))
                else:
                    affordable.append(q)
            if request is None and affordable:
                if cover and jobs>1:
                    plan = _portfolio(pending,affordable,cost,jobs,
                                      None if fresh_cells is None else fresh_cells-spent)
                else:
                    plan = (affordable[0],) if jobs else ()
                request = plan[0] if plan else affordable[0]
        history.append(Revision(tuple(p.receipt.ref for p in study.panels.values()),
                                tests,request,tuple(held.items()),spent,tuple(deferred),plan,tuple(pilots)))
        if not request:
            break
        before = study.calls
        try:
            received,fresh = _receive(study,request,issuer if jobs else None)
        except Held as exc:
            fresh = study.calls-before
            jobs -= fresh
            spent += fresh*cost(request)[0]
            held[request] = str(exc)
            continue
        jobs -= fresh
        spent += fresh*cost(request)[0]
        if not received:
            break
    return tuple(history)


@dataclass(frozen=True)
class HistoricalRoutes:
    """Alternative evidence for a necessary report, with no policy claim."""
    state: str
    routes: tuple
    exhaustive: bool
    scope: tuple
    # Each route retains its original scenario index. No population weights.
    origins: tuple


class HistoricalAccount:
    """Material input to confront after institutional succession.

    An Account bound to this scope asserts its own reporting implications
    throughout the scored alternatives. No implication follows from succession.
    """
    def __init__(self, revision):
        from copy import copy
        from mastra.succession import JointFunding,Revision,identity
        from mastra.horizon import Horizon
        if type(revision) not in (Revision,JointFunding):
            raise Held("joined history required")
        q = revision.inquiry
        self.scope = (identity(q),revision.given)
        self.rules = frozenset(q.fields[0].rules)
        cut = q.records[0].through
        Horizon._check_archive({f.scope:f for f in q.fields},cut,
                               (*q.records,*revision.given),revision.admitted)
        self.alternatives = []
        for i,(f,r) in enumerate(zip(q.fields,q.records,strict=True)):
            if f.scope!=r.scope or f.rules.keys()!=self.rules:
                raise Held("unmatched historical account")
            # Leave omissions free. Every feasible route contains a minimal
            # route. Positive reporting markers persist on every extension.
            world = copy(f)
            world.solver = z.Solver()
            world.solver.set(timeout=10000)
            x = f.choices
            world.solver.add(*f.solver.assertions(),*(x[k]==v for k,v in r.decisions))
            if revision.given:
                world.solver.add(z.Or(*(z.And(*(x[k]==v for k,v in p.decisions))
                                        for p in revision.given if p.scope==f.scope)))
            if world._sat():
                self.alternatives.append((i,world))
        if not self.alternatives:
            raise Held("no compatible historical report case")

    def options(self,demand,*,budget):
        if type(budget) is not int or budget<1:
            raise ValueError("positive route budget required")
        routes,origins = [],[]
        complete = True
        for i,world in self.alternatives:
            # Even at the bound, check whether later rows are blocked.
            result = world.options(demand,budget=max(1,budget-len(routes)))
            part = result.routes[:budget-len(routes)]
            routes.extend(part)
            origins.extend([i]*len(part))
            if not result.exhaustive or len(part)!=len(result.routes):
                complete = False
                break
        state = "FEASIBLE" if routes else "BLOCKED_IN_MODEL" if complete else "UNSEARCHED"
        return HistoricalRoutes(state,tuple(routes),complete,self.scope,tuple(origins))
