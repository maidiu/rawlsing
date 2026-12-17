"""Aligned finite joint historical DAGs under separately admitted dated evidence.
No endpoint-to-path inference, actual clock synchronization or path weighting.
"""
from dataclasses import dataclass
from itertools import product
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C73_RELATIONAL_POSITIONS import LineageTerminalIntent
from C86_LINEAGE_DISCOVERY import identity
from C89_JOINT_HISTORY_DISCOVERY import Prepared as TerminalSupport, dependencies as terminal_dependencies, prepare as terminal_prepare, _search as terminal_search
from C74_INTERPENETRATION import HistoricalCompatibility


@dataclass(frozen=True)
class Cut:
    ticks: tuple[int, ...]  # one exact local epoch per component, in order
    warrant: str  # independently admitted modeled temporal alignment


@dataclass(frozen=True)
class Feature:
    component: str
    kind: str  # gross-use, gross-yield, authorization, cumulative-changes, transition-change
    selector: tuple
    warrant: str


@dataclass(frozen=True)
class Evidence:
    key: str
    cut: int  # index in independently admitted aligned cuts
    features: tuple[Feature, ...]
    allowed: tuple[tuple[int, ...], ...]
    receipt: str
    warrant: str


@dataclass(frozen=True)
class Search:
    terminal: TerminalSupport
    cuts: tuple[Cut, ...]
    evidence: tuple[Evidence, ...]
    warrant: str


@dataclass(frozen=True)
class Graph:
    origin: object  # exact C88 JointOrigin
    layers: tuple  # tuples of joint (local state index, cumulative change count) nodes
    edges: tuple
    path_count: int  # exact count, not probability or mass


@dataclass(frozen=True)
class Prepared:
    search: Search
    graphs: tuple[Graph, ...]  # includes defeated terminal tuples with zero paths
    rows: tuple  # exact supported terminal projection
    visited_nodes: int
    visited_edges: int
    node_budget: int
    edge_budget: int
    state: str
    grade: str = 'DERIVED_ALIGNED_JOINT_HISTORY_SUPPORT__EXTERNAL_ADMISSION_REQUIRED'


def dependencies(p):
    s=p.search
    return (p,s,*terminal_dependencies(s.terminal),*s.cuts,
            *(x for e in s.evidence for x in (e,*e.features)))


def _formation(component,point):
    t=component.terminal
    if type(t) is LineageTerminalIntent:
        hits=tuple(f for f in t.family.formations if f.state=='COMPATIBLE_BOUNDED_FORMATIONS'
                   and identity(f.intent)==point.lineage)
        if len(hits)!=1:raise DiscoveryHold('unbound trajectory lineage')
        return hits[0]
    if point.lineage is not None:raise DiscoveryHold('changed single-history trajectory origin')
    return t.formation


def _formation_reader():
    """Operation-local exact structural lookup; never an admission receipt."""
    from C72_HISTORICAL_FORMATION import Formation, HistoryIntent, Continuity, Lineage
    from C86_LINEAGE_DISCOVERY import Family, KINDS
    from C74_INTERPENETRATION import Component, OriginChoice
    tables={};remaining=131072
    def key_ok(x):
        return type(x) in (int,str) or (type(x) is tuple and all(key_ok(v) for v in x))
    def qualifies(f):
        if type(f) is not Formation or type(f.state) is not str:return False
        if f.state!='COMPATIBLE_BOUNDED_FORMATIONS':return True
        h=f.intent
        if type(h) is not HistoryIntent or type(h.continuities) is not tuple:return False
        for c in h.continuities:
            if type(c) is not Continuity or type(c.before) is not int or type(c.after) is not int:return False
            for k in KINDS:
                groups=getattr(c,k)
                if type(groups) is not tuple:return False
                for g in groups:
                    if (type(g) is not Lineage or type(g.before) is not tuple or type(g.after) is not tuple
                            or any(type(v) is not str for v in (*g.before,*g.after))):return False
        return True
    def read(component,point):
        nonlocal remaining
        if type(component) is not Component or type(point) is not OriginChoice:return _formation(component,point)
        t=component.terminal
        if type(t) is not LineageTerminalIntent or type(t.family) is not Family:return _formation(component,point)
        try:
            if not key_ok(point.lineage):return _formation(component,point)
        except RecursionError:return _formation(component,point)
        forms=t.family.formations
        if type(forms) is not tuple or len(forms)<16:return _formation(component,point)
        k=id(t)
        if k not in tables:
            if len(tables)>=128 or len(forms)>remaining:return _formation(component,point)
            # Validate only identity-bearing structure, not irrelevant state payloads.
            # No foreign equality or hash during qualification.
            try:qualified=all(qualifies(f) for f in forms)
            except AttributeError:qualified=False
            if not qualified:
                tables[k]=(t,forms,None)
            else:
                index={}
                for f in forms:
                    if f.state=='COMPATIBLE_BOUNDED_FORMATIONS':
                        index.setdefault(identity(f.intent),[]).append(f)
                tables[k]=(t,forms,index);remaining-=len(forms)
        owner,original,index=tables[k]
        if owner is not t or original is not forms or index is None:return _formation(component,point)
        hits=index.get(point.lineage,())
        if len(hits)!=1:raise DiscoveryHold('unbound trajectory lineage')
        return hits[0]
    return read


