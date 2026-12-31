"""The same formation and the same public/private exercise boundary at every age."""
from copy import deepcopy
from dataclasses import asdict, dataclass, replace

from germ import Germ, Motion, Receipt, Result, View, Words, digest, sign
from ruh import Ruh


@dataclass(frozen=True)
class Attempt:
    view: View
    motion: Motion
    words: Words
    proposal: dict | None = None
    sources: tuple[int, ...] = ()


class Person:
    def __init__(self):
        self.germ = Germ()
        self.ruh = Ruh()
        self.log = []

    def state(self):
        return dict(iceberg=self.germ.state(),
                    current={k: v[:] for k, v in self.ruh.active.items()})

    @staticmethod
    def _pressure(r):
        # Compare situations, not receipt numbers, expenditures or a timer.
        v, m, s = r.view, r.motion, r.result
        before, peak, end = s.strain
        return (frozenset(v.milieu), v.matter, frozenset(v.handles or ()),
                m.via, m.blocked, m.unmet, frozenset(m.contenders), m.target, r.issued,
                s.made, peak - before, end - peak,
                tuple((k, sign(b - a)) for k, a, b in s.changes))

    def packet(self):
        """One invitation per live difficulty or newly felt change at this site."""
        g = self.germ
        if not g.history:
            return None
        r = g.history[len(g.history)]
        m = r.motion
        clash = not r.issued and m.blocked and m.parents
        rivalry = len(m.contenders) > 1
        felt = r.result.changes and (r.view.matter or m.parents)
        if not (clash or rivalry or felt or (r.issued and m.target != r.issued)):
            return None
        for i in range(r.ref - 1, 0, -1):
            old = g.history[i]
            if (old.view.place != r.view.place
                    or (old.view.handles is None) != (r.view.handles is None)):
                continue
            if self._pressure(old) == self._pressure(r):
                return None
            break
        packet = self._slices(r)
        if not (felt or clash or rivalry):
            return packet
        if packet is None:
            packet = dict(at=r.ref, sources=[], target=list(m.target))
        packet.update(receipt=digest(asdict(r)), changes=[list(row) for row in r.result.changes],
                      contenders=[list(a) for a in m.contenders],
                      practical_options=self._options(r))
        return packet

    def _options(self, r):
        """Resume an exercised beginning, conditioned by either end of its return."""
        return [dict(option_id=digest(asdict(s)), source=s.ref, marks=list(s.issued),
                     orientations=[s.ref, r.ref],
                     cues=[dict(ref=t.ref, place=t.view.place, milieu=list(t.view.milieu),
                                matter=list(t.view.matter)) for t in (s, r)])
                for s in self.ruh.beginnings(self.germ, r) if len(s.issued) <= 48]

    def _slices(self, r):
        g, m = self.germ, r.motion
        if r.issued:
            keys = {k for k in g.register(r.view) if r.ref in g.centers[k].exercise}
            sources = []
            for i in sorted({i for k in keys for i in g.centers[k].exercise}, reverse=True):
                p = g.history[i]
                if p.issued and keys.intersection(g.register(p.view)):
                    sources.append(dict(ref=i, marks=list(p.issued), receipt=digest(asdict(p))))
                    if len(sources) == 3:
                        break
            if len(sources) > 1 and sources[0]['ref'] == r.ref:
                return dict(at=r.ref, sources=sources, target=list(m.target),
                            spans=[[list(t) for t in g.centers[k].span] for k in sorted(keys)])
            return None
        if not r.issued and m.blocked and m.parents:
            keys = set(m.blocked)
            sources = []
            lead_marks = r.view.matter or g.history[m.parents[0]].issued
            if lead_marks:
                sources.append(dict(ref=r.ref, marks=list(lead_marks), receipt=digest(asdict(r))))
            pool = sorted(
                set(m.parents)
                | {i for k in keys for i in g.centers[k].exercise}
                | {gate.cause for k in keys for gate in g.centers[k].gates if gate.closes(r.view)},
                reverse=True,
            )
            for i in pool:
                if len(sources) == 3:
                    break
                p = g.history[i]
                marks = p.issued or p.view.matter
                if marks and not any(s['ref'] == i for s in sources):
                    sources.append(dict(ref=i, marks=list(marks), receipt=digest(asdict(p))))
            if len(sources) > 1 and sources[0]['ref'] == r.ref:
                return dict(at=r.ref, blocked=sorted(keys), sources=sources, target=[],
                            spans=[[list(t) for t in g.centers[k].span] for k in sorted(keys)])
        return None

    def _orient(self, v, packet, proposal):
        g = self.germ
        r = g.history[packet['at']]
        at = proposal['course_orientation']
        opt = next((o for o in packet.get('practical_options', ())
                    if o['option_id'] == proposal['practical_option_id']), None)
        if not opt or type(at) is not int or at not in opt['orientations']:
            raise ValueError('ungrounded option or orientation')
        src = g.history[opt['source']]
        if (v.place != r.view.place or v.pulse or v.matter
                or v.milieu not in (r.view.milieu, src.view.milieu)
                or (v.handles is None) != (r.view.handles is None)
                or (v.handles is not None and src.issued[0] not in v.handles)):
            raise ValueError('unavailable here')
        keys = tuple(k for k in g.routes(v) if src.ref in g.centers[k].exercise
                     and (r.ref in g.centers[k].exercise or k in r.motion.via + r.motion.blocked)
                     and not g.centers[k].excludes(v, src.issued))
        if not keys:
            raise ValueError('outside local exercise')
        via = tuple(k for k in keys if not g.centers[k].closed(v))
        blocked = tuple(k for k in keys if k not in via)
        refs = (r.ref, src.ref)
        m = Motion(src.issued, via, refs, blocked=blocked,
                   effort=v.unit if via else 0, orientation=at)
        return Attempt(v, m, g.perform(m, v), deepcopy(proposal), refs)

    def _compose(self, v, proposal):
        packet = self.packet()
        if not packet or type(proposal) is not dict or proposal.get('packet') != digest(packet):
            raise ValueError('unavailable or stale packet')
        if set(proposal) == {'packet', 'practical_option_id', 'course_orientation'}:
            return self._orient(v, packet, proposal)
        if set(proposal) != {'packet', 'take'}:
            raise ValueError('invalid proposal fields')
        take = proposal['take']
        if type(take) is not list or not 2 <= len(take) <= 3:
            raise ValueError('arity')
        bank = {s['ref']: s['marks'] for s in packet['sources']}
        refs, out = [], []
        for step in take:
            if type(step) is not list or len(step) != 3 or any(type(x) is not int for x in step):
                raise ValueError('slice')
            ref, a, b = step
            if ref not in bank or ref in refs or not 0 <= a < b <= len(bank[ref]):
                raise ValueError('unavailable interval')
            refs.append(ref)
            out.extend(bank[ref][a:b])
        if packet['at'] not in refs or len(out) > 48:
            raise ValueError('scope')
        g = self.germ
        keys = tuple(k for k in g.register(v) if all(i in g.centers[k].exercise for i in refs))
        if keys:
            m = Motion(tuple(out), keys, tuple(refs), effort=v.unit)
            return Attempt(v, m, tuple(out), deepcopy(proposal), tuple(refs))
        if packet.get('blocked'):
            bkeys = tuple(k for k in g.routes(v) if k in packet['blocked'])
            if bkeys:
                via = tuple(k for k in bkeys if not g.centers[k].closed(v))
                blocked = tuple(k for k in bkeys if k not in via)
                m = Motion(tuple(out), via, tuple(refs), blocked=blocked, effort=v.unit)
                return Attempt(v, m, tuple(out), deepcopy(proposal), tuple(refs))
        raise ValueError('blocked')

    def prepare(self, v, proposal=None):
        if proposal is not None:
            return self._compose(v, proposal)
        m = self.ruh.solicit(self.germ, v)
        if m.via:
            blocked = tuple(k for k in self.germ.routes(v) if k not in m.via)
            if blocked:
                m = replace(m, blocked=blocked)
        return Attempt(v, m, self.germ.perform(m, v))

    def settle(self, attempt, result):
        m = attempt.motion
        if result.made and not m.effort:
            raise ValueError('unearned exercise')
        issued = attempt.words if result.made else ()
        r = Receipt(len(self.log) + 1, attempt.view, m, issued, result, attempt.sources)
        self.germ.receive(r)
        self.ruh.incorporate(self.germ, r)
        self.log.append(dict(view=asdict(attempt.view), result=asdict(result),
                             proposal=deepcopy(attempt.proposal)))
        return r

    @classmethod
    def replay(cls, events):
        actor = cls()
        for e in events:
            v = View(**{k: tuple(x) if type(x) is list else x for k, x in e['view'].items()})
            s = e['result']
            actor.settle(actor.prepare(v, e['proposal']),
                         Result(s['made'], tuple(s['strain']), tuple(s['after']),
                                tuple(tuple(row) for row in s.get('changes', ()))))
        return actor
