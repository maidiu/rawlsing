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


def _assignment(material,choices,slots,x):
    # Exact assignments for one candidate schedule. No variable per
    # respondent, and no independent draw on each successive activity.
    placed = {r:{c:z.FreshBool("assigned") for c in x} for r in slots}
    for r,links in slots.items():
        row = placed[r]
        active = z.Or(*(choices[k] for k,_,_ in links))
        material.append(z.Sum([z.If(t,1,0) for t in row.values()])==z.If(active,1,0))
        for k,cells,assumption in links:
            material.append(z.Implies(z.And(choices[k],assumption),z.Or(*(row[c] for c in cells))))
    usage = {c:z.Sum([z.If(row[c],1,0) for row in placed.values()]) for c in x}
    return placed,usage


def _validate_record(field,record,admitted):
    from mastra.field import Record
    if (type(record) is not Record or record not in admitted or not record.source
            or record.scope!=field.scope or type(record.through) is not int
            or record.through>field.scope[2] or not record.decisions
            or len(dict(record.decisions))!=len(record.decisions)
            or any(k not in field.rules or field.rules[k].at>record.through
                   or type(v) is not bool for k,v in record.decisions)):
        raise Held("unbound practice record")


def reach(study,field,model,demands,*,minimum,offers=(),withdrawn=(),
          budget=128,cell_budget=65536,record=None,admitted=()):
    """Can at least minimum roles be realized together, given full foresight?

    Each possible finite table describes a different hypothetical cohort.
    A universal yes permits a different schedule and assignment in each.
    """
    if record is not None:
        _validate_record(field,record,admitted)
    floor = 0 if record is not None and not demands else 1
    if type(budget) is not int or budget<1 or type(minimum) is not int or not floor<=minimum<=len(demands):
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
    if record is not None:
        if bans:
            raise Held("separate recorded practice from hypothetical withdrawal")
        material.extend(choices[k]==v for k,v in record.decisions)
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
    if roles:
        material.append(z.AtLeast(*roles,minimum))

    guarded = {r:[(k,cells,True) for k,cells in links] for r,links in slots.items()}
    placed,usage = _assignment(material,choices,guarded,x)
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


@dataclass(frozen=True)
class LinkChallenge:
    record: object
    sources: tuple
    assumptions: tuple
    conflicts: tuple
    revisions: tuple
    trials: int

    def discriminants(self,*,available=None,budget=128):
        """Minimal tests separating all surviving minimal revisions.

        A test asks if any linked participant in the practice violates
        the named profile condition. This requires independent evidence
        about participants, not another unlinked population margin.
        """
        from itertools import combinations
        from mastra.field import minimal_hits
        if type(budget) is not int or budget<1:
            raise ValueError("positive discrimination budget required")
        allowed = set(self.assumptions if available is None else available)
        if not allowed<=set(self.assumptions):
            raise Held("unknown participation question")
        # Every model of a minimal revision violates *each* dropped
        # condition. Otherwise that condition could be reinstated.
        signatures = [set(drop)&allowed for drop,_ in self.revisions]
        differences = [frozenset(a^b) for a,b in combinations(signatures,2)]
        index = {g:i for i,g in enumerate(self.assumptions)}
        packages = minimal_hits([frozenset(index[g] for g in d) for d in differences],budget)
        if packages is None:
            raise Held("incomplete participation discrimination")
        return tuple(tuple(self.assumptions[i] for i in sorted(p)) for p in packages)


