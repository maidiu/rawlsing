"""Continuing temporal science on B170's exact historical quotient.

Actual independently received U01 changes reassess the retained conjecture.
A new semantic callback changes the theory, not the source. Past source cuts
and their admissions are explicit replay inputs, never authority from storage.
"""
from dataclasses import asdict, dataclass, replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B155_OBSERVATION_SCIENCE import ScienceHold,_text
from B156_OBSERVATION_CONTINUATION import _receipt,_receive_change
from B169_TEMPORAL_MECHANISMS import _scope as _fixed_scope
from B170_TEMPORAL_QUOTIENT import Limits,_limits,abduct as _fixed_abduct
from B173_EPOCH_MECHANISMS import EpochInquiry,_epochs,abduct as _epoch_abduct


@dataclass(frozen=True)
class Record:
    inquiry: object
    limits: Limits
    snapshot: str
    observation_pin: str
    action: str
    change: object | None
    prompt: str | None
    response: str | None
    receipt: str | None
    proposal: str | None
    assessment: object | None
    parent: str | None
    identity: str


def _scope(q,f,admitted):
    if type(q) is EpochInquiry:
        obs,by,_=_epochs(q,f,admitted);return obs,by
    return _fixed_scope(q,f,admitted)


def _epoch_prompt(q,obs,by,prior):
    temporal=json.loads(_prompt(q.temporal,obs,by,prior))
    temporal['task']='Construct or revise plural finite mechanisms across explicitly admitted epochs. State and parameter domains may change. Each adjacent boundary must explicitly generate every new state and parameter from old state, old parameters and declared boundary drives. Preserve rival lineage and all dated probe bindings. No empirical or causal authority.'
    temporal['epochs']=[asdict(e) for e in q.epochs]
    exemplar=temporal['output']['rivals'][0]
    epochs=[];bridges=[];offset=0
    for e in q.epochs:
        model=dict(exemplar,outputs={k:v for k,v in exemplar['outputs'].items() if offset<=by[k]<offset+len(e.cuts)})
        epochs.append(dict(key=e.key,rivals=[model,dict(model,name='rival2',account='alternative mechanism',updates={'stock':['state','stock']})]));offset+=len(e.cuts)
    for a,b in zip(q.epochs,q.epochs[1:]):
        bridges.append({'from':a.key,'to':b.key,'rivals':[dict(name=n,account='explicit boundary',drivers=[],parameters={},states={'stock':['state','stock']}) for n in ('rival','rival2')]})
    temporal['output']=dict(reason='explanation',epochs=epochs,bridges=bridges)
    p=canonical(temporal)
    if len(p.encode())>2_000_000:raise ScienceHold('epoch continuation prompt cap')
    return p


def _prompt(q,obs,by,prior):
    if type(q) is EpochInquiry:return _epoch_prompt(q,obs,by,prior)
    previous=None
    if prior is not None:
        candidates=[]
        if prior.assessment is not None:
            for raw in prior.assessment.candidates:
                c=json.loads(raw)
                candidates.append(dict(name=c['name'],histories=c['histories'],compatible=c['compatible'],
                    closest_mismatches=c['closest_mismatches'],joint_vector_count=len(c['joint_predictions']),
                    examples=c['joint_predictions'][:2]))
        previous=dict(identity=prior.identity,proposal=None if prior.proposal is None else json.loads(prior.proposal),
            assessment_pin=None if prior.assessment is None else prior.assessment.identity,candidates=candidates)
    p=canonical(dict(task='Construct or revise distinct finite temporal mechanisms. Independently ordered cuts and probe meanings constrain the scientific question. Retained experience is not a new source or actual causal identification. Hypothetical parameters persist; drives can vary; state updates are synchronous and refer to the preceding state. Do not invent evidence or rights.',
        cuts=[asdict(c) for c in q.cuts],probe_cuts=by,observations=obs,prior=previous,
        grammar=[['const',0],['state','name'],['parameter','name'],['driver','name'],['map','expression',[[0,1],[1,0]]],['if','Boolean','expression','expression'],['eq','expression','expression'],['and','Boolean','Boolean'],['or','Boolean','Boolean'],['not','Boolean']],
        output=dict(reason='explanation',rivals=[dict(name='rival',account='hypothetical mechanism',parameters=[],drivers=[],states=[dict(name='stock',meaning='provisional state meaning',domain=[0,1],initial=[0,1])],updates={'stock':['map',['state','stock'],[[0,1],[1,0]]]},outputs={k:['eq',['state','stock'],['const',1]] for k in by})]),
        alternative=dict(decline='reason no distinct defensible conjecture is available')))
    if len(p.encode())>2_000_000:raise ScienceHold('temporal continuation prompt cap')
    return p


