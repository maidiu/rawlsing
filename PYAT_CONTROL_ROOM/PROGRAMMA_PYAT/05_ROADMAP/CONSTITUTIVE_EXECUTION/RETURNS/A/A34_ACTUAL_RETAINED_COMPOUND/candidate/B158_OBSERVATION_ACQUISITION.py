"""Conditional scientific acquisition direction, not a source issuer.

Use admitted prospective answer menus to inspect possible rival discrimination.
Counterfactual cells are never inserted into U01 or passed off as observations.
A real received answer requires an independent receipt and the B156 transition.
"""
from dataclasses import asdict,dataclass,replace
from itertools import combinations,product
import json
from UNIVERSAL_EVIDENCE_INTERFACE import Bundle,STATUSES,canonical,digest
from B155_OBSERVATION_SCIENCE import (Lens,ScienceHold,validate,read,relation_menu,
    _coordinate,_assess_read)
from B156_OBSERVATION_CONTINUATION import advance,replay_chain


@dataclass(frozen=True)
class Cell:
    lens: Lens
    status: str
    value_json: str


@dataclass(frozen=True)
class Outcome:
    name: str
    cells: tuple[Cell,...] | None  # None: no observation received


@dataclass(frozen=True)
class Offer:
    key: str
    lenses: tuple[Lens,...]
    outcomes: tuple[Outcome,...]
    warrant: str  # external access and conditional answer envelope, not a result


@dataclass(frozen=True)
class Receipt:
    plan_pin: str
    record_id: str
    offer: Offer
    outcome: Outcome
    before: str
    after: str
    bundle_id: str | None
    warrant: str


@dataclass(frozen=True)
class Plan:
    record_id: str
    snapshot: str
    offers: tuple[Offer,...]
    attempted: tuple[Receipt,...]
    package_cap: int
    scenario_cap: int
    pair_cap: int
    base: tuple
    candidates: tuple
    minimal_discriminating: tuple
    scenarios: int
    grade: str
    identity: str


@dataclass(frozen=True)
class Received:
    record: object
    attempted: tuple[Receipt,...]
    grade: str


def _text(x):return type(x) is str and bool(x.strip()) and len(x)<=4096


def _scope(o):return frozenset(_coordinate(l) for l in o.lenses)


def _outcome(o,answer,q):
    if type(answer) is not Outcome or not _text(answer.name):raise ScienceHold('invalid prospective answer')
    if answer.cells is None:return
    if type(answer.cells) is not tuple or len(answer.cells)!=len(o.lenses):raise ScienceHold('inexact answer cell census')
    ordered={_coordinate(l):l for l in o.lenses};seen=set()
    integers={_coordinate(l) for r in relation_menu(q) if r.kind=='INTEGER_ORDER' for p in r.pairs for l in (p.left,p.right)}
    for c in answer.cells:
        if type(c) is not Cell or type(c.lens) is not Lens or c.status not in STATUSES or type(c.value_json) is not str:
            raise ScienceHold('invalid answer cell')
        k=_coordinate(c.lens)
        if k not in ordered or ordered[k]!=c.lens or k in seen:raise ScienceHold('unbound or duplicate answer coordinate')
        seen.add(k)
        try:value=json.loads(c.value_json)
        except (ValueError,RecursionError) as exc:raise ScienceHold('invalid answer value') from exc
        if canonical(value)!=c.value_json or len(c.value_json.encode())>4096:raise ScienceHold('noncanonical or excessive answer value')
        if c.status=='ASSERTED' and k in integers and type(value) is not int:raise ScienceHold('noninteger prospective assertion')


def _answer_signature(a):
    return None if a.cells is None else frozenset((_coordinate(c.lens),c.status,c.value_json) for c in a.cells)


def _offers(q,offers,admitted):
    if type(offers) is not tuple or not 1<=len(offers)<=32:raise ScienceHold('bounded acquisition offer census required')
    allowed={l for a in q.operands for l in a.lenses};keys=set();scopes=set()
    for o in offers:
        if (type(o) is not Offer or o not in admitted or not _text(o.key) or o.key in keys or not _text(o.warrant)
                or type(o.lenses) is not tuple or not 1<=len(o.lenses)<=32 or any(type(l) is not Lens or l not in allowed or l not in admitted for l in o.lenses)
                or len({l.source for l in o.lenses})!=1 or len(_scope(o))!=len(o.lenses) or _scope(o) in scopes
                or type(o.outcomes) is not tuple or not 2<=len(o.outcomes)<=32):
            raise ScienceHold('unadmitted, duplicate or unbound acquisition offer')
        keys.add(o.key);scopes.add(_scope(o));names=set();answers=set()
        for a in o.outcomes:
            _outcome(o,a,q);signature=_answer_signature(a)
            if a.name=='UNANTICIPATED' or a.name in names or signature in answers:raise ScienceHold('duplicate or reserved prospective answer')
            names.add(a.name);answers.add(signature)
        if None not in answers:raise ScienceHold('offer must preserve unavailable outcome')


