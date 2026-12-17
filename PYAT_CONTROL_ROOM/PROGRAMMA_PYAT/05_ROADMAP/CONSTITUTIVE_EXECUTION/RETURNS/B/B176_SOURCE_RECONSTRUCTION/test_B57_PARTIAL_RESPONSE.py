from fractions import Fraction as F
from itertools import product, combinations_with_replacement
import pytest
from B57_PARTIAL_RESPONSE import KEYS,FULL,pair_bounds,contextual,_rd


def brute(counts):
    options=[]
    for (a,b),n in counts.items():
        choices=tuple((x,y) for x,y in FULL if a in (None,x) and b in (None,y))
        options.extend([choices]*n)
    tables=set()
    for r in product(*options): tables.add(tuple(r.count(k) for k in FULL))
    return tables


def test_exhaustive_small_partial_frames_both_directions():
    checked=0
    for n in range(5):
        for seq in combinations_with_replacement(range(9),n):
            d={k:seq.count(i) for i,k in enumerate(KEYS)}; laws=brute(d)
            for direction in ('forward','reverse'):
                orient=lambda t:t if direction=='forward' else (t[0],t[2],t[1],t[3])
                vals=[_rd(orient(t)) for t in laws]; defined=[v for v in vals if v is not None]
                b=pair_bounds(d,direction=direction,eligible_n=n)
                assert b.may_be_undefined==(None in vals)
                if defined:
                    assert (b.lower.value,b.upper.value)==(min(defined),max(defined))
                    for e in (b.lower,b.upper): assert e.table in laws and _rd(orient(e.table))==e.value
                else: assert b.lower is b.upper is None
                checked+=1
    assert checked==1430


def test_complete_case_positive_can_fail_under_missing_eligible():
    d={(0,0):8,(0,1):2,(1,0):2,(1,1):8,(0,None):20,(1,None):20}
    b=pair_bounds(d,eligible_n=60)
    assert b.observed==F(3,5) and b.lower.value==F(-7,15) and b.upper.value==F(13,15)
    assert b.sign=='UNRESOLVED_SIGN' and b.full_n==20


def test_huge_counts_without_person_expansion():
    b=pair_bounds({(0,1):1,(1,0):1,(None,None):10**12})
    assert b.upper.table==(5*10**11,1,1,5*10**11) and b.upper.value==1-F(2,5*10**11+1)
    assert b.lower.value==-1 and not b.may_be_undefined


def test_context_robust_reversal_and_undefined():
    d0={(0,0):8,(0,1):1,(1,0):1}; d1={(0,1):1,(1,0):1,(1,1):8}
    f,r=contextual((((0,),d0),((1,),d1)))
    assert f['robust_pooled_reversal'] and r['robust_pooled_reversal']
    assert f['factorial'][0][0]==f['factorial'][1][0]==0
    f,_=contextual((((0,),d0),((1,),{(None,None):10})))
    assert f['factorial'][2] and not f['robust_pooled_reversal']
    f,_=contextual((((0,),d0),((1,),{})))
    assert f['factorial'] is None


def test_denials():
    with pytest.raises(ValueError,match='denominator'): pair_bounds({(0,0):1},eligible_n=2)
    with pytest.raises(ValueError,match='invalid'): pair_bounds({(0,0):True})
    with pytest.raises(ValueError,match='invalid'): pair_bounds({(0,2):1})
    with pytest.raises(ValueError,match='full binary'): contextual((((1,),{(0,0):1}),))
    with pytest.raises(ValueError,match='budget'): contextual((((0,),{(0,0):1}),),max_cells=9)


def test_actual_retained_complete_case_equivalence(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire
    from mastra.test_cycle import study
    from B52_RELATION_DISCOVERY import discover_study
    from B57_PARTIAL_RESPONSE import complete_study
    e=acquire(tmp_path,'ALIGNED'); s=study(e); p=s.learn('XWYZ'); e['path'].unlink()
    a=discover_study(s,p.axes,budget=100,max_order=2)['atlas']
    rel=next(r for r in a.relations if r.pair==('Y','Z') and r.context==('X','W'))
    b=complete_study(s,p.axes,('Y','Z'),('X','W'))
    assert b['receipt']==p.receipt.ref and s.calls==0
    assert tuple(x['factorial'][0][0] for x in b['result'])==rel.interaction
