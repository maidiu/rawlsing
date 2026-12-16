"""Independent atomic joint receipt -> exact full trajectory contraction.
No imputed missing answer, marginalization, path election or source issuance.
"""
from dataclasses import dataclass, replace
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C74_INTERPENETRATION import HistoricalCompatibility
from C90_JOINT_TRAJECTORIES import Evidence, Prepared as Trajectories, prepare as trajectories_prepare, _search, _formation, _state_value
from C91_JOINT_HISTORY_INQUIRY import Plan, Offer, _plan, inquiry_dependencies


@dataclass(frozen=True)
class Answer:
    offer: Offer
    values: tuple[int, ...] | None  # unavailable is not a zero or a negative finding
    receipt: str
    warrant: str


@dataclass(frozen=True)
class Batch:
    original: Plan
    answers: tuple[Answer, ...]
    warrant: str


@dataclass(frozen=True)
class Prepared:
    batch: Batch
    search: object
    derived: tuple[Evidence, ...]
    prior: object | None
    grade: str = 'DERIVED_JOINT_DATED_CONSTRAINTS__EXTERNAL_ADMISSION_REQUIRED'


@dataclass(frozen=True)
class Revision:
    prepared: Prepared
    before: Trajectories
    after: Trajectories
    values: tuple
    completed_packages: tuple | None
    unavailable: tuple[str, ...]
    contraction: str
    grade: str = 'INDEPENDENT_JOINT_RECEIPTS_CONSTRAIN_MODELED_TRAJECTORIES__NO_SELECTION'


def _batch_dependencies(b):
    return (b,b.original,*inquiry_dependencies(b.original.inquiry),*b.answers)


def _prepared_dependencies(p):
    return (p,*_batch_dependencies(p.batch),p.search,*p.derived,
            *(dependencies(p.prior) if p.prior is not None else ()))


def dependencies(r):
    return (r,r.after,*_prepared_dependencies(r.prepared))


def _replay_plan(p,domains,admitted):
    if type(p) is not Plan or p not in admitted:raise DiscoveryHold('unadmitted original joint inquiry')
    h=p.inquiry.trajectories
    if _search(h.search,domains,admitted=admitted,node_budget=h.node_budget,edge_budget=h.edge_budget)!=h:
        raise DiscoveryHold('changed original joint trajectories')
    actual=_plan(p.inquiry,admitted=admitted,pair_budget=p.pair_budget,frontier_budget=p.frontier_budget,package_budget=p.package_budget)
    if actual!=p:raise DiscoveryHold('changed original joint inquiry')


def _prepare(batch,domains,admitted,prior):
    if type(batch) is not Batch or batch not in admitted or not batch.warrant:
        raise DiscoveryHold('unadmitted joint answer batch')
    p=batch.original;_replay_plan(p,domains,admitted)
    if prior is not None:
        if (type(prior) is not Revision or prior not in admitted or prior.after not in admitted
                or prior.prepared.batch.original!=p or _receive(prior.prepared,domains,admitted)!=prior):
            raise DiscoveryHold('unadmitted or changed prior joint revision')
        new={a.offer:a for a in batch.answers}
        for a in prior.prepared.batch.answers:
            b=new.get(a.offer)
            if b!=a and (a.values is not None or b is None or b.values is None):
                raise DiscoveryHold('omitted or changed previously admitted joint answer')
    original=p.inquiry.trajectories.search;used={e.key for e in original.evidence};seen=set();derived=[]
    for a in batch.answers:
        if (type(a) is not Answer or a not in admitted or type(a.offer) is not Offer
                or a.offer not in p.inquiry.offers or a.offer not in admitted or a.offer.key in seen
                or not a.receipt or not a.warrant):raise DiscoveryHold('unadmitted or unoffered joint receipt')
        seen.add(a.offer.key)
        if a.values is None:continue
        if (type(a.values) is not tuple or len(a.values)!=len(a.offer.features)
                or not all(_nat(v) for v in a.values)
                or any(v>1 for f,v in zip(a.offer.features,a.values) if f.kind in ('authorization','transition-change'))):
            raise DiscoveryHold('incomplete or invalid atomic joint receipt')
        key='@C92:'+a.offer.key
        if key in used:raise DiscoveryHold('aliased historical evidence key')
        used.add(key)
        derived.append(Evidence(key,a.offer.cut,a.offer.features,(a.values,),a.receipt,
                               'independently received atomic joint receipt: '+a.warrant))
    search=replace(original,evidence=(*original.evidence,*derived))
    return Prepared(batch,search,tuple(derived),prior)


