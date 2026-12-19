"""Public apparatus for a four-stroke phrase. Both strokes fit at every beat.

A mark is the physical state of the strip after a stroke, not a goal or a
performer's name. Every node is reachable. The short example is furnished.
"""
from dataclasses import dataclass
from itertools import product

from reciprocal import Result, View


@dataclass
class Strip:
    start: str
    row: tuple = ()
    moving: tuple = ()

    def sample(self):
        edges = [self.start]
        for depth in range(4):
            for seq in product('01', repeat=depth):
                node = self.start + ''.join(seq)
                for suffix, act in (('0', 'brush'), ('1', 'strike')):
                    edges.extend((node, act, node + suffix))
        return tuple(edges)

    def put(self, words):
        if words:
            total = self.row + words
            if (total[0] != self.start or len(total) > 5 or any(
                    b not in (a+'0', a+'1') for a, b in zip(total, total[1:]))):
                raise ValueError('unplayable')
            self.row = total
        self.moving = words

    def turn(self, w, who, site, *, onset=False, alone=False, visible=True,
             busy=False, sound='breath'):
        body, p = w.bodies[who], w.people[who]
        if not body.access or not body.sensing:
            self.moving = ()
            return
        v = View((), (), ('room', sound), site, matter=self.row,
                 beside=self.moving if visible else (),
                 pulse=(self.start,) if onset else (),
                 handles=(self.start,) if alone else None, sample=self.sample())
        a = p.prepare(v)
        made = bool(a.words) and body.exert(a.motion.effort, busy)
        self.put(a.words if made else ())
        r = p.settle(a, Result(made, (body.strain,) * 3))
        w.events.append(dict(who=who, site=site, ref=r.ref, heard=v.matter,
                             moving=v.beside, product=self.row))
        return r


def private(w, who, site, start, busy=False):
    return Strip(start).turn(w, who, site, alone=True, busy=busy)


def passage(w, *, repeat=False, joint=True, witness=True, moving=True,
            company='breath', exercise=True, playback=()):
    from studio import OLDER, YOUNG
    earlier = Strip('A')
    earlier.put(('A', 'A0', 'A00' if repeat else 'A01'))
    earlier.turn(w, OLDER, 'study', visible=False)
    skill = private(w, OLDER, 'alone', 'B').issued

    shared = Strip('C')
    shared.turn(w, YOUNG, 'floor', onset=True)
    offer = shared.turn(w, OLDER, 'floor')
    extension = shared.turn(w, YOUNG, 'floor', visible=moving)
    shared.turn(w, OLDER, 'floor', visible=joint)

    later = Strip('D')
    independent = later.turn(w, YOUNG, 'elsewhere', alone=True, busy=not exercise)
    if playback:
        if independent.issued:
            raise ValueError('occupied')
        later.put(playback)
        w.events.append(dict(site='elsewhere', played_back=later.row))
    heard = later.turn(w, OLDER, 'elsewhere', visible=witness, sound=company)
    return dict(skill=skill, offer=offer.issued, extension=extension.issued,
                product=shared.row, independent=independent.issued, heard=heard.view.matter)
