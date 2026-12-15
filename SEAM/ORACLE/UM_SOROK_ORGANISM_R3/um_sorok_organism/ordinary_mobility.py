"""Opt-in objective spatial relations and dependent mobility.
Neither a route nor a care authority is an actor's intention or knowledge.
The existing world owns settlement; no autonomous movement or travel scheduler.
"""
from .types import stable_id, digest, copy, GRADE
from .organism import ACTIONS
from .ordinary_route_interruptions import (interruption_sources, withheld_refs, effective_route_edges,
    fare_revision_sources, fare_terms_at)

POLICY='SOURCEFREE_ORDINARY_ROUTE_NETWORK_R1'
CARE_POLICY='SOURCEFREE_DEPENDENT_MOBILITY_R1'
SUPERVISION_POLICY='SOURCEFREE_ACTUAL_CARE_DEPARTURE_R1'

def _integer(x):return type(x) is int and x>=0

def _fare_terms(world,edge):
    """Optional fare for a fictional carrier's actual crossing, not for a human."""
    if edge is None or 'fare' not in edge:return None
    from .world import _cash_amount
    q=edge['fare']
    if (type(q) is not dict or set(q)!={'source_ref','provider','amount'}
            or type(q['source_ref']) is not str or not q['source_ref']
            or type(q['provider']) is not str or q['provider'] not in world.get('institutions',{})
            or q['provider'] not in world.get('accounts',{}) or 'HUMAN' in edge['modes']):
        raise ValueError('MOBILITY_FARE_UNQUALIFIED_SOURCE')
    amount=_cash_amount(q['amount'],'MOBILITY_INVALID_FARE')
    if amount<=0:raise ValueError('MOBILITY_FARE_NOT_POSITIVE')
    return {'source_ref':q['source_ref'],'provider':q['provider'],'amount':amount}


def route_fare_plan(world,participant,edge):
    """Read actual means without charging or declaring actor knowledge.

    None means an objective affordability refusal. An absent price policy
    remains the incumbent no-fare route, never a fabricated subsidy.
    """
    q=fare_terms_at(world,edge,world['clock'])
    if q is None:return {}
    from .world import _cash_amount,_exact_material_delta
    accounts=world['accounts'];provider=q['provider'];amount=q['amount']
    if participant not in accounts or participant==provider:return None
    payer_before=_cash_amount(accounts[participant],'MOBILITY_PAYER_CASH')
    provider_before=_cash_amount(accounts[provider],'MOBILITY_PROVIDER_CASH')
    if payer_before<amount:return None
    return {'source_ref':q['source_ref'],'payer':participant,'provider':provider,
        'amount':amount,'payer_before':payer_before,'provider_before':provider_before,
        'payer_after':_exact_material_delta(payer_before,-amount,'MOBILITY_PAYER_DEBIT'),
        'provider_after':_exact_material_delta(provider_before,amount,'MOBILITY_PROVIDER_CREDIT')}


def _fare_claim(row):
    return {'kind':'TRANSPORT_FARE','clock':row['clock']-1,'crossing_ref':row['id'],
        'route_ref':row['route_ref'],'mode':row['mode'],
        'settlement':copy(row['fare_settlement']),
        'not_personal_knowledge_or_ownership_or_child_assent':True,'grade':GRADE}


