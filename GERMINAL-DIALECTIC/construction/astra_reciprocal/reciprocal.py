"""Exercise, reversal of position, and the changed extent of a contribution."""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1] / 'astra_r102'))
from germ import Center, Germ, Motion, Result, View, fixed, readings, shared_start
from person import Person
from ruh import Ruh
from material import axes, point, field, changes, walk


def pattern(word):
    """Which differences recur, independent of their material realization?"""
    names = {}
    return tuple(names.setdefault(a, len(names)) for a in word)


def unit(word):
    for n in range(1, len(word)+1):
        if all(x == word[i % n] for i, x in enumerate(word)):
            return word[:n]
    return ()


class Acquisition(Germ):
    def routes(self, v):
        # A position can be translated where its actual movements are
        # available. No medium name, identity or first milieu slot.
        space = field(v)
        keys = list(super().routes(v))
        if space:
            for k, c in self.centers.items():
                if k not in keys and field(self.history[k].view) and all(
                        space.accepts(move) for move in c.span[0]):
                    keys.append(k)
        return tuple(keys)

    def receive(self, r):
        m, v = r.motion, r.view
        space = field(v)
        if space and not (m.via or m.blocked) and r.issued and m.readings:
            # A reproducible difference can equip the hand after one
            # exercise. Variation is still required to acquire an opening.
            self.history[r.ref] = r
            c = self.centers[r.ref] = Center((unit(changes(space, v.matter)),), [])
            for i in m.parents:
                self._attach(c, self.history[i])
            self._attach(c, r)
            return
        super().receive(r)
        if space and v.beside and m.parents:
            for k in m.via:
                c = self.centers[k]
                if r.ref not in c.members:
                    c.members.append(r.ref)

    def perform(self, m, v):
        if field(v):
            return m.target if m.effort else ()
        return super().perform(m, v)

    def means(self, via):
        out = {}
        for k in via:
            c = self.centers[k]
            for i in c.uses:
                r = self.history[i]
                surface = field(r.view)
                if i in c.exercise and surface:
                    seq = unit(changes(surface, r.view.matter + r.issued))
                    if seq and len(r.issued) >= len(seq):
                        out.setdefault(seq, []).append(i)
        return out

    def arrangements(self, v):
        # A responsive addition may have been heard, seen, or made in a
        # different material. Preserve its internal differentiation.
        for c in self.centers.values():
            if c.closed(v):
                continue
            for path, refs in self.openings(c):
                if path[0] is None and path.count(None) == 1 and all(
                        i in c.exercise for i in refs):
                    yield pattern(fixed(path)), refs

    def adjacent(self, v):
        for a in reversed(self.history.values()):
            if a.issued and a.view.place == v.place and a.view.sample == v.sample:
                return a

    def shared(self, c):
        """My contribution actually went further in a visible movement."""
        for i in c.members:
            r = self.history[i]
            if not r.view.beside or not r.motion.parents:
                continue
            a = self.history[r.motion.parents[0]]
            if (a.ref in c.exercise and a.view.place == r.view.place
                    and a.view.sample == r.view.sample and a.issued
                    and a.view.matter + a.issued + r.view.beside == r.view.matter):
                yield r, a

    def overtaken(self, v, via, seq):
        # What I once supplied within this passage is now there in the
        # moving whole before I have supplied anything. A still copy, a
        # coincident fragment or a completion I never saw cannot show this.
        if v.beside != v.matter:
            return
        for k in via:
            for r, a in self.shared(self.centers[k]):
                before = changes(field(r.view), r.view.matter)
                if (a.view.matter and r.view.place != v.place
                        and set(r.view.milieu) <= set(v.milieu)
                        and before and seq[:len(before)] == before):
                    yield r.ref

    def prerequisites(self, v):
        """Follow the displaced contribution back into its enabling acts."""
        live = {i for _, refs in self.arrangements(v) for i in refs}
        for c in self.centers.values():
            if c.closed(v):
                continue
            for i in c.members:
                q = self.history[i]
                if (not q.view.matter or q.view.beside != q.view.matter or q.issued
                        or not set(q.view.milieu) <= set(v.milieu) or not field(q.view)):
                    continue
                for r, a in self.shared(c):
                    if r.ref in q.motion.parents:
                        for j in a.motion.parents:
                            if j in live:
                                yield j, (i, r.ref, a.ref)


