# Exact extracted function, controlled dependency and fixtures. Native NOT_RUN.
from decimal import Decimal
from copy import deepcopy
def _money(value,name):
    if type(value) not in (int,float) or value < 0: raise ValueError(name)
    return value
ARREARS_POLICY='unused'

def _uncommitted_paid_wage(world,regime,who,site):
    """Actual wage receipts less previously funded transfers, never salary owed.

    Money is fungible. This identifies an upper bound on historically earned
    contributable claims, not which physical coins a worker happens to own.
    An initial cash balance or future unpaid wage cannot fabricate a wage-funded
    collective resource.
    """
    from decimal import Decimal
    paid=sum((Decimal(str(_money(x["wage"],"WAGE_PROVENANCE"))) for x in
        world.get("material_claims",[])
        if type(x) is dict and x.get("worker")==who
        and x.get("site")==site
        and x.get("controller")==regime["controller"]
        and type(x.get("clock")) is int and x["clock"]<=world["clock"]
        and type(x.get("wage")) in (int,float)),Decimal(0))
    # The existing world has actually settled coarse wages. Compression
    # must not erase materially earned capacity for independent solidarity.
    # Old rows without exact regime identity and unrelated cash stay out.
    allocations=world.get('historical_time_allocations',[])
    seen=set()
    for row in world.get('wage_labor_periods',[]):
        if (row.get('worker')!=who or row.get('site')!=site or
                row.get('controller')!=regime['controller'] or
                row.get('work_regime_ref')!=regime['id']):continue
        end=row.get('end_clock');start=row.get('start_clock')
        if type(end) is not int or type(start) is not int or not 0<=start<end:
            raise ValueError('R19_INVALID_AGGREGATE_WAGE_CLOCK')
        if end>world['clock']:continue
        ref=row.get('id');source=row.get('source_ref')
        src=world.get('routine_source_registry',{}).get(source,{})
        matches=[a for a in allocations if ref in a.get('wage_period_refs',[])]
        if (type(ref) is not str or not ref or ref in seen or
                row.get('grade')!='SOURCEFREE_QUALIFIED_AGGREGATE_WAGE' or
                len(matches)!=1 or matches[0].get('start_clock')!=start or
                matches[0].get('end_clock')!=end or
                source not in matches[0].get('source_qualified_process_refs',[]) or
                src.get('actor')!=who or src.get('location')!=site or
                src.get('kind')!='QUALIFIED_WAGE_LABOR' or
                not src.get('from_clock',end)<=start<end<=src.get('through_clock',-1)):
            raise ValueError('R19_UNQUALIFIED_AGGREGATE_WAGE_PROVENANCE')
        actual=_money(row.get('actual_paid_model'),'AGGREGATE_WAGE_PAID')
        due=_money(row.get('wage_due_sourcefree_model'),'AGGREGATE_WAGE_DUE')
        arrears=_money(row.get('wage_arrears'),'AGGREGATE_WAGE_ARREARS')
        if Decimal(str(actual))+Decimal(str(arrears))!=Decimal(str(due)):
            raise ValueError('R19_AGGREGATE_WAGE_NONCONSERVATION')
        seen.add(ref)
        paid+=Decimal(str(actual))
    if regime.get("arrears_repayment_policy")==ARREARS_POLICY:
        debts,_=_qualified_debts(world,regime,world["clock"])
        for settlement in world.get("wage_arrears_settlements",[]):
            if settlement.get("regime_ref")!=regime["id"] or settlement["clock"]>world["clock"]:continue
            paid+=sum((Decimal(str(p["paid"])) for p in settlement["payments"]
                       if p["worker"]==who),Decimal(0))
    assigned=sum((Decimal(str(_money(x["amount"],"PAST_RELIEF_TRANSFER")))
        for x in world.get("material_claims",[])
        if type(x) is dict and x.get("kind")=="ACTUAL_WAGE_FUNDED_RELIEF"
        and x.get("payer")==who and x.get("source_ref")==regime["id"]
        and type(x.get("amount")) in (int,float)),Decimal(0))
    if assigned>paid:
        raise ValueError("R19_RELIEF_EXCEEDS_PRIOR_ACTUAL_WAGES")
    return float(paid-assigned)

r={'id':'regime','controller':'boss'}
w={'clock':10,'accounts':{'worker':20},'material_claims':[{'worker':'worker','site':'shop','controller':'boss','clock':1,'wage':10}]}
reserved=deepcopy(w); reserved['accounts']={'worker':10,'earned_cash_escrow_example':10}; reserved['earned_household_cash_history']=[{'operation':'RESERVE_EARNED_CASH','amount':10,'actor':'worker','wage_source':{'claim_index':1,'paid':10}}]
spent=deepcopy(reserved); spent['accounts']={'worker':10,'earned_cash_escrow_example':0,'household':10}; spent['earned_household_cash_history'].append({'operation':'ACCEPT_EARNED_HOUSEHOLD_CASH','amount':10,'actor':'other'})
relief=deepcopy(spent); relief['material_claims'].append({'kind':'ACTUAL_WAGE_FUNDED_RELIEF','payer':'worker','source_ref':'regime','amount':3})
for name,world,expected in [('before',w,10),('reserved',reserved,10),('household_consumed',spent,10),('same_owner_relief',relief,7)]:
    actual=_uncommitted_paid_wage(world,r,'worker','shop')
    if actual!=expected: raise RuntimeError((name,actual,expected))
    print(name, actual)
