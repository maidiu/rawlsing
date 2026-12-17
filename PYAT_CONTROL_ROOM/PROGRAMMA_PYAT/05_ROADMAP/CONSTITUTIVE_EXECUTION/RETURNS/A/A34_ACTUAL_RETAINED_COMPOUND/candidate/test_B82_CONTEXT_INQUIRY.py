from fractions import Fraction as F
from B82_CONTEXT_INQUIRY import plan,answer_count,answers,Offer,apply
import pytest
D={a:(0,1) for a in 'CXY'}


def run(a,b,**opts):
    k=dict(field_costs={a:F(1) for a in 'CXY'},sizes=('ALL',),max_order=2,metric='pooled_change'); k.update(opts)
    return plan(a,b,tuple('CXY'),('C',),'X','Y',D,(1,),(1,),left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**k)


def test_success_guarantee_not_unconditional_response():
    a=[((0,0,0),1),((0,1,None),1)]; b=[((0,0,0),1),((0,1,1),1)]
    x=run(a,b); assert x['classification']=='UNRESOLVED'
    assert x['selected']['offer'].fields==('Y',)
    assert {v[1] for v in x['selected']['branches']}=={'POSITIVE','ZERO'}
    y=run(a,b,minimum_fraction=F(0)); assert y['selected'] is None
    t=y['trials'][0]; assert len(t['branches'])==3
    assert next(v for v in t['branches'] if v[0]==(1,0,0))[1]=='UNRESOLVED'


def test_deciding_undefined_distinct_from_guaranteed_defined():
    a=[((0,None,1),2)]; b=[((0,0,0),1),((0,1,1),1)]
    x=run(a,b); t=x['selected']; assert t['guaranteed_decision'] and not t['guaranteed_defined']
    assert {v[1] for v in t['branches']}=={'UNDEFINED','POSITIVE'}


def test_count_answer_floor_and_conservation():
    o=Offer('o',0,(None,None,1),('C','X'),3,2,F(6))
    ans=tuple(answers(o,4)); assert len(ans)==answer_count(o,4)==30
    frames=({o.pattern:4},{(0,0,0):1}); options=((0,0,1),(0,1,1),(1,0,1),(1,1,1))
    for a in ans:
        v=apply(frames,o,options,a); assert sum(v[0].values())==4 and v[0].get(o.pattern,0)==1+a[0]
    with pytest.raises(ValueError,match='conservation'): apply(frames,o,options,(2,1,0,0,0))


def test_joint_unknown_fields_and_caps():
    a=[((None,None,1),3)]; b=[((0,0,0),1),((0,1,1),1)]
    x=run(a,b,minimum_fraction=F(2,3),answer_budget=1)
    assert x['answer_trials']==0 and any(h[1]=='ANSWER_CAP' for h in x['held'])
    assert x['census']==((1,2,0),(2,1,0))
    y=run(a,b,offer_budget=2,outcome_cap=2); assert any(h[1]=='OUTCOME_CAP' for h in y['held'])
    assert sum(u for _,_,u in y['census'])==1


def test_known_state_stops_and_cost_cap():
    a=[((0,0,0),1),((0,1,0),1)]; b=[((0,0,0),1),((0,1,1),1)]
    assert run(a,b)['status']=='STOP'
    a=[((0,0,0),1),((0,1,None),1)]; r=run(a,b,cost_cap=F(0))
    assert r['selected'] is None and r['held'][0][1]=='COST_CAP'
