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
from test_C99_INTERINSTITUTIONAL_REPRODUCTION import fixture as course_fixture


def fixture(study,shared=False):
    s,ad=course_fixture();s=replace(s,needs=s.needs[:1]);ad=(*ad,s)
    p=courses(s,admitted=ad);ad=(*ad,*course_dependencies(p));snapshot=capture(study)
    axes={a.name:a for a in snapshot.axes}
    conditions=tuple(Condition(k,t,'worker',tick,tick,('worker',),match(**{k:'1'}),((k,axes[k].ref,axes[k].reading),),
            'independently warranted institutional role prerequisite',component)
            for k,t,tick,component in (('A','labor',6,'work'),('B','labor' if shared else 'assist',6 if shared else 7,'household')))
    s=Search(p,snapshot,conditions,1,(('A',),('B',),('A','B')),((),('company',)),'one independently warranted finite bearer frame')
    return s,(*ad,snapshot,*conditions,s)


def run(study,shared=False):
    s,ad=fixture(study,shared);p=prepare(study,s,admitted=ad);ad=(*ad,*dependencies(p));i=receive(study,p,admitted=ad,warrant='independent cross-institutional scientific correspondence');ad=(*ad,i)
    b=bridge_prepare(study,i,admitted=ad);ad=(*ad,b,*(m for _,_,m in b.correspondence))
    return bridge_read(study,b,admitted=ad),b,ad


def test_interinstitutional_same_bearer_and_shared_act_conditions():
    study,sources=target()
    for shared in (False,True):
        r,p,ad=run(study,shared)
        assert len(p.intent.links)==(2 if shared else 3)
        assert {l.bearer for l in p.intent.links}=={'worker'}
        assert r.grades==(((),'DEPENDS_ON_CONSTITUTION_OR_COHORT'),(('company',),'IMPOSSIBLE_IN_ALL_CONSTITUTIONS'))
        assert r.cases[0].material==(1,1) and r.cases[0].scientific.packages==((('A','B'),),)
        assert len(r.cases[0].origins)==2
        qs=(Query('base',('work-care',),1,(),'same law baseline'),Query('withdrawn',('work-care',),1,('company',),'same law withdrawal'))
        q=Comparison(p,qs,'independently warranted common finite law');out=compare(study,q,admitted=(*ad,*qs,q))
        assert {w.outcomes for w in out.witnesses}=={(False,False),(True,False)}
        assert out.packages==((('A','B'),),)
        for revoked in (p.intent.derivation.search.conditions[0],p.intent.joined.components[1].identities):
            with pytest.raises(DiscoveryHold):bridge_read(study,p,admitted=tuple(x for x in ad if x!=revoked))
    opposing,_=target((F(0),));r,_,_=run(opposing,True);assert r.grades[0][1]=='IMPOSSIBLE_IN_ALL_CONSTITUTIONS'


def test_exact_component_role_and_source_required():
    study,sources=target();s,ad=fixture(study)
    c=replace(s.conditions[0],component=None);bad=replace(s,conditions=(c,*s.conditions[1:]))
    with pytest.raises(DiscoveryHold,match='role/profile meaning'):prepare(study,bad,admitted=(*ad,c,bad))
    c=replace(s.conditions[0],bearers=('work:worker',));bad=replace(s,conditions=(c,*s.conditions[1:]))
    with pytest.raises(DiscoveryHold,match='complete modeled bearer scope'):prepare(study,bad,admitted=(*ad,c,bad))
    assert prepare(study,s,admitted=ad,link_budget=1).state=='UNSEARCHED'
    sources['A'].meanings['A']='changed'
    with pytest.raises((Held,DiscoveryHold)):prepare(study,s,admitted=ad)
