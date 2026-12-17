"""Material settlement. A stroke costs one beat even when nobody answers."""
from dataclasses import asdict, dataclass, replace
from germ import Act, Germ, Receipt, View, sign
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
        if not self.access or not self.sensing or not view.unit:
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


class World:
    def __init__(self, people, sheets=6):
        self.bodies = people
        self.germs = {a: Germ() for a in people}
        self.press = Press(sheets, tuple(people))
        self.events = []
        self.tick = 0

    def state(self):
        return dict(tick=self.tick, events=self.events, stock=self.press.stock,
                    press=self.press.events, admitted=sorted(self.press.admitted),
                    bodies={k: asdict(b) for k, b in self.bodies.items()},
                    histories={k: g.state() for k, g in self.germs.items()})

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
        if act is None and not body.stage and not self.germs[a].register(view):
            # Early spontaneous movement relative to the local moving surface.
            act = Act(body.stride * view.unit, origin='basal')
        return body.exert(act)

    def _land(self, e, a, v, own, incoming, load=0, join=False):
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
        self.germs[a].receive(r)
        e['received'][a] = r.ref

    def pair(self, a, b, left, right, load=0):
        """Concurrent contact. Both strokes are committed before either return."""
        e = self._start('pair', a, b)
        e.update(left=asdict(left), right=asdict(right), load=load)
        v, u = self.bodies[a].sense(left), self.bodies[b].sense(right)
        x, y = self._try(a, v), self._try(b, u)
        self._land(e, a, v, x, y, load)
        self._land(e, b, u, y, x)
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
        u = self.bodies[b].sense(replace(right, thread=self.bodies[a].stamp, lines=right.lines[:1]+(x.words,))) \
            if x and x.words else None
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
