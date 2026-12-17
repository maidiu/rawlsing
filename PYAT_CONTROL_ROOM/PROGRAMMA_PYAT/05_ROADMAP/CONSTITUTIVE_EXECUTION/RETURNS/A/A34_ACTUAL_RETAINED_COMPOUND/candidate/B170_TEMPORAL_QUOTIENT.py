"""Exact prefix-state quotient for B169 finite historical mechanisms.

Merge only equal persistent parameters, current state and entire accumulated
probe vector. Preserve multiplicity and first exhaustive-order witness. Work
bounds apply to quotient construction, never to a guessed fraction of paths.
"""
from dataclasses import asdict, dataclass, replace
from math import prod
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B155_OBSERVATION_SCIENCE import ScienceHold
from B169_TEMPORAL_MECHANISMS import _scope,compile_packet,_assignments,_eval,_count


@dataclass(frozen=True)
class Limits:
    node_cap: int=4096
    frontier_cap: int=32768
    work_cap: int=2000000
    vector_cap: int=32768


@dataclass(frozen=True)
class Record:
    inquiry: object
    snapshot: str
    observation_pin: str
    packet: str
    probe_labels: tuple
    candidates: tuple
    metrics: tuple
    limits: Limits
    grade: str
    identity: str


def _limits(c):
    if type(c) is not Limits or any(type(v) is not int or v<1 for v in asdict(c).values()) or c.node_cap>16384 or c.frontier_cap>32768 or c.work_cap>10000000 or c.vector_cap>32768:
        raise ScienceHold('invalid temporal quotient budget')


def _cost(e):
    op,*v=e
    if op in ('const','state','parameter','driver'):return 1
    if op=='map':return 1+len(v[1])+_cost(v[0])
    return 1+sum(_cost(x) for x in v)


def _kernel(models,cuts,by,labels,limits):
    _limits(limits)
    required={k:v=='SUPPORTED_ONLY' for k,v in labels.items() if v in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY')}
    spent=0;outputs=[];metrics=[]
    def charge(n):
        nonlocal spent
        spent+=n
        if spent>limits.work_cap:raise ScienceHold('unsearched temporal quotient work budget')
    for m in models:
        before=spent
        per_cut=tuple(tuple((name,e) for name,e in m.outputs if by[name]==i) for i in range(len(cuts)))
        costs=tuple(1+sum(_cost(e) for _,e in rows) for rows in per_cut)
        update_cost=1+sum(_cost(e) for _,e in m.updates)
        def extend(prefix,cut,state,p):
            return tuple(sorted((*prefix,*((name,_eval(e,dict(state),dict(p),{})=='true') for name,e in per_cut[cut]))))
        initial=tuple((n,d) for n,_,d in m.states)
        roots=prod(len(d) for _,d in m.parameters)*prod(len(d) for _,d in initial)
        drive_count=prod(len(d) for _,d in m.drivers)
        if roots>limits.frontier_cap:raise ScienceHold('unsearched temporal quotient root budget')
        # Do not materialize a combinatorial drive menu ahead of the work check.
        if drive_count>limits.work_cap:raise ScienceHold('unsearched temporal quotient drive budget')
        charge(roots*costs[0]+drive_count)
        drive=tuple(_assignments(m.drivers));front={}
        for p in _assignments(m.parameters):
            for s in _assignments(initial):
                key=(p,s,extend((),0,s,p));front[key]=(1,(p,(s,),()))
        sizes=[len(front)];visits=0
        for i in range(1,len(cuts)):
            charge(len(front)*drive_count*(update_cost+costs[i]));nxt={}
            for (p,s,prefix),(multiplicity,witness) in front.items():
                for d in drive:
                    visits+=1
                    after=tuple((n,_eval(e,dict(s),dict(p),dict(d))) for n,e in m.updates)
                    key=(p,after,extend(prefix,i,after,p));old=nxt.get(key)
                    if old is None:
                        if len(nxt)>=limits.frontier_cap:raise ScienceHold('unsearched temporal quotient frontier budget')
                        nxt[key]=(multiplicity,(p,(*witness[1],after),(*witness[2],d)))
                    else:nxt[key]=(old[0]+multiplicity,old[1])
            front=nxt;sizes.append(len(front))
        total=sum(n for n,_ in front.values())
        if total!=_count(m,len(cuts)):raise ScienceHold('temporal quotient history multiplicity lost')
        compatible=0;vectors={};closest=None;closest_witness=None
        charge(len(front)*(len(labels)+1))
        for (_,_,vector),(multiplicity,witness) in front.items():
            mismatch=tuple(k for k,v in vector if k in required and v!=required[k])
            if closest is None or len(mismatch)<len(closest):closest=mismatch;closest_witness=witness
            if mismatch:continue
            compatible+=multiplicity
            if vector not in vectors:
                if len(vectors)>=limits.vector_cap:raise ScienceHold('unsearched temporal quotient output vector budget')
                vectors[vector]=[0,witness]
            vectors[vector][0]+=multiplicity
        outputs.append(canonical(dict(name=m.name,histories=total,compatible=compatible,
            joint_predictions=tuple((v,c,w) for v,(c,w) in sorted(vectors.items())),
            closest_mismatches=closest,closest_witness=closest_witness,
            status='OBSERVATION_COMPATIBLE' if compatible else 'OBSERVATION_INCOMPATIBLE')))
        metrics.append((m.name,total,tuple(sizes),visits,spent-before))
    return tuple(outputs),tuple(metrics)


def abduct(q,f,packet,*,admitted,limits=Limits()):
    _limits(limits);observation,by=_scope(q,f,admitted);labels=dict(observation['concepts'])
    models=compile_packet(packet,labels,node_cap=limits.node_cap)
    candidates,metrics=_kernel(models,q.cuts,by,labels,limits)
    r=Record(q,observation['snapshot'],digest(observation),canonical(packet),tuple(sorted(labels.items())),candidates,metrics,limits,
        'EXACT_FINITE_TEMPORAL_QUOTIENT_NOT_HISTORICAL_PROBABILITY_OR_CAUSAL_IDENTIFICATION','')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def verify(r,f,*,admitted):
    if type(r) is not Record or r!=abduct(r.inquiry,f,json.loads(r.packet),admitted=admitted,limits=r.limits):
        raise ScienceHold('changed retained temporal quotient')
    return r
