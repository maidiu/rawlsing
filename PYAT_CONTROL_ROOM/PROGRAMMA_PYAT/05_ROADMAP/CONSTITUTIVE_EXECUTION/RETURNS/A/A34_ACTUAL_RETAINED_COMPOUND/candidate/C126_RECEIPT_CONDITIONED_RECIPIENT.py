"""C126: receipt-conditioned course availability through actual C110 and C98.
No individual empirical profile-to-bearer linkage is inferred.
"""
from dataclasses import dataclass
from C67_MATERIAL_DISCOVERY import DiscoveryHold

COMPLETE=('COMPLETE_BOUNDED_CORRELATED_INQUIRY','COMPLETE_NO_SUFFICIENT_CORRELATED_OFFER')

def require(ok,message):
    if not ok:raise DiscoveryHold(message)

@dataclass(frozen=True)
class Support:
    scope: tuple
    withdrawn: tuple
    claim: str
    course: tuple
    state: str
    lower: bool | None
    upper: bool | None
    witnesses: tuple  # (law index, partial grant cube, schedule, unknown required grants)
    no_known_witness: tuple
    no_possible_witness: tuple
    visited: int
    grade: str='AGGREGATE_STAFFABLE_COURSE_AVAILABILITY__NOT_PROFILE_LINKED'
    probability: None=None

def project(result,scope,withdrawn,claim,course,*,budget=65536):
    """Exact existential schedule support within each surviving law/grant cube.
    Universal availability across all completions is NOT universal occurrence.
    For positive conjunctive requirements, the lower corner of a partial cube
    is all its unspecified grants false, the upper corner all true.
    """
    require(type(budget) is int and budget>0 and type(course) is tuple and course
            and len(set(course))==len(course) and claim,'invalid course projection')
    if result.state not in COMPLETE:
        return Support(scope,withdrawn,claim,course,'HELD_CORRELATED_SUPPORT',None,None,(),(),(),0)
    reading=result.conditional
    require(reading.material.state=='COMPLETE_BOUNDED_JOINT_DISTRIBUTION',
            'incomplete material witness family')
    rows=tuple((c,o) for c in reading.material.cases for o in c.outcomes)
    expected=tuple((c.scope,c.withdrawn,i) for c in reading.material.cases for i in range(len(c.outcomes)))
    require(reading.labels==expected and len(set(expected))==len(expected),
            'changed conditional outcome labels')
    selected=[c for c in reading.material.cases if c.scope==scope and c.withdrawn==withdrawn]
    require(len(selected)==1,'unbound course field/withdrawal')
    unknown={(s,k) for s,_,ks in reading.views for k in ks}
    require(len(unknown)==sum(len(ks) for s,_,ks in reading.views),'aliased unresolved scope')
    # Keep schedule identity, not just attainment labels: rival schedules in
    # one outcome can contain different concrete courses.
    reqs=[]
    for i,(c,o) in enumerate(rows):
        if c.scope!=scope or c.withdrawn!=withdrawn or claim not in o.attained:continue
        req=frozenset((scope,k) for k in o.unresolved)
        require(req<=unknown,'unbound outcome access requirement')
        reqs.append((i,frozenset(o.schedules),req))
    require(result.cubes,'empty complete correlated family')
    witnesses=[];nlo=[];nhi=[];visited=0;seen=set()
    for j,items in result.cubes:
        d=dict(items)
        require(type(j) is int and 0<=j<len(reading.laws) and len(d)==len(items)
                and set(d)<=unknown and all(type(v) is bool for v in d.values()),
                'invalid scoped grant cube')
        cube=(j,frozenset(items))
        require(cube not in seen,'duplicate correlated grant cube');seen.add(cube)
        law=reading.laws[j]
        require(len(law.schedules)==len(rows),'incomplete exact staffed schedule inventory')
        known=False;possible=False
        for i,base,req in reqs:
            supported=law.schedules[i]
            require(set(supported)<=base,'staffing witness outside material outcome')
            for schedule in supported:
                if visited>=budget:
                    return Support(scope,withdrawn,claim,course,'HELD_WITNESS_BUDGET',None,None,(),(),(),visited)
                visited+=1
                if not set(course)<=set(schedule) or any(d.get(k) is False for k in req):continue
                missing=tuple(sorted(k for k in req if k not in d))
                possible=True;known|=not missing
                witnesses.append((j,items,schedule,missing))
        if not known:nlo.append((j,items))
        if not possible:nhi.append((j,items))
    lower,upper=not nlo,bool(witnesses)
    return Support(scope,withdrawn,claim,course,'NECESSARY' if lower else 'POSSIBLE' if upper else 'IMPOSSIBLE',
                   lower,upper,tuple(witnesses),tuple(nlo),tuple(nhi),visited)

@dataclass(frozen=True)
class Reading:
    step: object
    retained: object | None
    support: tuple
    state: str
    profile_conditioned_support: None=None
    profile_grade: str='HELD_NO_INDIVIDUAL_PROFILE_TO_BEARER_ASSIGNMENT_WITNESS'
    selected: None=None
    probability: None=None
    actor_state_transition: None=None

