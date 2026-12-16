"""Adaptive contextual inquiry with conserved one-attempt field rights.

A modeled count cell retains its attempted-field set independently of its
observed values. Failed attempts consume those rights; they do not disappear
or silently become fresh eligible attempts. No real respondent identity or
access authority is inferred. The minimum successful fraction per attempted
subset is an explicit modeled premise, not a stochastic response law.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from math import ceil,comb
from B82_CONTEXT_INQUIRY import (Offer,_grammar,_counts,_options,answers,answer_count,classify,METRICS)
from B81_PARTIAL_CONTEXT_TRANSFER import assess


@dataclass(frozen=True)
class ScopedOffer:
    offer: Offer
    spent: tuple


def project(frames):
    out=[]
    for f in frames:
        d=defaultdict(int)
        for (row,_),n in f.items(): d[row]+=n
        out.append(dict(d))
    return tuple(out)


def originate(frames,roles,costs,sizes,order,budget,minimum,cash):
    # The B82 offer grammar is applied to attempt-distinguished cells. Only
    # fields still unknown AND not previously attempted may be proposed.
    cells=[]
    for side,f in enumerate(frames):
        for i,((row,spent),n) in enumerate(f.items()):
            u=tuple(a for a,v in zip(roles,row) if v is None and a not in spent)
            ns=tuple(dict.fromkeys(n if s=='ALL' else s for s in sizes if s=='ALL' or s<=n))
            if u and ns: cells.append((side,i,row,spent,u,ns))
    total={k:sum(comb(len(u),k)*len(ns) for _,_,_,_,u,ns in cells if len(u)>=k) for k in range(1,order+1)}
    def stream(k,j):
        active=[(side,i,row,spent,ns[j],iter(combinations(u,k))) for side,i,row,spent,u,ns in cells if len(u)>=k and j<len(ns)]
        while active:
            rest=[]
            for side,i,row,spent,n,it in active:
                fs=next(it,None)
                if fs is None: continue
                rest.append((side,i,row,spent,n,it)); yield side,i,row,spent,n,fs
            active=rest
    streams={(k,j):iter(stream(k,j)) for k in total for j in range(len(sizes))}; visited=dict.fromkeys(total,0); offers=[]; held=[]; count=0
    while streams and count<budget:
        for key in tuple(streams):
            item=next(streams[key],None)
            if item is None: del streams[key]; continue
            side,i,row,spent,n,fs=item; count+=1; visited[key[0]]+=1
            name=f'f{side}:tag{i}:n{n}:'+','.join(str(roles.index(a)) for a in fs)
            cost=n*sum((costs[a] for a in fs),F()); o=ScopedOffer(Offer(name,side,row,fs,n,ceil(n*minimum),cost),spent)
            if cash is not None and cost>cash: held.append((o,'COST_CAP'))
            else: offers.append(o)
            if count==budget: break
    return tuple(offers),tuple(held),tuple((k,visited[k],total[k]-visited[k]) for k in total)


def successor(frames,scoped,options,answer,roles):
    if type(scoped) is not ScopedOffer: raise ValueError('attempt-scoped offer required')
    o,spent=scoped.offer,scoped.spent; key=o.pattern,spent
    if key not in frames[o.side] or o.attempts>frames[o.side][key] or set(o.fields)&set(spent): raise ValueError('attempt rights unavailable')
    answer=tuple(answer)
    if len(answer)!=1+len(options) or any(type(n) is not int or n<0 for n in answer) or sum(answer)!=o.attempts or o.attempts-answer[0]<o.minimum: raise ValueError('attempt answer not conserved')
    new=tuple(a for a in roles if a in spent or a in o.fields)
    ds=[dict(f) for f in frames]; d=ds[o.side]; d[key]-=o.attempts
    for row,n in zip((o.pattern,*options),answer):
        if n:
            key=row,new; d[key]=d.get(key,0)+n
    return tuple({k:n for k,n in f.items() if n} for f in ds)


def _search(frames,roles,d,field_costs,sizes,max_order,minimum_fraction,depth,cost_cap,
            offer_budget,node_cap,answer_cap,outcome_cap,assessment,decision):
    """Shared attempt-conserving search; scientific assessment is an explicit
    caller-owned numerical function. No issuer or authority is introduced.
    decision -> (label, settled, goal_met, computational_hold, failure_status).
    """
    nodes=used=0; cache={}
    def evaluate(fs):
        projected=project(fs); key=tuple(frozenset(f.items()) for f in projected)
        if key not in cache:
            cache[key]=assessment(projected)
        return projected,cache[key]
    def held(reason,**base): return dict(base,status='HELD',reason=reason,guaranteed=False,exhaustive=False)
    def visit(fs,left,cash):
        nonlocal nodes,used
        if nodes>=node_cap: return held('NODE_CAP')
        nodes+=1; proj,q=evaluate(fs); label,settled,ok,computational_hold,failure=decision(q)
        base=dict(classification=label,assessment=q,attempt_groups=tuple(tuple(f.items()) for f in fs))
        if settled:
            return dict(base,status='STOP' if ok else failure,guaranteed=ok,exhaustive=True,best_cost=F() if ok else None,worst_cost=F() if ok else None)
        if not left or cash==0:
            if computational_hold: return held('CLASSIFICATION_UNRESOLVED',**base)
            return dict(base,status='HORIZON' if not left else 'COST_CAP',guaranteed=False,exhaustive=True)
        offers,blocked,census=originate(fs,roles,field_costs,sizes,max_order,offer_budget,minimum_fraction,cash)
        trials=[]; holds=list(blocked); exhaustive=not computational_hold and not any(u for _,_,u in census); proven=[]
        for s in offers:
            o=s.offer; opts=_options(o,proj,roles,d,outcome_cap)
            if opts is None: holds.append((s,'OUTCOME_CAP')); exhaustive=False; continue
            n=answer_count(o,len(opts))
            if n>answer_cap-used: holds.append((s,'ANSWER_CAP')); exhaustive=False; continue
            used+=n; branches=[]
            for ans in answers(o,len(opts)):
                child=visit(successor(fs,s,opts,ans,roles),left-1,None if cash is None else cash-o.cost)
                branches.append((ans,child)); exhaustive &= child['exhaustive']
            ok=all(c['guaranteed'] for _,c in branches); t=dict(scoped=s,answer_states=opts,branches=tuple(branches),guaranteed=ok)
            if ok:
                t.update(best_cost=o.cost+min(c['best_cost'] for _,c in branches),worst_cost=o.cost+max(c['worst_cost'] for _,c in branches)); proven.append(t)
            trials.append(t)
        choice=min(proven,key=lambda t:(t['worst_cost'],t['best_cost'],t['scoped'].offer.name),default=None)
        return dict(base,status='PROVED_POLICY' if choice else 'NO_POLICY_IN_GRAMMAR' if exhaustive else 'HELD_SEARCH',
            guaranteed=choice is not None,exhaustive=exhaustive,selected=choice,trials=tuple(trials),held=tuple(holds),census=census,
            best_cost=None if choice is None else choice['best_cost'],worst_cost=None if choice is None else choice['worst_cost'])
    root=visit(frames,depth,cost_cap)
    return dict(root=root,nodes=nodes,answer_trials=used,distinct_assessments=len(cache))


def policy(left,right,axes,context,exposure,outcome,domains,exposed,positive,*,left_n,right_n,field_costs,sizes,max_order,
           minimum_fraction=F(1),metric='standardized_change',goal='DECISION',depth=2,cost_cap=None,
           offer_budget=16,node_cap=256,answer_cap=2000,outcome_cap=256,assessment_options=None):
    if (metric not in METRICS or goal not in ('DECISION','DEFINED') or type(depth) is not int or not 0<=depth<=4
        or any(type(v) is not int or v<1 for v in (offer_budget,node_cap,answer_cap,outcome_cap))
        or (cost_cap is not None and (type(cost_cap) is not F or cost_cap<0))): raise ValueError('explicit finite policy limits required')
    roles,d,sizes,exposed,positive=_grammar(axes,context,exposure,outcome,domains,exposed,positive,field_costs,sizes,max_order,minimum_fraction)
    original=(_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n)); frames=tuple({(r,()):n for r,n in f.items()} for f in original)
    def assessment(projected):
        return assess(projected[0].items(),projected[1].items(),roles,context,exposure,outcome,d,exposed,positive,
            left_n=left_n,right_n=right_n,**(assessment_options or {}))
    def decision(q):
        label=classify(q,metric)
        return label,label not in ('HELD','UNRESOLVED'),goal=='DECISION' or label!='UNDEFINED',label=='HELD','SETTLED_UNDEFINED'
    result=_search(frames,roles,d,field_costs,sizes,max_order,minimum_fraction,depth,cost_cap,
                   offer_budget,node_cap,answer_cap,outcome_cap,assessment,decision)
    return dict(result,metric=metric,goal=goal,minimum_fraction=minimum_fraction,
        grade='ATTEMPT_CONSERVING_MODELED_ADAPTIVE_INQUIRY_NOT_ACTUAL_ACQUISITION')