def _validate_fare_receipt(world,edge,row):
    q=fare_terms_at(world,edge,row['clock']-1);f=row.get('fare_settlement')
    if q is None:
        if 'fare_settlement' in row:raise ValueError('MOBILITY_FARE_WITHOUT_SOURCE')
        return None
    from .world import _cash_amount,_exact_material_delta
    if (type(f) is not dict or set(f)!={'source_ref','payer','provider','amount','payer_before','provider_before','payer_after','provider_after'}
            or f['source_ref']!=q['source_ref'] or f['provider']!=q['provider']
            or f['payer']!=row['participant'] or f['payer']==f['provider']
            or _cash_amount(f['amount'],'MOBILITY_FARE_RECEIPT_AMOUNT')!=q['amount']):
        raise ValueError('MOBILITY_FARE_RECEIPT_DIVERGENCE')
    p=_cash_amount(f['payer_before'],'MOBILITY_FARE_PRIOR_PAYER')
    v=_cash_amount(f['provider_before'],'MOBILITY_FARE_PRIOR_PROVIDER')
    if (p<q['amount']
            or _cash_amount(f['payer_after'],'MOBILITY_FARE_AFTER_PAYER')!=_exact_material_delta(p,-q['amount'],'MOBILITY_FARE_DEBIT')
            or _cash_amount(f['provider_after'],'MOBILITY_FARE_AFTER_PROVIDER')!=_exact_material_delta(v,q['amount'],'MOBILITY_FARE_CREDIT')):
        raise ValueError('MOBILITY_FARE_RECEIPT_DIVERGENCE')
    return _fare_claim(row)


def _network(world):
    n=world.get('ordinary_route_network')
    if n is None:
        if (world.get('ordinary_mobility_history') or world.get('ordinary_route_interruptions') or world.get('ordinary_carrier_route_openings') or world.get('ordinary_carrier_fare_revisions') or any(q.get('kind')=='TRANSPORT_FARE' for q in world.get('material_claims',[]))):
            raise ValueError('MOBILITY_NETWORK_REMOVED')
        return None
    if (type(n) is not dict or n.get('policy')!=POLICY or not isinstance(n.get('source_ref'),str)
            or not n['source_ref'] or type(n.get('edges')) is not list):raise ValueError('INVALID_ROUTE_NETWORK')
    ids=set()
    for e in n['edges']:
        if (type(e) is not dict or type(e.get('id')) is not str or not e['id'] or e['id'] in ids
            or e.get('origin') not in world['sites'] or e.get('destination') not in world['sites']
            or e['origin']==e['destination'] or not _integer(e.get('first_clock'))
            or not _integer(e.get('last_clock')) or e['last_clock']<e['first_clock']
            or type(e.get('modes')) is not list or not e['modes'] or len(set(e['modes']))!=len(e['modes'])
            or any(m not in ('ACTOR','HUMAN','DEPENDENT','OBJECT') for m in e['modes'])):
            raise ValueError('INVALID_ROUTE_EDGE')
        ids.add(e['id']);_fare_terms(world,e)
    effective_edges=effective_route_edges(world,n)
    interruptions=interruption_sources(world,n)
    fare_revision_sources(world,n)
    seen=set();expected_fares=[]
    for r in world.get('ordinary_mobility_history',[]):
        if r.get('network_digest')!=digest(n):raise ValueError('MOBILITY_NETWORK_CHANGED')
        key=r.get('id');basis={k:v for k,v in r.items() if k!='id'}
        edges=[e for e in effective_edges if e['id']==r.get('route_ref') and e['origin']==r.get('origin')
            and e['destination']==r.get('destination') and r.get('mode') in e['modes']
            and type(r.get('clock')) is int and e['first_clock']<=r['clock']-1<=e['last_clock']]
        if key in seen or key!=stable_id('ordinary_mobility',basis) or len(edges)!=1:
            raise ValueError('INVALID_MOBILITY_HISTORY')
        if withheld_refs(interruptions,edges[0]['id'],r['clock']-1):
            raise ValueError('MOBILITY_CROSSING_DURING_ROUTE_INTERRUPTION')
        seen.add(key)
        fare_claim=_validate_fare_receipt(world,edges[0],r)
        if fare_claim is not None:expected_fares.append(fare_claim)
        if r.get('dependent') is not None:
            c=world.get('dependent_mobility_authorities',{}).get(r['dependent'])
            if c is None or r.get('authority_digest')!=digest(c):raise ValueError('DEPENDENT_MOBILITY_AUTHORITY_CHANGED')
            if r.get('participant') not in c['caregivers']:
                from .dependent_care import delegated_crossing_valid
                if not delegated_crossing_valid(world,r['participant'],r['dependent'],r['clock']-1,r['destination'],r.get('delegation_ref')):
                    raise ValueError('DEPENDENT_MOBILITY_DELEGATION_CHANGED')
        if 'care_release' in r:_validate_care_release(world,r)
    claims=[q for q in world.get('material_claims',[]) if q.get('kind')=='TRANSPORT_FARE']
    if claims!=expected_fares:raise ValueError('MOBILITY_FARE_CLAIM_DIVERGENCE')
    return n

