from dataclasses import replace
from itertools import product
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C74_INTERPENETRATION import compose
from C89_JOINT_HISTORY_DISCOVERY import Feature,Evidence,Search,prepare,receive
from test_C88_JOINT_LINEAGE import joint


def fixture():
    j,ad,_=joint()
    fs=tuple(Feature(n,'co-lineage',(1,2,'practices','care','assist'),'independent explicit relation mapping') for n in ('A','B'))
    e=Evidence('joint-link',fs,((0,0),(1,1)),'dated independent co-continuation evidence','joint support only')
    s=Search(j.components,(e,),'explicit finite conjunction across fields')
    return j,(*ad,*fs,e,s),s


def test_inverse_join_exact_and_live_admission():
    j,ad,s=fixture();p=prepare(s,admitted=ad)
    assert p.state=='COMPLETE_BOUNDED_JOINT_SUPPORT' and p.rows==j.historical_compatibility.rows
    r=receive(p,admitted=(*ad,p),warrant='independently admitted derived joint support')
    root=replace(j,historical_compatibility=r);full=(*ad,p,r,root)
    case,=compose(root,admitted=full).cases
    assert case.origins==p.rows and case.field.capacity({'A':(('A:care',),),'B':(('B:care',),)})==(1,1)
    for revoked in (s,s.evidence[0],s.evidence[0].features[0],p):
        with pytest.raises(DiscoveryHold):compose(root,admitted=tuple(x for x in full if x!=revoked))
    bad=replace(r,rows=r.rows[:1]);wrong=replace(root,historical_compatibility=bad)
    with pytest.raises(DiscoveryHold):compose(wrong,admitted=(*full,bad,wrong))
    for kw in ({'node_budget':1},{'row_budget':1}):
        held=prepare(s,admitted=ad,**kw);assert held.state=='UNSEARCHED' and not held.rows
        with pytest.raises(DiscoveryHold):receive(held,admitted=(*ad,held),warrant='bounded')


def test_contradiction_and_unbound_feature():
    j,ad,s=fixture();f=s.evidence[0].features[0]
    e=Evidence('local-positive',(f,),((1,),),'dated witness','positive co-lineage')
    other=replace(e,key='local-negative',allowed=((0,),));ss=replace(s,evidence=(*s.evidence,e,other))
    p=prepare(ss,admitted=(*ad,e,other,ss));assert p.state=='COMPLETE_BOUNDED_JOINT_SUPPORT' and not p.rows
    bad=replace(f,selector=(1,2,'practices','missing','assist'));e=replace(e,features=(bad,));ss=replace(s,evidence=(e,))
    with pytest.raises(DiscoveryHold,match='unknown lineage member'):prepare(ss,admitted=(*ad,bad,e,ss))


def test_joint_material_and_authorization_features():
    j,ad,s=fixture();fs=(Feature('A','gross-yield',('labor','new-hours'),'gross explicit unit'),
        Feature('B','gross-use',('assist','new-hours'),'gross explicit unit'),
        Feature('B','authorization',('recognition',('company','collective')),'actual roster vocabulary'))
    e=Evidence('terminal-reproduction',fs,((2,2,1),),'independent modeled joint terminal constraints','no stock transfer')
    ss=replace(s,evidence=(*s.evidence,e));p=prepare(ss,admitted=(*ad,*fs,e,ss))
    assert p.rows==j.historical_compatibility.rows
    e2=replace(e,allowed=((2,2,0),));ss2=replace(s,evidence=(*s.evidence,e2))
    assert not prepare(ss2,admitted=(*ad,*fs,e2,ss2)).rows
    bad=replace(fs[-1],selector=('recognition',('unknown',)));ee=replace(e,features=(bad,),allowed=((0,),));ss3=replace(s,evidence=(ee,))
    with pytest.raises(DiscoveryHold,match='unbound historical authorization'):prepare(ss3,admitted=(*ad,bad,ee,ss3))
