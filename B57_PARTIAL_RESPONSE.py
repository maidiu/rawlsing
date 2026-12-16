"""B57: sharp finite-frame directional bounds with partially observed pairs.

None means an explicitly eligible unknown response, never a skip or unknown
eligibility. The nine counts must refer to one qualified common frame. This
kernel does not issue that frame, infer missingness or select a completion.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

STATES=(0,1,None)
KEYS=tuple(product(STATES,repeat=2))
FULL=tuple(product((0,1),repeat=2))

@dataclass(frozen=True)
class Extreme:
    value: F
    table: tuple

@dataclass(frozen=True)
class Bound:
    lower: Extreme | None
    upper: Extreme | None
    may_be_undefined: bool
    observed: F | None
    eligible_n: int
    full_n: int

    @property
    def sign(self):
        if self.lower is None: return 'UNDEFINED'
        if self.may_be_undefined: return 'POSSIBLY_UNDEFINED'
        if self.lower.value>0: return 'POSITIVE'
        if self.upper.value<0: return 'NEGATIVE'
        if self.lower.value==self.upper.value==0: return 'ZERO'
        return 'UNRESOLVED_SIGN'


def _counts(counts):
    d=dict(counts)
    if (any(type(v) is not int or v<0 for v in d.values()) or
        any(type(k) is not tuple or len(k)!=2 or any(v is not None and (type(v) is not int or v not in (0,1)) for v in k) for k in d)):
        raise ValueError('invalid eligible partial counts')
    return {k:d.get(k,0) for k in KEYS}


def _rd(t):
    a,b,c,d=t
    return F(d,c+d)-F(b,a+b) if a+b and c+d else None


def _max(d):
    a,b,c,e=(d[k] for k in FULL)
    p,q,g,h,u=(d[k] for k in ((0,None),(1,None),(None,0),(None,1),(None,None)))
    fixed0=a+b+p; fixed1=c+e+q; unknown=g+h+u; n=fixed0+fixed1+unknown
    lo=max(0,1-fixed1); hi=min(unknown,n-1-fixed1)
    if lo>hi: return None
    def complete(k):
        # For a fixed A1 denominator, assign known B1 first, fully unknown
        # second, known B0 last. Assign unknown B optimally within each arm.
        hb=min(k,h); ub=min(max(k-h,0),u); gb=max(k-h-u,0)
        return (a+p+g-gb+u-ub,b+h-hb,c+gb,e+q+hb+ub)
    def score(k): return _rd(complete(k))
    # Increasing before h, decreasing after h+u. Within the middle,
    # RD=1-c/n1-b/n0 is concave. Discrete binary search is exact.
    clamp=lambda x:max(lo,min(hi,x))
    l,r=clamp(h),clamp(h+u)
    while l<r:
        mid=(l+r)//2
        if score(mid)<score(mid+1): l=mid+1
        else: r=mid
    return Extreme(score(l),complete(l))


def pair_bounds(counts, *, direction='forward', eligible_n=None):
    d=_counts(counts); n=sum(d.values())
    if eligible_n is not None and (type(eligible_n) is not int or eligible_n!=n):
        raise ValueError('eligible denominator not conserved')
    if direction not in ('forward','reverse'): raise ValueError('unknown direction')
    if direction=='reverse': d={(b,a):v for (a,b),v in d.items()}
    fixed=tuple(sum(d[a,b] for b in STATES) for a in (0,1))
    upper=_max(d)
    flip=lambda b:None if b is None else 1-b
    low=_max({(a,flip(b)):v for (a,b),v in d.items()})
    def orient(t): return t if direction=='forward' else (t[0],t[2],t[1],t[3])
    lower=None if low is None else Extreme(-low.value,orient((low.table[1],low.table[0],low.table[3],low.table[2])))
    upper=None if upper is None else Extreme(upper.value,orient(upper.table))
    return Bound(lower,upper,not all(fixed),_rd(tuple(d[k] for k in FULL)),n,sum(d[k] for k in FULL))


def contextual(strata,*,max_cells=65536):
    """Exact pooled, local and factorial bounds under separate context counts.

    Bounds across different estimands may have different extremizers. For a
    fixed weighted sum of local risk differences, extremizers combine because
    the strata impose disjoint completion constraints. Undefined arms retained.
    """
    strata=tuple((tuple(c),_counts(d)) for c,d in strata)
    if not strata or type(max_cells) is not int or max_cells<9: raise ValueError('invalid context scope')
    order=len(strata[0][0])
    if order>max_cells.bit_length() or 9*(2**order)>max_cells: raise ValueError('context cell budget exceeded')
    if tuple(c for c,_ in strata)!=tuple(product((0,1),repeat=order)) or any(type(v) is not int for c,_ in strata for v in c):
        raise ValueError('explicit full binary context domain required')
    pooled={k:sum(d[k] for _,d in strata) for k in KEYS}
    if not sum(pooled.values()): raise ValueError('empty eligible frame')
    out=[]
    for direction in ('forward','reverse'):
        p=pair_bounds(pooled,direction=direction)
        local=tuple((c,pair_bounds(d,direction=direction)) for c,d in strata)
        factorial=None
        if all(b.lower is not None for _,b in local):
            def end(maximum):
                vals=[]
                for c,b in local:
                    w=(-1)**(order-sum(c))
                    e=b.upper if (w==1)==maximum else b.lower
                    vals.append((c,w,e))
                return (sum(w*e.value for _,w,e in vals),tuple((c,e.table) for c,_,e in vals))
            factorial=(end(False),end(True),any(b.may_be_undefined for _,b in local))
        signs={b.sign for _,b in local}
        reversal=(p.sign=='POSITIVE' and signs=={'NEGATIVE'}) or (p.sign=='NEGATIVE' and signs=={'POSITIVE'})
        out.append(dict(direction=direction,pooled=p,local=local,factorial=factorial,
            robust_pooled_reversal=reversal,robust_opposing_contexts={'NEGATIVE','POSITIVE'}<=signs))
    return tuple(out)


def complete_study(study,panel,pair,context,*,max_cells=65536):
    """Reuse actual retained complete cases only; no fabricated missing cells."""
    from mastra.inquiry import Study
    from mastra.predict import cells
    from mastra.families import Held
    if type(study) is not Study: raise Held('admitted Study required')
    panel,pair,context=tuple(panel),tuple(pair),tuple(context); focus=pair+context
    if len(pair)!=2 or len(set(focus))!=len(focus) or not set(focus)<=set(panel): raise Held('invalid focus')
    if len(context)>max_cells.bit_length() or 9*2**len(context)>max_cells: raise Held('context cell budget exceeded')
    study._roles(panel); p=study.panels[panel]; answer=study._read(panel)['answer']; rows=cells(answer)
    ms=tuple(study.meanings[a] for a in panel)
    if answer.ref!=p.receipt.ref: raise Held('changed retained panel')
    for a in focus: study._partition(a,{r[panel.index(a)] for r,n in rows})
    grid={c:{} for c in product((0,1),repeat=len(context))}
    for r,n in rows:
        bits=tuple(int(r[panel.index(a)] in study.meanings[a].positive) for a in focus)
        d=grid[bits[2:]]; d[bits[:2]]=d.get(bits[:2],0)+n
    result=contextual(grid.items(),max_cells=max_cells)
    if study._read(panel)['answer'].ref!=answer.ref or tuple(study.meanings[a] for a in panel)!=ms:
        raise Held('changed retained grounds')
    return dict(receipt=answer.ref,product_root=p.product_root,components=p.components,meanings=ms,
                result=result,grade='COMPLETE_CASE_ONLY_NOT_MISSINGNESS_INGRESS')
