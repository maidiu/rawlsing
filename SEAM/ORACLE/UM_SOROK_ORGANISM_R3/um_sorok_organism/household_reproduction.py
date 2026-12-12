"""Independent household material reproduction through actual contributions.

A purse is not a merged psyche. A standing authorization is not daily consent,
labor, or a witnessed event. Purchases create real cargo, not remote feeding.
All writes occur in the existing world or its actual clock boundary transaction.
"""
from decimal import Decimal
from .types import stable_id,digest,copy,GRADE
from .material_provisioning import _quantity,_allocate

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
        if kind=='PLEDGE_HOUSEHOLD_CASH':
            if actor not in c['contributors'] or key in pledges and _active(pledges[key],withdrawals,r['clock']-1):raise ValueError('HOUSEHOLD_INVALID_PLEDGE')
            if (r.get('first_due')!=r['clock']+c['standing_interval'] or r.get('last_due')!=r['clock']+c['standing_interval']*c['standing_count']):raise ValueError('HOUSEHOLD_INVALID_PLEDGE_WINDOW')
            old=pledges.get(key)
            if old is not None:
                limit=min(old['last_due'],withdrawals.get(old['id'],old['last_due']+1)-1)
                expected=list(range(old['first_due'],limit+1,c['standing_interval']))
                if due[old['id']]!=expected:raise ValueError('HOUSEHOLD_SUPERSEDED_PLEDGE_MISSING_SETTLEMENT')
            pledges[key]=r;due[r['id']]=[]
        elif kind=='WITHDRAW_HOUSEHOLD_PLEDGE':
            q=pledges.get(key)
            if q is None or q['id']!=r.get('pledge_ref') or not _active(q,withdrawals,r['clock']-1):raise ValueError('HOUSEHOLD_INVALID_WITHDRAWAL')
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
        if kind=='PLEDGE_HOUSEHOLD_CASH':pledges[row['id']]=row
        elif kind=='WITHDRAW_HOUSEHOLD_PLEDGE':withdrawals[row['pledge_ref']]=row['clock']
        elif kind=='STANDING_CASH_SETTLEMENT':
            groups.setdefault((row['actor'],row['clock']),[]).append(row)
        if kind!='STANDING_CASH_SETTLEMENT' and STANDING_ALLOCATION_FIELDS & set(row):
            raise ValueError('HOUSEHOLD_STANDING_FIELDS_ON_NONSTANDING_ACT')
    out={}
    for (actor,clock),settlements in groups.items():
        if not any(STANDING_ALLOCATION_FIELDS & set(row) for row in settlements):continue
        if any(not STANDING_ALLOCATION_FIELDS<=set(row) for row in settlements):
            raise ValueError('HOUSEHOLD_STANDING_ALLOCATION_INCOMPLETE_EVIDENCE')
        claims=[]
        for p in pledges.values():
            if (p['actor']!=actor or not p['first_due']<=clock<=p['last_due']
                    or clock>=withdrawals.get(p['id'],p['last_due']+1)):continue
            charter=cs[p['household']]
            if (clock-p['first_due'])%charter['standing_interval']==0:
                claims.append({'id':p['id'],'requested_units':str(_quantity(charter['cash_unit'],'HOUSEHOLD_CASH_UNIT'))})
        refs=[row['pledge_ref'] for row in settlements]
        if sorted(refs)!=sorted(q['id'] for q in claims):
            raise ValueError('HOUSEHOLD_STANDING_ALLOCATION_CLAIM_ESTATE')
        opening=_quantity(settlements[0]['standing_payer_opening'],'HOUSEHOLD_STANDING_OPENING')
        ident=_standing_allocation_ref(world,actor,clock,opening,claims)
        allocated={q['id']:v for q,v in _allocate(opening,claims)}
        for row in settlements:
            if (row['standing_allocation_policy']!=STANDING_ALLOCATION_POLICY
                    or _quantity(row['standing_payer_opening'],'HOUSEHOLD_STANDING_OPENING')!=opening
                    or type(row['standing_claim_count']) is not int or row['standing_claim_count']!=len(claims)
                    or row['standing_allocation_ref']!=ident
                    or _quantity(row['cash_paid'],'HOUSEHOLD_STANDING_ACTUAL')!=allocated[row['pledge_ref']]):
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
           'not_actor_receipt_or_purpose_or_collective_assent':True,'grade':GRADE}
    return {**basis,'id':stable_id('actual_household_standing_settlement',basis)}


