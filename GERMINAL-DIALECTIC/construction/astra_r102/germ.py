"""One local history. All references name a person's own encounters."""
from dataclasses import asdict, dataclass, field
from difflib import SequenceMatcher
from hashlib import sha256
from itertools import combinations
import json

Words = tuple[str, ...]
Track = tuple[int, ...]
Pattern = tuple[str | None, ...]


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                             ensure_ascii=False).encode()).hexdigest()


def sign(n):
    return (n > 0) - (n < 0)


@dataclass(frozen=True)
class View:
    x: Track
    y: Track
    milieu: Words
    place: str = ''
    matter: Words = ()
    beside: Words = ()
    pulse: Words = ()
    handles: Words | None = None
    sample: Track = ()

    @property
    def shape(self):
        pairs = tuple(zip(self.x, self.y))
        last = 0
        result = []
        for (a, b), (c, d) in zip(pairs, pairs[1:]):
            dx, dy = c - a, d - b
            if dx or dy:
                result.append((sign(dx * dy), sign(dx * last), sign(abs(dy) - abs(dx))))
                last = dx or last
        return tuple(result)

    @property
    def unit(self):
        return next((b - a for a, b in zip(self.x, self.x[1:]) if b != a), 0)


def common(a, b):
    # Keep gain binding until it actually varies. Compare relative movements.
    left, right = tuple(t[:2] for t in a), tuple(t[:2] for t in b)
    i, j, n = SequenceMatcher(None, left, right, autojunk=False).find_longest_match()
    if n < 3 or not any(t[1] < 0 for t in left[i:i + n]):
        return ()
    return tuple((x, y, gain if gain == b[j + k][2] else None)
                 for k, (x, y, gain) in enumerate(a[i:i + n]))


def separate(cues, others):
    for n in range(1, min(3, len(cues)) + 1):
        fits = [s for s in combinations(sorted(set(cues)), n)
                if all(not set(s) <= set(c) for c in others)]
        if fits:
            return fits[0] if len(fits) == 1 else ()
    return ()


def readings(part, whole):
    """All ways to reuse one interval in a received product. Keep rivals.

    None denotes another exercise of the interval. The number and positions
    of its uses, and the remaining material, are inferred. Bounded locally.
    """
    if not part or len(part) >= len(whole):
        return ()
    n = len(part)
    starts = [i for i in range(len(whole) - n + 1) if whole[i:i + n] == part]
    if len(starts) > 8:
        return ()
    out = []
    for size in range(len(starts), 0, -1):
        for positions in combinations(starts, size):
            if any(j < i + n for i, j in zip(positions, positions[1:])):
                continue
            path, k = [], 0
            for i in positions:
                path.extend(whole[k:i])
                path.append(None)
                k = i + n
            path.extend(whole[k:])
            if any(x is not None for x in path):
                out.append(tuple(path))
    return tuple(out)


def fixed(path):
    return tuple(x for x in path if x is not None)


def signature(path):
    """Structural slot topology independent of particular interior tokens."""
    return (bool(path) and path[0] is None,
            bool(path) and path[-1] is None,
            path.count(None))


def compose(path, part):
    return tuple(y for x in path for y in (part if x is None else (x,)))


def recover(path, whole):
    """Run an acquired relation in reverse against a new product."""
    n, rem = divmod(len(whole) - len(fixed(path)), path.count(None))
    if n > 0 and not rem:
        start = path.index(None)
        part = whole[start:start + n]
        if compose(path, part) == whole:
            return part


def shared_start(alternatives):
    out = []
    for column in zip(*alternatives):
        if len(set(column)) > 1:
            break
        out.append(column[0])
    return tuple(out)


@dataclass(frozen=True)
class Motion:
    target: Words = ()
    via: tuple[int, ...] = ()
    parents: tuple[int, ...] = ()
    readings: tuple[Pattern, ...] = ()
    part: Words = ()
    rivals: tuple[Words, ...] = ()
    blocked: tuple[int, ...] = ()
    effort: int = 0
    # An actual local comparison can underwrite a skill without our having
    # occasioned the response. Keep the two genealogies distinguishable.
    compared: bool = False
    unmet: Words = ()
    # Actually competing now, as distinct from all remembered alternatives.
    contenders: tuple[Words, ...] = ()
    orientation: int | None = None  # local encounter whose circumstances to resume


