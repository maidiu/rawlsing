"""Finite institutional compensation for actual delegated reproductive labor.

Existing dependent-care authority and care receipts own the service. Cash is
an independently settled material relation, not proof of care or its motive.
"""
from .types import stable_id,digest,GRADE
from .material_provisioning import _quantity,_allocate,UNIT
from decimal import Decimal,ROUND_DOWN

POLICY='SOURCEFREE_FINITE_DELEGATED_CARE_COMPENSATION_R1'


def contract(world,program):
    c=program.get('care_compensation')
    if c is None:
        if 'care_compensation' in program:raise ValueError('CARE_COMPENSATION_INVALID_CONTRACT')
        return None
    if (type(c) is not dict or set(c)-{'per_supported_hour'}!={'policy','payer','per_act'} or c['policy']!=POLICY
            or type(c['payer']) is not str or c['payer'] in world['positions']
            or c['payer'] not in world['accounts'] or world.get('institutions',{}).get(c['payer'],{}).get('controls')!=program['site']):
        raise ValueError('CARE_COMPENSATION_INVALID_CONTRACT')
    _quantity(c['per_act'],'CARE_COMPENSATION_RATE',positive=True)
    if 'per_supported_hour' in c:_quantity(c['per_supported_hour'],'CARE_COMPENSATION_HOUR_RATE',positive=True)
    return c


def _direct_row(world,program,grant,care,payer_opening,provider_opening):
    from .world import _cash_amount,_exact_material_delta
    c=contract(world,program);due=float(_quantity(c['per_act'],'CARE_COMPENSATION_RATE',positive=True))
    opening=_cash_amount(payer_opening,'CARE_COMPENSATION_PAYER');own=_cash_amount(provider_opening,'CARE_COMPENSATION_PROVIDER')
    paid=min(due,opening)
    q={'care_ref':care['id'],'grant_ref':grant['id'],'program_digest':digest(program),'clock':care['clock'],
        'provider':care['giver'],'payer':c['payer'],'site':care['site'],'due':due,'paid':paid,'unfunded':_exact_material_delta(due,-paid,'CARE_COMPENSATION_UNFUNDED'),
        'payer_opening':opening,'payer_closing':_exact_material_delta(opening,-paid,'CARE_COMPENSATION_DEBIT'),
        'provider_opening':own,'provider_closing':_exact_material_delta(own,paid,'CARE_COMPENSATION_CREDIT'),
        'not_care_motive_or_automatic_future_debt':True,'grade':GRADE}
    q['id']=stable_id('care_compensation',{'world':world['id'],**q});return q


def settle_direct(world,care,grant_ref):
    if grant_ref is None:return None
    from .dependent_care import history
    ps,_,gs,_,_=history(world);grant=gs.get(grant_ref)
    if grant is None:raise ValueError('CARE_COMPENSATION_MISSING_GRANT')
    p=ps[grant['program']];c=contract(world,p)
    if c is None:return None
    payer=c['payer'];giver=care['giver']
    q=_direct_row(world,p,grant,care,world['accounts'][payer],world['accounts'].get(giver,0))
    world['accounts'].update({payer:q['payer_closing'],giver:q['provider_closing']});care['care_compensation']=q
    return q


def _historical_grant(ps,gs,ends,care,at):
    matches=[g for g in gs.values() if g['provider']==care['giver'] and g['child']==care['recipient']
        and g['clock']<=at<min(g['end_clock'],ends.get(g['id'],g['end_clock']))
        and care['site'] in [ps[g['program']]['site'],*ps[g['program']]['permitted_destinations']]]
    if len(matches)>1:raise ValueError('CARE_COMPENSATION_AMBIGUOUS_GRANT')
    return matches[0] if matches else None