def same_boundary_supply_repayment_and_standing_support(world,household_ref,household_settlement_ref,employment_site,wage_settlement_ref):
    """The existing boundary order: actual supply/payroll, then standing cash.

    The particular disbursement must be an actual own payment of earlier
    service arrears at the same material boundary. Under the *fixed actual
    group of claims*, quantify the difference to this standing allocation
    if that one incoming payment were subtracted from the opening pool.
    This is local accounting sensitivity, NOT a counterfactual life,
    tracing of particular coins, an actor's knowledge or the payer's end.
    """
    from .labor_dependency import actual_own_service_repayment
    support=actual_household_standing_settlement(world,household_ref,household_settlement_ref)
    if support is None:return None
    aid=support['actor_ref'];clock=support['clock']
    repayment=actual_own_service_repayment(world,aid,employment_site,wage_settlement_ref)
    if repayment is None or repayment['clock']!=clock:return None
    rows=[r for r in world.get('wage_arrears_settlements',[]) if r.get('id')==wage_settlement_ref]
    if len(rows)!=1:raise ValueError('HOUSEHOLD_BOUNDARY_REPAYMENT_SOURCE_DIVERGENCE')
    if rows[0].get('supply_boundary')!={'site':employment_site,'clock':clock}:return None
    cs=_charters(world)
    groups=_qualified_standing_allocations(world,cs,world.get('household_support_history',[]))
    group=groups.get(support['allocation_ref'])
    if group is None:raise ValueError('HOUSEHOLD_BOUNDARY_STANDING_SOURCE_DIVERGENCE')
    pool=_quantity(group['opening'],'HOUSEHOLD_BOUNDARY_OPENING')
    incoming=_quantity(repayment['actual_own_paid'],'HOUSEHOLD_BOUNDARY_ACTUAL_REPAYMENT')
    if incoming<=0:return None
    if incoming>pool:raise ValueError('HOUSEHOLD_BOUNDARY_REPAYMENT_EXCEEDS_OPENING')
    claims=[{'id':row['pledge_ref'],'requested_units':str(_quantity(cs[row['household']]['cash_unit'],
             'HOUSEHOLD_CASH_UNIT'))} for row in group['settlements']]
    lesser={q['id']:v for q,v in _allocate(pool-incoming,claims)}
    paid=_quantity(support['cash_paid'],'HOUSEHOLD_BOUNDARY_PAID')
    reduced=lesser[support['pledge_ref']]
    if reduced>paid:raise ValueError('HOUSEHOLD_BOUNDARY_NONMONOTONE_ALLOCATION')
    basis={'household_ref':household_ref,'site':support['site'],'actor_ref':aid,'clock':clock,
           'actual_standing_support':support,'actual_own_service_repayment':repayment,
           'actual_opening_cash':float(pool),'fixed_claim_count':len(claims),
           'fixed_claim_pool_minus_this_repayment':float(pool-incoming),
           'fixed_claim_allocation_minus_this_repayment':float(reduced),
           'local_allocation_difference':float(paid-reduced),
           'not_traced_coins_or_exclusive_cause_or_alternate_life':True,
           'not_actor_knowledge_motive_or_new_personal_act':True,'grade':GRADE}
    return {**basis,'id':stable_id('same_boundary_supply_repayment_standing_support',basis)}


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
    claims={};pmap={}
    for t,p,c in rows:
        if t!=now:continue
        q={'id':p['id'],'requested_units':str(_quantity(c['cash_unit'],'HOUSEHOLD_CASH_UNIT'))}
        claims.setdefault(p['actor'],[]).append(q);pmap[p['id']]=(p,c)
    if not claims:return []
    from .world import _exact_material_delta,_cash_amount
    delta={};result=[]
    for a,qs in sorted(claims.items()):
        cash=_quantity(world['accounts'].get(a,0),'HOUSEHOLD_PAYER_CASH')
        allocation_ref=_standing_allocation_ref(world,a,now,cash,qs)
        for q,paid in _allocate(cash,qs):
            p,c=pmap[q['id']];requested=Decimal(q['requested_units'])
            delta[a]=delta.get(a,Decimal(0))-paid;delta[c['purse']]=delta.get(c['purse'],Decimal(0))+paid
            result.append(_row(world,c,a,'STANDING_CASH_SETTLEMENT',now,pledge_ref=p['id'],
                cash_paid=float(paid),cash_unfunded=float(requested-paid),
                standing_allocation_policy=STANDING_ALLOCATION_POLICY,standing_payer_opening=float(cash),
                standing_claim_count=len(qs),standing_allocation_ref=allocation_ref,
                no_daily_actor_act_or_recipient_assent_inferred=True))
    after={a:_exact_material_delta(_cash_amount(world['accounts'].get(a,0),'HOUSEHOLD_ACCOUNT'),v,'HOUSEHOLD_TRANSFER') for a,v in delta.items()}
    if sum(delta.values(),Decimal(0))!=0:raise ValueError('HOUSEHOLD_NONCONSERVATION')
    # Requalify the complete new claim estate before any authoritative write.
    staged={**world,'accounts':{**world['accounts'],**after},
            'household_support_history':[*world.get('household_support_history',[]),*result]}
    _history(staged)
    world['accounts'].update(after);world.setdefault('household_support_history',[]).extend(result)
    return result

