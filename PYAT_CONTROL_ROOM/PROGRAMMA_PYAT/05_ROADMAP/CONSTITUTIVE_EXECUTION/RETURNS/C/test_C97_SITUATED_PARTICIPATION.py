from dataclasses import replace
from fractions import Fraction as F
import pytest
from mastra.families import match,Held
from C35_TARGET_FAMILY import capture
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C94_SITUATED_REPRODUCTION import prepare as courses,dependencies as course_dependencies
from C97_SITUATED_PARTICIPATION import Condition,Search,prepare,receive,dependencies
from C75_PARTICIPATION_BRIDGE import prepare as bridge_prepare,read as bridge_read
from C80_COMMON_COHORT_CONTRAST import Query,Comparison,read as compare
from test_C75_PARTICIPATION_BRIDGE import target
from test_C94_SITUATED_REPRODUCTION import fixture as course_fixture


def fixture(study):
    s,ad=course_fixture(True);s=replace(s,needs=s.needs[:1]);ad=(*ad,s)
    p=courses(s,admitted=ad);ad=(*ad,*course_dependencies(p));snapshot=capture(study)
    axes={a.name:a for a in snapshot.axes}
    conditions=tuple(Condition(k,t,'worker',tick,tick,None,match(**{k:'1'}),((k,axes[k].ref,axes[k].reading),),
                               'independently warranted hypothetical role prerequisite') for k,t,tick in (('A','labor',6),('B','assist',7)))
    search=Search(p,snapshot,conditions,1,(('A',),('B',),('A','B')),((),('company',)),'one independently warranted finite bearer frame')
    return search,(*ad,snapshot,*conditions,search)


def run(study):
    s,ad=fixture(study);p=prepare(study,s,admitted=ad);ad=(*ad,*dependencies(p));i=receive(study,p,admitted=ad,warrant='independent derived scientific course correspondence');ad=(*ad,i)
    actual=bridge_prepare(study,i,admitted=ad);ad=(*ad,actual,*(m for _,_,m in actual.correspondence))
    return bridge_read(study,actual,admitted=ad),actual,ad


def test_same_bearer_across_generated_course_uses_actual_cohort_and_material_owners():
    study,sources=target();r,p,ad=run(study)
    assert len(p.intent.links)==5 and len(p.intent.claims)==1
    assert r.grades==(((),'DEPENDS_ON_CONSTITUTION_OR_COHORT'),(('company',),'IMPOSSIBLE_IN_ALL_CONSTITUTIONS'))
    assert r.cases[0].material==(1,1) and r.cases[0].scientific.packages==((('A','B'),),)
    assert len(r.cases[0].origins[0][1])==2
    qs=(Query('baseline',('work-and-care',),1,(),'same cohort baseline'),Query('withdrawal',('work-and-care',),1,('company',),'same cohort withdrawal'))
    c=Comparison(p,qs,'independently warranted common finite law');out=compare(study,c,admitted=(*ad,*qs,c))
    assert out.state=='COMPLETE_BOUNDED_COMMON_COHORT_SUPPORT' and out.packages==((('A','B'),),)
    assert {w.outcomes for w in out.witnesses}=={(False,False),(True,False)}
    opposing,_=target((F(0),));x,_,_=run(opposing);assert x.grades[0][1]=='IMPOSSIBLE_IN_ALL_CONSTITUTIONS'
    for v in (p.intent.derivation.search.conditions[0],p.intent.derivation.search.courses.search.needs[0]):
        with pytest.raises(DiscoveryHold):bridge_read(study,p,admitted=tuple(x for x in ad if x!=v))
    sources['A'].meanings['A']='changed'
    with pytest.raises((Held,DiscoveryHold)):bridge_read(study,p,admitted=ad)


def test_role_meaning_scope_and_absent_course_cannot_be_inferred():
    study,_=target();s,ad=fixture(study)
    assert prepare(study,s,admitted=ad,link_budget=1).state=='UNSEARCHED'
    c=replace(s.conditions[0],axes=(('A','wrong reference','wrong meaning'),));bad=replace(s,conditions=(c,*s.conditions[1:]));
    with pytest.raises(DiscoveryHold,match='role/profile meaning'):prepare(study,bad,admitted=(*ad,c,bad))
    c=replace(s.conditions[0],bearers=('unbound bearer',));bad=replace(s,conditions=(c,*s.conditions[1:]));
    with pytest.raises(DiscoveryHold,match='complete modeled bearer scope'):prepare(study,bad,admitted=(*ad,c,bad))
    only=replace(s,conditions=s.conditions[:1]);assert prepare(study,only,admitted=(*ad,only)).links  # explicit subset, one link per course
    root,ad2=course_fixture(True);p=courses(root,admitted=ad2);bad=replace(s,courses=p);full=(*ad2,*course_dependencies(p),s.snapshot,*s.conditions,bad)
    with pytest.raises(DiscoveryHold,match='absent bounded courses'):prepare(study,bad,admitted=full)
