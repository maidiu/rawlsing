"""Evidence-directed discrimination of joint trajectories, not path selection.
An offer is independently warranted access to an exact joint dated feature
receipt; it is not an observation, local knowledge, or an independent draw.
"""
from dataclasses import dataclass
from itertools import product
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C83_HISTORICAL_INQUIRY import _minimal
from C90_JOINT_TRAJECTORIES import Prepared, Feature, prepare, dependencies, _formation, _state_value


@dataclass(frozen=True)
class Target:
    key: str
    cut: int
    feature: Feature
    warrant: str


@dataclass(frozen=True)
class Offer:
    key: str
    cut: int
    features: tuple[Feature, ...]  # one indivisible joint archive receipt
    warrant: str  # independently available exact measurement, not evidence of its value


@dataclass(frozen=True)
class Inquiry:
    trajectories: Prepared
    targets: tuple[Target, ...]
    offers: tuple[Offer, ...]
    warrant: str


@dataclass(frozen=True)
class Counterhistory:
    left_origin: object
    right_origin: object
    left: tuple
    right: tuple
    separating: tuple[str, ...]


@dataclass(frozen=True)
class Plan:
    inquiry: Inquiry
    values: tuple  # (target, exact supported values)
    packages: tuple | None
    obligations: tuple[Counterhistory, ...]
    counterhistory: Counterhistory | None
    visited: int
    peak: int
    pair_budget: int
    frontier_budget: int
    package_budget: int
    state: str
    grade: str = 'BOUNDED_JOINT_ARCHIVAL_DISCRIMINATION__NO_HISTORY_SELECTION'


def inquiry_dependencies(q):
    return (q,*dependencies(q.trajectories),*(x for t in q.targets for x in (t,t.feature)),
            *(x for o in q.offers for x in (o,*o.features)))


def plan(q,*,admitted,history_limits=None,constitution_limits=None,lineage_limits=None,
         pair_budget=500000,frontier_budget=65536,package_budget=4096):
    if (type(q) is not Inquiry or q not in admitted or not q.warrant or not q.targets
            or type(q.trajectories) is not Prepared or q.trajectories.state!='COMPLETE_BOUNDED_JOINT_TRAJECTORIES'
            or not all(_nat(n) and n for n in (pair_budget,frontier_budget,package_budget))
            or any(x not in admitted for x in inquiry_dependencies(q))):
        raise DiscoveryHold('unadmitted joint historical inquiry')
    p=q.trajectories
    if prepare(p.search,admitted=admitted,history_limits=history_limits,constitution_limits=constitution_limits,
               lineage_limits=lineage_limits,node_budget=p.node_budget,edge_budget=p.edge_budget)!=p:
        raise DiscoveryHold('changed joint trajectories')
    return _plan(q,admitted=admitted,pair_budget=pair_budget,frontier_budget=frontier_budget,package_budget=package_budget)