class Current(Ruh):
    @staticmethod
    def reach(via, bids):
        options = tuple(dict.fromkeys(x for x, _ in bids if x))
        refs = tuple(dict.fromkeys(i for x, support in bids if x for i in support))
        start = shared_start(options)
        return Motion(start, via, refs, rivals=options, effort=len(start), contenders=options)

    def _entrances(self, g, v, via, previous):
        m = super()._entrances(g, v, via, previous)
        if not m or len(m.contenders) < 2:
            return m
        # Differentiate formerly equivalent beginnings only by their own
        # histories of enabling the now independently exercised activity.
        bids = []
        for j, chain in g.prerequisites(v):
            start = g.history[g.history[j].motion.parents[0]]
            # The most recent use of a handle need not be the use through
            # which I grew. A repetition can leave that earlier use intact.
            if (start.issued in m.contenders and start.view.handles
                    and start.issued[0] in start.view.handles
                    and set(start.view.milieu).intersection(v.milieu)
                    and any(j in c.contacts and start.ref in c.exercise
                            and not c.excludes(v, start.issued)
                            for c in (g.centers[k] for k in via))):
                bids.append((start.issued, (j, start.ref, *chain)))
        if not bids:
            return m
        support = self.reach(via, bids)
        return Motion(support.target, via, support.parents, rivals=m.rivals,
                      effort=m.effort, contenders=support.contenders)

    def solicit(self, g, v):
        space = field(v)
        if not space:
            return super().solicit(g, v)
        via, routes = g.register(v), g.routes(v)
        if routes and not via:
            return Motion(blocked=routes)
        if v.pulse:
            return Motion(v.pulse, via, effort=1)
        means = g.means(via)
        rows = {d: walk(space, space.origin, d) for d in means}
        if not v.matter:
            if v.handles is not None:
                # Exact subdivisions are redundant only when the composite fits.
                return self.reach(via, [((space.origin,) + row, means[d])
                    for d, row in rows.items() if row and space.origin in v.handles
                    and not any(other and other[0] in row[1:] for other in rows.values())])
            bids = []
            renewed = {}
            for j, chain in g.prerequisites(v):
                renewed.setdefault(j, []).extend(chain)
            for k in via:
                for r, a in g.shared(g.centers[k]):
                    chain = renewed.get(r.ref, ())
                    if not chain and not set(r.view.milieu) <= set(v.milieu):
                        continue
                    d = unit(changes(field(r.view), r.view.matter))
                    n = len(a.view.matter + a.issued) - 1
                    if d in rows and len(rows[d]) > n:
                        bids.append(((space.origin,) + rows[d][:n], (r.ref, a.ref, *means[d], *chain)))
            return self.reach(via, bids)

        a = g.adjacent(v)
        if len(v.matter) == 1:
            if a and a.issued == v.matter:
                return Motion(via=via)
            bids = []
            for form, roots in g.arrangements(v):
                for d, row in rows.items():
                    n = len(form)
                    if pattern(tuple(d[j % len(d)] for j in range(n))) == form:
                        bids.append((row[:n], (*roots, *means[d])))
            return self.reach(via, bids)

        seq = changes(space, v.matter)
        if not seq:
            return Motion(via=via)
        seen = a and v.beside and a.view.matter + a.issued + v.beside == v.matter
        course = unit(seq)
        # Continue at the reached phase of the shortest compatible movement.
        phase = len(seq) % len(course)
        work = walk(space, v.matter[-1], course[phase:] + course[:phase])
        if not work:
            parents = (a.ref,) if seen else tuple(g.overtaken(v, via, seq))
            return Motion(via=via, parents=parents)
        base = v.matter[:1]
        contact = seen and a.issued == base and not a.view.matter
        return Motion(work, via, (a.ref,) if contact else (), readings(base, base + seq),
                      base, effort=len(work), compared=not contact)


class Participant(Person):
    def __init__(self):
        super().__init__()
        self.germ = Acquisition()
        self.ruh = Current()
