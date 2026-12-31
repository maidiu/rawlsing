"""A single competition and expenditure path for all actual turns."""
from dataclasses import replace
from itertools import product

from .base import Participation, Origin, Attempt
from .bounds import Entry
from .contention import readings, select
from .forms import (Motion, Rule, Mark, Use, Bid, digest, distinct, need,
                    check_result)
from .history import Germ, admitted


def accessible(v, words):
    if len(words) * v.load > v.free:
        return False
    return v.handles is None or all(x in v.handles for x in words)


def position(v,i):
    return ((v.x[i],v.y[i]) if v.x else (),v.intervals[i:i+1],i)


def step(g, v):
    # Only actual incoming edges may transmit a path. Incidental marks
    # are visible in v.beside, but cannot forge a consumption.
    branches = []
    for a, b in v.moves:
        if not accessible(v, (v.matter[b],)) or v.load > g.bounds.force:
            continue
        end = Mark(v.at, v.who, len(g.history) + 1, b, v.matter[b])
        if a == -1 and not v.links:
            branches.append((end,))
        elif a >= 0:
            branches.extend(p + (end,) for p in v.links if p[-1].slot == a)
    paths = distinct(branches)
    targets = distinct((p[-1].word,) for p in paths)
    if not targets:
        return Motion()
    evidence = ()
    if len(targets) > 1:
        support = [(p, g.practiced_edge(v, p)) for p in paths]
        # For ambiguous continuations retain all evidenced edges. Only
        # repeated effective use can differentiate two feasible endings.
        count = max(len(refs) for _,refs in support)
        live = tuple(p for p, refs in support if refs and len(refs) == count)
        if not live and not g.bounds.rise:
            live = (min(paths,key=lambda p: position(v,p[-1].slot)),)
        if len(distinct(p[-1].word for p in live)) != 1:
            return Motion(contenders=targets, parents=distinct(i for _, rs in support for i in rs))
        evidence = distinct(i for _, refs in support for i in refs)
        paths = live
        v = replace(v, links=distinct(p[:-1] for p in paths if len(p)>1))
    words = (paths[0][-1].word,)
    owned = tuple(x.ref for p in paths for x in p[:-1] if x.who == v.who)
    parents = distinct(owned + evidence)
    candidates = []
    for slot in distinct(p[-1].slot for p in paths):
        resumed = tuple(g.resumed(v, slot))
        if resumed:
            candidates.extend(resumed)
        elif all(all(t.who == v.who for t in p) for p in paths):
            candidates.extend(Rule(v.place, v.shape, tuple(t.slot for t in p),
                                   (0,) * len(p)) for p in paths if p[-1].slot == slot)
    # If even one indistinguishable history lacks an own beginning, it
    # would be unwarranted to promote the remaining branch by elimination.
    if len(paths)>1 and any(p[0].who != v.who for p in paths):
        candidates.clear()
    candidates = distinct(candidates)
    return Motion(target=words, parents=parents, effort=v.load, paths=paths,
                  rivals=tuple(t for t in targets if t != words),
                  alternatives=candidates, complete=len(candidates) == 1,
                  contenders=targets)


def offers(g, v, openings):
    for o in openings:
        if o.closed or not o.reach:
            continue
        slots = o.rule.slots[:o.reach]
        if o.rule.roles and o.rule.roles[-1] != o.rule.roles[0]:
            slots = tuple(s for s,k in zip(slots,o.rule.roles) if k==o.rule.roles[-1])
            if not slots:
                continue
        if v.load > g.bounds.force:
            continue
        if len(slots) <= g.bounds.width and accessible(v, tuple(v.matter[i] for i in slots)):
            yield Bid(o, slots, o.witnesses)
        else:
            for part, positions, pairs in g.returns(o, v):
                if len(positions) <= g.bounds.width and accessible(v, tuple(v.matter[i] for i in positions)):
                    yield Bid(o, positions, distinct(i for pair in pairs for i in pair), part)


