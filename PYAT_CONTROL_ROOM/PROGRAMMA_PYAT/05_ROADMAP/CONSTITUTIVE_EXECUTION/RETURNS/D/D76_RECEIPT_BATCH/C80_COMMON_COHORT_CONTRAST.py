def _different_outcome_pairs(outcomes):
    """Lexicographic order of original pairs, skipping equal-vector runs.

    The caller still charges each different-outcome pair against the exact
    original budget. No witness or unresolved-pair index is discarded.
    """
    n=len(outcomes);next_change=[n]*n
    for i in range(n-2,-1,-1):
        next_change[i]=next_change[i+1] if outcomes[i]==outcomes[i+1] else i+1
    for a in range(n):
        b=a+1
        while b<n:
            if outcomes[a]==outcomes[b]:b=next_change[b]
            else:
                yield a,b
                b+=1
