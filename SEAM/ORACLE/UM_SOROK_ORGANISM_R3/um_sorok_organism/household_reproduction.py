"""Independent household material reproduction through actual contributions.

A purse is not a merged psyche. A standing authorization is not daily consent,
labor, or a witnessed event. Purchases create real cargo, not remote feeding.
All writes occur in the existing world or its actual clock boundary transaction.
"""
from decimal import Decimal
from .types import stable_id,digest,copy,GRADE
from .material_provisioning import _quantity,_allocate
from .standing_earned import (PLEDGE as EARNED_PLEDGE, WITHDRAW as EARNED_WITHDRAW, OPERATIONS as EARNED_STANDING_OPERATIONS, FIELD as EARNED_SCOPE, BASIS as EARNED_BASIS, SLICES as EARNED_SLICES)
PLEDGES=frozenset(('PLEDGE_HOUSEHOLD_CASH',EARNED_PLEDGE))
WITHDRAWALS=frozenset(('WITHDRAW_HOUSEHOLD_PLEDGE',EARNED_WITHDRAW))

POLICY='SOURCEFREE_FINITE_HOUSEHOLD_PURSE_R1'
STANDING_ALLOCATION_POLICY='SOURCEFREE_SIMULTANEOUS_STANDING_HOUSEHOLD_ALLOCATION_R1'
STANDING_ALLOCATION_FIELDS=frozenset(('standing_allocation_policy','standing_payer_opening','standing_claim_count','standing_allocation_ref'))
OPERATIONS=frozenset(('CONTRIBUTE_HOUSEHOLD_CASH','CONTRIBUTE_HOUSEHOLD_FOOD',
    'BUY_HOUSEHOLD_FOOD','DELIVER_HOUSEHOLD_FOOD','PLEDGE_HOUSEHOLD_CASH','WITHDRAW_HOUSEHOLD_PLEDGE'))

def _charters(world):
    rows=world.get('household_reproduction_charters',{})
    if type(rows) is not dict:raise ValueError('HOUSEHOLD_INVALID_CHARTERS')
    purses=set();sites=set();ids=set()
    for key,c in rows.items():
        if (type(key) is not str or not key or type(c) is not dict or c.get('id')!=key
            or c.get('policy')!=POLICY or type(c.get('source_ref')) is not str or not c['source_ref']
            or c.get('site') not in world['sites'] or c['site'] in sites
            or not world['sites'][c['site']].get('shared_household_food')
            or type(c.get('purse')) is not str or not c['purse'] or c['purse'] in purses
            or c['purse'] in world.get('positions',{}) or c['purse'] in world.get('institutions',{})
            or c['purse'] in world.get('neighbor_users',{}) or c['purse'] not in world['accounts']):
            raise ValueError('HOUSEHOLD_INVALID_CHARTER')
        for k in ('members','contributors','shoppers','markets'):
            v=c.get(k)
            if type(v) is not list or not v or any(type(x) is not str or not x for x in v) or len(v)!=len(set(v)):
                raise ValueError('HOUSEHOLD_INVALID_ROSTER:'+k)
        if (not set(c['members']).issubset(world.get('positions',{}))
                or not set(c['contributors']+c['shoppers']).issubset(c['members'])
                or not set(c['markets']).issubset(world['sites']) or c['site'] in c['markets']):
            raise ValueError('HOUSEHOLD_INVALID_MEMBER_OR_MARKET')
        if (type(c.get('standing_interval')) is not int or not 1<=c['standing_interval']<=365
                or type(c.get('standing_count')) is not int or not 1<=c['standing_count']<=120):
            raise ValueError('HOUSEHOLD_INVALID_STANDING_WINDOW')
        if c.get('earned_standing_worksite') is not None and c['earned_standing_worksite'] not in c['markets']:
            raise ValueError('HOUSEHOLD_INVALID_EARNED_STANDING_WORKSITE')
        _quantity(c.get('cash_unit'),'HOUSEHOLD_CASH_UNIT',positive=True)
        _quantity(world['accounts'][c['purse']],'HOUSEHOLD_PURSE')
        purses.add(c['purse']);sites.add(c['site']);ids.add(key)
    return rows

def _history(world):
    cs=_charters(world);rows=world.get('household_support_history',[]);seen=set();pledges={};withdrawals={};due={};cargo={}
    if type(rows) is not list:raise ValueError('HOUSEHOLD_INVALID_HISTORY')
    prior_clock=-1;purchase_indices=set()
    for r in rows:
        if type(r) is not dict:raise ValueError('HOUSEHOLD_INVALID_RECEIPT')
        c=cs.get(r.get('household'));base={k:v for k,v in r.items() if k!='id'}
        if (c is None or r.get('charter_digest')!=digest(c) or r.get('id')!=stable_id('household_support',base)
                or r['id'] in seen or type(r.get('clock')) is not int or r['clock']<prior_clock or r['clock']>world['clock']+1):
            raise ValueError('HOUSEHOLD_INVALID_RECEIPT')
        prior_clock=r['clock']
        seen.add(r['id']);kind=r['kind'];actor=r['actor'];key=(r['household'],actor)
        if kind in PLEDGES:
            if kind==EARNED_PLEDGE:
                from .standing_earned import validate_scope
                validate_scope(world,c,r)
                if any(p['kind']==EARNED_PLEDGE and p['actor']==actor and _active(p,withdrawals,r['clock']-1) for p in pledges.values()):
                    raise ValueError('HOUSEHOLD_OVERLAPPING_EARNED_PLEDGE')
            elif EARNED_SCOPE in r:raise ValueError('HOUSEHOLD_EARNED_SCOPE_ON_GENERAL_PLEDGE')
            if actor not in c['contributors'] or key in pledges and _active(pledges[key],withdrawals,r['clock']-1):raise ValueError('HOUSEHOLD_INVALID_PLEDGE')
            if (r.get('first_due')!=r['clock']+c['standing_interval'] or r.get('last_due')!=r['clock']+c['standing_interval']*c['standing_count']):raise ValueError('HOUSEHOLD_INVALID_PLEDGE_WINDOW')
            old=pledges.get(key)
            if old is not None:
                limit=min(old['last_due'],withdrawals.get(old['id'],old['last_due']+1)-1)
                expected=list(range(old['first_due'],limit+1,c['standing_interval']))
                if due[old['id']]!=expected:raise ValueError('HOUSEHOLD_SUPERSEDED_PLEDGE_MISSING_SETTLEMENT')
            pledges[key]=r;due[r['id']]=[]
        elif kind in WITHDRAWALS:
            q=pledges.get(key)
            if q is None or q['id']!=r.get('pledge_ref') or not _active(q,withdrawals,r['clock']-1):raise ValueError('HOUSEHOLD_INVALID_WITHDRAWAL')
            if (kind==EARNED_WITHDRAW)!=(q['kind']==EARNED_PLEDGE):raise ValueError('HOUSEHOLD_WITHDRAWAL_KIND_MISMATCH')
            if kind==EARNED_WITHDRAW:
                ev=[e for e in world.get('public_history',[]) if e.get('actor')==actor and e.get('action')==kind and e.get('status')=='PERFORMED' and e.get('clock')==r['clock'] and e.get('object_ref')==c['id']]
                if len(ev)!=1 or r.get('actual_attempt_authority')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE':raise ValueError('HOUSEHOLD_EARNED_WITHDRAWAL_MISSING_ACT')
            withdrawals[q['id']]=r['clock']
        elif kind=='STANDING_CASH_SETTLEMENT':
            q=pledges.get(key)
            if q is None or q['id']!=r.get('pledge_ref') or not _active(q,withdrawals,r['clock']) or r['clock']!=q['first_due']+len(due[q['id']])*c['standing_interval']:
                raise ValueError('HOUSEHOLD_INVALID_DUE_RECEIPT')
            paid=_quantity(r.get('cash_paid'),'HOUSEHOLD_DUE_PAID');req=_quantity(c['cash_unit'],'HOUSEHOLD_DUE_REQUEST')
            if paid>req or r.get('cash_unfunded')!=float(req-paid):raise ValueError('HOUSEHOLD_INVALID_DUE_AMOUNT')
            due[q['id']].append(r['clock'])
        elif kind=='BUY_HOUSEHOLD_FOOD':
            if actor not in c['shoppers'] or r['location'] not in c['markets'] or r.get('food_units')!=1:raise ValueError('HOUSEHOLD_INVALID_PURCHASE')
            index=r.get('material_claim_index');claims=world.get('material_claims',[])
            if type(index) is not int or not 1<=index<=len(claims):raise ValueError('HOUSEHOLD_PURCHASE_SOURCE_MISSING')
            q=claims[index-1]
            if (q.get('kind')!='FOOD_PURCHASE' or q.get('clock')!=r['clock']-1 or q.get('buyer')!=c['purse']
                or q.get('household')!=c['id'] or q.get('purchaser')!=actor or q.get('site')!=r['location']
                or q.get('price_paid')!=r.get('price_paid') or q.get('goods_transferred')!=1):
                raise ValueError('HOUSEHOLD_PURCHASE_SOURCE_DIVERGENCE')
            if index in purchase_indices:raise ValueError('HOUSEHOLD_PURCHASE_SOURCE_ALREADY_BOUND')
            purchase_indices.add(index)
            cargo[key]=cargo.get(key,0)+1
        elif kind=='DELIVER_HOUSEHOLD_FOOD':
            if actor not in c['shoppers'] or r['location']!=c['site'] or r.get('food_units')!=1 or cargo.get(key,0)<1:raise ValueError('HOUSEHOLD_INVALID_DELIVERY')
            cargo[key]-=1
        elif kind in ('CONTRIBUTE_HOUSEHOLD_CASH','CONTRIBUTE_HOUSEHOLD_FOOD'):
            if kind=='CONTRIBUTE_HOUSEHOLD_CASH' and r.get('cash_paid')!=c['cash_unit']:
                raise ValueError('HOUSEHOLD_CONTRIBUTION_AMOUNT_DIVERGENCE')
            if kind=='CONTRIBUTE_HOUSEHOLD_FOOD' and r.get('food_units')!=1:raise ValueError('HOUSEHOLD_CONTRIBUTION_AMOUNT_DIVERGENCE')
            if actor not in c['contributors'] or r['location']!=c['site']:raise ValueError('HOUSEHOLD_INVALID_CONTRIBUTION')
        else:raise ValueError('HOUSEHOLD_UNKNOWN_RECEIPT')
    # The cargo is derived from actual receipts; it cannot become personal
    # held food, be silently consumed, or appear at home ahead of delivery.
    _qualified_standing_allocations(world,cs,rows)
    return cs,pledges,withdrawals,due,cargo

