"""Particular earned household means, not a second monetary system.

A detailed actual paid wage can be voluntarily earmarked at its received cut.
The reserved account uses the existing cash owner, not an additional credit.
Request, offer, acceptance and release are distinct actual actor acts.
"""
from .types import stable_id, digest, copy, GRADE
from .organism import eligible
from .earned_payment_review import (REVIEW,REVIEW_SIGN,source_key,actual_source,review_sources,desk_ref,qualified_review_sign)

RESERVE='RESERVE_EARNED_CASH'
REQUEST='REQUEST_HOUSEHOLD_CASH'
OFFER='OFFER_EARNED_HOUSEHOLD_CASH'
ACCEPT='ACCEPT_EARNED_HOUSEHOLD_CASH'
DECLINE='DECLINE_EARNED_HOUSEHOLD_CASH'
RELEASE='RELEASE_RESERVED_EARNED_CASH'
from .standing_earned import (OPERATIONS as EARNED_STANDING_OPERATIONS,source_consumed,REVIEW as REVIEW_STANDING,REVIEW_SIGN as STANDING_REVIEW_SIGN,own_settlement_statement,qualified_settlement_review_sign,SUPPLEMENT,supplement_opportunities,supplement_object,review_event_sign)
CASH_OPERATIONS=frozenset((RESERVE,REQUEST,OFFER,ACCEPT,DECLINE,RELEASE,REVIEW,REVIEW_STANDING,SUPPLEMENT))
OPERATIONS=CASH_OPERATIONS|EARNED_STANDING_OPERATIONS
GROUND='ACTOR_LOCAL_EARNED_HOUSEHOLD_COURSE'
PREFIX='earned_cash_escrow_'
SIGN='addressed_earned_household_terms'
PAY='own_detailed_wage_payment'
REQUEST_TICKS=30
OFFER_TICKS=16
TERM_CUE_TICKS=6


def _money(value):
    from .world import _cash_amount
    return _cash_amount(value,'EARNED_CASH_INVALID_AMOUNT')


def request_amounts(charter):
    """A finite locally declared denomination menu, not an inferred need.

    The earlier single contribution unit remains the default. A richer
    fictional household may specify multiple positive amounts.
    """
    base=_money(charter['cash_unit'])
    values=charter.get('earned_cash_request_units',[base])
    if type(values) is not list or not 1<=len(values)<=8:
        raise ValueError('EARNED_CASH_INVALID_REQUEST_DENOMINATIONS')
    amounts=[_money(v) for v in values]
    if any(v<=0 for v in amounts) or len(set(amounts))!=len(amounts) or base not in amounts:
        raise ValueError('EARNED_CASH_INVALID_REQUEST_DENOMINATIONS')
    return sorted(amounts)


def _request_object(charter,amount):
    if amount==_money(charter['cash_unit']):return charter['id']
    return stable_id('earned_cash_request_course',{'household':charter['id'],'amount':amount})


def _offer_object(lot,request,amount):
    basis={'lot':lot,'request':request['id']}
    if amount!=request['amount']:basis['amount']=amount
    return stable_id('earned_cash_offer_course',basis)


def wage_source(world,actor,index):
    """Detailed completed actual external wage only; no salary owed or forecast."""
    claims=world.get('material_claims',[])
    if type(index) is not int or not 1<=index<=len(claims):return None
    q=claims[index-1]
    if (q.get('worker')!=actor or q.get('controller')==actor
            or q.get('worker_control_of_output') is not False
            or q.get('controller') not in world.get('institutions',{})
            or type(q.get('clock')) is not int or not 0<=q['clock']<world['clock']
            or 'wage' not in q or _money(q['wage'])<=0):return None
    if q.get('contribution_operation')=='SING':
        from .labor_dependency import historical_remunerated_contribution
        b=historical_remunerated_contribution(world,actor,index)
        if not b:return None
        return {'worker':actor,'claim_index':index,'claim_digest':b['claim_digest'],
                'paid':b['amounts']['paid'],'clock':b['clock'],'site':b['site'],
                'work_sign_ref':b['work_sign_ref']}
    events=[e for e in world.get('public_history',[]) if e.get('actor')==actor
            and e.get('action')=='WORK' and e.get('status')=='PERFORMED'
            and e.get('clock')==q['clock']+1 and e.get('material_claim_ref')==index]
    if len(events)!=1 or not events[0].get('primary_occurrence_cue_ref'):return None
    return {'worker':actor,'claim_index':index,'claim_digest':digest(q),
            'paid':_money(q['wage']),'clock':q['clock']+1,'site':q['site'],
            'work_sign_ref':events[0]['primary_occurrence_cue_ref']}


