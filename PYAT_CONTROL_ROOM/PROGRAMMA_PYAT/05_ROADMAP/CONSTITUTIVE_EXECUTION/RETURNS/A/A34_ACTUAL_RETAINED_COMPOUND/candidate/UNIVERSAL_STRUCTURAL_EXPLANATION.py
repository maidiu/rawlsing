"""Universal finite structural accounts, intervention prediction and abduction.

Variables, domains, mechanisms and values are arbitrary canonical data. The
module separates observational compatibility from action-intervention
prediction; it does not claim causal identification from regularities alone.
Generated courts only; no original-source right or fixed social ontology.
"""
from dataclasses import dataclass, field
from collections import OrderedDict
from types import MappingProxyType
from itertools import product
from math import prod
from pathlib import Path
from hashlib import sha256
from hmac import digest as hmac_digest, compare_digest
from json import loads
import UNIVERSAL_EVIDENCE_INTERFACE as _evidence_module
from UNIVERSAL_EVIDENCE_INTERFACE import Entity, EvidenceFabric, MODES, CanonicalValue, canonical, digest


def structural_value(raw):
    return CanonicalValue(canonical(raw))


def canonical_assignment(mapping):
    return {var: CanonicalValue(value) for var, value in mapping.items()}


def _val(value):
    if type(value) is CanonicalValue:
        return value.text
    return value if type(value) is str and value.startswith('"') else canonical(value)


def _decode(text):
    import json
    return json.loads(text)


def _domain(value_list):
    rows = tuple(sorted(set(_val(v) for v in value_list)))
    if not rows:
        raise ValueError('nonempty finite variable domain required')
    return rows


@dataclass(frozen=True)
class Equation:
    target: str
    parents: tuple = ()
    table: tuple = ()

    def __post_init__(self):
        if type(self.target) is not str or not self.target:
            raise ValueError('equation target required')
        if type(self.parents) is not tuple or any(type(p) is not str or not p for p in self.parents):
            raise ValueError('equation parents must be variable names')
        if len(set(self.parents)) != len(self.parents):
            raise ValueError('duplicate parent variable')
        if type(self.table) is not tuple or not self.table:
            raise ValueError('complete finite mechanism table required')
        rows = []
        for row in self.table:
            if type(row) is not tuple or len(row) != 2:
                raise ValueError('table row must be input tuple and output')
            inputs, output = row
            if type(inputs) is not tuple or len(inputs) != len(self.parents):
                raise ValueError('mechanism row arity mismatch')
            rows.append((tuple(_val(i) for i in inputs), _val(output)))
        if len(dict(rows)) != len(rows):
            raise ValueError('duplicate mechanism row')
        object.__setattr__(self, 'table', tuple(sorted(rows)))

    def data(self):
        return {'target': self.target, 'parents': self.parents,
                'table': [[list(i), o] for i, o in self.table]}


@dataclass(frozen=True)
class StructuralAccount:
    name: str
    domains: tuple
    equations: tuple
    description: str = ''
    id: str = field(init=False)

    def __post_init__(self):
        if type(self.name) is not str or not self.name:
            raise ValueError('account name required')
        if type(self.domains) is not tuple or not self.domains:
            raise ValueError('variable domains required')
        dom = {}
        for pair in self.domains:
            if type(pair) is not tuple or len(pair) != 2:
                raise ValueError('domain row must be variable and values')
            var, values = pair
            if type(var) is not str or not var or var in dom:
                raise ValueError('unique variable name required')
            if type(values) is not tuple or not values:
                raise ValueError('domain values must be tuple')
            dom[var] = _domain(values)
        eqs = {}
        for eq in self.equations:
            if type(eq) is not Equation or eq.target not in dom or eq.target in eqs:
                raise ValueError('unique typed equation per target required')
            if any(p not in dom for p in eq.parents):
                raise ValueError('unknown parent variable')
            allowed = tuple(frozenset(dom[p]) for p in eq.parents)
            expected = prod(len(d) for d in allowed)
            given = {tuple(i): o for i, o in eq.table}
            if len(given) != expected or any(
                    len(inputs) != len(allowed) or
                    any(v not in d for v,d in zip(inputs,allowed)) for inputs in given):
                raise ValueError('incomplete mechanism table; no inferred default')
            if any(o not in dom[eq.target] for o in given.values()):
                raise ValueError('mechanism output outside target domain')
            eqs[eq.target] = eq
        order = []
        remaining = set(eqs)
        while remaining:
            ready = sorted(t for t in remaining
                           if all(p in order or p not in eqs for p in eqs[t].parents))
            if not ready:
                raise ValueError('cyclic or unresolved structural account')
            for t in ready:
                order.append(t)
                remaining.remove(t)
        exogenous = tuple(sorted(set(dom) - set(eqs)))
        if not exogenous:
            raise ValueError('account requires at least one exogenous variable')
        object.__setattr__(self, 'domains', tuple((k, dom[k]) for k in sorted(dom)))
        object.__setattr__(self, 'equations', tuple(eqs[t] for t in sorted(eqs)))
        object.__setattr__(self, '_domain_map', dom)
        object.__setattr__(self, '_eq_map', eqs)
        object.__setattr__(self, '_order', tuple(order))
        object.__setattr__(self, '_exogenous', exogenous)
        object.__setattr__(self, 'id', digest({'name': self.name, 'domains': self.domains,
                                               'equations': [e.data() for e in self.equations],
                                               'description': self.description}))

    def data(self):
        return {'name': self.name, 'domains': self.domains,
                'equations': [e.data() for e in self.equations],
                'description': self.description}


def structural_account_from_data(data,*,expected_id=None):
    """Reconstitute the exact canonical account representation, not raw inputs."""
    if type(data) is not dict or set(data)!= {'name','domains','equations','description'}:
        raise ValueError('invalid canonical structural account data')
    domains=tuple((v,tuple(CanonicalValue(x) for x in values)) for v,values in data['domains'])
    equations=[]
    for eq in data['equations']:
        if type(eq) is not dict or set(eq)!= {'target','parents','table'}:
            raise ValueError('invalid canonical equation data')
        equations.append(Equation(eq['target'],tuple(eq['parents']),
            tuple((tuple(CanonicalValue(v) for v in inputs),CanonicalValue(out)) for inputs,out in eq['table'])))
    account=StructuralAccount(data['name'],domains,tuple(equations),data['description'])
    if canonical(account.data())!=canonical(data) or (expected_id is not None and account.id!=expected_id):
        raise ValueError('structural account identity changed')
    return account


def _evaluate(account, exogenous_assignment, interventions):
    values = {}
    for var in sorted(account._domain_map):
        if var in interventions:
            value = interventions[var]
            if value not in account._domain_map[var]:
                normalized = _val(value)
                if normalized in account._domain_map[var]:
                    value = normalized
            if value not in account._domain_map[var]:
                raise ValueError('intervention outside variable domain')
            values[var] = value
    for var, value in exogenous_assignment.items():
        if var not in account._domain_map or var in account._eq_map:
            raise ValueError('exogenous assignment must name exogenous variables')
        if value not in account._domain_map[var]:
            normalized = _val(value)
            if normalized in account._domain_map[var]:
                value = normalized
        if value not in account._domain_map[var]:
            raise ValueError('exogenous value outside domain')
        if var not in interventions:
            values[var] = value
    for var in account._order:
        if var in interventions:
            continue
        eq = account._eq_map[var]
        key = tuple(values[p] for p in eq.parents)
        mapping = {tuple(i): o for i, o in eq.table}
        values[var] = mapping[key]
    if any(v not in values for v in account._domain_map):
        raise ValueError('incomplete assignment in evaluation')
    return values


def _clean_assignment(account, mapping, label):
    out = {}
    for var, value in sorted(mapping.items()):
        if var not in account._domain_map:
            raise ValueError(label + ' references unknown variable: ' + str(var))
        val = _val(value)
        if val not in account._domain_map[var]:
            raise ValueError(label + ' value outside domain: ' + var)
        out[var] = val
    return out


@dataclass(frozen=True)
class ExplanationSet:
    account_id: str
    compatible_exogenous: tuple
    worlds_checked: int
    complete: bool
    status: str


def _projection_plan(account, acts, targets):
    """Compile the exact intervened ancestral projection for one operation.

    Inputs have already been normalized and validated. Equations outside the
    requested targets' ancestral closure cannot affect the returned values.
    Interventions sever incoming edges, not exogenous world multiplicity.
    """
    required=set(targets)
    for var in reversed(account._order):
        if var in required and var not in acts:
            required.update(account._eq_map[var].parents)
    fixed={v:acts[v] for v in required if v in acts}
    inputs=tuple((i,v) for i,v in enumerate(account._exogenous)
                 if v in required and v not in acts)
    equations=tuple((v,account._eq_map[v].parents,dict(account._eq_map[v].table))
                    for v in account._order if v in required and v not in acts)
    targets=tuple(targets)

    def project(combo):
        values=fixed.copy()
        for i,v in inputs:values[v]=combo[i]
        for v,parents,table in equations:
            values[v]=table[tuple(values[p] for p in parents)]
        return tuple(values[v] for v in targets)

    project.input_indices=tuple(i for i,_ in inputs)
    return project


def abduce(account, observations, *, interventions=None, max_worlds=4096):
    if type(account) is not StructuralAccount:
        raise ValueError('StructuralAccount required')
    if type(max_worlds) is not int or max_worlds < 1:
        raise ValueError('bounded max_worlds required')
    obs = _clean_assignment(account, observations, 'observation')
    acts = _clean_assignment(account, interventions or {}, 'intervention')
    exogenous = account._exogenous
    domains = [account._domain_map[v] for v in exogenous]
    project = _projection_plan(account, acts, tuple(obs))
    expected = tuple(obs.values())
    checked = 0
    compatible = []
    complete = True
    for combo in product(*domains):
        if checked >= max_worlds:
            complete = False
            break
        checked += 1
        if project(combo) == expected:
            compatible.append(tuple(zip(exogenous, combo)))
            if len(compatible) > max_worlds:
                compatible = compatible[:max_worlds]
                complete = False
                break
    if not complete:
        status = 'BOUNDED_SEARCH_INCOMPLETE'
    elif compatible:
        status = 'COMPATIBLE_WORLDS'
    else:
        status = 'INCOMPATIBLE'
    return ExplanationSet(account.id, tuple(compatible), checked, complete, status)


@dataclass(frozen=True)
class OutcomeBounds:
    account_id: str
    outcome: str
    possible_values: tuple
    counts: tuple
    compatible_worlds: int
    complete: bool
    status: str


def _prefix_rectangles(domains, count):
    """Disjoint Cartesian rectangles covering exactly the first count worlds."""
    sizes=[1]*(len(domains)+1)
    for i in range(len(domains)-1,-1,-1):sizes[i]=sizes[i+1]*len(domains[i])
    if count==sizes[0]:
        yield tuple(domains)
        return
    prefix=[]
    for i,domain in enumerate(domains):
        whole,count=divmod(count,sizes[i+1])
        if whole:
            yield tuple(prefix)+(domain[:whole],)+tuple(domains[i+1:])
        if not count:return
        prefix.append((domain[whole],))


def _product_from_rank(domains,start):
    """Lexical Cartesian suffix by mixed-radix seek, not iterator replay."""
    if not start:
        yield from product(*domains)
        return
    digits=[0]*len(domains);rank=start
    for i in range(len(domains)-1,-1,-1):rank,digits[i]=divmod(rank,len(domains[i]))
    if rank:return
    first=tuple(d[i] for d,i in zip(domains,digits))
    yield first
    for i in range(len(domains)-1,-1,-1):
        if digits[i]+1<len(domains[i]):
            yield from product(*(tuple((v,) for v in first[:i])+(domains[i][digits[i]+1:],)+tuple(domains[i+1:])))


def _projection_coverage(rectangles,indices,start):
    """Exact logical multiplicity before a projected cursor."""
    wanted=set(indices);covered=0
    for rect in rectangles:
        size=prod(len(rect[i]) for i in indices)
        weight=prod(len(d) for i,d in enumerate(rect) if i not in wanted)
        used=min(start,size);covered+=used*weight;start-=used
        if not start:return covered
    if start:raise ValueError('projection cursor outside search')
    return covered


def _weighted_projection(rectangles,indices,*,start=0):
    """Project exact rectangles, optionally seeking directly to a cursor."""
    wanted=set(indices)
    for rect in rectangles:
        selected=tuple(rect[i] for i in indices);size=prod(map(len,selected))
        if start>=size:start-=size;continue
        weight=prod(len(d) for i,d in enumerate(rect) if i not in wanted)
        combo=[None]*len(rect)
        for values in _product_from_rank(selected,start):
            for i,v in zip(indices,values):combo[i]=v
            yield combo,weight
        start=0

def _legacy_intervention_bounds(account,observations,interventions,outcome,max_worlds):
    background=abduce(account,observations,max_worlds=max_worlds)
    if not background.compatible_exogenous and background.complete:
        return OutcomeBounds(account.id,outcome,(),(),0,True,'INCOMPATIBLE')
    acts=_clean_assignment(account,interventions,'intervention')
    from collections import Counter
    counts=Counter()
    project=_projection_plan(account,acts,(outcome,))
    for world in background.compatible_exogenous:
        counts[project(tuple(value for _,value in world))[0]]+=1
    return _bounds(account,outcome,counts,background.complete)


def _bounds(account,outcome,counts,complete):
    values=tuple(sorted(counts))
    return OutcomeBounds(account.id,outcome,values,tuple((v,counts[v]) for v in values),sum(counts.values()),
                         complete,'EXACT_COMPATIBLE_WORLDS' if complete else 'BOUNDED_SEARCH_INCOMPLETE')


@dataclass(frozen=True)
class JointOutcomeBounds:
    account_id: str
    outcomes: tuple
    counts: tuple
    compatible_worlds: int
    worlds_checked: int
    complete: bool
    status: str


@dataclass(frozen=True)
class StructuralSearchProgress:
    account_id: str
    outcomes: tuple
    state: str
    total_worlds: int
    requested_worlds: int
    covered_worlds: int
    projections_required: int
    projections_checked: int
    compatible_so_far: int
    result: JointOutcomeBounds | None


@dataclass(frozen=True)
class ActionScenario:
    label: str
    interventions: tuple
    outcomes: tuple


@dataclass(frozen=True)
class CounterfactualOutcomeBounds:
    account_id: str
    scenarios: tuple
    counts: tuple
    compatible_worlds: int
    worlds_checked: int
    complete: bool
    status: str


@dataclass(frozen=True)
class CounterfactualSearchProgress:
    account_id: str
    scenarios: tuple
    state: str
    total_worlds: int
    requested_worlds: int
    covered_worlds: int
    projections_required: int
    projections_checked: int
    compatible_so_far: int
    result: CounterfactualOutcomeBounds | None


class StructuralProjectionSearch:
    """Exact joint prediction over a selected lexical world prefix.

    Advance counts weighted projection evaluations, not wall time or bytes.
    While UNSEARCHED, covered worlds need not be a contiguous prefix and no
    final outcome bound is issued. A completed requested prefix can still be
    incomplete relative to the entire structural account. Owner-local,
    in-process continuation; no persistence or causal identification grant.
    """
    def __init__(self,account,obs,acts,outcomes,domains,total,checked,*,scenarios=None):
        from collections import Counter
        self._account_id=account.id;self._outcomes=outcomes
        self._obs=tuple(obs.items());self._acts=tuple(acts.items())
        self._total=total;self._checked=checked
        self._factual=_projection_plan(account,{},tuple(obs));self._expected=tuple(obs.values())
        self._scenarios=scenarios
        if scenarios is None:
            self._action=_projection_plan(account,acts,outcomes)
            indices=set(self._factual.input_indices)|set(self._action.input_indices)
        else:
            plans=tuple(_projection_plan(account,dict(spec.interventions),spec.outcomes) for spec in scenarios)
            self._action=lambda combo:tuple(plan(combo) for plan in plans)
            indices=set(self._factual.input_indices)
            for plan in plans:indices.update(plan.input_indices)
        indices=tuple(sorted(indices))
        self._rectangles=tuple(_prefix_rectangles(domains,checked));self._indices=indices
        self._required=sum(prod(len(rect[i]) for i in indices) for rect in self._rectangles)
        self._events=_weighted_projection(self._rectangles,indices)
        self._counts=Counter();self._covered=0;self._done=0;self._compatible=0
        self._state='UNSEARCHED';self._result=None

    def progress(self):
        cls=StructuralSearchProgress if self._scenarios is None else CounterfactualSearchProgress
        descriptor=self._outcomes if self._scenarios is None else self._scenarios
        return cls(self._account_id,descriptor,self._state,
            self._total,self._checked,self._covered,self._required,self._done,
            self._compatible,self._result)

    def advance(self,projection_budget):
        if type(projection_budget) is not int or projection_budget<1:
            raise ValueError('positive projection_budget required')
        if self._state=='FAILED':raise RuntimeError('structural search failed')
        if self._result is not None:return self.progress()
        try:
            for _ in range(min(projection_budget,self._required-self._done)):
                combo,weight=next(self._events)
                self._covered+=weight;self._done+=1
                if self._factual(combo)==self._expected:
                    self._counts[self._action(combo)]+=weight;self._compatible+=weight
            if self._done==self._required:self._finish()
        except BaseException:
            self._state='FAILED';raise
        return self.progress()


    def _finish(self):
        if self._covered!=self._checked:raise RuntimeError('world multiplicity conservation failed')
        complete=self._checked==self._total
        status=('INCOMPATIBLE' if not self._counts else 'EXACT_COMPATIBLE_WORLDS') if complete else 'BOUNDED_SEARCH_INCOMPLETE'
        cls=JointOutcomeBounds if self._scenarios is None else CounterfactualOutcomeBounds
        descriptor=self._outcomes if self._scenarios is None else self._scenarios
        self._result=cls(self._account_id,descriptor,
            tuple(sorted(self._counts.items())),self._compatible,self._checked,complete,status)
        self._state='COMPLETE' if complete else 'COMPLETE_PREFIX'

    def checkpoint(self,key):
        return _checkpoint_structural(self,key)


_STRUCTURAL_CHECKPOINT_SCHEMA='UNIVERSAL_STRUCTURAL_SEARCH@1'


def _structural_source_pin():
    return digest((sha256(Path(__file__).read_bytes()).hexdigest(),
                   sha256(Path(_evidence_module.__file__).read_bytes()).hexdigest()))


_STRUCTURAL_SOURCE_PIN=_structural_source_pin()


def _structural_checkpoint_key(key):
    if type(key) is not bytes or len(key)<32:raise ValueError('owner-held checkpoint key of at least 32 bytes required')
    if _structural_source_pin()!=_STRUCTURAL_SOURCE_PIN:raise ValueError('loaded structural source changed')
    return key


def _checkpoint_number(raw):
    if type(raw) is not str:raise ValueError('invalid checkpoint counter')
    n=int(raw,16)
    if n<0 or hex(n)!=raw:raise ValueError('invalid checkpoint counter')
    return n


def _pack_checkpoint(schema,data,key):
    key=_structural_checkpoint_key(key)
    payload=canonical(dict(data,schema=schema,code=_STRUCTURAL_SOURCE_PIN)).encode('utf-8')
    return hmac_digest(key,payload,'sha256').hex().encode('ascii')+b'\n'+payload


def _unpack_checkpoint(schema,checkpoint,key):
    key=_structural_checkpoint_key(key)
    if type(checkpoint) is not bytes:raise ValueError('checkpoint bytes required')
    tag,sep,payload=checkpoint.partition(b'\n')
    if not sep or not compare_digest(tag,hmac_digest(key,payload,'sha256').hex().encode('ascii')):
        raise ValueError('structural checkpoint authentication failed')
    data=loads(payload)
    if data['schema']!=schema or data['code']!=_STRUCTURAL_SOURCE_PIN:
        raise ValueError('structural checkpoint code or schema changed')
    return data


def _checkpoint_structural(session,key):
    if type(session) is not StructuralProjectionSearch or session._state=='FAILED':
        raise ValueError('continuable structural search required')
    return _pack_checkpoint(_STRUCTURAL_CHECKPOINT_SCHEMA,{
        'account':session._account_id,'obs':session._obs,'acts':session._acts,'outcomes':session._outcomes,
        'scenarios':None if session._scenarios is None else [(s.label,s.interventions,s.outcomes) for s in session._scenarios],
        'checked':hex(session._checked),'total':hex(session._total),'done':hex(session._done),
        'covered':hex(session._covered),'compatible':hex(session._compatible),'state':session._state,
        'counts':[(k,hex(n)) for k,n in sorted(session._counts.items())]},key)


