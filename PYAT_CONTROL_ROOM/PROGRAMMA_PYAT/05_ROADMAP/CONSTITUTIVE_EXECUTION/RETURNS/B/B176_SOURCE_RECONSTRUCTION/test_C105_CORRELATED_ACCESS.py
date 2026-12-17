from itertools import combinations,product
from random import Random
from mastra.field import minimal_hits
from C105_CORRELATED_ACCESS import _join,_signature,_discriminate


def oracle(cubes,req,supported,counts,questions,unknown,groups):
    worlds=[]
    for law,items in cubes:
        for bits in product((False,True),repeat=len(unknown)):
            d=dict(zip(unknown,bits))
            if any(d[k]!=v for k,v in items):continue
            out=tuple(supported[law][i] and all(d[k] for k in r) for i,r in enumerate(req))
            answers=tuple(counts[law][k] if kind=='empirical' else d[k] for kind,k in questions)
            worlds.append((out,answers))
    def bounds(rows):return tuple((all(col),any(col)) for col in zip(*rows))
    bounds1=bounds([o for o,_ in worlds]);bounds2=bounds([tuple(any(o[k] for k in g) for g in groups) for o,_ in worlds])
    packages=[]
    for n in range(len(questions)+1):
        for p in combinations(range(len(questions)),n):
            if any(s<=set(p) for s in packages):continue
            if all(a==b or any(x[k]!=y[k] for k in p) for (a,x),(b,y) in combinations(worlds,2)):
                packages.append(frozenset(p))
    return (bounds1,bounds2),set(packages)


def test_correlated_grants_guarantee_disjunction_not_individual_outcomes():
    unknown=('a','b','unrelated');counts=({'AB':0},{'AB':1});req=(('a',),('b',),('unrelated',))
    support=((True,True,True),(True,True,True));groups=((0,1),(2,))
    relation=((),('a','b'),(((),(True,False)),((),(False,True))))
    cubes=_join((0,1),(relation,),{},counts,100)
    assert len(cubes)==4 and all(len(c)==2 for _,c in cubes)
    assert _signature(cubes,req,support,groups)==(((False,True),)*3,((True,True),(False,True)))
    questions=(('empirical','AB'),('access','a'),('access','b'),('access','unrelated'))
    result=_discriminate(cubes,req,support,counts,questions,unknown,1000,100,minimal_hits)
    assert set(result[1])=={frozenset((1,3)),frozenset((2,3))}
    assert _join((0,1),(relation,),{'a':True,'b':True},counts,100)==()
    assert _join((0,1),(relation,),{},counts,1) is None
    assert _discriminate(cubes,req,support,counts,questions,unknown,1,100,minimal_hits)[1] is None


def test_empirical_access_correlation_and_exact_join():
    counts=({'AB':0},{'AB':1});unknown=('a','b','c')
    rel1=(('AB',),('a',),(((0,),(False,)),((1,),(True,))))
    rel2=((),('a','b'),(((),(False,True)),((),(True,False))))
    cubes=_join((0,1),(rel1,rel2),{},counts,100)
    assert {(j,frozenset(x)) for j,x in cubes}=={(0,frozenset((('a',False),('b',True)))),(1,frozenset((('a',True),('b',False))))}
    assert {j for j,_ in _join((0,1),(rel1,rel2),{'b':True},counts,100)}=={0}
    req=(('a',),('b',));supported=((True,True),(True,True));groups=((0,1),)
    qs=(('empirical','AB'),('access','a'),('access','b'))
    state,packages,_=_discriminate(cubes,req,supported,counts,qs,unknown,1000,100,minimal_hits)
    assert set(packages)=={frozenset((0,)),frozenset((1,)),frozenset((2,))}
    assert _signature(cubes,req,supported,groups)[1]==((True,True),)


def test_factored_discrimination_matches_exhaustive_oracle():
    rng=Random(105);unknown=('a','b','c');counts=({'A':0,'AB':1},{'A':0,'AB':2})
    full=(('empirical','A'),('empirical','AB'),*(('access',k) for k in unknown));groups=((0,1),(1,2))
    for trial in range(40):
        req=tuple(tuple(k for k in unknown if rng.randrange(2)) for _ in range(3))
        supported=tuple(tuple(bool(rng.randrange(2)) for _ in req) for _ in counts)
        cubes=tuple((j,tuple((k,bool(rng.randrange(2))) for k in unknown if rng.randrange(2))) for j in range(2) for _ in range(2))
        for n in range(len(full)+1):
            for qs in combinations(full,n):
                bounds,expected=oracle(cubes,req,supported,counts,qs,unknown,groups)
                assert _signature(cubes,req,supported,groups)==bounds
                state,packages,witness=_discriminate(cubes,req,supported,counts,qs,unknown,10000,100,minimal_hits)
                assert set(packages)==expected
                if not expected:
                    assert witness and state=='COMPLETE_NO_SUFFICIENT_CORRELATED_OFFER'
                    (j,a),(k,b)=witness;a=dict(a);b=dict(b)
                    assert all((counts[j][v]==counts[k][v] if kind=='empirical' else a[v]==b[v]) for kind,v in qs)
                    assert tuple(supported[j][i] and all(a[v] for v in r) for i,r in enumerate(req))!=tuple(supported[k][i] and all(b[v] for v in r) for i,r in enumerate(req))