def route_available(world,origin,destination,mode,clock=None):
    from .institutional_lifecycle import entry_allowed
    if origin!=destination and not entry_allowed(world,destination,clock):return False,None
    n=_network(world)
    if n is None:return True,None
    if origin==destination:return True,None
    clock=world['clock'] if clock is None else clock
    rows=[e for e in effective_route_edges(world,n) if e['origin']==origin and e['destination']==destination
        and e['first_clock']<=clock<=e['last_clock'] and mode in e['modes']]
    if len(rows)>1:raise ValueError('AMBIGUOUS_ACTIVE_ROUTE')
    if rows and withheld_refs(interruption_sources(world,n),rows[0]['id'],clock):
        return False,None
    return bool(rows),rows[0] if rows else None

def _authority(world,child):
    rows=world.get('dependent_mobility_authorities',{})
    if type(rows) is not dict:raise ValueError('INVALID_DEPENDENT_MOBILITY_AUTHORITIES')
    c=rows.get(child)
    if c is None:return None
    if (type(c) is not dict or c.get('policy')!=CARE_POLICY or type(c.get('id')) is not str
        or not c['id'] or type(c.get('source_ref')) is not str or not c['source_ref']
        or type(c.get('caregivers')) is not list or not c['caregivers']
        or any(type(a) is not str or not a or a==child for a in c['caregivers'])
        or len(set(c['caregivers']))!=len(c['caregivers']) or not _integer(c.get('max_age_days'))
        or not _integer(c.get('first_clock')) or not _integer(c.get('last_clock'))
        or c['first_clock']>c['last_clock']):raise ValueError('INVALID_DEPENDENT_MOBILITY_AUTHORITY')
    if 'supervised_departure' in c:
        q=c['supervised_departure']
        if (world.get('ordinary_route_network') is None or type(q) is not dict or set(q)!={'policy','max_care_age_beats'} or q['policy']!=SUPERVISION_POLICY
                or type(q['max_care_age_beats']) is not int or not 1<=q['max_care_age_beats']<=30):
            raise ValueError('INVALID_SUPERVISED_DEPARTURE_POLICY')
    for r in world.get('ordinary_mobility_history',[]):
        if r.get('dependent')==child and r.get('authority_digest')!=digest(c):raise ValueError('DEPENDENT_MOBILITY_AUTHORITY_CHANGED')
    return c

def _continuous_authority_intervals(world,grant):
    """A renewed permission does not erase actual earlier material care.

    Only exact accepted predecessor succession can bridge authority identities;
    a fresh grant after explicit ending or expiration cannot inherit the bridge.
    """
    if grant is None:return {None:(0,world['clock']+1)}
    from .dependent_care import history
    _,_,grants,_,ended=history(world);out={};g=grant
    while g is not None:
        ref=g['id']
        if ref in out or grants.get(ref)!=g:raise ValueError('CARE_RELEASE_INVALID_AUTHORITY_CHAIN')
        out[ref]=(g['clock'],min(g['end_clock'],ended.get(ref,g['end_clock'])))
        predecessor=g.get('renews_grant_ref')
        if predecessor is None:break
        prior=grants.get(predecessor)
        if (prior is None or ended.get(predecessor)!=g['clock'] or prior['end_clock']!=g['renewal_previous_end']
                or not prior['clock']<g['clock']<=prior['end_clock']
                or any(prior[k]!=g[k] for k in ('provider','child','guardian','program'))):
            raise ValueError('CARE_RELEASE_DISCONTINUOUS_AUTHORITY_CHAIN')
        g=prior
    return out