def _cash_contribution_opening(world,c,actor,location):
    """Same material opening used for qualification and actual debit."""
    from .world import _exact_material_delta
    if location!=c['site'] or actor not in c['contributors']:return None
    amount=_quantity(c['cash_unit'],'HOUSEHOLD_CASH_UNIT')
    owned=_quantity(world['accounts'].get(actor,0),'HOUSEHOLD_CONTRIBUTOR_CASH')
    purse=_quantity(world['accounts'][c['purse']],'HOUSEHOLD_PURSE')
    if owned<amount:return None
    return {'cash_paid':float(amount),'personal_opening_cash':float(owned),
        'purse_opening_cash':float(purse),
        'personal_after_cash':_exact_material_delta(float(owned),-amount,'HOUSEHOLD_CASH_DEBIT'),
        'purse_after_cash':_exact_material_delta(float(purse),amount,'HOUSEHOLD_CASH_CREDIT')}


def feasible_household_cash_contribution(world,actors,location,actor_ref,household_ref):
    """An objective opening, not an undertaking, obligation, or selection.
    
    Money is fungible: no particular wage or payment is attributed to the
    subsequent household debit. This analyst read never enters the public cue.
    """
    from .organism import eligible
    from .material_conjunction import evaluate_material_conjunction
    cs,_,_,_,_=_history(world);c=cs.get(household_ref);a=actors.get(actor_ref)
    if (c is None or a is None or a.get('id')!=actor_ref or a.get('role')!='adult'
            or a.get('location')!=location or world['positions'].get(actor_ref)!=location
            or not eligible(a['body'],'CONTRIBUTE_HOUSEHOLD_CASH')[0]):return None
    gate=evaluate_material_conjunction(world,actor_ref,location,'CONTRIBUTE_HOUSEHOLD_CASH',
                                       object_ref=household_ref,recipient_ref=None)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return None
    opening=_cash_contribution_opening(world,c,actor_ref,location)
    if opening is None:return None
    row={'actor_ref':actor_ref,'household_ref':household_ref,'site':location,
        'opening_clock':world['clock'],'charter_digest':digest(c),
        'material_opening_analyst_only':opening,'structural_gate_decision':gate['decision'],
        'structural_gate_readset':copy(gate['readset']),
        'not_earmarked_income_or_personal_knowledge_or_intention':True,
        'not_allocated_or_performed':True,'grade':GRADE}
    return {**row,'id':stable_id('feasible_household_cash_contribution',row)}


def _household_market_material_opening(world,c,location):
    """Actual trade stock, price, payer and controller; no actor projection."""
    from .world import _effective_material_controller
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    site=world['sites'][location];seller,error=_effective_material_controller(world,location,site)
    if error or seller is None or seller==c['purse']:return blocked('HOUSEHOLD_NO_OBJECTIVE_SELLER')
    stock=_quantity(site.get('food',0),'HOUSEHOLD_MARKET_STOCK')
    cost=_quantity(site.get('food_price',1.),'HOUSEHOLD_MARKET_PRICE')
    purse=_quantity(world['accounts'][c['purse']],'HOUSEHOLD_PURSE')
    if stock<1 or purse<cost:return blocked('HOUSEHOLD_MARKET_MATERIAL_SHORTFALL')
    return {'status':'QUALIFIED','seller':seller,'stock':float(stock),'cost':float(cost),'purse':float(purse)}


def _household_purchase_opening(world,c,actor,location):
    from .material_conjunction import evaluate_material_conjunction
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    if actor not in c['shoppers'] or location not in c['markets']:return blocked('HOUSEHOLD_MARKET_UNAVAILABLE')
    gate=evaluate_material_conjunction(world,actor,location,'BUY_FOOD')
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return blocked('HOUSEHOLD_MARKET_RIGHT_WITHHELD')
    opening=_household_market_material_opening(world,c,location)
    if opening['status']!='QUALIFIED':return opening
    return {**opening,'market_gate_readset':copy(gate['readset'])}


