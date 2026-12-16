"""C143: carry actual compound formation challenges into situated C6 support.

Science challenges an account; independent material observations challenge
a conditional episode; finite staffing supports a modeled profile. None
is a substitute for the others. The original reports remain available.
"""
from dataclasses import dataclass,replace
from C115_BECOMING_FORMATIONS import require,episode_id
from C141_FRONTIER_FORMATION_CONTINUATION import Plan as OriginPlan,screen as screen_owner
from C129_FORWARD_PROFILE_STAFFING import Plan as LocalPlan,read as local_owner
from C124_FORWARD_RECIPIENT import material_histories

@dataclass(frozen=True)
class Request:
    origin: OriginPlan
    joint: object
    stage: object
    recipient: LocalPlan
    observations: tuple
    authorized_offers: tuple
    warrant: str  # independent relation of material successor to local claimant/source

@dataclass(frozen=True)
class EpisodeSupport:
    episode: str
    scope: tuple
    proposal_id: str
    rival_id: str
    empirical_status: str
    independent_material_status: str
    independent_material_evaluation: tuple
    compound_status: str
    recipe_state: str
    profile_witnesses: tuple  # (index in exact local profiles, witness indices)
    state: str
    selected: None=None
    material_history: tuple=()

@dataclass(frozen=True)
class Reading:
    request: Request
    screened: object
    local: object
    episodes: tuple[EpisodeSupport,...]
    state: str
    selected: None=None
    actor_state_transition: None=None
    probability: None=None

def _validate(request,admitted):
    from C117_COMPOUND_FORMATION_INQUIRY import JointProposal
    from C124_FORWARD_RECIPIENT import Stage
    require(type(admitted) is tuple and type(request) is Request and request in admitted
            and request.warrant and type(request.origin) is OriginPlan and request.origin in admitted
            and type(request.recipient) is LocalPlan and request.recipient in admitted
            and type(request.joint) is JointProposal and request.joint in admitted
            and type(request.stage) is Stage and request.stage in admitted
            and request.stage.parent_id==request.joint.parent_id
            and request.joint.parent_id in request.origin.requests
            and type(request.observations) is tuple and request.observations==request.stage.observations
            and type(request.authorized_offers) is tuple,
            'unadmitted compound-to-recipient request')
    expected=replace(request.origin.history,stages=(*request.origin.history.stages,request.stage))
    require(request.recipient.demand.history==expected and expected in admitted,
            'candidate history requires separate exact admission before recipient use')
    return expected

