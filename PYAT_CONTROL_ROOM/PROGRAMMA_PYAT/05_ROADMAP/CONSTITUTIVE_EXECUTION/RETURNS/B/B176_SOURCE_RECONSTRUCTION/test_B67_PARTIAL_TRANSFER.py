from fractions import Fraction as F
from itertools import product
from B66_FROZEN_TRANSFER import Frozen,Hypothesis
from B67_PARTIAL_TRANSFER import conditional,assess,KEYS
import pytest


def completions(d):
    rows=[k for k,n in d.items() for _ in range(n)]
    for states in product(*(tuple(product(*(range(2) if v is None else (v,) for v in k))) for k in rows)):
        t=tuple(states.count(k) for k in product(range(2),repeat=2))
        yield None if t[2]+t[3]==0 else F(t[3],t[2]+t[3]),t


def test_exact_enumeration_and_witnesses():
    for seq in product(KEYS,repeat=3):
        d={k:seq.count(k) for k in KEYS}; b=conditional(d); actual=tuple(completions(d)); rates=[v for v,t in actual if v is not None]
        assert b.may_be_undefined==any(v is None for v,t in actual)
        if rates:
            assert (b.lower.rate,b.upper.rate)==(min(rates),max(rates))
            assert (b.lower.rate,b.lower.table) in actual and (b.upper.rate,b.upper.table) in actual
        else: assert b.lower is b.upper is None


def frozen():
    h=Hypothesis((('A',1),),(('B',1),),('PARTITION',(('B',),),()),F(4,5),F(1,2),1,10,8,3,3)
    return Frozen('source','digest',(('A',(0,1)),('B',(0,1))),(h,))


def run(rows):
    return assess(frozen(),'target',rows,('a','b'),{a:(a.lower(),((0,0),(1,1))) for a in 'AB'},eligible_n=sum(n for _,n in rows))['results'][0]


def test_robust_and_unresolved_direction():
    r=run([((1,1),8),((1,0),2),((1,None),2)])
    assert r['status']=='ROBUST_REPLICATION' and r['bounds'].lower.rate==F(2,3)
    assert r['loss_difference'][1]<0
    r=run([((1,1),8),((1,0),2),((1,None),10)])
    assert r['status']=='UNRESOLVED_DIRECTION' and r['bounds'].lower.rate==F(2,5)
    r=run([((1,0),9),((1,1),1)]); assert r['status']=='ROBUST_REVERSAL'


def test_absent_and_possible_support():
    assert run([((0,None),10)])['status']=='NO_POSSIBLE_SUPPORT'
    assert run([((None,1),10)])['status']=='POSSIBLY_NO_SUPPORT'
    b=conditional({(None,1):10}); assert b.lower.rate==b.upper.rate==1 and b.may_be_undefined


def test_eligible_conservation_and_mapping_refusals():
    m={a:(a.lower(),((0,0),(1,1))) for a in 'AB'}
    with pytest.raises(ValueError,match='denominator'): assess(frozen(),'target',[((1,1),2)],('a','b'),m,eligible_n=3)
    with pytest.raises(ValueError,match='unmapped'): run([((1,2),1)])
    with pytest.raises(ValueError,match='integer/string'): run([((True,1),1)])
