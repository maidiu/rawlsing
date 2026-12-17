from dataclasses import replace
from itertools import product
import pytest
from C67_MATERIAL_DISCOVERY import discover, Opportunity, Schedule, DiscoveryHold
from C69_CONTROL_CONSTITUTION import GatePremise, Decision, discover_gate, revise_gate, GateBinding, Constitution, compose
from test_C67_MATERIAL_DISCOVERY import setup


def gate():
    p=GatePremise('district','edition-1','access',4,('firm','union'),'bounded monotone authorization')
    def decision(k,actors,yes):
        return Decision(k,p,2,actors,yes,'independent authorization docket','complete availability census')
    ds=(decision('none',(),False),decision('both',p.actors,True))
    return p,ds,(p,*ds)


def test_joint_control_is_not_singleton_veto_or_survey_inference():
    p,ds,ad=gate(); q=discover_gate(p,ds,admitted=ad)
    assert q.state=='PLURAL_WITHIN_BOUNDS' and len(q.alternatives)==4
    firm=replace(ds[0],key='firm',available=('firm',))
    union=replace(ds[0],key='union',available=('union',))
    _,j=revise_gate(q,(firm,union),admitted=(*ad,q,firm,union))
    assert j.state=='IDENTIFIED_WITHIN_BOUNDS' and j.alternatives[0].coalitions==(('firm','union'),)
    _,or_=revise_gate(q,(replace(firm,authorized=True),replace(union,authorized=True)),
        admitted=(*ad,q,replace(firm,authorized=True),replace(union,authorized=True)))
    assert or_.alternatives[0].coalitions==(('firm',),('union',))
    bad=replace(ds[1],key='denied',authorized=False)
    assert discover_gate(p,(*ds,bad),admitted=(*ad,bad)).state=='INCONSISTENT_MONOTONE_GATE'
    assert discover_gate(p,ds,admitted=ad,alternative_budget=1).state=='UNSEARCHED'
    with pytest.raises(DiscoveryHold): discover_gate(p,ds,admitted=ad[:-1])


def test_exact_lattice_search_against_all_three_actor_boolean_functions():
    p=GatePremise('district','edition-1','access',4,('a','b','c'),'modeled monotonicity')
    names=lambda n:tuple(a for i,a in enumerate(p.actors) if n&(1<<i))
    for selected in [(),((0,False),(7,True)),((1,True),(6,False)),((3,True),(7,False))]:
        ds=tuple(Decision(str(i),p,1,names(i),v,'independent docket','complete census') for i,v in selected)
        q=discover_gate(p,ds,admitted=(p,*ds))
        expected={v for v in product((False,True),repeat=8)
                  if all(not v[i] or v[j] for i in range(8) for j in range(8) if i&j==i)
                  and all(v[i]==b for i,b in selected)}
        actual={tuple(r.permits(names(i)) for i in range(8)) for r in q.alternatives}
        assert actual==expected


def test_actual_field_collective_control_changes_reproduction_not_material_trace():
    pytest.importorskip('z3'); pytest.importorskip('mastra.field')
    p,row,ad=setup()
    solo=replace(row,key='solo',occurrences=(('care',1),),after_debit=2,closing=2)
    m=discover(p,(row,solo),admitted=(*ad,solo)); assert len(m.alternatives)==1
    a=Opportunity('work-6','work',6,('worker','firm'),(),'independent modeled work')
    b=Opportunity('care-7','care',7,('worker','child'),(),'independent modeled care')
    s=Schedule(p,'future',(('care-hours',0),),(a,b),'shared reproduction account')
    g,ds,ga=gate(); d=discover_gate(g,ds,admitted=ga)
    bind=GateBinding(d,a.key,5,'office','admitted application of gate')
    c=Constitution(m,s,(bind,),'independently admitted product hypothesis')
    full=(*ad,solo,m,a,b,s,*ga,d,bind,c)
    family=compose(c,admitted=full)
    assert len(family.cases)==4
    by={x.rules[0][1].coalitions:x.field for x in family.cases}
    single=by[(('firm','union'),)]; alternate=by[(('firm',),('union',))]
    assert single.options((b.key,)).state==alternate.options((b.key,)).state=='FEASIBLE'
    assert single.options((b.key,),withdrawn=('firm',)).state=='BLOCKED_IN_MODEL'
    assert alternate.options((b.key,),withdrawn=('firm',)).state=='FEASIBLE'
    assert alternate.options((b.key,),withdrawn=('firm','union')).state=='BLOCKED_IN_MODEL'
    assert alternate.options((b.key,)).cuts==(frozenset(('firm','union')),)
    assert len([x for x in alternate.rules if x==a.key])==1
    assert dict(alternate.rules[a.key].yields)=={'care-hours':2}
    assert compose(c,admitted=full,family_budget=1).state=='UNSEARCHED'
    other=GateBinding(d,b.key,5,'office','same shared institutional gate at care opportunity')
    repeated=replace(c,gates=(bind,other))
    same=compose(repeated,admitted=(*full,other,repeated))
    assert len(same.cases)==4 and all(x.rules[0][1]==x.rules[1][1] for x in same.cases)
    revised=replace(ds[0],key='firm',available=('firm',))
    narrower=discover_gate(g,(*ds,revised),admitted=(*ga,revised))
    conflicting=replace(other,discovery=narrower); bad2=replace(c,gates=(bind,conflicting))
    with pytest.raises(DiscoveryHold,match='conflicting discovery'):
        compose(bad2,admitted=(*full,revised,narrower,conflicting,bad2))
    wrong=replace(bind,grant_tick=6); bad=replace(c,gates=(wrong,))
    with pytest.raises(DiscoveryHold): compose(bad,admitted=(*full,wrong,bad))