def validate_history(world,ps,gs,ends):
    """Requalify actual care against historical grant and exact transfer.

    The existing ledger conserves accounts across other kinds of transaction;
    this reader does not assert all cash is derived from care alone.
    """
    seen=set()
    for care in world.get('social_reproductive_labor',[]):
        if care['clock']>world['clock']:continue # the current transaction is not closed yet
        grant=_historical_grant(ps,gs,ends,care,care['clock']-1);q=care.get('care_compensation')
        p=ps[grant['program']] if grant else None
        if p is None or contract(world,p) is None:
            if q is not None:raise ValueError('CARE_COMPENSATION_UNQUALIFIED_SERVICE')
            continue
        if (type(q) is not dict or care.get('managed_dependent_care_grant_ref')!=grant['id']
                or q.get('id') in seen):raise ValueError('CARE_COMPENSATION_MISSING_OR_DUPLICATE')
        actual=[e for e in world.get('public_history',[]) if e.get('clock')==care['clock']
            and e.get('social_reproductive_labor_ref')==care['id'] and
            ((e.get('actor')==care['giver'] and e.get('target')==care['recipient'] and e.get('action')=='CARE' and e.get('status')=='PERFORMED')
             or (e.get('actor')==care['recipient'] and e.get('coactor')==care['giver'] and e.get('coactor_action')=='CARE'))]
        if len(actual)!=1 or care['id']!=stable_id('care_work',{'giver':care['giver'],'recipient':care['recipient'],'clock':care['clock'],'location':care['site']}):raise ValueError('CARE_COMPENSATION_ACTUAL_SERVICE_DIVERGENCE')
        if q!=_direct_row(world,p,grant,care,q.get('payer_opening'),q.get('provider_opening')):raise ValueError('CARE_COMPENSATION_TRANSFER_DIVERGENCE')
        seen.add(q['id'])
    return seen | validate_periods(world,ps,gs,ends)


def _period_basis(world,ps,gs,ends,care):
    g=_historical_grant(ps,gs,ends,care,care['start_clock'])
    if g is None:return None
    p=ps[g['program']];c=contract(world,p)
    if c is None or 'per_supported_hour' not in c:return None
    if (care.get('managed_dependent_care_grant_ref')!=g['id'] or
        care['end_clock']>min(g['end_clock'],ends.get(g['id'],g['end_clock']))):
        raise ValueError('CARE_COMPENSATION_PERIOD_AUTHORITY')
    due=(_quantity(care['modeled_labor_hours'],'SUPPORTED_CARE_HOURS')*Decimal(str(c['per_supported_hour']))).quantize(UNIT,rounding=ROUND_DOWN)
    return p,g,c,due


def plan_period_claims(world,allocation,reserve):
    from .dependent_care import history
    from .period_reserve import claim_key
    ps,_,gs,_,ends=history(world);start=allocation['start_clock'];days=allocation['days'];out=[]
    for proc in allocation['qualified']:
        if proc['kind']!='QUALIFIED_REPRODUCTIVE_CARE' or not proc.get('managed_dependent_care_grant_ref'):continue
        hours=proc['hours_per_active_day']*proc['provisional_exposure_fraction']*days
        care={'giver':proc['actor'],'recipient':proc['recipient'],'site':proc['location'],'start_clock':start,'end_clock':start+days,
              'managed_dependent_care_grant_ref':proc['managed_dependent_care_grant_ref'],
              'modeled_labor_hours':round(hours*reserve['claims'][claim_key(proc)]['reserve_coverage'],3)}
        b=_period_basis(world,ps,gs,ends,care)
        if b is None:continue
        p,g,c,due=b
        ref=stable_id('aggregate_reproductive_care',{'world':world['id'],'giver':care['giver'],'recipient':care['recipient'],'source':proc['source_ref'],'start':start,'days':days})
        out.append({'id':ref,'requested_units':str(due),'worker':care['giver'],'controller':c['payer'],
                    'source_ref':proc['source_ref'],'regime_ref':None,'care_grant_ref':g['id'],'program_digest':digest(p)})
    return out


def _period_row(world,care,claim,payer_opening,provider_opening):
    from .world import _cash_amount,_exact_material_delta
    due=float(Decimal(claim['requested_units']));paid=claim['paid']
    opening=_cash_amount(payer_opening,'CARE_PERIOD_PAYER');own=_cash_amount(provider_opening,'CARE_PERIOD_PROVIDER')
    if not 0<=paid<=min(due,opening):raise ValueError('CARE_COMPENSATION_PERIOD_PAYMENT')
    q={'care_ref':care['id'],'grant_ref':claim['care_grant_ref'],'program_digest':claim['program_digest'],
       'start_clock':care['start_clock'],'end_clock':care['end_clock'],'provider':care['giver'],'payer':claim['controller'],
       'site':care['site'],'modeled_labor_hours':care['modeled_labor_hours'],'due':due,'paid':paid,
       'unfunded':_exact_material_delta(due,-paid,'CARE_PERIOD_UNFUNDED'),'payer_pool_opening':claim['employer_opening_balance'],
       'simultaneous_claim_count':claim['simultaneous_claim_count'],'payer_opening':opening,
       'payer_closing':_exact_material_delta(opening,-paid,'CARE_PERIOD_DEBIT'),'provider_opening':own,
       'provider_closing':_exact_material_delta(own,paid,'CARE_PERIOD_CREDIT'),
       'not_individual_daily_care_or_automatic_debt':True,'grade':GRADE}
    q['id']=stable_id('aggregate_care_compensation',{'world':world['id'],**q});return q


