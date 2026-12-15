"""Finite, hypothetical staffing of shared practices from retained evidence.

The correspondence is a scenario assumption. It never places respondents
in institutions or licenses interpreting an answer as an actual practice.
"""
from dataclasses import dataclass
from math import prod

import z3 as z

from mastra.families import Event, Held, Inconsistent, _system, separating_sets


@dataclass(frozen=True)
class Participation:
    activity: str
    bearer: str
    profile: Event
    source: str


@dataclass(frozen=True)
class Correspondence:
    basis: object
    scope: tuple
    # Ordered (axis, reference, reading) triples bind each profile.
    axes: tuple
    links: tuple
    source: str


@dataclass(frozen=True)
class Reach:
    conclusion: str
    focus: tuple
    possible: tuple | None
    excluded: dict | None
    packages: tuple
    counterexamples: tuple
    cells: int
    schedules: int
    sources: tuple
    request: tuple | None = None


def _check(solver,*args):
    result = solver.check(*args)
    if result==z.unknown:
        raise Held(solver.reason_unknown())
    return result


def _counts(table,model):
    return {k:n for k,v in table.items() if (n:=model.eval(v).as_long())}


class _Failures:
    """Separate laws that admit *no* successful material schedule.

    A schedule found by the inner solver rules out all laws able to staff
    it. The outer solver must exhibit a deficient subset of its bearers.
    """
    def __init__(self,outer,inner,table,slots,choices,budget):
        self.outer,self.inner,self.table = outer,inner,table
        self.slots,self.choices = slots,choices
        self.budget,self.schedules = budget,0

    def model(self):
        return self.outer.model()

    def check(self,*assumptions):
        while _check(self.outer,*assumptions)==z.sat:
            candidate = self.model()
            fixed = [v==candidate.eval(v) for v in self.table.values()]
            if _check(self.inner,*fixed)==z.unsat:
                return z.sat
            if self.schedules>=self.budget:
                raise Held("incomplete schedule separation")
            self.schedules += 1
            schedule = self.inner.model()
            selected = {k for k,v in self.choices.items()
                        if z.is_true(schedule.eval(v,model_completion=True))}
            # Hall's condition with one capacity per profile. A single
            # bearer doing several jobs needs their intersection.
            subset,neighbors = [],{c:[] for c in self.table}
            for links in self.slots.values():
                needs = [cells for k,cells in links if k in selected]
                if not needs:
                    continue
                member = z.FreshBool("deficient")
                subset.append(z.If(member,1,0))
                for c in set.intersection(*needs):
                    neighbors[c].append(member)
            available = [z.If(z.Or(*flags),self.table[c],0)
                         for c,flags in neighbors.items() if flags]
            self.outer.add(z.Sum(subset)>z.Sum(available))
        return z.unsat


def _bind(study,field,model,basis,domains):
    if (not basis.frame or model.basis!=basis or field.scope!=model.scope or
            not model.source or not model.links or field.unknown):
        raise Held("unbound cohort or unresolved field")
    focus = tuple(a for a,_,_ in model.axes)
    study._roles(focus)
    if (not focus or set(focus)!={a for link in model.links for a in link.profile.axes}
            or any(a not in domains or study.refs[a]!=ref or study.meanings[a]!=r
                   for a,ref,r in model.axes)):
        raise Held("changed cohort interpretation")
    for link in model.links:
        axes = link.profile.axes
        if len(set(axes))!=len(axes) or any(len(c)!=len(axes) or
                any(v not in domains[k] for k,v in zip(axes,c)) for c in link.profile.cells):
            raise Held("unbound cohort profile")
    return focus


def _slots(field,model,focus,table):
    slots = {}
    for link in model.links:
        if (not link.source or not link.bearer or link.activity not in field.rules
                or link.bearer not in field.rules[link.activity].parties):
            raise Held("unbound activity participant")
        indexes = tuple(focus.index(k) for k in link.profile.axes)
        cells = {c for c in table if tuple(c[i] for i in indexes) in link.profile.cells}
        slots.setdefault(link.bearer,[]).append((link.activity,cells))
    return slots


