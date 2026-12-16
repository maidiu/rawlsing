def _terminal_from_family(h,replayed,admitted,history_limits,*,prequalified=False,formation_ids=None):
    """Project only a same-operation, exact replay of ordinary native history."""
    from C72_HISTORICAL_FORMATION import Formation
    def plain(limits,keys):
        return limits is None or (type(limits) is dict and all(
            type(k) is str and k in keys and type(v) is int for k,v in limits.items()))
    eligible=(type(admitted) is tuple and type(h) is Formation and type(replayed) is Formation
        and h.intent is replayed.intent
        and (history_limits is None or (type(history_limits) is dict and all(
            type(k) is str and k in ('material_limits','gate_limits','state_budget','edge_budget')
            and (plain(v,('budget','alternative_budget')) if k=='material_limits' else
                 plain(v,('node_budget','alternative_budget','actor_budget')) if k=='gate_limits' else type(v) is int)
            for k,v in history_limits.items()))))
    if eligible:
        from C67_MATERIAL_DISCOVERY import _immutable_digest_value, _DigestFallback
        try:
            if not prequalified:_immutable_digest_value(h)
        except (_DigestFallback,RecursionError):pass
        else:
            # The caller has just independently reconstructed the exact
            # family with the same limits. Do not reuse a prior admission.
            if not (prequalified and formation_ids is not None and id(h) in formation_ids) and h not in admitted:
                raise DiscoveryHold('independent historical formation admission required')
            if h.state!='COMPATIBLE_BOUNDED_FORMATIONS':
                raise DiscoveryHold('no complete historical formation support')
            return tuple(h.states[-1][i] for i in sorted({i for i,_ in h.layers[-1]}))
    return terminal_states(h,admitted=admitted,**(history_limits or {}))


def fields(intent, *, admitted, history_limits=None, constitution_limits=None, lineage_limits=None):
    from C67_MATERIAL_DISCOVERY import _admission_contains
    contains=_admission_contains(admitted)
    if type(intent) not in (TerminalIntent,LineageTerminalIntent) or intent not in admitted or not intent.warrant:
        raise DiscoveryHold('unadmitted historically conditioned constitution')
    c=intent.constitution
    replayed=None
    if intent.derivation is not None:
        from C93_SITUATED_OPPORTUNITIES import _verify_with_family
        replayed=_verify_with_family(intent,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    plural=type(intent) is LineageTerminalIntent
    if plural:
        from C86_LINEAGE_DISCOVERY import Family, receive, identity
        f=intent.family
        prequalified=replayed is not None
        formation_ids=None
        if prequalified and type(admitted) is tuple and len(admitted)<=131072:
            # D115 has qualified the complete comparison domain, including
            # all Formation operands and all unrelated admission carriers.
            # Exact identity in this immutable tuple is a fresh membership
            # witness, not a cached positive result or a digest match.
            from C72_HISTORICAL_FORMATION import Formation
            formation_ids={id(x) for x in admitted if type(x) is Formation}
            cold_contains=contains
            def contains(value):
                return (type(value) is Formation and id(value) in formation_ids) or cold_contains(value)
        if (type(f) is not Family or f.state!='COMPATIBLE_LINEAGE_HISTORIES'
                or any(not contains(x) for x in lineage_dependencies(intent))):
            raise DiscoveryHold('incomplete or changed historical lineage family')
        if replayed is None:
            replayed=receive(f.prepared,admitted=admitted,lineage_limits=lineage_limits,
                             history_limits=history_limits)
        if replayed!=f:
            raise DiscoveryHold('incomplete or changed historical lineage family')
        if (type(f.formations) is tuple and type(replayed) is Family
                and type(replayed.formations) is tuple and len(f.formations)==len(replayed.formations)):
            origins=tuple((identity(h.intent),h,_terminal_from_family(h,new,admitted,history_limits,prequalified=prequalified,formation_ids=formation_ids))
                          for h,new in zip(f.formations,replayed.formations)
                          if h.state=='COMPATIBLE_BOUNDED_FORMATIONS')
        else:
            origins=tuple((identity(h.intent),h,terminal_states(h,admitted=admitted,**(history_limits or {})))
                          for h in f.formations if h.state=='COMPATIBLE_BOUNDED_FORMATIONS')
    else:
        if lineage_limits is not None:raise DiscoveryHold('lineage limits require a lineage family')
        h=intent.formation
        origins=(((),h,terminal_states(h,admitted=admitted,**(history_limits or {}))),)
    if not origins or len({key for key,_,_ in origins})!=len(origins):
        raise DiscoveryHold('empty or aliased historical lineage support')
    for _,h,_ in origins:
        m,g=h.discoveries[-1]
        if c.material!=m or any(b.discovery not in g for b in c.gates):
            raise DiscoveryHold('constitution not derived from terminal evidence')
    family=compose(c,admitted=admitted,**(constitution_limits or {}))
    if family.state!='COMPLETE_BOUNDED_PRODUCT_HYPOTHESIS':
        raise DiscoveryHold('incomplete terminal constitution')
    names={b.opportunity:b.discovery.premise.gate for b in c.gates}
    # D39 exact law index, reconciled with C87 plural lineage identities.
    # Keep every original state in its own lineage bucket and input order.
    from C67_MATERIAL_DISCOVERY import Recipe
    from C69_CONTROL_CONSTITUTION import GateRule
    from C72_HISTORICAL_FORMATION import State
    def canonical_recipes(rows):
        return type(rows) is tuple and all(type(r) is Recipe and type(r.practice) is str
            and type(r.resource) is str and type(r.uses) is int and type(r.yields) is int for r in rows)
    def canonical_rules(rows):
        return type(rows) is tuple and all(type(k) is str and type(v) is GateRule
            and type(v.coalitions) is tuple and all(type(a) is tuple and
            all(type(x) is str for x in a) for a in v.coalitions) for k,v in rows)
    indexed=all(type(s) is State and canonical_recipes(s.recipes) and canonical_rules(s.rules)
        and set(names.values())<=dict(s.rules).keys() for _,_,possible in origins for s in possible)
    indexed=indexed and all(canonical_recipes(x.recipes) and canonical_rules(x.rules)
        and tuple(k for k,_ in x.rules)==tuple(names) for x in family.cases)
    if indexed:
        by_law={}
        for key,_,possible in origins:
            index=by_law.setdefault(key,{})
            for s in possible:
                rules=dict(s.rules); law=(s.recipes,tuple((k,rules[g]) for k,g in names.items()))
                index.setdefault(law,[]).append(s)
    out=[];covered=set()
    for case in family.cases:
        support=[]
        for key,_,possible in origins:
            matches=(tuple(by_law[key].get((case.recipes,case.rules),())) if indexed else
                tuple(s for s in possible if s.recipes==case.recipes and all(
                    dict(s.rules)[names[k]]==v for k,v in case.rules)))
            if matches:
                support.append(LineageOrigin(key,matches) if plural else matches)
                covered.update((key,s) for s in matches)
        if support:out.append((case,tuple(support) if plural else support[0]))
    if covered!={(key,s) for key,_,possible in origins for s in possible}:
        raise DiscoveryHold('lost terminal historical alternative')
    if plural and any(not contains(x) for x in lineage_dependencies(intent)):
        raise DiscoveryHold('historical lineage admission changed during field construction')
    if intent.derivation is not None:
        from C93_SITUATED_OPPORTUNITIES import dependencies
        if any(not contains(x) for x in dependencies(intent.derivation)):
            raise DiscoveryHold('situated opportunity admission changed during field construction')
    return tuple(out)
