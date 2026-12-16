"""Controlled exact schedule/cube projection oracles; actual C110/C98 court separately."""
from types import SimpleNamespace as N
from itertools import product
from dataclasses import replace
import pytest
from C126_RECEIPT_CONDITIONED_RECIPIENT import project
from C67_MATERIAL_DISCOVERY import DiscoveryHold

def fixture(cubes):
    scope=('site','edition',1,'sha')
    # Two exact schedules share the same attained outcome and access requirement.
    a=('work','care-a','grant');b=('work','care-b','grant')
    outcome=N(attained=('elder',),unresolved=('grant',),schedules=(a,b))
    case=N(scope=scope,withdrawn=(),outcomes=(outcome,))
    mat=N(state='COMPLETE_BOUNDED_JOINT_DISTRIBUTION',cases=(case,))
    laws=(N(schedules=((a,),)),N(schedules=((b,),)))
    reading=N(material=mat,labels=((scope,(),0),),views=((scope,('hyp',),('grant',)),),laws=laws)
    rows=tuple((j,() if v is None else (((scope,'grant'),v),)) for j,v in cubes)
    return scope,N(state='COMPLETE_BOUNDED_CORRELATED_INQUIRY',conditional=reading,cubes=rows)

def test_same_claim_different_staffed_course_and_carried_denial():
    s,r=fixture(((0,True),(1,True)))
    assert project(r,s,(),'elder',('work','care-a')).state=='POSSIBLE'
    s,r=fixture(((0,True),))
    assert project(r,s,(),'elder',('work','care-a')).state=='NECESSARY'
    s,r=fixture(((0,False),))
    assert project(r,s,(),'elder',('work','care-a')).state=='IMPOSSIBLE'
    s,r=fixture(((0,None),))
    p=project(r,s,(),'elder',('work','care-a'))
    assert p.state=='POSSIBLE' and p.witnesses[0][-1]==((s,'grant'),)
    assert p.probability is None

def test_exhaustive_partial_cube_oracle():
    alternatives=tuple(product(range(2),(None,False,True)))
    for flags in product((False,True),repeat=len(alternatives)):
        cubes=tuple(x for x,b in zip(alternatives,flags) if b)
        if not cubes:continue
        s,r=fixture(cubes)
        for a in ('care-a','care-b'):
            values=[(j==int(a=='care-b') and g) for j,v in cubes
                    for g in ((False,True) if v is None else (v,))]
            p=project(r,s,(),'elder',('work',a))
            assert (p.lower,p.upper)==(all(values),any(values))
    s,r=fixture(((0,True),(1,True)))
    assert project(r,s,(),'elder',('work','care-a'),budget=1).state=='HELD_WITNESS_BUDGET'

def test_forged_scope_staffed_schedule_and_unknown_refused():
    s,r=fixture(((0,True),))
    with pytest.raises(DiscoveryHold):project(r,('other',),(),'elder',('work','care-a'))
    r.conditional.laws[0].schedules=((('forged',),),)
    with pytest.raises(DiscoveryHold):project(r,s,(),'elder',('work','care-a'))
    s,r=fixture(((0,True),));r.cubes=((0,(((s,'alien'),True),)),)
    with pytest.raises(DiscoveryHold):project(r,s,(),'elder',('work','care-a'))
