import json
import pytest
from B155_OBSERVATION_SCIENCE import ScienceHold
from B156_OBSERVATION_CONTINUATION import Change
from B158_OBSERVATION_ACQUISITION import Cell,Outcome,Offer,Receipt
from B171_TEMPORAL_CONTINUATION import start,replay,advance,revise
from B172_TEMPORAL_ACQUISITION import plan,receive
from B173_EPOCH_MECHANISMS import abduct
from test_B173_EPOCH_MECHANISMS import example
from test_B172_TEMPORAL_ACQUISITION import answer
from test_B156_OBSERVATION_CONTINUATION import wire


def test_epoch_callback_prompt_schema_and_revision(wire):
    q,f,ad,p,rows=example();calls=[]
    def proposer(raw):calls.append(json.loads(raw));return json.dumps(p)
    r=start(q,f,proposer,admitted=ad)
    assert r.assessment==abduct(q,f,p,admitted=ad)
    assert len(calls)==1 and len(calls[0]['epochs'])==2
    assert abduct(q,f,calls[0]['output'],admitted=ad).inquiry==q
    g=f.revoke(rows[1].id);change=Change(r.snapshot,g.snapshot_digest,'REVOKE',rows[1].id,None,'independent withdrawal')
    new=(*ad,change);x=advance((r,),((f,ad),),g,change,admitted=new)
    assert x.proposal==r.proposal and len(calls)==1
    assert [json.loads(c)['compatible'] for c in x.assessment.candidates]==[2,2]
    y=revise((r,x),((f,ad),(g,new)),lambda _:json.dumps({'decline':'no new mechanism'}))
    assert y.proposal==r.proposal and y.assessment==x.assessment
    assert replay((r,x,y),((f,ad),(g,new),(g,new)))==y


def test_epoch_acquisition_actual_receipt_no_model_replacement(wire):
    q,f,ad,p,rows=example();f=f.revoke(rows[1].id)
    lens=q.temporal.structural.inquiry.operands[2].lenses[0]
    o=Offer('new era archive',(lens,),(Outcome('yes',(Cell(lens,'ASSERTED','3'),)),Outcome('no',(Cell(lens,'ASSERTED','1'),)),Outcome('unavailable',None)),'independent qualified offer')
    ad=(*ad,o);calls=[]
    def proposer(raw):calls.append(raw);return json.dumps(p)
    a=start(q,f,proposer,admitted=ad);history=(a,);frames=((f,ad),);pl=plan(history,frames,(o,))
    assert pl.base==(('feedback',2),('stagnation',2)) and pl.minimal_discriminating==((o.key,),)
    b=answer(o,3);g=f.admit(b);c=Change(a.snapshot,g.snapshot_digest,'ADMIT',None,b,'independent receipt')
    rc=Receipt(pl.identity,a.identity,o,o.outcomes[0],a.snapshot,g.snapshot_digest,b.id,'received answer')
    new=(*ad,b,c,rc);got=receive(history,frames,pl,rc,g,c,admitted=new);x=got.record
    assert len(calls)==1 and x.proposal==a.proposal
    assert [json.loads(c)['compatible'] for c in x.assessment.candidates]==[1,0]
    assert replay((a,x),(*frames,(g,new)))==x
    assert not plan((a,x),(*frames,(g,new)),(o,),attempted=got.attempted).candidates
    with pytest.raises(ScienceHold):receive(history,frames,pl,rc,g,c,admitted=(*ad,b,c))
