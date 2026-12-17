"""Learned historical formations become relational positions in actual Field.
No occupation-to-class labels, no inferred preferences or enacted withdrawal.
"""
from dataclasses import dataclass
from itertools import combinations
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C69_CONTROL_CONSTITUTION import compose
from C72_HISTORICAL_FORMATION import terminal_states


@dataclass(frozen=True)
class TerminalIntent:
    formation: object
    constitution: object
    warrant: str  # prospective schedule under the terminal modeled laws
    derivation: object | None = None


@dataclass(frozen=True)
class LineageTerminalIntent:
    family: object
    constitution: object
    warrant: str  # common prospective schedule, no choice of historical lineage
    derivation: object | None = None


@dataclass(frozen=True)
class LineageOrigin:
    lineage: tuple
    terminal_states: tuple


def lineage_dependencies(t):
    from C86_LINEAGE_DISCOVERY import source_dependencies, candidate_dependencies
    f=t.family;p=f.prepared
    return (t,f,p,*source_dependencies(p.search),*candidate_dependencies(p),*f.formations)


def _terminal_from_family(h,replayed,admitted,history_limits,*,prequalified=False,formation_ids=None):
    """Project only a same-operation, exact replay of ordinary native history."""
    from C72_HISTORICAL_FORMATION import Formation
    def plain(limits,keys):
        return limits is None or (type(limits) is dict and all(
            type(k) is str and k in keys and type(v) is int for k,v in limits.items()))
    eligible=(type(admitted) is tuple and type(h) is Formation and type(replayed) is Formation
        and h.intent is replayed.intent
        and (history_limits is None or (type(history_limits) is dict and all(
            type(k) is str and k in ('material_limits','gate_limits','state_budget','edge_budget')
            and (plain(v,('budget','alternative_budget')) if k=='material_limits' else
                 plain(v,('node_budget','alternative_budget','actor_budget')) if k=='gate_limits' else type(v) is int)
            for k,v in history_limits.items()))))
    if eligible:
        from C67_MATERIAL_DISCOVERY import _immutable_digest_value, _DigestFallback
        try:
            if not prequalified:_immutable_digest_value(h)
        except (_DigestFallback,RecursionError):pass
        else:
            # The caller has just independently reconstructed the exact
            # family with the same limits. Do not reuse a prior admission.
            if not (prequalified and formation_ids is not None and id(h) in formation_ids) and h not in admitted:
                raise DiscoveryHold('independent historical formation admission required')
            if h.state!='COMPATIBLE_BOUNDED_FORMATIONS':
                raise DiscoveryHold('no complete historical formation support')
            return tuple(h.states[-1][i] for i in sorted({i for i,_ in h.layers[-1]}))
    return terminal_states(h,admitted=admitted,**(history_limits or {}))


