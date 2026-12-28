"""Rival-directed acquisition for continuing B194 typed structural science.

B158 owns conditional answer envelopes and actual receipt semantics. B179
owns typed mechanism evaluation. Use unfiltered joint support once, so
contradictory projected evidence can reopen previously incompatible rivals.
No hypothetical observation is admitted and menu counts are not probability.
"""
from dataclasses import asdict,dataclass,replace
from itertools import combinations,product
import json
from UNIVERSAL_EVIDENCE_INTERFACE import digest
from B155_OBSERVATION_SCIENCE import ScienceHold,validate,read,_assess_read
from B158_OBSERVATION_ACQUISITION import (Offer,Receipt,Received,_offers,_attempted,_scope,
    _project,_receipt_scope,_bundle_match)
from B162_STRUCTURAL_ABDUCTION import StructuralInquiry,_probe_packet,_probe
from B179_COMMON_STRUCTURAL_BRIDGE import _kernel
from B194_TYPED_MECHANISM_CONTINUATION import replay,advance


@dataclass(frozen=True)
class Plan:
    record_id:str
    snapshot:str
    offers:tuple[Offer,...]
    attempted:tuple[Receipt,...]
    package_cap:int
    scenario_cap:int
    pair_cap:int
    work_cap:int
    base:tuple
    support_pin:str
    candidates:tuple
    minimal_discriminating:tuple
    scenarios:int
    work:int
    grade:str
    identity:str


def _inquiry(r):return r.inquiry.inquiry


