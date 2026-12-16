"""Inverse institutional lineage: bounded relation partitions, not name matching.

Candidate links are independently warranted possibilities, not observed identities.
Exact cover enumerates grouped continuities, births, retirements, splits and
mergers. Existing C72 then adjudicates each externally admitted hypothesis.
"""
from dataclasses import dataclass, replace
from itertools import combinations, product
from C67_MATERIAL_DISCOVERY import DiscoveryHold, digest, _nat
from C72_HISTORICAL_FORMATION import Epoch, Lineage, Continuity, HistoryIntent, _vocabulary, discover_history

KINDS=('resources','accounts','practices','gates','controllers')


@dataclass(frozen=True)
class Menu:
    kind: str
    links: tuple[tuple[str,str], ...]  # exhaustive bounded cross-date possibilities
    retire: tuple[str, ...]
    emerge: tuple[str, ...]
    max_before: int
    max_after: int
    joint_boundary: bool
    warrant: str


@dataclass(frozen=True)
class Member:
    side: str
    key: str


@dataclass(frozen=True)
class GroupFact:
    key: str
    kind: str
    left: Member
    right: Member
    together: bool  # co-lineage, not identical individual or physical object
    receipt: str
    warrant: str


@dataclass(frozen=True)
class BoundaryFact:
    key: str
    kind: str
    item: Member
    has_opposite: bool  # witnessed lineage presence/absence, never missing record
    receipt: str
    warrant: str


@dataclass(frozen=True)
class Adjacent:
    before: int
    after: int
    menus: tuple[Menu, ...]
    groups: tuple[GroupFact, ...]
    boundaries: tuple[BoundaryFact, ...]
    warrant: str


@dataclass(frozen=True)
class Search:
    site: str
    epochs: tuple[Epoch, ...]
    adjacent: tuple[Adjacent, ...]
    max_changes: int
    correspondence: str
    product_warrant: str
    warrant: str


@dataclass(frozen=True)
class Prepared:
    search: Search
    candidates: tuple[HistoryIntent, ...]
    visited_groups: int
    visited_nodes: int
    state: str
    grade: str='DERIVED_LINEAGE_HYPOTHESES__EXTERNAL_ADMISSION_REQUIRED'


@dataclass(frozen=True)
class Family:
    prepared: Prepared
    formations: tuple  # all searched candidate dispositions, not only viable ones
    state: str
    grade: str='BOUNDED_LINEAGE_AND_HISTORY_SUPPORT__NO_ACTUAL_SELECTION'


class _Bound(Exception):pass


def source_dependencies(search):
    return (search,*(x for e in search.epochs for x in (e,e.material,*e.material.resources,
        *e.material.domains,*e.ledgers,*(y for g in e.gates for y in (g,g.premise,*g.decisions)))),
        *(x for a in search.adjacent for x in (a,*a.menus,*a.groups,*a.boundaries)))


def candidate_dependencies(p):
    return tuple(dict.fromkeys(x for h in p.candidates for x in (h,*(y for c in h.continuities
        for y in (c,*(g for kind in KINDS for g in getattr(c,kind)))))))


def identity(h):
    """Structural lineage key, independent of a subsequent evidence receipt."""
    return tuple((c.before,c.after,tuple((k,tuple((g.before,g.after) for g in getattr(c,k))) for k in KINDS))
                 for c in h.continuities)


