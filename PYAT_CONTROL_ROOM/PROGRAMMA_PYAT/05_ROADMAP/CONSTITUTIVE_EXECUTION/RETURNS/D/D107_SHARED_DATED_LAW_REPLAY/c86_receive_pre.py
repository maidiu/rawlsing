def receive(p,*,admitted,lineage_limits=None,history_limits=None):
    if (type(p) is not Prepared or p not in admitted or p.state=='UNSEARCHED_LINEAGE'
            or prepare(p.search,admitted=admitted,**(lineage_limits or {}))!=p
            or any(x not in admitted for x in candidate_dependencies(p))):
        raise DiscoveryHold('incomplete or unadmitted derived lineage family')
    rows=tuple(discover_history(h,admitted=admitted,**(history_limits or {})) for h in p.candidates)
    state=('UNSEARCHED_FORMATIONS' if any(r.state=='UNSEARCHED' for r in rows) else
           'COMPATIBLE_LINEAGE_HISTORIES' if any(r.state=='COMPATIBLE_BOUNDED_FORMATIONS' for r in rows) else
           'NO_COMPATIBLE_LINEAGE_HISTORIES')
    return Family(p,rows,state)