def _state_value(feature,formation,k,node):
    state=formation.states[k][node[0]];epoch=formation.intent.epochs[k]
    if feature.kind=='cumulative-changes':
        if feature.selector:raise DiscoveryHold('unbound cumulative change selector')
        return node[1]
    if feature.kind=='transition-change':
        if feature.selector or not k:raise DiscoveryHold('transition evidence requires a preceding aligned cut')
        return None
    if feature.kind in ('gross-use','gross-yield'):
        rows=tuple(r for r in state.recipes if (r.practice,r.resource)==feature.selector)
        if len(rows)!=1:raise DiscoveryHold('unknown dated gross relation; no inferred zero')
        return rows[0].uses if feature.kind=='gross-use' else rows[0].yields
    if feature.kind=='authorization':
        if len(feature.selector)!=2:raise DiscoveryHold('invalid dated authorization selector')
        gate,available=feature.selector;rules=dict(state.rules)
        ps=tuple(g.premise for g in epoch.gates if g.premise.gate==gate)
        if (len(ps)!=1 or gate not in rules or type(available) is not tuple
                or len(set(available))!=len(available) or not set(available)<=set(ps[0].actors)):
            raise DiscoveryHold('unknown dated authorization relation')
        return int(rules[gate].permits(available))
    raise DiscoveryHold('unknown dated historical feature')


