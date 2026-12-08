"""Explicit optional solo courses using actually supported released care time.

The source envelope is independently qualified by the incumbent period owner.
No spare hours are carried to another interval, no course is chosen here, and
no time from mere consent or unsupported care is credited. This is an unordered
sourcefree model, not a claim of daily scheduling or psychological desire.
"""
from decimal import Decimal
from .types import copy,stable_id,GRADE
from .period_reserve import claim_key,plan_reserve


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
        if p.get('plural_routine_group_ref'):by_group.setdefault(p['plural_routine_group_ref'],[]).append(i)
    for i,p,lived,dose in contingent:
        a=p['actor']
        if a in providers or (p.get('contingent_on_guardian_release') and _row(p,releases,start,days,groups[a]) is None) or hours.get(a,0)+ordinary.get(a,0)>ceiling+1e-9:
            rejected.add(i)
    for members in by_group.values():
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


def release_time_use_history(world):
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
        local={k:q for k,q in releases.items() if (q['start_clock'],q['end_clock'])==(start,end)}
        rows=alloc.get('guardian_release_time_uses',[])
        validate_time_uses({'qualified':procs,'start_clock':start,'days':days,'guardian_release_time_uses':rows},local)
        if period.get('guardian_release_time_use_refs',[])!=[q['id'] for q in rows]:raise ValueError('GUARDIAN_TIME_USE_PERIOD_DIVERGENCE')
        for p,q in zip(procs,rows):
            a=p['actor'];ref=p['source_ref'];source=world.get('routine_source_registry',{}).get(ref,{})
            if (source.get('id')!=ref or source.get('actor')!=a or source.get('location')!=p['location'] or source.get('kind')!=p['kind']
                    or source.get('evidence_class') not in (LIVED_CLASS,SCENARIO_CLASS) or not source['from_clock']<=start<end<=source['through_clock']
                    or p['hours_per_active_day']>source['max_hours_per_active_day'] or ref not in alloc['source_qualified_process_refs']):raise ValueError('GUARDIAN_TIME_USE_COURSE_SOURCE')
            if p['kind']=='QUALIFIED_ROUTINE_PRACTICE':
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
                _validate_wage_course(world,alloc,period,p,q)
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



def _validate_wage_course(world,alloc,period,proc,use):
    """Time release qualifies a particular wage course, never guaranteed payment."""
    a=proc['actor'];ref=proc['source_ref'];site=proc['location'];start=period['start'];end=period['end']
    rows=[r for r in world.get('wage_labor_periods',[]) if r['source_ref']==ref and (r['start_clock'],r['end_clock'])==(start,end)]
    claims=[c for c in alloc['simultaneous_body_reserve_claims'] if c['id']==use['course_claim_ref']]
    reserves=[r for r in alloc['simultaneous_body_reserves'] if r['actor']==a]
    if len(rows)!=1 or len(claims)!=1 or len(reserves)!=1:raise ValueError('GUARDIAN_TIME_USE_ACTUAL_WAGE')
    w=rows[0];c=claims[0];r=reserves[0];hours=use['explicit_course_hours']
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
