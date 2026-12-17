"""Actual B155/B156 plus C115/C170 and C169; generated data, no provider."""
from dataclasses import replace
import json
import pytest
from C115_BECOMING_FORMATIONS import roots,episode_id,decode
from C168_MATERIAL_EVIDENCE_BINDING import Plan
from C169_MATERIAL_FORMATION_SCREEN import screen_material
from C170_MATERIAL_SEMANTIC_ORIGINATION import prepare,originate,receive
from C176_HETEROGENEOUS_FORMATION_CONTEXT import ScienceContext
from B156_OBSERVATION_CONTINUATION import start
from test_B155_OBSERVATION_SCIENCE import fixture
from test_C124_FORWARD_RECIPIENT import material


def test_actual_heterogeneous_science_conditions_material_proposal_not_fact():
    h,ma,_=material(resolved=True)
    stage=h.stages[0]
    parent,field=next((e,f) for e,f in roots(h.root,admitted=ma) if episode_id(e)==stage.parent_id)
    q,fabric,sa,theory,bundles=fixture()
    science=start(q,fabric,lambda _:json.dumps(theory),admitted=sa)
    context=ScienceContext(episode_id(parent),field.scope,(science,),'independently supplied generated contextual correspondence')
    plan=Plan(fabric.snapshot_digest,episode_id(parent),field.scope,())
    admitted=(*ma,*sa,context,plan)
    req=prepare(parent,field,fabric,plan,admitted=admitted,task='Construct reproductive alternatives',science=context)
    def callback(prompt):
        p=json.loads(prompt);s=p['scientific_context']
        assert s['record']==science.identity
        assert all(x[1]=='CONFLICTED' for x in s['assessment']['rivals'])
        assert {l['mode'] for a in s['operands'] for l in a['lenses']}=={'RULED','REPORTED','MEASURED'}
        assert p['independently_admitted_observations']==[]
        return json.dumps(dict(formations=[dict(name='alternative-'+str(i),edit=decode(p.packet)) for i,p in enumerate(stage.proposals)]))
    admitted+=(req,)
    candidate=originate(parent,field,fabric,req,callback,admitted=admitted)
    admitted+=(candidate,)
    inquiry=receive(parent,field,fabric,candidate,stage.proposals,admitted=admitted)
    report=screen_material(parent,field,fabric,inquiry,admitted=(*admitted,inquiry),access_plans=stage.access_plans,recipe_plans=stage.recipe_plans)
    assert report['observations']==()
    assert report['selected'] is None
    assert all(x['material']!='COMPATIBLE_WITNESS' for x in report['formations'])
    with pytest.raises(ValueError):
        prepare(parent,field,fabric,plan,admitted=tuple(x for x in admitted if x!=q),task='Construct reproductive alternatives',science=context)
