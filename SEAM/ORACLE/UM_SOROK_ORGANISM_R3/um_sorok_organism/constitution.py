"""READ MODEL for the entire, possibly dormant and contradictory person; pure composition.
No psychology state is minted by materialization. This module is deliberately read-only.
"""
import math
from .types import Constitution, Situated, AccessibleEncounter, copy, GRADE
from .organism import eligible, ACTIONS
from .activity import eligible_activities, annotate_interactivity_relations
from .psychodynamics import enact_currents
from .relational_metabolism import derive_relational_metabolism, situated_relation_links, quarantine_pairs, qualified_relation_links, qualified_motifs
from .plans import qualified_learned_compositions
from .practical_difference import practical_alternatives, familiar_destination_rows, fictional_adult_destination_rows
from .historical_symbolic_means import symbolic_basis_available
from .preproject_agency import recruit_preproject_anticipations
from .prospective_horizon import project_trial_horizons
from .attention_field import situate_attention
from .historical_self_organization import pre_cue_pressures, project_qualified_self_model
from .care_commitment_genesis import practiced_care_alternatives, annotate_care_contradictions
from .cultural_mediation import cultural_object_alternatives
from .distributed_power import conditional_assistance_options, current_addressed_food_offers
from .practical_powers import situated_exercised_repertoire
from .practical_inquiry import offer_actor_inquiry, notices_present
from .institutional_procedure_learning import annotate_notice_expectations
from .artifact_activity import projected_loan_opportunities, loan_alternatives
from .material_succession import OPERATIONS as TITLE_OPERATIONS, projected_title_opportunities, title_alternatives
from .material_afterlife import RECYCLE, projected_recovery_opportunities, recovery_alternatives
from .material_objects import ARTIFACT_LOAN_ACTIONS
from .material_objects import (
    material_objects_present, can_make, object_bound_alternatives,
    material_opportunity_from_history, ordinary_surface, ordinary_surface_tags,
    ordinary_actor_visual_access, ordinary_object_options, ordinary_object_state, ORDINARY_OBJECT_ACTIONS,
    ordinary_arrangement, ordinary_arrangement_tags)
from .material_investments import (
    invested_material_action_options, annotate_material_alternatives)
from .mediated_efficacy import situated_component_efficacy
from .functional_correspondence import project_functional_correspondences
from .world import (_qualified_members, _nonnegative_transfer_amount,
                    recursive_encounter_channels, project_recursive_actor_sign,
                    visible_vocal_visitors, site_environment_at)
from .institutional_reproduction import current_institutional_opportunities
from .expectation_afterlife import annotate_practical_expectations, annotate_activity_affects
from .co_regulation_history import (
    recruit_co_regulation, addressed_signal_alternatives)
from .caregiving_practice import project_repeat_feeding
from .continuity_clock import MEETING_ACTIONS, meeting_options
from .food_access_struggle import (
    live_food_petition_opportunity, offered_food_petition)
from .food_power_reproduction import (
    food_power_opportunities,COMMONS,INSTALL,MAINTAIN,SANCTION,
    OFFER,ACCEPT)
from .labor_dependency import (
    actor_work_opportunities,work_permission,situated_suspension_targets,
    ACCEPT as LABOR_ACCEPT,SUSPEND as LABOR_SUSPEND,
    RESIGN as LABOR_RESIGN,CONTRIBUTE as LABOR_FUND,DRAW as LABOR_DRAW)


def materialize(actor,world):
    from .ordinary_course_formation import projected_ordinary_course_ends
    from .historical_formation import aggregate_practice_world_refs,aggregate_formed_anchor_world_refs
    from .ordinary_life import projected_regulation_orientations
    from .historical_vocal_livelihood import qualified_vocal_livelihood_source_refs
    from .preproject_agency import project_received_course_expectations
    from .historical_routine_reorganization import statement_method_world_view
    statement_view=statement_method_world_view(world,actor)
    statement_refs=statement_view['qualified_statement_method_revision_refs']
    application_refs=statement_view['qualified_statement_method_application_refs']
    course_refs=statement_view['qualified_statement_method_course_refs']
    from .mediated_efficacy import projected_preproject_practice
    practice_view=projected_preproject_practice(world,actor)
    world_refs=sorted(set(aggregate_practice_world_refs(world,actor))|set(practice_view['qualified_refs']))
    aggregate_anchor_refs=aggregate_formed_anchor_world_refs(world,actor)
    vocal_refs=qualified_vocal_livelihood_source_refs(world,actor)
    from .historical_work_care import qualified_recurrent_work_care_refs
    recurrent_care_refs=qualified_recurrent_work_care_refs(world,actor)
    from .historical_new_direction import qualified_relief_direction_refs
    relief_direction_refs=qualified_relief_direction_refs(world,actor)
    from .historical_received_care_affect import qualified_care_exploration_refs,qualified_own_care_response_refs
    exploration_refs=qualified_care_exploration_refs(world,actor)
    own_care_refs=qualified_own_care_response_refs(world,actor)
    care_orientations=projected_regulation_orientations(world,actor)
    from .household_reproduction import qualified_household_cargo_course_refs
    household_refs=qualified_household_cargo_course_refs(world,actor)
    from .collective_interruption import qualified_interruption_refs
    interruption_refs=qualified_interruption_refs(world,actor)
    from .prospective_course_statement import qualified_material_course_refs
    material_course_refs=qualified_material_course_refs(world,actor)
    projected={**actor,'practice_exposures':practice_view['rows'],'qualified_aggregate_practice_world_refs':world_refs,
               'qualified_aggregate_formed_anchor_refs':aggregate_anchor_refs,
               'qualified_collective_interruption_refs':interruption_refs,
               'qualified_material_course_refs':material_course_refs,
               'qualified_household_cargo_course_refs':household_refs,
               'qualified_vocal_livelihood_source_refs':vocal_refs,
               'qualified_recurrent_work_care_refs':recurrent_care_refs,
               'qualified_relief_direction_refs':relief_direction_refs,
               'qualified_care_exploration_refs':exploration_refs,
               'qualified_own_care_response_refs':own_care_refs,
               'qualified_statement_method_revision_refs':statement_refs,
               'qualified_statement_method_application_refs':application_refs,
               'qualified_statement_method_course_refs':course_refs,
               'co_regulation_orientations':care_orientations}
    world_rels=[copy(v) for v in world['relations'].values() if actor['id'] in v.get('participants',[])]
    return Constitution(actor=actor['id'],clock=world['clock'],body=copy(actor['body']),
        role=actor['role'],age_days=actor['age_days'],
        forms=copy(actor['forms']),links=qualified_relation_links(projected),projects=copy(actor['projects']),
        activity_links=copy(actor.get('activity_links',[])),
        composition_methods=copy(actor.get('composition_methods',[])),
        relational_motifs=qualified_motifs(projected),
        possible_ends=projected_ordinary_course_ends(world,actor),
        evidence_paths=copy(actor.get('evidence_paths',[])),
        expectations=project_received_course_expectations(world,actor),
        participation_history=copy(actor.get('participation_history',[])),
        functional_bindings=copy(actor.get('functional_bindings',[])),
        power_exercises=copy(actor.get('power_exercises',[])),
        power_exercise_locators_analytic_only=copy(actor.get('power_exercise_locators_analytic_only')),
        notice_exposures=copy(actor.get('notice_exposures',[])),
        object_encounters=copy(actor.get('object_encounters',[])),
        material_investments=copy(actor.get('material_investments',[])),
        practice_exposures=copy(practice_view['rows']),
        fictional_practice_period_refs=copy(actor.get('fictional_practice_period_refs',[])),
        qualified_aggregate_practice_world_refs=world_refs,
        qualified_aggregate_formed_anchor_refs=aggregate_anchor_refs,
        qualified_collective_interruption_refs=interruption_refs,
        qualified_material_course_refs=material_course_refs,
        qualified_household_cargo_course_refs=household_refs,
        qualified_vocal_livelihood_source_refs=vocal_refs,
        qualified_recurrent_work_care_refs=recurrent_care_refs,
        qualified_relief_direction_refs=relief_direction_refs,
        qualified_care_exploration_refs=exploration_refs,
        qualified_own_care_response_refs=own_care_refs,
        qualified_statement_method_revision_refs=statement_refs,
        qualified_statement_method_application_refs=application_refs,
        qualified_statement_method_course_refs=course_refs,
        undergone_care_periods=copy(actor.get('undergone_care_periods',[])),
        co_regulation_orientations=care_orientations,
        experienced_care_events=copy(actor.get('experienced_care_events',[])),
        performed_feeding_events=copy(actor.get('performed_feeding_events',[])),
        institutional_expectations=copy(actor.get('institutional_expectations',[])),
        material_dependency_encounters=copy(actor.get(
            'material_dependency_encounters',[])),
        labor_dependency_encounters=copy(actor.get(
            'labor_dependency_encounters',[])),
        lived_genesis_episodes=copy(actor.get(
            'lived_genesis_episodes',[])),
        joint_practices=copy(actor.get('joint_practices',[])),
        care_contribution_episodes=copy(actor.get(
            'care_contribution_episodes',[])),
        care_practical_commitments=copy(actor.get(
            'care_practical_commitments',[])),
        cultural_demonstrations=copy(actor.get(
            'cultural_demonstrations',[])),
        cultural_reference_practices=copy(actor.get(
            'cultural_reference_practices',[])),
        vocal_turn_experiences=copy(actor.get(
            'vocal_turn_experiences',[])),
        vocal_coordination_practices=copy(actor.get(
            'vocal_coordination_practices',[])),
        historical_orientations=copy(actor.get('historical_orientations',[])),
        memories=copy(actor['memories']),traces=copy(actor['traces']),
        other_models=copy(actor['other_models']),self_model=project_qualified_self_model(actor),
        relations=world_rels,unknowns=list(actor['unknowns']),history_refs=list(actor.get('history_refs',[])))


def _recurrent_shared_meal_receipt(actor,location,clock):
    """Earlier own received nourishment, not evidence of earlier election.

    Restrict to the personally experienced shared-home course. Existing
    participation, lived episode and received sign must independently agree.
    Neither another person's food nor a counterfactual meal is a source.
    """
    from .historical_symbolic_means import performed_episode
    if location!='home' or type(clock) is not int:return None
    aid=actor['id'];episodes=actor.get('lived_genesis_episodes',[])
    for e in reversed(episodes):
        if (e.get('actor')!=aid or e.get('location')!=location
                or e.get('actor_felt_attempt')!='EAT'
                or type(e.get('clock')) is not int or not e['clock']<clock
                or e.get('selected_addressed_party_ref') is not None
                or e.get('personally_lived_adverse_course')
                or not e.get('received_relief',{}).get('nutrition')):continue
        if sum(x.get('event_ref')==e.get('event_ref') for x in episodes)!=1:continue
        signs=[x for x in e.get('personally_perceived_sign_sources',[])
               if x.get('kind')=='performed_eat' and x.get('source_actor')==aid]
        if len(signs)!=1 or signs[0].get('cue_ref') not in e.get('received_sign_refs',[]):continue
        cue=signs[0]['cue_ref']
        paths=[x for x in actor.get('evidence_paths',[]) if x.get('event')==e.get('event_ref')
               and x.get('experience_ref')==e.get('experience_ref')]
        if len(paths)!=1 or cue not in paths[0].get('received_cue_refs',[]):continue
        witnessed=[x for x in paths[0].get('lived_affect_signs_analytic_only',[])
                   if x.get('ref')==cue and x.get('kind')=='performed_eat'
                   and x.get('source_actor')==aid and 'ate_shared_household_food' in x.get('tags',[])]
        if len(witnessed)!=1 or not performed_episode(actor,e):continue
        participation=[x for x in actor.get('participation_history',[])
                       if x.get('actor')==aid and x.get('event_ref')==e['event_ref']
                       and x.get('experience_ref')==e['experience_ref']]
        if (len(participation)!=1 or participation[0].get('experienced_clock')!=e['clock']
                or cue not in participation[0].get('received_cue_refs',[])
                or participation[0].get('joint_participation_perceived')):continue
        deltas=[x for x in participation[0].get('bodily_differences_objective_analytic_not_actor_beliefs',[])
                if x.get('feature')=='nutrition' and x.get('source')=='ACTUAL_ACTOR_BODY_DELTA']
        if len(deltas)!=1:continue
        before,after=deltas[0].get('prior'),deltas[0].get('after')
        if (type(before) not in (int,float) or type(after) not in (int,float)
                or not 0<=before<after<=1):continue
        return e['id']
    return None


