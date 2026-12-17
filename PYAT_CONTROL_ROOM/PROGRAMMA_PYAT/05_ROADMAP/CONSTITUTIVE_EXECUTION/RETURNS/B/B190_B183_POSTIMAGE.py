"""Paired dated interventions on B182/A119 structural trajectories.

Natural persistent exogenous assignments stay fixed across paired paths.
Overrides act only at their declared cut; no lagged propagation is implied.
B181's shared receiving consumes these complete joint paired predictions.
"""
from dataclasses import asdict,dataclass,replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from UNIVERSAL_TRAJECTORY_STRUCTURE import abduce_trajectory
from UNIVERSAL_STRUCTURAL_EXPLANATION import _evaluate
from B179_COMMON_STRUCTURAL_BRIDGE import BridgeHold,_text,_pin,_wrap,_unwrap
from B180_COMMON_STRUCTURAL_INTERVENTIONS import Action,_baseline_matches as common_matches
from B182_COMMON_TRAJECTORY_BRIDGE import Result as Baseline,_models,verify as verify_baseline
from B169_TEMPORAL_MECHANISMS import _scope


@dataclass(frozen=True)
class Intervention:
    key:str
    cut:str
    actions:tuple[Action,...]
    warrant:str


@dataclass(frozen=True)
class Design:
    predecessor:str
    interventions:tuple[Intervention,...]
    warrant:str


@dataclass(frozen=True)
class Result:
    predecessor:Baseline
    design:Design
    candidates:tuple
    grade:str
    identity:str


def _actions(design,predecessor,times,models,admitted):
    if (type(design) is not Design or design not in admitted or design.predecessor!=predecessor
            or not _text(design.warrant) or type(design.interventions) is not tuple or not 1<=len(design.interventions)<=16):
        raise BridgeHold('unadmitted common trajectory intervention design')
    owners={n:o for n,o,*_ in models};schedules={n:{} for n in owners};keys=set()
    for x in design.interventions:
        if (type(x) is not Intervention or x not in admitted or not _text(x.key) or x.key in keys
                or not _text(x.cut) or x.cut not in times or not _text(x.warrant)
                or type(x.actions) is not tuple or len(x.actions)!=len(owners)):
            raise BridgeHold('unadmitted or unbound dated intervention')
        keys.add(x.key);seen=set()
        for a in x.actions:
            if (type(a) is not Action or a not in admitted or not _text(a.rival) or a.rival not in owners
                    or a.rival in seen or not _text(a.variable) or a.variable.startswith('@probe:')
                    or a.variable not in owners[a.rival]._domain_map or not _text(a.warrant)):
                raise BridgeHold('unadmitted or unbound dated action')
            acts=schedules[a.rival].setdefault(x.cut,{});value=_wrap(_pin(a.value_json))
            if a.variable in acts or canonical(value) not in owners[a.rival]._domain_map[a.variable]:
                raise BridgeHold('conflicting or out-of-domain dated action')
            acts[a.variable]=canonical(value);seen.add(a.rival)
    return schedules


def _kernel(packet,labels,by,cuts,scope,inquiry_pin,predecessor,design,admitted,limits):
    times,models=_models(packet,labels,by,cuts,scope,inquiry_pin,admitted,limits)
    schedules=_actions(design,predecessor,times,models,admitted)
    work=sum((worlds+2*paths)*len(times)*(len(o.domains)+sum(len(e.table) for e in o.equations)+1)
             for _,o,_,_,worlds,paths in models)
    if work>limits.work:raise BridgeHold('unsearched paired trajectory evaluation budget')
    candidates=[]
    for name,owner,aliases,persistent,worlds,paths in models:
        obs={t:{} for t in times}
        for p,a in aliases:
            if labels[p] in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY'):
                obs[times[by[p]]][a]='yes' if labels[p]=='SUPPORTED_ONLY' else 'no'
        background=abduce_trajectory(owner,obs,times,persistent=persistent,max_worlds=max(worlds,paths))
        if not background.complete or len(background.paths)>paths:raise BridgeHold('incomplete paired trajectory background')
        pairs={};effects={p:{} for p,_ in aliases}
        for path in background.paths:
            natural={t:_evaluate(owner,dict(rows),{}) for t,rows in path.assignments}
            alternative={t:_evaluate(owner,dict(rows),schedules[name].get(t,{})) for t,rows in path.assignments}
            v=tuple((p,natural[times[by[p]]][a]==canonical('yes')) for p,a in aliases)
            av=tuple((p,alternative[times[by[p]]][a]==canonical('yes')) for p,a in aliases)
            witness=tuple((t,tuple((n,_unwrap(x)) for n,x in rows)) for t,rows in path.assignments)
            key=v,av
            if key not in pairs:pairs[key]=[0,witness]
            pairs[key][0]+=1
            for (p,b),(_,a) in zip(v,av):effects[p][b,a]=effects[p].get((b,a),0)+1
        candidates.append(canonical(dict(name=name,account_id=owner.id,histories=paths,baseline_compatible=len(background.paths),
            paired_predictions=tuple((v,av,n,w) for (v,av),(n,w) in sorted(pairs.items())),
            effects=tuple((p,tuple((b,a,n) for (b,a),n in sorted(rows.items()))) for p,rows in sorted(effects.items())),
            status='BASELINE_COMPATIBLE' if background.paths else 'BASELINE_INCOMPATIBLE')))
    return tuple(candidates)


def _baseline_matches(baseline,candidates):
    # B180's common checker compares the complete baseline vector census.
    normalized=tuple(canonical({**x,'worlds':x['histories']}) for x in map(json.loads,baseline))
    return common_matches(normalized,candidates)


def assess(predecessor,fabric,design,*,admitted):
    verify_baseline(predecessor,fabric,admitted=admitted)
    q=predecessor.inquiry;obs,by=_scope(q,fabric,admitted)
    if digest(obs)!=predecessor.observation_pin:raise BridgeHold('changed trajectory baseline observation')
    candidates=_kernel(json.loads(predecessor.packet),dict(predecessor.labels),by,q.cuts,predecessor.scope,
        predecessor.scope.inquiry_pin,predecessor.identity,design,admitted,predecessor.limits)
    if not _baseline_matches(predecessor.candidates,candidates):raise BridgeHold('paired trajectory changed baseline joint support')
    r=Result(predecessor,design,candidates,'PAIRED_COMMON_STRUCTURAL_TRAJECTORY_NOT_EXECUTED_OR_CAUSAL_AUTHORITY','')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def verify(r,fabric,*,admitted):
    if type(r) is not Result or r!=assess(r.predecessor,fabric,r.design,admitted=admitted):
        raise BridgeHold('changed paired common trajectory result')
    return r
