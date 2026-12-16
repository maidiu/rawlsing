"""One C62/D24 reader; exact support and outer material liveness."""
from dataclasses import replace
import pytest
from mastra.families import Held, match
from mastra.field import Field, Activity, Record
from mastra.succession import Succession, identity
from mastra.participation import Participation, PracticeAnalogy
from C41_PRACTICE_CHANGE import (Continuation, ParticipantOffer, IndependentAnswer,
    DiscoverySpec, OriginSpec, Identity, Menu, prepare_learned)
import C58_OBSERVED_SUCCESSION as owner
from C58_OBSERVED_SUCCESSION import HistoricalItinerary, read_historical_itinerary, project_itinerary_courses
from C56_WORLD_MATERIAL import WorldRule, WorldMaterialSpec, WorldMaterialInput, prepare_world_material
from test_C49_COURSE_CONTINUATION import case
from test_C57_SUCCESSOR_COURSE import dated
from test_C61_HISTORICAL_ITINERARY import stage
from test_C43_LEARNED_REENTRY import Origin
from test_C56_WORLD_MATERIAL import controlled


def setup(learned=False, monkeypatch=None):
    s,f,m,ad,_=case(); p=m.premise; sources=(); prep=None
    if learned:
        import mastra.predict as predict
        monkeypatch.setattr(predict,'cells',lambda receipt: receipt.rows,raising=False)
        sources=(Origin('source-zero',0),Origin('source-one',1)); specs=[]
        for study,field in zip(s,f):
            row=[]
            for i,o in enumerate(sources):
                a=PracticeAnalogy(o.axes,o.receipt.ref,tuple(o.meanings[k] for k in o.axes),
                    'report',(('r','R',study.refs['R'],study.meanings['R']),),
                    study.basis,field.scope,(('work','p'),),'explicit hypothetical transfer')
                spec=DiscoverySpec(a,2); x=OriginSpec(i,spec); row.append(x);ad=(*ad,a,spec,x)
            specs.append(tuple(row))
        prep,_=prepare_learned(sources,s,f,p,tuple(specs),admitted=ad)
        ids=tuple(Identity(a.name,b.name,'SAME' if i==j else 'DISTINCT','explicit independent identity')
                  for i,a in enumerate(prep.candidates[0]) for j,b in enumerate(prep.candidates[1]))
        m=Menu(p,prep.candidates,ids,'reciprocal learned rivals')
        ad=(*ad,prep,m,*ids,*(c for row in prep.candidates for c in row),*(c.model for row in prep.candidates for c in row))
    old=f[1];before=dated(old,p.arms[1].record)
    g=Field('site','successor-course',3,{'hour':99},(
        Activity('new-visit',2,('u',),'independent new participation'),
        Activity('train',3,('p','firm'),'future training',uses={'hour':1},veto=('firm',)),
        Activity('care',3,('p',),'future care',uses={'hour':1})))
    rec=Record(g.scope,2,(('new-visit',True),),'independent later record');after=dated(g,rec)
    change=Succession(identity(before),identity(after),(('train','train'),('care','care')),
                      (('hour','hour'),),(),'independently admitted successor')
    p,ad=stage(old,m,before,after,change,(Participation('new-visit','u',match(A=0,R=0),'independent later profile'),),s[1],ad,())
    chain=HistoricalItinerary((p,),'independently admitted itinerary');ad=(*ad,chain)
    m=p.menu;base=m.premise.arms[1].model;courses=[]
    for act,v in [('train',1),('care',0)]:
        model=replace(base,axes=(('R',s[1].refs['R'],s[1].meanings['R']),),
                      links=(Participation(act,'p',match(R=v),'independent future profile'),))
        c=Continuation(m.premise,model,(act,),(),'explicit modeled continuity','independent course')
        courses.append(c);ad=(*ad,model,c)
    return s,f,ad,chain,tuple(courses),sources,prep