def actor_access(actor,world):
    """Objective cues are never automatically the actor's concepts or memories."""
    # P071 finite-sensor check and P067 closed historical sensory gate.
    eligible(actor['body'],'WAIT')
    location=world['positions'].get(actor['id'])
    cues=[]; counted=0;receipts=[]
    from .ambient_sensory import actor_ambient_access
    cues.extend(actor_ambient_access(world,actor,location))
    receipts.extend(c['id'] for c in cues)
    for x in world['cues']:
        # An event in history is not a permanently present sensory object.
        # Materially persistent signs require an explicit, bounded lifetime.
        if not (x.get('clock', -1) <= world['clock'] <= x.get('last_access_clock', -1)):
            counted+=1;continue
        if x.get('location') not in (location,'all'):
            counted+=1;continue
        sense=x.get('modality','visual')
        threshold=x.get('threshold',.05)
        tags=x.get('tags',[])
        if (sense not in ('visual','auditory','tactile','olfactory') or
                not isinstance(tags,list) or
                any(not isinstance(t,str) for t in tags) or
                not isinstance(x.get('kind',''),str) or
                isinstance(threshold,bool) or not isinstance(threshold,(int,float)) or
                not math.isfinite(threshold) or not 0<=threshold<=1):
            counted+=1;continue
        if actor['body']['sensor']<threshold:
            counted+=1;continue
        if x.get('private_to') not in (None,actor['id']):
            counted+=1;continue
        projection=project_recursive_actor_sign(world,actor,x,location)
        if projection is None:
            counted+=1;continue
        cues.append(projection);receipts.append(x['id'])
    # Co-presence is an objective present opportunity, not an assertion about
    # the other's intentions, consent, feelings, or accessible psychology.
    environment=site_environment_at(world,location)
    if actor['body']['sensor'] >= .05 and (environment is None or environment['light']=='lit'):
        for other,where in sorted(world['positions'].items()):
            if other!=actor['id'] and where==location:
                channels=recursive_encounter_channels(
                    world,actor['id'],other,location)
                # Shared coordinates are still an objective practical fact,
                # not automatic sensory recognition of the other person.
                if channels is not None and not channels['visible']:
                    continue
                cues.append({'id':'presence:'+other+':'+str(world['clock']),
                    'clock':world['clock'],'kind':'coactor_present',
                    'tags':['coactor',other],'source_actor':other,'location':location,
                    'modality':'present','description':'co-present other actor'})
    # A human participant remains outside the constituted actor roster.
    # Only the existing qualified visual path makes this bounded identity
    # available for a vocal-practice invitation; no recognition/motive proof.
    for visitor in visible_vocal_visitors(world, actor, location):
        cues.append({'id':'visitor_vocal_presence:'+visitor+':'+str(world['clock']),
                     'clock':world['clock'],'kind':'visitor_vocal_partner',
                     'visitor_ref':visitor,'source_actor':None,'location':location,
                     'tags':['visitor','vocal_practice'],'modality':'visual',
                     'description':'a visible visitor available to address',
                     'recognition_not_established':True})
    # An objectively posted notice is an opportunity to inspect public
    # information, not automatic possession of its words or an explanation
    # of an earlier obstruction. Reading requires an actual later operation.
    if actor['body']['sensor'] >= .05 and (environment is None or environment['light']=='lit'):
        for notice in notices_present(world,location,world['clock']):
            cues.append({
                'id':'public_notice_visible:'+notice['id']+':'+str(world['clock']),
                'clock':world['clock'],
                'kind':'public_notice_visible',
                'public_notice_ref':notice['id'],
                'tags':['posted','public_notice'],
                'modality':'visual',
                'location':location,'description':'a visible posted public notice',
                'public_content_not_yet_experienced':True,
                **({'prospective_course_statement_desk':True} if world['sites'][location].get('prospective_course_statement_notice_ref')==notice['id'] else {})})
    if actor['body']['sensor'] >= .05 and (environment is None or environment['light']=='lit'):
        for obj in material_objects_present(world,location):
            if ('surface_features' in obj or 'ordinary_handling' in obj) and not ordinary_actor_visual_access(world,actor,location):continue
            features=ordinary_surface(world,obj)
            arrangement=ordinary_arrangement(world,obj)
            if arrangement and not ordinary_actor_visual_access(world,actor,location):continue
            cues.append({
                'id':'material_object_visible:'+obj['id']+':'+str(world['clock']),
                'clock':world['clock'],'kind':'material_object_present',
                'material_object_ref':obj['id'],
                'tags':['material_object','object_present']+ordinary_surface_tags(features)+ordinary_arrangement_tags(arrangement),
                **({'ordinary_material_arrangement':arrangement} if arrangement else {}),
                **({'material_surface_features':features} if features else {}),
                'modality':'visual','location':location,
                'description':'a visible material object',
                'ownership_and_private_history_not_perceived':True})
    # Familiar places are actor-local historical possibilities, not an exposed map.
    from types import SimpleNamespace
    known=None
    for cue in list(cues):
        if cue.get('kind')!='material_object_present':continue
        obj=world['material_objects'][cue['material_object_ref']]
        if 'ordinary_handling' not in obj:continue
        if known is None:
            known={r['site'] for r in familiar_destination_rows(SimpleNamespace(actor=actor['id'],
                evidence_paths=actor.get('evidence_paths',[]),lived_genesis_episodes=actor.get('lived_genesis_episodes',[])),
                AccessibleEncounter(actor['id'],world['clock'],location,cues,[],receipts,counted))}
        for op,target in ordinary_object_options(world,obj,actor['id'],location,known_sites=known):
            if eligible(actor['body'],op)[0]:
                cues.append({'id':'ordinary_option:'+cue['id']+':'+op+':'+str(target),
                    'clock':world['clock'],'kind':'ordinary_object_opportunity','location':location,
                    'modality':'practical','tags':['ordinary_object_opportunity',op.lower()],
                    'operation':op,'material_object_ref':obj['id'],'practical_target_ref':target})
    env=[c['operation'] for c in cues if c.get('kind')=='ordinary_object_opportunity']
    site=world['sites'].get(location,{})
    if (site.get('access')=='public' or actor['id'] in _qualified_members(site,'admitted','INVALID_SITE_ADMISSION')):env.append('SITE_ACCESS')
    # A publicly posted objective practice can make participation feasible
    # without implying the person already cares about this institution.
    if actor['body']['sensor'] >= .05:
        institutional=current_institutional_opportunities(world,actor['id'],location)
        env += [v['operation'] for v in institutional]
        if any(v['operation']=='SIGN_HALL_PETITION' for v in institutional):
            from .historical_collective_formation import projected_petition_opportunity
            opportunity=projected_petition_opportunity(world,actor,location)
            if opportunity: cues.append(opportunity)
    if any(c.get('kind')=='coactor_present' for c in cues):
        env.append('PLEDGE_CARE')
    if (location=='hall' and 'SITE_ACCESS' in env and actor['body']['sensor'] >= .05
            and any(c.get('kind')=='coactor_present' for c in cues)):
        # Own institutional position can make an ordinary contribution
        # possible without a prior project. The material owner still settles
        # actual eligibility, capacity, counterpart and station independently.
        from .institutional_reproduction import _practice_charter
        board=world.get('institutions',{}).get('hall_board',{})
        if (actor['id'] in _qualified_members(board,'members','INVALID_HALL_MEMBERS') and
                _practice_charter(world) is not None):
            env.append('MAKE_SPACE')
    if actor['body']['sensor'] >= .05 and can_make(world,actor['id'],location):
        env.append('MAKE_OBJECT')
    if any(x.get('kind')=='material_object_present' for x in cues):
        env.append('INSPECT')
    # A visible/held source of food is a material possibility; the actor's
    # actual ability and willingness to feed someone else remain separate.
    held=_nonnegative_transfer_amount(
        world.get('holdings',{}).get(actor['id'],{}).get('food',0),
        'INVALID_ACTOR_ACCESS_HELD_FOOD')
    site=world['sites'].get(location,{})
    shared=(site.get('shared_household_food') is True and
            _nonnegative_transfer_amount(site.get('food',0),
              'INVALID_ACTOR_ACCESS_SHARED_FOOD')>=1)
    # An immature actor can encounter its own held food before a meal end
    # is acquired. Reuse the native source qualification and material debit;
    # no stock count, another person's holdings or predicted success enters.
    if actor['role']=='child' and held>=1 and ordinary_actor_visual_access(world,actor,location):
        from .material_provisioning import current_feeding_sources
        if 'GIVER_HELD_FOOD' in current_feeding_sources(world,actor['id'],location,self_meal=True):
            cues.append({'id':'own_food_available:'+actor['id']+':'+str(world['clock']),
                'clock':world['clock'],'kind':'own_food_available','tags':['own_food_available'],
                'location':location,'modality':'practical','source_actor':actor['id'],
                'description':'Own held food is presently available.',
                'not_acquired_meal_purpose_or_success':True})
            env.append('EAT')
    # Personally lived shared-home nourishment can open an optional new
    # self-meal without a formed project. Current feasibility still belongs
    # to the native household/food owner; this cue is a practical opening,
    # not perception of a stock amount or a newly granted right.
    if (actor['role']=='adult' and location=='home' and shared
            and 'SITE_ACCESS' in env and ordinary_actor_visual_access(world,actor,location)):
        from .material_provisioning import current_feeding_sources
        if 'SHARED_SITE_FOOD' in current_feeding_sources(world,actor['id'],location,self_meal=True):
            meal_ref=_recurrent_shared_meal_receipt(actor,location,world['clock'])
            if meal_ref is not None:
                cues.append({'id':'recurrent_shared_meal:'+actor['id']+':'+str(world['clock']),
                    'clock':world['clock'],'kind':'recurrent_shared_meal',
                    'tags':['eat','recurrent_shared_meal'],'location':location,
                    'modality':'practical','source_actor':actor['id'],
                    'prior_meal_episode_ref':meal_ref,
                    'description':'A familiar local self-meal is presently practicable.',
                    'not_acquired_meal_purpose_or_success':True})
                env.append('EAT')
            else:
                from .material_provisioning import present_shared_food_opening_after_allotment
                if present_shared_food_opening_after_allotment(world,actor,location):
                    cues.append({'id':'present_shared_food:'+actor['id']+':'+str(world['clock']),
                        'clock':world['clock'],'kind':'present_shared_food','tags':['eat','present_shared_food'],
                        'location':location,'modality':'practical','source_actor':actor['id'],
                        'description':'A local shared-food meal is presently practicable.',
                        'not_acquired_meal_purpose_or_success':True})
                    env.append('EAT')
    if any(c.get('kind')=='coactor_present' for c in cues) and (
            held>=1 or shared or _nonnegative_transfer_amount(
                site.get('mutual_aid_food',0),'INVALID_ACTOR_ACCESS_COMMONS_FOOD')>=1):
        env.append('FEED')
    if actor['body']['sensor'] >= .05:
        env += [x['operation'] for x in live_food_petition_opportunity(
            world,actor,location)]
    env+=food_power_opportunities(world,actor,location)
    env+=actor_work_opportunities(world,actor,location)
    if work_permission(world,actor['id'],location)==(
            'QUALIFIED_WORK_CONTRACT_ACTIVE'):
        env.append('WORK')
    if any(c.get('kind')=='visitor_vocal_partner' for c in cues):
        env.append('SING')
    env+=['REST','WAIT','ORIENT','SIGNAL']
    # Role-scoped material alternatives: not all objective custody history.
    loan_rows=projected_loan_opportunities(actor,world,AccessibleEncounter(
        actor['id'],world['clock'],location,cues,sorted(set(env)),receipts,counted))
    cues.extend(loan_rows)
    env.extend(c['operation'] for c in loan_rows)
    from .care_institution_entrance import opportunity_rows
    care_entrance=opportunity_rows(world,actor,AccessibleEncounter(actor['id'],world['clock'],location,cues,sorted(set(env)),receipts,counted))
    cues.extend(care_entrance);env.extend(op for c in care_entrance for op in c['operations'])
    # H49 owns title eligibility and personally received terms. Its actor-local
    # projection is a possibility, never consent or a settled transaction.
    title_rows=projected_title_opportunities(actor,world,AccessibleEncounter(
        actor['id'],world['clock'],location,cues,sorted(set(env)),receipts,counted))
    cues.extend(title_rows)
    env.extend(c['operation'] for c in title_rows)
    recovery_rows=projected_recovery_opportunities(actor,world,AccessibleEncounter(
        actor['id'],world['clock'],location,cues,sorted(set(env)),receipts,counted))
    cues.extend(recovery_rows)
    env.extend(c['operation'] for c in recovery_rows)
    from .bodily_vulnerability import support_access
    supports=support_access(world,actor,location,cues)
    cues.extend(supports);receipts.extend(q['id'] for q in supports)
    if supports:env.append('USE_BODILY_SUPPORT')
    # BG21's actual actor-local invitation is a possible entrance before a
    # named motive; neither objective agreement nor a charter grants assent.
    from .ordinary_occasions import OPERATIONS as OC_OPS, ACTIVITIES as OC_ACTS, preproject_occasion_alternatives
    local=AccessibleEncounter(actor['id'],world['clock'],location,cues,sorted(set(env)),receipts,counted)
    env.extend(op for op in sorted(OC_OPS|OC_ACTS|{'INSPECT'})
               if preproject_occasion_alternatives(world,actor,local,op))
    # A personally visible ordinary public sign is an inspection opening
    # before composition, including acquired contrary currents. No words
    # or success are available until the existing actual INSPECT occurs.
    from .world import general_visible_notice_alternatives
    if general_visible_notice_alternatives(world,actor,local):env.append('INSPECT')
    from .earned_household_cash import alternatives as earned_cash_alternatives
    env.extend(q['operation'] for q in earned_cash_alternatives(world,actor,local))
    from .household_reproduction import own_cargo_household_refs,presently_received_household_delivery_refs,own_purchase_affordance
    cargo_refs=own_cargo_household_refs(world,actor,local)
    delivery_refs=presently_received_household_delivery_refs(world,actor,local)
    if cargo_refs:env.append('DELIVER_HOUSEHOLD_FOOD')
    if own_purchase_affordance(world,actor,local):env.append('BUY_HOUSEHOLD_FOOD')
    from .practical_inquiry import public_destination_alternatives
    if public_destination_alternatives(world,actor,local):env.append('MOVE')
    return AccessibleEncounter(actor['id'],world['clock'],location,cues,sorted(set(env)),receipts,counted,
                               cargo_refs,delivery_refs)


