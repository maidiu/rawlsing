from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C74_INTERPENETRATION import JoinIntent,compose
from C91_JOINT_HISTORY_INQUIRY import plan
from C92_JOINT_HISTORY_REVISION import Answer,Batch,prepare,receive,compatibility
from test_C91_JOINT_HISTORY_INQUIRY import fixture


def advance(p,answers,ad,prior=None):
    b=Batch(p,tuple(answers),'independently warranted joint answer batch');ad=(*ad,*answers,b)
    q=prepare(b,admitted=ad,prior=prior);ad=(*ad,q,q.search,*q.derived)
    r=receive(q,admitted=ad);return r,(*ad,r,r.after)


def test_cumulative_joint_receipts_contract_full_paths_and_reach_field():
    q,ad,_=fixture();p=plan(q,admitted=ad);ad=(*ad,p)
    a=Answer(q.offers[0],(2,),'independent gross receipt','qualified exact coefficient')
    b=Answer(q.offers[1],(0,),'independent gate receipt','qualified exact authorization')
    missing=replace(b,values=None,receipt='unavailable archive receipt')
    r,ad=advance(p,(a,missing),ad)
    assert r.contraction=='STRICT_PATH_CONTRACTION' and r.after.graphs[0].path_count==2 and r.unavailable==('B',)
    assert r.completed_packages==() and dict(r.values)=={'A-use':(2,),'B-authorization':(0,1)}
    s,ad=advance(p,(a,b),ad,r)
    assert s.after.graphs[0].path_count==1 and s.completed_packages==(('A','B'),)
    assert dict(s.values)=={'A-use':(2,),'B-authorization':(0,)}
    for old,new in zip(r.after.graphs[0].edges,s.after.graphs[0].edges):assert set(new)<=set(old)
    rel=compatibility(s,admitted=ad,warrant='independent revised prospective carry')
    j=JoinIntent('joint','revision',4,s.before.search.terminal.search.components,None,'joint modeled field',(),rel)
    full=(*ad,rel,j);case,=compose(j,admitted=full).cases
    assert case.origins==s.after.rows and case.field.options(('A:care','B:care')).state=='FEASIBLE'
    for x in (a,b,r,s.prepared.derived[0]):
        with pytest.raises(DiscoveryHold):compose(j,admitted=tuple(v for v in full if v!=x))
    with pytest.raises(DiscoveryHold,match='omitted'):advance(p,(b,),ad,s)


def test_atomic_joint_answer_contradiction_and_missingness():
    q,ad,_=fixture();p=plan(q,admitted=ad);ad=(*ad,p)
    a=Answer(q.offers[2],(2,0),'joint source receipt','qualified atomic pair')
    r,ad=advance(p,(a,),ad)
    assert r.after.graphs[0].path_count==1 and r.completed_packages==( ('joint',), )
    partial=replace(a,values=(2,));bad=Batch(p,(partial,),'invalid marginal answer to joint receipt')
    with pytest.raises(DiscoveryHold,match='atomic joint receipt'):prepare(bad,admitted=(*ad,partial,bad))
    unavailable=replace(a,values=None);s,ad=advance(p,(unavailable,),ad)
    assert s.contraction=='SAME_COMPLETE_PATH_SUPPORT' and s.after.graphs[0].path_count==4
    contrad=Answer(q.offers[0],(0,),'independent contradictory gross receipt','qualified gross witness')
    t,ad=advance(p,(a,contrad),ad,r)
    assert t.contraction=='ALL_MODELED_JOINT_HISTORIES_DEFEATED' and not t.after.rows