def _source_ref(world,source):
    return stable_id('actual_paid_wage',{'world':world['id'],**source})


def _escrow(world,source):
    return PREFIX+digest({'world':world['id'],'wage':source})[:24]


def _row(world,actor,operation,site,**fields):
    basis={'actor':actor,'operation':operation,'site':site,'clock':world['clock']+1,
           'not_inferred_motive_or_collective_assent':True,'grade':GRADE,**fields}
    return {**basis,'id':stable_id('earned_household_act',basis)}


def _transfer_stands(row,payer,recipient,amount):
    q=row.get('cash_transfer')
    if (type(q) is not dict or set(q)!={'payer','recipient','amount','payer_before','payer_after','recipient_before','recipient_after'}
            or q['payer']!=payer or q['recipient']!=recipient or payer==recipient
            or _money(q['amount'])!=amount or amount<=0
            or _money(q['payer_before'])<amount
            or _delta(q['payer_before'],-amount)!=_money(q['payer_after'])
            or _delta(q['recipient_before'],amount)!=_money(q['recipient_after'])):
        raise ValueError('EARNED_CASH_TRANSFER_DIVERGENCE')
    return q


def history(world):
    from .household_reproduction import _charters
    cs=_charters(world)
    rows=world.get('earned_household_cash_history',[])
    if type(rows) is not list:raise ValueError('EARNED_CASH_INVALID_HISTORY')
    lots={};requests={};offers={};reviews={};standing_reviews={};supplements={};closed=set();used=set();seen=set();last=-1
    events_by_ref={}
    for event in world.get('public_history',[]):
        if event.get('earned_household_act_ref') is not None:
            events_by_ref.setdefault(event['earned_household_act_ref'],[]).append(event)
    def expire(at):
        # Expiry is an objective limit on standing terms, not an invented
        # refusal, withdrawal, payment or microevent. Derive at each cut.
        for ref,q in requests.items():
            if at>q['expires_at']:closed.add(ref)
        for lot in lots.values():
            ref=lot['offer']
            if ref is not None:
                q=offers[ref]
                if at>q['expires_at'] or q['request_ref'] in closed:
                    closed.add(q['request_ref']);lot['offer']=None
    for row in rows:
        if type(row) is not dict:raise ValueError('EARNED_CASH_INVALID_ROW')
        op=row.get('operation');rid=row.get('id');a=row.get('actor');clock=row.get('clock')
        if (op not in CASH_OPERATIONS or type(clock) is not int or not last<=clock<=world['clock']
                or a not in world.get('positions',{}) or rid in seen
                or rid!=stable_id('earned_household_act',{k:v for k,v in row.items() if k!='id'})):
            raise ValueError('EARNED_CASH_INVALID_ROW')
        events=[e for e in events_by_ref.get(rid,[]) if e.get('actor')==a
                and e.get('action')==op and e.get('clock')==clock
                and e.get('status')=='PERFORMED']
        if len(events)!=1:raise ValueError('EARNED_CASH_MISSING_ACT')
        expire(clock-1)
        seen.add(rid);last=clock
        if op==REVIEW_STANDING:
            c=cs.get(row.get('household'))
            if (c is None or row['site']!=c['site'] or events[0].get('object_ref')!=c['id']
                    or events[0].get('target') is not None or 'cash_transfer' in row
                    or row.get('statement_sources')!=own_settlement_statement(world,a,c['id'],clock-1)):
                raise ValueError('EARNED_CASH_INVALID_STANDING_REVIEW')
            standing_reviews[rid]=row
        elif op==SUPPLEMENT:
            c=cs.get(row.get('household'));review=standing_reviews.get(row.get('review_ref'))
            ref=row.get('settlement_ref')
            q=[q for q in review['statement_sources'] if q['settlement_ref']==ref] if review else []
            previous=supplements.get((a,ref),0.)
            if (c is None or review is None or review['actor']!=a or review['household']!=c['id']
                    or row['site']!=c['site'] or a not in c['contributors'] or review['clock']>=clock
                    or len(q)!=1 or row.get('reviewed_shortfall')!=q[0]['unfunded']
                    or row.get('already_supplemented')!=previous
                    or row.get('not_new_wage_or_enforceable_debt') is not True
                    or row.get('purse')!=c['purse']
                    or events[0].get('object_ref')!=supplement_object(world,a,c['id'],ref,row.get('amount'))
                    or events[0].get('target') is not None):
                raise ValueError('EARNED_CASH_INVALID_SUPPLEMENT')
            sign=review_event_sign(world,review)
            basis=row.get('personal_review_basis',{})
            if (sign is None or basis.get('review_ref')!=review['id'] or basis.get('review_sign_ref')!=sign['id']
                    or not all(type(basis.get(k)) is str and basis[k] for k in ('own_review_event_ref','own_review_experience_ref','own_review_sensory_ref','own_review_episode_ref'))
                    or basis.get('not_inferred_current_recall_or_motive') is not True):
                raise ValueError('EARNED_CASH_SUPPLEMENT_REVIEW_SOURCE')
            amount=_money(row['amount']);remaining=_delta(q[0]['unfunded'],-previous)
            if amount<=0 or amount>remaining or amount!=remaining and amount not in request_amounts(c):
                raise ValueError('EARNED_CASH_SUPPLEMENT_LIMIT')
            _transfer_stands(row,a,c['purse'],amount)
            supplements[(a,ref)]=_delta(previous,amount)
        elif op==REVIEW:
            desk=desk_ref(world,row['site'])
            if (desk is None or row.get('desk_ref')!=desk
                    or events[0].get('object_ref')!=desk or events[0].get('target') is not None
                    or row.get('statement_sources')!=review_sources(world,a,row['site'],clock-1,used)
                    or 'cash_transfer' in row):
                raise ValueError('EARNED_CASH_INVALID_REVIEW')
            reviews[rid]=row
        elif op==RESERVE:
            s=row.get('wage_source',{})
            if 'claim_index' in s:
                actual=wage_source(world,a,s.get('claim_index'))
                timely=actual is not None and clock==s['clock']+1 and 'review_ref' not in row
            else:
                actual=actual_source(world,a,s,clock-1)
                review=reviews.get(row.get('review_ref'))
                timely=(review is not None and review['actor']==a and review['site']==row['site']
                    and clock==review['clock']+1 and s in review['statement_sources']
                    and row.get('designation_not_historical_cash_retention') is True)
            if (actual is None or actual!=s or not timely
                    or s['site']!=row['site'] or source_key(s) in used
                    or source_consumed(world,a,source_key(s),before=clock)
                    or row.get('escrow')!=_escrow(world,s)
                    or row.get('amount')!=s['paid'] or s['paid']<=0):
                raise ValueError('EARNED_CASH_INVALID_RESERVATION')
            transfer=_transfer_stands(row,a,row['escrow'],s['paid'])
            if transfer['recipient_before']!=0 or events[0].get('object_ref')!=_source_ref(world,s) or events[0].get('target') is not None:
                raise ValueError('EARNED_CASH_RESERVATION_SOURCE_DIVERGENCE')
            used.add(source_key(s))
            lots[rid]={'row':row,'balance':_money(row['amount']),'offer':None}
        elif op==REQUEST:
            c=cs.get(row.get('household'));other=row.get('other')
            if (c is None or row['site']!=c['site'] or a not in c['members']
                    or other==a or other not in c['contributors']
                    or row.get('charter_digest')!=digest(c)
                    or row.get('amount') not in request_amounts(c)
                    or events[0].get('object_ref')!=_request_object(c,row['amount']) or events[0].get('target')!=other
                    or row.get('expires_at')!=clock+REQUEST_TICKS
                    or 'cash_transfer' in row):
                raise ValueError('EARNED_CASH_INVALID_REQUEST')
            requests[rid]=row
        elif op==OFFER:
            q=requests.get(row.get('request_ref'));lot=lots.get(row.get('lot_ref'))
            if (q is None or lot is None or q['id'] in closed or q['other']!=a
                    or row['site']!=q['site'] or row.get('other')!=q['actor']
                    or row.get('amount') not in request_amounts(cs[q['household']])
                    or row['amount']>q['amount'] or lot['row']['actor']!=a
                    or lot['offer'] is not None or lot['balance']<row['amount']
                    or any(z['request_ref']==q['id'] for z in offers.values())
                    or events[0].get('object_ref')!=_offer_object(row.get('lot_ref'),q,row['amount'])
                    or row.get('expires_at')!=min(q['expires_at'],clock+OFFER_TICKS)
                    or events[0].get('target')!=q['actor'] or 'cash_transfer' in row):
                raise ValueError('EARNED_CASH_INVALID_OFFER')
            offers[rid]=row;lot['offer']=rid
        elif op in (ACCEPT,DECLINE):
            offer=offers.get(row.get('offer_ref'))
            if offer is None:raise ValueError('EARNED_CASH_MISSING_OFFER')
            q=requests[offer['request_ref']];lot=lots[offer['lot_ref']]
            if (q['actor']!=a or row['site']!=q['site'] or q['id'] in closed
                    or lot['offer']!=offer['id'] or row.get('lot_ref')!=offer['lot_ref']
                    or row.get('amount')!=(offer['amount'] if op==ACCEPT else 0)
                    or events[0].get('object_ref')!=offer['id'] or events[0].get('target')!=offer['actor']):
                raise ValueError('EARNED_CASH_INVALID_RESPONSE')
            if op==ACCEPT:
                if row.get('purse')!=cs[q['household']]['purse'] or lot['balance']<offer['amount']:
                    raise ValueError('EARNED_CASH_INVALID_TRANSFER')
                transfer=_transfer_stands(row,lot['row']['escrow'],row['purse'],offer['amount'])
                if transfer['payer_before']!=lot['balance']:
                    raise ValueError('EARNED_CASH_ESCROW_OPENING_DIVERGENCE')
                lot['balance']=_delta(lot['balance'],-offer['amount'])
            elif 'cash_transfer' in row:raise ValueError('EARNED_CASH_DECLINE_CANNOT_TRANSFER')
            closed.add(q['id']);lot['offer']=None
        else:
            lot=lots.get(row.get('lot_ref'))
            if (lot is None or lot['row']['actor']!=a or lot['balance']<=0
                    or row.get('amount')!=lot['balance']
                    or events[0].get('object_ref')!=row.get('lot_ref') or events[0].get('target') is not None):
                raise ValueError('EARNED_CASH_INVALID_RELEASE')
            transfer=_transfer_stands(row,lot['row']['escrow'],a,lot['balance'])
            if transfer['payer_before']!=lot['balance']:raise ValueError('EARNED_CASH_RELEASE_OPENING_DIVERGENCE')
            if lot['offer'] is not None:
                closed.add(offers[lot['offer']]['request_ref'])
            lot['offer']=None;lot['balance']=0.
    expire(world['clock'])
    expected={v['row']['escrow']:v['balance'] for v in lots.values()}
    accounts=world.get('accounts',{})
    if ({k for k in accounts if k.startswith(PREFIX)}!=set(expected)
            or any(k in world['positions'] or k in world.get('institutions',{})
                   or k in world.get('neighbor_users',{}) or k in {c['purse'] for c in cs.values()}
                   or _money(accounts[k])!=v for k,v in expected.items())):
        raise ValueError('EARNED_CASH_ESCROW_DIVERGENCE')
    return lots,requests,offers,closed,used


