"""Actual cold retained learned origins through two owner successions and future inquiry."""
from dataclasses import replace
from time import perf_counter
import pytest
import test_C48_NATIVE_REVISION as fixture
from test_d21_retained_future import cold_source
from test_d22_retained_successor import dated
from mastra.families import Held,match
from mastra.field import Field,Activity,Record
from mastra.succession import Succession,identity
from mastra.participation import Participation
from C41_PRACTICE_CHANGE import Continuation,IndependentAnswer,ParticipantOffer
from C55_MATERIAL_OVERLAY import FutureChange,FutureOverlay
from C58_OBSERVED_SUCCESSION import (prepare_observed,prepare_historical_revision,
    HistoricalItinerary,read_learned_historical_itinerary,project_itinerary_courses)
from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next.pre553_source_relations import SourceRelationResolver,SourceRelationAuthorizationError,SourceRelationIntegrityError
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry


def stage(field,menu,before,after,change,links,study,ad,prior=()):
    ad=(*ad,before,after,*after.records,change)
    material=prepare_observed(field,menu.premise.arms[1].record,before,after,change,admitted=ad)
    extra=replace(menu.premise.arms[1].model,scope=material.joined_scope,
        axes=tuple((k,study.refs[k],study.meanings[k]) for k in sorted({k for l in links for k in l.profile.axes})),links=links)
    ad=(*ad,material,extra)
    p=prepare_historical_revision(field,menu,material,extra,admitted=ad,prior_answers=prior,
        continuity='explicit independently admitted hypothetical profile and calibration continuity')
    n=p.menu;ad=(*ad,p,n,n.premise,*(a.record for a in n.premise.arms),*(a.model for a in n.premise.arms),
        *(c for row in n.candidates for c in row),*(c.model for row in n.candidates for c in row),*p.answers,*(a.offer for a in p.answers))
    return p,ad


