"""Prospective, sourcefree interruption of an existing paid carrier route.

The fixed base network and historical fare receipts are conserved. This is
objective availability, never an actor's awareness, a movement, or a fare.
"""
from .types import stable_id, digest, copy, GRADE

POLICY = 'SOURCEFREE_CARRIER_ROUTE_INTERRUPTION_R1'
_FIELDS = {'policy','source_ref','at_world_clock','route_ref','provider',
           'first_withheld','last_withheld'}


def _row(world, network, spec):
    if type(spec) is not dict or set(spec) != _FIELDS or spec['policy'] != POLICY:
        raise ValueError('ROUTE_INTERRUPTION_INVALID_SPEC')
    if any(type(spec[k]) is not str or not spec[k] for k in
           ('source_ref','route_ref','provider')):
        raise ValueError('ROUTE_INTERRUPTION_INVALID_SOURCE')
    if any(type(spec[k]) is not int for k in
           ('at_world_clock','first_withheld','last_withheld')):
        raise ValueError('ROUTE_INTERRUPTION_INVALID_CLOCK')
    posted, start, end = (spec[k] for k in
                          ('at_world_clock','first_withheld','last_withheld'))
    if not 0 <= posted <= world['clock'] or not posted <= start <= end:
        raise ValueError('ROUTE_INTERRUPTION_RETROACTIVE_OR_INVALID_INTERVAL')
    matches = [e for e in effective_route_edges(world,network) if e['id'] == spec['route_ref']]
    if any(r['spec']['edge']['id'] == spec['route_ref'] and r['spec']['at_world_clock'] > posted
           for r in opening_sources(world,network)):
        raise ValueError('ROUTE_INTERRUPTION_PRECEDES_OPENING')
    if len(matches) != 1:
        raise ValueError('ROUTE_INTERRUPTION_UNKNOWN_ROUTE')
    edge = matches[0]
    fare = edge.get('fare')
    if (type(fare) is not dict or fare.get('provider') != spec['provider']
            or spec['provider'] not in world.get('institutions',{})
            or spec['provider'] not in world.get('accounts',{})
            or 'HUMAN' in edge['modes']):
        raise ValueError('ROUTE_INTERRUPTION_UNQUALIFIED_CARRIER')
    if not edge['first_clock'] <= start <= end <= edge['last_clock']:
        raise ValueError('ROUTE_INTERRUPTION_OUTSIDE_ROUTE_TERMS')
    basis = {'spec':copy(spec),'spec_digest':digest(spec),
             'network_digest':digest(network),'route_digest':digest(edge),
             'not_actor_awareness_or_consent_or_crossing_or_fare':True,
             'grade':GRADE}
    return {**basis,'id':stable_id('ordinary_route_interruption',basis)}


def interruption_sources(world, network):
    """Reconstruct source identity; no retroactive update of base network."""
    rows = world.get('ordinary_route_interruptions',[])
    if type(rows) is not list:
        raise ValueError('ROUTE_INTERRUPTION_INVALID_HISTORY')
    if rows and network is None:
        raise ValueError('ROUTE_INTERRUPTION_NETWORK_REMOVED')
    sources = {}
    last_posted = -1
    for row in rows:
        if type(row) is not dict or 'spec' not in row:
            raise ValueError('ROUTE_INTERRUPTION_INVALID_HISTORY')
        spec = row['spec']
        expected = _row(world,network,spec)
        if (row != expected or spec['source_ref'] in sources
                or spec['at_world_clock'] < last_posted):
            raise ValueError('ROUTE_INTERRUPTION_SOURCE_DIVERGENCE')
        sources[spec['source_ref']] = row
        last_posted = spec['at_world_clock']
    return tuple(sources.values())


def withheld_refs(sources, route_ref, clock):
    """The clock is departure time, not arrival or posting time."""
    return tuple(r['id'] for r in sources if
        r['spec']['route_ref'] == route_ref
        and r['spec']['first_withheld'] <= clock <= r['spec']['last_withheld'])


