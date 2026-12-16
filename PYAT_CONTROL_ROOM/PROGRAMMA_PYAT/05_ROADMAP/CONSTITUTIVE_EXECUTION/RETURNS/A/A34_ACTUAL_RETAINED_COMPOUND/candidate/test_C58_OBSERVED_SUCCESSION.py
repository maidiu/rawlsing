from dataclasses import replace
import pytest
from mastra.families import Held, Inconsistent, match
from mastra.field import Field, Activity, Record
from mastra.succession import Succession, identity
from mastra.participation import Participation
from C41_PRACTICE_CHANGE import IndependentAnswer, ParticipantOffer, compare_rivals
from C58_OBSERVED_SUCCESSION import prepare_observed, prepare_historical_revision, read_historical_revision
from test_C49_COURSE_CONTINUATION import case
from test_C57_SUCCESSOR_COURSE import dated


def setup():
    s,f,m,ad,_=case(); old=f[1]; b=m.premise.arms[1]
    before=dated(old,b.record)
    new=Field('site','successor-observed',2,{},(
        Activity('new-train',2,('p','firm'),'new independent institutional practice'),
        Activity('new-visit',2,('u',),'new independent provision')))
    rec=Record(new.scope,2,(('new-train',True),('new-visit',True)),'independent modeled later register')
    after=dated(new,rec)
    change=Succession(identity(before),identity(after),(('train','new-train'),('care',None)),(),(),
                      'explicit successor practice correspondence')
    offer=ParticipantOffer(1,'u',('R',),'independent earlier activity inquiry')
    answer=IndependentAnswer(m.premise,offer,'INACTIVE',(),'earlier:receipt','explicit earlier inactivity')
    ad=(*ad,before,after,rec,change,offer,answer)
    material=prepare_observed(old,b.record,before,after,change,admitted=ad)
    extra=replace(b.model,scope=material.joined_scope,axes=tuple((k,s[1].refs[k],s[1].meanings[k]) for k in ('A','R')),
                  links=(Participation('new-train','p',match(R=1),'independent later practice classification'),
                         Participation('new-visit','u',match(A=0,R=0),'independent later participation')))
    ad=(*ad,material,extra)
    p=prepare_historical_revision(old,m,material,extra,admitted=ad,prior_answers=(answer,),
                                 continuity='fixed hypothetical profile and calibration across this modeled continuation')
    newm=p.menu; ad=(*ad,p,newm,newm.premise,*(a.model for a in newm.premise.arms),
                   *(a.record for a in newm.premise.arms),*(c for row in newm.candidates for c in row),
                   *(c.model for row in newm.candidates for c in row),*p.answers,*(a.offer for a in p.answers))
    return s,f,m,ad,p


def test_new_independent_record_tests_prior_rivals_without_reinterpreting_old_inactivity():
    s,f,m,ad,p=setup()
    r=read_historical_revision(s,f,p,admitted=ad)
    assert {x.identity for x in r.before.alternatives}=={'SAME','DISTINCT'}
    assert {x.identity for x in r.after.alternatives}=={'DISTINCT'}
    assert r.after.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert {k[1] for k in r.eliminated}=={'SAME'} and {k[1] for k in r.retained}=={'DISTINCT'}
    assert p.answers[0].offer.through==1 and p.answers[0].receipt==p.original_answers[0].receipt
    assert 'u' not in r.before.alternatives[0].comparison.arms[1][2]
    assert 'u' in r.after.alternatives[0].comparison.arms[1][2]
    assert dict(p.material.record.decisions)=={'work':True,'other':True,'visit':False,'new-train':True,'new-visit':True}
    assert f[1].scope==m.premise.arms[1].record.scope


def test_admission_and_earlier_cut_are_substantive():
    s,f,m,ad,p=setup()
    with pytest.raises(Held,match='independent historical revision admission'):
        read_historical_revision(s,f,p,admitted=tuple(x for x in ad if x!=p))
    wrong=replace(p.extra,links=(replace(p.extra.links[0],activity='work'),))
    with pytest.raises(Held,match='unbound intervening'):
        prepare_historical_revision(f[1],m,p.material,wrong,admitted=(*ad,wrong),continuity=p.continuity)
    # Retiming the earlier inactivity to the new receiving cut is contradictory.
    from C58_OBSERVED_SUCCESSION import _resolve
    joined=_resolve(f[1],m.premise.arms[1].record,p.material,ad)
    o=replace(p.answers[0].offer,through=None); a=replace(p.answers[0],offer=o)
    with pytest.raises(Inconsistent,match='recorded practice premises'):
        compare_rivals(s,(f[0],joined),p.menu,admitted=(*ad,o,a),answers=(a,))
