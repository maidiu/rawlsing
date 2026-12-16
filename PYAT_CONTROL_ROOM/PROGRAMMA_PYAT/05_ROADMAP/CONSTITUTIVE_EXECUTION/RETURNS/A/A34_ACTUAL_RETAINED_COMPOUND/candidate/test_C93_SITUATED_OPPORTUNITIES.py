from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C69_CONTROL_CONSTITUTION import Filing
from C73_RELATIONAL_POSITIONS import fields
from C78_CONSTITUTIVE_HORIZON import prepare as horizon_prepare
from C93_SITUATED_OPPORTUNITIES import Template,Window,Access,RoleMenu,Constraint,Collision,Search,prepare,receive,dependencies
from test_C87_LINEAGE_RECIPIENT import fixture as historical_fixture


def fixture(other_available=None):
    t,ad=historical_fixture();h=t.family
    filing=Filing('joint',('company','collective'),'independent complete modeled filing access')
    work=Template('labor','labor',('worker',),(),(),(),(('worker',1),),'recognition','office',(filing,),'modeled production template')
    care=Template('assist','assist',('worker','beneficiary'),(('worker','beneficiary'),),(),(),(('worker',2),),None,None,(),'modeled care template')
    windows=(Window('labor',6,5,True,'one physical production occasion'),Window('assist',7,None,False,'distinct care occasions'))
    def access(v,available=True):return Access(v,available,'independent situated access receipt','bounded modeled access')
    worker=access('worker');other=access('other',other_available);child=access('child');elder=access('elder')
    menus=(RoleMenu('labor',6,'worker',(worker,other),'complete bounded candidates'),
           RoleMenu('assist',7,'worker',(worker,other),'complete bounded candidates'),
           RoleMenu('assist',7,'beneficiary',(child,elder),'complete bounded candidates'))
    constraint=Constraint('assist',7,('worker','beneficiary'),(('worker','child'),('worker','elder'),('other','elder')),'independent situated joint relation')
    collision=Collision('one-care-per-bearer',(('assist','worker'),),'independent same-tick exclusive bearer constraint')
    s=Search(h,'situated',(('new-hours',0),),(work,care),windows,menus,(constraint,),(collision,),'independently bounded prospective inventory')
    ad=(*ad,filing,work,care,*windows,worker,other,child,elder,*menus,constraint,collision,s)
    return s,ad


def test_situated_generation_compiles_incumbent_field_and_retains_unknown_access():
    s,ad=fixture();p=prepare(s,admitted=ad)
    assert p.state=='COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES' and len(p.assignments)==5 and p.visited==6
    assert len(p.constitution.gates)==2 and len(p.constitution.filings)==2
    def key(t,roles):return next(o.key for a,o in p.assignments if a.template==t and dict(a.roles)==roles)
    labor=key('labor',{'worker':'worker'});other_labor=key('labor',{'worker':'other'})
    child=key('assist',{'worker':'worker','beneficiary':'child'});elder=key('assist',{'worker':'worker','beneficiary':'elder'})
    uncertain=key('assist',{'worker':'other','beneficiary':'elder'})
    assert child in next(o.excludes for _,o in p.assignments if o.key==elder)
    assert other_labor in next(o.excludes for _,o in p.assignments if o.key==labor)
    full=(*ad,*dependencies(p));root=receive(p,admitted=full,warrant='independent derived prospective carry');full=(*full,root)
    (case,origins),=fields(root,admitted=full)
    assert len(origins)==2 and case.field.options((child,)).state=='FEASIBLE'
    assert case.field.options((child,elder)).state=='BLOCKED_IN_MODEL'
    assert case.field.options((uncertain,)).state=='CONTINGENT'
    assert case.field.options((child,),withdrawn=('company',)).state=='BLOCKED_IN_MODEL'
    with pytest.raises(DiscoveryHold,match='unmatched or unresolved activity universe'):horizon_prepare(root,admitted=full)
    s2,ad2=fixture(True);p2=prepare(s2,admitted=ad2);full2=(*ad2,*dependencies(p2))
    root2=receive(p2,admitted=full2,warrant='independent resolved prospective carry');full2=(*full2,root2)
    assert horizon_prepare(root2,admitted=full2).scenarios[0].origins[-1]==origins
    with pytest.raises(DiscoveryHold):fields(root,admitted=tuple(x for x in full if x!=s.menus[0].candidates[0]))
    wrong=replace(root,constitution=replace(root.constitution,warrant='unrelated'));ad2=(*full,wrong,wrong.constitution)
    with pytest.raises(DiscoveryHold,match='changed situated terminal'):fields(wrong,admitted=ad2)


def test_complete_inventory_and_budget_refusals():
    s,ad=fixture()
    for kw in ({'node_budget':1},{'opportunity_budget':1},{'collision_budget':1}):
        p=prepare(s,admitted=ad,**kw);assert p.state=='UNSEARCHED' and not p.assignments and p.constitution is None
    bad=replace(s,menus=s.menus[:-1]);
    with pytest.raises(DiscoveryHold,match='incomplete situated role menu'):prepare(bad,admitted=(*ad,bad))
    bad=replace(s,windows=(replace(s.windows[0],grant_tick=6),s.windows[1]));
    with pytest.raises(DiscoveryHold,match='grant date'):prepare(bad,admitted=(*ad,bad,*bad.windows))
