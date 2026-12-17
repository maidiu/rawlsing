"""Actual C124/C170 historical power context; NOT_RUN in author environment."""
import json
from C115_BECOMING_FORMATIONS import episode_id
from C124_FORWARD_RECIPIENT import replay
from C168_MATERIAL_EVIDENCE_BINDING import Plan
from C173_MATERIAL_HISTORY_CONTINUATION import Context,Frontier,prepare_frontier
from C200_COLLECTIVE_FORMATION_CONTEXT import PowerContext
from UNIVERSAL_EVIDENCE_INTERFACE import EvidenceFabric
from test_C202_ACTUAL_HISTORICAL_POWER_TRANSFORMATION import transition_fixture


def test_actual_historical_power_change_is_recruited_into_continuation():
    q,ad=transition_fixture()
    h=q.after.material.history
    _,pairs=replay(h,admitted=ad)
    parent,field=next((e,f) for e,f in pairs if 'child' in e.attained and 'work-care' not in e.attained)
    pid=episode_id(parent)
    fabric=EvidenceFabric.empty()
    plan=Plan(fabric.snapshot_digest,pid,field.scope,())
    power=PowerContext(pid,field.scope,q,'generated successor power context')
    nomination=Context(pid,'generated historical continuation',structural=power)
    frontier=Frontier(h,(plan,),'Propose materially distinct subsequent formations',contexts=(nomination,))
    ad=(*ad,parent,plan,power,nomination,frontier)
    req=next(o.request for o in prepare_frontier(fabric,frontier,admitted=ad)['opportunities'] if o.parent_id==pid)
    x=json.loads(req.prompt)['structural_context']
    t=x['power_transformation']
    tier=dict(t['contests'][0]['tiers'])['all_modeled']
    assert t['predecessor']==q.parent_id and tier['relation']=='EXPANDED'
    assert tier['gains']['distinctive']['examples'][0]['mapped']==['worker']
    assert tier['gains']['distinctive']['examples'][0]['parent_is_witness']
    assert x['selected'] is t['selected'] is None
