"""SORACLE R17 — household food power is a material relation, not a trait.

A declared fictional household institution controls a physically existing
shared store. A caregiver can have food nearby and be unable to feed a child.
Real named actors can later use a publicly inspected procedure; only distinct
independently actor-selected contributions count toward changing the rule.
An absent child can benefit from the new right without knowing the process.

This is an explicit SOURCEFREE institutional scenario, NOT empirical property
law, a universal model of family, or proof of revolutionary consciousness.
"""
from .types import stable_id, GRADE

OPERATION="SIGN_FOOD_PETITION"
AUTHORITY="household_food_board"
RULE="DECLARED_SOURCEFREE_SHARED_FOOD_CONTROL_R1"


def configure_food_power(world,actors,spec):
    """Create one visible world-owned institution through a research fixture."""
    if type(spec) is not dict or spec.get("grade")!=(
            "EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO"):
        raise ValueError("FOOD_POWER_UNQUALIFIED_SCENARIO")
    site=spec.get("site")
    if (type(site) is not str or site not in world.get("sites",{})
            or world["sites"][site].get("shared_household_food") is not True
            or world["sites"][site].get("provisioning_rule")!=
               "PROPORTIONAL_DECLARED_CLAIMS_R1"):
        raise ValueError("FOOD_POWER_NO_OBJECTIVE_SHARED_STORE")
    if AUTHORITY in world.get("institutions",{}) or (
            "food_access_authority" in world["sites"][site]):
        raise ValueError("FOOD_POWER_ALREADY_REGISTERED")
    permitted=spec.get("initially_permitted_givers")
    signers=spec.get("eligible_petitioners")
    if (type(permitted) is not list or type(signers) is not list
            or len(permitted)<1 or len(signers)<2
            or len(set(permitted))!=len(permitted)
            or len(set(signers))!=len(signers)
            or any(type(x) is not str or not x or x not in actors
                   for x in permitted+signers)):
        raise ValueError("FOOD_POWER_INVALID_ACTOR_ROSTERS")
    controller_actor=spec.get("controller_actor")
    if (type(controller_actor) is not str or
            controller_actor not in permitted or
            controller_actor not in actors):
        raise ValueError("FOOD_POWER_UNGROUNDED_MATERIAL_CONTROLLER")
    quorum=spec.get("quorum")
    if type(quorum) is not int or not 2<=quorum<=len(signers):
        raise ValueError("FOOD_POWER_INVALID_QUORUM")
    if type(spec.get("source_ref")) is not str or not spec["source_ref"]:
        raise ValueError("FOOD_POWER_NO_SOURCEFREE_IDENTITY")
    # The R17 direct fixture requires present signers. R18 can instead
    # inherit an earlier *registered* site-specific concession: its named
    # eligible participants remain real even if someone is away at work
    # when another actor acts to install the gate. The grant is verified
    # against the prior world's source, not inferred from an arbitrary list.
    prior=spec.get("pre_registered_concession_ref")
    if prior is None:
        if any(world.get("positions",{}).get(a)!=site for a in signers):
            raise ValueError("FOOD_POWER_SIGNER_NOT_PRESENT_AT_DECLARATION")
    else:
        registered=world.get("food_control_concessions",{}).get(site)
        if (not registered or registered.get("id")!=prior
                or registered.get("controller")!=controller_actor
                or registered.get("eligible_petitioners")!=sorted(signers)
                or registered.get("quorum")!=quorum):
            raise ValueError("FOOD_POWER_UNAUTHORIZED_INHERITED_CONCESSION")
    ref=stable_id("fictional_food_access_order",{
        "world":world["id"],"clock":world["clock"],"site":site,
        "source":spec["source_ref"],"controller":controller_actor,
        "permitted":sorted(permitted),
        "petitioners":sorted(signers),"quorum":quorum})
    notice_ref=stable_id("public_food_rights_notice",{"authority_ref":ref})
    words=["household_food","public_petition","collective_food_access"]
    notice={
        "id":notice_ref,"public":True,"location":site,
        "effective_from":world["clock"],
        "effective_until":None,"public_terms":words,
        "public_text":"Household food is restricted. A public procedure "+
                      "accepts independent signatures for shared access.",
        "origin_rule_ref":ref,
        "public_notice_not_automatic_comprehension":True,
        "grade":GRADE}
    board={
        "id":ref,"food_stock_site":site,"food_rights":"CONTROLLED",
        "controller_actor":controller_actor,
        "objective_control_not_a_mental_trait":True,
        "initially_permitted_givers":sorted(permitted),
        "eligible_petitioners":sorted(signers),
        "source_ref":spec["source_ref"],
        "declaration":"EXTERNAL_SOURCEFREE_WORLD_FIXTURE_NOT_ACTOR_ACTION",
        "public_notice_ref":notice_ref,
        "petition_quorum":quorum,
        "signatures":[],"rule_history":[],
        "not_derived_from_a_personality_label":True,
        "sourcefree_policy_not_universal_legal_law":True,
        "grade":GRADE}
    world["institutions"][AUTHORITY]=board
    world["sites"][site]["food_access_authority"]=AUTHORITY
    world.setdefault("public_notices",[]).append(notice)
    return {"authority_ref":ref,"public_notice_ref":notice_ref,
            "site":site,"grade":GRADE}


