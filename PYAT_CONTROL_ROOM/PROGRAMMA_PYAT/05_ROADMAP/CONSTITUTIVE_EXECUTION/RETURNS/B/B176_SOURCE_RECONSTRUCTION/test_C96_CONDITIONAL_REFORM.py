from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C69_CONTROL_CONSTITUTION import Filing
from C73_RELATIONAL_POSITIONS import fields,read
from C93_SITUATED_OPPORTUNITIES import Template,Window,RoleMenu,Access,prepare as opportunities,receive as root_receive,dependencies as root_dependencies
from C94_SITUATED_REPRODUCTION import Stage,Need,Search,prepare as courses,receive as positions,dependencies as course_dependencies
from C96_CONDITIONAL_REFORM import Reform,Plan,prepare,receive,dependencies
from C78_CONSTITUTIVE_HORIZON import prepare as horizon_prepare
from test_C93_SITUATED_OPPORTUNITIES import fixture as root_fixture


def fixture():
    s,ad=root_fixture(True)
    # The independently warranted modeled organizing practice consumes material
    # hours. It is not inferred from a favorable attitude or membership report.
    t=Template('organize','assist',('organizer',),(),(),(),(('organizer',1),),None,None,(),'modeled collective practice')
    w=Window('organize',5,None,True,'prior collective occasion');a=Access('collective',True,'independent modeled access','organizer');m=RoleMenu('organize',5,'organizer',(a,),'bounded organizers')
    windows=tuple(replace(x,tick=8,grant_tick=7) if x.template=='labor' else replace(x,tick=9) for x in s.windows)+(w,)
    menus=tuple(replace(x,tick=8 if x.template=='labor' else 9) for x in s.menus)+(m,)
    constraints=tuple(replace(x,tick=9) for x in s.constraints)
    s=replace(s,templates=(*s.templates,t),windows=windows,menus=menus,constraints=constraints,stocks=(('new-hours',2),))
    ad=(*ad,t,w,a,m,*windows,*menus,*constraints,s);p=opportunities(s,admitted=ad);ad=(*ad,*root_dependencies(p));root=root_receive(p,admitted=ad,warrant='independent situated root');ad=(*ad,root)
    trigger=next(o.key for a,o in p.assignments if a.template=='organize');target=next(o.key for a,o in p.assignments if a.template=='labor' and dict(a.roles)['worker']=='worker')
    f=Filing('conditional-protected',(),'independently warranted conditional protected channel')
    q=Reform(target,(trigger,),f,'modeled sufficient collective reform, not enacted law')
    plan=Plan(root,(q,),'explicit conditional institutional consequence')
    return root,plan,(*ad,f,q,plan),target,trigger


def test_actual_field_requires_material_collective_trigger_before_conditional_filing():
    root,plan,ad,target,trigger=fixture();(old,h),=fields(root,admitted=ad)
    assert old.field.options((target,),withdrawn=('company',)).state=='BLOCKED_IN_MODEL'
    p=prepare(plan,admitted=ad);ad=(*ad,*dependencies(p));new=receive(p,admitted=ad,warrant='independent conditional carry');ad=(*ad,new)
    (case,origins),=fields(new,admitted=ad);f=case.field
    assert origins==h and set(old.field.rules)<set(f.rules)
    r=f.options((target,),withdrawn=('company',));assert r.state=='FEASIBLE' and all(trigger in route.activities for route in r.routes)
    assert all(any(k.endswith(':filing:conditional-protected') for k in route.activities) for route in r.routes)
    assert f.options((target,),withdrawn=('company',),forbidden=(trigger,)).state=='BLOCKED_IN_MODEL'
    assert f.options((target,),forbidden=(trigger,)).state=='FEASIBLE'
    assert horizon_prepare(new,admitted=ad).scenarios[0].origins[-1]==origins
    stage=Stage((('labor','worker'),),8,8,'independent work need');need=Need('livelihood','worker',(stage,),(),'independent livelihood demand');s=Search(new,(need,),'bounded livelihood')
    ad=(*ad,stage,need,s);p2=courses(s,admitted=ad);ad=(*ad,*course_dependencies(p2));i=positions(p2,admitted=ad,withdrawals=((),('company',)),warrant='conditional comparison');ad=(*ad,i)
    assert read(i,admitted=ad).cases[0].coalitions[1].capacity==(1,1)
    with pytest.raises(DiscoveryHold):fields(new,admitted=tuple(x for x in ad if x!=plan.reforms[0]))


def test_reform_cannot_anticipate_trigger_or_infer_new_controller():
    root,plan,ad,target,trigger=fixture()
    q=replace(plan.reforms[0],trigger=(target,));x=replace(plan,reforms=(q,))
    with pytest.raises(DiscoveryHold,match='temporally invalid'):prepare(x,admitted=(*ad,q,x))
    f=replace(plan.reforms[0].filing,coalition=('unwarranted outsider',));q=replace(plan.reforms[0],filing=f);x=replace(plan,reforms=(q,))
    with pytest.raises(DiscoveryHold,match='invalid conditional filing'):prepare(x,admitted=(*ad,f,q,x))


def test_shared_collective_act_produces_two_distinct_institutional_standings_once():
    from C74_INTERPENETRATION import IdentityMap,Component,SharedAuthority,JoinIntent,OriginChoice,JointOrigin,HistoricalCompatibility,compose
    _,plan,ad,target,trigger=fixture();p=prepare(plan,admitted=ad);ad=(*ad,*dependencies(p));root=receive(p,admitted=ad,warrant='independent conditional carry');ad=(*ad,root)
    (case,origins),=fields(root,admitted=ad);ops=root.constitution.schedule.opportunities
    parties={v for o in ops for v in (*o.parties,*o.veto)}|{v for b in root.constitution.gates for v in (*b.discovery.premise.actors,b.office)}
    burdens={v for o in ops for v,_ in o.burdens}
    components=[]
    for n in ('A','B'):
        mapping=tuple((o.key,'common-organize' if o.key==trigger else 'common-work' if o.key==target else n+':'+o.key) for o in ops)
        ids=IdentityMap(n,(('new-hours','common-hours'),),mapping,tuple((v,v) for v in sorted(parties)),tuple((v,v) for v in sorted(burdens)),'independent common physical identity')
        c=Component(root,ids);components.append(c);ad=(*ad,ids,c)
    rows=tuple(JointOrigin((v,v)) for o in origins for s in o.terminal_states for v in (OriginChoice(case.field.scope,o.lineage,s),))
    relation=HistoricalCompatibility(rows,'independently warranted diagonal historical support')
    qs=tuple(SharedAuthority(k,('A','B'),'independent shared activity and dual standing') for k in ('common-organize','common-work'))
    j=JoinIntent('joint','reform',4,tuple(components),None,'independent joint conditional institutions',qs,relation);ad=(*ad,relation,*qs,j)
    (joint,)=compose(j,admitted=ad).cases;f=joint.field
    assert f.rules['common-organize'].uses['common-hours']==2
    assert len(f.rules['common-organize'].yields)==2 and all(k.startswith('@C74:') for k in f.rules['common-organize'].yields)
    assert f.rules['common-work'].yields['common-hours']==2
    r=f.options(('common-work',),withdrawn=('company',))
    assert r.state=='FEASIBLE' and all(sum(k.endswith(':filing:conditional-protected') for k in x.activities)==2 for x in r.routes)
    assert f.options(('common-work',),withdrawn=('company',),forbidden=('common-organize',)).state=='BLOCKED_IN_MODEL'