def _delta(value,amount):
    from .world import _exact_material_delta
    return _exact_material_delta(_money(value),amount,'EARNED_CASH_NONCONSERVATION')


def _transfer(world,payer,recipient,amount):
    accounts=world['accounts']
    if payer==recipient or _money(accounts.get(payer,0))<amount:return False
    pb=_money(accounts[payer]);rb=_money(accounts.get(recipient,0))
    p=_delta(pb,-amount);r=_delta(rb,amount)
    accounts.update({payer:p,recipient:r})
    return {'payer':payer,'recipient':recipient,'amount':amount,
            'payer_before':pb,'payer_after':p,'recipient_before':rb,'recipient_after':r}


def payment_sign(world,actor,index,site):
    from .world import add_cue
    s=wage_source(world,actor,index)
    if s is None:return
    q=add_cue(world,PAY,['own_paid_wage'],location=site,private_to=actor,
              source_actor=actor,description='Own actual payment statement.')
    q.update(wage_source_ref=_source_ref(world,s),wage_claim_index=index,paid_amount=s['paid'])
    return q['id']


def terms_sign(world,row):
    from .world import add_cue
    if row['operation'] not in (REQUEST,OFFER):return
    q=add_cue(world,SIGN,['household_cash_terms',row['operation'].lower()],
              location=row['site'],private_to=row['other'],source_actor=row['actor'],
              description='Particular addressed household cash terms.',lasting_ticks=TERM_CUE_TICKS)
    q.update(earned_household_terms_ref=row['id'],amount=row['amount'],operation=row['operation'],expires_at=row['expires_at'])
    return q['id']