def _receipt_scope(r,q):
    if type(r) is not Receipt or not _text(r.warrant) or not _text(r.plan_pin) or type(r.offer) is not Offer:
        raise ScienceHold('invalid acquisition receipt')
    _outcome(r.offer,r.outcome,q)
    if r.outcome not in r.offer.outcomes:
        if r.outcome.name!='UNANTICIPATED' or r.outcome.cells is None or _answer_signature(r.outcome) in {_answer_signature(a) for a in r.offer.outcomes}:
            raise ScienceHold('unbound actual answer')
    if r.outcome.cells is None:
        if r.bundle_id is not None or r.before!=r.after:raise ScienceHold('unavailable answer cannot introduce evidence')
    elif not _text(r.bundle_id) or r.before==r.after:raise ScienceHold('actual answer lacks independent evidence transition')


def _bundle_match(bundle,r):
    if type(bundle) is not Bundle or bundle.id!=r.bundle_id or bundle.source!=r.offer.lenses[0].source:
        raise ScienceHold('unrelated returned evidence bundle')
    expected=_answer_signature(r.outcome)
    got=frozenset((_coordinate(o),o.status,o.value_json) for o in bundle.observations)
    if expected!=got or len(bundle.observations)!=len(r.outcome.cells):raise ScienceHold('actual response does not match exact answer scope')


def _attempted(history,attempted,admitted,*,inquiry_for=lambda r:r.inquiry):
    if type(attempted) is not tuple or len(attempted)>128:raise ScienceHold('bounded acquisition attempt census required')
    idx={r.identity:i for i,r in enumerate(history)};scopes=set();keys=set()
    for r in attempted:
        if type(r) is not Receipt or r not in admitted or r.record_id not in idx:raise ScienceHold('unadmitted or unrelated prior acquisition')
        i=idx[r.record_id];old=history[i];_receipt_scope(r,inquiry_for(old))
        if old.snapshot!=r.before or r.offer.key in keys or _scope(r.offer) in scopes:raise ScienceHold('duplicate or unrelated acquisition attempt')
        if r.bundle_id is not None:
            if i+1>=len(history):raise ScienceHold('actual acquisition missing from scientific lineage')
            new=history[i+1]
            if new.action!='EVIDENCE' or new.snapshot!=r.after or new.change.action!='ADMIT':raise ScienceHold('acquisition transition changed')
            _bundle_match(new.change.new,r)
        scopes.add(_scope(r.offer));keys.add(r.offer.key)
    return scopes,keys


def _project(q,source,choices):
    # Only ephemeral answer alternatives. No U01 Observation, Bundle or admission.
    rows={};out=dict(source)
    for o,a in choices:
        if a.cells is None:continue
        for c in a.cells:
            k=_coordinate(c.lens)
            if k in rows:raise ScienceHold('overlapping hypothetical acquisition coordinates')
            rows[k]=('@hyp:'+o.key,digest(asdict(c)),c.status,c.value_json)
    out['operands']={a.name:tuple(sorted(set(source['operands'][a.name])|{rows[_coordinate(l)] for l in a.lenses if _coordinate(l) in rows})) for a in q.operands}
    if relation_menu(q):
        def add(old,l):
            k=_coordinate(l);return tuple(sorted(set(old)|({rows[k]} if k in rows else set())))
        out['relations']={r.name:tuple((add(x,p.left),add(y,p.right)) for (x,y),p in zip(source['relations'][r.name],r.pairs)) for r in relation_menu(q)}
    return out


def _labels(assessment):return tuple((n,v) for n,v,_ in assessment['rivals'])


def _oppositions(labels):
    return {frozenset((a,b)) for (a,v),(b,w) in combinations(labels,2) if {v,w}=={'SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY'}}


