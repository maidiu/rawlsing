from dataclasses import replace
import pytest
from mastra.families import Held, match
from mastra.field import Field, Activity, Record
from mastra.succession import Succession, identity
from mastra.participation import Participation
from C41_PRACTICE_CHANGE import IndependentAnswer, ParticipantOffer
from C58_OBSERVED_SUCCESSION import (prepare_observed, prepare_historical_revision,
    HistoricalItinerary, read_historical_itinerary)
from test_C49_COURSE_CONTINUATION import case
from test_C57_SUCCESSOR_COURSE import dated


def stage(field,m,before,after,change,extra_links,study,ad,prior):
    ad=(*ad,before,after,*after.records,change)
    material=prepare_observed(field,m.premise.arms[1].record,before,after,change,admitted=ad)
    extra=replace(m.premise.arms[1].model,scope=material.joined_scope,
        axes=tuple((k,study.refs[k],study.meanings[k]) for k in sorted({k for l in extra_links for k in l.profile.axes})),
        links=extra_links)
    ad=(*ad,material,extra)
    p=prepare_historical_revision(field,m,material,extra,admitted=ad,prior_answers=prior,
                                  continuity='explicit fixed modeled calibration and profiles through this cut')
    n=p.menu;ad=(*ad,p,n,n.premise,*(a.record for a in n.premise.arms),*(a.model for a in n.premise.arms),
                 *(c for row in n.candidates for c in row),*(c.model for row in n.candidates for c in row),
                 *p.answers,*(a.offer for a in p.answers))
    return p,ad


def test_replayed_two_successors_preserve_origin_and_dated_answers():
    s,f,m,ad,_=case(); old=f[1]; b=m.premise.arms[1]
    o=ParticipantOffer(1,'u',('R',),'earlier activity query')
    a=IndependentAnswer(m.premise,o,'INACTIVE',(),'test:old-inactivity','independent modeled record')
    ad=(*ad,o,a);before=dated(old,b.record)
    g=Field('site','second',3,{},(Activity('new-visit',2,('u',),'new provision'),
              Activity('later-train',3,('p','firm'),'future training')))
    r=Record(g.scope,2,(('new-visit',True),),'independent second cut');after=dated(g,r)
    change=Succession(identity(before),identity(after),(('train','later-train'),('care',None)),(),(),'second rule')
    p,ad=stage(old,m,before,after,change,(Participation('new-visit','u',match(A=0,R=0),'independent second profile'),),s[1],ad,(a,))
    one=HistoricalItinerary((p,),'first exact itinerary');ad=(*ad,one)
    first=read_historical_itinerary(s,f,one,admitted=ad)
    assert {x.identity for x in first.steps[0].after.alternatives}=={'SAME','DISTINCT'}
    # An additional independently admitted answer at the intermediate cut.
    o2=ParticipantOffer(1,'u',('R',),'new activity query')
    a2=IndependentAnswer(p.menu.premise,o2,'ACTIVE_PROFILE',(0,),'test:middle-active','independent modeled record')
    ad=(*ad,o2,a2);prior=(*p.answers,a2)
    g2=Field('site','third',3,{},(Activity('final-train',3,('p','firm'),'new training'),))
    r2=Record(g2.scope,3,(('final-train',True),),'independent third cut');after2=dated(g2,r2)
    change2=Succession(identity(first.current),identity(after2),(('later-train','final-train'),),(),(),'third rule')
    p2,ad=stage(first.current.fields[0],p.menu,first.current,after2,change2,
                (Participation('final-train','p',match(R=1),'independent third profile'),),s[1],ad,prior)
    chain=HistoricalItinerary((p,p2),'exact continuing itinerary');ad=(*ad,chain)
    result=read_historical_itinerary(s,f,chain,admitted=ad)
    assert result.steps[0].after.menu==p.menu and result.steps[1].before.menu==p.menu
    assert {x.identity for x in result.steps[-1].after.alternatives}=={'DISTINCT'}
    assert tuple(a.offer.through for a in p2.answers)==(1,2)
    assert tuple(a.receipt for a in p2.answers)==('test:old-inactivity','test:middle-active')
    assert result.current.fields[0] is not p2.material.before.fields[0]
    assert dict(result.current.records[0].decisions)=={'work':True,'other':True,'visit':False,'new-visit':True,'final-train':True}
    assert f[1].scope==m.premise.arms[1].record.scope
    with pytest.raises(Held,match='admitted observed itinerary'):
        read_historical_itinerary(s,f,chain,admitted=tuple(x for x in ad if x!=chain))
    bad=replace(p2,original_answers=(a2,));invalid=HistoricalItinerary((p,bad),'omits inherited answer')
    with pytest.raises(Held,match='omitted or changed predecessor evidence'):
        read_historical_itinerary(s,f,invalid,admitted=(*ad,bad,invalid))
    # The saved intermediate object is not the live replay substrate.
    # Mutating its solver must not change the reconstructed history.
    import z3 as z
    first.current.fields[0].solver.add(z.And(first.current.fields[0].choices['work'],z.Not(first.current.fields[0].choices['work'])))
    again=read_historical_itinerary(s,f,chain,admitted=ad)
    assert {x.identity for x in again.steps[-1].after.alternatives}=={'DISTINCT'}
