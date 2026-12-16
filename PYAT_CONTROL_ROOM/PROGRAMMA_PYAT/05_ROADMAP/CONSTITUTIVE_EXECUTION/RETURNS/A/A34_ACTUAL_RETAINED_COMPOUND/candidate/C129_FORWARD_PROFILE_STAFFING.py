"""C129 — profile-conditioned reproduction in historically becoming formations.

Actual C124 replay and C6 consumer, plus actual same-bearer finite assignment.
No assignment is an observed respondent or enacted history. Historical
uncertainty, role law, burden and need succession are not conditioned away.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require,episode_id
from C128_PROFILE_COURSE_RECIPIENT import _staffer
from C124_FORWARD_RECIPIENT import _read,recipe_path_qualified,material_path_clear

@dataclass(frozen=True)
class Binding:
    scope: tuple
    links: tuple  # actual mastra.participation.Participation prerequisites
    warrant: str

@dataclass(frozen=True)
class Plan:
    demand: object
    snapshot: object
    claim: str
    bearer: str
    source_axes: tuple # axis, exact ref, meaning in C6 order
    bindings: tuple[Binding,...]
    warrant: str

@dataclass(frozen=True)
class Witness:
    episode: str
    table: tuple
    schedule: tuple
    current_unresolved: tuple
    earlier_unresolved: tuple
    access_contingent: bool
    recipe_state: str
    lifetime_burdens: tuple
    qualified_without_unresolved_history: bool
    material_history: tuple=()

@dataclass(frozen=True)
class Profile:
    scope: tuple
    entrance_ref: object
    profile: tuple
    lower: bool | None
    upper: bool | None
    qualified_lower: bool | None
    state: str
    witnesses: tuple[Witness,...]
    grade: str='CONDITIONAL_PREFIX_AND_ROLE_LAW__HYPOTHETICAL_PROFILE_AVAILABILITY'
    probability: None=None
    recipe_history: tuple=()

@dataclass(frozen=True)
class Reading:
    base: object
    plan: Plan
    profiles: tuple[Profile,...]
    held: tuple
    state: str
    selected: None=None
    route_probability: None=None
    actor_state_transition: None=None

def _qualify(episodes,tables,staff,profile,demand,recipe,*,budget,material_paths=None):
    """All finite profile laws and exact schedules on this conditional field.
    Lower is necessary availability within the field/role law, not necessary
    occurrence. A second lower bound additionally requires resolved history.
    """
    from mastra.families import Held
    require(tables and type(budget) is int and budget>0,'invalid profile search budget')
    known=True;possible=False;qualified=True;out=[];visited=0
    for table in tables:
        lo=hi=q=False
        for e in episodes:
            if visited>=budget:raise Held('forward profile witness budget')
            visited+=1
            if not set(demand.activities)<=set(e.schedule) or set(demand.withdrawn)&set(e.controllers):
                continue
            if not staff(table,e.schedule,profile):continue
            hi=True;lo|=not e.unresolved
            resolved=not (e.unresolved or e.prior_unresolved or e.access_contingent)
            eid=episode_id(e)
            path=() if material_paths is None else material_paths[eid]
            warranted=(resolved and recipe=='MAPPED_RECIPE_COMPATIBLE'
                       and (material_paths is None or material_path_clear(path)))
            q|=warranted
            out.append(Witness(eid,table,e.schedule,e.unresolved,e.prior_unresolved,
                               e.access_contingent,recipe,e.lifetime_burdens,warranted,path))
        known&=lo;possible|=hi;qualified&=q
    return known,possible,qualified,tuple(out),visited

def read(study,finding,plan,*,admitted,entrances,table_budget=4096,cell_budget=65536,witness_budget=65536):
    from mastra import recipient as r
    from mastra.families import Held
    from mastra.participation import Participation,Correspondence
    from C35_TARGET_FAMILY import capture
    from C103_CONDITIONAL_COHORT import _project
    require(type(plan) is Plan and plan in admitted and plan.warrant and plan.claim and plan.bearer
            and plan.snapshot in admitted and capture(study)==plan.snapshot
            and type(plan.bindings) is tuple
            and all(type(n) is int and n>0 for n in (table_budget,cell_budget,witness_budget)),
            'unadmitted forward profile plan')
    before=plan.snapshot;calls=study.calls
    def live():
        r._resolve(study,finding)
        require(capture(study)==before and study.calls==calls and plan in admitted
                and all(b in admitted and all(l in admitted for l in b.links) for b in plan.bindings),
                'changed live source or profile admission')
    axes=tuple((k,study.refs[k],study.meanings[k]) for k in finding.question.axes)
    require(axes==plan.source_axes,'changed C6 profile meaning')
    r._resolve(study,finding)
    base,pairs=_read(study,finding,plan.demand,admitted=admitted,entrances=entrances)
    if base.state!='COMPLETE_BOUNDED_FORWARD_RECIPIENT':
        live()
        return Reading(base,plan,(),(),base.state)
    groups={}
    for e,f in pairs:
        if f.scope not in groups:groups[f.scope]=(f,[])
        groups[f.scope][1].append(e)
    bmap={}
    for b in plan.bindings:
        require(type(b) is Binding and b in admitted and b.warrant and b.scope in groups
                and b.scope not in bmap and type(b.links) is tuple and b.links
                and all(type(l) is Participation and l in admitted and l.source for l in b.links)
                and len(set(b.links))==len(b.links),'unadmitted or duplicate scope/profile link')
        bmap[b.scope]=b
    domains={a.name:a for a in before.axes};profile_axes=tuple(k for k,_,_ in axes)
    rows=[];held=[];used=0
    try:
        for c in base.cases:
            f,es=groups[c.scope];es=tuple(es)
            require(es==c.histories,'changed same-operation history family')
            claims=[tuple((b,paths) for k,b,paths in e.claims if k==plan.claim) for e in es]
            if not all(len(v)==1 and v[0][0]==plan.bearer and plan.demand.activities in v[0][1] for v in claims):
                held.append((c.scope,'NO_EXACT_CONTINUING_CLAIM_COURSE'));continue
            if c.scope not in bmap:
                held.append((c.scope,'NO_INDEPENDENT_SCOPE_PROFILE_CORRESPONDENCE'));continue
            binding=bmap[c.scope];links=binding.links
            paths=dict(c.material_histories)
            require(len(paths)==len(c.material_histories)==len(es)
                    and set(paths)=={episode_id(e) for e in es},
                    'incomplete cumulative material observation path')
            effective_recipe=(c.recipe_state if recipe_path_qualified(c.recipe_history) or c.recipe_state!='MAPPED_RECIPE_COMPATIBLE'
                              else 'UNQUALIFIED_EARLIER_GROSS_RECIPE')
            focus=tuple(a.name for a in before.axes if any(a.name in l.profile.axes for l in links))
            require(focus and {k for l in links for k in l.profile.axes}==set(focus)
                    and all(l.activity in f.rules and l.bearer in f.rules[l.activity].parties for l in links)
                    and any(l.bearer==plan.bearer and l.activity in plan.demand.activities for l in links),
                    'unbound forward modeled participation')
            model=Correspondence(before.basis,c.scope,tuple((k,domains[k].ref,domains[k].reading)
                       for k in focus),links,binding.warrant)
            expanded=tuple(dict.fromkeys((*focus,*profile_axes)))
            tables=tuple(t for t,_ in _project(before,expanded,(),table_budget,cell_budget))
            staff=_staffer(study,f,model,before,expanded,profile_axes,plan.bearer,cell_budget=cell_budget)
            for ent,v in c.provisions:
                for packet,world in v.entrances:
                    m=packet.material()
                    profile=tuple(r.canonical_json(x['candidate_state']) for x in m['hypothetical_joint_configuration'])
                    require(len(profile)==len(profile_axes) and m['world_or_actor_issuer'] is None,
                            'unbound forward entrance profile')
                    if used>=witness_budget:raise Held('total forward profile search budget')
                    lo,hi,q,ws,n=_qualify(es,tables,staff,profile,plan.demand,effective_recipe,
                                         budget=witness_budget-used,material_paths=paths)
                    used+=n
                    require(not hi or c.material.state!='BLOCKED_IN_MODEL',
                            'profile staffing contradicted physical field')
                    rows.append(Profile(c.scope,packet.ref,profile,lo,hi,q,
                        'NECESSARY' if lo else 'POSSIBLE' if hi else 'IMPOSSIBLE',ws,recipe_history=c.recipe_history))
    except Held:
        live()
        return Reading(base,plan,(),tuple(held),'HELD_INCOMPLETE_FORWARD_PROFILE_STAFFING')
    live()
    return Reading(base,plan,tuple(rows),tuple(held),
        'COMPLETE_BOUNDED_FORWARD_PROFILE_STAFFING' if rows and not held else 'PARTIAL_FORWARD_PROFILE_STAFFING')
