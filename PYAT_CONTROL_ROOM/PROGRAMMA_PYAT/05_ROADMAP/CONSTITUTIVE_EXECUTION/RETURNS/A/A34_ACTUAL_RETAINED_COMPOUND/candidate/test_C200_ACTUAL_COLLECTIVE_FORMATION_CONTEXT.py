"""Actual C124/C170/C198/C199 owner preparation test; NOT_RUN in author environment."""
import json
from C115_BECOMING_FORMATIONS import episode_id
from C124_FORWARD_RECIPIENT import replay
from C168_MATERIAL_EVIDENCE_BINDING import Plan
from C173_MATERIAL_HISTORY_CONTINUATION import Context,Frontier,prepare_frontier
from C198_COLLECTIVE_REPRODUCTION_POWER import Condition,Target,Inquiry
from C199_SELECTIVE_COLLECTIVE_POWER import Contest,InquiryPair,read
from C200_COLLECTIVE_FORMATION_CONTEXT import PowerContext
from UNIVERSAL_EVIDENCE_INTERFACE import EvidenceFabric,canonical
from test_C124_FORWARD_RECIPIENT import material


def test_actual_collective_power_is_recruited_into_material_origination():
    h,ad,_=material(resolved=True)
    _,pairs=replay(h,admitted=ad)
    parent,field=next((e,f) for e,f in pairs if 'work-care' in e.attained)
    pid=episode_id(parent)
    a=Condition('attained',None,'CONTAINS_ALL',(canonical('work-care'),),'generated exact joint target')
    b=Condition('attained',None,'CONTAINS_ALL',(canonical('child'),),'generated exact protected target')
    t=Target('work-care',((a,),),'generated opposed target')
    u=Target('child',((b,),),'generated protected target')
    q=Inquiry(h,(t,u),'generated collective inquiry')
    c=Contest(t.name,u.name,'generated conditional withdrawal inquiry')
    pair=InquiryPair(q,(c,),'generated selective inquiry')
    fabric=EvidenceFabric.empty()
    plan=Plan(fabric.snapshot_digest,pid,field.scope,())
    power=PowerContext(pid,field.scope,pair,'generated local collective context')
    nomination=Context(pid,'generated continuation',structural=power)
    frontier=Frontier(h,(plan,),'Propose materially distinct formation alternatives',contexts=(nomination,))
    ad=(*ad,parent,a,b,t,u,q,c,pair,plan,power,nomination,frontier)
    result=prepare_frontier(fabric,frontier,admitted=ad)
    request=next(o.request for o in result['opportunities'] if o.parent_id==pid)
    assert request is not None and request.structural==power
    x=json.loads(request.prompt)['structural_context']
    assert x['grade']=='COLLECTIVE_MODELED_REPRODUCTIVE_POWER_NOT_ACTUAL_AGENCY'
    assert x['parent']==pid and x['targets'][0]['parent']['state']=='MATCH'
    expected=read(pair,admitted=ad)
    group=next(g for g in expected['groups'] if pid in g['episode_ids'])
    tier=dict(group['contests'][0]['tiers'])['all_modeled']
    projected=dict(x['contests'][0]['tiers'])['all_modeled']
    assert projected['state']==tier['state']
    assert projected['conservative']['cuts']['count']==len(tier['conservative']['cuts'])
    assert x['selected'] is None
