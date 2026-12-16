def _gate_inputs(p, decisions, admitted, node_budget, alternative_budget, actor_budget, *, contains=None):
    if contains is None:contains=lambda x:x in admitted
    if (type(p) is not GatePremise or not contains(p) or not all((p.site,p.regime,p.gate,p.warrant))
            or type(p.as_of) is not int or not p.actors or not all(p.actors)
            or len(set(p.actors)) != len(p.actors)
            or not all(_nat(n) and n for n in (node_budget,alternative_budget,actor_budget))):
        raise DiscoveryHold('unadmitted or unbound control premise')
    ds = tuple(decisions); seen = set(); a = p.actors
    for d in ds:
        if (type(d) is not Decision or not contains(d) or d.premise != p or not d.key
                or d.key in seen or type(d.tick) is not int or d.tick > p.as_of
                or len(set(d.available)) != len(d.available) or not set(d.available) <= set(a)
                or type(d.authorized) is not bool or not d.receipt or not d.coverage):
            raise DiscoveryHold('unadmitted or incomplete authorization record')
        seen.add(d.key)
    return ds


def discover_gate(p, decisions, *, admitted, node_budget=100000, alternative_budget=4096, actor_budget=12):
    """Complete bounded monotone policy family by closure-propagating search.
    Unlike singleton credential recognition, a pair can be jointly sufficient
    without either member being sufficient. No inference from a failed action.
    """
    ds = _gate_inputs(p, decisions, admitted, node_budget, alternative_budget, actor_budget)
    a = p.actors
    def names(m): return tuple(v for i,v in enumerate(a) if m & (1<<i))
    def mask(c): return sum(1<<a.index(v) for v in c)
    pos = {mask(d.available) for d in ds if d.authorized}
    neg = {mask(d.available) for d in ds if not d.authorized}
    fy = tuple(names(m) for m in sorted(pos) if not any(n!=m and n&m==n for n in pos))
    fn = tuple(names(m) for m in sorted(neg) if not any(n!=m and n&m==m for n in neg))
    def result(rows,state,visited): return GateDiscovery(p,ds,tuple(rows),fy,fn,state,visited)
    # Contradiction is already exact without expanding the lattice.
    if any(x&y==x for x in pos for y in neg):
        return result((),'INCONSISTENT_MONOTONE_GATE',0)
    if len(a)>min(actor_budget,16):
        return result((),'UNSEARCHED',0)
    full = (1<<len(a))-1; universe = (1<<(full+1))-1
    @lru_cache(maxsize=2048)
    def cone(m, up):
        rest = full^m if up else m
        sub = rest; bits = 0
        while True:
            bits |= 1<<(m|sub if up else sub)
            if not sub: return bits
            sub = (sub-1)&rest
    yes = no = 0
    for m in pos: yes |= cone(m,True)
    for m in neg: no |= cone(m,False)
    stack = [(yes,no)]; rows = []; visited = 0
    while stack:
        if visited >= node_budget:
            return result(rows,'UNSEARCHED',visited)
        y,n = stack.pop(); visited += 1
        if y&n: continue
        unknown = universe & ~(y|n)
        if not unknown:
            if len(rows)>=alternative_budget:
                return result(rows,'UNSEARCHED',visited)
            wins = []
            left = y
            while left:
                bit = left & -left; left ^= bit; m = bit.bit_length()-1
                if not any(y & (1<<(m^(1<<i))) for i in range(len(a)) if m&(1<<i)):
                    wins.append(names(m))
            rows.append(GateRule(tuple(wins)))
            continue
        bit = unknown & -unknown; m = bit.bit_length()-1
        # Branch on the same unknown coalition; closure prevents duplicates.
        stack.append((y|cone(m,True),n)); stack.append((y,n|cone(m,False)))
    return result(rows,'IDENTIFIED_WITHIN_BOUNDS' if len(rows)==1 else 'PLURAL_WITHIN_BOUNDS',visited)
