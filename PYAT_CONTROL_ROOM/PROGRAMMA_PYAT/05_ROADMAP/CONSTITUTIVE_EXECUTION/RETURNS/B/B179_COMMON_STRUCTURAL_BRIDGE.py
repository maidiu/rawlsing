"""A117 structural accounts with qualified B162 observation probes.

Encode canonical typed values in reversible strings at A117's current value
boundary. This is an adapter, not a repair of the common structural owner.
"""
from dataclasses import asdict, dataclass, replace
from itertools import product
from math import prod
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical, digest
from UNIVERSAL_STRUCTURAL_EXPLANATION import Equation, StructuralAccount, abduce as owner_abduce, _evaluate


class BridgeHold(ValueError):
    pass


@dataclass(frozen=True)
class Binding:
    rival: str
    probe: str
    variable: str
    values_json: tuple[str, ...]
    warrant: str


@dataclass(frozen=True)
class Scope:
    packet_pin: str
    inquiry_pin: str
    bindings: tuple[Binding, ...]
    warrant: str


@dataclass(frozen=True)
class Limits:
    worlds: int = 32768
    table_rows: int = 65536
    work: int = 2000000


@dataclass(frozen=True)
class Result:
    inquiry: object
    scope: Scope
    snapshot: str
    observation_pin: str
    packet: str
    labels: tuple
    candidates: tuple
    limits: Limits
    grade: str
    identity: str


def _text(v):
    return type(v) is str and bool(v.strip()) and len(v) <= 4096


def _raw(v):
    try:
        s = canonical(v)
    except (ValueError, TypeError, RecursionError) as e:
        raise BridgeHold('invalid typed finite value') from e
    if len(s.encode()) > 4096:
        raise BridgeHold('typed finite value cap')
    return s


def _pin(raw):
    if type(raw) is not str:
        raise BridgeHold('canonical typed value required')
    try:
        if _raw(json.loads(raw)) != raw:
            raise BridgeHold('noncanonical typed value')
    except (ValueError, RecursionError) as e:
        raise BridgeHold('invalid canonical typed value') from e
    return raw


def _wrap(raw):
    return 'v:' + _pin(raw)


def _unwrap(owner_value):
    s = json.loads(owner_value)
    if type(s) is not str or not s.startswith('v:'):
        raise BridgeHold('changed structural owner value envelope')
    return _pin(s[2:])


def _limits(c):
    if (type(c) is not Limits or any(type(v) is not int or v < 1 for v in asdict(c).values())
            or c.worlds > 32768 or c.table_rows > 65536 or c.work > 10000000):
        raise BridgeHold('invalid structural bridge budget')


