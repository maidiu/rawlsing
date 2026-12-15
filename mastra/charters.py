"""Joint charter inference from complete rulings and records of recognition.

Only the one-item register regime is compiled here. The record of approval
of a joint submission can leave the responsible credential unidentified.
"""
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
from itertools import combinations
import json
import z3 as z

from mastra.families import Held
from mastra.field import Field, minimal_hits
from mastra.formation import Recognition, Interpretation, Tally, constitute, _cases
from mastra.horizon import Horizon, Notice


@dataclass(frozen=True)
class Histories:
    laws: tuple
    # Boolean rows index laws in that order and correspond 1:1 to worlds.
    rows: tuple
    worlds: tuple
    dockets: tuple
    tallies: tuple
    basis: str
    projected: tuple | None = None


def _basis(dockets,tallies):
    return sha256(json.dumps([[asdict(dk) for dk in dockets],
                  [[asdict(d),asdict(r)] for d,r in tallies]],sort_keys=True).encode()).hexdigest()


def _registers(documents,admitted,site,edition,as_of,dockets,tallies):
    by_ref = {}
    def locate(d):
        if d.ref in by_ref and by_ref[d.ref]!=d:
            raise Held("conflicting documentary identity")
        by_ref[d.ref] = d
    for d in documents:
        locate(d)
    solver = z.Solver()
    solver.set(timeout=10000)
    bits,origins,registers = {},{},{}
    def bit(h,key,d,r):
        law = Recognition(h.office,h.slot,*key,h.day,h.day+1,h.veto)
        if law not in bits:
            bits[law] = z.FreshBool("recognition")
            origins[law] = d,r
        return bits[law]

    for docket in dockets:
        h = docket.register
        key = h.office,h.slot,h.day
        if key in registers or h.max_size!=1 or type(h.day) is not int:
            raise Held("one common one-item regime per office, slot and day required")
        registers[key] = h
        _cases(docket,admitted,site,edition,as_of,*key)
        for d,r in docket.cases:
            locate(d)
            grant = z.Or(*(bit(h,item,d,r) for item in r.term.presented))
            solver.add(grant==r.term.accepted)

    for d,r in tallies:
        locate(d)
        t = r.term
        if (type(t) is not Tally or (d,r) not in admitted or not d.ref
                or d.ref!=r.document or not r.origin or not r.excerpt.strip()
                or r.excerpt not in d.text or d.site!=site or d.published>as_of
                or not t.items or not t.totals or len(set(t.items))!=len(t.items)
                or any(type(pair) is not tuple or len(pair)!=2 or not all(pair) for pair in t.items)
                or any(type(n) is not int or not 0<=n<=len(t.items) for n in t.totals)):
            raise Held("unqualified tally")
        h = registers.get((t.office,t.slot,t.day))
        if h is None:
            raise Held("tally outside the register")
        count = z.Sum(*(z.If(bit(h,item,d,r),1,0) for item in t.items))
        solver.add(z.Or(*(count==n for n in t.totals)))
    if not bits:
        raise Held("no named recognitions")

    return solver,bits,origins,by_ref