def _recent_actual_care(world,child,provider,site,at,policy,grant):
    """Direct actual care only; grant, mere presence, promise and aggregate are not care."""
    intervals=_continuous_authority_intervals(world,grant)
    lower=max(at-policy['max_care_age_beats'],min(start for start,end in intervals.values()))
    for move in world.get('ordinary_mobility_history',[]):
        if move['clock']<=at and (move['participant'] in (provider,child) or move.get('dependent')==child):
            lower=max(lower,move['clock'])
    for row in sorted(world.get('social_reproductive_labor',[]),key=lambda x:x['clock'],reverse=True):
        t=row['clock'];interval=intervals.get(row.get('managed_dependent_care_grant_ref'))
        if interval is None or not interval[0]<=t-1<interval[1]:continue
        if (not lower<t<=at or row.get('giver')!=provider or row.get('recipient')!=child or row.get('site')!=site
                or row.get('settlement_kind')!='DIRECT_CARE'
                or row.get('id')!=stable_id('care_work',{'giver':provider,'recipient':child,'clock':t,'location':site})):continue
        matches=[e for e in world.get('public_history',[]) if e.get('clock')==t and e.get('actor')==provider
            and e.get('action')=='CARE' and e.get('target')==child and e.get('status')=='PERFORMED'
            and e.get('social_reproductive_labor_ref')==row['id']]
        if len(matches)==1:return row['id']
    return None


def _position_before(world,actor,clock):
    """Read a historical position by undoing actual network crossings."""
    loc=world['positions'].get(actor)
    for move in reversed(world.get('ordinary_mobility_history',[])):
        if move['clock']>clock and (move['participant']==actor or move.get('dependent')==actor):
            if loc!=move['destination']:raise ValueError('CARE_RELEASE_MOBILITY_DIVERGENCE')
            loc=move['origin']
    return loc


def _validate_care_release(world,crossing):
    from .dependent_care import active_grant,programs
    rows=crossing['care_release'];at=crossing['clock']-1;origin=crossing['origin'];departing=crossing['participant']
    if type(rows) is not list or not rows:raise ValueError('CARE_RELEASE_INVALID_HISTORY')
    seen=set()
    for row in rows:
        if type(row) is not dict or set(row)!={'dependent','remaining_caregiver','care_ref','grant_ref','authority_digest'}:
            raise ValueError('CARE_RELEASE_INVALID_HISTORY')
        child=row['dependent'];provider=row['remaining_caregiver'];c=_authority(world,child)
        if (c is None or c.get('supervised_departure') is None or row['authority_digest']!=digest(c)
                or child in seen or child==crossing.get('dependent') or provider==departing
                or any(_position_before(world,a,at)!=origin for a in (departing,provider,child))
                or not c['first_clock']<=at< c['last_clock']):raise ValueError('CARE_RELEASE_SCOPE_DIVERGENCE')
        seen.add(child)
        if departing not in c['caregivers'] and active_grant(world,departing,child,at) is None:raise ValueError('CARE_RELEASE_DEPARTING_AUTHORITY_DIVERGENCE')
        grant=None if provider in c['caregivers'] else active_grant(world,provider,child,at+1)
        if provider not in c['caregivers'] and (grant is None or origin not in [programs(world)[grant['program']]['site'],*programs(world)[grant['program']]['permitted_destinations']]):raise ValueError('CARE_RELEASE_REMAINING_AUTHORITY_DIVERGENCE')
        if (type(row['care_ref']) is not str or row['grant_ref']!=(grant['id'] if grant else None)
                or row['care_ref']!=_recent_actual_care(world,child,provider,origin,at,c['supervised_departure'],grant)):raise ValueError('CARE_RELEASE_ACTUAL_CARE_DIVERGENCE')


