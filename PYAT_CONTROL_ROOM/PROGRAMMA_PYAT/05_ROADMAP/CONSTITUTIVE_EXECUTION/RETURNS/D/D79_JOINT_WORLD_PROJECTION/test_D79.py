"""Exact C110 projection comparison, independent exhaustive world oracle."""
from itertools import product, combinations
from types import SimpleNamespace as N
from random import Random
from time import perf_counter
from statistics import median
import preimage as old
import candidate as new


def reading(views, laws, worlds):
    return N(conditional=N(views=views,laws=laws),cubes=tuple(worlds))


def law(j, width=1):
    return N(focus_counts=tuple(((k,),j+k) for k in range(width)),offer_counts=())


def checked(a,b,m,contract,expected=None):
    results=[]
    for mod in (old,new):
        try:results.append(('ok',mod._projected_cubes(a,b,m,allow_law_contraction=contract)))
        except mod.JointHold as e:results.append(('held',str(e)))
    assert results[0]==results[1],results
    if expected is not None:assert results[0]==('ok',expected),results
    return results[0]


def oracle_court():
    s,t=('s',),('t',); x,y=('x',),('y',)
    keys=((s,'a'),(s,'b'),(t,'a'))
    views=((s,(),('a','b')),(t,(),('a',)))
    laws=tuple(law(j) for j in range(3)); n=0
    rng=Random(79)
    for decisions in product((None,False,True),repeat=3):
        known={k:b for k,b in zip(keys,decisions) if b is not None}
        free=tuple(k for k in keys if k not in known)
        mapping={sc:(dest,{k:b for (ss,k),b in known.items() if ss==sc}) for sc,dest in ((s,x),(t,y))}
        rename={k:(mapping[k[0]][0],k[1]) for k in free}
        v=tuple((dest,(),tuple(k[1] for k in free if k[0]==sc)) for sc,dest in ((s,x),(t,y)))
        raw=[]; world_set=set()
        for j in range(3):
            for bits in product((False,True),repeat=len(free)):
                d={**known,**dict(zip(free,bits))}
                # A coupled cross-scope constraint; distinct law identities.
                if d[keys[0]] and not d[keys[2]]:continue
                if j==1 and d[keys[1]] and not d[keys[0]]:continue
                items=tuple(d.items());raw.append((j,items));world_set.add((j,frozenset(items)))
        a=reading(views,laws,raw+raw[:1])
        for size in range(1,4):
            for subset in combinations(range(3),size):
                order=list(subset);rng.shuffle(order)
                projected={(j,frozenset((rename[k],b) for k,b in items if k in rename)) for j,items in world_set if j in subset}
                rs=[(order.index(j),tuple(reversed(tuple(items)))) for j,items in projected];rng.shuffle(rs)
                b=reading(v,tuple(laws[j] for j in order),rs+rs[:1])
                expected=(len(world_set),len(projected),len(projected))
                checked(a,b,mapping,True,expected);n+=1
                if size==3:checked(a,b,mapping,False,expected);n+=1
                else:assert checked(a,b,mapping,False)[0]=='held';n+=1
    print(f'{n} exhaustive law-subset/resolution comparisons; exact correlated-world oracle; duplicate and reordered row parity')


def adverse():
    s,t=('s',),('t',);x,y=('x',),('y',)
    k=(s,'a'); h=(t,'a'); q=(y,'a')
    a=reading(((s,(),('a',)),(t,(),('a',))),tuple(law(j) for j in range(2)),((0,((k,True),(h,False))),(1,((k,True),(h,True)))))
    b=reading(((x,(),()),(y,(),('a',))),(law(1),),((0,((q,True),)),))
    m={s:(x,{'a':True}),t:(y,{})}
    checked(a,b,m,True,(2,1,1))
    def with_cubes(r,rows):return N(conditional=r.conditional,cubes=rows)
    def with_laws(r,ls):return N(conditional=N(views=r.conditional.views,laws=ls),cubes=r.cubes)
    def with_views(r,vs):return N(conditional=N(views=vs,laws=r.conditional.laws),cubes=r.cubes)
    cases=[(a,b,{s:(x,{'a':True})}), (a,b,{s:(x,{'a':True}),t:(x,{})}),
           (a,b,{s:(x,{'a':1}),t:(y,{})}), (a,b,{s:(x,{'z':True}),t:(y,{})}),
           (a,with_views(b,((y,(),('a','a')),)),m), (a,with_views(b,()),m),
           (with_laws(a,(law(0),law(0))),b,m), (a,with_laws(b,(law(2),)),m),
           (a,with_cubes(b,((True,((q,True),)),)),m), (a,with_cubes(b,((2,((q,True),)),)),m),
           (a,with_cubes(b,((0,((q,1),)),)),m), (a,with_cubes(b,((0,((q,True),(q,True))),)),m),
           (a,with_cubes(b,((0,()),)),m), (a,with_cubes(b,()),m),
           (a,with_cubes(b,((0,((q,False),)),)),m),
           # Contradiction in a law excluded by the successor must still refuse.
           (with_cubes(a,((0,((k,False),(h,False))),a.cubes[1])),b,m)]
    for a1,b1,m1 in cases:assert checked(a1,b1,m1,True)[0]=='held'
    # No unresolved grants, empty cube family and complete settlement.
    a0=reading((),(law(0),),((0,()),));b0=reading((),(law(0),),((0,()),))
    checked(a0,b0,{},False,(1,1,1));checked(with_cubes(a0,()),with_cubes(b0,()),{},False,(0,0,0))
    print(f'{len(cases)} malformed or contradictory cases refused; empty vocabulary and empty world parity')


def bench():
    s,t=('s',),('t',); x,y=('x',),('y',)
    keys=tuple((s,str(j)) for j in range(7))+tuple((t,str(j)) for j in range(6))
    known={keys[0]:True,keys[7]:False};free=tuple(k for k in keys if k not in known)
    m={s:(x,{'0':True}),t:(y,{'0':False})};rename={k:(m[k[0]][0],k[1]) for k in free}
    views=((s,(),tuple(str(j) for j in range(7))),(t,(),tuple(str(j) for j in range(6))))
    v=((x,(),tuple(str(j) for j in range(1,7))),(y,(),tuple(str(j) for j in range(1,6))))
    laws=tuple(law(j,512) for j in range(32)); order=tuple(reversed(range(0,32,2))); rank={j:i for i,j in enumerate(order)}
    raw=[];after=[]
    for j in range(32):
        for bits in product((False,True),repeat=8):
            d={**known,**dict(zip(free,(*bits,False,True,False)))}
            raw.append((j,tuple(d.items())))
            if j in rank:after.append((rank[j],tuple((rename[k],d[k]) for k in free)))
    a=reading(views,laws,raw);b=reading(v,tuple(laws[j] for j in order),after)
    times=[[],[]]
    for _ in range(3):
        for i,mod in enumerate((old,new)):
            start=perf_counter();res=mod._projected_cubes(a,b,m,allow_law_contraction=True);times[i].append(perf_counter()-start)
            assert res==(8192,4096,4096)
    print(f'32 prior / 16 surviving laws, 512 cells/law, 8192 prior / 4096 successor worlds; 3 trials median {median(times[0]):.6f} -> {median(times[1]):.6f}s')

if __name__=='__main__':
    oracle_court();adverse();bench()
