"""Discover bounded changes in gross reproduction AND collective authorization.
Exact layered graph, not a claimed actual chronology or fitted change-point score.
Independent cross-date identity and product hypothesis required.
"""
from dataclasses import dataclass, replace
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
class Lineage:
    before: tuple[str, ...]
    after: tuple[str, ...]
    warrant: str  # independent relation-identity/formation correspondence


@dataclass(frozen=True)
class Continuity:
    before: int
    after: int
    resources: tuple[Lineage, ...]
    accounts: tuple[Lineage, ...]
    practices: tuple[Lineage, ...]
    gates: tuple[Lineage, ...]
    controllers: tuple[Lineage, ...]
    warrant: str


@dataclass(frozen=True)
class TransitionShape:
    before: int
    after: int
    changes: tuple  # admitted lineage and changed association witnesses
    # These are modeled structural changes, not observed event dates.


@dataclass(frozen=True)
class HistoryIntent:
    site: str
    epochs: tuple[Epoch, ...]
    max_changes: int
    correspondence: str  # stable account/unit/practice/controller identities across dates
    product_warrant: str  # bounded independent material/control conjunction, not causal proof
    continuities: tuple[Continuity, ...] = ()  # explicit evolving identities; legacy fixed identity otherwise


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
    identity_changes: tuple[TransitionShape, ...] = ()


def _identity(e):
    p=e.material
    resources=tuple(sorted((r.key,r.unit,r.account) for r in p.resources))
    domains=tuple(sorted((d.practice,d.resource,d.uses,d.yields) for d in p.domains))
    gates=tuple((g.premise.gate,g.premise.actors) for g in e.gates)
    return resources,domains,gates


def _vocabulary(e):
    return dict(resources={r.key for r in e.material.resources},
                accounts={r.account for r in e.material.resources},
                practices={d.practice for d in e.material.domains},
                gates={g.premise.gate for g in e.gates},
                controllers={a for g in e.gates for a in g.premise.actors})


def _lineages(groups, old, new, admitted, kind, *, contains=None):
    if contains is None:contains=lambda x:x in admitted
    left=set();right=set();mapping={};changes=[]
    for g in groups:
        if (type(g) is not Lineage or not contains(g) or not g.warrant
                or not (g.before or g.after) or len(set(g.before))!=len(g.before)
                or len(set(g.after))!=len(g.after) or not set(g.before)<=old or not set(g.after)<=new
                or left.intersection(g.before) or right.intersection(g.after)):
            raise DiscoveryHold('unadmitted, overlapping or unbound '+kind+' lineage')
        left.update(g.before);right.update(g.after)
        if len(g.before)==len(g.after)==1:mapping[g.before[0]]=g.after[0]
        else:changes.append((kind,g.before,g.after))
    if left!=old or right!=new:raise DiscoveryHold('incomplete '+kind+' lineage; no inferred retirement or birth')
    return mapping,changes


def _continuity(c, old, new, admitted, *, contains=None):
    if contains is None:contains=lambda x:x in admitted
    if (type(c) is not Continuity or not contains(c) or not c.warrant
            or (c.before,c.after)!=(old.tick,new.tick)):
        raise DiscoveryHold('unadmitted or mismatched historical continuity')
    ov,nv=_vocabulary(old),_vocabulary(new);maps={};changes=[]
    for kind in ov:
        maps[kind],delta=_lineages(getattr(c,kind),ov[kind],nv[kind],admitted,kind,contains=contains)
        changes.extend(delta)
    old_r={r.key:r for r in old.material.resources};new_r={r.key:r for r in new.material.resources}
    for a,b in maps['resources'].items():
        if old_r[a].unit!=new_r[b].unit:raise DiscoveryHold('continuing material resource changed unit without conversion')
        oa,na=old_r[a].account,new_r[b].account
        if maps['accounts'].get(oa)!=na:changes.append(('resource-account-association',(a,oa),(b,na)))
    og={g.premise.gate:g.premise for g in old.gates};ng={g.premise.gate:g.premise for g in new.gates}
    for a,b in maps['gates'].items():
        if {maps['controllers'].get(x) for x in og[a].actors}!=set(ng[b].actors):
            changes.append(('gate-controller-roster',(a,*og[a].actors),(b,*ng[b].actors)))
    return maps,TransitionShape(old.tick,new.tick,tuple(changes))


