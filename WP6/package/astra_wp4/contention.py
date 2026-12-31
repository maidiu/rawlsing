"""Competing local paths. All comparisons reduce to receipt references."""
from collections import defaultdict
from fractions import Fraction

from .forms import Trace, distinct
from .history import admitted, varied


def directions(rows):
    """An equal number of reversals does not erase the previous direction."""
    groups = defaultdict(list)
    for r in rows:
        for k, a, b in r.result.changes:
            if b != a:
                groups[k].append((r.ref, b-a))
    for k, changes in sorted(groups.items()):
        net = side = count = 0
        for _, d in changes:
            net += d
            count += (d>0)-(d<0)
            if net:
                side = (net > 0) - (net < 0)
        yield k, side, tuple(i for i,d in changes if d * side > 0), tuple(
            i for i,d in changes if d * side < 0), Fraction(net), count


def opposing(g, k, rule):
    # Merely seeing another change is insufficient. Require a distinct
    # operation I exercised with variation, then used without its handles.
    groups = defaultdict(list)
    for i in g.refs(('', k)):
        r = g.history[i]
        other = admitted(r)
        if other and other != rule:
            groups[other].append(r)
    for other, rows in groups.items():
        proof = varied(rows, other)
        if not proof:
            continue
        for name, side, refs, *_ in directions(rows):
            if name == k and side > 0:
                for i in refs:
                    r = g.history[i]
                    if (i > max(proof) and (r.motion.chosen or r.sources or r.motion.paths) and r.motion.complete
                            and (r.view.handles is None or r.sources)):
                        yield k, i


def pressure_of(g, c):
    for center,n,when,locked in g.bounds.pending:
        if center == c:
            return ((center,n),), Fraction(n, 1 if locked else 1+g.bounds.time-when)
    return (), Fraction()


def cue(v):
    return tuple(tuple(i for i,x in enumerate(v.matter) if x == word)
                 for word in v.beside)


def readings(g, rows):
    state = g.bounds
    series, declines = {}, []
    for v, m in rows:
        for o in m.openings:
            if not o.previous:
                continue
            history = tuple(g.history[i] for i in o.witnesses)
            signs = tuple(directions(history))
            series[o.center] = v, m, o, history, signs
            if (o.rate is not None and o.rate < 0 and o.distance >= 0
                    and o.distance + max(1,v.ticks)*o.rate <= 0):
                declines.extend((k, o.center, o.distance, o.rate) for k, *_ in signs)

    traces = {}
    for c, (v,m,o,history,signs) in series.items():
        waiting,pressure = pressure_of(g,c)
        opposed, falls, gaps, costs = [], [], [], []
        for k, sign, yes, no, net, count in signs:
            opposed.extend((k, other) for other, (_, _, _, _, other_signs) in series.items()
                           if any(name == k and s != sign for name,s,*_ in other_signs))
            falls.extend(d for d in declines if d[0] == k)
            if sign > 0:
                floor = dict(state.floors).get(k,0)
                x,top = next(((x,top) for key,x,top in state.levels if key==k),(0,0))
                if max(floor,top)>x:
                    gaps.append((k,Fraction(max(floor,top)-x,max(1,floor,top)),x<floor))
            else:
                costs.extend(opposing(g, k, o.rule))

        matched = tuple(r.ref for r in history
                        if (o.cues and set(o.cues).intersection(v.milieu) and
                    (state.deprivation<180 or len(v.seen)>1))
                   or (r.view.at in v.echo and (state.deprivation<180 or len(v.seen)>1))
                        or (v.intervals and r.motion.contour == state.contour(v)
                            and any(r.motion.contour))
                        or (v.beside and any(cue(v)) and cue(r.view) == cue(v)))
        joins = tuple(r.ref for r in history if any(
            any(x.who != r.view.who for x in path) for path in r.motion.paths)
            or (r.view.echo and any(r.view.echo)) or r.sources)
        efforts = {len(b.slots)*v.load for b in m.bids if b.opening.center == c}
        # A permeable route can take up a change left unresolved elsewhere.
        for origin,amount,stamp,locked in state.pending:
            if origin==c or not locked:
                continue
            first = g.history[origin]
            for k,a,b in first.result.changes:
                if any(name==k and (b-a)*side>0 for name,side,*_ in signs):
                    pressure += Fraction(amount,1+max(0,state.time-stamp))
                    waiting += ((origin,amount),)
                elif state.tail and any(name==k and (b-a)*side<0 for name,side,*_ in signs):
                    pressure += Fraction(min(state.tail,amount),2+len(costs))
        traces[c] = Trace(c, signs, tuple(opposed), waiting, pressure, tuple(falls),
                          tuple(gaps), matched, o.proved, joins, tuple(costs),
                          min(efforts, default=0))
    return traces


