from dataclasses import replace
import pytest
from mastra.families import Held
from C41_PRACTICE_CHANGE import (CourseContextScope, CourseContextInput,
    IndependentAnswer, ParticipantOffer, read_modeled_course_context)
from test_C51_HISTORICAL_COVERAGE import mixed


def test_live_projection_preserves_coverage_without_witnesses():
    s,f,m,ad,c=mixed()
    scope=CourseContextScope('test modeled inquiry',m,(('inquiry-local-course',c),))
    context=CourseContextInput(scope,s,f,(*ad,scope))
    first=read_modeled_course_context(context)
    assert first['courses'][0]['signatures']==[{'signature':0,'possible':True,
        'historical_coverage':'SOME_PASTS_SUPPORT_CONTINUATION'}]
    assert first['signatures'][0]['identity']=='SAME'
    probe=ParticipantOffer(1,'q',('R',),'independent modeled inquiry')
    answer=IndependentAnswer(m.premise,probe,'ACTIVE_PROFILE',(0,),'test:q','admitted modeled answer')
    qualified=replace(scope,answers=(answer,))
    updated=read_modeled_course_context(replace(context,scope=qualified,admitted=(*ad,probe,answer,qualified)))
    assert updated['courses'][0]['signatures']==[{'signature':0,'possible':True,
        'historical_coverage':'EVERY_PAST_SUPPORTS_CONTINUATION'}]
    for result in (first,updated):
        assert not result['operative_N9'] and not result['operative_N10W']
        assert all(result[k] is None for k in ('common_policy','crosswalk','combined_route_eligibility',
                                               'route_probability','actor_state_transition'))
        assert 'counterhistory' not in repr(result) and 'test:q' not in repr(result)
        assert 'bearer' not in repr(result) and 'assignment' not in repr(result)
    # Live read, not a stale detached result: source interpretation drift holds.
    s[0].observations=()
    with pytest.raises(Held,match='changed comparative evidence'):
        read_modeled_course_context(context)


def test_context_cannot_promote_existential_support_or_reuse_unadmitted_scope():
    s,f,m,ad,c=mixed()
    c=replace(c,coverage_budget=0)
    scope=CourseContextScope('legacy inquiry',m,(('local',c),))
    context=CourseContextInput(scope,s,f,(*ad,c,scope))
    result=read_modeled_course_context(context)
    assert result['courses'][0]['signatures'][0]['historical_coverage']=='EXISTENTIAL_ONLY'
    with pytest.raises(Held,match='unadmitted modeled course'):
        read_modeled_course_context(replace(context,scope=replace(scope,name='unadmitted')))
    duplicate=replace(scope,courses=(('local',c),('local',c)))
    with pytest.raises(Held,match='unadmitted modeled course'):
        read_modeled_course_context(replace(context,scope=duplicate,admitted=(*ad,c,duplicate)))