def prepare(search,*,admitted,group_budget=100000,node_budget=100000,family_budget=4096):
    from C67_MATERIAL_DISCOVERY import _admission_contains
    contains=_admission_contains(admitted)
    if (type(search) is not Search or search not in admitted or not all((search.site,search.correspondence,
            search.product_warrant,search.warrant)) or len(search.epochs)<2
            or len(search.adjacent)!=len(search.epochs)-1 or not _nat(search.max_changes)
            or not all(_nat(n) and n for n in (group_budget,node_budget,family_budget))):
        raise DiscoveryHold('unadmitted lineage search or invalid budget')
    epochs=search.epochs
    if (any(type(e) is not Epoch or e.material.site!=search.site or type(e.tick) is not int or not e.warrant for e in epochs)
            or any(a.tick>=b.tick for a,b in zip(epochs,epochs[1:]))
            or any(not contains(x) for x in source_dependencies(search))):
        raise DiscoveryHold('unadmitted or mismatched historical source')
    from C67_MATERIAL_DISCOVERY import _LocalDigest
    local_digest=_LocalDigest()
    visited_groups=visited_nodes=0
    def finish(state,rows=()):return Prepared(search,tuple(rows),visited_groups,visited_nodes,state)
    def charge_group():
        nonlocal visited_groups
        if visited_groups>=group_budget:raise _Bound()
        visited_groups+=1
    def charge_node():
        nonlocal visited_nodes
        if visited_nodes>=node_budget:raise _Bound()
        visited_nodes+=1
    # Validate all menus/facts before any early bounded defeat or cutoff.
    prepared=[]
    for a,old,new in zip(search.adjacent,epochs,epochs[1:]):
        if (type(a) is not Adjacent or (a.before,a.after)!=(old.tick,new.tick) or not a.warrant
                or len(a.menus)!=len(KINDS) or {m.kind for m in a.menus}!=set(KINDS)
                or len({f.key for f in (*a.groups,*a.boundaries)})!=len(a.groups)+len(a.boundaries)):
            raise DiscoveryHold('unbound adjacent lineage evidence')
        ov,nv=_vocabulary(old),_vocabulary(new);menus={m.kind:m for m in a.menus}
        def member(x,k):
            return type(x) is Member and x.side in ('before','after') and x.key in (ov if x.side=='before' else nv)[k]
        for k,m in menus.items():
            if (type(m) is not Menu or not m.warrant or not all(_nat(n) and n for n in (m.max_before,m.max_after))
                    or type(m.joint_boundary) is not bool or len(set(m.links))!=len(m.links)
                    or any(type(v) is not tuple or len(v)!=2 or v[0] not in ov[k] or v[1] not in nv[k] for v in m.links)
                    or len(set(m.retire))!=len(m.retire) or len(set(m.emerge))!=len(m.emerge)
                    or not set(m.retire)<=ov[k] or not set(m.emerge)<=nv[k]):
                raise DiscoveryHold('unadmitted or invalid bounded lineage menu')
        for f in a.groups:
            if (type(f) is not GroupFact or not all((f.key,f.receipt,f.warrant)) or f.kind not in KINDS
                    or not member(f.left,f.kind) or not member(f.right,f.kind) or f.left==f.right
                    or type(f.together) is not bool):raise DiscoveryHold('unbound independent co-lineage evidence')
        for f in a.boundaries:
            if (type(f) is not BoundaryFact or not all((f.key,f.receipt,f.warrant)) or f.kind not in KINDS
                    or not member(f.item,f.kind) or type(f.has_opposite) is not bool):
                raise DiscoveryHold('unbound independent boundary evidence')
        prepared.append((a,old,new,ov,nv,menus))
    def namespace(a,old,new,k,left,right,m):
        # Positive co-membership cannot be split. Negative co-membership
        # cannot be in a group. Opposite-side presence must match its receipt.
        facts=tuple(f for f in a.groups if f.kind==k)
        boundary=tuple(f for f in a.boundaries if f.kind==k)
        links=set(m.links);items=tuple(Member('before',v) for v in sorted(left))+tuple(Member('after',v) for v in sorted(right))
        ix={x:i for i,x in enumerate(items)};groups=[];incident=[[] for _ in items]
        old_units={r.key:r.unit for r in old.material.resources};new_units={r.key:r.unit for r in new.material.resources}
        for nl in range(min(m.max_before,len(left))+1):
            for nr in range(min(m.max_after,len(right))+1):
                if nl+nr==0 or (not m.joint_boundary and (not nl or not nr) and nl+nr!=1):continue
                for l,r in product(combinations(sorted(left),nl),combinations(sorted(right),nr)):
                    charge_group()
                    if (not nr and not set(l)<=set(m.retire)) or (not nl and not set(r)<=set(m.emerge)):continue
                    if any((x,y) not in links for x,y in product(l,r)):continue
                    if k=='resources' and nl==nr==1 and old_units[l[0]]!=new_units[r[0]]:continue
                    members={Member('before',v) for v in l}|{Member('after',v) for v in r}
                    if any(((f.left in members)!=(f.right in members)) if f.together else
                           (f.left in members and f.right in members) for f in facts):continue
                    if any(f.item in members and f.has_opposite!=bool(r if f.item.side=='before' else l) for f in boundary):continue
                    mask=sum(1<<ix[v] for v in members);n=len(groups)
                    groups.append((mask,l,r))
                    for v in members:incident[ix[v]].append(n)
        rows=[];full=(1<<len(items))-1
        # Deterministic minimum remaining incidence branch, exact cover.
        # No inferred singleton births if there is no covering group.
        def visit(remaining,selected):
            charge_node()
            if not remaining:
                if len(rows)>=family_budget:raise _Bound()
                rows.append(tuple(sorted((groups[n][1],groups[n][2]) for n in selected)));return
            live=[(i,tuple(n for n in incident[i] if groups[n][0]&remaining==groups[n][0]))
                  for i in range(len(items)) if remaining&(1<<i)]
            _,opts=min(live,key=lambda x:(len(x[1]),x[0]))
            for n in opts:visit(remaining^groups[n][0],(*selected,n))
        visit(full,())
        token=local_digest(a)+':'+k
        return tuple(tuple(Lineage(l,r,'bounded candidate '+token) for l,r in row) for row in rows)
    try:
        sequences=[]
        for a,old,new,ov,nv,menus in prepared:
            families=tuple(namespace(a,old,new,k,ov[k],nv[k],menus[k]) for k in KINDS)
            if any(not v for v in families):return finish('NO_BOUNDED_LINEAGE')
            count=1
            for v in families:count*=len(v)
            if count>family_budget:raise _Bound()
            sequences.append(tuple(Continuity(a.before,a.after,*row,'bounded adjacent candidate '+local_digest(a)) for row in product(*families)))
        count=1
        for v in sequences:count*=len(v)
        if count>family_budget:raise _Bound()
        rows=tuple(HistoryIntent(search.site,epochs,search.max_changes,search.correspondence,
                    search.product_warrant,row) for row in product(*sequences))
        return finish('COMPLETE_BOUNDED_LINEAGE_MENU',rows)
    except _Bound:return finish('UNSEARCHED_LINEAGE')