def restore_structural_search(account,checkpoint,key):
    """Authenticated owner-local continuation with zero completed-projection replay."""
    data=_unpack_checkpoint(_STRUCTURAL_CHECKPOINT_SCHEMA,checkpoint,key)
    if type(account) is not StructuralAccount or account.id!=data['account']:
        raise ValueError('structural checkpoint account changed')
    account=structural_account_from_data(account.data(),expected_id=data['account'])
    obs=canonical_assignment(dict(data['obs']));outcomes=tuple(data['outcomes'])
    checked=_checkpoint_number(data['checked']);total=_checkpoint_number(data['total'])
    if not 1<=checked<=total:raise ValueError('invalid checkpoint logical coverage')
    if data['scenarios'] is None:
        session=begin_structural_prediction(account,obs,canonical_assignment(dict(data['acts'])),outcomes,max_worlds=checked)
        groups=(outcomes,)
    else:
        specs=tuple((label,canonical_assignment(dict(acts)),tuple(outs)) for label,acts,outs in data['scenarios'])
        session=begin_counterfactual_prediction(account,obs,specs,max_worlds=checked)
        groups=tuple(spec.outcomes for spec in session._scenarios)
    if session._total!=total or session._checked!=checked:raise ValueError('checkpoint world space changed')
    done=_checkpoint_number(data['done']);covered=_checkpoint_number(data['covered']);compatible=_checkpoint_number(data['compatible'])
    if (done>session._required or covered!=_projection_coverage(session._rectangles,session._indices,done)
            or compatible>covered):raise ValueError('invalid checkpoint projection cursor')
    def key_group(raw,outcomes):
        if type(raw) is not list or len(raw)!=len(outcomes):raise ValueError('invalid checkpoint outcome tuple')
        values=tuple(raw)
        if any(type(v) is not str or v not in account._domain_map[k] for v,k in zip(values,outcomes)):
            raise ValueError('checkpoint outcome outside domain')
        return values
    for raw,count in data['counts']:
        if session._scenarios is None:k=key_group(raw,groups[0])
        else:
            if type(raw) is not list or len(raw)!=len(groups):raise ValueError('invalid checkpoint scenario outcomes')
            k=tuple(key_group(values,outs) for values,outs in zip(raw,groups))
        n=_checkpoint_number(count)
        if not n or k in session._counts:raise ValueError('invalid checkpoint outcome count')
        session._counts[k]=n
    if sum(session._counts.values())!=compatible:raise ValueError('checkpoint compatible multiplicity changed')
    expected_state=('COMPLETE' if checked==total else 'COMPLETE_PREFIX') if done==session._required else 'UNSEARCHED'
    if data['state']!=expected_state:raise ValueError('invalid checkpoint search state')
    session._done=done;session._covered=covered;session._compatible=compatible
    session._events=_weighted_projection(session._rectangles,session._indices,start=done)
    if done==session._required:session._finish()
    return session


def _validate_outcomes(account,outcomes):
    if (type(outcomes) is not tuple or not outcomes or any(type(v) is not str for v in outcomes)
            or len(set(outcomes))!=len(outcomes) or any(v not in account._domain_map for v in outcomes)):
        raise ValueError('unique declared outcome variables required')


def begin_structural_prediction(account,observations,interventions,outcomes,*,max_worlds=None):
    """Begin joint prediction; an omitted logical limit selects the full space.

    Call advance with explicit projection work budgets. Every listed outcome
    is evaluated in the same abduced world, conserving joint dependence.
    """
    if type(account) is not StructuralAccount:raise ValueError('StructuralAccount required')
    _validate_outcomes(account,outcomes)
    if max_worlds is not None and (type(max_worlds) is not int or max_worlds<1):
        raise ValueError('positive max_worlds required')
    obs=_clean_assignment(account,observations,'observation')
    acts=_clean_assignment(account,interventions,'intervention')
    domains=tuple(account._domain_map[v] for v in account._exogenous)
    total=prod(len(d) for d in domains)
    checked=total if max_worlds is None else min(total,max_worlds)
    return StructuralProjectionSearch(account,obs,acts,outcomes,domains,total,checked)


def begin_counterfactual_prediction(account,observations,scenarios,*,max_worlds=None):
    """Compare named alternatives within each same compatible exogenous world.

    Each input is (label, intervention mapping, ordered outcome tuple). Output
    count keys are tuples of scenario outcome tuples in the supplied order.
    The factual observations are checked once per weighted projection; no
    independent re-abduction or reconstruction from marginal predictions.
    """
    if type(account) is not StructuralAccount:raise ValueError('StructuralAccount required')
    if type(scenarios) is not tuple or not scenarios:raise ValueError('nonempty scenario tuple required')
    if max_worlds is not None and (type(max_worlds) is not int or max_worlds<1):
        raise ValueError('positive max_worlds required')
    obs=_clean_assignment(account,observations,'observation')
    labels=set();specs=[]
    for row in scenarios:
        if type(row) is not tuple or len(row)!=3:raise ValueError('scenario triple required')
        label,interventions,outcomes=row
        if type(label) is not str or not label.strip() or label in labels:
            raise ValueError('unique nonempty scenario label required')
        _validate_outcomes(account,outcomes)
        acts=_clean_assignment(account,interventions,'intervention')
        specs.append(ActionScenario(label,tuple(acts.items()),outcomes));labels.add(label)
    domains=tuple(account._domain_map[v] for v in account._exogenous)
    total=prod(len(d) for d in domains)
    checked=total if max_worlds is None else min(total,max_worlds)
    return StructuralProjectionSearch(account,obs,{},(),domains,total,checked,scenarios=tuple(specs))


@dataclass(frozen=True)
class RivalScopeIssue:
    coordinate: str
    variable: str
    value_json: str | None
    reason: str


@dataclass(frozen=True)
class RivalAccountResult:
    account_id: str
    state: str
    scope_issues: tuple
    progress: CounterfactualSearchProgress | None


@dataclass(frozen=True)
class SupportDifference:
    status: str
    shared: tuple
    left_only: tuple
    right_only: tuple


@dataclass(frozen=True)
class RivalDiscrimination:
    left_account_id: str
    right_account_id: str
    status: str
    joint: SupportDifference | None
    scenarios: tuple


def _support_difference(left,right):
    shared=left & right
    status=('SAME_SUPPORT' if left==right else
            'DIFFERENT_OVERLAPPING_SUPPORT' if shared else 'DISJOINT_SUPPORT')
    return SupportDifference(status,tuple(sorted(shared)),tuple(sorted(left-right)),tuple(sorted(right-left)))


def _compare_rivals(left,right):
    def result(status,joint=None,scenarios=()):
        return RivalDiscrimination(left.account_id,right.account_id,status,joint,scenarios)
    if left.scope_issues or right.scope_issues:return result('SCOPE_MISMATCH')
    l,r=left.progress.result,right.progress.result
    if l is None or r is None:return result('UNSEARCHED')
    if not l.complete or not r.complete:return result('BOUNDED_INCOMPLETE')
    if not l.compatible_worlds or not r.compatible_worlds:
        return result('BOTH_INCOMPATIBLE' if not l.compatible_worlds and not r.compatible_worlds else
                      'LEFT_INCOMPATIBLE' if not l.compatible_worlds else 'RIGHT_INCOMPATIBLE')
    ls={k for k,_ in l.counts};rs={k for k,_ in r.counts}
    joint=_support_difference(ls,rs)
    scenarios=tuple((spec.label,_support_difference({k[i] for k in ls},{k[i] for k in rs}))
                    for i,spec in enumerate(l.scenarios))
    # Joint cross-action differences are not themselves single-action tests.
    return result('ORDER_COMPATIBLE',joint,scenarios)


@dataclass(frozen=True)
class RivalSearchProgress:
    state: str
    accounts: tuple
    projections_checked: int
    projections_required: int


class RivalPredictionSearch:
    """Coordinate explicit rival accounts using the shared structural runtime.

    Same named coordinates must be an explicit caller-qualified comparison;
    name equality alone is not source/ontology alignment. No ranking from
    world counts: each account has its own logical world space. Differences
    compare support only, and are issued only for two complete accounts.
    Owner-local scheduling; a projection budget is not a time/byte budget.
    """
    def __init__(self,entries,quantum,obs,specs,max_worlds):
        from collections import deque
        self._entries=entries;self._quantum=quantum
        self._obs=tuple(obs.items());self._specs=specs;self._max_worlds=max_worlds
        self._pending=deque(i for i,(_,_,session) in enumerate(entries) if session is not None)
        self._failed=False

    def progress(self):
        accounts=[];checked=required=0
        for identity,issues,session in self._entries:
            if issues:accounts.append(RivalAccountResult(identity,'SCOPE_MISMATCH',issues,None));continue
            p=session.progress();checked+=p.projections_checked;required+=p.projections_required
            accounts.append(RivalAccountResult(identity,p.state,(),p))
        if self._failed:state='FAILED'
        elif self._pending:state='UNSEARCHED'
        elif any(a.state=='SCOPE_MISMATCH' for a in accounts):state='COMPLETE_WITH_SCOPE_MISMATCH'
        elif any(a.state=='COMPLETE_PREFIX' for a in accounts):state='COMPLETE_PREFIX'
        else:state='COMPLETE'
        return RivalSearchProgress(state,tuple(accounts),checked,required)

    def advance(self,projection_budget):
        if type(projection_budget) is not int or projection_budget<1:
            raise ValueError('positive projection_budget required')
        if self._failed:raise RuntimeError('rival search failed')
        try:
            while projection_budget and self._pending:
                i=self._pending.popleft();session=self._entries[i][2];before=session.progress()
                allowance=min(projection_budget,self._quantum,before.projections_required-before.projections_checked)
                after=session.advance(allowance)
                used=after.projections_checked-before.projections_checked
                if not 0<used<=allowance:raise RuntimeError('rival work conservation failed')
                projection_budget-=used
                if after.result is None:self._pending.append(i)
        except BaseException:
            self._failed=True;raise
        return self.progress()

    def checkpoint(self,key):
        return _checkpoint_rival(self,key)

    def comparisons(self):
        from itertools import combinations
        if self._failed:raise RuntimeError('rival search failed')
        return tuple(_compare_rivals(l,r) for l,r in combinations(self.progress().accounts,2))


def begin_rival_prediction(accounts,observations,scenarios,*,max_worlds=None,quantum=256):
    """Begin support discrimination under explicit common named coordinates.

    An account that cannot express a coordinate or supplied value receives a
    scope mismatch, not an empirical contradiction. The comparison does not
    infer cross-account semantics, likelihoods or valid real interventions.
    """
    if (type(accounts) is not tuple or len(accounts)<2 or any(type(a) is not StructuralAccount for a in accounts)
            or len({a.id for a in accounts})!=len(accounts)):
        raise ValueError('at least two distinct structural accounts required')
    if type(observations) is not dict or any(type(v) is not str or not v for v in observations):
        raise ValueError('native named observation mapping required')
    if max_worlds is not None and (type(max_worlds) is not int or max_worlds<1):
        raise ValueError('positive max_worlds required')
    if type(quantum) is not int or quantum<1:raise ValueError('positive quantum required')
    if type(scenarios) is not tuple or not scenarios:raise ValueError('nonempty scenario tuple required')
    obs={v:_val(value) for v,value in sorted(observations.items())}
    labels=set();specs=[]
    for row in scenarios:
        if type(row) is not tuple or len(row)!=3:raise ValueError('scenario triple required')
        label,acts,outcomes=row
        if type(label) is not str or not label.strip() or label in labels:
            raise ValueError('unique nonempty scenario label required')
        if type(acts) is not dict or any(type(v) is not str or not v for v in acts):
            raise ValueError('native named intervention mapping required')
        if (type(outcomes) is not tuple or not outcomes or any(type(v) is not str or not v for v in outcomes)
                or len(set(outcomes))!=len(outcomes)):
            raise ValueError('unique outcome variables required')
        specs.append(ActionScenario(label,tuple((v,_val(value)) for v,value in sorted(acts.items())),outcomes))
        labels.add(label)
    specs=tuple(specs);entries=[]
    for a in accounts:
        issues=[]
        def check(coordinate,var,val=None):
            if var not in a._domain_map:issues.append(RivalScopeIssue(coordinate,var,val,'UNDECLARED_VARIABLE'))
            elif val is not None and val not in a._domain_map[var]:
                issues.append(RivalScopeIssue(coordinate,var,val,'VALUE_OUTSIDE_DOMAIN'))
        for v,value in obs.items():check('observation',v,value)
        for spec in specs:
            for v,value in spec.interventions:check(spec.label+':intervention',v,value)
            for v in spec.outcomes:check(spec.label+':outcome',v)
        if issues:entries.append((a.id,tuple(issues),None));continue
        domains=tuple(a._domain_map[v] for v in a._exogenous);total=prod(len(d) for d in domains)
        checked=total if max_worlds is None else min(total,max_worlds)
        session=StructuralProjectionSearch(a,obs,{},(),domains,total,checked,scenarios=specs)
        entries.append((a.id,(),session))
    return RivalPredictionSearch(tuple(entries),quantum,obs,specs,max_worlds)


_RIVAL_CHECKPOINT_SCHEMA='UNIVERSAL_RIVAL_SEARCH@1'


def _scope_rows(issues):
    return tuple((i.coordinate,i.variable,i.value_json,i.reason) for i in issues)


def _checkpoint_rival(search,key):
    if type(search) is not RivalPredictionSearch or search._failed:
        raise ValueError('continuable rival search required')
    return _pack_checkpoint(_RIVAL_CHECKPOINT_SCHEMA,{
        'obs':search._obs,'scenarios':[(s.label,s.interventions,s.outcomes) for s in search._specs],
        'max_worlds':None if search._max_worlds is None else hex(search._max_worlds),
        'quantum':hex(search._quantum),'pending':list(search._pending),
        'entries':[(aid,_scope_rows(issues),None if session is None else session.checkpoint(key).hex())
                   for aid,issues,session in search._entries]},key)


def restore_rival_search(accounts,checkpoint,key):
    from collections import deque
    data=_unpack_checkpoint(_RIVAL_CHECKPOINT_SCHEMA,checkpoint,key)
    if (type(accounts) is not tuple or any(type(a) is not StructuralAccount for a in accounts)
            or tuple(a.id for a in accounts)!=tuple(row[0] for row in data['entries'])):
        raise ValueError('rival checkpoint account sequence changed')
    accounts=tuple(structural_account_from_data(a.data(),expected_id=a.id) for a in accounts)
    scenarios=tuple((label,canonical_assignment(dict(acts)),tuple(outs)) for label,acts,outs in data['scenarios'])
    limit=None if data['max_worlds'] is None else _checkpoint_number(data['max_worlds'])
    search=begin_rival_prediction(accounts,canonical_assignment(dict(data['obs'])),scenarios,
        max_worlds=limit,quantum=_checkpoint_number(data['quantum']))
    entries=[]
    for a,expected,stored in zip(accounts,search._entries,data['entries']):
        identity,issues,session=expected;_,old_issues,raw=stored
        if canonical(_scope_rows(issues))!=canonical(old_issues) or (session is None)!=(raw is None):
            raise ValueError('rival checkpoint scope changed')
        if session is not None:
            restored=restore_structural_search(a,bytes.fromhex(raw),key)
            if (restored._obs!=session._obs or restored._acts!=session._acts or
                    restored._outcomes!=session._outcomes or restored._scenarios!=session._scenarios or
                    restored._checked!=session._checked or restored._total!=session._total):
                raise ValueError('rival checkpoint investigation changed')
            session=restored
        entries.append((identity,issues,session))
    pending=data['pending'];unfinished={i for i,(_,_,s) in enumerate(entries) if s is not None and s.progress().result is None}
    if (type(pending) is not list or any(type(i) is not int for i in pending)
            or len(set(pending))!=len(pending) or set(pending)!=unfinished):
        raise ValueError('invalid rival checkpoint scheduler cursor')
    search._entries=tuple(entries);search._pending=deque(pending)
    return search


def intervention_bounds(account, observations, interventions, outcome, *, max_worlds=4096):
    if type(account) is not StructuralAccount:
        raise ValueError('StructuralAccount required')
    if outcome not in account._domain_map:
        raise ValueError('outcome variable must be declared')
    # Preserve the incumbent public validation/error sequence for unfamiliar
    # mappings or invalid actions (a complete contradiction needs no action).
    if type(observations) is not dict or type(interventions) is not dict:
        return _legacy_intervention_bounds(account,observations,interventions,outcome,max_worlds)
    if type(max_worlds) is not int or max_worlds < 1:
        raise ValueError('bounded max_worlds required')
    obs=_clean_assignment(account,observations,'observation')
    domains=tuple(account._domain_map[v] for v in account._exogenous)
    total=prod(len(d) for d in domains)
    try:acts=_clean_assignment(account,interventions,'intervention')
    except (ValueError,TypeError):
        return _legacy_intervention_bounds(account,observations,interventions,outcome,max_worlds)
    session=StructuralProjectionSearch(account,obs,acts,(outcome,),domains,total,min(total,max_worlds))
    joint=session.advance(session.progress().projections_required).result
    counts=tuple((values[0],n) for values,n in joint.counts)
    return OutcomeBounds(account.id,outcome,tuple(v for v,_ in counts),counts,
                         joint.compatible_worlds,joint.complete,joint.status)


@dataclass(frozen=True)
class StructuralEvidenceBinding:
    """An explicit structural variable to exact retained observation coordinate."""
    variable: str
    entity: Entity
    predicate: str
    at: str | None = None
    context: tuple = ()
    unit: str = ''
    modes: tuple = MODES

    def __post_init__(self):
        if any(type(v) is not str or not v.strip() for v in (self.variable,self.predicate)):
            raise ValueError('nonempty structural variable and predicate required')
        if type(self.entity) is not Entity:raise ValueError('typed entity required')
        if self.at is not None and (type(self.at) is not str or not self.at.strip()):
            raise ValueError('exact time coordinate required')
        if type(self.unit) is not str:raise ValueError('exact unit text required')
        if type(self.context) is not tuple:raise ValueError('immutable exact context required')
        rows=[]
        for pair in self.context:
            if type(pair) is not tuple or len(pair)!=2 or type(pair[0]) is not str or not pair[0].strip():
                raise ValueError('named canonical context pair required')
            rows.append((pair[0],CanonicalValue(pair[1]).text))
        if len({k for k,_ in rows})!=len(rows):raise ValueError('duplicate context coordinate')
        object.__setattr__(self,'context',tuple(sorted(rows)))
        if (type(self.modes) is not tuple or not self.modes or any(type(m) is not str or m not in MODES for m in self.modes)
                or len(set(self.modes))!=len(self.modes)):
            raise ValueError('unique selected evidence modes required')
        object.__setattr__(self,'modes',tuple(sorted(self.modes)))

    def coordinate(self):
        return (self.entity,self.predicate,self.at,self.context,self.unit)


@dataclass(frozen=True)
class StructuralEvidenceResolution:
    binding: StructuralEvidenceBinding
    state: str
    asserted_values: tuple
    retained_records: tuple
    excluded_mode_records: tuple


@dataclass(frozen=True)
class StructuralEvidenceProjection:
    snapshot_digest: str
    resolutions: tuple
    observations: tuple
    state: str

    def assignment(self):
        if self.state=='HELD_EVIDENCE':raise ValueError('unresolved structural evidence')
        return canonical_assignment(dict(self.observations))


def project_structural_evidence(fabric,bindings):
    """Resolve exact observation coordinates and retain all matching evidence.

    None time means the exact timeless coordinate, not a wildcard. Full
    context and unit equality are required. No implicit conversions, source
    ranking, negative-observation translation or ontology correspondence.
    Missing/unknown/unobserved remain distinct; they can leave a variable
    unconstrained. Conflicting assertions or retained denials block this
    positive-assignment route pending an explicit resolution policy.
    """
    return project_structural_evidence_groups(fabric,(bindings,))[0]


def project_structural_evidence_groups(fabric,groups):
    """Resolve independent binding scopes in one validated snapshot pass."""
    if type(fabric) is not EvidenceFabric:raise ValueError('EvidenceFabric required')
    if type(groups) is not tuple or not groups:raise ValueError('nonempty tuple of binding groups required')
    for bindings in groups:
        if (type(bindings) is not tuple or not bindings or any(type(b) is not StructuralEvidenceBinding for b in bindings)
                or len({b.variable for b in bindings})!=len(bindings)):
            raise ValueError('unique typed structural evidence bindings required')
    # Use the incumbent constructor and verify the actual active/index custody.
    history,active,revoked,index=fabric.history,fabric.active,fabric.revoked,fabric._by_id
    if (type(history) is not tuple or type(active) is not tuple or type(revoked) is not frozenset or type(index) is not dict):
        raise ValueError('changed retained fabric representation')
    stable=EvidenceFabric(history,active,revoked)
    def same():
        return (fabric.history is history and fabric.active is active and fabric.revoked is revoked
                and fabric._by_id is index and stable.active==active and len(index)==len(history)
                and all(index.get(b.id) is b for b in history))
    if not same():raise ValueError('changed retained fabric history or active index')
    wanted={b.coordinate():[] for bindings in groups for b in bindings}
    for bid in stable.active:
        for o in stable._by_id[bid].observations:
            coordinate=(o.subject,o.predicate,o.at,o.context,o.unit)
            if coordinate in wanted:wanted[coordinate].append((bid,o))
    snapshot=stable.snapshot_digest
    result=tuple(_resolve_structural_bindings(snapshot,bindings,wanted) for bindings in groups)
    if not same() or fabric.snapshot_digest!=snapshot:raise ValueError('fabric changed during structural projection')
    return result


def _resolve_structural_bindings(snapshot,bindings,wanted):
    resolutions=[];assignment=[];held=False;unbound=False
    for b in bindings:
        records=tuple((bid,o) for bid,o in wanted[b.coordinate()] if o.mode in b.modes)
        excluded=tuple((bid,o) for bid,o in wanted[b.coordinate()] if o.mode not in b.modes)
        values=tuple(sorted({o.value_json for _,o in records if o.status=='ASSERTED'}))
        statuses={o.status for _,o in records}
        if len(values)>1:state='CONFLICT';held=True
        elif 'DENIED' in statuses:state='DENIAL_REQUIRES_RESOLUTION';held=True
        elif values:state='ASSERTED';assignment.append((b.variable,values[0]))
        else:
            unbound=True
            state=('MISSING_AND_UNKNOWN' if statuses=={'MISSING','UNKNOWN'} else
                   'MISSING' if 'MISSING' in statuses else 'UNKNOWN' if 'UNKNOWN' in statuses else 'UNOBSERVED')
        resolutions.append(StructuralEvidenceResolution(b,state,values,records,excluded))
    return StructuralEvidenceProjection(snapshot,tuple(resolutions),tuple(sorted(assignment)),
        'HELD_EVIDENCE' if held else 'PARTIAL_BACKGROUND' if unbound else 'ASSERTED_BACKGROUND')


