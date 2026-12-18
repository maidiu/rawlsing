"""The same formation and the same public/private exercise boundary at every age."""
from copy import deepcopy
from dataclasses import asdict, dataclass, replace

from germ import Germ, Motion, Receipt, Result, View, Words, digest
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
        return dict(iceberg=self.germ.state(), current=self.ruh.last.copy())

    def packet(self):
        """Only performed, still accessible material can supply a new composition."""
        g = self.germ
        if not g.history:
            return None
        r = g.history[len(g.history)]
        m = r.motion
        if not (r.issued and (m.target != r.issued or len(m.rivals) > 1)):
            return None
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

    def _compose(self, v, proposal):
        packet = self.packet()
        if (not packet or type(proposal) is not dict or set(proposal) != {'packet', 'take'}
                or proposal['packet'] != digest(packet)):
            raise ValueError('unavailable or stale packet')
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
        if not keys:
            raise ValueError('blocked')
        m = Motion(tuple(out), keys, tuple(refs), effort=v.unit)
        return Attempt(v, m, tuple(out), deepcopy(proposal), tuple(refs))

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
        r = Receipt(len(self.log)+1, attempt.view, m, issued, result, attempt.sources)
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
                         Result(s['made'], tuple(s['strain']), tuple(s['after'])))
        return actor
