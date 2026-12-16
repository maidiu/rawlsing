from dataclasses import replace
from fractions import Fraction as F
from itertools import product
import pytest
from B106_PARTIAL_QUANTITATIVE_POLICY import policy,certify,verify
from B100_QUANTITATIVE_INQUIRY import policy as fixed
from B99_FROZEN_QUANTITATIVE_BANDS import Band
from B78_COMPOSITION_TRANSFER import Interval
from B102_PROOF_WIRE import encode,decode
from test_B105_PARTIAL_QUANTITATIVE_LAWS import fixture


def args(robust=True):
    f=fixture()
    if robust:
        a=[((c,x,0),1) for c,x in product(range(2),repeat=2)]+[((None,None,0),1)]
        b=[((c,x,x^c),1) for c,x in product(range(2),repeat=2)]
    else:
        f=replace(f,bands=(Band(((0,F(1)),),Interval(F(),F()),()),))
        a=[((0,0,0),1),((None,1,1),1)]; b=[((0,0,0),1),((0,1,1),1)]
    return (f,('v0','v1'),a,b,tuple('CXY')),dict(left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),field_costs={a:F(1) for a in 'CXY'},sizes=(1,),max_order=1,depth=1)


def test_robust_zero_cost_stop_with_unresolved_context_and_exposure(monkeypatch):
    a,k=args(); k['depth']=0; assert fixed(*a,**k)['root']['status']=='HELD'
    p=policy(*a,**k); q=p['root']; assert q['status']=='STOP' and q['assessment']['pairs']==4 and q['best_cost']==q['worst_cost']==0
    c=certify(p,*a,**k)['certificate']; t,l,v=c.proof; assert len(v)==4
    import B98_QUANTITATIVE_RIVALS as m
    import B105_PARTIAL_QUANTITATIVE_LAWS as b
    import B106_PARTIAL_QUANTITATIVE_POLICY as o
    def fail(*a,**kw): raise AssertionError('search invoked')
    monkeypatch.setattr(m,'query',fail); monkeypatch.setattr(m,'prove_box',fail); monkeypatch.setattr(b,'classify',fail); monkeypatch.setattr(o,'_search',fail)
    assert verify(decode(encode(c)),*a,**k)
    assert not verify(replace(c,proof=(t,l,v[:-1])),*a,**k)
    assert not verify(replace(c,proof=(t,l,(v[0],v[0],*v[2:]))),*a,**k)
    assert not verify(c,*a,**k,allocation_options={'pair_cap':3})


def test_context_measurement_resolves_defined_and_undefined():
    a,k=args(False); p=policy(*a,**k); q=p['root']
    assert q['guaranteed'] and q['selected']['scoped'].offer.fields==('C',) and q['worst_cost']==1
    c=certify(p,*a,**k)['certificate']; assert verify(c,*a,**k)
    t,o,bs=c.proof; assert not verify(replace(c,proof=(t,o,bs[:-1])),*a,**k)
    d=policy(*a,**k,minimum_fraction=F(0)); assert not d['root']['guaranteed']
    with pytest.raises(ValueError,match='no selected guarantee'): certify(d,*a,**k,minimum_fraction=F(0))


def test_global_query_cap_and_forged_proof_hold():
    a,k=args(); k['depth']=0; p=policy(*a,**k); c=certify(p,*a,**k)['certificate']; t,l,v=c.proof
    z=v[0]; assert not verify(replace(c,proof=(t,l,(replace(z,proofs=z.proofs[:-1]),*v[1:]))),*a,**k)
    q=policy(*a,**k,proof_options={'query_cap':1})['root']; assert q['status']=='HELD' and not q['exhaustive']
    assert not verify(c,*a,**k,proof_options={'query_cap':1})