@dataclass(frozen=True)
class EvidenceRivalInvestigation:
    evidence: StructuralEvidenceProjection
    search: RivalPredictionSearch | None


def begin_evidence_rival_prediction(accounts,fabric,bindings,scenarios,*,max_worlds=None,quantum=256):
    projection=project_structural_evidence(fabric,bindings)
    if projection.state=='HELD_EVIDENCE':return EvidenceRivalInvestigation(projection,None)
    search=begin_rival_prediction(accounts,projection.assignment(),scenarios,max_worlds=max_worlds,quantum=quantum)
    return EvidenceRivalInvestigation(projection,search)


@dataclass(frozen=True)
class EvidenceStructuralInvestigation:
    evidence: StructuralEvidenceProjection
    search: StructuralProjectionSearch | None


def begin_evidence_counterfactual_prediction(account,fabric,bindings,scenarios,*,max_worlds=None):
    projection=project_structural_evidence(fabric,bindings)
    if projection.state=='HELD_EVIDENCE':return EvidenceStructuralInvestigation(projection,None)
    search=begin_counterfactual_prediction(account,projection.assignment(),scenarios,max_worlds=max_worlds)
    return EvidenceStructuralInvestigation(projection,search)


_EVIDENCE_STRUCTURAL_CHECKPOINT_SCHEMA='UNIVERSAL_EVIDENCE_STRUCTURAL_SEARCH@1'


def _binding_data(b):
    return (b.variable,b.entity.data(),b.predicate,b.at,b.context,b.unit,b.modes)


def _projection_digest(projection):
    return digest({'snapshot':projection.snapshot_digest,'observations':projection.observations,
        'state':projection.state,'resolutions':[
            (_binding_data(r.binding),r.state,r.asserted_values,
             [(bid,o.identity()) for bid,o in r.retained_records],
             [(bid,o.identity()) for bid,o in r.excluded_mode_records]) for r in projection.resolutions]})


def checkpoint_evidence_investigation(investigation,key):
    if type(investigation) is EvidenceStructuralInvestigation:kind='STRUCTURAL'
    elif type(investigation) is EvidenceRivalInvestigation:kind='RIVAL'
    else:raise ValueError('evidence-bound investigation required')
    projection=investigation.evidence;search=investigation.search
    if (search is None)!=(projection.state=='HELD_EVIDENCE'):
        raise ValueError('evidence investigation state mismatch')
    if search is not None and search._obs!=projection.observations:
        raise ValueError('evidence investigation assignment changed')
    return _pack_checkpoint(_EVIDENCE_STRUCTURAL_CHECKPOINT_SCHEMA,{
        'kind':kind,'snapshot':projection.snapshot_digest,'projection':_projection_digest(projection),
        'bindings':[_binding_data(r.binding) for r in projection.resolutions],
        'search':None if search is None else search.checkpoint(key).hex()},key)


def restore_evidence_investigation(fabric,accounts,checkpoint,key):
    """Reopen against the exact retained snapshot, never the latest substitute."""
    data=_unpack_checkpoint(_EVIDENCE_STRUCTURAL_CHECKPOINT_SCHEMA,checkpoint,key)
    if type(fabric) is not EvidenceFabric or fabric.snapshot_digest!=data['snapshot']:
        raise ValueError('structural checkpoint evidence snapshot changed')
    bindings=tuple(StructuralEvidenceBinding(v,Entity(**entity),p,at,tuple(tuple(row) for row in context),unit,tuple(modes))
                   for v,entity,p,at,context,unit,modes in data['bindings'])
    projection=project_structural_evidence(fabric,bindings)
    if _projection_digest(projection)!=data['projection']:
        raise ValueError('structural checkpoint evidence projection changed')
    kind=data['kind'];raw=data['search']
    if kind not in ('STRUCTURAL','RIVAL') or (raw is None)!=(projection.state=='HELD_EVIDENCE'):
        raise ValueError('evidence checkpoint investigation state changed')
    if raw is None:search=None
    elif kind=='STRUCTURAL':search=restore_structural_search(accounts,bytes.fromhex(raw),key)
    else:search=restore_rival_search(accounts,bytes.fromhex(raw),key)
    if search is not None and search._obs!=projection.observations:
        raise ValueError('structural checkpoint evidence assignment changed')
    cls=EvidenceStructuralInvestigation if kind=='STRUCTURAL' else EvidenceRivalInvestigation
    return cls(projection,search)


def entity_observations(fabric, entity, *, at=None, context=None):
    if type(fabric) is not EvidenceFabric or type(entity) is not Entity:
        raise ValueError('EvidenceFabric and Entity required')
    at_text = None if at is None else (at if type(at) is str else canonical(at))
    wanted = {k: canonical(v) for k, v in (context or {}).items()}
    out = {}
    coordinates = {}
    for o in fabric.query(subject=entity, status='ASSERTED'):
        if at_text is not None and o.at != at_text:
            continue
        if wanted and any(dict(o.context).get(k) != v for k, v in wanted.items()):
            continue
        coordinate=(o.at,o.context,o.unit)
        if o.predicate in coordinates and coordinates[o.predicate]!=coordinate:
            raise ValueError('ambiguous retained observation coordinates for variable: ' + o.predicate)
        if o.predicate in out and out[o.predicate] != o.value_json:
            raise ValueError('conflicting retained observations for variable: ' + o.predicate)
        coordinates[o.predicate]=coordinate
        out[o.predicate] = o.value_json
    return out


def account_from_observations(account, fabric, entity, *, at=None, context=None):
    return abduce(account, canonical_assignment(entity_observations(fabric, entity, at=at, context=context)))


_ALIGNED_SCHEMA='UNIVERSAL_ALIGNED_STRUCTURAL_SEARCH@1'


@dataclass(frozen=True)
class AlignedEvidenceInvestigation:
    alignment: object
    evidence: StructuralEvidenceProjection
    kind: str
    state: str
    held_acknowledgement: tuple | None
    investigation: object | None


def alignment_audit_digest(alignment):
    return digest({'source':alignment.source_snapshot_digest,'routes':alignment.route_ids,
        'target':alignment.fabric.snapshot_digest,'accepted':alignment.accepted,
        'held':[(h.source_bundle_id,h.observation.identity(),h.reasons) for h in alignment.held],
        'lineage':[(r.source_bundle_id,r.source_observation.identity(),r.target_bundle_id,r.target_observation.identity(),r.route_id)
                   for r in alignment.lineage]})


def _aligned_inputs(fabric,routes,bindings,ack):
    from UNIVERSAL_ALIGNMENT import align_fabric_qualified
    alignment=align_fabric_qualified(fabric,routes)
    audit=alignment_audit_digest(alignment)
    if ack is not None:
        if (type(ack) is not tuple or len(ack)!=2 or ack[0]!=audit or type(ack[1]) is not str or not ack[1].strip() or not alignment.held):
            raise ValueError('explicit current held-audit acknowledgement and reason required')
    projection=project_structural_evidence(alignment.fabric,bindings)
    state=('HELD_ALIGNMENT' if alignment.held and ack is None else
           'HELD_EVIDENCE' if projection.state=='HELD_EVIDENCE' else
           'SEARCH_WITH_EXCLUDED_ALIGNMENT' if alignment.held else 'SEARCH')
    return alignment,projection,state


def begin_aligned_evidence_prediction(accounts,fabric,routes,bindings,scenarios,*,kind='RIVAL',held_acknowledgement=None,max_worlds=None,quantum=256):
    """Keep original and transformed evidence, with explicit held-audit disposition.

    Acknowledgement authorizes exclusion for this calculation only; it does
    not resolve held facts, certify correspondence, or establish completeness.
    Structural conflict or denial remains a separate blocking condition.
    """
    if kind not in ('RIVAL','STRUCTURAL'):raise ValueError('unknown aligned investigation kind')
    alignment,projection,state=_aligned_inputs(fabric,routes,bindings,held_acknowledgement)
    nested=None
    if state in ('SEARCH','SEARCH_WITH_EXCLUDED_ALIGNMENT'):
        if kind=='RIVAL':nested=EvidenceRivalInvestigation(projection,begin_rival_prediction(accounts,projection.assignment(),scenarios,max_worlds=max_worlds,quantum=quantum))
        else:nested=EvidenceStructuralInvestigation(projection,begin_counterfactual_prediction(accounts,projection.assignment(),scenarios,max_worlds=max_worlds))
    return AlignedEvidenceInvestigation(alignment,projection,kind,state,held_acknowledgement,nested)


def _alignment_source_pin():
    import UNIVERSAL_ALIGNMENT as alignment
    return sha256(Path(alignment.__file__).read_bytes()).hexdigest()


def checkpoint_aligned_evidence_investigation(investigation,key):
    if type(investigation) is not AlignedEvidenceInvestigation:raise ValueError('aligned investigation required')
    nested=investigation.investigation
    if (nested is None)!=(investigation.state in ('HELD_ALIGNMENT','HELD_EVIDENCE')):
        raise ValueError('aligned investigation state mismatch')
    if nested is not None and nested.evidence!=investigation.evidence:raise ValueError('aligned investigation projection changed')
    return _pack_checkpoint(_ALIGNED_SCHEMA,{'alignment_code':_alignment_source_pin(),
        'audit':alignment_audit_digest(investigation.alignment),'projection':_projection_digest(investigation.evidence),
        'bindings':[_binding_data(r.binding) for r in investigation.evidence.resolutions],
        'kind':investigation.kind,'state':investigation.state,'ack':investigation.held_acknowledgement,
        'nested':None if nested is None else checkpoint_evidence_investigation(nested,key).hex()},key)


def restore_aligned_evidence_investigation(fabric,routes,accounts,checkpoint,key):
    data=_unpack_checkpoint(_ALIGNED_SCHEMA,checkpoint,key)
    if data['alignment_code']!=_alignment_source_pin():raise ValueError('alignment source changed')
    bindings=tuple(StructuralEvidenceBinding(v,Entity(**entity),p,at,tuple(tuple(row) for row in context),unit,tuple(modes))
                   for v,entity,p,at,context,unit,modes in data['bindings'])
    ack=None if data['ack'] is None else tuple(data['ack'])
    alignment,projection,state=_aligned_inputs(fabric,routes,bindings,ack)
    if (alignment_audit_digest(alignment)!=data['audit'] or _projection_digest(projection)!=data['projection'] or state!=data['state']):
        raise ValueError('aligned investigation evidence or disposition changed')
    kind=data['kind'];raw=data['nested']
    if kind not in ('STRUCTURAL','RIVAL') or (raw is None)!=(state in ('HELD_ALIGNMENT','HELD_EVIDENCE')):
        raise ValueError('aligned investigation kind or state changed')
    nested=None if raw is None else restore_evidence_investigation(alignment.fabric,accounts,bytes.fromhex(raw),key)
    if nested is not None:
        expected=EvidenceRivalInvestigation if kind=='RIVAL' else EvidenceStructuralInvestigation
        if type(nested) is not expected or nested.evidence!=projection:raise ValueError('aligned nested investigation changed')
    return AlignedEvidenceInvestigation(alignment,projection,kind,state,ack,nested)


@dataclass(frozen=True)
class TemporalCoordinate:
    stage: str
    variable: str

    def __post_init__(self):
        if any(type(v) is not str or not v.strip() for v in (self.stage,self.variable)):
            raise ValueError('named temporal coordinate required')

    @property
    def name(self):return canonical([self.stage,self.variable])


@dataclass(frozen=True)
class TemporalStage:
    label: str
    account: StructuralAccount

    def __post_init__(self):
        if type(self.label) is not str or not self.label.strip() or type(self.account) is not StructuralAccount:
            raise ValueError('named typed temporal stage required')


@dataclass(frozen=True)
class TemporalTransition:
    target: TemporalCoordinate
    parents: tuple
    table: tuple
    id: str = field(init=False)

    def __post_init__(self):
        if type(self.target) is not TemporalCoordinate or type(self.parents) is not tuple or not self.parents or any(type(p) is not TemporalCoordinate for p in self.parents):
            raise ValueError('typed temporal target and nonempty parent tuple required')
        eq=Equation(self.target.name,tuple(p.name for p in self.parents),self.table)
        object.__setattr__(self,'table',eq.table)
        object.__setattr__(self,'id',digest(eq.data()))

    def equation(self):
        return Equation(self.target.name,tuple(p.name for p in self.parents),tuple((tuple(CanonicalValue(v) for v in inputs),CanonicalValue(out)) for inputs,out in self.table))


@dataclass(frozen=True)
class TemporalComposition:
    stages: tuple
    transitions: tuple
    account: StructuralAccount

    @property
    def id(self):return self.account.id

    def name(self,coordinate):
        if type(coordinate) is not TemporalCoordinate or coordinate.name not in self.account._domain_map:
            raise ValueError('unknown temporal coordinate')
        return coordinate.name

    def binding(self,coordinate,entity,predicate,*,at,context=(),unit='',modes=MODES):
        return StructuralEvidenceBinding(self.name(coordinate),entity,predicate,at,context,unit,modes)


def compose_temporal_account(name,stages,transitions=()):
    """Compose explicit ordered local mechanisms with earlier-to-later bridges.

    Local exogenous variables remain independent logical roots unless a bridge
    explicitly replaces one. Stage order is supplied, never inferred from
    strings or evidence time. No stationarity or causal identification assumed.
    """
    if type(stages) is not tuple or not stages or any(type(s) is not TemporalStage for s in stages):raise ValueError('nonempty typed stage tuple required')
    if type(transitions) is not tuple or any(type(t) is not TemporalTransition for t in transitions):raise ValueError('typed transition tuple required')
    index={s.label:i for i,s in enumerate(stages)}
    if len(index)!=len(stages):raise ValueError('unique stage labels required')
    domains=[];equations=[];local={}
    for s in stages:
        for v,values in s.account.domains:
            c=TemporalCoordinate(s.label,v);local[c]=s.account;domains.append((c.name,tuple(CanonicalValue(x) for x in values)))
        for e in s.account.equations:
            equations.append(Equation(TemporalCoordinate(s.label,e.target).name,tuple(TemporalCoordinate(s.label,p).name for p in e.parents),
                                      tuple((tuple(CanonicalValue(x) for x in inputs),CanonicalValue(out)) for inputs,out in e.table)))
    targets=set()
    for t in transitions:
        if t.target not in local or t.target.variable not in local[t.target]._exogenous or t.target in targets:
            raise ValueError('unique known locally exogenous transition target required')
        if any(p not in local or index[p.stage]>=index[t.target.stage] for p in t.parents):
            raise ValueError('transition parents must belong to earlier stages')
        targets.add(t.target);equations.append(t.equation())
    description=canonical({'stages':[(s.label,s.account.id) for s in stages],'transitions':sorted(t.id for t in transitions)})
    account=StructuralAccount(name,tuple(domains),tuple(equations),description)
    return TemporalComposition(stages,transitions,account)


def _temporal_assignment(mapping):
    if not hasattr(mapping,'items') or any(type(c) is not TemporalCoordinate for c in mapping):raise ValueError('temporal assignment required')
    return {c.name:v for c,v in mapping.items()}


def _temporal_scenarios(scenarios):
    if type(scenarios) is not tuple:raise ValueError('temporal scenario tuple required')
    rows=[]
    for label,acts,outcomes in scenarios:
        if type(outcomes) is not tuple or any(type(c) is not TemporalCoordinate for c in outcomes):raise ValueError('temporal outcomes required')
        rows.append((label,_temporal_assignment(acts),tuple(c.name for c in outcomes)))
    return tuple(rows)


def begin_temporal_prediction(composition,observations,scenarios,*,max_worlds=None):
    if type(composition) is not TemporalComposition:raise ValueError('temporal composition required')
    return begin_counterfactual_prediction(composition.account,_temporal_assignment(observations),_temporal_scenarios(scenarios),max_worlds=max_worlds)


def begin_temporal_rival_prediction(compositions,observations,scenarios,*,max_worlds=None,quantum=256):
    if type(compositions) is not tuple or any(type(c) is not TemporalComposition for c in compositions):raise ValueError('temporal composition tuple required')
    return begin_rival_prediction(tuple(c.account for c in compositions),_temporal_assignment(observations),_temporal_scenarios(scenarios),max_worlds=max_worlds,quantum=quantum)


@dataclass(frozen=True)
class MechanismCase:
    label: str
    observations: tuple
    evidence_snapshot: str | None = None
    evidence_projection: str | None = None
    interventions: tuple = ()
    paired_regimes: tuple = ()
    id: str = field(init=False)

    def __post_init__(self):
        if type(self.label) is not str or not self.label.strip() or type(self.observations) is not tuple or type(self.interventions) is not tuple:
            raise ValueError('named mechanism case and immutable observations required')
        values={}
        for pair in self.observations:
            if type(pair) is not tuple or len(pair)!=2 or type(pair[0]) is not str or not pair[0].strip() or pair[0] in values:
                raise ValueError('unique named case observation required')
            values[pair[0]]=CanonicalValue(_val(pair[1])).text
        if (self.evidence_snapshot is None)!=(self.evidence_projection is None):raise ValueError('incomplete evidence case pin')
        if self.evidence_snapshot is not None and any(type(v) is not str or len(v)!=64 or any(c not in '0123456789abcdef' for c in v) for v in (self.evidence_snapshot,self.evidence_projection)):
            raise ValueError('invalid evidence case pin')
        acts={}
        for pair in self.interventions:
            if type(pair) is not tuple or len(pair)!=2 or type(pair[0]) is not str or not pair[0].strip() or pair[0] in acts:
                raise ValueError('unique named case intervention required')
            acts[pair[0]]=CanonicalValue(_val(pair[1])).text
        object.__setattr__(self,'observations',tuple(sorted(values.items())))
        object.__setattr__(self,'interventions',tuple(sorted(acts.items())))
        identity=[self.label,self.observations,self.evidence_snapshot,self.evidence_projection]
        if acts:identity.append(('interventions',self.interventions))
        if (type(self.paired_regimes) is not tuple or any(type(c) is not MechanismCase or c.paired_regimes for c in self.paired_regimes)
                or len({self.label,*(c.label for c in self.paired_regimes)})!=len(self.paired_regimes)+1):
            raise ValueError('unique nonnested paired regime cases required')
        if self.paired_regimes:identity.append(('paired_regimes',tuple(c.id for c in self.paired_regimes)))
        object.__setattr__(self,'id',digest(identity))

    def regimes(self):
        return (self,)+self.paired_regimes


def mechanism_case_from_evidence(label,projection,*,interventions=(),paired_regimes=()):
    if type(projection) is not StructuralEvidenceProjection or projection.state=='HELD_EVIDENCE':
        raise ValueError('unheld structural evidence projection required')
    return MechanismCase(label,tuple((v,CanonicalValue(x)) for v,x in projection.observations),projection.snapshot_digest,_projection_digest(projection),interventions,paired_regimes)


@dataclass(frozen=True)
class MechanismRowConstraint:
    target: str
    inputs: tuple
    value_support: tuple
    premise_value: str | None = None


@dataclass(frozen=True)
class MechanismTargetSpace:
    target: str
    parents: tuple
    row_count: int
    constrained_rows: tuple
    unresolved_cases: tuple
    open_rows: int
    output_choices: int
    intervened_cases: tuple = ()


@dataclass(frozen=True)
class MechanismFamily:
    name: str
    domains: tuple
    parents: tuple
    cases: tuple
    spaces: tuple
    state: str
    id: str
    fixed_equations: tuple = ()

    @property
    def table_rows(self):return sum(s.row_count for s in self.spaces)

    @property
    def completion_factors(self):return tuple((s.output_choices,s.open_rows) for s in self.spaces)

    def completion_count(self,*,max_bits):
        """Exact count when within an explicit integer-size budget, else None."""
        if type(max_bits) is not int or max_bits<1:raise ValueError('positive count bit budget required')
        if self.state=='CONTRADICTORY_LOCAL_CONSTRAINTS':return 0
        total=1
        for choices,rows in self.completion_factors:
            if choices==1 or not rows:continue
            if (choices.bit_length()-1)*rows+total.bit_length()>max_bits:return None
            total*=choices**rows
            if total.bit_length()>max_bits:return None
        return total

    def candidate_at(self,rank,*,max_table_rows):
        """Materialize one deterministic completion, not an inferred true account."""
        if type(rank) is not int or rank<0 or type(max_table_rows) is not int or max_table_rows<0:
            raise ValueError('nonnegative rank and table row budget required')
        if self.state=='CONTRADICTORY_LOCAL_CONSTRAINTS':raise ValueError('contradictory local constraints')
        if self.table_rows>max_table_rows:raise ValueError('mechanism table materialization budget exceeded')
        dom=dict(self.domains);tables=[];digits=[]
        for space in self.spaces:
            fixed={r.inputs:r.value_support[0][0] for r in space.constrained_rows};rows=[]
            for inputs in product(*(dom[p] for p in space.parents)):
                value=fixed.get(inputs);rows.append([inputs,value])
                if value is None:digits.append((rows[-1],dom[space.target]))
            tables.append((space,rows))
        original=rank
        for row,values in reversed(digits):rank,index=divmod(rank,len(values));row[1]=values[index]
        if rank:raise ValueError('candidate rank outside mechanism family')
        equations=tuple(Equation(s.target,s.parents,tuple((tuple(CanonicalValue(v) for v in inputs),CanonicalValue(out)) for inputs,out in rows)) for s,rows in tables)
        return StructuralAccount(self.name,tuple((v,tuple(CanonicalValue(x) for x in values)) for v,values in self.domains),equations,
                                 canonical({'mechanism_family':self.id,'candidate_rank':hex(original)}))


