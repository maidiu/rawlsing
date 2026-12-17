"""Paired historical intervention conjectures over B170/B173 mechanisms.

Both paths share initial conditions and natural external drives. Only explicit
qualified alternative overrides differ. Actual evidence constrains baseline
probes alone; no intervention, causal authority, or world write is performed.
"""
from dataclasses import asdict,dataclass,replace
from math import prod
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B155_OBSERVATION_SCIENCE import ScienceHold,_text
from B169_TEMPORAL_MECHANISMS import _scope,_assignments,_eval,_literal,compile_packet
from B170_TEMPORAL_QUOTIENT import Record as FixedRecord,verify as fixed_verify,_cost,_limits
from B173_EPOCH_MECHANISMS import Record as EpochRecord,_epochs,_compile,verify as epoch_verify


@dataclass(frozen=True)
class Action:
    rival:str
    variable:str
    value_json:str
    warrant:str


@dataclass(frozen=True)
class Intervention:
    cut:str
    target:str  # state/parameter at cut, or driver of transition into cut
    actions:tuple[Action,...]
    warrant:str


@dataclass(frozen=True)
class Design:
    predecessor:str
    interventions:tuple[Intervention,...]
    warrant:str


@dataclass(frozen=True)
class Result:
    predecessor:object
    design:Design
    candidates:tuple
    metrics:tuple
    grade:str
    identity:str


def _engine(r,f,admitted):
    if type(r) is FixedRecord:
        fixed_verify(r,f,admitted=admitted);obs,by=_scope(r.inquiry,f,admitted)
        cuts=r.inquiry.cuts;phases=(0,)*len(cuts)
        layers=(compile_packet(json.loads(r.packet),by,node_cap=r.limits.node_cap),);bridges=()
    elif type(r) is EpochRecord:
        epoch_verify(r,f,admitted=admitted);obs,by,phases=_epochs(r.inquiry,f,admitted)
        cuts=r.inquiry.temporal.cuts;layers,bridges=_compile(json.loads(r.packet),r.inquiry,by,phases,r.limits)
    else:raise ScienceHold('unrecognized temporal intervention predecessor')
    return cuts,by,phases,layers,bridges,dict(obs['concepts'])


def _transition(layers,bridges,phases,i,r):
    phase=phases[i];m=layers[phase][r];boundary=phase!=phases[i-1]
    return (*bridges[phase-1][r],True) if boundary else (m.drivers,(),m.updates,False)


def _actions(r,design,cuts,phases,layers,bridges,admitted):
    if (type(design) is not Design or design not in admitted or design.predecessor!=r.identity or not _text(design.warrant)
            or type(design.interventions) is not tuple or not 1<=len(design.interventions)<=16):
        raise ScienceHold('unadmitted temporal intervention design')
    indices={c.key:i for i,c in enumerate(cuts)};names=tuple(m.name for m in layers[0]);out={}
    for x in design.interventions:
        if (type(x) is not Intervention or x not in admitted or not _text(x.warrant) or type(x.cut) is not str or x.cut not in indices
                or x.target not in ('state','parameter','driver') or type(x.actions) is not tuple or len(x.actions)!=len(names)):
            raise ScienceHold('unadmitted temporal intervention')
        i=indices[x.cut]
        if x.target=='driver' and i==0:raise ScienceHold('no incoming driver at root')
        for j,a in enumerate(x.actions):
            if (type(a) is not Action or a not in admitted or a.rival!=names[j] or not _text(a.variable) or not _text(a.warrant)
                    or type(a.value_json) is not str):raise ScienceHold('unadmitted rival intervention mapping')
            m=layers[phases[i]][j]
            domain=({n:d for n,d,_ in m.states} if x.target=='state' else dict(m.parameters) if x.target=='parameter' else dict(_transition(layers,bridges,phases,i,j)[0]))
            try:value=_literal(json.loads(a.value_json))
            except (ValueError,TypeError,RecursionError) as e:raise ScienceHold('invalid intervention value') from e
            key=(j,i,x.target,a.variable)
            if key in out or value!=a.value_json or a.variable not in domain or value not in domain[a.variable]:
                raise ScienceHold('duplicate, retired, or out-of-domain intervention')
            out[key]=value
    return out