def _compile(documents, readings, *, admitted, site, edition, as_of, stocks,
                demands, dockets, tallies=(), committed=(), budget=128, project_for=None):
    """Invert one or more registers, then resolve all uses of a law together.

    Positive decisions require at least one item to suffice by itself.
    Negative decisions exclude every presented item. A separate Tally
    can couple item recognitions. The enumerated vocabulary consists of
    items actually named in the registers or tallies.
    """
    documents,readings = list(documents),list(readings)
    dockets,tallies,admitted = tuple(dockets),tuple(tallies),frozenset(admitted)
    demands = tuple(dict.fromkeys(demands))
    if not dockets or not demands or type(budget) is not int or budget<1:
        raise Held("demand, decision evidence and finite history budget required")
    solver,bits,origins,by_ref = _registers(documents,admitted,site,edition,as_of,dockets,tallies)
    # Do not add a second version of an already documented live law.
    # An independent confirmed observation also constrains the same bit.
    bound = {}
    for r in readings:
        t = r.term
        if type(t) is not Recognition:
            continue
        d = by_ref.get(r.document)
        if d is None or d.site!=site or d.published>as_of:
            continue
        for law,x in bits.items():
            if ((t.office,t.slot,t.issuer,t.standing)==(law.office,law.slot,law.issuer,law.standing)
                    and t.start<=law.start<t.end):
                if t.work or t.veto!=law.veto or law in bound or (d,r) not in admitted:
                    raise Held("resolve overlapping charter scopes")
                solver.add(x)
                bound[law] = t

    basis = _basis(dockets,tallies)
    for law,(d,r) in origins.items():
        if law not in bound:
            if d not in documents:
                documents.append(d)
            readings.append(Interpretation(d.ref,r.excerpt,"conditional on charter "+basis,law))
    base = constitute(documents,readings,site=site,edition=edition,as_of=as_of,
                      stocks=stocks,demand=demands[0],include=demands[1:],
                      admitted=admitted,committed=committed)
    if base.open_slots:
        raise Held("unlocated mandatory slot")
    edges = {key:step[1] for key,step in base.transmissions if key in base.field.unknown}
    if set(edges)!=base.field.unknown or not set(edges.values())<=bits.keys():
        raise Held("unresolved premise outside registers")
    return solver,bits,base,edges,dockets,tallies,basis


def reconstruct(documents, readings, *, admitted, site, edition, as_of, stocks,
                demands, dockets, tallies=(), committed=(), budget=128, project_for=None):
    """Invert one or more registers, then resolve all uses of a law together.

    Positive decisions require at least one item to suffice by itself.
    Negative decisions exclude every presented item. A separate Tally
    can couple item recognitions. The enumerated vocabulary consists of
    items actually named in the registers or tallies.
    """
    solver,bits,base,edges,dockets,tallies,basis = _compile(
        documents,readings,admitted=admitted,site=site,edition=edition,as_of=as_of,
        stocks=stocks,demands=demands,dockets=dockets,tallies=tallies,committed=committed,budget=budget)
    return _histories(solver,bits,base,edges,dockets,tallies,basis,project_for,budget)


def _histories(solver,bits,base,edges,dockets,tallies,basis,project_for,budget):
    site,edition,as_of,_ = base.field.scope
    # One witness per distinct action environment and answer vector.
    projection = tuple(bits.values())
    if project_for is not None:
        project_for = tuple(project_for)
        projection = tuple(bits[law] for law in dict.fromkeys(edges.values()))
        for q in project_for:
            h = q.register
            if (h not in {d.register for d in dockets} or not q.items
                    or len(set(q.items))!=len(q.items)):
                raise Held("unknown projected filing")
            laws = [Recognition(h.office,h.slot,*item,h.day,h.day+1,h.veto) for item in q.items]
            if any(law not in bits for law in laws):
                raise Held("unknown projected credential")
            projection += (z.Or(*(bits[law] for law in laws)),)
    # A recognition is one public relation, however many holders use it.
    rows = []
    while True:
        state = solver.check()
        if state==z.unsat:
            break
        if state==z.unknown or len(rows)>=budget:
            raise Held("incomplete charter family")
        model = solver.model()
        row = tuple(z.is_true(model.eval(x,model_completion=True)) for x in bits.values())
        rows.append(row)
        solver.add(z.Or(*(x!=model.eval(x,model_completion=True) for x in projection)))
    if not rows:
        raise Held("inconsistent decision evidence")
    worlds = []
    for row in sorted(rows):
        assignment = dict(zip(bits,row))
        actions = [replace(a,admitted=assignment[edges[k]] if k in edges else a.admitted,
                           **{attr:dict(getattr(a,attr)) for attr in ("requires","uses","yields","burdens")})
                   for k,a in base.field.rules.items()]
        field = Field(site,edition,as_of,dict(base.initial),actions,committed=base.field.committed)
        worlds.append(replace(base,field=field))
    return Histories(tuple(bits),tuple(sorted(rows)),tuple(worlds),dockets,tallies,basis,project_for)


