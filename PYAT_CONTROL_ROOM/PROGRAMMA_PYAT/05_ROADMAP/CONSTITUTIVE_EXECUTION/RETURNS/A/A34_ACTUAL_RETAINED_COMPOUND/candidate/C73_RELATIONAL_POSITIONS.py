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


def fields(intent, *, admitted, history_limits=None, constitution_limits=None):
    if type(intent) is not TerminalIntent or intent not in admitted or not intent.warrant:
        raise DiscoveryHold('unadmitted historically conditioned constitution')
    f=intent.formation;c=intent.constitution
    possible=terminal_states(f,admitted=admitted,**(history_limits or {}))
    m,g=f.discoveries[-1]
    if c.material!=m or any(b.discovery not in g for b in c.gates):
        raise DiscoveryHold('constitution not derived from terminal evidence')
    family=compose(c,admitted=admitted,**(constitution_limits or {}))
    if family.state!='COMPLETE_BOUNDED_PRODUCT_HYPOTHESIS':
        raise DiscoveryHold('incomplete terminal constitution')
    names={b.opportunity:b.discovery.premise.gate for b in c.gates}
    # Both operands were rebuilt by their incumbent owners above. Index only
    # exact canonical immutable recipe/gate material. Historical states that
    # differ in a gate outside this schedule still remain distinct values in
    # the matching bucket; no coalescing of historical support.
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
        and set(names.values())<=dict(s.rules).keys() for s in possible)
    indexed=indexed and all(canonical_recipes(x.recipes) and canonical_rules(x.rules)
        and tuple(k for k,_ in x.rules)==tuple(names) for x in family.cases)
    if indexed:
        by_law={}
        for s in possible:
            rules=dict(s.rules); key=(s.recipes,tuple((k,rules[g]) for k,g in names.items()))
            by_law.setdefault(key,[]).append(s)
    out=[]; covered=set()
    for case in family.cases:
        matches=(tuple(by_law.get((case.recipes,case.rules),())) if indexed else
            tuple(s for s in possible if s.recipes==case.recipes and all(
                dict(s.rules)[names[k]]==v for k,v in case.rules)))
        if matches:out.append((case,matches));covered.update(matches)
    if covered!=set(possible):raise DiscoveryHold('lost terminal historical alternative')
    return tuple(out)


@dataclass(frozen=True)
class Claim:
    key: str
    bearer: str
    alternatives: tuple[tuple[str, ...], ...]
    warrant: str  # independent modeled need/position/realization correspondence


@dataclass(frozen=True)
class PositionIntent:
    terminal: TerminalIntent
    claims: tuple[Claim, ...]
    withdrawals: tuple[tuple[str, ...], ...]
    warrant: str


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
         subset_budget=4096, route_budget=128, cut_budget=2048):
    if (type(intent) is not PositionIntent or intent not in admitted or not intent.warrant
            or not intent.claims or not intent.withdrawals or () not in intent.withdrawals
            or len({frozenset(w) for w in intent.withdrawals})!=len(intent.withdrawals)
            or not all(_nat(n) and n for n in (subset_budget,route_budget,cut_budget))):
        raise DiscoveryHold('unadmitted position inquiry or invalid bounds')
    claims=intent.claims
    if len({c.key for c in claims})!=len(claims):raise DiscoveryHold('duplicate claim identity')
    for c in claims:
        if (type(c) is not Claim or c not in admitted or not c.key or not c.bearer or not c.warrant
                or not c.alternatives or len({frozenset(a) for a in c.alternatives})!=len(c.alternatives)
                or any(not a or len(set(a))!=len(a) for a in c.alternatives)):
            raise DiscoveryHold('unadmitted or invalid reproductive claim')
    cases=fields(intent.terminal,admitted=admitted,history_limits=history_limits,constitution_limits=constitution_limits)
    c0=intent.terminal.constitution
    controls={v for b in c0.gates for v in b.discovery.premise.actors}|{v for o in c0.schedule.opportunities for v in o.veto}
    if any(len(set(w))!=len(w) or not set(w)<=controls for w in intent.withdrawals):
        raise DiscoveryHold('unbound controller withdrawal')
    if len(claims)>subset_budget.bit_length() or len(cases)*len(intent.withdrawals)*((1<<len(claims))-1)>subset_budget:
        return Reading(intent,(),'UNSEARCHED')
    rows=[];unknown=False
    for case,hist in cases:
        f=case.field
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
                    lo,hi=f.capacity({k:ds[k] for k in keys},withdrawn=w)
                    unknown |= (lo==n)!=(hi==n)
                    if lo==n:guaranteed.add(s)
                    if hi==n:possible.add(s)
                    else:blocked.add(s)
            cap=f.capacity(ds,withdrawn=w)
            ps=tuple(_position(f,c,w,route_budget,cut_budget) for c in claims)
            unknown |= any(p.state in ('UNSEARCHED','CONTINGENT') or (p.state=='FEASIBLE' and p.cuts is None) for p in ps)
            menus.append(CoalitionRead(w,cap,_maximal(guaranteed),_maximal(possible),_minimal(blocked),
                                      tuple(sorted(k for k in ds if frozenset((k,)) in blocked)),ps))
        rows.append(Case(case.recipes,case.rules,f.scope,hist,tuple(menus)))
    return Reading(intent,tuple(rows),'PARTIAL_RELATIONAL_SUPPORT' if unknown else 'COMPLETE_BOUNDED_RELATIONAL_SUPPORT')
