from fractions import Fraction as F
from itertools import product
from dataclasses import replace
from B106_PARTIAL_QUANTITATIVE_POLICY import policy,certify,verify
from B99_FROZEN_QUANTITATIVE_BANDS import Band
from B78_COMPOSITION_TRANSFER import Interval
from B102_PROOF_WIRE import encode,decode
from test_B112_QUANTITATIVE_SCOPE_QUOTIENT import irrelevant_grammar
import pytest


def huge():
    f=irrelevant_grammar();N=10**12;axes=tuple('CZXY');a=[((c,None,x,0),N) for c,x in product(range(2),repeat=2)];b=[((c,None,x,x^c),N) for c,x in product(range(2),repeat=2)]
    return (f,('v0','v1'),a,b,axes),dict(left_n=4*N,right_n=4*N,field_costs={a:F(1) for a in axes},sizes=(1,),max_order=1,depth=0)


def test_quotient_policy_proves_zero_cost_with_trillion_irrelevant_cases(monkeypatch):
    a,k=huge();assert policy(*a,**k)['root']['status']=='HELD'
    q=policy(*a,**k,completion_mode='QUOTIENT');assert q['root']['status']=='STOP' and q['root']['worst_cost']==0
    c=certify(q,*a,**k,completion_mode='QUOTIENT')['certificate'];assert len(c.proof[2])==1
    import B106_PARTIAL_QUANTITATIVE_POLICY as o
    import B98_QUANTITATIVE_RIVALS as m
    import B105_PARTIAL_QUANTITATIVE_LAWS as b
    def fail(*a,**kw):raise AssertionError('raw enumeration or search invoked')
    monkeypatch.setattr(o,'_search',fail);monkeypatch.setattr(o,'completions',fail);monkeypatch.setattr(m,'query',fail);monkeypatch.setattr(b,'classify',fail)
    assert verify(decode(encode(c)),*a,**k,completion_mode='QUOTIENT')
    assert not verify(c,*a,**k)
    t,l,cover=c.proof;assert not verify(replace(c,proof=(t,l,())),*a,**k,completion_mode='QUOTIENT')


def test_policy_measures_relevant_context_not_irrelevant_field():
    f=replace(irrelevant_grammar(),bands=(Band(((0,F(1)),),Interval(F(),F()),()),));axes=tuple('CZXY')
    a=[((0,None,0,0),1),((None,None,1,1),1)];b=[((0,None,0,0),1),((0,None,1,1),1)]
    args=(f,('v0','v1'),a,b,axes);k=dict(left_n=2,right_n=2,field_costs={a:F(1) for a in axes},sizes=(1,),max_order=1,depth=1,completion_mode='QUOTIENT')
    q=policy(*args,**k)['root'];assert q['guaranteed'] and q['selected']['scoped'].offer.fields==('C',) and q['worst_cost']==1
    c=certify(dict(root=q),*args,**k)['certificate'];assert verify(c,*args,**k)
    assert not policy(*args,**k,minimum_fraction=F())['root']['guaranteed']


def test_quotient_relevant_allocation_hold_and_mode_binding():
    a,k=huge();f,names,x,y,axes=a;N=10**12;x=[((None,None,0,0),N),*x[1:]]
    r=policy(f,names,x,y,axes,**k,completion_mode='QUOTIENT')['root'];assert r['status']=='HELD' and not r['exhaustive']
    with pytest.raises(ValueError,match='completion mode'):policy(*a,**k,completion_mode='OTHER')
    q=policy(*a,**k,completion_mode='QUOTIENT');c=certify(q,*a,**k,completion_mode='QUOTIENT')['certificate']
    assert not verify(c,*a,**k,completion_mode='QUOTIENT',allocation_options={'signature_cap':1})