def _standing_allocation_ref(world,actor,clock,opening,claims):
    return stable_id('household_standing_allocation',{'world':world['id'],'actor':actor,'clock':clock,
        'payer_opening':float(opening),'claims':sorted(claims,key=lambda x:x['id']),
        'policy':STANDING_ALLOCATION_POLICY})


def _qualified_standing_allocations(world,cs,rows):
    """Replay one actual opening pool against all due authorizations.
    
    Legacy rows without allocation evidence retain their original narrow
    scope; do not retroactively reconstruct their opening cash. New groups
    cannot be partially qualified or allocate the same purse contribution
    twice. This is accounting evidence, not a new obligation or daily act.
    """
    groups={};pledges={};withdrawals={}
    for row in rows:
        kind=row['kind']
        if kind in PLEDGES:pledges[row['id']]=row
        elif kind in WITHDRAWALS:withdrawals[row['pledge_ref']]=row['clock']
        elif kind=='STANDING_CASH_SETTLEMENT':
            groups.setdefault((row['actor'],row['clock']),[]).append(row)
        if kind!='STANDING_CASH_SETTLEMENT' and STANDING_ALLOCATION_FIELDS & set(row):
            raise ValueError('HOUSEHOLD_STANDING_FIELDS_ON_NONSTANDING_ACT')
    from .standing_earned import window_basis,slices
    out={}
    for (actor,clock),settlements in groups.items():
        if not any(STANDING_ALLOCATION_FIELDS & set(row) for row in settlements):continue
        if any(not STANDING_ALLOCATION_FIELDS<=set(row) for row in settlements):
            raise ValueError('HOUSEHOLD_STANDING_ALLOCATION_INCOMPLETE_EVIDENCE')
        claims=[];earned={}
        for p in pledges.values():
            if (p['actor']!=actor or not p['first_due']<=clock<=p['last_due']
                    or clock>=withdrawals.get(p['id'],p['last_due']+1)):continue
            charter=cs[p['household']]
            if (clock-p['first_due'])%charter['standing_interval']==0:
                if p['kind']==EARNED_PLEDGE:
                    b=window_basis(world,p,charter,clock);earned[p['id']]=b
                    claims.append({'id':p['id'],'requested_units':str(_quantity(b['capped_request'],'HOUSEHOLD_EARNED_CAP')),
                        'earned_basis_digest':digest(b)})
                else:claims.append({'id':p['id'],'requested_units':str(_quantity(charter['cash_unit'],'HOUSEHOLD_CASH_UNIT'))})
        refs=[row['pledge_ref'] for row in settlements]
        if sorted(refs)!=sorted(q['id'] for q in claims):
            raise ValueError('HOUSEHOLD_STANDING_ALLOCATION_CLAIM_ESTATE')
        opening=_quantity(settlements[0]['standing_payer_opening'],'HOUSEHOLD_STANDING_OPENING')
        ident=_standing_allocation_ref(world,actor,clock,opening,claims)
        allocated={q['id']:v for q,v in _allocate(opening,claims)}
        for row in settlements:
            b=earned.get(row['pledge_ref'])
            if b is not None:
                if row.get(EARNED_BASIS)!=b or row.get(EARNED_SLICES)!=slices(b,row['cash_paid']):
                    raise ValueError('HOUSEHOLD_EARNED_STANDING_SOURCE_DIVERGENCE')
            elif EARNED_BASIS in row or EARNED_SLICES in row:raise ValueError('HOUSEHOLD_EARNED_BASIS_ON_GENERAL_SETTLEMENT')
            if (row['standing_allocation_policy']!=STANDING_ALLOCATION_POLICY
                    or _quantity(row['standing_payer_opening'],'HOUSEHOLD_STANDING_OPENING')!=opening
                    or type(row['standing_claim_count']) is not int or row['standing_claim_count']!=len(claims)
                    or row['standing_allocation_ref']!=ident
                    or _quantity(row['cash_paid'],'HOUSEHOLD_STANDING_ACTUAL')!=allocated.get(row['pledge_ref'],Decimal(0))):
                raise ValueError('HOUSEHOLD_STANDING_ALLOCATION_DIVERGENCE')
        out[ident]={'actor':actor,'clock':clock,'opening':float(opening),
            'settlements':sorted(settlements,key=lambda x:x['pledge_ref'])}
    return out


def actual_household_standing_settlement(world,household_ref,settlement_ref):
    """Qualified actual transfer or shortfall, distinct from a detailed act.
    
    Neither the recorded opening nor the amount paid establishes present
    spendability, future debt, individual receipt, or purpose. Legacy
    rows lacking a replayable pool remain unqualified for this narrower read.
    """
    cs,_,_,_,_=_history(world)
    c=cs.get(household_ref)
    if c is None:return None
    groups=_qualified_standing_allocations(world,cs,world.get('household_support_history',[]))
    matches=[(ident,group,row) for ident,group in groups.items() for row in group['settlements']
        if row['id']==settlement_ref and row['household']==household_ref and row['clock']<=world['clock']]
    if not matches:return None
    if len(matches)!=1:raise ValueError('HOUSEHOLD_STANDING_SETTLEMENT_AMBIGUOUS')
    ident,group,row=matches[0]
    basis={'household_ref':household_ref,'site':c['site'],'actor_ref':row['actor'],'clock':row['clock'],
           'pledge_ref':row['pledge_ref'],'settlement_ref':settlement_ref,'settlement_digest':digest(row),
           'allocation_ref':ident,'allocation_count':len(group['settlements']),
           'cash_requested':float(_quantity(c['cash_unit'],'HOUSEHOLD_CASH_UNIT')),
           'cash_paid':row['cash_paid'],'cash_unfunded':row['cash_unfunded'],
           'not_current_purse_balance_or_daily_act_or_future_debt':True,
           'not_actor_receipt_or_purpose_or_collective_assent':True,'grade':GRADE,
           **({EARNED_BASIS:copy(row[EARNED_BASIS]),EARNED_SLICES:copy(row[EARNED_SLICES])} if EARNED_BASIS in row else {})}
    return {**basis,'id':stable_id('actual_household_standing_settlement',basis)}


def _active(p,withdrawals,clock):
    return p['clock']<=clock<=p['last_due'] and (p['id'] not in withdrawals or clock<withdrawals[p['id']])

def household_member_draw_allowed(world,actor,site):
    rows=[c for c in _charters(world).values() if c['site']==site]
    return not rows or actor in rows[0]['members']

def _row(world,c,actor,kind,clock,**fields):
    r={'household':c['id'],'charter_digest':digest(c),'actor':actor,'kind':kind,'clock':clock,
       'not_inferred_shared_psyche_or_motive':True,'grade':GRADE,**fields}
    r['id']=stable_id('household_support',r);return r

def _next_due(world):
    cs,ps,ws,ds,_=_history(world);rows=[]
    for p in ps.values():
        c=cs[p['household']];t=p['first_due']+len(ds[p['id']])*c['standing_interval']
        if t<=p['last_due'] and (p['id'] not in ws or t<ws[p['id']]):rows.append((t,p,c))
    return rows

def next_household_boundary(world,horizon):
    now=world['clock'];rows=_next_due(world)
    if any(t<=now for t,_,_ in rows):raise ValueError('HOUSEHOLD_MISSED_CONTRIBUTION_BOUNDARY')
    times=[(t,p['id']) for t,p,_ in rows if t<=now+horizon]
    if not times:return None
    t,ref=min(times);return {'at':t,'kind':'HOUSEHOLD_STANDING_CONTRIBUTION_DUE','source_ref':ref,'actor':None,'grade':GRADE}

def settle_household_boundary(world):
    """At most actually held opening cash; simultaneous standing claims.
    The previous interval's completed wage can fund a new transfer, never
    its earlier meals or purchases. No invented individual contribution act.
    """
    now=world['clock'];rows=_next_due(world)
    if any(t<now for t,_,_ in rows):raise ValueError('HOUSEHOLD_MISSED_CONTRIBUTION_BOUNDARY')
    from .standing_earned import window_basis,slices
    claims={};pmap={};earned={}
    for t,p,c in rows:
        if t!=now:continue
        if p['kind']==EARNED_PLEDGE:
            b=window_basis(world,p,c,now);earned[p['id']]=b
            q={'id':p['id'],'requested_units':str(_quantity(b['capped_request'],'HOUSEHOLD_EARNED_CAP')),
                'earned_basis_digest':digest(b)}
        else:q={'id':p['id'],'requested_units':str(_quantity(c['cash_unit'],'HOUSEHOLD_CASH_UNIT'))}
        claims.setdefault(p['actor'],[]).append(q);pmap[p['id']]=(p,c)
    if not claims:return []
    from .world import _exact_material_delta,_cash_amount
    delta={};result=[]
    for a,qs in sorted(claims.items()):
        cash=_quantity(world['accounts'].get(a,0),'HOUSEHOLD_PAYER_CASH')
        allocation_ref=_standing_allocation_ref(world,a,now,cash,qs)
        allocation={q['id']:v for q,v in _allocate(cash,qs)}
        for q in sorted(qs,key=lambda x:x['id']):
            paid=allocation.get(q['id'],Decimal(0))
            p,c=pmap[q['id']];requested=_quantity(c['cash_unit'],'HOUSEHOLD_CASH_UNIT')
            b=earned.get(q['id'])
            delta[a]=delta.get(a,Decimal(0))-paid;delta[c['purse']]=delta.get(c['purse'],Decimal(0))+paid
            result.append(_row(world,c,a,'STANDING_CASH_SETTLEMENT',now,pledge_ref=p['id'],
                cash_paid=float(paid),cash_unfunded=float(requested-paid),
                standing_allocation_policy=STANDING_ALLOCATION_POLICY,standing_payer_opening=float(cash),
                standing_claim_count=len(qs),standing_allocation_ref=allocation_ref,
                no_daily_actor_act_or_recipient_assent_inferred=True,
                **({EARNED_BASIS:b,EARNED_SLICES:slices(b,paid)} if b is not None else {})))
    after={a:_exact_material_delta(_cash_amount(world['accounts'].get(a,0),'HOUSEHOLD_ACCOUNT'),v,'HOUSEHOLD_TRANSFER') for a,v in delta.items()}
    if sum(delta.values(),Decimal(0))!=0:raise ValueError('HOUSEHOLD_NONCONSERVATION')
    # Requalify the complete new claim estate before any authoritative write.
    staged={**world,'accounts':{**world['accounts'],**after},
            'household_support_history':[*world.get('household_support_history',[]),*result]}
    _history(staged)
    world['accounts'].update(after);world.setdefault('household_support_history',[]).extend(result)
    return result

