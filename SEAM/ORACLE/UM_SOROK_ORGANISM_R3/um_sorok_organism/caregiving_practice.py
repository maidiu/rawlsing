"""SORACLE R16 — a material feeding act can become future practical means.

The historical actor's own actually performed FEED, not the investigator's
belief that someone should be caring, is the provenance of a possible future
feeding response. Another person remains free to refuse at each invitation.
No innate mother-role function or infant knowledge of hidden household stock.
"""
from .types import stable_id, copy, GRADE


def retain_performed_material_feeding(actor,experience,event_ref,world):
    if actor.get("id")!=experience.get("actor"):
        raise ValueError("FEEDING_PRACTICE_FOREIGN_ACTOR")
    if (experience.get("own_action")!="FEED" or
            experience.get("status")!="PERFORMED" or
            (experience.get("felt_enactment") or {}).get(
                "attempted_operation")!="FEED"):
        return None
    signs=[x for x in experience.get("perceived_cues",[])
           if type(x) is dict and x.get("kind")=="performed_feed"
           and x.get("source_actor")==actor["id"]]
    # A responsive caregiver may have a proprioceptively received FEED act
    # while the single public world sign belongs to the person signaling.
    # Actual world food settlement plus their OWN enactment is necessary;
    # absence of a public FEED sign alone is not absence of that act.
    if len(signs)>1:return None
    refs=[r for r in world.get("material_feeding_events",[])
          if r.get("clock")==experience.get("clock")
          and r.get("giver")==actor["id"]]
    # The objective world identity is inspected by the ANALYST, but neither
    # a cause nor a social role is installed as this actor's conscious reason.
    if len(refs)!=1:return None
    ref=refs[0]
    ident=stable_id("experienced_material_feeding",{
        "actor":actor["id"],"event":event_ref,"receipt":ref["id"]})
    if any(x.get("id")==ident for x in
           actor.get("performed_feeding_events",[])):
        raise ValueError("FEEDING_PRACTICE_DUPLICATE_EVENT")
    row={
        "id":ident,"world_feeding_ref":ref["id"],
        "event_ref":event_ref,"giver":actor["id"],
        "recipient":ref["recipient"],"clock":experience["clock"],
        "site":ref["site"],"material_food_source":ref["food_source"],
        "applied_nutrition_change":ref["nutrition_effect"],
        "actual_action_selection_source":ref.get(
            "actor_selection_source","UNKNOWN_NOT_ISSUED"),
        "original_action_was_actor_selected":ref.get(
            "actor_independently_selected_this_attempt",False),
        "observed_practice_not_automatic_endorsement":True,
        "received_action_sign_ref":(signs[0]["id"] if signs else None),
        "own_somatic_enactment_qualified":True,
        "operative_possible_means":"FEED",
        "skill_or_future_repetition":"NOT_ESTABLISHED",
        "conscious_reason_or_gender_duty":"NOT_ESTABLISHED",
        "grade":GRADE}
    actor.setdefault("performed_feeding_events",[]).append(row)
    return row


def project_repeat_feeding(constitution,access,option):
    if option.get("action")!="FEED" or (
            "FEED" not in access.affordances):
        return []
    peers={c.get("source_actor") for c in access.cues
           if type(c) is dict and c.get("kind")=="coactor_present"}
    out=[]
    for peer in sorted(peers):
        source=[x for x in constitution.performed_feeding_events
                if x.get("recipient")==peer
                and type(x.get("clock")) is int
                and x["clock"]<=constitution.clock]
        if not source:continue
        newest=max(source,key=lambda x:x["clock"])
        out.append({
            "option_id":stable_id("repeat_material_feeding",{
                "actor":constitution.actor,"clock":constitution.clock,
                "recipient":peer,"source":newest["id"]}),
            "actor":constitution.actor,
            "as_of_clock":constitution.clock,
            "operation":"FEED","project_id":None,
            "grounds_status":"HISTORICALLY_PERFORMED_MATERIAL_FEEDING",
            "anticipated_difference":None,
            "binding_status":"RECIPIENT_PRESENT_AND_MATERIAL_STOCK_AVAILABLE",
            "world_request":{"operation":"FEED",
                             "addressed_party_ref":peer,
                             "material_object_ref":None},
            "performed_feeding_origin_ref":newest["id"],
            "prior_practical_exercise_does_not_prove_original_willingness":True,
            "not_a_duty_or_permanent_consent":True,
            "may_choose_refusal":True,
            "grade":GRADE})
    return out


