"""Conditional cohort support over unresolved activity admission.
Positive grants are hypotheses in a fixed constitution, never issued access.
"""
from dataclasses import dataclass, replace
from C102_COHORT_DISTRIBUTION import Request as Distribution, LawSupport, _staffing, _inquiry, _staffing_family


@dataclass(frozen=True)
class Request:
    base: Distribution
    warrant: str  # independently admitted fixed-constitution grant-only inquiry


@dataclass(frozen=True)
class Reading:
    request: Request
    material: object
    labels: tuple
    views: tuple  # original scope, hypothetical scope, unresolved activity identities
    laws: tuple[LawSupport, ...]
    packages: tuple | None
    unresolved_pair: tuple | None
    checks: int
    state: str
    selected: None = None
    probability: None = None


def _conditional_field(field, model):
    """Build a real Field for an explicitly hypothetical all-positive access case.
    The original Field and correspondence remain unchanged. Only original
    optimistic schedule witnesses may subsequently be read through this view.
    """
    from mastra.field import Field
    from mastra.families import Held
    if not field.unknown:
        return field, model
    if field.prefix is not None or field.committed != field.obligations:
        raise Held('conditional view cannot replace recorded history')
    acts = []
    for k, a in field.rules.items():
        values = {n: dict(getattr(a, n)) for n in ('uses','yields','requires','burdens')}
        if k in field.unknown:
            values.update(admitted=True, admission_known_at=field.scope[2])
        acts.append(replace(a, **values))
    try:
        view = Field(field.scope[0], field.scope[1]+':C103:conditional-positive', field.scope[2],
                     dict(field.initial), acts, committed=field.obligations)
    except ValueError as exc:
        raise Held('inconsistent conditional material view') from exc
    if view.unknown or view.scope == field.scope or view.rules.keys() != field.rules.keys():
        raise Held('changed conditional activity vocabulary')
    return view, replace(model, scope=view.scope)


def _project(snapshot, focus, offers, table_budget, cell_budget):
    """Only projected finite laws; no duplicate threshold inquiry prerequisite."""
    import z3 as z
    from mastra.families import Event, _system, Held, Inconsistent
    from mastra.participation import _check
    domains = {a.name: a.states for a in snapshot.axes}
    if not snapshot.basis.frame:
        raise Held('finite common cohort required')
    conditions, marginal, _, _, _ = _system(domains, snapshot.basis, snapshot.bounds,
        tuple(Event(a, frozenset()) for a in (focus,*offers)), cell_budget)
    tables = tuple(marginal(a) for a in (focus,*offers))
    solver = z.Solver(); solver.set(timeout=10000); solver.add(*conditions)
    rows = []
    while _check(solver) == z.sat:
        if len(rows) >= table_budget:
            raise Held('incomplete projected cohort laws')
        m = solver.model()
        row = tuple(tuple((c,m.eval(v).as_long()) for c,v in t.items()) for t in tables)
        rows.append((row[0],row[1:]))
        solver.add(z.Or(*(t[c]!=n for t,r in zip(tables,row) for c,n in r)))
    if not rows:
        raise Inconsistent('no compatible common finite cohort')
    return tuple(rows)


