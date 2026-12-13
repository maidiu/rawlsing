"""Explicit optional solo courses using actually supported released care time.

The source envelope is independently qualified by the incumbent period owner.
No spare hours are carried to another interval, no course is chosen here, and
no time from mere consent or unsupported care is credited. This is an unordered
sourcefree model, not a claim of daily scheduling or psychological desire.
"""
from decimal import Decimal
from .types import copy,stable_id,digest,GRADE
from .period_reserve import claim_key,plan_reserve


def joint_ref(proc):
    return proc.get('plural_routine_group_ref') or proc.get('reciprocal_routine_pair_ref')


def course_slot(proc):
    return (proc['actor'],proc['kind'],proc.get('operation') if proc['kind']=='QUALIFIED_ROUTINE_PRACTICE' else None)


def _row(proc,releases,start,days,group=None):
    own=sorted((q for q in releases.values() if q['guardian']==proc['actor'] and q['site']==proc['location']),key=lambda q:q['id'])
    # A private statement has one program authority; do not silently assign
    # one course to several independent institutions.
    if len({q['program_digest'] for q in own})>1:return None
    available=sum((Decimal(str(q['released_guardian_hours_not_reallocated'])) for q in own),Decimal(0))
    group=[proc] if group is None else group
    def dose(p):return Decimal(str(p['hours_per_active_day']))*Decimal(str(p['provisional_exposure_fraction']))*days
    amount=dose(proc);total=sum((dose(p) for p in group),Decimal(0))
    if (amount<=0 or total>available or any(dose(p)<=0 for p in group)
            or any(p['actor']!=proc['actor'] or p['location']!=proc['location'] for p in group)):return None
    row={'actor':proc['actor'],'site':proc['location'],'source_ref':proc['source_ref'],'course_claim_ref':claim_key(proc),
         'start_clock':start,'end_clock':start+days,'release_refs':[q['id'] for q in own],
         'gross_released_hours':float(available),'explicit_course_hours':float(amount),
         'unused_released_hours':float(available-total),'not_individual_daily_acts_or_automatic_reallocation':True,'grade':GRADE}
    if len(group)>1:row.update(coallocated_course_claim_refs=sorted(claim_key(p) for p in group),total_explicit_course_hours=float(total))
    if proc.get('release_course_option_ref'):row['release_course_option_ref']=proc['release_course_option_ref']
    if proc.get('release_course_election_basis'):row['release_course_election_basis_digest']=digest(proc['release_course_election_basis'])
    row['id']=stable_id('guardian_release_time_use',row);return row


