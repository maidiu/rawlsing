"""Prospectively authorized household allocation of actual future earnings.

Reuse the household due clock and simultaneous cash allocator. A pledge
does not pay, earn, bind the Other's psyche, or turn arrears into cash.
Only settled payment sources in the fixed due window qualify. The native
period allocation is already committed to the staged world before the
common boundary writer runs; no invented individual wage episode.
"""
from decimal import Decimal
from .types import stable_id,digest,copy
from .material_provisioning import _quantity

PLEDGE='PLEDGE_EARNED_HOUSEHOLD_CASH'
WITHDRAW='WITHDRAW_EARNED_HOUSEHOLD_PLEDGE'
OPERATIONS=frozenset((PLEDGE,WITHDRAW))
POLICY='FUTURE_PAID_EARNINGS_FIXED_DUE_WINDOW_R1'
REVIEW='REVIEW_OWN_EARNED_HOUSEHOLD_SETTLEMENTS'
REVIEW_SIGN='own_earned_household_settlement_review'
FIELD='standing_earned_scope'
BASIS='standing_earned_basis'
SLICES='standing_earned_source_slices'
ZERO=Decimal(0)


def _q(x):
    return _quantity(x,'EARNED_STANDING_AMOUNT')


def scope(world,c,actor,clock,*,active=True):
    site=c.get('earned_standing_worksite')
    if site is None:return None
    r=world.get('work_regimes',{}).get(site)
    if not r or r.get('site')!=site or r.get('controller') not in world['institutions']:return None
    contract=r.get('contracts',{}).get(actor)
    if (not contract or (active and contract.get('status')!='ACTIVE')
            or contract.get('worker')!=actor or contract.get('site')!=site
            or contract.get('controller')!=r['controller']
            or type(contract.get('accepted_at_clock')) is not int
            or not 0<=contract['accepted_at_clock']<=clock):return None
    return {'policy':POLICY,'site':site,'controller':r['controller'],'regime_ref':r['id'],
            'accepted_contract_ref':contract['id'],'accepted_at_clock':contract['accepted_at_clock']}


def validate_scope(world,c,pledge):
    s=pledge.get(FIELD)
    if type(s) is not dict or s.get('policy')!=POLICY or s.get('site')!=c.get('earned_standing_worksite'):
        raise ValueError('EARNED_STANDING_SCOPE')
    r=world.get('work_regimes',{}).get(s['site'])
    a=pledge['actor']
    if (not r or r.get('id')!=s.get('regime_ref') or r.get('controller')!=s.get('controller')
            or type(s.get('accepted_at_clock')) is not int
            or not 0<=s['accepted_at_clock']<pledge['clock']
            or s.get('accepted_contract_ref')!=stable_id('accepted_wage_contract',
                {'actor':a,'site':s['site'],'clock':s['accepted_at_clock'],'source':r['id']})):
        raise ValueError('EARNED_STANDING_CONTRACT_SCOPE')
    accepted=[e for e in world.get('public_history',[]) if e.get('actor')==a
        and e.get('action')=='ACCEPT_WORK_TERMS' and e.get('status')=='PERFORMED'
        and e.get('clock')==s['accepted_at_clock'] and e.get('institutional_policy_ref')==s['accepted_contract_ref']]
    own=[e for e in world.get('public_history',[]) if e.get('actor')==a
        and e.get('action')==PLEDGE and e.get('status')=='PERFORMED'
        and e.get('clock')==pledge['clock'] and e.get('object_ref')==c['id']]
    if len(accepted)!=1 or len(own)!=1 or pledge.get('actual_attempt_authority')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE':
        raise ValueError('EARNED_STANDING_MISSING_AUTHORIZATION')
    return s,r


