"""Actual B155/B156/B142 and C115/C170/C169/C171; generated inputs only."""
from dataclasses import replace
import json
import pytest
from C115_BECOMING_FORMATIONS import roots,episode_id,decode,canonical
from C168_MATERIAL_EVIDENCE_BINDING import Plan
from C170_MATERIAL_SEMANTIC_ORIGINATION import prepare,originate,receive
from C176_HETEROGENEOUS_FORMATION_CONTEXT import ScienceContext
from C171_MATERIAL_RECHALLENGE import Rechallenge
from B156_OBSERVATION_CONTINUATION import start,advance,Change
from test_B155_OBSERVATION_SCIENCE import fixture
from test_C124_FORWARD_RECIPIENT import material
import C177_HETEROGENEOUS_COMPOUND as joint


def test_actual_retained_scientific_material_incidence_and_withdrawal():
    h,ma,_=material(resolved=True);stage=h.stages[0]
    parent,field=next((e,f) for e,f in roots(h.root,admitted=ma) if episode_id(e)==stage.parent_id)
    q,fabric,sa,theory,bundles=fixture()
    record=start(q,fabric,lambda _:json.dumps(theory),admitted=sa)
    science=ScienceContext(episode_id(parent),field.scope,(record,),'generated independent contextual correspondence')
    plan=Plan(fabric.snapshot_digest,episode_id(parent),field.scope,())
    ad=(*ma,*sa,science,plan)
    request=prepare(parent,field,fabric,plan,admitted=ad,task='Construct reproductive alternatives',science=science)
    ad+=(request,)
    candidate=originate(parent,field,fabric,request,lambda _:canonical(dict(formations=[dict(name='alternative-'+str(i),edit=decode(p.packet)) for i,p in enumerate(stage.proposals)])),admitted=ad)
    ad+=(candidate,)
    inquiry=receive(parent,field,fabric,candidate,stage.proposals,admitted=ad);ad+=(inquiry,)
    request=joint.prepare(parent,field,fabric,candidate,admitted=ad);ad+=(request,)
    def associate(prompt):
        p=json.loads(prompt);a,b=[r[0] for r in p['rivals']];x,y=[m[0] for m in p['formations']]
        return canonical(dict(associations=[dict(rival_id=r,material_id=m,rationale='generated explanatory connection') for r,m in ((a,x),(a,y),(b,x))]))
    c=joint.originate(parent,field,fabric,request,associate,admitted=ad)
    edges=tuple(replace(e,warrant='independent generated association') for e in c.offered)
    j=joint.Joint(c,inquiry,edges,'generated independent joint');ad+=(c,j,*edges)
    limits=dict(access_plans=stage.access_plans,recipe_plans=stage.recipe_plans)
    old=joint.screen(parent,field,fabric,j,admitted=ad,**limits)
    assert len(old['linked'])==3 and len(old['relation'].unsearched)==1
    assert {r[1] for r in old['linked']}=={'CONFLICTED'}
    assert len(old['material']['formations'])==2 and old['material']['observations']==()
    after=fabric.revoke(bundles[1].id)
    change=Change(fabric.snapshot_digest,after.snapshot_digest,'REVOKE',bundles[1].id,None,'generated independent withdrawal')
    new_ad=tuple(x for x in ad if x not in (bundles[1],edges[2]))+(change,)
    revised=advance((record,),((fabric,ad),),after,change,admitted=new_ad)
    current=replace(science,history=(record,revised))
    new_plan=replace(plan,snapshot=after.snapshot_digest);new_inquiry=replace(inquiry,plan=new_plan)
    material_change=Rechallenge(inquiry,new_inquiry);new_ad+=(current,new_plan,new_inquiry,material_change)
    result=joint.rechallenge(parent,field,fabric,after,j,material_change,current,
                            historical_admitted=ad,admitted=new_ad,science_frames=((fabric,ad),),**limits)
    assert len(result['prior']['linked'])==3 and len(result['current']['linked'])==2
    assert {r[1] for r in result['current']['linked']}=={'SUPPORTED_ONLY'}
    assert len(result['current']['relation'].unadmitted)==1
    assert all(a==b for _,a,b in result['material_transitions'])
    assert result['selected'] is result['actual_history'] is None
    with pytest.raises(ValueError):
        joint.rechallenge(parent,field,fabric,after,j,material_change,current,
                          historical_admitted=ad,admitted=new_ad,**limits)
