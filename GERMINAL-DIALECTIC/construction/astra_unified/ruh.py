"""Continuations of situated exercise. Only local events are available here."""
from germ import Motion, common, compose, fixed, readings, recover, separate, shared_start


class Ruh:
    def __init__(self):
        # Perceptible sites, not global time, find candidates. A product
        # still has to enter what follows to make a productive link.
        self.last: dict[str, int] = {}

    def incorporate(self, g, r):
        if not r.issued:
            return
        m = r.motion
        self.last[r.view.place] = r.ref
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

    def _answer(self, g, v, via, previous):
        # A familiar relation can be encountered in what I did not
        # occasion. A fragment of mine inside the fixed portion is not
        # evidence that I supplied its variable position.
        matched = [(path, refs, part) for k in via
                   for path, refs in g.openings(g.centers[k])
                   if (part := recover(path, v.matter))]
        if matched and not any(previous and previous.issued == a for _, _, a in matched):
            candidates = tuple(dict.fromkeys(fixed(p) for p, _, _ in matched))
            support = tuple(dict.fromkeys(i for _, refs, _ in matched for i in refs))
            parts = {a for _, _, a in matched}
            part = next(iter(parts)) if len(parts) == 1 else ()
            return Motion(shared_start(candidates), via, support, readings(part, v.matter),
                          part, candidates, effort=v.unit, compared=True)
        if previous and readings(previous.issued, v.matter):
            part, parents = previous.issued, (previous.ref,)
        elif v.beside:
            part, parents = v.beside, ()
        else:
            return None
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
                      effort=v.unit, compared=not parents)

    def _offer(self, g, v, via):
        # A way of acting upon received material and the relation that
        # brings it into exercise can be lost independently.
        bids = []
        for k in via:
            c = g.centers[k]
            for path, contacts in g.openings(c):
                literal = fixed(path)
                if any(v.matter[i:i+len(literal)] == literal for i in range(len(v.matter))):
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
                common = set.intersection(*(set(g.history[i].view.milieu) for i in refs))
                other = [g.history[i].view.milieu for js, b, _ in bids
                         if b != product for i in js]
                cue = separate(common, other)
                if cue and set(cue) <= set(v.milieu):
                    fits.append(bid)
            bids = fits or bids
        parents = tuple(dict.fromkeys(i for refs, _, _ in bids for i in refs))
        return Motion(shared_start([b for _, b, _ in bids]), via, parents,
                      rivals=alternatives, effort=v.unit if all(x[2] for x in bids) else 0)

    def _entrances(self, g, v, via, previous):
        # Which of these actual beginnings have mediated a further exercise?
        bids, changed, known = {}, {}, set()
        for k in via:
            c = g.centers[k]
            members = {}
            for i in c.contacts:
                r = g.history[i]
                source = g.history[r.motion.parents[0]]
                a = source.issued
                if (not source.view.handles or not a or a[0] not in source.view.handles
                        or not set(source.view.milieu).intersection(v.milieu)):
                    continue
                known.add(a)
                if any(lost == a and set(cue) <= set(v.milieu)
                       for _, cue, lost in c.exclusions):
                    continue
                bids[a] = i
                members[i] = a
            for _, refs in g.openings(c):
                here = {members[i]:i for i in refs if i in members}
                if len(here) > 1:
                    changed.update(here)
        live = {a:i for a, i in bids.items() if a[0] in v.handles}
        unmet = ()
        if previous and previous.ref in bids.values() and previous.issued != previous.motion.target:
            part = previous.motion.part
            if part in live:
                live = {part: previous.ref}
            elif part in bids:
                unmet = part
        if changed and not live and not unmet:
            # The variable beginnings have mediated new powers. The new
            # alternatives can occupy that position before any result is known.
            trials = tuple((x,) for x in v.handles if (x,) not in known)
            if trials:
                return Motion(shared_start(trials), via, tuple(changed.values()),
                              rivals=trials, effort=v.unit)
        if live or unmet:
            return Motion(shared_start(live), via, tuple(live.values()), rivals=tuple(bids),
                          effort=v.unit, unmet=unmet)

    def solicit(self, g, v):
        routes = g.routes(v)
        via = tuple(k for k in routes if not g.centers[k].closed(v))
        blocked = tuple(k for k in routes if k not in via)
        prior = g.history.get(self.last.get(v.place))
        if blocked and not via:
            parents = (prior.ref,) if prior and set(prior.motion.via).intersection(blocked) else ()
            return Motion(parents=parents, blocked=blocked, effort=-v.unit)
        if v.pulse:
            return Motion(v.pulse, via, effort=v.unit)
        if v.matter:
            uptake = self._answer(g, v, via, prior)
            if uptake:
                return uptake
            offer = self._offer(g, v, via)
            if offer:
                return offer
        if v.handles is not None:
            opening = self._entrances(g, v, via, prior)
            if opening:
                return opening
        elif not v.matter and prior and prior.motion.parents:
            # The earlier contribution may restart a passage I extended
            # through a return. A completed exercise can still solicit elsewhere.
            m = prior.motion
            if (m.part and m.target != prior.issued and prior.issued[:len(m.part)] == m.part
                    and len(prior.issued) > len(m.part)
                    and any(prior.ref in g.centers[k].contacts for k in via)):
                return Motion(m.part, via, (prior.ref,), effort=v.unit)
        pulls = {d for k in via if (d := g.distance(g.centers[k], v)) is not None}
        effort = next(iter(pulls)) if len(pulls) == 1 else v.unit if via and not pulls else 0
        return Motion(via=via, effort=effort, blocked=blocked)