def qualify_contingent_courses(world,actors,baseline,contingent,hours,start,days,ceiling):
    from .organism import mature
    from .dependent_care import plan_guardian_care_release
    from .material_provisioning import plan_supplemental_feeding
    projected=copy(actors)
    for a in projected.values():
        mature(a,days);b=a['body'];b['nutrition']=min(b['nutrition'],round(max(.12,b['nutrition']-.0008*days),4));b['rest']=min(b['rest'],round(max(.15,b['rest']-.00035*days),4))
    allocation={'qualified':baseline,'start_clock':start,'days':days}
    supplemental=plan_supplemental_feeding(world,projected,allocation)
    reserve=plan_reserve(world,projected,allocation,supplemental=supplemental)
    releases=plan_guardian_care_release(world,allocation,reserve)
    # The candidate cannot also be a delegated provider: no circular funding
    # of its own time by altering the reserve that makes the release possible.
    providers={p['actor'] for p in baseline if p.get('managed_dependent_care_grant_ref') and p['kind']=='QUALIFIED_REPRODUCTIVE_CARE'}
    # Ordinary counterparts spend their own available hours. If any member
    # cannot stand, withhold the complete particular group, not a solo proxy.
    rejected=set();groups={};ordinary={};by_group={}
    for i,p,lived,dose in contingent:
        if p.get('contingent_on_guardian_release'):groups.setdefault(p['actor'],[]).append(p)
        else:ordinary[p['actor']]=ordinary.get(p['actor'],0.)+dose
        if joint_ref(p):by_group.setdefault(joint_ref(p),[]).append(i)
    for i,p,lived,dose in contingent:
        a=p['actor']
        if a in providers or (p.get('contingent_on_guardian_release') and _row(p,releases,start,days,groups[a]) is None) or hours.get(a,0)+ordinary.get(a,0)>ceiling+1e-9:
            rejected.add(i)
    by_index={i:p for i,p,_,_ in contingent}
    for members in by_group.values():
        # The first reciprocal realization is deliberately bounded to two
        # independently selected singing courses. No reciprocal care or
        # institutional opening is silently turned into cultural time.
        pair=by_index[members[0]].get('reciprocal_routine_pair_ref')
        if pair and (len(members)!=2 or any(by_index[i].get('operation')!='SING' for i in members)):
            rejected.update(members)
        if rejected.intersection(members):rejected.update(members)
    surviving={}
    for i,p,_,_ in contingent:
        if i not in rejected and p.get('contingent_on_guardian_release'):surviving.setdefault(p['actor'],[]).append(p)
    admitted=[];denied=[];rows=[]
    for i,p,lived,dose in contingent:
        if i in rejected:
            denied.append((i,p,'ACTUAL_GUARDIAN_RELEASE_INSUFFICIENT'));continue
        if p.get('contingent_on_guardian_release'):
            row=_row(p,releases,start,days,surviving[p['actor']])
            if row is None:raise ValueError('GUARDIAN_RELEASE_ACTUAL_TIME_UNAVAILABLE')
            rows.append(row)
        admitted.append((i,p,lived,dose))
    return admitted,rows,denied


def validate_time_uses(allocation,releases):
    """Rebind the earlier admission to actual final reserve settlement."""
    rows=[];seen=set();sources=set();groups={};start=allocation['start_clock'];days=allocation['days']
    selected=[p for p in allocation['qualified'] if p.get('contingent_on_guardian_release')]
    for p in selected:
        key=course_slot(p)
        if key in seen or p['source_ref'] in sources:raise ValueError('GUARDIAN_RELEASE_DUPLICATE_COURSE')
        seen.add(key);sources.add(p['source_ref']);groups.setdefault(p['actor'],[]).append(p)
    for p in selected:
        row=_row(p,releases,start,days,groups[p['actor']])
        if row is None:raise ValueError('GUARDIAN_RELEASE_ACTUAL_TIME_UNAVAILABLE')
        rows.append(row)
    if rows!=allocation.get('guardian_release_time_uses',[]):raise ValueError('GUARDIAN_RELEASE_TIME_USE_DIVERGENCE')


