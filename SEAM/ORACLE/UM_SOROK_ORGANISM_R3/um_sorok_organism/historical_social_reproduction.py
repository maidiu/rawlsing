"""SORACLE R13 — material time, social reproduction, and compressed life.

A compressed period cannot silently grant one individual 25 hours of labor,
care and practice per day, invent a coactor's every consent, or convert an
ordinary project into thousands of eyewitness successes. Source-qualified
routine exposures are *aggregate fictional model assumptions*, not identified
real events, human developmental laws, or moral duties. The world owns time,
care benefit, work claim and the distribution of costs.

Existing ordinary_life.passage and existing actor-specific practice learning
remain the first writer/reader. No new canonical P2/P6/SDTF or native rights.
"""
import math
from decimal import Decimal
from .types import GRADE, copy, stable_id, digest
from .routine_sources import (verify_qualified_period_envelope, live_routine_situational_reason,
                              LIVED_CLASS, lived_work_permission_boundaries,
                              realized_lived_process, match_reciprocal_routine_claims, REST_RECOVERY_KIND,
                              ADULT_TRIAL_CLASS,adult_trial_envelope_matches)
from .organism import eligible
from .mediated_efficacy import COMPONENTS, preproject_exercise_basis, qualified_project_exercise_basis
from .material_conjunction import qualify_aggregate_material_gate
from .co_regulation_history import conserve_received_period_care
from .material_provisioning import (
    PROVISION_KIND,SELF_MEAL_KIND,PURCHASE_KIND,qualify_feeding,settle_provisioning,
    qualify_period_purchase,settle_period_purchases,_allocate,plan_supplemental_feeding,
    settle_period_food_production,food_production_boundaries,next_institutional_supply_boundary,
    STOCK_KIND,controllerless_stock_opening,settle_controllerless_stock_period)

from .period_reserve import claim_key, plan_reserve, commit_reserve, settle_rest_recovery

DAY_HOURS=24.0
PROVISIONAL_REST_RESERVE=8.0
ACTIVE_HOURS=DAY_HOURS-PROVISIONAL_REST_RESERVE
KINDS=frozenset({'QUALIFIED_ROUTINE_PRACTICE',
                 'QUALIFIED_REPRODUCTIVE_CARE',
                 'QUALIFIED_WAGE_LABOR',STOCK_KIND,
                 'QUALIFIED_MATERIAL_FEEDING',SELF_MEAL_KIND,PURCHASE_KIND,
                 'QUALIFIED_OTHER_OBLIGATION',REST_RECOVERY_KIND})


def _number(value, name, *, zero=True):
    if (type(value) not in (int,float) or
            not math.isfinite(value) or value<0 or
            (not zero and value==0)):
        raise ValueError('HISTORICAL_TIME_INVALID_'+name)
    return float(value)


def _typecheck(process):
    if type(process) is not dict or process.get('kind') not in KINDS:
        raise ValueError('HISTORICAL_TIME_UNSUPPORTED_PROCESS')
    if type(process.get('source_ref')) is not str or not process['source_ref']:
        raise ValueError('HISTORICAL_TIME_UNSOURCED_PROCESS')
    if type(process.get('actor')) is not str or not process['actor']:
        raise ValueError('HISTORICAL_TIME_MISSING_ACTOR')
    site=process.get('location')
    if type(site) is not str or not site:
        raise ValueError('HISTORICAL_TIME_MISSING_SITE')
    hours=_number(process.get('hours_per_active_day'),
                  'HOURS_PER_ACTIVE_DAY',zero=False)
    fraction=_number(process.get('provisional_exposure_fraction'),
                     'EXPOSURE_FRACTION')
    if hours>24 or fraction>1:
        raise ValueError('HISTORICAL_TIME_OVERSIZED_EXPOSURE')
    return hours,fraction


def _actor_at_site(world,actors,actor,site):
    return (actor in actors and world.get('positions',{}).get(actor)==site
            and actors[actor].get('location')==site)


def _support_history(world,a,b):
    for relation in world.get('relations',{}).values():
        if ({a,b}==set(relation.get('participants',[])) and
                any(type(h) is dict and h.get('contributions')
                    for h in relation.get('history',[]))):
            return True
    return False