@dataclass(frozen=True)
class Filing:
    register: object
    items: tuple

    def answers(self, family):
        if family.projected is not None and self not in family.projected:
            raise Held("filing outside history projection")
        h = self.register
        if (not any(h==d.register for d in family.dockets) or not self.items
                or len(set(self.items))!=len(self.items)):
            raise Held("unknown filing scope")
        ix = []
        for pair in self.items:
            law = Recognition(h.office,h.slot,*pair,h.day,h.day+1,h.veto)
            if law not in family.laws:
                raise Held("unknown credential")
            ix.append(family.laws.index(law))
        return tuple(any(row[i] for i in ix) for row in family.rows)


@dataclass(frozen=True)
class Separation:
    basis: str
    scopes: tuple
    filings: tuple
    outcomes: tuple
    # World pairs and the indices of all available questions separating each.
    disagreements: tuple
    # () means impossible with this menu. (frozenset(),) needs no evidence.
    minimal: tuple | None


def _filings(dockets,laws,width,budget):
    if type(width) is not int or width<1 or type(budget) is not int or budget<1:
        raise Held("positive filing width and search bound required")
    menu = []
    for docket in dockets:
        h = docket.register
        items = tuple((a.issuer,a.standing) for a in laws
                      if (a.office,a.slot,a.start)==(h.office,h.slot,h.day))
        for size in range(1,min(width,len(items))+1):
            for bundle in combinations(items,size):
                if len(menu)>=budget:
                    raise Held("incomplete filing search")
                menu.append(Filing(h,bundle))
    return tuple(menu)


def diagnose(family, demands, *, width=1, withdrawn=(), budget=512):
    """Minimal sets of register lookups settling exact simultaneous capacity.

    A filing asks how the named office ruled on that exact presentation.
    A menu entry does not assert an accessible file or an actual application.
    """
    withdrawn = frozenset(withdrawn)
    outcomes = tuple(w.field.capacity(demands,withdrawn=withdrawn)[0] for w in family.worlds)
    menu = _filings(family.dockets,family.laws,width,budget)
    predictions = [q.answers(family) for q in menu]
    pairs = tuple((i,j,frozenset(k for k,v in enumerate(predictions) if v[i]!=v[j]))
                  for i,j in combinations(range(len(outcomes)),2) if outcomes[i]!=outcomes[j])
    sets = minimal_hits([edge for i,j,edge in pairs],budget)
    return Separation(family.basis,tuple(w.field.scope for w in family.worlds),
                      tuple(menu),outcomes,pairs,sets)


@dataclass(frozen=True)
class Disclosure:
    question: Filing
    at: int
    audience: str
    source: str
    via: tuple = ()


@dataclass(frozen=True)
class Provision:
    disclosures: tuple
    sufficient: tuple
    insufficient: tuple
    unfinished: tuple | None
    assessed: int


