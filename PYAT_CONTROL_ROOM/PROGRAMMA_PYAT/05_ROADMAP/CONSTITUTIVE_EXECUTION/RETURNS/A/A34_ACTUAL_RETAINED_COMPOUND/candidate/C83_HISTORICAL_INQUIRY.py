"""Evidence-directed localization of learned institutional changes.

Operate on the actual C72 live-path DAG, not on an invented chronology.
A paired-path antichain keeps only the strongest unresolved measurement
obligations at a common pair of graph nodes. Joint ledger phases are one
window's correlated observation; no cross-window independence is assumed.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import combinations, product
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C68_CONSTITUTIVE_INQUIRY import Access, _phase_band, _disjoint
from C72_HISTORICAL_FORMATION import Formation, discover_history, prior_identity


@dataclass(frozen=True)
class Shift:
    key: str
    before: int
    after: int
    kind: str  # uses, yields, authorization
    identity: tuple[str, ...]  # practice/resource or gate
    available: tuple[str, ...]
    warrant: str


@dataclass(frozen=True)
class FilingAccess:
    tick: int
    gate: str
    available: tuple[str, ...]
    warrant: str  # archival access, not a ruling or an intervention


@dataclass(frozen=True)
class Inquiry:
    formation: Formation
    shifts: tuple[Shift, ...]
    phases: tuple[Access, ...]
    filings: tuple[FilingAccess, ...]
    warrant: str


@dataclass(frozen=True)
class Counterhistory:
    left: tuple  # exact (state index, cumulative changes) nodes
    right: tuple
    separating: tuple  # each member is a sufficient local offer bundle


@dataclass(frozen=True)
class Plan:
    inquiry: Inquiry
    offers: tuple
    directions: tuple  # (shift identity, exact supported signs)
    packages: tuple | None
    counterhistory: Counterhistory | None
    obligations: tuple[Counterhistory, ...]
    visited: int
    peak: int
    state: str
    grade: str = 'BOUNDED_HISTORICAL_WINDOW_LOCAL_DISCRIMINATION__NO_HISTORY_SELECTION'


def _sign(x):
    return int(x > 0)-int(x < 0)


def _value(state, q):
    if q.kind == 'authorization':
        return int(dict(state.rules)[q.identity[0]].permits(q.available))
    recipe, = (r for r in state.recipes if (r.practice,r.resource)==q.identity)
    return getattr(recipe,q.kind)


def _before_shift(f,k,q):
    identity,available=prior_identity(f,k,q.kind,q.identity,q.available)
    return replace(q,identity=identity,available=available)


def _minimal(masks):
    out=[]
    for m in sorted(set(masks),key=lambda x:(x.bit_count(),x)):
        if not any(s&m==s for s in out):out.append(m)
    return tuple(out)


def plan(inquiry, *, admitted, history_limits=None, pair_budget=500000,
         frontier_budget=65536, package_budget=4096):
    if (type(inquiry) is not Inquiry or inquiry not in admitted or not inquiry.warrant
            or type(inquiry.formation) is not Formation or inquiry.formation not in admitted
            or not inquiry.shifts or len({q.key for q in inquiry.shifts})!=len(inquiry.shifts)
            or not all(_nat(n) and n for n in (pair_budget,frontier_budget,package_budget))):
        raise DiscoveryHold('unadmitted historical inquiry or invalid budgets')
    f=inquiry.formation
    if discover_history(f.intent,admitted=admitted,**(history_limits or {}))!=f:
        raise DiscoveryHold('changed historical formation')
    if f.state!='COMPATIBLE_BOUNDED_FORMATIONS':
        raise DiscoveryHold('require complete compatible historical formation')
    epochs=f.intent.epochs; ix={e.tick:i for i,e in enumerate(epochs)}
    by_edge={}; phase_groups={}; filing_groups={}; offers=[]; seen=set()
    for q in inquiry.shifts:
        if (type(q) is not Shift or q not in admitted or not q.key or not q.warrant
                or q.before not in ix or q.after not in ix or ix[q.after]!=ix[q.before]+1):
            raise DiscoveryHold('unadmitted shift or nonadjacent dates')
        k=ix[q.after]; e=epochs[k]
        if q.kind in ('uses','yields'):
            if q.available or q.identity not in {(d.practice,d.resource) for d in e.material.domains}:
                raise DiscoveryHold('unbound gross reproduction relation')
        elif q.kind=='authorization':
            gates={g.premise.gate:g.premise for g in e.gates}
            if (len(q.identity)!=1 or q.identity[0] not in gates or len(set(q.available))!=len(q.available)
                    or not set(q.available)<=set(gates[q.identity[0]].actors)):
                raise DiscoveryHold('unbound authorization relation')
        else:raise DiscoveryHold('unknown relation kind')
        prior=_before_shift(f,k,q)
        by_edge.setdefault(k,[]).append((q,prior))
    for a in inquiry.phases:
        if (type(a) is not Access or a not in admitted or not a.warrant or a.ledger.tick not in ix
                or a.ledger not in epochs[ix[a.ledger.tick]].ledgers or a.ledger.opening is None
                or not a.phases or len(set(a.phases))!=len(a.phases)
                or any(p not in ('after_debit','closing') or getattr(a.ledger,p) is not None for p in a.phases)
                or ('window',a.ledger.key) in seen):
            raise DiscoveryHold('unadmitted or duplicate dated phase access')
        seen.add(('window',a.ledger.key)); local=[]
        for p in ('after_debit','closing'):
            if p in a.phases:
                local.append((p,len(offers)));offers.append((a.ledger.tick,'phase',a.ledger.key,p))
        phase_groups.setdefault(ix[a.ledger.tick],[]).append((a.ledger,tuple(local)))
    for a in inquiry.filings:
        if type(a) is not FilingAccess or a not in admitted or not a.warrant or a.tick not in ix:
            raise DiscoveryHold('unadmitted dated filing access')
        e=epochs[ix[a.tick]]; gates={g.premise.gate:g for g in e.gates}
        key=(a.tick,'filing',a.gate,tuple(sorted(a.available)))
        if (a.gate not in gates or len(set(a.available))!=len(a.available)
                or not set(a.available)<=set(gates[a.gate].premise.actors) or key in seen):
            raise DiscoveryHold('unbound or duplicate filing access')
        seen.add(key);filing_groups.setdefault(ix[a.tick],[]).append((a,len(offers)));offers.append(key)
    offers=tuple(offers)
    # Each local joint witness is a bundle of indivisible individual offers.
    # Keep a separate bit index for bundles so antichains preserve synergistic
    # two-phase answers even when neither marginal separates the rivals.
    bundle_bits={}; bundles=[]
    def witness_bit(mask):
        if mask not in bundle_bits:
            bundle_bits[mask]=1<<len(bundles);bundles.append(mask)
        return bundle_bits[mask]
    # Bands, filing values and shift values depend on one immutable local
    # alternative, not a pair of histories. Reuse lazily within this inquiry
    # only: no materialized all-state matrix or retained authority decision.
    @lru_cache(maxsize=32768)
    def band(k,i,group):
        return _phase_band(phase_groups[k][group][0],f.states[k][i].recipes)
    @lru_cache(maxsize=32768)
    def filing(k,i,group):
        q,_=filing_groups[k][group]
        return dict(f.states[k][i].rules)[q.gate].permits(q.available)
    @lru_cache(maxsize=32768)
    def shift_value(k,i,group,prior):
        q=by_edge[k][group][int(prior)]
        return _value(f.states[k-int(prior)][i],q)
    @lru_cache(maxsize=32768)
    def local(k,i,j):
        w=0
        for group,(row,indices) in enumerate(phase_groups.get(k,())):
            u,v=band(k,i,group),band(k,j,group)
            for n in range(1,len(indices)+1):
                for sub in combinations(indices,n):
                    if _disjoint(u,v,row,tuple(p for p,_ in sub)):
                        w|=witness_bit(sum(1<<m for _,m in sub))
        for group,(q,m) in enumerate(filing_groups.get(k,())):
            if filing(k,i,group)!=filing(k,j,group):
                w|=witness_bit(1<<m)
        return w
    @lru_cache(maxsize=32768)
    def edge_grade(k,i,j):
        return tuple(_sign(shift_value(k,j,group,False)-shift_value(k,i,group,True))
                     for group,_ in enumerate(by_edge.get(k,())))
    # Every edge of C72's backward-pruned graph lies on a complete path.
    dirs={q.key:set() for q in inquiry.shifts}
    for k,edges in enumerate(f.edges,1):
        for (i,_),(j,_) in edges:
            for (q,_),d in zip(by_edge.get(k,()),edge_grade(k,i,j)):dirs[q.key].add(d)
    directions=tuple((q.key,tuple(sorted(dirs[q.key]))) for q in inquiry.shifts)
    visited=peak=0
    def unpack(mask):return tuple(offers[i] for i in range(len(offers)) if mask&(1<<i))
    def counter(mask,paths):
        options=_minimal(b for n,b in enumerate(bundles) if mask&(1<<n))
        return Counterhistory(*paths,tuple(unpack(b) for b in options))
    def finish(state,packages=None,obligations=(),bad=None):
        return Plan(inquiry,offers,directions,packages,bad,obligations,visited,peak,state)
    if all(len(v)==1 for _,v in directions):return finish('DETERMINATE_SHIFT_VECTOR',((),))
    # A weaker separation obligation (more separating bundles) is redundant
    # at identical paired endpoints and prior-difference bit. The same suffix
    # can extend the stronger counterexample. Retain its actual witness paths.
    def insert(table,key,mask,paths):
        cell=table.setdefault(key,{})
        if any(s&mask==s for s in cell):return 0
        redundant=[s for s in cell if s&mask==mask]
        for s in redundant:del cell[s]
        cell[mask]=paths
        return 1-len(redundant)
    table={}; size=0
    for a,b in product(f.layers[0],repeat=2):
        if visited>=pair_budget:return finish('UNSEARCHED_PAIR_BUDGET')
        visited+=1;size+=insert(table,(a,b,False),local(0,a[0],b[0]),((a,),(b,)))
        peak=max(peak,size)
        if size>frontier_budget:return finish('UNSEARCHED_FRONTIER_BUDGET')
    for k,edges in enumerate(f.edges,1):
        outgoing={}
        for a,b in edges:outgoing.setdefault(a,[]).append(b)
        nxt={};size=0
        for (a,b,different),cell in table.items():
            for x,y in product(outgoing[a],outgoing[b]):
                diff=different or edge_grade(k,a[0],x[0])!=edge_grade(k,b[0],y[0])
                w=local(k,x[0],y[0])
                for mask,(p,q) in cell.items():
                    if visited>=pair_budget:return finish('UNSEARCHED_PAIR_BUDGET')
                    visited+=1;size+=insert(nxt,(x,y,diff),mask|w,(p+(x,),q+(y,)))
                    peak=max(peak,size)
                    if size>frontier_budget:return finish('UNSEARCHED_FRONTIER_BUDGET')
        table=nxt
    # Global strongest obligations among all pairs whose shift vector differs.
    constraints={};size=0
    for (_,_,d),cell in table.items():
        if not d:continue
        for mask,paths in cell.items():
            if not mask:return finish('UNSEPARATED_BY_WINDOW_LOCAL_OFFERS',(),bad=counter(mask,paths))
            size+=insert(constraints,0,mask,paths)
            if size>frontier_budget:return finish('UNSEARCHED_FRONTIER_BUDGET')
    constraints=constraints.get(0,{})
    obligations=tuple(counter(m,p) for m,p in sorted(constraints.items()))
    packages=(0,)
    for mask in sorted(constraints):
        choices=_minimal(b for n,b in enumerate(bundles) if mask&(1<<n)); next_sets=[]
        for p,b in product(packages,choices):
            t=p|b
            if any(s&t==s for s in next_sets):continue
            next_sets=[s for s in next_sets if t&s!=t];next_sets.append(t)
            if len(next_sets)>package_budget:return finish('UNSEARCHED_PACKAGE_BUDGET',obligations=obligations)
        packages=_minimal(next_sets)
    return finish('SUFFICIENT_HISTORICAL_WINDOW_LOCAL_PACKAGES',tuple(unpack(p) for p in packages),obligations)