def release_time_use_history(world,actors=None):
    """Recover exact uses from completed periods and their actual settlement.

    The original gross release is conserved; using it is a separate relation.
    A course's allocated time is not evidence of successful skill acquisition.
    """
    from .dependent_care import guardian_care_release_history
    from .ordinary_life import _nutrition_coverage
    from .routine_sources import REST_RECOVERY_KIND,LIVED_CLASS,SCENARIO_CLASS
    releases=guardian_care_release_history(world);out={}
    periods=world.get('historical_periods',[])
    for alloc in world.get('historical_time_allocations',[]):
        start=alloc['start_clock'];end=alloc['end_clock'];days=end-start
        if end>world['clock']:continue
        matches=[p for p in periods if p.get('qualified_material_time_allocation_ref')==alloc['id'] and (p['start'],p['end'])==(start,end)]
        if len(matches)!=1:raise ValueError('GUARDIAN_TIME_USE_PERIOD_SOURCE')
        period=matches[0];procs=[p for p in period['processes'] if p.get('contingent_on_guardian_release')]
        for p in period['processes']:
            if any(p.get(k) is not None for k in ('company_course_election_basis','company_course_option_ref','ordinary_own_course_election_basis','ordinary_own_course_option_ref')):
                from .release_course_election import validate_company_election,validate_ordinary_own_election
                validate_company_election(world,p,start,days);validate_ordinary_own_election(world,p,start,days)
        local={k:q for k,q in releases.items() if (q['start_clock'],q['end_clock'])==(start,end)}
        rows=alloc.get('guardian_release_time_uses',[])
        validate_time_uses({'qualified':procs,'start_clock':start,'days':days,'guardian_release_time_uses':rows},local)
        if period.get('guardian_release_time_use_refs',[])!=[q['id'] for q in rows]:raise ValueError('GUARDIAN_TIME_USE_PERIOD_DIVERGENCE')
        for p,q in zip(procs,rows):
            a=p['actor'];ref=p['source_ref'];source=world.get('routine_source_registry',{}).get(ref,{})
            if (source.get('id')!=ref or source.get('actor')!=a or source.get('location')!=p['location'] or source.get('kind')!=p['kind']
                    or source.get('evidence_class') not in (LIVED_CLASS,SCENARIO_CLASS) or not source['from_clock']<=start<end<=source['through_clock']
                    or p['hours_per_active_day']>source['max_hours_per_active_day'] or ref not in alloc['source_qualified_process_refs']):raise ValueError('GUARDIAN_TIME_USE_COURSE_SOURCE')
            if p.get('release_course_election_basis') is not None or q.get('release_course_election_basis_digest') is not None:
                from .release_course_election import validate_historical_election
                validate_historical_election(world,p,q,source,releases,out,actors)
            if p['kind']=='QUALIFIED_ROUTINE_PRACTICE':
                if p.get('mode')=='RECIPROCAL_COMPONENT_PRACTICE':
                    _validate_reciprocal_song(world,alloc,period,p,q)
                    if q['id'] in out:raise ValueError('GUARDIAN_TIME_USE_DUPLICATE')
                    out[q['id']]=q;continue
                if p.get('mode')=='PLURAL_COMPONENT_PRACTICE':
                    from .ordinary_life import resolve_plural_practice_application
                    actual=resolve_plural_practice_application(world,period['id'],ref)
                    if actual is None or source.get('evidence_class')!=LIVED_CLASS or p.get('operation')!='SING':raise ValueError('GUARDIAN_TIME_USE_ACTUAL_PLURAL_COURSE')
                    if q['id'] in out:raise ValueError('GUARDIAN_TIME_USE_DUPLICATE')
                    out[q['id']]=q;continue
                if p.get('mode')!='SOLO_COMPONENT_PRACTICE' or p.get('operation') not in ('SING','PRACTICE'):raise ValueError('GUARDIAN_TIME_USE_COURSE_SCOPE')
                claims=[c for c in alloc['simultaneous_body_reserve_claims'] if c['id']==q['course_claim_ref']]
                doses=[d for d in period['supported_practice_doses'] if d['own_reserve_claim_ref']==q['course_claim_ref']]
                if len(claims)!=1 or len(doses)!=1 or alloc['supported_practice_doses']!=period['supported_practice_doses']:raise ValueError('GUARDIAN_TIME_USE_ACTUAL_DOSE')
                c=claims[0];d=doses[0];fraction=p['provisional_exposure_fraction'];coverage=min(c['reserve_coverage'],_nutrition_coverage(d.get('required_nutrition_support',[]),[a],world,alloc,start,days))
                if ((c['actor'],c['source_ref'],c['kind'],c['modeled_hours'])!=(a,ref,p['kind'],round(q['explicit_course_hours'],5))
                        or (d['actor'],d['source_ref'],d['operation'],d['start_clock'],d['end_clock'])!=(a,ref,p['operation'],start,end)
                        or d['required_reserve_claim_refs']!=[c['id']] or d['source_qualified_exposure_fraction']!=fraction
                        or d['supported_exposure_fraction']!=fraction*coverage or d['source_qualified_hours']!=round(q['explicit_course_hours'],5)
                        or d['supported_hours']!=round(days*fraction*coverage*p['hours_per_active_day'],5)
                        or d['id']!=stable_id('supported_period_practice',{k:v for k,v in d.items() if k not in ('id','actual_practice_exposure_ref')})):raise ValueError('GUARDIAN_TIME_USE_ACTUAL_DOSE')
            elif p['kind']==REST_RECOVERY_KIND:
                actual=[x for x in alloc.get('rest_recovery_periods',[]) if x['source_ref']==ref]
                if (source.get('evidence_class')!=LIVED_CLASS or len(actual)!=1 or actual[0]['id'] not in period.get('rest_recovery_refs',[])
                        or actual[0]['id']!=stable_id('period_rest_recovery',{'allocation':alloc['id'],'source':ref})
                        or (actual[0]['actor'],actual[0]['location'],actual[0]['start_clock'],actual[0]['end_clock'],actual[0]['modeled_hours'])!=(a,p['location'],start,end,q['explicit_course_hours'])):raise ValueError('GUARDIAN_TIME_USE_ACTUAL_RECOVERY')
                _validate_recovery_pool(alloc,period,a)
            elif p['kind']=='QUALIFIED_WAGE_LABOR':
                _validate_wage_course(world,alloc,period,p,q['course_claim_ref'],q['explicit_course_hours'])
            elif p['kind'] in ('QUALIFIED_SELF_MEAL','QUALIFIED_MATERIAL_FEEDING'):
                _validate_provision_course(world,alloc,period,p,q['course_claim_ref'],q['explicit_course_hours'])
            elif p['kind']=='QUALIFIED_FOOD_PURCHASE':
                _validate_purchase_course(world,alloc,period,p,q['course_claim_ref'],q['explicit_course_hours'])
            else:raise ValueError('GUARDIAN_TIME_USE_COURSE_SCOPE')
            if q['id'] in out:raise ValueError('GUARDIAN_TIME_USE_DUPLICATE')
            out[q['id']]=q
    return out



