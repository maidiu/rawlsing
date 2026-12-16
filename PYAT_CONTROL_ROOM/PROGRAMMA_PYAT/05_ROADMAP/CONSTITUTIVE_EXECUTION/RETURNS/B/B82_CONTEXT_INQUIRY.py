"""Evidence-directed contextual transfer inquiry with bounded nonresolution.

Reuse B81's completion envelope and B58's count allocation. A proposed offer
attempts a fixed subset of eligible cases. Success jointly resolves the chosen
fields; failure leaves them unknown. The declared minimum success fraction is
an external modeled constraint, not a response probability or an issuer grant.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations,product
from math import comb,prod,ceil
from B58_ROBUST_INQUIRY import _compositions
from B81_PARTIAL_CONTEXT_TRANSFER import assess,METRICS


@dataclass(frozen=True)
class Offer:
    name: str
    side: int
    pattern: tuple
    fields: tuple
    attempts: int
    minimum: int
    cost: F


def _counts(rows,axes,roles,domains,eligible):
    d=defaultdict(int); ix=tuple(axes.index(a) for a in roles)
    if type(eligible) is not int or eligible<1: raise ValueError('positive eligible denominator required')
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid count cell')
        if not n: continue
        v=tuple(row[i] for i in ix)
        if any(x is not None and (type(x) not in (int,str) or x not in domains[a]) for a,x in zip(roles,v)): raise ValueError('unmapped eligible state')
        d[v]+=n
    if sum(d.values())!=eligible: raise ValueError('eligible denominator not conserved')
    return dict(d)


def _grammar(axes,context,exposure,outcome,domains,exposed,positive,field_costs,sizes,max_order,minimum_fraction):
    axes,context=tuple(axes),tuple(context); roles=context+(exposure,outcome)
    if (not context or len(set(roles))!=len(roles) or len(set(axes))!=len(axes) or not set(roles)<=set(axes) or set(domains)!=set(roles)
        or set(field_costs)!=set(roles) or any(type(v) is not F or v<=0 for v in field_costs.values())
        or type(max_order) is not int or not 1<=max_order<=len(roles)
        or type(minimum_fraction) is not F or not 0<=minimum_fraction<=1): raise ValueError('explicit bounded measurement grammar required')
    d={a:tuple(domains[a]) for a in roles}; sizes=tuple(sizes)
    if any(not vs or len(set(vs))!=len(vs) or any(type(v) not in (int,str) for v in vs) for vs in d.values()): raise ValueError('invalid exact domain')
    if not sizes or len(set(sizes))!=len(sizes) or any(s!='ALL' and (type(s) is not int or s<1) for s in sizes): raise ValueError('invalid attempt sizes')
    exposed,positive=tuple(exposed),tuple(positive)
    if len(d[exposure])!=2 or len(set(exposed))!=1 or not set(exposed)<set(d[exposure]) or not positive or not set(positive)<set(d[outcome]) or any(type(v) not in (int,str) for v in exposed+positive): raise ValueError('invalid contrast')
    return roles,d,sizes,exposed,positive


def _originate(frames,roles,costs,sizes,order,budget,minimum_fraction,cash):
    cells=[]
    for side,counts in enumerate(frames):
        for i,(row,n) in enumerate(counts.items()):
            unknown=tuple(a for a,v in zip(roles,row) if v is None)
            ns=tuple(dict.fromkeys(n if s=='ALL' else s for s in sizes if s=='ALL' or s<=n))
            if unknown and ns: cells.append((side,i,row,unknown,ns))
    total={k:sum(comb(len(u),k)*len(ns) for _,_,_,u,ns in cells if len(u)>=k) for k in range(1,order+1)}
    def stream(k,j):
        active=[(side,i,row,ns[j],iter(combinations(u,k))) for side,i,row,u,ns in cells if len(u)>=k and j<len(ns)]
        while active:
            keep=[]
            for side,i,row,n,it in active:
                fs=next(it,None)
                if fs is None: continue
                keep.append((side,i,row,n,it)); yield side,i,row,n,fs
            active=keep
    streams={(k,j):iter(stream(k,j)) for k in total for j in range(len(sizes))}; visited=dict.fromkeys(total,0); offers=[]; held=[]; count=0
    while streams and count<budget:
        for key in tuple(streams):
            item=next(streams[key],None)
            if item is None: del streams[key]; continue
            side,i,row,n,fs=item; count+=1; visited[key[0]]+=1
            name=f'f{side}:c{i}:n{n}:'+','.join(str(roles.index(a)) for a in fs); cost=n*sum((costs[a] for a in fs),F())
            o=Offer(name,side,row,fs,n,ceil(n*minimum_fraction),cost)
            if cash is not None and cost>cash: held.append((name,'COST_CAP',cost))
            else: offers.append(o)
            if count==budget: break
    return tuple(offers),tuple(held),tuple((k,visited[k],total[k]-visited[k]) for k in total)


def _options(o,frames,roles,d,cap):
    if (type(o) is not Offer or type(o.side) is not int or o.side not in (0,1) or type(o.pattern) is not tuple or o.pattern not in frames[o.side]
        or type(o.fields) is not tuple or not o.fields or len(set(o.fields))!=len(o.fields) or not set(o.fields)<=set(roles)
        or type(o.attempts) is not int or not 0<o.attempts<=frames[o.side][o.pattern] or type(o.minimum) is not int or not 0<=o.minimum<=o.attempts
        or type(o.cost) is not F or o.cost<=0): raise ValueError('invalid measurement offer')
    idx=tuple(roles.index(a) for a in o.fields)
    if any(o.pattern[i] is not None for i in idx): raise ValueError('offer must resolve unknown role')
    if prod(len(d[a]) for a in o.fields)>cap: return None
    rows=[]
    for states in product(*(d[a] for a in o.fields)):
        r=list(o.pattern)
        for i,v in zip(idx,states): r[i]=v
        rows.append(tuple(r))
    return tuple(rows)


def answer_count(o,k):
    return comb(o.attempts+k,k)-comb(o.minimum+k-1,k)


def answers(o,k):
    for s in range(o.minimum,o.attempts+1):
        for a in _compositions(s,k): yield (o.attempts-s,*a)


def apply(frames,o,options,answer):
    answer=tuple(answer)
    if len(answer)!=1+len(options) or any(type(n) is not int or n<0 for n in answer) or sum(answer)!=o.attempts or o.attempts-answer[0]<o.minimum: raise ValueError('answer violates attempt/success conservation')
    out=[dict(f) for f in frames]; d=out[o.side]; d[o.pattern]-=o.attempts-answer[0]
    for key,n in zip(options,answer[1:]):
        if n: d[key]=d.get(key,0)+n
    return tuple({r:n for r,n in f.items() if n} for f in out)


def classify(result,metric):
    if metric not in METRICS: raise ValueError('unknown transfer metric')
    if result['status']!='ASSESSED': return 'HELD'
    u=result['common_undefined_pairs'] if metric=='common_change' else result['undefined_pairs']
    if u==result['compared']: return 'UNDEFINED'
    if u: return 'UNRESOLVED'
    b=result['bounds'][metric]
    if b is None: return 'HELD'
    if b.low>0: return 'POSITIVE'
    if b.high<0: return 'NEGATIVE'
    if b.low==b.high==0: return 'ZERO'
    return 'UNRESOLVED'


def plan(left,right,axes,context,exposure,outcome,domains,exposed,positive,*,left_n,right_n,field_costs,sizes,max_order,
         minimum_fraction=F(1),metric='standardized_change',offer_budget=32,answer_budget=1000,outcome_cap=256,cost_cap=None,assessment_options=None):
    if metric not in METRICS or any(type(v) is not int or v<1 for v in (offer_budget,answer_budget,outcome_cap)) or (cost_cap is not None and (type(cost_cap) is not F or cost_cap<0)): raise ValueError('invalid inquiry limits')
    roles,d,sizes,exposed,positive=_grammar(axes,context,exposure,outcome,domains,exposed,positive,field_costs,sizes,max_order,minimum_fraction)
    frames=(_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n))
    def evaluate(f): return assess(f[0].items(),f[1].items(),roles,context,exposure,outcome,d,exposed,positive,left_n=left_n,right_n=right_n,**(assessment_options or {}))
    base=evaluate(frames); initial=classify(base,metric)
    if initial not in ('HELD','UNRESOLVED'): return dict(status='STOP',baseline=base,classification=initial,trials=(),held=(),answer_trials=0,metric=metric,minimum_fraction=minimum_fraction)
    offers,holds,census=_originate(frames,roles,field_costs,sizes,max_order,offer_budget,minimum_fraction,cost_cap); trials=[]; held=list(holds); used=0
    for o in offers:
        opts=_options(o,frames,roles,d,outcome_cap)
        if opts is None: held.append((o.name,'OUTCOME_CAP',None)); continue
        count=answer_count(o,len(opts))
        if count>answer_budget-used: held.append((o.name,'ANSWER_CAP',count)); continue
        branches=[]; used+=count
        for ans in answers(o,len(opts)):
            successor=apply(frames,o,opts,ans); got=evaluate(successor); label=classify(got,metric)
            branches.append((ans,label,got))
        decided=all(label not in ('HELD','UNRESOLVED') for _,label,_ in branches)
        trials.append(dict(offer=o,answer_states=opts,branches=tuple(branches),guaranteed_decision=decided,
            guaranteed_defined=decided and all(label!='UNDEFINED' for _,label,_ in branches)))
    proved=tuple(t for t in trials if t['guaranteed_decision']); best=min(proved,key=lambda t:(t['offer'].cost,t['offer'].name),default=None)
    return dict(status='MODELED_INQUIRY',baseline=base,classification=initial,trials=tuple(trials),held=tuple(held),census=census,
        selected=best,answer_trials=used,metric=metric,minimum_fraction=minimum_fraction,
        grade='CONDITIONAL_RESOLUTION_MODEL_NOT_MEASURED_RESPONSE_OR_ISSUANCE')