def form_mechanism_family(name,domains,parents,cases,*,fixed_equations=()):
    """Constrain finite deterministic tables under a DECLARED acyclic graph.

    Only complete local parent/target observations directly constrain rows.
    Explicit interventions replace incoming equations; a manipulated target
    is never a local row witness. Intervened parent values can qualify rows.
    Case observations refer to the declared post-intervention world. Partial
    cases remain for whole-account checks. Fixed equations are explicit
    premises, not additional empirical cases; contradictory observations
    remain contradictions. No inferred intervention validity, row defaults,
    cross-case stationarity inference, or graph discovery.
    """
    if type(name) is not str or not name.strip() or type(domains) is not tuple or not domains or type(parents) is not tuple or type(cases) is not tuple:
        raise ValueError('named finite mechanism family and immutable inputs required')
    dom={}
    for var,values in domains:
        if type(var) is not str or not var.strip() or var in dom or type(values) is not tuple:raise ValueError('unique typed domain required')
        dom[var]=_domain(values)
        for value in dom[var]:CanonicalValue(value)
    graph={}
    for target,ps in parents:
        if target not in dom or target in graph or type(ps) is not tuple or any(p not in dom for p in ps) or len(set(ps))!=len(ps):
            raise ValueError('unique known target and parent variables required')
        graph[target]=ps
    ready=set(dom)-set(graph)
    if not ready:raise ValueError('at least one exogenous variable required')
    remaining=set(graph)
    while remaining:
        layer={v for v in remaining if set(graph[v])<=ready}
        if not layer:raise ValueError('cyclic mechanism declaration')
        ready.update(layer);remaining-=layer
    if type(fixed_equations) is not tuple or any(type(e) is not Equation for e in fixed_equations) or len({e.target for e in fixed_equations})!=len(fixed_equations):
        raise ValueError('unique typed fixed equations required')
    fixed={}
    for e in fixed_equations:
        if e.target not in graph or e.parents!=graph[e.target]:raise ValueError('fixed equation differs from declared graph')
        allowed=tuple(frozenset(dom[p]) for p in e.parents);given=dict(e.table)
        if len(given)!=prod(map(len,allowed)) or any(len(ins)!=len(allowed) or any(x not in d for x,d in zip(ins,allowed)) or out not in dom[e.target] for ins,out in given.items()):
            raise ValueError('fixed equation is not a complete declared-domain mechanism')
        fixed[e.target]=given
    fixed_equations=tuple(sorted(fixed_equations,key=lambda e:e.target))
    if any(type(c) is not MechanismCase for c in cases) or len({c.label for c in cases})!=len(cases):raise ValueError('unique typed mechanism cases required')
    coordinates=[];conflict=False
    for c in (regime for case in cases for regime in case.regimes()):
        if any(v not in dom or x not in dom[v] for v,x in c.observations):raise ValueError('case observation outside declared domain')
        if any(v not in dom or x not in dom[v] for v,x in c.interventions):raise ValueError('case intervention outside declared domain')
        obs=dict(c.observations);acts=dict(c.interventions)
        inconsistent=any(v in obs and obs[v]!=x for v,x in acts.items());conflict|=inconsistent
        coordinates.append((c,obs,acts,{**obs,**acts},inconsistent))
    spaces=[]
    for target,ps in sorted(graph.items()):
        premises=fixed.get(target,{})
        # An empty support tuple marks a declared value without case support.
        # The separate premise_value field retains that origin even when a
        # matching observation is later added to the row.
        rows={inputs:{value:[]} for inputs,value in premises.items()};unresolved=[];intervened=[]
        for c,obs,acts,effective,inconsistent in coordinates:
            if target in acts:intervened.append(c.id);continue
            if inconsistent or target not in obs or any(p not in effective for p in ps):unresolved.append(c.id);continue
            inputs=tuple(effective[p] for p in ps);rows.setdefault(inputs,{}).setdefault(obs[target],[]).append(c.id)
        constrained=tuple(MechanismRowConstraint(target,inputs,tuple((v,tuple(ids)) for v,ids in sorted(values.items())),premises.get(inputs)) for inputs,values in sorted(rows.items()))
        conflict|=any(len(r.value_support)>1 for r in constrained)
        count=prod(len(dom[p]) for p in ps)
        spaces.append(MechanismTargetSpace(target,ps,count,constrained,tuple(unresolved),count-len(constrained),len(dom[target]),tuple(intervened)))
    domains=tuple(sorted(dom.items()));parents=tuple(sorted(graph.items()));state='CONTRADICTORY_LOCAL_CONSTRAINTS' if conflict else 'LOCAL_ROWS_CONSTRAINED'
    identity_data=[name,domains,parents,[c.id for c in cases]]
    if fixed_equations:identity_data.append(('fixed_equations',[e.data() for e in fixed_equations]))
    identity=digest(identity_data)
    return MechanismFamily(name,domains,parents,cases,tuple(spaces),state,identity,fixed_equations)


@dataclass(frozen=True)
class MechanismCaseWitness:
    case_id: str
    exogenous: tuple


@dataclass(frozen=True)
class MechanismCandidateAssessment:
    rank: int
    account_id: str
    state: str
    witnesses: tuple
    incompatible_case: str | None


@dataclass(frozen=True)
class MechanismSearchProgress:
    family_id: str
    state: str
    total_candidates: int
    start: int
    stop: int
    next_rank: int
    current_case: str | None
    work_units: int
    projection_checks: int
    assessments: tuple


class _CaseCompatibilitySearch:
    """Existential compatibility via the existing exact ancestral projection."""
    def __init__(self,account,case):
        self.case=case;self.account=account
        self._plans=tuple((_projection_plan(account,dict(regime.interventions),tuple(v for v,_ in regime.observations)),
                           tuple(x for _,x in regime.observations)) for regime in case.regimes())
        self._domains=tuple(account._domain_map[v] for v in account._exogenous)
        self._indices=tuple(sorted({i for plan,_ in self._plans for i in plan.input_indices}));self.required=prod(len(self._domains[i]) for i in self._indices)
        self._events=_weighted_projection((self._domains,),self._indices)
        self.checked=0;self.witness=None;self.complete=False

    def advance(self,budget):
        used=0
        while used<budget and not self.complete:
            combo,weight=next(self._events);used+=1;self.checked+=1
            if all(plan(combo)==expected for plan,expected in self._plans):
                world=tuple((v,combo[i] if combo[i] is not None else self._domains[i][0]) for i,v in enumerate(self.account._exogenous))
                self.witness=MechanismCaseWitness(self.case.id,world);self.complete=True
            elif self.checked==self.required:self.complete=True
        return used


class MechanismFamilySearch:
    """Budget candidate materializations and projection checks separately in one work counter.

    Every case needs at least one compatible exogenous world in the same
    candidate mechanism account. Different cases have distinct latent worlds;
    no frequencies, likelihoods, or causal identification are inferred.
    """
    def __init__(self,family,start,stop,total,max_table_rows):
        self.family=family;self.start=start;self.stop=stop;self.total=total;self.max_table_rows=max_table_rows
        self._rank=start;self._account=None;self._case_index=0;self._case_search=None;self._witnesses=[];self._assessments=[]
        self.work_units=0;self.projection_checks=0;self._failed=False

    def progress(self):
        state=('FAILED' if self._failed else 'UNSEARCHED' if self._rank<self.stop else
               'CONTRADICTORY_LOCAL_CONSTRAINTS' if self.family.state=='CONTRADICTORY_LOCAL_CONSTRAINTS' else
               'COMPLETE' if self.start==0 and self.stop==self.total else 'COMPLETE_PREFIX')
        return MechanismSearchProgress(self.family.id,state,self.total,self.start,self.stop,self._rank,
            self.family.cases[self._case_index].id if self._account is not None and self._case_index<len(self.family.cases) else None,
            self.work_units,self.projection_checks,tuple(self._assessments))

    def _finish(self,failed_case=None):
        self._assessments.append(MechanismCandidateAssessment(self._rank,self._account.id,
            'COMPATIBLE_WITH_CASES' if failed_case is None else 'INCOMPATIBLE_WITH_CASE',tuple(self._witnesses),failed_case))
        self._rank+=1;self._account=None;self._case_index=0;self._case_search=None;self._witnesses=[]

    def advance(self,work_budget):
        if type(work_budget) is not int or work_budget<1:raise ValueError('positive mechanism search work budget required')
        if self._failed:raise RuntimeError('mechanism search failed')
        remaining=work_budget
        try:
            while remaining and self._rank<self.stop:
                if self._account is None:
                    self._account=self.family.candidate_at(self._rank,max_table_rows=self.max_table_rows)
                    remaining-=1;self.work_units+=1
                    if not self.family.cases:self._finish();continue
                if not remaining:break
                if self._case_search is None:self._case_search=_CaseCompatibilitySearch(self._account,self.family.cases[self._case_index])
                used=self._case_search.advance(remaining);remaining-=used;self.work_units+=used;self.projection_checks+=used
                if self._case_search.complete:
                    if self._case_search.witness is None:self._finish(self._case_search.case.id);continue
                    self._witnesses.append(self._case_search.witness);self._case_index+=1;self._case_search=None
                    if self._case_index==len(self.family.cases):self._finish()
        except BaseException:
            self._failed=True;raise
        return self.progress()


def begin_mechanism_search(family,*,max_table_rows,start=0,max_candidates=None):
    if type(family) is not MechanismFamily or type(max_table_rows) is not int or max_table_rows<0 or type(start) is not int or start<0:
        raise ValueError('typed family and nonnegative budgets required')
    if max_candidates is not None and (type(max_candidates) is not int or max_candidates<1):raise ValueError('positive candidate limit required')
    rebuilt=form_mechanism_family(family.name,tuple((v,tuple(CanonicalValue(x) for x in d)) for v,d in family.domains),family.parents,family.cases,fixed_equations=family.fixed_equations)
    if rebuilt!=family:raise ValueError('mechanism family identity changed')
    if family.state=='CONTRADICTORY_LOCAL_CONSTRAINTS':total=0
    else:
        if family.table_rows>max_table_rows:raise ValueError('mechanism table materialization budget exceeded')
        total=prod(choices**rows for choices,rows in family.completion_factors)
    if start>total:raise ValueError('candidate start outside mechanism family')
    stop=total if max_candidates is None else min(total,start+max_candidates)
    return MechanismFamilySearch(family,start,stop,total,max_table_rows)


@dataclass(frozen=True)
class CaseTableTerm:
    requirements: tuple
    exogenous: tuple


@dataclass(frozen=True)
class CaseConstraintProgress:
    family_id: str
    case_id: str
    state: str
    assignments_checked: int
    assignments_required: int
    terms: tuple


class _CaseEnvironment:
    """One immutable fixed-row view for the exact retained family object."""
    def __init__(self,family):
        self.family=family
        self.dom=MappingProxyType(dict(family.domains));self.graph=MappingProxyType(dict(family.parents))
        self.spaces=MappingProxyType({s.target:MappingProxyType({r.inputs:r.value_support[0][0] for r in s.constrained_rows}) for s in family.spaces})
        self.roots=tuple(sorted(set(self.dom)-set(self.graph)))


class CaseConstraintSearch:
    """Exact existential case condition as a union of partial table constraints.

    Only ancestors of observed variables are assigned. A term constrains open
    rows used by one compatible assignment; every other row remains free.
    Terms are sufficient witnesses, not probabilities or exhaustive latent
    histories. Incomplete enumeration yields no claim of complete coverage.
    """
    def __init__(self,family,case,*,environment=None):
        if environment is None:environment=_CaseEnvironment(family)
        if type(environment) is not _CaseEnvironment or environment.family is not family:raise ValueError('case environment family changed')
        self.family=family;self.case=case;self._dom=environment.dom;self._graph=environment.graph
        self._obs=dict(case.observations);self._acts=dict(case.interventions);required=set(self._obs);pending=list(required)
        while pending:
            v=pending.pop()
            for p in (() if v in self._acts else self._graph.get(v,())):
                if p not in required:required.add(p);pending.append(p)
        known={**self._obs,**self._acts}
        self._variables=tuple(sorted(required));self._domains=tuple((known[v],) if v in known else self._dom[v] for v in self._variables)
        self._spaces=environment.spaces;self._roots=environment.roots
        self._paired=bool(case.paired_regimes)
        if self._paired:self._prepare_paired()
        self.required=0 if family.state=='CONTRADICTORY_LOCAL_CONSTRAINTS' else prod(map(len,self._domains))
        self.checked=0;self._terms={};self._events=product(*self._domains);self._tautology=False;self._failed=False

    def _prepare_paired(self):
        domains={};tasks=[];roots=set(self._roots)
        for stage,regime in enumerate(self.case.regimes()):
            obs=dict(regime.observations);acts=dict(regime.interventions);known={**obs,**acts}
            required=set(obs);pending=list(required)
            while pending:
                v=pending.pop()
                for parent in (() if v in acts else self._graph.get(v,())):
                    if parent not in required:required.add(parent);pending.append(parent)
            coordinates={v:(-1,v) if v in roots and v not in acts else (stage,v) for v in required}
            for v,coord in coordinates.items():
                selected=(known[v],) if v in known else self._dom[v]
                domains[coord]=tuple(x for x in domains.get(coord,self._dom[v]) if x in selected)
            tasks.extend((coordinates[v],v,tuple(coordinates[p] for p in self._graph[v]))
                         for v in sorted(required) if v in self._graph and v not in acts)
        self._variables=tuple(sorted(domains));self._domains=tuple(domains[v] for v in self._variables)
        self._paired_tasks=tuple(tasks)

    def _paired_requirements(self,values):
        rows={}
        for coord,target,parents in self._paired_tasks:
            inputs=tuple(values[p] for p in parents);value=values[coord]
            fixed=self._spaces[target].get(inputs,rows.get((target,inputs)))
            if fixed is not None and fixed!=value:return None
            if inputs not in self._spaces[target]:rows[target,inputs]=value
        witness=tuple((v,values.get((-1,v),self._dom[v][0])) for v in self._roots)
        return frozenset((t,inputs,v) for (t,inputs),v in rows.items()),witness

    def _accept_term(self,term,witness):
        if any(old<=term for old in self._terms):return
        for old in tuple(self._terms):
            if term<old:del self._terms[old]
        self._terms[term]=witness
        if not term:self._tautology=True

    def progress(self):
        state=('FAILED' if self._failed else 'CONTRADICTORY_LOCAL_CONSTRAINTS' if self.family.state=='CONTRADICTORY_LOCAL_CONSTRAINTS' else
               'TAUTOLOGY' if self._tautology else 'UNSEARCHED' if self.checked<self.required else
               'COMPLETE' if self._terms else 'INCOMPATIBLE')
        terms=tuple(CaseTableTerm(tuple(sorted(req)),self._terms[req]) for req in sorted(self._terms,key=lambda x:tuple(sorted(x))))
        return CaseConstraintProgress(self.family.id,self.case.id,state,self.checked,self.required,terms)

    def advance(self,assignment_budget):
        if type(assignment_budget) is not int or assignment_budget<1:raise ValueError('positive case assignment budget required')
        if self._failed:raise RuntimeError('case constraint search failed')
        try:
            for _ in range(min(assignment_budget,self.required-self.checked)):
                if self._tautology:break
                values=dict(zip(self._variables,next(self._events)));self.checked+=1;req=[]
                if self._paired:
                    paired=self._paired_requirements(values)
                    if paired is not None:self._accept_term(*paired)
                    continue
                for target in self._variables:
                    if target not in self._graph or target in self._acts:continue
                    inputs=tuple(values[p] for p in self._graph[target]);value=values[target]
                    fixed=self._spaces[target].get(inputs)
                    if fixed is not None:
                        if fixed!=value:break
                    else:req.append((target,inputs,value))
                else:
                    term=frozenset(req)
                    witness=tuple((v,self._dom[v][0] if v in self._acts else values.get(v,self._dom[v][0])) for v in self._roots)
                    self._accept_term(term,witness)
        except BaseException:
            self._failed=True;raise
        return self.progress()


def begin_case_constraint_search(family,case):
    if type(family) is not MechanismFamily or type(case) is not MechanismCase or case not in family.cases:
        raise ValueError('retained case in typed mechanism family required')
    rebuilt=form_mechanism_family(family.name,tuple((v,tuple(CanonicalValue(x) for x in d)) for v,d in family.domains),family.parents,family.cases,fixed_equations=family.fixed_equations)
    if rebuilt!=family:raise ValueError('mechanism family identity changed')
    return CaseConstraintSearch(family,case)


def case_constraint_accepts(progress,account):
    """Check a materialized account against a case's symbolic support terms.

    True is witnessed even for a partial search; False requires completion.
    None denotes unsearched alternatives, not an incompatible account.
    Caller supplies an account from the same family.
    """
    if type(progress) is not CaseConstraintProgress or type(account) is not StructuralAccount:
        raise ValueError('case constraint progress and account required')
    description=loads(account.description)
    if type(description) is not dict or description.get('mechanism_family')!=progress.family_id:
        raise ValueError('account is not from the case mechanism family')
    tables={e.target:dict(e.table) for e in account.equations}
    if any(all(tables[t][inputs]==value for t,inputs,value in term.requirements) for term in progress.terms):return True
    return False if progress.state in ('COMPLETE','INCOMPATIBLE','CONTRADICTORY_LOCAL_CONSTRAINTS') else None


@dataclass(frozen=True)
class FamilyTableTerm:
    requirements: tuple
    witnesses: tuple


@dataclass(frozen=True)
class FamilyConstraintProgress:
    family_id: str
    state: str
    cases_processed: int
    total_cases: int
    work_units: int
    assignment_checks: int
    term_joins: int
    terms: tuple


class MechanismConstraintSearch:
    """Conjunction of exact existential case terms over shared open table rows.

    Partial progress terms cover completed cases only. An empty complete
    conjunction is incompatible; an empty requirement term is unconstrained.
    No account materialization is needed, even for enormous free tables.
    """
    def __init__(self,family):
        self.family=family;self._terms={frozenset():()};self._case_index=0;self._case=None
        self._join=None;self._joined={};self.work_units=0;self.assignment_checks=0;self.term_joins=0
        self._workspace=None;self._reuse_projections={};self.reused_cases=0;self.reused_assignment_checks=0
        self._case_environment=None;self._join_reuse_key=None;self.reused_term_joins=0
        self._state='CONTRADICTORY_LOCAL_CONSTRAINTS' if family.state=='CONTRADICTORY_LOCAL_CONSTRAINTS' else 'UNSEARCHED' if family.cases else 'COMPLETE'
        if self._state=='CONTRADICTORY_LOCAL_CONSTRAINTS':self._terms={}

    def progress(self):
        terms=tuple(FamilyTableTerm(tuple(sorted(req)),witnesses) for req,witnesses in sorted(self._terms.items(),key=lambda x:tuple(sorted(x[0]))))
        return FamilyConstraintProgress(self.family.id,self._state,self._case_index,len(self.family.cases),self.work_units,self.assignment_checks,self.term_joins,terms)

    def _new_case(self,index):
        if self._case_environment is None:self._case_environment=_CaseEnvironment(self.family)
        return CaseConstraintSearch(self.family,self.family.cases[index],environment=self._case_environment)

    def _start_join(self,progress):
        left=tuple(self._terms.items());right=progress.terms
        self._joined={};self._join_reuse_key=None;self._remaining_joins=len(left)*len(right)
        if self._workspace is not None:
            key,reused=self._workspace._prepare_join(left,self.family.cases[self._case_index].id,right)
            if reused is not None:
                self.reused_term_joins+=self._remaining_joins;self._joined=dict(reused);self._remaining_joins=0
                self._finish_join();return
            self._join_reuse_key=key
        self._join=product(left,right)
        if not self._remaining_joins:self._finish_join()

    def _finish_join(self):
        if self._workspace is not None and self._join_reuse_key is not None:
            self._workspace._store_join(self._join_reuse_key,self._joined)
        self._join_reuse_key=None
        self._terms=self._joined;self._joined={};self._case_index+=1;self._join=None;self._case=None
        if not self._terms:self._state='INCOMPATIBLE'
        elif self._case_index==len(self.family.cases):self._state='COMPLETE'

    def advance(self,work_budget):
        if type(work_budget) is not int or work_budget<1:raise ValueError('positive family constraint budget required')
        if self._state=='FAILED':raise RuntimeError('family constraint search failed')
        remaining=work_budget
        try:
            while remaining and self._state=='UNSEARCHED':
                if self._join is None:
                    if self._case is None:
                        self._case=self._new_case(self._case_index)
                        if self._workspace is not None and self._workspace._prepare(self._case,self._reuse_projections):
                            self.reused_cases+=1;self.reused_assignment_checks+=self._case.checked
                    before=self._case.checked;progress=self._case.advance(remaining);used=self._case.checked-before
                    remaining-=used;self.work_units+=used;self.assignment_checks+=used
                    if progress.state=='UNSEARCHED':break
                    if self._workspace is not None:self._workspace._store(self._case,progress)
                    self._start_join(progress);continue
                (left,witnesses),right=next(self._join);remaining-=1;self.work_units+=1;self.term_joins+=1;self._remaining_joins-=1
                req=left|frozenset(right.requirements)
                if len({(t,inputs) for t,inputs,_ in req})==len(req) and not any(old<=req for old in self._joined):
                    for old in tuple(self._joined):
                        if req<old:del self._joined[old]
                    self._joined[req]=witnesses+(MechanismCaseWitness(self.family.cases[self._case_index].id,right.exogenous),)
                if not self._remaining_joins:self._finish_join()
        except BaseException:
            self._state='FAILED';raise
        return self.progress()


