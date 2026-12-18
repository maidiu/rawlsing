"""Two consumers of a single local history of exercise."""
from dataclasses import asdict, dataclass, replace

from germ import Act, Breath, Germ, View, Words
from ruh import Claim, Motion, Ruh


@dataclass(frozen=True)
class Turn:
    ref: int
    view: View | Breath
    heard: Act | None
    act: Act | None
    parent: int = 0
    material: Words = ()
    cut: tuple = ()
    openings: tuple[Claim, ...] = ()

    @property
    def via(self):
        return self.act.via[0], self.act.maker


@dataclass(frozen=True)
class Sound(Turn):
    motion: Motion | None = None


class Person:
    def __init__(self):
        self.germ = Germ()
        self.ruh = Ruh()
        self.turns: dict[int, Turn] = {}

    def state(self):
        state = self.germ.state()
        if self.turns:
            state.update(turns=[asdict(t) for t in self.turns.values()],
                         links=self.ruh.links[:])
        if self.ruh.passages:
            state['passages'] = {k: asdict(p) for k, p in self.ruh.passages.items()}
        return state

    def claims(self, v):
        if not v.lines:
            return ()
        return self.ruh.solicit(self.germ, self.turns, v, v.lines[0])

    def prepare(self, ref, v, heard):
        """No counterpart policy, outcome, source identity or stamina available."""
        if isinstance(v, Breath):
            return self.voice(ref, v, heard)
        g = self.germ
        turn = Turn(ref, v, heard, None)
        if len(v.lines) == 2:
            # Supplied work can also engage an acquired relation. Sharing
            # a motor result does not settle what it opens onto.
            return replace(turn, act=g.move(v), material=v.lines[0],
                           openings=self.claims(v))
        if v.lines:
            if heard:
                # Work on what got through against my own available strip.
                act = g.move(replace(v, lines=(heard.words, v.lines[0])))
                if act and (act.maker or act.origin == 'deviation'):
                    return replace(turn, act=act, material=heard.words,
                                   openings=self.ruh.solicit(g, self.turns, v, heard.words))
                return turn
            openings = self.claims(v)
            starts = {(c.via, c.outer, c.effort) for c in openings}
            if not starts:
                return replace(turn, act=g.move(v))
            if len(starts) != 1:
                return replace(turn, openings=openings)
            via, cut, effort = starts.pop()
            words = v.lines[0]
            act = g.exercise(v, words, (*via, *cut), effort)
            return replace(turn, act=act, material=words, openings=openings)
        prior = next((t for t in reversed(self.turns.values()) if t.act), None)
        if not prior:
            return turn
        live = self.ruh.underway(g, self.turns, v, prior)
        if heard:
            # The actual reply can defeat or change an anticipated division.
            act = g.rework(v, prior.act, heard, {c.via for c in live})
        else:
            choices = {(*c.via, *c.inner) for c in live}
            if len(choices) != 1:
                return turn
            act = g.exercise(v, prior.act.words, choices.pop(), prior.act.delta)
        return replace(turn, act=act, material=prior.act.words, parent=prior.ref)

    def voice(self, ref, v, heard):
        g = self.germ
        t = Sound(ref, v, heard, None)
        if v.onset:
            return replace(t, act=Act(v.stride, v.onset, origin='basal'))
        prior = self.turns.get(ref-1)
        if prior and prior.act:
            live = self.ruh.underway(g, self.turns, v, prior)
            choices = {(*c.via, *c.inner) for c in live}
            if len(choices) == 1:
                act = g.exercise(v, prior.act.words, choices.pop(), prior.act.delta)
                if act:
                    m = self.ruh.offer(g, prior, act, heard)
                    return replace(t, motion=m, act=g.frame(act, m.frame) if m.frame else act)

        m = self.ruh.elicit(ref, self.turns, heard)
        if not m:
            return t
        if m.frame:
            known = g.available_part(v, m.target)
            act = g.frame(known, m.frame) if known else None
        elif m.reprise:
            act = g.available_part(v, m.target, m.reprise)
        else:
            act = g.extend(v, m.target)
        return replace(t, motion=m, act=act)

    def settle(self, attempt, performed):
        if attempt.ref in self.turns or attempt.ref in self.germ.receipts:
            raise ValueError('repeated local event')
        if performed and performed != attempt.act:
            raise ValueError('foreign performance')
        t = replace(attempt, act=performed)
        if performed and performed.maker and t.material and len(performed.via) == 1:
            t = replace(t, cut=self.germ.margins(t.material, performed.words))
        self.germ.acquire(t)
        self.ruh.incorporate(t, self.turns)
        self.turns[t.ref] = t
        return t

    def log(self):
        # Never supply a claim, parent, acquired capability or issued words.
        for t in self.turns.values():
            yield t.ref, dict(beat=t.ref, view=asdict(t.view),
                              heard=asdict(t.heard) if t.heard else None,
                              performed=t.act is not None)

    @classmethod
    def replay(cls, log):
        person = cls()
        for event in log:
            if 'beat' not in event:
                person.germ.ingest([event])
                continue
            v, h = event['view'], event['heard']
            if 'onset' in v:
                view = Breath(tuple(v['onset']), v['stride'], tuple(v['milieu']))
            else:
                view = View(tuple(v['x']), tuple(v['y']), tuple(v['milieu']),
                            tuple(map(tuple, v['lines'])), v['thread'])
            heard = Act(h['delta'], tuple(h['words']), origin='external') if h else None
            attempt = person.prepare(event['beat'], view, heard)
            if event['performed'] and not attempt.act:
                raise ValueError('unsupported performance')
            person.settle(attempt, attempt.act if event['performed'] else None)
        return person
