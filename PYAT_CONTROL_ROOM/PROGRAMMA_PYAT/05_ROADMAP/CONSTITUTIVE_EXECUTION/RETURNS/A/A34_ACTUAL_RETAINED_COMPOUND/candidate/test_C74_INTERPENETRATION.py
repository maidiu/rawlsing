from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import Opportunity,Schedule,DiscoveryHold
from C69_CONTROL_CONSTITUTION import GateBinding,Constitution
from C72_HISTORICAL_FORMATION import discover_history
from C73_RELATIONAL_POSITIONS import TerminalIntent
from C74_INTERPENETRATION import IdentityMap,Component,JoinIntent,compose
from test_C72_HISTORICAL_FORMATION import fixture


def test_interpenetrating_households_share_one_account_and_one_production_act():
    pytest.importorskip('z3');pytest.importorskip('mastra.field')
    h,ad=fixture();h=replace(h,epochs=(h.epochs[0],),max_changes=0);ad=(*ad,h)
    f=discover_history(h,admitted=ad);m,gs=f.discoveries[-1];p=m.premise
    # Different local institutions rely on ONE physical resource stock and
    # two different competing care activities. Shared activity identity is
    # explicitly supplied and semantically equal (ungated, no duplicate output).
    components=[];ad=(*ad,f,m,*gs)
    for name,child in (('home-A','child'),('home-B','elder')):
        work=Opportunity('work-6','work',6,('worker','firm'),(),'same observed production')
        care=Opportunity('care-7','care',7,('worker',child),(),'competing reproduction')
        optional=Opportunity('care-9','care',9,('worker',child),(),'later gated care')
        s=Schedule(p,name,(('care-hours',0),),(work,care,optional),'shared actual stock premise')
        b=GateBinding(gs[0],optional.key,8,'office','separate prospective authorization')
        c=Constitution(m,s,(b,),'conditional constitution')
        t=TerminalIntent(f,c,'terminal law carried prospectively')
        ident=IdentityMap(name,(('care-hours','common-hours'),),
             ((work.key,'common-work'),(care.key,name+':care'),(optional.key,name+':later')),
             tuple((v,v) for v in ('worker','firm',child,'union','office')),(),
             'same stock and production act; distinct needs')
        comp=Component(t,ident);components.append(comp);ad=(*ad,work,care,optional,s,b,c,t,ident,comp)
    j=JoinIntent('joint','shared',4,tuple(components),None,'complete bounded cross-field product')
    out=compose(j,admitted=(*ad,j));case,=out.cases;field=case.field
    assert field.initial['common-hours']==0
    assert field.rules['common-work'].yields['common-hours']==2
    assert len([k for k in field.rules if k=='common-work'])==1
    assert field.capacity({'child':(('home-A:care',),),'elder':(('home-B:care',),)})==(1,1)
    assert field.options(('home-A:care','home-B:care')).state=='BLOCKED_IN_MODEL'
    assert field.options(('home-A:care',)).state==field.options(('home-B:care',)).state=='FEASIBLE'
    assert len(case.origins)==2
    bad=replace(components[1].identities,resources=());wrong=replace(components[1],identities=bad)
    q=replace(j,components=(components[0],wrong))
    with pytest.raises(DiscoveryHold):compose(q,admitted=(*ad,bad,wrong,q))
