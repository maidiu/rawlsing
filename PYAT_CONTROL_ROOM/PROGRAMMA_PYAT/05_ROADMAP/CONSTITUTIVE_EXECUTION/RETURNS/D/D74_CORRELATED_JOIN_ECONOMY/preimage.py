from itertools import product


def _merge(a,b):
    if any(k in a and a[k]!=v for k,v in b.items()):return None
    return {**a,**b}


def _canonical(cubes):
    # A less restricted cube subsumes its own more restricted completion.
    out=[]
    for c in sorted(set(frozenset(x.items()) for x in cubes),key=lambda x:(len(x),repr(sorted(x)))):
        if not any(x<=c for x in out):out.append(c)
    return tuple(dict(x) for x in out)


def _join(laws,relations,known,counts,budget):
    """Natural join on law identity and shared grant identity, not row indices."""
    out=[];checks=0
    for j in laws:
        cubes=(dict(known),)
        for axes,grants,rows in relations:
            checks+=len(rows)
            if checks>budget:return None
            matches=tuple(dict(zip(grants,values)) for margins,values in rows
                          if all(counts[j][a]==v for a,v in zip(axes,margins)))
            next_rows=[]
            for a,b in product(cubes,matches):
                checks+=1
                if checks>budget:return None
                c=_merge(a,b)
                if c is not None:next_rows.append(c)
            cubes=_canonical(next_rows)
            if not cubes:break
        out.extend((j,tuple(sorted(c.items()))) for c in cubes)
        if len(out)>budget:return None
    return tuple(out)