def receive(p,*,admitted,lineage_limits=None,history_limits=None):
    from C67_MATERIAL_DISCOVERY import _admission_contains
    contains=_admission_contains(admitted)
    if (type(p) is not Prepared or p not in admitted or p.state=='UNSEARCHED_LINEAGE'
            or prepare(p.search,admitted=admitted,**(lineage_limits or {}))!=p
            or any(not contains(x) for x in candidate_dependencies(p))):
        raise DiscoveryHold('incomplete or unadmitted derived lineage family')
    from C72_HISTORICAL_FORMATION import _history_family
    rows=_history_family(p.candidates,admitted=admitted,history_limits=history_limits,reader=discover_history)
    state=('UNSEARCHED_FORMATIONS' if any(r.state=='UNSEARCHED' for r in rows) else
           'COMPATIBLE_LINEAGE_HISTORIES' if any(r.state=='COMPATIBLE_BOUNDED_FORMATIONS' for r in rows) else
           'NO_COMPATIBLE_LINEAGE_HISTORIES')
    return Family(p,rows,state)


def refine(old,new_adjacent,*,admitted,lineage_limits=None):
    """Append independent facts to unchanged menu/epochs, not revise old source.
    Structural candidate identity is independent of the new evidence stamp.
    """
    if (type(old) is not Prepared or old not in admitted or old.state=='UNSEARCHED_LINEAGE'
            or prepare(old.search,admitted=admitted,**(lineage_limits or {}))!=old):
        raise DiscoveryHold('unadmitted or changed prior lineage menu')
    if len(new_adjacent)!=len(old.search.adjacent):raise DiscoveryHold('changed adjacent dates')
    for a,b in zip(old.search.adjacent,new_adjacent):
        if replace(b,groups=a.groups,boundaries=a.boundaries)!=a or not set(a.groups)<=set(b.groups) or not set(a.boundaries)<=set(b.boundaries):
            raise DiscoveryHold('lineage refinement removed prior evidence or changed bounded menu')
    s=replace(old.search,adjacent=tuple(new_adjacent))
    if s not in admitted:raise DiscoveryHold('independent revised lineage-search admission required')
    new=prepare(s,admitted=admitted,**(lineage_limits or {}))
    if new.state!='UNSEARCHED_LINEAGE' and not {identity(h) for h in new.candidates}<={identity(h) for h in old.candidates}:
        raise DiscoveryHold('expanded lineage support under additional evidence')
    return new
