"""Actual durable title transfer, retaining original production and material history.

Opt-in fixed-price/gift charter. No market-clearing model, inferred consent,
new title from labor/handling, or automatic relocation. Each offer, acceptance,
decline and withdrawal is a separate incumbent world occurrence.
"""
from .types import GRADE, copy, digest, stable_id

POLICY='SOURCEFREE_ORDINARY_TITLE_SUCCESSION_R1'
OFFER='OFFER_OBJECT_TITLE'; ACCEPT='ACCEPT_OBJECT_TITLE'
DECLINE='DECLINE_OBJECT_TITLE'; WITHDRAW='WITHDRAW_OBJECT_TITLE'
OPERATIONS=frozenset((OFFER,ACCEPT,DECLINE,WITHDRAW))


def charter(world,obj):
    origin=obj.get('ordinary_product_origin');rows=world.get('ordinary_title_charters',{})
    if type(rows) is not dict:raise ValueError('TITLE_INVALID_CHARTERS')
    if origin is None:return None
    c=rows.get(origin['form_ref'])
    if c is None:return None
    from .world import _cash_amount
    if (type(c) is not dict or set(c)!={'id','policy','source_ref','initial_owner','delegates','buyers','common_users','price','offer_ticks'}
            or c['policy']!=POLICY or c['initial_owner']!=origin['owner'] or c['initial_owner'] not in world['accounts']
            or any(type(c[k]) is not str or not c[k] for k in ('id','source_ref','initial_owner'))
            or type(c['offer_ticks']) is not int or not 1<=c['offer_ticks']<=3650):raise ValueError('TITLE_INVALID_CHARTER')
    for k in ('delegates','buyers','common_users'):
        vals=c[k]
        if type(vals) is not list or any(type(x) is not str or not x for x in vals) or len(set(vals))!=len(vals):raise ValueError('TITLE_INVALID_PARTICIPANTS')
    handling=obj['ordinary_handling'];participants=handling['participants']
    if (not set(c['delegates']+c['buyers']+c['common_users'])<=set(participants)
            or not set(c['delegates']+c['buyers'])<=set(world['positions'])
            or not set(c['buyers'])<=set(world['accounts']) or c['initial_owner'] in c['buyers']):raise ValueError('TITLE_INVALID_PARTICIPANTS')
    _cash_amount(c['price'],'TITLE_INVALID_PRICE')
    return c


def _seller_authorized(c,owner,actor):
    return actor in c['delegates'] if owner==c['initial_owner'] else actor==owner


def _place_before(obj,clock):
    loc=obj['ordinary_handling']['initial']['location']
    for row in obj.get('ordinary_handling_history',[]):
        if row['clock']>=clock:break
        loc=row['after']['location']
    return loc


def _row(world,obj,c,op,clock,actor,target,location,prior,owner,offer,**effect):
    body={'object_ref':obj['id'],'charter_ref':c['id'],'charter_digest':digest(c),'clock':clock,'operation':op,
        'actor':actor,'target':target,'location':location,'prior_ref':prior,'owner_before':owner,
        'offer_ref':offer['id'] if offer else None,'grade':GRADE,**effect}
    return {**body,'id':stable_id('ordinary_title_act',{'world':world['id'],**body})}


