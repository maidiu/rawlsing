"""A continuing participant. The predecessors are regression subjects only.

One acquisition history and one solicitation over R102's receipt, gate,
contact, pressure and proposal machinery. The material supplies possible
movements. What in those movements ever mattered is a local question.
"""
from dataclasses import replace
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.extend(str(ROOT / x) for x in ('astra_reciprocal', 'astra_r102'))
from germ import Center, Germ, Motion, fixed, readings, shared_start
from person import Person
from ruh import Ruh
from material import field, changes, walk
from surfaces import facets


def pattern(word):
    """Which differences recur, independent of their material realization?"""
    names = {}
    return tuple(names.setdefault(a, len(names)) for a in word)


def unit(word):
    for n in range(1, len(word)+1):
        if all(x == word[i % n] for i, x in enumerate(word)):
            return word[:n]
    return ()


def division(space, pivot, whole, part):
    """Can repetitions of this difference recover a familiar effect here?"""
    end = space.move(pivot, whole)
    if end is not None:
        row = walk(space, pivot, (part,))
        if end in row[1:]:
            return row[:row.index(end) + 1]
    return ()


def unfinished(v, start, whole):
    before = start.view.matter + start.issued
    space = field(v)
    if not space or not before or not v.beside or before + v.beside != v.matter:
        return
    pivot = before[-1]
    part = space.change(pivot, v.beside[0])
    if part:
        row = division(space, pivot, whole, part)
        n = len(v.beside)
        if row[:n] == v.beside and n < len(row):
            return part, row[n:]


