"""Action-preserving abstraction of a verified finite paired experiment.

A mathematical image of a fine action is not a warrant to enact it in the
receiving context. Check every fine background and its coarse image under
both natural and intervened equations, including retained probe semantics.
Retired exclusive source constraints are accounted for rather than pooled.
"""
from collections import Counter
from dataclasses import asdict, dataclass, replace
from math import prod
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical, digest
from UNIVERSAL_STRUCTURAL_EXPLANATION import abduce, _evaluate, _clean_assignment
from B179_COMMON_STRUCTURAL_BRIDGE import _compile, _wrap, _unwrap
from B180_COMMON_STRUCTURAL_INTERVENTIONS import _actions, verify as verify_plan
from B186_MECHANISM_QUOTIENT import Proposal, QuotientHold, compare
from B188_WEIGHTED_QUOTIENT_SUPPORT import _matches, _EXCLUSIVE


@dataclass(frozen=True)
class Audit:
    plan: str
    proposal: str
    target: object
    projected_actions: tuple
    rows: tuple
    work_cap: int
    grade: str
    identity: str


def _worlds(owner, count):
    r = abduce(owner, {}, max_worlds=count)
    if not r.complete or r.worlds_checked != count or len(r.compatible_exogenous) != count:
        raise QuotientHold('incomplete unconditioned action background')
    return r.compatible_exogenous


def _image(raw, maps):
    return {target:canonical(_wrap(values[_unwrap(raw[var])]))
            for var,(target,values) in maps.items() if var in raw}


def _vector(state, aliases):
    return tuple((p,state[a]==canonical('yes')) for p,a in aliases)


def _project_vector(vector, pm):
    return tuple(sorted((pm[k],v) for k,v in vector if k in pm))