def departure_release(world,actors,actor,destination,*,carried_child=None):
    """Opt-in local mobility condition. Refusal to care remains possible.

    A departing presently authorized caregiver needs another present adult's
    recent actual care and continuing authority for each left dependent.
    This is not a guarantee of future supervision or a universal moral rule.
    """
    now=world['clock'];origin=world['positions'].get(actor);out=[]
    if origin==destination:return out
    from .dependent_care import active_grant,programs
    from .organism import eligible
    for child in sorted(world.get('dependent_mobility_authorities',{})):
        c=_authority(world,child);policy=c.get('supervised_departure');dependent=actors.get(child)
        if (policy is None or child==carried_child or dependent is None or dependent.get('role')!='child'
                or world['positions'].get(child)!=origin or not c['first_clock']<=now<=c['last_clock']
                or dependent['age_days']>c['max_age_days'] or dependent['body']['motor']>=ACTIONS['MOVE']['motor']):continue
        own=active_grant(world,actor,child) if actor not in c['caregivers'] else None
        if actor not in c['caregivers'] and own is None:continue
        options=[]
        for provider,p in sorted(actors.items()):
            if provider==actor or p.get('role')!='adult' or world['positions'].get(provider)!=origin or not eligible(p['body'],'CARE')[0]:continue
            grant=None if provider in c['caregivers'] else active_grant(world,provider,child,now+1)
            if provider not in c['caregivers'] and (grant is None or origin not in [programs(world)[grant['program']]['site'],*programs(world)[grant['program']]['permitted_destinations']]):continue
            if now+1>c['last_clock']:continue
            care=_recent_actual_care(world,child,provider,origin,now,policy,grant)
            if care:options.append({'dependent':child,'remaining_caregiver':provider,'care_ref':care,
                'grant_ref':grant['id'] if grant else None,'authority_digest':digest(c)})
        if not options:return None
        out.append(options[0])
    return out


def record_crossing(world,participant,origin,destination,mode,edge,*,dependent=None,authority=None,delegation_ref=None,care_release=None):
    """Called only after actual world settlement; no historical interpolation."""
    n=_network(world)
    if n is None and dependent is None:return None
    if n is None or edge is None:raise ValueError('UNQUALIFIED_MOBILITY_CROSSING')
    if (edge not in effective_route_edges(world,n) or edge['origin']!=origin or edge['destination']!=destination
            or mode not in edge['modes'] or not edge['first_clock']<=world['clock']<=edge['last_clock']):
        raise ValueError('UNQUALIFIED_MOBILITY_CROSSING')
    if withheld_refs(interruption_sources(world,n),edge['id'],world['clock']):
        raise ValueError('MOBILITY_ROUTE_INTERRUPTED')
    fare=route_fare_plan(world,participant,edge)
    if fare is None:raise ValueError('MOBILITY_FARE_UNAFFORDABLE')
    row={'clock':world['clock']+1,'participant':participant,'origin':origin,'destination':destination,
         'mode':mode,'route_ref':edge['id'],'network_digest':digest(n),'dependent':dependent,
         'authority_digest':digest(authority) if authority is not None else None,
         **({'delegation_ref':delegation_ref} if delegation_ref else {}),
         **({'care_release':copy(care_release)} if care_release else {}),
         **({'fare_settlement':copy(fare)} if fare else {}),
         'not_recipient_consent_or_private_meaning':True,'not_unobserved_microhistory':True}
    row['id']=stable_id('ordinary_mobility',row)
    hist=world.setdefault('ordinary_mobility_history',[])
    if any(r.get('id')==row['id'] for r in hist):raise ValueError('DUPLICATE_MOBILITY_CROSSING')
    if fare:
        # The fare is settled by this one existing actual crossing writer.
        # No transfer for a refused, imagined, offered or merely feasible trip.
        world['accounts'][fare['payer']]=fare['payer_after']
        world['accounts'][fare['provider']]=fare['provider_after']
        world.setdefault('material_claims',[]).append(_fare_claim(row))
    hist.append(row);return row['id']

