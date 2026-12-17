"""Transfer an executable structural conjecture between historical vocabularies.

A118 aligns evidence coordinates; B161 transfers observation propositions.
This operation transports the internal finite mechanism itself through a
complete explicitly qualified typed bijection, then tests it on independent
receiving evidence. A bijection is a scientific premise, not a discovered law.
"""
from dataclasses import asdict,dataclass,replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Result as Baseline,Scope,BridgeHold,_text,_pin,_raw,assess,verify as verify_baseline


@dataclass(frozen=True)
class ValueMap:
    old:str
    new:str
    warrant:str


@dataclass(frozen=True)
class VariableMap:
    rival:str
    old:str
    new:str
    meaning:str
    values:tuple[ValueMap,...]
    warrant:str


@dataclass(frozen=True)
class ProbeMap:
    old:str
    new:str
    warrant:str


@dataclass(frozen=True)
class Transfer:
    predecessor:str
    receiving_scope:Scope
    variables:tuple[VariableMap,...]
    probes:tuple[ProbeMap,...]
    warrant:str


@dataclass(frozen=True)
class Comparison:
    predecessor:str
    transfer:Transfer
    target:Baseline
    changes:tuple
    grade:str
    identity:str


def _translate(packet,source_scope,variables,probes,admitted):
    if (type(admitted) is not tuple or type(source_scope) is not Scope
            or type(variables) is not tuple or not 1<=len(variables)<=512
            or type(probes) is not tuple or not 1<=len(probes)<=16):raise BridgeHold('bounded structural transport census required')
    domains={(r['name'],v['name']):tuple(_raw(x) for x in v['domain']) for r in packet['rivals'] for v in r['variables']}
    names={};dest={};values={};meanings={}
    for m in variables:
        if (type(m) is not VariableMap or m not in admitted or not all(_text(x) for x in (m.rival,m.old,m.new,m.meaning,m.warrant))
                or m.new.startswith('@probe:') or (m.rival,m.old) not in domains or (m.rival,m.old) in names
                or (m.rival,m.new) in dest or type(m.values) is not tuple or len(m.values)!=len(domains[m.rival,m.old])):
            raise BridgeHold('unadmitted or nonbijective mechanism variable correspondence')
        key=m.rival,m.old;names[key]=m.new;dest[m.rival,m.new]=m.old;meanings[key]=m.meaning;vm={}
        for v in m.values:
            if type(v) is not ValueMap or v not in admitted or not _text(v.warrant):raise BridgeHold('unadmitted typed mechanism value correspondence')
            a,b=_pin(v.old),_pin(v.new)
            if a in vm or b in vm.values():raise BridgeHold('nonbijective mechanism value correspondence')
            vm[a]=b
        if set(vm)!=set(domains[key]):raise BridgeHold('incomplete typed mechanism domain correspondence')
        values[key]=vm
    if set(names)!=set(domains):raise BridgeHold('incomplete structural variable correspondence')
    old_probes={b.probe for b in source_scope.bindings};pm={}
    for m in probes:
        if (type(m) is not ProbeMap or m not in admitted or not _text(m.old) or not _text(m.new) or not _text(m.warrant)
                or m.old not in old_probes or m.old in pm or m.new in pm.values()):raise BridgeHold('unadmitted or nonbijective observation probe correspondence')
        pm[m.old]=m.new
    if set(pm)!=old_probes:raise BridgeHold('incomplete observation probe correspondence')
    rivals=[]
    for r in packet['rivals']:
        n=r['name'];vs=[];eq=[]
        for v in r['variables']:
            key=n,v['name'];vs.append(dict(name=names[key],meaning=meanings[key],domain=[json.loads(x) for x in sorted(values[key].values())]))
        for e in r['equations']:
            target=n,e['target'];parents=tuple((n,p) for p in e['parents']);table=[]
            for xs,y in e['table']:
                table.append([[json.loads(values[k][_raw(x)]) for k,x in zip(parents,xs)],json.loads(values[target][_raw(y)])])
            eq.append(dict(target=names[target],parents=[names[k] for k in parents],table=table))
        rivals.append(dict(name=n,account=r['account'],variables=vs,equations=eq))
    expected=tuple(sorted((b.rival,pm[b.probe],names[b.rival,b.variable],tuple(sorted(values[b.rival,b.variable][_pin(x)] for x in b.values_json))) for b in source_scope.bindings))
    return dict(reason=packet['reason'],rivals=rivals),expected,pm


def _target_scope(scope,expected,packet,admitted):
    if type(scope) is not Scope or scope not in admitted or scope.packet_pin!=digest(packet):raise BridgeHold('unadmitted receiving mechanism scope')
    if any(b not in admitted for b in scope.bindings):raise BridgeHold('unadmitted receiving mechanism probe binding')
    got=tuple(sorted((b.rival,b.probe,b.variable,b.values_json) for b in scope.bindings))
    if got!=expected:raise BridgeHold('receiving mechanism probe interpretation changed')


def _changes(old,new,probe_map):
    def vectors(c,mapping):
        return {tuple(sorted((mapping[k],v) for k,v in vector)):n for vector,n,_ in c['joint_predictions']}
    before=tuple(map(json.loads,old));after=tuple(map(json.loads,new));out=[]
    if tuple(x['name'] for x in before)!=tuple(x['name'] for x in after):raise BridgeHold('lost transported rival identity')
    inverse={v:v for v in probe_map.values()}
    for a,b in zip(before,after):
        if a['worlds']!=b['worlds']:raise BridgeHold('structural transport changed full domain cardinality')
        x,y=vectors(a,probe_map),vectors(b,inverse)
        out.append((a['name'],a['compatible'],b['compatible'],tuple((v,x.get(v,0),y.get(v,0)) for v in sorted(set(x)|set(y)))))
    return tuple(out)


def propose(predecessor,variables,probes,*,admitted):
    """Construct a target packet and binding census, not a receiving warrant."""
    if type(predecessor) is not Baseline:raise BridgeHold('typed common structural predecessor required')
    return _translate(json.loads(predecessor.packet),predecessor.scope,variables,probes,admitted)[:2]


def compare(predecessor,source_fabric,target_inquiry,target_fabric,transfer,*,source_admitted,admitted):
    verify_baseline(predecessor,source_fabric,admitted=source_admitted)
    if (type(transfer) is not Transfer or transfer not in admitted or transfer.predecessor!=predecessor.identity
            or not _text(transfer.warrant)):raise BridgeHold('unadmitted structural conjecture transfer')
    p,expected,pm=_translate(json.loads(predecessor.packet),predecessor.scope,transfer.variables,transfer.probes,admitted)
    _target_scope(transfer.receiving_scope,expected,p,admitted)
    target=assess(target_inquiry,target_fabric,p,transfer.receiving_scope,admitted=admitted,limits=predecessor.limits)
    changes=_changes(predecessor.candidates,target.candidates,pm)
    r=Comparison(predecessor.identity,transfer,target,changes,'QUALIFIED_MECHANISM_TRANSPORT_NOT_CROSS_CONTEXT_CAUSAL_IDENTIFICATION_OR_POOLED_EVIDENCE','')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def verify(r,predecessor,source_fabric,target_fabric,*,source_admitted,admitted):
    if type(r) is not Comparison or r!=compare(predecessor,source_fabric,r.target.inquiry,target_fabric,r.transfer,source_admitted=source_admitted,admitted=admitted):
        raise BridgeHold('changed retained structural comparison')
    return r