@dataclass(frozen=True)
class Result:
    made: bool
    strain: Track
    after: Track = ()
    changes: tuple[tuple[str, int, int], ...] = ()


@dataclass(frozen=True)
class Receipt:
    ref: int
    view: View
    motion: Motion
    issued: Words
    result: Result
    sources: tuple[int, ...] = ()


@dataclass
class Gate:
    cause: int
    cue: Words
    exceptions: dict[int, Words] = field(default_factory=dict)

    def closes(self, v):
        return set(self.cue) <= set(v.milieu) and not any(
            set(e) <= set(v.milieu) for e in self.exceptions.values())


@dataclass
class Center:
    span: tuple
    members: list[int]
    gates: list[Gate] = field(default_factory=list)
    # Independent cut points into one history. Raw occurrences remain intact.
    exercise: list[int] = field(default_factory=list)
    uses: list[int] = field(default_factory=list)
    contacts: list[int] = field(default_factory=list)
    measurements: list[int] = field(default_factory=list)
    exclusions: list[tuple[int, Words, Words]] = field(default_factory=list)

    def closed(self, v):
        return any(g.closes(v) for g in self.gates)

    def excludes(self, v, act):
        return any(lost == act and set(cue) <= set(v.milieu)
                   for _, cue, lost in self.exclusions)


