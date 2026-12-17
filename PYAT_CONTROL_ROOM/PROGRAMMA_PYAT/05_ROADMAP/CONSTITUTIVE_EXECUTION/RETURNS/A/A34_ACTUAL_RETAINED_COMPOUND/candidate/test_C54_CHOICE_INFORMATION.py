from dataclasses import replace
import pytest
from mastra.families import Held
from C41_PRACTICE_CHANGE import (ChoiceInformation, ParticipantOffer, MaterialOffer,
    IndependentAnswer, project_courses, CourseContextScope, CourseContextInput,
    read_modeled_course_context)
from test_C53_CHOICE_COVERAGE import complementary


def inquiry():
    s,f,m,ad,cs,choice=complementary()
    profile=ParticipantOffer(1,'q',('R',),'independent modeled historical profile offer')
    fixed=MaterialOffer(1,('work',),'independent occurrence offer')
    spec=ChoiceInformation(m.premise,(profile,fixed),1,'modeled decision office',
                           'explicit hypothetical disclosure at historical cut')
    c=replace(choice,information=spec)
    return s,f,m,(*ad,profile,fixed,spec,c),c,profile,fixed


def test_information_can_make_complementary_choice_available_without_acquiring_answer():
    s,f,m,ad,c,profile,fixed=inquiry()
    r=project_courses(s,f,m,(c,),admitted=ad).courses[0].research.coverage
    assert r.signatures[0].state=='EVERY_PAST_SUPPORTS_CONTINUATION'
    info=r.information
    assert info.quantifier=='FORALL_OBSERVATION_CLASSES_EXISTS_MEMBER_FORALL_CLASS_PASTS_EXISTS_ROUTE'
    assert tuple(p.offers for p in info.minimal)==((profile,),)
    assert tuple(p.offers for p in info.maximal_failures)==((fixed,),)
    assert {cl.common_members for cl in info.minimal[0].classes}=={('positive',),('negative',)}
    assert info.maximal_failures[0].classes[0].common_members==()
    assert c.information.offers==(profile,fixed)
    scope=CourseContextScope('information inquiry',m,(('local choice',c),))
    view=read_modeled_course_context(CourseContextInput(scope,s,f,(*ad,scope)))
    grade=view['courses'][0]['choice_information']
    assert grade['minimal_packages']==[[0]] and grade['state']=='SUFFICIENT_PACKAGES'
    assert 'HYPOTHETICAL' in grade['grade'] and 'ACQUIRED' in grade['grade']
    assert 'answers' not in repr(grade) and 'common_members' not in repr(grade)
    assert view['common_policy'] is None
    # After an independently admitted answer a common member is sufficient
    # with no additional inquiry. No acquisition from the spec was implied.
    answer=IndependentAnswer(m.premise,profile,'ACTIVE_PROFILE',(0,),'test:q','test-only answer')
    r=project_courses(s,f,m,(c,),admitted=(*ad,answer),answers=(answer,)).courses[0].research.coverage
    assert tuple(p.offers for p in r.information.minimal)==((),)
    assert r.information.minimal[0].classes[0].common_members==('positive',)


def test_no_observation_package_can_rescue_a_blocked_historical_state():
    s,f,m,ad,c,profile,fixed=inquiry()
    members=tuple((k,replace(member,withdrawn=('firm',))) for k,member in c.courses)
    blocked=replace(c,courses=members)
    ad=(*ad,blocked,*(member for _,member in members))
    r=project_courses(s,f,m,(blocked,),admitted=ad).courses[0].research.coverage
    assert r.signatures[0].state=='SOME_PASTS_SUPPORT_CONTINUATION'
    assert not r.information.minimal
    assert r.information.maximal_failures[0].offers==(profile,fixed)
    assert any(not cl.common_members for cl in r.information.maximal_failures[0].classes)


def test_choice_information_scope_clock_and_budget_are_not_inferred():
    s,f,m,ad,c,profile,fixed=inquiry()
    spec=c.information
    for bad in (replace(spec,available_at=2),replace(spec,available_at=0),replace(spec,audience='')):
        q=replace(c,information=bad)
        with pytest.raises(Held,match='unadmitted predecision choice information'):
            project_courses(s,f,m,(q,),admitted=(*ad,bad,q))
    with pytest.raises(Held,match='unadmitted predecision choice information'):
        project_courses(s,f,m,(c,),admitted=tuple(x for x in ad if x!=spec))
    small=replace(spec,package_budget=1); q=replace(c,information=small)
    with pytest.raises(Held,match='incomplete predecision information search'):
        project_courses(s,f,m,(q,),admitted=(*ad,small,q))