def _validate_recovery_pool(alloc,period,actor):
    """Reconstruct the incumbent bounded end-of-period recovery, not new energy."""
    from .routine_sources import REST_RECOVERY_KIND
    from .material_provisioning import _allocate,UNIT
    from decimal import ROUND_DOWN
    start=period['start'];end=period['end'];procs=[p for p in period['processes'] if p['kind']==REST_RECOVERY_KIND and p['actor']==actor]
    rows=[r for r in alloc.get('rest_recovery_periods',[]) if r['actor']==actor]
    reserves=[r for r in alloc['simultaneous_body_reserves'] if r['actor']==actor]
    if not rows or len(rows)!=len(procs) or len(reserves)>1:raise ValueError('GUARDIAN_TIME_USE_ACTUAL_RECOVERY')
    before=Decimal(str(reserves[0]['rest_after'] if reserves else rows[0]['rest_before_recovery']))
    if not 0<=before<=1:raise ValueError('GUARDIAN_TIME_USE_ACTUAL_RECOVERY')
    claims=[];expected={}
    for p in procs:
        ref=stable_id('period_rest_recovery',{'allocation':alloc['id'],'source':p['source_ref']})
        hours=Decimal(str(p['hours_per_active_day']))*Decimal(str(p['provisional_exposure_fraction']))*(end-start)
        nominal=(hours*Decimal('0.0015')).quantize(UNIT,rounding=ROUND_DOWN)
        if ref in expected:raise ValueError('GUARDIAN_TIME_USE_ACTUAL_RECOVERY')
        claims.append({'id':ref,'requested_units':str(nominal)});expected[ref]=(p,hours,nominal)
    amounts={r['id']:v for r,v in _allocate((Decimal(1)-before).quantize(UNIT,rounding=ROUND_DOWN),claims)}
    final=before+sum(amounts.values(),Decimal(0))
    if {r['id'] for r in rows}!=set(expected) or len({r['id'] for r in rows})!=len(rows):raise ValueError('GUARDIAN_TIME_USE_ACTUAL_RECOVERY')
    for r in rows:
        p,hours,nominal=expected[r['id']];actual=amounts.get(r['id'],Decimal(0))
        if (r['id'] not in period.get('rest_recovery_refs',[]) or r['source_ref']!=p['source_ref'] or r['location']!=p['location']
                or (r['start_clock'],r['end_clock'],r['modeled_hours'])!=(start,end,float(hours))
                or (r['nominal_rest_recovery_model'],r['actual_rest_recovery_model'],r['unused_recovery_headroom_limited'])!=(float(nominal),float(actual),float(nominal-actual))
                or (r['rest_before_recovery'],r['rest_after_recovery'])!=(float(before),float(final))
                or r['prior_reserve_receipt_ref']!=(reserves[0]['id'] if reserves else None)):
            raise ValueError('GUARDIAN_TIME_USE_ACTUAL_RECOVERY')



