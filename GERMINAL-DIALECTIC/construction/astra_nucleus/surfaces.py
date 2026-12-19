"""Public discriminations available on the two inherited kinds of surface."""
from material import Bounds, Links, axes


def facets(space, mark):
    if isinstance(space, Bounds):
        return frozenset(enumerate(axes(mark)))
    if isinstance(space, Links):
        # Different visible positions may admit a common movement.
        return frozenset((None, op) for a, op in space.forward if a == mark)
    return frozenset()
