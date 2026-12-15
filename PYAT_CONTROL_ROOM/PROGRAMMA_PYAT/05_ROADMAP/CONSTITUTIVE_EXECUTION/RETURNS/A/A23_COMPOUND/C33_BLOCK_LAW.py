"""Shared private law/assignment kernel for admitted Field and Horizon readers.

Every block is one finite membership; independent blocks share material
choices, not cells. A bearer is restricted to one block over all rows.
Wrappers own scope, source admission, history and policy quantifiers.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Block:
    name: str
    study: object
    roots: tuple  # (root Field, admitted Correspondence)
    rows: tuple   # (row index or None, actual Field/prefix, Correspondence)


@dataclass(frozen=True)
class Outcome:
    focus: tuple
    conclusion: str
    possible: object
    excluded: dict | None
    packages: tuple
    counterexamples: tuple
    cells: int
    schedules: int
    sources: tuple
    robust: object = None
    information: object = None


@dataclass(frozen=True)
class Robust:
    conclusion: str
    policy: object
    # Concrete compatible law projections sufficient to rule out common policy
    # if conclusion is NO_ONE_POLICY. They are not observed cohorts.
    counterlaws: tuple
    trials: int
    quantifier: str = 'EXISTS_ONE_POLICY_FORALL_COMPATIBLE_LAWS_EXISTS_ASSIGNMENT'


def _robust(physical,assignment_rules,choices,law_rules,table,slots,pool_slots,
            usage,budget,cell_budget,on_possible):
    """Counterexample-guided fixed-schedule support using incumbent Hall test.

    Candidate constraints share actual material choices; only assignment
    variables are fresh for each counter-law. A failed schedule is witnessed
    by a compatible finite count law, not by a guessed missing person.
    """
    import z3 as z
    from mastra.families import Held
    from mastra.participation import _assignment,_Failures,_check,_counts
    def solver(rules):
        s=z.Solver(); s.set(timeout=10000); s.add(*rules); return s
    law=solver(law_rules)
    if _check(law)!=z.sat: raise Held('unbound robust law')
    master=solver(physical)
    seen=[]
    assignment_cells=sum(len(local)*len(keys) for local,keys in pool_slots)
    def add_law(counts):
        if counts in seen: raise Held('robust separation did not progress')
        if (len(seen)+1)*assignment_cells>cell_budget:
            raise Held('common-policy assignment budget exceeded')
        seen.append(counts)
        rules=[]; assignments={}
        for local,keys in pool_slots:
            p,u=_assignment(rules,choices,{r:[(k,c,True) for k,c in links]
                                           for r,links in local.items()},
                            {c:table[c] for c in keys})
            rules.extend(u[c]<=counts.get(c,0) for c in keys)
            assignments.update(p)
        master.add(*rules)
        return assignments
    seed=_counts(table,law.model())
    seed_assignment=add_law(seed)
    trials=0
    while _check(master)==z.sat:
        if trials>=budget: raise Held('incomplete common-policy separation')
        trials+=1; candidate=master.model()
        fixed=[v==z.is_true(candidate.eval(v,model_completion=True)) for v in choices.values()]
        # Reuse the actual owner Hall separator with a single fixed schedule.
        # Its outer law query asks for a deficit, inner is exact assignment.
        outer=solver(law_rules)
        inner=solver((*law_rules,*assignment_rules,*(usage[c]<=table[c] for c in table),*fixed))
        failure=_Failures(outer,inner,table,slots,choices,1)
        if failure.check()==z.unsat:
            assigned={r:c for r,row in seed_assignment.items() for c,t in row.items()
                      if z.is_true(candidate.eval(t,model_completion=True))}
            return Robust('ONE_POLICY_ALL_COHORTS',on_possible(seed,assigned,candidate),tuple(seen),trials)
        add_law(_counts(table,failure.model()))
    return Robust('NO_ONE_POLICY',None,tuple(seen),trials)


@dataclass(frozen=True)
class Information:
    """Admitted prospective capability, not an acquired observation."""
    premise: object
    offers: tuple  # (block name, tuple of axes)
    available_at: int
    audiences: tuple
    warrant: str
    package_budget: int = 32
    class_budget: int = 128


@dataclass(frozen=True)
class PolicyClass:
    projection: tuple
    result: Robust


@dataclass(frozen=True)
class PolicyPackage:
    offers: tuple
    classes: tuple[PolicyClass,...]
    sufficient: bool


@dataclass(frozen=True)
class InformationResult:
    premise: Information
    minimal: tuple[PolicyPackage,...]
    maximal_failures: tuple[PolicyPackage,...]
    packages_tested: int
    classes_tested: int
    grade: str = 'HYPOTHETICAL_PRECOORDINATION_OBSERVATION_CAPABILITY_ONLY'


def validate_information(spec,premise,cut,offices,offers,admitted,robust_budget):
    from mastra.families import Held
    if spec is None: return None
    if (type(spec) is not Information or spec not in admitted or spec.premise!=premise
            or not spec.warrant or type(spec.available_at) is not int
            or not premise.profile_tick<=spec.available_at<=cut
            or len(set(spec.audiences))!=len(spec.audiences) or set(spec.audiences)!=set(offices)
            or len(set(spec.offers))!=len(spec.offers) or not set(spec.offers)<=set(offers)
            or any(type(n) is not int or n<1 for n in (spec.package_budget,spec.class_budget,robust_budget))):
        raise Held('unadmitted or late common-policy information capability')
    return spec


def _information(spec,law_rules,margins,robust,unconditional):
    """Exact finite observation classes; no observation is actually acquired.

    A package succeeds if every possible value class has one common policy.
    More observations can only refine classes, so use incumbent monotone
    boundary. A failing class retains a counterlaw certificate.
    """
    import z3 as z
    from mastra.families import Held
    from mastra.participation import _check,_counts
    from mastra.predict import monotone_boundary
    if unconditional.conclusion=='ONE_POLICY_ALL_COHORTS':
        row=PolicyPackage((),(PolicyClass((),unconditional),),True)
        return InformationResult(spec,(row,),(),1,1)
    cache={}; classes=0
    def evaluate(keys):
        nonlocal classes
        if keys in cache: return cache[keys]
        if len(cache)>=spec.package_budget: return None
        qs=tuple(spec.offers[i] for i in keys)
        if not qs:
            if classes>=spec.class_budget: return None
            classes+=1
            r=unconditional
            out=PolicyPackage((),(PolicyClass((),r),),r.conclusion=='ONE_POLICY_ALL_COHORTS')
            cache[keys]=out; return out
        solver=z.Solver(); solver.set(timeout=10000); solver.add(*law_rules)
        rows=[]
        while _check(solver)==z.sat:
            if classes>=spec.class_budget: return None
            model=solver.model()
            values=tuple((q,_counts(margins[q],model)) for q in qs)
            fixed=tuple(t==v.get(c,0) for q,v in values for c,t in margins[q].items())
            result=robust((*law_rules,*fixed)); classes+=1
            rows.append(PolicyClass(values,result))
            if result.conclusion!='ONE_POLICY_ALL_COHORTS':
                out=PolicyPackage(qs,tuple(rows),False); cache[keys]=out; return out
            solver.add(z.Not(z.And(*fixed)))
        if not rows: raise Held('empty compatible observation family')
        out=PolicyPackage(qs,tuple(rows),True); cache[keys]=out; return out
    good,bad,pending=monotone_boundary(tuple(range(len(spec.offers))),evaluate,lambda p:p.sufficient)
    if pending is not None: raise Held('incomplete policy-information separation')
    return InformationResult(spec,tuple(v for _,v in good),tuple(v for _,v in bad),len(cache),classes)


def solve(blocks,material,choices,*,offers,budget,cell_budget,on_possible,robust_budget=0,information=None):
    """Internal only: callers must validate external authority and premises."""
    import z3 as z
    from mastra.families import Event,Held,Inconsistent,_system,separating_sets
    from mastra.participation import _bind,_slots,_assignment,_Failures,_check,_counts
    blocks,material,offers=tuple(blocks),list(material),tuple(offers)
    physical=tuple(material); law_rules=[]; pool_slots=[]
    if (not blocks or len({b.name for b in blocks})!=len(blocks)
            or type(cell_budget) is not int or cell_budget<2 or type(budget) is not int or budget<1
            or len(set(offers))!=len(offers) or type(robust_budget) is not int or robust_budget<0
            or information is not None and (type(information) is not Information or not robust_budget)):
        raise Held('invalid block law budget or identity')
    outer,inner=z.Solver(),z.Solver()
    for solver in (outer,inner): solver.set(timeout=10000)
    x,y,slots,placed,usage,am,bm={},{},{},{},{},{},{}
    focus_by_pool=[]; snapshots=[]; frames=set(); bearers=set(); sources=[]; size=0; assignment_size=0
    expected_rows=None
    def snapshot(study,axes):
        basis,domains,bounds=study.evidence()
        return basis,{k:tuple(v) for k,v in domains.items()},tuple(bounds),tuple(
            (a,study.refs[a],study.meanings[a]) for a in axes)
    for block in blocks:
        name,study=block.name,block.study
        if not name or not block.roots or not block.rows:
            raise Held('unbound law block')
        root_models={f.scope:m for f,m in block.roots}
        declared_bearers={l.bearer for _,m in block.roots for l in m.links}
        if bearers & declared_bearers: raise Held('one bearer cannot consume two unlinked pools')
        bearers.update(declared_bearers)
        if len(root_models)!=len(block.roots): raise Held('duplicate root in law block')
        local_offers=tuple(axes for key,axes in offers if key==name)
        focus=tuple(dict.fromkeys(a for _,m in block.roots for a,_,_ in m.axes))
        observed=tuple(dict.fromkeys((*focus,*(a for q in local_offers for a in q))))
        old=snapshot(study,observed)
        basis,domains,bounds,_=old
        for f,m in block.roots: _bind(study,f,m,basis,domains)
        if basis.frame[0] in frames: raise Held('same membership must use one qualified cohort')
        frames.add(basis.frame[0]); focus_by_pool.append((name,basis,focus))
        snapshots.append((study,observed,old))
        study._roles(focus)
        for axes in local_offers:
            study._roles(axes)
            if not axes or not set(axes)<=domains.keys(): raise Held('unbound local offer')
        queries=tuple(Event(a,frozenset()) for a in (focus,*local_offers))+tuple(
            l.profile for _,m in block.roots for l in m.links)
        def law():
            rules,marginal,_,cost,_=_system(domains,basis,bounds,queries,cell_budget//2-size)
            return rules,marginal(focus),tuple(map(marginal,local_offers)),cost
        left,u,a,cost=law(); right,v,b,cost2=law()
        if cost!=cost2: raise Held('unmatched law compilation')
        size+=cost
        outer.add(*left,*right); inner.add(*left,*right)
        law_rules.extend(right)
        local_slots={}; row_ids=set(); seen_scopes=set()
        for i,f,m in block.rows:
            # A Field reader can bind a materialized prefix directly; a
            # Horizon reader binds each expanded prefix to its root model.
            scope=f.scope if f.scope in root_models else (
                f.prefix.record.scope if f.prefix is not None else f.scope)
            if root_models.get(scope)!=m or i in row_ids:
                raise Held('unbound or duplicate law row')
            row_ids.add(i); seen_scopes.add(scope)
            for r,links in _slots(f,m,focus,u).items():
                local_slots.setdefault(r,[]).extend((k if i is None else (i,k),cells) for k,cells in links)
        if expected_rows is None: expected_rows=row_ids
        if row_ids!=expected_rows or seen_scopes!=set(root_models) or set(local_slots)!=declared_bearers:
            raise Held('incomplete history or bearer rows in law block')
        if any(k not in choices for links in local_slots.values() for k,_ in links):
            raise Held('unbound material choice in law block')
        tagged={(name,c):t for c,t in u.items()}
        tagged_slots={r:[(k,{(name,c) for c in cells}) for k,cells in links]
                      for r,links in local_slots.items()}
        assignment_size+=len(tagged_slots)*len(tagged)
        if assignment_size>cell_budget: raise Held('partitioned assignment exceeds budget')
        loc_p,loc_u=_assignment(material,choices,{r:[(k,c,True) for k,c in links]
                                for r,links in tagged_slots.items()},tagged)
        pool_slots.append((tagged_slots,tuple(tagged)))
        x.update(tagged); y.update({(name,c):t for c,t in v.items()})
        slots.update(tagged_slots); placed.update(loc_p); usage.update(loc_u)
        am.update(zip(((name,q) for q in local_offers),a)); bm.update(zip(((name,q) for q in local_offers),b))
        sources.extend((name,w.source) for w in bounds)
    if set(am)!=set(offers): raise Held('offer outside staffing partition')
    if _check(outer)==z.unsat: raise Inconsistent('inconsistent local empirical family')
    def robust_read(rules):
        return _robust(physical,material,choices,rules,y,slots,pool_slots,usage,
                       robust_budget,cell_budget,on_possible)
    robust=robust_read(law_rules) if robust_budget else None
    info=None if information is None else _information(information,law_rules,bm,robust_read,robust)
    outer.add(*material,*(usage[c]<=x[c] for c in x))
    inner.add(*material,*(usage[c]<=y[c] for c in y))
    def finish(conclusion,possible=None,excluded=None,packages=(),counterexamples=(),schedules=0):
        if any(snapshot(s,f)!=old for s,f,old in snapshots): raise Held('changed retained evidence or interpretation')
        return Outcome(tuple(focus_by_pool),conclusion,possible,excluded,packages,counterexamples,
                       2*size,schedules,tuple(dict.fromkeys(sources)),robust,info)
    if _check(outer)==z.unsat: return finish('IMPOSSIBLE')
    m=outer.model()
    assignment={r:c for r,row in placed.items() for c,t in row.items() if z.is_true(m.eval(t))}
    possible=on_possible(_counts(x,m),assignment,m)
    failures=_Failures(outer,inner,y,slots,choices,budget)
    if failures.check()==z.unsat: return finish('ALL_COHORTS',possible,schedules=failures.schedules)
    excluded=_counts(y,failures.model())
    agreed=tuple(z.And(*(am[q][c]==bm[q][c] for c in am[q])) for q in offers)
    def witness(m):
        return tuple((_counts(t,m),tuple(_counts(margins[q],m) for q in offers)) for t,margins in ((x,am),(y,bm)))
    rejected,sets,_=separating_sets(failures,agreed,witness,budget)
    if sets is None: raise Held('incomplete block observation search')
    packages=tuple(tuple(offers[i] for i in sorted(keys)) for keys in sets)
    return finish('DEPENDS_ON_COHORT',possible,excluded,packages,rejected,failures.schedules)
