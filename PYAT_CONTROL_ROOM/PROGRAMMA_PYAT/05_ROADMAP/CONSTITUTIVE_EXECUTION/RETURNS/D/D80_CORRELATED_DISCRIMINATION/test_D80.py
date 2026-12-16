"""Exact discriminator differential and independently expanded-world court."""
from itertools import product, combinations
from random import Random
from statistics import median
from time import perf_counter
from preimage import _discriminate as old
from patch import _discriminate as new
from hits import minimal_hits


def oracle(args,result):
    cubes,req,support,counts,qs,unknown=args
    worlds=[]
    for j,items in cubes:
        fixed=dict(items);free=tuple(k for k in unknown if k not in fixed)
        for bits in product((False,True),repeat=len(free)):
            d={**fixed,**dict(zip(free,bits))}
            outcome=tuple(support[j][i] and all(d[k] for k in r) for i,r in enumerate(req))
            answers=tuple(counts[j][k] if kind=='empirical' else d[k] for kind,k in qs)
            worlds.append((j,tuple(sorted(d.items())),outcome,answers))
    edges={frozenset(i for i,(a,b) in enumerate(zip(x[3],y[3])) if a!=b) for x,y in combinations(worlds,2) if x[2]!=y[2]}
    state,packages,witness=result
    if frozenset() in edges:
        assert state=='COMPLETE_NO_SUFFICIENT_CORRELATED_OFFER' and packages==()
        x,y=witness
        assert any(a[:2]==x and b[:2]==y and a[2]!=b[2] and a[3]==b[3] for a in worlds for b in worlds)
    else:
        assert state=='COMPLETE_BOUNDED_CORRELATED_INQUIRY' and witness is None
        expected=[]
        for size in range(len(qs)+1):
            for inds in combinations(range(len(qs)),size):
                p=frozenset(inds)
                if all(p&e for e in edges) and not any(q<=p for q in expected):expected.append(p)
        assert set(packages)==set(expected)


def fixture(seed):
    rng=Random(seed);u=tuple(('scope',str(i)) for i in range(seed%5));nl=1+seed%3
    qs=[('empirical',a) for a in ('A','B') if rng.randrange(2)]+[('access',k) for k in u if rng.randrange(2)]
    rng.shuffle(qs)
    req=tuple(tuple(rng.sample(u,rng.randrange(len(u)+1))) for _ in range(seed%5))
    sup=tuple(tuple(rng.choice((False,True)) for _ in req) for _ in range(nl))
    counts=tuple({k:rng.randrange(3) for k in ('A','B')} for _ in range(nl))
    cubes=tuple((rng.randrange(nl),tuple((k,rng.choice((False,True))) for k in u if rng.randrange(2))) for _ in range(1+seed%8))
    return cubes,req,sup,counts,tuple(qs),u


def main():
    n=0
    for seed in range(360):
        args=fixture(seed)
        for budget in (1,2,7,19,65,100000):
            for cap in (1,4,100):
                a=old(*args,budget,cap,minimal_hits);b=new(*args,budget,cap,minimal_hits)
                assert a==b,(seed,budget,cap,a,b);n+=1
        oracle(args,new(*args,100000,100,minimal_hits))
    print(f'{n} exact result/witness/budget comparisons; 360 exhaustive partial-world oracle comparisons')
    # All six grant questions offered. Every outcome is a monotone conjunction.
    # Each of the 64 partial assignments fixes the first six grants, leaving
    # the others free, so there are genuine unresolved-world distinctions.
    u=tuple(('s',str(i)) for i in range(8));qs=tuple(('access',k) for k in u)+(('empirical','A'),)
    cubes=tuple((j,tuple(zip(u[:6],bits))) for j in range(2) for bits in product((False,True),repeat=6))
    req=tuple((k,) for k in u)+tuple((u[i],u[i+1]) for i in range(4))
    sup=tuple((True,)*len(req) for _ in range(2));counts=({'A':0},{'A':1})
    args=(cubes,req,sup,counts,qs,u);times=[[],[]]
    for _ in range(3):
        for i,fn in enumerate((old,new)):
            start=perf_counter();r=fn(*args,1000000,10000,minimal_hits);times[i].append(perf_counter()-start)
            assert r==('COMPLETE_BOUNDED_CORRELATED_INQUIRY',(frozenset(range(8)),),None),r
    print(f'128 partial cubes / 12 outcome formulas / 9 questions, 3 trials median {median(times[0]):.6f} -> {median(times[1]):.6f}s')
    # Exact cap boundary for this same complete discrimination.
    lo,hi=0,1000000
    while hi-lo>1:
        mid=(lo+hi)//2
        if new(*args,mid,10000,minimal_hits)[0]=='UNSEARCHED_DISCRIMINATION':lo=mid
        else:hi=mid
    assert old(*args,hi,10000,minimal_hits)==new(*args,hi,10000,minimal_hits)==r
    assert old(*args,hi-1,10000,minimal_hits)==new(*args,hi-1,10000,minimal_hits)==('UNSEARCHED_DISCRIMINATION',None,None)
    print(f'exact logical completion boundary {hi}; one-below held in both')

if __name__=='__main__':main()
