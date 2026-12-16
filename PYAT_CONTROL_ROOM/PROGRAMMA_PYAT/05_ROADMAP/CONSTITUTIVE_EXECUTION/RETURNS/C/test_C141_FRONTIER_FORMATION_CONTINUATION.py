"""Actual B133/B135 semantic construction across two exact material parents."""
import json
from dataclasses import replace
import pytest
from C115_BECOMING_FORMATIONS import episode_id,decode
from C124_FORWARD_RECIPIENT import replay
from C141_FRONTIER_FORMATION_CONTINUATION import Plan,originate,screen
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from test_C140_ACTUAL_BRANCHING_PROFILE_LIFE import branches

def test_actual_frozen_science_constructs_two_independent_material_continuations(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from B133_SEMANTIC_MODEL_PROPOSER import ModelProposer
    from B125_SEMANTIC_ORIGINATION import encode
    from C35_TARGET_FAMILY import capture
    from test_B128_SEMANTIC_BRIDGE import hypotheses
    e=acquire(tmp_path,'OPPOSED',edition_suffix='-C141')
    s=study(e);s.learn('XWYZ');s.learn('XWPQ')
    science_bank=[];material_bank=[];material_calls=[]
    def science_transport(q):
        x=json.loads(q['prompt'].split('\nPacket:\n',1)[1])
        if x['previous_rivals']:packet=dict(rivals=[],reason='Retain frozen scientific claims')
        else:
            g=next(v for v in x['configurations'] if v.get('kind')=='UNOBSERVED_BRIDGE'
                   and set(v['scope'])=={'Y','P'})
            packet=hypotheses(g,{k:x['roles'][k]['states'] for k in ('Y','P')})
        return dict(text=json.dumps(packet),model='generated-test-transport',usage=None)
    p=ModelProposer(science_transport,model='fixture',provider='test',series='C141-science',
        authorize=lambda d:'generated-only-test-decision',receipt_sink=science_bank.append,max_calls=2)
    out=s.pursue_semantic_science(p,rounds=2,authorized_offers=(('Y','P'),),
        issuer=lambda q:issue_followup(e,targets=q)[0],jobs=1,scan_budget=48,bridge_budget=64,
        higher_budget=0,max_signals=32,timeout_ms=10000)
    frozen=out['history'];assert len(frozen)==2 and s.calls==1
    if tuple('XWYP') not in s.panels:
        s.acquired.append(issue_followup(e,targets=tuple('XWYP'))[0])
        s.learn('XWYP')
    # Independently acquire one additional exact joint on the same basis
    # before removing the carrier; the old Study is not changed.
    extra=issue_followup(e,targets=tuple('XWZQ'))[0]
    revised=study(e);revised.learn('XWYZ');revised.learn('XWPQ')
    revised.acquired.extend(s.acquired)
    for panel in s.panels:
        if panel not in revised.panels:revised.learn(''.join(panel))
    revised.acquired.append(extra);revised.learn('XWZQ')
    e['path'].unlink()
    layers,ad=branches();history=layers[0][0]
    by_parent={h.stages[-1].parent_id:h.stages[-1] for h in layers[1]}
    _,pairs=replay(history,admitted=ad)
    parents=tuple(sorted((x for x,f in pairs if episode_id(x) in by_parent),key=lambda x:dict(x.stock)['voucher']))
    ids=tuple(episode_id(x) for x in parents);assert len(ids)==2
    def material_transport(q):
        x=json.loads(q['prompt'].split('\nPacket:\n',1)[1]);pid=x['material']['parent']
        assert x['empirical']['frozen_rivals']==frozen[-1]['active']
        assert x['empirical']['history_record']==frozen[-1]['id']
        context=x['material']['historical_challenges']
        assert context['parent']==pid
        material_calls.append(pid)
        formations=[dict(name=r['name'],edit=decode(p.packet)) for r,p in
                    zip(x['empirical']['frozen_rivals'],by_parent[pid].proposals)]
        # A generated transport changes a prospective physical edit when
        # the actual earlier challenge is adverse, not the past itself.
        if not context['material_path_clear']:
            edit=formations[0]['edit']
            labor=next(a for a in edit['additions'] if a['key']=='labor')
            labor['yields']['voucher']=labor['yields'].get('voucher',0)+1
        return dict(text=json.dumps(dict(formations=formations)),
            model='generated-test-transport',usage=None)
    model=ModelProposer(material_transport,model='fixture',provider='test',series='C141-material',
        authorize=lambda d:'generated-only-material-decision',receipt_sink=material_bank.append,max_calls=3)
    snapshot=capture(s)
    plan=Plan(history,snapshot,encode(frozen),ids,'independent material continuation inquiry',attempt_budget=1,
              timeout_ms=10000)
    ad=(*ad,snapshot,*parents,plan)
    first=originate(s,plan,model,admitted=ad)
    rows={x.parent:x for x in first.opportunities}
    assert rows[ids[0]].state=='PROPOSED_NOT_ADMITTED'
    assert rows[ids[1]].state=='UNSEARCHED_MODEL_BATCH_BUDGET'
    assert first.entered_attempts==1 and material_calls==[ids[0]]
    j=rows[ids[0]].joint
    assert all(not p.warrant for _,_,p in j.rivals)
    with pytest.raises(DiscoveryHold):screen(s,plan,j,by_parent[ids[0]],admitted=ad)
    result=screen(s,plan,j,by_parent[ids[0]],admitted=(*ad,j))
    assert result.candidate_history==layers[1][0]
    assert result.model_receipt==json.loads(rows[ids[0]].model_receipt)
    from C141_FRONTIER_FORMATION_CONTINUATION import reassess
    revised_snapshot=capture(revised);ad=(*ad,revised_snapshot)
    changed=reassess(s,revised,plan,j,by_parent[ids[0]],admitted=(*ad,j),
                     new_snapshot=revised_snapshot)
    assert changed['material_context']==j.material_context and len(changed['added'])==16
    assert changed['before']['material'] is changed['after']['material']
    assert changed['before']['model_receipt']==changed['after']['model_receipt']==result.model_receipt
    assert changed['before']['cut']!=changed['after']['cut']
    assert all(a['material']==b['material'] and a['recipe']==b['recipe'] and a['witnesses']==b['witnesses']
               for a,b in zip(changed['before']['rivals'],changed['after']['rivals']))
    assert model.attempts==1 and s.calls==1 and revised.calls==0
    # Explicit new request resumes only the unsearched branch, never a
    # hidden retry or a chosen material history.
    next_plan=replace(plan,requests=(ids[1],))
    ad=(*ad,next_plan)
    second=originate(s,next_plan,model,admitted=ad)
    row=next(x for x in second.opportunities if x.parent==ids[1])
    assert row.state=='PROPOSED_NOT_ADMITTED' and material_calls==list(ids)
    next_result=screen(s,next_plan,row.joint,by_parent[ids[1]],admitted=(*ad,row.joint))
    assert next_result.candidate_history==layers[1][1]
    assert result.empirical==next_result.empirical
    assert result.scientific_record==next_result.scientific_record==frozen[-1]['id']
    assert result.selected is next_result.selected is result.issued is next_result.issued is None
    assert all(p.warrant=='' for x in (j,row.joint) for _,_,p in x.rivals)
    assert s.calls==1 and capture(s)==snapshot
    # Actual independently admitted material-screen-to-C6 recipient. One
    # branch uses the same source; another independently acquired later
    # source cut uses its own exact local query and profile correspondence.
    from C143_SCREENED_FORMATION_RECIPIENT import Request,read as screened_read
    from C117_COMPOUND_FORMATION_INQUIRY import MaterialObservation
    from C124_FORWARD_RECIPIENT import Demand,Entrance
    from C129_FORWARD_PROFILE_STAFFING import Plan as LocalPlan,Binding
    from mastra.participation import Participation
    from mastra.families import Event
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA
    from test_C124_FORWARD_RECIPIENT import source
    later_path=tmp_path/'recipient-wave';later_path.mkdir()
    later_e=acquire(later_path,'ALIGNED',edition_suffix='-C144')
    later=study(later_e);later.learn('XWYZ');later.learn('XWPQ')
    later.acquired.append(issue_followup(later_e,targets=tuple('XWYP'))[0])
    later.learn('XWYP');later_e['path'].unlink()
    entrances=tuple(Entrance(k,'C144-modeled-slot',0) for k in (ENTRY_PARENT,ENTRY_NADIA))
    all_ad=(*ad,j,row.joint,*entrances)
    def bind(origin,conjecture,stage,candidate,destination):
        nonlocal all_ad
        obs=MaterialObservation(stage.parent_id,'closing_stock','voucher',1,1,
             'independent controlled closing-stock challenge','same modeled stock/unit/cut')
        stage=replace(stage,observations=(obs,))
        candidate=replace(candidate,stages=(*candidate.stages[:-1],stage))
        all_ad=(*all_ad,obs,stage,candidate)
        finding,qref,sl=source(destination,'XWYP')
        demand=Demand(candidate,'worker',qref,finding.receipt.ref,sl,('0','0'),('labor','care'),
                      'independent local worker correspondence',warrant='conditional course')
        snap=capture(destination);axes=tuple((k,destination.refs[k],destination.meanings[k]) for k in finding.question.axes)
        domain=next(a for a in snap.axes if a.name=='Y')
        event=Event(('Y',),frozenset((v,) for v in domain.states))
        links=tuple(Participation(k,b,event,'independent modeled local role/profile premise')
                    for k,b in (('labor','worker'),('care','worker'),('care','household:child')))
        _,pairs=replay(candidate,admitted=all_ad)
        bindings=tuple(Binding(sc,links,'independent role/profile correspondence')
                       for sc in dict.fromkeys(f.scope for _,f in pairs))
        local=LocalPlan(demand,snap,'work-care','worker',axes,bindings,'controlled local profile hypothesis')
        req=Request(origin,conjecture,stage,local,(obs,),(),'independent successor recipient correspondence')
        all_ad=(*all_ad,demand,snap,*links,*bindings,local,req)
        return finding,req
    first_f,first_req=bind(plan,j,by_parent[ids[0]],result.candidate_history,s)
    second_f,second_req=bind(next_plan,row.joint,by_parent[ids[1]],next_result.candidate_history,later)
    denied=tuple(v for v in all_ad if v!=first_req.recipient.demand.history)
    with pytest.raises(DiscoveryHold):
        screened_read(s,s,first_f,first_req,admitted=denied,entrances=entrances)
    a=screened_read(s,s,first_f,first_req,admitted=all_ad,entrances=entrances)
    b=screened_read(s,later,second_f,second_req,admitted=all_ad,entrances=entrances)
    assert a.state==b.state=='COMPLETE_BOUNDED_SCREENED_PROFILE_READ'
    assert a.screened.empirical==b.screened.empirical
    assert a.local.plan.snapshot==snapshot and b.local.plan.snapshot==capture(later)
    assert a.local.plan.snapshot.basis!=b.local.plan.snapshot.basis
    assert {v.episode for v in a.episodes}=={episode_id(e) for e in a.screened.episodes}
    assert {v.episode for v in b.episodes}=={episode_id(e) for e in b.screened.episodes}
    # A concrete full-course poor-stock episode contradicts the independent
    # closing-stock observation, but its actual C6 support is not erased.
    assert any(v.empirical_status=='PREDICTION_CONTRADICTED'
               and v.independent_material_evaluation[0]=='CONTRADICTED'
               and v.state=='PROFILE_SUPPORT_IN_BOUNDED_MODEL' for v in a.episodes)
    assert any(v.independent_material_evaluation[0]=='COMPATIBLE'
               and v.state=='PROFILE_SUPPORT_IN_BOUNDED_MODEL' for v in b.episodes)
    assert all(a.local.profiles[i].witnesses[k].episode==v.episode
               for v in a.episodes for i,ks in v.profile_witnesses for k in ks)
    assert all(b.local.profiles[i].witnesses[k].episode==v.episode
               for v in b.episodes for i,ks in v.profile_witnesses for k in ks)
    assert len(material_calls)==2 and s.calls==1 and later.calls==0
    # Normalized scientific/formation incidence: two explanations can
    # refer to one independently possible material formation, with one
    # explanation also linked to a second physical edit. Use the richer
    # predecessor so both distinct later courses have staffed witnesses.
    from C117_COMPOUND_FORMATION_INQUIRY import ScopedAssociation
    from C115_BECOMING_FORMATIONS import key
    normal_plan=replace(next_plan,normalized=True)
    normal_calls=[];normal_bank=[]
    def normal_transport(q):
        x=json.loads(q['prompt'].split('\nPacket:\n',1)[1])
        assert x['material']['parent']==ids[1] and 'associations' in x['output_contract']
        rs=[r['id'] for r in x['empirical']['frozen_rivals']]
        normal_calls.append(tuple(rs))
        return dict(text=json.dumps(dict(formations=[
            dict(name=n,edit=decode(p.packet)) for n,p in zip(('F1','F2'),by_parent[ids[1]].proposals)],
            associations=[dict(rival_id=rs[i],formation_name=n,rationale='independent modeled explanation '+str(i)+' '+n)
                          for i,n in ((0,'F1'),(1,'F1'),(0,'F2'))])),
                    model='generated-test-transport',usage=None)
    normal_model=ModelProposer(normal_transport,model='fixture',provider='test',series='C153-normal',
        authorize=lambda d:'generated-only-material-decision',receipt_sink=normal_bank.append,max_calls=1)
    n_ad=(*all_ad,normal_plan)
    n=originate(s,normal_plan,normal_model,admitted=n_ad)
    nj=next(x.joint for x in n.opportunities if x.parent==ids[1])
    assert nj.normalized and not nj.rivals and len(nj.formations)==2 and len(nj.associations)==3
    assert tuple(p.packet for _,p in nj.formations)==tuple(p.packet for p in second_req.stage.proposals)
    assert all(not x.warrant for x in nj.associations)
    assert all(not p.warrant for _,p in nj.formations)
    grants=tuple(ScopedAssociation(nj,replace(x,warrant='independently admitted scoped account'))
                 for x in nj.associations)
    nr=replace(second_req,origin=normal_plan,joint=nj,accepted_associations=grants)
    n_ad=(*n_ad,nj,nr,*grants)
    out=screened_read(s,later,second_f,nr,admitted=n_ad,entrances=entrances)
    f1,f2=(key(p.packet) for _,p in nj.formations)
    r1,r2=normal_calls[0]
    assert len(out.screened.formations)==2 and len(out.screened.accounts)==3
    assert out.screened.relation.unsearched==((r2,f2),) and not out.screened.relation.unadmitted
    assert out.screened.empirical==b.screened.empirical
    assert out.screened.episodes==b.screened.episodes
    assert len(out.episodes)==len(b.episodes)
    def physical(x):
        return tuple((v.episode,v.scope,v.proposal_id,v.independent_material_status,
                      v.independent_material_evaluation,v.recipe_state,v.profile_witnesses,v.material_history)
                     for v in x.episodes)
    assert physical(out)==physical(b)
    assert all(v.rival_id is v.empirical_status is v.compound_status is None for v in out.episodes)
    assert any(v.proposal_id==f1 and v.profile_witnesses and len(v.accounts)==2 for v in out.episodes)
    assert any(v.proposal_id==f2 and v.profile_witnesses and len(v.accounts)==1 for v in out.episodes)
    assert all(tuple(x[0].rival_id for x in v.accounts)==(r1,r2) for v in out.episodes if v.proposal_id==f1)
    assert all(v.unsearched_rivals==(r2,) for v in out.episodes if v.proposal_id==f2)
    # Revoking one scoped account leaves material alternatives, all local
    # profile evidence and the other accounts unchanged.
    revoked_ad=tuple(x for x in n_ad if x!=grants[0])
    revoked=screened_read(s,later,second_f,nr,admitted=revoked_ad,entrances=entrances)
    assert physical(revoked)==physical(out)
    assert len(revoked.screened.accounts)==2 and revoked.screened.relation.unadmitted==((r1,f1),)
    assert all(v.unadmitted_rivals==(r1,) for v in revoked.episodes if v.proposal_id==f1)
    assert normal_model.attempts==1 and len(normal_calls)==1
    assert out.selected is out.probability is out.actor_state_transition is None
    # Same earlier material episode, Study, science and proposal menu,
    # independently challenged parent context. The new callback must see
    # the contradiction and can change future material edits only.
    old_stage=history.stages[0]
    contrary=MaterialObservation(old_stage.parent_id,'closing_stock','voucher',1,1,
             'controlled contrary earlier observation','same material unit/cut')
    challenged_stage=replace(old_stage,observations=(contrary,))
    challenged_history=replace(history,stages=(challenged_stage,))
    challenged_plan=replace(plan,history=challenged_history,requests=(ids[0],))
    challenged_ad=(*all_ad,contrary,challenged_stage,challenged_history,challenged_plan)
    assert replay(challenged_history,admitted=challenged_ad)[0].levels==replay(history,admitted=all_ad)[0].levels
    challenged=originate(s,challenged_plan,model,admitted=challenged_ad)
    new_joint=next(v.joint for v in challenged.opportunities if v.parent==ids[0])
    assert material_calls==[*ids,ids[0]] and new_joint is not None
    assert new_joint.parent_id==j.parent_id and new_joint.empirical_packet==j.empirical_packet
    assert new_joint.rivals[0][2].packet!=j.rivals[0][2].packet
    assert not json.loads(new_joint.material_context)['material_path_clear']
    assert json.loads(new_joint.material_context)['material_history'][-1][4]=='CONTRADICTED'
    assert json.loads(j.material_context)['material_history'][-1][4]=='NO_INDEPENDENT_MATERIAL_CHALLENGE'
    assert json.loads(new_joint.model_receipt)['descriptor']['packet_sha256']!=json.loads(j.model_receipt)['descriptor']['packet_sha256']
    with pytest.raises(DiscoveryHold,match='historical material challenge context'):
        screen(s,challenged_plan,j,by_parent[ids[0]],admitted=challenged_ad)
    relabelled=replace(j,material_context=new_joint.material_context)
    with pytest.raises(DiscoveryHold,match='model receipt does not bind exact historical material prompt'):
        screen(s,challenged_plan,relabelled,by_parent[ids[0]],admitted=(*challenged_ad,relabelled))
    with pytest.raises(DiscoveryHold,match='changed material proposal'):
        screen(s,challenged_plan,new_joint,by_parent[ids[0]],admitted=(*challenged_ad,new_joint))
    assert all(not p.warrant for _,_,p in new_joint.rivals) and s.calls==1
    # Revocation of the origin cut must not be hidden by an independent
    # still-live recipient Study.
    from mastra.families import Held
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    resolver=e['resolver'];old=resolver.record
    try:
        resolver.record=replace(old,currentness='REVOKED')
        with pytest.raises((DiscoveryHold,Held,WorkloadAdmissionError)):
            screened_read(s,later,second_f,second_req,admitted=all_ad,entrances=entrances)
    finally:resolver.record=old
