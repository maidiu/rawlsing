"""Inverse discovery of conjunctive/disjunctive institutional control.
Authorization records, not reports or material success, constrain a gate.
Compile compatible gates into existing MASTRA Field; no new authority issuer.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import product
from C67_MATERIAL_DISCOVERY import Discovery, Schedule, DiscoveryHold, digest, field_family, _nat


@dataclass(frozen=True)
class GatePremise:
    site: str
    regime: str
    gate: str
    as_of: int
    actors: tuple[str, ...]
    warrant: str  # deterministic monotone availability within this regime


@dataclass(frozen=True)
class Decision:
    key: str
    premise: GatePremise
    tick: int
    available: tuple[str, ...]
    authorized: bool
    receipt: str
    coverage: str  # complete exact availability census; authorization alone


@dataclass(frozen=True)
class GateRule:
    coalitions: tuple[tuple[str, ...], ...]  # inclusion-minimal winning coalitions

    def permits(self, available):
        have = set(available)
        return any(set(c) <= have for c in self.coalitions)


@dataclass(frozen=True)
class GateDiscovery:
    premise: GatePremise
    decisions: tuple[Decision, ...]
    alternatives: tuple[GateRule, ...]
    forced_yes: tuple[tuple[str, ...], ...]  # minimal observed positive cones
    forced_no: tuple[tuple[str, ...], ...]  # maximal observed negative cones
    state: str
    visited: int


def discover_gate(p, decisions, *, admitted, node_budget=100000, alternative_budget=4096, actor_budget=12):
    """Complete bounded monotone policy family by closure-propagating search.
    Unlike singleton credential recognition, a pair can be jointly sufficient
    without either member being sufficient. No inference from a failed action.
    """
    if (type(p) is not GatePremise or p not in admitted or not all((p.site,p.regime,p.gate,p.warrant))
            or type(p.as_of) is not int or not p.actors or not all(p.actors)
            or len(set(p.actors)) != len(p.actors)
            or not all(_nat(n) and n for n in (node_budget,alternative_budget,actor_budget))):
        raise DiscoveryHold('unadmitted or unbound control premise')
    ds = tuple(decisions); seen = set(); a = p.actors
    for d in ds:
        if (type(d) is not Decision or d not in admitted or d.premise != p or not d.key
                or d.key in seen or type(d.tick) is not int or d.tick > p.as_of
                or len(set(d.available)) != len(d.available) or not set(d.available) <= set(a)
                or type(d.authorized) is not bool or not d.receipt or not d.coverage):
            raise DiscoveryHold('unadmitted or incomplete authorization record')
        seen.add(d.key)
    def names(m): return tuple(v for i,v in enumerate(a) if m & (1<<i))
    def mask(c): return sum(1<<a.index(v) for v in c)
    pos = {mask(d.available) for d in ds if d.authorized}
    neg = {mask(d.available) for d in ds if not d.authorized}
    fy = tuple(names(m) for m in sorted(pos) if not any(n!=m and n&m==n for n in pos))
    fn = tuple(names(m) for m in sorted(neg) if not any(n!=m and n&m==m for n in neg))
    def result(rows,state,visited): return GateDiscovery(p,ds,tuple(rows),fy,fn,state,visited)
    # Contradiction is already exact without expanding the lattice.
    if any(x&y==x for x in pos for y in neg):
        return result((),'INCONSISTENT_MONOTONE_GATE',0)
    if len(a)>min(actor_budget,16):
        return result((),'UNSEARCHED',0)
    full = (1<<len(a))-1; universe = (1<<(full+1))-1
    @lru_cache(maxsize=2048)
    def cone(m, up):
        rest = full^m if up else m
        sub = rest; bits = 0
        while True:
            bits |= 1<<(m|sub if up else sub)
            if not sub: return bits
            sub = (sub-1)&rest
    yes = no = 0
    for m in pos: yes |= cone(m,True)
    for m in neg: no |= cone(m,False)
    stack = [(yes,no)]; rows = []; visited = 0
    while stack:
        if visited >= node_budget:
            return result(rows,'UNSEARCHED',visited)
        y,n = stack.pop(); visited += 1
        if y&n: continue
        unknown = universe & ~(y|n)
        if not unknown:
            if len(rows)>=alternative_budget:
                return result(rows,'UNSEARCHED',visited)
            wins = []
            left = y
            while left:
                bit = left & -left; left ^= bit; m = bit.bit_length()-1
                if not any(y & (1<<(m^(1<<i))) for i in range(len(a)) if m&(1<<i)):
                    wins.append(names(m))
            rows.append(GateRule(tuple(wins)))
            continue
        bit = unknown & -unknown; m = bit.bit_length()-1
        # Branch on the same unknown coalition; closure prevents duplicates.
        stack.append((y|cone(m,True),n)); stack.append((y,n|cone(m,False)))
    return result(rows,'IDENTIFIED_WITHIN_BOUNDS' if len(rows)==1 else 'PLURAL_WITHIN_BOUNDS',visited)


def revise_gate(old, new, *, admitted, **limits):
    if type(old) is not GateDiscovery or old not in admitted:
        raise DiscoveryHold('unadmitted prior control discovery')
    prior=discover_gate(old.premise,old.decisions,admitted=admitted,**limits)
    if prior!=old: raise DiscoveryHold('changed prior control discovery')
    after=discover_gate(old.premise,(*old.decisions,*new),admitted=admitted,**limits)
    if old.state!='UNSEARCHED' and not set(after.alternatives)<=set(old.alternatives):
        raise DiscoveryHold('expanded unchanged control hypothesis class')
    return prior,after


@dataclass(frozen=True)
class GateBinding:
    discovery: GateDiscovery
    opportunity: str
    grant_tick: int
    office: str
    warrant: str  # modeled use of this authorization at this opportunity


@dataclass(frozen=True)
class Constitution:
    material: Discovery
    schedule: Schedule
    gates: tuple[GateBinding, ...]
    warrant: str  # explicit product compatibility hypothesis, not independence proved


@dataclass(frozen=True)
class ControlledCase:
    recipes: tuple
    rules: tuple  # (opportunity, GateRule)
    field: object


@dataclass(frozen=True)
class ControlledFamily:
    constitution: Constitution
    cases: tuple[ControlledCase, ...]
    state: str


def compose(c, *, admitted, family_budget=4096, material_limits=None, gate_limits=None):
    """One actual material world per compatible recipe/gate combination.
    Material activities are not duplicated for rival permission channels.
    Each gate has a unique modeled standing account and prior grant actions.
    """
    from mastra.field import Activity, Field
    if (type(c) is not Constitution or c not in admitted or not c.warrant or not c.gates
            or not _nat(family_budget) or not family_budget):
        raise DiscoveryHold('unadmitted material-control constitution')
    ml,gl = dict(material_limits or {}),dict(gate_limits or {})
    p=c.material.premise; ops={o.key:o for o in c.schedule.opportunities}
    if len({b.opportunity for b in c.gates})!=len(c.gates):
        raise DiscoveryHold('multiple uncomposed gates on same opportunity')
    for b in c.gates:
        if (type(b) is not GateBinding or b not in admitted or b.discovery not in admitted
                or not b.office or not b.warrant or b.opportunity not in ops
                or type(b.grant_tick) is not int or not p.as_of<b.grant_tick<ops[b.opportunity].tick
                or (b.discovery.premise.site,b.discovery.premise.regime)!=(p.site,p.regime)
                or b.discovery.premise.as_of>p.as_of
                or b.discovery!=discover_gate(b.discovery.premise,b.discovery.decisions,admitted=admitted,**gl)
                or b.discovery.state=='UNSEARCHED'):
            raise DiscoveryHold('unadmitted, changed, nonprospective or incomplete gate binding')
    # The same admitted gate regime is one law throughout the field, not
    # a fresh random choice for each opportunity. Differently qualified
    # discoveries of that same law must first be reconciled.
    owners={}
    for b in c.gates:
        p0=b.discovery.premise
        key=(p0.site,p0.regime,p0.gate)
        if key in owners and owners[key]!=b.discovery:
            raise DiscoveryHold('conflicting discovery of one shared institutional gate')
        owners[key]=b.discovery
    unique=tuple(owners.values())
    materials=field_family(c.material,c.schedule,admitted=admitted,**ml)
    if not materials or any(not b.discovery.alternatives for b in c.gates):
        return ControlledFamily(c,(),'NO_COMPATIBLE_CONSTITUTION')
    count=len(materials)
    for d in unique: count*=len(d.alternatives)
    if count>family_budget: return ControlledFamily(c,(),'UNSEARCHED')
    rows=[]
    for recipes,base in materials:
        for selected in product(*(d.alternatives for d in unique)):
            chosen=dict(zip(unique,selected))
            rules=tuple(chosen[b.discovery] for b in c.gates)
            stocks=dict(base.initial); acts={k:replace(a,**{x:dict(getattr(a,x)) for x in
                  ('uses','yields','requires','burdens')}) for k,a in base.rules.items()}
            for b,rule in zip(c.gates,rules):
                key=b.opportunity; a=acts[key]
                tag='@C69:'+digest(b)+':'+digest(rule); token=tag+':standing'
                if token in stocks: raise DiscoveryHold('reserved generated standing collision')
                stocks[token]=0
                for i,coalition in enumerate(rule.coalitions):
                    grant=tag+':grant:'+str(i)
                    if grant in acts: raise DiscoveryHold('reserved grant identity collision')
                    parties=tuple(dict.fromkeys((b.office,*coalition)))
                    acts[grant]=Activity(grant,b.grant_tick,parties,tag,yields={token:1},veto=coalition)
                req=dict(a.requires); req[token]=1
                acts[key]=replace(a,source=a.source+':'+tag,requires=req)
            f=Field(*base.scope[:3],stocks,tuple(acts.values()),committed=base.obligations)
            rows.append(ControlledCase(recipes,tuple((b.opportunity,r) for b,r in zip(c.gates,rules)),f))
    return ControlledFamily(c,tuple(rows),'COMPLETE_BOUNDED_PRODUCT_HYPOTHESIS')
