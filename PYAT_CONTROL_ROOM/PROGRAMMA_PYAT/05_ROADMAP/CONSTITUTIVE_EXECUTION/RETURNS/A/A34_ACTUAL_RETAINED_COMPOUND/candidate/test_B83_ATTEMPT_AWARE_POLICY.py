from fractions import Fraction as F
from B83_ATTEMPT_AWARE_POLICY import policy,ScopedOffer,originate,successor,project
from B82_CONTEXT_INQUIRY import Offer
import pytest
D={a:(0,1) for a in 'CXY'}


def run(**opts):
    a=[((0,0,0),1),((0,1,None),3)]; b=[((0,0,0),1),((0,1,0),1),((0,1,1),1)]
    k=dict(field_costs={a:F(1) for a in 'CXY'},sizes=(1,),max_order=1,metric='pooled_change',depth=3); k.update(opts)
    return policy(a,b,tuple('CXY'),('C',),'X','Y',D,(1,),(1,),left_n=4,right_n=3,**k)


def test_early_stopping_under_success_premise():
    r=run(); p=r['root']; assert p['guaranteed'] and p['exhaustive']
    assert p['best_cost']==2 and p['worst_cost']==3
    assert all(v['status']=='PROVED_POLICY' for _,v in p['selected']['branches'])
    assert r['distinct_assessments']<=r['nodes']


def test_nonresponse_consumes_rights_not_cases():
    r=run(minimum_fraction=F(0)); p=r['root']; assert not p['guaranteed'] and p['exhaustive']
    for i in range(3):
        t=p['trials'][0]; assert t['scoped'].spent==()
        p=next(c for a,c in t['branches'] if a==(1,0,0))
        groups=dict(p['attempt_groups'][0]); assert groups[((0,1,None),('Y',))]==i+1
        assert sum(groups.values())==4
    assert p['status']=='HORIZON' and p['classification']=='UNRESOLVED'


def test_failed_group_can_measure_other_field_not_retry():
    row=(None,1,None); fs=({(row,()):2},{((0,0,0),()):1})
    o=ScopedOffer(Offer('one',0,row,('C',),1,0,F(1)),())
    aft=successor(fs,o,((0,1,None),(1,1,None)),(1,0,0),tuple('CXY'))
    assert project(aft)==project(fs)
    offers,_,_=originate(aft,tuple('CXY'),{a:F(1) for a in 'CXY'},(1,),2,20,F(1),None)
    assert all('C' not in s.offer.fields for s in offers if s.spent==('C',))
    assert any(s.spent==('C',) and s.offer.fields==('Y',) for s in offers)
    bad=ScopedOffer(o.offer,('C',))
    with pytest.raises(ValueError,match='rights'): successor(aft,bad,((0,1,None),(1,1,None)),(1,0,0),tuple('CXY'))


def test_attempt_budget_and_undefined_goal():
    assert not run(cost_cap=F(2))['root']['guaranteed']
    assert not run(node_cap=1)['root']['exhaustive']
    assert not run(answer_cap=1)['root']['exhaustive']
    a=[((0,None,1),2)]; b=[((0,0,0),1),((0,1,1),1)]
    args=(a,b,tuple('CXY'),('C',),'X','Y',D,(1,),(1,)); opts=dict(left_n=2,right_n=2,field_costs={a:F(1) for a in 'CXY'},sizes=('ALL',),max_order=1,metric='pooled_change',depth=1)
    assert policy(*args,**opts)['root']['guaranteed']
    assert not policy(*args,**opts,goal='DEFINED')['root']['guaranteed']


def test_classification_cap_at_horizon_not_exhaustive():
    a=[((None,None,1),2)]; b=[((0,0,0),1),((0,1,1),1)]
    q=policy(a,b,tuple('CXY'),('C',),'X','Y',D,(1,),(1,),left_n=2,right_n=2,field_costs={a:F(1) for a in 'CXY'},sizes=(1,),max_order=1,depth=0,assessment_options={'allocation_cap':1})['root']
    assert q['status']=='HELD' and not q['exhaustive']
