from itertools import product


def _merge(a,b):
    if any(k in a and a[k]!=v for k,v in b.items()):return None
    return {**a,**b}


def _discriminate(cubes,requirements,supported,counts,questions,unknown,budget,package_budget,minimal_hits):
    """Generate exact separation edges from oriented differing-outcome pairs.
    A positive witness fixes all requisite grants; a negative witness fixes
    at most one missing grant. Every other free bit can agree across worlds.
    Thus mandatory differences give a sufficient AND necessary hitting set.
    """
    edges=set();checks=0
    for (j,a),(k,b) in product(cubes,repeat=2):
        for i,req in enumerate(requirements):
            checks+=1
            if checks>budget:return 'UNSEARCHED_DISCRIMINATION',None,None
            if not supported[j][i]:continue
            left=_merge(dict(a),dict.fromkeys(req,True))
            if left is None:continue
            neg=({},) if not supported[k][i] else tuple({v:False} for v in req)
            for n in neg:
                checks+=1
                if checks>budget:return 'UNSEARCHED_DISCRIMINATION',None,None
                right=_merge(dict(b),n)
                if right is None:continue
                edge=frozenset(h for h,(kind,target) in enumerate(questions)
                    if (counts[j][target]!=counts[k][target] if kind=='empirical' else
                        target in left and target in right and left[target]!=right[target]))
                if not edge:
                    # Complete both worlds while agreeing wherever possible.
                    x={v:left.get(v,right.get(v,False)) for v in unknown}
                    y={v:right.get(v,left.get(v,False)) for v in unknown}
                    return 'COMPLETE_NO_SUFFICIENT_CORRELATED_OFFER',(),((j,tuple(sorted(x.items()))),(k,tuple(sorted(y.items()))))
                if not any(e<=edge for e in edges):
                    edges={e for e in edges if not edge<e};edges.add(edge)
    packages=minimal_hits(edges,package_budget)
    if packages is None:return 'UNSEARCHED_PACKAGES',None,None
    return 'COMPLETE_BOUNDED_CORRELATED_INQUIRY',packages,None
