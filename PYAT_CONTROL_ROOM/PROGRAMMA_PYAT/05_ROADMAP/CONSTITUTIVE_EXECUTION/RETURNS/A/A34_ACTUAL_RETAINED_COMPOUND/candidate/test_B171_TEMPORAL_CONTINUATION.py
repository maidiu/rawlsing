from dataclasses import replace
from copy import deepcopy
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Bundle,observe
from B155_OBSERVATION_SCIENCE import ScienceHold
from B156_OBSERVATION_CONTINUATION import Change
from B171_TEMPORAL_CONTINUATION import start,advance,revise,replay
from test_B169_TEMPORAL_MECHANISMS import fixture
from test_B156_OBSERVATION_CONTINUATION import wire


def counts(r):return tuple(json.loads(x)['compatible'] for x in r.assessment.candidates)


def test_independently_revoked_historical_evidence_reopens_mechanism_without_callback(wire):
    q,f,ad,p,rows=fixture();calls=[]
    def model(raw):calls.append(raw);return json.dumps(p)
    a=start(q,f,model,admitted=ad);assert counts(a)==(1,0)
    after=f.revoke(rows[1].id);change=Change(a.snapshot,after.snapshot_digest,'REVOKE',rows[1].id,None,'independent removal')
    new=tuple(x for x in ad if x!=rows[1])+ (change,)
    b=advance((a,),((f,ad),),after,change,admitted=new)
    assert b.proposal==a.proposal and b.response is None and len(calls)==1
    assert counts(b)==(2,2) and b.parent==a.identity
    assert replay((a,b),((f,ad),(after,new)))==b
    with pytest.raises(ScienceHold):replay((a,b),((f,new),(after,new)))
    for x in (change,q,q.bindings[0]):
        with pytest.raises(ScienceHold):advance((a,),((f,ad),),after,change,admitted=tuple(y for y in new if y!=x))


def test_contradictory_archival_answer_and_replacement_are_distinct(wire):
    q,f,ad,p,rows=fixture();a=start(q,f,lambda _:json.dumps(p),admitted=ad)
    old=rows[1].observations[0];b=Bundle('contrary',old.source,(observe(old.predicate,old.subject,1,old.source,'contrary',at=old.at,unit=old.unit,mode=old.mode),))
    after=f.admit(b);c=Change(a.snapshot,after.snapshot_digest,'ADMIT',None,b,'independent contrary source')
    new=(*ad,b,c);x=advance((a,),((f,ad),),after,c,admitted=new)
    assert counts(x)==(2,2) and dict(x.assessment.probe_labels)['p2']=='CONFLICTED'
    corrected=after.revoke(rows[1].id);c2=Change(x.snapshot,corrected.snapshot_digest,'REVOKE',rows[1].id,None,'independent correction')
    newer=(*new,c2);y=advance((a,x),((f,ad),(after,new)),corrected,c2,admitted=newer)
    assert counts(y)==(1,2) and dict(y.assessment.probe_labels)['p2']=='COUNTERSUPPORTED_ONLY'
    assert a.proposal==x.proposal==y.proposal
    assert replay((a,x,y),((f,ad),(after,new),(corrected,newer)))==y


def test_model_decline_and_reconstruction_retain_previous_packet_and_receipt(wire):
    q,f,ad,p,_=fixture();a=start(q,f,lambda _:json.dumps(p),admitted=ad);frames=((f,ad),)
    d=revise((a,),frames,lambda _:json.dumps({'decline':'No distinct explanation'}))
    assert a.proposal==d.proposal and a.assessment==d.assessment
    calls=[];new=deepcopy(p);new['rivals'][0]['updates']['stock']=['const',1]
    def model(raw):calls.append(json.loads(raw));return json.dumps(new)
    b=revise((a,d),(*frames,frames[0]),model)
    assert calls[0]['prior']['identity']==d.identity and b.proposal!=d.proposal
    assert counts(b)==(0,0) and b.parent==d.identity
    assert replay((a,d,b),(frames[0],)*3)==b
    root=start(q,f,lambda _:json.dumps({'decline':'Insufficient'}),admitted=ad)
    assert root.proposal is None and root.assessment is None
    successor=revise((root,),frames,lambda _:json.dumps(p));assert counts(successor)==(1,0)


def test_callback_mutation_and_unreceived_source_change_refused(wire):
    q,f,ad,p,rows=fixture();a=start(q,f,lambda _:json.dumps(p),admitted=ad)
    def mutate(raw):f.active=tuple(x for x in f.active if x!=rows[1].id);return json.dumps(p)
    with pytest.raises(ScienceHold):revise((a,),((f,ad),),mutate)
    q,f,ad,p,rows=fixture();a=start(q,f,lambda _:json.dumps(p),admitted=ad)
    for bad in (replace(a,proposal='{}'),replace(a,parent='foreign'),replace(a,receipt='{}')):
        with pytest.raises((ScienceHold,ValueError)):replay((bad,),((f,ad),))
