"""Relate my productive exercises through what actually came back.

Local references only. A power in Germ can exist without any such relation.
Conversely a relation can expose a place I have no power to work alone.
"""
from dataclasses import dataclass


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

    def incorporate(self, turn, history):
        # The *performed product* must have become the material of another
        # exercise. Equal marks made afresh have no such local genealogy.
        if turn.cut and turn.parent and turn.heard and history[turn.parent].cut:
            self.links.append(turn.ref)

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
