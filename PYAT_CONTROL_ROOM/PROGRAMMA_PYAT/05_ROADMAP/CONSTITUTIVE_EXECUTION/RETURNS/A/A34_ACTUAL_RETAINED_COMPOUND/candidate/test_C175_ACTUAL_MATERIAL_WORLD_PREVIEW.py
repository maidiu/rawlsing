"""Actual PYAT C124/174 and SOROK R3 material conjunction owners.
Requires both pinned owner checkouts on PYTHONPATH. No actor or ledger write.
"""
from copy import deepcopy
import json
from C115_BECOMING_FORMATIONS import canonical,key,episode_id
from C174_MATERIAL_SITUATED_RECIPIENT import Demand,read
from C175_MATERIAL_WORLD_PREVIEW import Correspondence,Plan,preview
from test_C124_FORWARD_RECIPIENT import material
import pytest
pytest.importorskip("um_sorok_organism.types", reason="requires pinned SOROK owner checkout")
from um_sorok_organism.types import blank_world


def test_actual_world_gate_and_material_route_remain_distinct():
    history,admitted,_=material(resolved=True)
    demand=Demand(history,'worker','generated material course',activities=('labor','care'))
    admitted=(*admitted,demand)
    offers=read(demand,admitted=admitted)
    known=next(c for c in offers.cases if c.courses and c.courses[0].known)
    blocked=next(c for c in offers.cases if c.courses and c.courses[0].state=='BLOCKED_IN_MODEL')
    world=blank_world('generated-preview');before=deepcopy(world)
    def correspondence(case,value,expected):
        positions=[dict(id='generated-position',actor='fictional-worker',field='work-access',value=value,
                        effective_from=0,effective_until=None)]
        rules=[dict(id='generated-gate',operation='WORK',location='workshop',
                    all_of=[dict(kind='RECORDED_POSITION',field='work-access',equals='member')],
                    effective_from=0,effective_until=None)]
        return Correspondence(episode_id(case.episode),('labor','care'),'fictional-worker','WORK','workshop',
                              canonical(positions),canonical(rules),'independent fictional gate, not a route-to-grant rule',expected)
    # Intentionally cross the two courts: a known material course with a
    # blocked independently authored gate, and vice versa. No coercion.
    x=correspondence(known,'excluded','BLOCKED')
    y=correspondence(blocked,'member','PERMITTED_BY_ALL_RULES')
    plan=Plan(demand,key(world),('fictional-worker',),(x,y),'independent comparison')
    result=preview(world,plan,admitted=(*admitted,x,y,plan));a,b=result['previews']
    assert world==before
    assert (a.material_state,a.gate_state)==('FEASIBLE','BLOCKED')
    assert (b.material_state,b.gate_state)==('BLOCKED_IN_MODEL','PERMITTED_BY_ALL_RULES')
    assert a.gate_challenge==b.gate_challenge=='GATE_PREDICTION_MATCHED'
    assert all(json.loads(p.authored_packet_json)['authored_structural_history']['grade']=='EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY' for p in (a,b))
    assert result['selected'] is result['world_write'] is result['actor_transition'] is None
