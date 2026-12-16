"""Conjunctive direct access and dated role relations across C74 institutions.
Physical bearer identity is not identity of the permission to occupy a role.
"""
from dataclasses import dataclass, replace
from C106_ROLE_ACCESS_RELATIONS import AccessHold, _project, _inventory


def direct_admission(rows, as_of):
    """Three-valued conjunction at the cut, including future-known decisions."""
    values=tuple(None if a.admission_known_at>as_of else a.admitted for a in rows)
    if not values or any(v is not None and type(v) is not bool for v in values):
        raise AccessHold('invalid direct admission conjunction')
    v=False if False in values else None if None in values else True
    return v,as_of if None in values else max(a.admission_known_at for a in rows)


def _combine(contributors, conjunctions, before):
    """One physical act; require every distinct institutional role cell.

    contributors maps joined activity -> ((component, local cells), ...).
    Without an explicit shared-authority conjunction, only already settled
    identical local admissions may agree. No uncertain permission aliasing.
    """
    expected={};requirements={}
    for key,parts in contributors.items():
        names=tuple(name for name,_ in parts)
        if not names or len(set(names))!=len(names):raise AccessHold('aliased activity contributor')
        rows=tuple(tuple((name,*cell) for cell in cells) for name,cells in parts)
        if any(not r or len(set(r))!=len(r) or not set(r)<=before.keys() for r in rows):
            raise AccessHold('unbound institutional role cell')
        states=tuple(False if any(before[k] is False for k in r) else None if any(before[k] is None for k in r) else True for r in rows)
        if key in conjunctions:
            if len(names)<2 or set(names)!=set(conjunctions[key]):raise AccessHold('lost conjunctive institution')
        elif len(names)>1 and (None in states or len(set(states))!=1):
            raise AccessHold('unwarranted shared direct permission')
        v=False if False in states else None if None in states else True
        expected[key]=v
        if v is None:requirements[key]=tuple(k for r in rows for k in r)
    if not conjunctions.keys()<=contributors.keys():raise AccessHold('unbound conjunction')
    return expected,requirements


@dataclass(frozen=True)
class Prepared:
    inquiry: object
    batches: tuple  # (component identity, admitted C95 Batch)
    revisions: tuple  # exact C95 Prepared updates
    relations: tuple
    visited: int
    budget: int
    state: str


