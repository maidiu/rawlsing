"""One local history. Only the outside can deliver a Receipt."""
from dataclasses import asdict, dataclass, field
from difflib import SequenceMatcher
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from astra_germ.germ import Person, Piece, flow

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
class Receipt:
    ref: int
    view: View
    own_act: Act | None
    else_return: Act | None
    body_shift: Track
    resumed: Act | None = None
    recoil: int = 0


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
    work: Person = field(default_factory=Person)
    bonds: dict[str, list[int]] = field(default_factory=dict)

    def state(self):
        return dict(span=self.span, members=self.members, gates=[asdict(g) for g in self.gates],
                    work=self.work.snapshot(), bonds=self.bonds)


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

    def state(self):
        return dict(receipts=[asdict(r) for r in self.receipts.values()],
                    seeds=self.seeds, centers={k: c.state() for k, c in self.centers.items()},
                    spent=sorted(self.spent), version=self.version)

    @classmethod
    def replay(cls, log):
        g = cls()
        for event in log:
            if 'take' in event:
                g.propose(event)
                continue
            raw = event['view']
            v = View(tuple(raw['x']), tuple(raw['y']), tuple(raw['milieu']),
                     tuple(map(tuple, raw['lines'])), raw['thread'])
            def act(key):
                a = event[key]
                return a and Act(a['delta'], tuple(a['words']), tuple(a['via']),
                                 a['maker'], a['origin'])
            g.receive(Receipt(event['ref'], v, act('own_act'), act('else_return'),
                              tuple(event['body_shift']), act('resumed'), event['recoil']))
        return g

    def _routes(self, v):
        # A closed entrance can evoke its own movement. Never unpack the
        # underlying positive acts, forms or marks to decide that question.
        for k, c in self.centers.items():
            if common(c.span, v.shape) == c.span:
                gate = next((g for g in reversed(c.gates) if g.closes(v)), None)
                yield k, gate

    def register(self, v):
        return tuple(k for k, gate in self._routes(v) if gate is None)

    def move(self, v):
        routes = list(self._routes(v))
        deviations = [self.receipts[g.cause] for _, g in routes if g]
        if deviations:
            d = deviations[-1]
            return Act(d.recoil * v.unit // d.view.unit, via=(d.ref,), origin='deviation')
        if not routes:
            return None
        # Ambiguity is possible, including within a single shared relation.
        alternatives = set()
        for k, _ in routes:
            c = self.centers[k]
            for ref in c.members:
                r = self.receipts[ref]
                alternatives.add(r.own_act.delta * v.unit // r.view.unit)
        if len(alternatives) != 1:
            return None
        products = set()
        if len(v.lines) == 2:
            for k, _ in routes:
                p = self.centers[k].work.prepare(*map(Piece, v.lines))
                if p.result:
                    products.add((p.result.words, p.result.maker))
                elif p.state != 'unformed':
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
        if r.ref in self.receipts or not r.view.unit:
            raise ValueError('duplicate or motionless input')
        self.version += 1
        self.receipts[r.ref] = r
        v = r.view
        routes = list(self._routes(v))
        engaged = r.own_act and r.else_return and r.resumed
        if not routes and engaged and not r.recoil:
            self._link(r)
            if not self.register(v):
                self.seeds.append(r.ref)
            return
        for k, gate in routes:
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
                for i, line in enumerate(v.lines):
                    for j in range(len(line)-len(own.words)+1):
                        if line[j:j+len(own.words)] != own.words:
                            continue
                        variant = list(v.lines)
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
