from dataclasses import replace
import pytest
from mastra.field import Field, Activity, Record
from mastra.families import Held
from C41_PRACTICE_CHANGE import project_courses, CourseContextScope, CourseContextInput, read_modeled_course_context
from C55_MATERIAL_OVERLAY import FutureChange, FutureOverlay, validate_overlay, restrict_prefix
from test_C53_CHOICE_COVERAGE import complementary
from test_C54_CHOICE_INFORMATION import inquiry


def test_material_charge_changes_choice_without_rewriting_science_or_history():
    s,f,m,ad,c,profile,fixed=inquiry()
    base=project_courses(s,f,m,(c,),admitted=ad)
    assert base.courses[0].research.coverage.signatures[0].state=='EVERY_PAST_SUPPORTS_CONTINUATION'
    assert base.courses[0].research.coverage.information.minimal
    change=FutureChange('train',True,(('hour',1),),'independent modeled additional charge')
    overlay=FutureOverlay(f[1].scope,1,(change,),'explicit modeled future condition')
    members=tuple((k,replace(member,material=overlay)) for k,member in c.courses)
    revised=replace(c,courses=members)
    ad=(*ad,overlay,revised,*(member for _,member in members))
    r=project_courses(s,f,m,(revised,),admitted=ad)
    assert r.historical.menu==base.historical.menu
    assert r.historical.answers==base.historical.answers
    assert [(w.pair,w.identity,w.comparison.pattern) for w in r.historical.alternatives]==[(w.pair,w.identity,w.comparison.pattern) for w in base.historical.alternatives]
    assert r.courses[0].research.coverage.signatures[0].state=='SOME_PASTS_SUPPORT_CONTINUATION'
    assert not r.courses[0].research.coverage.information.minimal
    assert r.courses[0].research.alternatives[0].comparison.continuation.member=='negative'
    assert f[1].rules['train'].uses=={'hour':1}
    # Even allowing an institutional option cannot waive an existing veto.
    blocked=replace(members[0][1],withdrawn=('firm',))
    with pytest.raises(Held,match='cannot vary independent controller'):
        project_courses(s,f,m,(replace(revised,courses=(('positive',blocked),members[1])),),admitted=(*ad,blocked,replace(revised,courses=(('positive',blocked),members[1]))))
    # A menu cannot choose a different independent material world.
    mixed=replace(revised,courses=(members[0],c.courses[1]))
    with pytest.raises(Held,match='cannot vary independent material'):
        project_courses(s,f,m,(mixed,),admitted=(*ad,mixed))
    scope=CourseContextScope('modeled charge',m,(('choice',revised),))
    view=read_modeled_course_context(CourseContextInput(scope,s,f,(*ad,scope)))
    assert view['courses'][0]['signatures'][0]['historical_coverage']=='SOME_PASTS_SUPPORT_CONTINUATION'
    assert view['crosswalk'] is None and not view['operative_N9']


def test_restricted_field_keeps_exact_past_resource_and_absent_activity():
    f=Field('test','base',2,{'tokens':1},(
        Activity('past-gain',1,('p',),'independent past gain',yields={'tokens':1}),
        Activity('future-work',2,('p',),'future work',uses={'tokens':1})))
    rec=Record(f.scope,1,(),'partial independent history')
    overlay=FutureOverlay(f.scope,1,(FutureChange('future-work',True,(('tokens',1),),'fee:exact'),),'modeled charge')
    validate_overlay(f,rec,overlay,(rec,overlay))
    results={}
    for w in f.prefixes(rec,admitted=(rec,),budget=4):
        active,absent=restrict_prefix(f,w,overlay)
        options=active.options(('future-work',),forbidden=absent)
        results[w.prefix.occurred]=options
    assert results[frozenset()].state=='BLOCKED_IN_MODEL'
    yes=results[frozenset({'past-gain'})]
    assert yes.state=='FEASIBLE'
    assert yes.routes[0].activities=={'past-gain','future-work'}
    assert any('fee:exact' in x for x in yes.routes[0].dependencies)
    assert f.initial=={'tokens':1} and f.rules['future-work'].uses=={'tokens':1}
    assert rec.decisions==()
    # A future change can remove every continuation but cannot erase a past.
    deny=replace(overlay,changes=(FutureChange('future-work',False,(),'independent prohibition'),))
    w=f.prefixes(rec,admitted=(rec,),budget=4)[0]
    active,absent=restrict_prefix(f,w,deny)
    assert active.options(('future-work',),forbidden=absent).state=='BLOCKED_IN_MODEL'


def test_overlay_rejects_unadmitted_time_resource_and_permission_changes():
    s,f,m,ad,courses,choice=complementary()
    change=FutureChange('train',True,(('hour',1),),'independent fee')
    overlay=FutureOverlay(f[1].scope,1,(change,),'modeled fee')
    c=replace(courses[0],material=overlay)
    with pytest.raises(Held,match='unadmitted prospective material'):
        project_courses(s,f,m,(c,),admitted=(*ad,c))
    for bad in (replace(change,activity='work'),replace(change,extra_uses=(('nonexistent',1),)),replace(change,permits=None),replace(change,extra_uses=(('hour',-1),))):
        o=replace(overlay,changes=(bad,)); cc=replace(c,material=o)
        with pytest.raises(Held,match='unbound future material change'):
            project_courses(s,f,m,(cc,),admitted=(*ad,o,cc))
    # Do not allow extra charges to restore a denied historical permission.
    bad=replace(overlay,through=0); cc=replace(c,material=bad)
    with pytest.raises(Held,match='unadmitted prospective material'):
        project_courses(s,f,m,(cc,),admitted=(*ad,bad,cc))