def _compile(packet, labels, scope, inquiry_pin, admitted, limits):
    _limits(limits)
    if (type(admitted) is not tuple or type(scope) is not Scope or scope not in admitted
            or scope.packet_pin != digest(packet) or scope.inquiry_pin != inquiry_pin
            or not _text(scope.warrant) or type(scope.bindings) is not tuple or len(scope.bindings) > 128):
        raise BridgeHold('unadmitted or unrelated structural correspondence scope')
    if (type(packet) is not dict or set(packet) != {'reason', 'rivals'} or not _text(packet['reason'])
            or type(packet['rivals']) is not list or not 2 <= len(packet['rivals']) <= 8):
        raise BridgeHold('plural multivalued structural conjectures required')
    if (type(labels) is not dict or not 1 <= len(labels) <= 16 or any(not _text(k) or v not in
            ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY','CONFLICTED','UNRESOLVED') for k,v in labels.items())):
        raise BridgeHold('invalid qualified probe census')
    models = []; names = set(); row_count = world_count = work = 0
    for r in packet['rivals']:
        if (type(r) is not dict or set(r) != {'name','account','variables','equations'}
                or not _text(r['name']) or r['name'] in names or not _text(r['account'])
                or type(r['variables']) is not list or not 1 <= len(r['variables']) <= 64
                or type(r['equations']) is not list or len(r['equations']) > 64):
            raise BridgeHold('invalid structural account')
        names.add(r['name']); domains = {}; eqs = []; targets = set(); rows_here = 0
        for v in r['variables']:
            if (type(v) is not dict or set(v) != {'name','meaning','domain'} or not _text(v['name'])
                    or v['name'] in domains or v['name'].startswith('@probe:') or not _text(v['meaning'])
                    or type(v['domain']) is not list or not 1 <= len(v['domain']) <= 32):
                raise BridgeHold('invalid or duplicate typed variable')
            raw = tuple(sorted(_raw(x) for x in v['domain']))
            if len(set(raw)) != len(raw): raise BridgeHold('duplicate typed domain value')
            domains[v['name']] = raw
        for e in r['equations']:
            if (type(e) is not dict or set(e) != {'target','parents','table'} or not _text(e['target'])
                    or e['target'] not in domains or e['target'] in targets or type(e['parents']) is not list
                    or len(e['parents']) > 12 or any(not _text(p) or p not in domains for p in e['parents'])
                    or len(set(e['parents'])) != len(e['parents']) or type(e['table']) is not list):
                raise BridgeHold('invalid typed mechanism table')
            targets.add(e['target']); expected = prod(len(domains[p]) for p in e['parents'])
            row_count += expected; rows_here += expected
            if row_count > limits.table_rows: raise BridgeHold('unsearched mechanism table budget')
            if len(e['table']) != expected: raise BridgeHold('incomplete typed mechanism table')
            table = []; seen = set()
            for row in e['table']:
                if type(row) is not list or len(row) != 2 or type(row[0]) is not list or len(row[0]) != len(e['parents']):
                    raise BridgeHold('invalid mechanism row')
                xs = tuple(_raw(x) for x in row[0]); y = _raw(row[1])
                if xs in seen or any(x not in domains[p] for p,x in zip(e['parents'],xs)) or y not in domains[e['target']]:
                    raise BridgeHold('duplicate or out-of-domain mechanism row')
                seen.add(xs); table.append((tuple(_wrap(x) for x in xs),_wrap(y)))
            eqs.append(Equation(e['target'],tuple(e['parents']),tuple(table)))
        exogenous = set(domains)-targets
        if not exogenous: raise BridgeHold('account requires hypothetical exogenous variable')
        worlds = prod(len(domains[n]) for n in exogenous); world_count += worlds
        if world_count > limits.worlds: raise BridgeHold('unsearched structural world budget')
        aliases = {}; added = {}
        for b in scope.bindings:
            if type(b) is not Binding or b.rival != r['name']: continue
            if (b not in admitted or not _text(b.warrant) or not _text(b.probe) or b.probe not in labels
                    or b.probe in aliases or not _text(b.variable) or b.variable not in domains
                    or type(b.values_json) is not tuple or not b.values_json):
                raise BridgeHold('unadmitted or unbound typed probe mapping')
            values = tuple(_pin(x) for x in b.values_json)
            if tuple(sorted(set(values))) != values or not set(values) <= set(domains[b.variable]):
                raise BridgeHold('noncanonical or out-of-domain typed probe mapping')
            alias = '@probe:' + b.probe; aliases[b.probe] = alias; added[alias] = ('no','yes')
            n = len(domains[b.variable]); row_count += n; rows_here += n
            if row_count > limits.table_rows: raise BridgeHold('unsearched mechanism table budget')
            eqs.append(Equation(alias,(b.variable,),tuple(((_wrap(x),),'yes' if x in values else 'no') for x in domains[b.variable])))
        if set(aliases) != set(labels): raise BridgeHold('incomplete rival probe correspondence')
        # Charge both abduction and evaluation of every compatible world.
        work += 2*worlds*(len(domains)+rows_here+len(labels)+1)
        if work > limits.work: raise BridgeHold('unsearched structural evaluation budget')
        owner = StructuralAccount(r['name'],tuple((n,tuple(_wrap(x) for x in d)) for n,d in domains.items())+tuple(added.items()),tuple(eqs),r['account'])
        models.append((r['name'],owner,tuple(sorted(aliases.items())),tuple(sorted(domains.items())),worlds))
    if len(scope.bindings) != len(names)*len(labels) or any(type(b) is not Binding or b.rival not in names for b in scope.bindings):
        raise BridgeHold('excessive or foreign structural probe correspondence')
    return tuple(models)


def _kernel(packet, labels, scope, inquiry_pin, admitted, limits):
    candidates = []
    for name,owner,aliases,domains,worlds in _compile(packet,labels,scope,inquiry_pin,admitted,limits):
        obs = {a: 'yes' if labels[p]=='SUPPORTED_ONLY' else 'no' for p,a in aliases if labels[p] in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY')}
        result = owner_abduce(owner,obs,max_worlds=worlds)
        if not result.complete or result.worlds_checked != worlds:
            raise BridgeHold('incomplete common structural search')
        vectors = {}
        for assignment in result.compatible_exogenous:
            state = _evaluate(owner,dict(assignment),{})
            v = tuple((p,state[a]==canonical('yes')) for p,a in aliases)
            w = tuple((n,_unwrap(x)) for n,x in assignment)
            if v not in vectors: vectors[v] = [0,w]
            vectors[v][0] += 1
        candidates.append(canonical(dict(name=name,account_id=owner.id,worlds=worlds,compatible=len(result.compatible_exogenous),
            joint_predictions=tuple((v,n,w) for v,(n,w) in sorted(vectors.items())),
            status='OBSERVATION_COMPATIBLE' if result.compatible_exogenous else 'OBSERVATION_INCOMPATIBLE')))
    return tuple(candidates)


def assess(inquiry, fabric, packet, scope, *, admitted, limits=Limits()):
    from B162_STRUCTURAL_ABDUCTION import _probe
    observation = _probe(inquiry,fabric,admitted)
    labels = dict(observation['concepts'])
    candidates = _kernel(packet,labels,scope,digest(asdict(inquiry)),admitted,limits)
    r = Result(inquiry,scope,observation['snapshot'],digest(observation),canonical(packet),tuple(sorted(labels.items())),candidates,limits,
        'QUALIFIED_MULTIVALUED_COMMON_STRUCTURAL_COMPATIBILITY_NOT_CAUSAL_IDENTIFICATION','')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def verify(r,fabric,*,admitted):
    if type(r) is not Result or r!=assess(r.inquiry,fabric,json.loads(r.packet),r.scope,admitted=admitted,limits=r.limits):
        raise BridgeHold('changed common structural assessment')
    return r
