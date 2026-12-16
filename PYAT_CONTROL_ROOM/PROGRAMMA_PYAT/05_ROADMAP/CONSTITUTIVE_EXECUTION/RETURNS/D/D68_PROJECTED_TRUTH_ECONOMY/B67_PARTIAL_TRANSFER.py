"""B67: sharp completion bounds for frozen event transfer with eligible unknowns.

None denotes an explicitly eligible unknown state; no eligibility authority is
created. Disjoint condition/event roles make the two conjunction possibilities
independent within a partial count cell. No completion is selected.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from B66_FROZEN_TRANSFER import Frozen,_state

KEYS=tuple(product((0,1,None),repeat=2))

@dataclass(frozen=True)
class Extreme:
    rate: F
    table: tuple

@dataclass(frozen=True)
class EventBounds:
    lower: Extreme | None
    upper: Extreme | None
    may_be_undefined: bool
    eligible_n: int
    known_condition_n: int


def conditional(counts):
    """Bounds on P(E=1|C=1) with binary/unknown C,E counts."""
    d=dict(counts)
    if any(type(v) is not int or v<0 for v in d.values()) or any(type(k) is not tuple or len(k)!=2 or any(v is not None and (type(v) is not int or v not in (0,1)) for v in k) for k in d):
        raise ValueError('invalid partial truth counts')
    d={k:d.get(k,0) for k in KEYS}; fixed=sum(d[1,e] for e in (0,1,None)); possible=fixed+sum(d[None,e] for e in (0,1,None))
    def extreme(upper):
        table=[0]*4; excluded=[]
        for (c,e),n in d.items():
            e2=int(upper) if e is None else e
            c2=int(e2==int(upper)) if c is None else c
            table[2*c2+e2]+=n
            if c is None and not c2 and n: excluded.append(e2)
        if not sum(table[2:]):
            if not excluded: return None
            e=excluded[0]; table[e]-=1; table[2+e]+=1
        return Extreme(F(table[3],table[2]+table[3]),tuple(table))
    return EventBounds(extreme(False) if possible else None,extreme(True) if possible else None,not fixed,sum(d.values()),fixed)


def assess(frozen,frame,rows,axes,mapping,*,eligible_n):
    if type(frozen) is not Frozen or type(frame) is not str or not frame or frame==frozen.frame or type(eligible_n) is not int or eligible_n<0:
        raise ValueError('distinct declared eligible target frame required')
    axes=tuple(axes); source=dict(frozen.domains); needed={a for h in frozen.hypotheses for a,_ in h.condition+h.event}
    if len(set(axes))!=len(axes) or set(mapping)!=needed: raise ValueError('complete explicit role mapping required')
    dest={}; trans={}
    for a,(b,pairs) in mapping.items():
        pairs=tuple(pairs); lookup=dict(pairs)
        if b not in axes or len(lookup)!=len(pairs) or len(set(lookup.values()))!=len(pairs) or set(lookup.values())!=set(source[a]):
            raise ValueError('state mapping must be bijective onto source domain')
        for x,y in pairs: _state(x); _state(y)
        dest[a]=axes.index(b); trans[a]=lookup
    if len(set(dest.values()))!=len(dest): raise ValueError('target axis reused')
    for h in frozen.hypotheses:
        c=[a for a,_ in h.condition]; e=[a for a,_ in h.event]
        if len(set(c+e))!=len(c+e) or not e: raise ValueError('disjoint conjunction roles required')
    def truth(conjunction,values):
        if any(values[a] is not None and values[a]!=v for a,v in conjunction): return 0
        # Singleton domains make an unknown state logically determined.
        return None if any(values[a] is None and len(source[a])>1 for a,_ in conjunction) else 1
    counts=[dict.fromkeys(KEYS,0) for _ in frozen.hypotheses]; total=0
    # Compress only the validated, mapped role projection, never the input
    # row identity or count validation. Bounded and local to this assessment.
    pending={}
    def flush():
        for pattern,n in pending.items():
            values=dict(zip(dest,pattern))
            for h,d in zip(frozen.hypotheses,counts): d[truth(h.condition,values),truth(h.event,values)]+=n
        pending.clear()
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid eligible count')
        if not n: continue
        values={}
        for a,i in dest.items():
            v=row[i]
            if v is None: values[a]=None; continue
            _state(v)
            if v not in trans[a]: raise ValueError('unmapped positive target state')
            values[a]=trans[a][v]
        total+=n
        pattern=tuple(values[a] for a in dest)
        if len(pending)>=4096 and pattern not in pending: flush()
        pending[pattern]=pending.get(pattern,0)+n
    flush()
    if total!=eligible_n: raise ValueError('eligible denominator not conserved')
    out=[]
    for h,d in zip(frozen.hypotheses,counts):
        b=conditional(d)
        if b.lower is None:
            out.append(dict(hypothesis=h,truth_counts=tuple(d.items()),bounds=b,residual=None,loss_difference=None,status='NO_POSSIBLE_SUPPORT')); continue
        lo,hi=b.lower.rate,b.upper.rate; delta=(lo-h.q,hi-h.q)
        diff=lambda r:h.p*h.p-h.q*h.q-2*(h.p-h.q)*r
        advantage=tuple(sorted((diff(lo),diff(hi))))
        oriented=tuple(sorted((h.direction*delta[0],h.direction*delta[1])))
        if b.may_be_undefined: status='POSSIBLY_NO_SUPPORT'
        elif oriented[0]>0: status='ROBUST_REPLICATION'
        elif oriented[1]<0: status='ROBUST_REVERSAL'
        elif oriented==(0,0): status='NO_RESIDUAL'
        else: status='UNRESOLVED_DIRECTION'
        out.append(dict(hypothesis=h,truth_counts=tuple(d.items()),bounds=b,residual=delta,loss_difference=advantage,status=status))
    return dict(training_frame=frozen.frame,training_digest=frozen.digest,target_frame=frame,eligible_n=total,results=tuple(out),
                grade='SHARP_ELIGIBLE_COMPLETION_BOUNDS_NOT_SOURCE_AUTHORITY')
