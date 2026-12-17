"""C123 actual C67 gross joint recipe court; controlled field, no native data."""
from dataclasses import replace
from types import SimpleNamespace as NS
import pytest
from C67_MATERIAL_DISCOVERY import Resource,RecipeDomain,Ledger,Premise,discover,revise,DiscoveryHold
from C123_FORMATION_RECIPES import ResourceMap,PracticeMap,Plan,compare

def fixture():
    r=Resource('time','hour','household')
    ds=tuple(RecipeDomain(k,r.key,(0,2),(0,2),'controlled interval') for k in ('care','work'))
    p=Premise('site','regime',4,(r,),ds,'controlled material premise')
    l=Ledger('joint','regime',1,'time',(('care',1),('work',1)),4,2,4,(0,0),(0,0),'controlled ledger','complete census')
    ad=(r,*ds,p,l);q=discover(p,(l,),admitted=ad)
    rm=ResourceMap('hours','time','hour','household','same modeled account/unit')
    pm=(PracticeMap('care-1','care','practice correspondence'),PracticeMap('work-1','work','practice correspondence'))
    plan=Plan('parent','proposal',('scope',),q,(rm,),pm,'same bounded recipe regime')
    return plan,(*ad,q,rm,*pm,plan)

def field(care,work,extra=False):
    def a(x):return NS(uses={'hours':x[0]},yields={'hours':x[1]})
    rules={'care-1':a(care),'work-1':a(work)}
    if extra:rules['care-1'].uses['money']=1
    return NS(scope=('scope',),initial={'hours':4,'money':0},rules=rules)

def test_joint_recipe_not_coefficient_mix_and_unmapped_remains_unknown():
    p,ad=fixture()
    assert len(p.discovery.alternatives)==9
    q=compare(p,field((2,0),(0,2)),admitted=ad)
    assert q.state=='MAPPED_RECIPE_COMPATIBLE' and len(q.compatible)==1
    q=compare(p,field((2,2),(2,2)),admitted=ad)
    assert q.state=='MAPPED_RECIPE_CONTRADICTED' and len(q.rejected)==9
    q=compare(p,field((2,0),(0,2),True),admitted=ad)
    assert q.state=='PARTIALLY_MAPPED_RECIPE_COMPATIBLE' and q.uncovered==(('care-1','money'),)

def test_revision_and_no_fabrication_or_unit_substitution():
    p,ad=fixture();old=p.discovery
    l=replace(old.evidence[0],key='solo',tick=2,occurrences=(('care',1),),after_debit=2,closing=2)
    _,new=revise(old,(l,),admitted=(*ad,l))
    assert new.state=='IDENTIFIED_WITHIN_BOUNDS'
    q=replace(p,discovery=new)
    assert compare(q,field((0,2),(2,0)),admitted=(*ad,l,new,q)).state=='MAPPED_RECIPE_CONTRADICTED'
    bad=replace(p.resources[0],unit='minute');q=replace(p,resources=(bad,))
    with pytest.raises(DiscoveryHold):compare(q,field((2,0),(0,2)),admitted=(*ad,bad,q))
    forged=replace(old,alternatives=old.alternatives[:1]);q=replace(p,discovery=forged)
    with pytest.raises(DiscoveryHold):compare(q,field((2,0),(0,2)),admitted=(*ad,forged,q))
    with pytest.raises(DiscoveryHold):compare(p,field((2,0),(0,2)),admitted=tuple(x for x in ad if x!=old.evidence[0]))

def test_incomplete_discovery_never_disproves_a_recipe():
    p,ad=fixture();old=p.discovery
    limited=discover(old.premise,old.evidence,admitted=ad,alternative_budget=1)
    q=replace(p,discovery=limited,alternative_budget=1)
    assert compare(q,field((2,2),(2,2)),admitted=(*ad,limited,q)).state=='UNSEARCHED_RECIPE_FAMILY'