def live_sources(old_study,new_study,plan,admitted,calls):
    """Revalidate BOTH historical sources after every recipient operation.

    Same-operation C110's own closing check precedes C98/C6 and profile
    refinement. It is not a lease for subsequent work.
    """
    from C35_TARGET_FAMILY import capture,Snapshot
    from C110_JOINT_REGENERATION import Plan
    from C108_RECONSTRUCTION import Plan as AccessPlan
    from C106_ROLE_ACCESS_RELATIONS import Prepared as Local
    from C107_JOINED_ACCESS import Prepared as Joined
    require(type(plan) is Plan and type(plan.access) is AccessPlan
            and type(plan.access.access) in (Local,Joined)
            and type(plan.snapshot) is Snapshot,'unbound original joint source plan')
    source=plan.access.access
    inquiry=source.inquiry
    original=inquiry.base.base.comparison.prepared.intent.snapshot
    require(type(original) is Snapshot and all(x in admitted for x in
            (plan,plan.access,source,inquiry,original,plan.snapshot,*plan.receipts))
            and (old_study.calls,new_study.calls)==calls,
            'changed original source or receipt admission')
    require(capture(old_study)==original and capture(new_study)==plan.snapshot
            and (old_study.calls,new_study.calls)==calls,
            'changed live historical or successor source')


def read(old_study,new_study,plan,finding,bound,*,admitted,entrance=None,c6=(),
         witness_budget=65536,join_limits=None,conditional_limits=None,relation_budget=4096,**budgets):
    """Read actual current C110 conditioned support beside actual C98/C6.
    Recompute from original receipts; a passed-in Step/cube array is never trusted.
    """
    from C110_JOINT_REGENERATION import Plan,advance
    from C98_SITUATED_RETAINED_FAMILY import Bound,read as retained_read
    require(type(admitted) is tuple and type(plan) is Plan and plan in admitted
            and type(bound) is Bound and bound in admitted,
            'unadmitted receipt-conditioned recipient')
    old_calls,new_calls=old_study.calls,new_study.calls
    calls=(old_calls,new_calls)
    live_sources(old_study,new_study,plan,admitted,calls)
    step=advance(old_study,new_study,plan,admitted=admitted,join_limits=join_limits,
                 conditional_limits=conditional_limits,relation_budget=relation_budget,**budgets)
    if step.state not in COMPLETE or step.pending or step.empirical_step is None:
        live_sources(old_study,new_study,plan,admitted,calls)
        return Reading(step,None,(),step.state)
    # Original carried evidence must survive both transformations, not just
    # be a present object on a newly fabricated recipient request.
    require(step.carried and not step.conflicts,'nonempty original carried receipt required for this reader')
    emp=step.empirical_step;result=emp.result
    require(result is not None and result.state in COMPLETE and result.inquiry==emp.inquiry
            and all(a in admitted and b in admitted for a,b in step.carried)
            and all(a in admitted and b in admitted for a,b in emp.carried),
            'changed carried receipt admission')
    # The actual transports preserve receipt order; equality works for
    # nested admitted objects without imposing a new hashability requirement.
    require(tuple(a for a,b in emp.carried)==tuple(b for a,b in step.carried)
            and tuple(b for a,b in emp.carried)==result.receipts,
            'lost or substituted original receipt in empirical successor')
    dist=result.inquiry.base.base
    search=bound.prepared.search;position=dist.position;intent=dist.comparison.prepared.intent
    claims=[c for c in position.claims if c.key==search.claim]
    require(len(claims)==1 and search.courses==position.derivation==intent.derivation.search.courses
            and position.terminal==intent.joined and position.claims==intent.claims
            and search.withdrawals==position.withdrawals,
            'recipient not the same exact staffed course constitution')
    claim=claims[0]
    retained=retained_read(new_study,finding,bound,admitted=admitted,entrance=entrance,c6=c6,**(join_limits or {}))
    rows=[]
    for course,withdrawn,reading in retained.results:
        require(course in claim.alternatives and withdrawn in position.withdrawals,
                'recipient not an exact conditioned claim course')
        for c in reading.cases:
            p=project(result,c.field_scope,withdrawn,claim.key,course,budget=witness_budget)
            require(not(p.upper is True and c.material.state=='BLOCKED_IN_MODEL'),
                    'conditioned staffing contradicts incumbent material field')
            rows.append(p)
    require((old_study.calls,new_study.calls)==(old_calls,new_calls)
            and all(a in admitted for a in plan.receipts) and bound in admitted,
            'source acquisition or original receipt changed during recipient')
    live_sources(old_study,new_study,plan,admitted,calls)
    state='HELD_COURSE_PROJECTION' if any(p.lower is None for p in rows) else 'COMPLETE_BOUNDED_RECEIPT_CONDITIONED_COURSES'
    return Reading(step,retained,tuple(rows),state)