def qualified_sign(world,actor,cue,site):
    a=actor['id']
    if cue.get('private_to')!=a or cue.get('location')!=site or cue.get('modality')!='visual':return False
    if cue.get('kind')=='own_contribution_payment':
        from .labor_dependency import historical_remunerated_contribution
        b=historical_remunerated_contribution(world,a,cue.get('wage_claim_index'),actor)
        return bool(b and b['payment_sign_ref']==cue.get('id') and b['amounts']['paid']>0)
    if cue.get('kind')==PAY:
        s=wage_source(world,a,cue.get('wage_claim_index'))
        return bool(s and s['clock']==cue.get('clock') and s['site']==site
            and cue.get('source_actor')==a and cue.get('paid_amount')==s['paid']
            and cue.get('wage_source_ref')==_source_ref(world,s)
            and len([e for e in world.get('public_history',[]) if e.get('actor')==a
                and e.get('primary_occurrence_cue_ref')==s['work_sign_ref']
                and e.get('earned_payment_cue_ref')==cue.get('id')])==1)
    if cue.get('kind')==REVIEW_SIGN:return qualified_review_sign(world,actor,cue,site)
    if cue.get('kind')==STANDING_REVIEW_SIGN:return qualified_settlement_review_sign(world,actor,cue,site)
    if cue.get('kind')!=SIGN:return False
    lots,requests,offers,closed,_=history(world)
    row=({**requests,**offers}).get(cue.get('earned_household_terms_ref'))
    return bool(row and row['other']==a and row['actor']==cue.get('source_actor')
        and row['site']==site and row['clock']==cue.get('clock')
        and row['amount']==cue.get('amount') and row['operation']==cue.get('operation')
        and row['expires_at']==cue.get('expires_at')
        and world['positions'].get(row['actor'])==site
        and actor['body']['language']>=.35
        and len([e for e in world.get('public_history',[]) if e.get('earned_household_act_ref')==row['id']
                and e.get('earned_terms_cue_ref')==cue.get('id')])==1)