def settle_household_action(world,actors,attempt,location):
    """All six operations require the acting party's actual authored attempt."""
    cs,ps,ws,ds,cargo=_history(world);a=attempt.actor;kind=attempt.action;c=cs.get(attempt.object_ref) if type(attempt.object_ref) is str else None
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    if c is None or actors[a]['role']!='adult' or kind not in OPERATIONS|EARNED_STANDING_OPERATIONS or attempt.target is not None:return blocked('NO_QUALIFIED_HOUSEHOLD_COURSE')
    clock=world['clock']+1;key=(c['id'],a);p=ps.get(key);fields={'location':location,'actual_attempt_authority':attempt.intention}
    from .world import _exact_material_delta,_cash_amount,_effective_material_controller
    if kind in EARNED_STANDING_OPERATIONS:
        from .standing_earned import opportunities,scope
        if attempt.intention!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE' or not any(op==kind and hid==c['id'] for op,hid,_ in opportunities(world,actors[a],location)):
            return blocked('EARNED_STANDING_EXACT_OWN_AUTHORIZATION_REQUIRED')
        if kind==EARNED_PLEDGE:
            fields.update(first_due=clock+c['standing_interval'],last_due=clock+c['standing_interval']*c['standing_count'],
                not_current_payment=True,**{EARNED_SCOPE:scope(world,c,a,clock-1)})
        else:fields['pledge_ref']=p['id']
    elif kind=='WITHDRAW_HOUSEHOLD_PLEDGE':
        if p is not None and p['kind']==EARNED_PLEDGE:return blocked('EARNED_STANDING_OWN_WITHDRAWAL_REQUIRED')
        if p is None or not _active(p,ws,clock-1):return blocked('NO_ACTIVE_OWN_HOUSEHOLD_PLEDGE')
        fields['pledge_ref']=p['id']
    elif kind=='PLEDGE_HOUSEHOLD_CASH':
        if location!=c['site'] or a not in c['contributors'] or p is not None and _active(p,ws,clock-1):return blocked('HOUSEHOLD_PLEDGE_UNAVAILABLE')
        fields.update(first_due=clock+c['standing_interval'],last_due=clock+c['standing_interval']*c['standing_count'],not_current_payment=True)
    elif kind=='CONTRIBUTE_HOUSEHOLD_CASH':
        if location!=c['site'] or a not in c['contributors']:return blocked('HOUSEHOLD_CONTRIBUTION_UNAVAILABLE')
        amount=_quantity(c['cash_unit'],'HOUSEHOLD_CASH_UNIT');owned=_quantity(world['accounts'].get(a,0),'HOUSEHOLD_CONTRIBUTOR_CASH')
        if owned<amount:return blocked('HOUSEHOLD_INSUFFICIENT_PERSONAL_CASH')
        after={a:_exact_material_delta(float(owned),-amount,'HOUSEHOLD_CASH_DEBIT'),c['purse']:_exact_material_delta(world['accounts'][c['purse']],amount,'HOUSEHOLD_CASH_CREDIT')}
        world['accounts'].update(after);fields['cash_paid']=float(amount)
    elif kind=='CONTRIBUTE_HOUSEHOLD_FOOD':
        if location!=c['site'] or a not in c['contributors']:return blocked('HOUSEHOLD_CONTRIBUTION_UNAVAILABLE')
        held=_quantity(world.get('holdings',{}).get(a,{}).get('food',0),'HOUSEHOLD_PERSONAL_FOOD')
        if held<1:return blocked('HOUSEHOLD_NO_PERSONAL_FOOD')
        stock=_quantity(world['sites'][location].get('food',0),'HOUSEHOLD_STORE')
        world['holdings'][a]['food']=float(held-1);world['sites'][location]['food']=float(stock+1);fields['food_units']=1
    elif kind=='BUY_HOUSEHOLD_FOOD':
        if a not in c['shoppers'] or location not in c['markets']:return blocked('HOUSEHOLD_MARKET_UNAVAILABLE')
        from .material_conjunction import evaluate_material_conjunction
        gate=evaluate_material_conjunction(world,a,location,'BUY_FOOD')
        if gate['decision'] in ('BLOCKED','UNRESOLVED'):return blocked('HOUSEHOLD_MARKET_RIGHT_WITHHELD')
        site=world['sites'][location];seller,error=_effective_material_controller(world,location,site)
        if error or seller is None or seller==c['purse']:return blocked('HOUSEHOLD_NO_OBJECTIVE_SELLER')
        stock=_quantity(site.get('food',0),'HOUSEHOLD_MARKET_STOCK');cost=_quantity(site.get('food_price',1.),'HOUSEHOLD_MARKET_PRICE')
        purse=_quantity(world['accounts'][c['purse']],'HOUSEHOLD_PURSE')
        if stock<1 or purse<cost:return blocked('HOUSEHOLD_MARKET_MATERIAL_SHORTFALL')
        accounts=copy(world['accounts']);accounts.update({c['purse']:_exact_material_delta(float(purse),-cost,'HOUSEHOLD_PURSE_DEBIT'),seller:_exact_material_delta(_cash_amount(accounts.get(seller,0),'HOUSEHOLD_SELLER_CASH'),cost,'HOUSEHOLD_SELLER_CREDIT')})
        claim={'kind':'FOOD_PURCHASE','clock':world['clock'],'buyer':c['purse'],'household':c['id'],'purchaser':a,
            'site':location,'seller':seller,'price_paid':float(cost),'goods_transferred':1,'not_actor_psychic_motive':True}
        claims=[*world.get('material_claims',[]),claim];settlement=None
        from .labor_dependency import ARREARS_POLICY,settle_arrears_from_sale
        regime=world.get('work_regimes',{}).get(location,{})
        if seller==regime.get('controller') and regime.get('arrears_repayment_policy')==ARREARS_POLICY:
            staged={**world,'accounts':accounts,'material_claims':claims,'wage_arrears_settlements':list(world.get('wage_arrears_settlements',[]))}
            settlement=settle_arrears_from_sale(staged,micro_claim_index=len(claims))
        site['food']=float(stock-1);world['accounts'].update(accounts);world.setdefault('material_claims',[]).append(claim)
        if settlement:world.setdefault('wage_arrears_settlements',[]).append(settlement)
        fields.update(food_units=1,price_paid=float(cost),material_claim_index=len(claims),cargo_not_personal_food=True)
    elif kind=='DELIVER_HOUSEHOLD_FOOD':
        if a not in c['shoppers'] or location!=c['site'] or cargo.get(key,0)<1:return blocked('HOUSEHOLD_NO_PRESENT_CARGO')
        stock=_quantity(world['sites'][location].get('food',0),'HOUSEHOLD_STORE')
        world['sites'][location]['food']=float(stock+1);fields['food_units']=1
    r=_row(world,c,a,kind,clock,**fields);world.setdefault('household_support_history',[]).append(r)
    return {'status':'PERFORMED','outcome':kind+'_PERFORMED','receipt_ref':r['id']}


def personally_lived_household_activity(world,actor,household_ref):
    """Actual own household act with a retained personal occurrence receipt.

    Standing transfers are never fabricated as own detailed acts. Household
    quantities and other actors' contributions remain objective material
    history rather than the actor's experienced content.
    """
    from .ordinary_occasions import _personally_lived_occurrence
    cs,_,_,_,_=_history(world)
    if household_ref not in cs:return []
    aid=actor['id'];out=[]
    events={}
    for ev in world.get('public_history',[]):
        if (ev.get('actor')==aid and ev.get('object_ref')==household_ref
                and ev.get('action') in OPERATIONS and ev.get('status')=='PERFORMED'):
            events.setdefault((ev['clock'],ev['action']),[]).append(ev)
    for row in world.get('household_support_history',[]):
        if row['household']!=household_ref or row['actor']!=aid or row['kind'] not in OPERATIONS:continue
        matches=events.get((row['clock'],row['kind']),[])
        if len(matches)!=1:raise ValueError('HOUSEHOLD_ACTUAL_OWN_OCCURRENCE_DIVERGENCE')
        own=_personally_lived_occurrence(world,actor,matches[0],row['kind'],row['location'])
        if own is None:continue
        basis={'actor':aid,'household_ref':household_ref,'operation':row['kind'],
            'clock':row['clock'],'site':row['location'],**own,
            'not_inferred_motive_or_other_member_knowledge':True,'grade':GRADE}
        basis['id']=stable_id('personally_lived_household_activity',basis)
        out.append(basis)
    return sorted(out,key=lambda x:(x['clock'],x['id']))