def qualify_period_allocation(world,actors,processes,start_clock,days):
    """Validate whole-period feasibility BEFORE any developmental/world write.

    All named historical actors pay their own time. A caregiver's costs do
    not vanish into the recipient's comfort, nor can an employer time claim
    coexist for free with care or practice. Locational stability during the
    compressed interval is a *declared* fixture assumption; any modeled
    relocation should split the interval rather than be hidden.
    """
    if type(days) is not int or not 1<=days<=3650:
        raise ValueError('HISTORICAL_TIME_INVALID_DAYS')
    if type(start_clock) is not int or start_clock<0:
        raise ValueError('HISTORICAL_TIME_INVALID_CLOCK')
    if type(processes) is not list or len(processes)>512:
        raise ValueError('HISTORICAL_TIME_INVALID_PROCESS_BUDGET')
    from .ordinary_occasions import next_boundary as next_occasion_boundary
    occasion_cut=next_occasion_boundary(world,days)
    if occasion_cut and occasion_cut['at']<start_clock+days:raise ValueError('HISTORICAL_TIME_SPLIT_AT_ORDINARY_OCCASION')
    from .material_afterlife import next_boundary as next_product_boundary
    product_cut=next_product_boundary(world,days)
    if product_cut and product_cut['at']<start_clock+days:raise ValueError('HISTORICAL_TIME_SPLIT_AT_PRODUCT_LIFE_BOUNDARY')
    from .institutional_lifecycle import next_boundary as next_lifecycle_boundary
    lifecycle=next_lifecycle_boundary(world,days)
    if lifecycle and lifecycle['at']<start_clock+days:raise ValueError('HISTORICAL_TIME_SPLIT_AT_INSTITUTIONAL_LIFECYCLE')
    from .bodily_vulnerability import next_exposure_boundary
    hazard_cut=next_exposure_boundary(world,days)
    if hazard_cut is not None and hazard_cut['at']<start_clock+days:
        raise ValueError('HISTORICAL_TIME_SPLIT_AT_OCCUPATIONAL_EXPOSURE')
    from .residential_tenure import next_residential_boundary
    residence_cut=next_residential_boundary(world,days)
    if residence_cut is not None and residence_cut['at']<start_clock+days:
        raise ValueError('HISTORICAL_TIME_SPLIT_AT_RESIDENTIAL_SETTLEMENT')
    from .household_reproduction import next_household_boundary
    household_cut=next_household_boundary(world,days)
    if household_cut is not None and household_cut['at']<start_clock+days:
        raise ValueError('HISTORICAL_TIME_SPLIT_AT_HOUSEHOLD_CONTRIBUTION')
    from .dependent_care import next_care_boundary,managed_care_permission
    care_cut=next_care_boundary(world,days)
    if care_cut is not None and care_cut['at']<start_clock+days:
        raise ValueError('HISTORICAL_TIME_SPLIT_AT_DEPENDENT_CARE_WINDOW')
    supply_cut=next_institutional_supply_boundary(world,days)
    if supply_cut is not None and supply_cut['at']<start_clock+days:
        raise ValueError('HISTORICAL_TIME_SPLIT_AT_INSTITUTIONAL_SUPPLY')
    if any(start_clock<t<start_clock+days for t,_ in food_production_boundaries(world,start_clock,start_clock+days)):
        raise ValueError('FOOD_PRODUCTION_SPLIT_AT_CHARTER_ACTIVATION')
    normalized=[];fraction_by_actor={};support_downgrades=[];withheld=[];bodily_withheld=[];situationally_withheld=[]
    contingent=[];contingent_slots=set()
    claims=[];seen_lived=set()
    preproject_slots=set()
    routine_slots=set()
    scoped_project_slots=set();capacity_slots=set()
    for i,raw in enumerate(processes):
        hours,fraction=_typecheck(raw)
        release_choice=raw.get('contingent_on_guardian_release',False)
        election_basis=None;company_election_basis=None;ordinary_own_basis=None
        if 'ordinary_own_course_option_ref' in raw:
            from .release_course_election import qualify_ordinary_own_course_election
            ordinary_own_basis=qualify_ordinary_own_course_election(world,actors,days,raw)
            raw={k:v for k,v in raw.items() if k!='ordinary_own_course_option_ref'}
        if 'company_course_option_ref' in raw:
            from .release_course_election import qualify_company_course_election
            company_election_basis=qualify_company_course_election(world,actors,days,raw)
            raw={k:v for k,v in raw.items() if k!='company_course_option_ref'}
        if 'release_course_option_ref' in raw:
            from .release_course_election import qualify_release_course_election
            election_basis=qualify_release_course_election(world,actors,days,raw)
            raw={k:v for k,v in raw.items() if k!='release_course_option_ref'}
        if 'contingent_on_guardian_release' in raw:
            from .released_care_time import course_slot
            if (release_choice is not True or raw['kind'] not in ('QUALIFIED_ROUTINE_PRACTICE',REST_RECOVERY_KIND,'QUALIFIED_WAGE_LABOR',SELF_MEAL_KIND,PURCHASE_KIND,PROVISION_KIND)
                    or course_slot(raw) in contingent_slots
                    or (raw['kind']=='QUALIFIED_WAGE_LABOR' and raw.get('operation') not in (None,'WORK'))
                    or sum(isinstance(q,dict) and q.get('source_ref')==raw['source_ref'] for q in processes)!=1
                    or (raw['kind']=='QUALIFIED_ROUTINE_PRACTICE' and
                        (raw.get('mode') not in ('SOLO_COMPONENT_PRACTICE','PLURAL_COMPONENT_PRACTICE','RECIPROCAL_COMPONENT_PRACTICE') or raw.get('operation') not in ('SING','PRACTICE')
                         or (raw.get('mode')!='SOLO_COMPONENT_PRACTICE' and raw.get('operation')!='SING')))):
                raise ValueError('GUARDIAN_RELEASE_UNSUPPORTED_CONTINGENT_COURSE')
            contingent_slots.add(course_slot(raw));raw={k:v for k,v in raw.items() if k!='contingent_on_guardian_release'}
        if "aggregate_work_capacity" in raw:
            raise ValueError("WORK_CAPACITY_MUST_BE_WORLD_OWNED")
        source_confirmation=verify_qualified_period_envelope(
            world,raw,start_clock,days)
        raw={**raw,'source_registry_confirmation':source_confirmation}
        if company_election_basis:raw.update(company_course_option_ref=company_election_basis['option_id'],company_course_election_basis=company_election_basis)
        if ordinary_own_basis:raw.update(ordinary_own_course_option_ref=ordinary_own_basis['option_id'],ordinary_own_course_election_basis=ordinary_own_basis)
        trial_source=source_confirmation['source_grade']==ADULT_TRIAL_CLASS
        if trial_source and (not ordinary_own_basis or not adult_trial_envelope_matches(world,raw)):
            raise ValueError('ADULT_TRIAL_REQUIRES_EXACT_OWN_ELECTION')
        if release_choice and raw['kind']==PROVISION_KIND and source_confirmation['source_grade']!=LIVED_CLASS:
            raise ValueError('RELEASED_FEEDING_REQUIRES_OWN_LIVED_SOURCE')
        if raw['kind']==REST_RECOVERY_KIND and source_confirmation['source_grade']!=LIVED_CLASS and not trial_source:
            raise ValueError('REST_RECOVERY_REQUIRES_OWN_LIVED_SOURCE')
        a=raw['actor'];site=raw['location']
        conditional=raw.get('routine_window_application')
        if conditional not in (None,'SITUATED_CONDITIONAL_ROUTINE'):
            raise ValueError('HISTORICAL_TIME_UNKNOWN_ROUTINE_APPLICATION')
        lived_source=source_confirmation['source_grade']==LIVED_CLASS
        if lived_source or trial_source:
            if raw['source_ref'] in seen_lived:raise ValueError('LIVED_ROUTINE_DUPLICATE_ALLOCATION')
            seen_lived.add(raw['source_ref'])
        paid_expression=source_confirmation.get('remunerated_wage_source')
        if raw['kind']=='QUALIFIED_WAGE_LABOR' and lived_work_permission_boundaries(
                world,a,site,start_clock,start_clock+days-1,operation='SING' if paid_expression else 'WORK'):
            raise ValueError('LIVED_ROUTINE_SPLIT_AT_WORK_PERMISSION_CHANGE')
        if (lived_source or trial_source) and conditional!='SITUATED_CONDITIONAL_ROUTINE':
            raise ValueError('LIVED_ROUTINE_REQUIRES_SITUATED_APPLICATION')
        if conditional:
            # The explicit aggregate premise is not unconditional conduct.
            # Withhold a known course that is now situationally unavailable.
            # Unregistered sources/participants remain hard failures.
            if a not in actors or site not in world.get('sites',{}):
                raise ValueError('HISTORICAL_TIME_UNKNOWN_ROUTINE_PARTICIPANT_OR_SITE')
            recipient=raw.get('recipient')
            care_kind=raw['kind'] in ('QUALIFIED_REPRODUCTIVE_CARE',PROVISION_KIND)
            if care_kind and (type(recipient) is not str or recipient==a or recipient not in actors):
                raise ValueError('HISTORICAL_TIME_UNKNOWN_ROUTINE_RECIPIENT')
            active_means={op for p in actors[a].get('projects',[])
                          if p.get('status','active')=='active' for op in p.get('means',[])}
            reason=('ACTOR_ELSEWHERE' if not _actor_at_site(world,actors,a,site) else
                    'RECIPIENT_ELSEWHERE' if care_kind and not _actor_at_site(world,actors,recipient,site) else
                    'NO_ACTIVE_CARE_COURSE' if care_kind and 'CARE' not in active_means else
                    'NO_ACTIVE_WORK_COURSE' if raw['kind'] in ('QUALIFIED_WAGE_LABOR',STOCK_KIND) and ('SING' if paid_expression else 'WORK') not in active_means else None)
            if not reason and lived_source:
                reason=live_routine_situational_reason(world,actors,raw)
            if reason:
                situationally_withheld.append({'input_index':i,'source_ref':raw['source_ref'],
                    'actor':a,'location':site,'start_clock':start_clock,
                    'end_clock':start_clock+days,'reason':reason,'proposed_routine':copy(raw),
                    'unexecuted_premise_not_missed_duty_or_sensed_event':True})
                continue
        if lived_source:
            raw=realized_lived_process(world,raw)
            hours,fraction=_typecheck(raw)
        if not _actor_at_site(world,actors,a,site):
            raise ValueError('HISTORICAL_TIME_ACTOR_NOT_AT_RECORDED_SITE')
        if raw['kind'] in ('QUALIFIED_REPRODUCTIVE_CARE',PROVISION_KIND) and raw.get('recipient') is not None:
            permission,grant=managed_care_permission(world,a,raw['recipient'],site,start_clock)
            if not permission:
                withheld.append({'input_index':i,'source_ref':raw['source_ref'],'actor':a,'location':site,'operation':'CARE' if raw['kind']=='QUALIFIED_REPRODUCTIVE_CARE' else 'FEED',
                    'start_clock':start_clock,'end_clock':start_clock+days,'reason':'MANAGED_DEPENDENT_CARE_NOT_AUTHORIZED',
                    'proposed_routine':copy(raw),'not_a_performed_or_experienced_event':True})
                continue
            if grant:raw['managed_dependent_care_grant_ref']=grant
        if raw['kind'] in (PROVISION_KIND,SELF_MEAL_KIND):
            # Feeding is an additional, materially specified routine, never
            # silently included in generic CARE or awarded by affection.
            qualify_feeding(world,actors,raw,start_clock,days)
        if raw['kind']==PURCHASE_KIND:
            qualify_period_purchase(world,actors,raw,start_clock,days)
        if raw['kind']=='QUALIFIED_REPRODUCTIVE_CARE':
            recipient=raw.get('recipient')
            if (type(recipient) is not str or recipient==a or
                    not _actor_at_site(world,actors,recipient,site)):
                raise ValueError('HISTORICAL_TIME_NO_CO_PRESENT_CARE_RECIPIENT')
            if not any('CARE' in p.get('means',[]) and
                       p.get('addressed_party_ref') in (None,recipient) and
                       p.get('status','active')=='active'
                       for p in actors[a].get('projects',[])):
                raise ValueError('HISTORICAL_TIME_NO_PRACTICED_CARE_COURSE')
        if raw['kind']=='QUALIFIED_WAGE_LABOR':
            controller=world.get('sites',{}).get(site,{}).get('controller')
            institution=world.get('institutions',{}).get(controller,{})
            if (type(controller) is not str or not controller or
                    controller==a or
                    institution.get('controls')!=site):
                raise ValueError('HISTORICAL_TIME_NO_EMPLOYMENT_RELATION')
            op='SING' if paid_expression else 'WORK'
            if not any(op in p.get('means',[]) and p.get('status','active')=='active'
                       and (not paid_expression or p.get('id')==paid_expression['project_ref'])
                       for p in actors[a].get('projects',[])):
                raise ValueError('HISTORICAL_TIME_NO_PRACTICED_WORK_COURSE')
            from .labor_dependency import work_permission,remunerated_contribution_basis
            permission=work_permission(world,a,site,operation=op)
            if permission not in ('QUALIFIED_WORK_CONTRACT_ACTIVE','NO_ADDITIONAL_CONTRACT_REGIME'):
                withheld.append({'input_index':i,'source_ref':raw['source_ref'],
                    'actor':a,'location':site,'operation':op,
                    'start_clock':start_clock,'end_clock':start_clock+days,
                    'reason':'CURRENT_WORK_PERMISSION_NOT_QUALIFIED:'+permission,
                    'proposed_routine':copy(raw),
                    'actual_time_lost_or_actor_experience':'NOT_INFERRED',
                    'not_a_performed_or_experienced_event':True})
                continue
            if paid_expression:
                current=remunerated_contribution_basis(world,actors[a],paid_expression['project_ref'])
                initial=paid_expression['registration_basis']
                if (not current or current['contract_ref']!=initial['contract_ref'] or current['regime_ref']!=initial['regime_ref']):
                    withheld.append({'input_index':i,'source_ref':raw['source_ref'],'actor':a,'location':site,
                        'operation':'SING','start_clock':start_clock,'end_clock':start_clock+days,
                        'reason':'REMUNERATED_PERIOD_CURRENT_ACQUIRED_COURSE_UNQUALIFIED','proposed_routine':copy(raw),
                        'not_a_performed_or_experienced_event':True})
                    continue
                slot=(a,site)
                if slot in capacity_slots:raise ValueError('REMUNERATED_PERIOD_DUPLICATE_PAID_COURSE')
                capacity_slots.add(slot)
                raw={**raw,'remunerated_wage_opening':current}
        if raw['kind']==STOCK_KIND:
            contract=controllerless_stock_opening(world,a,site)
            if (release_choice or raw.get('company_course_option_ref') or contract is None
                    or not (lived_source or trial_source and ordinary_own_basis)
                    or trial_source and contract!=raw.get('controllerless_stock_contract_basis')):
                raise ValueError('STOCK_PERIOD_UNQUALIFIED_OPENING')
            raw={**raw,'controllerless_stock_contract_basis':copy(contract)}
        operation=({'QUALIFIED_REPRODUCTIVE_CARE':'CARE',STOCK_KIND:'WORK',
                    'QUALIFIED_WAGE_LABOR':'SING' if paid_expression else 'WORK',
                    PROVISION_KIND:'FEED',SELF_MEAL_KIND:'EAT',PURCHASE_KIND:'BUY_FOOD',
                    REST_RECOVERY_KIND:'REST'}.get(raw['kind']))
        if raw['kind']=='QUALIFIED_ROUTINE_PRACTICE':
            operation=raw.get('operation')
        if raw.get('preproject_exercise_ref') is not None:
            if not preproject_exercise_basis(actors[a],operation,site,
                    raw['preproject_exercise_ref'],start_clock):
                raise ValueError('PREPROJECT_ROUTINE_NO_ACTUAL_OWN_EXERCISE')
            key=(a,operation)
            if key in preproject_slots:
                raise ValueError('PREPROJECT_ROUTINE_DUPLICATE_COMPONENT_WINDOW')
            preproject_slots.add(key)
        if raw['kind']=='QUALIFIED_ROUTINE_PRACTICE':
            slot=(a,operation)
            if raw.get('practice_project_ref') is not None:
                if not qualified_project_exercise_basis(actors[a],raw['practice_project_ref'],
                        raw.get('project_exercise_ref'),operation,site,start_clock):
                    raise ValueError('PROJECT_ROUTINE_NO_ACTUAL_SELECTED_EXERCISE')
                if slot in routine_slots:
                    raise ValueError('PROJECT_ROUTINE_DUPLICATE_COMPONENT_WINDOW')
                scoped_project_slots.add(slot)
            elif slot in scoped_project_slots:
                raise ValueError('PROJECT_ROUTINE_DUPLICATE_COMPONENT_WINDOW')
            routine_slots.add(slot)
        gate=qualify_aggregate_material_gate(world,a,site,operation,start_clock,days,recipient_ref=raw.get('recipient'))
        if gate is not None and gate['readset']:
            if gate['decision'] in ('BLOCKED','UNRESOLVED'):
                # The source qualifies a proposed modeled routine, not a
                # magical right to undertake it. Do not award practice dose,
                # wage, care, food or successful micro-scenes under denial.
                withheld.append({'input_index':i,'source_ref':raw['source_ref'],
                    'actor':a,'location':site,'operation':operation,
                    'start_clock':start_clock,'end_clock':start_clock+days,
                    'objective_rule_evaluation':copy(gate),
                    'proposed_routine':copy(raw),
                    'actual_time_lost_or_actor_experience':'NOT_INFERRED',
                    'not_a_performed_or_experienced_event':True})
                continue
            raw={**raw,'aggregate_objective_gate':copy(gate)}
        from .bodily_vulnerability import contracts as bodily_contracts,exposure_active
        occupational=raw['kind']=='QUALIFIED_WAGE_LABOR' and exposure_active(bodily_contracts(world)[0].get(site),start_clock)
        # A prior actual bodily exposure can constrain subsequent care or
        # labor even after moving away from the exposure. Existing legacy
        # background without qualified bodily history retains its old scope.
        vulnerable=any(x.get('actor')==a for x in world.get('bodily_material_history',[]))
        if (lived_source or trial_source or occupational or vulnerable or release_choice) and operation is not None:
            ok,why=eligible(actors[a]['body'],operation)
            if not ok:
                bodily_withheld.append({'input_index':i,'source_ref':raw['source_ref'],
                    'actor':a,'location':site,'operation':operation,
                    'start_clock':start_clock,'end_clock':start_clock+days,
                    'entry_body_reason':why,'proposed_routine':copy(raw),
                    'coverage':'UNRESOLVED_FROM_ENTRY_BODY_NOT_ELIGIBLE',
                    'not_proof_of_later_inability_or_actor_experience':True})
                continue
        if raw['kind']=='QUALIFIED_WAGE_LABOR':
            from .labor_dependency import recurring_work_capacity
            cap=recurring_work_capacity(world,a,site,start_clock)
            if cap is not None:
                # Bounded first realization: no duplicate course may each
                # spend the same worker's independent paid-hour capacity.
                slot=(a,site)
                if slot in capacity_slots:raise ValueError('WORK_CAPACITY_AMBIGUOUS_MULTIPLE_COURSES')
                capacity_slots.add(slot)
                requested=hours*fraction;available=cap['max_hours_per_active_day']
                actual=min(requested,available)
                cap={**cap,'requested_modeled_hours_per_day':requested,
                     'capacity_bounded_modeled_hours_per_day':actual,
                     'unavailable_recurring_hours_per_day':requested-actual,
                     'not_actor_revision_or_inferred_choice':True}
                if actual==0 and requested>0:
                    situationally_withheld.append({'input_index':i,'source_ref':raw['source_ref'],
                        'actor':a,'location':site,'start_clock':start_clock,'end_clock':start_clock+days,
                        'reason':'NO_RECURRING_PAID_WORK_CAPACITY','proposed_routine':copy(raw),
                        'aggregate_work_capacity':cap,
                        'unexecuted_premise_not_missed_duty_or_sensed_event':True})
                    continue
                # Source verification and actor revision were already read.
                # Only the objective effective period is bounded. Keep the
                # original registry and actor-local dose untouched.
                raw={**raw,'aggregate_work_capacity':cap}
                if actual<requested:
                    hours=actual;fraction=1.
                    raw.update(hours_per_active_day=hours,provisional_exposure_fraction=fraction)
        if raw['kind']=='QUALIFIED_ROUTINE_PRACTICE':
            # A future age or future relief cannot retroactively establish
            # a child's bodily participation throughout the preceding period.
            # A start-boundary refusal is uncertainty about coverage, not a
            # claim that every day was physically impossible or that the
            # child experienced a refusal. Reconsider at a later checkpoint.
            if actors[a].get('role')=='child':
                # Withheld coverage must not disguise an invalid practice
                # contract that the existing learning owner would refuse.
                if type(operation) is not str or operation not in COMPONENTS:
                    raise ValueError('ROUTINE_UNKNOWN_COMPONENT_OR_SITE')
                if raw.get('mode','ARRANGEMENT_UNRESOLVED') not in (
                        'SOLO_COMPONENT_PRACTICE','ASSISTED_COMPONENT_PRACTICE',
                        'ARRANGEMENT_UNRESOLVED','RECIPROCAL_COMPONENT_PRACTICE','PLURAL_COMPONENT_PRACTICE'):
                    raise ValueError('ROUTINE_UNQUALIFIED_SUPPORT')
                ok,why=eligible(actors[a]['body'],operation)
                if not ok:
                    bodily_withheld.append({'input_index':i,'source_ref':raw['source_ref'],
                        'actor':a,'location':site,'operation':operation,
                        'start_clock':start_clock,'end_clock':start_clock+days,
                        'entry_body_reason':why,'proposed_routine':copy(raw),
                        'coverage':'UNRESOLVED_FROM_ENTRY_BODY_NOT_ELIGIBLE',
                        'not_proof_of_later_inability_or_actor_experience':True})
                    continue
            mode=raw.get('mode','ARRANGEMENT_UNRESOLVED')
            if mode=='RECIPROCAL_COMPONENT_PRACTICE' and (not lived_source or not raw.get('coactivity_partner')):
                raise ValueError('RECIPROCAL_ROUTINE_REQUIRES_ACTOR_LOCAL_SOURCE')
            if mode=='PLURAL_COMPONENT_PRACTICE' and (not lived_source or not raw.get('coactivity_group')):
                raise ValueError('PLURAL_ROUTINE_REQUIRES_ACTOR_LOCAL_SOURCE')
            if mode=='ASSISTED_COMPONENT_PRACTICE':
                supporter=raw.get('support_actor')
                if (type(supporter) is not str or
                        not _actor_at_site(world,actors,supporter,site) or
                        not _support_history(world,a,supporter)):
                    # No future cooperation is inferred. The actor may still
                    # have plausible generic practice, but the specific
                    # assistant cannot be assigned by a routine label.
                    mode='ARRANGEMENT_UNRESOLVED'
                    support_downgrades.append(i)
            raw={**raw,'mode':mode}
            if mode=='ASSISTED_COMPONENT_PRACTICE':
                # Do not silently treat the other person's modeled time as
                # free. Participation in a repeated shared arrangement uses
                # the supporter's own finite hours as well. The prior
                # coactivity trace is only a *warrant* for a provisional
                # aggregate, not proof of consent on every unrendered day.
                fraction_by_actor[supporter]=(
                    fraction_by_actor.get(supporter,0.)+hours*fraction)
        if release_choice:
            contingent.append((i,{**raw,'contingent_on_guardian_release':True,**({'release_course_option_ref':election_basis['option_id'],'release_course_election_basis':election_basis} if election_basis else {})},lived_source,hours*fraction));continue
        normalized.append(copy(raw))
        claims.append((i,raw,lived_source,hours*fraction))
        fraction_by_actor[a]=fraction_by_actor.get(a,0.)+hours*fraction
    # Unlike a legacy authored assisted fixture, actual reciprocal routines
    # each claim only their author's own time. Match before the budget check;
    # neither unilateral admission nor another's prior aid can spend time.
    matched,unmatched=match_reciprocal_routine_claims(world,claims+contingent)
    def hold_joint(i,raw,reason):
        situationally_withheld.append({'input_index':i,'source_ref':raw['source_ref'],
            'actor':raw['actor'],'location':raw['location'],'start_clock':start_clock,
            'end_clock':start_clock+days,'reason':reason,'proposed_routine':copy(raw),
            'unexecuted_premise_not_missed_duty_or_sensed_event':True})
    # Defer the entire independently matched plural course, including partners
    # paying ordinary time, until actual guardian release is qualified.
    from .released_care_time import joint_ref
    deferred_groups={joint_ref(matched[i]) for i,_,_,_ in contingent if i in matched and joint_ref(matched[i])}
    deferred=[]
    for i,raw,lived,amount in contingent:
        if raw.get('mode') in ('PLURAL_COMPONENT_PRACTICE','RECIPROCAL_COMPONENT_PRACTICE'):
            if i not in matched:hold_joint(i,raw,'NO_COMPLETE_INDEPENDENT_JOINT_ROUTINE');continue
            actual=matched[i];deferred.append((i,actual,lived,actual['hours_per_active_day']*actual['provisional_exposure_fraction']))
        else:deferred.append((i,raw,lived,amount))
    if matched or unmatched:
        revised=[]
        for i,raw,lived,amount in claims:
            if i in unmatched:
                fraction_by_actor[raw['actor']]-=amount
                hold_joint(i,raw,unmatched[i]);continue
            if i in matched:
                actual=matched[i];dose=actual['hours_per_active_day']*actual['provisional_exposure_fraction']
                if joint_ref(actual) in deferred_groups:
                    fraction_by_actor[raw['actor']]-=amount;deferred.append((i,actual,lived,dose));continue
                fraction_by_actor[raw['actor']]+=dose-amount
                revised.append((i,actual,lived,dose))
            else:revised.append((i,raw,lived,amount))
        claims=revised
        normalized=[copy(raw) for _,raw,_,_ in claims]
    over={a:round(x,6) for a,x in fraction_by_actor.items()
          if x>ACTIVE_HOURS+1e-9}
    if over:
        # Explicit historical scenario allocations remain strict. They are
        # fixed premises of this research cut, not a moral priority. If
        # those alone fit, do NOT silently choose among an actor's competing
        # contingent acquired routines. Conserve the unresolved whole set;
        # only later actor-local admission can revise its distribution.
        removed=set();direct_obstructions={}
        for i,raw,lived,amount in claims:
            a=raw['actor']
            if a not in over or not lived:continue
            removed.add(i)
            competition=[{'source_ref':q['source_ref'],'kind':q['kind'],'hours_per_day':dose,'lived_candidate':bool(is_lived)}
                for j,q,is_lived,dose in claims if q['actor']==a]
            competition.sort(key=lambda q:(q['source_ref'],q['kind'],q['hours_per_day']))
            direct_obstructions[i]=raw['source_ref']
            situationally_withheld.append({'input_index':i,'source_ref':raw['source_ref'],
                'actor':a,'location':raw['location'],'start_clock':start_clock,
                'end_clock':start_clock+days,'reason':'UNRESOLVED_COMPETING_ROUTINE_TIME_CLAIMS',
                'total_modeled_actor_hours_claimed_per_day':over[a],
                'daily_active_hour_ceiling':ACTIVE_HOURS,'proposed_routine':copy(raw),
                'competing_time_claims':competition,
                'unexecuted_premise_not_missed_duty_or_sensed_event':True,
                'no_choice_between_routines_or_actor_knowledge_inferred':True})
            fraction_by_actor[a]-=amount
        # Losing a counterpart's available contribution makes the remaining
        # half unqualified too. No substitution or unilateral assistance.
        lost_pairs={raw['reciprocal_routine_pair_ref'] for i,raw,_,_ in claims
                    if i in removed and raw.get('reciprocal_routine_pair_ref')}
        lost_groups={raw['plural_routine_group_ref'] for i,raw,_,_ in claims
                     if i in removed and raw.get('plural_routine_group_ref')}
        for i,raw,_,amount in claims:
            if i not in removed and (raw.get('reciprocal_routine_pair_ref') in lost_pairs
                    or raw.get('plural_routine_group_ref') in lost_groups):
                removed.add(i);fraction_by_actor[raw['actor']]-=amount
                hold_joint(i,raw,'RECIPROCAL_COUNTERPART_TIME_UNRESOLVED')
                # Trace only exact matched partners removed by the same time cut.
                situationally_withheld[-1]['obstructing_counterpart_source_refs']=sorted({direct_obstructions[j]
                    for j,q,_,_ in claims if j in direct_obstructions and (
                        raw.get('reciprocal_routine_pair_ref') is not None and raw.get('reciprocal_routine_pair_ref')==q.get('reciprocal_routine_pair_ref')
                        or raw.get('plural_routine_group_ref') is not None and raw.get('plural_routine_group_ref')==q.get('plural_routine_group_ref'))})
        still_over={a for a,x in fraction_by_actor.items() if x>ACTIVE_HOURS+1e-9}
        if still_over:
            raise ValueError('HISTORICAL_TIME_OVERBOOKED_ACTOR:'+','.join(sorted(still_over)))
        claims=[c for c in claims if c[0] not in removed]
        normalized=[copy(raw) for _,raw,_,_ in claims]
    time_uses=[]
    if deferred:
        from .released_care_time import qualify_contingent_courses
        admitted,time_uses,denied=qualify_contingent_courses(world,actors,normalized,sorted(deferred,key=lambda c:c[0]),fraction_by_actor,start_clock,days,ACTIVE_HOURS)
        for i,raw,lived,amount in admitted:
            claims.append((i,raw,lived,amount))
            if not raw.get('contingent_on_guardian_release'):
                a=raw['actor'];fraction_by_actor[a]=fraction_by_actor.get(a,0.)+amount
        for i,raw,reason in denied:hold_joint(i,raw,reason)
        normalized=[copy(raw) for _,raw,_,_ in sorted(claims,key=lambda c:c[0])]
    return {
        'qualified':normalized,
        **({'guardian_release_time_uses':time_uses} if time_uses else {}),
        **({'structurally_withheld_processes':withheld} if withheld else {}),
        **({'bodily_withheld_processes':bodily_withheld} if bodily_withheld else {}),
        **({'situationally_withheld_processes':situationally_withheld} if situationally_withheld else {}),
        'actor_active_hour_claim_per_day':{
            a:round(h,5) for a,h in sorted(fraction_by_actor.items())},
        'unmodeled_free_hours_per_day':{
            a:round(max(0,ACTIVE_HOURS-h),5)
            for a,h in sorted(fraction_by_actor.items())},
        'support_downgraded_to_unresolved_indices':support_downgrades,
        'daily_time_cap_hours':DAY_HOURS,
        'provisional_rest_reserve_hours':PROVISIONAL_REST_RESERVE,
        'assumed_same_site_through_period':True,
        'no_unobserved_coactor_choices_invented':True,
        'not_empirical_time_use_validation':True,
        'start_clock':start_clock,'days':days,'grade':GRADE,
    }