def received_terms(world,actor,row):
    """An earlier particular passive sensory receipt, not present recall.

    The original addressed sign and actual event must agree with the
    actor-owned evidence path and its qualified visual modality. A current
    world roster or co-presence alone cannot supply this history.
    """
    from .modality_history import qualified_modalities,FIELD
    a=actor['id']
    if row.get('other')!=a:return None
    ev=[e for e in world.get('public_history',[]) if e.get('earned_household_act_ref')==row['id']]
    if len(ev)!=1:return None
    ref=ev[0].get('earned_terms_cue_ref')
    signs=[q for q in world.get('cues',[]) if q.get('id')==ref]
    if len(signs)!=1:return None
    q=signs[0]
    if (q.get('kind')!=SIGN or q.get('private_to')!=a or q.get('source_actor')!=row['actor']
            or q.get('clock')!=row['clock'] or q.get('location')!=row['site']
            or q.get('earned_household_terms_ref')!=row['id'] or q.get('amount')!=row['amount']
            or q.get('operation')!=row['operation'] or q.get('expires_at')!=row['expires_at']
            or q.get('modality')!='visual'):return None
    sign={'ref':ref,'kind':SIGN,'source_actor':row['actor'],'tags':q['tags']}
    paths=[]
    for p in actor.get('evidence_paths',[]):
        r=p.get('received_event_source_analytic_only')
        if (not isinstance(r,dict) or r.get('actor')!=a or r.get('clock')!=row['clock']
                or r.get('location')!=row['site'] or r.get('event_ref')!=p.get('event')
                or r.get('experience_ref')!=p.get('experience_ref')
                or r.get('no_own_attempt_or_other_mind_inferred') is not True
                or p.get('own_action') is not None or p.get('purpose_status')!='NO_ACTOR_AUTHORED_ATTEMPT'
                or p.get('practical_option_ref') is not None
                or ref not in p.get('received_cue_refs',[])
                or [z for z in r.get('signs',[]) if z.get('ref')==ref]!=[sign]
                or [z for z in p.get('lived_affect_signs_analytic_only',[]) if z.get('ref')==ref]!=[sign]
                or 'visual' not in qualified_modalities(a,p)
                or [ref,'visual'] not in p[FIELD]['received_sign_modalities']):continue
        paths.append(p)
    if len(paths)!=1:return None
    p=paths[0]
    return {'terms_sign_ref':ref,'own_experience_ref':p['experience_ref'],
            'own_received_event_ref':p['event'],'own_sensory_receipt_ref':p[FIELD]['id'],
            'not_current_recall_or_assent':True}


