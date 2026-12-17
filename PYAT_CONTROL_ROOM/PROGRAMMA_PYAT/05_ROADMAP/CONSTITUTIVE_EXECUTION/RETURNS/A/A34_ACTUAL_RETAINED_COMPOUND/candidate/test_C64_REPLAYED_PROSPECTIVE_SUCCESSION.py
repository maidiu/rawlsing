"""Observed-history replay into newly constituted prospective institutions."""
from dataclasses import replace
import pytest
from mastra.families import Held
from mastra.field import Field, Activity, Record
from mastra.succession import Succession, identity
from C41_PRACTICE_CHANGE import project_courses, CourseContextScope, CourseContextInput, read_modeled_course_context
from C57_SUCCESSOR_COURSE import prepare_successor, resolve_successor
from C58_OBSERVED_SUCCESSION import read_historical_itinerary, project_itinerary_courses
import C58_OBSERVED_SUCCESSION as owner
from test_C57_SUCCESSOR_COURSE import dated
from test_C63_ITINERARY_CONVERGENCE import setup


def prospective():
    s,f,ad,chain,cs,_,_=setup();m=chain.steps[-1].menu
    first=read_historical_itinerary(s,f,chain,admitted=ad);old=first.current.fields[0]
    g=Field('site','next-institution',4,{'later-hour':99},(
        Activity('renew',3,('provider',),'independent new provision',yields={'later-hour':1}),
        Activity('new-train',4,('p','firm'),'new training',uses={'later-hour':2},veto=('firm',)),
        Activity('new-care',4,('p',),'new care',uses={'later-hour':1})))
    record=Record(g.scope,3,(),'prospective later cut, no new observed events');after=dated(g,record)
    change=Succession(identity(first.current),identity(after),(('train','new-train'),('care','new-care')),
                       (('later-hour','hour'),),(),'independent account/practice correspondence')
    ad=(*ad,first.current,after,record,change)
    prepared=prepare_successor(old,m.premise.arms[1].record,first.current,after,change,admitted=ad)
    ad=(*ad,prepared);courses=[]
    for c,activity in zip(cs,('new-train','new-care')):
        model=replace(c.model,scope=prepared.joined_scope,links=(replace(c.model.links[0],activity=activity),))
        c=replace(c,model=model,demand=(activity,),material=prepared,coverage_budget=128)
        ad=(*ad,model,c);courses.append(c)
    return s,f,ad,chain,tuple(courses),first,prepared,g


def test_replay_can_consume_prospective_successor_without_old_solver():
    s,f,ad,chain,cs,first,p,_=prospective();m=chain.steps[-1].menu
    fresh=read_historical_itinerary(s,f,chain,admitted=ad)
    assert fresh.current.fields[0] is not first.current.fields[0]
    # The ordinary entry cannot equate independent Fields by scope alone.
    with pytest.raises(Held,match='unadmitted prospective institutional succession'):
        project_courses(s,(f[0],fresh.current.fields[0]),m,cs,admitted=ad)
    wrong=replace(fresh.current,budget=fresh.current.budget+1)
    with pytest.raises(Held,match='changed replayed succession predecessor'):
        resolve_successor(fresh.current.fields[0],m.premise.arms[1].record,p,ad,replayed=wrong)
    import z3 as z
    stale=first.current.fields[0]
    stale.solver.add(z.And(stale.choices['work'],z.Not(stale.choices['work'])))
    result=project_itinerary_courses(s,f,chain,cs,admitted=ad)
    assert result.history.current.fields[0] is not stale
    assert {x.identity for x in result.projection.historical.alternatives}=={'SAME','DISTINCT'}
    assert tuple(c.state for c in result.projection.courses)==('POSSIBLE_FOR_SOME_EXPLANATORY_SIGNATURES',)*2
    witness=result.projection.courses[0].research.alternatives[0].comparison
    assert {'work','other','new-visit','renew','new-train'}<=witness.continuation.route.activities
    assert 'train' not in witness.continuation.route.activities
    assert result.history.current.fields[0].initial=={'hour':1}
    assert result.history.current.records[0]==m.premise.arms[1].record
    scope=CourseContextScope('replayed prospective institutions',m,tuple(zip(('train','care'),cs)))
    view=read_modeled_course_context(CourseContextInput(scope,s,f,(*ad,scope),itinerary=chain))
    assert view['courses'][0]['material_basis']['joined_scope_hash']==p.joined_scope[3]
    assert view['crosswalk'] is None and view['actor_state_transition'] is None


def test_prospective_owner_change_during_outer_read_refuses(monkeypatch):
    s,f,ad,chain,cs,_,p,g=prospective()
    original=owner.project_courses; completed=[]
    def change(*args,**kwargs):
        result=original(*args,**kwargs);completed.append(result)
        # A substituted new institution, keeping the old claimed scope.
        from types import MappingProxyType
        g.rules=MappingProxyType({**g.rules,'new-train':replace(g.rules['new-train'],source='substituted rule')})
        return result
    monkeypatch.setattr(owner,'project_courses',change)
    with pytest.raises(Held,match='changed prepared institutional succession'):
        project_itinerary_courses(s,f,chain,cs,admitted=ad)
    assert len(completed)==1
