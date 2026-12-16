"""Bounded held-block discovery of contextual composition explanations.

Select context subsets using training frames only. A reduction in a descriptive
contrast under standardization is not a causal explanation or a proof that
selected variables are appropriate controls. Reuse B79's exact bounds.
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb, prod
from B79_RELATIONAL_TRANSFER import compare


def _scopes(features,order,budget):
    streams={k:iter(combinations(features,k)) for k in range(1,order+1)}
    seen=dict.fromkeys(streams,0); out=[]
    while streams and len(out)<budget:
        for k in tuple(streams):
            s=next(streams[k],None)
            if s is None: del streams[k]; continue
            out.append(s); seen[k]+=1
            if len(out)==budget: break
    return tuple(out),tuple((k,seen[k],comb(len(features),k)-seen[k]) for k in seen)


def _abs_bounds(interval):
    lo,hi=interval.low,interval.high
    return (F() if lo<=0<=hi else min(abs(lo),abs(hi)),max(abs(lo),abs(hi)))


def discover(left,right,axes,features,block,exposure,outcome,domains,exposed,positive,*,
             left_n,right_n,max_order,scope_budget,cell_cap=4096,work_cap=10000000):
    axes,features=tuple(axes),tuple(features); roles=features+(block,exposure,outcome)
    if (len(set(roles))!=len(roles) or len(set(axes))!=len(axes) or not set(roles)<=set(axes)
        or set(domains)!=set(roles) or type(max_order) is not int or not 1<=max_order<=len(features)
        or type(scope_budget) is not int or scope_budget<0 or any(type(v) is not int or v<1 for v in (cell_cap,work_cap,left_n,right_n))):
        raise ValueError('explicit finite composition discovery grammar required')
    d={a:tuple(domains[a]) for a in roles}; exposed=tuple(exposed); positive=tuple(positive)
    if any(not v or len(set(v))!=len(v) or any(type(s) not in (str,int) for s in v) for v in d.values()): raise ValueError('invalid state domain')
    if len(d[exposure])!=2 or len(set(exposed))!=1 or not set(exposed)<set(d[exposure]) or not positive or not set(positive)<set(d[outcome]) or any(type(v) not in (str,int) for v in exposed+positive): raise ValueError('invalid directional contrast')
    ix={a:axes.index(a) for a in roles}
    def collect(rows,N):
        rs=[]; n=0
        for row,c in rows:
            row=tuple(row)
            if len(row)!=len(axes) or type(c) is not int or c<0: raise ValueError('invalid count cell')
            if not c: continue
            for a in roles:
                v=row[ix[a]]
                if v is None and a in features+(outcome,): continue
                if type(v) not in (str,int) or v not in d[a]: raise ValueError('unmapped required state')
            rs.append((row,c)); n+=c
        if n!=N: raise ValueError('eligible denominator not conserved')
        return tuple(rs)
    left,right=collect(left,left_n),collect(right,right_n)
    bl=tuple(k for k in d[block] if any(r[ix[block]]==k for r,n in left+right))
    if len(bl)<2: raise ValueError('at least two blocks required')
    scopes,census=_scopes(features,max_order,scope_budget)
    kept=[]; held=[]; work=0
    for s in scopes:
        cells=2*prod(len(d[a]) for a in s)
        estimate=2*len(bl)*(len(left)+len(right)+cells)
        if cells>cell_cap: held.append((s,'CONTEXT_CAP')); continue
        if work+estimate>work_cap: held.append((s,'WORK_CAP')); continue
        kept.append(s); work+=estimate
    # A named constant context explicitly denotes a collapsed comparison.
    synthetic='@B80:POOLED'
    if synthetic in axes: raise ValueError('reserved derived context')
    def assess(a,b,s):
        na,nb=sum(n for _,n in a),sum(n for _,n in b)
        if not na or not nb: return dict(status='HELD',reason='ABSENT_FRAME_IN_BLOCK',eligible=(na,nb))
        if any(r[ix[k]] is None for r,n in a+b for k in s): return dict(status='HELD',reason='UNKNOWN_CONTEXT',eligible=(na,nb))
        ds={k:d[k] for k in s+(exposure,outcome)}; ax=axes
        if not s:
            ax=axes+(synthetic,); s=(synthetic,); ds[synthetic]=(0,)
            a=tuple((r+(0,),n) for r,n in a); b=tuple((r+(0,),n) for r,n in b)
        return compare(a,b,ax,s,exposure,outcome,ds,exposed,positive,left_n=na,right_n=nb,cell_cap=cell_cap)
    def gain(q):
        # Require strictly positive guaranteed attenuation, not a midpoint or
        # selected completion. Full common support required for nomination.
        if q['status']!='ASSESSED' or q['excluded']!=(0,0): return None
        return _abs_bounds(q['pooled_change'])[0]-_abs_bounds(q['standardized_change'])[1]
    folds=[]
    for h in bl:
        train=tuple(tuple((r,n) for r,n in rs if r[ix[block]]!=h) for rs in (left,right))
        test=tuple(tuple((r,n) for r,n in rs if r[ix[block]]==h) for rs in (left,right))
        baseline=assess(*train,()); tests=[]; options=[]
        for s in kept:
            q=assess(*train,s); g=gain(q); tests.append((s,q,g))
            if g is not None and g>0: options.append((g,s))
        selected=min(options,key=lambda x:(-x[0],len(x[1]),kept.index(x[1])),default=None)
        s=() if selected is None else selected[1]; observed=assess(*test,s); held_gain=gain(observed)
        disposition=('NO_TRAINING_NOMINATION' if selected is None else
            'HELD_COMPARABILITY' if held_gain is None else
            'REPLICATED_ATTENUATION' if held_gain>0 else 'ADVERSE_NO_ATTENUATION')
        folds.append(dict(block=h,training_baseline=baseline,training_candidates=tuple(tests),selected=s,
            training_gain=None if selected is None else selected[0],held=observed,held_gain=held_gain,disposition=disposition))
    return dict(eligible=(left_n,right_n),folds=tuple(folds),scope_census=census,scope_held=tuple(held),
        work_proxy=work,grade='TRAINING_SELECTED_HELD_COMPOSITION_CONTRAST_NOT_CAUSAL_ADJUSTMENT')
