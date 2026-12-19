"""Public discriminations available on the two inherited kinds of surface."""
from itertools import combinations
from material import Bounds, Links, axes


def facets(space, mark):
    if isinstance(space, Bounds):
        values = axes(mark)
        equal = {((i, j), None) for i, j in combinations(range(len(values)), 2)
                 if values[i] == values[j]}
        return frozenset(enumerate(values)) | equal
    if isinstance(space, Links):
        # Different visible positions may admit a common movement.
        return frozenset((None, op) for a, op in space.forward if a == mark)
    return frozenset()
