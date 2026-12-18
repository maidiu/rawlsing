"""Relate my productive exercises through what actually came back.

Local references only. A power in Germ can exist without any such relation.
Conversely a relation can expose a place I have no power to work alone.
"""
from dataclasses import dataclass

from germ import Breath, Words


@dataclass(frozen=True)
class Motion:
    source: int
    target: Words
    frame: Words = ()
    reprise: int = 0
    circuit: tuple[int, ...] = ()


@dataclass(frozen=True)
class Passage:
    first: int
    edge: Words
    extent: Words
    further: Words
    own: bool


def between(edge, sound):
    n = len(edge)
    if n and sound[:n] == sound[-n:] == edge:
        return sound[n:-n]
    return ()


def begins(part, whole):
    return bool(part and whole[:len(part)] == part)


@dataclass(frozen=True, order=True)
class Claim:
    via: tuple[int, int]
    outer: tuple[int, int]
    inner: tuple[int, int]
    effort: int
    ready: bool


def edges(words, cut):
    left, right = cut
    return words[left-1], words[-right]


def joints(source, first, second):
    """Which margins of one exercise met which margins of its continuation?"""
    nested = source[first[0]:len(source)-first[1]]
    return frozenset((i, j) for i, a in enumerate(edges(source, first))
                     for j, b in enumerate(edges(nested, second)) if a == b)


class Ruh:
    def __init__(self):
        self.links: list[int] = []
        self.passages: dict[int, Passage] = {}

    def incorporate(self, turn, history):
        # The *performed product* must have become the material of another
        # exercise. Equal marks made afresh have no such local genealogy.
        if turn.cut and turn.parent and turn.heard and history[turn.parent].cut:
            self.links.append(turn.ref)
        if isinstance(turn.view, Breath):
            self._passage(turn, history)

    def offer(self, germ, prior, act, heard):
        """Can a contribution open and close my own work?

        Seek an actually traversed circle, e.g. AB, BC, CA. Each second
        part came from outside and was taken up in my own resumed work.
        A bag of the same pairs in another order gives no such movement.
        """
        if heard:
            k, maker = prior.via
            chain = {}
            last = None
            for i in germ.centers[k].members:
                r = germ.receipts[i]
                joint = r.resumed
                if not (joint and k in joint.via and joint.maker == maker
                        and r.own_act and r.own_act.words and r.else_return and r.else_return.words
                        and joint.words == r.own_act.words + r.else_return.words):
                    continue
                a, b = r.own_act.words, r.else_return.words
                if last != (i-1, a):
                    chain.clear()
                chain[a] = i
                if b in chain and b != a:
                    refs = tuple(range(chain[b], i+1))
                    return Motion(prior.ref, act.words, heard.words, circuit=refs)
                last = i, b
        return Motion(prior.ref, act.words)

    def _passage(self, t, history):
        # The same three sounds can be received from either position.
        # I need the other's actual further contribution even if I cannot
        # perform again. A merely expected contribution never closes this path.
        first = history.get(t.ref-2)
        if not first:
            return
        for own, a, mid, b in ((True, first.act, t.heard, t.act),
                                (False, first.heard, first.act, t.heard)):
            if a and mid and b and a.words != b.words:
                f = between(a.words, mid.words)
                if begins(b.words, f):
                    self.passages[t.ref] = Passage(first.ref, a.words, f, b.words, own)
                    return

    def elicit(self, ref, history, heard):
        # A return of my own movement can expose a passage for the very
        # first time. No previous competence or store of links is required.
        prior = history.get(ref-2)
        if heard and prior and prior.act:
            gap = between(prior.act.words, heard.words)
            if gap:
                return Motion(prior.ref, gap)

        if heard:
            # Another's actual contribution can displace the margins of
            # what I am doing. No access to their uptake or intention.
            if prior and prior.act and isinstance(prior.view, Breath) and prior.motion:
                f = between(prior.motion.frame, prior.act.words)
                if (begins(heard.words, f) and len(heard.words) < len(f)
                        and heard.words != prior.motion.frame):
                    return Motion(prior.ref, f, heard.words)

            # Recover an occasion from either end. Only varied, actually
            # traversed margins let a new sound take an earlier one's place.
            bindings = {}
            for i, p in self.passages.items():
                bindings.setdefault(p.extent, {})[p.edge] = i
            fits = []
            for f, edges in bindings.items():
                if heard.words in edges:
                    fits.append(Motion(edges[heard.words], f, heard.words))
                elif len(edges) > 1 and len(heard.words) in {len(e) for e in edges}:
                    fits.append(Motion(max(edges.values()), f, heard.words))
            if len(fits) == 1:
                return fits[0]
        else:
            # I have gone further through a return, but not to the end.
            # Re-exercise the earlier contribution that drew that return.
            last = next((t for t in reversed(history.values()) if t.act), None)
            if last and last.ref < ref-1 and last.ref in self.passages:
                p = self.passages[last.ref]
                if (p.own and begins(p.edge, p.further)
                        and len(p.further) < len(p.extent)):
                    return Motion(last.ref, p.edge, reprise=p.first)

    def underway(self, germ, history, view, prior):
        """Which relations still reach this performance? An old intention
        cannot stand in for an operative relation or license a blocked path.
        """
        if not prior.cut or not prior.openings:
            return ()
        live = self.solicit(germ, history, view, prior.material)
        return tuple(c for c in live
                     if c.via == prior.via and c.outer == prior.cut)

    def solicit(self, germ, history, view, words):
        # Differentiate the former circumstances lazily. Repeated exercises
        # can dissolve an incidental correspondence. Contraries coexist.
        shared = {}
        for ref in self.links:
            last = history[ref]
            first = history[last.parent]
            tie = joints(first.material, first.cut, last.cut)
            key = (first.via, first.cut, last.cut, first.act.delta)
            shared[key] = shared.get(key, tie) & tie

        claims = set()
        for (via, outer, _, effort), tie in shared.items():
            if not tie or not germ.available(*via, view):
                continue
            inside = words[outer[0]:len(words)-outer[1]]
            if len(inside) < 3:
                continue
            # Only a contact carried on both sides can locate the new span.
            # Neither its width nor its offsets need have been performed.
            margins = edges(words, outer)
            locations = []
            for side in (0, 1):
                marks = {margins[i] for i, j in tie if j == side}
                locations.append([n for n, m in enumerate(inside) if {m} == marks])
            for i in locations[0]:
                for j in locations[1]:
                    if j > i+1:
                        inner = (i+1, len(inside)-j)
                        claims.add(Claim(via, outer, inner, effort,
                                         (*via, *inner) in germ.powers()))
        return tuple(sorted(claims))