def _contraction(old,new):
    if new.state=='UNSEARCHED':return 'UNSEARCHED_REVISED_SUPPORT'
    if old.state!='COMPLETE_BOUNDED_JOINT_TRAJECTORIES' or new.state!='COMPLETE_BOUNDED_JOINT_TRAJECTORIES':
        raise DiscoveryHold('incomplete joint trajectory comparison')
    if tuple(g.origin for g in old.graphs)!=tuple(g.origin for g in new.graphs):
        raise DiscoveryHold('changed terminal origin universe')
    for a,b in zip(old.graphs,new.graphs):
        if b.path_count>a.path_count:raise DiscoveryHold('expanded joint path count')
        if not b.path_count:continue
        if (len(a.layers)!=len(b.layers) or len(a.edges)!=len(b.edges)
                or any(not set(v)<=set(u) for u,v in zip(a.layers,b.layers))
                or any(not set(v)<=set(u) for u,v in zip(a.edges,b.edges))):
            raise DiscoveryHold('new joint path state or transition outside prior support')
    if not new.rows:return 'ALL_MODELED_JOINT_HISTORIES_DEFEATED'
    return ('STRICT_PATH_CONTRACTION' if sum(g.path_count for g in new.graphs)<sum(g.path_count for g in old.graphs)
            else 'SAME_COMPLETE_PATH_SUPPORT')


def _values(p,targets):
    cs=p.search.terminal.search.components;ix={c.identities.component:i for i,c in enumerate(cs)}
    values={t.key:set() for t in targets}
    for g in p.graphs:
        if not g.path_count:continue
        hs=tuple(_formation(c,o) for c,o in zip(cs,g.origin.choices))
        for t in targets:
            i=ix[t.feature.component];k=t.cut
            pairs=((None,x) for x in g.layers[0]) if k==0 else iter(g.edges[k-1])
            for a,b in pairs:
                v=b[i][1]-a[i][1] if t.feature.kind=='transition-change' else _state_value(t.feature,hs[i],k,b[i])
                values[t.key].add(v)
    return tuple((t.key,tuple(sorted(values[t.key]))) for t in targets)


def _receive(p,domains,admitted):
    if (type(p) is not Prepared or any(x not in admitted for x in _prepared_dependencies(p))
            or _prepare(p.batch,domains,admitted,p.prior)!=p):
        raise DiscoveryHold('unadmitted or changed derived joint historical constraints')
    q=p.batch.original;old=q.inquiry.trajectories
    new=_search(p.search,domains,admitted=admitted,node_budget=old.node_budget,edge_budget=old.edge_budget)
    status=_contraction(old,new)
    if p.prior is not None and p.prior.after.state=='COMPLETE_BOUNDED_JOINT_TRAJECTORIES':
        _contraction(p.prior.after,new)
    values=_values(new,q.inquiry.targets) if new.state=='COMPLETE_BOUNDED_JOINT_TRAJECTORIES' else ()
    observed={a.offer.key for a in p.batch.answers if a.values is not None}
    packages=None if q.packages is None else tuple(s for s in q.packages if set(s)<=observed)
    if packages and new.rows and any(len(v)!=1 for _,v in values):
        raise DiscoveryHold('completed sufficient joint package failed to determine target')
    if any(x not in admitted for x in _prepared_dependencies(p)):raise DiscoveryHold('joint revision admission changed')
    return Revision(p,old,new,values,packages,tuple(a.offer.key for a in p.batch.answers if a.values is None),status)


def _live_domains(batch,admitted,limits):
    if type(batch) is not Batch or batch not in admitted or type(batch.original) is not Plan:
        raise DiscoveryHold('unadmitted joint answer batch')
    h=batch.original.inquiry.trajectories
    actual=trajectories_prepare(h.search,admitted=admitted,node_budget=h.node_budget,edge_budget=h.edge_budget,**limits)
    if actual!=h:raise DiscoveryHold('changed original joint trajectory support')
    return h.search.terminal.domains


def prepare(batch,*,admitted,prior=None,**limits):
    return _prepare(batch,_live_domains(batch,admitted,limits),admitted,prior)


def receive(p,*,admitted,**limits):
    if type(p) is not Prepared or p not in admitted:raise DiscoveryHold('unadmitted prepared joint revision')
    return _receive(p,_live_domains(p.batch,admitted,limits),admitted)


def compatibility(r,*,admitted,warrant,**limits):
    if (type(r) is not Revision or r.after.state!='COMPLETE_BOUNDED_JOINT_TRAJECTORIES' or not warrant
            or any(x not in admitted for x in dependencies(r)) or receive(r.prepared,admitted=admitted,**limits)!=r):
        raise DiscoveryHold('unadmitted or incomplete revised joint compatibility')
    return HistoricalCompatibility(r.after.rows,warrant,r)


def verify(relation,components,domains,*,admitted):
    r=relation.derivation
    if (type(r) is not Revision or r.after.state!='COMPLETE_BOUNDED_JOINT_TRAJECTORIES'
            or r.before.search.terminal.search.components!=components or relation.rows!=r.after.rows
            or any(x not in admitted for x in dependencies(r)) or _receive(r.prepared,domains,admitted)!=r):
        raise DiscoveryHold('changed or unadmitted joint revision derivation')