def _validate_wage_course(world,alloc,period,proc,claim_ref,hours):
    """Time release qualifies a particular wage course, never guaranteed payment."""
    a=proc['actor'];ref=proc['source_ref'];site=proc['location'];start=period['start'];end=period['end']
    rows=[r for r in world.get('wage_labor_periods',[]) if r['source_ref']==ref and (r['start_clock'],r['end_clock'])==(start,end)]
    claims=[c for c in alloc['simultaneous_body_reserve_claims'] if c['id']==claim_ref]
    reserves=[r for r in alloc['simultaneous_body_reserves'] if r['actor']==a]
    if len(rows)!=1 or len(claims)!=1 or len(reserves)!=1:raise ValueError('GUARDIAN_TIME_USE_ACTUAL_WAGE')
    w=rows[0];c=claims[0];r=reserves[0]
    expected=stable_id('aggregate_wage_work',{'world':world['id'],'worker':a,'controller':w['controller'],'source':ref,'start':start,'days':end-start})
    from .world import _cash_amount
    due=_cash_amount(w['wage_due_sourcefree_model'],'RELEASED_TIME_WAGE_DUE');paid=_cash_amount(w['actual_paid_model'],'RELEASED_TIME_WAGE_PAID');pool=_cash_amount(w['employer_opening_balance_model'],'RELEASED_TIME_WAGE_POOL')
    if (w['id']!=expected or expected not in alloc['wage_period_refs'] or expected not in period['wage_period_refs']
            or (w['worker'],w['site'],w['modeled_labor_hours'])!=(a,site,round(hours,3))
            or (c['actor'],c['source_ref'],c['kind'],c['modeled_hours'])!=(a,ref,proc['kind'],round(hours,5))
            or w['simultaneous_reserve_claim_ref']!=c['id'] or w['reserve_receipt_ref']!=r['id'] or c['id'] not in r['claim_refs']
            or (w['worker_rest_before_modeled_work'],w['worker_rest_after_modeled_work'],w['worker_rest_expenditure_model'])!=(c['rest_before'],c['rest_after'],c['realized_rest_expenditure_model'])):
        raise ValueError('GUARDIAN_TIME_USE_ACTUAL_WAGE')
    if (w.get('aggregate_work_capacity')!=proc.get('aggregate_work_capacity') or paid>min(due,pool)
            or w['wage_arrears']!=round(due-paid,5)):
        raise ValueError('GUARDIAN_TIME_USE_ACTUAL_WAGE')