def prepare(study,inquiry,*,admitted,batches=(),join_limits=None,budget=4096):
    from C104_JOINT_INQUIRY import Inquiry
    from C105_CORRELATED_ACCESS import Relation
    from C97_SITUATED_PARTICIPATION import Prepared as Situated
    from C74_INTERPENETRATION import JoinIntent
    from C75_PARTICIPATION_BRIDGE import _prepare
    from C93_SITUATED_OPPORTUNITIES import basis
    from C95_SITUATED_ACCESS_REVISION import Batch,prepare as revise
    from C73_RELATIONAL_POSITIONS import LineageTerminalIntent
    from C67_MATERIAL_DISCOVERY import digest
    if (type(inquiry) is not Inquiry or inquiry not in admitted or not inquiry.warrant
            or inquiry.base not in admitted or inquiry.base.base not in admitted
            or type(budget) is not int or budget<1):raise AccessHold('unadmitted joined access inquiry')
    base=inquiry.base.base;c=base.comparison;p=base.position;i=c.prepared.intent;root=i.joined
    limits=join_limits or {};batches=tuple(batches);updates=dict(batches)
    if (set(limits)-{'history_limits','lineage_limits'} or type(root) is not JoinIntent
            or root not in admitted or type(i.derivation) is not Situated
            or p.terminal!=root or p.claims!=i.claims or p.withdrawals!=i.withdrawals
            or p.derivation!=i.derivation.search.courses or len(updates)!=len(batches)
            or not updates.keys()<={x.identities.component for x in root.components}
            or any(x not in admitted for x in (c,p,c.prepared,*c.queries,*inquiry.questions))):
        raise AccessHold('changed joined inquiry or batch scope')
    actual,pairs=_prepare(study,i,admitted,limits)
    if actual!=c.prepared or not pairs or any(m not in admitted for _,m in pairs):
        raise AccessHold('changed joined source correspondence')
    before={};after={};contributors={};revisions=[];identities={}
    for comp in root.components:
        name=comp.identities.component;t=comp.terminal
        if t.constitution.reforms:raise AccessHold('reformed component requires independent reconstruction')
        local=basis(t);cells=_inventory(local.search);current=cells
        if name in updates:
            b=updates[name]
            if type(b) is not Batch or b.root!=t or b not in admitted:raise AccessHold('unbound local access receipt')
            ll=limits if type(t) is LineageTerminalIntent else {k:v for k,v in limits.items() if k!='lineage_limits'}
            v=revise(b,admitted=admitted,**ll);revisions.append((name,v))
            if v.state!='PREPARED_SITUATED_ACCESS_UPDATE':
                return Prepared(inquiry,batches,tuple(revisions),(),0,budget,v.state)
            current=_inventory(v.search)
        before.update({(name,*k):v for k,v in cells.items()});after.update({(name,*k):v for k,v in current.items()})
        am=dict(comp.identities.activities);pm=dict(comp.identities.parties)
        for a,o in local.assignments:
            key=am[o.key];req=tuple((a.template,a.tick,r,b) for r,b in a.roles)
            if not set(req)<=cells.keys():raise AccessHold('unbound local role assignment')
            v=False if any(cells[k] is False for k in req) else None if any(cells[k] is None for k in req) else True
            if v is not o.admitted:raise AccessHold('local admission differs from role cells')
            contributors.setdefault(key,[]).append((name,req))
            identities.setdefault(key,[]).append((a.tick,{pm[b] for _,b in a.roles}))
    expected,req=_combine(contributors,{q.activity:q.components for q in root.conjunctions},before)
    requirements={};scopes=set()
    for case,_ in pairs:
        f=case.field
        if (f.scope in scopes or not expected.keys()<=f.rules.keys()
                or set(f.unknown)!=set(req) or any(f.rules[k].admitted is not v for k,v in expected.items())
                or any(f.rules[k].at!=tick or parties!=set(f.rules[k].parties)
                       for k,rows in identities.items() for tick,parties in rows)):
            raise AccessHold('joined role/field identity mismatch or unrelated unknown')
        scopes.add(f.scope);requirements.update({(f.scope,k):v for k,v in req.items()})
    groups,visited=_project(requirements,before,after,budget)
    if groups is None:return Prepared(inquiry,batches,tuple(revisions),(),visited,budget,'UNSEARCHED_JOINED_ROLE_RELATION')
    from C67_MATERIAL_DISCOVERY import _LocalDigest
    local_digest=_LocalDigest();source=(root,batches)
    relations=tuple(Relation(inquiry,'C107:'+str(j),(),grants,tuple(((),row) for row in rows),local_digest(source),
        'derived component-qualified dated role conjunction; external admission required') for j,(grants,rows) in enumerate(groups))
    fresh,newpairs=_prepare(study,i,admitted,limits)
    if fresh!=actual or tuple((x.field.scope,x.origins) for x,_ in newpairs)!=tuple((x.field.scope,x.origins) for x,_ in pairs):
        raise AccessHold('changed joined constitution')
    return Prepared(inquiry,batches,tuple(revisions),relations,visited,budget,'COMPLETE_BOUNDED_JOINED_ROLE_RELATIONS')


def _verify(study,p,admitted,limits):
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_JOINED_ROLE_RELATIONS' or p not in admitted
            or prepare(study,p.inquiry,admitted=admitted,batches=p.batches,join_limits=limits,budget=p.budget)!=p):
        raise AccessHold('unadmitted or changed joined role preparation')


def read(study,p,*,admitted,receipts=(),join_limits=None,conditional_limits=None,**budgets):
    from C105_CORRELATED_ACCESS import read as correlated
    _verify(study,p,admitted,join_limits)
    if any(r not in admitted for r in p.relations):raise AccessHold('unadmitted derived relations')
    result=correlated(study,p.inquiry,admitted=admitted,relations=p.relations,receipts=receipts,
                      join_limits=join_limits,conditional_limits=conditional_limits,**budgets)
    _verify(study,p,admitted,join_limits)
    if any(r not in admitted for r in p.relations):raise AccessHold('revoked derived relations')
    return result


