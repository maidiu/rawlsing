def _covered_family(domains, tables):
    """Certify a retained family with the incumbent elimination bags.

    A covered bag is a measured table projection, not a guessed coupling.
    Equal separator counts imply existence of a common integer extension by
    the same gluing argument used by families._system. If any bag needs an
    unobserved fill, defer to the existing general solver; never infer zero.
    """
    from mastra.families import bags
    # Preserve the cheapest D04 nested case.
    for (_, axes), rows in tables.items():
        if all(set(k[1]) <= set(axes) for k in tables):
            for (_, keep), other in tables.items():
                if _marginal(rows, axes, keep) != _marginal(other, keep, keep):
                    raise Inconsistent("retained projections disagree")
            return True
    order = bags(domains, [set(axes) for _,axes in tables])
    observed = tuple((axes,rows) for (_,axes),rows in tables.items())
    projections = {}
    for bag in order:
        candidates = [(axes,rows) for axes,rows in observed if set(bag)<=set(axes)]
        if not candidates:
            return False  # an unobserved fill is not a contradiction
        axes,rows = min(candidates,key=lambda x:len(x[1]))
        projections[bag] = _marginal(rows,axes,bag)
    # Every source restriction must agree with its containing bag; a single
    # chosen covering observation does not authenticate redundant inputs.
    for axes,rows in observed:
        bag = next(b for b in order if set(axes)<=set(b))
        if _marginal(projections[bag],bag,axes)!=_marginal(rows,axes,axes):
            raise Inconsistent("retained projections disagree")
    # Elimination guarantees a later containing bag for every separator.
    # Empty separators join independently at the common finite frame size.
    for i,bag in enumerate(order):
        sep=bag[1:]
        if not sep:continue
        parent=next(b for b in order[i+1:] if set(sep)<=set(b))
        if _marginal(projections[bag],bag,sep)!=_marginal(projections[parent],parent,sep):
            raise Inconsistent("retained separator projections disagree")
    return True


