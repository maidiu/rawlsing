"""C124: replay forward formations into the incumbent retained C6 recipient.
A named conditional historical prefix is not a selected/enacted world.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import roots,advance,episode_id,require,integer,key
from C67_MATERIAL_DISCOVERY import digest

@dataclass(frozen=True)
class Stage:
    parent_id: str
    proposals: tuple
    access_plans: tuple | None = None
    recipe_plans: tuple | None = None
    observations: tuple = ()  # independently admitted C117 material challenge

@dataclass(frozen=True)
class History:
    root: object
    stages: tuple[Stage,...]
    warrant: str  # independent conditional history inquiry, not occurrence
    root_budget: int=4096
    schedule_budget: int=4096
    role_budget: int=4096
    case_budget: int=4096

@dataclass(frozen=True)
class Demand:
    history: History
    role: str
    source_query: object
    source_receipt: object
    slice_ref: object
    position: tuple
    activities: tuple
    crosswalk: str
    prefix: tuple=()
    withdrawn: tuple=()
    warrant: str=''

@dataclass(frozen=True)
class Entrance:
    entrance: str
    slot: str
    seed: int
    min_disclosure_cell_n: int=2
    budget: int=128

@dataclass(frozen=True)
class Family:
    history: History
    state: str
    levels: tuple  # complete alternatives at each stage on the conditional prefix
    recipe_readings: tuple
    visited: tuple
    selected: None=None
    material_readings: tuple=()  # stage-local exact (episode_id,evaluation) census

def replay(history,*,admitted):
    """Reconstruct exact root and every stage; never trust a caller's Field."""
    require(type(admitted) is tuple and type(history) is History and history in admitted
            and history.warrant and type(history.stages) is tuple and 1<=len(history.stages)<=8
            and all(integer(n) and n>0 for n in (history.root_budget,history.schedule_budget,
                 history.role_budget,history.case_budget)), 'unadmitted bounded forward history')
    pairs=roots(history.root,admitted=admitted,schedule_budget=history.root_budget)
    from C117_COMPOUND_FORMATION_INQUIRY import validate_material_observations,evaluate_material
    levels=[tuple(e for e,f in pairs)];recipes=[];visited=[];materials=[]
    for stage in history.stages:
        require(type(stage) is Stage and stage in admitted and type(stage.proposals) is tuple,
                'unadmitted historical stage')
        candidates=[(e,f) for e,f in pairs if episode_id(e)==stage.parent_id]
        require(len(candidates)==1,'unbound or ambiguous conditional historical prefix')
        parent,field=candidates[0]
        require(parent in admitted,'unadmitted conditional parent witness')
        require(type(stage.observations) is tuple,'exact material observation tuple required')
        observations=validate_material_observations(stage.parent_id,stage.observations,admitted)
        if stage.recipe_plans is None:
            recipes.append((None,)*len(stage.proposals))
        else:
            from C123_FORMATION_RECIPES import read
            require(type(stage.recipe_plans) is tuple and len(stage.recipe_plans)==len(stage.proposals),
                    'incomplete material source challenge')
            recipes.append(tuple(read(parent,field,p,r,admitted=admitted)
                                 for p,r in zip(stage.proposals,stage.recipe_plans)))
        if stage.access_plans is None:
            out=advance(parent,field,stage.proposals,admitted=admitted,schedule_budget=history.schedule_budget)
        else:
            from C121_FORMATION_ACCESS import advance as access_advance
            out=access_advance(parent,field,stage.proposals,admitted=admitted,
                access_plans=stage.access_plans,schedule_budget=history.schedule_budget,
                role_budget=history.role_budget,case_budget=history.case_budget)
        visited.append((out.visited,out.held))
        if out.state!='COMPLETE_BOUNDED_MODELED_SUCCESSORS':
            return Family(history,out.state,tuple(levels),tuple(recipes),tuple(visited),
                          material_readings=tuple(materials)),()
        pairs=out.episodes
        levels.append(tuple(e for e,f in pairs))
        materials.append(tuple((episode_id(e),evaluate_material(e,f,observations) if observations else
                                ('COMPATIBLE',(),(),())) for e,f in pairs))
        if not pairs:
            return Family(history,'NO_APPLICABLE_OR_FEASIBLE_SUCCESSOR',tuple(levels),tuple(recipes),tuple(visited),
                          material_readings=tuple(materials)),()
    return Family(history,'COMPLETE_BOUNDED_FORWARD_HISTORY',tuple(levels),tuple(recipes),tuple(visited),
                  material_readings=tuple(materials)),pairs