def departable_to_household_market(world,actors,origin,actor_ref,household_ref,destination):
    """Independent current departure and current destination material opening.

    Never place the actor at the market in a copied world to invent a passed
    actor-local gate. Actual arrival, later bodily reserve, price, inventory,
    authority and the person's apprehended destination remain unresolved.
    """
    from .organism import eligible
    from .ordinary_mobility import route_available,departure_release
    from .residential_tenure import residence_entry_allowed
    from .world import _qualified_members
    from .material_conjunction import evaluate_material_conjunction
    from .institutional_lifecycle import history as lifecycle_history,phase_at,operation_evaluation
    cs,_,_,_,_=_history(world);c=cs.get(household_ref);a=actors.get(actor_ref)
    if (c is None or a is None or a.get('id')!=actor_ref or a.get('role')!='adult'
            or a.get('location')!=origin or world['positions'].get(actor_ref)!=origin
            or actor_ref not in c['shoppers'] or destination not in c['markets'] or origin==destination
            or not eligible(a['body'],'MOVE')[0] or not eligible(a['body'],'BUY_HOUSEHOLD_FOOD')[0]):
        return None
    lifecycle_history(world)
    for op in ('BUY_FOOD','BUY_HOUSEHOLD_FOOD'):
        q=operation_evaluation(world,destination,op)
        if q is not None and q['decision']=='BLOCKED':return None
    opening=_household_market_material_opening(world,c,destination)
    if opening['status']!='QUALIFIED':return None
    site=world['sites'][destination]
    if (not residence_entry_allowed(world,actor_ref,destination)
            or (site.get('access')!='public' and actor_ref not in _qualified_members(
                site,'admitted','INVALID_SITE_ADMISSION'))):return None
    gate=evaluate_material_conjunction(world,actor_ref,origin,'MOVE',object_ref=destination,recipient_ref=None)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return None
    allowed,edge=route_available(world,origin,destination,'ACTOR')
    if not allowed:return None
    release=departure_release(world,actors,actor_ref,destination)
    if release is None:return None
    basis={'actor_ref':actor_ref,'household_ref':household_ref,'origin':origin,'destination':destination,
           'opening_clock':world['clock'],'charter_digest':digest(c),
           'market_material_opening_analyst_only':opening,'destination_lifecycle_phase':phase_at(world,destination),
           'route_ref':edge['id'] if edge else None,'route_digest':digest(edge) if edge else None,
           'move_gate_decision':gate['decision'],'move_gate_readset':copy(gate['readset']),
           'actual_departure_care_release':copy(release),
           'not_arrival_or_future_price_or_stock_or_destination_actor_gate':True,
           'not_personal_knowledge_or_desire_or_reserved_food':True,'grade':GRADE}
    return {**basis,'id':stable_id('departable_to_household_market',basis)}


def _household_delivery_opening(world,c,actor,location,cargo):
    available=cargo.get((c['id'],actor),0)
    if actor not in c['shoppers'] or location!=c['site'] or available<1:return None
    stock=_quantity(world['sites'][location].get('food',0),'HOUSEHOLD_STORE')
    return {'available_actual_cargo':available,'opening_household_food':float(stock),
            'after_household_food':float(stock+1)}


def feasible_household_food_step(world,actors,location,actor_ref,household_ref,operation):
    """Separate materially possible shopping and cargo delivery.
    
    A purse is not the shopper's private money; cargo is not a meal. No
    projection to a destination or replacement for actual actor activity.
    """
    from .organism import eligible
    from .material_conjunction import evaluate_material_conjunction
    if operation not in ('BUY_HOUSEHOLD_FOOD','DELIVER_HOUSEHOLD_FOOD'):
        raise ValueError('HOUSEHOLD_INVALID_FOOD_STEP')
    cs,_,_,_,cargo=_history(world);c=cs.get(household_ref);a=actors.get(actor_ref)
    if (c is None or a is None or a.get('id')!=actor_ref or a.get('role')!='adult'
            or a.get('location')!=location or world['positions'].get(actor_ref)!=location
            or not eligible(a['body'],operation)[0]):return None
    gate=evaluate_material_conjunction(world,actor_ref,location,operation,
                                       object_ref=household_ref,recipient_ref=None)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return None
    if operation=='BUY_HOUSEHOLD_FOOD':
        opening=_household_purchase_opening(world,c,actor_ref,location)
        if opening['status']!='QUALIFIED':return None
    else:
        opening=_household_delivery_opening(world,c,actor_ref,location,cargo)
        if opening is None:return None
    basis={'actor_ref':actor_ref,'household_ref':household_ref,'operation':operation,
           'site':location,'opening_clock':world['clock'],'charter_digest':digest(c),
           'material_opening_analyst_only':opening,'structural_gate_decision':gate['decision'],
           'structural_gate_readset':copy(gate['readset']),
           'not_personal_cash_or_personal_food_or_meal':True,
           'not_allocated_or_selected_or_performed':True,'grade':GRADE}
    return {**basis,'id':stable_id('feasible_household_food_step',basis)}