def _validate_reciprocal_song(world,alloc,period,own,use):
    """Two exact independently admitted songs; common actual world occurrence.

    The public objective hash suffices only for the bounded unembellished
    SING/SING occurrence supported here. No third person's choice is inferred.
    """
    from .routine_sources import LIVED_CLASS
    from .ordinary_life import _nutrition_coverage
    pair=own.get('reciprocal_routine_pair_ref');start=period['start'];end=period['end']
    members=[p for p in period['processes'] if pair and p.get('reciprocal_routine_pair_ref')==pair]
    def fail():raise ValueError('GUARDIAN_TIME_USE_ACTUAL_RECIPROCAL_COURSE')
    if len(members)!=2 or len({p['actor'] for p in members})!=2:fail()
    refs=sorted(p['source_ref'] for p in members);basis=[];claims=[];doses=[]
    for p in members:
        other=next(q for q in members if q['actor']!=p['actor']);ref=p['source_ref'];src=world.get('routine_source_registry',{}).get(ref,{})
        if (src.get('evidence_class')!=LIVED_CLASS or src.get('id')!=ref or not src['from_clock']<=start<end<=src['through_clock']
                or p['kind']!='QUALIFIED_ROUTINE_PRACTICE' or p['operation']!='SING' or p['mode']!='RECIPROCAL_COMPONENT_PRACTICE'
                or p['location']!=own['location'] or p.get('coactivity_partner')!=other['actor'] or p.get('matched_counterpart_source_ref')!=other['source_ref']
                or any(src.get('process',{}).get(k)!=p.get(k) for k in ('actor','location','kind','operation','mode','coactivity_partner','routine_project_ref','source_ref'))):fail()
        anchors=src['basis_event_refs']
        if len(anchors)!=3 or len(set(anchors))!=3:fail()
        basis.append(set(anchors))
        cs=[c for c in alloc['simultaneous_body_reserve_claims'] if c['id']==claim_key(p)]
        ds=[d for d in period['supported_practice_doses'] if d['source_ref']==ref]
        if len(cs)!=1 or len(ds)!=1:fail()
        c,d=cs[0],ds[0];hours=round((end-start)*p['hours_per_active_day']*p['provisional_exposure_fraction'],5)
        if ((c['actor'],c['source_ref'],c['kind'],c['modeled_hours'])!=(p['actor'],ref,p['kind'],hours)
                or (d['actor'],d['operation'],d['start_clock'],d['end_clock'],d['own_reserve_claim_ref'])!=(p['actor'],'SING',start,end,c['id'])
                or d['id']!=stable_id('supported_period_practice',{k:v for k,v in d.items() if k not in ('id','actual_practice_exposure_ref')})):fail()
        claims.append(c);doses.append((p,d))
    common=sorted(set.intersection(*basis))
    if len(common)!=3 or pair!=stable_id('reciprocal_routine_pair',{'sources':refs,'shared_exercises':common}):fail()
    names={p['actor'] for p in members}
    for anchor in common:
        events=[e for e in world.get('public_history',[]) if e['clock']<=start and e.get('status')=='PERFORMED' and e.get('outcome')=='JOINT_ACTIVITY_PERFORMED'
                and e.get('action')==e.get('coactor_action')=='SING' and {e.get('actor'),e.get('coactor')}==names
                and stable_id('objective',{'world':world['id'],'summary':e})==anchor]
        if len(events)!=1:fail()
    if period['supported_practice_doses']!=alloc['supported_practice_doses']:fail()
    required=sorted(c['id'] for c in claims);coverage=min(c['reserve_coverage'] for c in claims)
    nutrition=doses[0][1].get('required_nutrition_support',[]);coverage=min(coverage,_nutrition_coverage(nutrition,[c['actor'] for c in claims],world,alloc,start,end-start))
    for p,d in doses:
        f=p['provisional_exposure_fraction'];hours=round((end-start)*f*p['hours_per_active_day'],5)
        if (d.get('required_nutrition_support',[])!=nutrition or d['required_reserve_claim_refs']!=required
                or d['source_qualified_exposure_fraction']!=f or d['supported_exposure_fraction']!=f*coverage
                or d['source_qualified_hours']!=hours or d['supported_hours']!=round((end-start)*f*coverage*p['hours_per_active_day'],5)):fail()
    own_dose=next(d for p,d in doses if p['source_ref']==own['source_ref'])
    if own_dose['source_qualified_hours']!=round(use['explicit_course_hours'],5):fail()