def begin_family_constraint_search(family):
    if type(family) is not MechanismFamily:raise ValueError('typed mechanism family required')
    rebuilt=form_mechanism_family(family.name,tuple((v,tuple(CanonicalValue(x) for x in d)) for v,d in family.domains),family.parents,family.cases,fixed_equations=family.fixed_equations)
    if rebuilt!=family:raise ValueError('mechanism family identity changed')
    return MechanismConstraintSearch(family)


def family_constraint_witness(search,rank,*,max_table_rows):
    if type(search) is not MechanismConstraintSearch or search.progress().state not in ('COMPLETE','INCOMPATIBLE','CONTRADICTORY_LOCAL_CONSTRAINTS'):
        raise ValueError('completed family constraint search required')
    if search.family.state=='CONTRADICTORY_LOCAL_CONSTRAINTS':return None
    account=search.family.candidate_at(rank,max_table_rows=max_table_rows);tables={e.target:dict(e.table) for e in account.equations}
    for term in search.progress().terms:
        if all(tables[t][inputs]==v for t,inputs,v in term.requirements):return term.witnesses
    return None


@dataclass(frozen=True)
class SymbolicFamilyCount:
    family_id: str
    state: str
    nodes_checked: int
    relevant_slots: tuple
    compatible_relevant: int | None
    free_factors: tuple

    def exact_count(self,*,max_bits):
        if type(max_bits) is not int or max_bits<1:raise ValueError('positive count bit budget required')
        total=self.compatible_relevant
        if total is None or total==0:return total
        if total.bit_length()>max_bits:return None
        for choices,rows in self.free_factors:
            if choices==1 or not rows:continue
            if (choices.bit_length()-1)*rows+total.bit_length()>max_bits:return None
            total*=choices**rows
            if total.bit_length()>max_bits:return None
        return total


class FamilyCountSearch:
    """Disjoint weighted decision branches over relevant open row slots only."""
    def __init__(self,search):
        self._setup(search.family,tuple(term.requirements for term in search.progress().terms),(),_constraint_identity(search))

    def _setup(self,family,requirements,fixed_slots,constraint_id):
        self.family=family;self._constraint_id=constraint_id;dom=dict(family.domains)
        slots=tuple(sorted({(t,inputs) for term in requirements for t,inputs,_ in term}));pos={slot:i for i,slot in enumerate(slots)}
        self.slots=slots;self._sizes=tuple(len(dom[t]) for t,_ in slots);counts={}
        for t,_ in set(slots)|set(fixed_slots):counts[t]=counts.get(t,0)+1
        self.free_factors=tuple((s.output_choices,s.open_rows-counts.get(s.target,0)) for s in family.spaces)
        terms=frozenset(tuple(sorted((pos[t,inputs],v) for t,inputs,v in term)) for term in requirements)
        self._suffix=[1]*(len(slots)+1)
        for i in range(len(slots)-1,-1,-1):self._suffix[i]=self._suffix[i+1]*self._sizes[i]
        self._pending={(0,terms):1} if terms else {};self._accepted=0;self.nodes_checked=0;self._failed=False

    def progress(self):
        state='FAILED' if self._failed else 'UNSEARCHED' if self._pending else 'COMPLETE'
        return SymbolicFamilyCount(self.family.id,state,self.nodes_checked,self.slots,self._accepted if state=='COMPLETE' else None,self.free_factors)

    def advance(self,node_budget):
        if type(node_budget) is not int or node_budget<1:raise ValueError('positive counting node budget required')
        if self._failed:raise RuntimeError('symbolic family count failed')
        try:
            for _ in range(node_budget):
                if not self._pending:break
                (position,terms),weight=self._pending.popitem();self.nodes_checked+=1
                if () in terms:self._accepted+=weight*self._suffix[position];continue
                if not terms:continue
                j,common,by_value=_split_count_terms(terms);weight*=self._suffix[position]//self._suffix[j]
                branches={}
                for residual in by_value.values():branches[residual]=branches.get(residual,0)+1
                other=self._sizes[j]-len(by_value)
                if other:branches[common]=branches.get(common,0)+other
                for residual,multiplicity in branches.items():
                    if residual:
                        k=(j+1,residual);self._pending[k]=self._pending.get(k,0)+weight*multiplicity
        except BaseException:
            self._failed=True;raise
        return self.progress()


def begin_family_count(search):
    if type(search) is not MechanismConstraintSearch or search.progress().state not in ('COMPLETE','INCOMPATIBLE','CONTRADICTORY_LOCAL_CONSTRAINTS'):
        raise ValueError('completed family constraint search required')
    return FamilyCountSearch(search)


_FAMILY_CONSTRAINT_SCHEMA='UNIVERSAL_SYMBOLIC_MECHANISM_SEARCH@1'
_FAMILY_COUNT_SCHEMA='UNIVERSAL_SYMBOLIC_MECHANISM_COUNT@1'


def _term_rows(terms):
    return [(tuple(sorted(req)),[(w.case_id,w.exogenous) for w in witnesses]) for req,witnesses in terms.items()]


def _restore_terms(family,rows,cases):
    dom=dict(family.domains);graph=dict(family.parents);fixed={s.target:{r.inputs:r.value_support[0][0] for r in s.constrained_rows} for s in family.spaces}
    roots=tuple(sorted(set(dom)-set(graph)));terms={}
    for raw,witness_rows in rows:
        req=frozenset((t,tuple(inputs),v) for t,inputs,v in raw)
        if len(req)!=len(raw) or len({(t,x) for t,x,_ in req})!=len(req) or any(t not in graph or len(inputs)!=len(graph[t]) or any(x not in dom[p] for p,x in zip(graph[t],inputs)) or v not in dom[t] or inputs in fixed[t] for t,inputs,v in req):
            raise ValueError('invalid symbolic row requirements')
        if req in terms or any(old<=req or req<=old for old in terms):raise ValueError('invalid redundant symbolic terms')
        witnesses=tuple(MechanismCaseWitness(cid,tuple(tuple(x) for x in world)) for cid,world in witness_rows)
        if tuple(w.case_id for w in witnesses)!=tuple(c.id for c in cases):raise ValueError('symbolic witness case sequence changed')
        mapping={(t,inputs):v for t,inputs,v in req}
        for case,w in zip(cases,witnesses):
            values=dict(w.exogenous)
            if tuple(v for v,_ in w.exogenous)!=roots or any(x not in dom[v] for v,x in values.items()):raise ValueError('invalid symbolic exogenous witness')
            for regime in case.regimes():
                values=dict(w.exogenous);acts=dict(regime.interventions);values.update(acts)
                needed=set(dict(regime.observations));todo=list(needed)
                while todo:
                    v=todo.pop()
                    for parent in (() if v in acts else graph.get(v,())):
                        if parent not in needed:needed.add(parent);todo.append(parent)
                remaining=needed-set(values)
                while remaining:
                    ready=tuple(v for v in remaining if all(x in values for x in graph[v]))
                    if not ready:raise ValueError('symbolic witness cannot be evaluated')
                    for v in ready:
                        inputs=tuple(values[x] for x in graph[v]);value=fixed[v].get(inputs,mapping.get((v,inputs)))
                        if value is None:raise ValueError('symbolic witness missing required row')
                        values[v]=value;remaining.remove(v)
                if any(values[v]!=x for v,x in regime.observations):raise ValueError('symbolic witness does not satisfy regime')
        terms[req]=witnesses
    return terms


def checkpoint_family_constraint(search,key):
    if type(search) is not MechanismConstraintSearch or search._state=='FAILED':raise ValueError('continuable symbolic family search required')
    case=search._case
    current=None if case is None else {'checked':hex(case.checked),'tautology':case._tautology,'terms':_term_rows({r:(MechanismCaseWitness(case.case.id,w),) for r,w in case._terms.items()})}
    return _pack_checkpoint(_FAMILY_CONSTRAINT_SCHEMA,{'family':search.family.id,'state':search._state,
        'index':search._case_index,'work':hex(search.work_units),'assignments':hex(search.assignment_checks),'joins':hex(search.term_joins),
        'terms':_term_rows(search._terms),'current':current,
        'reused_cases':hex(search.reused_cases),'reused_assignments':hex(search.reused_assignment_checks),'reused_joins':hex(search.reused_term_joins),
        'join_remaining':None if search._join is None else hex(search._remaining_joins),'joined':_term_rows(search._joined)},key)


def restore_family_constraint(family,checkpoint,key):
    data=_unpack_checkpoint(_FAMILY_CONSTRAINT_SCHEMA,checkpoint,key);search=begin_family_constraint_search(family)
    if family.id!=data['family']:raise ValueError('symbolic mechanism family changed')
    index=data['index'];state=data['state'];n=len(family.cases)
    if type(index) is not int or not 0<=index<=n or state not in ('UNSEARCHED','COMPLETE','INCOMPATIBLE','CONTRADICTORY_LOCAL_CONSTRAINTS'):
        raise ValueError('invalid symbolic family cursor')
    terms=_restore_terms(family,data['terms'],family.cases[:index]);work=_checkpoint_number(data['work']);assignments=_checkpoint_number(data['assignments']);joins=_checkpoint_number(data['joins'])
    if work!=assignments+joins:raise ValueError('symbolic work counters changed')
    if state=='CONTRADICTORY_LOCAL_CONSTRAINTS':
        if family.state!=state or index or work or terms:raise ValueError('invalid local contradiction cursor')
    elif family.state=='CONTRADICTORY_LOCAL_CONSTRAINTS' or (state=='COMPLETE' and (index!=n or not terms)) or (state=='INCOMPATIBLE' and (not index or terms)) or (state=='UNSEARCHED' and (index>=n or not terms)):
        raise ValueError('invalid symbolic completion state')
    search._state=state;search._case_index=index;search._terms=terms;search.work_units=work;search.assignment_checks=assignments;search.term_joins=joins
    search.reused_cases=_checkpoint_number(data['reused_cases']);search.reused_assignment_checks=_checkpoint_number(data['reused_assignments'])
    search.reused_term_joins=_checkpoint_number(data['reused_joins'])
    current=data['current'];remaining=data['join_remaining'];joined=data['joined']
    if search.reused_cases>index+(current is not None) or (not search.reused_cases and search.reused_assignment_checks):
        raise ValueError('invalid reused case counters')
    if state!='UNSEARCHED' and (current is not None or remaining is not None or joined):raise ValueError('terminal symbolic cursor has pending work')
    if current is None:
        if remaining is not None or joined:raise ValueError('symbolic join lacks current case')
        return search
    case=search._new_case(index);checked=_checkpoint_number(current['checked']);tautology=current['tautology']
    restored=_restore_terms(family,current['terms'],(case.case,))
    if checked>case.required or checked>assignments+search.reused_assignment_checks or type(tautology) is not bool or tautology!=(frozenset() in restored) or (restored and not checked):raise ValueError('invalid case assignment cursor')
    case.checked=checked;case._tautology=tautology;case._terms={r:w[0].exogenous for r,w in restored.items()};case._events=_product_from_rank(case._domains,checked);search._case=case
    progress=case.progress()
    if remaining is None:
        if joined or progress.state!='UNSEARCHED':raise ValueError('completed case missing pending join')
    else:
        remaining=_checkpoint_number(remaining);left=tuple(terms.items());right=progress.terms;total=len(left)*len(right)
        if progress.state not in ('COMPLETE','TAUTOLOGY') or not 0<remaining<=total or total-remaining>joins:raise ValueError('invalid symbolic join cursor')
        search._joined=_restore_terms(family,joined,family.cases[:index+1]);search._remaining_joins=remaining
        search._join=_product_from_rank((left,right),total-remaining)
    return search


def _constraint_identity(search):
    return digest([search.family.id,search.progress().state,_term_rows(search._terms)])


def checkpoint_family_count(search,constraint,key):
    if type(search) is not FamilyCountSearch or search._failed or type(constraint) is not MechanismConstraintSearch or search.family!=constraint.family:
        raise ValueError('continuable symbolic count and its constraint required')
    identity=_constraint_identity(constraint)
    if search._constraint_id!=identity:raise ValueError('symbolic count constraint changed')
    return _pack_checkpoint(_FAMILY_COUNT_SCHEMA,_family_count_data(search),key)


def _family_count_data(search):
    return {'constraint':search._constraint_id,'accepted':hex(search._accepted),'nodes':hex(search.nodes_checked),
        'pending':[(position,tuple(sorted(terms)),hex(weight)) for (position,terms),weight in search._pending.items()]}


def restore_family_count(constraint,checkpoint,key):
    data=_unpack_checkpoint(_FAMILY_COUNT_SCHEMA,checkpoint,key)
    return _restore_family_count_data(begin_family_count(constraint),data)


def _restore_family_count_data(search,data):
    if search._constraint_id!=data['constraint']:raise ValueError('symbolic count constraint changed')
    dom=dict(search.family.domains);original=tuple(t for _,terms in search._pending for t in terms);pending={};accepted=_checkpoint_number(data['accepted']);nodes=_checkpoint_number(data['nodes']);upper=accepted
    for position,raw,weight in data['pending']:
        if type(position) is not int or not 0<=position<=len(search.slots):raise ValueError('invalid count position')
        terms=frozenset(tuple(tuple(x) for x in term) for term in raw);weight=_checkpoint_number(weight)
        if not terms or not weight or len(terms)!=len(raw) or (position,terms) in pending:raise ValueError('invalid count frontier')
        suffixes={tuple(x for x in term if x[0]>=position) for term in original}
        if not terms<=suffixes or any(any(type(i) is not int or not position<=i<len(search.slots) or v not in dom[search.slots[i][0]] for i,v in term) for term in terms):raise ValueError('invalid count residual')
        pending[position,terms]=weight;upper+=weight*search._suffix[position]
    if upper>search._suffix[0] or (not original and (pending or accepted or nodes)):raise ValueError('symbolic count multiplicity changed')
    search._pending=pending;search._accepted=accepted;search.nodes_checked=nodes
    return search


def _split_count_terms(terms):
    j=min(term[0][0] for term in terms)
    common=frozenset(term for term in terms if term[0][0]!=j)
    groups={}
    for term in terms:
        if term[0][0]==j:groups.setdefault(term[0][1],set()).add(term[1:])
    return j,common,{v:common|frozenset(groups[v]) for v in sorted(groups)}


@dataclass(frozen=True)
class RankedMechanismCandidate:
    compatible_rank: int
    family_rank: int
    account: StructuralAccount
    witnesses: tuple


