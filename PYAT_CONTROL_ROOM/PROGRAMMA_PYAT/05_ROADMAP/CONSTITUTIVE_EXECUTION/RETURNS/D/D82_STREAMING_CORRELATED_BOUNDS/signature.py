def _signature(cubes,requirements,supported,groups):
    """Stream exact monotone bounds with shared requirement and outcome masks."""
    flags={}; patterns={}
    for i,req in enumerate(requirements):
        for k in req:
            if k not in flags:flags[k]=1<<len(flags)
        mask=sum({flags[k] for k in req})
        patterns[mask]=patterns.get(mask,0)|(1<<i)
    support=tuple(sum(1<<i for i,v in enumerate(row) if v) for row in supported)
    group_masks=tuple(sum({1<<i for i in g}) for g in groups)
    lower=(1<<len(requirements))-1;upper=0
    qlower=(1<<len(groups))-1;qupper=0
    for law,items in cubes:
        yes=no=0
        for k,v in dict(items).items():
            if v is True:yes|=flags.get(k,0)
            elif v is False:no|=flags.get(k,0)
        lo=hi=0
        for need,outs in patterns.items():
            if not need & no:
                hi|=outs
                if need & yes==need:lo|=outs
        lo &= support[law];hi &= support[law]
        lower &= lo;upper |= hi
        # Quantify over disjunctions inside each world before combining worlds.
        for i,g in enumerate(group_masks):
            bit=1<<i
            if not lo & g:qlower &= ~bit
            if hi & g:qupper |= bit
    def unpack(a,b,n):return tuple((bool(a&(1<<i)),bool(b&(1<<i))) for i in range(n))
    return unpack(lower,upper,len(requirements)),unpack(qlower,qupper,len(groups))