def opportunities(world,actor,site):
    from .household_reproduction import _history,_active
    if not any(c.get('earned_standing_worksite') is not None for c in world.get('household_reproduction_charters',{}).values()):
        return []
    cs,ps,ws,_,_=_history(world);a=actor['id'];now=world['clock'];out=[]
    own_active=[p for p in ps.values() if p['actor']==a and p['kind']==PLEDGE and _active(p,ws,now)]
    for hid,c in cs.items():
        if c.get('earned_standing_worksite') is None or a not in c['contributors']:continue
        p=ps.get((hid,a));active=p is not None and _active(p,ws,now)
        if site==c['site'] and any(q.get('kind')==PLEDGE and q.get('actor')==a and q.get('household')==hid for q in world.get('household_support_history',[])):
            from .world import ordinary_actor_visual_access
            if ordinary_actor_visual_access(world,actor,site):out.append((REVIEW,hid,{'own_authorized_course_review_not_current_payment_fact':True}))
        if active and p['kind']==PLEDGE:
            out.append((WITHDRAW,hid,{'own_pledge_ref':p['id'],'no_future_settlement_after_withdrawal':True}))
        elif not active and not own_active and site==c['site']:
            s=scope(world,c,a,now)
            if s:out.append((PLEDGE,hid,{'policy':POLICY,'own_worksite':s['site'],
                'amount_per_due':c['cash_unit'],'interval':c['standing_interval'],'count':c['standing_count'],
                'actual_future_paid_earnings_only':True,'not_current_payment_or_guaranteed_fulfillment':True}))
    return out


def _payment_rows(world,a,s,start,end):
    site=s['site'];controller=s['controller'];regime_ref=s['regime_ref'];out=[]
    def append(key,kind,row,clock,paid,due=None,allocation=None):
        amount=_q(paid)
        if due is not None and amount>_q(due):raise ValueError('EARNED_STANDING_PAID_EXCEEDS_DUE')
        out.append({'source_key':key,'kind':kind,'clock':clock,'paid':float(amount),
            'source_digest':digest(row),**({'due':float(_q(due))} if due is not None else {}),
            **({'allocation_ref':allocation} if allocation is not None else {})})
    # Actual performed detailed work. At the common boundary the public act
    # and accounting claim exist, before its outward sensory sign is emitted.
    events={}
    for ev in world.get('public_history',[]):
        if (ev.get('actor')==a and ev.get('action') in ('WORK','SING')
                and ev.get('status')=='PERFORMED' and start<ev.get('clock',-1)<=end
                and ev.get('material_claim_ref') is not None):
            events.setdefault(ev['material_claim_ref'],[]).append(ev)
    for i,row in enumerate(world.get('material_claims',[]),1):
        if row.get('worker')!=a or row.get('site')!=site or row.get('controller')!=controller or 'wage' not in row:continue
        clock=row.get('clock',-2)+1
        if not start<clock<=end:continue
        if (len(events.get(i,[]))!=1 or events[i][0]['clock']!=clock
                or row.get('worker_control_of_output') is not False
                or row.get('work_regime_ref',regime_ref)!=regime_ref
                or _q(row['wage'])+_q(row['wage_unpaid'])!=_q(row['wage_due'])):
            raise ValueError('EARNED_STANDING_DETAILED_SOURCE')
        append(i,'DETAILED_WAGE',row,clock,row['wage'],row['wage_due'])
    for row in world.get('wage_labor_periods',[]):
        if (row.get('worker')!=a or row.get('site')!=site or row.get('controller')!=controller
                or row.get('work_regime_ref')!=regime_ref):continue
        first,last=row.get('start_clock'),row.get('end_clock')
        if type(first) is not int or type(last) is not int or not 0<=first<last:
            raise ValueError('EARNED_STANDING_AGGREGATE_CLOCK')
        if not start<last<=end:continue
        ref=row.get('id');src=row.get('source_ref')
        # Existing due-cut discipline prohibits a qualified interval from
        # crossing a due boundary. Do not count work before the authorization.
        if first<start:raise ValueError('EARNED_STANDING_AGGREGATE_STRADDLES_WINDOW')
        allocations=[x for x in world.get('historical_time_allocations',[]) if ref in x.get('wage_period_refs',[])]
        rs=world.get('routine_source_registry',{}).get(src,{})
        if (len(allocations)!=1 or allocations[0]['start_clock']!=first or allocations[0]['end_clock']!=last
                or allocations[0]['wage_period_refs'].count(ref)!=1
                or allocations[0].get('source_qualified_process_refs',[]).count(src)!=1
                or rs.get('actor')!=a or rs.get('kind')!='QUALIFIED_WAGE_LABOR' or rs.get('location')!=site
                or not rs.get('from_clock',last)<=first<last<=rs.get('through_clock',-1)
                or row.get('grade')!='SOURCEFREE_QUALIFIED_AGGREGATE_WAGE'
                or row.get('no_observed_individual_work_events') is not True
                or ref!=stable_id('aggregate_wage_work',{'world':world['id'],'worker':a,'controller':controller,
                    'source':src,'start':first,'days':last-first})
                or _q(row['actual_paid_model'])+_q(row['wage_arrears'])!=_q(row['wage_due_sourcefree_model'])):
            raise ValueError('EARNED_STANDING_AGGREGATE_SOURCE')
        append('AGGREGATE_WAGE:'+ref,'AGGREGATE_WAGE',row,last,row['actual_paid_model'],
               row['wage_due_sourcefree_model'],allocations[0]['id'])
    from .labor_dependency import _qualified_debts,ARREARS_POLICY
    regime=world['work_regimes'][site]
    if regime.get('arrears_repayment_policy')==ARREARS_POLICY:
        _qualified_debts(world,regime,end)
        for row in world.get('wage_arrears_settlements',[]):
            if row.get('regime_ref')!=regime_ref or not start<row.get('clock',-1)<=end:continue
            paid=sum((_q(p['paid']) for p in row['payments'] if p['worker']==a),ZERO)
            if paid>0:append('ACTUAL_ARREARS_REPAYMENT:'+row['id'],'ACTUAL_ARREARS_REPAYMENT',row,row['clock'],float(paid))
    if len({r['source_key'] for r in out})!=len(out):raise ValueError('EARNED_STANDING_DUPLICATE_PAYMENT')
    return sorted(out,key=lambda r:(r['clock'],str(r['source_key'])))