def _care(world,actors,proc,start,days,*,reserve=None):
    a=proc['actor'];r=proc['recipient'];site=proc['location']
    hours=proc['hours_per_active_day']*proc[
        'provisional_exposure_fraction']*days
    # Routine work is not an explicit sequence of care actions; this is a
    # modeled resource/bodily consequence with distinct cost-bearers.
    giver=actors[a]['body'];recipient=actors[r]['body']
    if reserve is not None:
        key=claim_key(proc);claim=reserve['claims'][key];relief=reserve['care'][key]
        if claim.get('supplemental_guardian_care_release_ref'):hours=claim['modeled_hours']
        nominal_fatigue=claim['nominal_rest_expenditure_model']
        fatigue=claim['realized_rest_expenditure_model'];coverage=claim['reserve_coverage']
        rest_before=claim['rest_before'];rest_after=claim['rest_after']
        nominal_benefit=relief['nominal'];benefit=relief['supported']
        actual_bodily_effect=relief['actual']
    else:
        nominal_fatigue=round(min(.12,hours*.00012),5)
        nominal_benefit=round(min(.10,hours*.00018),5)
        rest_before=giver['rest']
        # A rest floor was minting bodily reserve in exhausted caregivers.
        # Conserve the actual bounded available reserve. Where this approximation
        # cannot support the proposed dose, retain the uncovered labor as unknown,
        # not a free recipient benefit or a fabricated voluntary micro-scene.
        giver['rest']=min(rest_before,round(max(0.,rest_before-nominal_fatigue),5))
        fatigue=round(rest_before-giver['rest'],5)
        coverage=min(1.,fatigue/nominal_fatigue) if nominal_fatigue else 0.
        benefit=round(nominal_benefit*coverage,5)
        comfort_before=recipient['comfort']
        recipient['comfort']=min(1.,round(comfort_before+benefit,5))
        actual_bodily_effect=round(recipient['comfort']-comfort_before,5)
        rest_after=giver['rest']
    ref=stable_id('aggregate_reproductive_care',{
        'world':world['id'],'giver':a,'recipient':r,
        'source':proc['source_ref'],'start':start,'days':days})
    row={
        'id':ref,'start_clock':start,'end_clock':start+days,
        'site':site,'giver':a,'recipient':r,
        'source_ref':proc['source_ref'],
        **({'managed_dependent_care_grant_ref':proc['managed_dependent_care_grant_ref']} if proc.get('managed_dependent_care_grant_ref') else {}),
        **({'supplemental_guardian_care_release_ref':claim['supplemental_guardian_care_release_ref']} if reserve is not None and claim.get('supplemental_guardian_care_release_ref') else {}),
        'modeled_labor_hours':round(hours*coverage,3),
        'proposed_labor_hours':round(hours,3),
        'uncovered_modeled_labor_hours':round(hours*(1-coverage),3),
        'giver_rest_before':rest_before,'giver_rest_after':rest_after,
        **({'simultaneous_reserve_claim_ref':claim_key(proc),
            'reserve_receipt_ref':reserve['actors'][a]['id']} if reserve is not None else {}),
        'nominal_giver_rest_expenditure_model':nominal_fatigue,
        'giver_rest_expenditure_model':fatigue,
        'recipient_comfort_effect_model':actual_bodily_effect,
        'modeled_proposed_relief_before_bodily_saturation':nominal_benefit,
        'modeled_supported_relief_before_bodily_saturation':benefit,
        'coverage_not_inferred_as_refusal_or_unchosen_care':True,
        'wage_opportunity_cost':'NOT_INFERRED_FROM_CARE_ALONE',
        'unprovided_other_care':'UNKNOWN',
        'actor_gratitude_or_love':'NOT_INFERRED',
        'no_individually_observed_care_events':True,
        'grade':'SOURCEFREE_QUALIFIED_AGGREGATE_CARE'}
    world.setdefault('reproductive_labor_periods',[]).append(row)
    # History must be available to the recipient's next psychic reader; the
    # caregiver's world labor cost is NOT automatically a child's conscious
    # attribution of where comfort came from.
    conserve_received_period_care(actors[r],row)
    return row


