"""Two kinds of publicly perceivable movement. Neither includes a history.

The old paired readings are limits on each coordinate. A finite surface
instead exposes an initial position followed by triples (from, act, to).
Both support perceiving a difference and trying that difference elsewhere.
"""
from dataclasses import dataclass


def point(values):
    return '/'.join(map(str, values))


def axes(mark):
    return tuple(map(int, mark.split('/')))


@dataclass(frozen=True)
class Bounds:
    limits: tuple

    @property
    def origin(self):
        return point(self.limits[::2])

    def accepts(self, op):
        return op.startswith('+') and len(axes(op[1:])) * 2 == len(self.limits)

    def move(self, a, op):
        if not self.accepts(op):
            return
        target = tuple(x+d for x, d in zip(axes(a), axes(op[1:])))
        if all(min(lo, hi) <= x <= max(lo, hi)
               for x, lo, hi in zip(target, self.limits[::2], self.limits[1::2])):
            return point(target)

    def change(self, a, b):
        x, y = axes(a), axes(b)
        if len(x) == len(y) == len(self.limits)//2 and x != y:
            return '+' + point(j-i for i, j in zip(x, y))


class Links:
    def __init__(self, sample):
        self.origin = sample[0]
        self.forward, self.back = {}, {}
        for a, op, b in zip(sample[1::3], sample[2::3], sample[3::3]):
            if (a, op) in self.forward or (a, b) in self.back or not op:
                raise ValueError('indistinguishable displacement')
            self.forward[a, op], self.back[a, b] = b, op

    def accepts(self, op):
        return op in self.back.values()

    def move(self, a, op):
        return self.forward.get((a, op))

    def change(self, a, b):
        return self.back.get((a, b))


def field(v):
    s = v.sample
    if s and all(type(x) is str for x in s) and len(s) % 3 == 1:
        return Links(s)
    if s and len(s) % 2 == 0 and all(type(x) is int for x in s):
        return Bounds(s)


def walk(surface, start, steps):
    """Carry a movement as far as the present material allows."""
    found, out = {start}, []
    while steps:
        to = surface.move(start, steps[len(out) % len(steps)])
        if to is None or to in found:
            break
        found.add(to)
        out.append(to)
        start = to
    return tuple(out)


def changes(surface, row):
    if not row or row[0] != surface.origin:
        return ()
    seq = tuple(surface.change(x, y) for x, y in zip(row, row[1:]))
    return seq if all(seq) else ()
