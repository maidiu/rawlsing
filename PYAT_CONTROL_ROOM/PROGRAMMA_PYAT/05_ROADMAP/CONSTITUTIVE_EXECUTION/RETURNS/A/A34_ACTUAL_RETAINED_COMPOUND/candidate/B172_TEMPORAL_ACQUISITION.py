"""Rival-directed archival acquisition over complete temporal joint vectors.

Reuse B158's qualified offer, hypothetical read and actual receipt semantics.
Conditional answer envelopes constrain conjectural histories, not empirical
observations. Out-of-menu actual answers enter through B171 independent change.
"""
from dataclasses import asdict,dataclass,replace
from itertools import combinations,product
import json
from UNIVERSAL_EVIDENCE_INTERFACE import digest
from B155_OBSERVATION_SCIENCE import ScienceHold,validate,read,_assess_read
from B158_OBSERVATION_ACQUISITION import (Offer,Receipt,Received,_offers,_attempted,_scope as offer_scope,
    _project,_receipt_scope,_bundle_match)
from B162_STRUCTURAL_ABDUCTION import _probe_packet
from B169_TEMPORAL_MECHANISMS import TemporalInquiry,_scope,compile_packet
from B200_RELATIONAL_TIMELINE import Timeline,validate as timeline_validate,assemble
from B198_RELATIONAL_SCIENCE import _scope as graph_scope,_assess_read as graph_read
from B170_TEMPORAL_QUOTIENT import _kernel
from B171_TEMPORAL_CONTINUATION import replay,advance
from B173_EPOCH_MECHANISMS import EpochInquiry,_epochs,_compile as _epoch_compile,_kernel as _epoch_kernel


@dataclass(frozen=True)
class Plan:
    record_id: str
    snapshot: str
    offers: tuple[Offer,...]
    attempted: tuple[Receipt,...]
    package_cap: int
    scenario_cap: int
    pair_cap: int
    check_cap: int
    base: tuple
    support_pin: str
    candidates: tuple
    minimal_discriminating: tuple
    scenarios: int
    vector_checks: int
    grade: str
    identity: str


def _temporal(q):return q.temporal if type(q) is EpochInquiry else q


@dataclass(frozen=True)
class _OfferView:
    # Internal exact lens census only, not a new admitted inquiry or authority.
    operands:tuple


def _inquiry(r):
    temporal=_temporal(r.inquiry)
    if type(temporal) is TemporalInquiry:return temporal.structural.inquiry
    if type(temporal) is Timeline:return _OfferView(tuple(a for s in temporal.slices for a in s.inquiry.inquiry.operands))
    raise ScienceHold('unrecognized temporal acquisition inquiry')


def _projector(r,q,f,admitted):
    temporal=_temporal(r.inquiry)
    if type(temporal) is TemporalInquiry:
        operands=validate(q,admitted);source=read(q,f,admitted=admitted);packet=_probe_packet(temporal.structural,admitted)
        return lambda choices,cap,budget:(_assess_read(q,_project(q,source,choices),packet,operands,pair_cap=cap),0)
    slices,_,_=timeline_validate(temporal,admitted)
    reads={k:read(g.inquiry,f,admitted=admitted) for k,g in slices.items()}
    bounds={k:graph_scope(g,admitted)[2] for k,g in slices.items()}
    def evaluate(choices,cap,budget):
        projected={k:_project(g.inquiry,reads[k],choices) for k,g in slices.items()}
        work=sum(bounds[k]+sum(1+len(projected[k]['operands'][m.operand]) for m in g.mappings) for k,g in slices.items())
        if work>budget:raise ScienceHold('unsearched dated relational acquisition work budget')
        results={k:graph_read(g,projected[k],admitted) for k,g in slices.items()}
        return assemble(temporal,results,admitted)[0],work
    return evaluate


def _past(history,frames,attempted):
    scopes,keys=_attempted(history,attempted,frames[-1][1],inquiry_for=_inquiry)
    index={r.identity:i for i,r in enumerate(history)}
    for receipt in attempted:
        i=index[receipt.record_id]
        _offers(_inquiry(history[i]),(receipt.offer,),frames[i][1])
    return scopes,keys


