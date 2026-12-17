"""Generated actual-owner circuit; no Study or source/actor warrant.
Run inside the common candidate after exact C164–171 owner integration.
"""
from dataclasses import replace
import json
import UNIVERSAL_EVIDENCE_INTERFACE as u
from mastra.field import Field, Activity
from C115_BECOMING_FORMATIONS import _episode, episode_id, canonical
from C168_MATERIAL_EVIDENCE_BINDING import Target, Binding, Plan, project
from C169_MATERIAL_FORMATION_SCREEN import screen_material
from C170_MATERIAL_SEMANTIC_ORIGINATION import prepare, originate, receive
from C171_MATERIAL_RECHALLENGE import Rechallenge, reopen


def formation(name, flow):
    activity=dict(key='successor-practice',offset=0,parties=['keeper'],veto=[],
                  uses={'stores':1} if flow=='draw' else {},
                  yields={'stores':1} if flow=='replenish' else {},
                  requires={},burdens={'keeper':1},excludes=[])
    edit=dict(account='Constructed alternative '+name,carry=[],retire=['prior-practice'],
              additions=[activity],new_resources=[],
              claims={'sustenance':dict(bearer='keeper',alternatives=[['successor-practice']])},
              trigger=dict(occurred=[],missing=[],stock_min={},lifetime_burden_min={},
                           repetitions={},needs_met=[],needs_unmet=[],relations_exercised=[]),
              relations=[dict(key='collective-provision',kind='locally invented mutual inventory practice',
                              bearers=['keeper'],controllers=[],activities=['successor-practice'],resources=['stores'])],
              lineage=[dict(before=[],after=['collective-provision'],account='Modeled emergence')])
    return dict(name=name,edit=edit)


def actual_fixture():
    field=Field('generated locality','initial edition',0,{'stores':1},(
        Activity('prior-practice',0,('keeper',),'generated premise',requires={'stores':1}),))
    parent=_episode(field,('prior-practice',),(),(),(),{'sustenance':('keeper',(('prior-practice',),))})
    source=u.Source('institutional ledger','generated edition','fixture:ledger','generated pin','controlled fixture only')
    obs=u.Observation('closing stores',u.Entity('storehouse','local record'),u.canonical(2),
                      source,'line 1',unit='unit',mode='MEASURED',status='ASSERTED')
    bundle=u.Bundle('fixture decoder',source,(obs,));fabric=u.EvidenceFabric.empty().admit(bundle)
    target=Target(episode_id(parent),parent.scope,'closing_stock','stores','unit','generated independent correspondence')
    binding=Binding(target,bundle.id,u.digest(obs.data()),source,'unit',(1,1),'generated exact mapping')
    plan=Plan(fabric.snapshot_digest,episode_id(parent),parent.scope,(binding,))
    admitted=(parent,source,obs,bundle,target,binding,plan)
    material_observation=project(fabric,plan,admitted=admitted)[0].observation
    return parent,field,fabric,plan,admitted+(material_observation,),obs,bundle


def test_actual_material_circuit_without_study_and_evidence_revision():
    parent,field,fabric,plan,admitted,obs,bundle=actual_fixture()
    request=prepare(parent,field,fabric,plan,admitted=admitted,task='Construct distinct reproductive formations')
    def callback(prompt):
        x=json.loads(prompt)
        assert x['independently_admitted_observations'][0]['lo']==2
        assert 'relation_inquiry' in x and 'empirical' not in x
        return canonical(dict(formations=[formation('replenishment','replenish'),formation('drawdown','draw')]))
    admitted+=(request,)
    candidate=originate(parent,field,fabric,request,callback,admitted=admitted)
    accepted=tuple(replace(p,warrant='independently admitted generated model') for _,p in candidate.alternatives)
    admitted+=(candidate,)+accepted
    inquiry=receive(parent,field,fabric,candidate,accepted,admitted=admitted)
    admitted+=(inquiry,)
    old=screen_material(parent,field,fabric,inquiry,admitted=admitted)
    assert old['material'].state=='COMPLETE_BOUNDED_MODELED_SUCCESSORS'
    assert tuple(x['material'] for x in old['formations'])==('COMPATIBLE_WITNESS','MATERIAL_PREDICTION_CONTRADICTED')
    assert any(e.unresolved for e,_ in old['material'].episodes)  # no automatic access
    assert all(e.relations[0][1]=='locally invented mutual inventory practice' for e,_ in old['material'].episodes)
    corrected=replace(obs,value_json='0',locator='corrected line 1')
    successor_bundle=u.Bundle('fixture decoder',obs.source,(corrected,))
    new_fabric=fabric.supersede(bundle.id,successor_bundle)
    binding=replace(plan.bindings[0],bundle_id=successor_bundle.id,observation_id=u.digest(corrected.data()))
    new_plan=replace(plan,snapshot=new_fabric.snapshot_digest,bindings=(binding,))
    new_inquiry=replace(inquiry,plan=new_plan);change=Rechallenge(inquiry,new_inquiry)
    new_admitted=tuple(x for x in admitted if x not in (obs,bundle,plan.bindings[0],plan,inquiry,old['observations'][0]))
    new_admitted+=(corrected,successor_bundle,binding,new_plan,new_inquiry,change)
    projected=project(new_fabric,new_plan,admitted=new_admitted)[0].observation
    new_admitted+=(projected,)
    report=reopen(parent,field,fabric,new_fabric,change,historical_admitted=admitted,admitted=new_admitted)
    assert tuple((before,after) for _,before,after in report['transitions'])==(
        ('COMPATIBLE_WITNESS','MATERIAL_PREDICTION_CONTRADICTED'),
        ('MATERIAL_PREDICTION_CONTRADICTED','COMPATIBLE_WITNESS'))
    assert report['selected'] is report['probability'] is report['actual_history'] is None