def _cargo_option(aid,clock,hid,refs):
    return {'option_id':stable_id('own_household_cargo_continuation',{'actor':aid,'clock':clock,
              'household':hid,'own_purchase_refs':refs}),
         'actor':aid,'as_of_clock':clock,'operation':'DELIVER_HOUSEHOLD_FOOD',
         'project_id':None,'grounds_status':'OWN_LIVED_HOUSEHOLD_PURCHASE_CONTINUATION',
         'binding_status':'OWN_PURCHASE_NOT_MEAL_OR_NEW_END',
         'own_purchase_refs':refs,'world_request':{'operation':'DELIVER_HOUSEHOLD_FOOD',
             'addressed_party_ref':None,'material_object_ref':hid},
         'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
         'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE}


def _own_cargo_continuation(world,actor,access,option,cs,cargo):
    """A personally enacted purchase may remain a material means for delivery.

    No allocation of attention or new action: the shared owner must already
    have recruited this operation. We don't identify fungible cargo units.
    Refuse when actual deliveries could have exhausted all known purchases.
    """
    from .organism import eligible
    aid=actor['id'];loc=access.location
    if (option.get('action')!='DELIVER_HOUSEHOLD_FOOD' or aid!=access.actor
            or access.world_clock!=world['clock'] or world['positions'].get(aid)!=loc
            or actor.get('location')!=loc
            or not eligible(actor['body'],'DELIVER_HOUSEHOLD_FOOD')[0]):return []
    out=[]
    for hid,c in sorted(cs.items()):
        if loc!=c['site'] or aid not in c['shoppers'] or cargo.get((hid,aid),0)<1:continue
        own=[q for q in personally_lived_household_activity(world,actor,hid)
             if q['operation']=='BUY_HOUSEHOLD_FOOD']
        delivered=sum(1 for q in world.get('household_support_history',[])
                      if q['household']==hid and q['actor']==aid and q['kind']=='DELIVER_HOUSEHOLD_FOOD')
        if len(own)<=delivered:continue
        refs=[q['id'] for q in own[-8:]]
        row=_cargo_option(aid,world['clock'],hid,refs)
        out.append(row)
    return out[:24]


def own_cargo_household_refs(world,actor,access):
    """Exact current own-course affordances, not subjective motives."""
    if actor.get('role')!='adult' or not world.get('household_reproduction_charters'):
        return []
    if not any(isinstance(row,dict) and row.get('actor')==actor['id']
               and row.get('kind')=='BUY_HOUSEHOLD_FOOD'
               for row in world.get('household_support_history',[])):
        return []
    cs,_,_,_,cargo=_history(world)
    rows=_own_cargo_continuation(world,actor,access,
                                {'action':'DELIVER_HOUSEHOLD_FOOD'},cs,cargo)
    return sorted({r['world_request']['material_object_ref'] for r in rows})


def own_cargo_affordance(world,actor,access):
    return bool(own_cargo_household_refs(world,actor,access))


def presently_received_household_delivery_refs(world,actor,access):
    """Join current visible own sign to retained own receipt and exact household.

    This is an additional route for bounded direct affect recruitment after
    settlement. No generic delivery word, foreign receipt, or balance is
    sufficient. It deliberately returns none before actual receipt exists.
    """
    if actor.get('role')!='adult':return []
    signs={c['id'] for c in access.cues if c.get('kind')=='performed_deliver_household_food'
           and c.get('source_actor')==actor['id']}
    if not signs:return []
    rows=[e for e in world.get('public_history',[]) if e.get('actor')==actor['id']
          and e.get('action')=='DELIVER_HOUSEHOLD_FOOD' and e.get('status')=='PERFORMED'
          and e.get('primary_occurrence_cue_ref') in signs
          and isinstance(e.get('object_ref'),str)]
    result=set()
    for hid in {e['object_ref'] for e in rows}:
        if any(q['perceived_cue_ref'] in signs and q['site']==access.location
               for q in personally_lived_household_activity(world,actor,hid)
               if q['operation']=='DELIVER_HOUSEHOLD_FOOD'):
            result.add(hid)
    return sorted(result)


def household_affect_solicited(form,access):
    """Only the specific household's current own course or own receipt.

    This supplies a direct seed, not a new tendency, selected purpose,
    causal explanation, world permission or suppression of associative
    recruitment of qualified forms in their existing local scope.
    """
    b=(form.get('lived_affect') or {}).get('basis',{})
    course=b.get('own_household_cargo_course')
    return bool(isinstance(course,dict) and course.get('actor')==access.actor
                and b.get('location')==access.location
                and course.get('household_ref') in (
                    set(access.own_cargo_household_refs)|set(access.received_household_delivery_refs)))


def household_affect_parent_compatible(actor,parent,course,episode,path):
    """Local temporal and particularity gate, not full source standing.

    Call only inside the lived-affect owner, which independently qualifies
    both historical formations and the actual course. An equal operation or
    common site does not identify the same household or former valuation.
    """
    if not isinstance(parent,str) or not parent:return False
    old_form=actor.get('forms',{}).get(parent,{})
    old=(old_form.get('lived_affect') or {}).get('basis',{})
    prior=old.get('own_household_cargo_course')
    if not isinstance(prior,dict) or not isinstance(course,dict):return False
    return bool(old_form.get('id')==parent and old_form.get('actor')==actor.get('id')
        and prior.get('actor')==course.get('actor')==actor.get('id')
        and isinstance(course.get('household_ref'),str)
        and prior.get('household_ref')==course['household_ref']
        and old.get('location')==episode.get('location')
        and type(old.get('clock')) is int and type(episode.get('clock')) is int
        and old['clock']<episode['clock']
        and isinstance(prior.get('id'),str) and isinstance(course.get('id'),str)
        and prior['id']!=course['id']
        and parent in path.get('pre_event_affective_recruitment_analytic_only',[]))


def qualifies_own_cargo_selection(world, actor, access, action, selected,
                                  option_id, selected_refs, trial_choice,
                                  requesting_actor):
    """Consume only an exact still-issued personal cargo continuation.

    This is a selection gate, not an action recruiter, a project generator,
    or a settlement override. Named household courses retain their old gate.
    """
    if (action!='DELIVER_HOUSEHOLD_FOOD' or type(selected) is not dict
            or type(option_id) is not str or selected.get('option_id')!=option_id
            or selected.get('project_id') is not None or selected_refs
            or trial_choice is not None or requesting_actor is not None
            or actor.get('role')!='adult'
            or selected.get('grounds_status')!='OWN_LIVED_HOUSEHOLD_PURCHASE_CONTINUATION'):
        return False
    cs,_,_,_,cargo=_history(world)
    issued=_own_cargo_continuation(world,actor,access,{'action':action},cs,cargo)
    return sum(row==selected for row in issued)==1


def _purchase_recurrence_option(aid,clock,hid,loc,refs):
    basis={'actor':aid,'clock':clock,'household':hid,'market':loc,'own_purchase_refs':refs}
    return {'option_id':stable_id('own_household_purchase_recurrence',basis),
         'actor':aid,'as_of_clock':clock,'operation':'BUY_HOUSEHOLD_FOOD','project_id':None,
         'grounds_status':'OWN_LIVED_HOUSEHOLD_MARKET_PURCHASE_RECURRENCE',
         'binding_status':'PAST_OWN_PURCHASE_NOT_PRESENT_PURCHASING_POWER',
         'own_purchase_refs':refs,'own_past_market':loc,
         'world_request':{'operation':'BUY_HOUSEHOLD_FOOD','addressed_party_ref':None,'material_object_ref':hid},
         'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
         'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE}


def _own_purchase_recurrence(world,actor,access,cs):
    """A previously lived purchase in this actual market can be tried again.

    A present possibility is not a claim of need, intention, knowledge of
    current price, stock or purse. Independent settlement may refuse it.
    A foreign or merely objective purchase never grants this entrance.
    """
    from .organism import eligible
    aid=actor['id'];loc=access.location;clock=world['clock']
    if (actor.get('role')!='adult' or aid!=access.actor or access.world_clock!=clock
            or world['positions'].get(aid)!=loc or actor.get('location')!=loc
            or not eligible(actor['body'],'BUY_HOUSEHOLD_FOOD')[0]):return []
    result=[]
    for hid,c in sorted(cs.items()):
        if aid not in c['shoppers'] or loc not in c['markets']:continue
        own=[q for q in personally_lived_household_activity(world,actor,hid)
             if q['operation']=='BUY_HOUSEHOLD_FOOD' and q['site']==loc and q['clock']<=clock]
        if not own:continue
        refs=[q['id'] for q in own[-8:]]
        result.append(_purchase_recurrence_option(aid,clock,hid,loc,refs))
    return result[:24]


NOTICE_MARKET_GROUND='OWN_LIVED_BLOCKED_PURCHASE_AND_INSPECTED_MARKET_NOTICE'


def _market_notice_words_match(exposure,sign,notice,actor,site):
    """The person's actual received words, not a true institutional promise."""
    words=exposure.get('public_words_available')
    terms=notice.get('public_terms',[])
    clock=exposure.get('inspected_at_clock')
    start=notice.get('effective_from',0);end=notice.get('effective_until')
    return bool(type(clock) is int and clock>=1 and type(start) is int
        and start<=clock-1 and (end is None or type(end) is int and clock-1<=end)
        and notice.get('public') is True and notice.get('location')==site
        and type(notice.get('id')) is str and notice['id']==exposure.get('public_notice_ref')==sign.get('public_notice_ref')
        and sign.get('id')==exposure.get('received_cue_ref') and sign.get('source_actor')==actor
        and sign.get('private_to')==actor and sign.get('location')==site
        and sign.get('kind')=='performed_inspect' and sign.get('clock')==clock
        and type(terms) is list and all(type(x) is str for x in terms)
        and words==sign.get('tags')==['inspect','public_notice']+terms
        and 'buy_household_food' in {x.casefold() for x in terms}
        and 'own_wage_statement' not in terms
        and not exposure.get('private_statement_not_public_content')
        and exposure.get('id')==stable_id('encountered_public_notice',{
            'actor':actor,'event':exposure.get('event_ref'),'notice':notice['id'],
            'received_cue':sign['id']}))


def _own_market_notice_sources(world,actor,site):
    from .ordinary_occasions import _personally_lived_occurrence
    aid=actor['id'];out=[]
    for n in actor.get('notice_exposures',[]):
        signs=[s for s in world.get('cues',[]) if s.get('id')==n.get('received_cue_ref')]
        notices=[s for s in world.get('public_notices',[]) if s.get('id')==n.get('public_notice_ref')]
        if len(signs)!=1 or len(notices)!=1 or not _market_notice_words_match(n,signs[0],notices[0],aid,site):continue
        events=[e for e in world.get('public_history',[]) if e.get('primary_occurrence_cue_ref')==signs[0]['id']]
        if len(events)!=1 or events[0].get('object_ref')!=notices[0]['id']:continue
        own=_personally_lived_occurrence(world,actor,events[0],'INSPECT',site)
        if own is None or own['event_ref']!=n.get('event_ref') or own['experience_ref']!=n.get('experience_ref'):continue
        if not n['inspected_at_clock']<=world['clock']:continue
        if sum(q.get('id')==n['id'] for q in actor.get('notice_exposures',[]))!=1:continue
        out.append({'notice_exposure_ref':n['id'],'notice_ref':notices[0]['id'],
                    'clock':n['inspected_at_clock'],'site':site,**own})
    return sorted(out,key=lambda q:(q['clock'],q['notice_exposure_ref']))


def _alternative_market_option(aid,clock,hid,loc,purchases,attempts,notices):
    """Select the exact pre-event source, ignoring later independent events.

    Input rows must already be qualified by their incumbent owners.
    This is a historical composition function, not a source authorizer.
    """
    earlier=[q for q in attempts if q['clock']<=clock]
    if not earlier:return None
    blocked=max(earlier,key=lambda q:(q['clock'],q['id']))
    if (blocked['own_status']!='BLOCKED' or blocked['site']==loc
            or any(blocked['clock']<q['clock']<=clock for q in purchases)):return None
    received=[q for q in notices if blocked['clock']<q['clock']<=clock]
    if not received:return None
    n=max(received,key=lambda q:(q['clock'],q['notice_exposure_ref']))
    basis={'actor':aid,'clock':clock,'household':hid,'market':loc,
           'earlier_attempt_ref':blocked['id'],'notice_source':n}
    return {'option_id':stable_id('own_household_alternative_market',basis),
        'actor':aid,'as_of_clock':clock,'operation':'BUY_HOUSEHOLD_FOOD','project_id':None,
        'grounds_status':NOTICE_MARKET_GROUND,
        'binding_status':'RECEIVED_PUBLIC_OFFER_NOT_PRESENT_PURCHASING_POWER',
        'earlier_blocked_attempt_ref':blocked['id'],'earlier_own_market':blocked['site'],
        'notice_source':copy(n),
        'world_request':{'operation':'BUY_HOUSEHOLD_FOOD','addressed_party_ref':None,'material_object_ref':hid},
        'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
        'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE}


def _own_alternative_market_courses(world,actor,access,cs):
    """Actual blocked own purchase + subsequently inspected local offer.

    A bounded new practical possibility at a market already reached.
    It supplies neither travel knowledge nor comprehension, present
    availability, an institutional causal explanation, or a new project.
    """
    from .organism import eligible
    aid=actor['id'];loc=access.location;clock=world['clock']
    if (actor.get('role')!='adult' or aid!=access.actor or access.world_clock!=clock
            or world['positions'].get(aid)!=loc or actor.get('location')!=loc
            or not eligible(actor['body'],'BUY_HOUSEHOLD_FOOD')[0]):return []
    if not any(aid in c['shoppers'] and loc in c['markets'] for c in cs.values()):return []
    if not any(isinstance(q,dict) and q.get('selected_own_purchase_recurrence_analytic_only')
               for q in actor.get('evidence_paths',[])):return []
    if actor['body'].get('language',0)<.35:return []
    notices=_own_market_notice_sources(world,actor,loc)
    if not notices:return []
    out=[]
    for hid,c in sorted(cs.items()):
        if aid not in c['shoppers'] or loc not in c['markets']:continue
        purchases=[q for q in personally_lived_household_activity(world,actor,hid)
                   if q['operation']=='BUY_HOUSEHOLD_FOOD']
        attempts=personally_lived_selected_purchase_attempts(world,actor,hid)
        row=_alternative_market_option(aid,clock,hid,loc,purchases,attempts,notices)
        if row is not None:out.append(row)
    return out[:24]


def own_purchase_affordance(world,actor,access):
    if actor.get('role')!='adult' or not world.get('household_reproduction_charters'):return False
    if not any(isinstance(q,dict) and q.get('actor')==actor['id']
               and q.get('kind')=='BUY_HOUSEHOLD_FOOD'
               for q in world.get('household_support_history',[])):return False
    cs,_,_,_,_=_history(world)
    return bool(_own_purchase_recurrence(world,actor,access,cs)
                or _own_alternative_market_courses(world,actor,access,cs))


def qualifies_own_purchase_selection(world,actor,access,action,selected,option_id,selected_refs,trial_choice,requesting_actor):
    if (action!='BUY_HOUSEHOLD_FOOD' or type(selected) is not dict or type(option_id) is not str
            or selected.get('option_id')!=option_id or selected.get('project_id') is not None
            or selected_refs or trial_choice is not None or requesting_actor is not None
            or selected.get('grounds_status') not in ('OWN_LIVED_HOUSEHOLD_MARKET_PURCHASE_RECURRENCE',NOTICE_MARKET_GROUND)):return False
    cs,_,_,_,_=_history(world)
    rows=(_own_alternative_market_courses(world,actor,access,cs) if selected['grounds_status']==NOTICE_MARKET_GROUND
          else _own_purchase_recurrence(world,actor,access,cs))
    return sum(q==selected for q in rows)==1


def household_practical_alternatives(world,actor,access,option):
    """Own named material undertaking, never generic membership as desire.

    An explicit actor-local project or personally enacted cargo purchase
    identifies this association. Do not
    project the purse balance, other contributors' money, or hidden pledges.
    The action selection may lawfully fail at the independent world owner.
    """
    cs,ps,ws,_,cargo=_history(world);a=actor['id'];op=option['action'];out=[]
    if op not in OPERATIONS or actor['role']!='adult':return out
    for base in option.get('practical_alternatives',[]):
        p=next((p for p in actor.get('projects',[]) if p['id']==base.get('project_id')),None)
        if p is None or op not in p.get('means',[]) or p.get('status','active')!='active':continue
        h=p.get('household_ref');c=cs.get(h) if type(h) is str else None
        if c is None or a not in c['members']:continue
        pledge=ps.get((h,a));active=pledge is not None and _active(pledge,ws,world['clock'])
        if op=='WITHDRAW_HOUSEHOLD_PLEDGE':allowed=active and pledge['kind']!=EARNED_PLEDGE
        elif op=='BUY_HOUSEHOLD_FOOD':allowed=a in c['shoppers'] and access.location in c['markets']
        elif op=='DELIVER_HOUSEHOLD_FOOD':allowed=a in c['shoppers'] and access.location==c['site'] and cargo.get((h,a),0)>0
        else:allowed=a in c['contributors'] and access.location==c['site'] and (op!='PLEDGE_HOUSEHOLD_CASH' or not active)
        if not allowed:continue
        row=copy(base);row.update(grounds_status='ACTOR_LOCAL_NAMED_HOUSEHOLD_COURSE',
            binding_status='OWN_ASSOCIATION_NOT_MATERIAL_SUCCESS_OR_OTHER_ASSENT',
            option_id=stable_id('household_practical_course',{'base':base['option_id'],'household':h,'clock':world['clock']}),
            world_request={'operation':op,'addressed_party_ref':None,'material_object_ref':h})
        out.append(row)
    own=(_own_purchase_recurrence(world,actor,access,cs)+_own_alternative_market_courses(world,actor,access,cs) if op=='BUY_HOUSEHOLD_FOOD'
         else _own_cargo_continuation(world,actor,access,option,cs,cargo))
    return (out+own)[:24]


def personally_lived_selected_cargo_courses(world,actor,household_ref):
    """Qualified historical selected delivery, not its present feasibility.

    A delivery can retain its own purchase-dependent history even after all
    cargo has gone. Selection and actual receipt remain separate; an injected
    delivery or a blocked attempt does not confer this particular standing.
    No identity of fungible food units or exclusive causal motive is claimed.
    """
    if actor.get('role')!='adult':return []
    own=personally_lived_household_activity(world,actor,household_ref)
    aid=actor['id'];out=[]
    purchases=[q for q in own if q['operation']=='BUY_HOUSEHOLD_FOOD']
    world_rows=[q for q in world.get('household_support_history',[])
                if q['actor']==aid and q['household']==household_ref]
    for delivery in own:
        if delivery['operation']!='DELIVER_HOUSEHOLD_FOOD':continue
        paths=[p for p in actor.get('evidence_paths',[]) if
               p.get('event')==delivery['event_ref'] and
               p.get('experience_ref')==delivery['experience_ref'] and
               p.get('own_action')=='DELIVER_HOUSEHOLD_FOOD']
        if len(paths)!=1:continue
        path=paths[0];selected=path.get('selected_own_cargo_course_analytic_only')
        if not isinstance(selected,dict):continue
        clock=delivery['clock']-1
        prior=[q for q in purchases if q['clock']<=clock]
        delivered=sum(q['kind']=='DELIVER_HOUSEHOLD_FOOD' and q['clock']<=clock
                      for q in world_rows)
        if len(prior)<=delivered:continue
        refs=[q['id'] for q in prior[-8:]]
        expected=_cargo_option(aid,clock,household_ref,refs)
        option=expected['option_id']
        if (selected!=expected or path.get('practical_option_ref')!=option
                or path.get('selected_project_refs')!=[]):continue
        # A raw selected row cannot create a previously unperformed event.
        objective=[q for q in world_rows if q['kind']=='DELIVER_HOUSEHOLD_FOOD'
                   and q['clock']==delivery['clock'] and q['location']==delivery['site']]
        if len(objective)!=1 or objective[0].get('actual_attempt_authority')!=(
                'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'):continue
        episodes=[e for e in actor.get('lived_genesis_episodes',[]) if
                  e.get('id')==delivery['episode_ref'] and
                  e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                  and e.get('selected_practical_option_ref')==option
                  and e.get('selected_project_refs')==[]]
        if len(episodes)!=1:continue
        row={'actor':aid,'household_ref':household_ref,'delivery_ref':delivery['id'],
             'option_ref':option,'own_purchase_refs':refs,
             'own_delivery_event_ref':delivery['event_ref'],
             'own_delivery_experience_ref':delivery['experience_ref'],
             'selection_digest':digest(selected),'delivery_episode_digest':delivery['episode_digest'],
             'own_purchase_receipts':copy(prior[-8:]),'own_delivery_receipt':copy(delivery),
             'not_conscious_motive_or_cargo_unit_identity':True,'grade':GRADE}
        out.append({'id':stable_id('personally_lived_selected_cargo_course',row),**row})
    return out


def _local_household_receipt_standing(actor,row,household,operation):
    """Actor-local half of the existing occurrence join.

    The household association itself is separately corroborated by the world
    reader. No personal path is accepted solely from a copied world receipt.
    """
    from .historical_symbolic_means import performed_episode
    try:
        aid=actor['id'];ev=row['event_ref'];ex=row['experience_ref']
        sign=row['perceived_cue_ref'];clock=row['clock'];site=row['site']
        if (row['actor']!=aid or row['household_ref']!=household or row['operation']!=operation
                or type(clock) is not int or row['id']!=stable_id(
                    'personally_lived_household_activity',{k:v for k,v in row.items() if k!='id'})):return False
        eps=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('actor')==aid
             and e.get('event_ref')==ev and e.get('experience_ref')==ex]
        paths=[q for q in actor.get('evidence_paths',[]) if q.get('event')==ev
               and q.get('experience_ref')==ex]
        parts=[q for q in actor.get('participation_history',[]) if q.get('actor')==aid
               and q.get('event_ref')==ev and q.get('experience_ref')==ex
               and q.get('own_attempted_operation')==operation]
        if not len(eps)==len(paths)==len(parts)==1:return False
        e,path,part=eps[0],paths[0],parts[0]
        return bool(e['id']==row['episode_ref']==stable_id('personally_lived_genesis_episode',
                {'actor':aid,'event':ev,'experience':ex})
            and part['id']==row['participation_ref']==stable_id('participation',
                {'actor':aid,'event':ev,'experience':ex,'operation':operation})
            and digest(e)==row['episode_digest'] and digest(part)==row['participation_digest']
            and e.get('actor_felt_attempt')==operation and e.get('clock')==clock and e.get('location')==site
            and part.get('experienced_clock')==clock and path.get('own_action')==operation
            and performed_episode(actor,e) and sign in path.get('received_cue_refs',[])
            and sign in part.get('received_cue_refs',[]) and sign in e.get('received_sign_refs',[])
            and sum(s.get('cue_ref')==sign and s.get('source_actor')==aid
                and s.get('kind')=='performed_'+operation.lower()
                for s in e.get('personally_perceived_sign_sources',[]))==1)
    except (KeyError,TypeError,ValueError):return False


def local_selected_cargo_course_standing(actor,course):
    """Local exact-source requalification for the incumbent affect owner.

    This cannot certify objective household history without the independent
    world reader. Full materialized constitution supplies that second half.
    """
    try:
        aid=actor['id'];hid=course['household_ref'];delivery=course['own_delivery_receipt']
        purchases=course['own_purchase_receipts'];refs=course['own_purchase_refs']
        if (actor.get('role')!='adult' or course['actor']!=aid or not 1<=len(refs)<=8
                or refs!=[q['id'] for q in purchases] or len(set(refs))!=len(refs)
                or not _local_household_receipt_standing(actor,delivery,hid,'DELIVER_HOUSEHOLD_FOOD')
                or any(not _local_household_receipt_standing(actor,q,hid,'BUY_HOUSEHOLD_FOOD')
                       or q['clock']>=delivery['clock'] for q in purchases)
                or purchases!=sorted(purchases,key=lambda q:(q['clock'],q['id']))):return False
        ev,ex=delivery['event_ref'],delivery['experience_ref']
        selected=_cargo_option(aid,delivery['clock']-1,hid,refs)
        paths=[p for p in actor['evidence_paths'] if p.get('event')==ev and p.get('experience_ref')==ex]
        eps=[e for e in actor['lived_genesis_episodes'] if e.get('id')==delivery['episode_ref']]
        if len(paths)!=1 or len(eps)!=1:return False
        path,e=paths[0],eps[0]
        if (path.get('selected_own_cargo_course_analytic_only')!=selected
                or path.get('practical_option_ref')!=selected['option_id']
                or path.get('selected_project_refs')!=[]
                or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                or e.get('selected_practical_option_ref')!=selected['option_id']
                or e.get('selected_project_refs')!=[] or e.get('selected_possible_end_trial_ref')
                or e.get('selected_addressed_party_ref') is not None):return False
        expected={'actor':aid,'household_ref':hid,'delivery_ref':delivery['id'],
             'option_ref':selected['option_id'],'own_purchase_refs':refs,
             'own_delivery_event_ref':ev,'own_delivery_experience_ref':ex,
             'selection_digest':digest(selected),'delivery_episode_digest':delivery['episode_digest'],
             'own_purchase_receipts':purchases,'own_delivery_receipt':delivery,
             'not_conscious_motive_or_cargo_unit_identity':True,'grade':GRADE}
        return course=={'id':stable_id('personally_lived_selected_cargo_course',expected),**expected}
    except (KeyError,TypeError,ValueError):return False


def qualified_household_cargo_course_refs(world,actor):
    """Ephemeral, owner-side world join; never a persisted authorization."""
    bases=[f.get('lived_affect',{}).get('basis',{}).get('own_household_cargo_course')
           for f in actor.get('forms',{}).values()]
    bases=[b for b in bases if isinstance(b,dict) and local_selected_cargo_course_standing(actor,b)]
    if not bases:return []
    current={hid:personally_lived_selected_cargo_courses(world,actor,hid)
             for hid in {b['household_ref'] for b in bases}}
    return sorted({b['id'] for b in bases if b in current[b['household_ref']]})


def current_selected_cargo_affect_sources(world,actor,experience,event):
    """Optional current typed source, only after actual selected delivery."""
    if (experience.get('actor')!=actor['id'] or experience.get('own_action')!='DELIVER_HOUSEHOLD_FOOD'
            or experience.get('status')!='PERFORMED'):return []
    sel=(experience.get('own_practical_selection') or {}).get('selected_own_cargo_course_analytic_only')
    if not isinstance(sel,dict):return []
    hid=(sel.get('world_request') or {}).get('material_object_ref')
    if not isinstance(hid,str):return []
    return [q for q in personally_lived_selected_cargo_courses(world,actor,hid)
            if q['own_delivery_event_ref']==event and q['own_delivery_experience_ref']==experience.get('ref')
            and local_selected_cargo_course_standing(actor,q)]


def _selected_purchase_attempt_receipt(actor,path,prior,household_ref):
    """Local historical selection/participation join, not a settlement reader.

    An incomplete own act remains a lived attempt, even when no external
    sign was received. Its objective result must be checked separately.
    """
    aid=actor['id'];op='BUY_HOUSEHOLD_FOOD'
    selected=path.get('selected_own_purchase_recurrence_analytic_only')
    if not isinstance(selected,dict):return None
    ev=path.get('event');ex=path.get('experience_ref')
    if not all(type(x) is str and x for x in (ev,ex)):return None
    eps=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==ev and e.get('experience_ref')==ex]
    paths=[q for q in actor.get('evidence_paths',[]) if q.get('event')==ev and q.get('experience_ref')==ex]
    parts=[q for q in actor.get('participation_history',[]) if q.get('event_ref')==ev and q.get('experience_ref')==ex]
    if not len(eps)==len(paths)==len(parts)==1 or paths[0]!=path:return None
    e,part=eps[0],parts[0];clock=e.get('clock');site=e.get('location')
    if type(clock) is not int or clock<1 or type(site) is not str or not site:return None
    refs=[q['id'] for q in prior]
    if (not 1<=len(prior)<=8 or len(set(refs))!=len(refs)
            or prior!=sorted(prior,key=lambda q:(q['clock'],q['id']))
            or any(q.get('site')!=site or q['clock']>=clock
                   or not _local_household_receipt_standing(actor,q,household_ref,op) for q in prior)):return None
    expected=_purchase_recurrence_option(aid,clock-1,household_ref,site,refs)
    if (selected!=expected or path.get('own_action')!=op
            or path.get('purpose_status')!='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
            or path.get('selected_project_refs')!=[] or path.get('provisional_end_trial_ref_analytic_only')
            or path.get('practical_option_ref')!=expected['option_id']
            or e.get('selected_practical_option_ref')!=expected['option_id']
            or e.get('selected_project_refs')!=[] or e.get('selected_possible_end_trial_ref')
            or e.get('selected_addressed_party_ref') is not None
            or e.get('actor')!=aid or e.get('actor_felt_attempt')!=op
            or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or e.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})
            or part.get('actor')!=aid or part.get('own_attempted_operation')!=op
            or part.get('experienced_clock')!=clock
            or part.get('id')!=stable_id('participation',{'actor':aid,'event':ev,'experience':ex,'operation':op})):return None
    status=part.get('own_status')
    if status not in ('PERFORMED','BLOCKED') or e.get('unfinished_own_activity') is not (status=='BLOCKED'):return None
    if (set(e.get('received_sign_refs',[]))!=set(path.get('received_cue_refs',[]))
            or set(part.get('received_cue_refs',[]))!=set(path.get('received_cue_refs',[]))):return None
    basis={'actor':aid,'household_ref':household_ref,'site':site,'clock':clock,
         'event_ref':ev,'experience_ref':ex,'episode_ref':e['id'],'participation_ref':part['id'],
         'own_status':status,'option_ref':expected['option_id'],'own_prior_purchase_refs':refs,
         'selection_digest':digest(selected),'episode_digest':digest(e),'participation_digest':digest(part),
         'not_motive_or_knowledge_of_material_reason':True,'grade':GRADE}
    return {'id':stable_id('selected_household_purchase_attempt_receipt',basis),**basis}


