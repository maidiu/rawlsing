def terminal_states(formation, *, admitted, **limits):
    if type(formation) is not Formation or formation not in admitted:
        raise DiscoveryHold('independent historical formation admission required')
    if discover_history(formation.intent,admitted=admitted,**limits)!=formation:
        raise DiscoveryHold('changed historical formation')
    if formation.state!='COMPATIBLE_BOUNDED_FORMATIONS':
        raise DiscoveryHold('no complete historical formation support')
    return tuple(formation.states[-1][i] for i in sorted({i for i,_ in formation.layers[-1]}))
