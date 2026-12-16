"""C133 — independent temporal evidence and becoming material history.

F7 compares source-local observations, never respondents. C124 replays
the actual independently admitted historical alternatives, never an event
ledger. The two operations meet without imputing movement when F7 refuses
comparability or using a survey contrast as institutional causation.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require,episode_id
from C124_FORWARD_RECIPIENT import Demand,Reading as FormationReading

@dataclass(frozen=True)
class Phase:
    demand: Demand
    snapshot: object
    time: object     # actual F7 TimeExtent
    axes: tuple      # exact source ordered axis/ref/reading, not a name match
    warrant: str     # independently admitted relation of material cut to time

@dataclass(frozen=True)
class Plan:
    left: Phase
    right: Phase
    position_arity: int
    population_ref: object
    temporal_profile: object
    warrant: str

@dataclass(frozen=True)
class MaterialTransition:
    predecessor: str
    successor: str
    left_scope: tuple
    right_scope: tuple
    before_schedule: tuple
    after_schedule: tuple
    needs_lost: tuple
    needs_gained: tuple
    stock_changes: tuple
    new_lifetime_burdens: tuple
    relations_before: tuple
    relations_after: tuple
    relation_lineage: tuple
    controller_changes: tuple
    lifecycle: tuple
    prior_unresolved: tuple
    current_unresolved: tuple
    access_contingent: bool
    prior_material: str
    successor_material: str
    grade: str='CONDITIONAL_MODELED_MATERIAL_CHANGE__NOT_OCCURRED'

@dataclass(frozen=True)
class Reading:
    plan: Plan
    temporal: object
    left: FormationReading
    right: FormationReading
    transitions: tuple
    other_left_episodes: tuple
    state: str
    empirical_movement: object=None
    individual_transition: None=None
    causal_attribution: None=None
    selected: None=None
    route_probability: None=None
    actor_state_transition: None=None
    profile_readings: tuple=()
    chronology: str='UNRESOLVED_TIME_GEOMETRY'


def chronology(temporal):
    """Date order from F7's independently authorized geometry, not its
    instrument/construct comparability verdict or a raw release label.
    """
    g=temporal['comparability']['geometry']
    if g=='REFUSED':
        return 'UNRESOLVED_TIME_GEOMETRY'
    require(type(g) is dict,'invalid incumbent time geometry')
    state=g.get('state');order=g.get('strict_order')
    require(state in ('LEFT_BEFORE_RIGHT','RIGHT_BEFORE_LEFT','IDENTICAL','OVERLAP')
            and order==(state if state in ('LEFT_BEFORE_RIGHT','RIGHT_BEFORE_LEFT') else None),
            'inconsistent incumbent time geometry')
    if order=='RIGHT_BEFORE_LEFT':
        return 'CONTRADICTED_DATED_FORWARD_SUCCESSION'
    if order=='LEFT_BEFORE_RIGHT':
        return 'QUALIFIED_FORWARD_DATE_ORDER'
    return 'UNRESOLVED_STRICT_DATE_ORDER'


def _difference(before,after):
    x,y=dict(before),dict(after)
    return tuple((k,x.get(k),y.get(k)) for k in sorted(x.keys()|y.keys())
                 if x.get(k)!=y.get(k))

def _transitions(left,right):
    """Match exact traversed parent by whole history, not labels or stock."""
    require(left.family.state==right.family.state=='COMPLETE_BOUNDED_FORWARD_HISTORY',
            'incomplete historical alternative family')
    require(len(right.family.levels)==len(left.family.levels)+1
            and right.family.history.root==left.family.history.root
            and right.family.history.stages[:-1]==left.family.history.stages,
            'not an exact one-stage historical successor')
    # Replay orders may differ under owner solver enumeration. Identity
    # equality is full episode equality, not set equality of stock/schedule.
    prior=left.family.levels[-1];earlier=right.family.levels[-2]
    keys={episode_id(e):e for e in prior}
    require(len(keys)==len(prior)==len(earlier)
            and all(keys.get(episode_id(e))==e for e in earlier),
            'changed predecessor historical family')
    parent_id=right.family.history.stages[-1].parent_id
    require(parent_id in keys,'unbound traversed parent')
    parent=keys[parent_id]
    def by_scope(reading):
        rows={}
        for c in reading.cases:
            require(c.scope not in rows,'duplicate material case')
            rows[c.scope]=c.material.state
        for scope,pid,missing,es in reading.unavailable:
            require(scope not in rows and missing,'duplicate or empty unavailable course')
            rows[scope]='NO_CONTINUING_ACTIVITY'
        return rows
    a,b=by_scope(left),by_scope(right)
    require(parent.scope in a,'predecessor omitted from recipient')
    out=[]
    for e in right.family.levels[-1]:
        require(e.scope in b and e.history[:-1]==parent.history and e.origins==parent.origins
                and e.assumption_ids[:len(parent.assumption_ids)]==parent.assumption_ids,
                'successor lost exact historical lineage')
        old,new=dict(parent.lifetime_burdens),dict(e.lifetime_burdens)
        require(all(new.get(k,0)>=v for k,v in old.items()),'lifetime burden lost')
        added=tuple((k,v-old.get(k,0)) for k,v in sorted(new.items()) if v!=old.get(k,0))
        out.append(MaterialTransition(parent_id,episode_id(e),parent.scope,e.scope,parent.schedule,e.schedule,
            tuple(sorted(set(parent.attained)-set(e.attained))),tuple(sorted(set(e.attained)-set(parent.attained))),
            _difference(parent.stock,e.stock),added,parent.relations,e.relations,e.lineage,
            (tuple(sorted(set(parent.controllers)-set(e.controllers))),
             tuple(sorted(set(e.controllers)-set(parent.controllers)))),
            e.lifecycle,e.prior_unresolved,e.unresolved,e.access_contingent,a[parent.scope],b[e.scope]))
    require(len({t.successor for t in out})==len(out),'duplicate successor episode')
    return tuple(out),tuple(k for k in keys if k!=parent_id)

def _read(left_study,right_study,left_finding,right_finding,plan,*,admitted,entrances,registry,
          profile_plans=(),profile_limits=None,_local_profiles=None):
    """Cold exact source-local F7, actual C124 at both historical cuts.
    
    Registry supplies candidate F7 authority only; this does not issue
    original-wave science. Noncomparable evidence may not constrain material
    transition or make a profile persist across cuts. No path weights.
    """
    from C35_TARGET_FAMILY import capture,Snapshot
    from mastra import recipient as r
    from C124_FORWARD_RECIPIENT import read as formation_read
    from temporal_method_candidate import (TimeExtent,TemporalComparabilityProfile,
        compare_s04_temporal_joint,prepare_s04_temporal_joint)
    require(type(plan) is Plan and plan in admitted and plan.warrant
            and type(admitted) is tuple and type(plan.temporal_profile) is TemporalComparabilityProfile
            and plan.temporal_profile in admitted and type(plan.position_arity) is int,
            'unadmitted temporal material plan')
    phases=(plan.left,plan.right);studies=(left_study,right_study);findings=(left_finding,right_finding)
    calls=tuple(s.calls for s in studies)
    require(all(type(p) is Phase and p in admitted and p.warrant and type(p.demand) is Demand
                and p.demand in admitted and type(p.snapshot) is Snapshot and p.snapshot in admitted
                and type(p.time) is TimeExtent for p in phases),
            'unadmitted dated material phase')
    require(left_study is not right_study and plan.left.snapshot.basis!=plan.right.snapshot.basis,
            'temporal waves must be independent source cuts')
    require(plan.left.demand.history.root==plan.right.demand.history.root
            and plan.right.demand.history.stages[:-1]==plan.left.demand.history.stages
            and len(plan.right.demand.history.stages)==len(plan.left.demand.history.stages)+1,
            'exact material continuity required')
    def live():
        require(tuple(s.calls for s in studies)==calls and plan in admitted
                and all(p in admitted and p.demand in admitted and p.snapshot in admitted
                        and capture(s)==p.snapshot for p,s in zip(phases,studies)),
                'changed temporal source or material admission')
        workspaces=[]
        for p,s,f in zip(phases,studies,findings):
            owner,q=r._resolve(s,f)
            expected=tuple((k,s.refs[k],s.meanings[k]) for k in f.question.axes)
            require(expected==p.axes and q.ref==p.demand.source_query
                    and f.receipt.ref==p.demand.source_receipt
                    and tuple(map(r.exact_ref,q.target_refs))==tuple(v for k,v,m in p.axes),
                    'changed source-local wave interpretation')
            workspaces.append(owner.joint_workspace(q.ref))
        return tuple(workspaces)
    scope=dict(left_axes=tuple(range(len(plan.left.axes))),right_axes=tuple(range(len(plan.right.axes))),
               position_arity=plan.position_arity,left_time=plan.left.time,right_time=plan.right.time,
               population_ref=plan.population_ref)
    ws=live()
    d=prepare_s04_temporal_joint(*ws,**scope)
    require(d.governed_use_ref==plan.temporal_profile.governed_use_ref,'changed exact temporal use')
    temporal=compare_s04_temporal_joint(*ws,profile=plan.temporal_profile,registry=registry,**scope)
    profiles=()
    if profile_plans:
        from C129_FORWARD_PROFILE_STAFFING import Plan as ProfilePlan,read as profile_read
        require(type(profile_plans) is tuple and len(profile_plans)==2
                and all(type(q) is ProfilePlan and q in admitted and q.demand==p.demand
                        and q.snapshot==p.snapshot and q.source_axes==p.axes
                        for q,p in zip(profile_plans,phases)),
                'unbound source-local temporal staffing plan')
        if _local_profiles is None:
            profiles=tuple(profile_read(s,f,q,admitted=admitted,entrances=entrances,**(profile_limits or {}))
                           for s,f,q in zip(studies,findings,profile_plans))
        else:
            # Private same-operation reuse by C136 only. These are live
            # C129 outputs obtained by its actual read, never sealed claims.
            from C129_FORWARD_PROFILE_STAFFING import Reading as ProfileReading
            require(type(_local_profiles) is tuple and len(_local_profiles)==2
                    and all(type(x) is ProfileReading and x.plan==q and x.base.demand==q.demand
                            for x,q in zip(_local_profiles,profile_plans)),
                    'changed same-operation local staffing')
            profiles=_local_profiles
        left,right=tuple(x.base for x in profiles)
    else:
        left,right=tuple(formation_read(s,f,p.demand,admitted=admitted,entrances=entrances)
                         for s,f,p in zip(studies,findings,phases))
    # Temporal noncomparability cannot prevent the independent material read.
    # Conversely a material effect does not turn unknown movement into zero.
    if all(x.state=='COMPLETE_BOUNDED_FORWARD_RECIPIENT' for x in (left,right)):
        transitions,other=_transitions(left,right)
        state='COMPLETE_CONDITIONAL_TEMPORAL_MATERIAL_READ'
    else:
        transitions,other=(),()
        state='HELD_INCOMPLETE_MATERIAL_HISTORY'
    ws=live()
    require(compare_s04_temporal_joint(*ws,profile=plan.temporal_profile,registry=registry,**scope)==temporal,
            'changed temporal comparison during material receiving')
    live()
    movement=temporal['movement']
    if movement is not None:
        require(temporal['state'] in ('OBSERVED_RAW_JOINT_NO_CHANGE','OBSERVED_RAW_JOINT_REDISTRIBUTION')
                and all(movement[k] is None for k in ('individual_transition','intermediate_history','causal_attribution')),
                'unqualified individual temporal movement')
    date_grade=chronology(temporal)
    if state=='COMPLETE_CONDITIONAL_TEMPORAL_MATERIAL_READ' and date_grade=='CONTRADICTED_DATED_FORWARD_SUCCESSION':
        state=date_grade
    return Reading(plan,temporal,left,right,transitions,other,state,movement,
                   profile_readings=profiles,chronology=date_grade)


def read(left_study,right_study,left_finding,right_finding,plan,*,admitted,entrances,registry,
         profile_plans=(),profile_limits=None):
    """Public temporal reader always acquires its own live local results."""
    return _read(left_study,right_study,left_finding,right_finding,plan,admitted=admitted,
                entrances=entrances,registry=registry,profile_plans=profile_plans,
                profile_limits=profile_limits)
