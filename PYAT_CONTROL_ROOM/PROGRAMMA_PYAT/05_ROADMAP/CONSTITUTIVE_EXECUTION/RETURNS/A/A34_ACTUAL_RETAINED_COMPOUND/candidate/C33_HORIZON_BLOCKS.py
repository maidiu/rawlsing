"""One nonanticipating material policy with independent empirical law blocks.

Each block conserves a pre-intervention membership and profile across all
history arms. Distinct blocks are explicitly disjoint hypothetical pools.
This is forall product law exists a policy, not one policy for unknown laws.
"""
from dataclasses import dataclass
from C31_HORIZON_PARTICIPATION import PolicyWitness
from C33_BLOCK_LAW import Block,Outcome,solve,validate_information


@dataclass(frozen=True)
class Regime:
    scope: tuple
    record: object
    claims: tuple=()


@dataclass(frozen=True)
class PoolFamily:
    name: str
    correspondences: tuple


@dataclass(frozen=True)
class Premise:
    arms: tuple[Regime,...]
    pools: tuple[PoolFamily,...]
    offices: tuple
    notices: tuple
    profile_tick: int
    correspondence: str
    same_bearers: str
    fixed_profiles: str
    disjoint_membership: str
    product_family: str


@dataclass(frozen=True)
class Result:
    premise: Premise
    scope: tuple
    material: object
    history: tuple
    empirical: Outcome
    quantifier: str = 'FOR_EACH_PRODUCT_LAW_EXISTS_NONANTICIPATING_POLICY_AND_COMMON_BLOCK_ASSIGNMENTS'
    grade: str = 'HYPOTHETICAL_MATCHED_PREINTERVENTION_DISJOINT_POOLS_ONLY'


def secure(studies,roots,premise,demands,*,minimum,admitted,offers=(),withdrawn=(),
           history_budget=128,budget=128,cell_budget=65536,robust_budget=0,information=None):
    import z3 as z
    from mastra.horizon import Horizon,Notice,Strategy,_instructions
    from mastra.families import Held
    from exposure import validate_exposures,exposure_signature
    roots,admitted=tuple(roots),frozenset(admitted)
    demands={k:tuple(tuple(path) for path in paths) for k,paths in demands.items()}
    offers=tuple(dict.fromkeys((name,tuple(axes)) for name,axes in offers))
    withdrawn=frozenset(withdrawn)
    if (type(premise) is not Premise or premise not in admitted or len(roots)<2
            or len(roots)!=len(premise.arms) or len({f.scope for f in roots})!=len(roots)
            or tuple(f.scope for f in roots)!=tuple(a.scope for a in premise.arms)
            or any(type(a) is not Regime or a.record not in admitted for a in premise.arms)
            or len(premise.pools)<2 or any(type(p) is not PoolFamily or not p.name
                or len(p.correspondences)!=len(roots) or any(m not in admitted for m in p.correspondences)
                for p in premise.pools)
            or len({p.name for p in premise.pools})!=len(premise.pools)
            or set(studies)!={p.name for p in premise.pools}
            or not all((premise.correspondence,premise.same_bearers,premise.fixed_profiles,
                        premise.disjoint_membership,premise.product_family))
            or len(dict(premise.offices))!=len(premise.offices)
            or type(premise.profile_tick) is not int or type(minimum) is not int
            or not 1<=minimum<=len(demands)):
        raise Held('unadmitted matched staffing partition')
    records=tuple(a.record for a in premise.arms)
    first=roots[0]; cut=records[0].through
    if (premise.profile_tick>cut or any(r.through!=cut for r in records)
            or any(not paths or any(not p or any(k not in first.rules or first.rules[k].at<=cut
                   for k in p) for p in paths) for paths in demands.values())):
        raise Held('nonprospective inquiry or unmatched profile clock')
    validate_information(information,premise,cut,dict(premise.offices).values(),offers,admitted,robust_budget)
    if any(type(n) is not Notice or n not in admitted for n in premise.notices):
        raise Held('unadmitted office notice')
    controllers={v for f in roots for a in f.rules.values() for v in a.veto}
    if not withdrawn<=controllers: raise Held('unknown withdrawal controller')
    for f,a in zip(roots,premise.arms):
        if (f.prefix is not None or a.record.scope!=f.scope or f.rules.keys()!=first.rules.keys()
                or any(f.rules[k].parties!=first.rules[k].parties for k in first.rules)):
            raise Held('unbound matched material or bearer identity')
        if a.claims: validate_exposures(f,a.record,a.claims,admitted,history_budget)
    h=Horizon.resume(roots,dict(premise.offices),premise.notices,
                     correspondence=premise.correspondence,records=records,
                     admitted=admitted,budget=history_budget)
    material=h.assess(demands,withdrawn=withdrawn,budget=budget)
    root_index={f.scope:i for i,f in enumerate(roots)}
    history=tuple((f.scope,f.prefix,exposure_signature(
        premise.arms[root_index[f.prefix.record.scope]].claims,f.prefix.occurred)) for f in h.fields)
    blocks=tuple(Block(p.name,studies[p.name],tuple(zip(roots,p.correspondences)),tuple(
        (i,f,p.correspondences[root_index[f.prefix.record.scope]]) for i,f in enumerate(h.fields)))
        for p in premise.pools)
    choices={(i,k):v for i,row in enumerate(h.rows) for k,v in row.items()}
    conditions=list(h.solver.assertions())
    conditions.extend(z.Not(h.controls[v]) for v in withdrawn if v in h.controls)
    same={r:z.And(*(z.Or(*(z.And(*(row[k] for k in p)) for p in paths))
                    for row in h.rows)) for r,paths in demands.items()}
    conditions.append(z.AtLeast(*same.values(),minimum))
    def witness(counts,assignment,m):
        def true(t): return z.is_true(m.eval(t,model_completion=True))
        strategy=Strategy(frozenset(v for v,t in h.controls.items() if true(t)),tuple(
            tuple((k,f.rules[k].source) for k,t in row.items() if true(t))
            for f,row in zip(h.fields,h.rows)))
        return PolicyWitness(counts,assignment,tuple(r for r,t in same.items() if true(t)),
                             strategy,_instructions(h,strategy))
    result=solve(blocks,conditions,choices,offers=offers,budget=budget,cell_budget=cell_budget,on_possible=witness,robust_budget=robust_budget,information=information)
    return Result(premise,h.scope,material,history,result)
