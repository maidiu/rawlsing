"""One receipt stream. Every center is a recoverable projection."""
from collections import OrderedDict
from dataclasses import replace, dataclass, field
from fractions import Fraction
from types import MappingProxyType

from .base import History, Center as Prior, Gate, solve
from .bounds import Bounds
from .forms import Rule, Opening, Mark, Use, form, distinct, changed, need, consequence


@dataclass
class Center(Prior):
    dry_runs: list = field(default_factory=list)
    reversals: list = field(default_factory=list)


def postings(history, r):
    yield None, r.view.shape
    yield r.view.key
    for i in r.sources:
        yield history[i].view.key
    for t in r.motion.traces:
        yield history[t.center].view.key
    for k, a, b in r.result.changes:
        if a != b:
            yield '', k


class Index:
    """Bounded working set of ordered postings, with lossless cold reads."""

    def __init__(self, limit):
        need(type(limit) is int and limit > 0, 'limit')
        self.limit = limit
        self.archive = {}
        self.hot = OrderedDict()
        self.hits = self.misses = self.drops = 0

    def rebuild(self, history):
        self.archive.clear()
        self.hot.clear()
        for r in history.values():
            self.append(history, r)

    def append(self, history, r):
        for k in distinct(postings(history, r)):
            self.archive.setdefault(k, []).append(r.ref)
            if k in self.hot:
                self.hot[k].append(r.ref)

    def undo(self, history, r):
        keys = distinct(postings(history, r))
        for k in keys:
            need(self.archive.get(k) and self.archive[k][-1] == r.ref, 'archive tail')
            if k in self.hot:
                need(self.hot[k] and self.hot[k][-1] == r.ref, 'index tail')
        for k in keys:
            if k in self.hot:
                self.hot[k].pop()
            self.archive[k].pop()
            if not self.archive[k]:
                del self.archive[k]
                self.hot.pop(k, None)

    def read(self, k):
        if k in self.hot:
            self.hits += 1
            self.hot.move_to_end(k)
        else:
            self.misses += 1
            self.hot[k] = list(self.archive.get(k, ()))
            if len(self.hot) > self.limit:
                self.hot.popitem(last=False)
                self.drops += 1
        return tuple(self.hot[k])


def full(history, k):
    # Independent membership predicate: do not call the posting builder.
    found = []
    place, pattern = k
    if place is None:
        return tuple(i for i,r in history.items() if form(r.view.matter) == pattern)
    if not place:
        for i,r in history.items():
            for name,x,y in r.result.changes:
                if name == pattern and x != y:
                    found.append(i)
                    break
    else:
        def fits(v):
            return v.place == place and form(v.matter) == pattern
        for i,r in history.items():
            if fits(r.view) or (r.sources and any(fits(history[j].view) for j in r.sources)):
                found.append(i)
                continue
            for t in r.motion.traces:
                if fits(history[t.center].view):
                    found.append(i)
                    break
    return tuple(found)


def admitted(r):
    m = r.motion
    if not r.view.attend and changed(r) and m.complete and len(m.alternatives) == 1:
        return m.alternatives[0]
    return None


def varied(rows, rule):
    """Two different occasions must vary a used argument with a shared change."""
    rows = tuple(rows)
    for n, a in enumerate(rows):
        for b in rows[n + 1:]:
            if not set(consequence(a)).intersection(consequence(b)):
                continue
            if a.view.track and a.view.track == b.view.track:
                continue
            if any(a.view.matter[i] != b.view.matter[i] for i in rule.slots):
                return a.ref, b.ref
    return ()


def omitted(r, center, key):
    m = r.motion
    if m.frame and r.view.key != key:
        actual = set(consequence(r))
        if not any((k,sign) in actual for t in m.traces if t.center==center
                   for k,sign,*_ in t.evidence):
            return False
    return (center not in m.via and center not in m.blocked
            and any(b.opening.center == center and not b.opening.closed for b in m.bids)
            and bool(r.issued))


def common(rows):
    it = iter(rows)
    cues = set(next(it).view.milieu)
    for r in it:
        cues.intersection_update(r.view.milieu)
    return tuple(sorted(cues))