def title_state(world,obj,*,through=None):
    """Replay exact material claims and actual occurrences, including historic use.

    Owner/possessor cache follows accepted title only. A historic read cannot
    grant present rights. Price arithmetic is qualified, not a full account audit.
    """
    from .world import _cash_amount,_exact_material_delta
    c=charter(world,obj);rows=obj.get('ordinary_title_history',[])
    origin=obj.get('ordinary_product_origin')
    claims=[r for r in world.get('material_claims',[]) if r.get('kind')=='ORDINARY_TITLE_ACT' and r.get('object_ref')==obj['id']]
    actual_refs=[e.get('ordinary_title_act_ref') for e in world.get('public_history',[]) if e.get('object_ref')==obj['id'] and e.get('action') in OPERATIONS and e.get('status')=='PERFORMED']
    if c is None:
        if rows or claims or actual_refs or (origin and obj.get('owner')!=origin['owner']):raise ValueError('TITLE_MISSING_SOURCE')
        return None
    if (type(rows) is not list or len(claims)!=len(rows) or any(type(r) is not dict for r in rows)
            or actual_refs!=[r.get('id') for r in rows]):raise ValueError('TITLE_MISSING_CLAIM_OR_OCCURRENCE')
    owner=c['initial_owner'];offer=None;last=None;at=origin['clock'];seen=set();past_owner=owner;past_offer=None
    for row,claim in zip(rows,claims):
        if type(row) is not dict:raise ValueError('TITLE_INVALID_ROW')
        t=row.get('clock');op=row.get('operation');aid=row.get('actor');target=row.get('target');location=row.get('location')
        if (type(t) is not int or not at<t<=world['clock'] or op not in OPERATIONS or row.get('id') in seen
                or location!=_place_before(obj,t) or row.get('owner_before')!=owner or aid not in world['positions']
                or target not in world['positions'] or aid==target):raise ValueError('TITLE_INVALID_ROW')
        effect={};basis=offer
        if op==OFFER:
            if (not _seller_authorized(c,owner,aid) or target not in c['buyers'] or target==owner
                    or offer and t-1<=offer['deadline']):raise ValueError('TITLE_UNAUTHORIZED_OFFER')
            effect={'deadline':t+c['offer_ticks'],'buyer':target,'seller':owner,'price':c['price'],'owner_after':owner}
            basis=None
        else:
            if offer is None or t-1>offer['deadline']:raise ValueError('TITLE_NO_LIVE_OFFER')
            if op==WITHDRAW:
                if aid!=offer['actor'] or target!=offer['buyer']:raise ValueError('TITLE_WRONG_WITHDRAWER')
            elif aid!=offer['buyer'] or target!=offer['actor']:raise ValueError('TITLE_WRONG_BUYER')
            effect={'buyer':offer['buyer'],'seller':owner,'price':c['price'],'owner_after':aid if op==ACCEPT else owner}
            if op==ACCEPT:
                b=_cash_amount(row.get('buyer_cash_before'),'TITLE_INVALID_BUYER_CASH');s=_cash_amount(row.get('seller_cash_before'),'TITLE_INVALID_SELLER_CASH');price=c['price']
                effect.update(buyer_cash_before=b,seller_cash_before=s,
                    buyer_cash_after=_exact_material_delta(b,-price,'TITLE_PAYMENT_OVERDRAWN'),
                    seller_cash_after=_exact_material_delta(s,price,'TITLE_PAYMENT_INVALID'))
        expected=_row(world,obj,c,op,t,aid,target,location,last['id'] if last else None,owner,basis,**effect)
        if row!=expected or claim!={'kind':'ORDINARY_TITLE_ACT','clock':t,'object_ref':obj['id'],'title_act':row,'grade':GRADE}:
            raise ValueError('TITLE_SOURCE_DIVERGENCE')
        events=[e for e in world.get('public_history',[]) if e.get('ordinary_title_act_ref')==row['id']
            and e.get('clock')==t and e.get('actor')==aid and e.get('target')==target and e.get('object_ref')==obj['id']
            and e.get('action')==op and e.get('status')=='PERFORMED']
        if len(events)!=1:raise ValueError('TITLE_ACTUAL_OCCURRENCE_MISSING')
        owner=effect['owner_after'];offer=row if op==OFFER else None;last=row;at=t;seen.add(row['id'])
        if through is None or t<=through:past_owner=owner;past_offer=offer
    if obj.get('owner')!=owner or obj.get('possessor')!=owner:raise ValueError('TITLE_CACHE_DIVERGENCE')
    now=world['clock'] if through is None else through
    return {'charter':c,'owner':past_owner,'offer':past_offer if past_offer and now<=past_offer['deadline'] else None,'last_ref':last['id'] if last else None}


