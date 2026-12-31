"""Ordered custody for local mutations and explicit inter-participant edges."""
from dataclasses import dataclass, replace

from .action import Participant
from .base import Receipt, Attempt
from .bounds import Bounds, Entry
from .forms import Motion, check_result
from .forms import View, digest, need, valid_tuple, distinct


@dataclass(frozen=True, slots=True)
class Event:
    feeds: tuple[int, ...]
    receipt: Receipt
    proposal: tuple = ()
    offered: View | None = None

    @property
    def input(self):
        if self.offered is not None:
            return self.offered
        v = self.receipt.motion.frame or self.receipt.view
        return replace(v, who='', at=0, links=())


class Chronicle:
    def __init__(self, indexed=True, limit=128, guard=True, origins=None):
        self.origins = dict(origins or {})
        self.__writer = object()
        self._stream = []
        self._people = {}
        self.indexed, self.limit, self.guard = indexed, limit, guard
        self.fallbacks = []

    @property
    def stream(self):
        return tuple(self._stream)

    def germ(self, who):
        return self._people[who].germ

    def _bind(self, who, v, feeds=()):
        need(type(who) is str and who and type(v) is View, 'address')
        v.check()
        need(valid_tuple(feeds, int) and len(feeds) == len(set(feeds)), 'links')
        for u in v.sites or (v,):
            if u.seen:
                for i in u.seen:
                    need(self.project(i), 'unavailable')
                need(u.beside == tuple(x for i in u.seen for x in self.project(i)),
                     'changed surface')
                for j, i in zip(u.echo, u.seen):
                    if not j:
                        continue
                    need(0 < j < i and self.project(j)
                         and self._stream[j-1].receipt.view.who == who
                         and self._stream[i-1].receipt.view.who != who
                         and j in self._stream[i-1].receipt.view.seen, 'broken reply')
        paths = []
        for i in feeds:
            need(0 < i <= len(self._stream), 'missing event')
            r = self._stream[i-1].receipt
            transit = (r.view.links and not r.view.moves and
                       r.motion.paths == r.view.links and not r.motion.effort)
            need((r.view.outward or (not v.outward and r.view.who == who)) and (r.issued or transit) and r.motion.paths, 'not available')
            need(v.track and v.track == r.view.track
                 and (v.place, v.matter, v.x, v.y) ==
                     (r.view.place, r.view.matter, r.view.x, r.view.y), 'broken link')
            paths.extend(r.motion.paths)
        p = self._people.get(who)
        if p is None:
            p = Participant(self.indexed, self.limit, self.__writer)
            p.germ.initial = self.origins.get(who, Bounds())
        def enrich(u):
            need(all(i in p.germ.history for i in u.access), 'unearned access')
            public = tuple((i, tuple(row for row in self._stream[i-1].receipt.result.changes
                                      if row[0] in u.local and row[0] in self._stream[i-1].receipt.view.local))
                           for i in u.seen)
            if p.germ.bounds.residual_width==0 and u.focal:
                keys={u.matter[i] for i in u.focal}
                public=tuple((i,x) for i,x in public if keys.intersection(self.project(i)))
            if u.sync:
                need(any(self._stream[i-1].receipt.view.intervals==u.sync for i in u.seen),
                     'unlinked intervals')
            return replace(u, observed=public)
        bound = replace(enrich(v), who=who, at=len(self._stream)+1, links=distinct(paths),
                        sites=tuple(enrich(u) for u in v.sites))
        return p, bound

    def interpret(self, who, v, *, mode='INTERPRET_ONLY'):
        need(mode == 'INTERPRET_ONLY', 'mode')
        p, bound = self._bind(who, v)
        return self._checked(p, bound, lambda: p.packet(bound))

    def ask(self, who, v, feeds=(), proposal=None):
        p, bound = self._bind(who, v, feeds)
        return self._ask(p, bound, proposal)

    def _ask(self, p, bound, proposal):
        if bound.attend:
            need(not proposal and len(bound.attend) <= p.germ.bounds.width, 'span extent')
            return Attempt(bound, Motion(), tuple(bound.matter[i] for i in bound.attend))
        return self._checked(p, bound, lambda: p.prepare(bound, proposal))

    def _checked(self, p, bound, operation):
        g = p.germ
        active = g.index
        if not self.guard or active is None:
            return operation()
        try:
            candidate = operation()
        except (IndexError, KeyError, ValueError):
            candidate = None
        g.index = None
        try:
            reference = operation()
        finally:
            g.index = active
        if candidate != reference:
            self.fallbacks.append((bound.at, bound.who))
            self.indexed = False
            for q in self._people.values():
                q.germ.index = None
            g.index = None
        return reference

    def commit(self, who, v, result, feeds=(), proposal=None, expected=None):
        p, bound = self._bind(who, v, feeds)
        attempt = self._ask(p, bound, proposal)
        need(expected is None or attempt == expected, 'stale attempt')
        if bound.attend:
            check_result(result, attempt.motion, bound)
            need(not result.made, 'input only')
            state = p.germ.bounds.advance(bound, attempt.motion, result)
            r = Entry(len(p.germ.history)+1, bound, attempt.motion, attempt.words, result, (), state)
            p.germ.receive(r, writer=self.__writer)
        else:
            r = p.settle(attempt, result, writer=self.__writer)
        self._people[who] = p
        cuts = tuple(map(tuple, proposal['take'])) if proposal else ()
        self._stream.append(Event(feeds, r, cuts, v))
        return r

    def undo(self):
        need(self._stream, 'empty stream')
        e = self._stream[-1]
        who = e.receipt.view.who
        g = self.germ(who)
        g.undo(e.receipt, writer=self.__writer)
        if not g.history:
            del self._people[who]
        return self._stream.pop()

    def redo(self, e):
        who, v = e.receipt.view.who, e.input
        proposal = None
        if e.proposal:
            proposal = {'packet': digest(self.interpret(who, v)),
                        'take': [list(cut) for cut in e.proposal]}
        r = self.commit(who, v, e.receipt.result, e.feeds, proposal)
        if r != e.receipt:
            self.undo()
            raise ValueError('replay mismatch')
        return r

    @classmethod
    def replay(cls, events, **options):
        book = cls(**options)
        for event in events:
            book.redo(event)
        return book

    def project(self, i):
        need(type(i) is int and 1 <= i <= len(self._stream), 'missing event')
        r = self._stream[i-1].receipt
        return r.issued if r.view.outward else ()
