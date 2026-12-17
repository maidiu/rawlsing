"""Real U01/B155, controlled B125 decoder and B133 generic callback receipt."""
from dataclasses import replace
from types import ModuleType
import json,sys
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Bundle,observe
import B156_OBSERVATION_CONTINUATION as m
from B155_OBSERVATION_SCIENCE import ScienceHold
from test_B155_OBSERVATION_SCIENCE import fixture


@pytest.fixture
def wire(monkeypatch):
    # Exact decoder excerpt from B125, no Study imports in this environment.
    def decode_proposal(raw, *, byte_cap=65536):
        if type(raw) is not str or len(raw.encode("utf-8")) > byte_cap:
            raise ValueError("bounded JSON model response required")
        def unique(pairs):
            d = dict(pairs)
            if len(d)!=len(pairs):
                raise ValueError("duplicate JSON key")
            return d
        return json.loads(raw, object_pairs_hook=unique,
                          parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))
    b=ModuleType('B125_SEMANTIC_ORIGINATION');b.decode_proposal=decode_proposal
    monkeypatch.setitem(sys.modules,b.__name__,b)
    b=ModuleType('B133_SEMANTIC_MODEL_PROPOSER')
    def receipt_for(proposer,prompt,answer):
        if type(prompt) is not str or type(answer) is not str:raise ValueError('exact response')
        return dict(status='CALLBACK_RESPONSE_UNATTRIBUTED',packet_sha256=m._hash(prompt),response_sha256=m._hash(answer),empirical_authority=False,world_write=False)
    b.receipt_for=receipt_for;monkeypatch.setitem(sys.modules,b.__name__,b)


def test_actual_u01_revision_preserves_conjecture_without_model_call(wire):
    q,f,ad,p,rows=fixture();calls=[]
    def propose(s):calls.append(json.loads(s));return json.dumps(p)
    a=m.start(q,f,propose,admitted=ad);frames=((f,ad),)
    assert json.loads(a.assessment)['rivals'][0][1]=='CONFLICTED'
    after=f.revoke(rows[1].id);change=m.Change(f.snapshot_digest,after.snapshot_digest,'REVOKE',rows[1].id,None,'competent source removal')
    new_ad=tuple(x for x in ad if x!=rows[1])+ (change,)
    b=m.advance((a,),frames,after,change,admitted=new_ad)
    assert len(calls)==1 and b.proposal==a.proposal and b.response is None
    assert json.loads(b.assessment)['rivals'][0][1]=='SUPPORTED_ONLY'
    assert m.replay_chain((a,b),(*frames,(after,new_ad)))==b
    with pytest.raises(ScienceHold):m.replay_chain((a,b),((f,new_ad),(after,new_ad)))


def test_new_evidence_requires_independent_exact_transition(wire):
    q,f,ad,p,rows=fixture();a=m.start(q,f,lambda _:json.dumps(p),admitted=ad);frames=((f,ad),)
    l=q.operands[1].lenses[0];b=Bundle('later',l.source,(observe(l.predicate,l.subject,0,l.source,'p4',at=l.at,context={'season':'winter'},unit=l.unit,mode=l.mode),))
    after=f.supersede(rows[2].id,b);c=m.Change(f.snapshot_digest,after.snapshot_digest,'SUPERSEDE',rows[2].id,b,'independent correction')
    for bad in (ad,(*ad,c),(*ad,b)):
        with pytest.raises(ScienceHold):m.advance((a,),frames,after,c,admitted=bad)
    forged=replace(c,action='ADMIT',old_id=None)
    with pytest.raises(ScienceHold):m.advance((a,),frames,after,forged,admitted=(*ad,b,forged))
    r=m.advance((a,),frames,after,c,admitted=(*ad,b,c))
    assert json.loads(r.assessment)['rivals'][0][1]=='COUNTERSUPPORTED_ONLY'


def test_model_decline_retains_existing_theory_and_receipt(wire):
    q,f,ad,p,_=fixture();a=m.start(q,f,lambda _:json.dumps(p),admitted=ad);frames=((f,ad),)
    b=m.revise((a,),frames,lambda _:json.dumps({'decline':'No distinct explanation'}))
    assert b.proposal==a.proposal and b.assessment==a.assessment and b.response!=a.response
    assert m.replay_chain((a,b),(*frames,frames[0]))==b
    root=m.start(q,f,lambda _:json.dumps({'decline':'Not enough grounds'}),admitted=ad)
    assert root.proposal is None and root.assessment is None
    later=m.revise((root,),frames,lambda _:json.dumps(p));assert later.assessment is not None


def test_callback_cannot_change_live_owner(wire):
    q,f,ad,p,rows=fixture()
    def mutate(_):f.active=tuple(x for x in f.active if x!=rows[1].id);return json.dumps(p)
    with pytest.raises(ScienceHold,match='changed during'):m.start(q,f,mutate,admitted=ad)


def test_wire_and_lineage_tampering_refused(wire):
    q,f,ad,p,_=fixture();a=m.start(q,f,lambda _:json.dumps(p),admitted=ad);frames=((f,ad),)
    for changed in (replace(a,assessment='{}'),replace(a,parent='foreign'),replace(a,receipt='{}')):
        changed=replace(changed,identity=m._id(changed))
        with pytest.raises(ScienceHold):m.replay_chain((changed,),frames)
    with pytest.raises(ValueError):m.start(q,f,lambda _:'{"decline":"one","decline":"two"}',admitted=ad)