class Ruh(Participation):
    def solicit(self,g,v,tip=None):
        if v.moves:
            return v,step(g,v)
        if v.links:
            need(v.budget == 0 and all((path[-1].word,)==v.beside for path in v.links),
                 'altered transit')
            return v,Motion(paths=v.links)
        sites = tuple(replace(u,who=v.who,at=v.at) for u in v.sites) or (v,)
        rows = []
        for u in sites:
            if u.moves:
                rows.append((u,step(g,u)))
                continue
            openings = tuple(g.openings(u))
            if not openings and not u.access:
                openings = tuple(g.bridges(u))
            rows.append((u,Motion(openings=openings,bids=tuple(offers(g,u,openings)),
                                  blocked=tuple(o.center for o in openings if o.closed))))
        traces = readings(g,rows)
        active = select(g,rows,traces)
        across = tuple(tuple(u.matter[i] for i in b.slots) for u,b in active)
        raw = [(u,m) for u,m in rows if m.target]
        frames = distinct(u for u,_ in active)
        site = frames[0] if len(frames)==1 else v
        local = next((m for u,m in rows if u==site),Motion())
        if not active and raw:
            site,local = min(raw,key=lambda x:(x[0].load,-x[0].rest,position(x[0],x[1].paths[0][-1].slot)))
            across = tuple(m.target for u,m in raw)
        if not active and not raw and v.sites:
            site,local = max(rows,key=lambda x:x[0].rest)
        base = replace(local, contenders=across, frame=v if v.sites else None,
            traces=tuple(traces.values()),shock=g.rupture(v),
            blocked=distinct(i for _,m in rows for i in m.blocked),
            bids=tuple(b for _,m in rows for b in m.bids),
            discrepancy=g.bounds.benchmark if not any(site.echo) and
                any(m.blocked for _,m in rows) else 0)
        last = g.history.get(len(g.history))
        same = (last and not last.motion.target and len(across)>1
                and last.motion.contenders==across
                and tuple(b.opening.center for b in last.motion.bids)==
                    tuple(b.opening.center for b in base.bids))
        split = len(frames)>1 or len(distinct(across))>1
        def urgent(b):
            t = traces[b.opening.center]
            return t.falls or any(low for k,d,low in t.gaps)
        if g.bounds.benchmark and base.blocked and active:
            repair = [(u,b) for u,b in active if u.seen and b.opening.proved and
                      any(k==key and sign!=side for k,sign,*_ in traces[b.opening.center].evidence
                          for c in base.blocked if c in traces
                          for key,side,*_ in traces[c].evidence)]
            if repair:
                active=repair
                site=active[0][0]
                split=len(distinct(u for u,b in active))>1
        if tip and (not active or (not split and not any(urgent(b) or
                    (traces[b.opening.center].costs and not b.opening.reversed)
                    for _,b in active))
                    or (same and g.bounds.width>1)):
            return v,replace(tip,openings=base.openings,bids=base.bids,traces=base.traces,
                             blocked=base.blocked,shock=base.shock,discrepancy=base.discrepancy,
                             parents=distinct(tip.parents+((last.ref,) if same else ())))
        if not active:
            return site,base
        if split:
            if not same:
                return site,base
            if g.bounds.width>1 and len(frames)==1:
                words = tuple(w for group in across for w in group)
                if g.bounds.fits(site,words) and accessible(site,words) and all(
                    not traces[b.opening.center].costs for _,b in active):
                    return site,replace(base,target=words,effort=len(words)*site.load,
                        via=distinct(b.opening.center for _,b in active),
                        cuts=tuple((b.opening.witnesses[-1],0,len(b.slots)) for _,b in active),
                        parents=distinct((last.ref,)+tuple(i for _,b in active for i in b.parents)))
            harm = {(traces[b.opening.center].costs, traces[b.opening.center].opposed,
                     any(r.result.strain and r.result.strain[1]>r.result.strain[0]
                         for r in (g.history[i] for i in b.opening.witnesses))) for _,b in active}
            if len(harm)!=1 or not any(urgent(b) for _,b in active):
                return site,base
            site,b = min(active,key=lambda z:position(z[0],z[1].slots[0]))
            base = replace(base,openings=next(m.openings for u,m in rows if u==site))
            return site,self._issue(site,base,(replace(b,parents=distinct(b.parents+(last.ref,))),))
        return site,self._issue(site,base,tuple(b for _,b in active))

    def _issue(self, v, base, viable):
        # Preserve live rivals. A tied surface is not evidence of a single ancestry.
        if len(viable) != 1:
            alternatives = distinct(b.opening.rule for b in viable)
            uses = distinct(b.sub.source for b in viable if b.sub)
            if len(distinct(tuple(v.matter[i] for i in b.slots) for b in viable)) == 1:
                # Identical physical work, supported as both an end and a means.
                # Keep both genealogies and credit neither as a completed whole.
                words = tuple(v.matter[i] for i in viable[0].slots)
                return replace(base, alternatives=alternatives, target=words,
                               effort=v.load * len(words),
                               via=distinct(b.opening.center for b in viable),
                               parents=distinct(i for b in viable for i in b.parents))
            return replace(base, alternatives=alternatives)
        b, = viable
        words = tuple(v.matter[i] for i in b.slots)
        complete = b.sub is None and b.opening.reach == b.opening.previous and not b.opening.tentative
        return replace(base, target=words, chosen=b, parents=b.parents,
                       via=(b.opening.center,), effort=len(words) * v.load,
                       alternatives=(b.opening.rule,), complete=complete)


def owned(r):
    rule = admitted(r)
    if not rule or not r.issued:
        return None
    if rule.apply(r.view.matter) == r.issued:
        return 0
    if r.motion.paths and all(
            path[-1].ref == r.ref and path[-1].who == r.view.who and
            path[-1].slot == rule.slots[-1] and r.issued == (path[-1].word,)
            for path in r.motion.paths):
        return len(rule.slots) - 1
    return None


