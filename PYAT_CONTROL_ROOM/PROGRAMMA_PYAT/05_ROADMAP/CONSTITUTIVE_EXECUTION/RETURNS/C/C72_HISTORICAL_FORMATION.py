"""Discover bounded changes in gross reproduction AND collective authorization.
Exact layered graph, not a claimed actual chronology or fitted change-point score.
Independent cross-date identity and product hypothesis required.
"""
from dataclasses import dataclass
from itertools import product
from C67_MATERIAL_DISCOVERY import DiscoveryHold, discover, _nat
from C69_CONTROL_CONSTITUTION import discover_gate


@dataclass(frozen=True)
class GateEvidence:
    premise: object
    decisions: tuple


@dataclass(frozen=True)
class Epoch:
    tick: int
    material: object
    ledgers: tuple
    gates: tuple[GateEvidence, ...]
    warrant: str


@dataclass(frozen=True)
class HistoryIntent:
    site: str
    epochs: tuple[Epoch, ...]
    max_changes: int
    correspondence: str  # stable account/unit/practice/controller identities across dates
    product_warrant: str  # bounded independent material/control conjunction, not causal proof


@dataclass(frozen=True)
class State:
    recipes: tuple
    rules: tuple  # keyed by gate identity, not regime-specific receipt


@dataclass(frozen=True)
class Formation:
    intent: HistoryIntent
    discoveries: tuple  # exact material and gate families, including defeats/holds
    states: tuple  # local complete alternative sets
    layers: tuple  # reachable and end-extendible (state index, cumulative changes)
    edges: tuple  # exact successive layer edges, each pair a complete history transition
    minimum_changes: int | None
    path_count: int | None
    state: str
    grade: str = 'BOUNDED_COMPATIBLE_HISTORIES__NOT_ACTUAL_DETERMINATION'


def _identity(e):
    p=e.material
    resources=tuple(sorted((r.key,r.unit,r.account) for r in p.resources))
    domains=tuple(sorted((d.practice,d.resource,d.uses,d.yields) for d in p.domains))
    gates=tuple((g.premise.gate,g.premise.actors) for g in e.gates)
    return resources,domains,gates