def _search(s,domains,*,admitted,node_budget,edge_budget):
    if (type(s) is not Search or s not in admitted or not s.warrant or not s.cuts or not s.evidence
            or not all(_nat(n) and n for n in (node_budget,edge_budget))):
        raise DiscoveryHold('unadmitted aligned historical search or invalid limits')
    p=s.terminal
    if (type(p) is not TerminalSupport or p.state!='COMPLETE_BOUNDED_JOINT_SUPPORT' or p.domains!=domains
            or any(x not in admitted for x in terminal_dependencies(p))
            or terminal_search(p.search,domains,admitted=admitted,node_budget=p.node_budget,row_budget=p.row_budget)!=p):
        raise DiscoveryHold('changed or incomplete terminal support')
    components=p.search.components;ix={c.identities.component:i for i,c in enumerate(components)}
    if any(type(cut) is not Cut or cut not in admitted or not cut.warrant or len(cut.ticks)!=len(components)
           or not all(type(t) is int for t in cut.ticks) for cut in s.cuts):
        raise DiscoveryHold('unadmitted temporal alignment')
    # Require a total order-preserving alignment of every local epoch. This
    # bounded operator does not infer skipped dates or interpolate transitions.
    for i,c in enumerate(components):
        t=c.terminal
        epochs=t.family.prepared.search.epochs if type(t) is LineageTerminalIntent else t.formation.intent.epochs
        if tuple(cut.ticks[i] for cut in s.cuts)!=tuple(e.tick for e in epochs):
            raise DiscoveryHold('incomplete or changed local epoch alignment')
    formation=_formation_reader()
    by_cut=[[] for _ in s.cuts];keys=set()
    for e in s.evidence:
        if (type(e) is not Evidence or e not in admitted or not e.key or e.key in keys or not e.warrant or not e.receipt
                or not _nat(e.cut) or e.cut>=len(s.cuts) or not e.features or len(set(e.features))!=len(e.features)
                or len(set(e.allowed))!=len(e.allowed) or any(len(r)!=len(e.features) or not all(_nat(v) for v in r) for r in e.allowed)):
            raise DiscoveryHold('unadmitted or invalid dated joint evidence')
        keys.add(e.key)
        for j,f in enumerate(e.features):
            if type(f) is not Feature or f not in admitted or not f.warrant or f.component not in ix:
                raise DiscoveryHold('unadmitted dated feature')
            if f.kind in ('transition-change','authorization') and any(r[j]>1 for r in e.allowed):
                raise DiscoveryHold('nonboolean dated relation value')
            # Validate every local domain, even if terminal joint support is empty
            # or another constraint already defeats the history.
            for point in domains[ix[f.component]]:
                h=formation(components[ix[f.component]],point)
                _state_value(f,h,e.cut,h.layers[e.cut][0])
        by_cut[e.cut].append(e)
    graphs=[];vn=ve=0
    def finish(stopped):
        return Prepared(s,() if stopped else tuple(graphs),() if stopped else tuple(g.origin for g in graphs if g.path_count),
                        vn,ve,node_budget,edge_budget,'UNSEARCHED' if stopped else 'COMPLETE_BOUNDED_JOINT_TRAJECTORIES')
    for row in p.rows:
        hs=tuple(formation(c,q) for c,q in zip(components,row.choices));n=len(s.cuts)
        cache={}
        def valid(k,dest,src=None):
            for e in by_cut[k]:
                vals=[]
                for f in e.features:
                    i=ix[f.component];node=dest[i]
                    if f.kind=='transition-change':v=node[1]-src[i][1]
                    else:
                        key=(f,k,node)
                        if key not in cache:cache[key]=_state_value(f,hs[i],k,node)
                        v=cache[key]
                    vals.append(v)
                if tuple(vals) not in e.allowed:return False
            return True
        first=[]
        for node in product(*(h.layers[0] for h in hs)):
            if vn>=node_budget:return finish(True)
            vn+=1
            if n==1 and any(h.states[0][q[0]]!=o.terminal_state for h,q,o in zip(hs,node,row.choices)):continue
            if valid(0,node):first.append(node)
        layers=[tuple(first)];edges=[]
        for k in range(1,n):
            outgoing=[]
            for h in hs:
                d={}
                for a,b in h.edges[k-1]:d.setdefault(a,[]).append(b)
                outgoing.append(d)
            following=set();es=[]
            for src in layers[-1]:
                for dest in product(*(d.get(a,()) for d,a in zip(outgoing,src))):
                    if ve>=edge_budget:return finish(True)
                    ve+=1
                    if k==n-1 and any(h.states[k][q[0]]!=o.terminal_state for h,q,o in zip(hs,dest,row.choices)):continue
                    if not valid(k,dest,src):continue
                    if dest not in following:
                        if vn>=node_budget:return finish(True)
                        vn+=1;following.add(dest)
                    es.append((src,dest))
            layers.append(tuple(sorted(following)));edges.append(tuple(es))
            if not following:break
        if len(layers)!=n or not layers[-1]:graphs.append(Graph(row,(),(),0));continue
        for k in range(len(edges)-1,-1,-1):
            live=set(layers[k+1]);edges[k]=tuple((a,b) for a,b in edges[k] if b in live)
            layers[k]=tuple(sorted({a for a,_ in edges[k]}))
        counts={q:1 for q in layers[0]}
        for es in edges:
            nxt={}
            for a,b in es:nxt[b]=nxt.get(b,0)+counts[a]
            counts=nxt
        graphs.append(Graph(row,tuple(layers),tuple(edges),sum(counts.values())))
    return finish(False)


def prepare(s,*,admitted,history_limits=None,constitution_limits=None,lineage_limits=None,node_budget=100000,edge_budget=1000000):
    if type(s) is not Search or s not in admitted or type(s.terminal) is not TerminalSupport:
        raise DiscoveryHold('unadmitted joint trajectory search')
    p=s.terminal
    actual=terminal_prepare(p.search,admitted=admitted,history_limits=history_limits,constitution_limits=constitution_limits,
                            lineage_limits=lineage_limits,node_budget=p.node_budget,row_budget=p.row_budget)
    if actual!=p:raise DiscoveryHold('changed terminal support')
    return _search(s,actual.domains,admitted=admitted,node_budget=node_budget,edge_budget=edge_budget)


def receive(p,*,admitted,warrant,history_limits=None,constitution_limits=None,lineage_limits=None):
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_JOINT_TRAJECTORIES' or not warrant
            or any(x not in admitted for x in dependencies(p))
            or prepare(p.search,admitted=admitted,history_limits=history_limits,constitution_limits=constitution_limits,
                       lineage_limits=lineage_limits,node_budget=p.node_budget,edge_budget=p.edge_budget)!=p):
        raise DiscoveryHold('incomplete or changed joint trajectories')
    return HistoricalCompatibility(p.rows,warrant,p)


def verify(relation,components,domains,*,admitted):
    p=relation.derivation
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_JOINT_TRAJECTORIES'
            or p.search.terminal.search.components!=components or p.rows!=relation.rows
            or any(x not in admitted for x in dependencies(p))
            or _search(p.search,domains,admitted=admitted,node_budget=p.node_budget,edge_budget=p.edge_budget)!=p):
        raise DiscoveryHold('changed or unadmitted trajectory derivation')