def _plan_wages(world, processes, start, days, *, additional_claims=()):
    """Settle simultaneous coarse claims against each employer's finite cash.

    Reuse the existing scarce-claim allocator at five decimal places.
    Provisional unordered aggregate settlement, not a justice or payroll law.
    """
    from .world import _cash_amount
    pools={};seen=set()
    for proc in processes:
        if proc['kind']!='QUALIFIED_WAGE_LABOR':continue
        a=proc['actor'];site=proc['location']
        controller=world['sites'][site]['controller']
        wage=_cash_amount(world['institutions'][controller]['wage'],'AGGREGATE_WAGE')
        hours=proc['hours_per_active_day']*proc['provisional_exposure_fraction']*days
        owed=round(hours/8*wage,5)
        _cash_amount(owed,'AGGREGATE_WAGE_DUE')
        ref=stable_id('aggregate_wage_work',{'world':world['id'],'worker':a,
                    'controller':controller,'source':proc['source_ref'],
                    'start':start,'days':days})
        if ref in seen:raise ValueError('HISTORICAL_TIME_DUPLICATE_WAGE_CLAIM')
        seen.add(ref)
        regime=world.get('work_regimes',{}).get(site)
        claim={'id':ref,'requested_units':str(Decimal(str(owed))),
               'worker':a,'controller':controller,'source_ref':proc['source_ref'],
               'regime_ref':regime['id'] if regime else None}
        pools.setdefault(controller,[]).append(claim)
    for claim in additional_claims:
        if claim['id'] in seen:raise ValueError('HISTORICAL_TIME_DUPLICATE_CASH_CLAIM')
        seen.add(claim['id']);pools.setdefault(claim['controller'],[]).append(claim)
    planned={}
    for controller,claims in sorted(pools.items()):
        cash=_cash_amount(world['accounts'].get(controller,0),'AGGREGATE_EMPLOYER_BALANCE')
        paid={claim['id']:amount for claim,amount in _allocate(Decimal(str(cash)),claims)}
        for claim in claims:
            planned[claim['id']]={**claim,'paid':float(paid.get(claim['id'],Decimal(0))),
                                 'simultaneous_claim_count':len(claims),
                                 'employer_opening_balance':cash}
    return planned