def discover_history(intent, *, admitted, material_limits=None, gate_limits=None,
                     state_budget=4096, edge_budget=1000000):
    if (type(intent) is not HistoryIntent or intent not in admitted or not intent.site
            or not intent.epochs or not intent.correspondence or not intent.product_warrant
            or not _nat(intent.max_changes) or not _nat(state_budget) or not state_budget
            or not _nat(edge_budget) or not edge_budget):
        raise DiscoveryHold('unadmitted historical formation or invalid bounds')
    epochs=intent.epochs
    if any(type(e) is not Epoch or e not in admitted or not e.warrant or type(e.tick) is not int for e in epochs):
        raise DiscoveryHold('unadmitted historical epoch')
    if any(a.tick>=b.tick for a,b in zip(epochs,epochs[1:])):
        raise DiscoveryHold('historical observations not strictly dated')
    identity=_identity(epochs[0]); seen_l=set();seen_g=set(); discoveries=[];states=[];used=0
    for e in epochs:
        p=e.material
        if (p.site!=intent.site or e.tick>p.as_of or _identity(e)!=identity
                or any(row.tick!=e.tick or row.key in seen_l for row in e.ledgers)
                or len({g.premise.gate for g in e.gates})!=len(e.gates)):
            raise DiscoveryHold('changed historical identity, date or reused ledger')
        seen_l.update(r.key for r in e.ledgers)
        m=discover(p,e.ledgers,admitted=admitted,**(material_limits or {})); gs=[]
        for g in e.gates:
            if (type(g) is not GateEvidence or g not in admitted or g.premise.site!=intent.site
                    or g.premise.regime!=p.regime or e.tick>g.premise.as_of
                    or any(d.tick!=e.tick or d.key in seen_g for d in g.decisions)):
                raise DiscoveryHold('unadmitted or reused dated authorization evidence')
            seen_g.update(d.key for d in g.decisions)
            gs.append(discover_gate(g.premise,g.decisions,admitted=admitted,**(gate_limits or {})))
        discoveries.append((m,tuple(gs)))
    def result(status,layers=(),edges=(),minimum=None,count=None):
        return Formation(intent,tuple(discoveries),tuple(states),layers,edges,minimum,count,status)
    # A local independently witnessed contradiction defeats this hypothesis
    # class even if another date's search was exhausted.
    if any(m.state.startswith('INCONSISTENT') or any(g.state.startswith('INCONSISTENT') for g in gs)
           for m,gs in discoveries):
        return result('INCONSISTENT_DATED_HYPOTHESIS')
    if any(m.state=='UNSEARCHED' or any(g.state=='UNSEARCHED' for g in gs) for m,gs in discoveries):
        return result('UNSEARCHED')
    for m,gs in discoveries:
        n=len(m.alternatives)
        for g in gs:n*=len(g.alternatives)
        used+=n
        if used>state_budget:return result('UNSEARCHED')
        states.append(tuple(State(r,tuple((g.premise.gate,v) for g,v in zip(gs,rr)))
                            for r,rr in product(m.alternatives,product(*(g.alternatives for g in gs)))))
    # DP with exact change count. Index only incumbent exact state material:
    # no inferred equivalence and no path selection. The public edge budget
    # still charges every pair the old loop would have attempted, even when
    # we avoid actually comparing incompatible saturated transitions.
    layers=[tuple((i,0) for i in range(len(states[0])))];edges=[];work=0
    def canonical_state(s):
        from C67_MATERIAL_DISCOVERY import Recipe
        from C69_CONTROL_CONSTITUTION import GateRule
        return (type(s) is State and type(s.recipes) is tuple and type(s.rules) is tuple
                and all(type(r) is Recipe and type(r.practice) is str and type(r.resource) is str
                        and type(r.uses) is int and type(r.yields) is int for r in s.recipes)
                and all(type(g) is str and type(v) is GateRule and type(v.coalitions) is tuple
                        and all(type(c) is tuple and all(type(a) is str for a in c)
                                for c in v.coalitions) for g,v in s.rules))
    indexed=all(canonical_state(s) for row in states for s in row)
    for k in range(1,len(states)):
        es=[]; next_nodes=set(); current=states[k-1]; following=states[k]
        if indexed:
            equal={}
            for j,s in enumerate(following):equal.setdefault(s,[]).append(j)
            # Resolve equality once per distinct prior state index, not per
            # (state, cumulative-change-count, next-state) transition.
            matches={i:tuple(equal.get(current[i],())) for i in {i for i,_ in layers[-1]}}
        for i,c in layers[-1]:
            work+=len(following)
            if work>edge_budget:return result('UNSEARCHED')
            if indexed:
                same=matches[i]
                if c==intent.max_changes:
                    destinations=((j,c) for j in same)
                else:
                    same_set=set(same)
                    destinations=((j,c if j in same_set else c+1) for j in range(len(following)))
            else:
                destinations=((j,c+int(current[i]!=s)) for j,s in enumerate(following))
            for node in destinations:
                if node[1]<=intent.max_changes:
                    next_nodes.add(node);es.append(((i,c),node))
        if not next_nodes:return result('NO_HISTORY_WITHIN_CHANGE_BOUND')
        layers.append(tuple(sorted(next_nodes)));edges.append(tuple(es))
    # Backward prune dead prefixes. Each remaining path is compatible;
    # retain ALL, not only the most parsimonious.
    for k in range(len(edges)-1,-1,-1):
        live=set(layers[k+1]);edges[k]=tuple((a,b) for a,b in edges[k] if b in live)
        layers[k]=tuple(sorted({a for a,_ in edges[k]}))
    counts={n:1 for n in layers[0]}
    for es in edges:
        nxt={}
        for a,b in es:nxt[b]=nxt.get(b,0)+counts[a]
        counts=nxt
    return result('COMPATIBLE_BOUNDED_FORMATIONS',tuple(layers),tuple(edges),
                  min(c for _,c in layers[-1]),sum(counts.values()))


def terminal_states(formation, *, admitted, **limits):
    if type(formation) is not Formation or formation not in admitted:
        raise DiscoveryHold('independent historical formation admission required')
    if discover_history(formation.intent,admitted=admitted,**limits)!=formation:
        raise DiscoveryHold('changed historical formation')
    if formation.state!='COMPATIBLE_BOUNDED_FORMATIONS':
        raise DiscoveryHold('no complete historical formation support')
    return tuple(formation.states[-1][i] for i in sorted({i for i,_ in formation.layers[-1]}))
