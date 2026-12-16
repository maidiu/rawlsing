"""Cross-frame risk-contrast change, separated from compositional distortion.

Conditioning roles must be observed. Eligible unknown outcomes are bounded,
not imputed. A common reference is symmetric pooled context mass, not a
causal intervention or a population weight. Reuse B78's exact count algebra.
"""
from fractions import Fraction as F
from itertools import product
from math import prod
from B78_COMPOSITION_TRANSFER import Interval, ZERO, _frame, _rate


def compare(left,right,axes,context,exposure,outcome,domains,exposed,positive,*,left_n,right_n,cell_cap=4096):
    axes,context=tuple(axes),tuple(context); roles=context+(exposure,outcome)
    if (not context or len(set(roles))!=len(roles) or len(set(axes))!=len(axes)
        or not set(roles)<=set(axes) or set(domains)!=set(roles)
        or type(cell_cap) is not int or cell_cap<1): raise ValueError('invalid relational grammar')
    d={a:tuple(domains[a]) for a in roles}; exposed=frozenset(exposed); positive=frozenset(positive)
    if any(not v or len(set(v))!=len(v) or any(type(s) not in (int,str) for s in v) for v in d.values()): raise ValueError('exact state domains required')
    if (len(d[exposure])!=2 or len(exposed)!=1 or not exposed<set(d[exposure])
        or not positive or not positive<set(d[outcome])
        or any(type(v) not in (int,str) for v in exposed|positive)): raise ValueError('explicit binary contrast required')
    if 2*prod(len(d[a]) for a in context)>cell_cap: raise ValueError('context cell cap')
    a0,a1=next(v for v in d[exposure] if v not in exposed),next(iter(exposed))
    data=(_frame(left,axes,context+(exposure,),outcome,d,positive,left_n),
          _frame(right,axes,context+(exposure,),outcome,d,positive,right_n))
    den=tuple(tuple(sum(v[0] for k,v in f.items() if k[-1]==a) for a in (a0,a1)) for f in data)
    if any(not n for ds in den for n in ds): return dict(status='HELD',reason='ABSENT_GLOBAL_EXPOSURE_ARM',arm_denominators=den)
    cells=[]; common=[0,0]; common_weight=F(); weights=[]
    for c in product(*(d[k] for k in context)):
        counts=tuple(tuple(f.get(c+(a,),(0,0,0)) for a in (a0,a1)) for f in data)
        rates=tuple(tuple(_rate(v) for v in fs) for fs in counts)
        mass=tuple(sum(v[0] for v in fs) for fs in counts)
        w=(F(mass[0],left_n)+F(mass[1],right_n))/2
        overlap=all(v[0] for fs in counts for v in fs)
        if overlap:
            common_weight+=w
            for i in range(2): common[i]+=mass[i]
        cells.append((c,counts,rates,w,overlap))
    pooled=[ZERO,ZERO]; standard=[ZERO,ZERO]; distortion=[ZERO,ZERO]; comp=[ZERO,ZERO]; detail=[]
    for c,counts,rates,w,overlap in cells:
        local=[]
        for i in range(2):
            r0,r1=rates[i]; n0,n1=(v[0] for v in counts[i]); u,v=F(n0,den[i][0]),F(n1,den[i][1])
            pooled[i]+=r1.scale(v)+r0.scale(-u)
            standard[i]+=(r1+r0.scale(-1)).scale(w)
            # Direct coefficients are essential: subtracting separately
            # bounded pooled and standardized intervals is not sharp.
            distortion[i]+=r1.scale(v-w)+r0.scale(w-u)
            if overlap: comp[i]+=(r1+r0.scale(-1)).scale(w/common_weight)
            local.append((r1+r0.scale(-1) if n0 and n1 else None,(u,v)))
        detail.append((c,counts,w,overlap,tuple(local)))
    change=lambda p:p[1]+p[0].scale(-1)
    return dict(status='ASSESSED',eligible=(left_n,right_n),arm_denominators=den,
        contexts=tuple(detail),pooled=tuple(pooled),standardized=tuple(standard),
        composition_distortion=tuple(distortion),pooled_change=change(pooled),
        standardized_change=change(standard),composition_change=change(distortion),
        common_support=tuple(common),excluded=(left_n-common[0],right_n-common[1]),
        common_standardized=tuple(comp) if common_weight else None,
        common_change=change(comp) if common_weight else None,
        grade='DESCRIPTIVE_DIRECTIONAL_CONTRAST_TRANSFER_NOT_CAUSAL')


def bidirectional(left,right,axes,context,pair,domains,positives,**options):
    """Two distinct descriptive contrasts. Unknown conditioning is a refusal,
    not a license to delete rows or pretend both directional denominators agree.
    """
    left,right=tuple(left),tuple(right); a,b=pair
    if len(domains[a])!=2 or len(domains[b])!=2: raise ValueError('binary axes required for both directions')
    result=[]
    for x,y in ((a,b),(b,a)):
        i=tuple(axes).index(x)
        if any(n and row[i] is None for row,n in left+right):
            result.append(((x,y),dict(status='HELD',reason='UNKNOWN_CONDITIONING_ROLE')))
        else: result.append(((x,y),compare(left,right,axes,context,x,y,domains,positives[x],positives[y],**options)))
    return tuple(result)
