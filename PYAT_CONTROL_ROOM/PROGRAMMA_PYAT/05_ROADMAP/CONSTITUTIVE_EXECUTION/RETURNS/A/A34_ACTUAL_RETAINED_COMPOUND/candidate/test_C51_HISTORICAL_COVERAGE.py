from dataclasses import replace
import pytest
from mastra.families import Held, match
from C35_TARGET_FAMILY import capture
from C41_PRACTICE_CHANGE import (Identity, IndependentAnswer, ParticipantOffer,
    project_courses)
from test_C41_PRACTICE_CHANGE import joint
from test_C42_RIVAL_CHANGE import candidate, menu
from test_C49_COURSE_CONTINUATION import case


def mixed():
    s,f,m,_,courses=case(inactive=True)
    # One positive report slot belongs to an A=0 profile. The previously
    # active q may or may not occupy it, without any change in the law or
    # surviving explanatory signature. Future u needs that same slot.
    counts=joint({(0,1,0):1,(0,0,0):2,(0,0,1):1})
    for study in s: study.observations=counts
    a,b=tuple(replace(a,snapshot=capture(study)) for a,study in zip(m.premise.arms,s))
    p=replace(m.premise,arms=(a,b))
    old=candidate(a,'x',match(R=0)); same=candidate(b,'x',match(R=0))
    ident=Identity('x','x','SAME','independently admitted continuity')
    m,ad=menu(p,((old,),(same,)),(ident,))
    course=replace(courses[0],premise=p,coverage_budget=32)
    return s,f,m,(*ad,course,course.model),course


def test_same_signature_and_law_can_hide_blocked_historical_assignment():
    s,f,m,ad,c=mixed()
    r=project_courses(s,f,m,(c,),admitted=ad)
    row=r.courses[0]
    assert row.state=='POSSIBLE_FOR_EACH_EXPLANATORY_SIGNATURE'
    cover=row.research.coverage
    assert cover.quantifier=='FORALL_COMPATIBLE_PROJECTED_PASTS_EXISTS_CONTINUATION'
    assert len(cover.signatures)==1 and cover.signatures[0].state=='SOME_PASTS_SUPPORT_CONTINUATION'
    blocked=dict(cover.signatures[0].counterhistory)
    assert any(k[:3]==(1,'bearer','q') and n==1 for k,n in blocked.items())
    # A positive report profile for q occupies the sole positive slot.
    assert any(k[:3]==(1,'bearer','q') and k[4][k[3].index('R')]==1 and n==1 for k,n in blocked.items())
    probe=ParticipantOffer(1,'q',('R',),'independent historical local report')
    answer=IndependentAnswer(m.premise,probe,'ACTIVE_PROFILE',(0,),'test:q','independently admitted modeled answer')
    r=project_courses(s,f,m,(c,),admitted=(*ad,probe,answer),answers=(answer,))
    assert r.courses[0].research.coverage.signatures[0].state=='EVERY_PAST_SUPPORTS_CONTINUATION'
    assert r.courses[0].research.coverage.signatures[0].counterhistory is None
    assert r.historical.menu==m
    blocked_answer=replace(answer,values=(1,),receipt='test:q-positive')
    r=project_courses(s,f,m,(c,),admitted=(*ad,probe,blocked_answer),answers=(blocked_answer,))
    assert r.courses[0].state=='NO_COMPATIBLE_CONTINUATION'


def test_coverage_preserves_unsupported_signatures_and_budget_hold():
    s,f,m,ad,courses=case()
    c=replace(courses[0],coverage_budget=32)
    r=project_courses(s,f,m,(c,),admitted=(*ad,c))
    cover=r.courses[0].research.coverage
    assert {x.signature[1]:x.state for x in cover.signatures}=={
        'SAME':'NO_PAST_SUPPORTS_CONTINUATION','DISTINCT':'EVERY_PAST_SUPPORTS_CONTINUATION'}
    small=replace(c,coverage_budget=1)
    with pytest.raises(Held,match='incomplete historical continuation coverage'):
        project_courses(s,f,m,(small,),admitted=(*ad,small))
    legacy=replace(c,coverage_budget=0)
    r=project_courses(s,f,m,(legacy,),admitted=(*ad,legacy))
    assert r.courses[0].research.coverage is None
