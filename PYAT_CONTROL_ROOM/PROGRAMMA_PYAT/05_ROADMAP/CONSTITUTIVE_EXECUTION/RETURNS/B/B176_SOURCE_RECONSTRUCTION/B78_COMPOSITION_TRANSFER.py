"""Exact composition/within-context decomposition of two eligible count frames.

Different declared frames are not proof of independent sampling, comparable
semantics, or causation. The caller supplies a common context grammar and
explicit target-state meaning; no missing context is silently dropped.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product


@dataclass(frozen=True)
class Interval:
    low: F
    high: F

    def __post_init__(self):
        if type(self.low) is not F or type(self.high) is not F or self.low > self.high:
            raise ValueError('exact ordered rational interval required')

    def scale(self, a):
        return Interval(min(a*self.low,a*self.high),max(a*self.low,a*self.high))

    def __add__(self, other):
        return Interval(self.low+other.low,self.high+other.high)


ZERO=Interval(F(),F())
UNIT=Interval(F(),F(1))


def _frame(rows,axes,context,outcome,domains,positive,eligible_n):
    if type(eligible_n) is not int or eligible_n<=0: raise ValueError('positive eligible denominator required')
    ix=tuple(axes.index(a) for a in context); oi=axes.index(outcome)
    cells=defaultdict(lambda:[0,0,0])
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid count cell')
        if not n: continue
        key=tuple(row[i] for i in ix); y=row[oi]
        if any(type(v) not in (str,int) or v not in domains[a] for a,v in zip(context,key)):
            raise ValueError('unknown or unmapped context; cannot standardize')
        if y is not None and (type(y) not in (str,int) or y not in domains[outcome]):
            raise ValueError('unmapped outcome')
        c=cells[key]; c[0]+=n; c[1]+=n*(y in positive); c[2]+=n*(y is None)
    if sum(v[0] for v in cells.values())!=eligible_n: raise ValueError('eligible denominator not conserved')
    return {k:tuple(v) for k,v in cells.items()}


def _rate(v):
    n,y,u=v
    return UNIT if not n else Interval(F(y,n),F(y+u,n))


def compare(left,right,axes,context,outcome,domains,positive,*,left_n,right_n,cell_cap=4096):
    """Symmetric Kitagawa decomposition, with exact marginal endpoint bounds.

    For every context c, delta = ((w1-w0)/2)*(p1+p0) +
    ((w1+w0)/2)*(p1-p0). The absent side's rate is unidentified [0,1].
    Unknown outcomes in supported cells are explicitly eligible. Individual
    component intervals are sharp, but their endpoints need not co-occur.
    These are modeled rate completions, not invented observations.
    """
    axes,context=tuple(axes),tuple(context); roles=context+(outcome,)
    if (not context or len(set(roles))!=len(roles) or len(set(axes))!=len(axes)
        or not set(roles)<=set(axes) or set(domains)!=set(roles)
        or type(cell_cap) is not int or cell_cap<1): raise ValueError('invalid common context grammar')
    d={a:tuple(domains[a]) for a in roles}; positive=frozenset(positive)
    if any(not vs or len(set(vs))!=len(vs) or any(type(v) not in (str,int) for v in vs) for vs in d.values()):
        raise ValueError('explicit exact state domains required')
    if not positive or not positive<set(d[outcome]) or any(type(v) not in (str,int) for v in positive):
        raise ValueError('explicit nontrivial positive outcome required')
    from math import prod
    if prod(len(d[a]) for a in context)>cell_cap: raise ValueError('context cell cap')
    l=_frame(left,axes,context,outcome,d,positive,left_n); r=_frame(right,axes,context,outcome,d,positive,right_n)
    comp=within=total=ZERO; rows=[]; common=[0,0]
    for c in product(*(d[a] for a in context)):
        a,b=l.get(c,(0,0,0)),r.get(c,(0,0,0)); p,q=_rate(a),_rate(b)
        w,z=F(a[0],left_n),F(b[0],right_n)
        if a[0] and b[0]: common[0]+=a[0]; common[1]+=b[0]
        # Each rate has a coefficient in each linear expression; calculate
        # the total directly to avoid summing incompatible component bounds.
        x=(p+q).scale((z-w)/2); y=(q+p.scale(-1)).scale((z+w)/2)
        t=q.scale(z)+p.scale(-w)
        comp+=x; within+=y; total+=t
        rows.append((c,a,b,p if a[0] else None,q if b[0] else None,x,y,t))
    # Common-support estimate uses renormalized context weights and is a
    # different estimand; preserve the discarded mass explicitly.
    standardized=None
    if all(common):
        x=y=ZERO
        for c,a,b,p,q,*_ in rows:
            if p is None or q is None: continue
            w,z=F(a[0],common[0]),F(b[0],common[1]); weight=(w+z)/2
            x+=p.scale(weight); y+=q.scale(weight)
        standardized=(x,y,y+x.scale(-1))
    return dict(eligible=(left_n,right_n),common_support=tuple(common),
        excluded=(left_n-common[0],right_n-common[1]),contexts=tuple(rows),
        total=total,composition=comp,within=within,common_standardized=standardized,
        grade='EXACT_DESCRIPTIVE_COMPOSITION_BOUNDS_NOT_CAUSATION_OR_SOURCE_AUTHORITY')


def compare_studies(left,right,left_panel,right_panel,context,outcome,domains,positive,**options):
    """Same exact role names/meanings only, incumbent retained Study reader.

    Do not infer semantic equivalence from labels; require exact meaning
    objects and use caller's separately qualified common grammar.
    """
    from mastra.inquiry import Study
    from mastra.families import Held
    if type(left) is not Study or type(right) is not Study or left is right: raise Held('distinct incumbent Studies required')
    lp,rp=tuple(left_panel),tuple(right_panel)
    if lp!=rp: raise Held('explicit same role order required')
    a,b=left._scientific_panel(lp),right._scientific_panel(rp)
    meanings=tuple(left.meanings[k] for k in lp)
    if meanings!=tuple(right.meanings[k] for k in rp): raise Held('changed role meaning; separate crosswalk required')
    if a[0][0]==b[0][0]: raise Held('distinct retained receipt required')
    result=compare(a[1],b[1],lp,context,outcome,domains,positive,
        left_n=sum(n for _,n in a[1]),right_n=sum(n for _,n in b[1]),**options)
    if (left._scientific_panel(lp)!=a or right._scientific_panel(rp)!=b
        or tuple(left.meanings[k] for k in lp)!=meanings or tuple(right.meanings[k] for k in rp)!=meanings):
        raise Held('changed retained comparison grounds')
    return dict(left_pin=a[0],right_pin=b[0],meanings=meanings,comparison=result)