def _tokens(cues):
    return set(v.lower() for c in cues for v in (c.get('tags',[])+[c.get('kind','')]))


def _form_in_scope(form,access):
    scope=form.get('scope',{})
    if scope.get('locations') and access.location not in scope['locations']:
        return False
    counterpart=scope.get('counterpart')
    if counterpart and not any(c.get('source_actor')==counterpart for c in access.cues):
        return False
    return True

def _positive_reachability(positive,qualified):
    """Existing positive link closure, with a composition-local adjacency.

    The previous algorithm scanned every edge once per propagation round.
    Only the reachable set is observed by its consumers. Visit each reached
    source once; keep the original qualification and per-question veto.
    No persistent index, new edge, modified relation or new authority.
    """
    adjacency={}
    for link in positive:
        target=link['target']
        if target in qualified:
            adjacency.setdefault(link['source'],set()).add(target)
    def closure(start,blocked=frozenset()):
        reached=(set(start)&qualified)-set(blocked)
        pending=list(reached)
        while pending:
            source=pending.pop()
            for target in adjacency.get(source,()):
                if target not in reached and target not in blocked:
                    reached.add(target)
                    pending.append(target)
        return reached
    return closure


def _same_composition_recruitment(recruit):
    """Reuse only identical closure questions within one immutable read.

    The local table dies with that call; no actor state, event history,
    admission, or persistent index becomes trusted through it. Differing
    blocked sets are distinct. The caller consumes the answers read-only.
    """
    resolved={}
    def read(start,blocked=frozenset()):
        key=(frozenset(start),frozenset(blocked))
        if key not in resolved:
            resolved[key]=recruit(start,blocked)
        return resolved[key]
    return read


def _joint_qualified_recruitment(seed,qualified,positive,negative,project_relations,
                                 dependent=(),available_dependents=None):
    """Shared situated recruitment with independently grounded dependencies.

    Dependency gates are re-evaluated for each local inhibition question.
    The independent pass excludes every dependent form (including from
    inhibited motif sources), so none can manufacture its own prerequisite.
    This is an ephemeral read of the existing psyche, not a new store or
    a winner selection rule. An unavailable dependency is dormant, not a
    historically reached but inhibited current.
    """
    qualified=set(qualified); seed=set(seed); dependent=set(dependent)&qualified
    independent=qualified-dependent
    seed &= independent
    indirect_reached=set()
    independent_closure=_positive_reachability(positive,independent)
    full_closure=_positive_reachability(positive,qualified)

    def expand(start,blocked,allowed,closure):
        reached=closure(start,blocked);routes={}
        for _ in range(len(allowed)+1):
            projected=project_relations(reached,set(blocked)&indirect_reached&allowed)
            proposed=set()
            for route in projected['recruitment_candidates']:
                target=route['target_form']
                if target in allowed and target not in blocked and target not in reached:
                    proposed.add(target);routes.setdefault(target,route)
            following=closure(reached|proposed,blocked)
            if following==reached:return reached,routes
            reached=following
        raise RuntimeError('RELATIONAL_RECRUITMENT_DID_NOT_CONVERGE')

    def allowed_for(support):
        if not dependent:return set()
        return dependent & set(available_dependents(frozenset(support)))

    def question(start,blocked=frozenset()):
        if not dependent:
            reached,routes=expand(start,blocked,qualified,full_closure)
            return reached,routes,set()
        support,_=expand(start,blocked,independent,independent_closure)
        available=allowed_for(support)
        allowed=independent|available
        # Available dependent forms are scoped invitations into the existing
        # relation field. Their own inhibition still prevents direct action.
        reached,routes=expand(start|available,blocked,allowed,
            _positive_reachability(positive,allowed))
        return reached,routes,available

    question=_same_composition_recruitment(question)
    potentially_active,_,_=question(seed)
    indirect_reached.update(potentially_active)
    conservative_veto={link['target'] for link in negative
                       if link['source'] in potentially_active and link['target'] in potentially_active}
    edges={fid:set() for fid in potentially_active}
    incoming={fid:0 for fid in potentially_active}
    for link in negative:
        src=link['source'];dst=link['target']
        if src in edges and dst in edges and dst not in edges[src]:
            edges[src].add(dst);incoming[dst]+=1
    frontier=sorted(fid for fid in edges if incoming[fid]==0)
    order=[]
    while frontier:
        node=frontier.pop(0);order.append(node)
        for target in sorted(edges[node]):
            incoming[target]-=1
            if incoming[target]==0:frontier.append(target)
        frontier.sort()
    vetoed=conservative_veto
    stable=False
    if len(order)==len(edges):
        stratified=set()
        for source in order:
            if source not in stratified:stratified.update(edges[source])
        surviving,_,_=question(seed,stratified)
        surviving_veto={link['target'] for link in negative
                        if link['source'] in surviving and link['target'] in potentially_active}
        if surviving_veto==stratified:vetoed=stratified;stable=True
        elif dependent:
            # Dependency loss can remove an inhibitor even when the explicit
            # negative graph is acyclic. Seek a self-consistent local cut,
            # never a guessed winner. Oscillation retains incumbent caution.
            tried={frozenset(stratified)}
            for _ in range(len(potentially_active)+1):
                key=frozenset(surviving_veto)
                if key in tried:break
                tried.add(key)
                surviving,_,_=question(seed,key)
                revised={link['target'] for link in negative
                         if link['source'] in surviving and link['target'] in potentially_active}
                if revised==key:vetoed=set(key);stable=True;break
                surviving_veto=revised
    actual,routes,available=question(seed,vetoed)
    unavailable=dependent-available
    effective_veto=vetoed-unavailable
    # Link-only comparison must not count an independent motif-derived
    # prerequisite as direct/link-only recruitment of its dependent form.
    direct=set()
    if routes:
        if dependent:
            link_support=independent_closure(seed,vetoed)
            link_available=allowed_for(link_support)
            direct=_positive_reachability(positive,independent|link_available)(seed|link_available,vetoed)
        else:direct=full_closure(seed,vetoed)
    return actual,routes,effective_veto,potentially_active,direct,unavailable,bool(dependent and conservative_veto and not stable)


