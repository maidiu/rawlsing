"""Actual C124/C170/temporal/collective compound context. NOT_RUN by author."""
import json
from C115_BECOMING_FORMATIONS import episode_id
from C124_FORWARD_RECIPIENT import replay
from C168_MATERIAL_EVIDENCE_BINDING import Plan
from C173_MATERIAL_HISTORY_CONTINUATION import Context,Frontier,prepare_frontier
from C188_MATERIAL_TRAJECTORY_COMPARISON import Cell,Mapping,Rival,Inquiry as TemporalInquiry
from C193_TEMPORAL_FORMATION_CONTEXT import TemporalContext
from C198_COLLECTIVE_REPRODUCTION_POWER import Condition,Target,Inquiry
from C199_SELECTIVE_COLLECTIVE_POWER import Contest,InquiryPair
from C200_COLLECTIVE_FORMATION_CONTEXT import PowerContext
from C201_COMPOUND_FORMATION_CONTEXT import NamedCourt,CompoundContext
from UNIVERSAL_EVIDENCE_INTERFACE import EvidenceFabric,canonical
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralAccount
from test_C124_FORWARD_RECIPIENT import material


def test_actual_compound_context_recruits_two_independent_courts():
    h,ad,_=material(resolved=True)
    family,pairs=replay(h,admitted=ad)
    parent,field=next((e,f) for e,f in pairs if 'work-care' in e.attained)
    root=next(e for e in family.levels[0] if episode_id(e)==h.stages[0].parent_id)
    pid=episode_id(parent)
    times=('prior','continuation')
    cells=tuple(Cell(t,t,'attained',None,'generated exact modeled provision') for t in times)
    def meanings(es):
        return tuple(sorted({(canonical(e.attained),canonical(int('work-care' in e.attained))) for e in es}))
    maps=tuple(Mapping(t,'provision',v,'generated semantic correspondence')
               for t,v in zip(times,(meanings((root,)),meanings(tuple(e for e,_ in pairs)))))
    accounts=tuple(StructuralAccount(n,(('provision',(0,1)),),()) for n in ('persist','withdraw'))
    rivals=(Rival(accounts[0],('provision',),(('prior','provision','1'),),(),maps,'generated persistent mechanism'),
            Rival(accounts[1],('provision',),(('prior','provision','1'),),(('continuation','provision','0'),),maps,'generated rival'))
    tq=TemporalInquiry(h,times,cells,rivals,'generated temporal material inquiry')
    temporal=TemporalContext(pid,field.scope,tq,'generated temporal context')
    a=Condition('attained',None,'CONTAINS_ALL',(canonical('work-care'),),'generated joint target')
    b=Condition('attained',None,'CONTAINS_ALL',(canonical('child'),),'generated protected target')
    t=Target('work-care',((a,),),'generated opposed target')
    u=Target('child',((b,),),'generated protected target')
    q=Inquiry(h,(t,u),'generated collective inquiry')
    c=Contest(t.name,u.name,'generated selective inquiry')
    pair=InquiryPair(q,(c,),'generated contest')
    power=PowerContext(pid,field.scope,pair,'generated collective context')
    courts=(NamedCourt('mechanisms',temporal,'generated temporal court'),NamedCourt('collective power',power,'generated power court'))
    compound=CompoundContext(pid,field.scope,courts,'generated independently scoped compound inquiry')
    fabric=EvidenceFabric.empty()
    plan=Plan(fabric.snapshot_digest,pid,field.scope,())
    nomination=Context(pid,'generated continuing formation',structural=compound)
    frontier=Frontier(h,(plan,),'Propose materially distinct alternatives',contexts=(nomination,))
    ad=(*ad,parent,*cells,*maps,*accounts,*rivals,tq,temporal,a,b,t,u,q,c,pair,power,*courts,compound,plan,nomination,frontier)
    request=next(o.request for o in prepare_frontier(fabric,frontier,admitted=ad)['opportunities'] if o.parent_id==pid)
    x=json.loads(request.prompt)['structural_context']
    assert x['recruitment_state']=='COMPLETE_BOUNDED_COURT_RECRUITMENT'
    temporal,power=(v['payload'] for v in x['courts'])
    assert temporal['rivals'][0]['state']=='COMPATIBLE_WHOLE_PATH_WITNESS'
    assert temporal['rivals'][1]['state']=='WHOLE_PATH_MODELED_CONTRADICTION'
    assert power['targets'][0]['parent']['state']=='MATCH'
    assert x['selected'] is temporal['selected'] is power['selected'] is None
