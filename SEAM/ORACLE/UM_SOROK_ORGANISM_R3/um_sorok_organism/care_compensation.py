"""Finite institutional compensation for actual delegated reproductive labor.

Existing dependent-care authority and care receipts own the service. Cash is
an independently settled material relation, not proof of care or its motive.
"""
from .types import stable_id,digest,GRADE
from .material_provisioning import _quantity

POLICY='SOURCEFREE_FINITE_DELEGATED_CARE_COMPENSATION_R1'


def contract(world,program):
    c=program.get('care_compensation')
    if c is None:
        if 'care_compensation' in program:raise ValueError('CARE_COMPENSATION_INVALID_CONTRACT')
        return None
    if (type(c) is not dict or set(c)!={'policy','payer','per_act'} or c['policy']!=POLICY
            or type(c['payer']) is not str or c['payer'] in world['positions']
            or c['payer'] not in world['accounts'] or world.get('institutions',{}).get(c['payer'],{}).get('controls')!=program['site']):
        raise ValueError('CARE_COMPENSATION_INVALID_CONTRACT')
    _quantity(c['per_act'],'CARE_COMPENSATION_RATE',positive=True)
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
    return seen