def post_sourcefree_route_interruption(world, spec):
    """Existing world owner only. Admission is not an actor event or charge.

    Repeat of an exact source is idempotent. Different content at that source
    is rejected. A later independently issued interval is additive.
    """
    from .ordinary_mobility import _network
    network = _network(world)
    if network is None:
        raise ValueError('ROUTE_INTERRUPTION_NETWORK_MISSING')
    row = _row(world,network,spec)
    existing = interruption_sources(world,network)
    prior = [r for r in existing if r['spec']['source_ref'] == spec['source_ref']]
    if prior:
        if prior != [row]:
            raise ValueError('ROUTE_INTERRUPTION_CONFLICTING_REPLAY')
        return {'status':'ALREADY_POSTED','source':copy(row)}
    if spec['at_world_clock'] != world['clock']:
        raise ValueError('ROUTE_INTERRUPTION_NOT_CURRENT_CUT')
    staged = {**world,'ordinary_route_interruptions':copy(list(existing))+[row]}
    _network(staged)
    world['ordinary_route_interruptions'] = staged['ordinary_route_interruptions']
    return {'status':'POSTED_SOURCEFREE','source':copy(row)}


def actual_route_interruption(world, route_ref, departure_clock):
    """Elapsed objective interruption, not a claim anyone attempted travel.

    Future intervals are only prospective. A provider posting is not a
    sensory receipt, individual preference, or observed missed encounter.
    """
    from .ordinary_mobility import _network
    if type(departure_clock) is not int or not 0 <= departure_clock < world['clock']:
        return None
    network = _network(world)
    if network is None:
        return None
    refs = withheld_refs(interruption_sources(world,network),route_ref,departure_clock)
    if not refs:
        return None
    return {'route_ref':route_ref,'departure_clock':departure_clock,
            'interruption_refs':list(refs),
            'not_actor_attempt_or_awareness_or_missed_encounter':True,'grade':GRADE}

OPENING_POLICY = 'SOURCEFREE_NEW_CARRIER_ROUTE_R1'
_OPENING_FIELDS = {'policy','source_ref','at_world_clock','edge'}
_EDGE_FIELDS = {'id','origin','destination','first_clock','last_clock','modes','fare'}


def _opening_row(world, network, spec):
    from .ordinary_mobility import _fare_terms
    if (type(spec) is not dict or set(spec) != _OPENING_FIELDS
            or spec['policy'] != OPENING_POLICY
            or type(spec['source_ref']) is not str or not spec['source_ref']
            or type(spec['at_world_clock']) is not int):
        raise ValueError('ROUTE_OPENING_INVALID_SPEC')
    e = spec['edge']
    if (type(e) is not dict or set(e) != _EDGE_FIELDS
            or type(e['id']) is not str or not e['id']
            or type(e['origin']) is not str or e['origin'] not in world['sites']
            or type(e['destination']) is not str or e['destination'] not in world['sites']
            or e['origin'] == e['destination']
            or type(e['first_clock']) is not int or type(e['last_clock']) is not int
            or not 0 <= spec['at_world_clock'] <= world['clock']
            or not spec['at_world_clock'] <= e['first_clock'] <= e['last_clock']
            or type(e['modes']) is not list or not e['modes']
            or any(type(m) is not str or m not in ('ACTOR','DEPENDENT','OBJECT') for m in e['modes'])
            or len(set(e['modes'])) != len(e['modes'])):
        raise ValueError('ROUTE_OPENING_UNQUALIFIED_EDGE')
    if _fare_terms(world,e) is None:
        raise ValueError('ROUTE_OPENING_NO_PAID_CARRIER')
    basis = {'spec':copy(spec),'spec_digest':digest(spec),
             'base_network_digest':digest(network),'edge_digest':digest(e),
             'not_actor_awareness_or_consent_or_crossing_or_fare':True,
             'grade':GRADE}
    return {**basis,'id':stable_id('ordinary_carrier_route_opening',basis)}


