from dataclasses import replace
import pytest
from mastra.families import Held, Inconsistent, match
from C41_PRACTICE_CHANGE import (IndependentAnswer, ParticipantOffer, MaterialOffer,
    Identity, Menu, revise_rivals, compare_rivals, prepare_learned, revise_learned)
from test_C41_PRACTICE_CHANGE import fixture, joint
from test_C42_RIVAL_CHANGE import candidate, menu
from test_C43_LEARNED_REENTRY import setup


def inquiry():
    counts=joint({(0,1,0):1,(0,1,1):1,(0,0,0):2})
    s,f,p,_=fixture(counts,counts)
    a,b=p.arms
    old=candidate(a,'x',match(R=0))
    after=(candidate(b,'x',match(R=0)),candidate(b,'y',match(R=1)))
    ids=(Identity('x','x','SAME','same hypothesis'),Identity('x','y','DISTINCT','different hypothesis'))
    m,ad=menu(p,((old,),after),ids)
    probe=ParticipantOffer(1,'p',('R',),'independently authorized hypothetical local record inquiry')
    ans=IndependentAnswer(p,probe,'ACTIVE_PROFILE',(1,),'independent:1','test-only exact modeled record')
    return s,f,m,(*ad,probe,ans),probe,ans


def test_answer_revises_rivals_not_independent_premises():
    s,f,m,ad,probe,ans=inquiry()
    r=revise_rivals(s,f,m,admitted=ad,new_answers=(ans,),offers=(probe,))
    assert r.before.disposition=='SAME_RULE_COMPATIBLE'
    assert r.before.packages==((probe,),)
    assert r.after.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert r.after.identification=='ALREADY_IDENTIFIED'
    assert r.before.menu==r.after.menu==m
    assert r.before.answers==() and r.after.answers==(ans,)
    assert len(r.eliminated)==len(r.retained)==1
    assert r.after.baseline.arms[1][2]['p'][1]==1
    # The other admissible answer preserves the same rule; the offer itself
    # did not select the explanation.
    other=replace(ans,values=(0,),receipt='independent:2')
    r2=revise_rivals(s,f,m,admitted=(*ad,other),new_answers=(other,),offers=(probe,))
    assert r2.after.disposition=='SAME_RULE_COMPATIBLE'
    assert r2.after.alternatives[0].identity=='SAME'
    assert r2.eliminated==r.retained


def test_independent_conflict_and_unavailable_answer_not_theory_refutation():
    s,f,m,ad,probe,ans=inquiry()
    with pytest.raises(Held,match='unadmitted or unmatched'):
        compare_rivals(s,f,m,admitted=ad[:-1],answers=(ans,))
    for bad,msg in ((replace(ans,state='UNKNOWN',values=()),'invalid independent participant'),
                    (replace(ans,values=(7,)),'outside exact local domain'),
                    (replace(ans,premise=replace(m.premise,warrant='other')),'unmatched independent')):
        with pytest.raises(Held,match=msg):
            compare_rivals(s,f,m,admitted=(*ad,bad),answers=(bad,))
    conflicting=replace(ans,receipt='independent:conflict',values=(0,))
    with pytest.raises(Inconsistent,match='before rival profiles'):
        revise_rivals(s,f,m,admitted=(*ad,conflicting),prior_answers=(ans,),new_answers=(conflicting,))
    inactive=replace(ans,state='INACTIVE',values=(),receipt='independent:inactive')
    with pytest.raises(Inconsistent,match='before rival profiles'):
        compare_rivals(s,f,m,admitted=(*ad,inactive),answers=(inactive,))
    with pytest.raises(Held,match='duplicate independent answer receipt'):
        compare_rivals(s,f,m,admitted=ad,answers=(ans,ans))
    with pytest.raises(Held,match='new independent answers required'):
        revise_rivals(s,f,m,admitted=ad,prior_answers=(ans,),new_answers=(ans,))


def test_independent_material_answer_can_refute_entire_menu_not_baseline():
    s,f,m,ad,probe,ans=inquiry()
    # No hypothetical report rule covers the independently observed active
    # profile in this restricted menu. Baseline practice remains possible.
    narrowed=replace(m,candidates=(m.candidates[0],m.candidates[1][:1]),identities=m.identities[:1])
    r=revise_rivals(s,f,narrowed,admitted=(*ad,narrowed),new_answers=(ans,))
    assert r.after.disposition=='NO_SURVIVING_HYPOTHESIS'
    assert not r.after.alternatives and r.after.baseline
    o=MaterialOffer(1,('work',),'independent dated occurrence inquiry')
    yes=IndependentAnswer(m.premise,o,'OCCURRENCE',(True,),'record:work','confirmed work')
    r=revise_rivals(s,f,m,admitted=(*ad,o,yes),new_answers=(yes,))
    assert not r.eliminated and r.after.answers==(yes,)
    no=replace(yes,values=(False,),receipt='record:no-work')
    with pytest.raises(Inconsistent,match='before rival profiles'):
        revise_rivals(s,f,m,admitted=(*ad,o,no),new_answers=(no,))


def test_learned_revision_revalidates_origin_and_keeps_menu(monkeypatch):
    sources,s,f,p,specs,ad=setup(monkeypatch)
    prep,_=prepare_learned(sources,s,f,p,specs,admitted=ad)
    left,right=(row[0] for row in prep.candidates)
    i=Identity(left.name,right.name,'DISTINCT','independently admitted test distinction')
    m=Menu(p,prep.candidates,(i,),'test learned menu')
    o=ParticipantOffer(1,'p',('R',),'independent local profile offer')
    ans=IndependentAnswer(p,o,'ACTIVE_PROFILE',(1,),'record:profile','qualified test answer')
    ad=(*ad,prep,m,i,left,right,left.model,right.model,o,ans)
    rev=revise_learned(sources,s,f,prep,m,admitted=ad,new_answers=(ans,))
    assert rev.after.menu==rev.before.menu==m and rev.after.answers==(ans,)
    assert not rev.eliminated
    sources[1].meanings['report']=replace(sources[1].meanings['report'],edition='changed')
    with pytest.raises(Held,match='changed source practice interpretation'):
        revise_learned(sources,s,f,prep,m,admitted=ad,new_answers=(ans,))
