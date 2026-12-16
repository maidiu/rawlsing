"""Actual retained independent releases + material continuity/rupture to C6."""
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
import pytest
from C115_BECOMING_FORMATIONS import Proposal,canonical,episode_id,decode
from C124_FORWARD_RECIPIENT import Stage,History,Demand,Entrance,replay
from C133_TEMPORAL_FORMATION_RECIPIENT import Phase,Plan,read
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from test_C124_FORWARD_RECIPIENT import material,source

def second_stage(history,ad):
    family,pairs=replay(history,admitted=ad)
    parent,field=next((e,f) for e,f in pairs if 'work-care' in e.attained and e.schedule==('care','labor'))
    assert dict(parent.stock)['voucher']==0
    proposals=[]
    for original in history.stages[0].proposals:
        body=decode(original.packet)
        body['new_resources']=[]
        body['retire']=list(field.rules)
        body['lineage']=[dict(before=['work-care-link'],after=['work-care-link'],
             account='same institutional relation, distinct feasible organization')]
        p=Proposal(episode_id(parent),canonical(body),'controlled next institutional regime')
        proposals.append(p)
    stage=Stage(episode_id(parent),tuple(proposals))
    new=replace(history,stages=(*history.stages,stage))
    return new,(*ad,parent,*proposals,stage,new)

def test_temporal_refusal_preserves_material_change_and_local_entrances(tmp_path):
    import A20_TEMPORAL_JOINT_COURT as a
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra import recipient as r
    from C35_TARGET_FAMILY import capture
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA,HELD_WORLD_STATE
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    from rawlsing_next.pre553_s04_general_joint_algebra import S04GeneralAlgebraError
    def wave(name,mode):
        path=tmp_path/name;path.mkdir()
        e=acquire(path,mode,edition_suffix='-C133-'+name)
        s=study(e);s.learn('XWYZ');s.learn('XWPQ')
        p,_,_=issue_followup(e);s.acquired.append(p);s.learn('XWYP')
        finding,qref,sl=source(s,'XWYP')
        e['path'].unlink()
        return s,finding,qref,sl,e
    l,lf,lq,ls,le=wave('old','ALIGNED')
    rgt,rf,rq,rs,re=wave('new','OPPOSED')
    history,ad,_=material();new,ad=second_stage(history,ad)
    scope,ts=a.scope((0,1,2,3),2)
    entries=tuple(Entrance(k,'C133-conditional',0) for k in (ENTRY_PARENT,ENTRY_NADIA))
    def phase(s,f,q,sl,h,time):
        demand=Demand(h,'worker',q,f.receipt.ref,sl,('0','0'),('labor','care'),
             'controlled wave-local worker crosswalk',warrant='conditional institutional demand')
        return Phase(demand,capture(s),time,tuple((k,s.refs[k],s.meanings[k]) for k in f.question.axes),
             'controlled independently dated formation cut')
    lp=phase(l,lf,lq,ls,history,scope['left_time']);rp=phase(rgt,rf,rq,rs,new,scope['right_time'])
    ws=tuple(r._resolve(s,f)[0].joint_workspace(q) for s,f,q in ((l,lf,lq),(rgt,rf,rq)))
    ad=(*ad,*entries,lp,rp,lp.demand,rp.demand,lp.snapshot,rp.snapshot)
    def run(**qualification):
        _,p,registry=a.qualify(*ws,scope,ts,**qualification)
        plan=Plan(lp,rp,2,scope['population_ref'],p,'controlled temporal material conjunction')
        return read(l,rgt,lf,rf,plan,admitted=(*ad,p,plan),entrances=entries,registry=registry)
    refused=run(fail=('instrument_release_and_route',))
    assert refused.state=='COMPLETE_CONDITIONAL_TEMPORAL_MATERIAL_READ'
    assert refused.temporal['state']=='NONCOMPARABLE__NO_MOVEMENT' and refused.empirical_movement is None
    assert refused.transitions and refused.other_left_episodes
    assert {t.prior_material for t in refused.transitions}=={'FEASIBLE'}
    assert {t.successor_material for t in refused.transitions}=={'CONTINGENT','BLOCKED_IN_MODEL'}
    assert any(t.needs_lost for t in refused.transitions)
    assert all(t.prior_unresolved for t in refused.transitions)
    for x in (refused.left,refused.right):
        for c in x.cases:
            for ent,v in c.provisions:
                for packet,world in v.entrances:
                    assert packet.material()['world_or_actor_issuer'] is None
                    assert world.step['state']==HELD_WORLD_STATE and not world.step['cells']
    good=run()
    assert good.temporal['state']=='OBSERVED_RAW_JOINT_REDISTRIBUTION'
    assert good.empirical_movement['joint_total_variation']==a.frac(1)
    assert {t.successor:t for t in refused.transitions}=={t.successor:t for t in good.transitions}
    assert good.individual_transition is good.causal_attribution is good.selected is None
    assert l.calls==rgt.calls==0
    old=le['resolver'].record
    try:
        le['resolver'].record=replace(old,currentness='REVOKED')
        with pytest.raises((ValueError,WorkloadAdmissionError,S04GeneralAlgebraError,DiscoveryHold)):run()
    finally:le['resolver'].record=old
