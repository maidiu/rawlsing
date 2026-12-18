"""One local history. Only the outside can deliver a Receipt."""
from dataclasses import asdict, dataclass, field, replace
from difflib import SequenceMatcher
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from astra_germ.germ import Person as Workspace, Piece, flow
from relation import Relation

Words = tuple[str, ...]
Track = tuple[int, ...]
Span = tuple[tuple[int, int, int | None], ...]


def digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(',', ':')).encode()).hexdigest()


def sign(x):
    return (x > 0) - (x < 0)


@dataclass(frozen=True)
class View:
    x: Track
    y: Track
    milieu: Words
    lines: tuple[Words, ...] = ()
    thread: str = ''

    @property
    def unit(self):
        return next((b-a for a, b in zip(self.x, self.x[1:]) if b != a), 0)

    @property
    def shape(self) -> Span:
        # Relative direction, reversal in the first stream, relative growth.
        last = 0
        out = []
        for a, b, c, d in zip(self.x, self.x[1:], self.y, self.y[1:]):
            dx, dy = b-a, d-c
            if dx or dy:
                out.append((sign(dx*dy), sign(dx*last), sign(abs(dy)-abs(dx))))
                last = dx or last
        return tuple(out)

    @property
    def marks(self):
        return sum(self.lines, ())


@dataclass(frozen=True)
class Act:
    delta: int
    words: Words = ()
    via: tuple[int, ...] = ()
    maker: int = 0
    origin: str = 'trace'


@dataclass(frozen=True)
class Breath:
    """An acoustic interval. A bodily onset can occur without a score."""
    onset: Words = ()
    stride: int = 1
    milieu: Words = ()


@dataclass(frozen=True)
class Receipt:
    ref: int
    view: View
    own_act: Act | None
    else_return: Act | None
    body_shift: Track
    resumed: Act | None = None
    recoil: int = 0


@dataclass(frozen=True)
class Field(View):
    """Simultaneous raw sensory arrays. An empty array is out of reach."""
    samples: tuple[Track, ...] = ()


@dataclass(frozen=True)
class Impression(Receipt):
    after: tuple[Track, ...] = ()


@dataclass
class Gate:
    cause: int
    cue: Words
    exceptions: dict[int, Words] = field(default_factory=dict)

    def closes(self, v):
        return set(self.cue) <= set(v.milieu) and not any(
            set(x) <= set(v.milieu) for x in self.exceptions.values())


@dataclass
class Center:
    span: Span
    members: list[int]
    gates: list[Gate] = field(default_factory=list)
    work: Workspace = field(default_factory=Workspace)
    bonds: dict[str, list[int]] = field(default_factory=dict)
    relations: dict[tuple[int, int], Relation] = field(default_factory=dict)

    def state(self):
        active = [dict(maker=m, channel=j, **rel.state())
                  for (m, j), rel in sorted(self.relations.items())]
        state = dict(span=self.span, members=self.members, gates=[asdict(g) for g in self.gates],
                     work=self.work.snapshot(), bonds=self.bonds)
        if active:
            state['relations'] = active
        return state


def common(a, b):
    # Coexercised movement can vary in gain. Keep every gain distinction
    # that did NOT vary at the corresponding place in these encounters.
    left, right = tuple(t[:2] for t in a), tuple(t[:2] for t in b)
    i, j, n = SequenceMatcher(None, left, right, autojunk=False).find_longest_match()
    if n < 3 or not any(t[1] < 0 for t in left[i:i+n]):
        return ()
    return tuple((x, y, gain if gain == b[j+k][2] else None)
                 for k, (x, y, gain) in enumerate(a[i:i+n]))


def separate(cues, contrasts):
    """Inclusion-smallest positive conjunction. Don't settle ties by spelling."""
    for n in range(1, min(3, len(cues))+1):
        fits = [s for s in combinations(sorted(set(cues)), n)
                if all(not set(s) <= set(c) for c in contrasts)]
        if fits:
            return fits[0] if len(fits) == 1 else ()
    return ()