def provision(family, demands, *, offices, correspondence, disclosures,
              withdrawn=(), budget=64):
    """Minimal packages enabling one common policy for all requested roles.

    Channels are optional, truthful and costless to make available. Required
    deliveries can still consume means through the named via activities.
    """
    from mastra.predict import monotone_boundary
    if type(budget) is not int or budget<1 or not correspondence:
        raise Held("bounded, matched historical inquiry required")
    disclosures = tuple(disclosures)
    notices = tuple(Notice(d.at,d.audience,d.source,
                    tuple("granted" if v else "denied" for v in d.question.answers(family)),d.via)
                    for d in disclosures)
    fields = tuple(w.field for w in family.worlds)
    withdrawn = frozenset(withdrawn)
    demands = {r:tuple(map(tuple,paths)) for r,paths in demands.items()}
    cache = {}
    def assess(keys):
        if keys not in cache:
            if len(cache)>=budget:
                return None
            h = Horizon(fields,offices,tuple(notices[i] for i in keys),
                        correspondence=correspondence)
            cache[keys] = h.assess(demands,withdrawn=withdrawn)
        return cache[keys]
    good,bad,todo = monotone_boundary(tuple(range(len(disclosures))),assess,
                                       lambda s:s.guaranteed_same==len(demands))
    return Provision(disclosures,good,bad,todo,len(cache))


@dataclass(frozen=True)
class FilingSearch:
    family: Histories
    filings: tuple
    excluded: tuple
    result: Provision
    # Answers held common for the guarantee proof only, never archival facts.
    common: tuple = ()


def _common_witnesses(compiled, questions, budget):
    solver,bits,_,edges,_,_,_ = compiled
    active = set(edges.values())
    varying, surplus = [], []
    for q in questions:
        h = q.register
        uses = {Recognition(h.office,h.slot,*item,h.day,h.day+1,h.veto) in active
                for item in q.items}
        if len(uses)!=1:
            return None  # A mixed bundle can hide an active answer.
        (varying if True in uses else surplus).append(q)
    if not surplus:
        return None

    solver.push()
    try:
        family = _histories(*compiled,tuple(varying),budget)
    finally:
        solver.pop()
    # Seek one assignment of the other laws compatible with every action
    # environment. Each copy shares those variables and fixes only active bits.
    joint = z.Solver()
    joint.set(timeout=10000)
    for row in family.rows:
        fixed = [(bits[k],z.BoolVal(v)) for k,v in zip(bits,row) if k in active]
        joint.add(*(z.substitute(t,*fixed) for t in solver.assertions()))
    if joint.check()!=z.sat:
        return None
    model = joint.model()
    shared = {k:z.is_true(model.eval(x,model_completion=True))
              for k,x in bits.items() if k not in active}
    rows = tuple(tuple(shared.get(k,v) for k,v in zip(bits,row)) for row in family.rows)
    # Actions and their sources depend only on the unchanged active bits.
    witnesses = replace(family,rows=rows,projected=questions)
    common = tuple((q,q.answers(witnesses)[0]) for q in surplus)
    return witnesses,common


def search_disclosures(documents, readings, *, roles, offices, correspondence,
                       channels, admitted_channels, width=1, withdrawn=(),
                       search_budget=64, factor=False, **scope):
    """Find sufficient notice packages under separately supplied channel warrants.

    Each warrant covers an exact Disclosure in this inquiry. Keep candidate
    order for the package indices. Excluded filings have no offered channel.
    factor=True tries common witnesses for guarantees. Their policy branches
    extend by action environment, ignoring common content but retaining delivery.
    """
    budget = scope.get("budget",128)
    compiled = _compile(documents,readings,**scope)
    _,bits,_,_,dockets,_,_ = compiled
    # Share symbolic's full menu. Even constant capacity can require news.
    menu = _filings(dockets,tuple(bits),width,budget)
    channels = tuple(channels)
    admitted_channels = frozenset(admitted_channels)
    for channel in channels:
        if (type(channel) is not Disclosure or channel.question not in menu
                or type(channel.at) is not int or not channel.source
                or channel not in admitted_channels):
            raise Held("unwarranted disclosure channel")
    questions = tuple(dict.fromkeys(d.question for d in channels))
    reduced = _common_witnesses(compiled,questions,budget) if factor else None
    family,common = reduced or (_histories(*compiled,questions,budget),())
    result = provision(family,roles,offices=offices,correspondence=correspondence,
                       disclosures=channels,withdrawn=withdrawn,budget=search_budget)
    if common:
        fixed = dict(common)
        family = replace(family,projected=tuple(q for q in questions if q not in fixed))
    return FilingSearch(family,menu,tuple(q for q in menu if q not in questions),result,common)


