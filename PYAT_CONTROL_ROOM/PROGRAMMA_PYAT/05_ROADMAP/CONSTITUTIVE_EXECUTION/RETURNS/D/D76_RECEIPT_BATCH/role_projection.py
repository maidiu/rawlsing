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
        # The old budget charges every full Boolean assignment. Retain
        # that charge even when many assignments share a grant projection.
        remaining=budget-visited
        if len(free)>=remaining.bit_length():return None,budget
        charge=1<<len(free)
        if charge>remaining:return None,budget
        visited+=charge
        flags={g:1<<i for i,g in enumerate(grants)}
        fixed=0
        for g in grants:
            if any(after[k] is False for k in requirements[g]):fixed |= flags[g]
        # Each free cell can deny exactly the grants incident to it.
        # All attainable denial vectors are unions of these masks.
        masks={sum(flags[g] for g in bycell[k]) & ~fixed for k in free}
        denied={fixed}
        for mask in masks-{0}:
            denied.update({d|mask for d in denied})
        rows={tuple(not bool(d&flags[g]) for g in grants) for d in denied}
        out.append((grants,tuple(sorted(rows))))
    return tuple(out),visited
