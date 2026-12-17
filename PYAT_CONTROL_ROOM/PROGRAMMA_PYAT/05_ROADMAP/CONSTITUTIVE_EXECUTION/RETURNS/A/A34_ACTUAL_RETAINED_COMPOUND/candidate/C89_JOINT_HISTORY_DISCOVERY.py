"""Bounded cross-field inverse compatibility over independently witnessed features.
No inferred historical synchronization, respondent linkage, or new Field solver.
"""
from dataclasses import dataclass
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C73_RELATIONAL_POSITIONS import LineageTerminalIntent, fields
from C74_INTERPENETRATION import Component, HistoricalCompatibility, JointOrigin, origin_domains


@dataclass(frozen=True)
class Feature:
    component: str
    kind: str
    selector: tuple  # co-lineage: before,after,namespace,left,right; gross: practice,resource; gate: gate,available
    warrant: str


@dataclass(frozen=True)
class Evidence:
    key: str
    features: tuple[Feature, ...]
    allowed: tuple[tuple[int, ...], ...]  # explicit relation on feature values; boolean encoded 0/1
    receipt: str
    warrant: str


@dataclass(frozen=True)
class Search:
    components: tuple[Component, ...]
    evidence: tuple[Evidence, ...]
    warrant: str  # exhaustive bounded conjunction, not observed cross-field paths


@dataclass(frozen=True)
class Prepared:
    search: Search
    domains: tuple
    rows: tuple[JointOrigin, ...]
    visited: int
    node_budget: int
    row_budget: int
    state: str
    grade: str = 'DERIVED_JOINT_TERMINAL_SUPPORT__EXTERNAL_ADMISSION_REQUIRED'


def dependencies(p):
    s=p.search
    return (p,s,*s.components,*(x for e in s.evidence for x in (e,*e.features)))


def relation_dependencies(relation):
    if relation is None:return ()
    if type(relation) is not HistoricalCompatibility:raise DiscoveryHold('unbound historical compatibility')
    p=relation.derivation
    if p is None:return (relation,)
    if type(p) is Prepared:return (relation,*dependencies(p))
    from C90_JOINT_TRAJECTORIES import Prepared as Trajectories, dependencies as trajectory_dependencies
    if type(p) is Trajectories:return (relation,*trajectory_dependencies(p))
    from C92_JOINT_HISTORY_REVISION import Revision, dependencies as revision_dependencies
    if type(p) is Revision:return (relation,*revision_dependencies(p))
    raise DiscoveryHold('invalid joint compatibility derivation')


def _value(f,point,component):
    c=component.terminal.constitution
    if f.kind=='co-lineage':
        if len(f.selector)!=5 or point.lineage is None:raise DiscoveryHold('unbound cross-field lineage feature')
        before,after,kind,left,right=f.selector
        cuts=tuple(dict(kinds) for a,b,kinds in point.lineage if (a,b)==(before,after))
        if len(cuts)!=1 or kind not in cuts[0]:raise DiscoveryHold('unbound dated lineage namespace')
        groups=cuts[0][kind]
        if not any(left in l for l,_ in groups) or not any(right in r for _,r in groups):
            raise DiscoveryHold('unknown lineage member; no inferred false')
        return int(any(left in l and right in r for l,r in groups))
    if f.kind in ('gross-use','gross-yield'):
        rows=tuple(r for r in point.terminal_state.recipes if (r.practice,r.resource)==f.selector)
        if len(rows)!=1:raise DiscoveryHold('unbound gross relation; no inferred zero')
        return rows[0].uses if f.kind=='gross-use' else rows[0].yields
    if f.kind=='authorization':
        if len(f.selector)!=2:raise DiscoveryHold('invalid authorization feature')
        gate,available=f.selector
        if type(available) is not tuple or len(set(available))!=len(available):raise DiscoveryHold('invalid availability')
        # A gate can be historically relevant without a prospective filing.
        f0=component.terminal
        epoch=(f0.family.prepared.search.epochs[-1] if type(f0) is LineageTerminalIntent else f0.formation.intent.epochs[-1])
        premises=tuple(g.premise for g in epoch.gates if g.premise.gate==gate)
        rules=dict(point.terminal_state.rules)
        if len(premises)!=1 or gate not in rules or not set(available)<=set(premises[0].actors):
            raise DiscoveryHold('unbound historical authorization feature')
        return int(rules[gate].permits(available))
    raise DiscoveryHold('unknown cross-field evidence feature')


