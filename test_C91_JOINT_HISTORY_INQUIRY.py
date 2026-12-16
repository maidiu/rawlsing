from dataclasses import replace
from itertools import combinations,product
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C90_JOINT_TRAJECTORIES import Feature,prepare
from C91_JOINT_HISTORY_INQUIRY import Target,Offer,Inquiry,plan
from test_C90_JOINT_TRAJECTORIES import fixture as trajectory_fixture


def fixture():
    s,ad,f=trajectory_fixture(1,False);p=prepare(s,admitted=ad)
    a=Feature('A','gross-use',('care','care-hours'),'independently qualified gross measure')
    b=Feature('B','authorization',('access',('firm',)),'independently qualified authorization receipt')
    targets=(Target('A-use',1,a,'historical target'),Target('B-authorization',1,b,'historical target'))
    offers=(Offer('A',1,(a,),'available exact archival receipt'),Offer('B',1,(b,),'available exact archival receipt'),
            Offer('joint',1,(a,b),'one jointly available exact archival receipt'))
    q=Inquiry(p,targets,offers,'no inferred source access')
    return q,(*ad,p,a,b,*targets,*offers,q),f


def test_joint_packages_against_exhaustive_path_oracle():
    q,ad,f=fixture();p=plan(q,admitted=ad);g,=q.trajectories.graphs
    assert g.path_count==4
    paths=[(x,) for x in g.layers[0]]
    for es in g.edges:paths=[(*seq,b) for seq in paths for a,b in es if seq[-1]==a]
    def values(path):
        a,b=path[1];s,t=f.states[1][a[0]],f.states[1][b[0]]
        return (next(r.uses for r in s.recipes if r.practice=='care'),int(dict(t.rules)['access'].permits(('firm',))))
    rows=[values(x) for x in paths];oracle=[]
    for k in range(4):
        for subset in combinations(range(3),k):
            def observe(r):return tuple((r[i],) if i<2 else r for i in subset)
            if all(a==b or observe(a)!=observe(b) for a,b in product(rows,repeat=2)) and not any(set(x)<=set(subset) for x in oracle):oracle.append(subset)
    assert p.state=='SUFFICIENT_JOINT_ARCHIVAL_PACKAGES'
    assert set(p.packages)=={tuple(q.offers[i].key for i in x) for x in oracle}=={('joint',),('A','B')}
    assert dict(p.values)=={'A-use':(0,2),'B-authorization':(0,1)}
    assert p.obligations
    for kw in ({'pair_budget':1},{'frontier_budget':1},{'package_budget':1}):assert plan(q,admitted=ad,**kw).state.startswith('UNSEARCHED')


def test_unseparated_counterhistory_and_live_evidence():
    q,ad,_=fixture();r=replace(q,offers=q.offers[:1]);p=plan(r,admitted=(*ad,r))
    assert p.state=='UNSEPARATED_BY_OFFERED_JOINT_RECEIPTS' and p.counterhistory is not None
    assert p.counterhistory.left!=p.counterhistory.right and not p.counterhistory.separating
    for x in (q.offers[0],q.trajectories.search.evidence[0],q.trajectories):
        with pytest.raises(DiscoveryHold):plan(q,admitted=tuple(v for v in ad if v!=x))
    bad=replace(q.targets[0].feature,selector=('not-known','care-hours'));target=replace(q.targets[0],feature=bad);r=replace(q,targets=(target,))
    with pytest.raises(DiscoveryHold,match='unknown dated gross relation'):plan(r,admitted=(*ad,bad,target,r))
