"""Explicit optional solo courses using actually supported released care time.

The source envelope is independently qualified by the incumbent period owner.
No spare hours are carried to another interval, no course is chosen here, and
no time from mere consent or unsupported care is credited. This is an unordered
sourcefree model, not a claim of daily scheduling or psychological desire.
"""
from decimal import Decimal
from .types import copy,stable_id,GRADE
from .period_reserve import claim_key,plan_reserve


def _row(proc,releases,start,days):
    own=sorted((q for q in releases.values() if q['guardian']==proc['actor'] and q['site']==proc['location']),key=lambda q:q['id'])
    available=sum((Decimal(str(q['released_guardian_hours_not_reallocated'])) for q in own),Decimal(0))
    amount=Decimal(str(proc['hours_per_active_day']))*Decimal(str(proc['provisional_exposure_fraction']))*days
    if amount<=0 or amount>available:return None
    row={'actor':proc['actor'],'site':proc['location'],'source_ref':proc['source_ref'],'course_claim_ref':claim_key(proc),
         'start_clock':start,'end_clock':start+days,'release_refs':[q['id'] for q in own],
         'gross_released_hours':float(available),'explicit_course_hours':float(amount),
         'unused_released_hours':float(available-amount),'not_individual_daily_acts_or_automatic_reallocation':True,'grade':GRADE}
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
    admitted=[];denied=[];rows=[]
    for i,p,lived,dose in contingent:
        row=_row(p,releases,start,days);a=p['actor']
        if row is None or a in providers:
            denied.append((i,p,'ACTUAL_GUARDIAN_RELEASE_INSUFFICIENT'));continue
        # Count the separately admitted course against a portion of the gross
        # release. Preserve the original reservation for any unused portion.
        if hours.get(a,0)>ceiling+1e-9:raise ValueError('GUARDIAN_RELEASE_BASELINE_OVERBOOKED')
        admitted.append((i,p,lived,dose));rows.append(row)
    return admitted,rows,denied


def validate_time_uses(allocation,releases):
    """Rebind the earlier admission to actual final reserve settlement."""
    rows=[];seen=set();start=allocation['start_clock'];days=allocation['days']
    for p in allocation['qualified']:
        if not p.get('contingent_on_guardian_release'):continue
        if p['actor'] in seen:raise ValueError('GUARDIAN_RELEASE_DUPLICATE_COURSE')
        seen.add(p['actor']);row=_row(p,releases,start,days)
        if row is None:raise ValueError('GUARDIAN_RELEASE_ACTUAL_TIME_UNAVAILABLE')
        rows.append(row)
    if rows!=allocation.get('guardian_release_time_uses',[]):raise ValueError('GUARDIAN_RELEASE_TIME_USE_DIVERGENCE')