def fields(intent, *, admitted, history_limits=None, constitution_limits=None, lineage_limits=None):
    from C67_MATERIAL_DISCOVERY import _admission_contains
    contains=_admission_contains(admitted)
    if type(intent) not in (TerminalIntent,LineageTerminalIntent) or intent not in admitted or not intent.warrant:
        raise DiscoveryHold('unadmitted historically conditioned constitution')
    c=intent.constitution
    replayed=None
    if intent.derivation is not None:
        from C93_SITUATED_OPPORTUNITIES import _verify_with_family
        replayed=_verify_with_family(intent,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    plural=type(intent) is LineageTerminalIntent
    if plural:
        from C86_LINEAGE_DISCOVERY import Family, receive, identity
        f=intent.family
        prequalified=replayed is not None
        formation_ids=None
        if prequalified and type(admitted) is tuple and len(admitted)<=131072:
            # D115 has qualified the complete comparison domain, including
            # all Formation operands and all unrelated admission carriers.
            # Exact identity in this immutable tuple is a fresh membership
            # witness, not a cached positive result or a digest match.
            from C72_HISTORICAL_FORMATION import Formation
            formation_ids={id(x) for x in admitted if type(x) is Formation}
            cold_contains=contains
            def contains(value):
                return (type(value) is Formation and id(value) in formation_ids) or cold_contains(value)
        if (type(f) is not Family or f.state!='COMPATIBLE_LINEAGE_HISTORIES'
                or any(not contains(x) for x in lineage_dependencies(intent))):
            raise DiscoveryHold('incomplete or changed historical lineage family')
        if replayed is None:
            replayed=receive(f.prepared,admitted=admitted,lineage_limits=lineage_limits,
                             history_limits=history_limits)
        if replayed!=f:
            raise DiscoveryHold('incomplete or changed historical lineage family')
        if (type(f.formations) is tuple and type(replayed) is Family
                and type(replayed.formations) is tuple and len(f.formations)==len(replayed.formations)):
            origins=tuple((identity(h.intent),h,_terminal_from_family(h,new,admitted,history_limits,prequalified=prequalified,formation_ids=formation_ids))
                          for h,new in zip(f.formations,replayed.formations)
                          if h.state=='COMPATIBLE_BOUNDED_FORMATIONS')
        else:
            origins=tuple((identity(h.intent),h,terminal_states(h,admitted=admitted,**(history_limits or {})))
                          for h in f.formations if h.state=='COMPATIBLE_BOUNDED_FORMATIONS')
    else:
        if lineage_limits is not None:raise DiscoveryHold('lineage limits require a lineage family')
        h=intent.formation
        origins=(((),h,terminal_states(h,admitted=admitted,**(history_limits or {}))),)
    if not origins or len({key for key,_,_ in origins})!=len(origins):
        raise DiscoveryHold('empty or aliased historical lineage support')
    for _,h,_ in origins:
        m,g=h.discoveries[-1]
        if c.material!=m or any(b.discovery not in g for b in c.gates):
            raise DiscoveryHold('constitution not derived from terminal evidence')
    family=compose(c,admitted=admitted,**(constitution_limits or {}))
    if family.state!='COMPLETE_BOUNDED_PRODUCT_HYPOTHESIS':
        raise DiscoveryHold('incomplete terminal constitution')
    names={b.opportunity:b.discovery.premise.gate for b in c.gates}
    # D39 exact law index, reconciled with C87 plural lineage identities.
    # Keep every original state in its own lineage bucket and input order.
    from C67_MATERIAL_DISCOVERY import Recipe
    from C69_CONTROL_CONSTITUTION import GateRule
    from C72_HISTORICAL_FORMATION import State
    def canonical_recipes(rows):
        return type(rows) is tuple and all(type(r) is Recipe and type(r.practice) is str
            and type(r.resource) is str and type(r.uses) is int and type(r.yields) is int for r in rows)
    def canonical_rules(rows):
        return type(rows) is tuple and all(type(k) is str and type(v) is GateRule
            and type(v.coalitions) is tuple and all(type(a) is tuple and
            all(type(x) is str for x in a) for a in v.coalitions) for k,v in rows)
    indexed=all(type(s) is State and canonical_recipes(s.recipes) and canonical_rules(s.rules)
        and set(names.values())<=dict(s.rules).keys() for _,_,possible in origins for s in possible)
    indexed=indexed and all(canonical_recipes(x.recipes) and canonical_rules(x.rules)
        and tuple(k for k,_ in x.rules)==tuple(names) for x in family.cases)
    if indexed:
        by_law={}
        for key,_,possible in origins:
            index=by_law.setdefault(key,{})
            for s in possible:
                rules=dict(s.rules); law=(s.recipes,tuple((k,rules[g]) for k,g in names.items()))
                index.setdefault(law,[]).append(s)
    out=[];covered=set()
    for case in family.cases:
        support=[]
        for key,_,possible in origins:
            matches=(tuple(by_law[key].get((case.recipes,case.rules),())) if indexed else
                tuple(s for s in possible if s.recipes==case.recipes and all(
                    dict(s.rules)[names[k]]==v for k,v in case.rules)))
            if matches:
                support.append(LineageOrigin(key,matches) if plural else matches)
                covered.update((key,s) for s in matches)
        if support:out.append((case,tuple(support) if plural else support[0]))
    if covered!={(key,s) for key,_,possible in origins for s in possible}:
        raise DiscoveryHold('lost terminal historical alternative')
    if plural and any(not contains(x) for x in lineage_dependencies(intent)):
        raise DiscoveryHold('historical lineage admission changed during field construction')
    if intent.derivation is not None:
        from C93_SITUATED_OPPORTUNITIES import dependencies
        if any(not contains(x) for x in dependencies(intent.derivation)):
            raise DiscoveryHold('situated opportunity admission changed during field construction')
    return tuple(out)


@dataclass(frozen=True)
class Claim:
    key: str
    bearer: str
    alternatives: tuple[tuple[str, ...], ...]
    warrant: str  # independent modeled need/position/realization correspondence


@dataclass(frozen=True)
class PositionIntent:
    terminal: object  # terminal or independently composed C74 joined root
    claims: tuple[Claim, ...]
    withdrawals: tuple[tuple[str, ...], ...]
    warrant: str
    derivation: object | None = None


@dataclass(frozen=True)
class Circulation:
    activities: tuple
    gross: tuple  # (account resource, input, output); not ownership or net-only
    burdens: tuple
    vetoes: tuple
    unresolved: tuple


@dataclass(frozen=True)
class Position:
    claim: str
    routes: tuple[Circulation, ...]
    cuts: tuple | None
    state: str


@dataclass(frozen=True)
class CoalitionRead:
    withdrawn: tuple
    capacity: tuple
    maximal_guaranteed: tuple
    maximal_possible: tuple
    minimal_conflicts: tuple
    blocked_claims: tuple
    positions: tuple[Position, ...]


@dataclass(frozen=True)
class Case:
    recipes: tuple
    rules: tuple
    scope: tuple
    historical_states: tuple
    coalitions: tuple[CoalitionRead, ...]


@dataclass(frozen=True)
class Reading:
    intent: PositionIntent
    cases: tuple[Case, ...]
    state: str
    grade: str = 'RELATIONAL_MODELED_REPRODUCTION__NO_CLASS_ASSIGNMENT'


def _maximal(sets):
    return tuple(sorted((tuple(sorted(s)) for s in sets if not any(s<t for t in sets)),key=lambda x:(len(x),x)))


def _minimal(sets):
    return tuple(sorted((tuple(sorted(s)) for s in sets if not any(t<s for t in sets)),key=lambda x:(len(x),x)))


def _position(f,claim,w,route_budget,cut_budget):
    from mastra.field import minimal_hits
    routes={};complete=True
    for path in claim.alternatives:
        o=f.options(path,withdrawn=w,budget=route_budget,cut_budget=cut_budget)
        complete &= o.exhaustive
        for r in o.routes:routes[r.activities]=r
        if len(routes)>route_budget:complete=False;break
    keep=[r for a,r in routes.items() if not any(b<a for b in routes)]
    known=any(not r.unresolved for r in keep)
    status='UNSEARCHED' if not complete else 'FEASIBLE' if known else 'CONTINGENT' if keep else 'BLOCKED_IN_MODEL'
    cs=minimal_hits([r.vetoes for r in keep],cut_budget) if complete and known else None
    cuts=None if cs is None else tuple(sorted(tuple(sorted(c)) for c in cs))
    out=[]
    for r in sorted(keep,key=lambda x:tuple(sorted(x.activities))):
        gross={}
        for a in sorted(r.activities):
            rule=f.rules[a]
            for k in set(rule.uses)|set(rule.yields):
                u,y=gross.get(k,(0,0));gross[k]=(u+rule.uses.get(k,0),y+rule.yields.get(k,0))
        out.append(Circulation(tuple(sorted(r.activities)),tuple((k,*v) for k,v in sorted(gross.items())),
                               tuple(sorted(r.burdens.items())),tuple(sorted(r.vetoes)),tuple(sorted(r.unresolved))))
    return Position(claim.key,tuple(out),cuts,status)


def read(intent, *, admitted, history_limits=None, constitution_limits=None,
         subset_budget=4096, route_budget=128, cut_budget=2048, lineage_limits=None):
    if (type(intent) is not PositionIntent or intent not in admitted or not intent.warrant
            or not intent.claims or not intent.withdrawals or () not in intent.withdrawals
            or len({frozenset(w) for w in intent.withdrawals})!=len(intent.withdrawals)
            or not all(_nat(n) and n for n in (subset_budget,route_budget,cut_budget))):
        raise DiscoveryHold('unadmitted position inquiry or invalid bounds')
    claims=intent.claims
    if intent.derivation is not None:
        from C94_SITUATED_REPRODUCTION import verify
        verify(intent.derivation,intent.terminal,claims,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    if len({c.key for c in claims})!=len(claims):raise DiscoveryHold('duplicate claim identity')
    for c in claims:
        if (type(c) is not Claim or c not in admitted or not c.key or not c.bearer or not c.warrant
                or (not c.alternatives and intent.derivation is None) or len({frozenset(a) for a in c.alternatives})!=len(c.alternatives)
                or any(not a or len(set(a))!=len(a) for a in c.alternatives)):
            raise DiscoveryHold('unadmitted or invalid reproductive claim')
    from C70_CONSTITUTIVE_RECIPIENT import _root_fields
    from C74_INTERPENETRATION import JoinIntent
    if type(intent.terminal) not in (TerminalIntent,LineageTerminalIntent,JoinIntent):
        raise DiscoveryHold('unbound reproductive constitution')
    limits={k:v for k,v in (('history_limits',history_limits),('constitution_limits',constitution_limits),('lineage_limits',lineage_limits)) if v is not None}
    cases,controls=_root_fields(intent.terminal,admitted,limits)
    if any(len(set(w))!=len(w) or not set(w)<=controls for w in intent.withdrawals):
        raise DiscoveryHold('unbound controller withdrawal')
    if len(claims)>subset_budget.bit_length() or len(cases)*len(intent.withdrawals)*((1<<len(claims))-1)>subset_budget:
        return Reading(intent,(),'UNSEARCHED')
    rows=[];unknown=False
    def capacity(f,ds,w):
        live={k:paths for k,paths in ds.items() if paths}
        if live:return f.capacity(live,withdrawn=w)
        # All claims have no derived bounded course. The incumbent still checks
        # whether the withdrawn constitution is consistent, without claiming
        # any probe activity or need is realized.
        probe=f.capacity({"@C94:consistency":((next(iter(f.rules)),),)},withdrawn=w)
        return tuple(0 if v is not None else None for v in probe)
    for f,recipes,rules,hist in cases:
        if type(intent.terminal) is not JoinIntent:hist=hist[0][1]
        for c in claims:
            if any(not set(a)<=f.rules.keys() or not any(c.bearer in f.rules[k].parties for k in a) for a in c.alternatives):
                raise DiscoveryHold('unbound bearer or activity')
        ds={c.key:c.alternatives for c in claims};menus=[]
        for w in intent.withdrawals:
            # Owner capacity solves simultaneous role claims with alternative courses.
            # Compute exact feasible-set lattice; conflicts include higher-order ones.
            guaranteed={frozenset()};possible={frozenset()};blocked=set()
            for n in range(1,len(ds)+1):
                for keys in combinations(ds,n):
                    s=frozenset(keys)
                    if any(b<=s for b in blocked):continue
                    lo,hi=capacity(f,{k:ds[k] for k in keys},w)
                    unknown |= (lo==n)!=(hi==n)
                    if lo==n:guaranteed.add(s)
                    if hi==n:possible.add(s)
                    else:blocked.add(s)
            cap=capacity(f,ds,w)
            ps=tuple(_position(f,c,w,route_budget,cut_budget) for c in claims)
            unknown |= any(p.state in ('UNSEARCHED','CONTINGENT') or (p.state=='FEASIBLE' and p.cuts is None) for p in ps)
            menus.append(CoalitionRead(w,cap,_maximal(guaranteed),_maximal(possible),_minimal(blocked),
                                      tuple(sorted(k for k in ds if frozenset((k,)) in blocked)),ps))
        rows.append(Case(recipes,rules,f.scope,hist,tuple(menus)))
    if intent.derivation is not None:
        from C94_SITUATED_REPRODUCTION import dependencies
        if any(x not in admitted for x in dependencies(intent.derivation)):
            raise DiscoveryHold('situated need admission changed during position read')
    return Reading(intent,tuple(rows),'PARTIAL_RELATIONAL_SUPPORT' if unknown else 'COMPLETE_BOUNDED_RELATIONAL_SUPPORT')