class Germ:
    def __init__(self):
        self.receipts: dict[int, Receipt] = {}
        self.seeds: list[int] = []
        self.centers: dict[int, Center] = {}
        self.spent: set[str] = set()
        self.version = 0
        self.last_turn = 0
        self.cuts: dict[tuple[int, ...], dict[int, Words]] = {}
        self.phrasing: dict[int, Act] = {}

    def state(self):
        state = dict(receipts=[asdict(r) for r in self.receipts.values()],
                     seeds=self.seeds, centers={k: c.state() for k, c in self.centers.items()},
                     spent=sorted(self.spent), version=self.version)
        if self.last_turn:
            state['last_turn'] = self.last_turn
        if self.cuts:
            state['cuts'] = [(key, self.cuts[key]) for key in sorted(self.cuts)]
        if self.phrasing:
            state['phrasing'] = {ref: asdict(m) for ref, m in self.phrasing.items()}
        return state

    def powers(self):
        # Repeating a single fragment never warrants independent transport.
        return tuple(key for key, uses in sorted(self.cuts.items())
                     if len(set(uses.values())) > 1)

    def acquire(self, t):
        # A silent expectation, outside performance or unaided repetition
        # cannot teach the operation exercised here with another hand.
        if t.cut and t.heard and t.parent:
            self.cuts.setdefault((*t.via, *t.cut), {})[t.ref] = t.act.words
        if isinstance(t.view, Breath) and t.act and t.motion:
            # Only the executed part. Never file the length of a heard
            # passage, or its unperformed tail, as a power.
            n = len(t.motion.frame)
            actual = t.act.words[n:len(t.act.words)-n]
            self.phrasing[t.ref] = replace(t.act, words=actual)
        self.last_turn = t.ref
        self.version += 1

    def extend(self, v, material):
        # One new onset can join a previously articulated unit in a breath.
        size = max((len(a.words) for a in self.phrasing.values()
                    if material[:len(a.words)] == a.words
                    and all(self.available(k, a.maker, v) for k in a.via)), default=0)
        return Act(v.stride, material[:size+1], origin='extend')

    def available_part(self, v, words, ref=0):
        for i, act in reversed(self.phrasing.items()):
            if ref and i != ref:
                continue
            if act.words == words and all(self.available(k, act.maker, v) for k in act.via):
                return act

    @staticmethod
    def frame(act, margin):
        # A performed passage can take a received sound on either side.
        return replace(act, words=margin + act.words + margin, origin='frame')

    def rework(self, v, source, heard, carried):
        """Use an actual return as the other hand on my earlier product."""
        if not source or not heard or not heard.words:
            return None
        act = self.move(replace(v, lines=(source.words, heard.words)))
        if act:
            return act if act.maker and act.words == heard.words else None
        # A different route into the same acquired operation. The earlier
        # movement can be absent now. Still work on what actually reached me.
        if len(carried) == 1:
            k, maker = next(iter(carried))
            result = self.centers[k].work.prepare(Piece(source.words), Piece(heard.words)).result
            if result and result.maker == maker and result.words == heard.words:
                return Act(source.delta, result.words, (k,), maker, 'rework')
        return None

    @staticmethod
    def margins(whole, part):
        # Locate an actually re-exercised span. Reject ambiguous origins.
        hits = [i for i in range(len(whole)-len(part)+1)
                if whole[i:i+len(part)] == part]
        if part and len(hits) == 1 and 0 < hits[0] < len(whole)-len(part):
            return hits[0], len(whole)-hits[0]-len(part)
        return ()

    def available(self, k, maker, v):
        c = self.centers.get(k)
        return bool(c and 0 < maker <= len(c.work.forms)
                    and c.work.forms[maker-1].varied
                    and not any(g.closes(v) for g in c.gates))

    def exercise(self, v, words, key, effort):
        """A proposed division of the material is insufficient to perform it."""
        k, maker, left, right = key
        if key in self.powers() and self.available(k, maker, v):
            part = words[left:len(words)-right]
            if part:
                return Act(effort, part, (k,), maker, 'exercise')

    @classmethod
    def replay(cls, log):
        g = cls()
        g.ingest(log)
        return g

    def ingest(self, log):
        for event in log:
            if 'take' in event:
                self.propose(event)
                continue
            raw = event['view']
            v = View(tuple(raw['x']), tuple(raw['y']), tuple(raw['milieu']),
                     tuple(map(tuple, raw['lines'])), raw['thread'])
            if 'samples' in raw:
                v = Field(**vars(v), samples=tuple(map(tuple, raw['samples'])))

            def act(key):
                a = event[key]
                return a and Act(a['delta'], tuple(a['words']), tuple(a['via']),
                                 a['maker'], a['origin'])
            r = Receipt(event['ref'], v, act('own_act'), act('else_return'),
                        tuple(event['body_shift']), act('resumed'), event['recoil'])
            if 'after' in event:
                r = Impression(**vars(r), after=tuple(map(tuple, event['after'])))
            self.receive(r)

    def _differences(self, c, v):
        for (maker, channel), rel in c.relations.items():
            if (channel < len(v.samples) and maker <= len(c.work.forms)
                    and c.work.forms[maker-1].varied):
                distance = rel.distance(v.samples[channel])
                if distance is not None:
                    yield distance

    def _routes(self, v):
        for k, c in self.centers.items():
            gate = next((g for g in reversed(c.gates) if g.closes(v)), None)
            guided = bool(v.unit and common(c.span, v.shape) == c.span)
            # Even a closed channel can call up a recoil from its raw cue.
            # Do not recover a positive relation through a closed entrance.
            if gate:
                if guided:
                    yield k, gate, ()
                continue
            pull = tuple(self._differences(c, v)) if isinstance(v, Field) else ()
            if guided or pull:
                yield k, None, pull

    def differences(self, v):
        return {k: tuple(map(str, pull)) for k, gate, pull in self._routes(v) if pull}

    def register(self, v):
        return tuple(k for k, gate, _ in self._routes(v) if gate is None)

    def _operands(self, v, k):
        if v.lines or not isinstance(v, Field) or not self.receipts:
            return v.lines
        # Only the last still-carried transformation can supply its own
        # material. Use what passed through my work, never the other's intent.
        last = self.receipts[next(reversed(self.receipts))]
        if last.resumed and k in last.resumed.via and k in self.register(last.view):
            return last.else_return.words, last.own_act.words
        return ()

    def move(self, v):
        routes = list(self._routes(v))
        deviations = [self.receipts[g.cause] for _, g, _ in routes if g]
        if deviations:
            d = deviations[-1]
            return Act(d.recoil * v.unit // d.view.unit, via=(d.ref,), origin='deviation')
        if not routes:
            return None
        # Ambiguity is possible, including within a single shared relation.
        alternatives = set()
        for k, _, pull in routes:
            if pull:
                if any(d.denominator != 1 for d in pull):
                    return None
                alternatives.update(map(int, pull))
                continue
            c = self.centers[k]
            for ref in c.members:
                r = self.receipts[ref]
                if r.view.unit and common(c.span, r.view.shape) == c.span:
                    alternatives.add(r.own_act.delta * v.unit // r.view.unit)
        if len(alternatives) != 1 or 0 in alternatives:
            return None
        products = set()
        for k, _, _ in routes:
            lines = self._operands(v, k)
            if len(lines) == 2:
                p = self.centers[k].work.prepare(*map(Piece, lines))
                if p.result:
                    products.add((p.result.words, p.result.maker))
                elif p.state != 'unformed':
                    return None
        if not v.unit and not products:
            return None
        if len(products) > 1:
            return None
        words, maker = next(iter(products), (v.lines[0] if v.lines else (), 0))
        return Act(alternatives.pop(), words, self.register(v), maker)

    def _link(self, r):
        # Raw episodes can first become mutually operative at a later meeting.
        spans = [(common(self.receipts[i].view.shape, r.view.shape), i) for i in self.seeds]
        if not spans:
            return
        span, i = max(spans, key=lambda pair: len(pair[0]))
        if span:
            self.centers[i] = Center(span, [i, r.ref])
            self.seeds.remove(i)

    def receive(self, r: Receipt):
        if r.ref in self.receipts or not (r.view.unit or isinstance(r, Impression)):
            raise ValueError('duplicate or motionless input')
        self.version += 1
        self.receipts[r.ref] = r
        v = r.view
        routes = list(self._routes(v))
        engaged = r.own_act and r.else_return and r.resumed
        if not routes and engaged and not r.recoil and v.unit:
            self._link(r)
            if not self.register(v):
                self.seeds.append(r.ref)
            return
        for k, gate, _ in routes:
            c = self.centers[k]
            if gate:
                # A new differentiating circumstance can arrive without
                # my approach. The former contact need never become available.
                if r.else_return and not r.recoil and r.body_shift[-1] < r.body_shift[0]:
                    old = self.receipts[gate.cause].view
                    extra = separate(v.milieu, [old.milieu])
                    if extra:
                        gate.exceptions[r.ref] = extra
                continue
            if r.recoil:
                prior = [self.receipts[i] for i in c.members]
                if max(r.body_shift) > max(max(p.body_shift) for p in prior):
                    # Differentiate a shared circumstance *within* those
                    # histories if the new encounter recurs in only some.
                    earlier = [p.view.milieu for p in prior]
                    recurring = [t for t in v.milieu if any(t in x for x in earlier)]
                    distinct = [x for x in earlier if not set(recurring) <= set(x)]
                    cue = separate(recurring, distinct) if distinct else separate(v.milieu, earlier)
                    c.gates.append(Gate(r.ref, cue))
                continue
            if not engaged or k not in r.own_act.via:
                continue
            c.members.append(r.ref)
            own, back, again = r.own_act, r.else_return, r.resumed
            if len(v.lines) == 2 and flow(own.words, back.words, again.words):
                c.work.carry(*map(Piece, v.lines), own.words, back.words, again.words)
            if isinstance(r, Impression) and k in again.via and again.maker:
                for j, (before, after) in enumerate(zip(v.samples, r.after)):
                    if before and len(before) == len(after) and before != after:
                        rel = c.relations.setdefault((again.maker, j), Relation())
                        rel.include(self.receipts, r.ref, j)
            # A distinct contribution entered the actual second exertion.
            # Preserve which opening and whose perceptible channel did it.
            if (v.thread and own.maker and back.words and back.words != own.words
                    and k in again.via and again.words == own.words + back.words):
                c.bonds.setdefault(v.thread, []).append(r.ref)

    def reprise(self, v, own, back):
        # Can the independent strip actually take my part in the same work?
        # Try the substitution on the material that generated my act.
        if own.maker and own.words and back.words and back.words != own.words:
            for k in self.register(v):
                if k not in own.via:
                    continue
                lines = self._operands(v, k)
                for i, line in enumerate(lines):
                    for j in range(len(line)-len(own.words)+1):
                        if line[j:j+len(own.words)] != own.words:
                            continue
                        variant = list(lines)
                        variant[i] = line[:j] + back.words + line[j+len(own.words):]
                        p = self.centers[k].work.prepare(*map(Piece, variant))
                        if p.result and p.result.maker == own.maker and p.result.words == back.words:
                            return Act(own.delta, own.words + back.words, (k,), own.maker, 'reprise')
        return Act(own.delta, back.words, origin='carry')

    def opening(self, v, act):
        if act and act.maker:
            for k in self.register(v):
                for i in self.centers[k].bonds.get(v.thread, ()):
                    if k in act.via and self.receipts[i].own_act.maker == act.maker:
                        return i
        return None

    def _source(self, i):
        r = self.receipts[i]
        return dict(ref=i, marks=list(r.view.marks), receipt=digest(asdict(r)),
                    milieu=list(r.view.milieu), body=list(r.body_shift),
                    acted=list(r.own_act.words) if r.own_act else None,
                    returned=list(r.else_return.words) if r.else_return else None)

    def packet(self):
        """EventPacket v1. No transcript, world ids, arbitrary history query or future."""
        if not self.receipts:
            return None
        r = self.receipts[next(reversed(self.receipts))]
        if r.ref < self.last_turn:
            return None
        v = r.view
        if not v.marks:
            return None
        for k in self.register(v):
            c = self.centers[k]
            sources = []
            for i in reversed(c.members):
                p = self.receipts[i].view
                if (i != r.ref and p.marks and set(p.milieu).isdisjoint(v.milieu)
                        and k in self.register(p)):
                    sources.append(self._source(i))
                    if len(sources) == 2:
                        break
            if sources:
                sources.append(self._source(r.ref))
                return dict(at=r.ref, version=self.version, sources=sources,
                            span=[list(t) for t in c.span])
        return None

    def propose(self, proposal):
        """LocalProposal v1. Only the local packet may supply operands."""
        if proposal is None:
            return None
        packet = self.packet()
        if not packet or type(proposal) is not dict or set(proposal) != {'packet', 'take'}:
            raise ValueError('unavailable')
        key = digest(packet)
        if proposal['packet'] != key or key in self.spent:
            raise ValueError('stale')
        take = proposal['take']
        if type(take) is not list or not 2 <= len(take) <= 3:
            raise ValueError('arity')
        bank = {s['ref']: s['marks'] for s in packet['sources']}
        used, out = [], []
        for cut in take:
            if type(cut) is not list or len(cut) != 3 or any(type(x) is not int for x in cut):
                raise ValueError('slice')
            ref, a, b = cut
            if ref not in bank or ref in used or not 0 <= a < b <= len(bank[ref]):
                raise ValueError('ungrounded')
            used.append(ref)
            out.extend(bank[ref][a:b])
        if packet['at'] not in used or len(out) > 48:
            raise ValueError('scope')
        self.spent.add(key)
        return tuple(out)