def offsets(source, items):
    n = len(source)
    return tuple(i for i in range(len(items) - n + 1) if items[i:i+n] == source)


class Participant(Origin):
    """Only Chronicle holds the writer. The history is the entire local state."""

    def __init__(self, indexed=True, limit=128, writer=None):
        self.germ = Germ(indexed, limit, writer)
        self.ruh = Ruh()

    def packet(self, v):
        g = self.germ
        sources = []
        centers = {}
        for i in v.access:
            need(i in g.history, 'unknown ref')
            r = g.history[i]
            rule = admitted(r)
            if not r.issued or not set(r.issued).intersection(v.matter):
                continue
            if r.view.attend and not v.outward:
                sources.append((i,r.issued))
            elif rule and (r.view.outward or not v.outward) and owned(r) is not None:
                if rule.key not in centers:
                    centers[rule.key] = g.access(rule.key)
                c = centers[rule.key].get(rule)
                if c and i in c.exercise and not c.closed(v):
                    sources.append((i,r.issued))
        visible = replace(v, access=tuple(i for i,_ in sources))
        basis = digest((visible, tuple((i,g.history[i].view.matter,x) for i,x in sources)))
        return {'at': v.at, 'basis': basis, 'sources': tuple(sources)}

    def _compose(self, v, proposal):
        need(not v.moves and not v.links and not v.sites, 'mixed input')
        p = self.packet(v)
        need(type(proposal) is dict and set(proposal) == {'packet', 'take'}
             and proposal['packet'] == digest(p), 'proposal scope')
        raw = proposal['take']
        need(type(raw) is list and 1 <= len(raw) <= self.germ.bounds.width, 'arity')
        g, bank = self.germ, dict(p['sources'])
        refs, pieces, marks, cuts = [], [], [], []
        for cut in raw:
            need(type(cut) is list and len(cut) == 3
                 and all(type(x) is int for x in cut), 'interval')
            i, lo, hi = cut
            need(i in bank and all(j!=i or a>=hi or b<=lo for j,a,b in cuts) and 0 <= lo < hi <= len(bank[i]), 'span')
            r = g.history[i]
            rule = admitted(r)
            # A resumed fragment is only the actor's own terminal utterance.
            # A jointly achieved span is never silently credited to a single actor.
            first = owned(r)
            if r.view.attend:
                rule = Rule(r.view.place,r.view.shape,r.view.attend,(0,)*len(r.issued))
                first = 0
            need(first is not None,'incomplete source')
            slots = rule.slots[first+lo:first+hi]
            places = tuple(k-slots[0] for k,x in enumerate(v.matter)
                if all(0<=k+i-slots[0]<len(v.matter) for i in slots)
                and tuple(v.matter[k+i-slots[0]] for i in slots)==r.issued[lo:hi])
            need(places, 'missing material')
            pieces.append(tuple(Use(rule, k, lo, hi, first) for k in places))
            refs.append(i)
            cuts.append(tuple(cut))
            marks.extend(r.issued[lo:hi])
        words = tuple(marks)
        need(g.bounds.fits(v, words) and accessible(v, words), 'reach')
        alternatives = []
        for parts in product(*pieces):
            slots = tuple(i + u.offset for u in parts
                          for i in u.cut_slots)
            op = Rule(v.place, v.shape, slots, (0,) * len(slots), parts)
            need(op.apply(v.matter) == words, 'binding')
            alternatives.append(op)
        # A verbatim exercise can consume time and reference its parent.
        # It cannot differentiate a composite operation.
        alternatives = distinct(alternatives) if len(refs) > 1 else ()
        return Motion(target=words, effort=v.load * len(words), parents=tuple(refs),
                      cuts=tuple(cuts), alternatives=alternatives,
                      complete=len(alternatives) == 1, contenders=(words,))

    def prepare(self, v, proposal=None):
        tip = self._compose(v,proposal) if proposal is not None else None
        v,m = self.ruh.solicit(self.germ,v,tip)
        if m.target and v.focal and all(v.matter[i] in m.target for i in v.focal):
            m = replace(m,focus=self.germ.bounds.width)
        m = replace(m, contour=self.germ.bounds.contour(v))
        return Attempt(v, m, self.germ.perform(m, v), proposal, tuple(c[0] for c in m.cuts))

    def settle(self, attempt, result, *, writer=None):
        check_result(result, attempt.motion, attempt.view)
        next_bounds = self.germ.bounds.advance(attempt.view, attempt.motion, result)
        r = Entry(len(self.germ.history) + 1, attempt.view, attempt.motion,
                  attempt.words if result.made else (), result, attempt.sources if result.made else (), next_bounds)
        self.germ.receive(r, writer=writer)
        return r
