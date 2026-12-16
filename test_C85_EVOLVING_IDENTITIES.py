from dataclasses import replace
from itertools import combinations
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold, RecipeDomain, Opportunity, Schedule
from C69_CONTROL_CONSTITUTION import Decision, GateBinding, Constitution
from C72_HISTORICAL_FORMATION import Lineage, Continuity, HistoryIntent, GateEvidence, Epoch, discover_history
from C73_RELATIONAL_POSITIONS import TerminalIntent, fields
from C83_HISTORICAL_INQUIRY import Shift, Inquiry, plan
from test_C72_HISTORICAL_FORMATION import fixture


def renamed(birth=False):
    old,ad=fixture();a=old.epochs[0];p=a.material;r=replace(p.resources[0],key='new-hours',account='new-household')
    practices={'care':'assist','work':'labor'}
    ds=tuple(replace(d,practice=practices[d.practice],resource=r.key) for d in p.domains)
    if birth:ds=(*ds,RecipeDomain('support',r.key,(0,0),(0,0),'independent explicit new practice domain'))
    p=replace(p,regime='new-era',resources=(r,),domains=ds)
    ledgers=tuple(replace(row,key='new-'+row.key,regime=p.regime,tick=2,resource=r.key,
                          occurrences=tuple((practices[k],n) for k,n in row.occurrences)) for row in a.ledgers)
    g=a.gates[0].premise;names={'firm':'company','union':'collective'}
    actors=('collective','company')+ (('public',) if birth else ())
    g=replace(g,regime=p.regime,gate='recognition',actors=actors)
    # Complete independently stipulated synthetic decision records; new public
    # controller is in the roster but the old joint gate remains necessary.
    dd=tuple(Decision('new-'+str(i),g,2,c,{'company','collective'}<=set(c),
                      'independent generated ruling','complete availability census')
             for i,c in enumerate(c for n in range(len(actors)+1) for c in combinations(actors,n)))
    ge=GateEvidence(g,dd);e=Epoch(2,p,ledgers,(ge,),'independent new dated evidence')
    L=lambda x,y:Lineage(tuple(x),tuple(y),'independently warranted relation continuity')
    rs=(L(('care-hours',),(r.key,)),);ac=(L(('household',),('new-household',)),)
    ps=tuple(L((x,),(y,)) for x,y in practices.items())+((L((),('support',)),) if birth else ())
    gates=(L(('access',),('recognition',)),);ctrl=tuple(L((x,),(y,)) for x,y in names.items())+((L((),('public',)),) if birth else ())
    c=Continuity(1,2,rs,ac,ps,gates,ctrl,'explicit adjacent relation identity, not physical stock transfer')
    h=HistoryIntent(old.site,(a,e),0,'dated identity correspondence','bounded product',(c,))
    return h,(*ad,r,*ds,p,*ledgers,g,*dd,ge,e,*rs,*ac,*ps,*gates,*ctrl,c,h)


def test_exact_rename_preserves_history_and_actual_terminal_material():
    pytest.importorskip('z3');pytest.importorskip('mastra.field')
    h,ad=renamed();f=discover_history(h,admitted=ad)
    assert f.path_count==1 and f.minimum_changes==0 and not f.identity_changes[0].changes
    q=Shift('gross',1,2,'uses',('assist','new-hours'),(),'explicit corresponding practice inquiry')
    q2=Shift('authority',1,2,'authorization',('recognition',),('company',),'explicit corresponding office inquiry')
    i=Inquiry(f,(q,q2),(),(),'same relations under renamed identities')
    read=plan(i,admitted=(*ad,f,q,q2,i));assert read.state=='DETERMINATE_SHIFT_VECTOR'
    assert dict(read.directions)=={'gross':(0,),'authority':(0,)}
    m,gs=f.discoveries[-1];p=m.premise
    work=Opportunity('labor-6','labor',6,('worker','company'),(),'independent modeled production')
    care=Opportunity('assist-7','assist',7,('worker','child'),(),'independent modeled reproduction')
    s=Schedule(p,'prospective',(('new-hours',0),),(work,care),'explicit terminal stocks')
    g=GateBinding(gs[0],work.key,5,'office','explicit terminal authorization')
    c=Constitution(m,s,(g,),'terminal product hypothesis')
    t=TerminalIntent(f,c,'explicit prospective carry, not inferred stock transfer')
    (case,hist),=fields(t,admitted=(*ad,f,m,*gs,work,care,s,g,c,t))
    assert len(hist)==1 and case.field.options((care.key,)).state=='FEASIBLE'
    assert case.field.options((care.key,),withdrawn=('company',)).state=='BLOCKED_IN_MODEL'
    with pytest.raises(DiscoveryHold):discover_history(h,admitted=tuple(x for x in ad if x!=h.continuities[0].accounts[0]))


def test_birth_is_not_zero_or_pure_rename_and_changed_roster_is_constitutive():
    h,ad=renamed(True);f=discover_history(h,admitted=ad)
    assert f.state=='NO_HISTORY_WITHIN_CHANGE_BOUND'
    h=replace(h,max_changes=1);ad=(*ad,h);f=discover_history(h,admitted=ad)
    assert f.path_count==1 and f.minimum_changes==1
    shape=f.identity_changes[0].changes
    assert ('practices',(),('support',)) in shape and ('controllers',(),('public',)) in shape
    assert any(x[0]=='gate-controller-roster' for x in shape)
    q=Shift('birth',1,2,'uses',('support','new-hours'),(),'not a comparable old practice')
    i=Inquiry(f,(q,),(),(),'historical birth cannot be recoded as earlier zero')
    with pytest.raises(DiscoveryHold,match='no comparable predecessor'):plan(i,admitted=(*ad,f,q,i))
    q=Shift('public',1,2,'authorization',('recognition',),('public',),'new controller')
    i=replace(i,shifts=(q,))
    with pytest.raises(DiscoveryHold,match='no comparable predecessor'):plan(i,admitted=(*ad,f,q,i))
    c=replace(h.continuities[0],practices=h.continuities[0].practices[:-1]);bad=replace(h,continuities=(c,))
    with pytest.raises(DiscoveryHold,match='incomplete practices'):discover_history(bad,admitted=(*ad,c,bad))


def test_resource_unit_conversion_not_inferred():
    h,ad=renamed();e=h.epochs[-1];r=replace(e.material.resources[0],unit='minute')
    p=replace(e.material,resources=(r,));e=replace(e,material=p);h=replace(h,epochs=(h.epochs[0],e))
    with pytest.raises(DiscoveryHold,match='changed unit'):discover_history(h,admitted=(*ad,r,p,e,h))
