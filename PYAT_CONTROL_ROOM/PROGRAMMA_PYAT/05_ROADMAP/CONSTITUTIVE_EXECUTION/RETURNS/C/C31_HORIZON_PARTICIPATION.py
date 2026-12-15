"""C31: joint nonanticipating material policy and common-cohort staffing.

Reuse MASTRA Horizon, finite law compiler, assignment and Hall separation.
Strong explicit counterfactual premise: the SAME pre-intervention cohort
and named bearer profiles are conserved across matched scenario arms.
For each law a different policy may exist; not one policy across all laws.
No actual respondent, historical probability, or actor issuance.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Arm:
    scope: tuple
    record: object
    claims: tuple
    correspondence: object


def describe(joined, model=None):
    return Arm(joined.field.scope,joined.history.record,
               joined.history.exposures,joined.correspondence if model is None else model)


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
    robust: object = None
    information: object = None


def secure(study, joined, premise, demands, *, minimum, admitted, offers=(),
           withdrawn=(), history_budget=128, budget=128, cell_budget=65536, prospective=None, robust_budget=0, information=None):
    import z3 as z
    from mastra.horizon import Horizon, Notice, Strategy, _instructions
    from mastra.participation import _bind
    from mastra.families import Held
    from C33_BLOCK_LAW import Block,solve,validate_information
    from exposure import validate_exposures, exposure_signature
    joined, admitted = tuple(joined),frozenset(admitted)
    demands = {k:tuple(tuple(path) for path in paths) for k,paths in demands.items()}
    offers = tuple(dict.fromkeys(tuple(q) for q in offers))
    withdrawn = frozenset(withdrawn)
    models = tuple(j.correspondence for j in joined) if prospective is None else tuple(prospective)
    basis,domains,bounds = study.evidence()
    if (type(premise) is not Premise or premise not in admitted or len(joined)<2
            or len(models)!=len(joined) or premise.arms!=tuple(describe(j,m) for j,m in zip(joined,models))
            or premise.basis!=basis or not basis.frame
            or not all((premise.correspondence,premise.same_bearers,premise.preintervention_profile))
            or len(dict(premise.offices))!=len(premise.offices)
            or type(premise.profile_tick) is not int or type(budget) is not int or budget<1
            or type(minimum) is not int or not 1<=minimum<=len(demands)):
        raise Held('unadmitted common pre-intervention cohort premise')
    roots = tuple(j.field for j in joined)
    if len({f.scope for f in roots})!=len(roots):
        raise Held('duplicate scenario root')
    records = tuple(j.history.record for j in joined)
    first=roots[0]; cut=records[0].through
    if (premise.profile_tick>cut or any(r.through!=cut for r in records)
            or any(not paths or any(not p or any(k not in first.rules or first.rules[k].at<=cut
                   for k in p) for p in paths) for paths in demands.values())):
        raise Held('nonprospective inquiry or unmatched profile clock')
    tagged_offers=tuple(('common',q) for q in offers)
    validate_information(information,premise,cut,dict(premise.offices).values(),tagged_offers,admitted,robust_budget)
    if any(type(n) is not Notice or n not in admitted for n in premise.notices):
        raise Held('unadmitted office notice')
    controllers = {v for f in roots for a in f.rules.values() for v in a.veto}
    if not withdrawn<=controllers:
        raise Held('unknown withdrawal controller')
    names=[]
    for j,m in zip(joined,models):
        f,r=j.field,j.history.record
        base=j.correspondence
        if (base not in admitted or m.basis!=base.basis or m.scope!=base.scope
                or m.source!=base.source or not set(base.axes)<=set(m.axes)
                or m.links[:len(base.links)]!=base.links
                or any(l.activity not in f.rules or f.rules[l.activity].at<=cut
                       or not any((l.activity,l.bearer)==(x.activity,x.bearer) for x in base.links)
                       for l in m.links[len(base.links):])):
            raise Held('prospective restriction changed historical or scientific correspondence')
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
    model_by_scope=dict(zip((f.scope for f in roots),models))
    histories=tuple((f.scope,f.prefix,exposure_signature(
        by_scope[f.prefix.record.scope].history.exposures,f.prefix.occurred)) for f in h.fields)
    choices={(i,k):v for i,row in enumerate(h.rows) for k,v in row.items()}
    block=Block('common',study,tuple(zip(roots,models)),tuple(
        (i,f,model_by_scope[f.prefix.record.scope]) for i,f in enumerate(h.fields)))
    conditions=list(h.solver.assertions())
    conditions.extend(z.Not(h.controls[v]) for v in withdrawn if v in h.controls)
    same={r:z.And(*(z.Or(*(z.And(*(row[k] for k in p)) for p in paths))
                    for row in h.rows)) for r,paths in demands.items()}
    conditions.append(z.AtLeast(*same.values(),minimum))
    def untag(counts): return {c:n for (_,c),n in counts.items()}
    def witness(counts,assignment,m):
        def true(t): return z.is_true(m.eval(t,model_completion=True))
        strategy=Strategy(frozenset(v for v,t in h.controls.items() if true(t)),tuple(
            tuple((k,f.rules[k].source) for k,t in row.items() if true(t))
            for f,row in zip(h.fields,h.rows)))
        return PolicyWitness(untag(counts),{r:c for r,(_,c) in assignment.items()},
                             tuple(r for r,t in same.items() if true(t)),strategy,_instructions(h,strategy))
    r=solve((block,),conditions,choices,offers=tagged_offers,
            budget=budget,cell_budget=cell_budget,on_possible=witness,robust_budget=robust_budget,information=information)
    if before!=(study.evidence(),tuple((a,study.refs[a],study.meanings[a]) for a in focus)):
        raise Held('changed retained evidence or interpretation')
    counterexamples=tuple((d,tuple((untag(t),m) for t,m in pair)) for d,pair in r.counterexamples)
    robust=None if r.robust is None else replace(r.robust,counterlaws=tuple(untag(t) for t in r.robust.counterlaws))
    return Result(premise,h.scope,material,histories,focus,r.conclusion,r.possible,
                  None if r.excluded is None else untag(r.excluded),
                  tuple(tuple(q for _,q in package) for package in r.packages),
                  counterexamples,r.cells,r.schedules,tuple(s for _,s in r.sources),robust=robust,information=r.information)
