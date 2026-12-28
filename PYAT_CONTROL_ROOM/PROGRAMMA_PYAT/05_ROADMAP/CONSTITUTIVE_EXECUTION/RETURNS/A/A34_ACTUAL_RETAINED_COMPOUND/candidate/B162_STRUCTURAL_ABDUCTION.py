"""Finite rival structural conjectures and observational compatibility.

Enumerates possible inputs of acyclic Boolean mechanism models. Independently
qualified observation probes constrain only exclusively supported/countersupported
claims. Missing or conflicted evidence never becomes a fabricated Boolean fact.
A compatible mechanism is not a causal identification or world-write warrant.
"""
from dataclasses import asdict,dataclass,replace
from itertools import product
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B155_OBSERVATION_SCIENCE import ScienceHold,validate,assess,_text
from B156_OBSERVATION_CONTINUATION import _receipt


@dataclass(frozen=True)
class Probe:
    name: str
    meaning: str
    expr_json: str
    warrant: str


@dataclass(frozen=True)
class StructuralInquiry:
    inquiry: object
    probes: tuple[Probe,...]
    warrant: str


@dataclass(frozen=True)
class Abduction:
    inquiry: StructuralInquiry
    snapshot: str
    observation_pin: str
    packet: str
    probe_labels: tuple
    candidates: tuple
    grade: str
    identity: str


def _probe_packet(s,admitted):
    if type(s) is not StructuralInquiry or s not in admitted or not _text(s.warrant) or type(s.probes) is not tuple or not 1<=len(s.probes)<=16:
        raise ScienceHold('unadmitted structural inquiry')
    validate(s.inquiry,admitted);names=set();concepts=[]
    for p in s.probes:
        if type(p) is not Probe or p not in admitted or not _text(p.name) or p.name in names or not _text(p.meaning) or not _text(p.warrant) or type(p.expr_json) is not str or len(p.expr_json.encode())>16384:
            raise ScienceHold('unadmitted or invalid observation probe')
        names.add(p.name)
        try:e=json.loads(p.expr_json)
        except (ValueError,RecursionError) as exc:raise ScienceHold('invalid probe expression') from exc
        if canonical(e)!=p.expr_json:raise ScienceHold('noncanonical probe expression')
        concepts.append(dict(name=p.name,meaning=p.meaning,expr=e))
    packet=dict(reason='Independent observation probe assessment',concepts=concepts,rivals=[dict(name='all probes',account='Probe readings',claims=[['concept',p.name] for p in s.probes]),dict(name='all negations',account='Opposing probe readings',claims=[['not',['concept',p.name]] for p in s.probes])])
    return packet


def _probe(s,f,admitted):
    if type(s) is StructuralInquiry:
        return assess(s.inquiry,f,_probe_packet(s,admitted),admitted=admitted)
    # A122 relational consequences enter the same qualified scientific boundary.
    from B198_RELATIONAL_SCIENCE import GraphInquiry, assess as graph_assess
    if type(s) is GraphInquiry:return graph_assess(s,f,admitted=admitted)
    raise ScienceHold('unrecognized structural observation owner')


def _compile(packet,probes,node_cap):
    if type(packet) is not dict or set(packet)!={'reason','rivals'} or not _text(packet['reason']) or type(packet['rivals']) is not list or not 2<=len(packet['rivals'])<=8:
        raise ScienceHold('plural structural conjectures required')
    rivals=[];seen=set();count=0
    def expr(e,known,depth=0):
        nonlocal count
        count+=1
        if count>node_cap or depth>32:raise ScienceHold('structural expression cap')
        if type(e) is not list or not e or type(e[0]) is not str:raise ScienceHold('invalid structural expression')
        op,*v=e
        if op=='const' and len(v)==1 and type(v[0]) is bool:return tuple(e)
        if op=='node' and len(v)==1 and type(v[0]) is str and v[0] in known:return tuple(e)
        if op in ('and','or','not') and len(v)==(1 if op=='not' else 2):return op,*(expr(x,known,depth+1) for x in v)
        raise ScienceHold('unbound or cyclic structural operation')
    for r in packet['rivals']:
        if type(r) is not dict or set(r)!={'name','account','inputs','equations','outputs'} or not _text(r['name']) or r['name'] in seen or not _text(r['account']) or type(r['inputs']) is not list or len(r['inputs'])>12 or any(not _text(x) for x in r['inputs']) or len(set(r['inputs']))!=len(r['inputs']) or type(r['equations']) is not list or not 1<=len(r['equations'])<=64 or type(r['outputs']) is not dict or set(r['outputs'])!=set(probes):
            raise ScienceHold('invalid structural conjecture')
        seen.add(r['name']);known=set(r['inputs']);eq=[]
        for d in r['equations']:
            if type(d) is not dict or set(d)!={'name','meaning','expr'} or not _text(d['name']) or d['name'] in known or not _text(d['meaning']):raise ScienceHold('invalid structural equation')
            eq.append((d['name'],expr(d['expr'],known)));known.add(d['name'])
        if any(type(v) is not str or v not in known for v in r['outputs'].values()):raise ScienceHold('unbound structural observation output')
        rivals.append((r['name'],tuple(r['inputs']),tuple(eq),tuple(sorted(r['outputs'].items()))))
    return rivals