def alternatives(world,actor,access,operation=None):
    """Only own actual payment/earmark and actually addressed visible terms."""
    from .household_reproduction import _charters
    if actor['role']!='adult' or actor['id']!=access.actor or access.world_clock!=world['clock']:return []
    a=actor['id'];site=access.location;now=world['clock']
    lots,requests,offers,closed,used=history(world);cs=_charters(world)
    visible={q.get('source_actor') for q in access.cues if q.get('kind')=='coactor_present'}
    signs=[q for q in access.cues if q.get('kind') in (PAY,SIGN,REVIEW_SIGN,'own_contribution_payment') and qualified_sign(world,actor,q,site)]
    # Current sign or qualified personally received history. Historical
    # reception is an optional source for composition, not a memory claim.
    current={q['earned_household_terms_ref']:q for q in signs if q['kind']==SIGN}
    term_sources=[]
    for row in [*requests.values(),*offers.values()]:
        if row.get('other')!=a or row['site']!=site or row['actor'] not in visible:continue
        if row['operation']==REQUEST and row['id'] in closed:continue
        if row['operation']==OFFER and lots[row['lot_ref']]['offer']!=row['id']:continue
        q=current.get(row['id'])
        b={'terms_sign_ref':q['id']} if q else received_terms(world,actor,row)
        if b:term_sources.append((row,b))
    out=[]
    def add(op,obj,other=None,basis=None):
        if operation not in (None,op) or not eligible(actor['body'],op)[0]:return
        req={'operation':op,'addressed_party_ref':other,'material_object_ref':obj}
        out.append({'option_id':stable_id('earned_household_option',{'actor':a,'clock':now,'request':req}),
            'actor':a,'as_of_clock':now,'operation':op,'project_id':None,'grounds_status':GROUND,
            'binding_status':'OWN_RECEIPT_OR_ADDRESSED_TERMS_NOT_SUCCESS_OR_MOTIVE',
            'world_request':req,'earned_cash_basis':copy(basis or {}),
            'anticipated_difference':None,'beneficiary_as_apprehended':None,'priority':None,'source_grade':GRADE})
    from .standing_earned import opportunities
    for op,hid,basis in opportunities(world,actor,site):add(op,hid,basis=basis)
    if operation in (None,SUPPLEMENT):
        for obj,basis in supplement_opportunities(world,actor,site):add(SUPPLEMENT,obj,basis=basis)
    desk=desk_ref(world,site)
    from .world import ordinary_actor_visual_access
    if desk and ordinary_actor_visual_access(world,actor,site):
        add(REVIEW,desk,basis={'own_payment_review_not_current_payment_facts':True})
    for q in signs:
        if q['kind']==REVIEW_SIGN and q['clock']==now:
            for s in q['reviewed_sources']:
                if s['paid']>0 and source_key(s) not in used and not source_consumed(world,a,source_key(s)):
                    add(RESERVE,_source_ref(world,s),basis={'review_sign_ref':q['id'],
                        'review_ref':q['earned_review_ref'],'source_kind':s['source_kind'],
                        'amount':s['paid'],'designation_not_historical_cash_retention':True})
        elif q['kind'] in (PAY,'own_contribution_payment'):
            s=wage_source(world,a,q['wage_claim_index'])
            if s['clock']==now and s['claim_index'] not in used and not source_consumed(world,a,source_key(s)):
                add(RESERVE,_source_ref(world,s),basis={'payment_sign_ref':q['id'],'amount':s['paid']})
    for row,basis in term_sources:
        if row['operation']==REQUEST:
            request=row
            if any(z['request_ref']==request['id'] for z in offers.values()):continue
            for lid,v in lots.items():
                if v['row']['actor']!=a or v['offer'] is not None:continue
                for amount in request_amounts(cs[request['household']]):
                    if amount>min(v['balance'],request['amount']):continue
                    ref=_offer_object(lid,request,amount)
                    add(OFFER,ref,request['actor'],{**basis,'lot_ref':lid,'request_ref':request['id'],
                        'amount':amount,'requested_amount':request['amount'],'expires_at':request['expires_at']})
        else:
            offer=row
            for op in (ACCEPT,DECLINE):
                add(op,offer['id'],offer['actor'],{**basis,'amount':offer['amount'],
                    'requested_amount':requests[offer['request_ref']]['amount'],'expires_at':offer['expires_at']})
    for hid,c in cs.items():
        if site==c['site'] and a in c['members']:
            for other in sorted(set(c['contributors']) & visible - {a}):
                for amount in request_amounts(c):
                    add(REQUEST,_request_object(c,amount),other,{'amount':amount,'household_ref':hid})
    for lid,v in lots.items():
        if v['row']['actor']==a and v['balance']>0:
            add(RELEASE,lid,basis={'amount':v['balance']})
    return out[:48]