def recipe_history(family,final_pid):
    """Exact source challenge on each traversed conditional stage, not siblings."""
    stages=family.history.stages
    require(len(family.recipe_readings)==len(stages) and len(family.levels)==len(stages)+1,
            'incomplete historical recipe path')
    out=[]
    for i,(stage,readings) in enumerate(zip(stages,family.recipe_readings)):
        require(len(readings)==len(stage.proposals),'incomplete stage gross recipe readings')
        if i+1<len(stages):
            matches=tuple(e for e in family.levels[i+1] if episode_id(e)==stages[i+1].parent_id)
            require(len(matches)==1 and matches[0].assumption_ids,'ambiguous earlier conditional prefix')
            pid=matches[0].assumption_ids[-1]
        else:
            pid=final_pid
        matches=tuple((p,v) for p,v in zip(stage.proposals,readings) if key(p.packet)==pid)
        require(len(matches)==1,'unbound historical recipe proposal')
        _,v=matches[0]
        state=v.state if v is not None else 'NO_INDEPENDENT_GROSS_RECIPE_CHALLENGE'
        out.append((i,stage.parent_id,pid,state))
    return tuple(out)


def recipe_path_qualified(path):
    return bool(path) and all(x[3]=='MAPPED_RECIPE_COMPATIBLE' for x in path)


def material_histories(family):
    """Full cumulative independently challenged path for each final episode.

    Only the actual traversed predecessor at each earlier cut is carried.
    Missing challenge is explicit, never an empirical positive. The whole
    observation provenance stays bound to its exact stage and episode.
    """
    stages=family.history.stages
    require(family.state=='COMPLETE_BOUNDED_FORWARD_HISTORY' and stages
            and len(family.material_readings)==len(stages)
            and len(family.levels)==len(stages)+1,'incomplete material challenge history')
    prefix=[]
    for i,(stage,readings) in enumerate(zip(stages,family.material_readings)):
        episodes=family.levels[i+1]
        by_id={episode_id(e):e for e in episodes};evaluations=dict(readings)
        require(len(by_id)==len(episodes)==len(evaluations)==len(readings)
                and set(by_id)==set(evaluations),'changed material challenge episode census')
        provenance=tuple((o.parent_id,o.kind,o.key,o.lo,o.hi,o.source,o.correspondence)
                         for o in stage.observations)
        pids={key(p.packet) for p in stage.proposals}
        def row(eid):
            e=by_id[eid];evaluation=evaluations[eid]
            require(e.assumption_ids and e.assumption_ids[-1] in pids
                    and type(evaluation) is tuple and len(evaluation)==4
                    and evaluation[0] in ('COMPATIBLE','CONTRADICTED','UNRESOLVED')
                    and len(evaluation[1])==len(provenance),
                    'changed material challenge evaluation')
            state=evaluation[0] if provenance else 'NO_INDEPENDENT_MATERIAL_CHALLENGE'
            return (i,stage.parent_id,e.assumption_ids[-1],eid,state,provenance,evaluation)
        if i+1<len(stages):
            eid=stages[i+1].parent_id
            require(eid in by_id,'unbound traversed material challenge')
            prefix.append(row(eid))
        else:
            return tuple((eid,(*prefix,row(eid))) for eid in by_id)