def source_consumed(world,actor,key,*,before=None):
    """Earlier actual standing attribution blocks the manual whole-source route.

    A later remainder can still be used by the general earned-capacity
    owner; do not silently treat partial attribution as a fresh whole lot.
    """
    return any(r.get('kind')=='STANDING_CASH_SETTLEMENT' and r.get('actor')==actor
        and (before is None or r['clock']<before)
        and any(q['source_key']==key and _q(q['amount'])>0 for q in r.get(SLICES,[]))
        for r in world.get('household_support_history',[]))


def window_basis(world,pledge,charter,clock):
    s,_=validate_scope(world,charter,pledge);a=pledge['actor']
    start=clock-charter['standing_interval']
    if start<pledge['clock']:raise ValueError('EARNED_STANDING_PREAUTHORIZATION_WINDOW')
    receipts=_payment_rows(world,a,s,start,clock)
    from .earned_payment_review import source_key
    manually_designated={source_key(r['wage_source']) for r in world.get('earned_household_cash_history',[])
        if r.get('operation')=='RESERVE_EARNED_CASH' and r.get('actor')==a and r.get('clock',clock+1)<=clock}
    available=[r for r in receipts if r['source_key'] not in manually_designated]
    # Relief is already materially paid. Its fungible historical attribution
    # may compete with this window: conservatively subtract all in-window
    # relief from these otherwise eligible payments, never from owed wages.
    relief=[{'claim_index':i,'amount':float(_q(r['amount'])),'source_digest':digest(r)}
        for i,r in enumerate(world.get('material_claims',[]),1)
        if r.get('kind')=='ACTUAL_WAGE_FUNDED_RELIEF' and r.get('payer')==a
        and r.get('source_ref')==s['regime_ref'] and start<r.get('clock',-1)<=clock]
    relief_total=sum((_q(r['amount']) for r in relief),ZERO)
    actual=sum((_q(r['paid']) for r in available),ZERO)
    available_total=max(ZERO,actual-relief_total)
    return {'policy':POLICY,'from_clock_exclusive':start,'through_clock':clock,
        'scope':copy(s),'receipts':receipts,'excluded_manual_sources':[r['source_key'] for r in receipts if r['source_key'] in manually_designated],
        'competing_relief':relief,'eligible_paid':float(actual),'net_paid_capacity':float(available_total),
        'capped_request':float(min(_q(charter['cash_unit']),available_total)),
        'not_prior_cash_or_unpaid_debt_or_automatic_experience':True}


