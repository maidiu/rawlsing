"""Body and independent material custody. No access to a person's centers."""
from dataclasses import asdict, dataclass, field, replace

from germ import Result, Words
from person import Person


@dataclass
class Body:
    stamina: int = 80
    strain: int = 0
    sensing: bool = True
    access: bool = True
    levels: dict[str, int] = field(default_factory=dict)

    def exert(self, effort, busy=False):
        if not effort or busy or self.stamina < 1:
            return False
        self.stamina -= 1
        return True


@dataclass(frozen=True)
class Trace:
    words: Words
    effort: int
    writer: str
    expires: int | None


class World:
    def __init__(self, *names):
        self.people = {}
        self.bodies = {}
        self.traces: dict[str, Trace] = {}
        self.time = 0
        self.events = []
        self.press = None
        for name in names:
            self.arrive(name)

    def arrive(self, name):
        if name in self.people:
            raise ValueError('duplicate')
        self.people[name] = Person()
        self.bodies[name] = Body()

    def state(self):
        return dict(time=self.time, events=self.events[:],
                    people={n: p.state() for n, p in self.people.items()},
                    bodies={n: asdict(b) for n, b in self.bodies.items()},
                    traces={s: asdict(t) for s, t in self.traces.items()},
                    press=asdict(self.press) if self.press else None)

    def advance(self, duration):
        if type(duration) is not int or duration < 0:
            raise ValueError('duration')
        self.time += duration
        self.traces = {s: t for s, t in self.traces.items()
                       if t.expires is None or self.time < t.expires}

    def step(self, who, v, *, read=None, write=None, duration=1, load=0,
             counter=None, busy=False, proposal=None, substitution=None, delta=None):
        """One encounter, one possible bodily expenditure. A new exertion
        needs another encounter. An interval can contain concurrent sites.
        """
        if (len(v.pulse) > 1 or (v.sample and len(v.sample) != 3)
                or load < 0 or (duration is not None and duration < 1)
                or (substitution is not None and proposal is not None)):
            raise ValueError('material bounds')
        b, p = self.bodies[who], self.people[who]
        # Physical increments in each channel's own units, independent of
        # exertion and perception. Keep both endpoints, never sum across axes.
        shifts = {} if delta is None else delta
        if type(shifts) is not dict or any(
                k not in b.levels or type(d) is not int for k, d in shifts.items()):
            raise ValueError('unknown channel or invalid increment')
        changes = tuple((k, b.levels[k], b.levels[k] + d)
                        for k, d in sorted(shifts.items()) if d)
        before = b.strain
        peak = before + load
        relief = abs(self.traces[counter].effort) if counter in self.traces else 0
        after = max(0, peak - relief)
        if read is not None:
            raw = self.traces.get(read)
            v = replace(v, matter=raw.words if raw else ())
        if not (b.access and b.sensing):
            b.strain = after
            b.levels.update((k, end) for k, _, end in changes)
            self.events.append(dict(time=self.time, who=who, received=False))
            return None
        attempt = p.prepare(v, proposal)
        effort = attempt.motion.effort
        made = b.exert(effort, busy)
        b.strain = after
        b.levels.update((k, end) for k, _, end in changes)
        result = ()
        if v.sample:
            a, slit, z = v.sample
            result = (a, slit + (effort if made else 0), z)
        r = p.settle(attempt, Result(made, (before, peak, after), result, changes))
        public = r.issued
        if substitution is not None and made:
            public = tuple(substitution)
        if made and write is not None:
            expiry = self.time + duration if duration is not None else None
            self.traces[write] = Trace(public, effort, who, expiry)
        self.events.append(dict(time=self.time, who=who, local=r.ref, read=read,
                                write=write if made else None, public=public if write else (),
                                effort=effort if made else 0, replacement=substitution))
        return r


@dataclass
class Sheet:
    supplier: str
    imprint: Words
    delegate: str = ''
    author: str = ''
    product: Words = ()


@dataclass
class Press:
    """The bearer can use open stock. The supplier can also commission
    one impression by a named person and retain custody of that sheet.
    """
    key: str
    stock: dict[str, int]
    fixtures: dict[str, str]
    sheets: list[Sheet] = field(default_factory=list)
    covered: list[str] = field(default_factory=list)

    def controls(self, who):
        return tuple(x for x, use in self.fixtures.items() if x not in self.covered
                     and (self.key == who if use == 'transfer' else self.stock.get(who, 0) > 0))

    def operate(self, w, who, guest, v, **kwargs):
        if guest not in w.people or guest == who:
            raise ValueError('recipient')
        available = self.controls(who)
        r = w.step(who, replace(v, handles=available), **kwargs)
        if not r or len(r.issued) != 1 or r.issued[0] not in available:
            return r
        use = self.fixtures[r.issued[0]]
        if use == 'transfer':
            self.key = guest
        else:
            self.stock[who] -= 1
            self.sheets.append(Sheet(who, r.issued, guest if use == 'commission' else ''))
        return r

    def print(self, w, who, index, v):
        s = self.sheets[index]
        if s.author or who != (s.delegate or self.key):
            return None
        r = w.step(who, replace(v, matter=s.imprint))
        if r and r.issued:
            s.author, s.product = who, r.issued
        return r

    def read(self, w, who, index, v):
        s = self.sheets[index]
        if not s.author or (s.delegate and who not in (s.author, s.supplier)):
            return None
        return w.step(who, replace(v, matter=s.product))