class History(Germ):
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

    def practiced(self, via):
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

    def crossings(self, v, via):
        """Trace a passage I joined, saw done throughout, then began myself.

        The return must move with the changed beginning. Replaying a fixed
        ending can coincide once. A responsive copy can still coincide again.
        """
        for k in via:
            c = self.centers[k]
            shared = tuple(self.shared(c))
            for later, start in shared:
                if start.view.matter or not set(later.view.milieu) <= set(v.milieu):
                    continue
                new = changes(field(later.view), later.view.matter)
                for earlier, part in shared:
                    if (earlier.ref not in start.motion.parents or not part.view.matter
                            or part.view.matter[0] == start.issued[0]
                            or len(part.view.matter + part.issued) != len(start.issued)
                            or not set(earlier.view.milieu) <= set(later.view.milieu)):
                        continue
                    old = changes(field(earlier.view), earlier.view.matter)
                    if not old or new != old:
                        continue
                    for i in c.members:
                        if not earlier.ref < i < start.ref:
                            continue
                        seen = self.history[i]
                        if (earlier.ref in seen.motion.parents and not seen.issued
                                and seen.view.beside == seen.view.matter
                                and set(seen.view.milieu) <= set(v.milieu)):
                            yield part, old, (earlier.ref, i, start.ref, later.ref)

    def portions(self, k):
        """I varied the beginning, received part, and supplied the rest."""
        c = self.centers[k]
        means = self.means((k,))
        for _, refs in self.openings(c):
            for ops, uses in means.items():
                if len(ops) != 1 or min(uses) >= min(refs):
                    continue
                parts = set()
                for i in refs:
                    r = self.history[i]
                    a = self.history[r.motion.parents[0]]
                    if i not in c.exercise or a.ref not in c.exercise or a.view.matter:
                        break
                    fit = unfinished(r.view, a, ops[0])
                    if not fit or r.issued != fit[1]:
                        break
                    parts.add(fit[0])
                else:
                    if len(parts) == 1:
                        yield ops[0], parts.pop(), (*refs, min(uses))

    def departures(self, k, v, a, means):
        """Compare returns to my own movement across changed beginnings."""
        c = self.centers[k]
        space = field(v)
        course = space and changes(space, a.view.matter + a.issued)
        if not course or a.ref not in c.exercise:
            return
        whole = course[-1]
        uses = means.get((whole,), ())
        fit = unfinished(v, a, whole)
        if not fit or not uses:
            return
        for r, b in self.shared(c):
            if (r.ref >= a.ref or min(uses) >= b.ref or b.issued[-1] == a.issued[-1]
                    or not set(r.view.milieu) <= set(v.milieu)):
                continue
            earlier_space = field(b.view)
            old = earlier_space and changes(earlier_space, b.view.matter + b.issued)
            if old and old[-1] == whole:
                earlier = unfinished(r.view, b, whole)
                if earlier and earlier[0] == fit[0]:
                    yield whole, *fit, (a.ref, r.ref, b.ref, min(uses))

    def resumed(self, k):
        # A part I have made my own can itself become the whole at stake
        # in a later exchange. Only earlier exercises can warrant a try.
        c = self.centers[k]
        means = self.practiced((k,))
        for r, a in self.shared(c):
            if r.ref in c.exercise:
                for whole, part, rest, refs in self.departures(k, r.view, a, means):
                    if r.issued == rest and set(refs) <= set(r.motion.parents):
                        means.setdefault((part,), []).append(r.ref)
                        yield whole, part, r
                        break

    def means(self, via):
        out = self.practiced(via)
        for k in via:
            for _, part, r in self.resumed(k):
                out.setdefault((part,), []).append(r.ref)
        return out

    def consumed(self, c, v):
        """A difference I produced has done work in another exercise.

        Recover the incidence when needed. The old event has no knowledge of
        its future use. A visible piece without my subsequent exercise, or
        my exercise on an indistinguishable piece I never made, is insufficient.
        """
        for path, refs in self.paths(c).items():
            arrivals = []
            for i in refs:
                r = self.history[i]
                if i not in c.exercise or len(r.motion.part) != 1:
                    continue
                if r.view.beside != r.motion.part:
                    continue
                arrivals.append(r)
            if not any(r.issued == fixed(path) for r in arrivals):
                continue
            if len({r.motion.part for r in arrivals}) < 2:
                continue
            milieu = set.intersection(*(set(r.view.milieu) for r in arrivals))
            if not milieu.issubset(v.milieu):
                continue
            yield arrivals

    def returns(self, v, via):
        """What might I have to make for a further exercise to be possible?"""
        made = {}
        for k in via:
            for i in self.centers[k].exercise:
                a = self.history[i]
                for mark in a.issued:
                    made.setdefault((a.view.place, mark), set()).add(i)
        for c in self.centers.values():
            if c.closed(v):
                continue
            for uses in self.consumed(c, v):
                ties, witnesses = None, []
                for r in uses:
                    mark, = r.motion.part
                    refs = [i for i in made.get((r.view.place, mark), ()) if i < r.ref]
                    if len(refs) != 1:
                        break
                    a = self.history[refs[0]]
                    features = facets(field(a.view), mark)
                    ties = features if ties is None else ties & features
                    witnesses.extend((a.ref, r.ref))
                else:
                    # A ubiquitous feature could not have picked out that
                    # part of the work. Leave the identification unresolved.
                    if (ties and len(set(witnesses[::2])) > 1 and
                            all(self.distinct(self.history[i], ties) for i in witnesses[::2])):
                        yield ties, tuple(witnesses)

    @staticmethod
    def distinct(a, ties):
        space = field(a.view)
        return sum(ties <= facets(space, mark) for mark in a.issued) == 1


