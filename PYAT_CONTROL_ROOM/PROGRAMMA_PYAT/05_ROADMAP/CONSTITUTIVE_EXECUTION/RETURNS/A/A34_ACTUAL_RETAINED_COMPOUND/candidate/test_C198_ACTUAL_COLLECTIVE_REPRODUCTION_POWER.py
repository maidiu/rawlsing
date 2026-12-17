"""Actual C124 material owner integration; NOT_RUN in C198 author environment."""
from C115_BECOMING_FORMATIONS import episode_id
from C124_FORWARD_RECIPIENT import replay
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from C198_COLLECTIVE_REPRODUCTION_POWER import Condition,Target,Inquiry,read
from test_C124_FORWARD_RECIPIENT import material


def test_actual_collective_power_conserves_joint_provision_and_unwithdrawable_routes():
    h,ad,_=material(resolved=True)
    family,pairs=replay(h,admitted=ad)
    a=Condition('attained',None,'CONTAINS_ALL',(canonical('work-care'),),'exact joint provision')
    b=Condition('schedule',None,'CONTAINS_ALL',(canonical('labor'),canonical('care')),'joint physical course')
    t=Target('joint work-care',((a,b),),'generated conditional target')
    q=Inquiry(h,(t,),'collective provision inquiry')
    x=read(q,admitted=(*ad,a,b,t,q))
    assert x['state']=='COMPLETE_BOUNDED_COLLECTIVE_POWER'
    assert {eid for g in x['groups'] for eid in g['episode_ids']}=={episode_id(e) for e,_ in pairs}
    outcomes=[]
    for g in x['groups']:
        row=g['targets'][0]
        tier=dict(row['tiers'])['all_modeled']
        matches=tuple(r['episode'] for r in row['rows'] if r['state']=='MATCH')
        assert matches==tuple(episode_id(e) for e,_ in pairs if episode_id(e) in g['episode_ids'] and
                              'work-care' in e.attained and {'labor','care'}<=set(e.schedule))
        # Both generated formation proposals specify no veto on labor/care.
        assert tier['outer_minimal_blockers']==(() if matches else ((),))
        outcomes.append(bool(matches))
    assert set(outcomes)=={False,True}
    assert x['actual_history'] is x['selected'] is x['probability'] is None