def _kernel(cuts,by,phases,layers,bridges,labels,actions,limits):
    _limits(limits);spent=0;out=[];metrics=[]
    required={k:v=='SUPPORTED_ONLY' for k,v in labels.items() if v in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY')}
    def charge(n):
        nonlocal spent
        spent+=n
        if spent>limits.work_cap:raise ScienceHold('unsearched paired temporal work budget')
    for r,m in enumerate(layers[0]):
        before=spent;front={};visits=0
        def override(xs,i,target):return tuple((n,actions.get((r,i,target,n),v)) for n,v in xs)
        def extend(prefix,i,p,s):return tuple(sorted((*prefix,*((n,_eval(e,dict(s),dict(p),{})=='true') for n,e in layers[phases[i]][r].outputs if by[n]==i))))
        initial=tuple((n,a) for n,_,a in m.states);total=prod(len(d) for _,d in (*m.parameters,*initial))
        if total>limits.frontier_cap:raise ScienceHold('unsearched paired temporal root budget')
        charge(total*2*(1+sum(_cost(e) for _,e in m.outputs)))
        for p in _assignments(m.parameters):
            for s in _assignments(initial):
                ap=override(p,0,'parameter');ast=override(s,0,'state')
                front[p,s,ap,ast,extend((),0,p,s),extend((),0,ap,ast)]=(1,((p,s,ap,ast,(),()),))
        sizes=[len(front)]
        for i in range(1,len(cuts)):
            drivers,params,states,boundary=_transition(layers,bridges,phases,i,r);width=prod(len(d) for _,d in drivers);total*=width
            charge(len(front)*width*2*(1+sum(_cost(e) for _,e in (*params,*states,*layers[phases[i]][r].outputs))))
            nxt={}
            def transition(p,s,d):
                def gen(xs):return tuple((n,_eval(e,dict(s),dict(p),dict(d))) for n,e in xs)
                return (gen(params) if boundary else p),gen(states)
            for (p,s,ap,ast,v,av),(n,w) in front.items():
                for d in _assignments(drivers):
                    visits+=1;ad=override(d,i,'driver');np,ns=transition(p,s,d);nap,nas=transition(ap,ast,ad)
                    nap=override(nap,i,'parameter');nas=override(nas,i,'state')
                    key=(np,ns,nap,nas,extend(v,i,np,ns),extend(av,i,nap,nas));old=nxt.get(key)
                    if old is None:
                        if len(nxt)>=limits.frontier_cap:raise ScienceHold('unsearched paired temporal frontier budget')
                        nxt[key]=(n,(*w,(np,ns,nap,nas,d,ad)))
                    else:nxt[key]=(old[0]+n,old[1])
            front=nxt;sizes.append(len(front))
        if sum(n for n,_ in front.values())!=total:raise ScienceHold('paired temporal multiplicity lost')
        charge(len(front)*(1+2*len(labels)));fits=0;vectors={};effects={k:{} for k in labels}
        for (_,_,_,_,v,av),(n,w) in front.items():
            if any(k in required and value!=required[k] for k,value in v):continue
            fits+=n;key=(v,av)
            if key not in vectors:
                if len(vectors)>=limits.vector_cap:raise ScienceHold('unsearched paired temporal vector budget')
                vectors[key]=[0,w]
            vectors[key][0]+=n
            for (k,a),(other,b) in zip(v,av):
                if k!=other:raise ScienceHold('paired temporal probe census changed')
                pair=(a,b);effects[k][pair]=effects[k].get(pair,0)+n
        out.append(canonical(dict(name=m.name,histories=total,baseline_compatible=fits,
            paired_predictions=tuple((v,av,n,w) for (v,av),(n,w) in sorted(vectors.items())),
            effects=tuple((k,tuple((a,b,n) for (a,b),n in sorted(e.items()))) for k,e in sorted(effects.items())),
            status='BASELINE_COMPATIBLE' if fits else 'BASELINE_INCOMPATIBLE')))
        metrics.append((m.name,total,tuple(sizes),visits,spent-before))
    return tuple(out),tuple(metrics)


def assess(predecessor,f,design,*,admitted):
    cuts,by,phases,layers,bridges,labels=_engine(predecessor,f,admitted)
    actions=_actions(predecessor,design,cuts,phases,layers,bridges,admitted)
    candidates,metrics=_kernel(cuts,by,phases,layers,bridges,labels,actions,predecessor.limits)
    if tuple((x['name'],x['histories'],x['baseline_compatible']) for x in map(json.loads,candidates))!=tuple((x['name'],x['histories'],x['compatible']) for x in map(json.loads,predecessor.candidates)):
        raise ScienceHold('paired intervention baseline changed')
    r=Result(predecessor,design,candidates,metrics,'PAIRED_CONJECTURAL_INTERVENTION_EFFECTS_NOT_EXECUTED_OR_CAUSAL_AUTHORITY','')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def verify(r,f,*,admitted):
    if type(r) is not Result or r!=assess(r.predecessor,f,r.design,admitted=admitted):raise ScienceHold('changed paired intervention record')
    return r
