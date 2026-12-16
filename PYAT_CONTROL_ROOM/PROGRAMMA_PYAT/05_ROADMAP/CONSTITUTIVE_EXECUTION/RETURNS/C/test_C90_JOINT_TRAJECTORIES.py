from dataclasses import replace
from itertools import product
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold, Opportunity, Schedule
from C69_CONTROL_CONSTITUTION import Constitution, GateBinding
from C72_HISTORICAL_FORMATION import discover_history
from C73_RELATIONAL_POSITIONS import TerminalIntent
from C74_INTERPENETRATION import Component, IdentityMap, JoinIntent, compose
from C89_JOINT_HISTORY_DISCOVERY import Feature as TerminalFeature, Evidence as TerminalEvidence, Search as TerminalSearch, prepare as terminal_prepare
from C90_JOINT_TRAJECTORIES import Cut,Feature,Evidence,Search,prepare,receive
from test_C72_HISTORICAL_FORMATION import fixture as history


def fixture(changes=2,coupled=True):
    h,ad=history();h=replace(h,max_changes=changes);ad=(*ad,h);f=discover_history(h,admitted=ad);m,g=f.discoveries[-1];p=m.premise;ad=(*ad,f,m,*g)
    comps=[]
    for n in ('A','B'):
        a=Opportunity('care-7','care',7,('worker',n),(),'modeled local care')
        sc=Schedule(p,n,(('care-hours',0),),(a,),'explicit common stock')
        binding=GateBinding(g[0],a.key,6,'office','independent modeled authorization')
        c=Constitution(m,sc,(binding,),'independent terminal reproduction');t=TerminalIntent(f,c,'modeled terminal carry')
        ident=IdentityMap(n,(('care-hours','common-hours'),),(('care-7',n+':care'),),
                          (('worker','worker'),(n,n),('firm','firm'),('union','union'),('office','office')),(),'explicit shared material correspondence')
        comp=Component(t,ident);comps.append(comp);ad=(*ad,a,sc,binding,c,t,ident,comp)
    fs=tuple(TerminalFeature(n,'gross-yield',('care','care-hours'),'explicit common unit') for n in ('A','B'))
    e=TerminalEvidence('terminal',fs,((2,2),),'dated witness','terminal agreement only')
    s=TerminalSearch(tuple(comps),(e,),'bounded joint terminal support');ad=(*ad,*fs,e,s)
    p=terminal_prepare(s,admitted=ad);ad=(*ad,p)
    cuts=tuple(Cut((k,k),'independently admitted local epoch alignment') for k in (1,2,3))
    fs=tuple(Feature(n,'gross-use',('care','care-hours'),'explicit gross comparison') for n in ('A','B'))
    e=Evidence('middle',1,fs,((0,0),(1,1),(2,2)) if coupled else tuple(product(range(3),repeat=2)),'independent dated relation','middle production support')
    t=Search(p,cuts,(e,),'bounded aligned trajectory conjunction')
    return t,(*ad,*cuts,*fs,e,t),f


def test_joint_trajectory_graph_matches_full_path_oracle_and_composes():
    t,ad,f=fixture();p=prepare(t,admitted=ad);g,=p.graphs
    assert p.state=='COMPLETE_BOUNDED_JOINT_TRAJECTORIES' and len(p.rows)==1
    # Full path oracle, with no endpoint approximation.
    paths=[(n,) for n in f.layers[0]]
    for es in f.edges:paths=[(*seq,b) for seq in paths for a,b in es if seq[-1]==a]
    def gross(seq):return next(r.uses for r in f.states[1][seq[1][0]].recipes if r.practice=='care')
    expected=sum(gross(a)==gross(b) for a,b in product(paths,repeat=2))
    assert 0<g.path_count==expected<len(paths)**2
    assert len(g.layers)==3 and len(g.edges)==2
    r=receive(p,admitted=(*ad,p),warrant='independent joint trajectory support')
    j=JoinIntent('joint','trajectory',4,t.terminal.search.components,None,'common modeled prospective field',(),r)
    full=(*ad,p,r,j);case,=compose(j,admitted=full).cases
    assert case.origins==p.rows and case.field.options(('A:care','B:care')).state=='FEASIBLE'
    with pytest.raises(DiscoveryHold):compose(j,admitted=tuple(x for x in full if x!=t.evidence[0]))
    for kw in ({'node_budget':1},{'edge_budget':1}):
        q=prepare(t,admitted=ad,**kw);assert q.state=='UNSEARCHED' and not q.graphs and not q.rows
        with pytest.raises(DiscoveryHold):receive(q,admitted=(*ad,q),warrant='bounded')


def test_same_endpoints_do_not_imply_joint_history():
    t,ad,_=fixture();fs=tuple(Feature(n,'transition-change',(),'exact modeled transition count') for n in ('A','B'))
    e=Evidence('change',1,fs,((0,0),),'joint evidence','no first transition change');e2=replace(e,key='contradiction',allowed=((1,1),))
    s=replace(t,evidence=(*t.evidence,e,e2));p=prepare(s,admitted=(*ad,*fs,e,e2,s));g,=p.graphs
    assert p.state=='COMPLETE_BOUNDED_JOINT_TRAJECTORIES' and not p.rows and g.path_count==0
    r=receive(p,admitted=(*ad,*fs,e,e2,s,p),warrant='independently admitted modeled incompatibility')
    j=JoinIntent('joint','trajectory',4,t.terminal.search.components,None,'common modeled prospective field',(),r)
    assert compose(j,admitted=(*ad,*fs,e,e2,s,p,r,j)).state=='NO_COMPATIBLE_JOINT_CONSTITUTION'
    cut=replace(t.cuts[1],ticks=(2,3));s2=replace(t,cuts=(t.cuts[0],cut,t.cuts[2]))
    with pytest.raises(DiscoveryHold,match='epoch alignment'):prepare(s2,admitted=(*ad,cut,s2))


def test_joint_path_evidence_selects_supported_lineages_without_choosing_history():
    from test_C89_JOINT_HISTORY_DISCOVERY import fixture as terminal_fixture
    j,ad,s=terminal_fixture();p=terminal_prepare(s,admitted=ad);ad=(*ad,p)
    cuts=tuple(Cut((k,k),'admitted aligned dates') for k in (1,2))
    fs=tuple(Feature(n,'transition-change',(),'exact modeled transition') for n in ('A','B'))
    e=Evidence('change',1,fs,((0,0),),'independent no-change evidence','modeled joint transition constraint')
    t=Search(p,cuts,(e,),'explicit joint trajectory hypothesis');ad=(*ad,*cuts,*fs,e,t)
    q=prepare(t,admitted=ad)
    assert len(q.graphs)==2 and len(q.rows)==1 and sorted(g.path_count for g in q.graphs)==[0,1]
    r=receive(q,admitted=(*ad,q),warrant='independent prospective carry')
    root=replace(j,historical_compatibility=r);case,=compose(root,admitted=(*ad,q,r,root)).cases
    assert case.origins==q.rows
    for f in q.rows[0].choices:
        assert any(('care',)==l and ('assist',)==rr for _,_,kinds in f.lineage for k,groups in kinds if k=='practices' for l,rr in groups)