def choose_independent_repeat_feeding(options,requesting_actor,
                                      requesting_action):
    """Optional actor-specific coactor response, never caller consent injection.

    Other's independent policy may abstain. Material access, bodily ability
    and this actor's own history must all be qualified at the same moment.
    """
    if requesting_action!="SIGNAL" or type(requesting_actor) is not str:
        return None
    found=[]
    for o in options:
        if o.get("action")!="FEED" or (
                o.get("psychodynamic_status")=="UNRESOLVED_CONTRADICTION"):
            continue
        if o.get("preproject_recruitment",{}).get("status") in (
                "ACQUIRED_NONPROJECT_WITHHOLD",
                "UNRESOLVED_PREPROJECT_CONTRADICTION"):
            continue
        for alt in o.get("practical_alternatives",[]):
            if alt.get("grounds_status")!=(
                    "HISTORICALLY_PERFORMED_MATERIAL_FEEDING"):
                continue
            if alt.get("world_request",{}).get(
                    "addressed_party_ref")!=requesting_actor:
                continue
            found.append(alt)
    if len(found)!=1:return None
    return {
        "action":"FEED",
        "practical_option_id":found[0]["option_id"],
        "project_id":None,
        "selection_grade":"SOURCEFREE_INDEPENDENT_ACTOR_REPEATED_PRACTICE",
        "caregiver_future_willingness":"ACTOR_POLICY_NEW_DECISION_NOT_PROMISE",
        "not_the_requester_authoring_the_reply":True}


def particular_caregiver_affect_scope(actor,aff):
    """Actual own repeated particular care: derive scope, never infer duty.

    Generic project affect remains a possible different relation. This
    reader qualifies only an existing affect grounded in three distinct
    own acted occasions of the same exact particular material practice.
    """
    from .expectation_afterlife import _affect_history
    from .historical_symbolic_means import performed_episode
    b=aff.get('basis',{});aid=actor['id'];pid=aff.get('project_ref');site=b.get('location')
    ex=[e for e in actor.get('expectations',[]) if e.get('id')==aff.get('expectation_ref')]
    if (len(ex)!=1 or b.get('formation_source') is not None or not _affect_history(actor,ex[0],aff)
            or type(pid) is not str or type(site) is not str):return None
    refs=[b.get(k) for k in ('origin_event_ref','appraisal_event_ref','current_event_ref')]
    if None in refs or len(set(refs))!=3:return None
    scope=None
    for ev in refs:
        eps=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==ev
             and e.get('actor')==aid and e.get('location')==site
             and e.get('actor_felt_attempt') in ('CARE','FEED') and e.get('selected_project_refs')==[pid]
             and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE']
        if len(eps)!=1 or not performed_episode(actor,eps[0]):return None
        op=eps[0]['actor_felt_attempt'];recipient=eps[0].get('selected_addressed_party_ref')
        if type(recipient) is not str or recipient==aid:return None
        paths=[x for x in actor.get('evidence_paths',[]) if x.get('event')==ev
               and x.get('experience_ref')==eps[0].get('experience_ref')]
        if len(paths)!=1:return None
        r=paths[0].get('routine_exercise_analytic_only') or {}
        origin=r.get('food_origin')
        if (r.get('actor'),r.get('project_ref'),r.get('operation'),r.get('location'),
            r.get('recipient'),r.get('event_ref'),r.get('experience_ref'))!=(
            aid,pid,op,site,recipient,ev,eps[0].get('experience_ref')):return None
        if op=='FEED':
            if origin not in ('GIVER_HELD_FOOD','MUTUAL_AID_FOOD','SHARED_SITE_FOOD'):return None
            feeds=[f for f in actor.get('performed_feeding_events',[]) if f.get('event_ref')==ev
                   and f.get('giver')==aid and f.get('recipient')==recipient and f.get('site')==site
                   and f.get('original_action_was_actor_selected') is True and f.get('material_food_source')==origin]
            if len(feeds)!=1:return None
        elif origin is not None:return None
        current={'actor':aid,'project_ref':pid,'operation':op,'location':site,
                 'recipient':recipient,'supply_origin':origin}
        if scope is None:scope=current
        elif current!=scope:return None
    return scope


def refine_particular_caregiver_affects(actor,location,options):
    """Refine the already recruited own affect only at material binding.

    This is the same scope reader used by elected-period courses. It does
    not impose an action tendency, add a project or infer a default food
    source from stock. Ordinary untyped project meanings remain separate.
    """
    read={}
    for option in options:
        for alt in option.get('practical_alternatives',[]):
            rows=alt.get('course_affective_organizations',[])
            if not rows:continue
            keep=[];bindings=[]
            for aff in rows:
                ref=aff['id']
                if ref not in read:read[ref]=particular_caregiver_affect_scope(actor,aff)
                scope=read[ref]
                if scope is None:
                    keep.append(aff);continue
                op=alt.get('operation')
                if (scope['project_ref'],scope['operation'],scope['location'],scope['recipient'],scope['supply_origin'])!=(
                    alt.get('project_id'),op,location,alt.get('world_request',{}).get('addressed_party_ref'),
                    alt.get('selected_feeding_source') if op=='FEED' else None):continue
                keep.append(aff);bindings.append({'affect_ref':ref,'scope':copy(scope),
                    'not_future_availability_or_actor_conscious_knowledge':True})
            if keep:
                alt['course_affective_organizations']=keep
                orientations={a['course_orientation'] for a in keep}
                alt['affective_course_status']=('OPPOSED_AFFECTIVE_ORIENTATIONS'
                    if {'APPROACH','WITHHOLD'}<=orientations else 'DIFFERENTIATED_AFFECTIVE_SIGNIFICANCE')
                if bindings:alt['particular_caregiver_affect_bindings']=bindings
            else:
                alt.pop('course_affective_organizations',None);alt.pop('affective_course_status',None)
