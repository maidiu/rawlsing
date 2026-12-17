"""Controlled branch frontier and exact common witness conservation."""
from types import SimpleNamespace as N
from dataclasses import replace
import pytest
from C139_BRANCHING_PROFILE_LIFE import Edge,Plan,_compose,_topology
from test_C136_CONTINUING_PROFILE_LIFE import fixtures

def branch_fixture(monkeypatch):
    import C139_BRANCHING_PROFILE_LIFE as m
    monkeypatch.setattr(m,'episode_id',lambda e:e.id)
    _,edge,pair,a,b,b2,c=fixtures()
    def episode(k):return N(id=k,scope=(k,))
    def make(history,episodes):
        q=N(demand=N(history=history))
        local=N(base=N(family=N(state='COMPLETE_BOUNDED_FORWARD_HISTORY',levels=(tuple(episode(x) for x in episodes),))))
        return q,local
    root=N(root='root',stages=(N(parent_id='origin'),))
    qa,la=make(root,('a','other-parent','unoffered'))
    h1=N(root='root',stages=(*root.stages,N(parent_id='a')))
    h2=N(root='root',stages=(*root.stages,N(parent_id='other-parent')))
    qb,lb=make(h1,('b','b-unoffered'));qd,ld=make(h2,('d',))
    h3=N(root='root',stages=(*h1.stages,N(parent_id='b')))
    h4=N(root='root',stages=(*h2.stages,N(parent_id='d')))
    qc,lc=make(h3,('c',));qe,le=make(h4,('e',))
    def rule(x,y):
        return N(earlier_profile_plan=x,later_profile_plan=y,
                 temporal_plan=N(left=N(demand=x.demand),right=N(demand=y.demand)))
    r1,r2,r3,r4=rule(qa,qb),rule(qa,qd),rule(qb,qc),rule(qd,qe)
    def wrap(r,l,v,w):
        x=pair(w);x.rule=r;x.base=N(profile_readings=(l,v));x.visited=1
        return x
    d=replace(b,episode='d');e=replace(c,episode='e');other=replace(a,episode='other-parent')
    p1=wrap(r1,la,lb,edge('a','b',(a,),(b,b2)))
    p2=wrap(r2,la,ld,edge('other-parent','d',(other,),(d,)))
    p3=wrap(r3,lb,lc,edge('b','c',(b2,),(c,)))
    p4=wrap(r4,ld,le,edge('d','e',(d,),(e,)))
    plan=Plan(((qa,),(qb,qd),(qc,qe)),((Edge(0,0,r1),Edge(0,1,r2)),
                (Edge(0,0,r3),Edge(1,1,r4))),'conditional two material futures')
    return plan,((la,),(lb,ld),(lc,le)),((p1,p2),(p3,p4))

def test_both_branches_and_unsearched_predecessor(monkeypatch):
    p,locals,pairs=branch_fixture(monkeypatch)
    out=_compose(p,locals,pairs,join_budget=20,path_budget=20)
    assert out.state=='PARTIAL_UNSEARCHED_MATERIAL_FRONTIER'
    assert [x.route for x in out.leaves]==[(0,0,0),(0,1,1)]
    assert [x.chain.paths[0].nodes[-1][0] for x in out.leaves]==['c','e']
    assert [x.chain.paths[0].grade for x in out.leaves]==[
        'CONDITIONAL_HISTORY_UNRESOLVED','ALL_LOCAL_PATHS_QUALIFIED']
    assert {(x.cut,x.episode,x.state) for x in out.unsearched}=={
        (0,'unoffered','UNSEARCHED_NO_CONTINUATION_PREMISE'),
        (1,'b-unoffered','UNSEARCHED_NO_CONTINUATION_PREMISE')}
    assert out.pair_visits==4 and out.join_visits==2
    assert out.selected is out.trajectory_probability is None

def test_branch_holds_and_no_cross_lineage(monkeypatch):
    from C67_MATERIAL_DISCOVERY import DiscoveryHold
    p,locals,pairs=branch_fixture(monkeypatch)
    out=_compose(p,locals,pairs,join_budget=1,path_budget=20)
    assert out.state=='HELD_GLOBAL_BRANCH_BUDGET' and not out.leaves
    out=_compose(p,locals,pairs,join_budget=20,path_budget=1)
    assert out.state=='HELD_GLOBAL_BRANCH_BUDGET' and not out.leaves
    bad=replace(p,edges=(p.edges[0],(replace(p.edges[1][0],left=1),p.edges[1][1])))
    with pytest.raises(DiscoveryHold):_topology(bad,20)
    with pytest.raises(DiscoveryHold):_topology(p,4)
    pairs[1][0].base.profile_readings=(locals[1][1],locals[2][0])
    with pytest.raises(DiscoveryHold):_compose(p,locals,pairs,join_budget=20,path_budget=20)