def settle_household_action(world,actors,attempt,location):
    """All six operations require the acting party's actual authored attempt."""
    cs,ps,ws,ds,cargo=_history(world);a=attempt.actor;kind=attempt.action;c=cs.get(attempt.object_ref) if type(attempt.object_ref) is str else None
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    if c is None or actors[a]['role']!='adult' or kind not in OPERATIONS or attempt.target is not None:return blocked('NO_QUALIFIED_HOUSEHOLD_COURSE')
    clock=world['clock']+1;key=(c['id'],a);p=ps.get(key);fields={'location':location,'actual_attempt_authority':attempt.intention}
    from .world import _exact_material_delta,_cash_amount,_effective_material_controller
    if kind=='WITHDRAW_HOUSEHOLD_PLEDGE':
        if p is None or not _active(p,ws,clock-1):return blocked('NO_ACTIVE_OWN_HOUSEHOLD_PLEDGE')
        fields['pledge_ref']=p['id']
    elif kind=='PLEDGE_HOUSEHOLD_CASH':
        if location!=c['site'] or a not in c['contributors'] or p is not None and _active(p,ws,clock-1):return blocked('HOUSEHOLD_PLEDGE_UNAVAILABLE')
        fields.update(first_due=clock+c['standing_interval'],last_due=clock+c['standing_interval']*c['standing_count'],not_current_payment=True)
    elif kind=='CONTRIBUTE_HOUSEHOLD_CASH':
        if location!=c['site'] or a not in c['contributors']:return blocked('HOUSEHOLD_CONTRIBUTION_UNAVAILABLE')
        opening=_cash_contribution_opening(world,c,a,location)
        if opening is None:return blocked('HOUSEHOLD_INSUFFICIENT_PERSONAL_CASH')
        world['accounts'].update({a:opening['personal_after_cash'],c['purse']:opening['purse_after_cash']})
        fields['cash_paid']=opening['cash_paid']
    elif kind=='CONTRIBUTE_HOUSEHOLD_FOOD':
        if location!=c['site'] or a not in c['contributors']:return blocked('HOUSEHOLD_CONTRIBUTION_UNAVAILABLE')
        held=_quantity(world.get('holdings',{}).get(a,{}).get('food',0),'HOUSEHOLD_PERSONAL_FOOD')
        if held<1:return blocked('HOUSEHOLD_NO_PERSONAL_FOOD')
        stock=_quantity(world['sites'][location].get('food',0),'HOUSEHOLD_STORE')
        world['holdings'][a]['food']=float(held-1);world['sites'][location]['food']=float(stock+1);fields['food_units']=1
    elif kind=='BUY_HOUSEHOLD_FOOD':
        opening=_household_purchase_opening(world,c,a,location)
        if opening['status']!='QUALIFIED':return opening
        site=world['sites'][location];seller=opening['seller']
        stock=Decimal(str(opening['stock']));cost=Decimal(str(opening['cost']));purse=Decimal(str(opening['purse']))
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
        opening=_household_delivery_opening(world,c,a,location,cargo)
        if opening is None:return blocked('HOUSEHOLD_NO_PRESENT_CARGO')
        world['sites'][location]['food']=opening['after_household_food'];fields['food_units']=1
    r=_row(world,c,a,kind,clock,**fields);world.setdefault('household_support_history',[]).append(r)
    return {'status':'PERFORMED','outcome':kind+'_PERFORMED','receipt_ref':r['id']}


def actual_household_market_diversion(world,household_ref,actor_ref,closed_market,failed_move_clock,supply_ref,purchase_ref):
    """One actual blocked journey and later actual procurement at another market.

    Validate closure, positive independent delivery, next actual crossing and
    exact purchase. No inference that the closure was the sole cause of the
    blocked MOVE, the shopper knew the institution's terms, or bought the
    identical food unit that was delivered. This is objective history.
    """
    from .institutional_lifecycle import history as lifecycle_history,phase_at
    from .ordinary_mobility import _network,route_available
    from .material_provisioning import institutional_supply_contracts
    cs,_,_,_,_=_history(world);c=cs.get(household_ref)
    if (c is None or actor_ref not in c['shoppers'] or closed_market not in c['markets']
            or type(failed_move_clock) is not int or not 1<=failed_move_clock<=world['clock']):
        return None
    phase=phase_at(world,closed_market,failed_move_clock-1)
    rows=lifecycle_history(world)
    if (phase is None or phase['phase']=='OPERATING' or not phase['restrict_entry']):return None
    closure=[r for r in rows if r['site']==closed_market and r['transition_ref']==phase['transition_ref']]
    if len(closure)!=1:raise ValueError('HOUSEHOLD_MARKET_CLOSURE_SOURCE_DIVERGENCE')
    failures=[e for e in world.get('public_history',[]) if e.get('actor')==actor_ref
              and e.get('action')=='MOVE' and e.get('object_ref')==closed_market
              and e.get('clock')==failed_move_clock and e.get('status')=='BLOCKED']
    if not failures:return None
    if len(failures)!=1:raise ValueError('HOUSEHOLD_MARKET_FAILED_MOVE_AMBIGUOUS')
    purchases=[q for q in world.get('household_support_history',[]) if q['id']==purchase_ref
               and q['household']==household_ref and q['actor']==actor_ref and q['kind']=='BUY_HOUSEHOLD_FOOD']
    if not purchases:return None
    if len(purchases)!=1:raise ValueError('HOUSEHOLD_MARKET_PURCHASE_AMBIGUOUS')
    purchase=purchases[0];destination=purchase['location']
    if destination==closed_market or purchase['clock']<=failed_move_clock:return None
    _,supplies=institutional_supply_contracts(world)
    supply=[q for q in supplies.values() if q['id']==supply_ref and q['commodity']=='food'
            and q['buyer_site']==destination and q['delivered_units']>0
            and failed_move_clock<=q['clock']<purchase['clock']]
    if not supply:return None
    if len(supply)!=1:raise ValueError('HOUSEHOLD_MARKET_SUPPLY_AMBIGUOUS')
    if _network(world) is None:return None
    crossings=[q for q in world.get('ordinary_mobility_history',[])
               if q['participant']==actor_ref or q.get('dependent')==actor_ref]
    between=[q for q in crossings if failed_move_clock<q['clock']<purchase['clock']]
    if len(between)!=1:return None
    crossing=between[0]
    if (crossing['participant']!=actor_ref or crossing['mode']!='ACTOR'
            or crossing.get('dependent') is not None or crossing['destination']!=destination
            or supply[0]['clock']>=crossing['clock']
            or route_available(world,crossing['origin'],closed_market,'ACTOR',failed_move_clock-1)[0]):
        return None
    moves=[e for e in world['public_history'] if e.get('actor')==actor_ref
           and e.get('clock')==crossing['clock'] and e.get('action')=='MOVE'
           and e.get('object_ref')==destination and e.get('status')=='PERFORMED']
    events=[e for e in world['public_history'] if e.get('actor')==actor_ref
            and e.get('clock')==purchase['clock'] and e.get('action')=='BUY_HOUSEHOLD_FOOD'
            and e.get('object_ref')==household_ref and e.get('status')=='PERFORMED']
    if len(moves)!=1 or len(events)!=1:raise ValueError('HOUSEHOLD_MARKET_OCCURRENCE_DIVERGENCE')
    basis={'household_ref':household_ref,'actor_ref':actor_ref,'closed_market':closed_market,
           'actual_closure_ref':closure[0]['id'],'actual_closure_digest':digest(closure[0]),
           'failed_move_clock':failed_move_clock,'failed_move_digest':digest(failures[0]),
           'alternative_market':destination,'actual_supply_ref':supply_ref,'actual_supply_digest':digest(supply[0]),
           'actual_crossing_ref':crossing['id'],'actual_crossing_digest':digest(crossing),
           'actual_purchase_ref':purchase_ref,'actual_purchase_digest':digest(purchase),
           'purchase_clock':purchase['clock'],'purchase_event_digest':digest(events[0]),
           'not_exclusive_causal_reason_or_identical_food_unit_or_actor_knowledge':True,
           'not_motive_or_future_repetition':True,'grade':GRADE}
    return {**basis,'id':stable_id('actual_household_market_diversion',basis)}