@dataclass(frozen=True)
class Correspondence:
    """Column i compares specific credentials across separately dated regimes."""
    columns_by_register: tuple  # ordered pairs (Register, tuple of credential pairs)
    warrant: str


@dataclass(frozen=True)
class Changes:
    correspondence: Correspondence
    evidence: tuple
    conflicts: tuple
    # Indices of adjacent gaps, indexed from zero. All inclusion minima.
    schedules: tuple | None
    # A full recognition history for each reported minimum, in column order.
    witnesses: tuple
    tests: int


def _timeline(site,edition,as_of,admitted,dockets,correspondence,tallies,budget):
    dockets,tallies,admitted = tuple(dockets),tuple(tallies),frozenset(admitted)
    entries = correspondence.columns_by_register
    if (not correspondence.warrant or correspondence not in admitted
            or len(entries)<2 or len(entries)!=len(dockets)
            or {h for h,items in entries}!={d.register for d in dockets}
            or any(l[0].day>=r[0].day for l,r in zip(entries,entries[1:]))
            or type(budget) is not int or budget<1):
        raise Held("explicit ordered regime correspondence required")
    solver,bits,_,_ = _registers((),admitted,site,edition,as_of,dockets,tallies)
    columns = []
    for h,items in entries:
        if not items or len(items)!=len(entries[0][1]) or len(set(items))!=len(items):
            raise Held("unmatched regime comparison")
        row = []
        for item in items:
            law = Recognition(h.office,h.slot,*item,h.day,h.day+1,h.veto)
            if law not in bits:
                raise Held("unlocated comparison item")
            row.append(bits[law])
        columns.append(tuple(row))
    stable = tuple(z.And(*(x==y for x,y in zip(left,right)))
                   for left,right in zip(columns,columns[1:]))
    return solver,bits,columns,stable


def changes(*, site, edition, as_of, admitted, dockets, correspondence,
            tallies=(), budget=512):
    """Identify unavoidable policy breaks without forming a product of years.

    Only within-register constraints are licensed. A gap names the whole
    interval between two observed decisions. No dating inside that gap.
    """
    dockets,tallies = tuple(dockets),tuple(tallies)
    entries = correspondence.columns_by_register
    solver,bits,columns,stable = _timeline(site,edition,as_of,admitted,dockets,
                                           correspondence,tallies,budget)
    tests = 0
    def possible(conditions):
        nonlocal tests
        tests += 1
        result = solver.check(*conditions)
        if result==z.unknown:
            raise Held("unresolved policy comparison")
        return result==z.sat
    if not possible(()):
        raise Held("inconsistent within-date evidence")
    # [left,right] is the first impossible constant interval at this
    # left endpoint. Remove prefixes until every remaining gap is needed.
    conflicts = []
    left = 0
    for right in range(1,len(entries)):
        if possible(stable[left:right]):
            continue
        while left+1<right and not possible(stable[left+1:right]):
            left += 1
        conflicts.append((left,right))
        left += 1
    minima = minimal_hits([frozenset(range(i,j)) for i,j in conflicts],budget)
    witnesses = []
    for gaps in minima or ():
        if not possible([x for i,x in enumerate(stable) if i not in gaps]):
            raise Held("cross-date dependence outside interval model")
        model = solver.model()
        witnesses.append(tuple(tuple(z.is_true(model.eval(x,model_completion=True))
                                     for x in row) for row in columns))
    return Changes(correspondence,(site,edition,as_of,dockets,tallies),tuple(conflicts),
                   minima,tuple(witnesses),tests)


@dataclass(frozen=True)
class Localization:
    correspondence: Correspondence
    evidence: tuple
    laws: tuple
    filings: tuple
    # Each failed package has one admissible counterhistory per gap.
    failures: tuple
    minimal: tuple | None
    tests: int


