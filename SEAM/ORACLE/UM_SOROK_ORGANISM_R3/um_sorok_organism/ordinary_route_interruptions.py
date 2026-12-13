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
    matches = [e for e in network['edges'] if e['id'] == spec['route_ref']]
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
