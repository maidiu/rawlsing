"""B71: measurement planning over jointly attainable scientific claims.

Claims are frozen hypotheses' direction/winner conjunctions. No probabilities
on completions, no actual data collection or source eligibility authority.
"""
from dataclasses import dataclass
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb,prod
from B69_CONCLUSION_FEASIBILITY import prepare,query
from B58_ROBUST_INQUIRY import _compositions

DIR=('REPLICATE','REVERSE','ZERO','UNDEFINED')
WIN=('FULL','PROPER','TIE','UNDEFINED')

@dataclass(frozen=True)
class Rival:
    name: str
    claims: tuple

@dataclass(frozen=True)
class Offer:
    name: str
    pattern: tuple
    axes: tuple
    n: int
    cost: F


def _rivals(rivals,h):
    rivals=tuple(rivals)
    if not rivals or len({r.name for r in rivals})!=len(rivals): raise ValueError('distinct rival identities required')
    for r in rivals:
        if type(r) is not Rival or type(r.name) is not str or not r.name or not r.claims: raise ValueError('invalid rival')
        seen=set()
        for i,d,w in r.claims:
            if type(i) is not int or not 0<=i<h or i in seen or (d is None and w is None) or d not in (None,*DIR) or w not in (None,*WIN): raise ValueError('invalid rival claim')
            seen.add(i)
    return rivals


class Budget:
    def __init__(self,queries,options):
        self.remaining=queries; self.used=0; self.options=options
    def ask(self,p,claims):
        if not self.remaining: return dict(status='HELD',reason='QUERY_BUDGET')
        self.remaining-=1; self.used+=1
        return query(p,claims,**self.options)


def classify(p,rivals,budget):
    """A rival is necessary only if its entire logical complement is excluded."""
    result=[]
    for r in rivals:
        yes=budget.ask(p,r.claims)
        if yes['status']=='INFEASIBLE': result.append((r.name,'IMPOSSIBLE',yes,())); continue
        if yes['status']=='HELD': result.append((r.name,'HELD',yes,())); continue
        checks=[]; state='NECESSARY'
        for i,d,w in r.claims:
            alternatives=tuple((i,a,None) for a in DIR if d is not None and a!=d)+tuple((i,None,a) for a in WIN if w is not None and a!=w)
            for c in alternatives:
                no=budget.ask(p,(c,)); checks.append((c,no))
                if no['status']=='FEASIBLE': state='CONTINGENT'; break
                if no['status']=='HELD': state='HELD'
            if state=='CONTINGENT': break
        result.append((r.name,state,yes,tuple(checks)))
    return tuple(result)


def _counts(rows,axes):
    d=defaultdict(int)
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid target counts')
        if n: d[tuple(row)]+=n
    return d


def _options(o,axes,counts,mapping,cap):
    if (type(o) is not Offer or type(o.name) is not str or not o.name or type(o.pattern) is not tuple or o.pattern not in counts
        or type(o.axes) is not tuple or not o.axes or len(set(o.axes))!=len(o.axes) or not set(o.axes)<=set(axes)
        or type(o.n) is not int or not 0<o.n<=counts[o.pattern] or type(o.cost) is not F or o.cost<=0): raise ValueError('invalid measurement offer')
    ds={b:tuple(a for a,_ in pairs) for b,pairs in mapping.values()}; idx=tuple(axes.index(a) for a in o.axes)
    if any(a not in ds or o.pattern[i] is not None for a,i in zip(o.axes,idx)): raise ValueError('offer must resolve mapped unknown fields')
    if prod(len(ds[a]) for a in o.axes)>cap: return None
    out=[]
    for states in product(*(ds[a] for a in o.axes)):
        row=list(o.pattern)
        for i,v in zip(idx,states): row[i]=v
        out.append(tuple(row))
    return tuple(out)


def apply(counts,offer,options,answer):
    answer=tuple(answer)
    if len(answer)!=len(options) or any(type(n) is not int or n<0 for n in answer) or sum(answer)!=offer.n: raise ValueError('answer count not conserved')
    d=dict(counts); d[offer.pattern]-=offer.n
    for row,n in zip(options,answer): d[row]=d.get(row,0)+n
    return tuple((row,n) for row,n in d.items() if n)


def plan(frozen,frame,rows,axes,mapping,rivals,offers,*,eligible_n,candidate_cap=32,answer_cap=1000,query_cap=10000,signature_cap=65536,outcome_cap=256,solver_options=None):
    if any(type(v) is not int or v<1 for v in (candidate_cap,answer_cap,query_cap,signature_cap,outcome_cap)): raise ValueError('positive inquiry caps required')
    axes=tuple(axes); mapping={a:(b,tuple(pairs)) for a,(b,pairs) in mapping.items()}; counts=_counts(rows,axes)
    rivals=_rivals(rivals,len(frozen.hypotheses)); offers=tuple(offers)
    if len({o.name for o in offers})!=len(offers): raise ValueError('duplicate offer identity')
    p,meta=prepare(frozen,frame,counts.items(),axes,mapping,eligible_n=eligible_n,signature_cap=signature_cap)
    if p is None: return dict(status='HELD',reason=meta['hold'],trials=())
    options={o.name:_options(o,axes,counts,mapping,outcome_cap) for o in offers}
    budget=Budget(query_cap,dict(solver_options or {})); baseline=classify(p,rivals,budget)
    decided=lambda c:all(v[1] in ('IMPOSSIBLE','NECESSARY') for v in c)
    trials=[]; held=[]; answers_used=0
    for o in offers[:candidate_cap]:
        opts=options[o.name]
        if opts is None: held.append((o.name,'OUTCOME_CAP',None)); continue
        n=comb(o.n+len(opts)-1,len(opts)-1)
        if n>answer_cap-answers_used: held.append((o.name,'ANSWER_CAP',n)); continue
        answers_used+=n; branches=[]
        for ans in _compositions(o.n,len(opts)):
            rs=apply(counts,o,opts,ans)
            p2,meta2=prepare(frozen,frame,rs,axes,mapping,eligible_n=eligible_n,signature_cap=signature_cap)
            c=classify(p2,rivals,budget) if p2 is not None else tuple((r.name,'HELD',meta2,()) for r in rivals)
            labels=tuple((name,s) for name,s,_,_ in c)
            branches.append(dict(answer=ans,classification=labels,proofs=c,decided=decided(c),necessary=tuple(name for name,s in labels if s=='NECESSARY')))
        certain=all(b['decided'] for b in branches)
        unique=certain and all(len(b['necessary'])==1 for b in branches)
        trials.append(dict(offer=o.name,cost=o.cost,answer_states=opts,branches=tuple(branches),guaranteed_decision=certain,guaranteed_unique=unique,
                           worst_unsettled=max(sum(s not in ('IMPOSSIBLE','NECESSARY') for _,s in b['classification']) for b in branches)))
    return dict(status='EVALUATED',baseline=baseline,already_decided=decided(baseline),trials=tuple(trials),held=tuple(held),unvisited=max(0,len(offers)-candidate_cap),
                answer_trials=answers_used,query_trials=budget.used,grade='MODELED_JOINT_INQUIRY_NOT_ISSUANCE')
