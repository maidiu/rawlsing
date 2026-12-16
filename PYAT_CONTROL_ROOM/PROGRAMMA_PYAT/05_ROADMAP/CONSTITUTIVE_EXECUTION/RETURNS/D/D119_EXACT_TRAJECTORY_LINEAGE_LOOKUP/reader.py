def _formation_reader():
    """Operation-local exact structural lookup; never an admission receipt."""
    from C72_HISTORICAL_FORMATION import Formation, HistoryIntent, Continuity, Lineage
    from C86_LINEAGE_DISCOVERY import Family, KINDS
    from C74_INTERPENETRATION import Component, OriginChoice
    tables={};remaining=131072
    def key_ok(x):
        return type(x) in (int,str) or (type(x) is tuple and all(key_ok(v) for v in x))
    def qualifies(f):
        if type(f) is not Formation or type(f.state) is not str:return False
        if f.state!='COMPATIBLE_BOUNDED_FORMATIONS':return True
        h=f.intent
        if type(h) is not HistoryIntent or type(h.continuities) is not tuple:return False
        for c in h.continuities:
            if type(c) is not Continuity or type(c.before) is not int or type(c.after) is not int:return False
            for k in KINDS:
                groups=getattr(c,k)
                if type(groups) is not tuple:return False
                for g in groups:
                    if (type(g) is not Lineage or type(g.before) is not tuple or type(g.after) is not tuple
                            or any(type(v) is not str for v in (*g.before,*g.after))):return False
        return True
    def read(component,point):
        nonlocal remaining
        if type(component) is not Component or type(point) is not OriginChoice:return _formation(component,point)
        t=component.terminal
        if type(t) is not LineageTerminalIntent or type(t.family) is not Family:return _formation(component,point)
        try:
            if not key_ok(point.lineage):return _formation(component,point)
        except RecursionError:return _formation(component,point)
        forms=t.family.formations
        if type(forms) is not tuple or len(forms)<16:return _formation(component,point)
        k=id(t)
        if k not in tables:
            if len(tables)>=128 or len(forms)>remaining:return _formation(component,point)
            # Validate only identity-bearing structure, not irrelevant state payloads.
            # No foreign equality or hash during qualification.
            try:qualified=all(qualifies(f) for f in forms)
            except AttributeError:qualified=False
            if not qualified:
                tables[k]=(t,forms,None)
            else:
                index={}
                for f in forms:
                    if f.state=='COMPATIBLE_BOUNDED_FORMATIONS':
                        index.setdefault(identity(f.intent),[]).append(f)
                tables[k]=(t,forms,index);remaining-=len(forms)
        owner,original,index=tables[k]
        if owner is not t or original is not forms or index is None:return _formation(component,point)
        hits=index.get(point.lineage,())
        if len(hits)!=1:raise DiscoveryHold('unbound trajectory lineage')
        return hits[0]
    return read


