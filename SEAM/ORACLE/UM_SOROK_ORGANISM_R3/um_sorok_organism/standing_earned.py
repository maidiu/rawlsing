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
SUPPLEMENT='SUPPLEMENT_OWN_EARNED_SHORTFALL'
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
    # Actual performed detailed work. Ordinary WORK uses the native public
    # act and claim. A trained SING contribution additionally retains its
    # exact acquired-power and completed event/sign ancestry at this cut.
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
        action=events[i][0]['action']
        if action=='SING':
            from .labor_dependency import historical_remunerated_contribution
            witness=historical_remunerated_contribution(world,a,i)
            if witness is None or witness['clock']!=clock or witness['amounts']['paid']!=row['wage']:
                raise ValueError('EARNED_STANDING_UNQUALIFIED_TRAINED_CONTRIBUTION')
        elif row.get('contribution_operation') is not None:
            raise ValueError('EARNED_STANDING_CONTRIBUTION_ACTION_MISMATCH')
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
        from .labor_dependency import qualified_aggregate_remunerated_contribution
        if (world['work_regimes'][site].get('remunerated_operation')=='SING' or row.get('contribution_operation') is not None) and not qualified_aggregate_remunerated_contribution(world,row,end):
            raise ValueError('EARNED_STANDING_UNQUALIFIED_AGGREGATE_REMUNERATED_CONTRIBUTION')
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


def review_event_sign(world,row):
    """Exact world-side sign and review, without granting a sensory receipt."""
    events=[e for e in world.get('public_history',[]) if e.get('earned_household_act_ref')==row['id']
            and e.get('actor')==row['actor'] and e.get('action')==REVIEW
            and e.get('status')=='PERFORMED' and e.get('clock')==row['clock']
            and e.get('object_ref')==row['household']]
    if len(events)!=1:return None
    signs=[q for q in world.get('cues',[]) if q.get('id')==events[0].get('earned_standing_review_cue_ref')]
    if len(signs)!=1:return None
    q=signs[0]
    if (q.get('kind')!=REVIEW_SIGN or q.get('private_to')!=row['actor']
            or q.get('source_actor')!=row['actor'] or q.get('modality')!='visual'
            or q.get('location')!=row['site'] or q.get('clock')!=row['clock']
            or q.get('earned_standing_review_ref')!=row['id']
            or q.get('reviewed_settlements')!=row['statement_sources']):return None
    return q


def received_own_review(world,actor,row):
    """Historical own enacted review, not current recollection or duty."""
    from .modality_history import qualified_modalities,FIELD
    from .historical_symbolic_means import performed_episode
    a=actor['id']
    if row['actor']!=a or row['operation']!=REVIEW:return None
    q=review_event_sign(world,row)
    if q is None:return None
    ref=q['id'];paths=[]
    expected={'ref':ref,'kind':REVIEW_SIGN,'tags':q['tags'],'source_actor':a}
    for p in actor.get('evidence_paths',[]):
        if (p.get('own_action')!=REVIEW or ref not in p.get('received_cue_refs',[])
                or not p.get('practical_option_ref')
                or [x for x in p.get('lived_affect_signs_analytic_only',[]) if x.get('ref')==ref]!=[expected]
                or 'visual' not in qualified_modalities(a,p)
                or [ref,'visual'] not in p[FIELD]['received_sign_modalities']):continue
        eps=[x for x in actor.get('lived_genesis_episodes',[]) if x.get('actor')==a
            and x.get('event_ref')==p['event'] and x.get('experience_ref')==p['experience_ref']
            and x.get('clock')==row['clock'] and x.get('location')==row['site']
            and x.get('actor_felt_attempt')==REVIEW and ref in x.get('received_sign_refs',[])
            and x.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            and x.get('selected_practical_option_ref')==p['practical_option_ref']]
        if len(eps)==1 and performed_episode(actor,eps[0]):
            paths.append((p,eps[0]))
    if len(paths)!=1:return None
    p,ep=paths[0]
    return {'review_ref':row['id'],'review_sign_ref':ref,'own_review_event_ref':p['event'],
        'own_review_experience_ref':p['experience_ref'],'own_review_sensory_ref':p[FIELD]['id'],
        'own_review_episode_ref':ep['id'],'not_inferred_current_recall_or_motive':True}