def reach(study,field,model,demands,*,minimum,offers=(),withdrawn=(),
          budget=128,cell_budget=65536):
    """Can at least minimum roles be realized together, given full foresight?

    Each possible finite table describes a different hypothetical cohort.
    A universal yes permits a different schedule and assignment in each.
    """
    if type(budget) is not int or budget<1 or type(minimum) is not int or not 1<=minimum<=len(demands):
        raise ValueError("positive budget and attainable role threshold required")
    basis,domains,bounds = study.evidence()
    focus = _bind(study,field,model,basis,domains)
    offers = tuple(dict.fromkeys(map(tuple,offers)))
    for axes in offers:
        study._roles(axes)
        if not axes or not set(axes)<=domains.keys():
            raise Held("unknown observation domain")
    queries = tuple(Event(a,frozenset()) for a in (focus,*offers))
    queries += tuple(x.profile for x in model.links)
    def law():
        rules,marginal,_,size,_ = _system(domains,basis,bounds,queries,cell_budget//2)
        return rules,marginal(focus),tuple(map(marginal,offers)),size
    left,x,a,size = law()
    right,y,b,_ = law()
    slots = _slots(field,model,focus,x)
    if len(slots)*len(x)>cell_budget:
        raise Held("cohort assignment exceeds budget")

    outer,inner = z.Solver(),z.Solver()
    for solver in (outer,inner):
        solver.set(timeout=10000)
    outer.add(*left,*right)
    if _check(outer)==z.unsat:
        raise Inconsistent("no common finite cohort")
    choices = field.choices
    bans = set(withdrawn)
    material = list(field.solver.assertions())
    material.extend(z.Not(choices[k]) for k,v in field.rules.items()
                    if k not in field.committed and bans.intersection(v.veto))
    inner.add(*material)
    if _check(inner)==z.unsat:
        raise Held("inconsistent material withdrawal")
    roles = []
    for paths in demands.values():
        paths = tuple(map(tuple,paths))
        if not paths or any(not p or not set(p)<=choices.keys() for p in paths):
            raise Held("unbound role")
        roles.append(z.Or(*(z.And(*(choices[k] for k in p)) for p in paths)))
    material.append(z.AtLeast(*roles,minimum))

    # Exact assignments for one candidate schedule. No variable per
    # respondent, and no independent draw on each successive activity.
    placed = {r:{c:z.FreshBool("assigned") for c in x} for r in slots}
    for r,links in slots.items():
        row = placed[r]
        active = z.Or(*(choices[k] for k,_ in links))
        material.append(z.Sum([z.If(t,1,0) for t in row.values()])==z.If(active,1,0))
        for k,cells in links:
            material.append(z.Implies(choices[k],z.Or(*(row[c] for c in cells))))
    usage = {c:z.Sum([z.If(row[c],1,0) for row in placed.values()]) for c in x}
    outer.add(*material,*(usage[c]<=x[c] for c in x))
    inner.add(*material,*(usage[c]<=y[c] for c in y))
    sources = tuple(dict.fromkeys(v.source for v in bounds))
    if _check(outer)==z.unsat:
        return Reach("IMPOSSIBLE",focus,None,None,(),(),2*size,0,sources)
    m = outer.model()
    possible = (_counts(x,m),tuple(k for k,v in choices.items() if z.is_true(m.eval(v))),
                {r:c for r,row in placed.items() for c,v in row.items() if z.is_true(m.eval(v))})
    failures = _Failures(outer,inner,y,slots,choices,budget)
    if failures.check()==z.unsat:
        return Reach("ALL_COHORTS",focus,possible,None,(),(),2*size,failures.schedules,sources)
    excluded = _counts(y,failures.model())
    agreed = tuple(z.And(*(p[c]==q[c] for c in p)) for p,q in zip(a,b))
    def witness(m):
        return tuple((_counts(t,m),tuple(_counts(u,m) for u in margins))
                     for t,margins in ((x,a),(y,b)))
    rejected,sets,_ = separating_sets(failures,agreed,witness,budget)
    if sets is None:
        raise Held("incomplete cohort observation search")
    packages = tuple(tuple(offers[i] for i in sorted(keys)) for keys in sets)
    return Reach("DEPENDS_ON_COHORT",focus,possible,excluded,packages,rejected,
                 2*size,failures.schedules,sources)


def investigate(study,field,model,demands,*,minimum,offers,issuer=None,jobs=0,
                withdrawn=(),budget=128,cell_budget=65536):
    """Ask for the smallest cell package, re-solving after each receipt."""
    from dataclasses import replace
    from mastra.rivals import _receive
    if type(jobs) is not int or jobs<0:
        raise ValueError("nonnegative job budget required")
    offers,withdrawn = tuple(map(tuple,offers)),tuple(withdrawn)
    demands = {k:tuple(map(tuple,v)) for k,v in demands.items()}
    trail = []
    while True:
        r = reach(study,field,model,demands,minimum=minimum,offers=offers,
                  withdrawn=withdrawn,budget=budget,cell_budget=cell_budget)
        if not r.packages:
            return (*trail,r)
        _,domains,_ = study.evidence()
        def cost(axes):
            return prod(len(domains[a]) for a in axes)
        package = min(r.packages,key=lambda p:(sum(map(cost,p)),len(p),p))
        request = min(package,key=lambda a:(cost(a),a))
        trail.append(replace(r,request=request))
        received,fresh = _receive(study,request,issuer if jobs else None)
        if not received:
            return tuple(trail)
        jobs -= fresh
