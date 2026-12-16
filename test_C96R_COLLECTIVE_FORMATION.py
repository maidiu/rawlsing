from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C69_CONTROL_CONSTITUTION import Filing
from C73_RELATIONAL_POSITIONS import fields
from C93_SITUATED_OPPORTUNITIES import Template,Window,RoleMenu,Access,prepare as opportunities,receive as receive_root,dependencies as root_dependencies
from C96_CONDITIONAL_REFORM import prepare as reforms,receive as reform_receive,dependencies as reform_dependencies
from C96R_COLLECTIVE_FORMATION import Stage,Overlap,Rule,Search,prepare,receive,dependencies
from test_C93_SITUATED_OPPORTUNITIES import fixture as root_fixture


def fixture():
    s,ad=root_fixture(True)
    t=Template('organize','assist',('organizer',),(),(),(),(('organizer',1),),None,None,(),'collective material practice')
    ws=tuple(Window(t.key,i,None,True,'distinct organizing occasion') for i in (5,6))
    people=tuple(Access(v,True,'independent modeled access','bounded organizer') for v in ('worker','collective'))
    ms=tuple(RoleMenu(t.key,w.tick,'organizer',people,'complete bounded participants') for w in ws)
    windows=tuple(replace(x,tick=8,grant_tick=7) if x.template=='labor' else replace(x,tick=9) for x in s.windows)+ws
    menus=tuple(replace(x,tick=8 if x.template=='labor' else 9) for x in s.menus)+ms
    constraints=tuple(replace(x,tick=9) for x in s.constraints)
    s=replace(s,templates=(*s.templates,t),windows=windows,menus=menus,constraints=constraints,stocks=(('new-hours',4),))
    ad=(*ad,t,*ws,*people,*ms,*windows,*menus,*constraints,s);p=opportunities(s,admitted=ad)
    ad=(*ad,*root_dependencies(p));root=receive_root(p,admitted=ad,warrant='independent situated root');ad=(*ad,root)
    target=next(o.key for a,o in p.assignments if a.template=='labor' and dict(a.roles)['worker']=='worker')
    st=Stage((('organize','organizer'),),5,6,('worker','collective'),2,2,'two distinct participants required')
    f=Filing('protected',(),'conditional independently warranted protected channel')
    r=Rule('joint-petition',target,(st,),(),f,'conditional material organizing sufficiency')
    q=Search(root,(r,),'bounded collective course inquiry')
    return q,(*ad,st,f,r,q),p


def test_distinct_bearer_quorum_compiles_two_actual_alternative_collective_routes():
    q,ad,b=fixture();p=prepare(q,admitted=ad)
    assert len(p.courses)==len(p.reforms)==2 and not p.absent
    assert all(c.stages[0][1]==('collective','worker') for c in p.courses)
    assert all(len(c.reform.trigger)==2 for c in p.courses)
    ad=(*ad,*dependencies(p));plan=receive(p,admitted=ad,warrant='independently admitted collective trigger family');ad=(*ad,plan)
    v=reforms(plan,admitted=ad);ad=(*ad,*reform_dependencies(v));root=reform_receive(v,admitted=ad,warrant='independent conditional carry');ad=(*ad,root)
    case,=fields(root,admitted=ad);f=case[0].field;target=q.rules[0].target
    result=f.options((target,),withdrawn=('company',))
    assert result.state=='FEASIBLE' and len(result.routes)==2
    assert all(set(route.activities)&set().union(*(set(r.trigger) for r in p.reforms)) in (set(r.trigger) for r in p.reforms) for route in result.routes)
    assert all(route.burdens=={'worker':2,'collective':1} for route in result.routes)
    forbidden=tuple(o.key for a,o in b.assignments if a.template=='organize' and dict(a.roles)['organizer']=='collective')
    assert f.options((target,),withdrawn=('company',),forbidden=forbidden).state=='BLOCKED_IN_MODEL'
    with pytest.raises(DiscoveryHold):fields(root,admitted=tuple(x for x in ad if x!=q.rules[0].stages[0]))
    broken=replace(plan,reforms=plan.reforms[:1]);
    with pytest.raises(DiscoveryHold,match='changed collective'):reforms(broken,admitted=(*ad,broken))


def test_continuity_and_bounded_absence_are_not_inferred_quorum():
    q,ad,_=fixture();r=q.rules[0];st=r.stages[0]
    first=replace(st,first=5,last=5,minimum_distinct=1,maximum_acts=1)
    last=replace(first,first=6,last=6);overlap=Overlap(0,1,1,'same organizer continues')
    rr=replace(r,stages=(first,last),overlap=(overlap,));s=replace(q,rules=(rr,))
    p=prepare(s,admitted=(*ad,first,last,overlap,rr,s));assert len(p.courses)==2
    assert all(c.stages[0][1]==c.stages[1][1] for c in p.courses)
    bad=replace(st,maximum_acts=1);rr=replace(r,stages=(bad,));s=replace(q,rules=(rr,))
    p=prepare(s,admitted=(*ad,bad,rr,s));assert p.absent==(r.key,) and not p.reforms
    with pytest.raises(DiscoveryHold):receive(p,admitted=(*ad,bad,rr,s,*dependencies(p)),warrant='none')
    assert prepare(q,admitted=ad,node_budget=1).state=='UNSEARCHED'
    assert prepare(q,admitted=ad,course_budget=1).state=='UNSEARCHED'
