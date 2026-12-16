from dataclasses import replace
from fractions import Fraction as F
import pytest
from mastra.families import Basis,Bound,match,Held
from mastra.participation import Participation
from C35_TARGET_FAMILY import Axis,Map,Source,Premise,TargetFamily,capture
from C67_MATERIAL_DISCOVERY import Opportunity,Schedule,DiscoveryHold
from C69_CONTROL_CONSTITUTION import GateBinding,Constitution
from C72_HISTORICAL_FORMATION import discover_history
from C73_RELATIONAL_POSITIONS import TerminalIntent,Claim
from C74_INTERPENETRATION import IdentityMap,Component,JoinIntent
from C75_PARTICIPATION_BRIDGE import ParticipationIntent,prepare,read
from test_C72_HISTORICAL_FORMATION import fixture


class Marginal:
    def __init__(self,k):
        self.k=k;self.refs={k:'ref-'+k};self.meanings={k:'meaning-'+k}
        self.basis=Basis(k,'t','counts','exact',('frame-'+k,2))
    def _roles(self,axes): assert tuple(axes)==(self.k,)
    def evidence(self):
        return self.basis,{self.k:('0','1')},(Bound(self.basis,self.k,match(**{self.k:'1'}),F(1,2),F(1,2)),)


def target(extra=()):
    s={k:Marginal(k) for k in 'AB'}
    sources=tuple(Source(k,capture(v),'member-'+k,(Map(k,k,(('0','0'),('1','1')),'exact coding'),),'explicit subset') for k,v in s.items())
    basis=Basis('modeled cohort','t','counts','exact',('common',2))
    axes=tuple(Axis(k,'ref-'+k,'meaning-'+k,('0','1')) for k in 'AB')+tuple(Axis('member-'+k,'memref-'+k,'coverage-'+k,(0,1)) for k in 'AB')
    p=Premise(basis,axes,sources,tuple(Bound(basis,'independent joint',match(A='1',B='1'),v,v) for v in extra),'explicit common finite frame; no respondent link')
    return TargetFamily(s,p,admitted=(p,)),s


def material():
    h,ad=fixture();h=replace(h,epochs=(h.epochs[0],),max_changes=0);ad=(*ad,h)
    f=discover_history(h,admitted=ad);m,gs=f.discoveries[-1];p=m.premise
    components=[];ad=(*ad,f,m,*gs)
    for name,child in (('home-A','child'),('home-B','elder')):
        work=Opportunity('work-6','work',6,('worker','firm'),(),'same production')
        care=Opportunity('care-7','care',7,('worker',child),(),'competing care')
        optional=Opportunity('care-9','care',9,('worker',child),(),'gated care')
        s=Schedule(p,name,(('care-hours',0),),(work,care,optional),'same opening')
        b=GateBinding(gs[0],optional.key,8,'office','independent future grant')
        c=Constitution(m,s,(b,),'bounded terminal')
        t=TerminalIntent(f,c,'terminal regime')
        ident=IdentityMap(name,(('care-hours','common-hours'),),((work.key,'common-work'),(care.key,name+':care'),(optional.key,name+':later')),
            tuple((v,v) for v in ('worker','firm',child,'union','office')),(),'explicit shared material identity')
        comp=Component(t,ident);components.append(comp);ad=(*ad,work,care,optional,s,b,c,t,ident,comp)
    j=JoinIntent('joint','shared',4,tuple(components),None,'joint physical world')
    return j,(*ad,j)


def test_same_bearer_profile_and_joint_material_constraint():
    s,sources=target();j,ad=material(); snap=capture(s)
    links=(Participation('common-work','worker',match(A='1'),'work condition'),
           Participation('home-A:care','worker',match(B='1'),'same worker care condition'),
           Participation('home-B:care','worker',match(A='1'),'other care condition'))
    a=Claim('child','worker',(('home-A:care',),),'modeled need')
    b=Claim('elder','worker',(('home-B:care',),),'modeled need')
    def run(s,claims,minimum,ad=ad):
        snap=capture(s);i=ParticipationIntent(j,snap,claims,links,minimum,(('A','B'),),((),),'independent profile and practice correspondence')
        ad=(*ad,snap,*links,*claims,i)
        p=prepare(s,i,admitted=ad)
        ad=(*ad,p,*(m for _,_,m in p.correspondence))
        return read(s,p,admitted=ad),p,ad
    x,p,all_ad=run(s,(a,),1)
    assert x.grades==(((),'DEPENDS_ON_CONSTITUTION_OR_COHORT'),)
    assert x.cases[0].material==(1,1) and x.cases[0].scientific.packages==((('A','B'),),)
    assert run(s,(b,),1)[0].grades==(((),'ALL_CONSTITUTIONS_ALL_COHORTS'),)
    assert run(s,(a,b),2)[0].grades==(((),'IMPOSSIBLE_IN_ALL_CONSTITUTIONS'),)
    opposing,_=target((F(0),));assert run(opposing,(a,),1)[0].grades==(((),'IMPOSSIBLE_IN_ALL_CONSTITUTIONS'),)
    with pytest.raises(DiscoveryHold):read(s,p,admitted=all_ad[:-1])
    sources['A'].meanings['A']='changed'
    with pytest.raises(Held):read(s,p,admitted=all_ad)
