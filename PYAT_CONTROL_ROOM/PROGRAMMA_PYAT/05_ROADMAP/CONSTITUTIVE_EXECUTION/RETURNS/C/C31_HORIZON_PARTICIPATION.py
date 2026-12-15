"""C31: joint nonanticipating material policy and common-cohort staffing.

Reuse MASTRA Horizon, finite law compiler, assignment and Hall separation.
Strong explicit counterfactual premise: the SAME pre-intervention cohort
and named bearer profiles are conserved across matched scenario arms.
For each law a different policy may exist; not one policy across all laws.
No actual respondent, historical probability, or actor issuance.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Arm:
    scope: tuple
    record: object
    claims: tuple
    correspondence: object


def describe(joined):
    return Arm(joined.field.scope,joined.history.record,
               joined.history.exposures,joined.correspondence)


@dataclass(frozen=True)
class Premise:
    arms: tuple[Arm,...]
    basis: object
    offices: tuple
    notices: tuple
    profile_tick: int
    correspondence: str
    same_bearers: str
    preintervention_profile: str


@dataclass(frozen=True)
class PolicyWitness:
    law: dict
    assignment: dict
    secure_roles: tuple
    strategy: object
    instructions: tuple


@dataclass(frozen=True)
class Result:
    premise: Premise
    scope: tuple
    material: object
    history: tuple
    focus: tuple
    conclusion: str
    possible: PolicyWitness | None
    excluded: dict | None
    packages: tuple
    counterexamples: tuple
    cells: int
    schedules: int
    sources: tuple
    quantifier: str = 'FOR_EACH_COMPATIBLE_LAW_EXISTS_POLICY_AND_COMMON_ASSIGNMENT'
    grade: str = 'HYPOTHETICAL_MATCHED_PREINTERVENTION_COHORT_ONLY'


def secure(study, joined, premise, demands, *, minimum, admitted, offers=(),
           withdrawn=(), history_budget=128, budget=128, cell_budget=65536):
    import z3 as z
    from mastra.horizon import Horizon, Notice, Strategy, _instructions
    from mastra.participation import _bind, _slots, _assignment, _Failures, _check, _counts
    from mastra.families import Event, Held, Inconsistent, _system, separating_sets
    from exposure import validate_exposures, exposure_signature
    joined, admitted = tuple(joined),frozenset(admitted)
    demands = {k:tuple(tuple(path) for path in paths) for k,paths in demands.items()}
    offers = tuple(dict.fromkeys(tuple(q) for q in offers))
    withdrawn = frozenset(withdrawn)
    basis,domains,bounds = study.evidence()
    if (type(premise) is not Premise or premise not in admitted or len(joined)<2
            or premise.arms!=tuple(map(describe,joined)) or premise.basis!=basis or not basis.frame
            or not all((premise.correspondence,premise.same_bearers,premise.preintervention_profile))
            or len(dict(premise.offices))!=len(premise.offices)
            or type(premise.profile_tick) is not int or type(budget) is not int or budget<1
            or type(minimum) is not int or not 1<=minimum<=len(demands)):
        raise Held('unadmitted common pre-intervention cohort premise')
    roots = tuple(j.field for j in joined)
    if len({f.scope for f in roots})!=len(roots):
        raise Held('duplicate scenario root')
    records = tuple(j.history.record for j in joined)
    models = tuple(j.correspondence for j in joined)
    first=roots[0]; cut=records[0].through
    if (premise.profile_tick>cut or any(r.through!=cut for r in records)
            or any(not paths or any(not p or any(k not in first.rules or first.rules[k].at<=cut
                   for k in p) for p in paths) for paths in demands.values())):
        raise Held('nonprospective inquiry or unmatched profile clock')
    if any(type(n) is not Notice or n not in admitted for n in premise.notices):
        raise Held('unadmitted office notice')
    controllers = {v for f in roots for a in f.rules.values() for v in a.veto}
    if not withdrawn<=controllers:
        raise Held('unknown withdrawal controller')
    names=[]
    for j in joined:
        f,m,r=j.field,j.correspondence,j.history.record
        if (j.revision.joined.field is not f or f.prefix is not None or r not in admitted
                or m not in admitted or r.scope!=f.scope or f.rules.keys()!=first.rules.keys()
                or any(f.rules[k].parties!=first.rules[k].parties for k in first.rules)):
            raise Held('unbound matched material or bearer identity')
        if j.history.exposures:
            validate_exposures(f,r,j.history.exposures,admitted,history_budget)
        names.extend(_bind(study,f,m,basis,domains))
    focus=tuple(dict.fromkeys(names))
    study._roles(focus)
    for q in offers:
        study._roles(q)
        if not q or not set(q)<=domains.keys(): raise Held('unbound empirical offer')
    before=study.evidence(),tuple((a,study.refs[a],study.meanings[a]) for a in focus)
    # Full, not projected, histories: a past practice may still constrain the
    # common bearer profile even when its physical effects are redundant.
    h=Horizon.resume(roots,dict(premise.offices),premise.notices,
                     correspondence=premise.correspondence,records=records,
                     admitted=admitted,budget=history_budget)
    material=h.assess(demands,withdrawn=withdrawn,budget=budget)
    by_scope={j.field.scope:j for j in joined}
    histories=tuple((f.scope,f.prefix,exposure_signature(
        by_scope[f.prefix.record.scope].history.exposures,f.prefix.occurred)) for f in h.fields)
    queries=tuple(Event(a,frozenset()) for a in (focus,*offers))
    def law():
        rules,marginal,_,size,_=_system(domains,basis,bounds,queries,cell_budget//2)
        return rules,marginal(focus),tuple(map(marginal,offers)),size
    left,x,a,size=law(); right,y,b,_=law()
    outer,inner=z.Solver(),z.Solver()
    for solver in (outer,inner): solver.set(timeout=10000)
    outer.add(*left,*right)
    if _check(outer)==z.unsat: raise Inconsistent('no common finite cohort')
    choices={(i,k):v for i,row in enumerate(h.rows) for k,v in row.items()}
    slots={}
    for i,f in enumerate(h.fields):
        m=by_scope[f.prefix.record.scope].correspondence
        for bearer,links in _slots(f,m,focus,x).items():
            slots.setdefault(bearer,[]).extend(((i,k),cells) for k,cells in links)
    if len(slots)*len(x)>cell_budget: raise Held('common cohort assignment exceeds budget')
    conditions=list(h.solver.assertions())
    conditions.extend(z.Not(h.controls[v]) for v in withdrawn if v in h.controls)
    same={r:z.And(*(z.Or(*(z.And(*(row[k] for k in p)) for p in paths))
                    for row in h.rows)) for r,paths in demands.items()}
    conditions.append(z.AtLeast(*same.values(),minimum))
    guarded={r:[(k,c,True) for k,c in links] for r,links in slots.items()}
    placed,usage=_assignment(conditions,choices,guarded,x)
    outer.add(*conditions,*(usage[c]<=x[c] for c in x))
    inner.add(*conditions,*(usage[c]<=y[c] for c in y))
    sources=tuple(dict.fromkeys(b.source for b in bounds))
    def finish(conclusion,possible=None,excluded=None,packages=(),counterexamples=(),schedules=0):
        if before!=(study.evidence(),tuple((a,study.refs[a],study.meanings[a]) for a in focus)):
            raise Held('changed retained evidence or interpretation')
        return Result(premise,h.scope,material,histories,focus,conclusion,possible,excluded,
                      packages,counterexamples,2*size,schedules,sources)
    if _check(outer)==z.unsat:
        return finish('IMPOSSIBLE')
    m=outer.model()
    def true(t): return z.is_true(m.eval(t,model_completion=True))
    strategy=Strategy(frozenset(v for v,t in h.controls.items() if true(t)),tuple(
        tuple((k,f.rules[k].source) for k,t in row.items() if true(t))
        for f,row in zip(h.fields,h.rows)))
    witness=PolicyWitness(_counts(x,m),{r:c for r,row in placed.items() for c,t in row.items() if true(t)},
                          tuple(r for r,t in same.items() if true(t)),strategy,_instructions(h,strategy))
    failures=_Failures(outer,inner,y,slots,choices,budget)
    if failures.check()==z.unsat:
        return finish('ALL_COHORTS',witness,schedules=failures.schedules)
    excluded=_counts(y,failures.model())
    agreed=tuple(z.And(*(p[c]==q[c] for c in p)) for p,q in zip(a,b))
    def pair(m):
        return tuple((_counts(t,m),tuple(_counts(u,m) for u in margins))
                     for t,margins in ((x,a),(y,b)))
    rejected,sets,_=separating_sets(failures,agreed,pair,budget)
    if sets is None: raise Held('incomplete common-cohort observation search')
    packages=tuple(tuple(offers[i] for i in sorted(keys)) for keys in sets)
    return finish('DEPENDS_ON_COHORT',witness,excluded,packages,rejected,failures.schedules)