def _dependent_mobility_opening(world,actors,carrier,child,destination):
    """The existing independent transport conditions, without a relocation."""
    if type(child) is not str or type(destination) is not str:return None,'DEPENDENT_MOBILITY_UNAVAILABLE'
    loc=world['positions'][carrier]; c=_authority(world,child)
    a=actors.get(child); g=actors[carrier];clock=world['clock']
    delegation=None
    if c is not None and carrier not in c['caregivers']:
        from .dependent_care import active_grant,programs
        delegation=active_grant(world,carrier,child,clock)
        if delegation and destination not in programs(world)[delegation['program']]['permitted_destinations']:delegation=None
    if (c is None or a is None or a.get('role')!='child' or g.get('role')!='adult'
        or (carrier not in c['caregivers'] and delegation is None) or not c['first_clock']<=clock<=c['last_clock']
        or a['age_days']>c['max_age_days'] or a['body']['motor']>=ACTIONS['MOVE']['motor']
        or world['positions'].get(child)!=loc or destination==loc
        or destination not in world['sites'] or _network(world) is None):return None,'DEPENDENT_MOBILITY_UNAVAILABLE'
    from .residential_tenure import residence_entry_allowed
    if any(not residence_entry_allowed(world,who,destination) for who in (carrier,child)):
        return None,'DEPENDENT_RESIDENTIAL_ENTRY_DENIED'
    site=world['sites'][destination];admitted=site.get('admitted',[])
    if site.get('access')!='public' and (type(admitted) is not list or any(type(v) is not str for v in admitted)
            or not {carrier,child}.issubset(admitted)):return None,'DEPENDENT_DESTINATION_ACCESS_DENIED'
    from .material_conjunction import evaluate_material_conjunction
    if any(evaluate_material_conjunction(world,who,loc,'MOVE')['decision'] in ('BLOCKED','UNRESOLVED')
           for who in (carrier,child)):return None,'DEPENDENT_MOVEMENT_STRUCTURALLY_RESTRICTED'
    allowed,edge=route_available(world,loc,destination,'DEPENDENT')
    if not allowed:return None,'OBJECTIVE_ROUTE_UNAVAILABLE'
    release=departure_release(world,actors,carrier,destination,carried_child=child)
    if release is None:return None,'DEPENDENT_ACTUAL_CARE_HANDOFF_UNAVAILABLE'
    if route_fare_plan(world,carrier,edge) is None:return None,'MOBILITY_FARE_UNAFFORDABLE'
    return {'origin':loc,'edge':edge,'authority':c,'delegation_ref':delegation['id'] if delegation else None,
            'care_release':release},'QUALIFIED_DEPENDENT_MOBILITY_OPENING'


def settle_dependent_mobility(world,actors,carrier,child,destination):
    opening,outcome=_dependent_mobility_opening(world,actors,carrier,child,destination)
    if opening is None:return None,outcome
    ref=record_crossing(world,carrier,opening['origin'],destination,'DEPENDENT',opening['edge'],
        dependent=child,authority=opening['authority'],delegation_ref=opening['delegation_ref'],
        care_release=opening['care_release'])
    for who in (carrier,child):world['positions'][who]=destination;actors[who]['location']=destination
    return ref,'DEPENDENT_BODILY_RELOCATION_NOT_CHILD_AUTHORED_ACTION'