def _board(world,site):
    appointed=world.get("sites",{}).get(site,{}).get(
        "food_access_authority")
    board=world.get("institutions",{}).get(AUTHORITY)
    if appointed is None:
        # A board with authority over one store cannot colonize the
        # material rights of unrelated sites. Still fail closed if this
        # very site is its declared object but the reciprocal site pointer
        # has been stripped or corrupted.
        if type(board) is dict and board.get("food_stock_site")==site:
            raise ValueError("FOOD_POWER_WORLD_AUTHORITY_INCONSISTENT")
        return None
    if (appointed!=AUTHORITY or type(board) is not dict or
            board.get("food_stock_site")!=site or
            board.get("food_rights") not in (
                "CONTROLLED","SHARED_BY_COLLECTIVE_ACTS")):
        raise ValueError("FOOD_POWER_WORLD_AUTHORITY_INCONSISTENT")
    if type(board.get("initially_permitted_givers")) is not list:
        raise ValueError("FOOD_POWER_INVALID_RIGHTS_ROSTER")
    return board


def can_draw_shared_food(world,giver,site):
    """Actual institution, not actor willingness or inferred affection."""
    from .household_reproduction import household_member_draw_allowed
    if not household_member_draw_allowed(world,giver,site):return False
    board=_board(world,site)
    if board is None:return True
    if type(giver) is not str or not giver:
        raise ValueError("FOOD_POWER_UNKNOWN_DRAWER")
    # R18 separates a formally recorded food right from the *continuing*
    # material capacity to enforce its restriction. Earlier R17 fixtures,
    # without a material enforcement constitution, preserve their old rule.
    from .food_power_reproduction import effective_enforcement
    now=world["clock"]
    if not effective_enforcement(board,now):
        return True
    for sanction in board.get("r18_sanctions",[]):
        if (sanction.get("subject")==giver
                and type(sanction.get("start_clock")) is int
                and type(sanction.get("through_clock")) is int
                and sanction["start_clock"]<=now<=sanction["through_clock"]):
            # A collective access reform can coexist temporarily with an
            # individually enforced sanction. Neither legal rule nor physical
            # food stock by itself exhausts effective power.
            return False
    if board["food_rights"]=="SHARED_BY_COLLECTIVE_ACTS":
        return True
    return giver in board["initially_permitted_givers"]