def personally_lived_selected_purchase_attempts(world,actor,household_ref):
    """An actual selected recurrent purchase may be performed OR blocked.

    Independent public settlement and support history qualify the outcome.
    Do not infer knowledge of prices, closure, account balances, or why
    settlement failed. A blocked selection creates no acquired cargo.
    This is a derived historical reader, never an actor's self-account.
    """
    if actor.get('role')!='adult':return []
    cs,_,_,_,_=_history(world);c=cs.get(household_ref);aid=actor['id']
    if c is None or aid not in c['shoppers']:return []
    own=[q for q in personally_lived_household_activity(world,actor,household_ref)
         if q['operation']=='BUY_HOUSEHOLD_FOOD']
    out=[]
    for path in actor.get('evidence_paths',[]):
        selected=path.get('selected_own_purchase_recurrence_analytic_only')
        if not isinstance(selected,dict) or (selected.get('world_request') or {}).get('material_object_ref')!=household_ref:continue
        clock=selected.get('as_of_clock');site=selected.get('own_past_market')
        if type(clock) is not int or site not in c['markets'] or clock>=world['clock']:continue
        prior=[q for q in own if q['site']==site and q['clock']<=clock][-8:]
        receipt=_selected_purchase_attempt_receipt(actor,path,prior,household_ref)
        if receipt is None or receipt['clock']!=clock+1:continue
        events=[q for q in world.get('public_history',[]) if q.get('actor')==aid
               and q.get('clock')==receipt['clock'] and q.get('action')=='BUY_HOUSEHOLD_FOOD'
               and q.get('object_ref')==household_ref and q.get('target') is None]
        if len(events)!=1 or events[0].get('status')!=receipt['own_status']:continue
        supports=[q for q in world.get('household_support_history',[]) if q.get('actor')==aid
                 and q.get('household')==household_ref and q.get('kind')=='BUY_HOUSEHOLD_FOOD'
                 and q.get('clock')==receipt['clock']]
        if receipt['own_status']=='PERFORMED':
            actual=[q for q in own if q['event_ref']==receipt['event_ref']
                    and q['experience_ref']==receipt['experience_ref'] and q['site']==site]
            if (len(supports)!=1 or supports[0].get('location')!=site
                    or supports[0].get('actual_attempt_authority')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                    or len(actual)!=1):continue
        elif supports:continue
        out.append(receipt)
    return sorted(out,key=lambda q:(q['clock'],q['id']))


