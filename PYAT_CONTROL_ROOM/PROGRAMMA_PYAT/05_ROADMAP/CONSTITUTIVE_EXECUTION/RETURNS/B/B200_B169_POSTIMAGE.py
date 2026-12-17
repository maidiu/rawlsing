"""Finite multivalued historical mechanisms over independently dated B162 probes.

Rivals are synchronous state-transition conjectures. Feedback is lagged, not
an acyclic snapshot; persistent parameters and varying drives are distinct.
All modeled histories are hypothetical. No frequency or causal authority.
"""
from dataclasses import asdict, dataclass, replace
from itertools import product
from math import prod
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical, digest
from B155_OBSERVATION_SCIENCE import ScienceHold, _text, relation_menu
from B162_STRUCTURAL_ABDUCTION import _probe
from B156_OBSERVATION_CONTINUATION import _receipt


@dataclass(frozen=True)
class Cut:
    key: str
    at: str
    warrant: str


@dataclass(frozen=True)
class Binding:
    probe: str
    cut: str
    warrant: str


@dataclass(frozen=True)
class TemporalInquiry:
    structural: object
    cuts: tuple[Cut, ...]
    bindings: tuple[Binding, ...]
    warrant: str


@dataclass(frozen=True)
class Model:
    name: str
    parameters: tuple
    drivers: tuple
    states: tuple
    updates: tuple
    outputs: tuple


@dataclass(frozen=True)
class Record:
    inquiry: TemporalInquiry
    snapshot: str
    observation_pin: str
    packet: str
    probe_labels: tuple
    candidates: tuple
    node_cap: int
    path_cap: int
    grade: str
    identity: str


BOOL = frozenset(('false', 'true'))


def _scope(q, f, admitted):
    if type(q) is not TemporalInquiry:
        from B200_RELATIONAL_TIMELINE import Timeline, scope
        if type(q) is Timeline:return scope(q,f,admitted)
        raise ScienceHold('unrecognized temporal observation owner')
    if (type(admitted) is not tuple or type(q) is not TemporalInquiry or q not in admitted
            or not _text(q.warrant) or type(q.cuts) is not tuple or not 2 <= len(q.cuts) <= 16
            or type(q.bindings) is not tuple):
        raise ScienceHold('unadmitted temporal inquiry')
    cuts = {}
    for c in q.cuts:
        if (type(c) is not Cut or c not in admitted or not all(_text(v) for v in (c.key,c.at,c.warrant))
                or c.key in cuts or c.at in cuts.values()):
            raise ScienceHold('unadmitted or duplicate dated cut')
        cuts[c.key] = c.at
    observation = _probe(q.structural, f, admitted)
    compiled = {n:e for n,_,e in observation['compiled']['concepts']}
    operands = {o.name:o for o in q.structural.inquiry.operands}
    relations = {r.name:r for r in relation_menu(q.structural.inquiry)}
    def dates(e):
        op,*v=e
        if op=='eq':return {l.at for l in operands[v[0]].lenses}
        if op=='rel':return {l.at for p in relations[v[0]].pairs for l in (p.left,p.right)}
        if op=='concept':return dates(compiled[v[0]])
        return set().union(*(dates(x) for x in v))
    by = {}
    for b in q.bindings:
        if (type(b) is not Binding or b not in admitted or not _text(b.warrant)
                or type(b.probe) is not str or b.probe not in compiled or b.probe in by
                or type(b.cut) is not str or b.cut not in cuts or dates(compiled[b.probe]) != {cuts[b.cut]}):
            raise ScienceHold('unadmitted or cross-date temporal probe binding')
        by[b.probe]=tuple(cuts).index(b.cut)
    if set(by)!=set(compiled):raise ScienceHold('incomplete dated probe census')
    return observation, by


def _literal(v):
    try:s=canonical(v)
    except (ValueError,TypeError,RecursionError) as exc:raise ScienceHold('invalid finite state value') from exc
    if len(s.encode())>4096:raise ScienceHold('finite state value cap')
    return s


def _domain(values):
    if type(values) is not list or not 1<=len(values)<=16:raise ScienceHold('bounded nonempty finite state domain')
    raw=tuple(_literal(v) for v in values)
    if len(set(raw))!=len(raw):raise ScienceHold('duplicate finite state domain value')
    return tuple(sorted(raw))