def supplement_object(world,actor,household,settlement,amount):
    return stable_id('own_reviewed_shortfall_supplement',{'world':world['id'],'actor':actor,
        'household':household,'settlement':settlement,'amount':amount})


def supplement_opportunities(world,actor,site):
    """One possible practical response, never a duty or revived debt.

    General personal cash can be used voluntarily, without describing it
    as new wages. Prior supplements bound the remaining historical amount;
    the original standing settlement is never rewritten.
    """
    from .household_reproduction import _charters
    from .earned_household_cash import request_amounts
    a=actor['id'];cs=_charters(world);rows=world.get('earned_household_cash_history',[])
    latest={}
    for r in rows:
        if r.get('operation')==REVIEW and r.get('actor')==a and r.get('site')==site:
            b=received_own_review(world,actor,r)
            if b:latest[r['household']]=(r,b)
    for hid,(review,witness) in sorted(latest.items()):
        c=cs.get(hid)
        if c is None or c['site']!=site or a not in c['contributors']:continue
        for q in reversed(review['statement_sources']):
            if not _q(q['unfunded']):continue
            already=sum((_q(r['amount']) for r in rows if r.get('operation')==SUPPLEMENT
                and r.get('actor')==a and r.get('settlement_ref')==q['settlement_ref']),ZERO)
            remaining=_q(q['unfunded'])-already
            if remaining<=0:continue
            amounts=sorted({float(remaining),*[v for v in request_amounts(c) if _q(v)<=remaining]})
            for amount in amounts:
                obj=supplement_object(world,a,hid,q['settlement_ref'],amount)
                yield obj,{**witness,'household_ref':hid,'settlement_ref':q['settlement_ref'],
                    'reviewed_shortfall':q['unfunded'],'already_supplemented':float(already),
                    'amount':amount,'not_new_wage_or_enforceable_debt':True}


SHORTFALL_FAMILY='EXERCISED_SHORTFALL_REVIEW'
SHORTFALL_PACKET='historically_possible_exercised_shortfall_meanings'