def _associate(request,screened,local):
    """Exact same-operation episode/rival/recipient join; no inferred selection.

    Do not apply a survey rival verdict to staffing feasibility. Keep an
    individual material evaluation even when its sibling makes the rival
    existentially compatible. Indices refer to unmodified owner readings.
    """
    require(screened.plan==request.origin and screened.joint==request.joint
            and screened.stage==request.stage,'changed compound screen')
    if screened.candidate_history is None:
        require(local is None,'unavailable history cannot receive a profile')
        return Reading(request,screened,None,(),'HELD_NO_ADMISSIBLE_SCREENED_SUCCESSOR')
    require(local is not None and local.plan==request.recipient
            and local.base.demand==request.recipient.demand
            and screened.candidate_history==request.recipient.demand.history,
            'changed recipient of screened material history')
    if local.base.family.state!='COMPLETE_BOUNDED_FORWARD_HISTORY':
        return Reading(request,screened,local,(),'HELD_INCOMPLETE_SCREENED_REPLAY')
    old={episode_id(e):e for e in screened.episodes}
    new={episode_id(e):e for e in local.base.family.levels[-1]}
    require(len(old)==len(screened.episodes)==len(new)==len(local.base.family.levels[-1])
            and old==new,'screened material episode family changed at recipient')
    rivals={}
    for rival in screened.rivals:
        for eid,evaluation in rival['witnesses']:
            require(eid in old and eid not in rivals and old[eid].assumption_ids[-1]==rival['material_id']
                    and type(evaluation) is tuple and len(evaluation)==4,
                    'changed individual material challenge correspondence')
            rivals[eid]=(rival,evaluation)
    require(set(rivals)==set(old),'missing screened material challenge witness')
    paths=dict(material_histories(local.base.family))
    require(set(paths)==set(old) and all(paths[eid][-1][6]==v[1] for eid,v in rivals.items()),
            'screened observation evaluation changed in cumulative history')
    by_scope={}
    def group(scope,rows,available):
        require(scope not in by_scope and all(e.scope==scope and old.get(episode_id(e))==e for e in rows),
                'changed recipient material scope')
        by_scope[scope]=(available,tuple(episode_id(e) for e in rows))
    for case in local.base.cases:group(case.scope,case.histories,True)
    for scope,_,missing,rows in local.base.unavailable:
        require(missing,'empty unavailable activity declaration')
        group(scope,rows,False)
    if local.base.state=='COMPLETE_BOUNDED_FORWARD_RECIPIENT':
        census=tuple(eid for _,rows in by_scope.values() for eid in rows)
        require(len(census)==len(set(census)) and set(census)==set(old),
                'recipient omitted or duplicated material episode')
    indexes={};profile_scopes=set()
    for i,p in enumerate(local.profiles):
        require(p.scope in by_scope and by_scope[p.scope][0]
                and p.upper is bool(p.witnesses),'changed local profile scope or existential support')
        profile_scopes.add(p.scope)
        for j,w in enumerate(p.witnesses):
            e=old.get(w.episode)
            require(e is not None and e.scope==p.scope and w.schedule==e.schedule
                    and w.current_unresolved==e.unresolved and w.earlier_unresolved==e.prior_unresolved
                    and w.access_contingent==e.access_contingent and w.lifetime_burdens==e.lifetime_burdens
                    and w.material_history==paths[w.episode],
                    'profile staffing changed exact screened episode')
            indexes.setdefault(w.episode,{}).setdefault(i,[]).append(j)
    out=[]
    for eid,e in old.items():
        rival,evaluation=rivals[eid]
        available=by_scope.get(e.scope,(None,()))[0]
        witnesses=tuple((i,tuple(js)) for i,js in indexes.get(eid,{}).items())
        state=('PROFILE_SUPPORT_IN_BOUNDED_MODEL' if witnesses
               else 'NO_CONTINUING_ACTIVITY' if available is False
               else 'NO_STAFFED_WITNESS_IN_BOUNDED_LOCAL_READ'
               if local.state=='COMPLETE_BOUNDED_FORWARD_PROFILE_STAFFING' and e.scope in profile_scopes
               else 'UNSEARCHED_OR_HELD_PROFILE_SUPPORT')
        recipe=rival['recipe']
        out.append(EpisodeSupport(eid,e.scope,rival['material_id'],rival['empirical_id'],
            rival['empirical']['status'],rival['material'],evaluation,rival['joint'],
            recipe.state if recipe is not None else 'NO_INDEPENDENT_GROSS_RECIPE_CHALLENGE',
            witnesses,state,material_history=paths[eid]))
    return Reading(request,screened,local,tuple(out),
                   'COMPLETE_BOUNDED_SCREENED_PROFILE_READ'
                   if local.state=='COMPLETE_BOUNDED_FORWARD_PROFILE_STAFFING'
                   else 'PARTIAL_SCREENED_PROFILE_READ')

def _prepare(origin_study,recipient_study,finding,request,admitted):
    """Same or different independently admitted source-local correspondence.

    The origin scientific history stays local to its own Study. No transfer
    of empirical law or profile is inferred from the material lineage.
    """
    from C35_TARGET_FAMILY import capture
    from B125_SEMANTIC_ORIGINATION import read_cut
    from B135_FROZEN_RESEARCH import reopen
    from mastra import recipient as r
    import json
    expected=_validate(request,admitted)
    history=json.loads(request.origin.scientific_history)
    cut=read_cut(origin_study)['cut']
    frozen=reopen(origin_study,history,expected_cut=cut)
    calls=(origin_study.calls,recipient_study.calls)
    def live():
        require(_validate(request,admitted)==expected
                and (origin_study.calls,recipient_study.calls)==calls
                and capture(origin_study)==request.origin.snapshot
                and capture(recipient_study)==request.recipient.snapshot
                and reopen(origin_study,history,expected_cut=cut)==frozen,
                'changed source or material/recipient admission during screened read')
        r._resolve(recipient_study,finding)
    live()
    result=screen_owner(origin_study,request.origin,request.joint,request.stage,
                        admitted=admitted,observations=request.observations,
                        authorized_offers=request.authorized_offers)
    require(result.candidate_history in (None,expected),'screened candidate changed admitted history')
    live()
    return result,live

def read(origin_study,recipient_study,finding,request,*,admitted,entrances,profile_limits=None):
    screened,live=_prepare(origin_study,recipient_study,finding,request,admitted)
    local=(None if screened.candidate_history is None else
           local_owner(recipient_study,finding,request.recipient,admitted=admitted,
                       entrances=entrances,**(profile_limits or {})))
    out=_associate(request,screened,local)
    live()
    return out
