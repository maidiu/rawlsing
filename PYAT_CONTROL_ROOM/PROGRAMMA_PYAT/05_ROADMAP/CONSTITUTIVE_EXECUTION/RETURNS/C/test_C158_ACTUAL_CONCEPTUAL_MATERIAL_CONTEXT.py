"""Actual B144/B145 concept continuation into the existing material court."""
import json
from dataclasses import replace
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from B133_SEMANTIC_MODEL_PROPOSER import ModelProposer
from B125_SEMANTIC_ORIGINATION import encode
from C35_TARGET_FAMILY import capture
from C115_BECOMING_FORMATIONS import episode_id,decode
from C124_FORWARD_RECIPIENT import replay
from C141_FRONTIER_FORMATION_CONTINUATION import Plan,originate,screen,reassess
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from test_C140_ACTUAL_BRANCHING_PROFILE_LIFE import branches
from test_B128_SEMANTIC_BRIDGE import hypotheses

def test_actual_concepts_enter_material_origination_and_additive_challenge(tmp_path):
    e=acquire(tmp_path,'OPPOSED',edition_suffix='-C158')
    s=study(e);s.learn('XWYZ');s.learn('XWPQ')
    name='provisional livelihood orientation'
    def conceptual(g,states):
        packet=hypotheses(g,states)
        a,b=states['Y'],states['P']
        packet['concepts']=[dict(name=name,meaning='controlled organization of normative responses',
            axes=['Y','P'],classes=[dict(name='same',cells=[[a[0],b[0]],[a[1],b[1]]]),
                dict(name='different',cells=[[a[0],b[1]],[a[1],b[0]]])],
            audit_targets=['Q'],audit_contexts=[])]
        for r,st in zip(packet['rivals'],('same','different')):
            r['claims'][0]['event']=dict(concept=name,states=[st])
        return packet
    def science_transport(q):
        x=json.loads(q['prompt'].split('\nPacket:\n',1)[1])
        if x['previous_rivals']:packet=dict(rivals=[],reason='Retain exact conceptual account')
        else:
            g=next(v for v in x['configurations'] if v.get('kind')=='UNOBSERVED_BRIDGE'
                   and set(v['scope'])=={'Y','P'})
            packet=conceptual(g,{k:x['roles'][k]['states'] for k in ('Y','P')})
        return dict(text=json.dumps(packet),model='generated-test-transport',usage=None)
    bank=[]
    model=ModelProposer(science_transport,model='fixture',provider='test',series='C158-science',
        authorize=lambda d:'generated-only-test-decision',receipt_sink=bank.append,max_calls=2)
    out=s.pursue_semantic_science(model,rounds=2,authorized_offers=(('Y','P'),),
        issuer=lambda q:issue_followup(e,targets=q)[0],jobs=1,scan_budget=48,bridge_budget=64,
        higher_budget=0,max_signals=32,timeout_ms=10000)
    frozen=out['history'];assert len(frozen)==2 and s.calls==1
    assert frozen[0]['proposal']['conceptual_diagnostics'][0]['status']=='UNMEASURED_CONCEPT_DIAGNOSTIC_JOINT'
    extra=issue_followup(e,targets=('Y','P','Q'))[0]
    revised=study(e);revised.acquired.extend(s.acquired)
    for panel in s.panels:revised.learn(''.join(panel))
    revised.acquired.append(extra);revised.learn('YPQ')
    e['path'].unlink()
    layers,ad=branches();history=layers[0][0];stage=layers[1][1].stages[-1]
    _,pairs=replay(history,admitted=ad)
    parent,field=next((p,f) for p,f in pairs if episode_id(p)==stage.parent_id)
    prompts=[]
    def material_transport(q):
        x=json.loads(q['prompt'].split('\nPacket:\n',1)[1])
        c=x['empirical']['conceptual_context'];prompts.append(c)
        assert c['definitions'][0]['name']==name
        assert c['diagnostics'][0]['status']=='UNMEASURED_CONCEPT_DIAGNOSTIC_JOINT'
        return dict(text=json.dumps(dict(formations=[dict(name=r['name'],edit=decode(p.packet))
                    for r,p in zip(x['empirical']['frozen_rivals'],stage.proposals)])),
                    model='generated-test-transport',usage=None)
    snap,new_snap=capture(s),capture(revised)
    plan=Plan(history,snap,encode(frozen),(episode_id(parent),),
              'independent conditional formation inquiry',timeout_ms=10000)
    ad=(*ad,snap,new_snap,plan)
    model=ModelProposer(material_transport,model='fixture',provider='test',series='C158-material',
        authorize=lambda d:'generated-only-test-decision',receipt_sink=bank.append,max_calls=1)
    reading=originate(s,plan,model,admitted=ad)
    joint=next(v.joint for v in reading.opportunities if v.parent==stage.parent_id)
    assert joint is not None and json.loads(joint.conceptual_context)==prompts[0]
    ad=(*ad,joint)
    old=screen(s,plan,joint,stage,admitted=ad)
    assert old.conceptual_context==prompts[0] and old.candidate_history==layers[1][1]
    stale=replace(joint,conceptual_context='')
    with pytest.raises(DiscoveryHold,match='conceptual definition or diagnostic'):
        screen(s,plan,stale,stage,admitted=(*ad,stale))
    result=reassess(s,revised,plan,joint,stage,admitted=ad,new_snapshot=new_snap)
    a,b=result['before'],result['after']
    assert a['material'] is b['material']
    assert a['conceptual_context']['definitions']==b['conceptual_context']['definitions']
    assert a['conceptual_context']['uses']==b['conceptual_context']['uses']
    assert a['conceptual_context']['diagnostics'][0]['status']=='UNMEASURED_CONCEPT_DIAGNOSTIC_JOINT'
    assert b['conceptual_context']['diagnostics'][0]['status']=='OBSERVED_DESCRIPTIVE_CONCEPT_REFINEMENT_NOT_SEMANTIC_AUTHORITY'
    assert a['conceptual_context']['cut']!=b['conceptual_context']['cut']
    assert model.attempts==1 and len(prompts)==1 and s.calls==1 and revised.calls==0
    assert name not in s.meanings and name not in revised.meanings
    # Fresh C117 grammar: same B144 compiler, independently admitted material
    # alternatives; no false failure from expanded-only packet replay.
    from C117_COMPOUND_FORMATION_INQUIRY import originate as fresh,screen as check
    def fresh_transport(q):
        x=json.loads(q['prompt'].split('\nPacket:\n',1)[1])
        assert x['contract']['conceptual_construction']['optional_packet_key']=='concepts'
        g=next(g for g in x['empirical']['configurations'] if set(g['scope'])&{'Y','P'})
        packet=conceptual(g,x['empirical']['roles'])
        return dict(text=json.dumps(dict(empirical=packet,formations=[
            dict(name=r['name'],edit=decode(p.packet)) for r,p in zip(packet['rivals'],stage.proposals)])),
            model='generated-test-transport',usage=None)
    fresh_model=ModelProposer(fresh_transport,model='fixture',provider='test',series='C158-fresh',
        authorize=lambda d:'generated-only-test-decision',receipt_sink=bank.append,max_calls=1)
    f=fresh(revised,parent,field,fresh_model,conceptual=True,max_signals=32,scan_budget=48)
    f_ad=(*ad,f)
    report=check(revised,parent,field,f,stage.proposals,admitted=f_ad)
    assert report['conceptual_context']['definitions']==json.loads(f.empirical_packet)['concepts']
    assert report['conceptual_context']['diagnostics'][0]['status']=='OBSERVED_DESCRIPTIVE_CONCEPT_REFINEMENT_NOT_SEMANTIC_AUTHORITY'
    assert report['actual_history'] is report['selected'] is None