def revised_components(study,p,regenerated,*,admitted,warrant,join_limits=None):
    """Receive independently regenerated C95 revisions; preserve exact maps.
    Does not reissue old scope-indexed historical compatibility on new roots.
    """
    from C95_SITUATED_ACCESS_REVISION import receive
    from C73_RELATIONAL_POSITIONS import LineageTerminalIntent
    _verify(study,p,admitted,join_limits)
    old=p.inquiry.base.base.comparison.prepared.intent.joined
    rev=dict(p.revisions);regenerated=tuple(regenerated);new=dict(regenerated)
    if not warrant or len(new)!=len(regenerated) or new.keys()!=rev.keys():raise AccessHold('incomplete component regeneration')
    out=[]
    for c in old.components:
        name=c.identities.component
        if name not in rev:out.append(c);continue
        limits=join_limits or {}
        if type(c.terminal) is not LineageTerminalIntent:limits={k:v for k,v in limits.items() if k!='lineage_limits'}
        t=receive(rev[name],new[name],admitted=admitted,warrant=warrant,**limits)
        out.append(replace(c,terminal=t))
    return tuple(out)


def _scope_transport(old,new):
    """Exact bijection by inherited material law, gate law and origins."""
    pairs={};used=set()
    for a,h in old:
        matches=tuple(b for b,g in new if (a.recipes,a.rules,h)==(b.recipes,b.rules,g))
        if len(matches)!=1 or a.field.scope in pairs or matches[0].field.scope in used:
            raise AccessHold('ambiguous or lost local historical law')
        b=matches[0];pairs[a.field.scope]=b.field.scope;used.add(b.field.scope)
    if not pairs or len(used)!=len(new):raise AccessHold('changed local historical family')
    return pairs


def recompose(study,p,regenerated,candidate,*,admitted,warrant,join_limits=None):
    """Readmit a C74 join; transport explicit raw compatibility by exact laws.
    Derived C89/C90/C92 relations must be independently replayed by their owner.
    """
    from C74_INTERPENETRATION import compose,JoinIntent,HistoricalCompatibility
    from C73_RELATIONAL_POSITIONS import fields,LineageTerminalIntent
    if type(candidate) is not JoinIntent or candidate not in admitted or not candidate.warrant:
        raise AccessHold('unadmitted reconstructed join')
    components=revised_components(study,p,regenerated,admitted=admitted,warrant=warrant,join_limits=join_limits)
    old=p.inquiry.base.base.comparison.prepared.intent.joined
    if any(c not in admitted or c.terminal not in admitted for c in components):
        raise AccessHold('unadmitted revised component')
    maps=[]
    for a,b in zip(old.components,components):
        limits=join_limits or {}
        if type(a.terminal) is not LineageTerminalIntent:limits={k:v for k,v in limits.items() if k!='lineage_limits'}
        maps.append(_scope_transport(fields(a.terminal,admitted=admitted,**limits),fields(b.terminal,admitted=admitted,**limits)))
    allowed=None if old.compatibility is None else tuple(tuple(m[k] for m,k in zip(maps,row)) for row in old.compatibility)
    relation=old.historical_compatibility;revised=candidate.historical_compatibility
    if relation is not None:
        if relation.derivation is not None:raise AccessHold('derived historical relation needs owner replay')
        if type(revised) is not HistoricalCompatibility or revised not in admitted or not revised.warrant or revised.derivation is not None:
            raise AccessHold('unadmitted transported historical support')
        rows=tuple(replace(row,choices=tuple(replace(q,scope=m[q.scope]) for m,q in zip(maps,row.choices))) for row in relation.rows)
        if revised.rows!=rows:raise AccessHold('transport changed joint historical support')
    elif revised is not None:raise AccessHold('new compatibility premise requires separate inquiry')
    if candidate!=replace(old,components=components,compatibility=allowed,historical_compatibility=revised,warrant=candidate.warrant):
        raise AccessHold('changed reconstructed physical join')
    result=compose(candidate,admitted=admitted,**(join_limits or {}))
    if result.state!='COMPLETE_BOUNDED_INTERPENETRATION':raise AccessHold('incomplete reconstructed join')
    _verify(study,p,admitted,join_limits)
    return result
