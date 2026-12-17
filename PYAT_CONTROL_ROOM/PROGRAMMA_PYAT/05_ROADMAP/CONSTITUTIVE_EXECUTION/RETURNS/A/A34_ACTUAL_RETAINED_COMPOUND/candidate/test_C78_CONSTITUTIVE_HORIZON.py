from dataclasses import replace
import pytest
import z3 as z
from mastra.field import Record
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C69_CONTROL_CONSTITUTION import Decision,Filing,FilingMenu,GateBinding,Constitution
from C72_HISTORICAL_FORMATION import GateEvidence,discover_history
from C73_RELATIONAL_POSITIONS import TerminalIntent,Claim,fields
from C74_INTERPENETRATION import SharedAuthority
from C78_CONSTITUTIVE_HORIZON import Office,News,Inquiry,prepare,read
from test_C75_PARTICIPATION_BRIDGE import material


def joint():
    j,ad=material();components=[];selected=[]
    for comp in j.components:
        t=comp.terminal;c=t.constitution;old=t.formation;ep=old.intent.epochs[0]
        ge,=ep.gates
        # Retain only observed no-controller denial and both-controller grant;
        # neither singleton law is assumed as the actual regime.
        e=replace(ep,gates=(replace(ge,decisions=ge.decisions[:2]),));h=replace(old.intent,epochs=(e,))
        ad=(*ad,*e.gates,e,h);formation=discover_history(h,admitted=ad);m,gs=formation.discoveries[-1]
        b=GateBinding(gs[0],'work-6',5,'office','independently warranted work grant')
        a=Filing('firm',('firm',),'firm channel');u=Filing('union',('union',),'union channel')
        menu=FilingMenu(b,(a,u),'exact offered successful grant channels')
        c=Constitution(m,c.schedule,(b,),'terminal regime',(menu,))
        t=TerminalIntent(formation,c,'prospective local law')
        comp=replace(comp,terminal=t);components.append(comp);ad=(*ad,formation,m,*gs,b,a,u,menu,c,t,comp)
        cases=fields(t,admitted=ad)
        selected.append({x.rules[0][1].coalitions:x.field.scope for x,_ in cases})
    # An EXPLICIT conditional joint compatibility hypothesis, not a learned
    # claim that either law actually holds or that AND/OR are impossible.
    compatibility=tuple(tuple(s[( (a,), )] for s in selected) for a in ('firm','union'))
    q=SharedAuthority('common-work',('home-A','home-B'),'both local institutions authorize one physical act')
    j=replace(j,components=tuple(components),compatibility=compatibility,conjunctions=(q,))
    return j,(*ad,q,j)


def test_no_perfect_foresight_from_discovered_law():
    # Only the existing test-only C31 bridge extends the local native libz3
    # binding. Under official z3py no installation is needed.
    if not hasattr(z,'substitute'):
        from C31_HORIZON_TEST_BRIDGE import install
        install()
    j,ad=joint();p=prepare(j,admitted=ad);ad=(*ad,p)
    assert len(p.scenarios)==2
    records=tuple(Record(s.scope,4,(),'independently stipulated pre-activity cut') for s in p.scenarios)
    offices=tuple(Office(k,'office' if ':filing:' in k else 'worker','explicit decision jurisdiction') for k,_ in p.jurisdiction)
    claim=Claim('care','worker',(('home-A:care',),),'reproductive need')
    i=Inquiry(p,records,offices,(),(claim,),((),),'conditional local policy problem');ad=(*ad,*records,*offices,claim,i)
    x=read(i,admitted=ad).prospects[0][1]
    assert x.security.retrospective==(1,1) and x.security.guaranteed_same==0
    notice=News('office-news',5,'office',tuple((s.scope,v) for s,v in zip(p.scenarios,('firm','union'))),(),
                'independently stipulated timely local legal notice')
    y=replace(i,notices=(notice,));full=(*ad,notice,y)
    r=read(y,admitted=full).prospects[0][1]
    assert r.security.guaranteed_same==1 and r.security.exhaustive and r.instructions
    assert set(r.security.cuts)=={frozenset(('firm',)),frozenset(('union',))}
    for rules in r.instructions:
        f=next(k for k in rules if ':filing:firm' in k.key)
        assert f.decide({0:'firm'}) and not f.decide({0:'union'})
    for altered in (replace(notice,at=6),replace(notice,audience='worker')):
        n=replace(i,notices=(altered,));assert read(n,admitted=(*ad,altered,n)).prospects[0][1].security.guaranteed_same==0
    with pytest.raises(DiscoveryHold):read(y,admitted=full[:-2]+(y,))
    bad=replace(notice,contents=notice.contents[:-1]);n=replace(i,notices=(bad,))
    with pytest.raises(DiscoveryHold):read(n,admitted=(*ad,bad,n))
