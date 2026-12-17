"""Actual owner staffing plus exact finite cube/refinement projection courts."""
from types import SimpleNamespace as N
import pytest
from C128_PROFILE_COURSE_RECIPIENT import _project,_staffer

def test_profile_support_is_not_aggregate_or_profile_frequency():
    scope=('site',);g=(scope,'care');a=('a',);b=('b',)
    cubes=((0,((g,True),)),(1,((g,True),)))
    s=N(witnesses=((0,cubes[0][1],a,()),(1,cubes[1][1],b,())))
    refinements={0:(('present',),('absent',)),1:(('present',),)}
    def staff(table,schedule,profile):return table==('present',) and schedule==a
    lo,hi,w,n=_project(s,cubes,refinements,staff,('profile',),budget=20)
    assert not lo and hi and len(w)==1 and n==3
    assert _project(s,cubes,refinements,lambda *a:False,(),budget=20)[:2]==(False,False)
    from mastra.families import Held
    with pytest.raises(Held):_project(s,cubes,refinements,staff,(),budget=1)

def test_actual_owner_same_bearer_full_case_assignment():
    from test_C103_CONDITIONAL_COHORT import fixture
    f,m,s,study=fixture()
    supports=_staffer(study,f,m,s,('A','B'),('A','B'),'worker',cell_budget=128)
    table=((('0','0'),1),(('0','1'),0),(('1','0'),0),(('1','1'),1))
    assert supports(table,('work','care'),('1','1'))
    assert not supports(table,('work','care'),('0','0'))
    assert not supports(table,('work','care'),('1','0'))
    # A raw cell can be present and still have no allowed assignment.
    opposed=((('0','0'),0),(('0','1'),1),(('1','0'),1),(('1','1'),0))
    assert not supports(opposed,('work','care'),('1','0'))
    assert not supports(opposed,('work','care'),('0','1'))
    assert supports(opposed,('work',),('1','0'))
