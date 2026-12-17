"""Bounded exact context/exposure completion for B79 relational transfer.

A partial cell denotes eligible cases, not unknown eligibility. Resolve its
context/conditioning roles in all compatible count allocations; B79 bounds
outcomes analytically within each allocation. Never select a completion as
observed fact. Caps are explicit holds, not exclusions.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb,prod
from B58_ROBUST_INQUIRY import _compositions
from B78_COMPOSITION_TRANSFER import Interval
from B79_RELATIONAL_TRANSFER import compare
from B80_COMPOSITION_DISCOVERY import _abs_bounds


METRICS=('pooled_change','standardized_change','composition_change','common_change')


def _prepare(rows,axes,roles,domain,outcome,eligible_n,signature_cap,allocation_cap):
    if type(eligible_n) is not int or eligible_n<=0: raise ValueError('positive eligible denominator required')
    ix=tuple(axes.index(a) for a in roles); counts=defaultdict(int)
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid count cell')
        if not n: continue
        key=tuple(row[i] for i in ix)
        if any(v is not None and (type(v) not in (str,int) or v not in domain[a]) for a,v in zip(roles,key)):
            raise ValueError('unmapped eligible state')
        counts[key]+=n
    if sum(counts.values())!=eligible_n: raise ValueError('eligible denominator not conserved')
    groups=[]; signatures=0; allocations=1
    for key,n in counts.items():
        # Leave outcome unknown: B79 gives exact rate bounds analytically.
        choices=tuple(domain[a] if v is None and a!=outcome else (v,) for a,v in zip(roles,key))
        k=prod(map(len,choices)); signatures+=k
        if signatures>signature_cap: return None,dict(reason='SIGNATURE_CAP',signatures=signatures)
        branches=comb(n+k-1,k-1); allocations*=branches
        if allocations>allocation_cap: return None,dict(reason='ALLOCATION_CAP',allocations=allocations)
        groups.append((tuple(product(*choices)),n))
    return tuple(groups),dict(signatures=signatures,allocations=allocations)


def _enumerate(groups):
    # Merge equal aggregate count states, not independent person-level rows.
    frontier=[{}]
    for keys,n in groups:
        next_states={}
        for allocation in _compositions(n,len(keys)):
            for old in frontier:
                d=old.copy()
                for key,v in zip(keys,allocation):
                    if v: d[key]=d.get(key,0)+v
                next_states.setdefault(frozenset(d.items()),d)
        frontier=tuple(next_states.values())
    return tuple(tuple(d.items()) for d in frontier)


def assess(left,right,axes,context,exposure,outcome,domains,exposed,positive,*,left_n,right_n,
           signature_cap=4096,allocation_cap=1000,pair_cap=10000,cell_cap=4096):
    axes,context=tuple(axes),tuple(context); roles=context+(exposure,outcome)
    if (not context or len(set(roles))!=len(roles) or len(set(axes))!=len(axes) or not set(roles)<=set(axes)
        or set(domains)!=set(roles) or any(type(v) is not int or v<1 for v in (signature_cap,allocation_cap,pair_cap,cell_cap))):
        raise ValueError('explicit bounded partial context grammar required')
    d={a:tuple(domains[a]) for a in roles}; exposed,positive=tuple(exposed),tuple(positive)
    if any(not vs or len(set(vs))!=len(vs) or any(type(v) not in (int,str) for v in vs) for vs in d.values()): raise ValueError('invalid state domain')
    if len(d[exposure])!=2 or len(set(exposed))!=1 or not set(exposed)<set(d[exposure]) or not positive or not set(positive)<set(d[outcome]) or any(type(v) not in (int,str) for v in exposed+positive): raise ValueError('invalid contrast')
    if 2*prod(len(d[a]) for a in context)>cell_cap: raise ValueError('context cell cap')
    a,am=_prepare(left,axes,roles,d,outcome,left_n,signature_cap,allocation_cap)
    b,bm=_prepare(right,axes,roles,d,outcome,right_n,signature_cap,allocation_cap)
    if a is None or b is None: return dict(status='HELD',reason='FRAME_CAP',left=am,right=bm)
    # Conservative preflight on raw allocations; no claim that all distinct
    # aggregate completions require this many comparisons.
    if am['allocations']*bm['allocations']>pair_cap:
        return dict(status='HELD',reason='PAIR_CAP',left=am,right=bm)
    ls,rs=_enumerate(a),_enumerate(b); bounds={k:None for k in METRICS}; witnesses={}; undefined=0; no_overlap=0; hold_witness=None; overlap_witness=None; attenuation=None
    for l,r in product(ls,rs):
        q=compare(l,r,roles,context,exposure,outcome,d,exposed,positive,left_n=left_n,right_n=right_n,cell_cap=cell_cap)
        if q['status']!='ASSESSED':
            undefined+=1
            if hold_witness is None: hold_witness=(l,r,q['reason'])
            continue
        if q['common_change'] is None:
            no_overlap+=1
            if overlap_witness is None: overlap_witness=(l,r)
        for k in METRICS:
            v=q[k]
            if v is None: continue
            old=bounds[k]
            if old is None or v.low<old.low: witnesses[k,'lower']=(l,r,v.low)
            if old is None or v.high>old.high: witnesses[k,'upper']=(l,r,v.high)
            bounds[k]=v if old is None else Interval(min(old.low,v.low),max(old.high,v.high))
        # These are conservative gain bounds; independent metric endpoints
        # can be incompatible, so no sharpness or converse claim is made.
        p,s=map(_abs_bounds,(q['pooled_change'],q['standardized_change']))
        v=Interval(p[0]-s[1],p[1]-s[0]); attenuation=v if attenuation is None else Interval(min(attenuation.low,v.low),max(attenuation.high,v.high))
    n=len(ls)*len(rs)
    return dict(status='ASSESSED',eligible=(left_n,right_n),allocation_census=(am,bm),
        distinct_frames=(len(ls),len(rs)),compared=n,undefined_pairs=undefined,
        common_undefined_pairs=undefined+no_overlap,may_be_undefined=bool(undefined),
        bounds=bounds,witnesses=witnesses,undefined_witness=hold_witness,no_common_witness=overlap_witness,
        attenuation_outer=attenuation,guaranteed_attenuation=not undefined and attenuation is not None and attenuation.low>0,
        grade='EXACT_MARGINAL_COMPLETION_BOUNDS__GAIN_OUTER_ONLY__NO_SELECTED_HISTORY')
