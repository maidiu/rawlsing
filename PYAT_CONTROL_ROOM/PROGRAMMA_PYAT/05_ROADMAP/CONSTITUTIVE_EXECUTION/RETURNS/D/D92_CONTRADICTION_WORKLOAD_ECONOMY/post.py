def contradictions(episode,field,*,budget=64):
    """Bounded owner-derived material contradiction and leverage inquiry.
    No survey proxy, class assignment, causal history, or inferred collective action.
    Optimistic loss means even contingent routes fail after the modeled withdrawal.
    Conservative and optimistic capacities remain separate throughout.
    """
    from mastra.families import Held
    require(type(episode) is Episode and episode.scope==field.scope and integer(budget)
            and 1<=budget<=512,'unbound contradiction inquiry')
    claims={k:p for k,b,p in episode.claims if p}
    from mastra.field import Field
    control_rules={}
    for k,a in field.rules.items():
        if k not in field.committed:
            for v in a.veto:control_rules.setdefault(v,set()).add(k)
    controls=sorted(control_rules)
    # Same actual disabled activities imply the same incumbent capacity
    # problem. Distinct controller coalitions still have distinct receipts
    # and logical visits. Foreign Field implementations retain cold reads.
    shared={} if type(field) is Field else None
    visited=0;held=[];conflicts=[];cuts=[];already=set();cache={}
    def cap(keys,withdrawn=()):
        nonlocal visited
        ident=tuple(sorted(keys)),tuple(sorted(withdrawn))
        if ident in cache:return cache[ident]
        if visited>=budget:return None
        visited+=1
        physical=None
        if shared is not None:
            blocked=frozenset(k for v in withdrawn for k in control_rules[v])
            physical=(ident[0],blocked)
            if physical in shared:
                cache[ident]=shared[physical]
                return cache[ident]
        try:
            c=field.capacity({k:claims[k] for k in ident[0]},withdrawn=withdrawn) if keys else (0,0)
        except Held:
            held.append((ident,'OWNER_HOLD'));return None
        cache[ident]=c
        if physical is not None:shared[physical]=c
        return c
    baseline=cap(tuple(claims))
    # Only the optimistic upper bound may exclude simultaneous provision.
    # Every singleton is considered first; a held strict subset prevents a
    # stronger minimal-conflict assertion.
    singles={}
    for k in sorted(claims):
        singles[k]=cap((k,))
        if singles[k] is not None and singles[k][1]==0:
            conflicts.append((k,));already.add(frozenset((k,)))
    for n in range(2,min(3,len(claims))+1):
        for ks in combinations(sorted(claims),n):
            if visited>=budget:break
            if any(x<=set(ks) for x in already):continue
            subsets=tuple(combinations(ks,n-1))
            if not all((v:=cap(sub)) is not None and v[1]==len(sub) for sub in subsets):
                continue
            c=cap(ks)
            if c is not None and c[1] is not None and c[1]<n:
                conflicts.append(ks);already.add(frozenset(ks))
        if visited>=budget:break
    # Withdraw exact controllers jointly, not individual opportunity counts.
    # No assertion of actual collective organization follows.
    for n in range(1,min(2,len(controls))+1):
        for w in combinations(controls,n):
            if visited>=budget:break
            c=cap(tuple(claims),w)
            losses=[]
            for k in sorted(claims):
                if visited>=budget:break
                x=cap((k,),w)
                if x is not None and singles[k] is not None and singles[k][1]==1 and x[1]==0:
                    losses.append(k)
            cuts.append(dict(withdrawn=w,capacity=c,lost_possible_needs=tuple(losses),
                             assessed_needs=tuple(k for k in sorted(claims) if ((k,),w) in cache)))
        if visited>=budget:break
    return dict(grade='MODELED_BOUNDED_CONTRADICTIONS_NOT_HISTORICAL_FACT',
                baseline=baseline,unmet=tuple(k for k,b,p in episode.claims if k not in episode.attained),
                unprovided=tuple(k for k,b,p in episode.claims if not p),
                minimum_conflicts=tuple(conflicts),controller_withdrawals=tuple(cuts),
                visited=visited,budget=budget,owner_holds=tuple(held),
                max_conflict_size=3,max_withdrawal_size=2,exhaustive=False)
