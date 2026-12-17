"""A119 trajectories over independently dated B162/B169 probes.

B179 supplies typed finite accounts and qualified probe bindings. A119 owns
persistent-background trajectory abduction. Unlike B169/B173, these are
repeated structural accounts, not lagged dynamical or epoch-changing models.
"""
from dataclasses import asdict,dataclass,replace
from math import prod
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from UNIVERSAL_TRAJECTORY_STRUCTURE import abduce_trajectory
from UNIVERSAL_STRUCTURAL_EXPLANATION import _evaluate
from B179_COMMON_STRUCTURAL_BRIDGE import Scope,Limits,BridgeHold,_compile,_text,_unwrap
from B169_TEMPORAL_MECHANISMS import _scope


@dataclass(frozen=True)
class Persistence:
    rival:str
    variables:tuple[str,...]
    warrant:str


@dataclass(frozen=True)
class TrajectoryScope:
    inquiry_pin:str
    structural:Scope
    persistence:tuple[Persistence,...]
    warrant:str


@dataclass(frozen=True)
class Result:
    inquiry:object
    scope:TrajectoryScope
    snapshot:str
    observation_pin:str
    packet:str
    labels:tuple
    candidates:tuple
    limits:Limits
    grade:str
    identity:str


def _models(packet,labels,by,cuts,scope,inquiry_pin,admitted,limits):
    if (type(scope) is not TrajectoryScope or type(admitted) is not tuple or scope not in admitted
            or scope.inquiry_pin!=inquiry_pin or not _text(scope.warrant) or type(scope.persistence) is not tuple):
        raise BridgeHold('unadmitted common trajectory scope')
    times=tuple(c.key for c in cuts)
    if (not 2<=len(times)<=16 or len(set(times))!=len(times) or set(by)!=set(labels)
            or any(type(i) is not int or not 0<=i<len(times) for i in by.values())):
        raise BridgeHold('invalid dated common trajectory probe census')
    models=_compile(packet,labels,scope.structural,inquiry_pin,admitted,limits)
    persistence={}
    for p in scope.persistence:
        if (type(p) is not Persistence or p not in admitted or not _text(p.rival) or p.rival in persistence
                or not _text(p.warrant) or type(p.variables) is not tuple or any(not _text(v) for v in p.variables)
                or tuple(sorted(set(p.variables)))!=p.variables):raise BridgeHold('unadmitted persistent background declaration')
        persistence[p.rival]=p.variables
    if set(persistence)!={n for n,*_ in models}:raise BridgeHold('incomplete rival persistence census')
    path_count=work=0;out=[]
    for name,owner,aliases,domains,worlds in models:
        persistent=persistence[name];dom=dict(domains)
        if not set(persistent)<=set(owner._exogenous):raise BridgeHold('persistence must name native exogenous variables')
        fixed=prod(len(dom[k]) for k in persistent);varying=worlds//fixed
        paths=fixed*varying**len(times);path_count+=paths
        # Charge full unconditioned path envelope, not merely surviving worlds.
        work+=(worlds+paths)*len(times)*(len(owner.domains)+sum(len(e.table) for e in owner.equations)+1)
        if path_count>limits.worlds or work>limits.work:raise BridgeHold('unsearched common trajectory envelope budget')
        out.append((name,owner,aliases,persistent,worlds,paths))
    return times,tuple(out)


def _kernel(packet,labels,by,cuts,scope,inquiry_pin,admitted,limits):
    times,models=_models(packet,labels,by,cuts,scope,inquiry_pin,admitted,limits);candidates=[]
    for name,owner,aliases,persistent,worlds,paths in models:
        obs={t:{} for t in times}
        for p,a in aliases:
            if labels[p] in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY'):
                obs[times[by[p]]][a]='yes' if labels[p]=='SUPPORTED_ONLY' else 'no'
        result=abduce_trajectory(owner,obs,times,persistent=persistent,max_worlds=max(worlds,paths))
        if not result.complete or len(result.paths)>paths:raise BridgeHold('incomplete common trajectory search')
        vectors={}
        for path in result.paths:
            states={t:_evaluate(owner,dict(rows),{}) for t,rows in path.assignments}
            vector=tuple((p,states[times[by[p]]][a]==canonical('yes')) for p,a in aliases)
            witness=tuple((t,tuple((n,_unwrap(v)) for n,v in rows)) for t,rows in path.assignments)
            if vector not in vectors:vectors[vector]=[0,witness]
            vectors[vector][0]+=1
        candidates.append(canonical(dict(name=name,account_id=owner.id,histories=paths,compatible=len(result.paths),
            persistent=persistent,worlds_checked=result.worlds_checked,joint_predictions=tuple((v,n,w) for v,(n,w) in sorted(vectors.items())),
            status='OBSERVATION_COMPATIBLE' if result.paths else 'OBSERVATION_INCOMPATIBLE')))
    return tuple(candidates)


def assess(inquiry,fabric,packet,scope,*,admitted,limits=Limits()):
    obs,by=_scope(inquiry,fabric,admitted);labels=dict(obs['concepts']);pin=digest(asdict(inquiry))
    candidates=_kernel(packet,labels,by,inquiry.cuts,scope,pin,admitted,limits)
    r=Result(inquiry,scope,obs['snapshot'],digest(obs),canonical(packet),tuple(sorted(labels.items())),candidates,limits,
        'QUALIFIED_COMMON_STRUCTURAL_TRAJECTORIES_NOT_ACTUAL_HISTORY_OR_CAUSAL_IDENTIFICATION','')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def verify(r,fabric,*,admitted):
    if type(r) is not Result or r!=assess(r.inquiry,fabric,json.loads(r.packet),r.scope,admitted=admitted,limits=r.limits):
        raise BridgeHold('changed common trajectory assessment')
    return r