def _plan(q,*,admitted,pair_budget,frontier_budget,package_budget):
    # Private exact graph boundary: caller must rederive C90 from live domains.
    if (type(q) is not Inquiry or q not in admitted or not q.warrant or not q.targets
            or type(q.trajectories) is not Prepared or q.trajectories.state!='COMPLETE_BOUNDED_JOINT_TRAJECTORIES'
            or not all(_nat(n) and n for n in (pair_budget,frontier_budget,package_budget))
            or any(x not in admitted for x in inquiry_dependencies(q))):
        raise DiscoveryHold('unadmitted joint historical inquiry')
    p=q.trajectories
    cs=p.search.terminal.search.components;ix={c.identities.component:i for i,c in enumerate(cs)};n=len(p.search.cuts)
    if len({t.key for t in q.targets})!=len(q.targets) or len({o.key for o in q.offers})!=len(q.offers):
        raise DiscoveryHold('duplicate joint inquiry keys')
    targets=[[] for _ in range(n)];offers=[[] for _ in range(n)]
    def validate(cut,features):
        if not _nat(cut) or cut>=n or not features or len(set(features))!=len(features):
            raise DiscoveryHold('invalid dated joint measurement')
        for f in features:
            if type(f) is not Feature or f not in admitted or not f.warrant or f.component not in ix:
                raise DiscoveryHold('unadmitted joint measurement feature')
            i=ix[f.component]
            for point in p.search.terminal.domains[i]:
                h=_formation(cs[i],point);_state_value(f,h,cut,h.layers[cut][0])
    for t in q.targets:
        if type(t) is not Target or not t.key or not t.warrant:raise DiscoveryHold('invalid target')
        validate(t.cut,(t.feature,));targets[t.cut].append(t)
    for i,o in enumerate(q.offers):
        if type(o) is not Offer or not o.key or not o.warrant:raise DiscoveryHold('invalid offered receipt')
        validate(o.cut,o.features);offers[o.cut].append((i,o))
    graphs=tuple(g for g in p.graphs if g.path_count);hs=tuple(tuple(_formation(c,o) for c,o in zip(cs,g.origin.choices)) for g in graphs)
    visited=peak=0;values={t.key:set() for t in q.targets}
    def finish(state,packages=None,obligations=(),bad=None):
        if any(x not in admitted for x in inquiry_dependencies(q)):raise DiscoveryHold('joint inquiry admission changed')
        return Plan(q,tuple((t.key,tuple(sorted(values[t.key]))) for t in q.targets),packages,obligations,bad,
                    visited,peak,pair_budget,frontier_budget,package_budget,state)
    if not graphs:return finish('ALL_MODELED_JOINT_HISTORIES_DEFEATED')
    cache={}
    def val(g,k,f,dest,src):
        i=ix[f.component];node=dest[i]
        if f.kind=='transition-change':return node[1]-src[i][1]
        key=(g,k,f,node)
        if key not in cache:cache[key]=_state_value(f,hs[g][i],k,node)
        return cache[key]
    def vector(g,k,dest,src):return tuple(val(g,k,t.feature,dest,src) for t in targets[k])
    def separates(g,h,k,a,b,src,other):
        mask=0
        for i,o in offers[k]:
            if any(val(g,k,f,a,src)!=val(h,k,f,b,other) for f in o.features):mask|=1<<i
        return mask
    # Every node and edge in a live graph is extendible to its exact terminal origin.
    for i,g in enumerate(graphs):
        for k,ts in enumerate(targets):
            pairs=((None,x) for x in g.layers[0]) if k==0 else iter(g.edges[k-1])
            for a,b in pairs:
                for t in ts:values[t.key].add(val(i,k,t.feature,b,a))
    if all(len(v)==1 for v in values.values()):return finish('DETERMINATE_JOINT_TARGET_VECTOR',((),))
    def insert(table,key,mask,witness):
        cell=table.setdefault(key,{})
        if any(s&mask==s for s in cell):return 0
        redundant=[s for s in cell if s&mask==mask]
        for s in redundant:del cell[s]
        cell[mask]=witness;return 1-len(redundant)
    def unpack(mask):return tuple(o.key for i,o in enumerate(q.offers) if mask&(1<<i))
    def counter(mask,w):
        i,j,a,b=w
        return Counterhistory(graphs[i].origin,graphs[j].origin,a,b,unpack(mask))
    constraints={};global_size=0
    # Paired DAG antichains, as C83: a subset of separating offers is the
    # stronger obligation at identical endpoints and target-difference bit.
    for i,g in enumerate(graphs):
        for j in range(i,len(graphs)):
            h=graphs[j];table={};size=0
            for a,b in product(g.layers[0],h.layers[0]):
                if visited>=pair_budget:return finish('UNSEARCHED_PAIR_BUDGET')
                visited+=1;diff=vector(i,0,a,None)!=vector(j,0,b,None)
                size+=insert(table,(a,b,diff),separates(i,j,0,a,b,None,None),((a,),(b,)))
                peak=max(peak,size)
                if size>frontier_budget:return finish('UNSEARCHED_FRONTIER_BUDGET')
            for k in range(1,n):
                outs=[]
                for graph in (g,h):
                    d={}
                    for a,b in graph.edges[k-1]:d.setdefault(a,[]).append(b)
                    outs.append(d)
                nxt={};size=0
                for (a,b,diff),cell in table.items():
                    for x,y in product(outs[0][a],outs[1][b]):
                        changed=diff or vector(i,k,x,a)!=vector(j,k,y,b)
                        mask=separates(i,j,k,x,y,a,b)
                        for prev,(l,r) in cell.items():
                            if visited>=pair_budget:return finish('UNSEARCHED_PAIR_BUDGET')
                            visited+=1;size+=insert(nxt,(x,y,changed),prev|mask,(l+(x,),r+(y,)))
                            peak=max(peak,size)
                            if size>frontier_budget:return finish('UNSEARCHED_FRONTIER_BUDGET')
                table=nxt
            for (_,_,different),cell in table.items():
                if not different:continue
                for mask,(a,b) in cell.items():
                    if not mask:return finish('UNSEPARATED_BY_OFFERED_JOINT_RECEIPTS',(),bad=counter(mask,(i,j,a,b)))
                    global_size+=insert(constraints,0,mask,(i,j,a,b))
                    if global_size>frontier_budget:return finish('UNSEARCHED_FRONTIER_BUDGET')
    constraints=constraints.get(0,{})
    obligations=tuple(counter(mask,w) for mask,w in sorted(constraints.items()))
    packages=(0,)
    for mask in sorted(constraints):
        choices=tuple(1<<i for i in range(len(q.offers)) if mask&(1<<i));nxt=[]
        for a,b in product(packages,choices):
            t=a|b
            if any(s&t==s for s in nxt):continue
            nxt=[s for s in nxt if t&s!=t];nxt.append(t)
            if len(nxt)>package_budget:return finish('UNSEARCHED_PACKAGE_BUDGET',obligations=obligations)
        packages=_minimal(nxt)
    return finish('SUFFICIENT_JOINT_ARCHIVAL_PACKAGES',tuple(unpack(x) for x in packages),obligations)
