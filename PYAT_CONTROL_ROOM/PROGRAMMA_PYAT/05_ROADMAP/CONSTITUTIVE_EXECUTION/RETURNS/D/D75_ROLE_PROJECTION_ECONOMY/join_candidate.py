def _join(laws,relations,known,counts,budget):
    """Indexed natural join; conserve the incumbent logical work budget."""
    out=[];checks=0;indices={}
    for j in laws:
        cubes=(dict(known),)
        for i,(axes,grants,rows) in enumerate(relations):
            checks+=len(rows)
            if checks>budget:return None
            if i not in indices:
                # Every cube at this step has exactly the same grant keys.
                shared=tuple(g for g in grants if g in cubes[0])
                positions=tuple(grants.index(g) for g in shared)
                index={};sizes={}
                for margins,values in rows:
                    key=tuple(values[k] for k in positions)
                    index.setdefault(margins,{}).setdefault(key,[]).append(dict(zip(grants,values)))
                    sizes[margins]=sizes.get(margins,0)+1
                indices[i]=(shared,index,sizes)
            shared,index,sizes=indices[i]
            margins=tuple(counts[j][a] for a in axes)
            checks+=len(cubes)*sizes.get(margins,0)
            if checks>budget:return None
            matches=index.get(margins,{})
            next_rows=set()
            for a in cubes:
                for b in matches.get(tuple(a[g] for g in shared),()):
                    next_rows.add(frozenset({**a,**b}.items()))
            # All surviving cubes have identical domains, so strict
            # subsumption is impossible. Preserve the canonical order.
            cubes=tuple(dict(x) for x in sorted(next_rows,key=lambda x:(len(x),repr(sorted(x)))))
            if not cubes:break
        out.extend((j,tuple(sorted(c.items()))) for c in cubes)
        if len(out)>budget:return None
    return tuple(out)
