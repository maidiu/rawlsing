from fractions import Fraction as F
from dataclasses import replace
from B111_DIRECT_ALLOCATION_WITNESSES import discover,verify,apply_allocation
from B105_PARTIAL_QUANTITATIVE_LAWS import assess
from B102_PROOF_WIRE import encode,decode
from test_B110_PARTIAL_ASSESSMENT_RECEIPTS import case
import pytest


def huge():
    a,k=case();f,names,_,b,axes=a;n=10**12
    return (f,names,[((0,0,0),1),((None,1,1),n)],b,axes),dict(left_n=n+1,right_n=2)


def test_trillion_unresolved_context_direct_contingency_without_enumeration(monkeypatch):
    a,k=huge();assert assess(*a,**k)['status']=='HELD'
    r=discover(*a,**k);c=r['receipt'];assert r['status']=='PARTIALLY_VERIFIED'
    assert dict(c.labels)=={'band0:inside':'CONTINGENT','band0:below':'HELD','band0:above':'HELD','band0:undefined':'CONTINGENT'}
    import B111_DIRECT_ALLOCATION_WITNESSES as m
    import B98_QUANTITATIVE_RIVALS as q
    import B105_PARTIAL_QUANTITATIVE_LAWS as p
    def fail(*a,**kw):raise AssertionError('enumeration/solver invoked')
    monkeypatch.setattr(m,'_corners',fail);monkeypatch.setattr(m,'classify',fail);monkeypatch.setattr(q,'query',fail);monkeypatch.setattr(p,'completions',fail)
    assert verify(decode(encode(c)),*a,**k)==c.labels
    assert verify(replace(c,labels=tuple((n,'IMPOSSIBLE' if s=='HELD' else s) for n,s in c.labels)),*a,**k) is None
    v=c.witnesses[0];assert verify(replace(c,witnesses=((v[0],v[1],v[1]),*c.witnesses[1:])),*a,**k) is None
    x=c.assignments[0];l,r=x;entries=l[0];bad=((*entries[0][:1],entries[0][1]+1),*entries[1:]);broken=((bad,*l[1:]),r)
    assert verify(replace(c,assignments=(broken,*c.assignments[1:])),*a,**k) is None


def test_exact_cell_conservation_split_and_observation_preservation():
    d={'C':(0,1),'X':(0,1),'Y':(0,1)};roles=tuple(d);src={(None,1,None):10**12}
    good=((((0,1,None),1),((1,1,None),10**12-1)),)
    assert sum(n for _,n in apply_allocation(src,good,roles,d,'Y',signature_cap=4))==10**12
    for bad in ((),((((0,0,None),10**12),),),((((0,1,0),10**12),),),((((True,1,None),10**12),),),((((0,1,None),1),),)):
        with pytest.raises(ValueError):apply_allocation(src,bad,roles,d,'Y',signature_cap=4)


def test_cap_and_premise_changes_hold_not_exclusion():
    a,k=huge();r=discover(*a,**k,corner_cap=1);assert r['status']=='HELD' and all(s=='HELD' for _,s in r['labels'])
    r=discover(*a,**k,signature_cap=1);assert r['status']=='HELD' and r['reason']=='SIGNATURE_CAP'
    c=discover(*a,**k)['receipt'];assert verify(c,*a,**k,pair_cap=1) is None
    f,names,x,y,axes=a;assert verify(c,f,names,x[::-1],y[::-1],axes,**k)==c.labels
    assert verify(c,f,('v0','v2'),x,y,axes,**k) is None