def read(study, request, *, admitted, join_limits=None, schedule_budget=4096,
         table_budget=4096, case_budget=4096, cell_budget=65536, check_budget=65536,
         pair_budget=65536, package_budget=2048):
    from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
    from C73_RELATIONAL_POSITIONS import PositionIntent
    from C75_PARTICIPATION_BRIDGE import Prepared, _prepare
    from C97_SITUATED_PARTICIPATION import Prepared as Situated
    from C80_COMMON_COHORT_CONTRAST import Comparison, Query
    from C101R_JOINT_DISTRIBUTION import read as material_read
    from mastra.families import Held
    from mastra.field import minimal_hits
    budgets = (schedule_budget,table_budget,case_budget,cell_budget,check_budget,pair_budget,package_budget)
    if (type(request) is not Request or request not in admitted or not request.warrant
            or type(request.base) is not Distribution or request.base not in admitted or not request.base.warrant
            or not all(_nat(n) and n for n in budgets)):
        raise DiscoveryHold('unadmitted conditional cohort inquiry')
    c,p = request.base.comparison,request.base.position
    if (type(c) is not Comparison or c not in admitted or not c.warrant or type(c.prepared) is not Prepared
            or type(p) is not PositionIntent or p not in admitted or not p.warrant):
        raise DiscoveryHold('unadmitted conditional operands')
    i=c.prepared.intent; limits=join_limits or {}; claims={q.key for q in i.claims}
    if (set(limits)-{'history_limits','lineage_limits'} or type(i.derivation) is not Situated
            or p.terminal!=i.joined or p.claims!=i.claims or p.withdrawals!=i.withdrawals
            or p.derivation!=i.derivation.search.courses or not c.queries
            or any(type(q) is not Query or q not in admitted or not q.key or not q.warrant or not q.claims
                   or len(set(q.claims))!=len(q.claims) or not set(q.claims)<=claims or not _nat(q.minimum)
                   or not 1<=q.minimum<=len(q.claims) or q.withdrawn not in i.withdrawals for q in c.queries)
            or len({q.key for q in c.queries})!=len(c.queries)):
        raise DiscoveryHold('changed conditional scope or query')
    def live():
        actual,pairs=_prepare(study,i,admitted,limits)
        if (actual!=c.prepared or any(x not in admitted for x in (request,request.base,c,p,c.prepared,*c.queries))
                or any(m not in admitted for _,m in pairs)):
            raise DiscoveryHold('changed conditional admission or source')
        return pairs
    pairs=live(); material=material_read(p,admitted=admitted,schedule_budget=schedule_budget,**limits)
    labels=tuple((case.scope,case.withdrawn,k) for case in material.cases for k in range(len(case.outcomes)))
    views=[];checks=0
    def finish(state,laws=(),packages=None,pair=None):
        if tuple((x.field.scope,x.origins) for x,_ in live())!=tuple((x.field.scope,x.origins) for x,_ in pairs):
            raise DiscoveryHold('changed conditional constitution')
        return Reading(request,material,labels,tuple(views),tuple(laws),packages,pair,checks,state)
    if material.state!='COMPLETE_BOUNDED_JOINT_DISTRIBUTION':return finish('UNSEARCHED_MATERIAL')
    index={x.field.scope:(x,m) for x,m in pairs}
    if (not pairs or len(index)!=len(pairs) or len(material.cases)!=len(pairs)*len(i.withdrawals)
            or {(x.scope,x.withdrawn) for x in material.cases}!={(s,w) for s in index for w in i.withdrawals}
            or any(x.origins!=index[x.scope][0].origins for x in material.cases)):
        raise DiscoveryHold('changed material/cohort identity')
    if len(labels)>case_budget:return finish('UNSEARCHED_OUTCOME_BUDGET')
    snapshot=i.snapshot;focus=tuple(a for a,_,_ in pairs[0][1].axes)
    domains={a.name:a.states for a in snapshot.axes}
    try:
        projections=_project(snapshot,focus,i.offers,table_budget,cell_budget)
        cells=dict(projections[0][0]);cache={};laws=[];compiled=[];hypotheses={}
        for scope,(case,model) in index.items():
            f=case.field;view,correspondence=_conditional_field(f,model)
            hypotheses[scope]=(view,correspondence);views.append((scope,view.scope,tuple(sorted(f.unknown))))
        withdrawals_by_scope={}; verified={scope:set() for scope in hypotheses}
        for case in material.cases:
            f=index[case.scope][0].field;view,model=hypotheses[case.scope]
            for o in case.outcomes:
                for schedule in o.schedules:
                    chosen=frozenset(schedule)
                    if set(o.unresolved)!=chosen&set(f.unknown):
                        raise DiscoveryHold('conditional view changed a material witness')
                    if chosen not in verified[case.scope]:
                        if not view._sat(*(v==(k in chosen) for k,v in view.choices.items())):
                            raise DiscoveryHold('conditional view changed a material witness')
                        verified[case.scope].add(chosen)
            if case.outcomes:
                withdrawals_by_scope.setdefault(case.scope,[]).append(case.withdrawn)
        families={}
        for scope,withdrawals in withdrawals_by_scope.items():
            view,model=hypotheses[scope]
            families[scope]=_staffing_family(study,view,model,snapshot.basis,domains,focus,cells,withdrawals,cell_budget)
        compiled=tuple(families[case.scope][case.withdrawn] if case.outcomes else None for case in material.cases)
        for counts,offers in projections:
            if counts not in cache:
                rows=[]; count_map=dict(counts)
                for case,supports in zip(material.cases,compiled):
                    for outcome in case.outcomes:
                        kept=[]
                        for schedule in outcome.schedules:
                            if checks>=check_budget:return finish('UNSEARCHED_STAFFING_BUDGET')
                            checks+=1
                            if supports(count_map,schedule):kept.append(schedule)
                        rows.append(tuple(kept))
                cache[counts]=tuple(rows)
            laws.append(LawSupport(counts,offers,cache[counts]))
    except Held:
        return finish('UNSEARCHED_CONDITIONAL_OWNER_HOLD')
    state,packages,pair=_inquiry(laws,i.offers,pair_budget,package_budget,minimal_hits)
    if state=='COMPLETE_BOUNDED_COHORT_DISTRIBUTION':state='COMPLETE_BOUNDED_CONDITIONAL_COHORT'
    return finish(state,laws,packages,pair)