def compose(constitution,access,limit=50):
    """Three streams: direct cue/ongoing project, acquired associative links, qualified traces.
    Does not select a motive, infer actor memory from objective facts, or claim transfer
    where the encoded form's scope prohibits it.
    """
    if constitution.actor!=access.actor:raise ValueError('ACTOR_IDENTITY_MISMATCH')
    forms=constitution.forms
    historical=pre_cue_pressures(constitution,access)
    cues=_tokens(access.cues)
    active={}; dormant=[]; inhibited=[]; currents=copy(historical['currents']); disagreements=[]
    # A contextual project that is not presently recruited must NOT prime its
    # own cues. Otherwise an unseen future project bootstraps a form into the
    # present, and the form is then misrepresented as the project's cause.
    from .historical_vocal_livelihood import inhabited_vocal_livelihood_context
    seed_projects=eligible_activities(constitution,(),access)
    project_tags=set(v.lower() for p in seed_projects for v in p.get('cue_terms',[]))
    from .historical_formation import historical_form_standing_reader
    historical_source_stands=historical_form_standing_reader(constitution)
    def source_available(f):
        if not historical_source_stands(f):return False
        from .slow_recurrence import symbolic_scope_available
        if not symbolic_scope_available(f,access.location):return False
        from .standing_earned import particular_shortfall_solicited
        if not particular_shortfall_solicited(f,access):return False
        formation=f.get('historical_formation') or {}
        from .historical_formation import compared_affect_reconstitution_available
        if not compared_affect_reconstitution_available(formation,access.location,access.cues):return False
        affect_basis=(f.get('lived_affect') or {}).get('basis',{})
        from .historical_private_self import addressed_self_affect_available
        if not addressed_self_affect_available(f,access):return False
        course_scope=affect_basis.get('own_material_course_scope')
        if course_scope is not None:
            from .prospective_course_statement import material_course_affect_solicited
            if not material_course_affect_solicited(course_scope,access):return False
        from .expectation_afterlife import particular_received_scope
        particular=particular_received_scope(affect_basis)
        if particular is not None:
            from .expectation_afterlife import particular_received_affect_solicited
            if not particular_received_affect_solicited(particular,access.location,access.cues):return False
        ensemble=affect_basis.get('ensemble_affect_scope')
        if ensemble is not None:
            from .expectation_afterlife import ensemble_affect_solicited
            if not ensemble_affect_solicited(ensemble,access.location,access.cues):return False
        plural=(formation.get('aggregate_practice_basis') or {}).get('plural_interval_scope')
        if plural is not None:
            from .expectation_afterlife import ensemble_affect_solicited
            if not ensemble_affect_solicited(plural,access.location,access.cues):return False
        from .historical_received_care_affect import care_affect_available
        if not care_affect_available(f,access):return False
        if (f.get('historical_formation') or {}).get('care_exploration_basis'):
            from .historical_received_care_affect import care_exploration_solicited
            if not care_exploration_solicited(f,access):return False
        if (f.get('historical_formation') or {}).get('plural_care_configuration_basis'):
            from .historical_received_care_affect import plural_care_configuration_solicited
            if not plural_care_configuration_solicited(f,access):return False
        material_affect=affect_basis.get('material_investment_object') or affect_basis.get('material_affect_scope')
        if material_affect is not None and not any(
                c.get('kind')=='material_object_present' and c.get('material_object_ref')==material_affect['material_object_ref']
                for c in access.cues):return False
        changed=formation.get('changed_encounter_basis')
        if changed is not None and not any(c.get('kind')=='material_object_present' and c.get('material_object_ref')==changed['object_ref'] for c in access.cues):return False
        from .historical_relational_formation import relational_basis_available
        if not relational_basis_available(constitution,access,formation.get('witnessed_relational_basis')):return False
        from .historical_collective_formation import collective_basis_available
        if not collective_basis_available(constitution,access,formation.get('collective_opening_basis')):return False
        from .historical_recovery_formation import recovery_basis_available
        if not recovery_basis_available(constitution,access,formation.get('resumed_care_basis')):return False
        from .historical_witnessed_autonomy import autonomy_basis_available
        if not autonomy_basis_available(constitution,access,formation.get('witnessed_autonomy_basis')):return False
        from .historical_cross_setting import cross_setting_basis_available
        if not cross_setting_basis_available(constitution,access,formation.get('cross_setting_concern_basis')):return False
        from .historical_work_care import work_care_available
        if not work_care_available(constitution,access,formation.get('work_care_basis')):return False
        basis=formation.get('symbolic_means_basis')
        return basis is None or symbolic_basis_available(constitution,access,basis)
    # Same immutable materialized constitution/access for this entire composition.
    # Qualify each form once; this set is not retained across occasions.
    qualified=set()
    for fid,f in forms.items():
        if not source_available(f):
            dormant.append(fid);continue
        if f.get('lifecycle') in ('ENDED','DORMANT'):
            dormant.append(fid);continue
        if f.get('body_min',0)>constitution.body['motor']:inhibited.append(fid);continue
        if not _form_in_scope(f,access):
            dormant.append(fid);continue
        qualified.add(fid)
        match=set(str(x).lower() for x in f.get('cues',[]))
        # A source-qualified work/care organization recruits from the actual
        # particular social field, before lexical cue matching. The source
        # check above already requires independently accessible co-presence.
        work_care=(f.get('historical_formation') or {}).get('work_care_basis')
        from .historical_formation import inhabited_aggregate_context
        from .household_reproduction import household_affect_solicited
        household=(f.get('lived_affect') or {}).get('basis',{}).get('own_household_cargo_course')
        # Typed household valuation must not be directly seeded by another
        # association's delivery word. Other qualified associative routes
        # below remain intact; this is not a global suppression of affect.
        # A valuation of the actual parent/descendant object history can
        # be solicited by the particular receiving thing, not a generic tag.
        # source_available already checked its actual presence and ancestry;
        # normal scope, inhibition and associative processing still apply.
        val=(f.get('lived_affect') or {}).get('basis',{})
        scope=val.get('material_affect_scope')
        particular_cross_object=(val.get('source_kind')=='PRIVATE_COMPARISON'
            and isinstance(scope,dict) and isinstance(scope.get('cross_object_ancestry'),dict))
        from .historical_private_self import self_affect_solicited,remembered_addressed_affect_solicited
        self_affect=(f.get('lived_affect') or {}).get('basis',{}).get('self_affect_scope')
        addressed_self=(f.get('lived_affect') or {}).get('basis',{}).get('source_kind')=='ADDRESSED_SELF_ENCOUNTER'
        remembered=val.get('remembered_addressed_affect_scope')
        from .expectation_afterlife import particular_received_scope
        particular_received=particular_received_scope(val) is not None
        direct=(True if val.get('source_kind') in ('RECEIVED_PARTICULAR_CARE','RECONSTITUTED_PARTICULAR_CARE','PARTICULAR_CALL_NONRESPONSE_AFFECT','PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT','OWN_PARTICULAR_CARE_RESPONSE') or particular_received or val.get('ensemble_affect_scope') is not None
                else remembered_addressed_affect_solicited(f,access) if remembered is not None
                else True if addressed_self else self_affect_solicited(f,access,historical['currents']) if self_affect is not None
                else household_affect_solicited(f,access) if household is not None
                else particular_cross_object or bool(match & (cues|project_tags) or f.get('always_recruitable')))
        # A practice-bound valuation is seeded only with its actual distinct
        # practice, never by a generic received word or its own project tags.
        if val.get('particular_practice_scope') is not None:continue
        if (f.get('historical_formation') or {}).get('symbolic_recognition_basis'):
            from .slow_recurrence import symbolic_recognition_solicited
            direct=symbolic_recognition_solicited(f,access)
        if (f.get('historical_formation') or {}).get('work_care_obstruction_basis'):
            from .historical_work_care import work_care_obstruction_solicited
            direct=work_care_obstruction_solicited(f,access)
        if (f.get('historical_formation') or {}).get('care_exploration_basis'):
            from .historical_received_care_affect import care_exploration_solicited
            direct=care_exploration_solicited(f,access)
        if (f.get('historical_formation') or {}).get('plural_care_configuration_basis'):
            from .historical_received_care_affect import plural_care_configuration_solicited
            direct=plural_care_configuration_solicited(f,access)
        # Re-recruit the qualified particular feeding undertaking through
        # actual recipient presence, not the expired originating sign.
        port=((f.get('historical_formation') or {}).get('exercised_affect_use') or {}).get('cross_setting_exercised_symbolic_affect') or {}
        particular_portable_care=(port.get('receiving_operation')=='FEED' and port.get('receiving_location')==access.location
            and isinstance(port.get('receiving_counterpart'),str)
            and any(q.get('kind')=='coactor_present' and q.get('source_actor')==port['receiving_counterpart'] for q in access.cues))
        if work_care or direct or particular_portable_care or inhabited_aggregate_context(f,access) or inhabited_vocal_livelihood_context(f,access):
            active[fid]=copy(f)
    # Both historical valuation origins enter one dependency closure. Neither
    # can supply its own independently acquired practice through that closure.
    from .expectation_afterlife import practice_affect_scope_available
    practice_bound={fid:forms[fid]['lived_affect']['basis'] for fid in qualified
        if any(key in (forms[fid].get('lived_affect') or {}).get('basis',{})
               for key in ('mediated_practice_scope','particular_practice_scope'))}
    def available_dependents(support):
        courses=eligible_activities(constitution,support,access)
        return {fid for fid,basis in practice_bound.items()
                if practice_affect_scope_available(basis,access.location,courses,support,forms)}
    seed=set(active)
    valid_links=[link for link in situated_relation_links(constitution.links,access.location)
        if link.get('source') in forms and link.get('target') in forms
        and (not link.get('contexts') or access.location in link['contexts'])]
    partitions=quarantine_pairs(valid_links,access.location)
    positive=[link for link in valid_links if link.get('relation') in
              ('RECRUITS','SUPPORTS','ACTIVATES','REINFORCES')
              and (link['source'],link['target']) not in partitions]
    negative=[link for link in valid_links if link.get('relation') in
              ('INHIBITS','SUPPRESSES')]

    def project_relations(reached,blocked):
        return derive_relational_metabolism(constitution,access,
            {fid:forms[fid] for fid in sorted(reached)},blocked)
    actual,motif_routes,vetoed,potentially_active,direct_link_closure,unavailable,unresolved=(
        _joint_qualified_recruitment(seed,qualified,positive,negative,
            project_relations,practice_bound,available_dependents))
    dormant.extend(sorted(unavailable))
    inhibited.extend(sorted(vetoed))
    active={fid:copy(forms[fid]) for fid in sorted(actual)}
    relational=derive_relational_metabolism(constitution,access,active,vetoed & potentially_active)
    if unresolved:
        currents.append({'kind':'UNRESOLVED_DEPENDENT_INHIBITION',
            'potential_form_refs':sorted(potentially_active),
            'unavailable_dependent_refs':sorted(unavailable),
            'conservative_veto_refs':sorted(vetoed),
            'not_a_unique_psychological_resolution':True,
            'not_actor_conscious_reason':True,'grade':GRADE})
    for fid in sorted(set(active)|(vetoed & potentially_active)):
        f=forms[fid]
        if (aff:=f.get('lived_affect')) is not None:
            currents.append({'kind':'LIVED_AFFECT_CURRENT','ref':fid,'depth':aff['depth'],
                'orientation':aff['course_orientation'],'directly_recruited':fid in active,
                'object_affect_ref':aff['basis'].get('object_affect_ref'),
                'relation_object':copy(aff['basis'].get('relation_object')),
                **({'particular_practice_scope':copy(aff['basis']['particular_practice_scope'])}
                   if 'particular_practice_scope' in aff['basis'] else {}),
                **({'affective_motif_object':copy(aff['basis']['affective_motif_object'])}
                   if 'affective_motif_object' in aff['basis'] else {}),
                **({'affective_motif_objects':copy(aff['basis']['affective_motif_objects'])}
                   if 'affective_motif_objects' in aff['basis'] else {}),
                **({'material_investment_object':copy(aff['basis']['material_investment_object'])}
                   if 'material_investment_object' in aff['basis'] else {}),
                **({'material_investment_objects':copy(aff['basis']['material_investment_objects'])}
                   if 'material_investment_objects' in aff['basis'] else {}),
                **({'material_affect_scope':copy(aff['basis']['material_affect_scope'])}
                   if 'material_affect_scope' in aff['basis'] else {}),
                **({'operative_self_object':copy(aff['basis']['operative_self_object'])}
                   if 'operative_self_object' in aff['basis'] else {}),
                **({'remembered_addressed_affect_scope':copy(aff['basis']['remembered_addressed_affect_scope'])}
                   if 'remembered_addressed_affect_scope' in aff['basis'] else {}),
                **({'addressed_self_affect_scope':copy(aff['basis']['addressed_self_affect_scope'])}
                   if 'addressed_self_affect_scope' in aff['basis'] else {}),
                **({'mediated_practice_scope':copy(aff['basis']['mediated_practice_scope'])}
                   if 'mediated_practice_scope' in aff['basis'] else {}),
                **({'own_material_course_scope':copy(aff['basis']['own_material_course_scope'])}
                   if 'own_material_course_scope' in aff['basis'] else {}),
                **({'ensemble_affect_scope':copy(aff['basis']['ensemble_affect_scope'])}
                   if 'ensemble_affect_scope' in aff['basis'] else {}),
                **({'particular_received_comparison_scope':copy(aff['basis']['particular_received_comparison_scope'])}
                   if 'particular_received_comparison_scope' in aff['basis'] else {}),
                **({'particular_received_sign_scope':copy(aff['basis']['particular_received_sign_scope'])}
                   if 'particular_received_sign_scope' in aff['basis'] else {}),
                **({'self_affect_scope':copy(aff['basis']['self_affect_scope'])}
                   if 'self_affect_scope' in aff['basis'] else {}),
                'not_public_self_knowledge':True,'grade':GRADE})
    from .historical_formation import inhabited_aggregate_context
    for fid,f in active.items():
        if inhabited_aggregate_context(f,access):
            currents.append({'kind':'HISTORICALLY_INHABITED_ORDINARY_CONTEXT','ref':fid,
                'aggregate_practice_basis_ref':f['historical_formation']['aggregate_practice_basis']['id'],
                'no_present_repetition_of_origin_sign_required':True,'not_actor_conscious_reason':True,'grade':GRADE})
        if inhabited_vocal_livelihood_context(f,access):
            currents.append({'kind':'HISTORICALLY_INHABITED_VOCAL_LIVELIHOOD_CONTEXT','ref':fid,
                'basis_ref':f['historical_formation']['vocal_livelihood_source_ref'],
                'not_automatic_choice_or_permission':True,'grade':GRADE})
        if (basis:=(f.get('historical_formation') or {}).get('work_care_basis')):
            currents.append({'kind':'HISTORICALLY_RECRUITED_WORK_CARE_CONCERN',
                'ref':fid,'basis_ref':basis['id'],'not_actor_conscious_intent':True,
                'presemantic_particular_social_field':True,'grade':GRADE})
    partition_refs=[]
    for link in valid_links:
        if link.get('relation')=='QUARANTINES_FROM' and link['source'] in active:
            from .relational_metabolism import link_ref
            lid=link_ref(link);partition_refs.append(lid)
            currents.append({'kind':'CONTEXTUAL_ASSOCIATIVE_PARTITION','relation_ref':lid,
                'source_form_ref':link['source'],'target_form_ref':link['target'],
                'target_independently_recruited':link['target'] in active,
                'not_erasure_of_target_or_global_inhibition':True,'grade':GRADE})
    # This is the same link-only comparison for every motif route.
    # Do not conflate direct/linked recruitment with motif recruitment.
    for fid,route in sorted(motif_routes.items()):
        if fid in active and fid not in direct_link_closure:
            currents.append({'kind':'HISTORICALLY_RECRUITED_VIA_MOTIF',
                'ref':fid,'motif_ref':route['motif_ref'],
                'qualified_source_forms':route['source_form_refs'],
                'had_inhibited_source':bool(route['suppressed_source_refs']),
                **({'coenactment_association_basis_ref':route['coenactment_association_basis_ref']}
                   if 'coenactment_association_basis_ref' in route else {}),
                'not_actor_conscious_retrieval':True})
    # History-made links to activities can recruit an ongoing project under
    # a new cue. Its object/motive remains separate from its possible means.
    projects=eligible_activities(constitution,active.keys(),access)
    # Trace reads are only admitted trace references, not recovered episodic memory.
    traces=[t for t in constitution.traces if set(t.get('cue_terms',[]))&(cues|project_tags)]
    for t in traces[:limit]:currents.append({'kind':'NONDECLARATIVE_TRACE','ref':t['id'],'manifestation':t.get('manifestation','uninterpreted')})
    # An earlier experienced possibility may become situatedly relevant again,
    # without instantly becoming a project, desired end, or self-narrative.
    # We read bounded historical descendants of actual actor-received cues.
    candidate_history_refs=set()
    from .prospective_horizon import received_end_source_standing
    for end in constitution.possible_ends[-128:]:
        if end.get('status')!='POSSIBLE_NOT_ACQUIRED_MOTIVE':
            continue
        if not received_end_source_standing(constitution,end):continue
        qualified={str(x).lower() for x in end.get('cue_terms',[])}
        if qualified and qualified & cues:
            candidate_history_refs.add(end['id'])
            currents.append({
                'kind':'HISTORICALLY_NOTICED_POSSIBLE_END',
                'ref':end['id'],
                'possible_object_for_analytic_construction':end['possible_object'],
                'actual_origin_event':end['origin_event'],
                'not_automatically_an_active_motive':True,
                'not_necessarily_actor_self_articulated':True})
    # Seeking, avoiding, staying or leaving can change what evidence was
    # available later. Historical path receipts are NOT observations of
    # counterfactual encounters or proof of a learned causal theory.
    # A stable person or object co-presence is not a reencounter with the
    # earlier *signal*.  Cues made by the read model from current spatial
    # adjacency, posted notice shells or objective object visibility must
    # not be mistaken for newly received event signs after an unobserved
    # interval.  The genuinely current sensory world cue has already passed
    # actor_access's clock, place, private-owner and bodily threshold checks.
    current_event_signs=_tokens([sign for sign in access.cues
        if sign.get('kind') not in (
            'coactor_present','material_object_present',
            'public_notice_visible')])
    for previous in constitution.evidence_paths[-64:]:
        prior_tags={str(x).lower()
                    for x in previous.get('received_cue_tags',[])}
        if prior_tags and prior_tags & current_event_signs:
            candidate_history_refs.add(previous['experience_ref'])
            currents.append({
                'kind':'HISTORICAL_SIGNAL_PATH_REENCOUNTERED',
                'ref':previous['experience_ref'],
                'old_operation':previous.get('own_action'),
                'old_selected_project_refs':copy(previous.get(
                    'selected_project_refs',[])),
                'not_imputed_counterfactual':True,
                'no_automatic_belief_update':True})
    for field in constitution.relations:
        if 'REPEATED_JOINT_ACT_OBSERVED' in field.get('observed_patterns',[]):
            counterpart=[x for x in field['participants'] if x!=constitution.actor]
            if any(c.get('source_actor') in counterpart for c in access.cues):
                currents.append({'kind':'WORLD_RELATIONAL_FIELD_OBSERVATION', 'ref':field['id'],
                                 'objective_pattern':'REPEATED_JOINT_ACT_OBSERVED',
                                 'joint_capability_unproved':True,
                                 'not_personal_investment':True})
    for p in projects:
        if p.get('status','active')=='active':currents.append({'kind':'ONGOING_ACTIVITY','ref':p['id'],'object':p['object'],'motive':p.get('motive','UNSPECIFIED_ACQUIRED_MOTIVE'),
            'priority':p.get('priority',.5),'recruitment_basis':p.get('recruitment_basis',[]),
            'means':copy(p.get('means',[])),
            'latest_lived_attempt':copy(p.get('latest_lived_attempt'))})
    for fid,f in active.items():
        currents.append({'kind':f['kind'],'ref':fid,'object':f.get('object'),'actor_access':f.get('access','tacit')})
    for a in constitution.links:
        if a['relation']=='COMPETES' and a['source'] in active and a['target'] in active:
            disagreements.append({'a':a['source'],'b':a['target'],'reason':'ADMITTED_COMPETITION'})
    actions={}
    for fid,f in active.items():
        # Repeated syntax in one form is not independent acquired pressure.
        # Distinct forms still contribute separately, in their original order.
        for a in dict.fromkeys(f.get('enables',[])):
            # This acquired alternative is a possible orientation to relief,
            # not a standing grant from a worker's fund. Retain the form when
            # the world withdraws the opportunity; do not mint a draw option.
            if (a==LABOR_DRAW and (f.get('historical_formation') or {}).get('work_care_basis',{}).get('relief_source')
                    and a not in access.affordances):continue
            status,why=eligible(constitution.body,a)
            if status:
                q=actions.setdefault(a,{'action':a,'score':.1,'basis':[],'opportunity':'ACQUIRED'})
                q['score']+=.24*f.get('strength',.5);q['basis'].append(fid)
    for p in projects:
        if p.get('status','active')!='active':continue
        for a in p.get('means',[]):
            status,why=eligible(constitution.body,a)
            if status:
                q=actions.setdefault(a,{'action':a,'score':.1,'basis':[],'opportunity':'PROJECT'})
                # A richer description of one purpose must not cast more
                # votes for the same physical operation. Project availability
                # uses a MAX ceiling, not the sum of every candidate motive.
                q['project_pressure_ceiling']=max(
                    q.get('project_pressure_ceiling',0),.4*p.get('priority',.5))
                q['basis'].append('project:'+p['id'])
                # Multiple projects may afford this *same* bodily action.
                # Their presence is candidate opportunity, NOT a claim that
                # all those purposes were selected in the impending attempt.
                q.setdefault('practical_objects',[]).append(p['object'])
                q.setdefault('motive_hypotheses',[]).append(p.get('motive','UNKNOWN'))
                q.setdefault('project_courses',[]).append({
                    'project_id':p['id'],
                    'object':p['object'],
                    'motive_hypothesis':p.get('motive','UNKNOWN'),
                    'priority':p.get('priority',.5),
                    'recruitment_basis':copy(p.get('recruitment_basis',[])),
                    'course_grade':'AVAILABLE_PURPOSE_NOT_SELECTED_INTENT'})
                q['pooled_basis_is_not_actor_selected_purpose']=True
    for q in actions.values():
        if 'project_pressure_ceiling' in q:
            q['score']+=q['project_pressure_ceiling']
            q['score_aggregation']='MAX_AVAILABLE_PROJECT_PRESSURE_NOT_SUM_OF_MOTIVES'
    # Actual prior exercise may make an operation available on a later
    # occasion without attributing the actor's motive, independent mastery,
    # a new world right, or the earlier coactor's future willingness.
    exercised=situated_exercised_repertoire(constitution,access)
    for candidate in exercised['offered']:
        action=candidate['action']
        entry=actions.setdefault(action,{
            'action':action,'score':candidate['score'],'basis':[],
            'opportunity':candidate['opportunity']})
        entry['basis']+=['exercise:'+r for r in candidate['basis']]
        if candidate.get('source_aggregate_refs'):
            entry.setdefault('practical_aggregate_sources',[]).extend(
                candidate['source_aggregate_refs'])
        entry.setdefault('practical_exercise_sources',[]).extend(
            candidate['source_event_refs'])
        entry.setdefault('historical_support_statuses',[]).extend(
            candidate['historical_support_statuses'])
        entry['score']=max(entry['score'],candidate['score'])
    historical_care=recruit_co_regulation(constitution,access)
    for offered in historical_care['offered']:
        entry=actions.setdefault('SIGNAL',{
            'action':'SIGNAL','score':.06,'basis':[],
            'opportunity':'HISTORICALLY_ACQUIRED_RELATIONAL_SIGNAL'})
        entry['score']=max(entry['score'],offered['score'])
        entry['basis'].append('co_regulation:'+offered['orientation_ref'])
    currents.extend({
        'kind':'HISTORICAL_CO_REGULATION_EXPECTATION_CONTRADICTED',
        'orientation_ref':r['orientation_ref'],
        'caregiver_ref':r['previous_caregiver_ref'],
        'prior_care_history_retained':True,
        'caregiver_intention_not_proved':True,'grade':r['grade']}
        for r in historical_care.get('suspended_after_contradiction',[]))
    currents.extend({
        'kind':'ACQUIRED_CO_REGULATION_MAY_RECRUIT_SIGNAL',
        'orientation_ref':r['orientation_ref'],
        'counterpart_ref':r['caregiver_ref'],
        'other_response_remains_independent':True,
        'not_a_conscious_self_report':True,
        'grade':r['grade']} for r in historical_care['offered'])
    food_collective=offered_food_petition(constitution,access)
    if food_collective is not None:
        fop=food_collective['action']
        q=actions.setdefault(fop,{
            'action':fop,'score':food_collective['score'],
            'basis':[],'opportunity':'LIVED_MATERIAL_REPRODUCTION_PUBLIC_PROCEDURE'})
        q['score']=max(q['score'],food_collective['score'])
        q['basis']+=food_collective['basis']
        q['food_collective_ground']=copy(food_collective)
        currents.append({
            'kind':'MATERIAL_REPRODUCTION_MEETS_COLLECTIVE_PROCEDURE',
            'source_notice_ref':food_collective['source_notice_exposure_ref'],
            'lived_care_refs':food_collective['lived_care_refs'],
            'obstruction_refs':food_collective['attempted_obstruction_refs'],
            'not_automatic_ideological_identification':True,
            'grade':GRADE})
    # Controlling a store and building an alternative are real world
    # affordances, not preassigned personality motives. The counter-source
    # can be recruited only when this particular actor actually attempted
    # care and encountered a nonperformance at this site.
    for action in (INSTALL,MAINTAIN,SANCTION,COMMONS,OFFER,ACCEPT):
        if action not in access.affordances or not eligible(
                constitution.body,action)[0]:
            continue
        entry=actions.setdefault(action,{
            'action':action,'score':.12,'basis':[],
            'opportunity':'SITUATED_MATERIAL_FOOD_POWER'})
        entry['basis'].append('actual_material_ability:'+action)
        if action==COMMONS:
            denied=[x for x in constitution.material_dependency_encounters
                    if x.get('own_operation_attempted')=='FEED'
                    and x.get('location')==access.location
                    and type(x.get('clock')) is int
                    and x['clock']<=constitution.clock]
            if denied:
                entry['material_counterpower_ground']={
                    'personally_sensed_incomplete_feeding_ref':
                        denied[-1]['id'],
                    'alternative_requires_own_food_not_ideology':True}
                currents.append({
                    'kind':'BLOCKED_REPRODUCTION_MAY_RECRUIT_MATERIAL_ALTERNATIVE',
                    'historical_attempt_ref':denied[-1]['id'],
                    'not_a_conscious_class_analysis':True,'grade':GRADE})
    # Accepted employment can make paid production practical. A separate
    # actually experienced failed work attempt may recruit available real
    # worker relief, without granting causal knowledge of employer intent.
    for action in ('WORK',LABOR_ACCEPT,LABOR_SUSPEND,
                   LABOR_RESIGN,LABOR_FUND,LABOR_DRAW):
        if action not in access.affordances or not eligible(
                constitution.body,action)[0]:
            continue
        entry=actions.setdefault(action,{
            'action':action,'score':.14,'basis':[],
            'opportunity':'SOURCEFREE_SITUATED_WAGE_RELATION'})
        entry['basis'].append('wage_world_opportunity:'+action)
        if action==LABOR_DRAW:
            interrupted=[x for x in constitution.labor_dependency_encounters
                if x.get('own_attempted_work')=='WORK'
                and x.get('location')==access.location
                and type(x.get('clock')) is int
                and x['clock']<=constitution.clock]
            if interrupted:
                entry['labor_relief_ground']={
                    'personal_failed_work_ref':interrupted[-1]['id'],
                    'sourcefree_fund_not_actor_ideology':True}
                currents.append({
                    'kind':'HISTORICAL_WAGE_OBSTRUCTION_AND_FUNDED_RELIEF',
                    'experienced_work_ref':interrupted[-1]['id'],
                    'employer_motive_unknown':True,'grade':GRADE})
    def statement_desk_alternatives(constitution,access):
        if not any(c.get("kind")=="public_notice_visible" and
                   c.get("prospective_course_statement_desk") is True for c in access.cues):
            return []
        from .prospective_course_statement import statement_desk_alternatives as alternatives
        return alternatives(constitution,access)
    if statement_desk_alternatives(constitution,access):
        entry=actions.setdefault('INSPECT',{'action':'INSPECT','score':.045,'basis':[],
            'opportunity':'PRESENT_COURSE_STATEMENT_DESK_NOT_PRIVATE_CONTENT'})
        entry['basis'].append('PRESENT_COURSE_STATEMENT_DESK')
    inquiry=offer_actor_inquiry(constitution,access)
    for candidate in inquiry['offered']:
        action=candidate['action']
        entry=actions.setdefault(action,{
            'action':action,'score':candidate['score'],'basis':[],
            'opportunity':'ACTOR_HISTORICAL_EVIDENCE_SEEKING'})
        entry['score']=max(entry['score'],candidate['score'])
        entry['basis']+=candidate['basis']
        entry.setdefault('candidate_notice_refs',[]).extend(
            candidate['candidate_notice_refs'])
        entry.setdefault('candidate_notice_grounds',{}).update({
            ref:candidate.get('source_grounds_status',
                'HISTORICALLY_FRUSTRATED_EVIDENCE_SEEKING')
            for ref in candidate['candidate_notice_refs']})
    material=material_opportunity_from_history(constitution,access)
    for candidate in material['offers']:
        op=candidate['action']
        entry=actions.setdefault(op,{
            'action':op,'score':candidate['score'],'basis':[],
            'opportunity':'HISTORICALLY_PROPOSED_MATERIAL_COMPOSITION'})
        entry['score']=max(entry['score'],candidate['score'])
        entry['basis']+=candidate['basis']
    if 'INSPECT' in access.affordances:
        ok,_=eligible(constitution.body,'INSPECT')
        if ok:
            actions.setdefault('INSPECT',{
                'action':'INSPECT','score':.078 if any(q.get('kind')=='material_object_present' for q in access.cues) else .045,
                'basis':['CURRENT_MATERIAL_OBJECT_VISIBLE' if any(q.get('kind')=='material_object_present' for q in access.cues)
                         else 'CURRENT_PUBLIC_NOTICE_VISIBLE' if any(q.get('kind')=='public_notice_visible' for q in access.cues)
                         else 'CURRENT_ACTOR_ACCESSIBLE_INSPECTION'],
                'opportunity':'MATERIAL_OBJECT_CAN_BE_INSPECTED_NOT_A_GOAL' if any(q.get('kind')=='material_object_present' for q in access.cues)
                              else 'ACTUAL_INSPECTION_OPENING_NOT_A_GOAL'})
    invested=invested_material_action_options(constitution,access)
    currents+=invested['recruitment']['currents']
    for candidate in invested['proposals']:
        op=candidate['action']
        entry=actions.setdefault(op,{
            'action':op,'score':candidate['score'],'basis':[],
            'opportunity':'HISTORICALLY_INVESTED_VISIBLE_OBJECT'})
        entry['basis']+=candidate['basis']
        entry['score']=max(entry['score'],candidate['score'])
        entry.setdefault('object_specific_pressures',[]).append({
            'material_object_ref':candidate['object_ref'],
            'unresolved_conflict':candidate['unresolved_conflict'],
            'actor_meaning_not_world_ownership':True})
    # Developmentally rudimentary orienting and self-preserving actions remain possible
    # even with no acquired conceptual operations.
    for a in ('WAIT','REST','ORIENT','SIGNAL'):
        status,why=eligible(constitution.body,a)
        if status:actions.setdefault(a,{'action':a,'score':.06,'basis':['organism'],'opportunity':'ORGANISM'})
    # Present native food and bodily eligibility permit a first optional
    # self-meal. A motive, project or acquired routine does not precede it.
    if (constitution.role=='child' and 'EAT' in access.affordances
            and eligible(constitution.body,'EAT')[0]
            and any(c.get('kind')=='own_food_available' for c in access.cues)):
        actions.setdefault('EAT',{'action':'EAT','score':.045,
            'basis':['PRESENT_OWN_HELD_FOOD'],
            'opportunity':'EXPLORATORY_SELF_MEAL_NOT_ACQUIRED_PURPOSE'})
    if (constitution.role=='adult' and 'EAT' in access.affordances
            and eligible(constitution.body,'EAT')[0]
            and any(c.get('kind')=='recurrent_shared_meal' for c in access.cues)):
        actions.setdefault('EAT',{'action':'EAT','score':.045,
            'basis':['PERSONALLY_LIVED_SHARED_SELF_MEAL'],
            'opportunity':'RECURRENT_SELF_MEAL_NOT_ACQUIRED_PURPOSE'})
    if (constitution.role=='adult' and 'EAT' in access.affordances
            and eligible(constitution.body,'EAT')[0]
            and any(c.get('kind')=='present_shared_food' for c in access.cues)):
        actions.setdefault('EAT',{'action':'EAT','score':.045,
            'basis':['PRESENT_QUALIFIED_SHARED_FOOD'],
            'opportunity':'EXPLORATORY_SELF_MEAL_NOT_ACQUIRED_PURPOSE'})
    # An immature organism need not already possess an exercised power
    # to try moving its body. A first, unpurposed, physically eligible
    # exploration is an occasion for actual exercise, not installed skill.
    if (constitution.role=='child' and 'SITE_ACCESS' in access.affordances
            and not any(set(f.get('enables',[])) & {'PRACTICE','SING'}
                        for f in constitution.forms.values())
            and not any(x.get('operation') in ('PRACTICE','SING')
                        and x.get('attempt_status_analyst_receipt')=='PERFORMED'
                        for x in constitution.power_exercises)
            and eligible(constitution.body,'PRACTICE')[0]):
        actions.setdefault('PRACTICE',{'action':'PRACTICE','score':.025,
            'basis':['BODILY_EXPLORATION_POSSIBLE_WITHOUT_PRIOR_PRACTICE'],
            'opportunity':'FIRST_EXERCISE_NOT_ACQUIRED_PURPOSE'})
    # Declining semantic acquisition must not extinguish the immature
    # organism's opportunity to explore its own body. An earlier genuinely
    # selected local exercise, present site access and body eligibility can
    # leave a further unpurposed act possible. Acquired opposition still
    # passes through the same downstream psychodynamics before selection.
    if (constitution.role=='child'
            and 'SITE_ACCESS' in access.affordances and eligible(constitution.body,'PRACTICE')[0]):
        from .mediated_efficacy import prior_unpurposed_bodily_exploration
        view={**vars(constitution),'id':constitution.actor}
        earlier=prior_unpurposed_bodily_exploration(view,access.location,access.world_clock)
        if earlier:
            # An independent exercised-power warrant may already have opened
            # this operation. Conserve it and attach the more particular
            # elected, project-free ancestry without summing pressure.
            entry=actions.setdefault('PRACTICE',{'action':'PRACTICE','score':.025,
                'basis':[],'opportunity':'RENEWED_EXPLORATION_NOT_ACQUIRED_PURPOSE'})
            entry['basis'].append('ACTUALLY_EXERCISED_PREPROJECT_BODY')
            entry['prior_exploration_receipt']=earlier
            candidate_history_refs.update(earlier[k] for k in ('exercise_ref','episode_ref','event_ref','experience_ref'))
    # A personally accessible contribution can open a distinct exploratory
    # course even after other forms/powers have developed. In particular,
    # earlier vocal exercise must not exhaust bodily exploration. This is a
    # situated possibility, not an institutional grant, acquired project,
    # comprehension of a charter, or prediction of actual settlement.
    opening_signs=[c['id'] for c in access.cues
        if c.get('kind')=='performed_make_space'
        and c.get('actor_accessible_target_ref')==constitution.actor
        and c.get('source_actor') not in (None,constitution.actor)
        and 'institutional_practice_opening' in c.get('tags',[])]
    if (opening_signs and 'SITE_ACCESS' in access.affordances
            and eligible(constitution.body,'PRACTICE')[0]):
        entry=actions.setdefault('PRACTICE',{'action':'PRACTICE','score':.035,
            'basis':[],'opportunity':'PERSONALLY_ACCESSIBLE_PRACTICE_OPENING'})
        entry['basis'].append('PARTICULAR_OTHER_CONTRIBUTION_TO_PRACTICE')
        entry['practice_opening_sign_refs']=opening_signs
    if 'MAKE_SPACE' in access.affordances and eligible(constitution.body,'MAKE_SPACE')[0]:
        entry=actions.setdefault('MAKE_SPACE',{'action':'MAKE_SPACE','score':.035,
            'basis':[],'opportunity':'SITUATED_INSTITUTIONAL_CONTRIBUTION'})
        entry['basis'].append('OWN_INSTITUTIONAL_POSITION_POSSIBLE_CONTRIBUTION')
    if 'PLEDGE_CARE' in access.affordances:
        status,why=eligible(constitution.body,'PLEDGE_CARE')
        if status:
            actions.setdefault('PLEDGE_CARE',{
                'action':'PLEDGE_CARE','score':.045,
                'basis':['ACTUAL_CO_PRESENT_POSSIBLE_ADDRESSEE'],
                'opportunity':'PROMISE_CAN_BE_MADE_NOT_FUTURE_FULFILLED'})
    if 'SING' in access.affordances and eligible(constitution.body,'SING')[0]:
        actions.setdefault('SING',{'action':'SING','score':.055,
            'basis':['SITUATED_VOCAL_PRACTICE_OPPORTUNITY'],
            'opportunity':'INVITATION_NOT_ASSURED_RESPONSE'})
    if 'SIGN_HALL_PETITION' in access.affordances:
        status,why=eligible(constitution.body,'SIGN_HALL_PETITION')
        if status:
            actions.setdefault('SIGN_HALL_PETITION',{
                'action':'SIGN_HALL_PETITION','score':.055,
                'basis':['WORLD_PUBLISHED_INSTITUTIONAL_PROCEDURE'],
                'opportunity':'PUBLIC_RIGHT_NOT_PREASSIGNED_SOLIDARITY'})
    if current_addressed_food_offers(access) and eligible(constitution.body,'REFUSE')[0]:
        actions.setdefault('REFUSE',{'action':'REFUSE','score':.055,
            'basis':['CURRENT_ACTOR_ACCESSIBLE_MATERIAL_OFFER'],
            'opportunity':'PARTICULAR_OFFER_MAY_BE_REFUSED_NOT_REQUIRED'})
    if eligible(constitution.body,'MOVE')[0] and familiar_destination_rows(constitution,access):
        actions.setdefault('MOVE',{'action':'MOVE','score':.045,
            'basis':['ACTOR_LIVED_FAMILIAR_DESTINATION'],
            'opportunity':'POSSIBLE_RETURN_NOT_CURRENT_PERMISSION'})
    if eligible(constitution.body,'MOVE')[0] and fictional_adult_destination_rows(constitution,access):
        actions.setdefault('MOVE',{'action':'MOVE','score':.045,'basis':[],
            'opportunity':'FICTIONAL_ANTECEDENT_PLACE_NOT_CURRENT_PERMISSION'})
        actions['MOVE']['basis'].append('ACTOR_CONSTRUCTED_AGGREGATE_PLACE_HISTORY')
    if eligible(constitution.body,'MOVE')[0] and 'MOVE' in access.affordances:
        actions.setdefault('MOVE',{'action':'MOVE','score':.045,'basis':[],
            'opportunity':'PUBLICLY_NAMED_DESTINATION_NOT_CURRENT_PERMISSION'})
        actions['MOVE']['basis'].append('ACTOR_PERSONALLY_INSPECTED_PUBLIC_DESTINATION')
    # A retained actual own purchase can open delivery without a named
    # household undertaking. Enter BEFORE enact_currents; never restore a
    # suspended action at the practical-binding stage. The household owner
    # requalifies exact cargo, receipt, location and body before selection.
    if (constitution.role=='adult' and 'DELIVER_HOUSEHOLD_FOOD' in access.affordances
            and eligible(constitution.body,'DELIVER_HOUSEHOLD_FOOD')[0]):
        entry=actions.setdefault('DELIVER_HOUSEHOLD_FOOD',{
            'action':'DELIVER_HOUSEHOLD_FOOD','score':.045,'basis':[],
            'opportunity':'OWN_LIVED_PURCHASE_CONTINUATION_NOT_ASSUMED_DUTY'})
        entry['basis'].append('PERSONALLY_QUALIFIED_OWN_CARGO_POSSIBILITY')
    # A previously lived own purchase, not the current purse or stock,
    # may enter the preproject field as a fallible recurrent attempt.
    if (constitution.role=='adult' and 'BUY_HOUSEHOLD_FOOD' in access.affordances
            and eligible(constitution.body,'BUY_HOUSEHOLD_FOOD')[0]):
        entry=actions.setdefault('BUY_HOUSEHOLD_FOOD',{'action':'BUY_HOUSEHOLD_FOOD','score':.045,'basis':[],
            'opportunity':'OWN_LIVED_MARKET_RECURRENCE_NOT_CURRENT_POWER'})
        entry['basis'].append('PERSONALLY_QUALIFIED_OWN_PURCHASE_POSSIBILITY')
    from .earned_household_cash import OPERATIONS as EARNED_CASH_OPERATIONS
    for op in sorted(EARNED_CASH_OPERATIONS & set(access.affordances)):
        if eligible(constitution.body,op)[0]:
            actions.setdefault(op,{'action':op,'score':.045,'basis':['PERSONALLY_AVAILABLE_EARNED_HOUSEHOLD_COURSE'],
                'opportunity':'PARTICULAR_MEANS_OR_ADDRESSED_TERMS_NOT_ASSENT'})
    # BG21: a particular received opportunity enters before inhibition.
    from .ordinary_occasions import OPERATIONS as OCCASION_OPERATIONS, ACTIVITIES as OCCASION_ACTIVITIES
    for action in sorted((OCCASION_OPERATIONS|OCCASION_ACTIVITIES|{'INSPECT'})&set(access.affordances)):
        if action=='REST' or (action=='SING' and 'SING' in actions):continue
        if eligible(constitution.body,action)[0]:
            actions.setdefault(action,{'action':action,'score':.045,
                'basis':['PERSONALLY_AVAILABLE_ORDINARY_OCCASION'],
                'opportunity':'EXPLORATORY_ORDINARY_COMPANY_NOT_ASSENT'})
    for action in MEETING_ACTIONS:
        if eligible(constitution.body,action)[0] and meeting_options(constitution,access,action):
            actions.setdefault(action,{'action':action,'score':.045,
                'basis':['ACTUAL_ADDRESSED_MEETING_SIGN'],
                'opportunity':'PARTICULAR_TIME_BOUND_MEETING_NOT_ASSUMED_DUTY'})
    for operation in sorted(ORDINARY_OBJECT_ACTIONS):
        if operation in access.affordances:
            actions.setdefault(operation,{'action':operation,'score':.07,
                'basis':['CURRENT_ORDINARY_OBJECT_OPPORTUNITY'],
                'opportunity':'ACTUAL_ORDINARY_MATERIAL_ACTIVITY_NOT_ASSUMED_MOTIVE'})
        else:actions.pop(operation,None)
    for operation in sorted(ARTIFACT_LOAN_ACTIONS):
        if operation in access.affordances and loan_alternatives(constitution,access,operation):
            actions.setdefault(operation,{'action':operation,'score':.075,
                'basis':['PARTICULAR_ACTOR_ACCESSIBLE_ARTIFACT_COURSE'],
                'opportunity':'MATERIAL_CULTURAL_CIRCULATION_NOT_ASSENT'})
    # A pre-existing abstract project cannot create a material object binding.
    for operation in ARTIFACT_LOAN_ACTIONS:
        if operation in actions and not loan_alternatives(constitution,access,operation):
            del actions[operation]
    from .care_institution_entrance import projected_alternatives as care_entrance_alternatives
    for op in ('INSPECT','OFFER_DEPENDENT_CARE','ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE'):
        if care_entrance_alternatives(constitution,access,op):
            actions.setdefault(op,{'action':op,'score':.045,'basis':['PERSONALLY_SITUATED_CARE_ENTRANCE']})
    for operation in sorted(TITLE_OPERATIONS):
        if operation in access.affordances and title_alternatives(constitution,access,operation):
            actions.setdefault(operation,{'action':operation,'score':.045,
                'basis':['PARTICULAR_ACTOR_ACCESSIBLE_TITLE_COURSE'],
                'opportunity':'QUALIFIED_TITLE_POSSIBILITY_NOT_ASSENT'})
        else:
            actions.pop(operation,None)
    if RECYCLE in access.affordances and recovery_alternatives(constitution,access,RECYCLE):
        actions.setdefault(RECYCLE,{'action':RECYCLE,'score':.035,
            'basis':['PARTICULAR_ACTOR_ACCESSIBLE_RECOVERY_COURSE'],
            'opportunity':'QUALIFIED_IRREVERSIBLE_RECOVERY_NOT_ASSENT'})
    else:
        actions.pop(RECYCLE,None)
    from .bodily_vulnerability import present_support_alternatives
    if present_support_alternatives(constitution,access):
        actions.setdefault('USE_BODILY_SUPPORT',{'action':'USE_BODILY_SUPPORT','score':.045,
            'basis':['PRESENT_MATERIAL_BODILY_SUPPORT'],
            'opportunity':'MATERIAL_BODILY_MEANS_NOT_ASSUMED_PURPOSE'})
    else:actions.pop('USE_BODILY_SUPPORT',None)
    for a,q in actions.items():
        if a in ('WORK','REPAIR','SING','JOIN','MAKE_SPACE','OPEN_HALL') and access.location not in ('workshop','home','hall'):
            q['score']*=.45
        if a=='REST' and constitution.body['rest']<.45:q['score']+=1.0
        if a=='EAT' and constitution.body['nutrition']<.5:q['score']+=1.0
        if a=='SIGNAL' and constitution.body['comfort']<.4:q['score']+=.6
    # An inhibited form can still have an indirect, historically admitted
    # effect on another form or action. Never reinstate its direct capabilities.
    currents+=relational['currents']
    from .historical_private_self import project_self_affect_mediations
    self_mediations=project_self_affect_mediations(constitution,access,active)
    historical['currents']+=self_mediations['currents']
    historical['readset']+=self_mediations['readset']
    currents+=self_mediations['currents']
    dynamics=enact_currents(constitution,access,active,actions.values(),
                             relational=relational,historical=historical)
    currents+=dynamics['currents']
    # Nondeclarative, historically acquired orientation can matter BEFORE an
    # explicit project exists. A read does not write new psychic content.
    preproject=recruit_preproject_anticipations(constitution,access,dynamics['candidate_actions'])
    currents+=preproject['currents']
    # These effects are *derived* from present bodily state and historically
    # acquired forms, never silently committed as an event or a new mind state.
    inhibited+=['action:'+x['action'] for x in dynamics['suspended']]
    learned=qualified_learned_compositions(constitution,access,active,projects,
                                          dynamics['candidate_actions'])
    # Meaning can be received without every sign becoming available for
    # focal, costly practical consideration. Tacit recruited psychology used
    # original access; only deliberate means/beneficiary binding uses the
    # presently nominated, scarce attentional field.
    attention=situate_attention(constitution,access,historical=historical,active_forms=active)
    cross_object=attention['frame'].get('cross_object_attention',[])
    currents+=copy(cross_object)
    # Attach actor/clock/project-specific practical ALTERNATIVES beneath the
    # existing physical action grammar. Psychodynamic inhibition still acts
    # first; an inhibited operation cannot be revived by an option ID.
    for option in dynamics['candidate_actions']:
        # A graded *component* projection can inform future practical
        # construction, without granting material permission or pretending
        # the simulated actor has a Foucauldian theory of its own powers.
        option['situated_component_facility']=situated_component_efficacy(
            {'power_exercises':constitution.power_exercises,
             'practice_exposures':constitution.practice_exposures},
             option['action'],access.location)
        option['practical_alternatives']=practical_alternatives(
            constitution,attention['focus_access'],option)
        if option['action']=='ORIENT':
            from .ambient_sensory import orientation_alternatives
            option['practical_alternatives']+=orientation_alternatives(constitution,attention['focus_access'])
        # A learned relation of distributed practical power can add a real
        # future *invitation* alternative. The Other's policy remains their own.
        option['practical_alternatives']+=care_entrance_alternatives(constitution,attention['focus_access'],option['action'])
        option['practical_alternatives']+=conditional_assistance_options(
            constitution,attention['focus_access'],option)
        option['practical_alternatives']+=object_bound_alternatives(
            constitution,attention['focus_access'],option['action'])
        option['practical_alternatives']+=cultural_object_alternatives(
            constitution,attention['focus_access'],option)
        option['practical_alternatives']+=addressed_signal_alternatives(
            constitution,attention['focus_access'],option,active_forms=active)
        option['practical_alternatives']+=project_repeat_feeding(
            constitution,attention['focus_access'],option)
        option['practical_alternatives']+=practiced_care_alternatives(
            constitution,attention['focus_access'],option,active_forms=active)
        option['practical_alternatives']+=situated_suspension_targets(
            constitution,attention['focus_access'],option)
        if option['action'] in MEETING_ACTIONS:
            option['practical_alternatives']=meeting_options(
                constitution,attention['focus_access'],option['action'])
        if option['action'] in ORDINARY_OBJECT_ACTIONS:
            from .types import stable_id
            option['practical_alternatives']=[{'option_id':stable_id('ordinary_practical_option',
                {'actor':constitution.actor,'cue':c['id']}),'actor':constitution.actor,
                'as_of_clock':constitution.clock,'operation':c['operation'],'project_id':None,
                'grounds_status':'ACTOR_ACCESSIBLE_ORDINARY_OBJECT_COURSE',
                'world_request':{'operation':c['operation'],'addressed_party_ref':c['practical_target_ref'],
                    'material_object_ref':c['material_object_ref']},'anticipated_difference':None,
                'binding_status':'CURRENT_ORDINARY_OBJECT_NOT_ASSUMED_MOTIVE','grade':GRADE}
                for c in access.cues if c.get('kind')=='ordinary_object_opportunity'
                and c['operation']==option['action']]
            option['project_courses']=[]
        if option['action'] in ARTIFACT_LOAN_ACTIONS:
            # Specific custody operations require explicit issued object/party.
            # This route is a situated possibility, not an inferred project.
            option['practical_alternatives']=loan_alternatives(constitution,access,option['action'])
            option['project_courses']=[]
        if option['action'] in TITLE_OPERATIONS:
            option['practical_alternatives']=title_alternatives(constitution,access,option['action'])
            option['project_courses']=[]
        if option['action']==RECYCLE:
            option['practical_alternatives']=recovery_alternatives(constitution,access,RECYCLE)
            option['project_courses']=[]
        if option['action']=='USE_BODILY_SUPPORT':
            option['practical_alternatives']=present_support_alternatives(constitution,attention['focus_access'])
            option['project_courses']=[]
        annotate_material_alternatives(option,invested,constitution,access)
        if option['action']=='INSPECT':
            for alt in option['practical_alternatives']:
                for row in cross_object:
                    if (alt.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE'
                            and alt['world_request'].get('material_object_ref')==
                            row['new_material_object_ref']):
                        alt['cross_object_attention_analytic_only']=copy(row)
        if option['action']=='INSPECT':
            option['practical_alternatives']+=statement_desk_alternatives(constitution,attention['focus_access'])
        if option['action']=='INSPECT' and option.get('candidate_notice_refs'):
            option['practical_alternatives'] += [
                {'option_id':'inquiry:'+constitution.actor+':'+
                  str(constitution.clock)+':'+str(ref),
                 'actor':constitution.actor,'as_of_clock':constitution.clock,
                 'operation':'INSPECT','project_id':None,
                 'grounds_status':option.get(
                     'candidate_notice_grounds',{}).get(
                         ref,'HISTORICALLY_FRUSTRATED_EVIDENCE_SEEKING'),
                 'world_request':{'operation':'INSPECT',
                     'addressed_party_ref':None,'material_object_ref':ref},
                 'anticipated_difference':None,
                 'binding_status':'PUBLIC_POSTED_NOTICE_ACTOR_SITUATED',
                 'not_secret_world_explanation':True,
                 'grade':'SOURCEFREE_RESEARCH_PROVISIONAL'}
                for ref in option['candidate_notice_refs']]
    from .preproject_agency import annotate_received_course_alternatives
    received_course_currents=annotate_received_course_alternatives(constitution,access,dynamics['candidate_actions'])
    currents+=received_course_currents
    candidate_history_refs.update(q['expectation_ref'] for q in received_course_currents)
    expectation_afterlife=annotate_practical_expectations(
        constitution,dynamics['candidate_actions'])
    affective_afterlife=annotate_activity_affects(
        constitution,attention['focus_access'],dynamics['candidate_actions'])
    currents+=affective_afterlife['currents']
    from .expectation_afterlife import annotate_mediated_practice_affects
    annotate_mediated_practice_affects(constitution,access,dynamics['candidate_actions'],active)
    notice_afterlife=annotate_notice_expectations(constitution,access,dynamics['candidate_actions'])
    currents+=notice_afterlife['currents']
    care_contradictions=annotate_care_contradictions(constitution,access,dynamics['candidate_actions'])
    currents+=care_contradictions['currents']
    interactivity=annotate_interactivity_relations(constitution,access,dynamics['candidate_actions'])
    currents+=interactivity['currents']
    # The same historically noticed end can offer several ACTUAL eligible
    # operations without becoming an acquired project or being given an
    # automatic conscious object. This projection never grants capability.
    functional=project_functional_correspondences(
        constitution,attention['focus_access'])
    currents.extend({'kind':'QUALIFIED_PROVISIONAL_FUNCTIONAL_CORRESPONDENCE',
                     **copy(row)} for row in functional['active'])
    prospective=project_trial_horizons(
        constitution,attention['focus_access'],dynamics['candidate_actions'],
        functional_correspondences=functional['active'])
    currents+=prospective['currents']
    from .psychodynamics import annotate_relational_coenactments, coenactment_extended_refs
    coenactments=annotate_relational_coenactments(constitution,access,dynamics['candidate_actions'],dynamics['currents'])
    currents.extend({'kind':'RELATIONAL_POSITIVE_COENACTMENT',**copy(row)} for row in coenactments)
    for row in coenactments:
        candidate_history_refs.update(row.get('direct_form_origin',[])+row['motif_origin_receipt_refs'])
        if row.get('determination_mode')=='MEDIATED_WITHOUT_DIRECT_APPROACH':
            candidate_history_refs.update(row['mediated_current']['source_form_refs'])
        candidate_history_refs.update(coenactment_extended_refs(row))
        if row['motif_effect_revision_ref']:candidate_history_refs.add(row['motif_effect_revision_ref'])
    # The ordinary graph already consumes the new articulation. Preserve
    # the actual selected historical ingredients in the compose readset;
    # the remainder of the semantic offer is not an operative dependency.
    for f in active.values():
        formation=f.get('historical_formation') or {}
        exploration=formation.get('care_exploration_basis')
        if exploration:
            candidate_history_refs.update(exploration[k] for k in ('id','affect_form_ref','current_episode_ref','current_sign_ref','presence_ref'))
            for q in exploration['prior_care']:
                candidate_history_refs.update((q['episode_ref'],q['event_ref'],q['experience_ref'],
                    q['source']['care_event_ref'],q['source']['participation_ref'],q['source']['received_sign_ref']))
        plural=formation.get('plural_care_configuration_basis')
        if plural:
            candidate_history_refs.update(plural[k] for k in ('id','event_ref','experience_ref','current_episode_ref','current_sign_ref'))
            for q in plural['roots']:
                candidate_history_refs.update(q[k] for k in ('form_ref','care_exploration_ref','giver_ref','origin_episode_ref','presence_ref'))
        work_care=formation.get('work_care_basis') or {}
        obstruction=formation.get('work_care_obstruction_basis')
        if obstruction:
            candidate_history_refs.update(obstruction[k] for k in ('id','target_form_ref','target_work_care_ref','target_origin_episode_ref','work_project_ref'))
            candidate_history_refs.update(obstruction['receiving'][k] for k in ('episode_ref','event_ref','experience_ref','sign_ref','failure_ref'))
            candidate_history_refs.update(obstruction['objective_work_obstruction'][k] for k in ('id','obstruction_ref'))
        if work_care.get('objective_settlements'):
            candidate_history_refs.add(work_care['objective_settlements']['id'])
            if work_care.get('relief_source'):
                src=work_care['relief_source']
                candidate_history_refs.update(src[k] for k in ('episode_ref','event_ref','experience_ref','own_sign_ref'))
                candidate_history_refs.add(work_care['objective_settlements']['relief_transfer']['transfer_ref'])
            for row in work_care['objective_settlements']['settlements']:
                if row.get('obstruction_ref'):candidate_history_refs.add(row['obstruction_ref'])
        for pair in work_care.get('recurrent_work_care_courses',[]):
            candidate_history_refs.add(pair['id'])
            for key in ('work','care'):
                q=pair[key]
                candidate_history_refs.update(q[k] for k in ('episode_ref','event_ref','experience_ref','own_sign_ref','project_ref'))
            candidate_history_refs.update((pair['care']['presence_ref'],pair['care']['care_ref']))
            if pair['work'].get('unfinished_work_ref'):
                candidate_history_refs.add(pair['work']['unfinished_work_ref'])
        recurrence=formation.get('recurrent_configuration_basis') or {}
        if recurrence.get('configuration_kind')=='EXACT_OPERATIVE_DIRECT_CURRENT_RECURRENCE':
            candidate_history_refs.update((recurrence['id'],recurrence['current_episode_ref'],recurrence['current_sign_ref']))
            candidate_history_refs.update(recurrence['prior_episode_refs']+recurrence['prior_event_refs'])
        participation=formation.get('symbolic_participation_basis')
        if participation:
            candidate_history_refs.update(participation[k] for k in ('id','mediator_ref','target_ref',
                'source_event_ref','source_episode_ref','current_episode_ref'))
            candidate_history_refs.update((participation['edge']['edge_ref'],participation['source_use']['id']))
            candidate_history_refs.update(participation['current_sign_refs'])
        recognition=formation.get('symbolic_recognition_basis')
        if not recognition:continue
        candidate_history_refs.update(recognition[k] for k in
            ('id','event_ref','experience_ref','address_ref','current_sign_ref'))
        selected=set(formation['source_form_refs'])
        for q in recognition['targets']:
            if q['form_ref'] not in selected:continue
            candidate_history_refs.update((q['form_ref'],q['origin_event_ref'],q['origin_episode_ref']))
    ordered=sorted((o for o in dynamics['candidate_actions']
                    if o['action'] not in MEETING_ACTIONS or o.get('practical_alternatives')),
                   key=lambda x:(-x['score'],x['action']))[:limit]
    return Situated(actor=constitution.actor,clock=constitution.clock,recruited=list(active.values()),
       dormant=sorted(set(dormant)),inhibited=sorted(set(inhibited)),currents=currents,
       accessible_cues=access.cues,candidate_actions=ordered,disagreements=disagreements,
       readset=sorted(set(list(active)+list(vetoed)+relational['readset']+partition_refs+care_contradictions['readset']+
                           historical['readset']+preproject['readset']+exercised['readset']+
                           attention['frame'].get('monitoring_orientation_refs',[])+
                           [row[k] for row in cross_object for k in
                            ('source_practice_ref','source_demonstration_ref',
                             'source_exercised_encounter_ref','current_making_sign_ref',
                             'current_visible_object_cue_ref')]+
                           invested['recruitment']['readset']+
                           material['readset']+
                           historical_care['readset']+
                           ([
                             food_collective['source_notice_exposure_ref']]
                            +food_collective['lived_care_refs']
                            +food_collective['attempted_obstruction_refs']
                            if food_collective else [])+
                           inquiry['readset']+
                           functional['readset']+
                           expectation_afterlife['readset']+affective_afterlife['readset']+
                           prospective['readset']+notice_afterlife['readset']+interactivity['readset']+
                           list(candidate_history_refs)+
                           [t['id'] for t in traces]+access.access_receipts)),
       unknowns=list(constitution.unknowns),antagonisms=dynamics['antagonisms'],
       suspended_actions=dynamics['suspended'],learned_compositions=learned,
       attention_frame=attention['frame'],
       reached_inhibited_form_refs=sorted(vetoed & potentially_active))
