"""Model-originated new historical questions over independent qualified operands.

A nomination chooses a new investigation, not a source, evidence receipt,
measurement right or world. Reopening a question after acquisition cannot
reset the independently constrained historical support or retry an old offer.
"""
from dataclasses import dataclass,replace
import json
from B149_HISTORICAL_SCIENCE import ScienceHold
from B150_HISTORICAL_MEANING import validate,context
from B151_HISTORICAL_CONTINUATION import (_json,_receipt,_read,_solicit,
    replay,replay_chain)


@dataclass(frozen=True)
class Nomination:
    prior: str
    catalogue: str
    prompt: str
    answer: str
    receipt: str
    identity: str


def _digest(v):
    from B125_SEMANTIC_ORIGINATION import digest
    return digest(v)


def _signature(o):
    return o.cut,frozenset((f.component,f.kind,f.selector) for f in o.features)


def _basis(history,catalogue,admitted):
    prior=replay_chain(history,admitted=admitted)
    if prior.support.state!='COMPLETE_BOUNDED_SUPPORT':
        raise ScienceHold('new question requires surviving complete historical support')
    validate(catalogue,admitted)
    q=catalogue.inquiry
    trajectory=prior.qualified.inquiry.trajectories if prior.revision is None else prior.revision.after
    if q.trajectories!=trajectory:
        raise ScienceHold('new question changed independently constrained trajectory')
    attempted=() if prior.revision is None else tuple(a.offer for a in prior.revision.prepared.batch.answers)
    if type(q.offers) is not tuple or len(q.offers)>64 or len({o.key for o in q.offers})!=len(q.offers):
        raise ScienceHold('invalid bounded prospective offer census')
    if any(o not in admitted or not o.features or any(f not in admitted for f in o.features) for o in q.offers):
        raise ScienceHold('unadmitted prospective offer or feature')
    if any(m.target.feature not in admitted for m in catalogue.meanings):
        raise ScienceHold('unadmitted prospective target feature')
    if any(o.key==a.key or _signature(o)==_signature(a) for o in q.offers for a in attempted):
        raise ScienceHold('previously attempted archival offer in new question catalogue')
    # The catalogue describes independently qualified candidate operands;
    # no historical measurement, probability or eligibility is inferred here.
    prompt=_json(dict(task='Originate a consequential new scientific question from the qualified candidate operands. Select its targets and optional archival offers, and explain the question. Do not issue an observation, a causal warrant, or a new right.',
        prior=dict(record_id=prior.record_id,proposal=json.loads(prior.answer),assessment=json.loads(prior.assessment)),
        qualification=context(catalogue,admitted=admitted),
        offers=[dict(key=o.key,cut=o.cut,features=[dict(component=f.component,kind=f.kind,selector=f.selector,warrant=f.warrant) for f in o.features]) for o in q.offers],
        output=dict(question='open scientific question',significance='why it matters',targets=['exact candidate key'],offers=['exact candidate offer key'])))
    if len(prompt.encode())>2_000_000:raise ScienceHold('question nomination prompt cap')
    return prior,prompt


def _selection(answer,catalogue,prior):
    from B125_SEMANTIC_ORIGINATION import decode_proposal
    v=decode_proposal(answer)
    if type(v) is not dict or set(v)!={'question','significance','targets','offers'}:
        raise ScienceHold('invalid scientific question nomination')
    if any(type(v[k]) is not str or not v[k].strip() or len(v[k])>4096 for k in ('question','significance')):
        raise ScienceHold('empty or excessive scientific question')
    q=catalogue.inquiry
    for k,allowed in (('targets',{t.key for t in q.targets}),('offers',{o.key for o in q.offers})):
        if (type(v[k]) is not list or len(v[k])>64 or any(type(x) is not str for x in v[k])
                or len(set(v[k]))!=len(v[k]) or not set(v[k])<=allowed):
            raise ScienceHold('unbound or duplicate nominated operand')
    if not v['targets'] or len(v['targets'])+len(v['offers'])>64:
        raise ScienceHold('invalid nominated question width')
    targets=tuple(t for t in q.targets if t.key in v['targets'])
    offers=tuple(o for o in q.offers if o.key in v['offers'])
    if targets==prior.qualified.inquiry.targets and offers==prior.qualified.inquiry.offers:
        raise ScienceHold('same inquiry scope; use ordinary theoretical revision')
    return v,targets,offers


def nominate(history,catalogue,proposer,*,admitted):
    prior,prompt=_basis(history,catalogue,admitted)
    answer=proposer(prompt)
    from B133_SEMANTIC_MODEL_PROPOSER import receipt_for
    receipt=_json(receipt_for(proposer,prompt,answer));_receipt(prompt,answer,receipt)
    _selection(answer,catalogue,prior)
    if _basis(history,catalogue,admitted)!=(prior,prompt):raise ScienceHold('nomination basis changed during callback')
    n=Nomination(prior.record_id,_digest(catalogue),prompt,answer,receipt,'')
    return replace(n,identity=_digest((n.prior,n.catalogue,n.prompt,n.answer,n.receipt)))


def _receive(history,catalogue,nomination,qualified,admitted):
    prior,prompt=_basis(history,catalogue,admitted)
    n=nomination
    if (type(n) is not Nomination or n.prior!=prior.record_id or n.catalogue!=_digest(catalogue)
            or n.prompt!=prompt or n.identity!=_digest((n.prior,n.catalogue,n.prompt,n.answer,n.receipt))):
        raise ScienceHold('changed nomination or independent basis')
    _receipt(n.prompt,n.answer,n.receipt)
    v,targets,offers=_selection(n.answer,catalogue,prior)
    validate(qualified,admitted)
    q=qualified.inquiry
    if (q.trajectories!=catalogue.inquiry.trajectories or q.targets!=targets or q.offers!=offers
            or qualified.meanings!=tuple(m for m in catalogue.meanings if m.target in targets)
            or qualified.correspondences!=tuple(c for c in catalogue.correspondences if c.left in targets and c.right in targets)):
        raise ScienceHold('independent question reception differs from nomination')
    motivation=dict(nomination=n.identity,prior_record=n.prior,question=v['question'],significance=v['significance'])
    return prior,motivation


def open_question(history,catalogue,nomination,qualified,proposer,*,admitted):
    """Only an independently admitted exact C91/B150 reception opens science."""
    prior,motivation=_receive(history,catalogue,nomination,qualified,admitted)
    limits=json.loads(prior.limits)
    p,s=_read(qualified,admitted,prior.config,limits)
    root=_solicit(qualified,p,None,s,prior.config,limits,proposer,admitted,investigation=motivation)
    return verify_open(history,catalogue,nomination,root,admitted=admitted)


def verify_open(history,catalogue,nomination,root,*,admitted):
    prior,motivation=_receive(history,catalogue,nomination,root.qualified,admitted)
    replay(root,admitted=admitted)
    if (root.parent is not None or root.revision is not None or root.config!=prior.config
            or root.limits!=prior.limits or json.loads(root.prompt).get('investigation')!=motivation):
        raise ScienceHold('changed scientific question successor')
    return root
