from dataclasses import replace
import pytest
from mastra.families import Held, match
from mastra.field import Field, Activity, Record
from mastra.participation import Participation
from C41_PRACTICE_CHANGE import (Continuation, ContinuationChoice, Identity,
    project_courses, CourseContextScope, CourseContextInput, read_modeled_course_context)
from test_C41_PRACTICE_CHANGE import fixture, joint
from test_C42_RIVAL_CHANGE import candidate, menu


def complementary(same_activity=False):
    counts=joint({(0,1,0):2,(0,0,0):1,(0,0,1):1})
    s,f,p,_=fixture(counts,counts)
    a,b=p.arms
    g=Field('site','complementary-choice',2,{'hour':1},(
        Activity('work',1,('p',),'recorded work'),
        Activity('other',1,('q',),'recorded alternative'),
        Activity('reserve',1,('r',),'recorded extra bearer'),
        Activity('train',2,('u','firm'),'training',uses={'hour':1},veto=('firm',)),
        Activity('care',2,('u',),'care',uses={'hour':1})))
    rec=Record(g.scope,1,(('work',True),('other',True),('reserve',True)),
               'independent historical activities')
    model=replace(b.model,scope=g.scope,axes=tuple((k,s[1].refs[k],s[1].meanings[k]) for k in ('A','R')),
        links=(*b.model.links,Participation('reserve','r',match(A=1,R=0),'historical reserve')))
    b=replace(b,record=rec,model=model); p=replace(p,arms=(a,b)); f=(f[0],g)
    old=candidate(a,'x',match(R=0)); same=candidate(b,'x',match(R=0))
    ident=Identity('x','x','SAME','independently admitted continuity')
    m,ad=menu(p,((old,),(same,)),(ident,))
    courses=[]
    for act,v in [('train',1),('train' if same_activity else 'care',0)]:
        future=replace(model,axes=(('R',s[1].refs['R'],s[1].meanings['R']),),
            links=(Participation(act,'u',match(R=v),'independent future profile'),))
        c=Continuation(p,future,(act,),(),'fixed modeled profile','independent future alternative',coverage_budget=32)
        courses.append(c);ad=(*ad,future,c)
    choice=ContinuationChoice(p,(('positive',courses[0]),('negative',courses[1])),
                              'explicit alternative menu under same institution',coverage_budget=32)
    return s,f,m,(*ad,choice),tuple(courses),choice


@pytest.mark.parametrize('same_activity',[False,True])
def test_complementary_courses_cover_all_pasts_without_one_common_course(same_activity):
    s,f,m,ad,courses,choice=complementary(same_activity)
    result=project_courses(s,f,m,(*courses,choice),admitted=ad)
    assert len(result.historical.alternatives)==1
    assert [r.research.coverage.signatures[0].state for r in result.courses]==[
        'SOME_PASTS_SUPPORT_CONTINUATION','SOME_PASTS_SUPPORT_CONTINUATION',
        'EVERY_PAST_SUPPORTS_CONTINUATION']
    assert result.courses[-1].research.coverage.states_checked>=2
    w=result.courses[-1].research.alternatives[0].comparison.continuation
    assert w.member in ('positive','negative')
    assert dict(w.assignment)['u'][1]==int(w.member=='positive')
    scope=CourseContextScope('choice inquiry',m,(('local menu',choice),))
    view=read_modeled_course_context(CourseContextInput(scope,s,f,(*ad,scope)))
    assert view['courses'][0]['alternative_course_keys']==['positive','negative']
    assert view['courses'][0]['signatures'][0]['historical_coverage']=='EVERY_PAST_SUPPORTS_CONTINUATION'
    assert view['common_policy'] is None and view['route_probability'] is None
    assert 'assignment' not in repr(view)


def test_menu_cannot_choose_institutional_withdrawal_or_unadmitted_member():
    s,f,m,ad,courses,choice=complementary()
    withdrawn=replace(courses[0],withdrawn=('firm',))
    bad=replace(choice,courses=(('positive',withdrawn),('negative',courses[1])))
    with pytest.raises(Held,match='cannot vary independent controller'):
        project_courses(s,f,m,(bad,),admitted=(*ad,bad,withdrawn))
    with pytest.raises(Held,match='unadmitted prospective continuation'):
        project_courses(s,f,m,(choice,),admitted=tuple(x for x in ad if x!=courses[1]))
    small=replace(choice,coverage_budget=1)
    with pytest.raises(Held,match='incomplete historical continuation coverage'):
        project_courses(s,f,m,(small,),admitted=(*ad,small))
