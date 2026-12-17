"""Paired typed interventions on B179's actual A117 structural accounts.

Natural exogenous worlds are abduced from baseline evidence alone. Each
alternative overrides explicitly qualified native variable values in the same
world. No executed action or causal identification is inferred.
"""
from dataclasses import asdict, dataclass, replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical, digest
from UNIVERSAL_STRUCTURAL_EXPLANATION import abduce as owner_abduce, _evaluate
from B179_COMMON_STRUCTURAL_BRIDGE import Result as Baseline, BridgeHold, _compile, _pin, _wrap, _unwrap, _text, verify as verify_baseline


@dataclass(frozen=True)
class Action:
    rival: str
    variable: str
    value_json: str
    warrant: str


@dataclass(frozen=True)
class Intervention:
    key: str
    actions: tuple[Action, ...]
    warrant: str


@dataclass(frozen=True)
class Design:
    predecessor: str
    interventions: tuple[Intervention, ...]
    warrant: str


@dataclass(frozen=True)
class Result:
    predecessor: Baseline
    design: Design
    candidates: tuple
    grade: str
    identity: str


def _actions(design, predecessor, models, admitted):
    if (type(design) is not Design or design not in admitted or design.predecessor != predecessor
            or not _text(design.warrant) or type(design.interventions) is not tuple or not 1 <= len(design.interventions) <= 16):
        raise BridgeHold('unadmitted common structural intervention design')
    domains = {n:dict(d) for n,_,_,d,_ in models}; actions = {n:{} for n in domains}; keys = set()
    for x in design.interventions:
        if (type(x) is not Intervention or x not in admitted or not _text(x.key) or x.key in keys
                or not _text(x.warrant) or type(x.actions) is not tuple or len(x.actions) != len(domains)):
            raise BridgeHold('unadmitted or duplicate common structural intervention')
        keys.add(x.key); seen = set()
        for a in x.actions:
            if (type(a) is not Action or a not in admitted or not _text(a.rival) or a.rival not in domains
                    or a.rival in seen or not _text(a.variable) or a.variable not in domains[a.rival]
                    or a.variable in actions[a.rival] or not _text(a.warrant)):
                raise BridgeHold('unadmitted, unbound or conflicting common structural action')
            value = _pin(a.value_json)
            if value not in domains[a.rival][a.variable]: raise BridgeHold('intervention outside typed domain')
            seen.add(a.rival); actions[a.rival][a.variable] = canonical(_wrap(value))
    return actions


def _kernel(packet, labels, scope, inquiry_pin, predecessor, design, admitted, limits):
    models = _compile(packet,labels,scope,inquiry_pin,admitted,limits)
    actions = _actions(design,predecessor,models,admitted)
    # The same bound covers all three owner traversals: abduction, natural
    # evaluation, and alternative evaluation; no hidden combinatorial budget.
    work = sum(3*worlds*(len(owner.domains)+sum(len(e.table) for e in owner.equations)+1)
               for _,owner,_,_,worlds in models)
    if work > limits.work: raise BridgeHold('unsearched common structural intervention budget')
    candidates = []
    for name,owner,aliases,_,worlds in models:
        obs = {a:'yes' if labels[p]=='SUPPORTED_ONLY' else 'no' for p,a in aliases if labels[p] in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY')}
        background = owner_abduce(owner,obs,max_worlds=worlds)
        if not background.complete or background.worlds_checked != worlds:
            raise BridgeHold('incomplete common intervention background')
        pairs = {}; effects = {p:{} for p,_ in aliases}
        for assignment in background.compatible_exogenous:
            natural = _evaluate(owner,dict(assignment),{})
            alternative = _evaluate(owner,dict(assignment),actions[name])
            v = tuple((p,natural[a]==canonical('yes')) for p,a in aliases)
            av = tuple((p,alternative[a]==canonical('yes')) for p,a in aliases)
            key = (v,av); witness = tuple((n,_unwrap(x)) for n,x in assignment)
            if key not in pairs: pairs[key]=[0,witness]
            pairs[key][0]+=1
            for (p,b),(_,a) in zip(v,av):
                effects[p][b,a]=effects[p].get((b,a),0)+1
        candidates.append(canonical(dict(name=name,account_id=owner.id,histories=worlds,baseline_compatible=len(background.compatible_exogenous),
            paired_predictions=tuple((v,av,n,w) for (v,av),(n,w) in sorted(pairs.items())),
            effects=tuple((p,tuple((b,a,n) for (b,a),n in sorted(rows.items()))) for p,rows in sorted(effects.items())),
            status='BASELINE_COMPATIBLE' if background.compatible_exogenous else 'BASELINE_INCOMPATIBLE')))
    return tuple(candidates)


def _baseline_matches(baseline, candidates):
    if len(baseline)!=len(candidates): return False
    for a,b in zip(map(json.loads,baseline),map(json.loads,candidates)):
        if (a['name'],a['account_id'],a['worlds'],a['compatible'])!=(b['name'],b['account_id'],b['histories'],b['baseline_compatible']):return False
        natural={}
        for v,av,n,w in b['paired_predictions']:
            key=tuple(tuple(x) for x in v);natural[key]=natural.get(key,0)+n
        if natural!={tuple(tuple(x) for x in v):n for v,n,w in a['joint_predictions']}:return False
    return True


def assess(predecessor,fabric,design,*,admitted):
    verify_baseline(predecessor,fabric,admitted=admitted)
    candidates=_kernel(json.loads(predecessor.packet),dict(predecessor.labels),predecessor.scope,
        predecessor.scope.inquiry_pin,predecessor.identity,design,admitted,predecessor.limits)
    if not _baseline_matches(predecessor.candidates,candidates):raise BridgeHold('common intervention changed baseline joint support')
    r=Result(predecessor,design,candidates,'PAIRED_TYPED_COMMON_INTERVENTION_NOT_EXECUTED_OR_CAUSAL_AUTHORITY','')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def verify(r,fabric,*,admitted):
    if type(r) is not Result or r!=assess(r.predecessor,fabric,r.design,admitted=admitted):
        raise BridgeHold('changed paired common intervention result')
    return r