def opening_sources(world, network):
    """Exact independent prospective declarations on one conserved base network.

    Different dated routes can succeed one another. Overlap for the same
    route and mode is refused rather than inventing a carrier preference.
    """
    rows = world.get('ordinary_carrier_route_openings',[])
    if type(rows) is not list:
        raise ValueError('ROUTE_OPENING_INVALID_HISTORY')
    if rows and network is None:
        raise ValueError('ROUTE_OPENING_NETWORK_REMOVED')
    sources = {}
    edges = list(network['edges']) if network is not None else []
    last_posted = -1
    for row in rows:
        if type(row) is not dict or 'spec' not in row:
            raise ValueError('ROUTE_OPENING_INVALID_HISTORY')
        spec = row['spec']
        expected = _opening_row(world,network,spec)
        e = spec['edge']
        if (row != expected or spec['source_ref'] in sources
                or spec['at_world_clock'] < last_posted
                or spec['source_ref'] == network['source_ref']):
            raise ValueError('ROUTE_OPENING_SOURCE_DIVERGENCE')
        for prior in edges:
            if prior['id'] == e['id']:
                raise ValueError('ROUTE_OPENING_ROUTE_ID_REUSE')
            if (prior['origin'] == e['origin'] and prior['destination'] == e['destination']
                    and set(prior['modes']) & set(e['modes'])
                    and max(prior['first_clock'],e['first_clock']) <= min(prior['last_clock'],e['last_clock'])):
                raise ValueError('ROUTE_OPENING_AMBIGUOUS_SERVICE')
        sources[spec['source_ref']] = row
        edges.append(e)
        last_posted = spec['at_world_clock']
    return tuple(sources.values())


def effective_route_edges(world, network):
    if network is None:
        opening_sources(world,network)
        return []
    return [*network['edges'],*(r['spec']['edge'] for r in opening_sources(world,network))]


def post_sourcefree_carrier_route(world,spec):
    """Add a finite service through the existing world owner, not a trip."""
    from .ordinary_mobility import _network
    network = _network(world)
    if network is None:
        raise ValueError('ROUTE_OPENING_NETWORK_MISSING')
    row = _opening_row(world,network,spec)
    existing = opening_sources(world,network)
    prior = [r for r in existing if r['spec']['source_ref'] == spec['source_ref']]
    if prior:
        if prior != [row]:
            raise ValueError('ROUTE_OPENING_CONFLICTING_REPLAY')
        return {'status':'ALREADY_POSTED','source':copy(row)}
    if spec['at_world_clock'] != world['clock']:
        raise ValueError('ROUTE_OPENING_NOT_CURRENT_CUT')
    staged = {**world,'ordinary_carrier_route_openings':copy(list(existing))+[row]}
    _network(staged)
    world['ordinary_carrier_route_openings'] = staged['ordinary_carrier_route_openings']
    return {'status':'POSTED_SOURCEFREE','source':copy(row)}


FARE_REVISION_POLICY = 'SOURCEFREE_CARRIER_FARE_SUCCESSION_R1'
_FARE_REVISION_FIELDS = {'policy','source_ref','route_ref','provider',
                         'at_world_clock','effective_clock','prior_fare_source_ref','amount'}


