"""Actual C124 owner selective power court. NOT_RUN in C199 author environment."""
from itertools import combinations
from C124_FORWARD_RECIPIENT import replay
from C115_BECOMING_FORMATIONS import episode_id
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from C198_COLLECTIVE_REPRODUCTION_POWER import Condition,Target,Inquiry
from C199_SELECTIVE_COLLECTIVE_POWER import Contest,InquiryPair,read
from test_C124_FORWARD_RECIPIENT import material


def test_actual_selective_power_matches_complete_owner_schedule_census():
    h,ad,_=material(resolved=True)
    _,pairs=replay(h,admitted=ad)
    a=Condition('attained',None,'CONTAINS_ALL',(canonical('work-care'),),'exact work-care provision')
    b=Condition('attained',None,'CONTAINS_ALL',(canonical('child'),),'exact child provision')
    t=Target('joint work-care',((a,),),'generated target')
    u=Target('child',((b,),),'generated protected target')
    q=Inquiry(h,(t,u),'generated collective inquiry')
    c=Contest(t.name,u.name,'independent selective withdrawal inquiry')
    v=InquiryPair(q,(c,),'generated conditional contest')
    x=read(v,admitted=(*ad,a,b,t,u,q,c,v))
    assert x['state']=='COMPLETE_BOUNDED_SELECTIVE_POWER'
    assert {eid for g in x['groups'] for eid in g['episode_ids']}=={episode_id(e) for e,_ in pairs}
    for g in x['groups']:
        row=g['contests'][0]
        local=tuple(e for e,_ in pairs if episode_id(e) in g['episode_ids'])
        for grade,tier in row['tiers']:
            eligible=tuple(e for e in local if grade=='all_modeled' or
                      (not e.unresolved if grade=='current_access_resolved' else
                       not(e.unresolved or e.prior_unresolved or e.access_contingent)))
            opp=tuple(e for e in eligible if 'work-care' in e.attained)
            keep=tuple(e for e in eligible if 'child' in e.attained)
            candidates=[]
            for n in range(len(row['allowed'])+1):
                for cs in combinations(row['allowed'],n):
                    cut=frozenset(cs)
                    if not all(cut.intersection(e.controllers) for e in opp):continue
                    survivors=tuple(episode_id(e) for e in keep if not cut.intersection(e.controllers))
                    if survivors:candidates.append((cut,survivors))
            expected={(tuple(sorted(cut)),survivors) for cut,survivors in candidates
                      if not any(other<cut for other,_ in candidates)}
            assert set(tier['conservative']['cuts'])==set(tier['outer']['cuts'])==expected
    assert x['actual_history'] is x['selected'] is x['probability'] is None
