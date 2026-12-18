"""Material settlement. A stroke costs one beat even when nobody answers."""
from dataclasses import asdict, dataclass, replace
from germ import Act, Breath, Field, Impression, Receipt, Track, View, sign
from person import Person
from press import Press


@dataclass
class Body:
    stamp: str = ''
    stride: int = 1
    stage: int = 0
    stamina: int = 40
    strain: int = 0
    access: bool = True
    sensing: bool = True

    def sense(self, view):
        if not self.access or not self.sensing:
            return None
        if isinstance(view, Breath):
            if len(view.onset) > 1:
                raise ValueError('at most one bodily onset')
            return replace(view, stride=self.stride)
        if not (view.unit or isinstance(view, Field)):
            return None
        return view if self.stage else replace(view, lines=())

    def exert(self, act):
        if self.stamina < 1 or not act:
            return None
        self.stamina -= 1
        return act


def visible(act):
    # No local derivation, private origin or acquired maker crosses the channel.
    return Act(act.delta, act.words, origin='external') if act else None


@dataclass
class Carriage:
    """A sliding screen and opposed clappers on a shaft. Either can be absent."""
    edges: Track = ()
    taps: Track = ()

    def expose(self, v):
        return Field(**vars(v), samples=(self.edges, self.taps))

    def turn(self, d):
        if self.edges:
            left, slit, right = self.edges
            self.edges = left, slit+d, right
        if self.taps:
            a, b = self.taps
            self.taps = a+d, b-d
        return self.edges, self.taps

    def passes(self):
        if self.edges:
            left, slit, right = self.edges
            if slit-left != right-slit:
                return False
        if self.taps:
            return self.taps[0] == self.taps[1]
        return bool(self.edges)