def _validate_provision_course(world,alloc,period,proc,claim_ref,hours):
    """Self and particular dependent provision remain distinct actual food claims."""
    from .routine_sources import LIVED_CLASS,ADULT_TRIAL_CLASS,adult_trial_envelope_matches
    from .material_provisioning import _quantity,UNIT
    a=proc['actor'];ref=proc['source_ref'];site=proc['location'];start=period['start'];end=period['end'];days=end-start
    source=world.get('routine_source_registry',{}).get(ref,{})
    own=proc['kind']=='QUALIFIED_SELF_MEAL';recipient=a if own else proc['recipient']
    table='material_self_meal_periods' if own else 'material_provisioning_periods'
    period_field='material_self_meal_period_refs' if own else 'material_feeding_period_refs'
    shortage_field='material_self_meal_shortfall_refs' if own else 'material_feeding_shortfall_refs'
    rows=[r for r in world.get(table,[]) if r['source_ref']==ref and (r['start_clock'],r['end_clock'])==(start,end)]
    claims=[c for c in alloc['simultaneous_body_reserve_claims'] if c['id']==claim_ref]
    def fail():raise ValueError('GUARDIAN_TIME_USE_ACTUAL_MEAL' if own else 'GUARDIAN_TIME_USE_ACTUAL_FEEDING')
    if (len(rows)!=1 or len(claims)!=1 or not (source.get('evidence_class')==LIVED_CLASS or (own and source.get('evidence_class')==ADULT_TRIAL_CLASS and adult_trial_envelope_matches(world,proc)))
            or source.get('operation')!=('EAT' if own else 'FEED') or source.get('process',{}).get('supply_origin')!=proc.get('supply_origin')
            or source.get('process',{}).get('recipient')!=(None if own else recipient) or (a==recipient)!=own):fail()
    row,c=rows[0],claims[0];hours=round(hours,5);origin=proc['supply_origin']
    requested=(_quantity(proc['food_units_per_active_day'],'RELEASED_MEAL_REQUEST',positive=True)*Decimal(str(proc['provisional_exposure_fraction']))*days).quantize(UNIT)
    consumed=_quantity(row['consumed_food_units'],'RELEASED_MEAL_DELIVERY')
    nominal=min(Decimal('.50'),consumed*Decimal('.02')).quantize(UNIT)
    claim=stable_id('provisioning_claim',{'giver':a,'recipient':recipient,'source':ref,'location':site,'origin':origin,'start':start,'days':days})
    receipt=stable_id('material_feeding_period',{'claim':claim,'delivery':format(consumed.quantize(UNIT),'f'),'start':start,'days':days})
    if (row['id']!=receipt or row['claim_ref']!=claim or receipt not in alloc.get(period_field,[]) or receipt not in period.get(period_field,[])
            or bool(row.get('self_meal'))!=own or (row['giver'],row['recipient'],row['location'],row['origin'],row['modeled_labor_hours'])!=(a,recipient,site,origin,hours)
            or row.get('supplemental_feeding_basis') is not None or row.get('managed_dependent_care_grant_ref')!=proc.get('managed_dependent_care_grant_ref')
            or (c['actor'],c['source_ref'],c['kind'],c['modeled_hours'])!=(a,ref,proc['kind'],hours)
            or Decimal(str(row['requested_food_units']))!=requested or not 0<=consumed<=requested
            or Decimal(str(row['uncovered_food_units']))!=requested-consumed
            or Decimal(str(row['nominal_recipient_nutrition_gain_model']))!=nominal
            or not 0<=Decimal(str(row['actual_recipient_nutrition_gain']))<=nominal):fail()
    if (receipt in alloc.get(shortage_field,[]))!=(consumed<requested) or (receipt in period.get(shortage_field,[]))!=(consumed<requested):fail()

