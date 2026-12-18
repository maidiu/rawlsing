"""Local, exact induction of a perceptible difference from its exercise."""
from dataclasses import dataclass, field
from fractions import Fraction


def solve(rows, n):
    """Unique exact affine fit, or no discrimination. No fitted answer on ties."""
    pivots = {}
    for row in rows:
        row = list(map(Fraction, row))
        for i, p in pivots.items():
            if row[i]:
                row = [x-row[i]*y for x, y in zip(row, p)]
        i = next((j for j in range(n) if row[j]), None)
        if i is None:
            if row[-1]:
                return None
            continue
        pivots[i] = [v/row[i] for v in row]
    if len(pivots) != n:
        return None
    result = [0]*n
    for i, row in reversed(pivots.items()):
        result[i] = row[-1] - sum(x*y for x, y in zip(row, result))
    return tuple(result)


@dataclass
class Relation:
    sources: list[int] = field(default_factory=list)
    coefficients: tuple = ()

    def include(self, receipts, ref, channel):
        # Invert the displacements actually traversed on the way into a
        # different exercise. A return alone supplies no such boundary.
        self.sources.append(ref)
        # Once unique, two substitutions suffice. Extra consistent evidence
        # cannot change the solution. A contradiction suspends this route.
        if self.coefficients:
            r = receipts[ref]
            if (self.distance(r.view.samples[channel]) != r.own_act.delta
                    or self.distance(r.after[channel]) != 0):
                self.coefficients = ()
            return
        rows = []
        for i in self.sources:
            r = receipts[i]
            before, after = r.view.samples[channel], r.after[channel]
            if rows and len(before)+2 != len(rows[0]):
                return
            rows.extend([(*before, 1, r.own_act.delta), (*after, 1, 0)])
        # One repeated stroke gives no evidence of variable reach.
        varied = len({receipts[i].own_act.delta for i in self.sources}) > 1
        self.coefficients = (solve(rows, len(rows[0])-1) if varied else None) or ()

    def distance(self, raw):
        if self.coefficients and len(raw)+1 == len(self.coefficients):
            return sum(c*x for c, x in zip(self.coefficients, (*raw, 1)))

    def state(self):
        return dict(sources=list(self.sources), coefficients=list(map(str, self.coefficients)))