def counts_in_relief_wage_basis(world,source,regime):
    """Match the incumbent labor owner's exact attribution scope.

    This is an earned-capacity bound over fungible money, not a claim
    that actual coins remained unchanged since the historical payment.
    """
    if source.get('site')!=regime['site']:return False
    if 'claim_index' in source:
        q=world['material_claims'][source['claim_index']-1]
        return q.get('controller')==regime['controller']
    if source.get('source_kind')=='AGGREGATE_WAGE':
        rows=world.get('wage_labor_periods',[])
        key='work_regime_ref'
    elif source.get('source_kind')=='ACTUAL_ARREARS_REPAYMENT':
        rows=world.get('wage_arrears_settlements',[])
        key='regime_ref'
    else:raise ValueError('EARNED_CASH_UNKNOWN_ATTRIBUTION_SOURCE')
    matches=[r for r in rows if r.get('id')==source['source_ref']]
    if len(matches)!=1:raise ValueError('EARNED_CASH_MISSING_ATTRIBUTION_SOURCE')
    return matches[0].get(key)==regime['id'] and matches[0].get('controller')==regime['controller']


def committed_wage_attribution(world,regime,worker):
    """Live reserved balances plus already transferred amounts.

    Released funds no longer occupy the shared earned-capacity bound.
    A household's accepted transfer remains assigned even if the purse
    subsequently buys food; no duplicated claim on the same earned power.
    """
    from decimal import Decimal
    from .standing_earned import standing_paid_attribution
    standing=standing_paid_attribution(world,regime,worker)
    if not world.get('earned_household_cash_history'):return standing
    lots,_,_,_,_=history(world)
    scoped={ref:v for ref,v in lots.items() if v['row']['actor']==worker
        and counts_in_relief_wage_basis(world,v['row']['wage_source'],regime)}
    held=sum((Decimal(str(v['balance'])) for v in scoped.values()),Decimal(0))
    spent=sum((Decimal(str(row['amount'])) for row in world['earned_household_cash_history']
        if row['operation']==ACCEPT and row['lot_ref'] in scoped),Decimal(0))
    return held+spent+standing


