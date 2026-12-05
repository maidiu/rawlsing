"""H02: simultaneous finite bodily reserve for the incumbent period owner.

A source-qualified period is not a sequence of daily acts. Allocate modeled
bodily expenditures without choosing an actor's purposes or assigning an
unobserved order. Wage and physical-food claims remain independently sourced;
this limited reserve model does not retroactively void those material rights.
"""
from decimal import Decimal, ROUND_DOWN
from .types import GRADE, stable_id
from .organism import eligible
from .material_provisioning import _allocate, UNIT


def claim_key(proc):
    return stable_id('period_reserve_claim',proc)


def supporter_claim_key(proc):
    return stable_id('period_supporter_reserve_claim',{
        'practice_claim':claim_key(proc),'supporter':proc['support_actor']})


def plan_reserve(world, actors, allocation):
    days=allocation['days']; start=allocation['start_clock']
    by_actor={}; claims={}; receipts={}; care={}
    for p in allocation['qualified']:
        kind=p['kind'];aid=p['actor']
        # All explicitly modeled work, care, acquisition and provisioning
        # have finite time and a distinct bodily bearer. Unspecified other
        # obligations have a time claim but no modeled exertion coefficient.
        if kind not in ('QUALIFIED_REPRODUCTIVE_CARE','QUALIFIED_WAGE_LABOR',
                        'QUALIFIED_ROUTINE_PRACTICE','QUALIFIED_MATERIAL_FEEDING',
                        'QUALIFIED_SELF_MEAL','QUALIFIED_FOOD_PURCHASE'):
            continue
        eligible(actors[aid]['body'],'WAIT')
        hours=p['hours_per_active_day']*p['provisional_exposure_fraction']*days
        nominal=round(min(.12,hours*.00012) if kind=='QUALIFIED_REPRODUCTIVE_CARE'
                      else hours*.00012,5)
        key=claim_key(p)
        if key in claims:raise ValueError('PERIOD_RESERVE_DUPLICATE_CLAIM')
        row={'id':key,'actor':aid,'source_ref':p['source_ref'],'kind':kind,
             'requested_units':str(Decimal(str(nominal))), 'modeled_hours':round(hours,5)}
        claims[key]=row;by_actor.setdefault(aid,[]).append(row)
        if kind=='QUALIFIED_ROUTINE_PRACTICE' and p.get('mode')=='ASSISTED_COMPONENT_PRACTICE':
            supporter=p['support_actor'];eligible(actors[supporter]['body'],'WAIT')
            skey=supporter_claim_key(p)
            if supporter==aid or skey in claims:raise ValueError('PERIOD_INVALID_SUPPORTER_CLAIM')
            supporting={'id':skey,'actor':supporter,'source_ref':p['source_ref'],
                'kind':'QUALIFIED_PRACTICE_SUPPORT_LOAD','supported_actor':aid,
                'practice_claim_ref':key,'requested_units':str(Decimal(str(nominal))),
                'modeled_hours':round(hours,5),'not_daily_consent_or_observed_help':True}
            claims[skey]=supporting;by_actor.setdefault(supporter,[]).append(supporting)
    for aid,rows in sorted(by_actor.items()):
        before=Decimal(str(actors[aid]['body']['rest']))
        pool=before.quantize(UNIT,rounding=ROUND_DOWN)
        assigned={r['id']:v for r,v in _allocate(pool,rows)}
        total=sum(assigned.values(),Decimal(0));after=before-total
        ordered=[]
        for row in sorted(rows,key=lambda r:r['id']):
            nominal=Decimal(row['requested_units']);actual=assigned.get(row['id'],Decimal(0))
            row.update(nominal_rest_expenditure_model=float(nominal),
                       realized_rest_expenditure_model=float(actual),
                       uncovered_rest_expenditure_model=float(nominal-actual),
                       reserve_coverage=float(actual/nominal) if nominal else 0.,
                       rest_before=float(before),rest_after=float(after))
            ordered.append(row['id'])
        receipts[aid]={'id':stable_id('period_body_reserve',{'world':world['id'],
            'actor':aid,'start':start,'days':days,'claims':ordered}),
            'actor':aid,'claim_refs':ordered,'rest_before':float(before),
            'rest_after':float(after),'realized_rest_expenditure_model':float(total),
            'allocation_policy':'PROPORTIONAL_UNORDERED_MODELED_RESERVE_R1',
            'no_daily_chronology_or_actor_choice_inferred':True,'grade':GRADE}
    # Simultaneous relief from multiple caregivers must also conserve each
    # recipient's opening headroom. No claim to know whose act came first.
    groups={}
    for p in allocation['qualified']:
        if p['kind']!='QUALIFIED_REPRODUCTIVE_CARE':continue
        key=claim_key(p);c=claims[key];r=p['recipient'];eligible(actors[r]['body'],'WAIT')
        nominal=round(min(.10,c['modeled_hours']*.00018),5)
        supported=round(nominal*c['reserve_coverage'],5)
        care[key]={'nominal':nominal,'supported':supported,'recipient':r,'actual':0.}
        groups.setdefault(r,[]).append({'id':key,'requested_units':str(Decimal(str(supported)))})
    for r,rows in sorted(groups.items()):
        before=Decimal(str(actors[r]['body']['comfort']))
        room=(Decimal(1)-before).quantize(UNIT,rounding=ROUND_DOWN)
        for row,value in _allocate(room,rows):care[row['id']]['actual']=float(value)
    return {'claims':claims,'actors':receipts,'care':care}


def commit_reserve(actors, plan):
    """Only the period owner calls this once, within its existing transaction."""
    for aid,row in plan['actors'].items():
        if actors[aid]['body']['rest']!=row['rest_before']:
            raise ValueError('PERIOD_RESERVE_INTERVENING_BODY_WRITE')
    for aid,row in plan['actors'].items():actors[aid]['body']['rest']=row['rest_after']
    gains={}
    for row in plan['care'].values():
        r=row['recipient'];gains[r]=gains.get(r,Decimal(0))+Decimal(str(row['actual']))
    for aid,gain in gains.items():
        body=actors[aid]['body'];after=Decimal(str(body['comfort']))+gain
        if after>1:raise ValueError('PERIOD_RESERVE_COMFORT_NONCONSERVATION')
        body['comfort']=float(after)
