"""Replay downstream reproductive and empirical operands after C95 access revision.
The staged operation proposes objects for independent admission; never admits them.
"""
from dataclasses import dataclass, replace
from C106_ROLE_ACCESS_RELATIONS import AccessHold


@dataclass(frozen=True)
class Plan:
    access: object  # exact C106 or C107 preparation
    regenerated: tuple  # local (Opportunities,) or joined (component, Opportunities) pairs
    root: object  # independently received revised root
    warrant: str


@dataclass(frozen=True)
class Step:
    plan: Plan
    state: str
    pending: tuple = ()
    inquiry: object = None
    retired: tuple = ()  # old access question, established direct admission
    audit: tuple = ()
    result: object = None


def _delta(old, new):
    """Require the same physical world except source identity and direct access."""
    if (old.scope[:3]!=new.scope[:3] or old.initial!=new.initial or old.obligations!=new.obligations
            or old.rules.keys()!=new.rules.keys() or not new.unknown<=old.unknown):
        raise AccessHold('changed physical constitution during access revision')
    for k,a in old.rules.items():
        b=new.rules[k]
        if replace(a,source=b.source,admitted=b.admitted,admission_known_at=b.admission_known_at)!=b:
            raise AccessHold('changed physical activity during access revision')
        if k not in old.unknown and (a.admitted,a.admission_known_at)!=(b.admitted,b.admission_known_at):
            raise AccessHold('changed established admission')
    settled={k:new.rules[k].admitted for k in old.unknown-new.unknown}
    if any(type(v) is not bool for v in settled.values()):raise AccessHold('nonboolean resolved access')
    return settled


def _audit(before,after,mapping):
    """Exact witness contraction, ignoring only revised scope and access labels.
    Compare every material schedule and its same-law scientific support.
    Correlated residual grants are subsequently rebuilt by C106/C107 and C105.
    """
    def index(reading,reverse=None):
        rows={};labels=[]
        for c in reading.material.cases:
            scope=c.scope if reverse is None else reverse[c.scope]
            for o in c.outcomes:
                ids={}
                for s in o.schedules:
                    k=(scope,c.withdrawn,s)
                    if k in rows:raise AccessHold('duplicate exact schedule')
                    rows[k]=(o.attained,o.gross,o.burdens,o.controllers,tuple(sorted(o.unresolved)))
                    ids[s]=k
                labels.append(ids)
        laws={}
        for law in reading.laws:
            key=(frozenset(law.focus_counts),tuple(frozenset(r) for r in law.offer_counts))
            if key in laws or len(law.schedules)!=len(labels):raise AccessHold('aliased scientific law or outcomes')
            keep=set()
            for ids,schedules in zip(labels,law.schedules):
                # Resolve each schedule through its exact outcome-local index.
                # Reuse the full scoped key allocated during material indexing.
                try:keep.update(ids[s] for s in schedules)
                except KeyError:raise AccessHold('unbound supported schedule') from None
            laws[key]=keep
        return rows,laws
    reverse={new:old for old,(new,_) in mapping.items()}
    if len(reverse)!=len(mapping):raise AccessHold('aliased revised field')
    a,al=index(before);b,bl=index(after,reverse)
    expected={}
    for k,v in a.items():
        settled=mapping[k[0]][1]
        if any(settled.get(x) is False for x in k[2]):continue
        expected[k]=(*v[:4],tuple(x for x in v[4] if x not in settled))
    if expected!=b or al.keys()!=bl.keys() or any(al[k]&b.keys()!=bl[k] for k in al):
        raise AccessHold('reconstructed material or scientific witness contraction differs')
    return (len(a),len(b),len(al),sum(map(len,al.values())),sum(map(len,bl.values())))


def _map_fields(old,new,oldpairs,newpairs,admitted,limits):
    from C74_INTERPENETRATION import JoinIntent
    from C73_RELATIONAL_POSITIONS import fields,LineageTerminalIntent
    from C107_JOINED_ACCESS import _scope_transport
    def local(a,b):
        ll=limits if type(a) is LineageTerminalIntent else {k:v for k,v in limits.items() if k!='lineage_limits'}
        return _scope_transport(fields(a,admitted=admitted,**ll),fields(b,admitted=admitted,**ll))
    maps=tuple(local(a.terminal,b.terminal) for a,b in zip(old.components,new.components)) if type(old) is JoinIntent else (local(old,new),)
    target={c.identity:c.field for c,_ in newpairs};out={}
    for c,_ in oldpairs:
        key=tuple(m[k] for m,k in zip(maps,c.identity))
        if len(c.identity)!=len(maps) or key not in target:raise AccessHold('lost revised material case')
        f=target.pop(key);out[c.field.scope]=(f.scope,_delta(c.field,f))
    if target or len(out)!=len(oldpairs):raise AccessHold('nonbijective material revision')
    return out


