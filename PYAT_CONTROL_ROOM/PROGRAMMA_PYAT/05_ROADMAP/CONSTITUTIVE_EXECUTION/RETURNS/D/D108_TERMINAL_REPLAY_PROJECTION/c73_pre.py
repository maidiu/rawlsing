def lineage_dependencies(t):
    from C86_LINEAGE_DISCOVERY import source_dependencies, candidate_dependencies
    f=t.family;p=f.prepared
    return (t,f,p,*source_dependencies(p.search),*candidate_dependencies(p),*f.formations)


def fields(intent, *, admitted, history_limits=None, constitution_limits=None, lineage_limits=None):
    if type(intent) not in (TerminalIntent,LineageTerminalIntent) or intent not in admitted or not intent.warrant:
        raise DiscoveryHold('unadmitted historically conditioned constitution')
    c=intent.constitution
    if intent.derivation is not None:
        from C93_SITUATED_OPPORTUNITIES import verify
        verify(intent,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    plural=type(intent) is LineageTerminalIntent
    if plural:
        from C86_LINEAGE_DISCOVERY import Family, receive, identity
        f=intent.family
        if (type(f) is not Family or f.state!='COMPATIBLE_LINEAGE_HISTORIES'
                or any(x not in admitted for x in lineage_dependencies(intent))
                or receive(f.prepared,admitted=admitted,lineage_limits=lineage_limits,
                           history_limits=history_limits)!=f):
            raise DiscoveryHold('incomplete or changed historical lineage family')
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
    if plural and any(x not in admitted for x in lineage_dependencies(intent)):
        raise DiscoveryHold('historical lineage admission changed during field construction')
    if intent.derivation is not None:
        from C93_SITUATED_OPPORTUNITIES import dependencies
        if any(x not in admitted for x in dependencies(intent.derivation)):
            raise DiscoveryHold('situated opportunity admission changed during field construction')
    return tuple(out)
