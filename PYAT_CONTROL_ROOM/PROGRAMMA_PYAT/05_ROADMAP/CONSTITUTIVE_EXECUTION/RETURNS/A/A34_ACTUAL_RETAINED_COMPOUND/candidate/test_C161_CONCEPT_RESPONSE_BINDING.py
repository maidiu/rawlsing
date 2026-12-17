"""Controlled C161 exact response binding, with actual B125/B144 compilation."""
import json
from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace as N
import pytest
from B125_SEMANTIC_ORIGINATION import compile_rivals
from C117_COMPOUND_FORMATION_INQUIRY import JointProposal,_verify_concept_response,_verify_context_receipt
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from test_C157_CONCEPTUAL_FORMATION_CONTEXT import packet,DOMAINS,SIGNALS

def fixture(monkeypatch,*,frozen,normalized):
    import C117_COMPOUND_FORMATION_INQUIRY as c
    p=packet();empirical=compile_rivals(p,DOMAINS,SIGNALS)
    # Controlled material-owner boundary; the C117 production function
    # delegates the full material compilation here in real use.
    def compile_material(parent,packet,compiled,*,normalized,frozen):
        return (tuple(packet['formations']),(),tuple(packet.get('associations',())))
    monkeypatch.setattr(c,'_compile_formations',compile_material)
    raw_packet=dict(formations=['formation-one','formation-two'])
    if not frozen:raw_packet['empirical']=p
    if normalized:raw_packet['associations']=['one-edge']
    raw=json.dumps(raw_packet)
    prompt='exact controlled concept and material prompt'
    receipt=dict(status='CALLBACK_RESPONSE_UNATTRIBUTED',
        packet_sha256=sha256(prompt.encode()).hexdigest(),
        response_sha256=sha256(raw.encode()).hexdigest(),empirical_authority=False,world_write=False)
    joint=JointProposal('parent','cut',json.dumps(empirical),'{}',tuple(raw_packet['formations']),
        model_receipt=json.dumps(receipt),normalized=normalized,
        associations=tuple(raw_packet.get('associations',())),conceptual=not frozen,model_response=raw)
    return joint,empirical,prompt

@pytest.mark.parametrize('frozen',[False,True])
@pytest.mark.parametrize('normalized',[False,True])
def test_response_replay_and_refusals(monkeypatch,frozen,normalized):
    joint,empirical,prompt=fixture(monkeypatch,frozen=frozen,normalized=normalized)
    def check(j=joint,e=empirical):
        _verify_context_receipt(j,prompt,allow_unattributed=True)
        _verify_concept_response(j,None,e,DOMAINS,SIGNALS,frozen=frozen)
    check()
    with pytest.raises(DiscoveryHold):_verify_context_receipt(joint,prompt)
    with pytest.raises(DiscoveryHold):_verify_context_receipt(joint,prompt+'x',allow_unattributed=True)
    with pytest.raises(DiscoveryHold,match='exact concept-bearing response'):
        check(replace(joint,model_response=joint.model_response+' '))
    with pytest.raises(DiscoveryHold,match='material response'):
        check(replace(joint,rivals=('altered','formation-two')))
    if normalized:
        with pytest.raises(DiscoveryHold,match='material response'):check(replace(joint,associations=()))
    if not frozen:
        # Same expanded rivals and internally valid different conceptual
        # meaning still cannot be substituted for the actual returned one.
        from copy import deepcopy
        p=packet();p['concepts'][0]['meaning']='different valid concept description'
        changed=compile_rivals(p,DOMAINS,SIGNALS)
        assert changed['rivals']==empirical['rivals']
        with pytest.raises(DiscoveryHold,match='scientific response'):check(e=changed)
    # Even a matching raw hash cannot turn duplicate JSON keys into a
    # valid original response. The actual B125 decoder owns this refusal.
    raw=joint.model_response[:-1]+', "formations": []}'
    rec=json.loads(joint.model_receipt);rec['response_sha256']=sha256(raw.encode()).hexdigest()
    with pytest.raises(ValueError,match='duplicate JSON'):
        check(replace(joint,model_response=raw,model_receipt=json.dumps(rec)))
