"""Actual C124/C174/C175/SOROK integration court. Not executed in C189 author environment."""
from copy import deepcopy
from C115_BECOMING_FORMATIONS import canonical,key
from C174_MATERIAL_SITUATED_RECIPIENT import Demand,read as material_read
from C189_MATERIAL_CONDITIONED_WORLD_PREVIEW import Binding,Template,Request,prepare,read,_signals
from test_C124_FORWARD_RECIPIENT import material
import pytest
pytest.importorskip("um_sorok_organism.types", reason="requires pinned SOROK owner checkout")
from um_sorok_organism.types import blank_world


def test_actual_material_condition_transmission():
    h,ad,_=material(resolved=True)
    d=Demand(h,'worker','generated material course',activities=('labor','care'))
    ad=(*ad,d)
    reading=material_read(d,admitted=ad)
    world=blank_world('generated-condition-transmission')
    before=deepcopy(world)
    axes=('course_state','exhaustive','historical_uncertainty','material_challenges','recipe_challenges','known')
    rows={}
    for case in reading.cases:
        for course in case.courses:
            if course.activities!=d.activities:continue
            s=_signals(case,course)
            values=tuple(canonical(s[k]) for k in axes)
            value=('member' if course.state=='FEASIBLE' and course.known else
                   'excluded' if course.state=='BLOCKED_IN_MODEL' and course.exhaustive else None)
            rows[values]=value
    assert {'member','excluded'}<=set(rows.values())
    position=canonical(dict(id='generated-position',actor='fictional-worker',field='work-access',
                            effective_from=0,effective_until=None))
    b=Binding(position,axes,tuple(rows.items()),'independently authored generated conditional position')
    rules=canonical([dict(id='generated-gate',operation='WORK',location='workshop',
                          all_of=[dict(kind='RECORDED_POSITION',field='work-access',equals='member')],
                          effective_from=0,effective_until=None)])
    t=Template(d.activities,'fictional-worker','WORK','workshop',(b,),rules,'generated fixed institutional rule')
    q=Request(d,key(world),('fictional-worker',),(t,),'generated conditional comparison')
    ad=(*ad,b,t,q)
    p=prepare(world,q,admitted=ad)
    assert p.world_plan is not None
    x=read(world,p,admitted=(*ad,p,p.world_plan,*p.world_plan.correspondences))
    previews=x['preview']['previews']
    assert {'BLOCKED','PERMITTED_BY_ALL_RULES'}<={r.gate_state for r in previews}
    assert len({r.correspondence.rules_json for r in previews})==1
    assert world==before and x['world_write'] is x['actor_transition'] is x['issued'] is None