def _transport(state, maps, new):
    """Exact rename only for bijective, shape-conserving correspondence.
    No transfer of stock, entitlement, actual bearer or historical decision.
    """
    from C69_CONTROL_CONSTITUTION import GateRule
    recipes=tuple(sorted((replace(r,practice=maps['practices'][r.practice],resource=maps['resources'][r.resource])
                          for r in state.recipes),key=lambda r:(r.practice,r.resource)))
    by={maps['gates'][k]:v for k,v in state.rules};rules=[]
    for g in new.gates:
        p=g.premise;rule=by[p.gate];order={a:i for i,a in enumerate(p.actors)}
        coalitions=tuple(sorted((tuple(sorted((maps['controllers'][a] for a in c),key=order.get))
                                 for c in rule.coalitions),key=lambda c:sum(1<<order[a] for a in c)))
        rules.append((p.gate,GateRule(coalitions)))
    return State(recipes,tuple(rules))


def prior_identity(formation, k, kind, identity, available=()):
    """Resolve a comparable preceding relation from the admitted one-to-one
    lineage. A new/split/merged relation is not an old coefficient of zero.
    Call only after exact formation replay by the owning reader.
    """
    if not formation.intent.continuities:return identity,available
    c=formation.intent.continuities[k-1]
    def prior(groups,key):
        g=next((g for g in groups if key in g.after),None)
        if g is None or len(g.before)!=1 or len(g.after)!=1:
            raise DiscoveryHold('no comparable predecessor for emerged, split or merged relation')
        return g.before[0]
    if kind in ('uses','yields'):
        return (prior(c.practices,identity[0]),prior(c.resources,identity[1])),()
    gate=prior(c.gates,identity[0]);actors=tuple(prior(c.controllers,a) for a in available)
    old=next(g.premise for g in formation.intent.epochs[k-1].gates if g.premise.gate==gate)
    if not set(actors)<=set(old.actors):raise DiscoveryHold('no comparable preceding authorization availability')
    return (gate,),actors


def _material_replayer():
    """Completed local law search reuse; validate every original request."""
    from C67_MATERIAL_DISCOVERY import Discovery, _validate, _immutable_digest_value, _DigestFallback
    cache={}
    def replay(p,evidence,*,admitted,budget=100000,alternative_budget=4096):
        key=(id(p),id(evidence),budget,alternative_budget) if (
            type(evidence) is tuple and type(budget) is int and type(alternative_budget) is int) else None
        old=cache.get(key) if key is not None else None
        if old is not None and old[0] is p and old[1] is evidence:
            rows=tuple(evidence)
            _validate(p,rows,admitted)
            if not _nat(budget) or not budget or not _nat(alternative_budget) or not alternative_budget:
                raise DiscoveryHold('positive finite search budgets required')
            return Discovery(p,rows,*old[2])
        fresh=discover(p,evidence,admitted=admitted,budget=budget,alternative_budget=alternative_budget)
        if key is not None and len(cache)<4096 and fresh.state!='UNSEARCHED':
            # Only exact immutable source-native records can be pinned by
            # identity. No source or admission is inferred from a cache hit.
            try:_immutable_digest_value((p,evidence))
            except (_DigestFallback,RecursionError):pass
            else:cache[key]=(p,evidence,(fresh.alternatives,fresh.state,fresh.visited))
        return fresh
    return replay


def _history_family(intents,*,admitted,history_limits,reader):
    """One family's independently replayed histories; no cross-call state."""
    def plain_limits(limits,keys):
        return (limits is None or (type(limits) is dict and all(
            type(k) is str and k in keys and type(v) is int for k,v in limits.items())))
    # Preserve foreign/mutable admission behavior and nonstandard readers.
    if (type(admitted) is not tuple or reader is not discover_history or len(intents)<2
            or (history_limits is not None and (type(history_limits) is not dict
                or any(type(k) is not str or k not in ('material_limits','gate_limits','state_budget','edge_budget')
                       or (not plain_limits(v,('budget','alternative_budget') if k=='material_limits'
                                                else ('node_budget','alternative_budget','actor_budget'))
                           if k in ('material_limits','gate_limits') else type(v) is not int)
                       for k,v in history_limits.items())))):
        return tuple(reader(h,admitted=admitted,**(history_limits or {})) for h in intents)
    from C69_CONTROL_CONSTITUTION import _gate_replayer
    from C67_MATERIAL_DISCOVERY import _admission_contains
    material_reader=_material_replayer();gate_reader=_gate_replayer()
    contains=_admission_contains(admitted)
    return tuple(_discover_history(h,admitted=admitted,material_reader=material_reader,
                                  gate_reader=gate_reader,contains=contains,**(history_limits or {})) for h in intents)