def challenge_links(study,field,model,record,*,admitted,budget=128,cell_budget=65536):
    """Confront proposed practice/profile requirements with a dated record.

    A hypothesis is the same sourced profile requirement across its linked
    activities. Relaxing it preserves everyone and every material condition.
    No unrecorded decision is treated as false.
    """
    from mastra.predict import monotone_boundary

    if type(budget) is not int or budget<1:
        raise ValueError("positive inquiry budget required")
    _validate_record(field,record,admitted)
    basis,domains,bounds = study.evidence()
    focus = _bind(study,field,model,basis,domains)
    rules,marginal,_,_,_ = _system(domains,basis,bounds,(Event(focus,frozenset()),),cell_budget)
    table = marginal(focus)
    slots = _slots(field,model,focus,table)
    if len(slots)*len(table)>cell_budget:
        raise Held("cohort assignment exceeds budget")
    choices = field.choices
    solver = z.Solver()
    solver.set(timeout=10000)
    solver.add(*field.solver.assertions(),*(choices[k]==v for k,v in record.decisions))
    if _check(solver)==z.unsat:
        raise Held("record contradicts independent material conditions")
    solver.add(*rules)
    if _check(solver)==z.unsat:
        raise Inconsistent("no common finite cohort")
    groups = tuple(dict.fromkeys((link.source,link.profile) for link in model.links))
    enforce = {g:z.FreshBool("requirement") for g in groups}
    guards = {r:[] for r in slots}
    for link in model.links:
        guards[link.bearer].append(enforce[link.source,link.profile])
    guarded = {r:[(k,cells,g) for (k,cells),g in zip(links,guards[r])]
               for r,links in slots.items()}
    material = []
    placed,usage = _assignment(material,choices,guarded,table)
    solver.add(*material,*(usage[c]<=table[c] for c in table))
    switches = tuple(enforce.values())
    if _check(solver,*(z.Not(v) for v in switches))==z.unsat:
        raise Held("cohort cannot supply the distinct recorded participants")
    cache = {}
    def trial(relaxed):
        if relaxed not in cache:
            if len(cache)>=budget:
                raise Held("incomplete link challenge")
            state = _check(solver,*(z.Not(v) if i in relaxed else v
                                    for i,v in enumerate(switches)))
            cache[relaxed] = None
            if state==z.sat:
                m = solver.model()
                cache[relaxed] = (_counts(table,m),
                    tuple(k for k,v in choices.items() if z.is_true(m.eval(v))),
                    {r:c for r,row in placed.items() for c,v in row.items() if z.is_true(m.eval(v))})
        return cache[relaxed] is not None

    # A maximal failing relaxation leaves a minimal incompatible conjunction.
    # A minimal passing relaxation gives a candidate revision and a witness.
    good,bad,_ = monotone_boundary(tuple(range(len(groups))),trial,bool)
    conflicts = tuple(tuple(g for i,g in enumerate(groups) if i not in keys) for keys,_ in bad)
    revisions = tuple((tuple(groups[i] for i in keys),cache[keys]) for keys,_ in good)
    return LinkChallenge(record,tuple(dict.fromkeys(b.source for b in bounds)),groups,
                         conflicts,revisions,len(cache))


@dataclass(frozen=True)
class Obstruction:
    activities: tuple
    withdrawals: tuple
    profiles: tuple
    # One feasible alternative per removed premise, in the order above.
    alternatives: tuple


@dataclass(frozen=True)
class Obstructions:
    scope: tuple
    correspondence: Correspondence
    sources: tuple
    minimal: tuple
    trials: int


