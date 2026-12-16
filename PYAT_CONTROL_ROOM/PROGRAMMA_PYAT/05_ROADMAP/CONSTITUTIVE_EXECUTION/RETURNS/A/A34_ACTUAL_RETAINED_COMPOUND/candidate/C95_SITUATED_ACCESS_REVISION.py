"""Revise exact situated role access from independently warranted receipts.
No actual activity, relation or preference is enacted; no inference to other roles/dates.
"""
from dataclasses import dataclass, replace
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C73_RELATIONAL_POSITIONS import TerminalIntent, LineageTerminalIntent
from C93_SITUATED_OPPORTUNITIES import Prepared as Opportunities, prepare as opportunities, basis, verify as verify_root, dependencies as root_dependencies


@dataclass(frozen=True)
class Answer:
    template: str
    tick: int
    role: str
    bearer: str
    available: bool | None
    receipt: str
    warrant: str


@dataclass(frozen=True)
class Batch:
    root: TerminalIntent | LineageTerminalIntent
    answers: tuple[Answer, ...]
    warrant: str  # independently warranted evidence about the same dated access relations


@dataclass(frozen=True)
class Prepared:
    batch: Batch
    search: object | None
    changed: tuple
    unresolved: tuple[Answer, ...]
    contradictions: tuple[Answer, ...]
    state: str
    grade: str = 'DERIVED_SITUATED_ACCESS_UPDATE__EXTERNAL_ADMISSION_REQUIRED'


@dataclass(frozen=True)
class Revision:
    prepared: Prepared
    after: Opportunities
    grade: str = 'RECEIVED_BOUNDED_SITUATED_ACCESS_UPDATE__NO_ACTUAL_OCCURRENCE'


def source_dependencies(b):
    return (b,b.root,*root_dependencies(b.root.derivation),*b.answers)


def prepared_dependencies(p):
    return (p,*source_dependencies(p.batch),*((p.search,*p.search.menus,
             *(a for m in p.search.menus for a in m.candidates)) if p.search is not None else ()))


def dependencies(r):
    return (r,*prepared_dependencies(r.prepared),*root_dependencies(r.after))


def prepare(b,*,admitted,history_limits=None,lineage_limits=None):
    if (type(b) is not Batch or b not in admitted or not b.warrant or not b.answers
            or type(b.root) not in (TerminalIntent,LineageTerminalIntent)
            or any(x not in admitted for x in source_dependencies(b))):
        raise DiscoveryHold('unadmitted situated access answer batch')
    verify_root(b.root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    if b.root.constitution.reforms:raise DiscoveryHold('revise access before independently re-admitting conditional reforms')
    old=basis(b.root).search
    cells={(m.template,m.tick,m.role,a.bearer):a for m in old.menus for a in m.candidates}
    seen=set();updates={};unresolved=[];contradictions=[];changed=[]
    for a in b.answers:
        if (type(a) is not Answer or not a.receipt or not a.warrant or type(a.tick) is not int
                or (a.available is not None and type(a.available) is not bool)):
            raise DiscoveryHold('invalid situated access answer')
        key=(a.template,a.tick,a.role,a.bearer)
        if key not in cells or key in seen:raise DiscoveryHold('unbound or duplicate situated access answer')
        seen.add(key);prior=cells[key]
        if a.available is None:unresolved.append(a);continue
        if prior.available is not None and prior.available!=a.available:
            contradictions.append(a);continue
        if prior.available is None:
            new=replace(prior,available=a.available,receipt=a.receipt,warrant=a.warrant)
            updates[key]=new;changed.append((key,prior,new))
    if contradictions:
        return Prepared(b,None,(),tuple(unresolved),tuple(contradictions),'CONTRADICTORY_SITUATED_ACCESS_EVIDENCE')
    menus=tuple(replace(m,candidates=tuple(updates.get((m.template,m.tick,m.role,a.bearer),a) for a in m.candidates)) for m in old.menus)
    s=replace(old,menus=menus)
    if any(x not in admitted for x in source_dependencies(b)):raise DiscoveryHold('situated access admission changed')
    return Prepared(b,s,tuple(changed),tuple(unresolved),(),'PREPARED_SITUATED_ACCESS_UPDATE')


def resolve(p,after,*,admitted,history_limits=None,lineage_limits=None):
    if (type(p) is not Prepared or p.state!='PREPARED_SITUATED_ACCESS_UPDATE' or type(after) is not Opportunities
            or after.state!='COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES' or after.search!=p.search
            or any(x not in admitted for x in (*prepared_dependencies(p),*root_dependencies(after)))
            or prepare(p.batch,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)!=p
            or opportunities(p.search,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits,
                node_budget=after.node_budget,opportunity_budget=after.opportunity_budget,collision_budget=after.collision_budget)!=after):
        raise DiscoveryHold('unadmitted or changed situated access revision')
    before=basis(p.batch.root)
    # Independent access receipts change admission, not underlying activity,
    # filing, burden, resource, date or collision identities.
    if (before.constitution.gates!=after.constitution.gates or before.constitution.filings!=after.constitution.filings
            or len(before.assignments)!=len(after.assignments) or any(a!=b or replace(o,admitted=v.admitted,receipt=v.receipt)!=v
                or (o.admitted is not None and o.admitted!=v.admitted)
                for (a,o),(b,v) in zip(before.assignments,after.assignments))):
        raise DiscoveryHold('situated revision changed activity identity or established access')
    return Revision(p,after)


def receive(p,after,*,admitted,warrant,history_limits=None,lineage_limits=None):
    if not warrant:raise DiscoveryHold('unwarranted revised situated carry')
    r=resolve(p,after,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    if r not in admitted:raise DiscoveryHold('unadmitted derived situated access revision')
    return replace(p.batch.root,constitution=after.constitution,warrant=warrant,derivation=r)


def verify(root,*,admitted,history_limits=None,lineage_limits=None):
    r=root.derivation
    if (type(r) is not Revision or receive(r.prepared,r.after,admitted=admitted,warrant=root.warrant,
            history_limits=history_limits,lineage_limits=lineage_limits)!=root):
        raise DiscoveryHold('changed revised situated terminal root')
