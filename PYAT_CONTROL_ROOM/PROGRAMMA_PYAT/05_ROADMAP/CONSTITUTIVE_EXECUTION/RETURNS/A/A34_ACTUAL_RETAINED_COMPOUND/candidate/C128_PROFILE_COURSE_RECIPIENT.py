"""C128: profile-qualified conditional course staffing through existing owners.

No actual person, respondent linkage, profile draw, or actor permission.
A sourcefree C6 whole cell can be used as a *hypothetical* bearer constraint
only under independently admitted correspondence to the same finite cohort.
"""
from dataclasses import dataclass
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C126_RECEIPT_CONDITIONED_RECIPIENT import read as receipt_read,require,live_sources

@dataclass(frozen=True)
class Correspondence:
    demand: object  # exact C98 Bound
    claim: str
    bearer: str
    source_receipt: object
    axes: tuple     # ordered (axis, exact source ref, meaning)
    warrant: str

@dataclass(frozen=True)
class ProfileSupport:
    scope: tuple
    course: tuple
    withdrawn: tuple
    entrance_ref: object
    bearer: str
    profile: tuple
    lower: bool | None
    upper: bool | None
    state: str
    witnesses: tuple  # coarse law, cube, refined full table, feasible schedule
    visited: int
    grade: str='HYPOTHETICAL_PROFILE_CONSTRAINED_STAFFING__NOT_INDIVIDUAL_INFERENCE'
    probability: None=None

@dataclass(frozen=True)
class Reading:
    receipt_conditioned: object
    correspondence: Correspondence
    profiles: tuple
    state: str
    selected: None=None
    actor_state_transition: None=None
    probability: None=None

def _law_key(focus,offers):
    return (frozenset(focus),tuple(frozenset(v) for v in offers))

def _refinements(snapshot,reading,focus,expanded,offers,*,table_budget,cell_budget):
    """Reopen the SAME finite system on a larger exact joint scope.

    Every surviving coarse law must retain at least one refinement. No
    product of marginal counts, no empirical weighting of alternative laws.
    """
    from C103_CONDITIONAL_COHORT import _project
    projections=_project(snapshot,expanded,(*offers,focus),table_budget,cell_budget)
    keys={_law_key(l.focus_counts,l.offer_counts):j for j,l in enumerate(reading.laws)}
    require(len(keys)==len(reading.laws),'aliased coarse law')
    out={j:[] for j in range(len(reading.laws))}
    for table,rows in projections:
        require(len(rows)==len(offers)+1,'incomplete refined projections')
        k=_law_key(rows[-1],rows[:-1])
        require(k in keys,'refined joint introduced a new coarse law')
        out[keys[k]].append(table)
    require(all(out.values()),'missing refinement of existing coarse law')
    return {j:tuple(v) for j,v in out.items()}

def _staffer(study,field,model,snapshot,expanded,profile_axes,bearer,*,cell_budget):
    """Build actual incumbent assignment, constrained to one fictional slot.

    A fixed profile consumes one full-case capacity alongside every other
    participant. The same bearer keeps one cell for all chosen practices.
    """
    import z3 as z
    from itertools import product
    from C103_CONDITIONAL_COHORT import _conditional_field
    from mastra.participation import _bind,_slots,_assignment,_check
    from mastra.families import Held
    view,model=_conditional_field(field,model)
    domains={a.name:a.states for a in snapshot.axes}
    original=_bind(study,view,model,snapshot.basis,domains)
    require(set(original)<=set(expanded) and set(profile_axes)<=set(expanded),
            'unbound expanded profile scope')
    size=1
    for k in expanded:size*=len(domains[k])
    if size>cell_budget:raise Held('expanded profile table budget')
    cells=tuple(product(*(domains[k] for k in expanded)))
    slots=_slots(view,model,expanded,cells)
    if len(slots)*size>cell_budget:raise Held('profile assignment cell budget')
    require(bearer in slots,'claimant lacks independent participation slot')
    guarded={r:[(k,c,True) for k,c in links] for r,links in slots.items()}
    material=list(view.solver.assertions())
    placed,usage=_assignment(material,view.choices,guarded,cells)
    solver=z.Solver();solver.set(timeout=10000);solver.add(*material)
    ix=tuple(expanded.index(k) for k in profile_axes)
    def supports(table,schedule,profile):
        counts=dict(table)
        require(len(counts)==len(table) and set(counts)==set(cells)
                and all(type(n) is int and n>=0 for n in counts.values())
                and sum(counts.values())==snapshot.basis.frame[1]
                and set(schedule)<=view.rules.keys() and len(profile)==len(ix),
                'unbound full profile staffing witness')
        # This existential query is NOT the actual assignment of an observed
        # person. It cannot create a profile when the full cell has zero count.
        admissible=[v for c,v in placed[bearer].items()
                    if tuple(c[i] for i in ix)==profile and counts[c]>0]
        if not admissible:return False
        return _check(solver,z.Or(*admissible),
            *(v==(k in schedule) for k,v in view.choices.items()),
            *(usage[c]<=n for c,n in counts.items()))==z.sat
    return supports