def discover_obstructions(study,field,model,*,activities=None,budget=256,cell_budget=65536):
    """Discover minimal joint losses of access across three kinds of premises.

    Search practices, control and profile requirements simultaneously.
    A mixed obstruction must disappear on removal of ANY one premise.
    All alternatives keep the same material rules and retained evidence.
    Compatible completions can differ across alternatives.
    """
    from mastra.predict import monotone_boundary
    if type(budget) is not int or budget<1:
        raise ValueError("positive discovery budget required")
    basis,domains,bounds = study.evidence()
    focus = _bind(study,field,model,basis,domains)
    rules,marginal,_,_,_ = _system(domains,basis,bounds,(Event(focus,frozenset()),),cell_budget)
    table = marginal(focus)
    slots = _slots(field,model,focus,table)
    if len(slots)*len(table)>cell_budget:
        raise Held("cohort assignment exceeds budget")
    acts = tuple(dict.fromkeys(activities if activities is not None else
                               (l.activity for l in model.links)))
    if not acts or not set(acts)<=field.rules.keys():
        raise Held("unbound practice menu")
    controllers = {}
    for k,a in field.rules.items():
        if k not in field.committed:
            for v in a.veto:
                controllers.setdefault(v,[]).append(z.Not(field.choices[k]))
    groups = tuple(dict.fromkeys((l.source,l.profile) for l in model.links))
    switches = {g:z.FreshBool("requirement") for g in groups}
    guards = {r:[] for r in slots}
    for l in model.links:
        guards[l.bearer].append(switches[l.source,l.profile])
    guarded = {r:[(k,cells,g) for (k,cells),g in zip(links,guards[r])]
               for r,links in slots.items()}
    material = list(field.solver.assertions())
    placed,usage = _assignment(material,field.choices,guarded,table)
    solver = z.Solver()
    solver.set(timeout=10000)
    solver.add(*rules,*material,*(usage[c]<=table[c] for c in table))
    if _check(solver)==z.unsat:
        raise Held("no compatible baseline cohort and field")
    premises = [field.choices[k] for k in acts]
    premises.extend(z.And(*conditions) for conditions in controllers.values())
    premises.extend(switches.values())
    trials = {}
    def blocked(keys):
        if keys not in trials:
            if len(trials)>=budget:
                raise Held("incomplete obstruction search")
            trials[keys] = None
            if _check(solver,*(premises[i] for i in keys))==z.sat:
                m = solver.model()
                trials[keys] = (_counts(table,m),tuple(k for k,v in field.choices.items()
                    if z.is_true(m.eval(v))),{r:c for r,row in placed.items()
                    for c,v in row.items() if z.is_true(m.eval(v))})
        return trials[keys] is None
    conflicts,_,_ = monotone_boundary(tuple(range(len(premises))),blocked,bool)
    result = []
    for keys,_ in conflicts:
        neighbors = []
        for i in keys:
            smaller = tuple(j for j in keys if j!=i)
            if blocked(smaller):
                raise Held("nonminimal obstruction")
            neighbors.append(trials[smaller])
        def part(values,start):
            return tuple(v for i,v in enumerate(values,start) if i in keys)
        result.append(Obstruction(part(acts,0),part(controllers,len(acts)),
                                  part(groups,len(acts)+len(controllers)),tuple(neighbors)))
    return Obstructions(field.scope,model,tuple(dict.fromkeys(b.source for b in bounds)),
                        tuple(result),len(trials))


@dataclass(frozen=True)
class PracticeAnalogy:
    """Proposed transfer of a necessary profile, never a respondent join."""
    panel: tuple
    receipt: object
    readings: tuple
    outcome: str
    # Source axis, receiving axis, receiving reference and reading. The
    # premise covers the common coding as well as the practice analogy.
    alignment: tuple
    basis: object
    scope: tuple
    participants: tuple
    premise: str


@dataclass(frozen=True)
class ProfileRival:
    predictors: tuple
    # Source counts of reports, other cases admitted, other cases excluded.
    counts: tuple
    unseen: Event
    narrow: Correspondence
    broad: Correspondence
    narrow_test: LinkChallenge
    broad_test: LinkChallenge

    @property
    def conclusion(self):
        if self.broad_test.conflicts:
            return "CONTRADICTED"
        if self.narrow_test.conflicts:
            return "REQUIRES_UNSEEN_PROFILE"
        return "COMPATIBLE"


@dataclass(frozen=True)
class PracticeDiscovery:
    analogy: PracticeAnalogy
    record: object
    min_excluded: int
    rivals: tuple
    trials: int
    refinements_visited: tuple = ()
    refinement_next: tuple | None = None
    refinement_status: str = 'NOT_REQUESTED'


