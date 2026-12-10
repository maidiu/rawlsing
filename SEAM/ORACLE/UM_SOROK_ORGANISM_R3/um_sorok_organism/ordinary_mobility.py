"""Opt-in objective spatial relations and dependent mobility.
Neither a route nor a care authority is an actor's intention or knowledge.
The existing world owns settlement; no autonomous movement or travel scheduler.
"""
from .types import stable_id, digest, copy
from .organism import ACTIONS

POLICY='SOURCEFREE_ORDINARY_ROUTE_NETWORK_R1'
CARE_POLICY='SOURCEFREE_DEPENDENT_MOBILITY_R1'
SUPERVISION_POLICY='SOURCEFREE_ACTUAL_CARE_DEPARTURE_R1'

def _integer(x):return type(x) is int and x>=0

def _network(world):
    n=world.get('ordinary_route_network')
    if n is None:
        if world.get('ordinary_mobility_history'):raise ValueError('MOBILITY_NETWORK_REMOVED')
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
        ids.add(e['id'])
    seen=set()
    for r in world.get('ordinary_mobility_history',[]):
        if r.get('network_digest')!=digest(n):raise ValueError('MOBILITY_NETWORK_CHANGED')
        key=r.get('id');basis={k:v for k,v in r.items() if k!='id'}
        edges=[e for e in n['edges'] if e['id']==r.get('route_ref') and e['origin']==r.get('origin')
            and e['destination']==r.get('destination') and r.get('mode') in e['modes']
            and type(r.get('clock')) is int and e['first_clock']<=r['clock']-1<=e['last_clock']]
        if key in seen or key!=stable_id('ordinary_mobility',basis) or len(edges)!=1:
            raise ValueError('INVALID_MOBILITY_HISTORY')
        seen.add(key)
        if r.get('dependent') is not None:
            c=world.get('dependent_mobility_authorities',{}).get(r['dependent'])
            if c is None or r.get('authority_digest')!=digest(c):raise ValueError('DEPENDENT_MOBILITY_AUTHORITY_CHANGED')
            if r.get('participant') not in c['caregivers']:
                from .dependent_care import delegated_crossing_valid
                if not delegated_crossing_valid(world,r['participant'],r['dependent'],r['clock']-1,r['destination'],r.get('delegation_ref')):
                    raise ValueError('DEPENDENT_MOBILITY_DELEGATION_CHANGED')
        if 'care_release' in r:_validate_care_release(world,r)
    return n

def route_available(world,origin,destination,mode,clock=None):
    from .institutional_lifecycle import entry_allowed
    if origin!=destination and not entry_allowed(world,destination,clock):return False,None
    n=_network(world)
    if n is None:return True,None
    if origin==destination:return True,None
    clock=world['clock'] if clock is None else clock
    rows=[e for e in n['edges'] if e['origin']==origin and e['destination']==destination
        and e['first_clock']<=clock<=e['last_clock'] and mode in e['modes']]
    if len(rows)>1:raise ValueError('AMBIGUOUS_ACTIVE_ROUTE')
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
    row={'clock':world['clock']+1,'participant':participant,'origin':origin,'destination':destination,
         'mode':mode,'route_ref':edge['id'],'network_digest':digest(n),'dependent':dependent,
         'authority_digest':digest(authority) if authority is not None else None,
         **({'delegation_ref':delegation_ref} if delegation_ref else {}),
         **({'care_release':copy(care_release)} if care_release else {}),
         'not_recipient_consent_or_private_meaning':True,'not_unobserved_microhistory':True}
    row['id']=stable_id('ordinary_mobility',row)
    hist=world.setdefault('ordinary_mobility_history',[])
    if any(r.get('id')==row['id'] for r in hist):raise ValueError('DUPLICATE_MOBILITY_CROSSING')
    hist.append(row);return row['id']

def settle_dependent_mobility(world,actors,carrier,child,destination):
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
    ref=record_crossing(world,carrier,loc,destination,'DEPENDENT',edge,dependent=child,authority=c,delegation_ref=delegation['id'] if delegation else None,care_release=release)
    for who in (carrier,child):world['positions'][who]=destination;actors[who]['location']=destination
    return ref,'DEPENDENT_BODILY_RELOCATION_NOT_CHILD_AUTHORED_ACTION'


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