def settle(world,actors,attempt,site):
    """Requalify a single actual actor's own course at the world owner."""
    from .constitution import actor_access
    from .household_reproduction import _charters
    a=attempt.actor;op=attempt.action
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    rows=alternatives(world,actors[a],actor_access(actors[a],world),op)
    matches=[q for q in rows if q['world_request']['material_object_ref']==attempt.object_ref
             and q['world_request']['addressed_party_ref']==attempt.target]
    if len(matches)!=1:return blocked('EARNED_CASH_EXACT_COURSE_UNAVAILABLE')
    q=matches[0];b=q['earned_cash_basis']
    lots,requests,offers,closed,used=history(world);cs=_charters(world)
    if op==SUPPLEMENT:
        c=cs[b['household_ref']]
        transfer=_transfer(world,a,c['purse'],b['amount'])
        if not transfer:return blocked('EARNED_CASH_SUPPLEMENT_CURRENT_CASH_INSUFFICIENT')
        row=_row(world,a,op,site,household=c['id'],purse=c['purse'],settlement_ref=b['settlement_ref'],
            review_ref=b['review_ref'],reviewed_shortfall=b['reviewed_shortfall'],already_supplemented=b['already_supplemented'],
            amount=b['amount'],not_new_wage_or_enforceable_debt=True,cash_transfer=transfer,
            personal_review_basis={k:copy(b[k]) for k in ('review_ref','review_sign_ref','own_review_event_ref',
                'own_review_experience_ref','own_review_sensory_ref','own_review_episode_ref','not_inferred_current_recall_or_motive')})
    elif op==REVIEW_STANDING:
        row=_row(world,a,op,site,household=attempt.object_ref,
            statement_sources=own_settlement_statement(world,a,attempt.object_ref,world['clock']))
    elif op==REVIEW:
        row=_row(world,a,op,site,desk_ref=attempt.object_ref,
            statement_sources=review_sources(world,a,site,world['clock'],used))
    elif op==RESERVE:
        if 'review_sign_ref' in b:
            sign=next(z for z in world['cues'] if z['id']==b['review_sign_ref'])
            s=next(z for z in sign['reviewed_sources'] if _source_ref(world,z)==attempt.object_ref)
            extra={'review_ref':b['review_ref'],'designation_not_historical_cash_retention':True}
        else:
            sign=next(z for z in world['cues'] if z['id']==b['payment_sign_ref'])
            s=wage_source(world,a,sign['wage_claim_index']);extra={}
        escrow=_escrow(world,s)
        if escrow in world['accounts']:return blocked('EARNED_CASH_SOURCE_ALREADY_RESERVED')
        # A wage-funded household course and a wage-funded collective relief
        # course compete for the same historically qualified earning capacity,
        # even where unearned opening cash would physically fund both.
        regime=world.get('work_regimes',{}).get(site)
        if regime and counts_in_relief_wage_basis(world,s,regime):
            from .labor_dependency import _uncommitted_paid_wage
            if _uncommitted_paid_wage(world,regime,a,site)<s['paid']:
                return blocked('EARNED_CASH_PRIOR_WAGE_ATTRIBUTION_COMMITTED')
        transfer=_transfer(world,a,escrow,s['paid'])
        if not transfer:return blocked('EARNED_CASH_CURRENT_BALANCE_INSUFFICIENT')
        row=_row(world,a,op,site,wage_source=s,escrow=escrow,amount=s['paid'],cash_transfer=transfer,**extra)
    elif op==REQUEST:
        c=cs[b['household_ref']]
        row=_row(world,a,op,site,household=c['id'],charter_digest=digest(c),
                 other=attempt.target,amount=b['amount'],expires_at=world['clock']+1+REQUEST_TICKS)
    elif op==OFFER:
        row=_row(world,a,op,site,lot_ref=b['lot_ref'],request_ref=b['request_ref'],
                 other=attempt.target,amount=b['amount'],expires_at=min(requests[b['request_ref']]['expires_at'],world['clock']+1+OFFER_TICKS))
    elif op in (ACCEPT,DECLINE):
        offer=offers[attempt.object_ref];lot=lots[offer['lot_ref']]
        purse=cs[requests[offer['request_ref']]['household']]['purse']
        amount=offer['amount'] if op==ACCEPT else 0.
        transfer=_transfer(world,lot['row']['escrow'],purse,amount) if amount else None
        if amount and not transfer:return blocked('EARNED_CASH_RESERVED_MEANS_INSUFFICIENT')
        row=_row(world,a,op,site,offer_ref=offer['id'],lot_ref=offer['lot_ref'],amount=amount,purse=purse,
                 **({'cash_transfer':transfer} if transfer else {}))
    else:
        lot=lots[attempt.object_ref];amount=lot['balance']
        transfer=_transfer(world,lot['row']['escrow'],a,amount)
        if not transfer:return blocked('EARNED_CASH_RELEASE_UNAVAILABLE')
        row=_row(world,a,op,site,lot_ref=attempt.object_ref,amount=amount,cash_transfer=transfer)
    world.setdefault('earned_household_cash_history',[]).append(row)
    return {'status':'PERFORMED','outcome':op+'_PERFORMED','row':row}