def _work(world,actors,proc,start,days,plan,*,reserve=None):
    a=proc['actor'];site=proc['location']
    actual_site=world['sites'][site]
    controller=actual_site['controller']
    institution=world['institutions'][controller]
    from .world import _cash_amount,_exact_material_delta
    hours=proc['hours_per_active_day']*proc[
        'provisional_exposure_fraction']*days
    ref=stable_id('aggregate_wage_work',{'world':world['id'],'worker':a,
                  'controller':controller,'source':proc['source_ref'],
                  'start':start,'days':days})
    claim=plan[ref]
    owed=float(Decimal(claim['requested_units']))
    paid=claim['paid']
    unpaid=round(owed-paid,5)
    cash=_cash_amount(world['accounts'].get(controller,0),'AGGREGATE_EMPLOYER_BALANCE')
    worker_cash=_cash_amount(world['accounts'].get(a,0),'AGGREGATE_WORKER_BALANCE')
    employer_after=_exact_material_delta(cash,-paid,'AGGREGATE_EMPLOYER_PAYMENT')
    worker_after=_exact_material_delta(worker_cash,paid,'AGGREGATE_WORKER_PAYMENT')
    # The source-qualified activity consumes bodily capacity even if the
    # controller cannot pay. Hours reserved outside modeled activity are
    # not actual rest. Use the existing care model's provisional hourly
    # coefficient, without its per-period cap (which would make wage
    # load depend on arbitrary partition). This is not a medical rate.
    body=actors[a]['body']
    from .organism import eligible
    eligible(body,'WAIT')  # validate; do not equate a period with a micro-act
    rest_before=body['rest']
    nominal_load=round(hours*.00012,5)
    rest_after=round(max(0.,rest_before-nominal_load),5)
    if reserve is None:
        body['rest']=rest_after
        realized=round(rest_before-rest_after,5)
    else:
        bodily_claim=reserve['claims'][claim_key(proc)]
        rest_before=bodily_claim['rest_before'];rest_after=bodily_claim['rest_after']
        realized=bodily_claim['realized_rest_expenditure_model']
    world['accounts'][controller]=employer_after
    world['accounts'][a]=worker_after
    row={
        'id':ref,'source_ref':proc['source_ref'],
        'start_clock':start,'end_clock':start+days,
        'worker':a,'controller':controller,'site':site,
        'modeled_labor_hours':round(hours,3),
        'worker_rest_before_modeled_work':rest_before,
        'worker_rest_after_modeled_work':rest_after,
        'worker_rest_expenditure_model':realized,
        **({'simultaneous_reserve_claim_ref':claim_key(proc),
            'reserve_receipt_ref':reserve['actors'][a]['id'],
            'reserve_shortfall_does_not_void_source_qualified_wage':True} if reserve is not None else {}),
        'nominal_bodily_load_model':nominal_load,
        'rest_recovery_in_unmodeled_hours':'NOT_INFERRED',
        'wage_due_sourcefree_model':owed,
        'actual_paid_model':paid,'wage_arrears':unpaid,
        'work_regime_ref':claim['regime_ref'],
        **({'aggregate_work_capacity':copy(proc['aggregate_work_capacity'])}
           if proc.get('aggregate_work_capacity') else {}),
        'allocation_policy':'PROPORTIONAL_UNORDERED_AGGREGATE_WAGE_CLAIMS_R1',
        'simultaneous_employer_claim_count':claim['simultaneous_claim_count'],
        'employer_opening_balance_model':claim['employer_opening_balance'],
        **({'contribution_operation':'SING','remunerated_wage_opening':copy(proc['remunerated_wage_opening']),
            'no_individual_singing_events_or_additional_practice_dose':True} if proc.get('remunerated_wage_opening') else {}),
        'physical_goods_output':'NOT_INFERRED_WITHOUT_MATERIAL_PRODUCTION_MODEL',
        'worker_control_of_output':'NOT_CONFERRED_BY_WAGE',
        'no_observed_individual_work_events':True,
        'grade':'SOURCEFREE_QUALIFIED_AGGREGATE_WAGE'}
    world.setdefault('wage_labor_periods',[]).append(row)
    if unpaid>0:
        from .labor_dependency import retain_wage_arrears,ARREARS_POLICY
        regime=world.get('work_regimes',{}).get(site)
        retain_wage_arrears(world,{'aggregate_labor_ref':ref,'worker':a,'controller':controller,
            'amount':unpaid,'period_end_clock':start+days,
            **({'site':site} if regime and regime.get('arrears_repayment_policy')==ARREARS_POLICY else {})},regime)
    return row


