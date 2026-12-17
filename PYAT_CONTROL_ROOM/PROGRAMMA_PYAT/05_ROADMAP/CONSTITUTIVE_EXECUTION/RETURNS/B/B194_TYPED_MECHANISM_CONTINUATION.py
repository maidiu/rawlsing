"""Continuing typed structural science with independent evidence changes.

Retain exact candidate/receipt and actual accepted theory separately. A model
response never changes the evidence; an evidence change never calls a model.
Historical admission frames are supplied externally on every replay.
"""
from dataclasses import asdict,dataclass,replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import digest
from B162_STRUCTURAL_ABDUCTION import _probe
from B156_OBSERVATION_CONTINUATION import _receive_change
from B179_COMMON_STRUCTURAL_BRIDGE import Limits,BridgeHold,assess
from B193_TYPED_MECHANISM_ORIGINATION import Candidate,nominate,receive,verify as verify_candidate


@dataclass(frozen=True)
class Record:
    inquiry: object
    limits: Limits
    snapshot: str
    observation_pin: str
    action: str
    change: object | None
    candidate: Candidate | None
    assessment: object | None
    parent: str | None
    identity: str


def _record(q,limits,obs,action,change,candidate,assessment,prior):
    r=Record(q,limits,obs['snapshot'],digest(obs),action,change,candidate,assessment,
             None if prior is None else prior.identity,'')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def _received(candidate,prior,f,admitted,scope):
    verify_candidate(candidate,f,admitted=admitted)
    previous=None if prior is None else prior.assessment
    if candidate.prior!=previous:
        raise BridgeHold('candidate is not a revision of current typed theory')
    if candidate.packet is None:
        if scope is not None:raise BridgeHold('decline has no new receiving scope')
        return previous
    return receive(candidate,f,scope,admitted=admitted)


def start(candidate,f,scope=None,*,admitted):
    if type(candidate) is not Candidate:raise BridgeHold('typed candidate required')
    obs=_probe(candidate.inquiry,f,admitted)
    result=_received(candidate,None,f,admitted,scope)
    return _record(candidate.inquiry,candidate.limits,obs,'START',None,candidate,result,None)


def _reassess(prior,f,admitted):
    a=prior.assessment
    return None if a is None else assess(prior.inquiry,f,json.loads(a.packet),a.scope,admitted=admitted,limits=prior.limits)


def replay(history,frames):
    if type(history) is not tuple or type(frames) is not tuple or not 1<=len(history)<=128 or len(history)!=len(frames):
        raise BridgeHold('bounded typed inquiry history and admission frame census required')
    prior=None;old_f=None
    for r,frame in zip(history,frames):
        if type(r) is not Record or type(frame) is not tuple or len(frame)!=2 or type(frame[1]) is not tuple:
            raise BridgeHold('invalid typed history frame')
        f,admitted=frame;obs=_probe(r.inquiry,f,admitted)
        if prior is not None and (r.inquiry!=prior.inquiry or r.limits!=prior.limits):
            raise BridgeHold('changed typed inquiry lineage')
        if r.action in ('START','REVISION'):
            if ((prior is None)!=(r.action=='START') or r.change is not None or type(r.candidate) is not Candidate
                    or r.candidate.inquiry!=r.inquiry or r.candidate.limits!=r.limits
                    or prior is not None and obs['snapshot']!=prior.snapshot):
                raise BridgeHold('unreceived evidence or unrelated typed theory revision')
            scope=r.assessment.scope if r.candidate.packet is not None and r.assessment is not None else None
            result=_received(r.candidate,prior,f,admitted,scope)
        elif r.action=='EVIDENCE' and prior is not None:
            if r.candidate is not None:raise BridgeHold('model response during evidence reception')
            _receive_change(r.change,old_f,f,admitted)
            result=_reassess(prior,f,admitted)
        else:raise BridgeHold('invalid typed scientific succession')
        if r!=_record(r.inquiry,r.limits,obs,r.action,r.change,r.candidate,result,prior):
            raise BridgeHold('changed retained typed scientific assessment')
        prior=r;old_f=f
    return prior


def advance(history,frames,after,change,*,admitted):
    prior=replay(history,frames)
    if len(history)>=128:raise BridgeHold('typed inquiry continuation cap')
    _receive_change(change,frames[-1][0],after,admitted)
    obs=_probe(prior.inquiry,after,admitted);result=_reassess(prior,after,admitted)
    return _record(prior.inquiry,prior.limits,obs,'EVIDENCE',change,None,result,prior)


def propose_revision(history,frames,proposer):
    prior=replay(history,frames)
    if len(history)>=128:raise BridgeHold('typed inquiry continuation cap')
    f,admitted=frames[-1]
    return nominate(prior.inquiry,f,proposer,admitted=admitted,limits=prior.limits,prior=prior.assessment)


def revise(history,frames,candidate,scope=None,*,admitted):
    prior=replay(history,frames)
    if len(history)>=128:raise BridgeHold('typed inquiry continuation cap')
    f,_=frames[-1]
    if type(candidate) is not Candidate or candidate.inquiry!=prior.inquiry or candidate.limits!=prior.limits:
        raise BridgeHold('unrelated typed revision candidate')
    obs=_probe(prior.inquiry,f,admitted)
    if obs['snapshot']!=prior.snapshot:raise BridgeHold('unreceived evidence during typed revision')
    result=_received(candidate,prior,f,admitted,scope)
    return _record(prior.inquiry,prior.limits,obs,'REVISION',None,candidate,result,prior)