def personally_lived_household_purchase_reorganizations(world,actor,household_ref):
    """Bounded blocked selected purchase -> actual later purchase elsewhere.

    A distinct later receipt can supply material for the existing historical
    formation owner. This is not proof of intention, cause, or formation.
    M2's independently sourced institutional-diversion reader is separate.
    """
    attempts=personally_lived_selected_purchase_attempts(world,actor,household_ref)
    own=[q for q in personally_lived_household_activity(world,actor,household_ref)
         if q['operation']=='BUY_HOUSEHOLD_FOOD']
    out=[]
    for q in attempts:
        if q['own_status']!='BLOCKED':continue
        # The next actually personally lived purchase, not an arbitrary
        # distant successful event retrospectively enlisted as a response.
        later=next((v for v in own if v['clock']>q['clock']),None)
        if later is None or later['site']==q['site']:continue
        row={'actor':actor['id'],'household_ref':household_ref,
             'earlier_blocked_attempt':q,'later_own_purchase':later,
             'prior_episode_ref':q['episode_ref'],'current_event_ref':later['event_ref'],
             'current_experience_ref':later['experience_ref'],'current_cue_ref':later['perceived_cue_ref'],
             'not_exclusive_causal_reason_or_acquired_motive':True,'grade':GRADE}
        out.append({'id':stable_id('lived_household_purchase_reorganization',row),**row})
    return out

