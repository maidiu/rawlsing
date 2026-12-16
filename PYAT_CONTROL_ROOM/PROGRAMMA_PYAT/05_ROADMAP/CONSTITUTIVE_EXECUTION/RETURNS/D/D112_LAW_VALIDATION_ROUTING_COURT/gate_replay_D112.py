def _gate_replayer(admission=None, contains=None):
    """Reuse exact pure search results within one composition, never admissions."""
    cache={}
    def premise_key(p):
        if (type(p) is GatePremise and type(p.as_of) is int and type(p.actors) is tuple
                and all(type(v) is str for v in (*p.actors,p.site,p.regime,p.gate,p.warrant))):
            return (p.site,p.regime,p.gate,p.as_of,p.actors,p.warrant)
    def replay(p, decisions, *, admitted, node_budget=100000, alternative_budget=4096, actor_budget=12):
        limits=dict(node_budget=node_budget,alternative_budget=alternative_budget,actor_budget=actor_budget)
        pk=premise_key(p);key=None
        if (pk is not None and type(decisions) is tuple and all(type(n) is int and n>0 for n in limits.values())
                and all(type(d) is Decision and premise_key(d.premise)==pk and type(d.tick) is int
                    and type(d.authorized) is bool and type(d.available) is tuple
                    and all(type(v) is str for v in (*d.available,d.key,d.receipt,d.coverage)) for d in decisions)):
            key=(pk,tuple((d.key,d.tick,d.available,d.authorized,d.receipt,d.coverage) for d in decisions),
                 node_budget,alternative_budget,actor_budget)
            if key in cache:
                ds=_gate_inputs(p,decisions,admitted,node_budget,alternative_budget,actor_budget,
                                contains=contains if admitted is admission else None)
                # Never return the earlier premise or decision objects.
                return GateDiscovery(p,ds,*cache[key])
        fresh=discover_gate(p,decisions,admitted=admitted,**limits)
        if key is not None and fresh.state!='UNSEARCHED' and len(cache)<4096:
            cache[key]=(fresh.alternatives,fresh.forced_yes,fresh.forced_no,fresh.state,fresh.visited)
        return fresh
    return replay
