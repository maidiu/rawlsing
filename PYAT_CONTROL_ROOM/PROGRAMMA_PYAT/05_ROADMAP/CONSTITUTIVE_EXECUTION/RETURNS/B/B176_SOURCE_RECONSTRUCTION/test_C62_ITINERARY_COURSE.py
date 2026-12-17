from dataclasses import replace
import pytest
from mastra.families import Held, match
from mastra.field import Field, Activity, Record
from mastra.succession import Succession, identity
from mastra.participation import Participation
from C41_PRACTICE_CHANGE import Continuation, CourseContextScope, CourseContextInput, read_modeled_course_context
from C58_OBSERVED_SUCCESSION import HistoricalItinerary, read_historical_itinerary, project_itinerary_courses
from test_C58_OBSERVED_SUCCESSION import setup
from test_C57_SUCCESSOR_COURSE import dated
from test_C61_HISTORICAL_ITINERARY import stage


def test_course_receiver_replays_institutional_itinerary_and_preserves_evidence():
    s,f,_,ad,p=setup()
    one=HistoricalItinerary((p,),'independent first successor');ad=(*ad,one)
    first=read_historical_itinerary(s,f,one,admitted=ad)
    g=Field('site','third-course',4,{'future-hour':99},(
        Activity('inspection',3,('p',),'independent intervening inspection'),
        Activity('future-training',4,('p',),'future training',uses={'future-hour':1}),
        Activity('future-care',4,('p',),'future care',uses={'future-hour':1})))
    r=Record(g.scope,3,(('inspection',True),),'independent third record');after=dated(g,r)
    change=Succession(identity(first.current),identity(after),(),(('future-hour','hour'),),(),'independent next regime')
    p2,ad=stage(first.current.fields[0],p.menu,first.current,after,change,
        (Participation('inspection','p',match(R=1),'independent later classification'),),s[1],ad,p.answers)
    chain=HistoricalItinerary((p,p2),'independently admitted two-step history');ad=(*ad,chain)
    m=p2.menu; base=m.premise.arms[1].model
    courses=[]
    for activity,value in [('future-training',1),('future-care',0)]:
        model=replace(base,axes=(('R',s[1].refs['R'],s[1].meanings['R']),),
            links=(Participation(activity,'p',match(R=value),'independent future profile'),))
        c=Continuation(m.premise,model,(activity,),(),'explicit fixed modeled profiles','independent possible course')
        ad=(*ad,model,c);courses.append(c)
    result=project_itinerary_courses(s,f,chain,courses,admitted=ad,answers=p2.answers)
    assert result.history.current.fields[0].initial=={'hour':1}
    assert tuple(c.state for c in result.courses.courses)==('POSSIBLE_FOR_EACH_EXPLANATORY_SIGNATURE','NO_COMPATIBLE_CONTINUATION')
    assert {w.identity for w in result.courses.historical.alternatives}=={'DISTINCT'}
    scope=CourseContextScope('replayed historical courses',m,tuple(zip(('train','care'),courses)),p2.answers)
    ctx=CourseContextInput(scope,s,f,(*ad,scope),itinerary=chain)
    view=read_modeled_course_context(ctx)
    assert view['historical_disposition']=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert [c['state'] for c in view['courses']]==['POSSIBLE_FOR_EACH_EXPLANATORY_SIGNATURE','NO_COMPATIBLE_CONTINUATION']
    assert view['crosswalk'] is None and view['actor_state_transition'] is None
    assert 'assignment' not in repr(view) and 'test:old-inactivity' not in repr(view)
    wrong=replace(scope,answers=())
    with pytest.raises(Held,match='omitted or changed predecessor evidence'):
        read_modeled_course_context(replace(ctx,scope=wrong,admitted=(*ad,wrong)))
    wrong=replace(scope,menu=p.menu)
    with pytest.raises(Held,match='does not bind itinerary conclusion'):
        read_modeled_course_context(replace(ctx,scope=wrong,admitted=(*ad,wrong)))