class Participation(Ruh):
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

    def _toward(self, g, v, via, space, rows, means):
        # Seek the condition across *all* exercised ways of moving, including
        # ones redundant for the former undertaking. Do not impute its return.
        bids, parents = [], []
        for constraints, witnesses in g.returns(v, via):
            parents.extend(witnesses)
            for steps, row in rows.items():
                matches = [n for n, mark in enumerate(row, 1)
                           if constraints <= facets(space, mark)]
                if len(matches) == 1:
                    product = (space.origin,) + row[:matches[0]]
                    bids.append((product, (*witnesses, *means[steps])))
        return bids, tuple(dict.fromkeys(parents))

    @staticmethod
    def _whole(bids):
        """A previously exercised stroke can already contain the subdivision."""
        def contains(row, alt):
            remaining = iter(row)
            return all(mark in remaining for mark in alt)

        for row, refs in bids:
            if any(alt[-1] == row[-1] and len(alt) < len(row) and
                   contains(row, alt) for alt, _ in bids):
                continue
            yield row, refs

    def _begin(self, g, v, via, space, rows, means):
        origin = (space.origin,)
        if v.handles is not None:
            if space.origin not in v.handles:
                return []
            return [(origin + row, means[d]) for d, row in rows.items() if row and
                    not any(other and other[0] in row[1:] for other in rows.values())]
        bids, partial, renewed = [], [], {}
        for i, chain in g.prerequisites(v):
            renewed.setdefault(i, []).extend(chain)
        for k in via:
            for r, a in g.shared(g.centers[k]):
                chain = renewed.get(r.ref, ())
                if not chain and not set(r.view.milieu) <= set(v.milieu):
                    continue
                d = unit(changes(field(r.view), r.view.matter))
                n = len(a.view.matter + a.issued) - 1
                if d in rows and len(rows[d]) > n:
                    bids.append((origin + rows[d][:n], (r.ref, a.ref, *means[d], *chain)))
            for whole, part, r in g.resumed(k):
                if set(r.view.milieu) <= set(v.milieu):
                    row = division(space, space.origin, whole, part)
                    n = len(r.view.beside)
                    if len(row) > n:
                        partial.append((origin + row[:n], (r.ref,)))
        for part, course, refs in g.crossings(v, via):
            d = unit(course)
            n = len(part.view.matter)
            if d in rows and len(rows[d]) >= n:
                bids.append((origin + rows[d][:n-1], (part.ref, *refs, *means[d])))
        return bids or partial

    def _join(self, g, v, via, rows, means):
        bids, local = [], []
        for form, roots in g.arrangements(v):
            n = len(form)
            for d, row in rows.items():
                if pattern(tuple(d[j % len(d)] for j in range(n))) == form:
                    target = row[:n]
                    bids.append((target, (*roots, *means[d])))
                    if (set(roots) <= set(means[d]) and target and
                            all(set(g.history[i].view.milieu) <= set(v.milieu) for i in roots)):
                        local.append((target, roots))
        if v.handles is None and local and len({x for x, _ in bids if x}) > 1:
            return self.reach(via, local)
        return self.reach(via, bids)

    def solicit(self, g, v):
        space = field(v)
        if not space:
            return super().solicit(g, v)
        routes = g.routes(v)
        via = tuple(k for k in routes if not g.centers[k].closed(v))
        if routes and not via:
            return Motion(blocked=routes)
        if v.pulse:
            return Motion(v.pulse, via, effort=1)
        if not v.matter or len(v.matter) == 1:
            means = g.means(via)
            rows = {d: walk(space, space.origin, d) for d in means}
            if not v.matter:
                ordinary = self.reach(via, self._begin(g, v, via, space, rows, means))
                if v.handles is None or space.origin in v.handles:
                    bids, claims = self._toward(g, v, via, space, rows, means)
                    if bids:
                        move = self.reach(via, list(self._whole(bids)))
                        options = tuple(dict.fromkeys(ordinary.rivals + tuple(x for x, _ in bids)))
                        return replace(move, rivals=options)
                    if claims and not ordinary.contenders:
                        return replace(ordinary, parents=claims)
                return ordinary
            a = g.adjacent(v)
            if a and a.issued == v.matter:
                return Motion(via=via)
            return self._join(g, v, via, rows, means)

        seq = changes(space, v.matter)
        if not seq:
            return Motion(via=via)
        a = g.adjacent(v)
        seen = a and v.beside and a.view.matter + a.issued + v.beside == v.matter
        course = unit(seq)
        phase = len(seq) % len(course)
        work = walk(space, v.matter[-1], course[phase:] + course[:phase])
        if v.handles is None and v.beside:
            bids = []
            for k in via:
                if seen and not work:
                    for _, _, rest, refs in g.departures(k, v, a, g.means((k,))):
                        bids.append((rest, refs))
                elif not a and work:
                    for whole, part, refs in g.portions(k):
                        if seq[-1] == whole:
                            row = division(space, v.matter[-1], whole, part)
                            if row and row[-1] == work[0]:
                                bids.append((row[:1], refs))
            if bids:
                return self.reach(via, bids)
        if not work:
            parents = (a.ref,) if seen else tuple(g.overtaken(v, via, seq))
            return Motion(via=via, parents=parents)
        base = v.matter[:1]
        contact = seen and a.issued == base and not a.view.matter
        return Motion(work, via, (a.ref,) if contact else (), readings(base, base + seq),
                      base, effort=len(work), compared=not contact)


class Participant(Person):
    def __init__(self):
        self.germ = History()
        self.ruh = Participation()
        self.log = []