def personally_lived_selected_alternative_market_purchases(world,actor,household_ref):
    """Qualified actual successful election, preserving the as-of notice.

    Independent settlement and the personal receipt are both necessary.
    The possibility may later disappear; historical identity does not.
    A failed alternative attempt still remains ordinary incomplete history.
    """
    if actor.get('role')!='adult':return []
    cs,_,_,_,_=_history(world);c=cs.get(household_ref);aid=actor['id']
    if c is None or aid not in c['shoppers']:return []
    if not any(p.get('selected_own_market_notice_course_analytic_only')
               for p in actor.get('evidence_paths',[])):return []
    own=[q for q in personally_lived_household_activity(world,actor,household_ref)
         if q['operation']=='BUY_HOUSEHOLD_FOOD']
    attempts=personally_lived_selected_purchase_attempts(world,actor,household_ref)
    out=[]
    for q in own:
        loc=q['site'];clock=q['clock'];ev=q['event_ref'];ex=q['experience_ref']
        paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==ev and p.get('experience_ref')==ex]
        eps=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==ev and e.get('experience_ref')==ex]
        if len(paths)!=1 or len(eps)!=1:continue
        p,e=paths[0],eps[0];sel=p.get('selected_own_market_notice_course_analytic_only')
        if not isinstance(sel,dict):continue
        expected=_alternative_market_option(aid,clock-1,household_ref,loc,own,attempts,
                                             _own_market_notice_sources(world,actor,loc))
        if expected is None or sel!=expected:continue
        if (p.get('practical_option_ref')!=sel['option_id'] or p.get('selected_project_refs')!=[]
                or p.get('purpose_status')!='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
                or p.get('provisional_end_trial_ref_analytic_only')
                or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                or e.get('selected_practical_option_ref')!=sel['option_id']
                or e.get('selected_project_refs')!=[] or e.get('selected_possible_end_trial_ref')
                or e.get('selected_addressed_party_ref') is not None
                or not _local_household_receipt_standing(actor,q,household_ref,'BUY_HOUSEHOLD_FOOD')):continue
        supports=[s for s in world.get('household_support_history',[]) if s.get('actor')==aid
                  and s.get('household')==household_ref and s.get('kind')=='BUY_HOUSEHOLD_FOOD'
                  and s.get('clock')==clock and s.get('location')==loc]
        if len(supports)!=1 or supports[0].get('actual_attempt_authority')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE':continue
        b={'actor':aid,'household_ref':household_ref,'purchase_receipt':copy(q),
           'earlier_blocked_attempt_ref':sel['earlier_blocked_attempt_ref'],
           'notice_source':copy(sel['notice_source']),'selected_option_ref':sel['option_id'],
           'selection_digest':digest(sel),'not_proof_of_motive_comprehension_or_cause':True,'grade':GRADE}
        out.append({'id':stable_id('selected_alternative_market_purchase',b),**b})
    return out