def material_path_clear(path):
    """No adverse independent material observation on this exact path.

    Unchallenged is not independently corroborated. It preserves prior
    no-observation model behavior; unresolved or contradicted challenges
    prevent stronger continuing qualification, not raw modeled support.
    """
    return bool(path) and all(x[4] in ('COMPATIBLE','NO_INDEPENDENT_MATERIAL_CHALLENGE') for x in path)


def formation_contexts(family):
    """Model-facing context derived only from actual C124 replay.

    Shared earlier prefix, exact terminal episode, separate source-recipe
    challenge and independent observed-material challenge. Preserve all
    values/provenance; do not invent a material observation from a recipe
    or from the scientific model. No model selection or event authority.
    """
    paths=material_histories(family)
    episodes={episode_id(e):e for e in family.levels[-1]}
    require(len(episodes)==len(paths) and set(episodes)=={eid for eid,_ in paths},
            'changed material frontier episode census')
    recipes={}
    for eid,path in paths:
        pid=episodes[eid].assumption_ids[-1]
        if pid not in recipes:recipes[pid]=recipe_history(family,pid)
        # The receipt preserves independent observation source/interval,
        # modeled value and disposition; recipe path is its distinct court.
        yield eid,dict(parent=eid,material_history=path,recipe_history=recipes[pid],
                       material_path_clear=material_path_clear(path),
                       grade='INDEPENDENT_CHALLENGES_ON_MODELED_PATH__NOT_OCCURRENCE')


@dataclass(frozen=True)
class Case:
    scope: tuple
    proposal_id: str
    histories: tuple  # all exact final episode alternatives for this Field
    material: object
    empirical_source: object
    empirical_state: str
    source_law: tuple
    provisions: tuple  # (Entrance, incumbent C6 Provision), all nonissuing
    historical_access_contingent: bool
    usable_without_unresolved_history: bool
    recipe_state: str
    grade: str='CONDITIONAL_FORMATION_AND_RETAINED_SOURCE__NOT_WORLD'
    recipe_history: tuple = ()
    material_histories: tuple = ()  # (episode_id, full exact challenged path)

@dataclass(frozen=True)
class Reading:
    demand: Demand
    family: Family
    cases: tuple[Case,...]
    unavailable: tuple  # field scope, proposal, exact missing activity, histories
    state: str
    selected: None=None
    route_probability: None=None
    actor_state_transition: None=None