def _effect(base,new):
    before=dict(base);after=dict(new)
    return (len(_oppositions(new)-_oppositions(base)),
            sum(before[k]=='UNRESOLVED' and v in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY') for k,v in after.items()),
            sum(before[k]!='CONFLICTED' and v=='CONFLICTED' for k,v in after.items()))


def plan(history,frames,offers,*,attempted=(),package_cap=2,scenario_cap=4096,pair_cap=100000):
    """Find conditional discriminating packages; menu multiplicity is not probability."""
    record=replay_chain(history,frames);f,admitted=frames[-1];q=record.inquiry
    if record.proposal is None:raise ScienceHold('no retained rival family to discriminate')
    if type(package_cap) is not int or not 1<=package_cap<=3 or type(scenario_cap) is not int or not 1<=scenario_cap<=16384 or type(pair_cap) is not int or pair_cap<1:
        raise ScienceHold('invalid acquisition search budget')
    operands=validate(q,admitted);_offers(q,offers,admitted);scopes,keys=_attempted(history,attempted,admitted)
    eligible=tuple(o for o in offers if o.key not in keys and _scope(o) not in scopes)
    source=read(q,f,admitted=admitted,row_cap=record.config.row_cap);packet=json.loads(record.proposal);base=_labels(json.loads(record.assessment))
    candidates=[];minimal=[];scenarios=0
    for n in range(1,min(package_cap,len(eligible))+1):
        for package in combinations(eligible,n):
            if len(set().union(*map(_scope,package)))!=sum(len(o.lenses) for o in package):continue
            effects=[];names=tuple(o.key for o in package)
            for choices in product(*(o.outcomes for o in package)):
                scenarios+=1
                if scenarios>scenario_cap:raise ScienceHold('unsearched acquisition scenario budget')
                projection=_project(q,source,tuple(zip(package,choices)))
                hypothetical=_assess_read(q,projection,packet,operands,node_cap=record.config.node_cap,pair_cap=pair_cap)
                labels=_labels(hypothetical);effects.append((tuple(a.name for a in choices),labels,_effect(base,labels)))
            best=max(x[2] for x in effects)
            candidates.append((names,best,tuple(effects)))
            if best[0] and not any(set(x)<=set(names) for x in minimal):minimal.append(names)
    candidates.sort(key=lambda c:(tuple(-x for x in c[1]),len(c[0]),c[0]))
    p=Plan(record.identity,record.snapshot,offers,attempted,package_cap,scenario_cap,pair_cap,base,tuple(candidates),tuple(minimal),scenarios,
           'CONDITIONAL_ANSWER_ENVELOPE_NOT_PROBABILITY_JOINT_OBSERVATION_OR_ACQUISITION_RIGHT','')
    return replace(p,identity=digest({k:v for k,v in asdict(p).items() if k!='identity'}))


def receive(history,frames,planned,receipt,after,change,*,admitted):
    """Only actual independently admitted answer may alter the retained science."""
    if type(planned) is not Plan or planned!=plan(history,frames,planned.offers,attempted=planned.attempted,
            package_cap=planned.package_cap,scenario_cap=planned.scenario_cap,pair_cap=planned.pair_cap):raise ScienceHold('changed acquisition plan')
    prior=history[-1];before,old_ad=frames[-1]
    if (type(receipt) is not Receipt or receipt not in admitted or receipt.plan_pin!=planned.identity
            or receipt.record_id!=prior.identity or receipt.before!=prior.snapshot or receipt.after!=after.snapshot_digest
            or receipt.offer not in planned.offers or receipt.offer not in old_ad):raise ScienceHold('unadmitted actual acquisition receipt')
    scopes,keys=_attempted(history,planned.attempted,old_ad)
    if receipt.offer.key in keys or _scope(receipt.offer) in scopes:raise ScienceHold('acquisition already attempted')
    _receipt_scope(receipt,prior.inquiry)
    if receipt.outcome.cells is None:
        if change is not None or (before.history,before.active,before.revoked)!=(after.history,after.active,after.revoked):
            raise ScienceHold('unavailable acquisition cannot change source evidence')
        record=replay_chain(history,(*frames[:-1],(after,admitted)))
        grade='UNAVAILABLE_NO_NEW_EVIDENCE'
    else:
        if change is None or change.action!='ADMIT':raise ScienceHold('actual acquisition requires additive independent evidence receipt')
        _bundle_match(change.new,receipt)
        record=advance(history,frames,after,change,admitted=admitted)
        grade='UNANTICIPATED_ACTUAL_ANSWER' if receipt.outcome.name=='UNANTICIPATED' else 'RECEIVED_ACTUAL_ANSWER'
    return Received(record,(*planned.attempted,receipt),grade)
