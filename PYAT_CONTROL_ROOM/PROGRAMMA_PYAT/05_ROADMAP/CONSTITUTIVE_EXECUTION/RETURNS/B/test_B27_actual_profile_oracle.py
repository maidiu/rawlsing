"""Detached B27: independent finite enumeration vs exact MASTRA separation.
Generated count laws only. No retained Study, source acquisition or native install.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from C25_CONTRAST_PROFILE import Profile, Standard
from mastra.families import Basis, Bound, match, separate_each, Held, Inconsistent
import pytest

AXES=('G','Y','L')
CELLS=tuple(product((0,1),repeat=3))
PAIRS=tuple(combinations(AXES,2))

def projection(table, q):
    c=Counter()
    for row,n in table.items():
        c[tuple(row[AXES.index(k)] for k in q)]+=n
    return tuple(c.get(v,0) for v in product((0,1),repeat=len(q)))

def powerset(xs):
    return tuple(q for n in range(len(xs)+1) for q in combinations(xs,n))

def expected(laws, signs, offers, j):
    def sufficient(bundle):
        seen={}
        for law,label in zip(laws,signs):
            key=tuple(projection(law,q) for q in bundle)
            if key in seen and seen[key]!=label[j]: return False
            seen[key]=label[j]
        return True
    minima=[]
    for bundle in powerset(offers):
        if not any(set(x)<=set(bundle) for x in minima) and sufficient(bundle):
            minima.append(bundle)
    return tuple(minima)

def test_actual_profile_oracle():
    groups=defaultdict(list)
    for rows in combinations_with_replacement(CELLS,4):
        law=dict(Counter(rows))
        groups[tuple(projection(law,q) for q in PAIRS)].append(law)
    d=dict.fromkeys(AXES,(0,1)); b=Basis('generated','wave','counts','fixture',('four',4))
    tested=components=ambiguous=0
    # Every group with both position states observed and common stratum support.
    for margins,laws in groups.items():
        gl=margins[PAIRS.index(('G','L'))]
        counts=tuple((v,gl[v],gl[2+v]) for v in (0,1))
        common=tuple(v for v,o,i in counts if o and i)
        if not common: continue
        standards=(Standard('equal',tuple((v,F(1,len(common))) for v in common)),)
        p=Profile((('G',1),),1,counts,(),standards)
        signs=tuple((p.concrete(law),*p.concrete(law)) for law in laws)
        bounds=tuple(Bound(b,'generated pair',match(**dict(zip(q,v))),F(n,4),F(n,4))
                     for q,margin in zip(PAIRS,margins)
                     for v,n in zip(product((0,1),repeat=2),margin))
        offers=(*PAIRS,AXES)
        single=separate_each(d,b,bounds,AXES,p.decision_vector,offers)
        packages=separate_each(d,b,bounds,AXES,p.decision_vector,offers,package_budget=128)
        for j,(s,k) in enumerate(zip(single,packages)):
            minima=expected(laws,signs,offers,j)
            want=() if () in minima else next((q for q in offers if (q,) in minima),None)
            assert s.selected==want
            assert set(k.packages)==set(minima)
            assert (p.concrete(s.example),*p.concrete(s.example)) in signs
            if s.conflict:
                a,c=s.conflict
                assert (p.concrete(a),*p.concrete(a))[j]!=(p.concrete(c),*p.concrete(c))[j]
            components+=1
        tested+=1; ambiguous+=len(laws)>1
    assert tested>0 and ambiguous>0
    print('finite laws',sum(map(len,groups.values())),'groups',len(groups),'supported groups',tested,'ambiguous groups',ambiguous,'decision comparisons',components)

def test_budget_and_inconsistency_are_not_certificates():
    b=Basis('generated','wave','counts','fixture',('four',4)); d=dict.fromkeys(AXES,(0,1))
    p=Profile((('G',1),),1,((0,1,1),(1,1,1)),(),(Standard('equal',((0,F(1,2)),(1,F(1,2)))),))
    bounds=tuple(Bound(b,'generated pair',match(**dict(zip(q,v))),F(1,4),F(1,4)) for q in PAIRS for v in product((0,1),repeat=2))
    with pytest.raises(Held): separate_each(d,b,bounds,AXES,p.decision_vector,(AXES,),cell_budget=1)
    with pytest.raises(Held): separate_each(d,b,bounds,AXES,p.decision_vector,(AXES,),package_budget=1)
    with pytest.raises(Inconsistent): separate_each(d,b,(*bounds,Bound(b,'contradiction',match(G=1),F(0),F(0))),AXES,p.decision_vector,(AXES,))
