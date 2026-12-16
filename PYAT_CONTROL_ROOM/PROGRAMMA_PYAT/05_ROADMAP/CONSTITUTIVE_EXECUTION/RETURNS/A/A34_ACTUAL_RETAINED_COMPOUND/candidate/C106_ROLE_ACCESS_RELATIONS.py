"""Derive shared activity admission from exact C93 role cells and C95 answers.
No inference from an activity denial to a particular role, or across dates.
"""
from dataclasses import dataclass
from itertools import product


class AccessHold(RuntimeError):
    pass


@dataclass(frozen=True)
class Prepared:
    inquiry: object
    batch: object | None
    revision: object | None
    relations: tuple
    visited: int
    budget: int
    state: str


def _project(requirements, before, after, budget):
    """Factor grant vectors by connected shared unresolved role cells.

    requirements: exact scoped activity identity -> original role-cell tuple.
    before/after: same cell vocabulary, strict Boolean or unresolved None.
    Returns (groups, visited); None groups means incomplete, never empty law.
    """
    if (type(budget) is not int or budget < 1 or before.keys()!=after.keys()
            or any(v is not None and type(v) is not bool for v in (*before.values(),*after.values()))
            or any(v is not None and after[k] is not v for k,v in before.items())
            or any(not r or len(set(r))!=len(r) or not set(r)<=before.keys()
                   or any(before[k] is False for k in r) or not any(before[k] is None for k in r)
                   for r in requirements.values())):
        raise AccessHold('unbound or changed original role access')
    cells={g:{k for k in r if before[k] is None} for g,r in requirements.items()}
    bycell={}
    for g,ks in cells.items():
        for k in ks:bycell.setdefault(k,set()).add(g)
    pending=set(requirements);out=[];visited=0
    while pending:
        start=min(pending);stack=[start];group=set();linked=set()
        while stack:
            g=stack.pop()
            if g in group:continue
            group.add(g);pending.remove(g)
            for k in cells[g]-linked:
                linked.add(k);stack.extend(bycell[k]-group)
        grants=tuple(sorted(group));free=tuple(sorted(k for k in linked if after[k] is None))
        # The old budget charges every full Boolean assignment. Retain
        # that charge even when many assignments share a grant projection.
        remaining=budget-visited
        if len(free)>=remaining.bit_length():return None,budget
        charge=1<<len(free)
        if charge>remaining:return None,budget
        visited+=charge
        flags={g:1<<i for i,g in enumerate(grants)}
        fixed=0
        for g in grants:
            if any(after[k] is False for k in requirements[g]):fixed |= flags[g]
        # Each free cell can deny exactly the grants incident to it.
        # All attainable denial vectors are unions of these masks.
        masks={sum(flags[g] for g in bycell[k]) & ~fixed for k in free}
        denied={fixed}
        for mask in masks-{0}:
            denied.update({d|mask for d in denied})
        rows={tuple(not bool(d&flags[g]) for g in grants) for d in denied}
        out.append((grants,tuple(sorted(rows))))
    return tuple(out),visited


def _inventory(search):
    result={}
    for m in search.menus:
        for a in m.candidates:
            k=(m.template,m.tick,m.role,a.bearer)
            if k in result:raise AccessHold('duplicate dated role cell')
            result[k]=a.available
    return result


