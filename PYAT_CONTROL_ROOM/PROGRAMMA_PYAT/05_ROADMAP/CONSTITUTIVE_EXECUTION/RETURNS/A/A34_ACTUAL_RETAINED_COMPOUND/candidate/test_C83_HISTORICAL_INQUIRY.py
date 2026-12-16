from dataclasses import replace
from itertools import combinations,product
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C68_CONSTITUTIVE_INQUIRY import Access,_phase_band,_disjoint
from C72_HISTORICAL_FORMATION import discover_history
from C83_HISTORICAL_INQUIRY import Shift,FilingAccess,Inquiry,plan,_value,_sign
from test_C72_HISTORICAL_FORMATION import fixture


def inputs():
    h,ad=fixture();e=h.epochs[1];row=replace(e.ledgers[0],key='middle-solo',occurrences=(('care',1),),after_debit=None,closing=None)
    e=replace(e,ledgers=(*e.ledgers,row));h=replace(h,epochs=(h.epochs[0],e,h.epochs[2]));ad=(*ad,row,e,h)
    f=discover_history(h,admitted=ad)
    shifts=tuple(Shift(k,1,2,k,('care','care-hours'),(),'independent relation inquiry') for k in ('uses','yields'))+tuple(
        Shift(k,1,2,'authorization',('access',),(k,),'independent authority inquiry') for k in ('firm','union'))
    a=Access(row,('after_debit','closing'),'independent access to joint phase ledger')
    filings=tuple(FilingAccess(2,'access',(k,),'independent archive access') for k in ('firm','union'))
    q=Inquiry(f,shifts,(a,),filings,'historical questions, no interventions')
    return q,(*ad,f,*shifts,a,*filings,q)


def paths(f):
    p=[(x,) for x in f.layers[0]]
    for es in f.edges:p=[(*r,b) for r in p for a,b in es if a==r[-1]]
    return p


def oracle(q,offers):
    f=q.formation; seq=paths(f)
    def signature(p):
        return tuple(_sign(_value(f.states[1][p[1][0]],s)-_value(f.states[0][p[0][0]],s)) for s in q.shifts)
    def separates(p,r,selected):
        x,y=(f.states[1][k[1][0]] for k in (p,r));a=q.phases[0].ledger
        phases=tuple(k for k in ('after_debit','closing') if (2,'phase',a.key,k) in selected)
        if phases and _disjoint(_phase_band(a,x.recipes),_phase_band(a,y.recipes),a,phases):return True
        return any(dict(x.rules)[g.gate].permits(g.available)!=dict(y.rules)[g.gate].permits(g.available)
                   for g in q.filings if (g.tick,'filing',g.gate,g.available) in selected)
    out=[]
    for n in range(len(offers)+1):
        for sub in combinations(offers,n):
            s=frozenset(sub)
            if not any(t<=s for t in out) and all(signature(p)==signature(r) or separates(p,r,s) for p,r in combinations(seq,2)):
                out.append(s)
    return set(out)


def test_historical_joint_inquiry_matches_exhaustive_path_oracle():
    q,ad=inputs();p=plan(q,admitted=ad)
    assert p.state=='SUFFICIENT_HISTORICAL_WINDOW_LOCAL_PACKAGES'
    assert {frozenset(x) for x in p.packages}==oracle(q,p.offers)=={frozenset(p.offers)}
    assert len(p.offers)==4 and q.formation.path_count==36
    assert dict(p.directions)=={'uses':(-1,0),'yields':(0,1),'firm':(0,1),'union':(0,1)}
    # Remove one independently available phase or filing: a real pair of
    # complete compatible histories now survives every offered observation.
    for a in (replace(q,phases=(replace(q.phases[0],phases=('closing',)),)),replace(q,filings=q.filings[:1])):
        r=plan(a,admitted=(*ad,a,*a.phases));assert r.state=='UNSEPARATED_BY_WINDOW_LOCAL_OFFERS'
        assert not oracle(a,r.offers) and r.counterhistory.left in paths(q.formation) and r.counterhistory.right in paths(q.formation)
    assert plan(q,admitted=ad,pair_budget=1).state=='UNSEARCHED_PAIR_BUDGET'
    assert plan(q,admitted=ad,frontier_budget=1).state=='UNSEARCHED_FRONTIER_BUDGET'
    with pytest.raises(DiscoveryHold):plan(q,admitted=tuple(a for a in ad if a!=q.filings[0]))
    with pytest.raises(DiscoveryHold):plan(q,admitted=tuple(a for a in ad if a!=q.formation.intent.epochs[0].ledgers[0]))


def test_change_bound_can_settle_or_localize_without_selecting_path():
    q,ad=inputs();h=replace(q.formation.intent,max_changes=1);f=discover_history(h,admitted=(*ad,h))
    x=replace(q,formation=f);p=plan(x,admitted=(*ad,h,f,x));assert f.path_count==2
    assert {frozenset(s) for s in p.packages}==oracle(x,p.offers)
    assert all(len(s)==1 for s in p.packages)
    end=Shift('end',2,3,'authorization',('access',),('firm',),'end access shift')
    x=replace(q,formation=f,shifts=(*q.shifts,end));r=plan(x,admitted=(*ad,h,f,end,x))
    assert r.state=='SUFFICIENT_HISTORICAL_WINDOW_LOCAL_PACKAGES'
    assert {frozenset(s) for s in r.packages}=={frozenset(s) for s in p.packages}
