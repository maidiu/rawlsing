"""Continuing scientific work over independently replayed C91/C92 histories.

The scientific record is not a source grant. C92 receives atomic archival
answers; the same named conjectures are challenged on the contracted graph.
Only a new explicit callback can revise the theory, not the historical facts.
"""
from dataclasses import asdict,dataclass,replace
from hashlib import sha256
import json
from B149_HISTORICAL_SCIENCE import ScienceHold,read_owner,_project_owner
from B150_HISTORICAL_MEANING import validate,context,assess_qualified


@dataclass(frozen=True)
class Config:
    budget: int=100000
    row_cap: int=4096
    pair_budget: int=100000
    package_cap: int=4096
    signal_cap: int=32


@dataclass(frozen=True)
class Record:
    qualified: object
    plan: object
    revision: object | None
    config: Config
    limits: str
    support: object
    meaning: str
    prompt: str
    answer: str
    receipt: str
    assessment: str
    parent: str | None
    record_id: str


def _json(v):
    return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)


def _hash(s):return sha256(s.encode('utf-8')).hexdigest()


def _limits(v):
    if type(v) is not dict or set(v)-{'history_limits','constitution_limits','lineage_limits','plan_limits'}:
        raise ScienceHold('invalid owner replay limits')
    return json.loads(_json(v))


def _config(c):
    if type(c) is not Config or any(type(v) is not int or v<1 for v in asdict(c).values()) or c.signal_cap>256:
        raise ScienceHold('invalid bounded scientific configuration')


def _evaluate(q,support,answer,admitted,c):
    from B125_SEMANTIC_ORIGINATION import decode_proposal
    return _json(assess_qualified(support,decode_proposal(answer),q,admitted=admitted,
                                 pair_budget=c.pair_budget,package_cap=c.package_cap))


def _receipt(prompt,answer,receipt):
    r=json.loads(receipt)
    if (type(r) is not dict or r.get('response_sha256')!=_hash(answer)
            or r.get('empirical_authority') is not False or r.get('world_write') is not False):
        raise ScienceHold('changed callback response receipt')
    if r.get('status')=='CALLBACK_RESPONSE_UNATTRIBUTED':
        pin=r.get('packet_sha256')
    elif r.get('status')=='CANDIDATE_TEXT_RETURNED_NOT_EMPIRICAL_WARRANT':
        descriptor=r.get('descriptor')
        if type(descriptor) is not dict or r.get('request_sha256')!=_hash(_json(descriptor)):
            raise ScienceHold('changed model request descriptor')
        pin=descriptor.get('packet_sha256')
    else:raise ScienceHold('unknown semantic receipt grade')
    if pin!=_hash(prompt):raise ScienceHold('changed callback prompt receipt')


def _id(r):
    # Owner graph and admissions are replayed separately, never authenticated
    # by this content identifier. Exact source identity is the owner's record.
    from B125_SEMANTIC_ORIGINATION import digest
    return digest((r.qualified,r.plan,r.revision,r.config,r.limits,r.support,
                   r.meaning,r.prompt,r.answer,r.receipt,r.assessment,r.parent))


def _record(q,p,revision,c,limits,support,meaning,prompt,answer,receipt,result,parent):
    r=Record(q,p,revision,c,limits,support,meaning,prompt,answer,receipt,result,parent,'')
    return replace(r,record_id=_id(r))


def _read(q,admitted,c,limits):
    validate(q,admitted);_config(c)
    return read_owner(q.inquiry,admitted=admitted,budget=c.budget,row_cap=c.row_cap,**limits)


def _revised(q,p,r,admitted,c,limits):
    from C92_JOINT_HISTORY_REVISION import Revision,receive,dependencies
    validate(q,admitted)
    if (type(r) is not Revision or r.prepared.batch.original!=p or r.before!=p.inquiry.trajectories
            or any(x not in admitted for x in dependencies(r))):
        raise ScienceHold('unadmitted or unrelated historical revision')
    opts={k:v for k,v in limits.items() if k!='plan_limits'}
    if receive(r.prepared,admitted=admitted,**opts)!=r:
        raise ScienceHold('changed independent historical revision')
    # An unavailable answer remains unavailable, not zero and not a renewed
    # right to request the same archive. New access needs explicit new scope.
    attempted={a.offer for a in r.prepared.batch.answers}
    offers=tuple(o for o in q.inquiry.offers if o not in attempted)
    return _project_owner(q.inquiry,r.after,offers=offers,budget=c.budget,row_cap=c.row_cap)


def replay(r,*,admitted):
    """Reopen exact current owner support; integrity is not authentication."""
    if type(r) is not Record or r.record_id!=_id(r):raise ScienceHold('changed scientific record')
    limits=_limits(json.loads(r.limits));_config(r.config)
    p,s=_read(r.qualified,admitted,r.config,limits)
    if p!=r.plan:raise ScienceHold('changed original scientific inquiry')
    if r.revision is not None:s=_revised(r.qualified,p,r.revision,admitted,r.config,limits)
    if s!=r.support or _json(context(r.qualified,admitted=admitted))!=r.meaning:
        raise ScienceHold('changed retained scientific support or meanings')
    _receipt(r.prompt,r.answer,r.receipt)
    if _evaluate(r.qualified,s,r.answer,admitted,r.config)!=r.assessment:
        raise ScienceHold('changed retained rival assessment')
    return r