def _expression(e,env,allow_drive,charge,depth=0):
    charge()
    if depth>32:raise ScienceHold('temporal expression budget exceeded')
    if type(e) is not list or not e or type(e[0]) is not str:raise ScienceHold('invalid temporal expression')
    op,*v=e
    if op=='const' and len(v)==1:
        raw=_literal(v[0]);return (op,raw),frozenset((raw,))
    if op in ('state','parameter','driver') and len(v)==1 and type(v[0]) is str:
        group={'state':'states','parameter':'parameters','driver':'drivers'}[op]
        if (group,v[0]) not in env or op=='driver' and not allow_drive:raise ScienceHold('unbound temporal variable')
        return (op,v[0]),env[group,v[0]]
    if op=='map' and len(v)==2 and type(v[1]) is list and 1<=len(v[1])<=64:
        key,domain=_expression(v[0],env,allow_drive,charge,depth+1);table={}
        for row in v[1]:
            if type(row) is not list or len(row)!=2:raise ScienceHold('invalid finite transition table')
            k,out=map(_literal,row)
            if k in table:raise ScienceHold('duplicate transition table key')
            table[k]=out
        if set(table)!=set(domain):raise ScienceHold('non-total or excessive finite transition table')
        return (op,key,tuple(sorted(table.items()))),frozenset(table.values())
    if op=='if' and len(v)==3:
        c,a,b=(_expression(x,env,allow_drive,charge,depth+1) for x in v)
        if not c[1]<=BOOL:raise ScienceHold('non-Boolean transition condition')
        return (op,c[0],a[0],b[0]),a[1]|b[1]
    if op in ('eq','and','or','not') and len(v)==(1 if op=='not' else 2):
        xs=tuple(_expression(x,env,allow_drive,charge,depth+1) for x in v)
        if op!='eq' and any(not x[1]<=BOOL for x in xs):raise ScienceHold('non-Boolean temporal predicate')
        return (op,*(x[0] for x in xs)),BOOL
    raise ScienceHold('unbound temporal operation')


def compile_packet(packet, probes, *, node_cap=4096):
    if type(node_cap) is not int or not 1<=node_cap<=16384:raise ScienceHold('invalid temporal expression budget')
    if (type(packet) is not dict or set(packet)!={'reason','rivals'} or not _text(packet['reason'])
            or type(packet['rivals']) is not list or not 2<=len(packet['rivals'])<=8):
        raise ScienceHold('plural temporal conjectures required')
    models=[];rival_names=set();count=0
    for r in packet['rivals']:
        if (type(r) is not dict or set(r)!={'name','account','parameters','drivers','states','updates','outputs'}
                or not _text(r['name']) or r['name'] in rival_names or not _text(r['account'])):
            raise ScienceHold('invalid temporal conjecture')
        rival_names.add(r['name']);env={};names=set()
        def variables(key,limit,initial=False):
            rows=r[key];result=[]
            if type(rows) is not list or len(rows)>limit or initial and not rows:
                raise ScienceHold('bounded finite variable census required')
            for row in rows:
                if (type(row) is not dict or set(row)!=({'name','meaning','domain','initial'} if initial else {'name','meaning','domain'})
                        or not _text(row['name']) or row['name'] in names or not _text(row['meaning'])):
                    raise ScienceHold('invalid or duplicate finite variable')
                name=row['name'];names.add(name);domain=_domain(row['domain']);env[key,name]=frozenset(domain)
                if initial:
                    start=_domain(row['initial'])
                    if not set(start)<=set(domain):raise ScienceHold('initial value outside state domain')
                    result.append((name,domain,start))
                else:result.append((name,domain))
            return tuple(result)
        parameters=variables('parameters',8);drivers=variables('drivers',8);states=variables('states',16,True)
        def charge():
            nonlocal count
            count+=1
            if count>node_cap:raise ScienceHold('temporal expression budget exceeded')
        def expr(e,allow_drive):return _expression(e,env,allow_drive,charge)
        if type(r['updates']) is not dict or set(r['updates'])!={s[0] for s in states}:
            raise ScienceHold('complete simultaneous update census required')
        updates=[]
        for name,_,_ in states:
            e,d=expr(r['updates'][name],True)
            if not d<=env['states',name]:raise ScienceHold('transition output outside declared state domain')
            updates.append((name,e))
        if type(r['outputs']) is not dict or set(r['outputs'])!=set(probes):raise ScienceHold('complete temporal probe output census required')
        outputs=[]
        for name,e in sorted(r['outputs'].items()):
            v,d=expr(e,False)
            if not d<=BOOL:raise ScienceHold('temporal probe output must be Boolean')
            outputs.append((name,v))
        models.append(Model(r['name'],parameters,drivers,states,tuple(updates),tuple(outputs)))
    return tuple(models)


def _eval(e,state,parameters,drivers):
    op,*v=e
    if op=='const':return v[0]
    if op=='state':return state[v[0]]
    if op=='parameter':return parameters[v[0]]
    if op=='driver':return drivers[v[0]]
    if op=='map':return dict(v[1])[_eval(v[0],state,parameters,drivers)]
    a=_eval(v[0],state,parameters,drivers)
    if op=='if':return _eval(v[1] if a=='true' else v[2],state,parameters,drivers)
    if op=='not':return 'false' if a=='true' else 'true'
    b=_eval(v[1],state,parameters,drivers)
    yes=(a==b) if op=='eq' else ((a=='true' and b=='true') if op=='and' else (a=='true' or b=='true'))
    return 'true' if yes else 'false'