def prepare(study,inquiry,*,admitted,batch=None,join_limits=None,budget=4096):
    from C104_JOINT_INQUIRY import Inquiry
    from C97_SITUATED_PARTICIPATION import Prepared as Situated
    from C105_CORRELATED_ACCESS import Relation
    from C75_PARTICIPATION_BRIDGE import _prepare
    from C73_RELATIONAL_POSITIONS import TerminalIntent,LineageTerminalIntent
    from C93_SITUATED_OPPORTUNITIES import basis
    from C95_SITUATED_ACCESS_REVISION import Batch,prepare as revise
    from C67_MATERIAL_DISCOVERY import digest
    if (type(inquiry) is not Inquiry or inquiry not in admitted or not inquiry.warrant
            or inquiry.base not in admitted or inquiry.base.base not in admitted
            or type(budget) is not int or budget<1):raise AccessHold('unadmitted role relation inquiry')
    base=inquiry.base.base;c=base.comparison;p=base.position;i=c.prepared.intent;root=i.joined
    limits=join_limits or {}
    if (set(limits)-{'history_limits','lineage_limits'} or type(root) not in (TerminalIntent,LineageTerminalIntent)
            or root not in admitted or root.constitution.reforms or type(i.derivation) is not Situated
            or p.terminal!=root or p.claims!=i.claims
            or p.withdrawals!=i.withdrawals or p.derivation!=i.derivation.search.courses
            or any(x not in admitted for x in (c,p,c.prepared,*c.queries,*inquiry.questions))):
        raise AccessHold('requires one unreformed situated terminal and exact inquiry scope')
    actual,pairs=_prepare(study,i,admitted,limits)
    if actual!=c.prepared or not pairs or any(m not in admitted for _,m in pairs):
        raise AccessHold('changed empirical correspondence')
    prior=basis(root);before=_inventory(prior.search);after=before;revision=None
    if batch is not None:
        if type(batch) is not Batch or batch.root!=root or batch not in admitted:
            raise AccessHold('unbound dated access evidence batch')
        revision=revise(batch,admitted=admitted,**limits)
        if revision.state!='PREPARED_SITUATED_ACCESS_UPDATE':
            return Prepared(inquiry,batch,revision,(),0,budget,revision.state)
        after=_inventory(revision.search)
    expected={};rolemap={}
    for a,o in prior.assignments:
        req=tuple((a.template,a.tick,r,b) for r,b in a.roles)
        if o.key in expected or not req or not set(req)<=before.keys():raise AccessHold('unbound physical role assignment')
        v=False if any(before[k] is False for k in req) else None if any(before[k] is None for k in req) else True
        if o.admitted is not v:raise AccessHold('activity admission does not match role cells')
        expected[o.key]=v;rolemap[o.key]=req
    requirements={};scopes=set()
    for case,_ in pairs:
        f=case.field
        if (f.scope in scopes or not expected.keys()<=f.rules.keys()
                or set(f.unknown)!={k for k,v in expected.items() if v is None}
                or any(f.rules[k].admitted is not v for k,v in expected.items())):
            raise AccessHold('changed field access identity or unrelated unresolved activity')
        scopes.add(f.scope)
        requirements.update({(f.scope,k):rolemap[k] for k in f.unknown})
    groups,visited=_project(requirements,before,after,budget)
    if groups is None:return Prepared(inquiry,batch,revision,(),visited,budget,'UNSEARCHED_ROLE_RELATION')
    source=digest((root,batch))
    relations=tuple(Relation(inquiry,'C106:'+str(j),(),grants,tuple(((),row) for row in rows),
        source,'derived C93 role-cell conjunction under exact C95 access evidence; external admission required')
        for j,(grants,rows) in enumerate(groups))
    fresh,newpairs=_prepare(study,i,admitted,limits)
    if fresh!=actual or tuple((x.field.scope,x.origins) for x,_ in newpairs)!=tuple((x.field.scope,x.origins) for x,_ in pairs):
        raise AccessHold('changed role access constitution')
    return Prepared(inquiry,batch,revision,relations,visited,budget,'COMPLETE_BOUNDED_ROLE_RELATIONS')


def read(study,prepared,*,admitted,receipts=(),join_limits=None,conditional_limits=None,**budgets):
    from C105_CORRELATED_ACCESS import read as correlated
    if (type(prepared) is not Prepared or prepared.state!='COMPLETE_BOUNDED_ROLE_RELATIONS'
            or prepared not in admitted or any(r not in admitted for r in prepared.relations)
            or prepare(study,prepared.inquiry,admitted=admitted,batch=prepared.batch,join_limits=join_limits,budget=prepared.budget)!=prepared):
        raise AccessHold('unadmitted or changed derived role relations')
    result=correlated(study,prepared.inquiry,admitted=admitted,relations=prepared.relations,receipts=receipts,
                      join_limits=join_limits,conditional_limits=conditional_limits,**budgets)
    if prepared not in admitted or prepare(study,prepared.inquiry,admitted=admitted,batch=prepared.batch,
            join_limits=join_limits,budget=prepared.budget)!=prepared:
        raise AccessHold('role relation admission changed')
    return result


def reconstruct(study,prepared,after,*,admitted,warrant,join_limits=None):
    """Receive the actual C95 reconstruction, not an inferred activity grant.

    Caller independently admits C95 prepared search, regenerated opportunities
    and Revision. New scientific/claim/inquiry operands must then be rebuilt.
    """
    from C95_SITUATED_ACCESS_REVISION import receive
    if (type(prepared) is not Prepared or prepared.state!='COMPLETE_BOUNDED_ROLE_RELATIONS'
            or prepared.revision is None or prepared not in admitted or not warrant
            or prepare(study,prepared.inquiry,admitted=admitted,batch=prepared.batch,join_limits=join_limits,budget=prepared.budget)!=prepared):
        raise AccessHold('unadmitted reconstruction premise')
    return receive(prepared.revision,after,admitted=admitted,warrant=warrant,**(join_limits or {}))