def apply_period_allocation(world,actors,allocation):
    """Actual world/bodily result for one already-qualified history window.

    Caller uses copy-on-write ledger; call once per registered period.
    Results do NOT automatically become conscious autobiographical memories.
    """
    if allocation.get('grade')!=GRADE:
        raise ValueError('HISTORICAL_TIME_UNQUALIFIED_ALLOCATION')
    start=allocation['start_clock'];days=allocation['days']
    if world['clock']!=start:
        raise ValueError('HISTORICAL_TIME_WORLD_ADVANCED_BEFORE_SETTLEMENT')
    ref=stable_id('historical_time_allocation',{
        'world':world['id'],'start':start,'days':days,
        'processes':allocation['qualified'],
        **({'structurally_withheld_processes':allocation['structurally_withheld_processes']}
           if allocation.get('structurally_withheld_processes') else {}),
        **({'bodily_withheld_processes':allocation['bodily_withheld_processes']}
           if allocation.get('bodily_withheld_processes') else {}),
        **({'situationally_withheld_processes':allocation['situationally_withheld_processes']}
           if allocation.get('situationally_withheld_processes') else {})})
    if any(r.get('id')==ref for r in
           world.get('historical_time_allocations',[])):
        raise ValueError('HISTORICAL_TIME_DUPLICATE_SETTLEMENT')
    care=[];wages=[];practice_loads=[];project_loads=[];lived_practice_by_actor={}
    opening_cash=copy(world['accounts'])
    supplemental=plan_supplemental_feeding(world,actors,allocation)
    reserve=plan_reserve(world,actors,allocation,supplemental=supplemental)
    from .dependent_care import plan_guardian_care_release
    guardian_release=plan_guardian_care_release(world,allocation,reserve)
    if guardian_release:
        reserve=plan_reserve(world,actors,allocation,supplemental=supplemental,guardian_release=guardian_release)
        if plan_guardian_care_release(world,allocation,reserve)!=guardian_release:raise ValueError('SUPPLEMENTAL_CARE_SUPPORT_CHANGED_DURING_ALLOCATION')
    from .released_care_time import validate_time_uses
    validate_time_uses(allocation,guardian_release)
    from .care_compensation import plan_period_claims,settle_period
    wage_plan=_plan_wages(world,allocation['qualified'],start,days,additional_claims=plan_period_claims(world,allocation,reserve))
    # Stable processing is not a claim about historical chronological order.
    for proc in sorted(allocation['qualified'],key=claim_key):
        if proc['kind']=='QUALIFIED_REPRODUCTIVE_CARE':
            row=_care(world,actors,proc,start,days,reserve=reserve);care.append(row)
            settle_period(world,row,wage_plan.get(row['id']))
        elif proc['kind']=='QUALIFIED_WAGE_LABOR':
            wages.append(_work(world,actors,proc,start,days,wage_plan,reserve=reserve))
        elif proc.get('practice_project_ref') is not None:
            body=actors[proc['actor']]['body']
            hours=proc['hours_per_active_day']*proc['provisional_exposure_fraction']*days
            claim=reserve['claims'][claim_key(proc)];before=claim['rest_before']
            project_loads.append({'actor':proc['actor'],'operation':proc['operation'],
                'source_ref':proc['source_ref'],'practice_project_ref':proc['practice_project_ref'],
                'project_exercise_ref':proc['project_exercise_ref'],
                'modeled_hours':round(hours,5),'rest_before':before,'rest_after':claim['rest_after'],
                'simultaneous_reserve_claim_ref':claim['id'],
                'realized_rest_expenditure_model':claim['realized_rest_expenditure_model'],
                'not_observed_daily_events':True,'not_motive_fulfillment':True,'grade':GRADE})
        elif proc.get('preproject_exercise_ref') is not None:
            body=actors[proc['actor']]['body']
            hours=proc['hours_per_active_day']*proc['provisional_exposure_fraction']*days
            claim=reserve['claims'][claim_key(proc)];before=claim['rest_before']
            practice_loads.append({'actor':proc['actor'],'operation':proc['operation'],
                'source_ref':proc['source_ref'],'preproject_exercise_ref':proc['preproject_exercise_ref'],
                'modeled_hours':round(hours,5),'rest_before':before,
                'rest_after':body['rest'],'not_observed_daily_events':True,'grade':GRADE})
        elif (proc['kind']=='QUALIFIED_ROUTINE_PRACTICE' and
              (proc.get('source_registry_confirmation') or {}).get('source_grade')==LIVED_CLASS):
            # Acquired independent practice claims pay a bodily cost, not
            # just an abstract opportunity cost. Unmatched/withheld claims
            # never reach this owner. Combine each body's claims once so
            # input ordering cannot alter rounding or saturating rest.
            hours=proc['hours_per_active_day']*proc['provisional_exposure_fraction']*days
            lived_practice_by_actor.setdefault(proc['actor'],[]).append({
                'source_ref':proc['source_ref'],'operation':proc['operation'],
                'modeled_hours':round(hours,5),
                'nominal_rest_expenditure_model':hours*.00012,
                'simultaneous_reserve_claim_ref':claim_key(proc),
                'realized_rest_expenditure_model':reserve['claims'][claim_key(proc)]['realized_rest_expenditure_model'],
                **({'reciprocal_routine_pair_ref':proc['reciprocal_routine_pair_ref']}
                   if proc.get('reciprocal_routine_pair_ref') else {}),
                **({'plural_routine_group_ref':proc['plural_routine_group_ref']}
                   if proc.get('plural_routine_group_ref') else {})})
    lived_practice_loads=[]
    for aid,claims in sorted(lived_practice_by_actor.items()):
        claims.sort(key=lambda c:c['source_ref'])
        body=reserve['actors'][aid];before=body['rest_before']
        nominal=math.fsum(c['nominal_rest_expenditure_model'] for c in claims)
        lived_practice_loads.append({
            'id':stable_id('lived_practice_load',{'allocation':ref,'actor':aid}),
            'actor':aid,'claims':claims,
            'modeled_hours':round(math.fsum(c['modeled_hours'] for c in claims),5),
            'nominal_rest_expenditure_model':nominal,
            'realized_rest_expenditure_model':round(math.fsum(c['realized_rest_expenditure_model'] for c in claims),5),
            'rest_before':before,'rest_after':body['rest_after'],
            'not_observed_daily_events':True,'not_a_measured_physiological_law':True,
            'grade':GRADE})
    provisioned=settle_provisioning(world,actors,allocation,supplemental=supplemental)
    purchased=settle_period_purchases(world,actors,allocation,opening_cash,reserve=reserve)
    production_refs=settle_period_food_production(world,wages,allocation)
    recovery_production_refs=[w['recovery_production']['id'] for w in wages if 'recovery_production' in w]
    stock_periods=settle_controllerless_stock_period(world,actors,allocation,reserve)
    commit_reserve(actors,reserve)
    recovery=settle_rest_recovery(world,actors,allocation,reserve,ref)
    from .bodily_vulnerability import settle_work_period
    bodily_rows=settle_work_period(world,actors,wages,start,days)
    receipt={
        'id':ref,'start_clock':start,'end_clock':start+days,
        'actor_hour_claims_per_day':copy(
            allocation['actor_active_hour_claim_per_day']),
        'free_hours_per_day_after_modeled_claims':copy(
            allocation['unmodeled_free_hours_per_day']),
        **({'preproject_practice_loads':practice_loads} if practice_loads else {}),
        **({'project_practice_loads':project_loads} if project_loads else {}),
        **({'lived_practice_loads':lived_practice_loads} if lived_practice_loads else {}),
        **({'rest_recovery_periods':recovery} if recovery else {}),
        'simultaneous_body_reserves':list(reserve['actors'].values()),
        'simultaneous_body_reserve_claims':sorted(reserve['claims'].values(),key=lambda r:r['id']),
        'reserve_model_not_a_warrant_to_void_material_claims_or_acquired_practice':True,
        'care_period_refs':[x['id'] for x in care],
        **({'guardian_release_time_uses':copy(allocation['guardian_release_time_uses'])} if allocation.get('guardian_release_time_uses') else {}),
        **({'supplemental_guardian_care_releases':sorted(guardian_release.values(),key=lambda q:q['id'])} if guardian_release else {}),
        **({'care_compensation_period_refs':[x['care_compensation']['id'] for x in care if 'care_compensation' in x]} if any('care_compensation' in x for x in care) else {}),
        'wage_period_refs':[x['id'] for x in wages],
        **({'remunerated_wage_period_witnesses':[{'wage_ref':x['id'],'wage_digest':digest(x),
            'source_ref':x['source_ref'],'opening_basis_ref':x['remunerated_wage_opening']['id'],
            'reserve_claim_ref':x['simultaneous_reserve_claim_ref']} for x in wages if x.get('contribution_operation')=='SING']} if any(x.get('contribution_operation')=='SING' for x in wages) else {}),
        **({'controllerless_stock_period_refs':[x['id'] for x in stock_periods]} if stock_periods else {}),
        **({'bodily_material_effect_refs':[x['id'] for x in bodily_rows]} if bodily_rows else {}),
        **({'food_production_period_refs':production_refs} if production_refs else {}),
        **({'recovery_production_period_refs':recovery_production_refs} if recovery_production_refs else {}),
        'material_feeding_period_refs':[x['id'] for x in provisioned if not x.get('self_meal')],
        'material_feeding_shortfall_refs':[
            x['id'] for x in provisioned if not x.get('self_meal') and x['uncovered_food_units']>0],
        **({'material_self_meal_period_refs':[x['id'] for x in provisioned if x.get('self_meal')],
            'material_self_meal_shortfall_refs':[x['id'] for x in provisioned
                 if x.get('self_meal') and x['uncovered_food_units']>0]}
           if any(x.get('self_meal') for x in provisioned) else {}),
        **({'material_purchase_period_refs':[x['id'] for x in purchased]} if purchased else {}),
        'source_qualified_process_refs':[
            x['source_ref'] for x in allocation['qualified']],
        'support_downgraded_to_unresolved_indices':copy(
            allocation['support_downgraded_to_unresolved_indices']),
        **({'structurally_withheld_processes':copy(allocation['structurally_withheld_processes'])}
           if allocation.get('structurally_withheld_processes') else {}),
        **({'bodily_withheld_processes':copy(allocation['bodily_withheld_processes'])}
           if allocation.get('bodily_withheld_processes') else {}),
        **({'situationally_withheld_processes':copy(allocation['situationally_withheld_processes'])}
           if allocation.get('situationally_withheld_processes') else {}),
        'absent_high_resolution_scenes':'NOT_DEEMED_TO_HAVE_OCCURRED',
        'work_and_care_bearer_differentiation':True,
        'not_a_human_time_use_or_developmental_law':True,
        'grade':GRADE}
    world.setdefault('historical_time_allocations',[]).append(receipt)
    return receipt


