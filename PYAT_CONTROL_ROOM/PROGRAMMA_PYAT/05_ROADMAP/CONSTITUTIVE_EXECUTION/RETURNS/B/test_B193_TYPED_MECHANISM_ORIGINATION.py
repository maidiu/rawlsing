"""Actual U01/B162/B179/A120 owner, controlled semantic callback."""
from dataclasses import asdict,replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope,BridgeHold
from B193_TYPED_MECHANISM_ORIGINATION import nominate,receive,verify
from test_B189_ACTUAL_ABSTRACTION import fixture


def packet(a):
    return dict(packet=json.loads(a.packet),interpretations=[dict(rival=b.rival,probe=b.probe,variable=b.variable,
        values=[json.loads(x) for x in b.values_json],explanation='provisional model interpretation') for b in a.scope.bindings])


def test_actual_candidate_receiving_is_separate_from_model_proposal():
    a,f,ad,*_=fixture(False);calls=[]
    def proposer(raw):calls.append(json.loads(raw));return canonical(packet(a))
    old=tuple(x for x in ad if x!=a.scope and x not in a.scope.bindings)
    c=nominate(a.inquiry,f,proposer,admitted=old)
    assert len(calls)==1 and c.packet==a.packet and c.snapshot==a.snapshot
    assert json.loads(c.receipt)['empirical_authority'] is False
    assert verify(c,f,admitted=old)==c and len(calls)==1
    with pytest.raises(BridgeHold):receive(c,f,a.scope,admitted=old)
    assert receive(c,f,a.scope,admitted=ad)==a and len(calls)==1
    forged=tuple(Binding(x.rival,x.probe,x.variable,x.values_json,'PROPOSAL_SYNTAX_ONLY') for x in c.interpretations)
    s=Scope(digest(json.loads(c.packet)),digest(asdict(c.inquiry)),forged,'PROPOSAL_SYNTAX_ONLY')
    with pytest.raises(BridgeHold):receive(c,f,s,admitted=(*old,*forged,s))


def test_reject_invalid_candidate_and_preserve_decline():
    a,f,ad,*_=fixture(False);body=packet(a)
    body['packet']['rivals'][0]['equations'][0]['table'].pop()
    with pytest.raises(BridgeHold,match='incomplete'):nominate(a.inquiry,f,lambda _:canonical(body),admitted=ad)
    body=packet(a);body['interpretations'].pop()
    with pytest.raises(BridgeHold,match='incomplete'):nominate(a.inquiry,f,lambda _:canonical(body),admitted=ad)
    c=nominate(a.inquiry,f,lambda _:canonical({'decline':'Not enough grounds'}),admitted=ad)
    assert c.packet is None and c.decline and verify(c,f,admitted=ad)==c
    with pytest.raises(BridgeHold):receive(c,f,a.scope,admitted=ad)


def test_changed_receiving_interpretation_receipt_and_source_refused():
    a,f,ad,*_=fixture(False);c=nominate(a.inquiry,f,lambda _:canonical(packet(a)),admitted=ad)
    b=replace(a.scope.bindings[0],values_json=('2',));s=replace(a.scope,bindings=(b,*a.scope.bindings[1:]))
    with pytest.raises(BridgeHold,match='differs'):receive(c,f,s,admitted=(*ad,b,s))
    with pytest.raises(ValueError):verify(replace(c,receipt='{}'),f,admitted=ad)
    with pytest.raises(ValueError):verify(c,f.revoke(f.history[0].id),admitted=ad)
    def mutate(_):f.active=();return canonical(packet(a))
    with pytest.raises(BridgeHold,match='changed during'):nominate(a.inquiry,f,mutate,admitted=ad)