def _search(s,domains,*,admitted,node_budget,row_budget):
    if (type(s) is not Search or s not in admitted or not s.warrant or len(s.components)<2
            or len(domains)!=len(s.components) or not s.evidence
            or not all(_nat(n) and n for n in (node_budget,row_budget))):
        raise DiscoveryHold('unadmitted joint evidence search or invalid bounds')
    if any(type(c) is not Component or c not in admitted or not c.identities.component or c.identities not in admitted
           for c in s.components):raise DiscoveryHold('unadmitted search component')
    ix={c.identities.component:i for i,c in enumerate(s.components)}
    if len(ix)!=len(s.components) or len({e.key for e in s.evidence})!=len(s.evidence):
        raise DiscoveryHold('duplicate component or evidence key')
    cache={};tests=[]
    for e in s.evidence:
        if (type(e) is not Evidence or e not in admitted or not e.key or not e.receipt or not e.warrant
                or not e.features or len(set(e.features))!=len(e.features)
                or len(set(e.allowed))!=len(e.allowed)
                or any(len(row)!=len(e.features) or not all(_nat(v) for v in row) for row in e.allowed)):
            raise DiscoveryHold('unadmitted or malformed joint evidence')
        for f in e.features:
            if type(f) is not Feature or f not in admitted or not f.warrant or f.component not in ix:
                raise DiscoveryHold('unadmitted or unbound feature')
            if f.kind in ('co-lineage','authorization') and any(row[e.features.index(f)]>1 for row in e.allowed):
                raise DiscoveryHold('nonboolean relation value')
            i=ix[f.component]
            if f not in cache:cache[f]=tuple(_value(f,p,s.components[i]) for p in domains[i])
        tests.append((tuple((ix[f.component],cache[f]) for f in e.features),e.allowed))
    # Exact finite natural join. Prefix projection is a safe pruning test,
    # not an independent reconstruction of marginal histories.
    # Compile only actual finite projections of independently admitted rows.
    # Native integer equality is exact; unfamiliar carriers/values retain
    # the original ordered comparison path for the entire search.
    indexed=[None for _ in tests]
    if (any(type(allowed) is tuple and len(allowed)>=8 for _,allowed in tests)
            and all(type(allowed) is tuple and all(type(row) is tuple and
                    all(type(v) is int for v in row) for row in allowed)
                    and all(type(v) is int for _,values in features for v in values)
                    for features,allowed in tests)):
        indexed=[{} if len(allowed)>=8 else None for _,allowed in tests]
    projection_cells=1048576  # local construction cap, not a search charge
    rows=[];visited=0;stopped=False
    def visit(path):
        nonlocal visited,stopped,projection_cells
        if visited>=node_budget:stopped=True;return
        visited+=1
        depth=len(path)
        for (features,allowed),index in zip(tests,indexed):
            if index is not None:
                if depth not in index and len(index)<128:
                    columns=tuple(j for j,(i,_) in enumerate(features) if i<depth)
                    cost=len(allowed)*len(columns) if columns else 1
                    if cost<=projection_cells:
                        refs=tuple(features[j] for j in columns)
                        support={tuple(row[j] for j in columns) for row in allowed} if columns else {()}
                        index[depth]=(refs,support)
                        projection_cells-=cost
                    else:index[depth]=None
                projection=index.get(depth)
                if projection is not None:
                    refs,support=projection
                    if tuple(values[path[i]] for i,values in refs) not in support:return
                    continue
            known=tuple((j,values[path[i]]) for j,(i,values) in enumerate(features) if i<depth)
            if not any(all(row[j]==v for j,v in known) for row in allowed):return
        if len(path)==len(domains):
            if len(rows)>=row_budget:stopped=True;return
            rows.append(JointOrigin(tuple(domains[i][v] for i,v in enumerate(path))));return
        for v in range(len(domains[len(path)])):
            visit((*path,v))
            if stopped:return
    visit(())
    return Prepared(s,domains,() if stopped else tuple(rows),visited,node_budget,row_budget,
                    'UNSEARCHED' if stopped else 'COMPLETE_BOUNDED_JOINT_SUPPORT')


def prepare(s,*,admitted,history_limits=None,constitution_limits=None,lineage_limits=None,
            node_budget=100000,row_budget=65536):
    if type(s) is not Search or s not in admitted:raise DiscoveryHold('unadmitted joint evidence search')
    choices=[]
    for c in s.components:
        if type(c) is not Component or c not in admitted or c.identities not in admitted:
            raise DiscoveryHold('unadmitted search component')
        rows=fields(c.terminal,admitted=admitted,history_limits=history_limits,constitution_limits=constitution_limits,
                    lineage_limits=lineage_limits if type(c.terminal) is LineageTerminalIntent else None)
        choices.append({x.field.scope:(x,h) for x,h in rows})
    return _search(s,origin_domains(s.components,choices),admitted=admitted,node_budget=node_budget,row_budget=row_budget)


def receive(p,*,admitted,warrant,history_limits=None,constitution_limits=None,lineage_limits=None):
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_JOINT_SUPPORT' or not warrant
            or any(x not in admitted for x in dependencies(p))
            or prepare(p.search,admitted=admitted,history_limits=history_limits,constitution_limits=constitution_limits,
                       lineage_limits=lineage_limits,node_budget=p.node_budget,row_budget=p.row_budget)!=p):
        raise DiscoveryHold('incomplete or changed joint historical discovery')
    return HistoricalCompatibility(p.rows,warrant,p)


def verify(relation,components,domains,*,admitted):
    p=relation.derivation
    if type(p) is not Prepared:
        from C90_JOINT_TRAJECTORIES import Prepared as Trajectories, verify as verify_trajectories
        if type(p) is Trajectories:return verify_trajectories(relation,components,domains,admitted=admitted)
        from C92_JOINT_HISTORY_REVISION import verify as verify_revision
        return verify_revision(relation,components,domains,admitted=admitted)
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_JOINT_SUPPORT' or p.search.components!=components
            or p.domains!=domains or p.rows!=relation.rows or any(x not in admitted for x in dependencies(p))
            or _search(p.search,domains,admitted=admitted,node_budget=p.node_budget,row_budget=p.row_budget)!=p):
        raise DiscoveryHold('changed or unadmitted joint compatibility derivation')