class Germ:
    def __init__(self):
        self.history: dict[int, Receipt] = {}
        self.centers: dict[int, Center] = {}
        self.seeds: list[int] = []

    def state(self):
        return dict(history=[asdict(r) for r in self.history.values()],
                    centers={k: asdict(c) for k, c in self.centers.items()},
                    seeds=self.seeds[:])

    def routes(self, v):
        return tuple(k for k, c in self.centers.items()
                     if common(c.span, v.shape) == c.span or self.distance(c, v) is not None)

    def register(self, v):
        return tuple(k for k in self.routes(v) if not self.centers[k].closed(v))

    def distance(self, c, v):
        if not v.sample or not c.measurements:
            return None
        from relation import solve
        rows, efforts = [], set()
        for ref in c.measurements:
            r = self.history[ref]
            if len(r.view.sample) != len(v.sample):
                continue
            efforts.add(r.motion.effort)
            rows.extend([(*r.view.sample, 1, r.motion.effort), (*r.result.after, 1, 0)])
        coefficients = solve(rows, len(v.sample) + 1) if len(efforts) > 1 else None
        if coefficients:
            d = sum(x * y for x, y in zip(coefficients, (*v.sample, 1)))
            if d.denominator == 1:
                return int(d)

    def paths(self, c):
        # A new relation can arise within an old center. Keep incompatible
        # readings side by side. Equal content twice cannot teach a slot.
        uses = [self.history[i] for i in c.uses]
        paths = {}
        for r in uses:
            for path in r.motion.readings:
                paths.setdefault(path, []).append(r.ref)
        return {path: tuple(refs) for path, refs in paths.items()
                if len({self.history[i].motion.part for i in refs}) > 1}

    def routines(self, c):
        """Reproduce a particular beginning over three enacted returns.

        Group by actual beginning, return and site. Distinct initiations count,
        never multiple readings of one product or a comparison from beside it.
        """
        groups = {}
        for i in c.contacts:
            r = self.history[i]
            start = self.history[r.motion.parents[0]]
            if (not start.view.handles or start.issued != r.motion.part
                    or start.issued[0] not in start.view.handles or i not in c.exercise
                    or start.ref not in c.exercise or start.view.place != r.view.place):
                continue
            key = (start.view.place, frozenset(start.view.milieu), start.issued,
                   r.view.matter, r.motion.target)
            groups.setdefault(key, {})[start.ref] = i
        for (_, _, part, _, target), returns in groups.items():
            refs = tuple(returns.values())
            if (len(refs) >= 3 and self.history[refs[-1]].issued == target
                    and any(not any(self.history[j].issued == self.history[i].issued
                                    for j in c.exercise if j < i) for i in refs)):
                yield part, refs

    def openings(self, c):
        """A variable position through which my own powers have grown.

        At least one active contact on this path must have expanded what I
        could issue (excluding purely post-mastery passive mirrors), and at
        least two distinct contributions must have occupied the variable slot
        — including when variation arrives on a 1-mark core or after mastery
        with a single initial partner.
        """
        for path, refs in self.paths(c).items():
            contact_refs = [i for i in refs if i in c.contacts]
            grew = any(
                not any(self.history[j].issued == self.history[i].issued
                        for j in c.exercise if j < i)
                for i in contact_refs
            )
            if not grew:
                continue
            gains = {}
            for i in contact_refs:
                gains.setdefault(self.history[i].motion.part, i)
            if len(gains) > 1:
                yield path, tuple(gains.values())

    def power(self, via, target):
        # A previously exercised portion can be taken as a new unit.
        return max((len(a) for k in via for i in self.centers[k].exercise
                    if (a := self.history[i].issued) and target[:len(a)] == a), default=0)

    def perform(self, m, v):
        if not m.target or not m.effort:
            return ()
        if m.readings:
            # Elementary reach is one new mark per exertion. The already
            # exercised prefix and the point of departure are historical.
            n = self.power(m.via, m.target)
            for i in self.seeds:
                prior = self.history[i]
                if (common(prior.view.shape, v.shape)
                        and m.target[:len(prior.issued)] == prior.issued):
                    n = max(n, len(prior.issued))
            return m.target[:n + 1]
        return m.target

    def _attach(self, c, r):
        if r.ref in c.members:
            return
        c.members.append(r.ref)
        if r.issued:
            c.exercise.append(r.ref)
            if r.motion.readings:
                c.uses.append(r.ref)
                if r.motion.parents and not r.motion.compared:
                    c.contacts.append(r.ref)
            if r.motion.parents and r.result.after and r.view.sample != r.result.after:
                c.measurements.append(r.ref)

    def receive(self, r):
        v, m = r.view, r.motion
        self.history[r.ref] = r
        for k in m.blocked:
            c = self.centers[k]
            for gate in c.gates:
                if not gate.closes(v):
                    continue
                relieved = r.result.strain[2] < r.result.strain[0]
                # A real focal composition exercised into a gated domain without
                # incurring new peak load can differentiate an exception; a
                # costly defensive exertion cannot open the gate.
                focal_reentry = bool(r.issued and r.sources
                                     and r.result.strain[1] == r.result.strain[0])
                if relieved or focal_reentry:
                    extra = separate(v.milieu, [self.history[gate.cause].view.milieu])
                    if extra:
                        gate.exceptions[r.ref] = extra
            if r.issued and r.sources:
                self._attach(c, r)
        for k in m.via:
            c = self.centers[k]
            if r.issued and r.result.strain[1] > r.result.strain[0]:
                earlier = [self.history[i] for i in c.members]
                if r.result.strain[1] > max(t.result.strain[1] for t in earlier):
                    cue = separate(v.milieu, [t.view.milieu for t in earlier
                                              if not set(v.milieu) <= set(t.view.milieu)])
                    if cue:
                        c.gates.append(Gate(r.ref, cue))
            if r.issued or r.sources:
                self._attach(c, r)
        if m.via or m.blocked or not (r.issued and m.readings):
            return
        # A return by itself is insufficient. Two situated exercises can
        # differentiate a center. Their actual beginnings remain accessible.
        for i in reversed(self.seeds):
            old = self.history[i]
            span = common(old.view.shape, v.shape)
            if span:
                c = self.centers[i] = Center(span, [])
                self.seeds.remove(i)
                for t in (old, r):
                    for j in t.motion.parents:
                        self._attach(c, self.history[j])
                    self._attach(c, t)
                return
        self.seeds.append(r.ref)