def use_authorized(world,obj,participant,*,through=None):
    from .material_afterlife import terminal_state
    if terminal_state(world,obj,through=through):return False
    state=title_state(world,obj,through=through)
    if state is None:return True
    c=state['charter'];owner=state['owner']
    return participant in c['common_users'] or participant==owner or _seller_authorized(c,owner,participant)


def settle_title_action(world,actors,attempt,location):
    """Conserve the same object, title and payment in the incumbent transaction."""
    from .material_objects import ordinary_object_state,ordinary_actor_visual_access
    from .world import _cash_amount,_exact_material_delta
    def blocked(reason):return {'status':'BLOCKED','outcome':reason}
    op=attempt.action;aid=attempt.actor;target=attempt.target;obj=world.get('material_objects',{}).get(attempt.object_ref)
    if (type(obj) is not dict or 'ordinary_product_origin' not in obj or target not in actors or target==aid
            or actors[aid]['role']!='adult' or actors[target]['role']!='adult' or world['positions'].get(target)!=location
            or obj.get('location')!=location or obj.get('visible') is not True
            or not ordinary_actor_visual_access(world,actors[aid],location)):
        return blocked('TITLE_PARTICULAR_ENCOUNTER_UNAVAILABLE')
    ordinary_object_state(world,obj);state=title_state(world,obj)
    if state is None:return blocked('TITLE_NO_QUALIFIED_CHARTER')
    c=state['charter'];owner=state['owner'];offer=state['offer'];t=world['clock']+1
    if op==OFFER:
        if offer or not _seller_authorized(c,owner,aid) or target not in c['buyers'] or target==owner:return blocked('TITLE_OFFER_NOT_AUTHORIZED')
        effect={'deadline':t+c['offer_ticks'],'buyer':target,'seller':owner,'price':c['price'],'owner_after':owner}
    else:
        if offer is None:return blocked('TITLE_NO_LIVE_OFFER')
        if op==WITHDRAW:
            if aid!=offer['actor'] or target!=offer['buyer']:return blocked('TITLE_WRONG_WITHDRAWER')
        elif aid!=offer['buyer'] or target!=offer['actor']:return blocked('TITLE_WRONG_BUYER')
        effect={'buyer':offer['buyer'],'seller':owner,'price':c['price'],'owner_after':aid if op==ACCEPT else owner}
        if op==ACCEPT:
            b=_cash_amount(world['accounts'][aid],'TITLE_INVALID_BUYER_CASH');s=_cash_amount(world['accounts'][owner],'TITLE_INVALID_SELLER_CASH');price=c['price']
            if b<price:return blocked('TITLE_PRICE_UNFUNDED')
            effect.update(buyer_cash_before=b,seller_cash_before=s,buyer_cash_after=_exact_material_delta(b,-price,'TITLE_PAYMENT_OVERDRAWN'),seller_cash_after=_exact_material_delta(s,price,'TITLE_PAYMENT_INVALID'))
    row=_row(world,obj,c,op,t,aid,target,location,state['last_ref'],owner,offer,**effect)
    if op==ACCEPT:
        world['accounts'][aid]=effect['buyer_cash_after'];world['accounts'][owner]=effect['seller_cash_after']
        obj['owner']=aid;obj['possessor']=aid
    obj.setdefault('ordinary_title_history',[]).append(row)
    world.setdefault('material_claims',[]).append({'kind':'ORDINARY_TITLE_ACT','clock':t,'object_ref':obj['id'],'title_act':copy(row),'grade':GRADE})
    return {'status':'PERFORMED','outcome':op+'_PERFORMED','receipt_ref':row['id']}


