"""A bounded DUNYĀ. Tools, time, visible work, claims and cash stay here."""
from dataclasses import asdict, dataclass
import json
from pathlib import Path

from interval import Participant, Result, View, point, axes
from world import Body, World

ROOT = Path(__file__).resolve().parent
FAC = json.loads((ROOT / 'source.json').read_bytes())
DATA = json.loads((ROOT / 'scene.json').read_bytes())
S, M, R = (DATA['actors'][k] for k in ('SALWA', 'MARIAM', 'RIMA'))
CLOTH, PAGE = (DATA['surfaces'][k] for k in ('cloth', 'page'))
ORDER = DATA['order']


@dataclass
class Surface:
    medium: str
    origin: int
    length: int
    marks: tuple = ()
    moving: tuple = ()

    @property
    def bounds(self):
        if self.medium == PAGE:
            # Two trays. The left has room for 99 counters. No total is given.
            return (self.origin, 99, self.length, 0)
        return (self.origin, self.origin + self.length)

    def apply(self, words):
        seq = self.marks + words
        xs = tuple(axes(mark) for mark in seq)
        if not words or xs[0] != self.bounds[::2]:
            raise ValueError('starting point')
        for a, b in zip(xs, xs[1:]):
            if self.medium == PAGE:
                if not (len(b) == 2 and b[0] > a[0] and b[0] <= 99
                        and b[1] >= 0 and a[1]-b[1] == b[0]-a[0]):
                    raise ValueError('counter conservation')
            elif not (len(b) == 1 and a[0] < b[0] <= self.bounds[1]):
                raise ValueError('pin outside the cloth')
        self.marks, self.moving = seq, words

    def view(self, site, company, begin, private, moving):
        initial = point(self.bounds[::2])
        return View(self.bounds[0:2], (0, 0), (self.medium,) + company, site,
                    matter=self.marks, beside=self.moving if moving else (),
                    pulse=(initial,) if begin and not self.marks else (),
                    handles=(initial,) if private else None, sample=self.bounds)


class House(World):
    def arrive(self, name):
        if name in self.people:
            raise ValueError('duplicate')
        self.people[name] = Participant()
        self.bodies[name] = Body()

    def __init__(self):
        super().__init__(S, M, R)
        self.surfaces = {}
        self.owner = S
        self.access = {S, M}  # historical agreement
        self.purses = {S: 0, M: 0, R: 0}
        self.house = 0
        self.claims = []
        self.window({a: 240 for a in self.people})

    def window(self, minutes=None, machine=None):
        if minutes is None:
            minutes = {DATA['actors'][a]: t for a, t in DATA['window'].items()}
        if set(minutes) != set(self.people) or min(minutes.values()) < 0:
            raise ValueError('bad allocation')
        self.free = minutes.copy()
        self.machine = FAC['machine'] if machine is None else min(machine, FAC['machine'])
        if self.machine < 0:
            raise ValueError('negative capacity')
        self.events.append(dict(window=minutes.copy(), machine=self.machine, at=self.time))

    def state(self):
        return dict(super().state(), surfaces={k: asdict(v) for k, v in self.surfaces.items()},
                    owner=self.owner, access=sorted(self.access), free=self.free.copy(),
                    machine=self.machine, purses=self.purses.copy(), house=self.house,
                    claims=[dict(c) for c in self.claims])

    def lay(self, name, medium, start, length):
        if name in self.surfaces or length < 1:
            raise ValueError('surface')
        self.surfaces[name] = Surface(medium, start, length)
        return self.surfaces[name]

    def spend(self, actor, cost):
        if cost < 0 or self.free[actor] < cost:
            raise ValueError('time')
        self.free[actor] -= cost

    def turn(self, actor, site, company=(), *, begin=False, private=False,
             moving=True, cost=None, machine=False):
        s, p, body = self.surfaces[site], self.people[actor], self.bodies[actor]
        if not body.sensing or not body.access:
            self.events.append(dict(site=site, actor=actor, received=False))
            return None
        v = s.view(site, company, begin, private, moving)
        a = p.prepare(v)
        minutes = len(a.words) if cost is None else cost
        if minutes < 0 or (a.words and not minutes):
            raise ValueError('unpriced exercise')
        blocked = minutes > self.free[actor] or (machine and
                  (actor not in self.access or minutes > self.machine))
        made = bool(a.words) and body.exert(a.motion.effort, blocked)
        s.moving = ()  # the product remains after the movement passes
        if made:
            s.apply(a.words)
            self.spend(actor, minutes)
            if machine:
                self.machine -= minutes
        r = p.settle(a, Result(made, (body.strain,) * 3))
        self.events.append(dict(site=site, actor=actor, ref=r.ref, saw=v.matter,
                                issued=r.issued, minutes=minutes if made else 0,
                                machine=self.machine))
        return r

    def piece(self, actor, site, *, slip=0):
        """A displaced pin can spoil an actual exercise. Rework costs time."""
        surface = self.lay(site, CLOTH, 0, ORDER['length'])
        r = self.turn(actor, site, private=True, machine=True, cost=ORDER['minutes'])
        if not r or not r.issued:
            return False
        if slip:
            surface.marks = (surface.marks[0], str(int(surface.marks[1]) + slip),
                             *surface.marks[2:])
        gap = DATA['apprentice'][0][2]
        accepted = tuple(map(int, surface.marks)) == tuple(range(0, surface.length + 1, gap))
        if accepted:
            terms = FAC['terms'][actor.upper()]
            self.claims.append(dict(by=actor, site=site, due=self.time + terms['lag'],
                                    gross=ORDER['fee'], paid=False))
        self.events.append(dict(site=site, accepted=accepted))
        return accepted

    def wait(self, days):
        self.advance(days)
        for claim in self.claims:
            if claim['paid'] or claim['due'] > self.time:
                continue
            who, gross = claim['by'], claim['gross']
            remainder = gross
            for share in FAC['terms'][who.upper()]['shares']:
                amount = (remainder if share.get('remainder') else
                          gross * share['numerator'] // share['denominator'])
                if share['account'] == 'house':
                    self.house += amount
                else:
                    self.purses[who] += amount
                remainder -= amount
            if remainder:
                raise ValueError('balance')
            claim['paid'] = True

    def calculate(self, actor, site, operands):
        """Add by transferring actual packets, counting the remainder singly."""
        x, y = operands
        s = self.lay(site, PAGE, x, y)
        a = self.people[actor].prepare(s.view(site, (), False, True, False))
        cost = 5 + len(a.words) - 1 if a.words else 0
        r = self.turn(actor, site, private=True, cost=cost)
        if r and r.issued:
            left, right = axes(s.marks[-1])
            answer = left
            for _ in range(right):
                answer += 1
        else:
            cost = 8 + (x+y) // 2
            if self.free[actor] < cost:
                return None
            self.spend(actor, cost)
            answer = sum(1 for pile in operands for _ in range(pile))
        self.events.append(dict(site=site, actor=actor, operands=operands, answer=answer,
                                minutes=cost, marks=s.marks))
        return answer, cost