def prefer(items, key):
    pairs = [(x, key(x)) for x in items]
    top = max(y for _,y in pairs)
    return [x for x,y in pairs if y == top]


def select(g, rows, traces):
    """Apply local constraints before comparing commensurable measurements."""
    state = g.bounds
    active = [(v, b) for v,m in rows for b in m.bids]
    if len(active) < 2:
        return active

    def record(x):
        return traces[x[1].opening.center]

    def here(x):
        return tuple(g.history[i] for i in x[1].opening.witnesses)

    def rising(x):
        t = record(x)
        return any(sign > 0 and k == d[0] for k,sign,*_ in t.evidence for d in t.falls)

    def exposed(x):
        return any(r.result.strain and r.result.strain[1] > r.result.strain[0]
                   for r in here(x))

    def practiced(x):
        t = record(x)
        return len(t.returns)+state.excess > state.tail

    # Current material limits and the error of earlier attempts are distinct.
    active = prefer(active, lambda x: x[0].load <= state.estimate)
    active = prefer(active, rising)
    def urgency(x):
        t = record(x)
        return max((ratio for _,ratio,low in t.gaps if low),default=Fraction())
    # A finite margin comes from actual effort before the current shortage.
    floors = dict(state.floors)
    short = {k:floors[k]-x for k,x,top in state.levels if k in floors and x<floors[k]}
    def reserve(x):
        t = record(x)
        return sum(g.history[i].motion.effort for i in t.returns
                   if not any(n in floors and b<floors[n]
                              for n,b,_ in g.history[i].bounds.levels))
    if short and any(urgency(x) for x in active):
        backed = [x for x in active if not urgency(x) and reserve(x)>=sum(short.values())]
        if backed:
            active = backed
    active = prefer(active,urgency)
    if state.rise:
        active = prefer(active, lambda x: not exposed(x))
    active = prefer(active, lambda x: not record(x).costs)
    def value(x):
        t = record(x)
        gap = max((ratio for _,ratio,_ in t.gaps),default=Fraction())
        return x[1].opening.yield_ratio*(1+gap)
    active = prefer(active,value)
    active = prefer(active, lambda x: len(record(x).matched))
    active = prefer(active, lambda x: practiced(x) and bool(record(x).joined))
    active = prefer(active, practiced)
    # Only compare distances calibrated on the same sample. An interrupted
    # bid can resume when its still outstanding work spans the difference.
    if (all(b.opening.distance is not None for _,b in active)
            and len({v.sample for v,_ in active}) == 1):
        nearest = min(b.opening.distance for _,b in active)
        active = [x for x in active if x[1].opening.distance - nearest <= record(x).pressure]
    active = prefer(active, lambda x: record(x).pressure)
    if len(active) > 1:
        active = prefer(active, lambda x: any(r.view.matter == x[0].matter for r in here(x)))
        subs = {(v,p.source) for v,b in active if b.opening.proved and not b.opening.reversed
                and b.sub is None for p in b.opening.rule.parts}
        active = [(v,b) for v,b in active if (v,b.opening.rule) not in subs]
    return active
