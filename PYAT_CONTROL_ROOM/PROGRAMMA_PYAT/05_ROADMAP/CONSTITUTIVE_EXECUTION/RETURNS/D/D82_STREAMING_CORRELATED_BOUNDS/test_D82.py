"""Streaming monotone bounds: exact differential, exhaustive completion, cost."""
from itertools import product
from random import Random
from statistics import median
from time import perf_counter
import C105_pre as old
import C105_post as new


def oracle(cubes,requirements,supported,groups,unknown):
    worlds=[]
    for j,items in cubes:
        d=dict(items);free=tuple(k for k in unknown if k not in d)
        for bits in product((False,True),repeat=len(free)):
            vals={**d,**dict(zip(free,bits))}
            worlds.append(tuple(supported[j][i] and all(vals[k] for k in req) for i,req in enumerate(requirements)))
    bounds=tuple((all(r[i] for r in worlds),any(r[i] for r in worlds)) for i in range(len(requirements)))
    qb=tuple((all(any(r[i] for i in g) for r in worlds),any(any(r[i] for i in g) for r in worlds)) for g in groups)
    return bounds,qb


def main():
    for seed in range(600):
        rng=Random(seed);u=tuple(('s',i) for i in range(seed%7));nl=1+seed%4
        req=tuple(tuple(rng.choices(u,k=rng.randrange(5))) if u else () for _ in range(seed%13))
        support=tuple(tuple(rng.choice((False,True)) for _ in req) for _ in range(nl))
        groups=tuple(tuple(rng.choices(range(len(req)),k=rng.randrange(6))) if req else () for _ in range(seed%9))
        cubes=tuple((rng.randrange(nl),tuple((k,rng.choice((False,True))) for k in u if rng.randrange(2))) for _ in range(seed%11))
        args=(cubes,req,support,groups)
        assert old._signature(*args)==new._signature(*args)==oracle(*args,u),seed
    # The individual outcomes are uncertain while their disjunction is certain.
    k=('s',0);args=(((0,((k,True),)),(1,())),((k,),()),((True,False),(False,True)),((0,1),))
    assert old._signature(*args)==new._signature(*args)==(((False,True),(False,True)),((True,True),))
    print('600 exact differential/exhaustive completion comparisons; disjunctive certainty across laws preserved')
    rng=Random(82);u=tuple(('s',i) for i in range(24));patterns=tuple(tuple(rng.sample(u,i%5)) for i in range(48));req=patterns*12
    support=tuple(tuple(bool(rng.randrange(2)) for _ in req) for _ in range(64));groups=tuple(tuple(rng.sample(range(len(req)),48)) for _ in range(128))
    cubes=tuple((i%64,tuple((k,rng.choice((False,True))) for k in u if rng.randrange(3))) for i in range(512))
    args=(cubes,req,support,groups);times=[[],[]]
    for _ in range(3):
        for i,fn in enumerate((old._signature,new._signature)):
            t=perf_counter();res=fn(*args);times[i].append(perf_counter()-t)
            if not i:expected=res
            else:assert res==expected
    print(f'512 cubes / 576 outcomes / 128 disjunctions, 3 trials median {median(times[0]):.6f} -> {median(times[1]):.6f}s')

if __name__=='__main__':main()