class FamilyRankIndex:
    """Budgeted decision DAG for direct selection among compatible tables.

    Rank order is relevant assignments first, free assignments second; it is
    not the original unconstrained family rank. That rank is also returned.
    No candidate account is materialized until explicitly selected.
    """
    def __init__(self,constraint):
        self.constraint=constraint
        self._setup(begin_family_count(constraint))

    def _setup(self,seed):
        self.family=seed.family;self.slots=seed.slots
        self.free_factors=seed.free_factors;self._suffix=seed._suffix;self._sizes=seed._sizes
        self._dom=dict(self.family.domains);self._domains=tuple(self._dom[t] for t,_ in self.slots)
        self._root=next(iter(seed._pending),(0,frozenset()));self._memo={};self._edges={};self._stack=[(self._root,False)]
        self.nodes_checked=0;self._failed=False

    def progress(self):
        state='FAILED' if self._failed else 'UNSEARCHED' if self._stack else 'COMPLETE'
        return SymbolicFamilyCount(self.family.id,state,self.nodes_checked,self.slots,self._memo.get(self._root) if state=='COMPLETE' else None,self.free_factors)

    def advance(self,node_budget):
        if type(node_budget) is not int or node_budget<1:raise ValueError('positive rank index node budget required')
        if self._failed:raise RuntimeError('rank index failed')
        used=0
        try:
            while self._stack:
                key,finish=self._stack[-1];position,terms=key
                if key in self._memo:self._stack.pop();continue
                if finish:
                    j,common,by_value=self._edges[key];other=self._sizes[j]-len(by_value)
                    total=sum(self._memo[j+1,residual] for residual in by_value.values())
                    if other:total+=other*self._memo[j+1,common]
                    self._memo[key]=total*(self._suffix[position]//self._suffix[j]);self._stack.pop();continue
                if used==node_budget:break
                used+=1;self.nodes_checked+=1;self._stack.pop()
                if not terms:self._memo[key]=0;continue
                if () in terms:self._memo[key]=self._suffix[position];continue
                j,common,by_value=_split_count_terms(terms);self._edges[key]=(j,common,by_value)
                children=set(by_value.values())
                if self._sizes[j]>len(by_value):children.add(common)
                self._stack.append((key,True))
                self._stack.extend(((j+1,r),False) for r in sorted(children,key=lambda x:tuple(sorted(x)),reverse=True) if (j+1,r) not in self._memo)
        except BaseException:
            self._failed=True;raise
        return self.progress()

    def _relevant_at(self,rank):
        selected=[];key=self._root
        while True:
            position,terms=key
            if () in terms:
                selected.extend(next(_product_from_rank(self._domains[position:],rank)));return tuple(selected)
            j,common,by_value=self._edges[key];per_prefix=self._memo[key]//(self._suffix[position]//self._suffix[j])
            prefix,rank=divmod(rank,per_prefix)
            selected.extend(next(_product_from_rank(self._domains[position:j],prefix)))
            for value in self._domains[j]:
                residual=by_value.get(value,common);count=self._memo[j+1,residual]
                if rank<count:selected.append(value);key=(j+1,residual);break
                rank-=count
            else:raise RuntimeError('rank branch conservation failed')

    def _materialize_rank(self,rank,max_table_rows):
        if FamilyRankIndex.progress(self).state!='COMPLETE':raise ValueError('completed rank index required')
        if type(rank) is not int or rank<0 or type(max_table_rows) is not int or max_table_rows<0:raise ValueError('nonnegative rank and table budget required')
        if self.family.table_rows>max_table_rows:raise ValueError('mechanism table materialization budget exceeded')
        free=prod(choices**rows for choices,rows in self.free_factors)
        relevant,remaining=divmod(rank,free)
        if relevant>=self._memo[self._root]:raise ValueError('rank outside compatible mechanism family')
        selected=dict(zip(self.slots,self._relevant_at(relevant)));slots=[]
        for space in self.family.spaces:
            fixed={r.inputs for r in space.constrained_rows}
            slots.extend(((space.target,inputs),self._dom[space.target]) for inputs in product(*(self._dom[p] for p in space.parents)) if inputs not in fixed)
        values=[]
        for slot,domain in reversed(slots):
            if slot in selected:digit=domain.index(selected[slot])
            else:remaining,digit=divmod(remaining,len(domain))
            values.append((digit,len(domain)))
        if remaining:raise RuntimeError('free rank conservation failed')
        family_rank=0
        for digit,radix in reversed(values):family_rank=family_rank*radix+digit
        account=self.family.candidate_at(family_rank,max_table_rows=max_table_rows);tables={e.target:dict(e.table) for e in account.equations}
        return family_rank,account,tables

    def candidate_at(self,rank,*,max_table_rows):
        family_rank,account,tables=self._materialize_rank(rank,max_table_rows)
        for term in self.constraint.progress().terms:
            if all(tables[t][inputs]==v for t,inputs,v in term.requirements):return RankedMechanismCandidate(rank,family_rank,account,term.witnesses)
        raise RuntimeError('selected compatible rank lacks symbolic witness')


def begin_family_rank_index(constraint):
    return FamilyRankIndex(constraint)


_FAMILY_RANK_SCHEMA='UNIVERSAL_FAMILY_RANK_INDEX@1'


def _rank_key_data(key):
    position,terms=key
    return (position,tuple(sorted(terms)))


def checkpoint_family_rank_index(index,key):
    if type(index) is not FamilyRankIndex or index._failed:
        raise ValueError('continuable family rank index required')
    return _pack_checkpoint(_FAMILY_RANK_SCHEMA,_rank_index_data(index,_constraint_identity(index.constraint)),key)


def _rank_index_data(index,identity):
    return {'constraint':identity,'nodes':hex(index.nodes_checked),
        'memo':[(_rank_key_data(k),hex(v)) for k,v in sorted(index._memo.items(),key=lambda x:_rank_key_data(x[0]))],
        'expanded':[_rank_key_data(k) for k in sorted(index._edges,key=_rank_key_data)],
        'stack':[(_rank_key_data(k),finish) for k,finish in index._stack]}


def restore_family_rank_index(constraint,checkpoint,key):
    """Restore decision-DAG state; verify recurrence and deterministic frontier.

    Validation traverses retained nodes and reconstructs their outgoing edges;
    it does not enumerate cases or materialize candidate mechanism tables.
    Authentication is owner-local, not independent scientific certification.
    """
    data=_unpack_checkpoint(_FAMILY_RANK_SCHEMA,checkpoint,key)
    return _restore_rank_index_data(begin_family_rank_index(constraint),data,_constraint_identity(constraint))


def _restore_rank_index_data(index,data,identity):
    if data['constraint']!=identity:raise ValueError('rank index constraint changed')
    def parse(raw):
        position,rows=raw
        if type(position) is not int or not 0<=position<=len(index.slots):raise ValueError('invalid rank node position')
        terms=frozenset(tuple(tuple(pair) for pair in term) for term in rows)
        if len(terms)!=len(rows) or any(tuple(sorted(t))!=t or len({i for i,_ in t})!=len(t) or
            any(type(i) is not int or not position<=i<len(index.slots) or v not in index._domains[i] for i,v in t) for t in terms):
            raise ValueError('invalid rank residual terms')
        return position,terms
    memo={}
    for raw,count in data['memo']:
        k=parse(raw)
        if k in memo:raise ValueError('duplicate rank memo node')
        memo[k]=_checkpoint_number(count)
    expanded={parse(raw) for raw in data['expanded']}
    if len(expanded)!=len(data['expanded']):raise ValueError('duplicate rank expanded node')
    stack=[]
    for raw,finish in data['stack']:
        if type(finish) is not bool:raise ValueError('invalid rank frontier flag')
        stack.append((parse(raw),finish))
    nodes=_checkpoint_number(data['nodes'])
    visited=set();actual={};edges={};pending=[(index._root,False)]
    # Recover the exact deterministic DFS frontier from the saved expanded
    # node set. This is graph bookkeeping and arithmetic validation, not
    # replay of case assignment checks or candidate construction.
    while pending:
        k,finish=pending[-1];position,terms=k
        if k in actual:pending.pop();continue
        if finish:
            j,common,by_value=edges[k];other=index._sizes[j]-len(by_value)
            count=sum(actual[j+1,r] for r in by_value.values())
            if other:count+=other*actual[j+1,common]
            count*=index._suffix[position]//index._suffix[j]
            if memo.get(k)!=count:raise ValueError('rank node recurrence changed')
            actual[k]=count;pending.pop();continue
        if k not in expanded and k not in memo:break
        if k in visited:raise ValueError('duplicate rank expansion')
        visited.add(k);pending.pop()
        if not terms or () in terms:
            expected=index._suffix[position] if () in terms else 0
            if k in expanded or memo.get(k)!=expected:raise ValueError('rank terminal count changed')
            actual[k]=expected;continue
        if k not in expanded:raise ValueError('rank internal expansion missing')
        j,common,by_value=_split_count_terms(terms);edges[k]=(j,common,by_value)
        children=set(by_value.values())
        if index._sizes[j]>len(by_value):children.add(common)
        pending.append((k,True))
        pending.extend(((j+1,r),False) for r in sorted(children,key=lambda x:tuple(sorted(x)),reverse=True) if (j+1,r) not in actual)
    if pending!=stack or actual!=memo or set(edges)!=expanded or len(visited)!=nodes:
        raise ValueError('rank checkpoint frontier or expansion count changed')
    index._memo=memo;index._edges=edges;index._stack=stack;index.nodes_checked=nodes
    return index


@dataclass(frozen=True)
class FamilyPredictionWitness:
    outcomes: tuple
    requirements: tuple
    exogenous: tuple
    case_witnesses: tuple


@dataclass(frozen=True)
class FamilyPredictionProgress:
    family_id: str
    constraint_id: str
    scenarios: tuple
    state: str
    work_units: int
    assignments_checked: int
    compatibility_checks: int
    witnesses: tuple | None


def _family_prediction_plan(family,obs,specs):
    dom=dict(family.domains);graph=dict(family.parents);roots=set(dom)-set(graph)
    order=sorted(roots);seen=set(order);remaining=set(graph)
    while remaining:
        ready=sorted(v for v in remaining if set(graph[v])<=seen)
        if not ready:raise ValueError('cyclic family graph')
        order.extend(ready);seen.update(ready);remaining.difference_update(ready)
    required_roots=set();tasks=[]
    for stage,(acts,targets) in enumerate((((),tuple(obs)),)+tuple((s.interventions,s.outcomes) for s in specs)):
        acts=dict(acts);required=set(targets)
        for v in reversed(order):
            if v in required and v not in acts:required.update(graph.get(v,()))
        required_roots.update(v for v in required if v in roots and v not in acts)
        tasks.extend((stage,v,acts.get(v)) for v in order if v in required)
    return tuple(sorted(required_roots)),tuple(tasks)


class FamilyPredictionSearch:
    """Exact existential joint support across compatible finite mechanisms.

    Share the same exogenous assignment and open mechanism rows across all
    action alternatives. Search only their intervened ancestral coordinates.
    The training-case conjunction is a separate constraint on the same rows;
    its existential latent witnesses need not equal this new factual world.
    No table materialization, inferred model weights or empirical probability.
    Budgets count partial assignments and term compatibility checks, not time.
    """
    def __init__(self,constraint,obs,specs):
        self.family=constraint.family;self.constraint_id=_constraint_identity(constraint);self.scenarios=specs
        self._dom=dict(self.family.domains);self._graph=dict(self.family.parents);self._obs=obs
        self._fixed={s.target:{r.inputs:r.value_support[0][0] for r in s.constrained_rows} for s in self.family.spaces}
        self._roots=tuple(sorted(set(self._dom)-set(self._graph)))
        self._needed,self._tasks=_family_prediction_plan(self.family,obs,specs)
        self._terms=tuple(constraint.progress().terms);self._witnesses={}
        self._frames=[[0,{}, {}, {},False,0]] if self._terms else []
        self.work_units=0;self.assignments_checked=0;self.compatibility_checks=0
        self._state='UNSEARCHED' if self._terms else 'COMPLETE'

    def _choices(self,pos,roots,values,rows):
        if pos<len(self._needed):
            v=self._needed[pos];domain=(self._obs[v],) if v in self._obs else self._dom[v]
            return domain,None
        stage,v,action=self._tasks[pos-len(self._needed)]
        slot=None
        if action is not None:domain=(action,)
        elif v not in self._graph:domain=(roots[v],)
        else:
            inputs=tuple(values[stage,p] for p in self._graph[v]);slot=(v,inputs)
            fixed=self._fixed[v].get(inputs)
            if fixed is None:fixed=rows.get(slot)
            if fixed is not None:domain=(fixed,);slot=None
            else:domain=self._dom[v]
        if stage==0 and v in self._obs:domain=tuple(x for x in domain if x==self._obs[v])
        return domain,slot

    def _child(self,frame,digit):
        pos,roots,values,rows,_,_=frame
        domain,slot=self._choices(pos,roots,values,rows);x=domain[digit]
        if pos<len(self._needed):roots={**roots,self._needed[pos]:x}
        else:
            stage,v,_=self._tasks[pos-len(self._needed)];values={**values,(stage,v):x}
            if slot is not None:rows={**rows,slot:x}
        return [pos+1,roots,values,rows,False,0]

    def _outcomes(self,values):
        return tuple(tuple(values[i,v] for v in spec.outcomes) for i,spec in enumerate(self.scenarios,1))

    def _next_event(self):
        total=len(self._needed)+len(self._tasks)
        while self._frames:
            frame=self._frames[-1];pos,roots,values,rows,entered,cursor=frame
            if not entered:
                frame[4]=True
                return 'ASSIGNMENT',None
            if pos<total:
                domain,_=self._choices(pos,roots,values,rows)
                if cursor>=len(domain):self._frames.pop();continue
                frame[5]+=1;self._frames.append(self._child(frame,cursor));continue
            event=self._leaf_event(frame)
            if event is None:self._frames.pop();continue
            return event
        raise StopIteration

    def _leaf_event(self,frame):
        _,roots,values,rows,_,cursor=frame
        outcomes=self._outcomes(values)
        if outcomes in self._witnesses or cursor>=len(self._terms):return None
        term=self._terms[cursor];frame[5]+=1
        witness=None
        if all((t,inputs) not in rows or rows[t,inputs]==v for t,inputs,v in term.requirements):
            req=frozenset((t,inputs,v) for (t,inputs),v in rows.items())|frozenset(term.requirements)
            world=tuple((v,roots.get(v,self._dom[v][0])) for v in self._roots)
            witness=FamilyPredictionWitness(outcomes,tuple(sorted(req)),world,term.witnesses)
        return 'COMPATIBILITY',witness

    def progress(self):
        witnesses=tuple(self._witnesses[k] for k in sorted(self._witnesses)) if self._state=='COMPLETE' else None
        return FamilyPredictionProgress(self.family.id,self.constraint_id,self.scenarios,self._state,self.work_units,
            self.assignments_checked,self.compatibility_checks,witnesses)

    def advance(self,work_budget):
        if type(work_budget) is not int or work_budget<1:raise ValueError('positive family prediction work budget required')
        if self._state=='FAILED':raise RuntimeError('family prediction failed')
        try:
            for _ in range(work_budget):
                if self._state!='UNSEARCHED':break
                try:kind,witness=self._next_event()
                except StopIteration:self._state='COMPLETE';break
                self.work_units+=1
                if kind=='ASSIGNMENT':self.assignments_checked+=1
                else:
                    self.compatibility_checks+=1
                    if witness is not None:self._accept_witness(witness)
        except BaseException:
            self._state='FAILED';raise
        return self.progress()

    def _accept_witness(self,witness):
        self._witnesses[witness.outcomes]=witness


def _begin_family_prediction(constraint,observations,scenarios,cls):
    if type(constraint) is not MechanismConstraintSearch or constraint.progress().state not in ('COMPLETE','INCOMPATIBLE','CONTRADICTORY_LOCAL_CONSTRAINTS'):
        raise ValueError('completed mechanism constraint search required')
    dom=dict(constraint.family.domains)
    def clean(mapping):
        if type(mapping) is not dict or any(type(v) is not str or v not in dom for v in mapping):
            raise ValueError('declared family assignment required')
        values={v:CanonicalValue(_val(x)).text for v,x in sorted(mapping.items())}
        if any(x not in dom[v] for v,x in values.items()):raise ValueError('family assignment outside domain')
        return values
    obs=clean(observations);labels=set();specs=[]
    if type(scenarios) is not tuple or not scenarios:raise ValueError('nonempty family scenario tuple required')
    for row in scenarios:
        if type(row) is not tuple or len(row)!=3:raise ValueError('family scenario triple required')
        label,acts,outs=row
        if type(label) is not str or not label.strip() or label in labels:raise ValueError('unique family scenario label required')
        if type(outs) is not tuple or not outs or any(type(v) is not str or v not in dom for v in outs) or len(set(outs))!=len(outs):
            raise ValueError('unique declared family outcome coordinates required')
        specs.append(ActionScenario(label,tuple(clean(acts).items()),outs));labels.add(label)
    return cls(constraint,obs,tuple(specs))


def begin_family_prediction(constraint,observations,scenarios):
    return _begin_family_prediction(constraint,observations,scenarios,FamilyPredictionSearch)


_FAMILY_PREDICTION_SCHEMA='UNIVERSAL_FAMILY_PREDICTION@1'


def checkpoint_family_prediction(search,key):
    if type(search) is not FamilyPredictionSearch or search._state=='FAILED':raise ValueError('continuable family prediction required')
    return _pack_checkpoint(_FAMILY_PREDICTION_SCHEMA,{
        'constraint':search.constraint_id,'obs':tuple(search._obs.items()),
        'scenarios':[(s.label,s.interventions,s.outcomes) for s in search.scenarios],
        'state':search._state,'assignments':hex(search.assignments_checked),'checks':hex(search.compatibility_checks),
        'frames':[(f[4],f[5]) for f in search._frames],
        'witnesses':[(w.outcomes,w.requirements,w.exogenous,[(c.case_id,c.exogenous) for c in w.case_witnesses])
                     for _,w in sorted(search._witnesses.items())]},key)


def _restore_prediction_witness(search,raw):
    outcomes,requirements,exogenous,cases=raw
    req=tuple((t,tuple(inputs),v) for t,inputs,v in requirements);world=tuple(tuple(row) for row in exogenous)
    if (tuple(sorted(set(req)))!=req or len({(t,inputs) for t,inputs,_ in req})!=len(req) or
        any(t not in search._graph or len(inputs)!=len(search._graph[t]) or
            any(x not in search._dom[p] for p,x in zip(search._graph[t],inputs)) or
            inputs in search._fixed[t] or v not in search._dom[t] for t,inputs,v in req)):
        raise ValueError('invalid family prediction row witness')
    if tuple(v for v,_ in world)!=search._roots or any(x not in search._dom[v] for v,x in world):
        raise ValueError('invalid family prediction world witness')
    rows={(t,inputs):v for t,inputs,v in req};roots=dict(world);values={}
    for stage,v,action in search._tasks:
        if action is not None:x=action
        elif v not in search._graph:x=roots[v]
        else:
            inputs=tuple(values[stage,p] for p in search._graph[v]);x=search._fixed[v].get(inputs)
            if x is None:x=rows.get((v,inputs))
            if x is None:raise ValueError('family prediction witness lacks mechanism row')
        if stage==0 and v in search._obs and x!=search._obs[v]:raise ValueError('family prediction factual witness changed')
        values[stage,v]=x
    actual=search._outcomes(values)
    if actual!=tuple(tuple(x) for x in outcomes):raise ValueError('family prediction outcome witness changed')
    witnesses=tuple(MechanismCaseWitness(cid,tuple(tuple(x) for x in w)) for cid,w in cases)
    reqset=set(req)
    if not any(term.witnesses==witnesses and set(term.requirements)<=reqset for term in search._terms):
        raise ValueError('family prediction case witnesses changed')
    return FamilyPredictionWitness(actual,req,world,witnesses)


def restore_family_prediction(constraint,checkpoint,key):
    """Reconstruct only the active branch and validate retained witnesses.

    No completed partial-assignment/compatibility work is replayed. The
    authenticated cursor is owner-local; a dishonest signer is not audited
    for omitted search branches. Domain and witness validation still costs work.
    """
    data=_unpack_checkpoint(_FAMILY_PREDICTION_SCHEMA,checkpoint,key)
    specs=tuple((label,canonical_assignment(dict(acts)),tuple(outs)) for label,acts,outs in data['scenarios'])
    search=begin_family_prediction(constraint,canonical_assignment(dict(data['obs'])),specs)
    if search.constraint_id!=data['constraint']:raise ValueError('family prediction constraint changed')
    assignments=_checkpoint_number(data['assignments']);checks=_checkpoint_number(data['checks'])
    for raw in data['witnesses']:
        w=_restore_prediction_witness(search,raw)
        if w.outcomes in search._witnesses:raise ValueError('duplicate family prediction witness')
        search._witnesses[w.outcomes]=w
    if len(search._witnesses)>checks:raise ValueError('invalid family prediction witness count')
    _restore_prediction_frames(search,data,assignments,checks)
    return search


def _restore_prediction_frames(search,data,assignments,checks,*,leaf_extra=0):
    frames=data['frames'];state=data['state'];total=len(search._needed)+len(search._tasks)
    if (state not in ('UNSEARCHED','COMPLETE') or (state=='UNSEARCHED')!=bool(frames) or
        len(frames)>total+1 or (not search._terms and (frames or assignments or checks))):
        raise ValueError('invalid family prediction continuation state')
    restored=[]
    for i,(entered,cursor) in enumerate(frames):
        if type(entered) is not bool or type(cursor) is not int or cursor<0:raise ValueError('invalid prediction frame cursor')
        if i==0:frame=[0,{}, {}, {},False,0]
        else:frame=search._child(restored[-1],restored[-1][5]-1)
        pos,roots,values,rows,_,_=frame
        limit=len(search._choices(pos,roots,values,rows)[0]) if pos<total else len(search._terms)+leaf_extra
        if (cursor>limit or (not entered and (cursor or i or assignments or checks)) or
            (i<len(frames)-1 and (not entered or not cursor))):raise ValueError('invalid prediction branch cursor')
        frame[4]=entered;frame[5]=cursor;restored.append(frame)
    if assignments<sum(f[4] for f in restored) or (not assignments and checks) or (checks and not search._terms):
        raise ValueError('invalid family prediction work counters')
    search._frames=restored;search._state=state;search.assignments_checked=assignments
    search.compatibility_checks=checks;search.work_units=assignments+checks


@dataclass(frozen=True)
class FamilyOutcomeMultiplicity:
    outcomes: tuple
    terms: tuple

    def exact_count(self,*,max_bits):
        if type(max_bits) is not int or max_bits<1:raise ValueError('positive count bit budget required')
        total=0
        for coefficient,factors in self.terms:
            value=SymbolicFamilyCount('', 'COMPLETE',0,(),coefficient,factors).exact_count(max_bits=max_bits)
            if value is None:return None
            total+=value
            if total.bit_length()>max_bits:return None
        return total


@dataclass(frozen=True)
class FamilyPredictionCountProgress:
    family_id: str
    constraint_id: str
    scenarios: tuple
    state: str
    work_units: int
    assignments_checked: int
    compatibility_checks: int
    counting_nodes: int
    outcomes: tuple | None


class FamilyPredictionCountSearch(FamilyPredictionSearch):
    """Exact factored logical (compatible mechanism, exogenous world) counts.

    Every deterministic trajectory leaf fixes a disjoint block of those
    pairs. Intersect its fixed open rows with the whole-case DNF, then reuse
    the disjoint decision-count kernel. Irrelevant table rows remain factors.
    No marginal-product reconstruction or assumed model/world probabilities.
    Work counts traversal, term checks and counting nodes, not bytes or time.
    """
    def __init__(self,constraint,obs,specs):
        super().__init__(constraint,obs,specs)
        self._root_weight=prod(len(self._dom[v]) for v in self._roots if v not in self._needed)
        self._residuals=set();self._active_count=None;self._counts={};self.counting_nodes=0

    def _leaf_event(self,frame):
        _,_,values,rows,_,cursor=frame
        if cursor<len(self._terms):
            term=self._terms[cursor];frame[5]+=1
            if all((t,inputs) not in rows or rows[t,inputs]==v for t,inputs,v in term.requirements):
                self._residuals.add(tuple((t,inputs,v) for t,inputs,v in term.requirements if (t,inputs) not in rows))
            return 'COMPATIBILITY',None
        if cursor>len(self._terms):return None
        if self._active_count is None:
            if not self._residuals:return None
            count=FamilyCountSearch.__new__(FamilyCountSearch)
            count._setup(self.family,tuple(sorted(self._residuals)),tuple(rows),self.constraint_id)
            self._active_count=count;self._residuals.clear()
        result=self._active_count.advance(1)
        if result.state=='COMPLETE':
            if result.compatible_relevant:
                factors={}
                for choices,n in result.free_factors:
                    if choices>1 and n:factors[choices]=factors.get(choices,0)+n
                factors=tuple(sorted(factors.items()));outcomes=self._outcomes(values)
                group=self._counts.setdefault(outcomes,{})
                group[factors]=group.get(factors,0)+result.compatible_relevant*self._root_weight
            frame[5]+=1;self._active_count=None
        return 'COUNT',None

    def progress(self):
        outcomes=tuple(FamilyOutcomeMultiplicity(k,tuple((coefficient,factors) for factors,coefficient in sorted(v.items())))
                       for k,v in sorted(self._counts.items())) if self._state=='COMPLETE' else None
        return FamilyPredictionCountProgress(self.family.id,self.constraint_id,self.scenarios,self._state,self.work_units,
            self.assignments_checked,self.compatibility_checks,self.counting_nodes,outcomes)

    def advance(self,work_budget):
        if type(work_budget) is not int or work_budget<1:raise ValueError('positive family prediction count budget required')
        if self._state=='FAILED':raise RuntimeError('family prediction count failed')
        try:
            for _ in range(work_budget):
                if self._state!='UNSEARCHED':break
                try:kind,_=self._next_event()
                except StopIteration:self._state='COMPLETE';break
                self.work_units+=1
                if kind=='ASSIGNMENT':self.assignments_checked+=1
                elif kind=='COMPATIBILITY':self.compatibility_checks+=1
                else:self.counting_nodes+=1
        except BaseException:
            self._state='FAILED';raise
        return self.progress()


def begin_family_prediction_counts(constraint,observations,scenarios):
    return _begin_family_prediction(constraint,observations,scenarios,FamilyPredictionCountSearch)


_FAMILY_PREDICTION_COUNT_SCHEMA='UNIVERSAL_FAMILY_PREDICTION_COUNT@1'


def checkpoint_family_prediction_counts(search,key):
    if type(search) is not FamilyPredictionCountSearch or search._state=='FAILED':
        raise ValueError('continuable family prediction count required')
    return _pack_checkpoint(_FAMILY_PREDICTION_COUNT_SCHEMA,{
        'constraint':search.constraint_id,'obs':tuple(search._obs.items()),
        'scenarios':[(s.label,s.interventions,s.outcomes) for s in search.scenarios],
        'state':search._state,'assignments':hex(search.assignments_checked),'checks':hex(search.compatibility_checks),
        'nodes':hex(search.counting_nodes),'frames':[(f[4],f[5]) for f in search._frames],
        'residuals':tuple(sorted(search._residuals)),
        'active_count':None if search._active_count is None else _family_count_data(search._active_count),
        'counts':[(outcomes,[(hex(coefficient),[(hex(choices),hex(n)) for choices,n in factors])
                            for factors,coefficient in sorted(group.items())]) for outcomes,group in sorted(search._counts.items())]},key)


def restore_family_prediction_counts(constraint,checkpoint,key):
    """Recover active trajectory and nested counting frontier, not past leaves.

    Revalidate residual terms of the active leaf and structural shape of the
    accumulated symbolic sums. Owner authentication is not an independent
    proof that a dishonest signer counted every preceding leaf correctly.
    """
    data=_unpack_checkpoint(_FAMILY_PREDICTION_COUNT_SCHEMA,checkpoint,key)
    specs=tuple((label,canonical_assignment(dict(acts)),tuple(outs)) for label,acts,outs in data['scenarios'])
    search=begin_family_prediction_counts(constraint,canonical_assignment(dict(data['obs'])),specs)
    if search.constraint_id!=data['constraint']:raise ValueError('family prediction count constraint changed')
    assignments=_checkpoint_number(data['assignments']);checks=_checkpoint_number(data['checks']);nodes=_checkpoint_number(data['nodes'])
    _restore_prediction_frames(search,data,assignments,checks,leaf_extra=1)
    if nodes and (not assignments or not checks):raise ValueError('invalid family prediction count counters')
    maximum={}
    for space in search.family.spaces:
        if space.output_choices>1:maximum[space.output_choices]=maximum.get(space.output_choices,0)+space.open_rows
    for raw,terms in data['counts']:
        outcomes=tuple(tuple(x) for x in raw)
        if (len(outcomes)!=len(search.scenarios) or outcomes in search._counts or not terms or
            any(len(xs)!=len(spec.outcomes) or any(x not in search._dom[v] for x,v in zip(xs,spec.outcomes))
                for xs,spec in zip(outcomes,search.scenarios))):raise ValueError('invalid counted family outcome')
        group={}
        for raw_coefficient,raw_factors in terms:
            coefficient=_checkpoint_number(raw_coefficient)
            factors=tuple((_checkpoint_number(a),_checkpoint_number(n)) for a,n in raw_factors)
            if (not coefficient or coefficient%search._root_weight or factors in group or
                tuple(sorted(factors))!=factors or len({a for a,_ in factors})!=len(factors) or
                any(not 0<n<=maximum.get(a,0) for a,n in factors)):
                raise ValueError('invalid symbolic outcome multiplicity')
            group[factors]=coefficient
        search._counts[outcomes]=group
    if len(search._counts)>nodes:raise ValueError('invalid counted outcome total')
    saved_residuals=tuple(tuple((t,tuple(inputs),v) for t,inputs,v in term) for term in data['residuals'])
    active=data['active_count'];total=len(search._needed)+len(search._tasks);residuals=set()
    if search._frames and search._frames[-1][0]==total:
        frame=search._frames[-1];rows=frame[3];cursor=frame[5]
        if cursor<=len(search._terms):
            if cursor>checks:raise ValueError('invalid prediction term cursor')
            for term in search._terms[:cursor]:
                if all((t,inputs) not in rows or rows[t,inputs]==v for t,inputs,v in term.requirements):
                    residuals.add(tuple((t,inputs,v) for t,inputs,v in term.requirements if (t,inputs) not in rows))
            if active is not None:
                if cursor!=len(search._terms) or not residuals or saved_residuals:raise ValueError('invalid active family count state')
                count=FamilyCountSearch.__new__(FamilyCountSearch)
                count._setup(search.family,tuple(sorted(residuals)),tuple(rows),search.constraint_id)
                search._active_count=_restore_family_count_data(count,active)
                if not 0<count.nodes_checked<=nodes or count.progress().state!='UNSEARCHED':raise ValueError('invalid active count frontier')
                residuals.clear()
    if tuple(sorted(residuals))!=saved_residuals or (active is not None and search._active_count is None):
        raise ValueError('family prediction residual terms changed')
    search._residuals=residuals;search.counting_nodes=nodes;search.work_units+=nodes
    return search


@dataclass(frozen=True)
class OutcomeModelConstraint:
    family_id: str
    source_constraint_id: str
    outcomes: tuple
    witnesses: tuple
    id: str


@dataclass(frozen=True)
class OutcomeConstraintProgress:
    family_id: str
    constraint_id: str
    scenarios: tuple
    state: str
    work_units: int
    assignments_checked: int
    compatibility_checks: int
    outcome_constraints: tuple | None


class FamilyOutcomeConstraintSearch(FamilyPredictionSearch):
    """Project model-world trajectories onto distinct compatible mechanisms.

    Per outcome, retain a DNF of sufficient open-row conditions, removing
    supersets only within that outcome. The same model may admit multiple
    outcomes in different latent worlds: outcome model counts need not sum
    to the family size. Each minimal term retains its own actual query world
    and whole-case witnesses. No model probability or causal authority.
    """
    def __init__(self,constraint,obs,specs):
        super().__init__(constraint,obs,specs)
        self._outcome_terms={}

    def _leaf_event(self,frame):
        _,roots,values,rows,_,cursor=frame
        if cursor>=len(self._terms):return None
        outcomes=self._outcomes(values);group=self._outcome_terms.get(outcomes,{})
        row_req=frozenset((t,inputs,v) for (t,inputs),v in rows.items())
        if any(old<=row_req for old in group):return None
        term=self._terms[cursor];frame[5]+=1;witness=None
        if all((t,inputs) not in rows or rows[t,inputs]==v for t,inputs,v in term.requirements):
            req=row_req|frozenset(term.requirements)
            if not any(old<=req for old in group):
                world=tuple((v,roots.get(v,self._dom[v][0])) for v in self._roots)
                witness=FamilyPredictionWitness(outcomes,tuple(sorted(req)),world,term.witnesses)
        return 'COMPATIBILITY',witness

    def _accept_witness(self,witness):
        group=self._outcome_terms.setdefault(witness.outcomes,{})
        req=frozenset(witness.requirements)
        if any(old<=req for old in group):return
        for old in tuple(group):
            if req<old:del group[old]
        group[req]=witness

    def progress(self):
        result=None
        if self._state=='COMPLETE':
            result=[]
            scope=(tuple(self._obs.items()),tuple((s.label,s.interventions,s.outcomes) for s in self.scenarios))
            for outcomes,group in sorted(self._outcome_terms.items()):
                witnesses=tuple(group[k] for k in sorted(group,key=lambda x:tuple(sorted(x))))
                identity=digest([self.family.id,self.constraint_id,scope,outcomes,
                    [(w.requirements,w.exogenous,[(c.case_id,c.exogenous) for c in w.case_witnesses]) for w in witnesses]])
                result.append(OutcomeModelConstraint(self.family.id,self.constraint_id,outcomes,witnesses,identity))
            result=tuple(result)
        return OutcomeConstraintProgress(self.family.id,self.constraint_id,self.scenarios,self._state,self.work_units,
            self.assignments_checked,self.compatibility_checks,result)


def begin_family_outcome_constraints(constraint,observations,scenarios):
    return _begin_family_prediction(constraint,observations,scenarios,FamilyOutcomeConstraintSearch)


def _select_outcome_constraint(search,outcomes):
    if type(search) is not FamilyOutcomeConstraintSearch or search.progress().state!='COMPLETE':
        raise ValueError('completed outcome constraint search required')
    if type(outcomes) is not tuple or len(outcomes)!=len(search.scenarios) or any(type(x) is not tuple or len(x)!=len(s.outcomes) or
        any(type(v) is not str or v not in search._dom[k] for k,v in zip(s.outcomes,x)) for s,x in zip(search.scenarios,outcomes)):
        raise ValueError('canonical scenario outcome tuple required')
    result=next((c for c in search.progress().outcome_constraints if c.outcomes==outcomes),None)
    if result is None:
        scope=(tuple(search._obs.items()),tuple((s.label,s.interventions,s.outcomes) for s in search.scenarios))
        result=OutcomeModelConstraint(search.family.id,search.constraint_id,outcomes,(),digest([search.family.id,search.constraint_id,scope,outcomes,[]]))
    return result


@dataclass(frozen=True)
class OutcomeModelCountProgress:
    constraint: OutcomeModelConstraint
    count: SymbolicFamilyCount


class OutcomeModelCountSearch:
    def __init__(self,search,outcomes):
        self.constraint=_select_outcome_constraint(search,outcomes)
        self._count=FamilyCountSearch.__new__(FamilyCountSearch)
        self._count._setup(search.family,tuple(w.requirements for w in self.constraint.witnesses),(),self.constraint.id)

    def progress(self):
        return OutcomeModelCountProgress(self.constraint,self._count.progress())

    def advance(self,node_budget):
        self._count.advance(node_budget)
        return self.progress()


def begin_outcome_model_count(search,outcomes):
    return OutcomeModelCountSearch(search,outcomes)


@dataclass(frozen=True)
class RankedOutcomeMechanismCandidate:
    constraint_id: str
    compatible_rank: int
    family_rank: int
    account: StructuralAccount
    witness: FamilyPredictionWitness


class OutcomeModelRankIndex(FamilyRankIndex):
    """Direct selection from an outcome-conditioned union of mechanism rows."""
    def __init__(self,search,outcomes):
        count=begin_outcome_model_count(search,outcomes)
        self.constraint=count.constraint
        self._setup(count._count)

    def progress(self):
        return OutcomeModelCountProgress(self.constraint,FamilyRankIndex.progress(self))

    def candidate_at(self,rank,*,max_table_rows):
        family_rank,account,tables=self._materialize_rank(rank,max_table_rows)
        for witness in self.constraint.witnesses:
            if all(tables[t][inputs]==v for t,inputs,v in witness.requirements):
                return RankedOutcomeMechanismCandidate(self.constraint.id,rank,family_rank,account,witness)
        raise RuntimeError('selected outcome rank lacks symbolic witness')


def begin_outcome_model_rank_index(search,outcomes):
    return OutcomeModelRankIndex(search,outcomes)


_OUTCOME_MODEL_RANK_SCHEMA='UNIVERSAL_OUTCOME_MODEL_RANK@1'
_OUTCOME_MODEL_COUNT_SCHEMA='UNIVERSAL_OUTCOME_MODEL_COUNT@1'


def checkpoint_outcome_model_rank_index(index,key):
    if type(index) is not OutcomeModelRankIndex or index._failed:raise ValueError('continuable outcome rank index required')
    return _pack_checkpoint(_OUTCOME_MODEL_RANK_SCHEMA,_rank_index_data(index,index.constraint.id),key)


def restore_outcome_model_rank_index(search,outcomes,checkpoint,key):
    data=_unpack_checkpoint(_OUTCOME_MODEL_RANK_SCHEMA,checkpoint,key)
    index=begin_outcome_model_rank_index(search,outcomes)
    return _restore_rank_index_data(index,data,index.constraint.id)


def checkpoint_outcome_model_count(search,key):
    if type(search) is not OutcomeModelCountSearch or search._count._failed:raise ValueError('continuable outcome model count required')
    return _pack_checkpoint(_OUTCOME_MODEL_COUNT_SCHEMA,_family_count_data(search._count),key)


def restore_outcome_model_count(search,outcomes,checkpoint,key):
    data=_unpack_checkpoint(_OUTCOME_MODEL_COUNT_SCHEMA,checkpoint,key)
    count=begin_outcome_model_count(search,outcomes)
    _restore_family_count_data(count._count,data)
    return count


_OUTCOME_CONSTRAINT_SCHEMA='UNIVERSAL_OUTCOME_CONSTRAINT_SEARCH@1'


def checkpoint_family_outcome_constraints(search,key):
    if type(search) is not FamilyOutcomeConstraintSearch or search._state=='FAILED':
        raise ValueError('continuable outcome constraint search required')
    return _pack_checkpoint(_OUTCOME_CONSTRAINT_SCHEMA,{
        'constraint':search.constraint_id,'obs':tuple(search._obs.items()),
        'scenarios':[(s.label,s.interventions,s.outcomes) for s in search.scenarios],
        'state':search._state,'assignments':hex(search.assignments_checked),'checks':hex(search.compatibility_checks),
        'frames':[(f[4],f[5]) for f in search._frames],
        'witnesses':[(w.outcomes,w.requirements,w.exogenous,[(c.case_id,c.exogenous) for c in w.case_witnesses])
                     for _,group in sorted(search._outcome_terms.items())
                     for _,w in sorted(group.items(),key=lambda x:tuple(sorted(x[0])))]},key)


def restore_family_outcome_constraints(constraint,checkpoint,key):
    """Reopen an outcome constraint search without repeating completed branches."""
    data=_unpack_checkpoint(_OUTCOME_CONSTRAINT_SCHEMA,checkpoint,key)
    specs=tuple((label,canonical_assignment(dict(acts)),tuple(outs)) for label,acts,outs in data['scenarios'])
    search=begin_family_outcome_constraints(constraint,canonical_assignment(dict(data['obs'])),specs)
    if search.constraint_id!=data['constraint']:raise ValueError('outcome constraint source changed')
    assignments=_checkpoint_number(data['assignments']);checks=_checkpoint_number(data['checks'])
    if len(data['witnesses'])>checks:raise ValueError('invalid outcome constraint witness count')
    for raw in data['witnesses']:
        w=_restore_prediction_witness(search,raw);req=frozenset(w.requirements)
        group=search._outcome_terms.setdefault(w.outcomes,{})
        if any(old<=req or req<=old for old in group):raise ValueError('redundant outcome constraint term')
        group[req]=w
    _restore_prediction_frames(search,data,assignments,checks)
    return search


@dataclass(frozen=True)
class MechanismReuseReceipt:
    progress: FamilyConstraintProgress
    reused_cases: int
    reused_assignment_checks: int
    retained_entries: int
    retained_units: int
    reused_term_joins: int = 0
    retained_join_entries: int = 0
    retained_join_units: int = 0


def _case_fixed_projection(case,projections):
    domains=dict(zip(case._variables,case._domains))
    if case._paired:
        tasks=tuple((t,tuple(domains[p] for p in parents)) for _,t,parents in case._paired_tasks)
    else:
        tasks=tuple((t,tuple(domains[p] for p in case._graph[t])) for t in case._variables if t in case._graph and t not in case._acts)
    key=tuple(sorted(set(tasks)))
    if key in projections:return projections[key]
    by_target={}
    for target,ds in key:by_target.setdefault(target,[]).append(tuple(frozenset(d) for d in ds))
    selected=tuple((t,tuple((inputs,value) for inputs,value in sorted(case._spaces[t].items())
                            if any(all(v in d for v,d in zip(inputs,ds)) for ds in scopes)))
                   for t,scopes in sorted(by_target.items()))
    projections.clear();projections[key]=selected
    return selected


class MechanismConstraintWorkspace:
    """Bounded exact case-term reuse across revised retained mechanism cases.

    Match the full immutable case, declared graph/domains and fixed-row
    projection onto every possible ancestral input coordinate. Unchanged
    cases can reuse their exact sufficient terms and witness order; new or
    changed relevant rows force recomputation. Whole-family joins are still
    executed for the new case sequence. Budgets count entries/structural units
    rather than bytes. Single owner, no frozen-contract bypass support.
    """
    def __init__(self,*,max_entries=256,max_units=1000000,min_assignments=16,
                 max_join_entries=0,max_join_units=1000000,min_joins=64,reuse_computation_across_snapshots=False):
        if any(type(v) is not int or v<0 for v in (max_entries,max_units,max_join_entries,max_join_units)):raise ValueError('nonnegative mechanism workspace budgets required')
        if any(type(v) is not int or v<1 for v in (min_assignments,min_joins)):raise ValueError('positive reuse threshold required')
        if type(reuse_computation_across_snapshots) is not bool:raise ValueError('explicit snapshot reuse policy required')
        self.reuse_computation_across_snapshots=reuse_computation_across_snapshots
        self.max_entries=max_entries;self.max_units=max_units;self.min_assignments=min_assignments;self._cache=OrderedDict();self._units=0
        self.max_join_entries=max_join_entries;self.max_join_units=max_join_units;self.min_joins=min_joins
        self._join_cache=OrderedDict();self._join_units=0

    def clear(self):
        self._cache.clear();self._units=0;self._join_cache.clear();self._join_units=0

    def begin(self,family):
        search=begin_family_constraint_search(family);search._workspace=self
        return search

    def receipt(self,search):
        if type(search) is not MechanismConstraintSearch:raise ValueError('mechanism constraint search required')
        return MechanismReuseReceipt(search.progress(),search.reused_cases,search.reused_assignment_checks,len(self._cache),self._units,
                                     search.reused_term_joins,len(self._join_cache),self._join_units)

    def _prepare(self,case,projections):
        if not self.max_entries or not self.max_units or case.required<self.min_assignments:return False
        projection=_case_fixed_projection(case,projections)
        # Reuse computation, never evidence identity. Regime order, canonical
        # assignments/actions, domains, graph and all relevant fixed rows are
        # exact. The new search still constructs fresh case receipts.
        case_key=(tuple((r.observations,r.interventions) for r in case.case.regimes())
                  if self.reuse_computation_across_snapshots else case.case)
        key=(case_key,case.family.domains,case.family.parents,projection)
        case._reuse_key=key
        entry=self._cache.get(key)
        if entry is None:return False
        checked,tautology,terms,_=entry
        self._cache.move_to_end(key);case.checked=checked;case._tautology=tautology
        case._terms={frozenset(t.requirements):t.exogenous for t in terms}
        case._reuse_hit=True
        return True

    def _store(self,case,progress):
        key=getattr(case,'_reuse_key',None)
        if key is None or case.checked<self.min_assignments or getattr(case,'_reuse_hit',False) or progress.state not in ('COMPLETE','INCOMPATIBLE','TAUTOLOGY'):return
        # Conservative structural charge includes retained graph and row/witness cells.
        charge=1+sum(1+len(d) for _,d in case.family.domains)+sum(1+len(p) for _,p in case.family.parents)
        charge+=sum(1+len(inputs) for _,rows in key[-1] for inputs,_ in rows)
        charge+=sum(1+len(t.exogenous)+sum(2+len(inputs) for _,inputs,_ in t.requirements) for t in progress.terms)
        charge+=sum(1+len(r.observations)+len(r.interventions) for r in case.case.regimes())
        if charge>self.max_units:return
        prior=self._cache.pop(key,None)
        if prior is not None:self._units-=prior[-1]
        while self._cache and (len(self._cache)>=self.max_entries or self._units+charge>self.max_units):
            _,entry=self._cache.popitem(last=False);self._units-=entry[-1]
        self._cache[key]=(case.checked,case._tautology,progress.terms,charge);self._units+=charge


    def _prepare_join(self,left,case_id,right):
        # Exact ordered input identities, including case-witness order; a
        # previous result is not an authority to skip changed inputs.
        if not self.max_join_entries or not self.max_join_units or len(left)*len(right)<self.min_joins:return None,None
        if self.reuse_computation_across_snapshots:
            # All left terms carry witnesses in the same current case order.
            # Retain that order and world assignments in the computation key, but
            # not historical case identities. Rebind every output witness.
            ids=tuple(w.case_id for w in left[0][1])+(case_id,)
            if any(tuple(w.case_id for w in ws)!=ids[:-1] for _,ws in left):raise ValueError('join witness order changed')
            key=(tuple((req,tuple(w.exogenous for w in ws)) for req,ws in left),None,right)
        else:key=(left,case_id,right)
        entry=self._join_cache.get(key)
        if entry is None:return key,None
        self._join_cache.move_to_end(key)
        if key[1] is None:
            return key,tuple((req,tuple(MechanismCaseWitness(i,w) for i,w in zip(ids,worlds,strict=True))) for req,worlds in entry[0])
        return key,entry[0]

    def _store_join(self,key,joined):
        left,case_id,right=key;result=tuple(joined.items())
        if case_id is None:result=tuple((req,tuple(w.exogenous for w in ws)) for req,ws in result)
        def charge(rows):
            return sum(1+sum(2+len(inputs) for _,inputs,_ in req)+sum(1+len(w if case_id is None else w.exogenous) for w in witnesses)
                       for req,witnesses in rows)
        units=1+charge(left)+charge(result)+sum(1+len(t.exogenous)+sum(2+len(inputs) for _,inputs,_ in t.requirements) for t in right)
        if units>self.max_join_units:return
        prior=self._join_cache.pop(key,None)
        if prior is not None:self._join_units-=prior[1]
        while self._join_cache and (len(self._join_cache)>=self.max_join_entries or self._join_units+units>self.max_join_units):
            _,entry=self._join_cache.popitem(last=False);self._join_units-=entry[1]
        self._join_cache[key]=(result,units);self._join_units+=units


@dataclass(frozen=True)
class EvidenceMechanismRegime:
    label: str
    bindings: tuple
    interventions: tuple = ()

    def __post_init__(self):
        normalized=MechanismCase(self.label,(),interventions=self.interventions)
        if (type(self.bindings) is not tuple or not self.bindings or any(type(b) is not StructuralEvidenceBinding for b in self.bindings)
                or len({b.variable for b in self.bindings})!=len(self.bindings)):
            raise ValueError('unique typed regime bindings required')
        object.__setattr__(self,'interventions',normalized.interventions)


@dataclass(frozen=True)
class EvidenceMechanismFamily:
    name: str
    domains: tuple
    parents: tuple
    case_groups: tuple
    source_snapshot_digest: str
    projections: tuple
    alignment: object | None
    held_acknowledgement: tuple | None
    state: str
    family: MechanismFamily | None
    search: MechanismConstraintSearch | None
    fixed_equations: tuple = ()


def begin_evidence_mechanism_family(name,domains,parents,fabric,case_groups,*,routes=None,held_acknowledgement=None,workspace=None,fixed_equations=()):
    """Construct a declared mechanism family from exact retained evidence.

    Each tuple of regimes shares one latent world; distinct tuples do not.
    Bindings, graph, finite domains and interventions are caller premises.
    Fixed equations are declared mechanism premises, not observed cases.
    Any unresolved evidence blocks construction; missing coordinates remain
    unbound, not negative facts. Optional qualified alignment retains its full
    audit and requires acknowledgement before excluding held records.
    """
    if (type(case_groups) is not tuple or not case_groups or any(type(g) is not tuple or not g or
            any(type(r) is not EvidenceMechanismRegime for r in g) or len({r.label for r in g})!=len(g) for g in case_groups)
            or len({g[0].label for g in case_groups})!=len(case_groups)):
        raise ValueError('unique named groups of typed evidence regimes required')
    if workspace is not None and type(workspace) is not MechanismConstraintWorkspace:raise ValueError('typed mechanism workspace required')
    empty=form_mechanism_family(name,domains,parents,(),fixed_equations=fixed_equations);dom=dict(empty.domains)
    for group in case_groups:
        for regime in group:
            if any(b.variable not in dom for b in regime.bindings) or any(v not in dom or x not in dom[v] for v,x in regime.interventions):
                raise ValueError('regime coordinate outside declared family domain')
    if type(fabric) is not EvidenceFabric:raise ValueError('EvidenceFabric required')
    source=fabric.snapshot_digest;alignment=None
    if routes is not None:
        from UNIVERSAL_ALIGNMENT import align_fabric_qualified
        alignment=align_fabric_qualified(fabric,routes)
        if alignment.source_snapshot_digest!=source:raise ValueError('source changed during alignment')
        if held_acknowledgement is not None and (type(held_acknowledgement) is not tuple or len(held_acknowledgement)!=2 or
                held_acknowledgement[0]!=alignment_audit_digest(alignment) or type(held_acknowledgement[1]) is not str or
                not held_acknowledgement[1].strip() or not alignment.held):raise ValueError('explicit current held-audit acknowledgement and reason required')
        fabric=alignment.fabric
    elif held_acknowledgement is not None:raise ValueError('acknowledgement requires alignment')
    projections=project_structural_evidence_groups(fabric,tuple(r.bindings for g in case_groups for r in g))
    cursor=iter(projections);grouped=tuple(tuple(next(cursor) for _ in g) for g in case_groups)
    state=('HELD_ALIGNMENT' if alignment is not None and alignment.held and held_acknowledgement is None else
           'HELD_EVIDENCE' if any(p.state=='HELD_EVIDENCE' for p in projections) else
           'SEARCH_WITH_EXCLUDED_ALIGNMENT' if alignment is not None and alignment.held else 'SEARCH')
    family=search=None
    if state in ('SEARCH','SEARCH_WITH_EXCLUDED_ALIGNMENT'):
        cases=[]
        for group,ps in zip(case_groups,grouped):
            regimes=tuple(mechanism_case_from_evidence(r.label,p,interventions=tuple((v,CanonicalValue(x)) for v,x in r.interventions)) for r,p in zip(group,ps))
            first=regimes[0]
            cases.append(MechanismCase(first.label,tuple((v,CanonicalValue(x)) for v,x in first.observations),first.evidence_snapshot,first.evidence_projection,
                                       tuple((v,CanonicalValue(x)) for v,x in first.interventions),regimes[1:]))
        family=form_mechanism_family(name,domains,parents,tuple(cases),fixed_equations=empty.fixed_equations)
        search=begin_family_constraint_search(family) if workspace is None else workspace.begin(family)
    return EvidenceMechanismFamily(name,empty.domains,empty.parents,case_groups,source,grouped,alignment,held_acknowledgement,state,family,search,empty.fixed_equations)


_EVIDENCE_FAMILY_SCHEMA='UNIVERSAL_EVIDENCE_MECHANISM_FAMILY@1'


def checkpoint_evidence_mechanism_family(investigation,key):
    if type(investigation) is not EvidenceMechanismFamily:raise ValueError('evidence mechanism family required')
    held=investigation.state in ('HELD_ALIGNMENT','HELD_EVIDENCE')
    if (investigation.family is None)!=held or (investigation.search is None)!=held:
        raise ValueError('evidence mechanism family state changed')
    if not held and (investigation.search.family!=investigation.family or investigation.family.fixed_equations!=investigation.fixed_equations):
        raise ValueError('nested mechanism family changed')
    aligned=investigation.alignment is not None
    return _pack_checkpoint(_EVIDENCE_FAMILY_SCHEMA,{
        'name':investigation.name,'domains':investigation.domains,'parents':investigation.parents,
        'fixed_equations':[e.data() for e in investigation.fixed_equations],
        'groups':tuple(tuple((r.label,tuple(_binding_data(b) for b in r.bindings),r.interventions) for r in g) for g in investigation.case_groups),
        'source':investigation.source_snapshot_digest,'projections':tuple(tuple(_projection_digest(p) for p in g) for g in investigation.projections),
        'alignment_code':_alignment_source_pin() if aligned else None,'audit':alignment_audit_digest(investigation.alignment) if aligned else None,
        'ack':investigation.held_acknowledgement,'state':investigation.state,
        'family':None if held else investigation.family.id,'search':None if held else checkpoint_family_constraint(investigation.search,key).hex()},key)


def restore_evidence_mechanism_family(fabric,checkpoint,key,*,routes=None):
    """Rebind the exact evidence and declared regimes; restore the saved search.

    No completed case assignment or term join is replayed. Evidence projection,
    family construction and saved-witness validation are still performed.
    Held investigations remain held, never silently turned into empty cases.
    The optional process-local reuse workspace is not persisted.
    """
    data=_unpack_checkpoint(_EVIDENCE_FAMILY_SCHEMA,checkpoint,key)
    if type(fabric) is not EvidenceFabric or fabric.snapshot_digest!=data['source']:
        raise ValueError('mechanism evidence snapshot changed')
    if (routes is None)!=(data['alignment_code'] is None) or (routes is not None and data['alignment_code']!=_alignment_source_pin()):
        raise ValueError('mechanism alignment source changed')
    def binding(raw):
        v,entity,p,at,context,unit,modes=raw
        return StructuralEvidenceBinding(v,Entity(**entity),p,at,tuple(tuple(row) for row in context),unit,tuple(modes))
    groups=tuple(tuple(EvidenceMechanismRegime(label,tuple(binding(b) for b in bs),tuple((v,CanonicalValue(x)) for v,x in acts)) for label,bs,acts in g) for g in data['groups'])
    domains=tuple((v,tuple(CanonicalValue(x) for x in d)) for v,d in data['domains']);parents=tuple((v,tuple(ps)) for v,ps in data['parents'])
    fixed=tuple(Equation(e['target'],tuple(e['parents']),tuple((tuple(CanonicalValue(x) for x in inputs),CanonicalValue(out)) for inputs,out in e['table']))
                for e in data['fixed_equations'])
    if canonical([e.data() for e in fixed])!=canonical(data['fixed_equations']):raise ValueError('fixed equation representation changed')
    ack=None if data['ack'] is None else tuple(data['ack'])
    result=begin_evidence_mechanism_family(data['name'],domains,parents,fabric,groups,routes=routes,held_acknowledgement=ack,fixed_equations=fixed)
    actual=tuple(tuple(_projection_digest(p) for p in g) for g in result.projections)
    if (result.state!=data['state'] or actual!=tuple(tuple(g) for g in data['projections']) or
            (None if result.alignment is None else alignment_audit_digest(result.alignment))!=data['audit'] or
            (None if result.family is None else result.family.id)!=data['family']):
        raise ValueError('mechanism evidence projection or disposition changed')
    if (result.search is None)!=(data['search'] is None):raise ValueError('mechanism search state changed')
    if result.search is None:return result
    search=restore_family_constraint(result.family,bytes.fromhex(data['search']),key)
    return EvidenceMechanismFamily(result.name,result.domains,result.parents,result.case_groups,result.source_snapshot_digest,
                                   result.projections,result.alignment,result.held_acknowledgement,result.state,result.family,search,result.fixed_equations)

# ---------------------------------------------------------------------------
# Order 10 (R20) T49 — Domain-Free Motif, Role-Order, History Prerequisite & Rival Account Qualification
# ---------------------------------------------------------------------------
import hashlib as _u04_hashlib
import json as _u04_json
from types import MappingProxyType as _U04MappingProxy
from typing import Mapping, Sequence

_U04_PERSON_PROJECTION_TOKENS = frozenset({
    "personality",
    "psychometric",
    "affect",
    "appraisal",
    "preference",
    "motivation",
    "disposition",
    "trait",
    "ideology",
    "temperament",
    "mood",
    "interiority", "belief", "propensity", "attitude", "character", "psychological",
    "actor_owned", "actor_internal", "person_state", "internal_state",
})


def _u04_strict_str(val, label: str) -> str:
    if not isinstance(val, str) or not val.strip() or val != val.strip():
        raise ValueError(f"{label} must be a non-empty trimmed string")
    low = val.casefold().replace("-", "_").replace(" ", "_")
    for bad in _U04_PERSON_PROJECTION_TOKENS:
        if bad in low:
            raise ValueError(f"{label} projects structural prerequisite into personal attribute ({bad!r})")
    return val


def _u04_freeze(obj):
    if isinstance(obj, Mapping):
        return _U04MappingProxy({str(k): _u04_freeze(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))})
    if isinstance(obj, (list, tuple)):
        return tuple(_u04_freeze(x) for x in obj)
    if isinstance(obj, bool):
        return obj
    if isinstance(obj, int):
        return obj
    if isinstance(obj, str):
        return obj
    if obj is None:
        return None
    raise ValueError(f"Unsupported value type in structural profile: {type(obj).__name__}")