def possible_shortfall_meanings(world,actor,experience,event_ref):
    """Issue a bounded lived contrast, not an interpretation or new motive."""
    from .historical_symbolic_means import performed_episode
    from .earned_household_cash import history
    a=actor['id'];now=experience.get('clock')
    if (experience.get('actor')!=a or experience.get('own_action')!=REVIEW
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True):return []
    rows=world.get('earned_household_cash_history',[])
    reviews=[q for q in rows if q.get('operation')==REVIEW and q.get('actor')==a and q.get('clock')==now]
    if len(reviews)!=1:return []
    history(world)
    current=reviews[0];receipt=received_own_review(world,actor,current)
    if not receipt or receipt['own_review_event_ref']!=event_ref or receipt['own_review_experience_ref']!=experience['ref']:return []
    if receipt['review_sign_ref'] not in {q['id'] for q in experience.get('perceived_cues',[])}:return []
    for row in reversed(rows):
        if (row.get('operation')!=SUPPLEMENT or row.get('actor')!=a or row.get('household')!=current['household']
                or row.get('site')!=current['site'] or row['clock']>=now
                or not any(q['settlement_ref']==row['settlement_ref'] and q['unfunded']>0 for q in current['statement_sources'])):continue
        old=[q for q in rows if q.get('id')==row['review_ref']]
        if len(old)!=1:continue
        earlier=received_own_review(world,actor,old[0])
        if not earlier or earlier!=row['personal_review_basis']:continue
        eps=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('actor')==a
             and e.get('clock')==row['clock'] and e.get('location')==row['site']
             and e.get('actor_felt_attempt')==SUPPLEMENT
             and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
             and performed_episode(actor,e)]
        if len(eps)!=1:continue
        ep=eps[0]
        paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==ep['event_ref']
            and p.get('experience_ref')==ep['experience_ref']]
        if len(paths)!=1:continue
        p=paths[0];sel=p.get('selected_shortfall_response_analytic_only',{});b=sel.get('earned_cash_basis',{})
        if (p.get('practical_option_ref')!=sel.get('option_id') or b.get('settlement_ref')!=row['settlement_ref']
                or b.get('amount')!=row['amount'] or b.get('review_ref')!=old[0]['id']
                or sel.get('world_request',{}).get('material_object_ref')!=supplement_object(world,a,row['household'],row['settlement_ref'],row['amount'])):continue
        basis={'experience_ref':experience['ref'],'cue_refs':[receipt['review_sign_ref']],
            'prior_episode_refs':[earlier['own_review_episode_ref'],ep['id']],'source_form_refs':[],
            'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True}
        return [{'formation_basis':basis,'location':current['site'],'cue_term':REVIEW_SIGN,
            'qualified_operation':SUPPLEMENT,'possible_polarities':['APPROACH','WITHHOLD'],
            'particular_settlement_ref':row['settlement_ref'],
            'own_reviewed_shortfall':row['reviewed_shortfall'],'own_previous_supplement':row['amount'],
            'not_inferred_duty_or_motive_or_future_fulfillment':True}]
    return []


def qualified_shortfall_form(form,basis,location):
    """Only a bounded current over the actually exercised means."""
    if type(form) is not dict or type(basis) is not dict or type(location) is not str:return False
    ts=form.get('tendencies',[])
    return (form.get('kind')=='TENSION' and form.get('enables')==[]
        and form.get('scope')=={'locations':[location]} and form.get('cues')==[REVIEW_SIGN]
        and type(ts) is list and 1<=len(ts)<=2
        and all(type(t) is dict and t.get('action')==SUPPLEMENT and t.get('polarity') in ('APPROACH','WITHHOLD')
                and t.get('cue_terms')==[REVIEW_SIGN] for t in ts)
        and len({t['polarity'] for t in ts})==len(ts)
        and len(basis.get('prior_episode_refs',[]))==2 and len(basis.get('cue_refs',[]))==1
        and basis.get('source_form_refs')==[])


def particular_shortfall_scope(form):
    row=(form.get('historical_formation') or {}).get('contextual_meaning_source',{})
    if row.get('source_family')!=SHORTFALL_FAMILY:return None
    return row.get('particular_settlement_ref')


def particular_shortfall_solicited(form,access):
    ref=particular_shortfall_scope(form)
    if ref is None:return True
    return any(q.get('kind')==REVIEW_SIGN and q.get('source_actor')==access.actor
        and q.get('private_to')==access.actor
        and any(r.get('settlement_ref')==ref for r in q.get('reviewed_settlements',[]))
        for q in access.cues)


def particular_currents(situated,alternatives):
    """Restrict only exact actor-originated alternatives, never material rights.

    Global action gates have already run. A particular current cannot
    restore an operation removed by those gates. Within a surviving
    operation, retain opposition at its exact practical object.
    """
    forms=[f for f in situated['recruited'] if particular_shortfall_scope(f) is not None]
    kept=[];suspended=[];opposed=[]
    for alt in alternatives:
        a=copy(alt);basis=a.get('earned_cash_basis',{})
        if a.get('operation')!=SUPPLEMENT:
            kept.append(a);continue
        ref=basis.get('settlement_ref')
        polarities={p:sorted(f['id'] for f in forms if particular_shortfall_scope(f)==ref
            and any(t['action']==SUPPLEMENT and t['polarity']==p for t in f['tendencies']))
            for p in ('APPROACH','WITHHOLD')}
        ap,wh=polarities['APPROACH'],polarities['WITHHOLD']
        if not ap and not wh:kept.append(a);continue
        witness={'operation':SUPPLEMENT,'settlement_ref':ref,'option_id':a['option_id'],
            'approach':ap,'withhold':wh,'not_material_authority_or_motive':True}
        if wh and not ap:
            suspended.append({**witness,'status':'PARTICULAR_ACQUIRED_INHIBITION'})
            continue
        a['particular_shortfall_currents']=witness
        if wh:opposed.append({**witness,'status':'UNRESOLVED_PARTICULAR_CONTRADICTION'})
        kept.append(a)
    return kept,suspended,opposed