class World:
    def __init__(self, people, sheets=6):
        self.bodies = people
        self.people = {a: Person() for a in people}
        self.germs = {a: p.germ for a, p in self.people.items()}
        self.press = Press(sheets, tuple(people))
        self.events = []
        self.tick = 0
        self.arrivals = {}

    def state(self):
        state = dict(tick=self.tick, events=self.events, stock=self.press.stock,
                    press=self.press.events, admitted=sorted(self.press.admitted),
                    bodies={k: asdict(b) for k, b in self.bodies.items()},
                    histories={k: p.state() for k, p in self.people.items()})
        if self.arrivals:
            state['arrivals'] = dict(self.arrivals)
        return state

    def arrive(self, who, body):
        if who in self.people:
            raise ValueError('cannot replace a person')
        self.bodies[who] = body
        self.people[who] = Person()
        self.germs[who] = self.people[who].germ
        self.arrivals[who] = self.tick + 1

    def beat(self, a, b, left=None, right=None, *, occupied=(), playback=None):
        """One public beat. Only the other party's previous sound can reach me.

        A new performance, including a resumption, has exactly the same
        material standing as any other performance. No privileged join.
        """
        for v in (left, right):
            if v is not None and not isinstance(v, Breath) and (type(v) is not View or len(v.lines) > 2):
                raise ValueError('one channel with at most two local strips')
        previous = self.events[-1] if self.events else {}
        audible = previous.get('public', {})
        event = self._start('beat', a, b)
        if playback is not None:
            audible = event['playback'] = playback
        if occupied:
            event['occupied'] = sorted(occupied)
        event['public'] = {}
        acts = []
        for who, other, raw in ((a, b, left), (b, a, right)):
            body = self.bodies[who]
            view = body.sense(raw) if raw is not None else None
            act = None
            if view is not None:
                person = self.people[who]
                # An earlier live beat predates a new arrival. Playback is present now.
                present = playback is not None or self.arrivals.get(who, 0) < self.tick
                sound = audible.get(other) if present else None
                can_hear = body.stage or isinstance(view, Breath)
                back = (Act(sound['delta'], tuple(sound['words']), origin='external')
                        if sound and can_hear and sound['words'] else None)
                attempt = person.prepare(self.tick, view, back)
                if who not in occupied:
                    act = body.exert(attempt.act)
                person.settle(attempt, act)
                event['received'][who] = self.tick
                if act:
                    event['public'][who] = asdict(visible(act))
            event['acts'][who] = asdict(act) if act else None
            acts.append(act)
        return tuple(acts)

    def _start(self, kind, a, b):
        if a == b:
            raise ValueError('distinct participants required')
        self.tick += 1
        e = dict(tick=self.tick, kind=kind, parties=[a, b], acts={}, received={})
        self.events.append(e)
        return e

    def _try(self, a, view):
        body = self.bodies[a]
        if view is None:
            return None
        act = self.germs[a].move(view)
        if act is None and view.unit and not body.stage and not self.germs[a].register(view):
            # Early spontaneous movement relative to the local moving surface.
            act = Act(body.stride * view.unit, origin='basal')
        return body.exert(act)

    def _land(self, e, a, v, own, incoming, load=0, join=False, after=None):
        body = self.bodies[a]
        e['acts'][a] = asdict(own) if own else None
        before = body.strain
        peak = before + load
        # External compression can displace even a nonparticipant. An
        # independently supplied counterstroke takes weight off the body.
        recoil = -sign(own.delta) * abs(v.unit) if load and own else 0
        relief = abs(incoming.delta) if incoming else 0
        body.strain = max(0, peak - relief)
        if v is None:
            e['received'][a] = None
            return
        back = visible(incoming)
        resumed = None
        if own and back and not recoil:
            # A shared surface lets the actor try a substitution.
            carry = self.germs[a].reprise(v, own, back) if join else Act(
                own.delta, back.words, origin='carry')
            resumed = body.exert(carry)
        r = Receipt(self.tick, v, own, back, (before, peak, body.strain), resumed, recoil)
        if after is not None:
            r = Impression(**vars(r), after=after)
        self.germs[a].receive(r)
        e['received'][a] = r.ref

    def pair(self, a, b, left, right, load=0, *, carriage=None):
        """Concurrent contact. Both strokes are committed before either return."""
        e = self._start('pair', a, b)
        if carriage is not None:
            left = carriage.expose(left)
        e.update(left=asdict(left), right=asdict(right), load=load)
        v, u = self.bodies[a].sense(left), self.bodies[b].sense(right)
        x, y = self._try(a, v), self._try(b, u)
        after, passes = None, True
        if carriage is not None:
            after = carriage.turn(x.delta if x else 0)
            passes = carriage.passes()
            e.update(after=after, passes=passes)
        self._land(e, a, v, x, y if passes else None, load,
                   join=carriage is not None, after=after)
        self._land(e, b, u, y, x if passes else None, join=carriage is not None)
        return x, y

    def reach(self, a, b, left, right):
        """One-way channel b -> a. There is no outgoing channel for a."""
        e = self._start('reach', a, b)
        e.update(left=asdict(left), right=asdict(right))
        u = self.bodies[b].sense(right)
        y = self._try(b, u)
        self._land(e, b, u, y, None)
        v = self.bodies[a].sense(left) if y else None
        self._land(e, a, v, None, y)
        return y

    def trade(self, a, b, left, right, *, proposal=None, generic=None):
        """Serial contact. The second stream for b must actually come from a."""
        v = self.bodies[a].sense(replace(left, thread=self.bodies[b].stamp))
        if a == b or (proposal is not None and generic is not None):
            raise ValueError('one source and two participants')
        packet = None
        if proposal is not None or generic is not None:
            if not v or not self.bodies[a].stage:
                raise ValueError('no access')
            if generic is not None:
                words, origin = tuple(generic), 'external'
            else:
                g = self.germs[a]
                packet = g.packet()
                if not packet or replace(g.receipts[packet['at']].view, thread=self.bodies[b].stamp) != v:
                    raise ValueError('different occasion')
                words, origin = g.propose(proposal), 'proposal'
        e = self._start('trade', a, b)
        e.update(left=asdict(left), right=asdict(right))
        x = self._try(a, v)
        if proposal is not None or generic is not None:
            if packet:
                e.update(packet=packet, proposal=proposal)
            e['expression'] = words
            if x and x.origin == 'trace':
                x = replace(x, words=words, origin=origin, maker=0)
            elif generic is not None and x is None:
                x = self.bodies[a].exert(Act(v.unit, words, origin=origin))
        u = None
        if x and x.words:
            u = self.bodies[b].sense(replace(right, thread=self.bodies[a].stamp,
                                            lines=right.lines[:1]+(x.words,)))
        y = self._try(b, u)
        self._land(e, a, v, x, y, join=True)
        self._land(e, b, u, y, x)
        return x, y

    def read_back(self, a, b, key, left, right):
        """The sheet furnishes a real second operand for a further performance."""
        words = self.press.read(a, key)
        if not words:
            return None
        pair = self.pair(a, b, replace(left, lines=left.lines[:1]+(words,)), right)
        self.events[-1]['sheet'] = key
        return pair[0]

    def publish(self, a, b, left):
        e = self._start('print', a, b)
        v = self.bodies[a].sense(replace(left, thread=self.bodies[b].stamp))
        x = self._try(a, v)
        link = self.germs[a].opening(v, x) if x else None
        key = self.press.print(self.tick, a, x.words, b if link else None) if x and x.words else None
        e.update(link=link, key=key)
        self._land(e, a, v, x, None)
        return key

    def fill(self, b, key, right):
        e = self._start('fill', b, key)
        words = self.press.read(b, key)
        u = self.bodies[b].sense(replace(right, lines=right.lines[:1]+(words,))) if words else None
        y = self._try(b, u)
        done = bool(y and y.words and self.press.fill(self.tick, b, key, y.words))
        e.update(key=key, filled=done, read=words)
        self._land(e, b, u, y, None)
        return done
