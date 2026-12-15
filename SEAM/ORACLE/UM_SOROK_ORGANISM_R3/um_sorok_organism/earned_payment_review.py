"""Actual payroll review over native aggregate labor and arrears owners.

No synthetic payday, work event, receipt of another person's payment,
or inference that historically paid fungible cash is still retained.
Only an actual optional review at a declared local desk presents terms;
a later reservation must actually debit the actor's current account.
"""
from decimal import Decimal
from .types import stable_id,digest,copy,GRADE

REVIEW='REVIEW_OWN_EARNED_PAYMENTS'
REVIEW_SIGN='own_earned_payments_review'
POLICY='SOURCEFREE_OWN_EARNED_PAYMENT_REVIEW_R1'
LIMIT=24


def _money(v):
    from .world import _cash_amount
    return _cash_amount(v,'EARNED_REVIEW_INVALID_AMOUNT')


def _unique(rows,ref,label):
    found=[r for r in rows if r.get('id')==ref]
    if len(found)!=1:raise ValueError('EARNED_REVIEW_'+label)
    return found[0]


def _period(world,ref,field,as_of):
    found=[p for p in world.get('historical_periods',[]) if ref in p.get(field,[])]
    if len(found)!=1:raise ValueError('EARNED_REVIEW_PERIOD_SOURCE')
    p=found[0]
    if (type(p.get('start')) is not int or type(p.get('end')) is not int
            or not 0<=p['start']<p['end']<=as_of or p.get('resolution')!='AGGREGATE_MODELED'
            or p.get('cannot_warrant')!='UNRECORDED_SPECIFIC_OCCURRENCE'
            or p[field].count(ref)!=1):raise ValueError('EARNED_REVIEW_PERIOD_BOUNDARY')
    allocation=_unique(world.get('historical_time_allocations',[]),
        p.get('qualified_material_time_allocation_ref'),'ALLOCATION_SOURCE')
    if (allocation.get('start_clock')!=p['start'] or allocation.get('end_clock')!=p['end']
            or allocation.get(field)!=p[field]):raise ValueError('EARNED_REVIEW_ALLOCATION_BOUNDARY')
    return p,allocation


def aggregate_source(world,actor,row,as_of):
    ref=row.get('id');start=row.get('start_clock');end=row.get('end_clock')
    site=row.get('site');controller=row.get('controller');src=row.get('source_ref')
    if (row.get('worker')!=actor or type(start) is not int or type(end) is not int
            or not 0<=start<end<=as_of or site not in world['sites']
            or controller==actor or controller not in world['institutions']
            or row.get('grade')!='SOURCEFREE_QUALIFIED_AGGREGATE_WAGE'
            or row.get('no_observed_individual_work_events') is not True
            or row.get('allocation_policy')!='PROPORTIONAL_UNORDERED_AGGREGATE_WAGE_CLAIMS_R1'
            or ref!=stable_id('aggregate_wage_work',{'world':world['id'],'worker':actor,
                'controller':controller,'source':src,'start':start,'days':end-start})):
        raise ValueError('EARNED_REVIEW_AGGREGATE_SOURCE')
    p,allocation=_period(world,ref,'wage_period_refs',as_of)
    registry=world.get('routine_source_registry',{}).get(src,{})
    proc=[q for q in p.get('processes',[]) if q.get('source_ref')==src]
    if (p['start']!=start or p['end']!=end
            or allocation.get('source_qualified_process_refs',[]).count(src)!=1
            or registry.get('actor')!=actor or registry.get('kind')!='QUALIFIED_WAGE_LABOR'
            or registry.get('location')!=site
            or not registry.get('from_clock',end)<=start<end<=registry.get('through_clock',-1)
            or len(proc)!=1 or proc[0].get('kind')!='QUALIFIED_WAGE_LABOR'
            or proc[0].get('actor')!=actor or proc[0].get('location')!=site):
        raise ValueError('EARNED_REVIEW_AGGREGATE_PROCESS')
    from .labor_dependency import qualified_aggregate_remunerated_contribution
    if (world.get('work_regimes',{}).get(site,{}).get('remunerated_operation')=='SING' or row.get('contribution_operation') is not None) and not qualified_aggregate_remunerated_contribution(world,row,as_of):
        raise ValueError('EARNED_REVIEW_UNQUALIFIED_AGGREGATE_REMUNERATED_CONTRIBUTION')
    paid=_money(row.get('actual_paid_model'));due=_money(row.get('wage_due_sourcefree_model'))
    unpaid=_money(row.get('wage_arrears'))
    if Decimal(str(paid))+Decimal(str(unpaid))!=Decimal(str(due)):
        raise ValueError('EARNED_REVIEW_AGGREGATE_NONCONSERVATION')
    return {'source_kind':'AGGREGATE_WAGE','worker':actor,'source_ref':ref,
        'source_digest':digest(row),'period_ref':p['id'],'allocation_ref':allocation['id'],
        'clock':end,'site':site,'paid':paid,'due':due,'unpaid':unpaid,
        'not_observed_work_episode':True}