def _solicit(q,p,revision,s,c,limits,proposer,admitted,prior=None,investigation=None):
    if s.state!='COMPLETE_BOUNDED_SUPPORT':raise ScienceHold('complete bounded support required for semantic origination')
    meaning=_json(context(q,admitted=admitted));rows=tuple(dict.fromkeys(v for v,_,_ in s.rows))
    prompt=_json(dict(task='Construct or revise rival relational accounts and named concepts. These vectors are compatible modeled histories, not observed worlds. Preserve alternative explanations; do not issue evidence or select a history.',
        qualification=json.loads(meaning),columns=s.targets,examples=rows[:c.signal_cap],remaining_examples=max(0,len(rows)-c.signal_cap),
        available_archive_offers=s.offers,prior=None if prior is None else dict(record_id=prior.record_id,proposal=json.loads(prior.answer),assessment=json.loads(prior.assessment)),
        grammar=dict(target=['target','exact key'],quantity=['quantity','exact quantity identity',0],concept=['concept','new name'],operators=['add','sub','eq','lt','le','gt','ge','and','or','not']),
        output=dict(reason='text',concepts=[dict(name='new term',meaning='conjectural definition',expr=['eq',['target','key'],['quantity','scale',0]])],rivals=[dict(name='rival',account='conjecture',claims=[['concept','new term']])]),
        note='Two to eight rivals. Every arithmetic comparison requires explicit compatible quantity identities and all cross-target correspondences. No model-supplied authority.'))
    if investigation is not None:
        packet=json.loads(prompt);packet['investigation']=investigation;prompt=_json(packet)
    answer=proposer(prompt)
    from B133_SEMANTIC_MODEL_PROPOSER import receipt_for
    receipt=_json(receipt_for(proposer,prompt,answer))
    result=_evaluate(q,s,answer,admitted,c)
    fresh,check=_read(q,admitted,c,limits)
    if revision is not None:check=_revised(q,fresh,revision,admitted,c,limits)
    if fresh!=p or check!=s or _json(context(q,admitted=admitted))!=meaning:
        raise ScienceHold('owner changed during semantic proposal')
    return _record(q,p,revision,c,_json(limits),s,meaning,prompt,answer,receipt,result,
                   None if prior is None else prior.record_id)


def start(q,proposer,*,admitted,config=Config(),owner_limits=None):
    limits=_limits(dict(owner_limits or {}));p,s=_read(q,admitted,config,limits)
    return _solicit(q,p,None,s,config,limits,proposer,admitted)


def advance(old,revision,*,admitted):
    """One C92-received cumulative answer batch, no model or issuer call."""
    replay(old,admitted=admitted)
    from C92_JOINT_HISTORY_REVISION import Revision
    if type(revision) is not Revision or revision.prepared.prior!=old.revision:
        raise ScienceHold('scientific continuation must consume exact cumulative revision successor')
    limits=_limits(json.loads(old.limits));q=old.qualified;c=old.config
    s=_revised(q,old.plan,revision,admitted,c,limits)
    # Independently replayed C92 already guarantees path contraction. For a
    # fully searched prior scientific projection, preserve every surviving
    # joint target/remaining-offer vector, not merely individual marginals.
    if old.support.state=='COMPLETE_BOUNDED_SUPPORT' and s.state=='COMPLETE_BOUNDED_SUPPORT':
        ix=tuple(old.support.offers.index(x) for x in s.offers)
        allowed={(v,tuple(a[i] for i in ix)) for v,a,_ in old.support.rows}
        if any((v,a) not in allowed for v,a,_ in s.rows):raise ScienceHold('scientific projection expanded under additive receipt')
    result=_evaluate(q,s,old.answer,admitted,c)
    return _record(q,old.plan,revision,c,old.limits,s,old.meaning,old.prompt,old.answer,
                   old.receipt,result,old.record_id)


def revise_conjectures(old,proposer,*,admitted):
    """New theoretical proposal, same live source and material owner support."""
    replay(old,admitted=admitted)
    return _solicit(old.qualified,old.plan,old.revision,old.support,old.config,
                    _limits(json.loads(old.limits)),proposer,admitted,old)


def replay_chain(history,*,admitted):
    """Check scientific succession without minting historical/model authority."""
    if type(history) is not tuple or not 1<=len(history)<=128:
        raise ScienceHold('bounded retained scientific history required')
    prior=None
    for r in history:
        replay(r,admitted=admitted)
        if prior is None:
            if r.parent is not None or r.revision is not None:raise ScienceHold('invalid scientific root')
        else:
            if (r.parent!=prior.record_id or r.qualified!=prior.qualified or r.plan!=prior.plan
                    or r.config!=prior.config or r.limits!=prior.limits or r.meaning!=prior.meaning):
                raise ScienceHold('changed scientific lineage')
            if r.revision!=prior.revision:
                expected=advance(prior,r.revision,admitted=admitted)
                if r!=expected:raise ScienceHold('changed answer or theory during receipt continuation')
            elif r.support!=prior.support:
                raise ScienceHold('changed source during theoretical revision')
        prior=r
    return prior
