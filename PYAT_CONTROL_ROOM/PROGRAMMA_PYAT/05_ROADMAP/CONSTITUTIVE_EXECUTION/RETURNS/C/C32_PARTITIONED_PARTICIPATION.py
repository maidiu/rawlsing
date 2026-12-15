"""F6: source-distinct empirical staffing pools, one material field.

The Cartesian family of possible local laws is an explicitly admitted
hypothesis, not probabilistic independence or a respondent join. One named
bearer belongs to exactly one hypothetical pool. Unknown overlapping pools
must be held or separately resolved; equal frame sizes prove nothing.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Pool:
    name: str
    correspondence: object


@dataclass(frozen=True)
class Partition:
    scope: tuple
    pools: tuple[Pool,...]
    disjoint_membership: str
    product_family: str


@dataclass(frozen=True)
class Result:
    premise: Partition
    focus: tuple
    conclusion: str
    material_capacity: tuple
    possible: tuple | None
    excluded: dict | None
    packages: tuple
    counterexamples: tuple
    cells: int
    schedules: int
    sources: tuple
    quantifier: str = 'FOR_EACH_PRODUCT_LAW_EXISTS_SHARED_SCHEDULE_AND_ASSIGNMENT'
    grade: str = 'HYPOTHETICAL_DISJOINT_STAFFING_POOLS_ONLY'


def reach(studies,field,premise,demands,*,minimum,admitted,offers=(),withdrawn=(),
          record=None,budget=128,cell_budget=65536):
    import z3 as z
    from mastra.families import Held, Inconsistent, Event, _system, separating_sets
    from mastra.participation import _bind, _slots, _assignment, _Failures, _check, _counts, _validate_record
    admitted=frozenset(admitted)
    demands={k:tuple(tuple(path) for path in paths) for k,paths in demands.items()}
    offers=tuple(dict.fromkeys((name,tuple(axes)) for name,axes in offers))
    withdrawn=frozenset(withdrawn)
    if (type(premise) is not Partition or premise not in admitted or premise.scope!=field.scope
            or len(premise.pools)<2 or not premise.disjoint_membership or not premise.product_family
            or len({p.name for p in premise.pools})!=len(premise.pools)
            or set(studies)!={p.name for p in premise.pools}
            or any(type(p) is not Pool or not p.name or p.correspondence not in admitted for p in premise.pools)
            or type(minimum) is not int or not 1<=minimum<=len(demands)
            or type(budget) is not int or budget<1 or type(cell_budget) is not int or cell_budget<2):
        raise Held('unadmitted or mismatched staffing partition')
    if record is not None:
        _validate_record(field,record,admitted)
        if withdrawn: raise Held('separate recorded practice from hypothetical withdrawal')
    controllers={v for a in field.rules.values() for v in a.veto}
    if not withdrawn<=controllers: raise Held('unknown withdrawal controller')
    choices=field.choices
    material=list(field.solver.assertions())
    if record is not None: material.extend(choices[k]==v for k,v in record.decisions)
    material.extend(z.Not(choices[k]) for k,v in field.rules.items()
                    if k not in field.committed and withdrawn.intersection(v.veto))
    outer,inner=z.Solver(),z.Solver()
    for solver in (outer,inner): solver.set(timeout=10000)
    inner.add(*material)
    if _check(inner)==z.unsat: raise Held('inconsistent material restriction')
    roles=[]
    for paths in demands.values():
        if not paths or any(not p or not set(p)<=choices.keys() for p in paths):
            raise Held('unbound role')
        roles.append(z.Or(*(z.And(*(choices[k] for k in p)) for p in paths)))
    # Compute material-only upper support under exactly these restrictions.
    lo,hi=0,len(roles)
    while lo<hi:
        mid=(lo+hi+1)//2
        if _check(inner,z.AtLeast(*roles,mid))==z.sat: lo=mid
        else: hi=mid-1
    capacity=lo
    material.append(z.AtLeast(*roles,minimum))
    x,y,slots,placed,usage,am,bm={},{},{},{},{},{},{}
    focus_by_pool=[]; snapshots=[]; frames=set(); used_bearers=set(); sources=[]; size=0; assignment_size=0
    def snapshot(study,focus):
        basis,domains,bounds=study.evidence()
        return basis,{k:tuple(v) for k,v in domains.items()},tuple(bounds),tuple(
            (a,study.refs[a],study.meanings[a]) for a in focus)
    for pool in premise.pools:
        name,model=pool.name,pool.correspondence
        study=studies[name]
        declared=tuple(a for a,_,_ in model.axes)
        old=snapshot(study,declared)
        basis,domains,bounds,_=old
        focus=_bind(study,field,model,basis,domains)
        if basis.frame[0] in frames: raise Held('same membership must use one qualified cohort')
        frames.add(basis.frame[0]); focus_by_pool.append((name,basis,focus))
        snapshots.append((study,focus,old))
        bearers={l.bearer for l in model.links}
        if used_bearers & bearers: raise Held('one bearer cannot consume two unlinked pools')
        used_bearers.update(bearers)
        local_offers=tuple(axes for key,axes in offers if key==name)
        for axes in local_offers:
            study._roles(axes)
            if not axes or not set(axes)<=domains.keys(): raise Held('unbound local offer')
        queries=tuple(Event(a,frozenset()) for a in (focus,*local_offers))+tuple(l.profile for l in model.links)
        def law():
            rules,marginal,_,cost,_=_system(domains,basis,bounds,queries,cell_budget//2-size)
            return rules,marginal(focus),tuple(map(marginal,local_offers)),cost
        left,u,a,cost=law(); right,v,b,cost2=law()
        if cost!=cost2: raise Held('unmatched law compilation')
        size+=cost
        outer.add(*left,*right); inner.add(*left,*right)
        local_slots=_slots(field,model,focus,u)
        # Compile only within each pool, so no cross-product of frame cells.
        tagged={(name,c):t for c,t in u.items()}
        tagged_slots={r:[(k,{(name,c) for c in cells}) for k,cells in links]
                      for r,links in local_slots.items()}
        assignment_size+=len(tagged_slots)*len(tagged)
        if assignment_size>cell_budget: raise Held('partitioned assignment exceeds budget')
        loc_p,loc_u=_assignment(material,choices,{r:[(k,c,True) for k,c in links]
                                for r,links in tagged_slots.items()},tagged)
        x.update(tagged); y.update({(name,c):t for c,t in v.items()})
        slots.update(tagged_slots); placed.update(loc_p); usage.update(loc_u)
        am.update(zip(((name,q) for q in local_offers),a)); bm.update(zip(((name,q) for q in local_offers),b))
        sources.extend((name,w.source) for w in bounds)
    if set(am)!=set(offers): raise Held('offer outside staffing partition')
    if _check(outer)==z.unsat: raise Inconsistent('inconsistent local empirical family')
    outer.add(*material,*(usage[c]<=x[c] for c in x))
    inner.add(*material,*(usage[c]<=y[c] for c in y))
    def finish(conclusion,possible=None,excluded=None,packages=(),counterexamples=(),schedules=0):
        if any(snapshot(s,f)!=old for s,f,old in snapshots): raise Held('changed retained evidence or interpretation')
        return Result(premise,tuple(focus_by_pool),conclusion,(capacity,capacity),possible,excluded,
                      packages,counterexamples,2*size,schedules,tuple(dict.fromkeys(sources)))
    if _check(outer)==z.unsat: return finish('IMPOSSIBLE')
    m=outer.model()
    possible=(_counts(x,m),tuple(k for k,v in choices.items() if z.is_true(m.eval(v))),
              {r:c for r,row in placed.items() for c,v in row.items() if z.is_true(m.eval(v))})
    failures=_Failures(outer,inner,y,slots,choices,budget)
    if failures.check()==z.unsat: return finish('ALL_COHORTS',possible,schedules=failures.schedules)
    excluded=_counts(y,failures.model())
    agreed=tuple(z.And(*(am[q][c]==bm[q][c] for c in am[q])) for q in offers)
    def witness(m):
        return tuple((_counts(t,m),tuple(_counts(margins[q],m) for q in offers)) for t,margins in ((x,am),(y,bm)))
    rejected,sets,_=separating_sets(failures,agreed,witness,budget)
    if sets is None: raise Held('incomplete partitioned observation search')
    packages=tuple(tuple(offers[i] for i in sorted(keys)) for keys in sets)
    return finish('DEPENDS_ON_COHORT',possible,excluded,packages,rejected,failures.schedules)