def _read(study,finding,demand,*,admitted,entrances):
    """Actual source read and same-operation C6 assembly, with complete path sidecar.

    Material availability describes the final prospective Field, not an event
    asserted to have happened. Histories are alternative schedules in that
    field; earlier conditional uncertainty cannot become an issued world.
    """
    from mastra import recipient as r
    from c6_provisions import _from_refined
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA,HELD_WORLD_STATE
    require(type(demand) is Demand and demand in admitted and demand.warrant
            and demand.role and demand.crosswalk and demand.source_receipt==finding.receipt.ref
            and type(demand.activities) is tuple and demand.activities
            and len(set(demand.activities))==len(demand.activities)
            and type(entrances) is tuple and 1<=len(entrances)<=2
            and all(type(x) is Entrance and x in admitted for x in entrances)
            and len({x.entrance for x in entrances})==len(entrances)
            and {x.entrance for x in entrances}<={ENTRY_PARENT,ENTRY_NADIA},
            'unadmitted forward formation recipient')
    calls=study.calls
    _,query=r._resolve(study,finding)
    require(query.ref==demand.source_query,'stale retained source query')
    family,pairs=replay(demand.history,admitted=admitted)
    if family.state!='COMPLETE_BOUNDED_FORWARD_HISTORY':
        return Reading(demand,family,(),(),family.state),()
    # One owner Field read per scope; never collapse the distinct histories.
    groups={}
    for e,f in pairs:
        if f.scope not in groups:groups[f.scope]=(f,[])
        groups[f.scope][1].append(e)
    cases=[];metadata=[];unavailable=[]
    final=demand.history.stages[-1]
    recipe_by_id={key(p.packet):v for p,v in zip(final.proposals,family.recipe_readings[-1])}
    for scope,(f,es) in groups.items():
        es=tuple(es);pid=es[0].assumption_ids[-1]
        require(all(e.assumption_ids[-1]==pid and e.scope==scope for e in es),'mixed formation field')
        missing=tuple(k for k in demand.activities if k not in f.rules)
        if missing:
            unavailable.append((scope,pid,missing,es));continue
        request=r.Situated(demand.role,scope,demand.source_query,demand.crosswalk,
                          demand.position,demand.activities)
        cases.append((f,request));metadata.append((scope,pid,es))
    cases=tuple(cases)
    answers=r.refine_many(study,finding,cases,slice_ref=demand.slice_ref,
                          prefix=demand.prefix,withdrawn=demand.withdrawn)
    require(len(answers)==len(cases),'incomplete incumbent recipient read')
    source_signature=tuple((a['source'],a['empirical_state'],a['source_full_case_law']) for a in answers)
    require(not source_signature or all(x==source_signature[0] for x in source_signature),
            'material variation altered same retained empirical evidence')
    provisions=[]
    for ent in entrances:
        vs=_from_refined(study,finding,cases,answers,entrance=ent.entrance,slot=ent.slot,
             seed=ent.seed,prefix=demand.prefix,min_disclosure_cell_n=ent.min_disclosure_cell_n,
             budget=ent.budget)
        require(len(vs)==len(cases),'incomplete incumbent C6 provision')
        for a,v in zip(answers,vs):
            require(v.request==a['request'] and v.source==a['source'] and v.material==a['material']
                    and v.empirical_state==a['empirical_state'],'changed C6 provision correspondence')
            for packet,world in v.entrances:
                m=packet.material()
                require(m['entrance']==ent.entrance and m['world_or_actor_issuer'] is None
                    and m['actor_state_transition'] is None and m['original_data_usable'] is False
                    and world.step['state']==HELD_WORLD_STATE and not world.step['cells'],
                    'issuing or changed entrance packet')
        provisions.append(vs)
    rows=[];material_paths=dict(material_histories(family))
    for i,((scope,pid,es),a) in enumerate(zip(metadata,answers)):
        # Include uncertainty in negative grant laws, even with no activity.
        uncertain=any(e.prior_unresolved or e.access_contingent or e.unresolved for e in es)
        recipe=recipe_by_id[pid]
        state=recipe.state if recipe is not None else 'NO_INDEPENDENT_GROSS_RECIPE_CHALLENGE'
        # Recipe contradictions/unknown do not erase the raw material or
        # source read; they do prevent claiming independently qualified use.
        path=recipe_history(family,pid)
        require(path[-1][3]==state,'changed terminal recipe challenge')
        challenged=tuple((episode_id(e),material_paths[episode_id(e)]) for e in es)
        qualified=recipe_path_qualified(path) and all(material_path_clear(p) for _,p in challenged)
        rows.append(Case(scope,pid,es,a['material'],a['source'],a['empirical_state'],
             a['source_full_case_law'],tuple((x,vs[i]) for x,vs in zip(entrances,provisions)),
             uncertain,bool(a['usable_in_model'] and not uncertain and qualified),state,
             recipe_history=path,material_histories=challenged))
    r._resolve(study,finding)
    require(study.calls==calls and demand in admitted and all(x in admitted for x in entrances),
            'source or recipient admission changed')
    return Reading(demand,family,tuple(rows),tuple(unavailable),'COMPLETE_BOUNDED_FORWARD_RECIPIENT'),pairs


def read(study,finding,demand,*,admitted,entrances):
    """Public detached result; exact owner Fields remain same-operation only."""
    result,_=_read(study,finding,demand,admitted=admitted,entrances=entrances)
    return result