def slices(basis,paid):
    """Conservative allocation after in-window relief, stable source order."""
    exclude=set(basis['excluded_manual_sources'])
    relief=sum((_q(r['amount']) for r in basis['competing_relief']),ZERO)
    need=_q(float(paid));out=[]
    for row in basis['receipts']:
        if row['source_key'] in exclude:continue
        cap=_q(row['paid']);skip=min(cap,relief);relief-=skip;cap-=skip
        amount=min(need,cap);need-=amount
        if amount>0:out.append({'source_key':row['source_key'],'amount':float(amount)})
    if need:raise ValueError('EARNED_STANDING_PAYMENT_EXCEEDS_SOURCE')
    return out


def standing_paid_attribution(world,regime,worker):
    # The household owner's replay verifies the finite due course and its
    # source slices; no independent second balance or duplicated liability.
    if not any(r.get(BASIS) is not None for r in world.get('household_support_history',[])):return ZERO
    from .household_reproduction import _history
    _history(world)
    return sum((_q(r['cash_paid']) for r in world['household_support_history']
        if r.get('kind')=='STANDING_CASH_SETTLEMENT' and r.get('actor')==worker
        and r.get(BASIS,{}).get('scope',{}).get('regime_ref')==regime['id']),ZERO)


def own_settlement_statement(world,actor,household,as_of):
    """Own authored standing course only, not the purse or Others' accounts."""
    from .household_reproduction import _history,_qualified_standing_allocations
    cs,_,_,_,_=_history(world)
    c=cs.get(household)
    if c is None or actor not in c['contributors']:raise ValueError('EARNED_STANDING_REVIEW_ASSOCIATION')
    rows=world.get('household_support_history',[])
    if not any(q['actor']==actor and q['household']==household and q['kind']==PLEDGE and q['clock']<=as_of for q in rows):
        raise ValueError('EARNED_STANDING_REVIEW_NO_OWN_AUTHORIZATION')
    groups=_qualified_standing_allocations(world,cs,rows)
    out=[]
    for ref,group in groups.items():
        for q in group['settlements']:
            if q['actor']!=actor or q['household']!=household or q['clock']>as_of or BASIS not in q:continue
            out.append({'settlement_ref':q['id'],'settlement_digest':digest(q),'allocation_ref':ref,
                'pledge_ref':q['pledge_ref'],'clock':q['clock'],'requested':c['cash_unit'],
                'paid':q['cash_paid'],'unfunded':q['cash_unfunded'],
                'not_current_purse_or_other_finances':True})
    return sorted(out,key=lambda q:(q['clock'],q['settlement_ref']))[-12:]


def settlement_review_sign(world,row):
    from .world import add_cue
    if row.get('operation')!=REVIEW:return None
    cue=add_cue(world,REVIEW_SIGN,['own_earned_household_settlement_review'],
        location=row['site'],private_to=row['actor'],source_actor=row['actor'],
        description='Own earlier standing household contribution results.')
    cue.update(earned_standing_review_ref=row['id'],reviewed_settlements=copy(row['statement_sources']))
    return cue['id']


def qualified_settlement_review_sign(world,actor,cue,site):
    from .earned_household_cash import history
    a=actor['id']
    if (cue.get('kind')!=REVIEW_SIGN or cue.get('private_to')!=a or cue.get('source_actor')!=a
            or cue.get('location')!=site or cue.get('modality')!='visual' or actor['body']['language']<.35):return False
    history(world)
    rows=[r for r in world.get('earned_household_cash_history',[]) if r.get('id')==cue.get('earned_standing_review_ref')]
    if len(rows)!=1:return False
    r=rows[0]
    return bool(r['operation']==REVIEW and r['actor']==a and r['site']==site and r['clock']==cue.get('clock')
        and r['statement_sources']==cue.get('reviewed_settlements')
        and len([e for e in world.get('public_history',[]) if e.get('earned_household_act_ref')==r['id']
            and e.get('earned_standing_review_cue_ref')==cue.get('id')])==1)
