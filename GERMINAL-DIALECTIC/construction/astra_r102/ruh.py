"""Continuations of situated exercise. Only local events are available here."""
from germ import (
    Motion,
    common,
    compose,
    fixed,
    readings,
    recover,
    separate,
    shared_start,
    signature,
)


class Ruh:
    def __init__(self):
        # Plural open genealogies indexed by perceptible site, never single-slot
        # last-write-wins or global event arithmetic.
        self.active: dict[str, list[int]] = {}

    def _tips(self, g, place):
        refs = self.active.get(place, ())
        spent = {p for i in refs for p in g.history[i].motion.parents}
        return [g.history[i] for i in reversed(refs) if i not in spent]

    def beginnings(self, g, r):
        """What I actually did here that can be taken up through this return."""
        m = r.motion
        if m.compared or not (r.result.changes or len(m.contenders) > 1 or m.blocked):
            return
        for i in m.parents:
            s = g.history[i]
            if r.view.handles is not None:
                if s.motion.readings and s.motion.parents:
                    s = g.history[s.motion.parents[0]]
                if s.issued not in m.contenders:
                    continue
            if not s.issued or s.view.place != r.view.place:
                continue
            if any(s.ref in c.exercise and (r.ref in c.exercise or k in m.via + m.blocked)
                   for k, c in g.centers.items()):
                yield s

    def incorporate(self, g, r):
        if not r.issued:
            return
        m = r.motion
        self.active.setdefault(r.view.place, []).append(r.ref)
        for k in m.via:
            c = g.centers[k]
            for i in m.parents:
                start = g.history[i]
                if not (start.motion.unmet and m.readings and not m.compared):
                    continue
                # Only an alternative I actually exercised and subsequently
                # took further can reorganize my approach to the older one.
                lost = start.motion.unmet
                others = [g.history[j].view.milieu for j in c.members
                          if g.history[j].issued == lost and j < i]
                if others:
                    cue = separate(start.view.milieu, others)
                    if cue:
                        c.exclusions.append((r.ref, cue, lost))

    def _exceeding(self, g, v, via, tips):
        """Recognize an independent novel interior carried inside a shared slot skeleton."""
        open_parts = {t.issued: (t.ref,) for t in tips if t.issued}
        lead_handle = (tips[0] if tips and tips[0].view.handles is not None and tips[0].issued
                       else None)
        for k in via:
            c = g.centers[k]
            for path, refs in g.openings(c):
                sig = signature(path)
                known = {g.history[i].motion.part: refs for i in refs}
                for part, parents in {**known, **open_parts}.items():
                    fits = [f for f in readings(part, v.matter)
                            if signature(f) == sig and fixed(f) and fixed(f) != fixed(path)]
                    if fits:
                        targets = tuple(dict.fromkeys(fixed(f) for f in fits))
                        if part in open_parts:
                            origin, compared = open_parts[part], False
                        elif lead_handle is not None:
                            origin, compared = (lead_handle.ref,), False
                        else:
                            origin, compared = refs, True
                        return Motion(
                            shared_start(targets),
                            via,
                            origin,
                            tuple(fits),
                            lead_handle.issued if lead_handle and part not in open_parts else part,
                            targets,
                            effort=v.unit,
                            compared=compared, contenders=targets,
                        )

    def _answer(self, g, v, via, tips):
        # A familiar relation can be encountered in what I did not
        # occasion. A fragment of mine inside the fixed portion is not
        # evidence that I supplied its variable position.
        matched = [(path, refs, part) for k in via
                   for path, refs in g.openings(g.centers[k])
                   if (part := recover(path, v.matter))]
        if matched and not any(t.issued == a for t in tips for _, _, a in matched):
            candidates = tuple(dict.fromkeys(fixed(p) for p, _, _ in matched))
            support = tuple(dict.fromkeys(i for _, refs, _ in matched for i in refs))
            parts = {a for _, _, a in matched}
            part = next(iter(parts)) if len(parts) == 1 else ()
            return Motion(shared_start(candidates), via, support, readings(part, v.matter),
                          part, candidates, effort=v.unit, compared=True, contenders=candidates)
        tip = next((t for t in tips if readings(t.issued, v.matter)), None)
        if tip is not None:
            tip_fits = readings(tip.issued, v.matter)
            known_sigs = {signature(p) for k in via for p, _ in g.openings(g.centers[k])}
            if known_sigs and not any(signature(f) in known_sigs for f in tip_fits):
                exceed = self._exceeding(g, v, via, tips)
                if exceed is not None:
                    return exceed
            part, parents = tip.issued, (tip.ref,)
        elif v.beside:
            part, parents = v.beside, ()
        else:
            return self._exceeding(g, v, via, tips)
        fits = readings(part, v.matter)
        if not fits:
            return None
        # Preserve all possible readings. Earlier actual uses can decide
        # which repeated occurrences are variable, even before mastery.
        supports = [i for i in g.seeds if common(g.history[i].view.shape, v.shape)]
        supports.extend(i for k in via for i in g.centers[k].uses)
        familiar = {path for i in supports for path in g.history[i].motion.readings
                    if g.history[i].motion.part != part}
        linked = [p for p in fits if p in familiar]
        choices = linked or [p for p in fits if p.count(None) == fits[0].count(None)]
        targets = tuple(dict.fromkeys(fixed(p) for p in choices))
        return Motion(shared_start(targets), via, parents, fits, part, targets,
                      effort=v.unit, compared=not parents, contenders=targets)

    def _offer(self, g, v, via):
        # A way of acting upon received material and the relation that
        # brings it into exercise can be lost independently.
        bids = []
        for k in via:
            c = g.centers[k]
            for path, contacts in g.openings(c):
                literal = fixed(path)
                if any(v.matter[i:i + len(literal)] == literal for i in range(len(v.matter))):
                    continue
                target = compose(path, v.matter)
                bids.append((contacts, target, g.power((k,), literal) == len(literal)))
        if not bids:
            return None
        alternatives = tuple(dict.fromkeys(b for _, b, _ in bids))
        # Only a difference in what would be done puts a formerly incidental
        # circumstance to work. Keep both sources if it cannot separate them.
        if len(alternatives) > 1:
            fits = []
            for bid in bids:
                refs, product, _ = bid
                common_m = set.intersection(*(set(g.history[i].view.milieu) for i in refs))
                other = [g.history[i].view.milieu for js, b, _ in bids
                         if b != product for i in js]
                cue = separate(common_m, other)
                if cue and set(cue) <= set(v.milieu):
                    fits.append(bid)
            bids = fits or bids
        parents = tuple(dict.fromkeys(i for refs, _, _ in bids for i in refs))
        return Motion(shared_start([b for _, b, _ in bids]), via, parents,
                      rivals=alternatives, effort=v.unit if all(x[2] for x in bids) else 0,
                      contenders=tuple(dict.fromkeys(b for _, b, ready in bids if ready)))

    def _entrances(self, g, v, via, previous):
        # Which of these actual beginnings have mediated a further exercise?
        bids, sources_by_handle, changed, known = {}, {}, {}, set()
        for k in via:
            c = g.centers[k]
            members = {}
            starts = {i: g.history[g.history[i].motion.parents[0]] for i in c.contacts}
            # A solitary return has no differentiated alternative to recruit.
            # It can be repeated here once reproduced in its own circumstances.
            single = len({s.issued for s in starts.values()}) == 1
            if single:
                local = {j for _, refs in g.routines(c) for j in refs
                         if starts[j].view.place == v.place
                         and set(starts[j].view.milieu) <= set(v.milieu)}
            for i in c.contacts:
                source = starts[i]
                a = source.issued
                if (not source.view.handles or not a or a[0] not in source.view.handles
                        or not set(source.view.milieu).intersection(v.milieu)):
                    continue
                known.add(a)
                continuing = (previous and previous.ref == i
                              and previous.issued != previous.motion.target)
                if single and i not in local and not continuing:
                    continue
                if c.excludes(v, a):
                    continue
                bids[a] = i
                sources_by_handle.setdefault(a, []).append(source.ref)
                members[i] = a
            for _, refs in g.openings(c):
                here = {members[i]: i for i in refs if i in members}
                if len(here) > 1:
                    changed.update(here)
        live = {a: i for a, i in bids.items() if a[0] in v.handles}
        unmet = ()
        if previous and previous.ref in bids.values() and previous.issued != previous.motion.target:
            part = previous.motion.part
            if part in live:
                live = {part: previous.ref}
            elif part in bids:
                unmet = part
        elif len(live) > 1:
            # Post-mastery lazy circumstance differentiation on the handle
            # operations themselves; equal symmetric ties remain unresolved.
            separated = {}
            for a, i in live.items():
                own_m = set.intersection(*(set(g.history[s].view.milieu)
                                           for s in sources_by_handle[a]))
                other_m = [g.history[s].view.milieu
                           for b, srefs in sources_by_handle.items() if b != a
                           for s in srefs]
                cue = separate(own_m, other_m)
                if cue and set(cue) <= set(v.milieu):
                    separated[a] = i
            if separated:
                live = separated
        if changed and not live and not unmet:
            # The variable beginnings have mediated new powers. The new
            # alternatives can occupy that position before any result is known.
            trials = tuple((x,) for x in v.handles if (x,) not in known)
            if trials:
                return Motion(shared_start(trials), via, tuple(changed.values()),
                              rivals=trials, effort=v.unit, contenders=trials)
        if live or unmet:
            return Motion(shared_start(live), via, tuple(live.values()), rivals=tuple(bids),
                          effort=v.unit, unmet=unmet, contenders=tuple(live))

    def solicit(self, g, v):
        routes = g.routes(v)
        via = tuple(k for k in routes if not g.centers[k].closed(v))
        blocked = tuple(k for k in routes if k not in via)
        tips = self._tips(g, v.place)
        prior = tips[0] if tips else None
        if blocked and not via:
            hit = next((t for t in tips if set(t.motion.via).intersection(blocked)), None)
            parents = (hit.ref,) if hit else ()
            return Motion(parents=parents, blocked=blocked, effort=-v.unit)
        if v.pulse:
            return Motion(v.pulse, via, effort=v.unit)
        # A performed orientation can restart in the circumstances it took
        # up. The original occurrence and the exercise remain separate cuts.
        for t in tips:
            if t.motion.orientation is None:
                continue
            occasion, start = t.sources
            if not any(s.ref == start for s in self.beginnings(g, g.history[occasion])):
                continue
            cue = g.history[t.motion.orientation].view
            keys = tuple(k for k in via if t.ref in g.centers[k].exercise
                         and not g.centers[k].excludes(v, t.issued))
            if (keys and cue.place == v.place and cue.matter == v.matter
                    and set(cue.milieu) <= set(v.milieu)
                    and (cue.handles is None) == (v.handles is None)
                    and (v.handles is None or t.issued[0] in v.handles)):
                return Motion(t.issued, keys, (t.ref,), effort=v.unit)
        if v.matter:
            uptake = self._answer(g, v, via, tips)
            if uptake:
                return uptake
            offer = self._offer(g, v, via)
            if offer:
                return offer
        if v.handles is not None:
            opening = self._entrances(g, v, via, prior)
            if opening:
                return opening
        elif not v.matter:
            for cand in tips:
                if not cand.motion.parents:
                    continue
                # An earlier contribution may restart a passage I extended
                # through a return, even if another voice intervened here.
                m = cand.motion
                if (m.part and m.target != cand.issued and cand.issued[:len(m.part)] == m.part
                        and len(cand.issued) > len(m.part)
                        and any(cand.ref in g.centers[k].contacts for k in via)):
                    return Motion(m.part, via, (cand.ref,), effort=v.unit)
        pulls = {d for k in via if (d := g.distance(g.centers[k], v)) is not None}
        effort = next(iter(pulls)) if len(pulls) == 1 else v.unit if via and not pulls else 0
        return Motion(via=via, effort=effort, blocked=blocked)
