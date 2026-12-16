from fractions import Fraction as F
from dataclasses import replace
from itertools import product
from B106_PARTIAL_QUANTITATIVE_POLICY import policy,certify,verify
from B102_PROOF_WIRE import encode,decode
from B99_FROZEN_QUANTITATIVE_BANDS import Band
from B78_COMPOSITION_TRANSFER import Interval
from test_B105_PARTIAL_QUANTITATIVE_LAWS import fixture
from test_B106_PARTIAL_QUANTITATIVE_POLICY import args


def huge():
    f=replace(fixture(),bands=(Band(((0,F(1)),),Interval(F(1),F(1)),()),))
    N=10**12;a=[((0,0,0),1),((0,1,0),1),((None,0,0),N)];b=[((0,0,0),1),((0,1,1),1),((None,1,1),N)]
    return (f,('v0','v1'),a,b,tuple('CXY')),dict(left_n=N+2,right_n=N+2,field_costs={x:F(1) for x in 'CXY'},sizes=(1,),max_order=1,depth=0)


def test_relevant_trillion_zero_cost_without_any_allocation_or_solver(monkeypatch):
    a,k=huge();assert policy(*a,**k,completion_mode='QUOTIENT')['root']['status']=='HELD'
    import B115_HYBRID_QUANTITATIVE_COURT as h
    import B98_QUANTITATIVE_RIVALS as q
    def fail(*a,**kw):raise AssertionError('unnecessary search')
    monkeypatch.setattr(h,'quotient',fail);monkeypatch.setattr(q,'query',fail)
    k['completion_mode']='HYBRID';p=policy(*a,**k);assert p['root']['status']=='STOP' and p['root']['worst_cost']==0
    c=certify(p,*a,**k)['certificate'];assert c.proof[2] is None and verify(decode(encode(c)),*a,**k)
    assert not verify(replace(c,proof=(c.proof[0],c.proof[1][:-1],None)),*a,**k)
    assert not verify(c,*a,**{**k,'proof_options':{'work_cap':1}})


def test_mixed_exact_and_analytic_leaf_and_adaptive_measurement(monkeypatch):
    a,k=args(False);k['completion_mode']='HYBRID';p=policy(*a,**k);assert p['root']['guaranteed'] and p['root']['worst_cost']==1
    c=certify(p,*a,**k)['certificate'];assert verify(c,*a,**k)
    assert not policy(*a,**{**k,'minimum_fraction':F()})['root']['guaranteed']
    # Robust sign of high-order contrast requires exact coupled assessment.
    f=replace(fixture(),bands=(Band(((0,F(1)),(1,F(-1))),Interval(F(-4),F(1,2)),()),))
    x=[((c,x,0),1) for c,x in product(range(2),repeat=2)]+[((None,0,None),1)]
    y=[((c,x,x^c),1) for c,x in product(range(2),repeat=2)]+[((None,0,None),1)]
    a=(f,('v0','v1'),x,y,tuple('CXY'));k.update(left_n=5,right_n=5,depth=0,completion_mode='HYBRID');p=policy(*a,**k);assert p['root']['status']=='STOP'
    assert tuple(s for _,s in p['root']['assessment']['analytic']['labels'])==('HELD','IMPOSSIBLE','HELD','IMPOSSIBLE')
    assert tuple(s for _,s in p['root']['classification'])==('IMPOSSIBLE','IMPOSSIBLE','NECESSARY','IMPOSSIBLE')
    c=certify(p,*a,**k)['certificate'];assert verify(c,*a,**k)
    import B115_HYBRID_QUANTITATIVE_COURT as h
    import B98_QUANTITATIVE_RIVALS as q
    def fail(*a,**kw):raise AssertionError('feasibility search')
    monkeypatch.setattr(h,'assess_pairs',fail);monkeypatch.setattr(q,'query',fail)
    assert verify(decode(encode(c)),*a,**k)
    assert c.proof[2] is not None and not verify(replace(c,proof=(c.proof[0],c.proof[1],None)),*a,**k)


def test_constructive_contingency_survives_exact_cover_cap():
    a,k=args(False);k.update(depth=0,completion_mode='HYBRID',allocation_options={'allocation_cap':1})
    q=policy(*a,**k)['root'];assert not q['guaranteed'];assert dict(q['classification'])['band0:inside']=='CONTINGENT'
    assert q['assessment']['direct']['receipt'] is not None
    assert q['assessment']['queries']<=4096