def _audit(plan, proposal, target, source_admitted, admitted, work_cap):
    if type(work_cap) is not int or not 1 <= work_cap <= 10000000:
        raise QuotientHold('invalid action abstraction work budget')
    fine = plan.predecessor; labels = dict(fine.labels)
    pm = {p.fine:p.coarse for p in proposal.design.probes if p.coarse is not None}
    required = {k:_EXCLUSIVE[v] for k,v in labels.items() if v in _EXCLUSIVE}
    retained = {pm[k]:v for k,v in required.items() if k in pm}
    retired = tuple(sorted((k,labels[k]) for k in required if k not in pm))
    fm = _compile(json.loads(fine.packet),labels,fine.scope,fine.scope.inquiry_pin,source_admitted,fine.limits)
    cm = _compile(json.loads(proposal.packet),{k:'UNRESOLVED' for k in pm.values()},target.scope,
                  target.scope.inquiry_pin,admitted,target.limits)
    if tuple(x[0] for x in fm)!=tuple(x[0] for x in cm):
        raise QuotientHold('changed action quotient rival census')
    acts = _actions(plan.design,fine.identity,fm,source_admitted)
    # A121 accepts both raw and canonical wrapped actions; normalize at this
    # audit boundary before decoding the typed action image.
    acts = {n:_clean_assignment(o,acts[n],'intervention') for n,o,_,_,_ in fm}
    # Charge complete unconditioned world envelopes and all paired evaluations.
    work = sum(4*w*(len(o.domains)+sum(len(e.table) for e in o.equations)+1)
               for _,o,_,_,w in (*fm,*cm))
    if work > work_cap:
        raise QuotientHold('unsearched action abstraction work budget')
    partitions = {}
    for p in proposal.design.partitions:
        partitions.setdefault(p.rival,{})[p.variable] = p.target,{c.fine:c.coarse for c in p.cells}
    fibers = {}
    for n,v,groups in proposal.fibers:
        fibers.setdefault(n,{})[v] = {c:len(fs) for c,fs in groups}
    output=[]; projected=[]
    for (n,fo,fa,fd,fw),(_,co,ca,cd,cw),saved in zip(fm,cm,map(json.loads,plan.candidates)):
        maps=partitions[n]; ca_action=_image(acts[n],maps)
        for v,raw in sorted(acts[n].items()):
            dest=maps[v][0]; projected.append((n,v,_unwrap(raw),dest,_unwrap(ca_action[dest])))
        coarse_worlds={}; weighted=Counter(); coarse_counts=Counter(); lift_counts=Counter()
        retained_pairs=Counter(); exact_pairs=Counter(); full_fine_pairs=Counter()
        for world in _worlds(co,cw):
            natural=_evaluate(co,dict(world),{}); alternative=_evaluate(co,dict(world),ca_action)
            pair=_vector(natural,ca),_vector(alternative,ca)
            weight=prod(fibers[n][v][_unwrap(x)] for v,x in world)
            coarse_worlds[world]=(natural,alternative,pair,weight)
            if _matches(pair[0],retained):
                coarse_counts[pair]+=1; weighted[pair]+=weight
        for world in _worlds(fo,fw):
            natural=_evaluate(fo,dict(world),{}); alternative=_evaluate(fo,dict(world),acts[n])
            full=_vector(natural,fa),_vector(alternative,fa)
            pair=tuple(_project_vector(v,pm) for v in full)
            image=tuple(sorted(_image(dict(world),maps).items()))
            if image not in coarse_worlds:
                raise QuotientHold('fine background has no coarse image')
            cn,ct,cp,_=coarse_worlds[image]
            if (_image(natural,maps)!={k:cn[k] for k,_ in cd}
                    or _image(alternative,maps)!={k:ct[k] for k,_ in cd} or pair!=cp):
                raise QuotientHold('action abstraction does not commute on fine background '+canonical((n,world)))
            lift_counts[image]+=1
            if _matches(pair[0],retained):retained_pairs[pair]+=1
            if _matches(full[0],required):
                exact_pairs[pair]+=1;full_fine_pairs[full]+=1
        if lift_counts!={world:row[3] for world,row in coarse_worlds.items()} or weighted!=retained_pairs:
            raise QuotientHold('action abstraction lost fine multiplicity')
        saved_pairs={(tuple(tuple(x) for x in v),tuple(tuple(x) for x in av)):c for v,av,c,_ in saved['paired_predictions']}
        if full_fine_pairs!=saved_pairs or sum(full_fine_pairs.values())!=saved['baseline_compatible']:
            raise QuotientHold('action abstraction lost verified fine paired support')
        if any(c>weighted[p] for p,c in exact_pairs.items()) or (not retired and exact_pairs!=weighted):
            raise QuotientHold('action abstraction changed retained evidence support')
        cells=tuple((v,av,coarse_counts[v,av],weighted[v,av],exact_pairs[v,av],weighted[v,av]-exact_pairs[v,av])
                    for v,av in sorted(set(weighted)|set(exact_pairs)))
        output.append((n,fw,cw,sum(coarse_counts.values()),sum(weighted.values()),sum(exact_pairs.values()),retired,cells))
    return tuple(projected),tuple(output)


def audit(plan, proposal, source_fabric, target_inquiry, target_fabric, target_scope,
          *, source_admitted, admitted, work_cap=2000000):
    verify_plan(plan,source_fabric,admitted=source_admitted)
    if type(proposal) is not Proposal or proposal.packet is None:
        raise QuotientHold('executable exact quotient required for action abstraction')
    target=compare(proposal,plan.predecessor,source_fabric,target_inquiry,target_fabric,target_scope,
                   source_admitted=source_admitted,admitted=admitted)
    actions,rows=_audit(plan,proposal,target,source_admitted,admitted,work_cap)
    r=Audit(plan.identity,proposal.identity,target,actions,rows,work_cap,
        'EXACT_PAIRED_ACTION_IMAGE_NOT_RECEIVING_ACTION_RIGHT_OR_CAUSAL_IDENTIFICATION','')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def verify(r,plan,proposal,source_fabric,target_fabric,*,source_admitted,admitted):
    if type(r) is not Audit or r!=audit(plan,proposal,source_fabric,r.target.inquiry,target_fabric,r.target.scope,
            source_admitted=source_admitted,admitted=admitted,work_cap=r.work_cap):
        raise QuotientHold('changed action abstraction audit')
    return r
