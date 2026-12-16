def minimal_hits(edges, budget):
    """Incremental transversal with subsumption. Empty edge is immune."""
    candidates = {frozenset()}
    for edge in sorted(set(edges), key=len):
        next_sets = set()
        for c in candidates:
            additions = (c,) if c & edge else (c | {v} for v in edge)
            for a in additions:
                if any(k <= a for k in next_sets):
                    continue
                next_sets = {k for k in next_sets if not a < k}
                next_sets.add(a)
                if len(next_sets) > budget:
                    return None
        candidates = next_sets
    return tuple(sorted(candidates, key=lambda c: (len(c), sorted(c))))