def shared_food_permission_boundaries(world,actor,site,start,end):
    """Actual changes of effective draw right in a half-open routine span.

    The legal roster is not the same as materially reproduced enforcement.
    Read the existing institution and compare its actual permission at
    the two sides of each possible transition; no new clock or obligation.
    """
    board=_board(world,site)
    if board is None:return []
    times=set()
    if board.get("r18_requires_material_enforcement"):
        through=board.get("r18_enforced_through")
        if type(through) is not int:raise ValueError("R18_INVALID_ENFORCEMENT_CLOCK")
        times.add(through+1)
    for item in board.get("r18_sanctions",[]):
        if item.get("subject")!=actor:continue
        begin=item.get("start_clock");through=item.get("through_clock")
        if type(begin) is int and type(through) is int:
            times.update((begin,through+1))
    return [t for t in sorted(times) if start<t<=end and
            can_draw_shared_food({**world,"clock":t-1},actor,site)!=
            can_draw_shared_food({**world,"clock":t},actor,site)]


def witnessed_public_procedure(actor,board,clock):
    """Reading a public notice is not conscious assent or causal mastery."""
    return any(type(x) is dict and
               x.get("public_notice_ref")==board["public_notice_ref"]
               and "public_petition" in x.get(
                   "public_words_available",[])
               and type(x.get("inspected_at_clock")) is int
               and x["inspected_at_clock"]<=clock
               for x in actor.get("notice_exposures",[]))


def food_petition_available(world,actor,site):
    board=_board(world,site)
    if board is None or board["food_rights"]!="CONTROLLED":
        return False
    who=actor.get("id")
    if who not in board.get("eligible_petitioners",[]):
        return False
    if world.get("positions",{}).get(who)!=site:
        return False
    if not witnessed_public_procedure(actor,board,world["clock"]):
        return False
    return not any(x.get("actor")==who for x in board["signatures"])


def live_food_petition_opportunity(world,actor,site):
    if not food_petition_available(world,actor,site):
        return []
    board=_board(world,site)
    return [{
        "operation":OPERATION,"institution":AUTHORITY,
        "source_public_notice_ref":board["public_notice_ref"],
        "site":site,"rule":"CONTINGENT_DISTINCT_ACTOR_QUORUM",
        "other_signatures_not_assumed":True,
        "historical_grounds_not_a_conscious_motive":True,
        "grade":GRADE}]


def contribute_food_petition(world,actors,who,site,intention):
    """One actor's present act; only independent decisions count for quorum."""
    actor=actors.get(who)
    if not actor or not food_petition_available(world,actor,site):
        return {"status":"BLOCKED",
                "outcome":"FOOD_PETITION_ACTOR_NOT_SITUATED",
                "institutional_rule_change":False}
    board=_board(world,site)
    autonomous=(intention=="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE")
    signature_ref=stable_id("food_access_signature",{
        "actor":who,"clock":world["clock"]+1,
        "board":board["id"]})
    row={
        "id":signature_ref,"actor":who,"clock":world["clock"]+1,
        "notice_ref":board["public_notice_ref"],
        "actor_attempt_selection_source":intention,
        "independently_selected_in_research_runtime":autonomous,
        "witnessed_procedure_not_necessarily_agreed_ideology":True,
        "grade":GRADE}
    board["signatures"].append(row)
    independent={x["actor"] for x in board["signatures"]
                 if x["independently_selected_in_research_runtime"]}
    if len(independent)<board["petition_quorum"]:
        return {
            "status":"PERFORMED",
            "outcome":"FOOD_PETITION_RECORDED_NO_EFFECTIVE_QUORUM",
            "signature_ref":signature_ref,
            "independent_signatures":len(independent),
            "required_signatures":board["petition_quorum"],
            "institutional_rule_change":False}
    previous=board["food_rights"]
    board["food_rights"]="SHARED_BY_COLLECTIVE_ACTS"
    rule_ref=stable_id("changed_material_food_rights",{
        "board":board["id"],"clock":world["clock"]+1,
        "independent":sorted(independent)})
    receipt={
        "id":rule_ref,"effective_clock":world["clock"]+1,
        "prior":previous,"after":board["food_rights"],
        "site":site,"material_good":"SHARED_HOUSEHOLD_FOOD",
        "independent_signers":sorted(independent),
        "quorum":board["petition_quorum"],
        "source_procedure_ref":board["public_notice_ref"],
        "does_not_grant_later_private_psychic_knowledge":True,
        "applies_to_non_signers_and_children":True,
        "grade":GRADE}
    board["rule_history"].append(receipt)
    # The posted procedure remains an objective archived notice, but is not
    # itself a promise that all future actors will understand what happened.
    for notice in world.get("public_notices",[]):
        if notice.get("id")==board["public_notice_ref"]:
            notice["effective_until"]=world["clock"]
    world.setdefault("public_notices",[]).append({
        "id":stable_id("public_food_rights_change",{
            "institution_ref":rule_ref}),
        "public":True,"location":site,
        "effective_from":world["clock"]+1,
        "effective_until":None,
        "public_terms":["household_food","collective_change","shared_access"],
        "public_text":"Shared household food is now available under the "+
                      "changed institutional rule.",
        "origin_rule_ref":rule_ref,
        "objective_collective_rule_not_private_actor_knowledge":True,
        "grade":GRADE})
    return {
        "status":"PERFORMED",
        "outcome":"COLLECTIVE_FOOD_ACCESS_RIGHTS_CHANGED",
        "signature_ref":signature_ref,"policy_ref":rule_ref,
        "independent_signatures":len(independent),
        "required_signatures":board["petition_quorum"],
        "institutional_rule_change":True}


