"""When can someone else's part become a movement of my own?"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'astra_return'), str(ROOT / 'astra_reciprocal')]
import return_kernel
from reciprocal import changes, field, walk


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


class History(return_kernel.History):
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
        means = super().means((k,))
        for r, a in self.shared(c):
            if r.ref in c.exercise:
                for whole, part, rest, refs in self.departures(k, r.view, a, means):
                    if r.issued == rest and set(refs) <= set(r.motion.parents):
                        means.setdefault((part,), []).append(r.ref)
                        yield whole, part, r
                        break

    def means(self, via):
        out = super().means(via)
        for k in via:
            for _, part, r in self.resumed(k):
                out.setdefault((part,), []).append(r.ref)
        return out


class Participation(return_kernel.Participation):
    def solicit(self, g, v):
        ordinary = super().solicit(g, v)
        space, via = field(v), ordinary.via
        if not space or v.handles is not None or v.pulse or not via:
            return ordinary
        bids = []
        if not v.matter and not ordinary.target and not ordinary.contenders:
            # Offer the part I received, leaving the work I once took up.
            for k in via:
                for whole, part, r in g.resumed(k):
                    if set(r.view.milieu) <= set(v.milieu):
                        row = division(space, space.origin, whole, part)
                        if len(row) > len(r.view.beside):
                            bids.append(((space.origin,) + row[:len(r.view.beside)], (r.ref,)))
        elif v.beside and v.matter:
            a = g.adjacent(v)
            if a and not ordinary.target and not ordinary.contenders:
                for k in via:
                    for _, _, rest, refs in g.departures(k, v, a, g.means((k,))):
                        bids.append((rest, refs))
            elif not a and ordinary.target:
                course = changes(space, v.matter)
                for k in via:
                    for whole, part, refs in g.portions(k):
                        if course and course[-1] == whole:
                            row = division(space, v.matter[-1], whole, part)
                            if row and row[-1] == ordinary.target[0]:
                                bids.append((row[:1], refs))
        return self.reach(via, bids) if bids else ordinary


class Participant(return_kernel.Participant):
    def __init__(self):
        super().__init__()
        self.germ = History()
        self.ruh = Participation()
