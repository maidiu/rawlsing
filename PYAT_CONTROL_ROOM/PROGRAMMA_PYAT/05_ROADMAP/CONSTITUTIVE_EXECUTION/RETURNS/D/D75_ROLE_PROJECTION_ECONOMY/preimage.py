from itertools import product


class AccessHold(RuntimeError):
    pass


def _project(requirements, before, after, budget):
    """Factor grant vectors by connected shared unresolved role cells.

    requirements: exact scoped activity identity -> original role-cell tuple.
    before/after: same cell vocabulary, strict Boolean or unresolved None.
    Returns (groups, visited); None groups means incomplete, never empty law.
    """
    if (type(budget) is not int or budget < 1 or before.keys()!=after.keys()
            or any(v is not None and type(v) is not bool for v in (*before.values(),*after.values()))
            or any(v is not None and after[k] is not v for k,v in before.items())
            or any(not r or len(set(r))!=len(r) or not set(r)<=before.keys()
                   or any(before[k] is False for k in r) or not any(before[k] is None for k in r)
                   for r in requirements.values())):
        raise AccessHold('unbound or changed original role access')
    cells={g:{k for k in r if before[k] is None} for g,r in requirements.items()}
    bycell={}
    for g,ks in cells.items():
        for k in ks:bycell.setdefault(k,set()).add(g)
    pending=set(requirements);out=[];visited=0
    while pending:
        start=min(pending);stack=[start];group=set();linked=set()
        while stack:
            g=stack.pop()
            if g in group:continue
            group.add(g);pending.remove(g)
            for k in cells[g]-linked:
                linked.add(k);stack.extend(bycell[k]-group)
        grants=tuple(sorted(group));free=tuple(sorted(k for k in linked if after[k] is None))
        # Enumerate only a connected group. A known denial reduces an entire
        # conjunction but never changes another role cell or activity identity.
        rows=set()
        for bits in product((False,True),repeat=len(free)):
            if visited>=budget:return None,visited
            visited+=1;values={**after,**dict(zip(free,bits))}
            rows.add(tuple(all(values[k] is True for k in requirements[g]) for g in grants))
        out.append((grants,tuple(sorted(rows))))
    return tuple(out),visited