def _assignments(rows):
    for values in product(*(r[1] for r in rows)):
        yield tuple((r[0],v) for r,v in zip(rows,values))


def _histories(model, n):
    initial=tuple((name,values) for name,_,values in model.states)
    drive=tuple(_assignments(model.drivers))
    def go(parameters, states, drives):
        if len(states)==n:
            yield parameters,states,drives;return
        for d in drive:
            after=tuple((name,_eval(e,dict(states[-1]),dict(parameters),dict(d))) for name,e in model.updates)
            yield from go(parameters,(*states,after),(*drives,d))
    for p in _assignments(model.parameters):
        for s in _assignments(initial):yield from go(p,(s,),())


def _count(model,n):
    return prod(len(d) for _,d in model.parameters)*prod(len(d) for _,_,d in model.states)*prod(len(d) for _,d in model.drivers)**(n-1)


def _kernel(models, cuts, by, labels, path_cap):
    if type(path_cap) is not int or not 1<=path_cap<=32768:raise ScienceHold('invalid temporal path budget')
    counts=tuple(_count(m,len(cuts)) for m in models)
    if sum(counts)>path_cap:raise ScienceHold('unsearched temporal history budget')
    required={k:v=='SUPPORTED_ONLY' for k,v in labels.items() if v in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY')}
    candidates=[]
    for m,total in zip(models,counts):
        fits=0;vectors={};closest=None;closest_witness=None
        for p,states,drives in _histories(m,len(cuts)):
            vector=tuple((name,_eval(e,dict(states[by[name]]),dict(p),{})=='true') for name,e in m.outputs)
            mismatch=tuple(name for name,value in vector if name in required and value!=required[name])
            witness=(p,states,drives)
            if closest is None or len(mismatch)<len(closest):closest=mismatch;closest_witness=witness
            if mismatch:continue
            fits+=1
            if vector not in vectors:vectors[vector]=[0,witness]
            vectors[vector][0]+=1
        candidates.append(dict(name=m.name,histories=total,compatible=fits,
            joint_predictions=tuple((v,c,w) for v,(c,w) in sorted(vectors.items())),
            closest_mismatches=closest,closest_witness=closest_witness,
            status='OBSERVATION_COMPATIBLE' if fits else 'OBSERVATION_INCOMPATIBLE'))
    return tuple(canonical(c) for c in candidates)


def abduct(q,f,packet,*,admitted,node_cap=4096,path_cap=32768):
    observation,by=_scope(q,f,admitted);labels=dict(observation['concepts'])
    models=compile_packet(packet,labels,node_cap=node_cap)
    candidates=_kernel(models,q.cuts,by,labels,path_cap)
    r=Record(q,observation['snapshot'],digest(observation),canonical(packet),tuple(sorted(labels.items())),candidates,node_cap,path_cap,
             'FINITE_TEMPORAL_CONJECTURAL_HISTORIES_NOT_ACTUAL_HISTORY_OR_CAUSAL_IDENTIFICATION','')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def verify(r,f,*,admitted):
    if type(r) is not Record or r!=abduct(r.inquiry,f,json.loads(r.packet),admitted=admitted,node_cap=r.node_cap,path_cap=r.path_cap):
        raise ScienceHold('changed temporal mechanism assessment')
    return r


def solicit(q,f,proposer,*,admitted,node_cap=4096,path_cap=32768):
    observation,by=_scope(q,f,admitted)
    prompt=canonical(dict(task='Construct rival finite historical mechanisms with synchronous lagged feedback. State values are hypothetical; parameter values persist, drives may vary each transition. No evidence or authority may be invented.',
        cuts=[asdict(c) for c in q.cuts],probe_cuts=by,observations=observation,
        grammar=[['const',0],['state','name'],['parameter','name'],['driver','name'],['map','expression',[[0,1],[1,0]]],['if','Boolean','expression','expression'],['eq','expression','expression'],['and','Boolean','Boolean'],['or','Boolean','Boolean'],['not','Boolean']],
        output=dict(reason='explanation',rivals=[dict(name='rival',account='hypothetical mechanism',parameters=[],drivers=[],states=[dict(name='stock',meaning='provisional state meaning',domain=[0,1],initial=[0,1])],updates={'stock':['map',['state','stock'],[[0,1],[1,0]]]},outputs={k:['eq',['state','stock'],['const',1]] for k in by})])))
    if len(prompt.encode())>2_000_000:raise ScienceHold('temporal solicitation prompt cap')
    raw=proposer(prompt)
    from B133_SEMANTIC_MODEL_PROPOSER import receipt_for
    from B125_SEMANTIC_ORIGINATION import decode_proposal
    receipt=canonical(receipt_for(proposer,prompt,raw));_receipt(prompt,raw,receipt)
    r=abduct(q,f,decode_proposal(raw),admitted=admitted,node_cap=node_cap,path_cap=path_cap)
    if r.observation_pin!=digest(observation):raise ScienceHold('changed evidence during temporal solicitation')
    return r,prompt,raw,receipt