class Germ(History):
    def __init__(self, indexed=True, limit=128, writer=None):
        self.initial = Bounds()
        self.__writer = writer
        self._rows = {}
        self.history = MappingProxyType(self._rows)
        self.index = Index(limit) if indexed else None

    @property
    def bounds(self):
        return self.history[len(self.history)].bounds if self.history else self.initial

    def state(self):
        return {'history': tuple(self.history.values()), 'centers': self.centers}

    def receive(self, r, *, writer=None):
        need(writer is not None and writer is self.__writer, 'write custody')
        need(r.ref == len(self._rows) + 1, 'receipt order')
        need(all(i in self._rows for i in r.motion.parents + r.sources)
             and all(t.center in self._rows for t in r.motion.traces), 'ancestry')
        if self.index:
            self.index.append(self.history, r)
        self._rows[r.ref] = r

    def undo(self, r, *, writer=None):
        need(writer is not None and writer is self.__writer, 'write custody')
        need(len(self._rows) == r.ref and self.history[r.ref] == r, 'tail')
        if self.index:
            self.index.undo(self.history, r)
        del self._rows[r.ref]

    def refs(self, k):
        if self.index:
            return self.index.read(k)
        return full(self.history, k)

    def practiced_edge(self, v, path):
        if len(path) < 2:
            return ()
        def edge(p):
            return p[-2].slot, p[-1].slot, p[-2].who == p[-1].who
        wanted = edge(path)
        rows = []
        for i in self.refs(v.key):
            r = self.history[i]
            if r.view.key != v.key or not changed(r) or not r.motion.paths:
                continue
            if all(len(p) >= 2 and edge(p) == wanted for p in r.motion.paths):
                rows.append(r)
        if not rows:
            return ()
        local = Rule(v.place, v.shape, wanted[:2], form(x.who for x in path[-2:]))
        return tuple(r.ref for r in rows) if varied(rows, local) else ()

    def shared(self, v, slot):
        end = Mark(v.at, v.who, len(self.history) + 1, slot, v.matter[slot])
        for prior in v.links:
            if prior[-1].slot not in {a for a, b in v.moves if b == slot}:
                continue
            if not any(x.who != v.who for x in prior):
                continue
            owned = [x for x in prior if x.who == v.who]
            if all(x.ref in self.history and self.history[x.ref].view.at == x.at
                   and self.history[x.ref].issued == (x.word,) for x in owned):
                yield prior + (end,)

    def portions(self, path):
        # Preserve adjacency, ownership and all station visits, including repeats.
        roles = form(x.who for x in path)
        return tuple((role, x.slot, x.at) for role, x in zip(roles, path))

    def resumed(self, v, slot):
        for path in self.shared(v, slot):
            steps = self.portions(path)
            yield Rule(v.place, v.shape, tuple(s[1] for s in steps),
                       tuple(s[0] for s in steps))

    def distance(self, c, v):
        if not v.sample:
            return None
        rows, efforts = [], set()
        for i in c.measurements:
            r = self.history[i]
            if len(r.view.sample) != len(v.sample) or len(r.result.after) != len(v.sample):
                continue
            efforts.add(r.motion.effort)
            rows.extend(((*r.view.sample, 1, r.motion.effort), (*r.result.after, 1, 0)))
        fit = solve(rows, len(v.sample) + 1) if len(efforts) > 1 else None
        if fit:
            return sum((a * x for a, x in zip(fit, (*v.sample, 1))), Fraction())
        return None

    def window_distance(self, c, v):
        for n in range(len(c.measurements)-1):
            w = Center(c.span, [], measurements=c.measurements[n:])
            fit = self.distance(w, v)
            if fit is not None:
                return fit, w
        return None, c

    def rate(self, c, v, d):
        if d is not None:
            for i in reversed(c.measurements):
                r = self.history[i]
                if len(r.result.after) == len(v.sample):
                    post = self.distance(c, replace(v,sample=r.result.after))
                    if post is not None:
                        return Fraction(d-post, 1+self.bounds.time-r.bounds.time)
        return None

    def _gates(self, c, r, external=()):
        v = r.view
        start,peak,end = r.result.strain or (0,0,0)
        cues = set(v.milieu)
        bad = any(b<a for _,a,b in external) if external else peak>start and end>=start
        good = (bool(external) and not bad) or (not bad and (
            end<start or any(k in v.local and b>a for k,a,b in r.result.changes)
            or r.issued and r.sources))
        clean = [self.history[i] for i in c.exercise
                 if not self.history[i].result.strain or
                 self.history[i].result.strain[1] <= self.history[i].result.strain[0]]
        for gate in c.gates:
            if not set(gate.cue) <= cues:
                continue
            if bad:
                for i,extra in tuple(gate.exceptions.items()):
                    if set(extra) <= cues:
                        del gate.exceptions[i]
                return
            if good:
                extra = tuple(sorted(cues-set(self.history[gate.cause].view.milieu)))
                if extra or external:
                    gate.exceptions[r.ref] = extra
        if bad:
            novel = cues - set().union(*(x.view.milieu for x in clean))
            for gate in c.gates:
                common_cues = novel.intersection(gate.cue)
                if common_cues:
                    gate.cue = tuple(sorted(common_cues))
                    return
            c.gates.append(Gate(r.ref,tuple(sorted(novel))))

    def collect(self, refs):
        found = {}
        for i in refs:
            r = self.history[i]
            rule = admitted(r)
            if rule is not None:
                c = found.setdefault(rule, Center((rule,), []))
                self._gates(c, r)
                totals = {}
                for j in c.exercise:
                    for k,a,b in self.history[j].result.changes:
                        totals[k] = totals.get(k,0)+b-a
                if any(totals.get(k,0)*(b-a)<0 for k,a,b in r.result.changes):
                    c.reversals.append(i)
                c.members.append(i)
                c.exercise.append(i)
                if r.view.sample:
                    c.measurements.append(i)
                if r.sources:
                    c.contacts.extend(r.sources)
                    c.uses.append(i)
                for path in r.motion.paths:
                    for mark in path[:-1]:
                        if mark.who == r.view.who:
                            c.contacts.append(mark.ref)
                            src = found.get(admitted(self.history[mark.ref]))
                            if src and src is not c and i not in src.uses:
                                src.uses.append(i)
                                src.contacts.append(i)
            for o in r.motion.openings:
                if o.rule in found and r.view.observed:
                    keys = {k for n in o.witnesses for k,_,_ in self.history[n].result.changes}
                    for _,changes in r.view.observed:
                        seen = tuple(t for t in changes if t[0] in keys)
                        if seen:
                            self._gates(found[o.rule],r,seen)
            # A change with no attempt reaches only the accessible contour.
            # Failed attempted work has a debit, but no exercised source.
            if not r.motion.effort and not r.issued and (r.result.strain or r.view.local):
                for o in r.motion.openings:
                    if o.rule not in found:
                        continue
                    if r.view.handles is not None and not all(
                            x in r.view.handles for x in o.rule.apply(r.view.matter)):
                        continue
                    self._gates(found[o.rule], r)
            for source in r.sources if r.issued else ():
                used = admitted(self.history[source])
                if used in found and r.motion.effort:
                    src = found[used]
                    src.uses.append(i)
                    src.contacts.append(i)
            bid = r.motion.chosen
            if bid and r.issued and bid.sub is None and r.motion.complete and not changed(r):
                seen = found.get(bid.opening.rule)
                if seen:
                    self._gates(seen,r)
                    if not any(r.result.strain):
                        working = common(self.history[j] for j in seen.exercise)
                        extra = set(r.view.milieu) - set(working)
                        seen.dry_runs.append(i)
                        count = sum(j>seen.exercise[-1] for j in seen.dry_runs)
                        if extra or count > len(seen.exercise):
                            seen.gates.append(Gate(i,tuple(sorted(extra))))
        return found

    @property
    def centers(self):
        return {c.members[0]: c for c in self.collect(self.history).values()}

    def access(self, key):
        # A packet read must not populate, displace or touch the working set.
        refs = self.index.archive.get(key, ()) if self.index else full(self.history, key)
        return self.collect(refs)

    def openings(self, v):
        key = v.key
        refs = self.refs(key)
        first = {}
        for i in refs:
            u = self.history[i].view
            if u.place == key[0] and u.shape == key[1]:
                first.setdefault(u.matter, i)
        for rule, c in self.collect(refs).items():
            if rule.key != key:
                continue
            rows = tuple(self.history[i] for i in c.exercise)
            proof = varied(rows, rule)
            cues = common(rows)
            prev = len(rule.slots) if proof else 0
            last = rows[-1]
            missed = tuple(i for i in refs if i > last.ref
                           and omitted(self.history[i], c.members[0], v.key))
            # One step leaves immediate reach per complete run of missed
            # opportunities equal to the number of actual exercises.
            misses = len(missed)
            reach = max(0, prev - misses // len(rows))
            held = tuple(r.ref for r in rows if not r.view.moves and not r.sources
                         and r.motion.chosen and r.motion.chosen.sub is None
                         and r.view.handles is None
                         and not r.view.links
                         and proof and r.ref > max(proof)
                         and set(consequence(r)).intersection(consequence(self.history[proof[0]]))
                         and first.get(r.view.matter) == r.ref)
            d,window = self.window_distance(c,v)
            dry = sum(i>last.ref for i in c.dry_runs)
            flipped = last.ref in c.reversals
            yield Opening(rule, c.members[0], tuple(c.exercise), proof, cues, prev, reach,
                          misses, missed, self.bounds.time-last.bounds.time, held, d,
                          self.rate(window,v,d), c.closed(v), flipped,
                          Fraction(len(rows),len(rows)+dry))

    def bridges(self,v):
        if len(v.shape)<3 or len(set(v.shape))==len(v.shape):
            return
        past = {}
        for i in self.refs((None,v.shape)):
            u = self.history[i].view
            if u.place != v.place:
                past.setdefault(u.key,u)
        for u in past.values():
            for o in self.openings(replace(v,place=u.place)):
                if o.proved and o.reach and not o.closed and not o.rule.parts:
                    yield replace(o,proved=(),tentative=True)

    def rupture(self,v):
        if v.anchors is None:
            return 0
        held = {r.view.place for r in self.history.values() if r.motion.chosen
                and r.motion.chosen.opening.proved and r.issued}
        retained = set(v.anchors).union(u.place for u in v.sites)
        retained.add(v.place)
        lost = held - retained
        if len(lost)<2 or held & retained:
            return 0
        return max(0,len(lost)*2-len(v.seen)-len(v.intervals)-len(v.beside))

    def correspondences(self, views):
        # A cross-site report can certify two earned histories. It never
        # manufactures a new opening at an unexercised site.
        done = []
        for v in views:
            for o in self.openings(v):
                if not o.proved:
                    continue
                for x in done:
                    if (x.rule.place != o.rule.place
                            and x.rule.dependence() == o.rule.dependence()
                            and consequence(self.history[x.proved[0]]) ==
                                consequence(self.history[o.proved[0]])):
                        yield (x, o)
                done.append(o)

    def consumed(self, rule, refs):
        # A start I actually exercised was used in a later reply and
        # then in a resumption. Never resolve provenance by mark recency.
        starts = {}
        for i in refs:
            r = self.history[i]
            paths = r.motion.paths
            if (admitted(r) != rule or len(paths) != 1 or len(paths[0]) < 3
                    or len(set(rule.roles)) < 2):
                continue
            first = paths[0][0]
            if first.who != r.view.who or first.ref not in r.motion.parents:
                continue
            a = self.history[first.ref]
            key = admitted(a)
            if key and a.view.at == first.at and key.apply(a.view.matter) == a.issued:
                starts.setdefault(key, []).append((a, r))
        for key, pairs in starts.items():
            if varied((a for a, _ in pairs), key) and varied((r for _, r in pairs), rule):
                yield Use(key, 0, 0, len(key.slots)), tuple(
                    (a.ref, r.ref) for a, r in pairs)
        for n, part in enumerate(rule.parts):
            pairs = []
            for i in refs:
                r = self.history[i]
                if not r.sources or admitted(r) != rule:
                    continue
                j, lo, hi = r.motion.cuts[n]
                a = self.history[j]
                if (j == r.sources[n] and admitted(a) == part.source
                        and (lo, hi) == (part.lo, part.hi)
                        and a.issued[lo:hi] and j < i):
                    pairs.append((a, r))
            if varied((a for a, _ in pairs), part.source) and varied(
                    (r for _, r in pairs), rule):
                yield part, tuple((a.ref, r.ref) for a, r in pairs)

    def returns(self, opening, v):
        parts = tuple(self.consumed(opening.rule, opening.witnesses))
        if opening.rule.parts and len(parts) != len(opening.rule.parts):
            return
        if not parts:
            return
        # A passive cut cannot reset a sequence. An inaccessible earlier part
        # need not have its own receipt, so locate the actual last use.
        trail = []
        for r in reversed(self.history.values()):
            if not r.motion.effort:
                continue
            b = r.motion.chosen
            if not (r.issued and b and b.sub and b.opening.rule == opening.rule):
                break
            trail.append(b.sub)
            if sum(part == b.sub for part,_ in parts) == 1:
                break
        cursor = 0
        for used in reversed(trail):
            step = next((n for n in range(cursor,len(parts)) if parts[n][0] == used), None)
            if step is None:
                return
            cursor = (step+1) % len(parts)
        for part,pairs in parts[cursor:]:
            pos = tuple(i+part.offset for i in part.cut_slots)
            if not pos or any(not 0 <= i < len(v.matter) for i in pos):
                continue
            if v.handles is not None and not all(v.matter[i] in v.handles for i in pos):
                continue
            if len(pos) > self.bounds.width or len(pos)*v.load > v.free:
                continue
            seq = part.source
            sample = v.matter[part.offset:part.offset+len(seq.pattern)]
            if form(sample) != seq.pattern:
                continue
            sub = replace(v,matter=sample,place=seq.place,sample=())
            active = next((o for o in self.openings(sub) if o.rule==seq),None)
            if active and not active.closed and active.reach == len(seq.slots):
                yield part,pos,pairs
                return

    def perform(self, m, v):
        if not m.effort:
            return ()
        need(m.effort == v.load * len(m.target) and m.effort <= v.free, 'effort')
        need(all(x in v.matter and (v.handles is None or x in v.handles)
                 for x in m.target), 'unreachable')
        return m.target