def feasible_dependent_transport(world,actors,origin,carrier,child,destination):
    """An actual present transport opening, not an actor's assent or future move."""
    from .organism import eligible
    from .material_conjunction import evaluate_material_conjunction
    a=actors.get(carrier);b=actors.get(child)
    if (a is None or b is None or a.get('id')!=carrier or b.get('id')!=child
            or carrier==child or any(q.get('location')!=origin or world['positions'].get(q['id'])!=origin
                                     for q in (a,b))
            or not eligible(a['body'],'CARRY_CHILD')[0]):return None
    gate=evaluate_material_conjunction(world,carrier,origin,'CARRY_CHILD',
                                       object_ref=destination,recipient_ref=child)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):return None
    opening,_=_dependent_mobility_opening(world,actors,carrier,child,destination)
    if opening is None:return None
    basis={'carrier_ref':carrier,'child_ref':child,'origin':origin,'destination':destination,
           'opening_clock':world['clock'],'route_ref':opening['edge']['id'],
           'route_digest':digest(opening['edge']),'authority_digest':digest(opening['authority']),
           'delegation_ref':opening['delegation_ref'],'actual_departure_care_release':copy(opening['care_release']),
           'structural_gate_decision':gate['decision'],'structural_gate_readset':copy(gate['readset']),
           'not_relocation_or_future_eligibility_or_child_assent_or_actor_motive':True,'grade':GRADE}
    return {**basis,'id':stable_id('feasible_dependent_transport',basis)}


def actual_dependent_transport(world,crossing_ref):
    """Exact actual relocation and independently performed CARRY_CHILD.
    
    The child does not acquire a personal MOVE or consent by being carried.
    No current location or received sensory history is inferred.
    """
    n=_network(world)
    if n is None:return None
    rows=[q for q in world.get('ordinary_mobility_history',[]) if q['id']==crossing_ref and q['mode']=='DEPENDENT']
    if not rows:return None
    if len(rows)!=1:raise ValueError('DEPENDENT_TRANSPORT_AMBIGUOUS')
    row=rows[0];t=row['clock'];child=row['dependent'];carrier=row['participant']
    if type(t) is not int or not 1<=t<=world['clock'] or not child or child==carrier:
        raise ValueError('DEPENDENT_TRANSPORT_INVALID_ACTUAL_SCOPE')
    actual=[e for e in world.get('public_history',[]) if e.get('actor')==carrier
        and e.get('action')=='CARRY_CHILD' and e.get('target')==child and e.get('object_ref')==row['destination']
        and e.get('clock')==t and e.get('status')=='PERFORMED']
    if len(actual)!=1:raise ValueError('DEPENDENT_TRANSPORT_ACTUAL_OCCURRENCE_DIVERGENCE')
    event=actual[0]
    signs=[q for q in world.get('cues',[]) if q['id']==event.get('primary_occurrence_cue_ref')]
    if (len(signs)!=1 or signs[0].get('kind')!='performed_carry_child'
            or signs[0].get('source_actor')!=carrier or signs[0].get('actor_accessible_target_ref')!=child
            or signs[0].get('location')!=row['destination'] or signs[0].get('clock')!=t):
        raise ValueError('DEPENDENT_TRANSPORT_SIGN_SOURCE_DIVERGENCE')
    basis={'crossing_ref':crossing_ref,'crossing_digest':digest(row),'clock':t,'child_ref':child,
           'carrier_ref':carrier,'origin':row['origin'],'destination':row['destination'],
           'actual_occurrence_digest':digest(event),'actual_outward_sign_ref':signs[0]['id'],
           'actual_outward_sign_digest':digest(signs[0]),
           'not_child_authored_movement_or_assent_or_personal_reception':True,'grade':GRADE}
    return {**basis,'id':stable_id('actual_dependent_transport',basis)}