def _project(support,cubes,refinements,staff,profile,*,budget):
    """Quantify schedule existence *inside* each (law, grant, refined table).

    For a partial grant cube the all-negative/all-positive corners bound
    monotone conjunctive availability. Absence of a profile in a compatible
    table counts as no availability, not as an excluded denominator.
    """
    from mastra.families import Held
    require(type(budget) is int and budget>0 and cubes,'invalid profile witness budget')
    by_cube={}
    for j,items,schedule,missing in support.witnesses:
        by_cube.setdefault((j,items),[]).append((schedule,missing))
    known=True;possible=False;witnesses=[];visited=0;cache={}
    for j,items in cubes:
        require(j in refinements and refinements[j],'missing profile refinement')
        for table in refinements[j]:
            lo=hi=False
            for schedule,missing in by_cube.get((j,items),()):
                if visited>=budget:raise Held('profile witness budget')
                visited+=1;key=(table,schedule)
                if key not in cache:cache[key]=staff(table,schedule,profile)
                if cache[key]:
                    hi=True;lo|=not missing
                    witnesses.append((j,items,table,schedule,missing))
            known&=lo;possible|=hi
    return known,possible,tuple(witnesses),visited

def read(old_study,new_study,plan,finding,bound,correspondence,*,admitted,entrance,c6,
         table_budget=4096,profile_budget=65536,cell_budget=65536,join_limits=None,**limits):
    """Actual replay; consume C6 whole-cell candidate as an explicit scenario.

    The original raw C6 law remains untouched. A new support answer is only
    about a fictional bearer in the same independently admitted finite law.
    """
    from mastra.families import Held
    from mastra import recipient as r
    from C35_TARGET_FAMILY import capture
    from C75_PARTICIPATION_BRIDGE import _prepare
    require(type(correspondence) is Correspondence and correspondence in admitted
            and correspondence.demand==bound and correspondence.warrant
            and correspondence.claim==bound.prepared.search.claim
            and correspondence.source_receipt==finding.receipt.ref
            and all(type(n) is int and n>0 for n in (table_budget,profile_budget,cell_budget)),
            'unadmitted profile/course correspondence')
    calls=(old_study.calls,new_study.calls)
    live_sources(old_study,new_study,plan,admitted,calls)
    before=plan.snapshot
    actual_axes=tuple((k,new_study.refs[k],new_study.meanings[k]) for k in finding.question.axes)
    require(actual_axes==correspondence.axes,'changed profile source interpretation')
    r._resolve(new_study,finding)
    base=receipt_read(old_study,new_study,plan,finding,bound,admitted=admitted,
                      entrance=entrance,c6=c6,join_limits=join_limits,**limits)
    if base.state!='COMPLETE_BOUNDED_RECEIPT_CONDITIONED_COURSES':
        live_sources(old_study,new_study,plan,admitted,calls)
        return Reading(base,correspondence,(),base.state)
    result=base.step.empirical_step.result
    dist=result.inquiry.base.base
    prepared=dist.comparison.prepared;intent=prepared.intent
    claim,=tuple(c for c in intent.claims if c.key==correspondence.claim)
    require(claim.bearer==correspondence.bearer and intent.snapshot==before,
            'changed claimant or finite frame')
    fresh,pairs=_prepare(new_study,intent,admitted,join_limits or {})
    require(fresh==prepared and pairs and all(m in admitted for _,m in pairs),
            'changed original profile correspondence')
    focus=tuple(a for a,_,_ in pairs[0][1].axes)
    require(all(tuple(a for a,_,_ in m.axes)==focus for _,m in pairs),'incompatible staffing scope')
    profile_axes=tuple(k for k,_,_ in correspondence.axes)
    expanded=tuple(dict.fromkeys((*focus,*profile_axes)))
    try:
        refinements=_refinements(before,result.conditional,focus,expanded,intent.offers,
                                 table_budget=table_budget,cell_budget=cell_budget)
        staff={x.field.scope:_staffer(new_study,x.field,m,before,expanded,profile_axes,
            claim.bearer,cell_budget=cell_budget) for x,m in pairs}
        support={(s.scope,s.withdrawn,s.course):s for s in base.support}
        rows=[];used=0
        for course,w,reading in base.retained.results:
            for c in reading.cases:
                s=support[c.field_scope,w,course]
                require(c.provision is not None,'missing actual C6 entrance provision')
                for packet,world in c.provision.entrances:
                    m=packet.material()
                    profile=tuple(r.canonical_json(x['candidate_state']) for x in m['hypothetical_joint_configuration'])
                    require(len(profile)==len(profile_axes) and m['world_or_actor_issuer'] is None
                            and m['actor_state_transition'] is None,'unbound or issuing whole cell')
                    if used>=profile_budget:raise Held('total profile witness budget')
                    lo,hi,ws,n=_project(s,result.cubes,refinements,staff[c.field_scope],profile,
                                        budget=profile_budget-used)
                    used+=n
                    require(not hi or s.upper is True,'profile constraint expanded aggregate support')
                    rows.append(ProfileSupport(c.field_scope,course,w,packet.ref,claim.bearer,profile,
                        lo,hi,'NECESSARY' if lo else 'POSSIBLE' if hi else 'IMPOSSIBLE',ws,n))
    except Held:
        live_sources(old_study,new_study,plan,admitted,calls)
        r._resolve(new_study,finding)
        return Reading(base,correspondence,(),'HELD_INCOMPLETE_PROFILE_STAFFING')
    r._resolve(new_study,finding)
    live_sources(old_study,new_study,plan,admitted,calls)
    require((old_study.calls,new_study.calls)==calls
            and correspondence in admitted and all(q in admitted for q in plan.receipts),
            'source or original receipt changed during profile qualification')
    return Reading(base,correspondence,tuple(rows),'COMPLETE_BOUNDED_PROFILE_STAFFING' if rows else 'HELD_NO_DISCLOSABLE_PROFILE')