def _validate_law(reading, law_index):
    if (type(reading) is not Reading or reading.state not in
            ('COMPLETE_BOUNDED_CONDITIONAL_COHORT','COMPLETE_NO_SUFFICIENT_OFFER','UNSEARCHED_INQUIRY_BUDGET')
            or type(law_index) is not int or not 0<=law_index<len(reading.laws)):
        raise ValueError('no complete conditional support law')


def _resolved_access(reading, decisions):
    unknown={(scope,k) for scope,_,keys in reading.views for k in keys};resolved={}
    for scope,k,value in decisions:
        key=(scope,k)
        if key not in unknown or key in resolved or type(value) is not bool:
            raise ValueError('unbound or duplicate hypothetical access decision')
        resolved[key]=value
    return resolved


def evaluate(reading, law_index, decisions=()):
    """Pure hypothetical partial access evaluation: (known, possible) per outcome.
    A decision is (original Field scope, unresolved activity key, granted bool).
    No receipt is created. Correlated grants or changed constitutions require
    separate evidence; possible means not ruled out by these decisions alone.
    """
    _validate_law(reading, law_index)
    resolved=_resolved_access(reading, decisions)
    law=reading.laws[law_index];out=[]
    for case in reading.material.cases:
        for o in case.outcomes:
            supported=bool(law.schedules[len(out)])
            values=tuple(resolved.get((case.scope,k)) for k in o.unresolved)
            out.append((supported and all(v is True for v in values),supported and False not in values))
    return tuple(out)


def query_bounds(reading, law_index, decisions=()):
    """Threshold consequences on the same law, without selecting a schedule."""
    support=evaluate(reading,law_index,decisions);out=[];offset=0
    for case in reading.material.cases:
        rows=support[offset:offset+len(case.outcomes)];offset+=len(case.outcomes)
        for q in reading.request.base.comparison.queries:
            if q.withdrawn!=case.withdrawn:continue
            hits=[x for o,x in zip(case.outcomes,rows) if len(set(q.claims)&set(o.attained))>=q.minimum]
            out.append((case.scope,q.key,any(x[0] for x in hits),any(x[1] for x in hits)))
    return tuple(out)


def aggregate_bounds(reading, law_indices, decisions=()):
    """Reduce known/possible outcome and threshold support across exact laws.

    Thresholds are reduced *after* existential support within each law:
    different laws may attain the same threshold through different outcomes.
    No law or schedule is selected, and no access is issued.
    """
    indices=tuple(law_indices)
    if not indices:
        raise ValueError('no complete conditional support law')
    for j in indices:
        _validate_law(reading, j)
    resolved=_resolved_access(reading, decisions)
    known=possible=0; flags=[]; queries=[]
    for case in reading.material.cases:
        local=[]
        for o in case.outcomes:
            flag=1 << len(flags); flags.append(flag)
            values=tuple(resolved.get((case.scope,k)) for k in o.unresolved)
            if all(v is True for v in values):known |= flag
            if False not in values:possible |= flag
            local.append((flag,frozenset(o.attained)))
        for q in reading.request.base.comparison.queries:
            if q.withdrawn!=case.withdrawn:continue
            claims=frozenset(q.claims); mask=0
            for flag,attained in local:
                if len(claims & attained)>=q.minimum:mask |= flag
            queries.append((case.scope,q.key,mask))
    common=(1 << len(flags))-1; union=0
    qall=[True]*len(queries); qany=[False]*len(queries)
    for j in indices:
        law=reading.laws[j]; staffed=0
        for i,flag in enumerate(flags):
            if law.schedules[i]:staffed |= flag
        k,p=staffed & known,staffed & possible
        common &= k; union |= p
        for i,(_,_,mask) in enumerate(queries):
            if qall[i] and not k & mask:qall[i]=False
            if not qany[i] and p & mask:qany[i]=True
    return (tuple((bool(common & flag),bool(union & flag)) for flag in flags),
            tuple((scope,key,a,b) for (scope,key,_),a,b in zip(queries,qall,qany)))