def read_lived_household_market_diversion(ledger,household_ref,actor_ref,closed_market,failed_move_clock,supply_ref,purchase_ref,*,world_id='w1'):
    """Only the actor's exact own receipts from the actual objective course."""
    from .ordinary_life import read_actor_lived_course
    version,world=ledger.world(world_id)
    actual=actual_household_market_diversion(world,household_ref,actor_ref,closed_market,
                                            failed_move_clock,supply_ref,purchase_ref)
    if actual is None:return None
    own=read_actor_lived_course(ledger,actor_ref,failed_move_clock-1,actual['purchase_clock'],world_id=world_id)
    if ledger.world(world_id)[0]!=version:raise ValueError('HOUSEHOLD_MARKET_READ_CUT_CHANGED')
    rows=[r for r in own['timeline'] if r['kind']=='OWN_DETAILED_RECEIPT' and (
          (r['end_clock']==failed_move_clock and r['own_attempted_operation']=='MOVE' and r['own_status']=='BLOCKED') or
          (r['end_clock']==actual['purchase_clock'] and r['own_attempted_operation']=='BUY_HOUSEHOLD_FOOD'
           and r['own_status']=='PERFORMED'))]
    # Retain the actual actor receipt references only. The independent
    # closure and supplier's history do not enter the personal source.
    result={'actual_material_course_analyst_only':actual,'actor':actor_ref,'ledger_cut':own['ledger_cut'],
            'qualified_own_receipts':[{'ref':r['id'],'experience_ref':r['experience_ref'],
               'clock':r['end_clock'],'operation':r['own_attempted_operation'],'own_status':r['own_status']}
               for r in rows],'not_actor_causal_explanation_or_acquired_destination':True,'grade':GRADE}
    return {**result,'id':stable_id('lived_household_market_diversion',result)}