def _eval(e,values):
    op,*v=e
    if op=='const':return v[0]
    if op=='node':return values[v[0]]
    a=_eval(v[0],values)
    if op=='not':return not a
    b=_eval(v[1],values);return a and b if op=='and' else a or b


def _identity(c):return digest({k:v for k,v in asdict(c).items() if k!='identity'})


def abduct(s,f,packet,*,admitted,node_cap=1024,assignment_cap=32768):
    if type(node_cap) is not int or not 1<=node_cap<=8192 or type(assignment_cap) is not int or not 1<=assignment_cap<=32768:raise ScienceHold('invalid structural search budget')
    observation=_probe(s,f,admitted);labels=dict(observation['concepts']);models=_compile(packet,labels,node_cap)
    if sum(2**len(inputs) for _,inputs,_,_ in models)>assignment_cap:raise ScienceHold('unsearched structural input assignment budget')
    required={k:v=='SUPPORTED_ONLY' for k,v in labels.items() if v in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY')}
    candidates=[]
    for name,inputs,eq,outputs in models:
        fits=0;minimum=None;minimal_witness=None;predictions={k:set() for k in labels};least_mismatches=None;counterexample=None
        for assignment in product((False,True),repeat=len(inputs)):
            values=dict(zip(inputs,assignment))
            for node,e in eq:values[node]=_eval(e,values)
            result={k:values[v] for k,v in outputs};mismatch=tuple(k for k,v in sorted(required.items()) if result[k]!=v)
            if least_mismatches is None or len(mismatch)<len(least_mismatches):least_mismatches=mismatch;counterexample=tuple(zip(inputs,assignment))
            if mismatch:continue
            fits+=1
            for k,v in result.items():predictions[k].add(v)
            count=sum(assignment)
            if minimum is None or count<minimum:minimum=count;minimal_witness=tuple(zip(inputs,assignment))
        candidates.append(dict(name=name,assignments=2**len(inputs),compatible=fits,minimum_true_inputs=minimum,witness=minimal_witness,
                               predicted=tuple((k,tuple(sorted(v))) for k,v in sorted(predictions.items())),
                               closest_mismatches=least_mismatches,closest_assignment=counterexample,
                               status='OBSERVATION_COMPATIBLE' if fits else 'OBSERVATION_INCOMPATIBLE'))
    c=Abduction(s,observation['snapshot'],digest(observation),canonical(packet),tuple(sorted(labels.items())),tuple(canonical(x) for x in candidates),'FINITE_CONJECTURAL_MECHANISMS_NOT_CAUSAL_IDENTIFICATION','')
    return replace(c,identity=_identity(c))


def verify(record,f,*,admitted,**limits):
    if type(record) is not Abduction or record!=abduct(record.inquiry,f,json.loads(record.packet),admitted=admitted,**limits):raise ScienceHold('changed structural abduction')
    return record


def solicit(s,f,proposer,*,admitted,**limits):
    observations=_probe(s,f,admitted)
    prompt=canonical(dict(task='Propose genuinely distinct bounded structural mechanisms. Inputs are hypothetical, equations are acyclic Boolean conjectures, outputs must cover each independently qualified probe. No causal identification, evidence invention or world-write rights.',question=s.inquiry.question,observation_pin=digest(observations),observations=observations,
        grammar=dict(expressions=[['const',True],['node','prior node'],['and','expr','expr'],['or','expr','expr'],['not','expr']]),
        output=dict(reason='reason',rivals=[dict(name='rival',account='mechanism',inputs=['hypothetical input'],equations=[dict(name='intermediate',meaning='provisional mechanism',expr=['node','hypothetical input'])],outputs={p.name:'intermediate' for p in s.probes})])))
    if len(prompt.encode())>2_000_000:raise ScienceHold('structural solicitation prompt cap')
    raw=proposer(prompt)
    from B133_SEMANTIC_MODEL_PROPOSER import receipt_for
    from B125_SEMANTIC_ORIGINATION import decode_proposal
    receipt=canonical(receipt_for(proposer,prompt,raw));_receipt(prompt,raw,receipt)
    result=abduct(s,f,decode_proposal(raw),admitted=admitted,**limits)
    if result.observation_pin!=digest(observations):raise ScienceHold('changed evidence during structural solicitation')
    return result,prompt,raw,receipt