def _proposal(response,prior):
    from B125_SEMANTIC_ORIGINATION import decode_proposal
    v=decode_proposal(response)
    if type(v) is dict and set(v)=={'decline'}:
        if not _text(v['decline']):raise ScienceHold('invalid temporal model decline')
        return None if prior is None else prior.proposal
    return canonical(v)


def _record(q,limits,obs,action,change,prompt,response,receipt,proposal,assessment,prior):
    r=Record(q,limits,obs['snapshot'],digest(obs),action,change,prompt,response,receipt,proposal,assessment,
             None if prior is None else prior.identity,'')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def _assess(q,f,proposal,admitted,limits,obs):
    if proposal is None:return None
    engine=_epoch_abduct if type(q) is EpochInquiry else _fixed_abduct
    a=engine(q,f,json.loads(proposal),admitted=admitted,limits=limits)
    if a.observation_pin!=digest(obs):raise ScienceHold('temporal assessment owner changed')
    return a


def _solicit(q,f,proposer,admitted,limits,prior):
    _limits(limits);obs,by=_scope(q,f,admitted);prompt=_prompt(q,obs,by,prior)
    raw=proposer(prompt)
    from B133_SEMANTIC_MODEL_PROPOSER import receipt_for
    receipt=canonical(receipt_for(proposer,prompt,raw));_receipt(prompt,raw,receipt)
    proposal=_proposal(raw,prior);a=_assess(q,f,proposal,admitted,limits,obs)
    if _scope(q,f,admitted)!=(obs,by):raise ScienceHold('evidence changed during temporal callback')
    return _record(q,limits,obs,'SOLICIT',None,prompt,raw,receipt,proposal,a,prior)


def start(q,f,proposer,*,admitted,limits=Limits()):
    return _solicit(q,f,proposer,admitted,limits,None)


def replay(history,frames):
    if type(history) is not tuple or type(frames) is not tuple or not 1<=len(history)<=128 or len(history)!=len(frames):
        raise ScienceHold('bounded retained temporal history and frame census required')
    prior=None;old_f=None
    for r,frame in zip(history,frames):
        if type(r) is not Record or type(frame) is not tuple or len(frame)!=2 or type(frame[1]) is not tuple:
            raise ScienceHold('invalid temporal record or admission frame')
        f,admitted=frame;_limits(r.limits);obs,by=_scope(r.inquiry,f,admitted)
        if prior is not None and (r.inquiry!=prior.inquiry or r.limits!=prior.limits):raise ScienceHold('changed temporal inquiry lineage')
        if r.action=='SOLICIT':
            if r.change is not None or prior is not None and obs['snapshot']!=prior.snapshot:raise ScienceHold('unreceived evidence during temporal theory revision')
            if r.prompt!=_prompt(r.inquiry,obs,by,prior):raise ScienceHold('changed temporal model prompt')
            _receipt(r.prompt,r.response,r.receipt);proposal=_proposal(r.response,prior)
        elif r.action=='EVIDENCE' and prior is not None:
            _receive_change(r.change,old_f,f,admitted)
            if any(x is not None for x in (r.prompt,r.response,r.receipt)):raise ScienceHold('model change during temporal evidence reception')
            proposal=prior.proposal
        else:raise ScienceHold('invalid temporal scientific succession')
        a=_assess(r.inquiry,f,proposal,admitted,r.limits,obs)
        if r!=_record(r.inquiry,r.limits,obs,r.action,r.change,r.prompt,r.response,r.receipt,proposal,a,prior):
            raise ScienceHold('changed retained temporal scientific assessment')
        prior=r;old_f=f
    return prior


def advance(history,frames,after,change,*,admitted):
    prior=replay(history,frames)
    if len(history)>=128:raise ScienceHold('temporal continuation cap')
    _receive_change(change,frames[-1][0],after,admitted)
    obs,_=_scope(prior.inquiry,after,admitted)
    a=_assess(prior.inquiry,after,prior.proposal,admitted,prior.limits,obs)
    return _record(prior.inquiry,prior.limits,obs,'EVIDENCE',change,None,None,None,prior.proposal,a,prior)


def revise(history,frames,proposer):
    prior=replay(history,frames)
    if len(history)>=128:raise ScienceHold('temporal continuation cap')
    f,admitted=frames[-1]
    return _solicit(prior.inquiry,f,proposer,admitted,prior.limits,prior)
