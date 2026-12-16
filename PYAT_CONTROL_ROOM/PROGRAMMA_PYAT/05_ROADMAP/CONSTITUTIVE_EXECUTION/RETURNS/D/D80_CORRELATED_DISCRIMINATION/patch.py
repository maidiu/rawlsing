def _discriminate(cubes,requirements,supported,counts,questions,unknown,budget,package_budget,minimal_hits):
    """Exact separation edges, using call-local partial-grant bit coordinates.

    Preserve ordered witness search and logical charges. A bit in neither
    polarity remains unconstrained; absent grants are not negative evidence.
    """
    access={target:1<<h for h,(kind,target) in enumerate(questions) if kind=='access'}
    flags=dict(access)
    for h,v in enumerate(unknown,len(questions)):
        if v not in flags:flags[v]=1<<h
    offered=sum(access.values())
    empirical=tuple((1<<h,target) for h,(kind,target) in enumerate(questions) if kind=='empirical')
    packed=[]
    for j,items in cubes:
        yes=no=0
        for v,value in items:
            if value:yes |= flags[v]
            else:no |= flags[v]
        packed.append((j,yes,no))
    needs=tuple(tuple(flags[v] for v in req) for req in requirements)
    required=tuple(sum(set(req)) for req in needs)
    pair_masks={};edge_cache={};edges=set();checks=0
    for j,ay,an in packed:
        for k,by,bn in packed:
            pair=(j,k)
            em=pair_masks.get(pair)
            if em is None:
                em=sum(bit for bit,target in empirical if counts[j][target]!=counts[k][target])
                if len(pair_masks)<4096:pair_masks[pair]=em
            for i,req in enumerate(needs):
                checks+=1
                if checks>budget:return 'UNSEARCHED_DISCRIMINATION',None,None
                if not supported[j][i] or an & required[i]:continue
                ly=ay | required[i]
                neg=(0,) if not supported[k][i] else req
                for n in neg:
                    checks+=1
                    if checks>budget:return 'UNSEARCHED_DISCRIMINATION',None,None
                    if by & n:continue
                    rn=bn | n
                    mask=em | (((ly & rn) | (an & by)) & offered)
                    if not mask:
                        # Complete both worlds while agreeing wherever possible,
                        # matching the incumbent first oriented witness.
                        x={v:bool(ly & f or not ((ly|an)&f) and by&f) for v,f in flags.items()}
                        y={v:bool(by & f or not ((by|rn)&f) and ly&f) for v,f in flags.items()}
                        return 'COMPLETE_NO_SUFFICIENT_CORRELATED_OFFER',(),((j,tuple(sorted(x.items()))),(k,tuple(sorted(y.items()))))
                    edge=edge_cache.get(mask)
                    if edge is None:
                        edge=frozenset(h for h in range(len(questions)) if mask & (1<<h))
                        if len(edge_cache)<4096:edge_cache[mask]=edge
                    if not any(e<=edge for e in edges):
                        edges={e for e in edges if not edge<e};edges.add(edge)
    packages=minimal_hits(edges,package_budget)
    if packages is None:return 'UNSEARCHED_PACKAGES',None,None
    return 'COMPLETE_BOUNDED_CORRELATED_INQUIRY',packages,None