def actual_household_delivery_and_feeding(world,household_ref,delivery_ref,feeding_ref):
    """Conserve two actual independent activities in the same household.

    A delivered unit enters a fungible pool. The later shared-stock FEED
    does not establish that this very unit was consumed. Neither operation
    demonstrates the child's knowledge of the earlier reproduction chain.
    """
    cs,_,_,_,_=_history(world);c=cs.get(household_ref)
    if c is None:return None
    deliveries=[r for r in world.get('household_support_history',[])
                if r['id']==delivery_ref and r['household']==household_ref
                and r['kind']=='DELIVER_HOUSEHOLD_FOOD']
    if not deliveries:return None
    if len(deliveries)!=1:raise ValueError('HOUSEHOLD_DELIVERY_IDENTITY_DIVERGENCE')
    delivery=deliveries[0]
    events=[e for e in world.get('public_history',[]) if e.get('actor')==delivery['actor']
           and e.get('clock')==delivery['clock'] and e.get('action')==delivery['kind']
           and e.get('object_ref')==household_ref and e.get('status')=='PERFORMED']
    if len(events)!=1:raise ValueError('HOUSEHOLD_DELIVERY_OCCURRENCE_DIVERGENCE')
    feeds=[r for r in world.get('material_feeding_events',[]) if r.get('id')==feeding_ref]
    if not feeds:return None
    if len(feeds)!=1:raise ValueError('HOUSEHOLD_FEEDING_IDENTITY_DIVERGENCE')
    feed=feeds[0];clock=feed.get('clock');giver=feed.get('giver');recipient=feed.get('recipient')
    if (type(clock) is not int or not delivery['clock']<clock<=world['clock']
            or feed.get('site')!=c['site'] or feed.get('food_source')!='SHARED_SITE_FOOD'
            or giver not in c['members'] or recipient not in c['members'] or giver==recipient):
        return None
    expected=stable_id('independently_performed_feeding',{'world':world['id'],'clock':clock,
                'giver':giver,'recipient':recipient,'origin':feed['food_source']})
    from .bodily_care_contact import _actual_feeding
    ev=[e for e in world.get('public_history',[]) if e.get('material_feeding_ref')==feeding_ref
         and e.get('clock')==clock and e.get('status')=='PERFORMED']
    if len(ev)!=1 or _actual_feeding(world,ev[0],c['site'])!=feed:
        raise ValueError('HOUSEHOLD_FEEDING_ACTUAL_OCCURRENCE_DIVERGENCE')
    labor=[r for r in world.get('social_reproductive_labor',[])
           if r.get('material_feed_ref')==feeding_ref and r.get('work_kind')=='DIRECT_MATERIAL_FEEDING'
           and r.get('giver')==giver and r.get('recipient')==recipient and r.get('clock')==clock
           and r.get('site')==c['site']]
    before=_quantity(feed.get('nutrition_before'),'HOUSEHOLD_FEED_BEFORE')
    after=_quantity(feed.get('nutrition_after'),'HOUSEHOLD_FEED_AFTER')
    effect=_quantity(feed.get('nutrition_effect'),'HOUSEHOLD_FEED_EFFECT')
    if (expected!=feeding_ref or len(ev)!=1 or len(labor)!=1 or feed.get('food_consumed')!=1
            or not 0<=before<=after<=1 or after-before!=effect):
        raise ValueError('HOUSEHOLD_FEEDING_ACTUAL_SOURCE_DIVERGENCE')
    basis={'household_ref':household_ref,'site':c['site'],'charter_digest':digest(c),
           'delivery_ref':delivery_ref,'delivery_digest':digest(delivery),'delivery_clock':delivery['clock'],
           'shopper':delivery['actor'],'delivery_event_digest':digest(events[0]),
           'feeding_ref':feeding_ref,'feeding_digest':digest(feed),'feeding_clock':clock,
           'giver':giver,'recipient':recipient,'nutrition_effect':float(effect),
           'feeding_event_digest':digest(ev[0]),'reproductive_labor_ref':labor[0]['id'],
           'not_identical_food_unit_or_exclusive_causal_attribution':True,
           'not_personal_reception_or_motive_or_knowledge_of_chain':True,'grade':GRADE}
    return {**basis,'id':stable_id('actual_household_delivery_and_feeding',basis)}