def discover_history(intent, *, admitted, material_limits=None, gate_limits=None,
                     state_budget=4096, edge_budget=1000000):
    return _discover_history(intent,admitted=admitted,material_limits=material_limits,
                    gate_limits=gate_limits,state_budget=state_budget,edge_budget=edge_budget,
                    material_reader=discover,gate_reader=discover_gate)


def _discover_history(intent, *, admitted, material_limits=None, gate_limits=None,
                     state_budget=4096, edge_budget=1000000,material_reader,gate_reader,contains=None):
    if contains is None:contains=lambda x:x in admitted
    if (type(intent) is not HistoryIntent or not contains(intent) or not intent.site
            or not intent.epochs or not intent.correspondence or not intent.product_warrant
            or not _nat(intent.max_changes) or not _nat(state_budget) or not state_budget
            or not _nat(edge_budget) or not edge_budget):
        raise DiscoveryHold('unadmitted historical formation or invalid bounds')
    epochs=intent.epochs
    if any(type(e) is not Epoch or not contains(e) or not e.warrant or type(e.tick) is not int for e in epochs):
        raise DiscoveryHold('unadmitted historical epoch')
    if any(a.tick>=b.tick for a,b in zip(epochs,epochs[1:])):
        raise DiscoveryHold('historical observations not strictly dated')
    identity=_identity(epochs[0]); shapes=(); transports=()
    if intent.continuities:
        if len(intent.continuities)!=len(epochs)-1:raise DiscoveryHold('incomplete adjacent historical continuities')
        changes=tuple(_continuity(c,a,b,admitted,contains=contains) for c,a,b in zip(intent.continuities,epochs,epochs[1:]))
        transports=tuple(m for m,_ in changes);shapes=tuple(x for _,x in changes)
    seen_l=set();seen_g=set(); discoveries=[];states=[];used=0
    for e in epochs:
        p=e.material
        if (p.site!=intent.site or e.tick>p.as_of or (not intent.continuities and _identity(e)!=identity)
                or any(row.tick!=e.tick or row.key in seen_l for row in e.ledgers)
                or len({g.premise.gate for g in e.gates})!=len(e.gates)):
            raise DiscoveryHold('changed historical identity, date or reused ledger')
        seen_l.update(r.key for r in e.ledgers)
        m=material_reader(p,e.ledgers,admitted=admitted,**(material_limits or {})); gs=[]
        for g in e.gates:
            if (type(g) is not GateEvidence or not contains(g) or g.premise.site!=intent.site
                    or g.premise.regime!=p.regime or e.tick>g.premise.as_of
                    or any(d.tick!=e.tick or d.key in seen_g for d in g.decisions)):
                raise DiscoveryHold('unadmitted or reused dated authorization evidence')
            seen_g.update(d.key for d in g.decisions)
            gs.append(gate_reader(g.premise,g.decisions,admitted=admitted,**(gate_limits or {})))
        discoveries.append((m,tuple(gs)))
    def result(status,layers=(),edges=(),minimum=None,count=None):
        return Formation(intent,tuple(discoveries),tuple(states),layers,edges,minimum,count,status,identity_changes=shapes)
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
        # A birth/death/split/merge/changed association is a modeled
        # structural transition. Pure renaming compares transported exact
        # laws; it is not itself a change in the relation.
        shape_change=bool(shapes and shapes[k-1].changes)
        if transports and not shape_change:
            current=tuple(_transport(s,transports[k-1],epochs[k]) for s in current)
        if indexed and not shape_change:
            equal={}
            for j,s in enumerate(following):equal.setdefault(s,[]).append(j)
            # Resolve equality once per distinct prior state index, not per
            # (state, cumulative-change-count, next-state) transition.
            matches={i:tuple(equal.get(current[i],())) for i in {i for i,_ in layers[-1]}}
        for i,c in layers[-1]:
            work+=len(following)
            if work>edge_budget:return result('UNSEARCHED')
            if shape_change:
                destinations=((j,c+1) for j in range(len(following)))
            elif indexed:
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
