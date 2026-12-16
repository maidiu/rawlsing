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
        material_calls.append(pid)
        return dict(text=json.dumps(dict(formations=[
            dict(name=r['name'],edit=decode(p.packet)) for r,p in
            zip(x['empirical']['frozen_rivals'],by_parent[pid].proposals)])),
            model='generated-test-transport',usage=None)
    model=ModelProposer(material_transport,model='fixture',provider='test',series='C141-material',
        authorize=lambda d:'generated-only-material-decision',receipt_sink=material_bank.append,max_calls=2)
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
