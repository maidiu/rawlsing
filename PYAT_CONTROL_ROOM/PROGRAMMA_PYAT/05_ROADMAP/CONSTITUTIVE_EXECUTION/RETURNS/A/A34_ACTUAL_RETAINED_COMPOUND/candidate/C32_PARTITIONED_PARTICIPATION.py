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
    robust: object = None


def reach(studies,field,premise,demands,*,minimum,admitted,offers=(),withdrawn=(),
          record=None,budget=128,cell_budget=65536,robust_budget=0):
    import z3 as z
    from mastra.families import Held
    from mastra.participation import _check, _validate_record
    from C33_BLOCK_LAW import Block,solve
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
    inner=z.Solver(); inner.set(timeout=10000)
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
    blocks=tuple(Block(p.name,studies[p.name],((field,p.correspondence),),
                       ((None,field,p.correspondence),)) for p in premise.pools)
    def witness(counts,assignment,m):
        return counts,tuple(k for k,v in choices.items() if z.is_true(m.eval(v))),assignment
    r=solve(blocks,material,choices,offers=offers,budget=budget,cell_budget=cell_budget,on_possible=witness,robust_budget=robust_budget)
    return Result(premise,r.focus,r.conclusion,(capacity,capacity),r.possible,r.excluded,
                  r.packages,r.counterexamples,r.cells,r.schedules,r.sources,robust=r.robust)