def discover_profiles(source,study,field,analogy,record,*,admitted,min_excluded,
                      budget=128,cell_budget=65536,refinement_budget=0):
    """Learn rival necessary conditions, then confront independent practice.

    Preserve every positive report. Refine profiles until their union excludes
    at least min_excluded negative reports. Start with minimal axis sets.
    If all fail, an explicit bounded refinement budget can test supersets.
    Distinguish a recorded contradiction from a gap in source support.
    """
    from mastra.predict import cells,monotone_boundary
    if any(type(n) is not int or n<1 for n in (min_excluded,budget,cell_budget)):
        raise ValueError("positive exclusion count and search limits required")
    if type(refinement_budget) is not int or refinement_budget<0:
        raise ValueError("nonnegative refinement budget required")
    a = analogy
    source._roles(a.panel)
    panel = source.panels.get(a.panel)
    if (not a.premise or panel is None or a.outcome not in a.panel
            or panel.receipt.ref!=a.receipt or source._read(a.panel)["answer"].ref!=a.receipt
            or tuple(source.meanings[k] for k in a.panel)!=a.readings):
        raise Held("changed source practice interpretation")
    basis,domains,_ = study.evidence()
    names = tuple(k for k,_,_,_ in a.alignment)
    dest = tuple(k for _,k,_,_ in a.alignment)
    study._roles(dest)
    if (not names or len(set(names))!=len(names) or not set(names)<=set(a.panel)-{a.outcome}
            or basis!=a.basis or field.scope!=a.scope or not a.participants
            or any(k not in field.rules or r not in field.rules[k].parties for k,r in a.participants)
            or any(k not in domains or study.refs[k]!=ref or study.meanings[k]!=reading
                   for _,k,ref,reading in a.alignment)):
        raise Held("unbound practice analogy")
    raw = cells(panel.receipt)
    for k,d in zip(names,dest):
        if {c[a.panel.index(k)] for c,n in raw}!=set(domains[d]):
            raise Held("different response coding")
    target = a.panel.index(a.outcome)
    source._partition(a.outcome,{c[target] for c,n in raw})
    yes = source.meanings[a.outcome].positive
    reports = sum(n for c,n in raw if c[target] in yes)
    if not reports:
        raise Held("no reported practice")
    cache = {}
    def projection(keys):
        index = tuple(a.panel.index(names[i]) for i in keys)
        positive,negative = set(),{}
        for c,n in raw:
            if not n:
                continue
            key = tuple(c[j] for j in index)
            if c[target] in yes:
                positive.add(key)
            else:
                negative[key] = negative.get(key,0)+n
        return positive,negative

    def excluded(keys):
        if keys not in cache:
            if len(cache)>=budget:
                raise Held("incomplete practice discovery")
            positive,negative = projection(keys)
            cache[keys] = sum(n for c,n in negative.items() if c not in positive)
        return cache[keys]

    good,_,_ = monotone_boundary(tuple(range(len(names))),excluded,lambda n:n>=min_excluded)
    rivals = []
    admitted = frozenset(admitted)
    def build(keys):
        positive,negative = projection(keys)
        loss = sum(n for c,n in negative.items() if c not in positive)
        if loss<min_excluded:
            raise Held("nonmonotone source exclusion")
        axes = tuple(dest[i] for i in keys)
        bindings = tuple(a.alignment[i][1:] for i in keys)
        universe = {tuple(c[a.panel.index(names[i])] for i in keys) for c,n in raw}
        unseen = frozenset(universe-positive-negative.keys())
        def test(allowed):
            event = Event(axes,frozenset(allowed))
            links = tuple(Participation(k,r,event,a.premise) for k,r in a.participants)
            model = Correspondence(basis,field.scope,bindings,links,a.premise)
            return model,challenge_links(study,field,model,record,admitted=admitted,
                                         budget=budget,cell_budget=cell_budget)
        narrow,strict = test(positive)
        broad,liberal = test(positive|unseen) if unseen else (narrow,strict)
        counts = reports,sum(negative.values())-loss,loss
        return ProfileRival(tuple(names[i] for i in keys),counts,Event(axes,unseen),
                            narrow,broad,strict,liberal)
    for keys,_ in good:
        rivals.append(build(keys))
    visited = []
    frontier = []
    # Strict support is antitone under refinement. The permissive extension
    # is not: a finer unseen cell may project onto a coarse negative-only
    # cell. A failed coarse rival therefore cannot prune all finer rivals.
    status = "NOT_REQUESTED"
    if refinement_budget:
        status = "NOT_TRIGGERED"
        if rivals and all(r.conclusion=="CONTRADICTED" for r in rivals):
            from heapq import heappush,heappop
            seen = {keys for keys,_ in good}
            def extend(keys):
                for i in range(len(names)):
                    if i not in keys:
                        child = tuple(sorted((*keys,i)))
                        if child not in seen:
                            seen.add(child)
                            heappush(frontier,(len(child),child))
            for keys,_ in good:
                extend(keys)
            while frontier and len(visited)<refinement_budget:
                _,keys = heappop(frontier)
                rivals.append(build(keys))
                visited.append(tuple(names[i] for i in keys))
                extend(keys)
            status = "PARTIAL" if frontier else "EXHAUSTED"
    next_keys = tuple(names[i] for i in frontier[0][1]) if frontier else None
    return PracticeDiscovery(a,record,min_excluded,tuple(rivals),len(cache),
                             tuple(visited),next_keys,status)


