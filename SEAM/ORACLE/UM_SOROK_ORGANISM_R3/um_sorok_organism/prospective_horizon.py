"""SORACLE R10: a possible end can organize a trial BEFORE becoming a motive.

Read-only prospective horizon + afterlife witness.  The owner of the acquired
possible end remains development.py/actor state.  Neither this projection nor
an LLM can grant bodily capacity, material permission, another person's consent,
or a conscious intention.  A trial is an actual attempted difference, not the
discovery that it worked.

This is an executable SOURCEFREE architectural hypothesis, not developmental
science, a clinical account, or a new canonical SOROK psyche owner.
"""
from .types import copy, digest, stable_id, GRADE
from .reflective_regulation import private_end_ground
from .social_vocal_development import ordinary_vocal_actor_view, ordinary_vocal_basis_still_qualified


def _present_terms(access):
    terms = set()
    for cue in access.cues:
        if not isinstance(cue, dict):
            continue
        tags = cue.get('tags', [])
        if isinstance(tags, list):
            terms.update(x.casefold() for x in tags if type(x) is str and x)
        kind = cue.get('kind')
        if type(kind) is str and kind:
            terms.add(kind.casefold())
    return terms


def received_end_source_standing(owner,end):
    """BG21: standing of a direct NOTICE_POSSIBLE_END, not conscious recall.
    
    The actual origin event/experience/cue must join the retained path and
    personally lived episode. Other genesis families retain their own
    qualifiers. A severed source does not erase the raw historical record.
    Compaction requires its own qualified carrier.
    """
    if 'material_play_end_basis' in end:
        from .material_investments import material_play_end_standing
        return material_play_end_standing(owner,end)
    from .unintended_goods import selected_attention_end_standing
    if not selected_attention_end_standing(owner,end):return False
    if end.get('ordinary_course_end_basis') is not None:
        from .ordinary_course_formation import ordinary_course_end_matches
        if end.get('ordinary_course_source_unavailable') or not ordinary_course_end_matches(owner,end):return False
    if end.get('meaning_hypothesis_not_empirical_learning_law') is not True or end.get('genesis_family') is not None:
        return True
    def get(key,default=None):
        return owner.get(key,default) if isinstance(owner,dict) else getattr(owner,key,default)
    aid=get('id') if isinstance(owner,dict) else get('actor')
    event=end.get('origin_event');exp=end.get('experience_ref');cue=end.get('actor_perceived_cue_ref')
    if not all(type(x) is str and x for x in (aid,event,exp,cue)):return False
    paths=[p for p in get('evidence_paths',[]) if p.get('event')==event and p.get('experience_ref')==exp]
    episodes=[e for e in get('lived_genesis_episodes',[]) if e.get('event_ref')==event and e.get('experience_ref')==exp]
    return (len(paths)==len(episodes)==1 and cue in paths[0].get('received_cue_refs',[])
        and episodes[0].get('actor')==aid and cue in episodes[0].get('received_sign_refs',[])
        and episodes[0].get('id')==stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':exp}))


# R36: bounded direct-notice alternative (direct feeding versus independent
# food commons). Keep the end/project owners and their existing receipts.
# This is not a general care law or a grant of a new physical means.
COMMONS_CARE_FAMILY='RECEIVED_ADDRESS_COMMONS_OR_DIRECT_FEED'
COMMONS_CARE_OP='CONTRIBUTE_FOOD_COMMONS'


def commons_care_alternative_notice(end):
    """Recognize the direct commons-versus-feed family even with extra options.

    An enumerated horizon is not an exhaustive ontology of a person's possible
    means. Adding or reordering a contemplated alternative cannot bypass the
    retained performed-means requirement. Typed genesis routes keep their own
    qualification; this classifier does not infer a care motive.
    """
    means=end.get('possible_means')
    return (type(means) is list and all(type(m) is str for m in means)
            and {COMMONS_CARE_OP,'FEED'}.issubset(means)
            and end.get('meaning_hypothesis_not_empirical_learning_law') is True
            and not any(k in end for k in ('genesis_family','ordinary_course_end_basis',
                                         'material_play_end_basis','incidental_object_end_basis')))


def commons_care_takeup_basis(owner,end,trial_ref,later_event,later_exp,later_sign):
    """Own elected commons contribution then actual observed other meal.

    Reuse existing path and performed-episode owners. The later observed
    sign has a received-event receipt, not a fabricated own lived episode.
    No claim the other ate this giver's particular lot or welcomed a duty.
    """
    from .reflective_regulation import private_trial_path_matches
    from .historical_symbolic_means import performed_episode
    def get(k,default=None):
        return owner.get(k,default) if isinstance(owner,dict) else getattr(owner,k,default)
    def unique(rows):return rows[0] if len(rows)==1 else None
    aid=get('id') if isinstance(owner,dict) else get('actor')
    if (end.get('care_alternative_family')!=COMMONS_CARE_FAMILY
            or not commons_care_alternative_notice(end)
            or not received_end_source_standing(owner,end)):return None
    paths=get('evidence_paths',[]);episodes=get('lived_genesis_episodes',[])
    origin=unique([p for p in paths if p.get('event')==end.get('origin_event') and p.get('experience_ref')==end.get('experience_ref')])
    if origin is None:return None
    address=unique([q for q in origin.get('addressed_self_expression_analytic_only',[]) if q.get('kind')=='RECEIVED_ADDRESS_FROM_OTHER' and q.get('actor')==aid and q.get('sign_ref')==end.get('actor_perceived_cue_ref') and q.get('event_ref')==end['origin_event'] and q.get('experience_ref')==end['experience_ref']])
    if address is None or not isinstance(address.get('other_ref'),str) or address['other_ref']==aid or not isinstance(address.get('words_digest'),str):return None
    origin_ep=unique([e for e in episodes if e.get('event_ref')==end['origin_event'] and e.get('experience_ref')==end['experience_ref'] and e.get('actor')==aid])
    if origin_ep is None or address.get('id') not in origin_ep.get('personally_received_address_refs',[]):return None
    trial=unique([q for q in end.get('trial_history',[]) if q.get('id')==trial_ref])
    if (trial is None or trial.get('operation')!=COMMONS_CARE_OP or trial.get('actor_experienced_status')!='PERFORMED' or trial.get('eliciting_possible_end_ref')!=end['id'] or trial.get('original_end_origin_event')!=end['origin_event'] or trial.get('id')!=stable_id('lived_end_trial',{'actor':aid,'possible_end':end['id'],'event':trial.get('event_ref'),'option':trial.get('original_situated_trial_ref')}) or not private_trial_path_matches(owner,trial)):return None
    path=unique([p for p in paths if p.get('event')==trial.get('event_ref') and p.get('experience_ref')==trial.get('experience_ref')]);ep=unique([e for e in episodes if e.get('event_ref')==trial.get('event_ref') and e.get('experience_ref')==trial.get('experience_ref') and e.get('actor')==aid])
    if path is None or ep is None:return None
    receipt=path.get('own_commons_receipt_analytic_only') or {};cue=receipt.get('cue_ref')
    if (ep.get('selected_possible_end_trial_ref')!=trial.get('original_situated_trial_ref') or ep.get('actor_felt_attempt')!=COMMONS_CARE_OP or ep.get('selected_project_refs')!=[] or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE' or ep.get('unfinished_own_activity') or not performed_episode({'id':aid,'evidence_paths':paths,'participation_history':get('participation_history',[])},ep) or receipt.get('actor')!=aid or receipt.get('event_ref')!=trial.get('event_ref') or receipt.get('experience_ref')!=trial.get('experience_ref') or not isinstance(receipt.get('commons_ref'),str) or receipt.get('site')!=ep.get('location') or receipt.get('clock')!=ep.get('clock') or not isinstance(cue,str) or cue not in trial.get('received_sign_refs',[]) or cue not in ep.get('received_sign_refs',[]) or cue not in path.get('received_cue_refs',[]) or len([s for s in path.get('lived_affect_signs_analytic_only',[]) if s.get('ref')==cue and s.get('kind')=='performed_contribute_food_commons' and s.get('source_actor')==aid and 'independent_food_commons_enlarged' in s.get('tags',[])])!=1):return None
    later=unique([p for p in paths if p.get('event')==later_event and p.get('experience_ref')==later_exp]);source=(later or {}).get('received_event_source_analytic_only') or {}
    if (later is None or later.get('own_action') is not None or source.get('actor')!=aid or source.get('event_ref')!=later_event or source.get('experience_ref')!=later_exp or source.get('location')!=ep.get('location') or address.get('location')!=ep.get('location') or not all(type(x) is int for x in (address.get('clock'),ep.get('clock'),source.get('clock'))) or not address['clock']<ep['clock']<source['clock'] or later_sign not in later.get('received_cue_refs',[])):return None
    sign=unique([q for q in source.get('signs',[]) if q.get('ref')==later_sign and q.get('kind')=='performed_eat' and q.get('source_actor')==address['other_ref'] and 'ate_independent_food_commons' in q.get('tags',[])])
    if sign is None or len([q for q in later.get('lived_affect_signs_analytic_only',[]) if q==sign])!=1:return None
    basis={'actor':aid,'end_ref':end['id'],'origin_address_digest':digest(address),'end_meaning_digest':digest({k:end.get(k) for k in ('possible_object','possible_means','cue_terms')}),'trial_ref':trial_ref,'trial_digest':digest(trial),'trial_episode_digest':digest(ep),'commons_receipt_digest':digest(receipt),'later_event':later_event,'later_experience_ref':later_exp,'later_sign_ref':later_sign,'later_source_digest':digest(source),'location':source['location'],'other_ref':address['other_ref'],'operation':COMMONS_CARE_OP,'not_earmarked_food_or_other_intention':True}
    return {'id':stable_id('commons_care_takeup_basis',basis),**basis}


def commons_care_project_available(owner,project,encounter):
    """Source-specific standing and current local opportunity; old records unchanged."""
    ends=owner.get('possible_ends',[]) if isinstance(owner,dict) else owner.possible_ends
    matches=[e for e in ends if e.get('id')==project.get('possible_end_ref') and e.get('care_alternative_family')==COMMONS_CARE_FAMILY]
    evidence=project.get('takeup_evidence') or {};basis=evidence.get('commons_care_takeup_basis')
    if not matches and basis is None:return True
    if len(matches)!=1 or not isinstance(basis,dict):return False
    end=matches[0]
    if (end.get('status')!='TAKEN_UP_AS_PRACTICAL_PROJECT' or project.get('object')!=end.get('possible_object') or project.get('means')!=[COMMONS_CARE_OP] or project.get('id')!=stable_id('emergent_project',{'actor':basis.get('actor'),'candidate':end['id'],'event':basis.get('later_event')}) or encounter.location!=basis.get('location') or COMMONS_CARE_OP not in encounter.affordances):return False
    expected=commons_care_takeup_basis(owner,end,basis.get('trial_ref'),basis.get('later_event'),basis.get('later_experience_ref'),basis.get('later_sign_ref'))
    if expected!=basis:return False
    return len([r for r in end.get('subsequent_takeup',[]) if r.get('project_ref')==project['id'] and r.get('event')==basis['later_event'] and r.get('experience_ref')==basis['later_experience_ref'] and r.get('takeup_evidence')==evidence])==1


def project_trial_horizons(constitution, access, candidate_actions,
                           functional_correspondences=()):
    """Attach *prospectable* trials to existing eligible operations.

    There is no new action and no ungrounded means creation: candidates have
    already passed organismic eligibility, context recruitment and inhibition.
    The actual owner still decides whether, why and how an act is attempted.
    A noticed possible end must have a perceived past origin and an actually
    available current cue before it can organize a trial.
    """
    if constitution.actor != access.actor:
        raise ValueError('PROSPECTIVE_ACTOR_IDENTITY_MISMATCH')
    present = _present_terms(access)
    currents, readset = [], []
    op_index = {o.get('action'): o for o in candidate_actions}
    for end in constitution.possible_ends[-128:]:
        if not isinstance(end, dict):
            continue
        if end.get('status') != 'POSSIBLE_NOT_ACQUIRED_MOTIVE':
            continue
        if not received_end_source_standing(constitution,end):continue
        from .historical_new_direction import direction_basis_available,is_direction_basis
        direction=end.get('incidental_object_end_basis') or {}
        if not direction_basis_available(constitution,direction,access.location):continue
        private_ground=private_end_ground(constitution.memories,end,constitution.actor,
                                           access.location,constitution.clock,history=constitution)
        if not (end.get('origin_event') and end.get('experience_ref')
                and (end.get('actor_perceived_cue_ref') or private_ground)):
            continue
        if end.get('genesis_family')=='ACTUAL_PRIVATE_REHEARSAL' and not private_ground:
            continue
        cues = end.get('cue_terms', [])
        original_match=({x.casefold() for x in cues if type(x) is str}
                        & present) if isinstance(cues,list) else set()
        # A previously experienced but NOT DURABLY GENERALIZED functional
        # correspondence can license one attempt in a new context without
        # pretending the observer's shared label is the child's concept.
        bridge_matches=[b for b in functional_correspondences
                        if b.get('possible_end_ref')==end.get('id')]
        bridge=(bridge_matches[0] if len(bridge_matches)==1 else None)
        # The very same material object can remain accessible even if
        # learned language has not yet captured a shared 'object category'.
        # The referential match is analyst/world-qualified, NOT asserted as
        # a preverbal explicit concept.
        source_object=end.get('origin_material_object_ref')
        ambient=end.get('origin_ambient_feature_ref')
        if ambient is not None:
            from .ambient_sensory import is_ambient_ref
            if not is_ambient_ref(ambient) or not any(c.get('kind')=='ambient_feature_present'
                    and c.get('ambient_feature_ref')==ambient for c in access.cues):continue
        # The actually sensed particular Other can remain a prospective
        # address even when today's generic public care sign is absent.
        # This proves no knowledge of that Other's future willingness.
        qualified_other=end.get('addressed_party_ref')
        other_continuity=(type(qualified_other) is str
            and any(c.get('kind')=='coactor_present'
                and c.get('source_actor')==qualified_other
                for c in access.cues if type(c) is dict))
        object_continuity=(
            type(source_object) is str and
            any(c.get('material_object_ref')==source_object
                for c in access.cues if type(c) is dict))
        ordinary_vocal_ground=False
        vocal_basis=end.get('productive_vocal_basis',{})
        if vocal_basis.get('source_route')=='ORDINARY_RESPONSIVE_COORDINATION_THEN_OWN_EXERCISE':
            from .psychic_genesis import ordinary_productive_vocal_end_standing
            ordinary_vocal_ground=(vocal_basis.get('location')==access.location
                and ordinary_productive_vocal_end_standing(ordinary_vocal_actor_view(constitution),end,constitution.clock))
            if not ordinary_vocal_ground:continue
        open_bindings=[]
        course=end.get('ordinary_course_end_basis')
        course_ground=bool(course and course['location']==access.location and course['origin_clock']<=constitution.clock)
        if course is not None and not course_ground:continue
        if course_ground:bridge=None
        if source_object is not None:
            # A shared analyst token 'material_object' is not evidence that
            # this child has generalized a good from object A to object B.
            # Keep the particular source until a qualified future operation
            # can bind a different actor-recognizable correspondence.
            if not object_continuity:
                continue
        elif ambient is None and not original_match and bridge is None and not other_continuity and not private_ground and not ordinary_vocal_ground and not course_ground:
            from .functional_correspondence import open_situated_material_correspondences,open_situated_social_correspondences
            open_bindings=(open_situated_material_correspondences(constitution,access,end,candidate_actions)
                           +open_situated_social_correspondences(constitution,access,end,candidate_actions))
            if not open_bindings:continue
        means = end.get('possible_means', [])
        if is_direction_basis(direction):means=['INSPECT']
        if not isinstance(means, list):
            continue
        # A new means is a one-trial local possibility, not a mutation of
        # the end's durable repertoire. Only the actual issued bridge can
        # license it, and it must still be a situated eligible operation.
        bridge_operation=bridge.get('candidate_operation') if bridge else None
        if bridge_operation is not None:
            means=([*means,bridge_operation] if original_match else [bridge_operation])
        historically_perceived_other=end.get('addressed_party_ref')
        if historically_perceived_other is not None:
            if type(historically_perceived_other) is not str:
                raise ValueError('GENETIC_TRIAL_INVALID_PERSON_REFERENCE')
            # A previously perceived responder is a possible future
            # address, never a guaranteed available person or response.
            if not any(c.get('kind')=='coactor_present'
                       and c.get('source_actor')==historically_perceived_other
                       for c in access.cues if type(c) is dict):
                continue
        # The actual history of attempted means is a NEW prospective
        # distinction. Prior technical execution cannot establish that the
        # end was fulfilled or which untried alternative would fare better.
        tried = [t for t in end.get('trial_history', [])
                 if isinstance(t, dict)
                 and type(t.get('operation')) is str
                 and type(t.get('event_ref')) is str]
        tried_operations = {t['operation'] for t in tried}
        trial_history_refs = [t['id'] for t in tried if type(t.get('id')) is str]
        qualified = []
        for operation in dict.fromkeys(x for x in means if type(x) is str):
            current_open=[b for b in open_bindings if b['operation']==operation]
            if open_bindings and not current_open:continue
            option = op_index.get(operation)
            if not option:
                continue
            if is_direction_basis(direction) and not any(
                    a.get('project_id') is None and a.get('operation')==operation
                    and a.get('world_request',{}).get('material_object_ref')==source_object
                    for a in option.get('practical_alternatives',[])):
                continue
            if operation=='MAKE_OBJECT' and source_object is not None:
                from .historical_productive_source import source_standing
                if not source_standing(constitution,end):continue
            # An R34 novel-means bridge is consumed only by its own new
            # operation, never by an unrelated original-cue trial.
            op_bridge=bridge if bridge_operation in (None,operation) else None
            ident = stable_id('end_trial', {
                'actor': constitution.actor,
                'clock': constitution.clock,
                'possible_end': end['id'],
                'operation': operation,
                'functional_bridge':op_bridge.get('binding_ref') if op_bridge else None,
            })
            trial = {
                'trial_id': ident,
                'actor': constitution.actor,
                'as_of_clock': constitution.clock,
                'possible_end_ref': end['id'],
                'operation': operation,
                'origin_event': end['origin_event'],
                'origin_experience_ref': end['experience_ref'],
                'eliciting_actor_action': end.get('eliciting_actor_action'),
                'hypothesized_difference': end.get('possible_object'),
                'matching_present_terms': sorted(original_match),
                'functional_bridge_ref':op_bridge.get('binding_ref') if op_bridge else None,
                'historical_analogy_is_provisional':bool(op_bridge),
                'conditional_means_revision_ref':(
                    op_bridge.get('conditional_means_revision_ref') if op_bridge else None),
                'same_object_world_continuity_not_actor_concept':bool(object_continuity),
                'source_material_object_ref':(source_object if object_continuity else None),
                'source_qualified_addressee_ref':historically_perceived_other,
                'addressee_present_but_consent_independent':(
                    historically_perceived_other is not None),
                'present_particular_responder_continuity':bool(other_continuity),
                'other_possible_means': sorted(set(
                    x for x in means if type(x) is str and x != operation)),
                'previous_trials': len(tried),
                'actual_prior_trial_history_refs': trial_history_refs[-32:],
                'prior_mean_attempted': operation in tried_operations,
                'recognized_open_means_contrast': (
                    bool(tried_operations) and operation not in tried_operations),
                'means_contrast_grade':
                    'HISTORICALLY_DIFFERENTIATED_ATTEMPT_NOT_RESULT_COMPARISON',
                'is_means_substitution': (
                    end.get('eliciting_actor_action') not in (None, operation)),
                'actor_project_ref': None,
                'not_acquired_durable_motive': True,
                'not_conscious_intention': True,
                'not_a_world_affordance_grant': True,
                'not_a_prediction_of_objective_success': True,
                'grade': GRADE,
            }
            if course_ground:
                trial['ordinary_course_basis_ref']=course['id']
            if ordinary_vocal_ground:
                trial['historical_ordinary_vocal_basis_ref']=vocal_basis['vocal_coordination_practice_ref']
                trial['not_current_external_sign_or_present_other_required']=True
            if private_ground:
                trial['private_rehearsal_ref']=private_ground['id']
                trial['not_current_world_sign_or_recollected_fact']=True
            if ambient is not None:
                matches=[q for q in option.get('practical_alternatives',[])
                    if q.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION'
                    and q.get('ambient_feature_ref')==ambient and q.get('project_id') is None]
                if operation!='ORIENT' or len(matches)!=1:continue
                trial.update(trial_id=stable_id('end_trial_ambient_orientation',{
                    'trial':ident,'option':matches[0]['option_id'],'feature':ambient}),
                    selected_ambient_option_ref=matches[0]['option_id'],selected_ambient_feature_ref=ambient)
            if current_open:
                for b in current_open:
                    option.setdefault('possible_end_trials', []).append({**copy(trial),
                        'trial_id':stable_id('open_end_trial',{'trial':ident,'basis':b['id']}),
                        'open_situated_correspondence_basis':copy(b),
                        'optional_model_selected_open_binding_not_automatic':True})
            else:option.setdefault('possible_end_trials', []).append(trial)
            # An already licensed prospective SIGNAL trial can be enacted
            # through a PARTICULAR actual human food offer. Keep generic
            # trial separate; never pool two independently selectable IDs
            # or infer assent from an action-only proposal.
            if not current_open and operation=='SIGNAL' and historically_perceived_other is None:
                for alternative in option.get('practical_alternatives',[]):
                    if (alternative.get('binding_status')!='CURRENT_HELD_FOOD_OFFER_ACCEPTANCE'
                            or type(alternative.get('human_food_offer_ref')) is not str):
                        continue
                    offered_trial=copy(trial)
                    offered_trial.update(
                        trial_id=stable_id('end_trial_actual_offer',{
                            'trial':ident,'option':alternative['option_id'],
                            'offer':alternative['human_food_offer_ref']}),
                        selected_offer_option_ref=alternative['option_id'],
                        selected_human_food_offer_ref=alternative['human_food_offer_ref'],
                        offered_by_ref=alternative['world_request']['addressed_party_ref'])
                    option['possible_end_trials'].append(offered_trial)
            qualified.append(operation)
        if qualified:
            readset.append(end['id'])
            currents.append({
                'kind': 'POSSIBLE_END_RECRUITS_PROSPECTIVE_TRIALS',
                'possible_end_ref': end['id'],
                'offered_eligible_operations': qualified,
                'origin_event': end['origin_event'],
                'trial_not_a_motive': True,
                'historically_tried_means': sorted(tried_operations),
                'untried_alternatives_remain_unknown': True,
                'grade': GRADE,
            })
    return {'currents': currents, 'readset': sorted(set(readset)),
            'trials_offered': sum(len(o.get('possible_end_trials', []))
                                  for o in candidate_actions),
            'no_automatic_durable_project': True, 'grade': GRADE}


def ordinary_material_play_trial_shape(trial):
    """Exact same-object, personally read play occasion; never a permission.

    The source material object and the independently opened occasion request
    are different identities. Do not bind a different support by analogy.
    """
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    if type(trial) is not dict:return False
    op=trial.get('operation');request=trial.get('selected_occasion_world_request')
    terms=trial.get('selected_occasion_terms');obj=trial.get('source_material_object_ref')
    return (type(op) is str and op in MATERIAL_PLAY_ACTIVITIES
            and type(obj) is str and bool(obj)
            and trial.get('same_object_world_continuity_not_actor_concept') is True
            and type(trial.get('selected_occasion_option_ref')) is str
            and bool(trial['selected_occasion_option_ref'])
            and type(request) is dict
            and type(request.get('material_object_ref')) is str
            and bool(request['material_object_ref'])
            and request=={'operation':op,'addressed_party_ref':None,
                         'material_object_ref':request['material_object_ref']}
            and type(terms) is dict and terms.get('activity')==op
            and terms.get('activity_object_ref')==obj
            and all(trial.get(k) is None for k in (
                'selected_offer_option_ref','selected_human_food_offer_ref',
                'selected_ambient_option_ref','source_qualified_addressee_ref',
                'functional_bridge_ref','open_situated_correspondence_basis')))


def bind_ordinary_material_play_trials(option):
    """Reuse the already issued provisional end and exact project-free offer.

    No generic action ticket for a physical play act: each currently
    available, personally read occasion has its own optional trial identity.
    """
    bound=[]
    for trial in option.get('possible_end_trials',[]):
        for q in option.get('practical_alternatives',[]):
            if (q.get('project_id') is not None
                    or q.get('operation')!=option['action']
                    or q.get('operation')!=trial.get('operation')
                    or q.get('grounds_status')!='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
                    or q.get('occasion_basis')!='OWN_INSPECTED_PUBLIC_TERMS'
                    or q.get('actor')!=trial.get('actor')
                    or q.get('as_of_clock')!=trial.get('as_of_clock')):continue
            ticket=copy(trial)
            ticket.update(selected_occasion_option_ref=q['option_id'],
                          selected_occasion_world_request=copy(q.get('world_request')),
                          selected_occasion_terms=copy(q.get('occasion_terms')))
            if not ordinary_material_play_trial_shape(ticket):continue
            ticket['trial_id']=stable_id('end_trial_ordinary_material_play',{
                'trial':trial['trial_id'],'option':q['option_id'],
                'request':ticket['selected_occasion_world_request'],
                'terms':ticket['selected_occasion_terms']})
            bound.append(ticket)
    option['possible_end_trials']=bound


def bind_ordinary_offer_trials(option):
    """BG22: bind a prospective OFFER to one actual situated possibility."""
    from .ordinary_occasions import OFFER,MATERIAL_PLAY_ACTIVITIES
    if option.get('action') in MATERIAL_PLAY_ACTIVITIES:
        bind_ordinary_material_play_trials(option);return
    if option.get('action')!=OFFER:return
    bound=[]
    for trial in option.get('possible_end_trials',[]):
        for q in option.get('practical_alternatives',[]):
            if (q.get('project_id') is not None or q.get('operation')!=OFFER
                    or q.get('grounds_status') not in ('ACTOR_LOCAL_ORDINARY_OCCASION_COURSE','ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION')):continue
            request=q['world_request'];other=trial.get('source_qualified_addressee_ref')
            if other is not None and request['addressed_party_ref']!=other:continue
            if trial.get('source_material_object_ref') is not None:continue
            ticket=copy(trial);ticket.update(
                trial_id=stable_id('end_trial_ordinary_offer',{'trial':trial['trial_id'],'option':q['option_id'],'request':request,'terms':q['occasion_terms']}),
                selected_occasion_option_ref=q['option_id'],selected_occasion_world_request=copy(request),
                selected_occasion_terms=copy(q['occasion_terms']))
            bound.append(ticket)
    option['possible_end_trials']=bound


def select_bounded_exploratory_trial(options):
    """Small offline policy, NOT a general theory of choosing possible ends.

    It can try one specifically recruited, bodily eligible, unopposed operation
    where no already established project is competing. A semantic model may
    select another licensed trial through the same actor-scoped identity.
    """
    if any(o.get('project_courses') for o in options):
        return None
    options_with_trial = [
        (o, t) for o in options for t in o.get('possible_end_trials', [])
        if not t.get('open_situated_correspondence_basis')
        and o.get('psychodynamic_status') != 'UNRESOLVED_CONTRADICTION'
        and o.get('preproject_recruitment', {}).get('status') not in (
            'ACQUIRED_NONPROJECT_WITHHOLD', 'UNRESOLVED_PREPROJECT_CONTRADICTION')
    ]
    if not options_with_trial:
        return None
    # HARMONIZER-B H45: operation and possible end are not an exact
    # alternative identity. The producer can issue a generic signal and
    # several independently bound offers under the very same end/operation.
    # Do not let iteration order manufacture a singular choice.
    ids=[t.get('trial_id') for _,t in options_with_trial]
    if (any(type(ref) is not str or not ref for ref in ids)
            or len(set(ids))!=len(ids)
            or any(o.get('action')!=t.get('operation') for o,t in options_with_trial)):
        return None
    if len(options_with_trial)>1:
        ends={t['possible_end_ref'] for _,t in options_with_trial}
        untried=[(o,t) for o,t in options_with_trial if t.get('recognized_open_means_contrast')]
        if len(ends)!=1 or len(untried)!=1:
            return None
        option,trial=untried[0]
        # An untried kind of means is not a preference for one of several
        # particular materially bound realizations of that means.
        if sum(t['operation']==trial['operation'] for _,t in options_with_trial)!=1:
            return None
    else:
        option,trial=options_with_trial[0]
    return {
        'action': option['action'],
        'possible_end_trial_id': trial['trial_id'],
        'project_id': None,
        'purpose_selection_grade':
            'SOURCEFREE_TRIAL_NOT_CONSCIOUS_PURPOSE_OR_DURABLE_MOTIVE',
        'semantic_grade': 'SOURCEFREE_BOUNDED_EXPLORATION_HYPOTHESIS',
    }


def record_possible_end_trial(actor, experience, event_ref, proposal,*,world=None):
    """Admit an actually attempted trial into the *existing* possible end.

    Development invokes this within its atomic actor-state candidate transaction.
    Attempt provenance was frozen prior to objective world settlement, while
    the afterlife reads only the personally available experience. A successful
    operation cannot prove motive satisfaction or the causal role of a cue.
    """
    if experience.get('actor') != actor.get('id') or not event_ref:
        raise ValueError('POSSIBLE_END_TRIAL_ACTOR_MISMATCH')
    trial = proposal.get('trial')
    if type(trial) is not dict:
        raise ValueError('POSSIBLE_END_TRIAL_NOT_ISSUED')
    if trial.get('actor') != actor['id']:
        raise ValueError('POSSIBLE_END_TRIAL_FOREIGN_ACTOR')
    if trial.get('operation') != experience.get('own_action'):
        raise ValueError('POSSIBLE_END_TRIAL_ACTION_NOT_EXPERIENCED')
    from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
    if trial.get('operation') in MATERIAL_PLAY_ACTIVITIES and not ordinary_material_play_trial_shape(trial):
        raise ValueError('POSSIBLE_END_TRIAL_MATERIAL_PLAY_NOT_QUALIFIED')
    felt = experience.get('felt_enactment') or {}
    if not experience.get('participated') or felt.get('attempted_operation') != trial['operation']:
        raise ValueError('POSSIBLE_END_TRIAL_NOT_ATTEMPTED')
    matches = [e for e in actor.get('possible_ends', [])
               if e.get('id') == trial.get('possible_end_ref')]
    if len(matches) != 1 or matches[0].get('status') != 'POSSIBLE_NOT_ACQUIRED_MOTIVE':
        raise ValueError('POSSIBLE_END_TRIAL_NO_LIVE_END')
    end = matches[0]
    if not received_end_source_standing(actor,end):raise ValueError('POSSIBLE_END_TRIAL_ORIGIN_SOURCE_NOT_STANDING')
    if trial['operation'] in MATERIAL_PLAY_ACTIVITIES and (trial.get('source_material_object_ref')!=end.get('origin_material_object_ref')
            or trial.get('origin_experience_ref')!=end.get('experience_ref')):
        raise ValueError('POSSIBLE_END_TRIAL_MATERIAL_PLAY_ORIGIN_MISMATCH')
    if end.get('productive_vocal_basis',{}).get('source_route')=='ORDINARY_RESPONSIVE_COORDINATION_THEN_OWN_EXERCISE':
        from .psychic_genesis import ordinary_productive_vocal_end_standing
        from .social_vocal_development import _vocal_practice_view
        if not ordinary_productive_vocal_end_standing(_vocal_practice_view(actor,world),end,experience.get('clock',-1)):
            raise ValueError('ORDINARY_VOCAL_END_TRIAL_UNQUALIFIED_HISTORY')
    course=end.get('ordinary_course_end_basis')
    if course is not None and (trial.get('ordinary_course_basis_ref')!=course['id'] or course['location']!=experience.get('location') or course['operation']!=trial['operation'] or course['origin_clock']>=experience.get('clock',-1) or (experience.get('own_practical_selection') or {}).get('possible_end_trial')!=trial):raise ValueError('ORDINARY_COURSE_TRIAL_UNQUALIFIED')
    if end.get('genesis_family')=='ACTUAL_PRIVATE_REHEARSAL':
        ground=private_end_ground(actor.get('memories',[]),end,actor['id'],
                                   experience.get('location'),experience.get('clock',-1),history=actor)
        if (not ground or trial.get('private_rehearsal_ref')!=ground['id']
                or (experience.get('own_practical_selection') or {}).get('possible_end_trial')!=trial):
            raise ValueError('PRIVATE_END_TRIAL_UNQUALIFIED_REHEARSAL')
    from .historical_new_direction import direction_basis_available,is_direction_basis
    direction=end.get('incidental_object_end_basis') or {}
    from .historical_new_direction import RELIEF_KIND,world_relief_direction_standing
    if (world is not None and direction.get('relation_kind')==RELIEF_KIND
            and not world_relief_direction_standing(world,actor,direction)):
        raise ValueError('RELIEF_DIRECTION_WORLD_ANCESTRY_SEVERED')
    if is_direction_basis(direction) and (not direction_basis_available(actor,direction,experience.get('location')) or trial['operation']!='INSPECT' or (experience.get('own_practical_selection') or {}).get('possible_end_trial')!=trial):
        raise ValueError('NEW_DIRECTION_TRIAL_UNQUALIFIED')
    novel=trial['operation'] not in end.get('possible_means',[])
    if novel:
        matches=[b for b in actor.get('functional_bindings',[])
                 if b.get('id')==trial.get('functional_bridge_ref')
                 and b.get('actor')==actor['id']
                 and b.get('possible_end_ref')==end['id']
                 and b.get('status') in ('POSSIBLE_FUNCTIONAL_SIMILARITY_NOT_BELIEF',
                                          'ACQUIRED_CONDITIONAL_FUNCTIONAL_MEANS')
                 and b.get('scope')=='ONE_QUALIFIED_PROSPECTIVE_TRIAL'
                 and b.get('candidate_operation')==trial['operation']
                 and b.get('dissimilar_means_basis',{}).get('later_location')==experience.get('location')]
        if len(matches)!=1:
            raise ValueError('POSSIBLE_END_TRIAL_UNQUALIFIED_NOVEL_MEANS')
        binding=matches[0]
        if binding['status']=='ACQUIRED_CONDITIONAL_FUNCTIONAL_MEANS':
            if (not binding.get('revision_history')
                    or trial.get('conditional_means_revision_ref')!=binding['revision_history'][-1]['id']):
                raise ValueError('POSSIBLE_END_TRIAL_STALE_CONDITIONAL_MEANS')
        elif (trial.get('conditional_means_revision_ref') is not None
              or any(t.get('functional_bridge_ref')==binding['id']
                     for t in end.get('trial_history',[]))):
            raise ValueError('POSSIBLE_END_TRIAL_UNQUALIFIED_NOVEL_MEANS')
    if (end.get('origin_event') == event_ref or
            trial.get('origin_event') != end['origin_event']):
        raise ValueError('POSSIBLE_END_TRIAL_INVALID_HISTORY')
    if trial.get('actor_project_ref') is not None:
        raise ValueError('POSSIBLE_END_TRIAL_NOT_A_PROJECT')
    refs = [c.get('id') for c in experience.get('perceived_cues', [])
            if isinstance(c, dict) and type(c.get('id')) is str]
    trial_id = stable_id('lived_end_trial', {
        'actor': actor['id'], 'possible_end': end['id'],
        'event': event_ref, 'option': trial.get('trial_id'),
    })
    if any(t.get('id') == trial_id for t in end.get('trial_history', [])):
        raise ValueError('POSSIBLE_END_TRIAL_ALREADY_RECORDED')
    witness = {
        'id': trial_id,
        'original_situated_trial_ref': trial['trial_id'],
        'operation': trial['operation'],
        'event_ref': event_ref,
        'experience_ref': experience.get('ref'),
        'actor_experienced_status': experience.get('status'),
        'received_sign_refs': sorted(set(refs)),
        'eliciting_possible_end_ref': end['id'],
        'original_end_origin_event': end['origin_event'],
        'functional_bridge_ref': trial.get('functional_bridge_ref'),
        'source_material_object_ref': trial.get('source_material_object_ref'),
        'conditional_means_revision_ref':trial.get('conditional_means_revision_ref'),
        'means_substitution_proposed_before_event': bool(
            trial.get('is_means_substitution')),
        'experience_proves_cause': False,
        'world_success_or_motive_fulfillment': 'NOT_INFERRED',
        'untried_means_results': 'UNKNOWN_NOT_OBSERVED',
        'not_a_conscious_self_report': True,
        'grade': GRADE,
    }
    if (trial['operation']=='MAKE_OBJECT' and trial.get('source_material_object_ref') is not None
            and experience.get('status')=='PERFORMED'):
        products=[c for c in experience.get('perceived_cues',[]) if c.get('kind')=='performed_make_object'
                  and c.get('source_actor')==actor['id'] and isinstance(c.get('material_object_ref'),str)
                  and c['material_object_ref']!=trial['source_material_object_ref']]
        if len(products)==1:
            witness['personally_received_produced_object_ref']=products[0]['material_object_ref']
            witness['produced_object_cue_ref']=products[0]['id']
    if trial.get('selected_human_food_offer_ref') is not None:
        selected=experience.get('own_practical_selection') or {}
        if (selected.get('selected_human_food_offer_ref')!=trial['selected_human_food_offer_ref']
                or selected.get('option_id')!=trial.get('selected_offer_option_ref')
                or selected.get('world_request',{}).get('addressed_party_ref')!=trial.get('offered_by_ref')):
            raise ValueError('POSSIBLE_END_TRIAL_OFFER_NOT_SELECTED')
        witness['selected_human_food_offer_ref']=trial['selected_human_food_offer_ref']
        witness['offered_by_ref']=trial['offered_by_ref']
        witness['selected_offer_option_ref']=trial['selected_offer_option_ref']
    if trial.get('selected_occasion_option_ref') is not None:
        selected=experience.get('own_practical_selection') or {}
        occasion_course=selected.get('selected_ordinary_occasion_course') or {}
        from .ordinary_occasions import MATERIAL_PLAY_ACTIVITIES
        if trial['operation'] in MATERIAL_PLAY_ACTIVITIES and (
                not ordinary_material_play_trial_shape(trial)
                or selected.get('possible_end_trial')!=trial
                or occasion_course.get('grounds_status')!='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'):
            raise ValueError('POSSIBLE_END_TRIAL_MATERIAL_PLAY_NOT_SELECTED')
        if (selected.get('option_id')!=trial['selected_occasion_option_ref']
                or selected.get('world_request')!=trial.get('selected_occasion_world_request')
                or occasion_course.get('occasion_terms')!=trial.get('selected_occasion_terms')):
            raise ValueError('POSSIBLE_END_TRIAL_ORDINARY_OFFER_NOT_SELECTED')
        witness.update(selected_occasion_option_ref=trial['selected_occasion_option_ref'],
                       selected_occasion_world_request=copy(trial['selected_occasion_world_request']),
                       selected_occasion_terms=copy(trial['selected_occasion_terms']))
    ambient=end.get('origin_ambient_feature_ref')
    if ambient is not None or trial.get('selected_ambient_option_ref') is not None:
        selected=experience.get('own_practical_selection') or {}
        if (ambient is None or trial.get('selected_ambient_feature_ref')!=ambient
                or selected.get('option_id')!=trial.get('selected_ambient_option_ref')
                or selected.get('world_request')!={'operation':'ORIENT','addressed_party_ref':None,'material_object_ref':ambient}):
            raise ValueError('POSSIBLE_END_AMBIENT_TRIAL_NOT_SELECTED')
        witness.update(selected_ambient_feature_ref=ambient,selected_ambient_option_ref=trial['selected_ambient_option_ref'])
        signs=[q for q in experience.get('perceived_cues',[]) if q.get('kind')=='performed_orient'
            and q.get('source_actor')==actor['id'] and q.get('ambient_feature_ref')==ambient]
        if experience.get('status')=='PERFORMED' and len(signs)==1:
            witness['personally_received_ambient_cue_ref']=signs[0]['id']
    if trial.get('open_situated_correspondence_basis') is not None:
        from .functional_correspondence import received_open_situated_correspondence
        if not received_open_situated_correspondence(actor,end,trial,experience):
            raise ValueError('OPEN_SITUATED_CORRESPONDENCE_NOT_ACTUALLY_SELECTED')
        witness['open_situated_correspondence_basis']=copy(trial['open_situated_correspondence_basis'])
    if end.get('genesis_family')=='ACTUAL_PRIVATE_REHEARSAL':
        witness['private_rehearsal_ref']=end['private_rehearsal_ref']
    if course is not None:witness['ordinary_course_basis_ref']=course['id']
    end.setdefault('trial_history', []).append(witness)
    return {'kind': 'RECORD_POSSIBLE_END_TRIAL',
            'trial_history_ref': trial_id, 'possible_end': end['id'],
            'status': 'REAL_ATTEMPT_NOT_DURABLE_PROJECT', 'grade': GRADE}
