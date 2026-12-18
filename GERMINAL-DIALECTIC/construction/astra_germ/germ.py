"""Acquire a way of working on material by carrying it through other hands.

Only locally available sequences enter. A token can be a word, sound, mark,
etc. Equality and the motor ability to trace an interval are granted.
"""
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from itertools import product
from typing import NamedTuple


Words = tuple[str, ...]


@dataclass(frozen=True)
class Piece:
    words: Words
    # An external trace starts with no local construction. Identically worded
    # products can depend on different acts. These indices are actor-local.
    maker: int = 0
    parents: tuple = ()


def hear(line: str) -> Piece:
    return Piece(tuple(line.split()))


def contacts(a: Words, b: Words):
    """Available points of synchrony, including breaks. No semantic roles."""
    return SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()


def stops(a: Words, b: Words):
    """Two fingers can move singly or stop where the streams meet or part."""
    tracks = [{0, len(a)}, {0, len(b)}]
    for i, j, length in contacts(a, b):
        tracks[0].update((i, i + length))
        tracks[1].update((j, j + length))
    return tuple(sorted(track) for track in tracks)


class Cut(NamedTuple):
    hand: int
    joint: bool
    start: int
    end: int

    def trace(self, lines, tracks):
        line = lines[self.hand]
        points = tracks[self.hand] if self.joint else range(len(line) + 1)
        try:
            return line[points[self.start]:points[self.end]]
        except IndexError:
            return ()


def readings(lines, carried):
    """Invert a witnessed performance. Index both ways from the edges.
    No enumeration of the language of all possible utterances.
    """
    tracks = stops(*lines)
    for hand, line in enumerate(lines):
        for start in range(len(line) - len(carried) + 1):
            end = start + len(carried)
            if line[start:end] != carried:
                continue
            for joint, points in enumerate((range(len(line) + 1), tracks[hand])):
                if start in points and end in points:
                    left, right = points.index(start), points.index(end)
                    for i, j in product((left, left - len(points)), (right, right - len(points))):
                        yield Cut(hand, bool(joint), i, j)


def flow(own, reply, resumed):
    """Follow *one* audible span through a reply into my next exertion.

    Match inside the reply, so equal words elsewhere cannot bridge a gap.
    Material ambiguity remains possible even with exact surface overlap.
    """
    spans = set()
    for _, start, size in contacts(own, reply):
        for offset, _, length in contacts(reply, resumed):
            left, right = max(start, offset), min(start + size, offset + length)
            if left < right:
                spans.add(reply[left:right])
    # A coincident article in two different lines is too little evidence
    # for taking up an entire reply. Require uninterrupted return here.
    return reply if reply in spans else ()


@dataclass
class Weave:
    sources: tuple[int, int]
    paths: set[Cut]
    uses: list[int] = field(default_factory=list)
    varied: bool = False


@dataclass(frozen=True)
class Preparation:
    state: str
    alternatives: tuple[Words, ...]
    result: Piece | None = None


class Exchange:
    """Short-lived working material. A product can take the place of a pair.

    Two hearings supplied separately can start another operation without a
    caller naming it. Closing an exchange clears these particular bindings.
    """
    def __init__(self, person):
        self.person = person
        self.pending = []

    def offer(self, left: Piece, right: Piece):
        attempts = []
        while True:
            attempt = self.person.prepare(left, right)
            attempts.append(attempt)
            if not attempt.result:
                break
            self.pending.append(attempt.result)
            if len(self.pending) < 2:
                break
            left, right = self.pending[-2:]
            if not self.person.can_join(left, right):
                break
            del self.pending[-2:]
        return attempts


class Person:
    def __init__(self):
        self.occasions = []
        self.forms = []

    def can_join(self, left, right):
        return any(form.sources == (left.maker, right.maker) and form.varied
                   for form in self.forms)

    def carry(self, left: Piece, right: Piece, own: Words,
              reply: Words | None, resumed: Words):
        """One actual encounter. A later use can further differentiate a form.

        Familiar variations restrict jointly possible readings. Incompatible
        readings can grow alongside one another. No history is deleted on loss.
        """
        lines = (left.words, right.words)
        sources = (left.maker, right.maker)
        taken = flow(own, reply, resumed) if reply else ()
        index = len(self.occasions)
        self.occasions.append(dict(lines=lines, sources=sources, own=own,
                                   reply=reply, resumed=resumed, taken=taken))
        if not taken:
            return
        paths = set(readings(lines, taken))
        if not paths:
            return
        # A witness compatible with two rivals cannot decide between them.
        matches = [form for form in self.forms
                   if form.sources == sources and form.paths & paths]
        if not matches:
            self.forms.append(Weave(sources, paths, [index]))
        for form in matches:
            form.varied |= self.occasions[form.uses[0]]['taken'] != taken
            form.paths.intersection_update(paths)
            form.uses.append(index)

    def prepare(self, left: Piece, right: Piece) -> Preparation:
        """Re-exercise without a model-supplied list of answers or a goal."""
        sources = (left.maker, right.maker)
        lines = (left.words, right.words)
        tracks = stops(*lines)
        possible = set()
        makers = []
        for number, form in enumerate(self.forms, 1):
            if form.sources != sources:
                continue
            # A literal repetition alone warrants no transport to other matter.
            if not form.varied:
                continue
            possible.update(path.trace(lines, tracks) for path in form.paths)
            makers.append(number)
        choices = tuple(sorted(possible))
        if not makers:
            return Preparation('unformed', ())
        if len(makers) > 1:
            return Preparation('competing', choices)
        if len(choices) != 1 or not choices[0]:
            return Preparation('underdetermined', choices)
        return Preparation('prepared', choices, Piece(choices[0], makers[0], (left, right)))

    def snapshot(self):
        return dict(occasions=self.occasions, forms=[
            dict(sources=form.sources, paths=sorted(form.paths), uses=form.uses, varied=form.varied)
            for form in self.forms])

    @classmethod
    def restore(cls, data):
        person = cls()
        for row in data['occasions']:
            person.occasions.append(dict(lines=tuple(map(tuple, row['lines'])),
                                         sources=tuple(row['sources']),
                                         own=tuple(row['own']),
                                         reply=None if row['reply'] is None else tuple(row['reply']),
                                         resumed=tuple(row['resumed']), taken=tuple(row['taken'])))
        for saved in data['forms']:
            person.forms.append(Weave(tuple(saved['sources']),
                                      {Cut(*p) for p in saved['paths']}, list(saved['uses']),
                                      saved['varied']))
        return person