@dataclass(frozen=True)
class TransferRound:
    discovery: PracticeDiscovery
    # For each rival, test strict source support and the most permissive
    # extension on source-unobserved profiles against every receiving law.
    tests: tuple
    request: tuple | None


def investigate_transfer(source,study,field,analogy,record,*,admitted,min_excluded,
                         offers,jobs=0,issuer=None,budget=128,cell_budget=65536,
                         refinement_budget=0):
    """Seek receiving evidence that settles the most rival endpoints."""
    from mastra.referrals import _portfolio
    from mastra.rivals import _receive
    if type(jobs) is not int or jobs<0:
        raise ValueError("nonnegative issuance limit required")
    offers = tuple(dict.fromkeys(map(tuple,offers)))
    admitted = frozenset(admitted)
    trail = []
    while True:
        discovery = discover_profiles(source,study,field,analogy,record,admitted=admitted,
            min_excluded=min_excluded,budget=budget,cell_budget=cell_budget,
            refinement_budget=refinement_budget)
        tests,pending = [],[]
        for rival in discovery.rivals:
            def test(model):
                result = reach(study,field,model,{},minimum=0,record=record,admitted=admitted,
                               offers=offers,budget=budget,cell_budget=cell_budget)
                if result.packages:
                    pending.append(result.packages)
                return result
            strict = test(rival.narrow)
            liberal = test(rival.broad) if rival.unseen.cells else strict
            tests.append((strict,liberal))
        if not any(t.conclusion == "DEPENDS_ON_COHORT" for pair in tests for t in pair):
            return (*trail,TransferRound(discovery,tuple(tests),None))
        _,domains,_ = study.evidence()
        def cost(q):
            return (prod(len(domains[k]) for k in q),q)
        menu = sorted({q for packages in pending for bundle in packages for q in bundle},key=cost)
        # A sufficient package separates every possible opposing pair.
        # An insufficient offered projection can nevertheless settle the
        # actual answer. Reuse the retained-first discipline of confront.
        # Never reacquire a margin already represented in the learned frame.
        candidates = (*menu, *sorted(set(offers)-set(menu),key=cost))
        request = next((q for q in candidates
                        if not any(set(q)<=set(axes) for axes in study.panels)
                        and study.project(q)["answer"] is not None),None)
        if request is None and pending:
            plan = _portfolio(pending,menu,cost,max(1,jobs),None,packages=True)
            request = plan[0] if plan else None
        trail.append(TransferRound(discovery,tuple(tests),request))
        if request is None:
            break
        received,fresh = _receive(study,request,issuer if jobs else None)
        if not received:
            break
        jobs -= fresh
    return tuple(trail)
