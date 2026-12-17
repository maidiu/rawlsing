"""Actual typed science owners; controlled semantic callback wire only."""
from dataclasses import asdict,replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B156_OBSERVATION_CONTINUATION import Change
from B179_COMMON_STRUCTURAL_BRIDGE import Scope,BridgeHold
from B193_TYPED_MECHANISM_ORIGINATION import nominate
from B194_TYPED_MECHANISM_CONTINUATION import start,advance,propose_revision,revise,replay
from test_B189_ACTUAL_ABSTRACTION import fixture
from test_B193_TYPED_MECHANISM_ORIGINATION import packet


def counts(r):return tuple(json.loads(x)['compatible'] for x in r.assessment.candidates)


def test_actual_evidence_reassessment_and_model_revision_retains_prior():
    a,f,ad,*_=fixture(False);calls=[]
    def model(raw):calls.append(json.loads(raw));return canonical(packet(a))
    c=nominate(a.inquiry,f,model,admitted=ad);r=start(c,f,a.scope,admitted=ad);assert counts(r)==(2,2)
    g=f.revoke(f.history[0].id);ch=Change(f.snapshot_digest,g.snapshot_digest,'REVOKE',f.history[0].id,None,'independent source withdrawal');new=(*ad,ch)
    x=advance((r,),((f,ad),),g,ch,admitted=new)
    assert counts(x)==(4,4) and x.candidate is None and len(calls)==1 and x.assessment.packet==a.packet
    h=(r,x);frames=((f,ad),(g,new));assert replay(h,frames)==x
    def replacement(raw):
        calls.append(json.loads(raw));p=packet(a);p['packet']['reason']='new account after retraction';return canonical(p)
    c2=propose_revision(h,frames,replacement)
    assert calls[-1]['prior']['identity']==x.assessment.identity and len(calls)==2
    s=replace(a.scope,packet_pin=digest(json.loads(c2.packet)));newer=(*new,s)
    with pytest.raises(BridgeHold):revise(h,frames,c2,s,admitted=new)
    y=revise(h,frames,c2,s,admitted=newer)
    assert y.assessment.packet!=x.assessment.packet and y.parent==x.identity and len(calls)==2
    assert replay((*h,y),(*frames,(g,newer)))==y
    with pytest.raises(ValueError):replay((*h,y),(*frames,(f,newer)))


def test_decline_preserves_theory_and_unreceived_candidate_cannot_replace():
    a,f,ad,*_=fixture(False);c=nominate(a.inquiry,f,lambda _:canonical(packet(a)),admitted=ad)
    r=start(c,f,a.scope,admitted=ad);h=(r,);frames=((f,ad),)
    d=propose_revision(h,frames,lambda _:canonical({'decline':'No defensible alternative'}))
    x=revise(h,frames,d,admitted=ad);assert x.assessment==r.assessment and x.candidate.decline
    assert replay((r,x),(frames[0],frames[0]))==x
    with pytest.raises(BridgeHold):revise(h,frames,c,a.scope,admitted=ad)
    with pytest.raises(BridgeHold):revise(h,frames,d,a.scope,admitted=ad)
    with pytest.raises(BridgeHold):replay((r,replace(x,parent='wrong')),(frames[0],frames[0]))


def test_declined_root_can_receive_later_theory_after_independent_change():
    a,f,ad,*_=fixture(False);c=nominate(a.inquiry,f,lambda _:canonical({'decline':'No basis'}),admitted=ad)
    r=start(c,f,admitted=ad);assert r.assessment is None
    g=f.revoke(f.history[0].id);ch=Change(f.snapshot_digest,g.snapshot_digest,'REVOKE',f.history[0].id,None,'independent change');new=(*ad,ch)
    x=advance((r,),((f,ad),),g,ch,admitted=new);assert x.assessment is None
    h=(r,x);frames=((f,ad),(g,new));c2=propose_revision(h,frames,lambda _:canonical(packet(a)))
    y=revise(h,frames,c2,a.scope,admitted=new);assert counts(y)==(4,4)
    assert replay((*h,y),(*frames,(g,new)))==y
