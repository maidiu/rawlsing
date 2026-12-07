"""Opt-in objective spatial relations and dependent mobility.
Neither a route nor a care authority is an actor's intention or knowledge.
The existing world owns settlement; no autonomous movement or travel scheduler.
"""
from .types import stable_id, digest, copy
from .organism import ACTIONS

POLICY='SOURCEFREE_ORDINARY_ROUTE_NETWORK_R1'
CARE_POLICY='SOURCEFREE_DEPENDENT_MOBILITY_R1'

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
    for r in world.get('ordinary_mobility_history',[]):
        if r.get('dependent')==child and r.get('authority_digest')!=digest(c):raise ValueError('DEPENDENT_MOBILITY_AUTHORITY_CHANGED')
    return c

def record_crossing(world,participant,origin,destination,mode,edge,*,dependent=None,authority=None,delegation_ref=None):
    """Called only after actual world settlement; no historical interpolation."""
    n=_network(world)
    if n is None and dependent is None:return None
    if n is None or edge is None:raise ValueError('UNQUALIFIED_MOBILITY_CROSSING')
    row={'clock':world['clock']+1,'participant':participant,'origin':origin,'destination':destination,
         'mode':mode,'route_ref':edge['id'],'network_digest':digest(n),'dependent':dependent,
         'authority_digest':digest(authority) if authority is not None else None,
         **({'delegation_ref':delegation_ref} if delegation_ref else {}),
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
    ref=record_crossing(world,carrier,loc,destination,'DEPENDENT',edge,dependent=child,authority=c,delegation_ref=delegation['id'] if delegation else None)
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
