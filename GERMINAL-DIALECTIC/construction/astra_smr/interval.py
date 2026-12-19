"""Extension of R102 for work at measurable intervals.

Paired bounds give the start and available reach on each axis. Matter is the ordered
sequence of marks on it. Beside is the part actually seen being added.
Positions are local readings. Nobody is supplied a maker or a motive.
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1] / 'astra_r102'))
from germ import Center, Germ, Motion, Result, View, fixed, readings, shared_start
from person import Person
from ruh import Ruh


def point(values):
    return '/'.join(map(str, values))


def axes(mark):
    return tuple(map(int, mark.split('/')))


def interval(v):
    return len(v.sample) >= 2 and len(v.sample) % 2 == 0


def positions(start, bounds, step):
    if len(start) != len(step) or not any(step):
        return ()
    row = []
    while True:
        start = tuple(x + d for x, d in zip(start, step))
        if any(not min(a, b) <= x <= max(a, b)
               for x, a, b in zip(start, bounds[::2], bounds[1::2])):
            return tuple(row)
        row.append(point(start))


def spacing(points):
    xs = [axes(mark) for mark in points]
    gaps = {tuple(y-x for x, y in zip(a, b)) for a, b in zip(xs, xs[1:])}
    if len(gaps) == 1 and any(next(iter(gaps))):
        return gaps.pop()


class IntervalCenter(Center):
    """Exercise of a particular material. Crossings need separate evidence."""


class Acquisition(Germ):
    def routes(self, v):
        if not interval(v):
            return tuple(k for k in super().routes(v)
                         if not isinstance(self.centers[k], IntervalCenter))
        return tuple(k for k, c in self.centers.items() if isinstance(c, IntervalCenter)
                     and self.history[k].view.milieu[:1] == v.milieu[:1])

    def receive(self, r):
        if not interval(r.view):
            return super().receive(r)
        # Keep the original R102 exercise, contact, gate and exclusion machinery.
        # One continuation can equip the hand. It cannot yet vary a position.
        m = r.motion
        if not m.via and not m.blocked and r.issued and m.readings:
            self.history[r.ref] = r
            c = self.centers[r.ref] = IntervalCenter((), [])
            for i in m.parents:
                self._attach(c, self.history[i])
            self._attach(c, r)
            return
        super().receive(r)
        for k in m.via:
            c = self.centers[k]
            if self.returned(r) and r.ref not in c.members:
                c.members.append(r.ref)   # an observed consequence, never my exercise

    def perform(self, m, v):
        if interval(v):
            return m.target if m.effort else ()
        return super().perform(m, v)

    def means(self, via):
        """What differences have I reproduced in this material myself?"""
        out = {}
        for k in via:
            c = self.centers[k]
            for i in c.uses:
                r = self.history[i]
                if i in c.exercise and r.issued:
                    d = spacing(r.view.matter[-1:] + r.issued)
                    if d:
                        out.setdefault(d, []).append(i)
        return out

    def chunks(self, v, means):
        # In private work an exercised composite can cover the very moves
        # of a finer exercise. Only suppress exact subdivisions when the
        # larger unit actually fits. Incommensurate movements remain rivals.
        start = v.sample[::2]
        rows = {d: positions(start, v.sample, d) for d in means}
        for d, row in rows.items():
            if not row or any(other and other[0] in row[1:] for other in rows.values()):
                continue
            yield (point(start),) + row, means[d]

    def handovers(self, v):
        """Retain how far a return went when I could go on from it.

        Absolute distances stay with their material. Only the number of
        successive extensions can travel. Two different beginnings must
        actually have elicited this same arrangement.
        """
        for c in self.centers.values():
            if not isinstance(c, IntervalCenter) or c.closed(v):
                continue
            for path, refs in self.openings(c):
                if all(self.history[i].issued and i in c.exercise for i in refs):
                    yield len(fixed(path)), refs

    def last_work(self, v):
        for r in reversed(self.history.values()):
            if r.view.place == v.place and r.issued and r.view.sample == v.sample:
                return r

    def returned(self, r):
        """Did something visibly continue the material through my exercise?"""
        return self.returned_from(r.view, r.motion.parents)

    def returned_from(self, v, parents):
        if not v.beside or not parents:
            return None
        a = self.history[parents[0]]
        if (a.issued and a.view.place == v.place and a.view.sample == v.sample
                and a.view.matter + a.issued + v.beside == v.matter
                and spacing(v.matter)):
            return a


class Current(Ruh):
    @staticmethod
    def _reach(via, candidates):
        # Coexisting claims may agree on a beginning. Do not break a tie
        # between incompatible intervals by their numerical order.
        options = tuple(dict.fromkeys(x for x, _ in candidates if x))
        refs = tuple(dict.fromkeys(i for x, support in candidates if x for i in support))
        start = shared_start(options)
        return Motion(start, via, refs, rivals=options, effort=len(start), contenders=options)

    def _resume(self, g, v, via, means):
        """Recreate the part I supplied before a further movement reached me.

        A starter may solicit a return. A respondent may now have to lay
        down the first mark too. The blank itself supplies neither course.
        """
        start = v.sample[::2]
        bids = []
        for k in via:
            c = g.centers[k]
            for i in c.members:
                r = g.history[i]
                a = g.returned(r)
                if not a or a.ref not in c.exercise:
                    continue
                if not set(r.view.milieu) <= set(v.milieu):
                    continue
                d = spacing(r.view.matter)
                if d not in means:
                    continue
                n = len(a.view.matter + a.issued) - 1
                row = positions(start, v.sample, d)
                if len(row) > n:
                    bids.append(((point(start),) + row[:n], (i, a.ref, *means[d])))
        return self._reach(via, bids)

    def solicit(self, g, v):
        if not interval(v):
            return super().solicit(g, v)
        lo = v.sample[::2]
        via, routes = g.register(v), g.routes(v)
        if routes and not via:
            return Motion(blocked=routes)
        if v.pulse:
            return Motion(v.pulse, via, effort=1)
        means = g.means(via)
        if not v.matter:
            if v.handles is None:
                return self._resume(g, v, via, means)
            if point(lo) in v.handles:
                return self._reach(via, list(g.chunks(v, means)))
            return Motion(via=via)

        # I can carry forward a visible interval even in a finished example
        # set down beside me. Only additions to my actual work are contacts.
        a = g.last_work(v)
        prior = () if a is None else (a.ref,)
        seen = g.returned_from(v, prior) if prior else False
        if len(v.matter) > 1:
            d = spacing(v.matter)
            if not d:
                return Motion(via=via)
            work = positions(axes(v.matter[-1]), v.sample, d)
            if not work:
                return Motion(via=via, parents=prior if seen else ())
            base = v.matter[:1]
            # The variable beginning stays literal. Encode each next
            # displacement in that beginning's frame, not as a new origin.
            relative = base + (f'+{point(d)}',) * (len(v.matter) - 1)
            contact = seen and a.issued == base and not a.view.matter
            return Motion(work, via, prior if contact else (), readings(base, relative),
                          base, effort=len(work), compared=not contact)
        if a and a.issued == v.matter:
            return Motion(via=via)
        bids = []
        for count, roots in g.handovers(v):
            for d, powers in means.items():
                row = positions(axes(v.matter[0]), v.sample, d)
                bids.append((row[:count], (*roots, *powers)))
        return self._reach(via, bids)


class Participant(Person):
    def __init__(self):
        super().__init__()
        self.germ = Acquisition()
        self.ruh = Current()