def _counts(support,labels):
    required={k:v=='SUPPORTED_ONLY' for k,v in labels.items() if v in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY')}
    return tuple((name,sum(n for vector,n in rows if all(k not in required or v==required[k] for k,v in vector))) for name,rows in support)


def _effect(base,new,old_labels,new_labels):
    before={k for k,n in base if n};after={k for k,n in new if n}
    return (len(before-after) if after else 0,
            int(bool(before and not after)),
            len(after-before),
            sum(old_labels[k]!='CONFLICTED' and v=='CONFLICTED' for k,v in new_labels.items()),
            sum(old_labels[k]=='UNRESOLVED' and v in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY') for k,v in new_labels.items()))


def plan(history,frames,offers,*,attempted=(),package_cap=2,scenario_cap=4096,pair_cap=100000,check_cap=2000000):
    r=replay(history,frames);f,admitted=frames[-1];q=_inquiry(r)
    if r.proposal is None or r.assessment is None:raise ScienceHold('no temporal conjectures to discriminate')
    if (type(package_cap) is not int or not 1<=package_cap<=3 or type(scenario_cap) is not int or not 1<=scenario_cap<=4096
            or type(pair_cap) is not int or not 1<=pair_cap<=100000 or type(check_cap) is not int or not 1<=check_cap<=10000000):
        raise ScienceHold('invalid temporal acquisition budget')
    if type(q) is not _OfferView:validate(q,admitted)
    _offers(q,offers,admitted)
    scopes,keys=_past(history,frames,attempted)
    eligible=tuple(o for o in offers if o.key not in keys and offer_scope(o) not in scopes)
    epoch=type(r.inquiry) is EpochInquiry
    if epoch:observation,by,phases=_epochs(r.inquiry,f,admitted)
    else:observation,by=_scope(r.inquiry,f,admitted)
    old_labels=dict(observation['concepts'])
    if digest(observation)!=r.observation_pin:raise ScienceHold('changed temporal acquisition baseline')
    # Compute the complete joint support once, before hypothetical readings.
    neutral={k:'UNRESOLVED' for k in by}
    if epoch:
        layers,bridges=_epoch_compile(json.loads(r.proposal),r.inquiry,by,phases,r.limits)
        all_rows,_=_epoch_kernel(r.inquiry,by,phases,neutral,layers,bridges,r.limits)
    else:
        models=compile_packet(json.loads(r.proposal),by,node_cap=r.limits.node_cap)
        all_rows,_=_kernel(models,r.inquiry.cuts,by,neutral,r.limits)
    support=tuple((x['name'],tuple((tuple(tuple(p) for p in v),n) for v,n,_ in x['joint_predictions'])) for x in map(json.loads,all_rows))
    base=_counts(support,old_labels)
    if base!=tuple((x['name'],x['compatible']) for x in map(json.loads,r.assessment.candidates)):
        raise ScienceHold('temporal acquisition changed actual compatibility')
    evaluate=_projector(r,q,f,admitted)
    per_check=sum(len(v) for _,v in support)*(len(by)+1)
    if per_check>check_cap:raise ScienceHold('unsearched temporal acquisition vector budget')
    cache={tuple(sorted(old_labels.items())):base};checks=per_check;scenarios=pair_visits=graph_work=0;candidates=[];minimal=[]
    for size in range(1,min(package_cap,len(eligible))+1):
        for package in combinations(eligible,size):
            if len(set().union(*map(offer_scope,package)))!=sum(len(o.lenses) for o in package):continue
            effects=[];names=tuple(o.key for o in package)
            for choices in product(*(o.outcomes for o in package)):
                scenarios+=1
                if scenarios>scenario_cap:raise ScienceHold('unsearched temporal acquisition scenario budget')
                result,work=evaluate(tuple(zip(package,choices)),pair_cap,check_cap-checks-graph_work)
                graph_work+=work
                pair_visits+=result.get('relation_pair_visits',0)
                if pair_visits>pair_cap:raise ScienceHold('unsearched aggregate temporal acquisition pair budget')
                labels=dict(result['concepts']);key=tuple(sorted(labels.items()))
                if key not in cache:
                    checks+=per_check
                    if checks+graph_work>check_cap:raise ScienceHold('unsearched temporal acquisition vector budget')
                    cache[key]=_counts(support,labels)
                counts=cache[key]
                effects.append((tuple(a.name for a in choices),key,counts,_effect(base,counts,old_labels,labels)))
            best=max(x[3] for x in effects);candidates.append((names,best,tuple(effects)))
            if best[0] and not any(set(x)<=set(names) for x in minimal):minimal.append(names)
    candidates.sort(key=lambda c:(tuple(-v for v in c[1]),len(c[0]),c[0]))
    p=Plan(r.identity,r.snapshot,offers,attempted,package_cap,scenario_cap,pair_cap,check_cap,base,digest(support),tuple(candidates),tuple(minimal),scenarios,checks,
        'CONDITIONAL_TEMPORAL_ACQUISITION_NOT_PROBABILITY_ACTUAL_HISTORY_OR_SOURCE_RIGHT','')
    return replace(p,identity=digest({k:v for k,v in asdict(p).items() if k!='identity'}))


def receive(history,frames,planned,receipt,after,change,*,admitted):
    if type(planned) is not Plan or planned!=plan(history,frames,planned.offers,attempted=planned.attempted,
            package_cap=planned.package_cap,scenario_cap=planned.scenario_cap,pair_cap=planned.pair_cap,check_cap=planned.check_cap):
        raise ScienceHold('changed temporal acquisition plan')
    prior=history[-1];before,old_ad=frames[-1]
    if (type(admitted) is not tuple or type(receipt) is not Receipt or receipt not in admitted or receipt.plan_pin!=planned.identity
            or receipt.record_id!=prior.identity or receipt.before!=prior.snapshot or receipt.after!=after.snapshot_digest
            or receipt.offer not in planned.offers or receipt.offer not in old_ad):raise ScienceHold('unadmitted temporal acquisition receipt')
    scopes,keys=_past(history,frames,planned.attempted)
    if receipt.offer.key in keys or offer_scope(receipt.offer) in scopes:raise ScienceHold('temporal acquisition already attempted')
    _receipt_scope(receipt,_inquiry(prior))
    if receipt.outcome.cells is None:
        if change is not None or (before.history,before.active,before.revoked)!=(after.history,after.active,after.revoked):
            raise ScienceHold('unavailable temporal acquisition cannot change evidence')
        record=replay(history,(*frames[:-1],(after,admitted)));grade='UNAVAILABLE_NO_NEW_EVIDENCE'
    else:
        if change is None or change.action!='ADMIT':raise ScienceHold('actual temporal acquisition requires additive independent receipt')
        _bundle_match(change.new,receipt)
        record=advance(history,frames,after,change,admitted=admitted)
        grade='UNANTICIPATED_ACTUAL_ANSWER' if receipt.outcome.name=='UNANTICIPATED' else 'RECEIVED_ACTUAL_ANSWER'
    return Received(record,(*planned.attempted,receipt),grade)
