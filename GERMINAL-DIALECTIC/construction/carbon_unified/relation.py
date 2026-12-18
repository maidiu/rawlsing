"""Exact rational affine solver retained from astra_unified/relation.py."""
from fractions import Fraction


def solve(rows, n):
    """Unique exact affine fit, or no discrimination. No fitted answer on ties."""
    pivots = {}
    for row in rows:
        row = list(map(Fraction, row))
        for i, p in pivots.items():
            if row[i]:
                row = [x - row[i] * y for x, y in zip(row, p)]
        i = next((j for j in range(n) if row[j]), None)
        if i is None:
            if row[-1]:
                return None
            continue
        pivots[i] = [v / row[i] for v in row]
    if len(pivots) != n:
        return None
    result = [0] * n
    for i, row in reversed(pivots.items()):
        result[i] = row[-1] - sum(x * y for x, y in zip(row, result))
    return tuple(result)