def _validate_purchase_course(world,alloc,period,proc,claim_ref,hours,*,basis_field='released_time_purchase_basis'):
    """A released-time market visit cannot spend future cash or create stock."""
    from .routine_sources import LIVED_CLASS,ADULT_TRIAL_CLASS,adult_trial_envelope_matches
    from .material_provisioning import _quantity,_allocate,UNIT
    from .world import _cash_amount
    from decimal import ROUND_DOWN,ROUND_UP
    a=proc['actor'];ref=proc['source_ref'];site=proc['location'];start=period['start'];end=period['end'];days=end-start
    source=world.get('routine_source_registry',{}).get(ref,{})
    pool=[r for r in world.get('material_purchase_periods',[]) if r['location']==site and (r['start_clock'],r['end_clock'])==(start,end)]
    rows=[r for r in pool if r['source_ref']==ref];claims=[c for c in alloc['simultaneous_body_reserve_claims'] if c['id']==claim_ref]
    def fail():raise ValueError('GUARDIAN_TIME_USE_ACTUAL_PURCHASE')
    if (len(rows)!=1 or len(claims)!=1 or not (source.get('evidence_class')==LIVED_CLASS or (basis_field=='ordinary_own_purchase_basis' and source.get('evidence_class')==ADULT_TRIAL_CLASS and adult_trial_envelope_matches(world,proc))) or source.get('operation')!='BUY_FOOD'
            or source.get('process',{}).get('market_seller')!=proc.get('market_seller') or proc.get('supply_origin')!='SITE_MARKET_PURCHASE'):fail()
    row,c=rows[0],claims[0];hours=round(hours,5);basis=row.get(basis_field)
    if type(basis) is not dict or set(basis)!={'opening_cash','cash_before_purchase_settlement','eligible_cash','remaining_stock_before_pool'}:fail()
    requested=(_quantity(proc['food_units_per_active_day'],'RELEASED_PURCHASE_REQUEST',positive=True)*Decimal(str(proc['provisional_exposure_fraction']))*days).quantize(UNIT)
    price=Decimal(str(_cash_amount(row['unit_price_model'],'RELEASED_PURCHASE_PRICE')))
    cash=Decimal(str(min(_cash_amount(basis['opening_cash'],'RELEASED_PURCHASE_OPENING'),_cash_amount(basis['cash_before_purchase_settlement'],'RELEASED_PURCHASE_SETTLEMENT'))))
    cap=requested if not price else min(requested,(cash/price).quantize(UNIT,rounding=ROUND_DOWN))
    purchased=_quantity(row['purchased_food_units'],'RELEASED_PURCHASE_DELIVERY')
    paid=Decimal(str(_cash_amount(row['actual_paid_model'],'RELEASED_PURCHASE_PAID')))
    expected=stable_id('aggregate_purchase_claim',{'source':ref,'start':start,'days':days})
    if (row['id']!=expected or expected not in alloc.get('material_purchase_period_refs',[]) or expected not in period.get('material_purchase_period_refs',[])
            or (row['buyer'],row['seller'],row['location'],row['modeled_hours'])!=(a,proc['market_seller'],site,hours)
            or (c['actor'],c['source_ref'],c['kind'],c['modeled_hours'])!=(a,ref,proc['kind'],hours)
            or row['simultaneous_reserve_claim_ref']!=c['id'] or row['own_rest_expenditure_model']!=c['realized_rest_expenditure_model']
            or Decimal(str(basis['eligible_cash']))!=cash or Decimal(str(row['requested_food_units']))!=requested
            or Decimal(str(row['affordable_food_units']))!=cap or not 0<=purchased<=cap
            or paid!=(purchased*price).quantize(UNIT,rounding=ROUND_UP) or paid>cash
            or Decimal(str(row['uncovered_due_to_cash_units']))!=requested-cap or Decimal(str(row['uncovered_due_to_stock_units']))!=cap-purchased
            or row.get('not_available_for_same_period_provisioning') is not True):fail()
    stock=_quantity(basis['remaining_stock_before_pool'],'RELEASED_PURCHASE_STOCK')
    if len({r['id'] for r in pool})!=len(pool) or len({r['buyer'] for r in pool})!=len(pool):fail()
    if any(r['id'] not in alloc.get('material_purchase_period_refs',[]) or r['id'] not in period.get('material_purchase_period_refs',[])
            or any(r[k]['remaining_stock_before_pool']!=float(stock) for k in ('released_time_purchase_basis','ordinary_own_purchase_basis') if k in r) for r in pool):fail()
    amounts={r['id']:v for r,v in _allocate(stock,[{'id':r['id'],'requested_units':str(_quantity(r['affordable_food_units'],'RELEASED_PURCHASE_POOL_CLAIM'))} for r in pool])}
    if any(Decimal(str(r['purchased_food_units']))!=amounts.get(r['id'],Decimal(0)) for r in pool):fail()