def settle_period(world,care,claim):
    if claim is None:return None
    q=_period_row(world,care,claim,world['accounts'][claim['controller']],world['accounts'].get(care['giver'],0))
    world['accounts'].update({q['payer']:q['payer_closing'],q['provider']:q['provider_closing']})
    care['care_compensation']=q;return q


def validate_periods(world,ps,gs,ends):
    groups={};seen=set()
    for care in world.get('reproductive_labor_periods',[]):
        if care['end_clock']>world['clock']:continue
        b=_period_basis(world,ps,gs,ends,care);q=care.get('care_compensation')
        if b is None:
            if q is not None:raise ValueError('CARE_COMPENSATION_UNQUALIFIED_PERIOD')
            continue
        p,g,c,due=b;start=care['start_clock'];end=care['end_clock'];payer=c['payer']
        if type(q) is not dict or q.get('id') in seen:raise ValueError('CARE_COMPENSATION_MISSING_PERIOD')
        ref=stable_id('aggregate_reproductive_care',{'world':world['id'],'giver':care['giver'],'recipient':care['recipient'],'source':care['source_ref'],'start':start,'days':end-start})
        allocations=[a for a in world.get('historical_time_allocations',[]) if a['start_clock']==start and a['end_clock']==end and ref in a['care_period_refs'] and q['id'] in a.get('care_compensation_period_refs',[])]
        if ref!=care['id'] or len(allocations)!=1:raise ValueError('CARE_COMPENSATION_PERIOD_SOURCE')
        claims=[x for x in allocations[0]['simultaneous_body_reserve_claims'] if x['id']==care['simultaneous_reserve_claim_ref'] and x['actor']==care['giver'] and x['source_ref']==care['source_ref'] and x['kind']=='QUALIFIED_REPRODUCTIVE_CARE']
        if len(claims)!=1 or abs(care['modeled_labor_hours']-claims[0]['modeled_hours']*claims[0]['reserve_coverage'])>.000506:raise ValueError('CARE_COMPENSATION_PERIOD_RESERVE')
        claim={'id':ref,'requested_units':str(due),'care_grant_ref':g['id'],'program_digest':digest(p),'controller':payer,
               'paid':q['paid'],'employer_opening_balance':q['payer_pool_opening'],'simultaneous_claim_count':q['simultaneous_claim_count']}
        if q!=_period_row(world,care,claim,q['payer_opening'],q['provider_opening']):raise ValueError('CARE_COMPENSATION_PERIOD_TRANSFER')
        groups.setdefault((start,end,payer),[]).append(claim);seen.add(q['id'])
    for (start,end,payer),claims in groups.items():
        for wage in world.get('wage_labor_periods',[]):
            if (wage['start_clock'],wage['end_clock'],wage['controller'])!=(start,end,payer):continue
            claims.append({'id':wage['id'],'requested_units':str(Decimal(str(wage['wage_due_sourcefree_model']))),
                'paid':wage['actual_paid_model'],'employer_opening_balance':wage['employer_opening_balance_model'],
                'simultaneous_claim_count':wage['simultaneous_employer_claim_count']})
        cash=claims[0]['employer_opening_balance']
        if len({x['id'] for x in claims})!=len(claims) or any(x['employer_opening_balance']!=cash or x['simultaneous_claim_count']!=len(claims) for x in claims):raise ValueError('CARE_COMPENSATION_SHARED_POOL_DIVERGENCE')
        paid={x['id']:v for x,v in _allocate(_quantity(cash,'CARE_COMPENSATION_POOL'),claims)}
        if any(Decimal(str(x['paid']))!=paid.get(x['id'],Decimal(0)) for x in claims):raise ValueError('CARE_COMPENSATION_SHARED_ALLOCATION_DIVERGENCE')
    return seen