def projected_title_opportunities(actor,world,access):
    """Existing actor-access seam, not a claim about the person's own motives.

    Offers use role-scoped present material possibility. Acceptance/decline
    require actual addressed terms within current sensory access or an own
    previously received evidence path. No secret price/balance disclosure.
    """
    from .organism import eligible
    from .artifact_activity import _received_path
    aid=actor['id'];now=world['clock'];loc=access.location
    if actor['role']!='adult' or aid!=access.actor or now!=access.world_clock:return []
    visible={c.get('material_object_ref') for c in access.cues if c.get('kind')=='material_object_present'}-{None}
    present={c.get('source_actor') for c in access.cues if c.get('kind')=='coactor_present'}-{None,aid}
    rows=[]
    def emit(op,obj,target,basis,source=None,price=None):
        if target not in present or not eligible(actor['body'],op)[0]:return
        ref=stable_id('actor_title_opportunity',{'actor':aid,'clock':now,'object':obj['id'],'op':op,'target':target,'source':source})
        rows.append({'id':ref,'kind':'actor_object_title_opportunity','clock':now,'location':loc,'modality':'practical',
             'tags':['object_title_opportunity'],'operation':op,'material_object_ref':obj['id'],'practical_target_ref':target,
             'binding_status':basis,'qualified_own_source_cue_ref':source,
             **({'offered_price':price} if price is not None else {}),'not_actor_assent_or_knowledge':True,'grade':GRADE})
    for ref in sorted(visible):
        obj=world.get('material_objects',{}).get(ref)
        if obj is None or obj['location']!=loc:continue
        state=title_state(world,obj)
        if state is None:continue
        c=state['charter'];owner=state['owner'];offer=state['offer']
        if offer is None and _seller_authorized(c,owner,aid):
            for other in sorted(present & set(c['buyers']) - {owner}):emit(OFFER,obj,other,'PRESENT_AUTHORIZED_TITLE_OFFER_NOT_ASSENT')
        if offer and offer['actor']==aid:
            emit(WITHDRAW,obj,offer['buyer'],'OWN_ACTUAL_OFFER_MAY_BE_WITHDRAWN')
        if offer and offer['buyer']==aid:
            events=[e for e in world['public_history'] if e.get('ordinary_title_act_ref')==offer['id']]
            if len(events)!=1:continue
            source=events[0].get('title_offer_terms_cue_ref')
            actual=[x for x in world['cues'] if x.get('id')==source and x.get('kind')=='addressed_object_title_offer'
                and x.get('private_to')==aid and x.get('ordinary_title_act_ref')==offer['id'] and x.get('offered_price')==offer['price']
                and x.get('clock')==offer['clock'] and x.get('source_actor')==offer['actor'] and x.get('material_object_ref')==ref]
            if len(actual)!=1:continue
            current=any(x.get('id')==source and x.get('kind')=='addressed_object_title_offer' and x.get('offered_price')==offer['price'] for x in access.cues)
            if current or _received_path(actor,source):
                for op in (ACCEPT,DECLINE):emit(op,obj,offer['actor'],'OWN_RECEIVED_LIVE_TITLE_OFFER_NOT_ASSENT',source,offer['price'])
    return rows[:32]


def title_alternatives(constitution,access,operation):
    if operation not in OPERATIONS or constitution.actor!=access.actor:return []
    return [{'option_id':stable_id('title_practical_option',{'actor':constitution.actor,'opportunity':c['id']}),
        'actor':constitution.actor,'as_of_clock':constitution.clock,'operation':operation,'project_id':None,
        'grounds_status':'ACTOR_ACCESSIBLE_OBJECT_TITLE_COURSE','world_request':{'operation':operation,
        'addressed_party_ref':c['practical_target_ref'],'material_object_ref':c['material_object_ref']},
        'binding_status':c['binding_status'],'qualified_own_source_cue_ref':c['qualified_own_source_cue_ref'],
        **({'offered_price':c['offered_price']} if 'offered_price' in c else {}),
        'anticipated_difference':None,'not_actor_self_account':True,'not_world_outcome':True,'source_grade':GRADE}
        for c in access.cues if c.get('kind')=='actor_object_title_opportunity' and c.get('operation')==operation
        and c.get('clock')==access.world_clock and c.get('location')==access.location]