def read_lived_dependent_transport(ledger,crossing_ref,*,world_id='w1'):
    """Read the carried child's own committed receipt, not the carrier's act.
    
    Existing mixed-resolution history does not classify all bodily effects.
    A participated own receipt with no attempted operation and an exact
    visible sign can qualify reception; material relocation alone cannot.
    """
    from .ordinary_life import read_actor_lived_course
    version,world=ledger.world(world_id)
    actual=actual_dependent_transport(world,crossing_ref)
    if actual is None:return None
    t=actual['clock'];child=actual['child_ref']
    course=read_actor_lived_course(ledger,child,t-1,t,world_id=world_id)
    if ledger.world(world_id)[0]!=version:raise ValueError('DEPENDENT_TRANSPORT_READ_CUT_CHANGED')
    rows=[q for q in course['timeline'] if q['kind']=='OWN_DETAILED_RECEIPT'
          and q['end_clock']==t and q['start_clock']==t-1 and q['participated']
          and q['location']==actual['destination'] and q['own_attempted_operation'] is None
          and q['own_status']=='OBSERVED']
    if len(rows)>1:raise ValueError('DEPENDENT_TRANSPORT_OWN_RECEIPT_AMBIGUOUS')
    row=rows[0] if rows else None
    signs=[q for q in row['received_sign_sources'] if q['ref']==actual['actual_outward_sign_ref']
           and q['kind']=='performed_carry_child' and q['source_actor']==actual['carrier_ref']
           and q['modality']=='visual'] if row is not None else []
    basis={'actor':child,'actual_material_crossing_analyst_only':actual,'ledger_cut':course['ledger_cut'],
           'own_participated_receipt_ref':row['id'] if row else None,
           'own_experience_ref':row['experience_ref'] if row else None,
           'qualified_received_transport_signs':signs,
           'personal_source_status':('QUALIFIED_OWN_VISIBLE_TRANSPORT_SIGN' if signs else
                'NO_QUALIFIED_TRANSPORT_SIGN_NOT_NO_EXPERIENCE'),
           'not_child_authored_move_or_known_origin_or_destination_or_carrier_motive':True,'grade':GRADE}
    return {**basis,'id':stable_id('lived_dependent_transport',basis)}


def dependent_carry_alternatives(world,actors,actor,access,destinations,care):
    """An existing situated care course can acquire a travel alternative.
    Do not offer the entire route network or infer an actor's private intent.
    The caller has already obtained personally experienced destinations and
    presently accessible co-presence. Authority is not a child-authored act.
    """
    if actor['role']!='adult' or _network(world) is None:return []
    present={c.get('source_actor') for c in access.cues if c.get('kind')=='coactor_present'}
    out=[]
    for base in care.get('practical_alternatives',[]):
        child=base.get('world_request',{}).get('addressed_party_ref');a=actors.get(child)
        project=next((p for p in actor.get('projects',[]) if p['id']==base.get('project_id')),None)
        if project is None or 'CARRY_CHILD' not in project.get('means',[]):continue
        if (child not in present or a is None or a.get('role')!='child' or base.get('project_id') is None
            or a['body']['motor']>=ACTIONS['MOVE']['motor']):continue
        authority=_authority(world,child)
        if (authority is None or a['age_days']>authority['max_age_days']
            or not authority['first_clock']<=world['clock']<=authority['last_clock']):continue
        for d in destinations:
            site=d['site']
            if not route_available(world,access.location,site,'DEPENDENT')[0]:continue
            if actor['id'] not in authority['caregivers']:
                from .dependent_care import active_grant,delegated_crossing_valid
                grant=active_grant(world,actor['id'],child)
                if grant is None or not delegated_crossing_valid(world,actor['id'],child,world['clock'],site,grant['id']):continue
            row=copy(base);row.update(operation='CARRY_CHILD',
                grounds_status='PERSONALLY_SITUATED_DEPENDENT_CARE_TRAVEL',
                binding_status='PRESENT_CHILD_PAST_SITE_NOT_CHILD_ASSENT',
                familiar_destination_basis=copy(d),anticipated_difference=None,
                option_id=stable_id('dependent_care_travel',{'base':base['option_id'],'site':d,'clock':world['clock']}),
                world_request={'operation':'CARRY_CHILD','addressed_party_ref':child,'material_object_ref':site})
            out.append(row)
    return out[:24]