def localize(*, site, edition, as_of, admitted, dockets, correspondence,
             tallies=(), width=1, budget=512):
    """Find records guaranteed to localize at least ONE changing interval.

    The interval may depend on the answers. There need not be a unique
    intervening change or a unique policy. No minimum-change assumption.
    """
    dockets,tallies = tuple(dockets),tuple(tallies)
    original,bits,_,stable = _timeline(site,edition,as_of,admitted,dockets,
                                       correspondence,tallies,budget)
    state = original.check()
    if state!=z.sat:
        raise Held("inconsistent or unresolved within-date evidence")
    menu = _filings(dockets,tuple(bits),width,budget)
    solver = z.Solver()
    solver.set(timeout=10000)
    worlds = []
    # Failure means a common answer fibre contains, for EACH gap, some
    # history that is unchanged there. These can be different histories.
    for unchanged in stable:
        world = {law:z.FreshBool("alternative") for law in bits}
        rename = tuple(zip(bits.values(),world.values()))
        solver.add(*(z.substitute(t,*rename) for t in (*original.assertions(),unchanged)))
        worlds.append(world)
    failures,sets,tests = _separate(solver,worlds,menu,budget)
    return Localization(correspondence,(site,edition,as_of,dockets,tallies),tuple(bits),
                        menu,failures,sets,tests)


def _separate(solver,worlds,menu,budget):
    answers = []
    for world in worlds:
        row = []
        for q in menu:
            h = q.register
            row.append(z.Or(*(world[Recognition(h.office,h.slot,*item,h.day,h.day+1,h.veto)]
                              for item in q.items)))
        answers.append(row)
    agreed = tuple(z.And(*(row[i]==answers[0][i] for row in answers[1:]))
                   for i in range(len(menu)))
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
            raise Held("unresolved history separation")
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
        witnesses = tuple(tuple(true(x) for x in w.values()) for w in worlds)
        failures.append((difference,witnesses))
        if not difference:
            return finish(())


def shared_filings(localization, separation, *, budget=512):
    """All minimal packages meeting both specifications independently.

    A sufficient package for both contains a sufficient package for each.
    Neither experiment silently gains the premises of the other.
    """
    if (localization.minimal is None or separation.minimal is None
            or type(budget) is not int or budget<1):
        raise Held("require completed discoveries and finite comparison budget")
    site,edition,as_of,dockets,tallies = localization.evidence
    if (localization.filings!=separation.filings or
            any(scope[:3]!=(site,edition,as_of) for scope in separation.scopes)
            or _basis(dockets,tallies)!=separation.basis):
        raise Held("different filing basis")
    cover = []
    for earlier in localization.minimal:
        for later in separation.minimal:
            choice = earlier | later
            if any(other<=choice for other in cover):
                continue
            cover = [other for other in cover if not choice<other]
            cover.append(choice)
            if len(cover)>budget:
                raise Held("incomplete common filing search")
    return tuple(tuple(localization.filings[i] for i in sorted(s))
                 for s in sorted(cover,key=lambda c:(len(c),sorted(c))))


def receive(dockets, question, result, *, admitted, as_of):
    """Append one independently interpreted disposition to its actual docket."""
    from mastra.formation import Ruling
    h = question.register
    dockets = tuple(dockets)
    if sum(d.register==h for d in dockets)!=1:
        raise Held("missing or ambiguous register")
    doc,r = result
    if (type(r.term) is not Ruling or set(r.term.presented)!=set(question.items)
            or doc.published<h.day):
        raise Held("decision does not answer this filing")
    revised = []
    for docket in dockets:
        if docket.register==h:
            docket = replace(docket,cases=(*docket.cases,result))
            _cases(docket,admitted,h.site,h.edition,as_of,h.office,h.slot,h.day)
        revised.append(docket)
    return tuple(revised)