def read_household_nourishment_experience(ledger,household_ref,delivery_ref,feeding_ref,*,world_id='w1'):
    """Join exact material history to the particular recipient's OWN ledger receipt.

    No fabricated experience from bodily improvement. Actual visual reception
    and source-anonymous tactile contact can differ for the same food transfer.
    This is an analyst's source join, not an actor-facing reconstruction.
    """
    from .ordinary_life import read_actor_lived_course
    from .bodily_care_contact import FEED_KIND
    version,world=ledger.world(world_id)
    actual=actual_household_delivery_and_feeding(world,household_ref,delivery_ref,feeding_ref)
    if actual is None:return None
    t=actual['feeding_clock'];aid=actual['recipient'];giver=actual['giver']
    course=read_actor_lived_course(ledger,aid,t-1,t,world_id=world_id)
    if ledger.world(world_id)[0]!=version:raise ValueError('HOUSEHOLD_NOURISHMENT_READ_CUT_CHANGED')
    rows=[r for r in course['timeline'] if r['kind']=='OWN_DETAILED_RECEIPT'
          and r['start_clock']==t-1 and r['end_clock']==t]
    if len(rows)>1:raise ValueError('HOUSEHOLD_NOURISHMENT_OWN_RECEIPT_AMBIGUOUS')
    row=rows[0] if rows else None
    ev=next(e for e in world['public_history'] if e.get('material_feeding_ref')==feeding_ref)
    primary=ev['primary_occurrence_cue_ref']
    contact_refs={c['id'] for c in world.get('cues',[]) if c.get('feeding_contact_material_ref')==feeding_ref
                  and c.get('kind')==FEED_KIND and c.get('private_to')==aid
                  and c.get('clock')==t and c.get('location')==actual['site']}
    received=[]
    if row is not None and row['participated'] and row['location']==actual['site']:
        # Responsive feeding accompanies a personally enacted SIGNAL, not
        # a second passive act. Shared owners may additionally qualify a
        # somatic effect after visible independent contribution; absence of
        # that particular classification does not erase an actual tactile
        # sign or change own SIGNAL into RECEIVED_FEEDING.
        expected=(row.get('undergone_effect_kind')=='RECEIVED_FEEDING'
                  and row['own_attempted_operation'] is None and row['own_status']=='OBSERVED'
                  and row['felt_effect_not_objective_cause']=='SOMATIC_CARE_CANDIDATE'
                  if ev['action']=='FEED' else
                  row.get('undergone_effect_kind') is None and row['own_attempted_operation']=='SIGNAL'
                  and row['own_status']=='PERFORMED'
                  and row['felt_effect_not_objective_cause'] in (None,'SOMATIC_CARE_CANDIDATE'))
        if expected:
            for sign in row['received_sign_sources']:
                if (sign['ref']==primary and ev['action']=='FEED' and sign['kind']=='performed_feed'
                        and sign['source_actor']==giver and sign['modality']=='visual'):
                    received.append({'cue_ref':sign['ref'],'kind':'OWN_RECEIVED_VISIBLE_FEEDING_ACT',
                                     'source_actor_as_received':giver})
                elif (ev['action']=='SIGNAL' and sign['ref'] in ev.get('coactor_contribution_cue_refs',[])
                        and sign['kind']=='performed_feed' and sign['source_actor']==giver
                        and sign['modality']=='visual'):
                    received.append({'cue_ref':sign['ref'],'kind':'OWN_RECEIVED_VISIBLE_FEEDING_ACT',
                                     'source_actor_as_received':giver})
                elif (sign['ref'] in contact_refs and sign['kind']==FEED_KIND
                        and sign['modality']=='tactile' and sign['source_actor'] is None):
                    received.append({'cue_ref':sign['ref'],'kind':'OWN_RECEIVED_SOURCE_ANONYMOUS_FEEDING_CONTACT',
                                     'source_actor_as_received':None})
    result={'actual_material_relation_analyst_only':actual,'actor':aid,'ledger_cut':course['ledger_cut'],
            'own_detailed_receipt_ref':row['id'] if received else None,
            'own_experience_ref':row['experience_ref'] if received else None,
            'qualified_received_feeding_signs':received,
            'personal_participation_source':(('OWN_PASSIVE_RECEIVED_FEEDING' if ev['action']=='FEED'
                else 'OWN_SIGNAL_WITH_ACTUAL_INDEPENDENT_FEEDING_NOT_SIGNAL_MOTIVE') if received else None),
            'personal_source_status':('QUALIFIED_PARTICULAR_RECEIVED_FEEDING' if received
                else 'NO_QUALIFIED_PARTICULAR_RECEIVED_FEEDING_SIGN_NOT_NO_EXPERIENCE'),
            'not_known_material_ancestry_or_affection_or_formed_orientation':True,'grade':GRADE}
    return {**result,'id':stable_id('household_nourishment_experience',result)}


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
        row={'option_id':stable_id('own_household_cargo_continuation',{'actor':aid,'clock':world['clock'],
                  'household':hid,'own_purchase_refs':refs}),
             'actor':aid,'as_of_clock':world['clock'],'operation':'DELIVER_HOUSEHOLD_FOOD',
             'project_id':None,'grounds_status':'OWN_LIVED_HOUSEHOLD_PURCHASE_CONTINUATION',
             'binding_status':'OWN_PURCHASE_NOT_MEAL_OR_NEW_END',
             'own_purchase_refs':refs,'world_request':{'operation':'DELIVER_HOUSEHOLD_FOOD',
                 'addressed_party_ref':None,'material_object_ref':hid},
             'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,
             'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE}
        out.append(row)
    return out[:24]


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
        if op=='WITHDRAW_HOUSEHOLD_PLEDGE':allowed=active
        elif op=='BUY_HOUSEHOLD_FOOD':allowed=a in c['shoppers'] and access.location in c['markets']
        elif op=='DELIVER_HOUSEHOLD_FOOD':allowed=a in c['shoppers'] and access.location==c['site'] and cargo.get((h,a),0)>0
        else:allowed=a in c['contributors'] and access.location==c['site'] and (op!='PLEDGE_HOUSEHOLD_CASH' or not active)
        if not allowed:continue
        row=copy(base);row.update(grounds_status='ACTOR_LOCAL_NAMED_HOUSEHOLD_COURSE',
            binding_status='OWN_ASSOCIATION_NOT_MATERIAL_SUCCESS_OR_OTHER_ASSENT',
            option_id=stable_id('household_practical_course',{'base':base['option_id'],'household':h,'clock':world['clock']}),
            world_request={'operation':op,'addressed_party_ref':None,'material_object_ref':h})
        out.append(row)
    return (out+_own_cargo_continuation(world,actor,access,option,cs,cargo))[:24]