def possible_household_purchase_reorganization_formations(world,actor,experience,event_ref):
    """Issue ordinary ADD_FORM ingredients, not a new typed admission owner.

    The objective association is qualified here. Only own lived references
    enter semantic construction; no world ledger, supplier or market balance
    enters this offer. Existing native formation validates and retains the
    exact prior/current own receipts. A general independent formation is
    still lawful without claiming this optional compound history.
    """
    if (experience.get('actor')!=actor.get('id') or experience.get('own_action')!='BUY_HOUSEHOLD_FOOD'
            or experience.get('status')!='PERFORMED' or experience.get('clock')!=world['clock']):return []
    events=[q for q in world.get('public_history',[]) if q.get('actor')==actor['id']
            and q.get('action')=='BUY_HOUSEHOLD_FOOD' and q.get('status')=='PERFORMED'
            and q.get('clock')==world['clock'] and isinstance(q.get('object_ref'),str)]
    if len(events)!=1:return []
    hid=events[0]['object_ref'];out=[]
    selected=personally_lived_selected_alternative_market_purchases(world,actor,hid)
    for row in reversed(personally_lived_household_purchase_reorganizations(world,actor,hid)):
        if (row['current_event_ref']!=event_ref or row['current_experience_ref']!=experience.get('ref')
                or row['later_own_purchase']['site']!=experience.get('location')):continue
        sign=row['current_cue_ref']
        cues=[q for q in experience.get('perceived_cues',[]) if q.get('id')==sign
              and q.get('kind')=='performed_buy_household_food' and q.get('source_actor')==actor['id']]
        if len(cues)!=1:continue
        earlier=row['earlier_blocked_attempt']
        matches=[s for s in selected if s['purchase_receipt']['event_ref']==event_ref
                 and s['purchase_receipt']['experience_ref']==experience['ref']
                 and s['earlier_blocked_attempt_ref']==earlier['id']]
        # Preserve the old two-event formation possibility. Where the
        # notice-grounded selection actually stands, offer a more specific
        # alternative including the distinct personally inspected episode.
        if len(matches)==1:
            s=matches[0];n=s['notice_source']
            out.append({'kind':'ADD_FORM','prior_own_status':'BLOCKED','current_own_status':'PERFORMED',
                'prior_lived_site':earlier['site'],'current_lived_site':experience['location'],
                'personally_inspected_notice_ref':n['notice_ref'],
                'formation_basis':{'experience_ref':experience['ref'],'cue_refs':[sign],
                    'prior_episode_refs':[row['prior_episode_ref'],n['episode_ref']],'source_form_refs':[],
                    'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},
                'meaning_not_supplied':True,'no_new_means_or_required_project':True,
                'not_known_cause_or_required_formation':True})
            if len(out)>=4:break
        out.append({'kind':'ADD_FORM','prior_own_status':'BLOCKED','current_own_status':'PERFORMED',
            'prior_lived_site':earlier['site'],'current_lived_site':experience['location'],
            'formation_basis':{'experience_ref':experience['ref'],'cue_refs':[sign],
                'prior_episode_refs':[row['prior_episode_ref']],'source_form_refs':[],
                'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},
            'meaning_not_supplied':True,'no_new_means_or_required_project':True,
            'not_known_cause_or_required_formation':True})
        if len(out)>=4:break
    return out


# HA XXIX: ordinary acquired meanings can furnish a differentiated inquiry.
PROCUREMENT_INQUIRY_GROUND='RECRUITED_PROCUREMENT_FORM_AND_PRESENT_PUBLIC_NOTICE'


def _procurement_form_source(actor,form,course,earlier):
    """An ordinary formation actually cites the particular three-event course.

    No new form kind, means, or world-backed admission authority is implied.
    Caller has independently qualified the material course and form standing.
    """
    b=form.get('historical_formation') or {};q=course['purchase_receipt'];n=course['notice_source']
    if (b.get('actor')!=actor or b.get('event')!=q['event_ref']
            or b.get('experience_ref')!=q['experience_ref']
            or b.get('retained_prior_episode_dependency') is not True
            or b.get('retained_current_receipt_dependency') is not True
            or course['earlier_blocked_attempt_ref']!=earlier['id']
            or form.get('enables')!=[] or form.get('tendencies')
            or b.get('new_undertaking_ref') or b.get('activity_refs')
            or {x.get('ref') for x in b.get('prior_episodes',[])}!={earlier['episode_ref'],n['episode_ref']}
            or {x.get('ref') for x in b.get('received_signs',[])}!={q['perceived_cue_ref']}):return None
    return {'form_ref':form['id'],'formation_digest':digest(b),
            'course_ref':course['id'],'origin_episode_ref':q['episode_ref'],
            'earlier_notice_ref':n['notice_ref'],'origin_clock':q['clock'],
            'origin_site':q['site']}


def _procurement_form_sources(world,actor):
    from .historical_formation import historical_form_standing
    forms=[f for f in actor.get('forms',{}).values()
           if (f.get('historical_formation') or {}).get('retained_prior_episode_dependency') is True
           and (f.get('historical_formation') or {}).get('retained_current_receipt_dependency') is True
           and f.get('enables')==[]]
    if not forms or actor.get('role')!='adult' or not world.get('household_reproduction_charters'):return []
    cs,_,_,_,_=_history(world);out=[]
    for hid,c in sorted(cs.items()):
        if actor['id'] not in c['shoppers']:continue
        courses=personally_lived_selected_alternative_market_purchases(world,actor,hid)
        earlier={q['id']:q for q in personally_lived_selected_purchase_attempts(world,actor,hid)}
        for q in courses:
            b=earlier.get(q['earlier_blocked_attempt_ref'])
            if b is None:continue
            for f in forms:
                row=_procurement_form_source(actor['id'],f,q,b)
                if row is not None and historical_form_standing(actor,f):out.append(row)
    return sorted(out,key=lambda q:(q['origin_clock'],q['form_ref'],q['course_ref']))


def _procurement_inquiry_option(actor,clock,site,source,base):
    """Compose a recruited source with an independently issued notice option."""
    ref=base['world_request']['material_object_ref']
    if (source['origin_clock']>=clock or ref==source['earlier_notice_ref']
            or not isinstance(ref,str) or not ref
            or base.get('notice_presence_ref')!='public_notice_visible:'+ref+':'+str(clock)
            or base['world_request']!={'operation':'INSPECT','addressed_party_ref':None,'material_object_ref':ref}
            or base.get('actor')!=actor or base.get('as_of_clock')!=clock
            or base.get('operation')!='INSPECT' or base.get('project_id') is not None
            or base.get('grounds_status')!='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE'):return None
    basis={'actor':actor,'clock':clock,'site':site,'source':source,'notice':base['notice_presence_ref']}
    return {**copy(base),'option_id':stable_id('procurement_formed_inquiry',basis),
            'grounds_status':PROCUREMENT_INQUIRY_GROUND,
            'binding_status':'RECRUITED_FORM_AND_PRESENT_NOTICE_NOT_CAUSAL_REASON_OR_CONTENT',
            'procurement_form_source':copy(source),'inquiry_site':site}


def procurement_formed_inquiry_alternatives(world,actor,access,situated,notice_options):
    """Only the surviving native INSPECT field receives this alternative.

    A standing form without actual recruitment is insufficient. Public words
    are not delivered before inspection; the new option is not a requirement
    to investigate, nor proof of what the actor consciously intends.
    """
    if (actor['id']!=access.actor or access.world_clock!=world['clock']
            or not any(q['action']=='INSPECT' for q in situated['candidate_actions'])):return []
    active={f['id'] for f in situated['recruited']};out=[]
    for source in reversed(_procurement_form_sources(world,actor)):
        if source['form_ref'] not in active:continue
        for base in notice_options:
            row=_procurement_inquiry_option(actor['id'],world['clock'],access.location,source,base)
            if row is not None:out.append(row)
            if len(out)>=8:return out
    return out


def possible_procurement_formed_inquiry_formations(world,actor,experience,event_ref):
    """A later actual elected inquiry may reconstitute the acquired meaning.

    Requalify the exact selected source, pre-event recruitment, independent
    performed inspection and own receipt. Offer the ordinary ADD_FORM
    interface, not a new authority or a mandatory rational conclusion.
    """
    from .ordinary_occasions import _personally_lived_occurrence
    aid=actor['id'];clock=experience.get('clock');site=experience.get('location')
    if (experience.get('actor')!=aid or experience.get('own_action')!='INSPECT'
            or experience.get('status')!='PERFORMED' or clock!=world['clock']):return []
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==event_ref
           and p.get('experience_ref')==experience.get('ref')]
    if len(paths)!=1:return []
    p=paths[0];sel=p.get('selected_procurement_formed_inquiry_analytic_only')
    if not isinstance(sel,dict) or not isinstance(sel.get('procurement_form_source'),dict):return []
    source=sel['procurement_form_source'];ref=(sel.get('world_request') or {}).get('material_object_ref')
    if (source not in _procurement_form_sources(world,actor)
            or source['form_ref'] not in p.get('pre_event_affective_recruitment_analytic_only',[])
            or p.get('own_action')!='INSPECT' or p.get('selected_project_refs')!=[]
            or p.get('purpose_status')!='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
            or p.get('practical_option_ref')!=sel.get('option_id')
            or p.get('provisional_end_trial_ref_analytic_only')):return []

    if not isinstance(ref,str) or not ref or type(clock) is not int or clock<1:return []
    presence='public_notice_visible:'+ref+':'+str(clock-1)
    # Reconstruct the incumbent notice option schema as it was at election,
    # not a new visible option at the now advanced clock.
    base={'option_id':stable_id('visible_notice_inspection',{'actor':aid,'clock':clock-1,'cue':presence}),
        'actor':aid,'as_of_clock':clock-1,'operation':'INSPECT','project_id':None,
        'grounds_status':'ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE','binding_status':'EXACT_PRESENT_NOTICE_NOT_CONTENT_OR_SUCCESS',
        'notice_presence_ref':presence,'world_request':{'operation':'INSPECT','addressed_party_ref':None,'material_object_ref':ref},
        'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
        'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE}
    if sel!=_procurement_inquiry_option(aid,clock-1,site,source,base):return []
    events=[e for e in world.get('public_history',[]) if e.get('actor')==aid
            and e.get('clock')==clock and e.get('action')=='INSPECT' and e.get('object_ref')==ref]
    if len(events)!=1:return []
    own=_personally_lived_occurrence(world,actor,events[0],'INSPECT',site)
    if not own or own['event_ref']!=event_ref or own['experience_ref']!=experience['ref']:return []
    signs=[q for q in experience.get('perceived_cues',[]) if q.get('id')==own['perceived_cue_ref']
           and q.get('kind')=='performed_inspect' and q.get('source_actor')==aid
           and q.get('public_notice_ref')==ref]
    episodes=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('id')==own['episode_ref']]
    if (len(signs)!=1 or len(episodes)!=1 or episodes[0].get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or episodes[0].get('selected_practical_option_ref')!=sel['option_id']
            or episodes[0].get('selected_project_refs')!=[] or episodes[0].get('selected_possible_end_trial_ref')
            or episodes[0].get('selected_addressed_party_ref') is not None):return []
    exposures=[n for n in actor.get('notice_exposures',[]) if n.get('event_ref')==event_ref
               and n.get('experience_ref')==experience['ref'] and n.get('public_notice_ref')==ref
               and n.get('received_cue_ref')==own['perceived_cue_ref']]
    if len(exposures)!=1:return []
    n=exposures[0];sign=signs[0]
    if (n.get('id')!=stable_id('encountered_public_notice',{'actor':aid,'event':event_ref,'notice':ref,
                    'received_cue':own['perceived_cue_ref']})
            or n.get('inspected_at_clock')!=clock
            or n.get('public_words_available')!=sign.get('tags')
            or n.get('private_statement_not_public_content')):return []
    return [{'kind':'ADD_FORM','source_form_ref':source['form_ref'],
             'prior_own_procurement_site':source['origin_site'],'present_inquiry_site':site,
             'personally_inspected_notice_ref':ref,
             'formation_basis':{'experience_ref':experience['ref'],'cue_refs':[own['perceived_cue_ref']],
                 'prior_episode_refs':[source['origin_episode_ref']],
                 'source_form_refs':[source['form_ref']],
                 'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},
             'not_exclusive_reason_truth_or_new_means':True,'optional_reconstitution':True}]
