from fractions import Fraction as F
import pytest
from B66_FROZEN_TRANSFER import Frozen,Hypothesis
from B71_JOINT_INQUIRY import Rival
from B72_MEASUREMENT_ORIGINATION import originate,discover
from test_B69_CONCLUSION_FEASIBILITY import fixture


def run(**kw):
    f,t,r,a,m=fixture(5)
    opts=dict(eligible_n=5,field_costs={'a':F(1)},sizes=(1,'ALL'),max_order=1,offer_budget=10)
    opts.update(kw)
    return originate(f,t,r,a,m,**opts)


def test_automatic_offer_and_exact_discrimination():
    f,t,r,a,m=fixture(5)
    h=(Rival('a',((0,'REPLICATE',None),)),Rival('b',((1,'REPLICATE',None),)))
    result=discover(f,t,r,a,m,h,eligible_n=5,field_costs={'a':F(1)},sizes=(1,'ALL'),max_order=1,offer_budget=10)
    g=result['origination']; assert tuple(o.n for o in g['offers'])==(1,5) and g['remaining']==((1,0),)
    a,b=result['assessment']['trials']; assert not a['guaranteed_decision'] and b['guaranteed_unique']


def test_cost_cap_and_unvisited_are_distinct():
    g=run(cost_cap=F(2)); assert len(g['offers'])==1 and len(g['held'])==1 and g['remaining']==((1,0),)
    g=run(offer_budget=1); assert g['visited']==((1,1),) and g['remaining']==((1,1),)


def test_multiaxis_interleaving_and_exact_count():
    h=Hypothesis((('A',1),),(('B',1),),('PARTITION',(('B',),),()),F(3,4),F(1,2),1,4,3,3,3)
    f=Frozen('source','digest',(('A',(0,1)),('B',(0,1))),(h,)); m={a:(a.lower(),((0,0),(1,1))) for a in 'AB'}
    args=f,'target',[((None,None),4),((1,None),2)],('a','b'),m
    opts=dict(eligible_n=6,field_costs={'a':F(1),'b':F(2)},sizes=(1,'ALL'),max_order=2,offer_budget=20)
    g=originate(*args,**opts); assert g['visited']==((1,6),(2,2)) and g['remaining']==((1,0),(2,0))
    assert all(o.cost==o.n*sum(opts['field_costs'][a] for a in o.axes) for o in g['offers'])
    g=originate(*args,**{**opts,'offer_budget':3}); assert len(g['offers'])==3 and any(len(o.axes)==2 for o in g['offers'])


def test_size_dedup_and_bad_costs():
    assert len(run(sizes=(5,'ALL',10))['offers'])==1
    with pytest.raises(ValueError,match='costs'): run(field_costs={'a':1})
    with pytest.raises(ValueError,match='sizes'): run(sizes=(0,))
    with pytest.raises(ValueError,match='sizes'): run(sizes=(True,))