def offered_food_petition(constitution,access):
    """One situated route from historical care/frustration to public action.

    No automatic socialist belief or invented shared purpose: this is a
    proposal to act on a personally inspected public procedure that concerns
    materially practiced reproduction. The actor can still abstain.
    """
    if constitution.actor!=access.actor:
        raise ValueError("FOOD_POWER_WRONG_CONSTITUTION")
    if OPERATION not in access.affordances:return None
    visible_current={
        cue.get("public_notice_ref")
        for cue in access.cues
        if type(cue) is dict and
        cue.get("kind")=="public_notice_visible" and
        type(cue.get("public_notice_ref")) is str}
    noticed=[
        x for x in constitution.notice_exposures
        if x.get("public_notice_ref") in visible_current and
        "public_petition" in x.get("public_words_available",[])
        and type(x.get("inspected_at_clock")) is int
        and x["inspected_at_clock"]<=constitution.clock]
    if not noticed:return None
    practiced=[
        x for x in constitution.performed_feeding_events
        if x.get("site")==access.location and
        type(x.get("clock")) is int and
        x["clock"]<=constitution.clock]
    obstructed=[
        x for x in constitution.power_exercises
        if x.get("operation")=="FEED"
        and x.get("attempt_status_analyst_receipt") in ("BLOCKED","PARTIAL")
        and x.get("encounter_location")==access.location]
    if not practiced and not obstructed:return None
    return {
        "action":OPERATION,"score":.19,
        "basis":["ACTUAL_MATERIAL_CARE_OR_OBSTRUCTION",
                 "PERSONALLY_INSPECTED_COLLECTIVE_PROCEDURE"],
        "source_notice_exposure_ref":noticed[-1]["id"],
        "lived_care_refs":[x["id"] for x in practiced[-8:]],
        "attempted_obstruction_refs":[x["id"] for x in obstructed[-8:]],
        "public_procedure_not_an_ideological_conclusion":True,
        "quorum_not_actor's_unilateral_power":True,
        "grade":GRADE}


def choose_food_petition(options):
    """Sourcefree heuristic may nominate ONE noncontradicted qualified path."""
    offers=[
        x for x in options
        if x.get("action")==OPERATION
        and x.get("food_collective_ground",{}).get(
            "source_notice_exposure_ref")
        and x.get("psychodynamic_status")!="UNRESOLVED_CONTRADICTION"
        and x.get("preproject_recruitment",{}).get("status") not in (
            "ACQUIRED_NONPROJECT_WITHHOLD",
            "UNRESOLVED_PREPROJECT_CONTRADICTION")]
    if len(offers)!=1:return None
    if any(x.get("project_courses") for x in offers):
        return None
    return {
        "action":OPERATION,"project_id":None,
        "selection_grade":"SOURCEFREE_SITUATED_FOOD_RULE_CONTESTATION",
        "not_an_inferred_collective_identity_or_ideology":True}