def qualified_routine_time_obstruction(world,period_ref,source_ref):
    """Read actual competing material claims from the existing period owner.

    Analyst-only join; neither a new history nor the actor's appraisal. A
    qualified proposal denied by competing time claims is not a lived failed
    act. Its counterpart can lose the joint course without having any such
    competing obligation of their own.
    """
    def one(rows):return rows[0] if len(rows)==1 else None
    p=one([r for r in world.get('historical_periods',[]) if r.get('id')==period_ref])
    if not p:return None
    a=one([r for r in world.get('historical_time_allocations',[]) if r.get('id')==p.get('qualified_material_time_allocation_ref')])
    if not a or (a.get('start_clock'),a.get('end_clock'))!=(p.get('start'),p.get('end')):return None
    withheld=p.get('situationally_withheld_processes',[])
    if withheld!=a.get('situationally_withheld_processes',[]):return None
    row=one([q for q in withheld if q.get('source_ref')==source_ref])
    if not row:return None
    def direct(q):
        if q.get('reason')!='UNRESOLVED_COMPETING_ROUTINE_TIME_CLAIMS':return None
        terms=q.get('competing_time_claims')
        if not isinstance(terms,list) or not terms:return None
        aid=q['actor'];total=sum(t['hours_per_day'] for t in terms)
        if (abs(total-q['total_modeled_actor_hours_claimed_per_day'])>1e-6
                or total<=ACTIVE_HOURS or q['daily_active_hour_ceiling']!=ACTIVE_HOURS):return None
        if len({t['source_ref'] for t in terms})!=len(terms):return None
        facts=[]
        for t in terms:
            candidates=[x for x in p['processes'] if x['source_ref']==t['source_ref'] and x['actor']==aid]
            denied=[x for x in withheld if x.get('source_ref')==t['source_ref'] and x.get('actor')==aid]
            if len(candidates)+len(denied)!=1:return None
            proc=candidates[0] if candidates else denied[0]['proposed_routine']
            if (proc['kind']!=t['kind'] or abs(proc['hours_per_active_day']*proc['provisional_exposure_fraction']-t['hours_per_day'])>1e-8):return None
            if candidates and t['source_ref'] not in a['source_qualified_process_refs']:return None
            fact={**copy(t),'disposition':'SETTLED_PROCESS' if candidates else 'WITHHELD_PROPOSAL'}
            if candidates and t['kind']=='QUALIFIED_WAGE_LABOR':
                w=one([x for x in world.get('wage_labor_periods',[]) if x.get('source_ref')==t['source_ref']
                    and x.get('worker')==aid and x.get('id') in a['wage_period_refs']
                    and (x.get('start_clock'),x.get('end_clock'))==(p['start'],p['end'])])
                if not w:return None
                fact.update(wage_period_ref=w['id'],actual_paid=w['actual_paid_model'],owed=w['wage_arrears'])
            if candidates and t['kind']=='QUALIFIED_REPRODUCTIVE_CARE':
                c=one([x for x in world.get('reproductive_labor_periods',[]) if x.get('source_ref')==t['source_ref']
                    and x.get('giver')==aid and x.get('id') in a['care_period_refs']
                    and (x.get('start_clock'),x.get('end_clock'))==(p['start'],p['end'])])
                if not c:return None
                fact.update(care_period_ref=c['id'],actual_modeled_labor_hours=c['modeled_labor_hours'])
            facts.append(fact)
        if not any(t['source_ref']==q['source_ref'] and t['disposition']=='WITHHELD_PROPOSAL' for t in facts):return None
        return {'actor':aid,'source_ref':q['source_ref'],'competing_claims':facts}
    try:
        if row['reason']=='UNRESOLVED_COMPETING_ROUTINE_TIME_CLAIMS':
            causes=[direct(row)]
        elif row['reason']=='RECIPROCAL_COUNTERPART_TIME_UNRESOLVED':
            refs=row.get('obstructing_counterpart_source_refs',[])
            if not refs or len(set(refs))!=len(refs):return None
            causes=[]
            for ref in refs:
                q=one([x for x in withheld if x['source_ref']==ref])
                if not q or q['actor']==row['actor']:return None
                own=row['proposed_routine'];other=q['proposed_routine']
                if not any(own.get(k) and own[k]==other.get(k) for k in ('reciprocal_routine_pair_ref','plural_routine_group_ref')):return None
                causes.append(direct(q))
        else:return None
        if not causes or any(q is None for q in causes):return None
        return {'period_ref':p['id'],'allocation_ref':a['id'],'actor':row['actor'],'source_ref':source_ref,
            'reason':row['reason'],'actual_competing_time_sources':causes,
            'not_actor_receipt_or_motive_or_alienation':True}
    except (KeyError,TypeError,ValueError,ArithmeticError):return None
