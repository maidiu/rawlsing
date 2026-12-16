from dataclasses import replace
import json
import pytest
from B155_OBSERVATION_SCIENCE import ScienceHold
from B156_OBSERVATION_CONTINUATION import start,Change
from B158_OBSERVATION_ACQUISITION import Cell,Outcome,Offer,Receipt
from B160_OBSERVATION_PORTFOLIO import *
from UNIVERSAL_EVIDENCE_INTERFACE import Bundle,observe
from test_B156_OBSERVATION_CONTINUATION import wire
from test_B159_OBSERVATION_DISCOVERY import sample,qualify


def setup():
    q,f,ad,theory,left,right,spec,packet=sample()
    root=start(q,f,lambda _:json.dumps(theory),admitted=ad)
    return (*retain((root,),((f,ad),)),left,right,spec,packet)


def offer(l,key):return Offer(key,(l,),(Outcome('higher',(Cell(l,'ASSERTED','8'),)),Outcome('unavailable',None)),'independent archive offer')


def test_cross_question_unavailable_alias_conserved(wire):
    p,fs,l,r,spec,packet=setup();f,ad=fs[-1][-1];o=offer(r,'first attempt');ad=(*ad,o);fs=(((f,ad),),)
    a=plan_current(p,fs,(o,));root=p.episodes[-1].history[-1]
    receipt=Receipt(a.inner.identity,root.identity,o,o.outcomes[1],root.snapshot,root.snapshot,None,'independently unavailable')
    p,fs=receive_current(p,fs,a,receipt,f,None,admitted=(*ad,receipt));ad=fs[-1][-1][1]
    calls=[]
    def discover(raw):calls.append(json.loads(raw));return json.dumps(spec)
    n=nominate_next(p,fs,discover,admitted=ad)
    assert calls[0]['retained_experience']['episodes'][0]['attempts'][0]['outcome']=='unavailable'
    q,ad=qualify(n,l,r,spec,ad);p2,fs2=open_next(p,fs,n,q,lambda _:json.dumps(packet),admitted=ad)
    alias=offer(r,'renamed same scope');fresh=offer(l,'new scope');f,ad=fs2[-1][-1];fs2=(*fs2[:-1],((f,(*ad,alias,fresh)),))
    a2=plan_current(p2,fs2,(alias,fresh));assert a2.excluded==(alias.key,) and a2.inner.offers==(fresh,)
    assert plan_current(p2,fs2,(alias,)).inner is None
    assert replay_portfolio(p2,fs2)[0]==p2.episodes[-1].history[-1]
    with pytest.raises(ScienceHold):replay_portfolio(Portfolio((p2.episodes[-1],)),(fs2[-1],))
    with pytest.raises(ScienceHold):replay_portfolio(Portfolio((replace(p2.episodes[0],attempted=()),p2.episodes[1])),fs2)


def test_actual_returned_answer_conserved_into_new_question(wire):
    p,fs,l,r,spec,packet=setup();f,ad=fs[-1][-1];o=offer(r,'new archive');ad=(*ad,o);fs=(((f,ad),),)
    a=plan_current(p,fs,(o,));root=p.episodes[-1].history[-1]
    bundle=Bundle('returned record',r.source,(observe(r.predicate,r.subject,8,r.source,'extra-record',context=r.context,at=r.at,unit=r.unit,mode=r.mode),))
    after=f.admit(bundle);change=Change(root.snapshot,after.snapshot_digest,'ADMIT',None,bundle,'admitted new evidence')
    receipt=Receipt(a.inner.identity,root.identity,o,o.outcomes[0],root.snapshot,after.snapshot_digest,bundle.id,'independent returned answer')
    p,fs=receive_current(p,fs,a,receipt,after,change,admitted=(*ad,bundle,change,receipt))
    assert p.episodes[0].history[-1].proposal==root.proposal
    ad=fs[-1][-1][1];n=nominate_next(p,fs,lambda _:json.dumps(spec),admitted=ad)
    experience=json.loads(n.experience)['episodes'][0];assert experience['snapshot']==after.snapshot_digest and experience['attempts'][0]['returned_bundle']==bundle.id
    q,ad=qualify(n,l,r,spec,ad);p2,fs2=open_next(p,fs,n,q,lambda _:json.dumps(packet),admitted=ad)
    assert p2.episodes[-1].history[0].snapshot==after.snapshot_digest
    assert len(p2.episodes[0].history)==2
    assert replay_portfolio(p2,fs2)[0].inquiry==q
    with pytest.raises(ScienceHold):open_next(p,fs,replace(n,experience='{}'),q,lambda _:json.dumps(packet),admitted=ad)


def test_current_revision_and_root_nomination_require_history(wire):
    p,fs,l,r,spec,packet=setup();f,ad=fs[-1][-1]
    prior=p.episodes[0].history[-1];p,fs=revise_current(p,fs,lambda _:json.dumps({'decline':'Retain prior theory'}))
    assert p.episodes[0].history[-1].proposal==prior.proposal
    n=nominate_next(p,fs,lambda _:json.dumps(spec),admitted=ad);q,ad=qualify(n,l,r,spec,ad)
    p,fs=open_next(p,fs,n,q,lambda _:json.dumps(packet),admitted=ad)
    with pytest.raises(ScienceHold):retain(p.episodes[-1].history,fs[-1])
    with pytest.raises(ScienceHold):replay_portfolio(p,fs[:-1])