def _counts(support,labels):
    required={k:v=='SUPPORTED_ONLY' for k,v in labels.items() if v in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY')}
    return tuple((name,sum(n for vec,n in rows if all(k not in required or v==required[k] for k,v in vec))) for name,rows in support)


def _effect(base,new,old_labels,new_labels):
    before={k for k,n in base if n};after={k for k,n in new if n}
    # Eliminate some rivals while retaining at least one, or defeat all;
    # the latter calls for theoretical reconstruction, not a chosen winner.
    return (len(before-after) if after else 0,int(bool(before and not after)),len(after-before),
        sum(old_labels[k]!='CONFLICTED' and v=='CONFLICTED' for k,v in new_labels.items()))


def _past(history,frames,attempted):
    scopes,keys=_attempted(history,attempted,frames[-1][1],inquiry_for=_inquiry)
    index={r.identity:i for i,r in enumerate(history)}
    for receipt in attempted:
        i=index[receipt.record_id]
        _offers(_inquiry(history[i]),(receipt.offer,),frames[i][1])
    return scopes,keys


def _reader(scope,operands,admitted):
    if type(scope) is StructuralInquiry:
        packet=_probe_packet(scope,admitted)
        return (lambda source,cap:_assess_read(scope.inquiry,source,packet,operands,pair_cap=cap),
                lambda source:256*(1+sum(len(v) for v in source['operands'].values())))
    from B198_RELATIONAL_SCIENCE import GraphInquiry,_scope as graph_scope,_assess_read as graph_read
    if type(scope) is GraphInquiry:
        _,_,bound=graph_scope(scope,admitted)
        return (lambda source,cap:graph_read(scope,source,admitted),
                lambda source:bound+sum(1+len(source['operands'][m.operand]) for m in scope.mappings))
    raise ScienceHold('unrecognized typed acquisition observation owner')


def plan(history,frames,offers,*,attempted=(),package_cap=2,scenario_cap=4096,pair_cap=100000,work_cap=2000000):
    r=replay(history,frames);f,admitted=frames[-1];q=_inquiry(r);a=r.assessment
    if a is None:raise ScienceHold('no accepted typed mechanisms to discriminate')
    if any(type(x) is not int or not 1<=x<=cap for x,cap in ((package_cap,3),(scenario_cap,4096),(pair_cap,100000),(work_cap,10000000))):
        raise ScienceHold('invalid typed acquisition budget')
    operands=validate(q,admitted);_offers(q,offers,admitted);scopes,keys=_past(history,frames,attempted)
    eligible=tuple(o for o in offers if o.key not in keys and _scope(o) not in scopes)
    old_labels=dict(a.labels);source=read(q,f,admitted=admitted);evaluate,read_cost=_reader(r.inquiry,operands,admitted)
    if digest(evaluate(source,100000))!=r.observation_pin:
        raise ScienceHold('changed typed acquisition observation baseline')
    rows=_kernel(json.loads(a.packet),{k:'UNRESOLVED' for k in old_labels},a.scope,a.scope.inquiry_pin,admitted,a.limits)
    support=tuple((c['name'],tuple((tuple(tuple(x) for x in v),n) for v,n,_ in c['joint_predictions'])) for c in map(json.loads,rows))
    base=_counts(support,old_labels)
    if base!=tuple((c['name'],c['compatible']) for c in map(json.loads,a.candidates)):
        raise ScienceHold('changed typed acquisition support baseline')
    per_check=sum(len(v) for _,v in support)*(len(old_labels)+1)
    work=per_check;scenarios=pair_visits=0;cache={tuple(sorted(old_labels.items())):base};candidates=[];minimal=[]
    def charge(n):
        nonlocal work
        work+=n
        if work>work_cap:raise ScienceHold('unsearched typed acquisition work budget')
    charge(0)
    for size in range(1,min(package_cap,len(eligible))+1):
        for package in combinations(eligible,size):
            if len(set().union(*map(_scope,package)))!=sum(len(o.lenses) for o in package):continue
            effects=[];names=tuple(o.key for o in package)
            for choices in product(*(o.outcomes for o in package)):
                scenarios+=1
                if scenarios>scenario_cap:raise ScienceHold('unsearched typed acquisition scenario budget')
                projected=_project(q,source,tuple(zip(package,choices)))
                # Graph projections charge the full declared relational envelope.
                charge(read_cost(projected))
                result=evaluate(projected,pair_cap)
                pair_visits+=result.get('relation_pair_visits',0)
                if pair_visits>pair_cap:raise ScienceHold('unsearched typed acquisition relation budget')
                labels=dict(result['concepts']);key=tuple(sorted(labels.items()))
                if key not in cache:
                    charge(per_check);cache[key]=_counts(support,labels)
                counts=cache[key]
                effects.append((tuple(c.name for c in choices),key,counts,_effect(base,counts,old_labels,labels),all(c.cells is not None for c in choices)))
            best=max(e[3][0] for e in effects);available=[e[3][0] for e in effects if e[4]]
            # All-answer guarantee is usually zero because unavailable is real.
            summary=(best,min(available),min(e[3][0] for e in effects),any(e[3][1] for e in effects),any(e[3][2] for e in effects))
            candidates.append((names,summary,tuple(effects)))
            if best and not any(set(x)<=set(names) for x in minimal):minimal.append(names)
    candidates.sort(key=lambda c:(-c[1][0],-c[1][1],len(c[0]),c[0]))
    if digest(_probe(r.inquiry,f,admitted))!=r.observation_pin:raise ScienceHold('changed evidence during typed acquisition planning')
    p=Plan(r.identity,r.snapshot,offers,attempted,package_cap,scenario_cap,pair_cap,work_cap,base,digest(support),tuple(candidates),tuple(minimal),scenarios,work,
           'CONDITIONAL_TYPED_ACQUISITION_NOT_PROBABILITY_OR_ACQUISITION_RIGHT','')
    return replace(p,identity=digest({k:v for k,v in asdict(p).items() if k!='identity'}))


def receive(history,frames,planned,receipt,after,change,*,admitted):
    if type(planned) is not Plan or planned!=plan(history,frames,planned.offers,attempted=planned.attempted,
            package_cap=planned.package_cap,scenario_cap=planned.scenario_cap,pair_cap=planned.pair_cap,work_cap=planned.work_cap):
        raise ScienceHold('changed typed acquisition plan')
    prior=history[-1];before,old_ad=frames[-1]
    if (type(admitted) is not tuple or type(receipt) is not Receipt or receipt not in admitted or receipt.plan_pin!=planned.identity
            or receipt.record_id!=prior.identity or receipt.before!=prior.snapshot or receipt.after!=after.snapshot_digest
            or receipt.offer not in planned.offers or receipt.offer not in old_ad
            or (receipt.offer.key,) not in {x[0] for x in planned.candidates}):raise ScienceHold('unadmitted or ineligible typed acquisition receipt')
    _receipt_scope(receipt,_inquiry(prior))
    if receipt.outcome.cells is None:
        if change is not None or (before.history,before.active,before.revoked)!=(after.history,after.active,after.revoked):
            raise ScienceHold('unavailable acquisition cannot change evidence')
        record=replay(history,(*frames[:-1],(after,admitted)));grade='UNAVAILABLE_NO_NEW_EVIDENCE'
    else:
        if change is None or change.action!='ADMIT':raise ScienceHold('actual acquisition requires independent additive receipt')
        _bundle_match(change.new,receipt);record=advance(history,frames,after,change,admitted=admitted)
        grade='UNANTICIPATED_ACTUAL_ANSWER' if receipt.outcome.name=='UNANTICIPATED' else 'RECEIVED_ACTUAL_ANSWER'
    return Received(record,(*planned.attempted,receipt),grade)