def _u04_unfreeze(obj):
    if isinstance(obj, Mapping):
        return {str(k): _u04_unfreeze(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, (list, tuple)):
        return [_u04_unfreeze(x) for x in obj]
    return obj


def _u04_canonical_json(payload) -> str:
    return _u04_json.dumps(_u04_unfreeze(payload), sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _u04_digest(payload_json: str) -> str:
    return _u04_hashlib.sha256(payload_json.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class StructuralPrerequisiteRivalProfile:
    motif_tag: str
    ordered_role_slots: tuple[tuple[str, str], ...]
    history_prerequisite_ids: tuple[str, ...]
    undefeated_account_ids: tuple[str, ...]
    eliminated_account_ids: tuple[str, ...]
    rival_discriminations: tuple[Mapping[str, object], ...]
    observation_json: str
    applicability_signature: str
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        m_tag = _u04_strict_str(self.motif_tag, "motif_tag")
        if not isinstance(self.ordered_role_slots, tuple) or not self.ordered_role_slots:
            raise ValueError("ordered_role_slots must be a non-empty tuple of (role, holder) pairs")
        norm_slots = []
        for idx, pair in enumerate(self.ordered_role_slots):
            if not isinstance(pair, tuple) or len(pair) != 2:
                raise ValueError(f"ordered_role_slots[{idx}] must be a 2-tuple")
            r_name = _u04_strict_str(pair[0], f"role[{idx}]")
            h_name = _u04_strict_str(pair[1], f"holder[{idx}]")
            norm_slots.append([r_name, h_name])
        if not isinstance(self.history_prerequisite_ids, tuple):
            raise ValueError("history_prerequisite_ids must be a tuple")
        prereqs = [_u04_strict_str(p, "history_prerequisite_id") for p in self.history_prerequisite_ids]
        if len(set(prereqs)) != len(prereqs):
            raise ValueError("duplicate history_prerequisite_ids")
        if not isinstance(self.undefeated_account_ids, tuple) or not isinstance(self.eliminated_account_ids, tuple):
            raise ValueError("account_ids must be tuples")
        undefeated = [_u04_strict_str(a, "undefeated_account_id") for a in self.undefeated_account_ids]
        eliminated = [_u04_strict_str(a, "eliminated_account_id") for a in self.eliminated_account_ids]
        if set(undefeated) & set(eliminated):
            raise ValueError("undefeated and eliminated account sets overlap")
        if not isinstance(self.rival_discriminations, tuple):
            raise ValueError("rival_discriminations must be a tuple")
        frozen_discs = tuple(_u04_freeze(d) for d in self.rival_discriminations)
        object.__setattr__(self, "rival_discriminations", frozen_discs)
        if len(set(undefeated)) != len(undefeated) or len(set(eliminated)) != len(eliminated):
            raise ValueError("account identifiers must be unique")
        canon_undefeated = sorted(undefeated)
        canon_eliminated = sorted(eliminated)
        obs = _u04_json.loads(self.observation_json)
        if (type(obs) is not dict or (eliminated and not obs)
                or self.observation_json != _u04_canonical_json(obs)):
            raise ValueError("canonical observations required for rival elimination")
        all_ids = sorted(canon_undefeated + canon_eliminated)
        if len(all_ids) < 2:
            raise ValueError("multiple distinct accounts required")
        pairs = [(a, b) for i, a in enumerate(all_ids) for b in all_ids[i + 1:]]
        if len(frozen_discs) != len(pairs):
            raise ValueError("incomplete pairwise evidence")
        for row, pair in zip(frozen_discs, pairs):
            if (not isinstance(row, Mapping) or set(row) != {"left_account_id", "right_account_id", "status",
                    "discriminated", "difference_count"} or (row["left_account_id"], row["right_account_id"]) != pair
                    or type(row["difference_count"]) is not int or row["difference_count"] < 0
                    or row["discriminated"] is not (row["difference_count"] > 0)):
                raise ValueError("invalid pairwise account evidence")
            if row["status"] in ("SCOPE_MISMATCH", "UNSEARCHED", "BOUNDED_INCOMPLETE"):
                if row["discriminated"]:
                    raise ValueError("unresolved comparison cannot discriminate")
                continue
            status = {(False, False): "ORDER_COMPATIBLE", (True, True): "BOTH_INCOMPATIBLE",
                      (True, False): "LEFT_INCOMPATIBLE", (False, True): "RIGHT_INCOMPATIBLE"}
            if (row["status"] != status[pair[0] in canon_eliminated, pair[1] in canon_eliminated]
                    or (row["status"] != "ORDER_COMPATIBLE" and row["discriminated"])):
                raise ValueError("comparison status disagrees with account disposition")
        app_Input = _u04_canonical_json({
            "motif_tag": m_tag,
            "ordered_role_slots": norm_slots,
            "history_prerequisite_ids": prereqs,
            "undefeated_account_ids": canon_undefeated,
        })
        expected_sig = _u04_digest(app_Input)
        if self.applicability_signature != expected_sig:
            raise ValueError("applicability_signature mismatch against structural fields")
        expected_payload = {
            "schema": "U04_STRUCTURAL_PREREQUISITE_RIVAL_PROFILE@1.0.0",
            "motif_tag": m_tag,
            "ordered_role_slots": norm_slots,
            "history_prerequisite_ids": prereqs,
            "undefeated_account_ids": canon_undefeated,
            "eliminated_account_ids": canon_eliminated,
            "observation_json": self.observation_json,
            "rival_discriminations": [_u04_unfreeze(d) for d in frozen_discs],
            "applicability_signature": expected_sig,
        }
        expected_json = _u04_canonical_json(expected_payload)
        if not isinstance(self.payload_json, str) or self.payload_json != expected_json:
            raise ValueError("payload_json does not match canonical structural profile fields")
        expected_hash = _u04_digest(expected_json)
        if not isinstance(self.content_hash, str) or self.content_hash != expected_hash:
            raise ValueError("content_hash mismatch against canonical payload_json")

    def material(self) -> Mapping[str, object]:
        return _u04_freeze(_u04_json.loads(self.payload_json))


def evaluate_structural_motif_and_rival_accounts(
    accounts: Sequence[StructuralAccount],
    observations: Mapping[str, object],
    scenarios: Sequence[ActionScenario],
    *,
    motif_tag: str,
    ordered_role_slots: Sequence[tuple[str, str]],
    history_prerequisite_ids: Sequence[str],
    causal_edge_credits: Sequence[str] = (),
    max_worlds: int = 256,
) -> StructuralPrerequisiteRivalProfile:
    """Evaluate ordered structural motif prerequisites and rival structural accounts without collapsing rivals."""
    if isinstance(max_worlds, bool) or not isinstance(max_worlds, int) or max_worlds <= 0:
        raise ValueError("max_worlds must be a positive integer")
    m_tag = _u04_strict_str(motif_tag, "motif_tag")
    if isinstance(ordered_role_slots, (str, bytes)) or not isinstance(ordered_role_slots, Sequence) or not ordered_role_slots:
        raise ValueError("ordered_role_slots must be a non-empty sequence of (role, holder) tuples")
    slots_list: list[tuple[str, str]] = []
    for idx, item in enumerate(ordered_role_slots):
        if isinstance(item, (str, bytes)) or not isinstance(item, Sequence) or len(item) != 2:
            raise ValueError(f"ordered_role_slots[{idx}] must be a 2-element sequence")
        slots_list.append((_u04_strict_str(item[0], f"role[{idx}]"), _u04_strict_str(item[1], f"holder[{idx}]")))
    if isinstance(history_prerequisite_ids, (str, bytes)) or not isinstance(history_prerequisite_ids, Sequence):
        raise ValueError("history_prerequisite_ids must be a sequence of strings")
    prereq_tuple = tuple(_u04_strict_str(p, "history_prerequisite_id") for p in history_prerequisite_ids)
    if len(set(prereq_tuple)) != len(prereq_tuple):
        raise ValueError("duplicate history_prerequisite_ids forbidden")
    if isinstance(causal_edge_credits, (str, bytes)) or not isinstance(causal_edge_credits, Sequence):
        raise ValueError("causal_edge_credits must be a sequence")
    credits = [_u04_strict_str(c, "causal_edge_credit") for c in causal_edge_credits]
    if len(set(credits)) != len(credits):
        raise ValueError("repeated causal counting of identical structural edge forbidden")
    if isinstance(accounts, (str, bytes)) or not isinstance(accounts, Sequence) or not accounts:
        raise ValueError("accounts must be a non-empty sequence of StructuralAccount")
    for acc in accounts:
        if not isinstance(acc, StructuralAccount):
            raise ValueError("every rival account must be a StructuralAccount instance")
    if not isinstance(observations, Mapping):
        raise ValueError("observations must be a mapping")
    if isinstance(scenarios, (str, bytes)) or not isinstance(scenarios, Sequence) or not scenarios:
        raise ValueError("scenarios must be a non-empty sequence of ActionScenario")

    norm_scenarios = []
    for _sc in scenarios:
        if type(_sc) is ActionScenario:
            _acts_map = {}
            for _k, _v in _sc.interventions:
                try:
                    _acts_map[_k] = _u04_json.loads(_v) if isinstance(_v, str) and _v.startswith(('"', '[', '{')) else _v
                except Exception:
                    _acts_map[_k] = _v
            norm_scenarios.append((_sc.label, _acts_map, tuple(_sc.outcomes)))
        elif type(_sc) is tuple and len(_sc) == 3:
            norm_scenarios.append(_sc)
        else:
            raise ValueError("each scenario must be an ActionScenario or (label, acts_dict, outcomes_tuple)")

    # Delegate directly to canonical begin_rival_prediction and abduce
    caller_accounts = tuple(accounts)
    if len({a.id for a in caller_accounts}) != len(caller_accounts):
        raise ValueError("duplicate rival StructuralAccount ids forbidden")
    sorted_accounts = tuple(sorted(caller_accounts, key=lambda a: a.id))
    observation_json = _u04_canonical_json({k: _val(v) for k, v in observations.items()})
    search = begin_rival_prediction(sorted_accounts, dict(observations), tuple(norm_scenarios), max_worlds=max_worlds)
    while search.progress().state == "UNSEARCHED":
        search.advance(max_worlds)
    prog = search.progress()

    undefeated_set: set[str] = set()
    eliminated_set: set[str] = set()
    for res in prog.accounts:
        if res.scope_issues:
            undefeated_set.add(res.account_id)
            continue
        ab_set = abduce(
            next(a for a in sorted_accounts if a.id == res.account_id),
            dict(observations),
            max_worlds=max_worlds,
        )
        # A finite prefix without a match and a vocabulary gap prove no contradiction.
        if observations and ab_set.complete and not ab_set.compatible_exogenous:
            eliminated_set.add(res.account_id)
        else:
            undefeated_set.add(res.account_id)
    undefeated = [a.id for a in caller_accounts if a.id in undefeated_set]
    eliminated = [a.id for a in caller_accounts if a.id in eliminated_set]
    canon_undefeated = sorted(undefeated)
    canon_eliminated = sorted(eliminated)

    disc_rows: list[Mapping[str, object]] = []
    for comp in search.comparisons():
        j_diff = comp.joint
        is_disc = bool(j_diff is not None and j_diff.status != "SAME_SUPPORT")
        diff_cnt = int(len(j_diff.left_only) + len(j_diff.right_only)) if j_diff is not None else 0
        disc_rows.append(_u04_freeze({
            "left_account_id": str(comp.left_account_id),
            "right_account_id": str(comp.right_account_id),
            "status": str(comp.status),
            "discriminated": is_disc,
            "difference_count": diff_cnt,
        }))

    app_sig = _u04_digest(_u04_canonical_json({
        "motif_tag": m_tag,
        "ordered_role_slots": [[r, h] for r, h in slots_list],
        "history_prerequisite_ids": list(prereq_tuple),
        "undefeated_account_ids": canon_undefeated,
    }))
    payload_obj = {
        "schema": "U04_STRUCTURAL_PREREQUISITE_RIVAL_PROFILE@1.0.0",
        "motif_tag": m_tag,
        "ordered_role_slots": [[r, h] for r, h in slots_list],
        "history_prerequisite_ids": list(prereq_tuple),
        "undefeated_account_ids": canon_undefeated,
        "eliminated_account_ids": canon_eliminated,
        "observation_json": observation_json,
        "rival_discriminations": [_u04_unfreeze(d) for d in disc_rows],
        "applicability_signature": app_sig,
    }
    p_json = _u04_canonical_json(payload_obj)
    return StructuralPrerequisiteRivalProfile(
        motif_tag=m_tag,
        ordered_role_slots=tuple(slots_list),
        history_prerequisite_ids=prereq_tuple,
        undefeated_account_ids=tuple(undefeated),
        eliminated_account_ids=tuple(eliminated),
        observation_json=observation_json,
        rival_discriminations=tuple(disc_rows),
        applicability_signature=app_sig,
        payload_json=p_json,
        content_hash=_u04_digest(p_json),
    )
