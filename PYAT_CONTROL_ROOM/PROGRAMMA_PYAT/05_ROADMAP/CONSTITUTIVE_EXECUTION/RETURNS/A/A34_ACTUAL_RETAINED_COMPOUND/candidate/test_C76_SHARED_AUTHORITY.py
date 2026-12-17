from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C69_CONTROL_CONSTITUTION import GatePremise,Decision,GateBinding,Constitution
from C72_HISTORICAL_FORMATION import GateEvidence,discover_history
from C73_RELATIONAL_POSITIONS import TerminalIntent
from C74_INTERPENETRATION import SharedAuthority,compose
from test_C75_PARTICIPATION_BRIDGE import material


def test_distinct_authorities_on_one_productive_act():
    j,ad=material();components=[]
    for index,comp in enumerate(j.components):
        t=comp.terminal;c=t.constitution;old=t.formation;ep=old.intent.epochs[0]
        # Each separately observed office admits the same physical act under
        # a different independently specified controller gate.
        actor=('firm','union')[index];g=GatePremise(c.material.premise.site,c.material.premise.regime,
            'office-'+actor,4,(actor,),'separate local authority')
        ds=(Decision('deny-'+actor,g,ep.tick,(),False,'local denial','complete census'),
            Decision('grant-'+actor,g,ep.tick,(actor,),True,'local grant','complete census'))
        ge=GateEvidence(g,ds);e=replace(ep,gates=(ge,));h=replace(old.intent,epochs=(e,))
        ad=(*ad,g,*ds,ge,e,h);formation=discover_history(h,admitted=ad);m,gs=formation.discoveries[-1]
        b=GateBinding(gs[0],'work-6',5,'office','same act requires local office grant')
        c=Constitution(m,c.schedule,(b,),'independent terminal regime')
        t=TerminalIntent(formation,c,'carry local permission and recipe')
        # All ordinary identities conserved; both authorities are known
        # local names only when they actually participate in the component.
        needed={v for o in c.schedule.opportunities for v in (*o.parties,*o.veto)}|{actor,'office'}
        ident=replace(comp.identities,parties=tuple((v,v) for v in sorted(needed)))
        comp=replace(comp,terminal=t,identities=ident)
        components.append(comp);ad=(*ad,formation,m,*gs,b,c,t,ident,comp)
    base=replace(j,components=tuple(components))
    with pytest.raises(DiscoveryHold,match='conflicting shared activity'):compose(base,admitted=(*ad,base))
    q=SharedAuthority('common-work',('home-A','home-B'),'distinct independently warranted permissions for one act')
    x=replace(base,conjunctions=(q,));full=(*ad,x,q)
    case,=compose(x,admitted=full).cases;f=case.field
    assert f.rules['common-work'].yields['common-hours']==2
    assert len(f.rules['common-work'].requires)==2
    assert f.options(('home-A:care',)).state=='FEASIBLE'
    assert f.options(('home-A:care',),withdrawn=('firm',)).state=='BLOCKED_IN_MODEL'
    assert f.options(('home-A:care',),withdrawn=('union',)).state=='BLOCKED_IN_MODEL'
    assert set(f.options(('home-A:care',)).cuts)=={frozenset(('firm',)),frozenset(('union',))}
    assert f.options(('home-A:care','home-B:care')).state=='BLOCKED_IN_MODEL'
    with pytest.raises(DiscoveryHold):compose(x,admitted=full[:-1])
    wrong=replace(q,components=('home-A','elsewhere'));y=replace(x,conjunctions=(wrong,))
    with pytest.raises(DiscoveryHold):compose(y,admitted=(*full,wrong,y))
