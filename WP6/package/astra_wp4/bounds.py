"""Local clocks and reversible limits. A successor needs a settled cut."""
from dataclasses import dataclass, replace
from .base import Receipt
from .forms import need


@dataclass(frozen=True, slots=True)
class Bounds:
    time: int = 0
    used: int = 0
    reserved: int = 0
    rest: int = 0
    wake: int = 0
    wear: int = 0
    burst: int = 0
    error: int = 0
    rise: int = 0
    tail: int = 0
    levels: tuple = ()
    kinetics: tuple = (1, 1, 48, 3)
    floors: tuple = ()
    initial: int = 4
    resolution: int = 0
    last: str = ''
    pending: tuple = ()
    benchmark: int = 0
    excess: int = 0
    occupied: int = 0
    deprivation: int = 0

    def __post_init__(self):
        need(len(self.kinetics) == 4 and all(type(x) is int and x > 0 for x in
             (*self.kinetics, self.initial)), 'initial extent')
        need(all(type(n) is int and n > 0 for _,n in self.floors), 'floor')

    @property
    def ceiling(self):
        return max(1, 48 - self.wear // 64)

    @property
    def width(self):
        return max(1, min(self.kinetics[2], self.ceiling,
                          self.initial + self.time // 4) - self.wake // 4)

    @property
    def residual_width(self):
        return max(0, self.width - self.occupied)

    @property
    def force(self):
        return max(1, min(self.initial + self.time // 4, self.ceiling) - self.burst)

    @property
    def estimate(self):
        return max(1, self.force - self.error)

    @property
    def scale(self):
        return max(self.kinetics[1], 8 - self.resolution // 4) + self.wake // 24

    def fits(self, v, words):
        return len(words) <= self.width and v.load <= self.force

    def contour(self, v):
        return tuple((b-a >= self.scale) - (a-b >= self.scale)
                     for a,b in zip(v.intervals, v.intervals[1:]))

    def advance(self, v, m, y):
        spent = m.effort
        need(spent <= v.free and (not spent or self.fits(v, m.target)), 'extent')
        dt = v.ticks or max(1, spent)
        start, peak, end = y.strain or (0,0,0)
        need(peak >= max(start, end) and min(start,end) >= 0, 'strain order')
        levels = {k:(x,top) for k,x,top in self.levels}
        for k,a,b in y.changes:
            if k in v.local:
                _,top = levels.get(k,(a,a))
                need(levels.get(k,(a,a))[0] == a, 'discontinuous')
                levels[k] = b,max(top,b)
        switch,_,_,recovery = self.kinetics
        cost = switch if self.last and self.last != v.place and spent else 0
        load = v.held + spent
        quiet = dt - v.rest - load
        wake = max(0, self.wake + load + cost - recovery*v.rest)
        resolution = min(28,self.resolution+min(4,dt+spent)) if len(v.intervals)>1 else max(
            0,self.resolution-dt)
        pending = {c:(n,t,locked) for c,n,t,locked in self.pending}
        turned = False
        depth = 0
        for t in m.traces:
            c = t.center
            n,at,locked = pending.get(c,(0,self.time,False))
            if c in m.via and y.made:
                n = max(0,n-spent)
                locked = False
                turned |= any((b-a)*sign < 0 for k,sign,*_ in t.evidence
                              for name,a,b in y.changes if name == k)
                if t.joined and t.returns and v.seen and any(v.echo):
                    depth = len(t.joined)+len(t.returns)+len(v.seen)
            elif c in m.blocked or t.effort:
                n += t.effort or 1
                locked = c in m.blocked or locked
            if n:
                pending[c] = n,self.time+dt,locked
            else:
                pending.pop(c,None)
        lock = sum(n for n,_,locked in pending.values() if locked)
        deficit = sum(max(0,base-levels[k][0]) for k,base in self.floors if k in levels)
        lag = max(0,self.deprivation+(dt if deficit else -v.rest))
        vent = bool(v.intervals and v.intervals == v.sync and v.seen) or (
            not v.outward and spent and y.made)
        if vent:
            pending = {c:((n+1)//2,t,l) for c,(n,t,l) in pending.items()}
            lock = (lock+1)//2
        drop = max(0,start-end)
        tax = len(m.cuts)
        stress = 4*end + max(0,wake-48) + lock
        if m.blocked and not v.rest:
            stress += lock * tax * 2
        wear = max(0,self.wear + stress - v.rest) + v.silent
        relief = int(any(b>a for k,a,b in y.changes if k in v.local))
        return replace(self, time=self.time+dt, used=self.used+spent,
            reserved=self.reserved+v.held, rest=self.rest+v.rest, wake=wake, wear=wear,
            burst=max(0,self.burst-quiet-2*v.rest)+tax,
            error=max(0,self.error+(spent if not y.made else 0 if turned else -spent)
                      + m.shock-v.rest),
            rise=max(lock,m.shock,max(self.rise-dt,peak-start-v.rest)-drop-relief),
            tail=max(lock,self.tail+end-drop-v.rest-(lock if vent else 0)),
            levels=tuple((k,x,top) for k,(x,top) in sorted(levels.items())),
            last=v.place if spent else self.last, resolution=resolution,deprivation=lag,
            pending=tuple((c,*row) for c,row in sorted(pending.items())),
            benchmark=max(self.benchmark,depth), occupied=m.focus if y.made else 0,
            excess=min(drop,self.ceiling-spent) if y.made and (v.seen or m.cuts)
                and self.ceiling>spent+end else 0)


@dataclass(frozen=True)
class Entry(Receipt):
    bounds: Bounds = Bounds()