def advance(study,plan,*,admitted,join_limits=None,conditional_limits=None,relation_budget=4096,**budgets):
    from C106_ROLE_ACCESS_RELATIONS import Prepared as Local,reconstruct,prepare as local_prepare
    from C107_JOINED_ACCESS import Prepared as Joined,recompose,prepare as joined_prepare
    from C94_SITUATED_REPRODUCTION import prepare as courses,dependencies as course_deps,receive as position
    from C97_SITUATED_PARTICIPATION import prepare as science,dependencies as science_deps,receive as participation
    from C75_PARTICIPATION_BRIDGE import _prepare
    from C102_COHORT_DISTRIBUTION import Request as Distribution
    from C103_CONDITIONAL_COHORT import Request as Conditional,read as conditional_read
    from C104_JOINT_INQUIRY import Inquiry
    from C105_CORRELATED_ACCESS import read as correlated
    if (type(plan) is not Plan or plan not in admitted or not plan.warrant or plan.root not in admitted
            or type(plan.access) not in (Local,Joined) or plan.access not in admitted):
        raise AccessHold('unadmitted reconstruction plan')
    limits=join_limits or {};access=plan.access;old=access.inquiry;original=old.base.base.comparison.prepared
    def root_check():
        if type(access) is Local:
            if len(plan.regenerated)!=1 or reconstruct(study,access,plan.regenerated[0],admitted=admitted,
                    warrant=plan.root.warrant,join_limits=limits)!=plan.root:raise AccessHold('changed local revision')
        else:
            # C95 reconstructed component warrants are supplied by the plan.
            recompose(study,access,plan.regenerated,plan.root,admitted=admitted,warrant=plan.warrant,join_limits=limits)
    root_check()
    def need(stage,*objects):
        missing=[]
        for x in objects:
            if x not in admitted and x not in missing:missing.append(x)
        return Step(plan,stage,tuple(missing)) if missing else None
    oldscience=original.intent.derivation;oldcourses=oldscience.search.courses
    search=replace(oldcourses.search,root=plan.root)
    if (hold:=need('AWAIT_COURSE_SEARCH',search)):return hold
    p=courses(search,admitted=admitted,node_budget=oldcourses.node_budget,course_budget=oldcourses.course_budget,**limits)
    if p.state!='COMPLETE_BOUNDED_REPRODUCTIVE_COURSES':return Step(plan,'UNSEARCHED_COURSES')
    if (p.absent!=oldcourses.absent or tuple((c.key,c.bearer,c.alternatives) for c in p.claims)!=
            tuple((c.key,c.bearer,c.alternatives) for c in oldcourses.claims)):
        raise AccessHold('access-only revision changed reproductive course identities')
    if (hold:=need('AWAIT_COURSES',*course_deps(p))):return hold
    pos=position(p,admitted=admitted,withdrawals=original.intent.withdrawals,warrant=plan.warrant,**limits)
    s=replace(oldscience.search,courses=p)
    if (hold:=need('AWAIT_PROFILE_SEARCH',pos,s)):return hold
    q=science(study,s,admitted=admitted,link_budget=oldscience.link_budget,**limits)
    if q.state!='COMPLETE_BOUNDED_SITUATED_PROFILE_CORRESPONDENCE':return Step(plan,'UNSEARCHED_PROFILE')
    if q.links!=oldscience.links:raise AccessHold('access-only revision changed profile correspondence')
    if (hold:=need('AWAIT_PROFILE_LINKS',*science_deps(q))):return hold
    i=participation(study,q,admitted=admitted,warrant=plan.warrant,**limits)
    if (hold:=need('AWAIT_PARTICIPATION',i)):return hold
    bridge,newpairs=_prepare(study,i,admitted,limits)
    if (hold:=need('AWAIT_BRIDGE',bridge,*(m for _,m in newpairs))):return hold
    actual,oldpairs=_prepare(study,original.intent,admitted,limits)
    if actual!=original or any(m not in admitted for _,m in oldpairs):raise AccessHold('changed original correspondence')
    mapping=_map_fields(original.intent.joined,plan.root,oldpairs,newpairs,admitted,limits)
    questions=[];retired=[]
    for question in old.questions:
        if question.kind=='empirical':questions.append(question);continue
        scope,k=question.target;new,settled=mapping[scope]
        if k in settled:retired.append((question,settled[k]))
        else:questions.append(replace(question,target=(new,k)))
    comparison=replace(old.base.base.comparison,prepared=bridge)
    base=Conditional(Distribution(comparison,pos,plan.warrant),plan.warrant)
    inquiry=Inquiry(base,tuple(questions),plan.warrant)
    if (hold:=need('AWAIT_REVISED_INQUIRY',comparison,base.base,base,*questions,inquiry)):return hold
    rel=(local_prepare if type(access) is Local else joined_prepare)(study,inquiry,admitted=admitted,join_limits=limits,budget=relation_budget)
    if not rel.state.startswith('COMPLETE_BOUNDED_'):return Step(plan,rel.state,inquiry=inquiry,retired=tuple(retired))
    if (hold:=need('AWAIT_REVISED_RELATIONS',rel,*rel.relations)):return hold
    cl={'pair_budget':1,'package_budget':1,**(conditional_limits or {})}
    before=conditional_read(study,old.base,admitted=admitted,join_limits=limits,**cl)
    result=correlated(study,inquiry,admitted=admitted,relations=rel.relations,join_limits=limits,conditional_limits=cl,**budgets)
    complete=('COMPLETE_BOUNDED_CONDITIONAL_COHORT','COMPLETE_NO_SUFFICIENT_OFFER','UNSEARCHED_INQUIRY_BUDGET')
    if before.state not in complete or result.conditional.state not in complete:
        return Step(plan,'UNSEARCHED_CONDITIONAL_REPLAY',inquiry=inquiry,retired=tuple(retired),result=result)
    audit=_audit(before,result.conditional,mapping)
    root_check()
    if plan not in admitted or any(x not in admitted for x in (inquiry,rel,*rel.relations,bridge,*science_deps(q),*course_deps(p))):
        raise AccessHold('reconstruction admission changed')
    return Step(plan,result.state,inquiry=inquiry,retired=tuple(retired),audit=audit,result=result)
