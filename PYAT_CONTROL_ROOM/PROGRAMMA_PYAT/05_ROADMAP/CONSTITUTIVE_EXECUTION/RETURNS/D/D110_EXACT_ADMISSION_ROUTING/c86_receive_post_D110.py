def receive(p,*,admitted,lineage_limits=None,history_limits=None):
    from C67_MATERIAL_DISCOVERY import _admission_contains
    contains=_admission_contains(admitted)
    if (type(p) is not Prepared or p not in admitted or p.state=='UNSEARCHED_LINEAGE'
            or prepare(p.search,admitted=admitted,**(lineage_limits or {}))!=p
            or any(not contains(x) for x in candidate_dependencies(p))):
        raise DiscoveryHold('incomplete or unadmitted derived lineage family')
    from C72_HISTORICAL_FORMATION import _history_family
    rows=_history_family(p.candidates,admitted=admitted,history_limits=history_limits,reader=discover_history)
    state=('UNSEARCHED_FORMATIONS' if any(r.state=='UNSEARCHED' for r in rows) else
           'COMPATIBLE_LINEAGE_HISTORIES' if any(r.state=='COMPATIBLE_BOUNDED_FORMATIONS' for r in rows) else
           'NO_COMPATIBLE_LINEAGE_HISTORIES')
    return Family(p,rows,state)