def arrears_source(world,actor,row,as_of):
    from .labor_dependency import _qualified_debts,_sale_basis,ARREARS_POLICY
    site=row.get('site');regime=world.get('work_regimes',{}).get(site)
    if (not regime or regime.get('id')!=row.get('regime_ref')
            or regime.get('arrears_repayment_policy')!=ARREARS_POLICY
            or row.get('controller')!=regime.get('controller')
            or type(row.get('clock')) is not int or not 0<=row['clock']<=as_of
            or actor not in regime.get('contracts',{})):
        raise ValueError('EARNED_REVIEW_ARREARS_SOURCE')
    debts,_=_qualified_debts(world,regime,as_of)
    sale,loc,clock,revenue,source_ref=_sale_basis(world,row.get('micro_claim_index'),row.get('purchase_period_ref'))
    if (loc!=site or clock!=row['clock'] or source_ref!=row['sale_source_ref']):
        raise ValueError('EARNED_REVIEW_ARREARS_SALE')
    if 'purchase_period_ref' in row:
        p,_=_period(world,row['purchase_period_ref'],'material_purchase_period_refs',as_of)
        if p['end']!=clock:raise ValueError('EARNED_REVIEW_ARREARS_PERIOD')
    else:
        found=[e for e in world.get('public_history',[]) if e.get('action')=='BUY_FOOD'
            and e.get('status')=='PERFORMED' and e.get('actor')==sale['buyer']
            and e.get('clock')==clock and e.get('outcome')=='FOOD_PURCHASED']
        if len(found)!=1:raise ValueError('EARNED_REVIEW_ARREARS_DETAILED_SALE')
    payments=[q for q in row['payments'] if q.get('worker')==actor]
    if not payments:return None
    if any(q.get('liability_ref') not in debts for q in payments):raise ValueError('EARNED_REVIEW_ARREARS_DEBT')
    paid=sum((Decimal(str(_money(q['paid']))) for q in payments),Decimal(0))
    amount=float(paid)
    if paid<=0 or Decimal(str(amount))!=paid:raise ValueError('EARNED_REVIEW_ARREARS_AMOUNT')
    return {'source_kind':'ACTUAL_ARREARS_REPAYMENT','worker':actor,'source_ref':row['id'],
        'source_digest':digest(row),'clock':clock,'site':site,'paid':amount,
        'liability_refs':sorted(q['liability_ref'] for q in payments),
        'not_additional_work_or_new_wage_due':True}


def source_key(source):
    if 'claim_index' in source:return source['claim_index']
    return source['source_kind']+':'+source['source_ref']


def actual_source(world,actor,source,as_of):
    kind=source.get('source_kind')
    if kind=='AGGREGATE_WAGE':
        row=_unique(world.get('wage_labor_periods',[]),source.get('source_ref'),'WAGE_SOURCE')
        return aggregate_source(world,actor,row,as_of)
    if kind=='ACTUAL_ARREARS_REPAYMENT':
        row=_unique(world.get('wage_arrears_settlements',[]),source.get('source_ref'),'ARREARS_SOURCE')
        return arrears_source(world,actor,row,as_of)
    return None


def review_sources(world,actor,site,as_of,used):
    rows=[]
    for q in world.get('wage_labor_periods',[]):
        if q.get('worker')!=actor or q.get('site')!=site or q.get('end_clock',as_of+1)>as_of:continue
        s=aggregate_source(world,actor,q,as_of)
        if source_key(s) not in used:rows.append(s)
    for q in world.get('wage_arrears_settlements',[]):
        if q.get('site')!=site or q.get('clock',as_of+1)>as_of or not any(p.get('worker')==actor for p in q.get('payments',[])):continue
        s=arrears_source(world,actor,q,as_of)
        if s and source_key(s) not in used:rows.append(s)
    if len({source_key(s) for s in rows})!=len(rows):raise ValueError('EARNED_REVIEW_DUPLICATE_SOURCE')
    # A bounded recent statement, positive receipts first. Owed-but-unpaid
    # amounts may appear without becoming sources for a cash reservation.
    return sorted(rows,key=lambda s:(s['paid']<=0,-s['clock'],source_key(s)))[:LIMIT]


def desk_ref(world,site):
    p=world['sites'].get(site,{}).get('earned_payment_review_policy')
    if p is None:return None
    if p!=POLICY:raise ValueError('EARNED_REVIEW_UNKNOWN_POLICY')
    return stable_id('own_earned_payments_desk',{'world':world['id'],'site':site,'policy':p})


def review_sign(world,row):
    from .world import add_cue
    if row.get('operation')!=REVIEW:return None
    q=add_cue(world,REVIEW_SIGN,['own_earned_payments_review'],location=row['site'],
        private_to=row['actor'],source_actor=row['actor'],
        description='Own reviewed paid and outstanding earnings statement.')
    q.update(earned_review_ref=row['id'],reviewed_sources=copy(row['statement_sources']))
    return q['id']


def qualified_review_sign(world,actor,cue,site):
    from .earned_household_cash import history
    if (cue.get('kind')!=REVIEW_SIGN or cue.get('private_to')!=actor['id']
            or cue.get('source_actor')!=actor['id'] or cue.get('modality')!='visual'
            or cue.get('location')!=site or actor['body']['language']<.35):return False
    # Independently validate the actual review and its source estate.
    history(world)
    rows=[r for r in world.get('earned_household_cash_history',[]) if r.get('id')==cue.get('earned_review_ref')]
    if len(rows)!=1:return False
    r=rows[0]
    return bool(r['operation']==REVIEW and r['actor']==actor['id'] and r['site']==site
        and r['clock']==cue.get('clock') and r['statement_sources']==cue.get('reviewed_sources')
        and len([e for e in world.get('public_history',[]) if e.get('earned_household_act_ref')==r['id']
            and e.get('earned_review_cue_ref')==cue.get('id')])==1)