def test_future_inquiry_cannot_silently_lose_a_historical_signature(monkeypatch):
    s,f,ad,chain,cs,_,_=setup()
    baseline=project_itinerary_courses(s,f,chain,cs,admitted=ad)
    assert {w.identity for w in baseline.projection.historical.alternatives}=={'SAME','DISTINCT'}
    assert baseline.projection is baseline.courses
    original=owner.project_courses
    def truncated(*args,**kw):
        r=original(*args,**kw)
        return replace(r,historical=replace(r.historical,alternatives=r.historical.alternatives[:1]))
    monkeypatch.setattr(owner,'project_courses',truncated)
    with pytest.raises(Held,match='post-itinerary continuation changed historical support'):
        project_itinerary_courses(s,f,chain,cs,admitted=ad)
    monkeypatch.setattr(owner,'project_courses',original)
    m=chain.steps[-1].menu
    o=ParticipantOffer(1,'p',('R',),'independent final inquiry')
    a=IndependentAnswer(m.premise,o,'ACTIVE_PROFILE',(1,),'test:final','independently admitted final answer')
    refined=project_itinerary_courses(s,f,chain,cs,admitted=(*ad,o,a),answers=(a,))
    assert {w.identity for w in refined.projection.historical.alternatives}=={'DISTINCT'}
    assert {w.identity for w in refined.history.steps[-1].after.alternatives}=={'SAME','DISTINCT'}
    assert refined.projection.historical.answers==(a,)


def test_D24_compatible_entry_revalidates_origin_after_actual_projection(monkeypatch):
    s,f,ad,chain,cs,sources,prep=setup(True,monkeypatch)
    result=owner.read_learned_itinerary_courses(sources,s,f,prep,chain,cs,admitted=ad)
    assert result.projection is result.courses
    assert len(result.projection.historical.alternatives)==len(result.history.steps[-1].after.alternatives)
    original=owner.project_courses;completed=[]
    def drift(*args,**kwargs):
        r=original(*args,**kwargs);completed.append(r)
        sources[1].meanings['report']=replace(sources[1].meanings['report'],edition='changed')
        return r
    monkeypatch.setattr(owner,'project_courses',drift)
    with pytest.raises(Held,match='changed source practice interpretation'):
        owner.read_learned_itinerary_courses(sources,s,f,prep,chain,cs,admitted=ad)
    assert len(completed)==1


def test_world_authority_survives_outer_replay_or_holds(controlled,monkeypatch):
    s,f,ad,chain,cs,_,_=setup(); m=chain.steps[-1].menu
    current=read_historical_itinerary(s,f,chain,admitted=ad).current.fields[0]
    snap=controlled.select(True,0,'2026-09-01')
    spec=WorldMaterialSpec(current.scope,2,3,snap.snapshot_hash,controlled.catalog_hash,
        '2026-09-01','2026-09-01',
        (WorldRule('train','training_fee','ADD_TOKENS','hour','explicit modeled counterpart','same modeled unit'),),
        'explicit tick correspondence','independent modeled context')
    p=prepare_world_material(current,m.premise.arms[1].record,spec,controlled,snap,admitted=(*ad,spec))
    mat=WorldMaterialInput(p,snap);c=replace(cs[0],material=mat);ad=(*ad,spec,p,p.overlay,mat,c)
    assert project_itinerary_courses(s,f,chain,(c,),admitted=ad).courses.courses[0].state=='POSSIBLE_FOR_SOME_EXPLANATORY_SIGNATURES'
    original=owner.read_historical_itinerary; calls=[]
    def revoke(*args,**kwargs):
        result=original(*args,**kwargs);calls.append(result)
        if len(calls)==2: controlled.revoke('training_fee')
        return result
    monkeypatch.setattr(owner,'read_historical_itinerary',revoke)
    with pytest.raises(Held,match='world material permission frontier changed'):
        project_itinerary_courses(s,f,chain,(c,),admitted=ad)
    assert len(calls)==2