@dataclass(frozen=True)
class CapacityProof:
    basis: str
    formation: object
    dockets: tuple
    tallies: tuple
    demands: tuple
    withdrawn: frozenset
    laws: tuple
    # Entry j-1 holds the minimal enabling law sets for capacity >= j.
    thresholds: tuple
    filings: tuple
    failures: tuple
    minimal: tuple | None
    tests: int

    @property
    def scopes(self):
        return (self.formation.field.scope,)

    def capacity(self,row):
        """Evaluate on a compatible policy in this proof's law order."""
        if len(row)!=len(self.laws) or any(type(b) is not bool for b in row):
            raise Held("unbound policy row")
        return sum(any(all(row[i] for i in subset) for subset in level)
                   for level in self.thresholds)


def symbolic(documents, readings, *, roles, withdrawn=(), width=1, **scope):
    """Separate exact simultaneous reach without enumerating charter rows."""
    budget = scope.get("budget",128)
    register,bits,base,edges,dockets,tallies,basis = _compile(documents,readings,**scope)
    f = base.field
    demands = tuple((r,tuple(map(tuple,paths))) for r,paths in roles.items())
    if not demands or any(not paths or not all(paths) for _,paths in demands):
        raise Held("nonempty role alternatives required")
    withdrawn = frozenset(withdrawn)
    variables = tuple(bits.values())
    choices = f.choices
    reached = tuple(z.Or(*(z.And(*(choices[k] for k in path)) for path in paths))
                    for _,paths in demands)
    if register.check()!=z.sat:
        raise Held("inconsistent or unresolved register")
    joint = z.Solver()
    joint.set(timeout=10000)
    joint.add(*register.assertions(),*f.solver.assertions())
    joint.add(*(z.Implies(choices[k],bits[law]) for k,law in edges.items()))
    joint.add(*(z.Not(choices[k]) for k,a in f.rules.items()
                if k not in f.committed and withdrawn.intersection(a.veto)))

    def sat(s,*args):
        state = s.check(*args)
        if state==z.unknown:
            raise Held(s.reason_unknown())
        return state==z.sat

    def used():
        model = joint.model()
        return {bits[law] for k,law in edges.items()
                if z.is_true(model.eval(choices[k],model_completion=True))}

    def project(j):
        joint.push()
        if j:
            joint.add(z.AtLeast(*reached,j))
        minima,terms = [],[]
        try:
            while sat(joint):
                if len(minima)>=budget:
                    raise Held("incomplete enabling sets")
                keep = used()
                for x in variables:
                    if x not in keep:
                        continue
                    # Forbid uses, not law truth. A tied law can be true
                    # without its corresponding activity being necessary.
                    if sat(joint,*(z.Not(choices[k]) for k,law in edges.items()
                                   if bits[law] not in keep-{x})):
                        keep = used()
                minima.append(frozenset(i for i,x in enumerate(variables) if x in keep))
                term = z.And(*keep)
                terms.append(term)
                joint.add(z.Not(term))
        finally:
            joint.pop()
        return tuple(minima),z.Or(*terms)

    if f.committed:
        _,possible = project(0)
        if sat(register,z.Not(possible)):
            raise Held("a charter conflicts with committed history or withdrawal")
    levels,formulas = zip(*(project(j) for j in range(1,len(demands)+1)))
    twin = {law:z.FreshBool("rival") for law in bits}
    rename = tuple(zip(variables,twin.values()))
    register.add(*(z.substitute(t,*rename) for t in register.assertions()))
    register.add(z.Or(*(t!=z.substitute(t,*rename) for t in formulas)))
    menu = _filings(dockets,tuple(bits),width,budget)
    failures,sets,tests = _separate(register,[bits,twin],menu,budget)
    return CapacityProof(basis,base,dockets,tallies,demands,withdrawn,tuple(bits),
                         levels,menu,failures,sets,tests)