def test_actual_retained_itinerary_then_courses(tmp_path,monkeypatch):
    t=perf_counter();monkeypatch.setattr(fixture,'source',cold_source)
    sources,studies,fields,learned,menu,ad,probe,positive,negative,es,resolvers=fixture.native_context(tmp_path,with_courses=True)
    f=studies[1];old=fields[1];before=dated(old,menu.premise.arms[1].record)
    one,two=canonical_json('1'),canonical_json('0')
    # Independently admitted later record that does not yet discriminate the rivals.
    new=Field('C48-site','successor-one',5,{'new-hour':99},(
        Activity('new-visit',3,('p',),'independent modeled visit'),
        Activity('later-train',4,('p','firm'),'later training'),
        Activity('future-service',5,('p',),'future provision',uses={'new-hour':1})))
    rec=Record(new.scope,3,(('new-visit',True),),'independent generated first successor record');after=dated(new,rec)
    change=Succession(identity(before),identity(after),(('train','later-train'),('care',None)),(('new-hour','hour'),),(),'admitted account and practice correspondence')
    p,ad=stage(old,menu,before,after,change,(Participation('new-visit','p',match(A=one),'independent modeled visit classification'),),f,ad)
    first=HistoricalItinerary((p,),'first accepted institutional itinerary');ad=(*ad,first)
    r=read_learned_historical_itinerary(sources,studies,fields,learned,first,admitted=ad)
    assert {x.identity for x in r.steps[-1].after.alternatives}=={'SAME','DISTINCT'}
    # An independently admitted later answer constrains practice A, not report B;
    # it must remain bound to its original cut through the next succession.
    offer=ParticipantOffer(1,'p',('A',),'independent first successor profile inquiry')
    answer=IndependentAnswer(p.menu.premise,offer,'ACTIVE_PROFILE',(one,),'test:visit-profile','independent modeled answer')
    ad=(*ad,offer,answer)
    new2=Field('C48-site','successor-two',5,{'later-hour':99},(
        Activity('final-train',4,('p','firm'),'independent recorded successor training'),
        Activity('final-service',5,('p',),'independent future public provision',uses={'later-hour':1})))
    rec2=Record(new2.scope,4,(('final-train',True),),'independent generated second successor record');after2=dated(new2,rec2)
    change2=Succession(identity(r.current),identity(after2),(('later-train','final-train'),('future-service','final-service')),(('later-hour','hour'),),(),'admitted second account and practice correspondence')
    p2,ad=stage(r.current.fields[0],p.menu,r.current,after2,change2,(Participation('final-train','p',match(B=two),'independent modeled training classification'),),f,ad,(answer,))
    chain=HistoricalItinerary((p,p2),'exact continuing institutional itinerary');ad=(*ad,chain)
    q=p2.menu.premise;b=q.arms[1]
    model=replace(b.model,axes=(('B',f.refs['B'],f.meanings['B']),),links=(Participation('final-service','p',match(B=two),'independently admitted future provision profile'),))
    course=Continuation(q,model,('final-service',),(),'explicit modeled profile continuity','independently admitted future provision')
    overlay=FutureOverlay(b.record.scope,b.record.through,(FutureChange('final-service',True,(('hour',1),),'separately admitted future charge'),),'independent modeled restriction')
    blocked=replace(course,material=overlay);ad=(*ad,model,course,overlay,blocked)
    # Deliberately corrupt the captured intermediate solver. The post-itinerary
    # course reader must reconstruct from root rather than use this object.
    import z3 as z
    saved=r.current.fields[0];saved.solver.add(z.And(saved.choices['work'],z.Not(saved.choices['work'])))
    result=project_itinerary_courses(studies,fields,chain,(course,blocked),admitted=ad,answers=p2.answers,sources=sources,learned=learned)
    assert result.history.current.fields[0] is not saved
    assert {x.identity for x in result.history.steps[-1].after.alternatives}=={'DISTINCT'}
    assert result.courses.historical.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert result.courses.historical.answers==p2.answers and p2.answers[0].offer.through==3
    assert tuple(c.state for c in result.courses.courses)==('POSSIBLE_FOR_EACH_EXPLANATORY_SIGNATURE','NO_COMPATIBLE_CONTINUATION')
    assert dict(result.history.current.records[0].decisions)=={'work':True,'new-visit':True,'final-train':True}
    assert result.history.current.fields[0].initial=={'hour':1}
    for alt in result.courses.courses[0].research.alternatives:
        assert {'work','new-visit','final-train','final-service'}<=alt.comparison.continuation.route.activities
    # Independently admitted original-menu course cannot be promoted to final cut.
    wrong=replace(course,premise=menu.premise)
    with pytest.raises(Held,match='does not bind current historical premise'):
        project_itinerary_courses(studies,fields,chain,(wrong,),admitted=(*ad,wrong),answers=p2.answers,sources=sources,learned=learned)
    # Revoke only after the actual final course computation. The complete
    # invocation must still check original learned evidence before returning.
    import C58_OBSERVED_SUCCESSION as owner
    project=owner.project_courses; completed=[]
    def revoke_after_projection(*args,**kwargs):
        projected=project(*args,**kwargs);completed.append(projected)
        resolvers[1][0]=SourceRelationResolver(relations=(),authority_registry=AuthorityRegistry(()))
        return projected
    monkeypatch.setattr(owner,'project_courses',revoke_after_projection)
    with pytest.raises((Held,SourceRelationAuthorizationError,SourceRelationIntegrityError)):
        project_itinerary_courses(studies,fields,chain,(course,),admitted=ad,answers=p2.answers,sources=sources,learned=learned)
    assert len(completed)==1
    assert all(s.calls==0 for s in sources) and all(not e['path'].exists() for e in es)
    print('D24', [s.after.disposition for s in result.history.steps],[c.state for c in result.courses.courses], 'retained account',result.history.current.fields[0].initial,'seconds',round(perf_counter()-t,3),flush=True)
