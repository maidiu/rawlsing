from dataclasses import replace
import pytest
from mastra.families import Held, match
from mastra.field import Field, Activity, Record
from mastra.participation import Participation
from C41_PRACTICE_CHANGE import (Continuation, IndependentAnswer, ParticipantOffer,
    Identity, project_courses)
from test_C41_PRACTICE_CHANGE import fixture, joint
from test_C42_RIVAL_CHANGE import candidate, menu


def case(inactive=False):
    counts=joint({(0,1,0):1,(0,1,1):1,(0,0,0):2})
    s,f,p,_=fixture(counts,counts)
    a,b=p.arms
    person='u' if inactive else 'p'
    g=Field('site','after-course',2,{'hour':1},(
        Activity('work',1,('p',),'recorded work'),
        Activity('other',1,('q',),'recorded alternative'),
        Activity('visit',1,('u',),'historically absent visit'),
        Activity('train',2,(person,'firm'),'training route',uses={'hour':1},veto=('firm',)),
        Activity('care',2,(person,),'care route',uses={'hour':1})))
    rec=Record(g.scope,1,(('work',True),('other',True),('visit',False)),'independent history')
    model=replace(b.model,scope=g.scope,links=(*b.model.links,
                  Participation('visit','u',match(A=1),'independent hypothetical correspondence')))
    b=replace(b,record=rec,model=model); p=replace(p,arms=(a,b)); f=(f[0],g)
    old=candidate(a,'x',match(R=0)); after=(candidate(b,'x',match(R=0)),candidate(b,'y',match(R=1)))
    ids=(Identity('x','x','SAME','same hypothesis'),Identity('x','y','DISTINCT','different hypothesis'))
    m,ad=menu(p,((old,),after),ids)
    courses=[]
    for act,v in [('train',1),('care',0)]:
        future=replace(model,axes=(('R',s[1].refs['R'],s[1].meanings['R']),),
                       links=(Participation(act,person,match(R=v),'independent future profile'),))
        c=Continuation(p,future,(act,),(),'explicit fixed modeled profile through continuation','test-only future course')
        courses.append(c); ad=(*ad,future,c)
    return s,f,m,ad,tuple(courses)


def test_course_depends_on_surviving_historical_explanation_and_answer():
    s,f,m,ad,courses=case()
    base=project_courses(s,f,m,courses,admitted=ad)
    t,c=base.courses
    assert len(base.historical.alternatives)==2
    assert t.state==c.state=='POSSIBLE_FOR_SOME_EXPLANATORY_SIGNATURES'
    assert t.supported==c.unsupported and c.supported==t.unsupported
    assert {w.identity for w in t.research.alternatives}=={'DISTINCT'}
    assert {w.identity for w in c.research.alternatives}=={'SAME'}
    for course in base.courses:
        w=course.research.alternatives[0].comparison
        assert w.arms[1][1].occurred=={'work','other'}
        assert course.course.demand[0] in w.continuation.route.activities
        assert dict(w.continuation.assignment)['p']==w.arms[1][2]['p']
    probe=ParticipantOffer(1,'p',('R',),'independent local profile inquiry')
    answer=IndependentAnswer(m.premise,probe,'ACTIVE_PROFILE',(1,),'test:local','independently admitted test answer')
    result=project_courses(s,f,m,courses,admitted=(*ad,probe,answer),answers=(answer,))
    t,c=result.courses
    assert t.state=='POSSIBLE_FOR_EACH_EXPLANATORY_SIGNATURE'
    assert c.state=='NO_COMPATIBLE_CONTINUATION' and c.research is None
    assert result.historical.answers==(answer,)
    assert result.historical.menu==base.historical.menu
    assert len(result.historical.alternatives)==1


def test_material_withdrawal_and_prospective_admission_are_independent():
    s,f,m,ad,courses=case()
    blocked=replace(courses[0],withdrawn=('firm',))
    r=project_courses(s,f,m,(blocked,courses[1]),admitted=(*ad,blocked))
    assert r.courses[0].state=='NO_COMPATIBLE_CONTINUATION'
    assert r.courses[1].state=='POSSIBLE_FOR_SOME_EXPLANATORY_SIGNATURES'
    assert len(r.historical.alternatives)==2
    with pytest.raises(Held,match='unadmitted prospective'):
        project_courses(s,f,m,(blocked,),admitted=ad)
    past=replace(courses[0],demand=('work',))
    with pytest.raises(Held,match='unbound prospective'):
        project_courses(s,f,m,(past,),admitted=(*ad,past))
    bad=replace(courses[0],same_profile='')
    with pytest.raises(Held,match='unadmitted prospective'):
        project_courses(s,f,m,(bad,),admitted=(*ad,bad))
    with pytest.raises(Held,match='distinct continuation'):
        project_courses(s,f,m,(None,),admitted=ad)


def test_confirmed_past_inactivity_does_not_erase_future_activity():
    s,f,m,ad,courses=case(inactive=True)
    probe=ParticipantOffer(1,'u',('R',),'independent local past activity inquiry')
    answer=IndependentAnswer(m.premise,probe,'INACTIVE',(),'test:past','confirmed past inactivity')
    r=project_courses(s,f,m,courses,admitted=(*ad,probe,answer),answers=(answer,))
    # Train competes for the sole R=1 slot; care has spare R=0 capacity.
    # Confirmed absence at the historical cut does not forbid either future.
    assert r.courses[0].state=='POSSIBLE_FOR_SOME_EXPLANATORY_SIGNATURES'
    assert {w.identity for w in r.courses[0].research.alternatives}=={'SAME'}
    assert r.courses[1].state=='POSSIBLE_FOR_EACH_EXPLANATORY_SIGNATURE'
    for c in r.courses:
        for e in c.research.alternatives:
            w=e.comparison
            assert 'u' not in w.arms[1][2]
            assert 'u' in dict(w.continuation.assignment)
