"""When can an earlier division of work be varied from the other side?"""
from reciprocal import Acquisition, Current, Participant as Prior, changes, field, unit, walk


class History(Acquisition):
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


class Participation(Current):
    def solicit(self, g, v):
        ordinary = super().solicit(g, v)
        space = field(v)
        if (not space or v.handles is not None or v.pulse or not ordinary.via):
            return ordinary

        means = g.means(ordinary.via)
        if not v.matter:
            bids = []
            for part, course, refs in g.crossings(v, ordinary.via):
                movement = unit(course)
                if movement not in means:
                    continue
                row = walk(space, space.origin, movement)
                # The part once placed before me is now another beginning
                # I can furnish, leaving room for what I used to supply.
                length = len(part.view.matter)
                if len(row) >= length:
                    bids.append(((space.origin,) + row[:length-1],
                                 (part.ref, *refs, *means[movement])))
            if bids:
                return self.reach(ordinary.via, [(x, ordinary.parents)
                                  for x in ordinary.contenders] + bids)

        if len(v.matter) == 1 and len(ordinary.contenders) > 1:
            # Among rival means, which did I exercise through these very
            # exchanges when I occupied the position now in front of me?
            bids = []
            for form, refs in g.arrangements(v):
                if not all(set(g.history[i].view.milieu) <= set(v.milieu) for i in refs):
                    continue
                for movement, uses in means.items():
                    if set(refs) <= set(uses):
                        target = walk(space, space.origin, movement)[:len(form)]
                        if target in ordinary.contenders:
                            bids.append((target, refs))
            if bids:
                return self.reach(ordinary.via, bids)
        return ordinary


class Participant(Prior):
    def __init__(self):
        super().__init__()
        self.germ = History()
        self.ruh = Participation()
