"""Low-cost historical density with **no fictitious microevent receipts**."""
from .types import stable_id, GRADE, copy
from .organism import mature
from .material_objects import advance_material_wear
from .mediated_efficacy import conserve_compressed_practice
from .historical_social_reproduction import (
    qualify_period_allocation, apply_period_allocation)
from .period_reserve import claim_key, supporter_claim_key


def passage(world,actors,days,processes=None):
    if type(days) is not int or days<1 or days>3650:raise ValueError('UNSUPPORTED_TIME_PASSAGE')
    processes=copy(processes or [])
    start=world['clock']
    # Explicitly 'QUALIFIED_*' material histories require an *entire-actor*
    # budget before any body, world or developmental mutation. Legacy
    # non-time scope-change processes remain governed by their prior reader.
    qualified=[p for p in processes if isinstance(p,dict)
               and type(p.get('kind')) is str and
               p['kind'].startswith('QUALIFIED_')]
    allocation=qualify_period_allocation(
        world,actors,qualified,start,days)
    effective_iter=iter(allocation['qualified'])
    held={p['input_index'] for k in ('structurally_withheld_processes',
                                     'bodily_withheld_processes','situationally_withheld_processes')
          for p in allocation.get(k,[])}
    effective_processes=[];qindex=0
    for p in processes:
        if isinstance(p,dict) and type(p.get('kind')) is str and p['kind'].startswith('QUALIFIED_'):
            if qindex not in held:effective_processes.append(next(effective_iter))
            qindex+=1
        else:effective_processes.append(p)
    # Retain the sourced proposal and settle material expenditures before
    # deriving the separate effective practice dose. Age alone cannot create
    # practice and a reserve shortfall cannot cancel independently sourced pay.
    for a in actors.values():
        mature(a,days)
        b=a['body']
        b['nutrition']=min(b['nutrition'],round(max(.12,b['nutrition']-.0008*days),4))
        b['rest']=min(b['rest'],round(max(.15,b['rest']-.00035*days),4))
    allocation_receipt=apply_period_allocation(world,actors,allocation)
    claims={r['id']:r for r in allocation_receipt['simultaneous_body_reserve_claims']}
    practices=[p for p in effective_processes if type(p) is dict and p.get('kind')=='QUALIFIED_ROUTINE_PRACTICE']
    practice_evidence=[];dose_receipts=[]
    for process in practices:
        own=claims[claim_key(process)]
        required=[own]
        if process.get('mode')=='ASSISTED_COMPONENT_PRACTICE':
            required.append(claims[supporter_claim_key(process)])
        # Matched joint routines consume both/all independently qualified
        # bodies. One person's reserve cannot stand in for another's.
        for group_field in ('reciprocal_routine_pair_ref','plural_routine_group_ref'):
            group=process.get(group_field)
            if group is not None:
                required.extend(claims[claim_key(p)] for p in practices
                                if p is not process and p.get(group_field)==group)
        coverage=min(c['reserve_coverage'] for c in required)
        source_fraction=process['provisional_exposure_fraction']
        effective_fraction=source_fraction*coverage
        record={'actor':process['actor'],'operation':process['operation'],
            'source_ref':process['source_ref'],'start_clock':start,'end_clock':start+days,
            'source_qualified_exposure_fraction':source_fraction,
            'supported_exposure_fraction':effective_fraction,
            'source_qualified_hours':round(days*source_fraction*process['hours_per_active_day'],5),
            'supported_hours':round(days*effective_fraction*process['hours_per_active_day'],5),
            'own_reserve_claim_ref':own['id'],
            'required_reserve_claim_refs':sorted({c['id'] for c in required}),
            'no_individual_practice_events_or_competence_inferred':True,'grade':GRADE}
        record['id']=stable_id('supported_period_practice',record)
        if effective_fraction>0:
            effective={**process,'provisional_exposure_fraction':effective_fraction}
            receipt=conserve_compressed_practice(actors[process['actor']],effective,start,days)
            if receipt and not receipt.get('already_recorded'):
                receipt['source_qualified_exposure_fraction']=source_fraction
                receipt['supported_exposure_fraction']=effective_fraction
                receipt['supported_period_practice_ref']=record['id']
                practice_evidence.append(receipt['id'])
                record['actual_practice_exposure_ref']=receipt['id']
        dose_receipts.append(record)
    # Recompute the existing age+exercise floor, not a second age advance.
    for a in actors.values():mature(a,0)
    allocation_receipt['supported_practice_doses']=dose_receipts
    # The world changes independently of narrated or actor-initiated
    # microevents. Do not manufacture a daily series of fictitious repairs.
    material_wear=advance_material_wear(world,days,start)
    world['clock']+=days
    from .institutional_reproduction import settle_finite_hall_window
    settle_finite_hall_window(world)
    from .continuity_clock import settle_human_offer_deadlines, settle_meeting_deadlines
    elapsed_human_windows=settle_human_offer_deadlines(world)
    elapsed_meetings=settle_meeting_deadlines(world)
    period={'id':stable_id('period',{'world':world['id'],'start':start,'days':days,'processes':processes}),
       'start':start,'end':world['clock'],'resolution':'AGGREGATE_MODELED',
       'processes':effective_processes,
       **({'structurally_withheld_processes':copy(allocation_receipt['structurally_withheld_processes'])}
          if allocation_receipt.get('structurally_withheld_processes') else {}),
       **({'bodily_withheld_processes':copy(allocation_receipt['bodily_withheld_processes'])}
          if allocation_receipt.get('bodily_withheld_processes') else {}),
       **({'situationally_withheld_processes':copy(allocation_receipt['situationally_withheld_processes'])}
          if allocation_receipt.get('situationally_withheld_processes') else {}),
       **({'elapsed_human_offer_commitment_refs':elapsed_human_windows}
          if elapsed_human_windows else {}),
       **({'elapsed_meeting_refs':elapsed_meetings} if elapsed_meetings else {}),
       'qualified_material_time_allocation_ref':allocation_receipt['id'],
       'care_period_refs':allocation_receipt['care_period_refs'],
       'wage_period_refs':allocation_receipt['wage_period_refs'],
       'material_feeding_period_refs':allocation_receipt[
           'material_feeding_period_refs'],
       'material_feeding_shortfall_refs':allocation_receipt[
           'material_feeding_shortfall_refs'],
       **({'preproject_practice_loads':allocation_receipt['preproject_practice_loads']}
          if allocation_receipt.get('preproject_practice_loads') else {}),
       **({'project_practice_loads':allocation_receipt['project_practice_loads']}
          if allocation_receipt.get('project_practice_loads') else {}),
       **({'lived_practice_loads':allocation_receipt['lived_practice_loads']}
          if allocation_receipt.get('lived_practice_loads') else {}),
       **({'material_self_meal_period_refs':allocation_receipt['material_self_meal_period_refs'],
           'material_self_meal_shortfall_refs':allocation_receipt['material_self_meal_shortfall_refs']}
          if allocation_receipt.get('material_self_meal_period_refs') else {}),
       **({'material_purchase_period_refs':allocation_receipt['material_purchase_period_refs']}
          if allocation_receipt.get('material_purchase_period_refs') else {}),
       **({'rest_recovery_refs':[r['id'] for r in allocation_receipt['rest_recovery_periods']]}
          if allocation_receipt.get('rest_recovery_periods') else {}),
       'actor_time_claims':allocation_receipt['actor_hour_claims_per_day'],
       'material_object_condition_process_refs':[r['id'] for r in material_wear],
       'qualified_aggregate_practice_refs':practice_evidence,
       'supported_practice_doses':copy(dose_receipts),
       'cannot_warrant':'UNRECORDED_SPECIFIC_OCCURRENCE',
       'grade':GRADE}
    from .routine_sources import conserve_routine_period
    conserve_routine_period(world,actors,period,allocation_receipt)
    world['historical_periods'].append(period)
    return period
