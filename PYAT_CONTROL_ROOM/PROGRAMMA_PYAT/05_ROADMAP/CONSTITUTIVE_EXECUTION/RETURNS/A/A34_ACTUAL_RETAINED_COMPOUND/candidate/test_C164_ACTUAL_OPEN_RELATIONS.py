"""Actual incumbent Field court, to execute in integrated common candidate."""
from copy import deepcopy
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C115_BECOMING_FORMATIONS import (_episode,Proposal,canonical,episode_id,advance,
    compile_field,view,exposure,need_positions)
from test_C120_FORMATION_LIFECYCLE import fixture

def proposed(parent,edit):
    return Proposal(episode_id(parent),canonical(edit),'independently admitted controlled model')

def test_unanticipated_relations_operate_in_actual_owner_and_continue():
    parent,field,edit=fixture()
    edit['relations'][0]['kind']='intergenerational ritual learning'
    other=deepcopy(edit)
    other['account']='different material form, no provision'
    other['claims']['shared-care']['alternatives']=[]
    other['relations'][0]['kind']='rotational ritual stewardship'
    p,q=proposed(parent,edit),proposed(parent,other)
    r=advance(parent,field,(p,q),admitted=(parent,p,q))
    assert r.state=='COMPLETE_BOUNDED_MODELED_SUCCESSORS'
    assert {e.relations[0][1] for e,_ in r.episodes}=={
        'intergenerational ritual learning','rotational ritual stewardship'}
    e,f=next((e,f) for e,f in r.episodes if e.attained==('shared-care',))
    assert view(e,f)['relations']==e.relations
    assert exposure(e,f)[0]['whole_relation_exercised']
    assert need_positions(e,f)['joint_capacity']==(0,1)
    future=dict(account='conditional reproduction',carry=list(f.rules),retire=[],
                additions=[],new_resources=[],claims={'shared-care':dict(bearer='cooperative',alternatives=[['care']])},
                trigger=deepcopy(edit['trigger']),relations=[dict(edit['relations'][0],kind='reciprocal ceremonial provisioning')],
                lineage=[dict(before=['cooperation'],after=['cooperation'],account='reconstitution')])
    future['trigger']['relations_exercised']=['cooperation']
    s=proposed(e,future);g,_,rr,lin=compile_field(e,f,s,admitted=(e,s))
    assert g is not None and rr[0][1]=='reciprocal ceremonial provisioning' and lin[0][2]=='CONTINUITY'
    assert e.relations[0][1]=='intergenerational ritual learning'
    forged=deepcopy(future);forged['relations'][0]['controllers']=['worker']
    b=proposed(e,forged)
    with pytest.raises(DiscoveryHold):compile_field(e,f,b,admitted=(e,b))
