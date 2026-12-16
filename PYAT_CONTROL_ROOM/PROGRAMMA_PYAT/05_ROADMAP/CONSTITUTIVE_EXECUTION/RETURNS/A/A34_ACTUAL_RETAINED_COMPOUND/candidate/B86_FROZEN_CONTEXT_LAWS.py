"""Freeze discovered contextual relational laws before later-frame comparison.

Repeated attenuation in internal held blocks is a nomination criterion, not
causal adjustment or independent source evidence. Freeze only context-local
change directions supported in every held block and the full training pair.
Later comparison never reselects the context or repairs a defeated prediction.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from json import dumps
from B78_COMPOSITION_TRANSFER import Interval
from B79_RELATIONAL_TRANSFER import compare
from B80_COMPOSITION_DISCOVERY import discover,_abs_bounds
from B82_CONTEXT_INQUIRY import _counts


@dataclass(frozen=True)
class LocalClaim:
    context: tuple
    direction: str
    training_change: Interval
    held_changes: tuple


@dataclass(frozen=True)
class FrozenLaw:
    frames: tuple
    digest: str
    context: tuple
    exposure: str
    outcome: str
    domains: tuple
    exposed: tuple
    positive: tuple
    claims: tuple
    minimum_gain: F
    held_gains: tuple


def _frames(names):
    if type(names) is not tuple or len(names)!=2 or names[0]==names[1] or any(type(v) is not str or not v for v in names): raise ValueError('distinct declared comparison frames required')
    return names


def _direction(i):
    if i is None: return 'UNDEFINED'
    if i.low>0: return 'POSITIVE'
    if i.high<0: return 'NEGATIVE'
    if i.low==i.high==0: return 'ZERO'
    return 'UNRESOLVED'


def _local(q):
    if q['status']!='ASSESSED': return {}
    return {c:None if not overlap else local[1][0]+local[0][0].scale(-1) for c,_,_,overlap,local in q['contexts']}


def _gain(q):
    if q['status']!='ASSESSED' or q['excluded']!=(0,0): return None
    p,s=map(_abs_bounds,(q['pooled_change'],q['standardized_change']))
    return Interval(p[0]-s[1],p[1]-s[0])


def freeze(frames,left,right,axes,features,block,exposure,outcome,domains,exposed,positive,*,left_n,right_n,
           max_order,scope_budget,minimum_gain=F(0),cell_cap=4096,work_cap=10000000):
    frames=_frames(frames); axes,features=tuple(axes),tuple(features); roles=features+(block,exposure,outcome)
    if type(minimum_gain) is not F or minimum_gain<0 or any(type(a) is not str for a in axes): raise ValueError('explicit rational attenuation threshold and named roles required')
    ds={a:tuple(v) for a,v in domains.items()}; exposed,positive=tuple(exposed),tuple(positive); left,right=tuple(left),tuple(right)
    result=discover(left,right,axes,features,block,exposure,outcome,ds,exposed,positive,left_n=left_n,right_n=right_n,max_order=max_order,scope_budget=scope_budget,cell_cap=cell_cap,work_cap=work_cap)
    fs=result['folds']; selections={v['selected'] for v in fs}
    if len(selections)!=1 or not fs[0]['selected'] or any(v['disposition']!='REPLICATED_ATTENUATION' or v['held_gain']<=minimum_gain for v in fs):
        return dict(status='NO_STABLE_NOMINATION',law=None,discovery=result)
    ctx=fs[0]['selected']; d={a:ds[a] for a in ctx+(exposure,outcome)}
    full=compare(left,right,axes,ctx,exposure,outcome,d,exposed,positive,left_n=left_n,right_n=right_n,cell_cap=cell_cap)
    gain=_gain(full)
    if gain is None or gain.low<=minimum_gain: return dict(status='NO_STABLE_NOMINATION',law=None,discovery=result,full=full)
    held=tuple((f['block'],_local(f['held'])) for f in fs); claims=[]; rejected=[]
    for c,i in _local(full).items():
        di=_direction(i); hs=tuple((b,loc.get(c)) for b,loc in held)
        if di in ('UNDEFINED','UNRESOLVED') or any(_direction(v)!=di for _,v in hs):
            rejected.append((c,i,hs,'UNSTABLE_OR_UNSUPPORTED_DIRECTION')); continue
        claims.append(LocalClaim(c,di,i,hs))
    counts=(_counts(left,axes,roles,ds,left_n),_counts(right,axes,roles,ds,right_n))
    packed=tuple(sorted((dumps(r,ensure_ascii=False,separators=(',',':')),n) for r,n in c.items()) for c in counts)
    digest=sha256(dumps((frames,roles,tuple((a,ds[a]) for a in roles),exposed,positive,packed,max_order,scope_budget,(minimum_gain.numerator,minimum_gain.denominator),cell_cap,work_cap),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    law=FrozenLaw(frames,digest,ctx,exposure,outcome,tuple(d.items()),exposed,positive,tuple(claims),minimum_gain,tuple((v['block'],v['held_gain']) for v in fs))
    return dict(status='FROZEN',law=law,discovery=result,full=full,unfrozen_contexts=tuple(rejected),grade='INTERNAL_HELD_NOMINATION_NOT_EXTERNAL_VALIDATION')


def evaluate(law,frames,left,right,axes,*,left_n,right_n,cell_cap=4096):
    if type(law) is not FrozenLaw: raise ValueError('frozen contextual law required')
    frames=_frames(frames)
    if set(frames)&set(law.frames): raise ValueError('new declared comparison pair required')
    axes=tuple(axes); d=dict(law.domains); roles=law.context+(law.exposure,law.outcome)
    # Validate all projected count cells and denominators before holds.
    l=_counts(left,axes,roles,d,left_n); r=_counts(right,axes,roles,d,right_n)
    if any(row[i] is None for f in (l,r) for row in f for i in range(len(roles)-1)):
        return dict(status='HELD',reason='UNKNOWN_CONTEXT_OR_CONDITIONING_ROLE',law=law,frames=frames,eligible=(left_n,right_n))
    q=compare(l.items(),r.items(),roles,law.context,law.exposure,law.outcome,d,law.exposed,law.positive,left_n=left_n,right_n=right_n,cell_cap=cell_cap)
    loc=_local(q); gain=_gain(q)
    g=('HELD_COMPARABILITY' if gain is None else 'REPLICATED' if gain.low>law.minimum_gain else 'CONTRADICTED' if gain.high<=law.minimum_gain else 'UNRESOLVED')
    results=[]
    for c in law.claims:
        i=loc.get(c.context)
        if i is None: v='HELD_SUPPORT'
        elif _direction(i)==c.direction: v='REPLICATED'
        elif (c.direction=='POSITIVE' and i.high<=0 or c.direction=='NEGATIVE' and i.low>=0 or c.direction=='ZERO' and (i.low>0 or i.high<0)):
            v='CONTRADICTED'
        else: v='UNRESOLVED'
        results.append((c,i,v))
    return dict(status='ASSESSED',law=law,frames=frames,comparison=q,attenuation=g,gain=gain,local=tuple(results),
        grade='FROZEN_DECLARED_FRAME_COMPARISON_NOT_SOURCE_INDEPENDENCE_OR_CAUSALITY')
