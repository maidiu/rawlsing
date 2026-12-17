from fractions import Fraction as F
from itertools import product
from dataclasses import replace
from B110_PARTIAL_ASSESSMENT_RECEIPTS import certify_counts,verify
from B99_FROZEN_QUANTITATIVE_BANDS import Band
from B78_COMPOSITION_TRANSFER import Interval
from B102_PROOF_WIRE import encode,decode
from test_B105_PARTIAL_QUANTITATIVE_LAWS import fixture


def case():
    f=replace(fixture(),bands=(Band(((0,F(1)),),Interval(F(),F()),()),))
    a=[((0,0,0),1),((None,1,1),1)]; b=[((0,0,0),1),((0,1,1),1)]
    return (f,('v0','v1'),a,b,tuple('CXY')),dict(left_n=2,right_n=2)


def test_mixed_receipt_contingency_and_universal_exclusions(monkeypatch):
    a,k=case();r=certify_counts(*a,**k);c=r['receipt']
    assert r['status']=='VERIFIED' and len(c.cover)==len(c.witnesses)==2
    assert dict(c.labels)=={'band0:inside':'CONTINGENT','band0:below':'IMPOSSIBLE','band0:above':'IMPOSSIBLE','band0:undefined':'CONTINGENT'}
    import B98_QUANTITATIVE_RIVALS as m
    import B105_PARTIAL_QUANTITATIVE_LAWS as b
    def fail(*a,**kw):raise AssertionError('solver/search invoked')
    monkeypatch.setattr(m,'query',fail);monkeypatch.setattr(m,'prove_box',fail);monkeypatch.setattr(b,'classify',fail)
    assert verify(decode(encode(c)),*a,**k)==c.labels
    assert verify(replace(c,cover=c.cover[:-1]),*a,**k) is None
    assert verify(replace(c,cover=(c.cover[0],c.cover[0])),*a,**k) is None
    w=c.witnesses[0];assert verify(replace(c,witnesses=((w[0],w[1],w[1]),*c.witnesses[1:])),*a,**k) is None
    assert verify(replace(c,witnesses=((w[0],(999,()),w[2]),*c.witnesses[1:])),*a,**k) is None


def test_receipt_binds_rows_and_premises_and_order_invariant():
    a,k=case();c=certify_counts(*a,**k)['receipt'];f,names,x,y,axes=a
    assert verify(c,f,names,x[::-1],y[::-1],axes,**k)==c.labels
    assert verify(c,f,names,x,[((0,0,1),1),y[1]],axes,**k) is None
    assert verify(c,f,('v0','v2'),x,y,axes,**k) is None
    assert verify(c,*a,**k,allocation_options={'pair_cap':1}) is None
    assert verify(c,*a,**k,proof_options={'query_cap':1}) is None
    assert certify_counts(*a,**k,allocation_options={'pair_cap':1})['status']=='HELD'


def test_partial_receipt_does_not_convert_holds_into_exclusions():
    a,k=case()
    found=[]
    for budget in range(1,30):
        opt=dict(proof_options={'query_cap':budget});r=certify_counts(*a,**k,**opt)
        if r['status']=='PARTIALLY_VERIFIED':
            c=r['receipt'];assert verify(c,*a,**k,**opt)==c.labels
            assert any(s=='HELD' for _,s in c.labels) and any(s!='HELD' for _,s in c.labels)
            bad=replace(c,labels=tuple((n,'IMPOSSIBLE' if s=='HELD' else s) for n,s in c.labels))
            assert verify(bad,*a,**k,**opt) is None;found.append(budget)
    assert found