def fare_revision_sources(world, network):
    """Validate independent, prospectively dated terms without rewriting a route.

    One strictly ordered succession per existing paid carrier edge. Each new
    source must cite the previous fare source, not a caller's preferred price.
    Future terms do not constitute knowledge, assent, payment or movement.
    """
    from .ordinary_mobility import _fare_terms
    from .world import _cash_amount
    rows = world.get('ordinary_carrier_fare_revisions', [])
    if type(rows) is not list or (rows and network is None):
        raise ValueError('FARE_REVISION_INVALID_HISTORY')
    if not rows:
        return ()
    edges = {e['id']:e for e in effective_route_edges(world, network)}
    openings = {r['spec']['edge']['id']:r['spec']['at_world_clock']
                for r in opening_sources(world, network)}
    initial = {eid:_fare_terms(world,e) for eid,e in edges.items()}
    used = {network['source_ref'], *(q['source_ref'] for q in initial.values() if q)}
    used.update(r['spec']['source_ref'] for r in opening_sources(world,network))
    prior = {}
    last_posted = -1
    for row in rows:
        if type(row) is not dict or type(row.get('spec')) is not dict:
            raise ValueError('FARE_REVISION_INVALID_HISTORY')
        s = row['spec']
        if set(s) != _FARE_REVISION_FIELDS or s['policy'] != FARE_REVISION_POLICY:
            raise ValueError('FARE_REVISION_INVALID_SPEC')
        if any(type(s[k]) is not str or not s[k] for k in
               ('source_ref','route_ref','provider','prior_fare_source_ref')):
            raise ValueError('FARE_REVISION_INVALID_SOURCE')
        posted, effective = s['at_world_clock'], s['effective_clock']
        if (type(posted) is not int or type(effective) is not int
                or not 0 <= posted <= world['clock'] or posted < last_posted
                or effective < posted):
            raise ValueError('FARE_REVISION_RETROACTIVE_OR_INVALID_CLOCK')
        eid = s['route_ref']
        edge = edges.get(eid)
        original = initial.get(eid)
        if (original is None or s['provider'] != original['provider']
                or openings.get(eid,0) > posted):
            raise ValueError('FARE_REVISION_UNQUALIFIED_CARRIER')
        if not edge['first_clock'] <= effective <= edge['last_clock']:
            raise ValueError('FARE_REVISION_OUTSIDE_ROUTE_TERMS')
        old_source, old_effective = prior.get(eid,(original['source_ref'],edge['first_clock']-1))
        if (s['source_ref'] in used or s['prior_fare_source_ref'] != old_source
                or effective <= old_effective):
            raise ValueError('FARE_REVISION_AMBIGUOUS_SUCCESSION')
        amount = _cash_amount(s['amount'],'FARE_REVISION_INVALID_AMOUNT')
        if amount <= 0:
            raise ValueError('FARE_REVISION_NOT_POSITIVE')
        basis = {'spec':copy(s),'spec_digest':digest(s),
                 'base_network_digest':digest(network),'route_digest':digest(edge),
                 'not_actor_awareness_or_consent_or_crossing_or_fare':True,'grade':GRADE}
        if row != {**basis,'id':stable_id('ordinary_carrier_fare_revision',basis)}:
            raise ValueError('FARE_REVISION_SOURCE_DIVERGENCE')
        used.add(s['source_ref'])
        prior[eid] = (s['source_ref'],effective)
        last_posted = posted
    return tuple(rows)


def fare_terms_at(world, edge, departure_clock):
    """Read the independently effective fare at the actual departure cut."""
    from .ordinary_mobility import _fare_terms
    terms = _fare_terms(world,edge)
    network = world.get('ordinary_route_network')
    for row in fare_revision_sources(world,network):
        s = row['spec']
        if (edge is not None and s['route_ref'] == edge['id']
                and s['effective_clock'] <= departure_clock):
            terms = {'source_ref':s['source_ref'],'provider':s['provider'],
                     'amount':s['amount']}
    return terms


def post_sourcefree_carrier_fare_revision(world, spec):
    """Append a provider's stipulated prospective terms; atomic on refusal."""
    from .ordinary_mobility import _network
    network = _network(world)
    if network is None:
        raise ValueError('FARE_REVISION_NETWORK_MISSING')
    existing = fare_revision_sources(world,network)
    if type(spec) is not dict or set(spec) != _FARE_REVISION_FIELDS:
        raise ValueError('FARE_REVISION_INVALID_SPEC')
    for prior in existing:
        if prior['spec']['source_ref'] == spec['source_ref']:
            if prior['spec'] != spec or digest(prior['spec']) != digest(spec):
                raise ValueError('FARE_REVISION_CONFLICTING_REPLAY')
            return {'status':'ALREADY_POSTED','source':copy(prior)}
    if type(spec['at_world_clock']) is not int or spec['at_world_clock'] != world['clock']:
        raise ValueError('FARE_REVISION_NOT_CURRENT_CUT')
    edges = [e for e in effective_route_edges(world,network) if e['id'] == spec['route_ref']]
    if len(edges) != 1:
        raise ValueError('FARE_REVISION_UNKNOWN_ROUTE')
    basis = {'spec':copy(spec),'spec_digest':digest(spec),
             'base_network_digest':digest(network),'route_digest':digest(edges[0]),
             'not_actor_awareness_or_consent_or_crossing_or_fare':True,'grade':GRADE}
    row = {**basis,'id':stable_id('ordinary_carrier_fare_revision',basis)}
    staged = {**world,'ordinary_carrier_fare_revisions':copy(list(existing))+[row]}
    _network(staged)
    world['ordinary_carrier_fare_revisions'] = staged['ordinary_carrier_fare_revisions']
    return {'status':'POSTED_SOURCEFREE','source':copy(row)}
