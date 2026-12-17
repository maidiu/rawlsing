"""Replay a selected B83 policy, independently of policy generation.

The checker reconstructs all measurement answer states and attempt rights,
checks complete count-answer coverage, and recomputes B81 leaf determinations.
The completion-bound kernel is shared; this is not independent science review,
source admission, actual measurement authority or a proof of optimality.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from json import dumps
from math import ceil,comb,prod
from B82_CONTEXT_INQUIRY import Offer,_grammar,_counts,classify,METRICS
from B83_ATTEMPT_AWARE_POLICY import ScopedOffer
from B81_PARTIAL_CONTEXT_TRANSFER import assess


@dataclass(frozen=True)
class Certificate:
    digest: str
    proof: tuple
    best_cost: F
    worst_cost: F
    nodes: int
    answers: int


class Hold(Exception): pass


def _frac(v): return None if v is None else (v.numerator,v.denominator)


class Checker:
    def __init__(self,left,right,axes,context,exposure,outcome,domains,exposed,positive,*,left_n,right_n,field_costs,sizes,max_order,
           minimum_fraction=F(1),metric='standardized_change',goal='DECISION',depth=2,cost_cap=None,
           node_cap=256,answer_cap=2000,outcome_cap=256,assessment_options=None):
        if (metric not in METRICS or goal not in ('DECISION','DEFINED') or type(depth) is not int or not 0<=depth<=4
            or any(type(v) is not int or v<1 for v in (node_cap,answer_cap,outcome_cap))
            or (cost_cap is not None and (type(cost_cap) is not F or cost_cap<0))): raise ValueError('invalid replay grammar')
        axes,context=tuple(axes),tuple(context); roles,d,sizes,exposed,positive=_grammar(axes,context,exposure,outcome,domains,exposed,positive,field_costs,sizes,max_order,minimum_fraction)
        if any(type(a) is not str for a in axes): raise ValueError('string role identities required for receipt')
        self.roles,self.d,self.context,self.exposure,self.outcome=roles,d,context,exposure,outcome
        self.exposed,self.positive=exposed,positive; self.costs=dict(field_costs); self.sizes=sizes; self.order=max_order
        self.minimum=minimum_fraction; self.metric=metric; self.goal=goal; self.depth=depth; self.cash=cost_cap
        self.n=(left_n,right_n); self.node_cap=node_cap; self.answer_cap=answer_cap; self.outcome_cap=outcome_cap
        self.options=dict(assessment_options or {}); self.nodes=self.answers=0
        if set(self.options)-{'signature_cap','allocation_cap','pair_cap','cell_cap'} or any(type(v) is not int or v<1 for v in self.options.values()): raise ValueError('invalid assessment caps')
        data=(_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n)); self.frames=tuple({(r,()):n for r,n in f.items()} for f in data)
        # Bind the projected scientific frame and all decision premises. No
        # source-independence claim: digest is content identity only.
        cells=lambda f: sorted((dumps(r,separators=(',',':'),ensure_ascii=False),n) for r,n in f.items())
        material=(roles,context,exposure,outcome,tuple((a,d[a]) for a in roles),exposed,positive,
            self.n,tuple(cells(f) for f in data),tuple((a,_frac(self.costs[a])) for a in roles),sizes,max_order,
            _frac(minimum_fraction),metric,goal,depth,_frac(cost_cap),tuple(sorted(self.options.items())))
        self.digest=sha256(dumps(material,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

    def leaf(self,frames):
        out=[]
        for f in frames:
            d={}
            for (r,_),n in f.items(): d[r]=d.get(r,0)+n
            out.append(d)
        q=assess(out[0].items(),out[1].items(),self.roles,self.context,self.exposure,self.outcome,self.d,self.exposed,self.positive,left_n=self.n[0],right_n=self.n[1],**self.options)
        return classify(q,self.metric)

    def offer(self,frames,scoped,cash):
        if type(scoped) is not ScopedOffer or type(scoped.offer) is not Offer: raise ValueError('invalid offer')
        o,spent=scoped.offer,scoped.spent
        if (type(o.name) is not str or not o.name or type(o.side) is not int or o.side not in (0,1)
            or type(o.pattern) is not tuple or type(spent) is not tuple or (o.pattern,spent) not in frames[o.side]
            or type(o.fields) is not tuple or not 1<=len(o.fields)<=self.order or len(set(o.fields))!=len(o.fields)
            or not set(o.fields)<=set(self.roles) or set(o.fields)&set(spent)):
            raise ValueError('attempt rights unavailable')
        n=frames[o.side][o.pattern,spent]; ix=tuple(self.roles.index(a) for a in o.fields)
        if (any(o.pattern[i] is not None for i in ix) or type(o.attempts) is not int or not 1<=o.attempts<=n
            or not any(o.attempts==(n if s=='ALL' else s) for s in self.sizes)
            or type(o.minimum) is not int or o.minimum!=ceil(o.attempts*self.minimum)
            or type(o.cost) is not F or o.cost!=o.attempts*sum((self.costs[a] for a in o.fields),F())
            or cash is not None and o.cost>cash): raise ValueError('offer violates modeled grammar')
        k=prod(len(self.d[a]) for a in o.fields)
        if k>self.outcome_cap: raise Hold('OUTCOME_CAP')
        states=[]
        for v in product(*(self.d[a] for a in o.fields)):
            row=list(o.pattern)
            for i,x in zip(ix,v): row[i]=x
            states.append(tuple(row))
        return tuple(states)

    def advance(self,frames,scoped,states,answer):
        # Independently reconstruct B83's tagged transition. Every attempted
        # case, successful or failed, receives the union of spent rights.
        o,spent=scoped.offer,scoped.spent
        if (type(answer) is not tuple or len(answer)!=len(states)+1 or any(type(n) is not int or n<0 for n in answer)
            or sum(answer)!=o.attempts or o.attempts-answer[0]<o.minimum): raise ValueError('answer count not conserved')
        ds=tuple(dict(f) for f in frames); d=ds[o.side]; key=(o.pattern,spent); d[key]-=o.attempts
        tag=tuple(a for a in self.roles if a in spent or a in o.fields)
        for r,n in zip((o.pattern,*states),answer):
            if n: d[r,tag]=d.get((r,tag),0)+n
        return tuple({k:n for k,n in f.items() if n} for f in ds)

    def walk(self,frames,proof,left,cash):
        self.nodes+=1
        if self.nodes>self.node_cap: raise Hold('NODE_CAP')
        if type(proof) is not tuple or not proof: raise ValueError('invalid proof node')
        if proof[0]=='LEAF':
            if len(proof)!=2: raise ValueError('invalid leaf')
            label=self.leaf(frames)
            if label!=proof[1] or label in ('HELD','UNRESOLVED') or self.goal=='DEFINED' and label=='UNDEFINED': raise ValueError('leaf not proved')
            return F(),F()
        if proof[0]!='OFFER' or len(proof)!=3 or left<=0: raise ValueError('invalid measurement proof')
        _,scoped,branches=proof; states=self.offer(frames,scoped,cash); o=scoped.offer; k=len(states)
        count=comb(o.attempts+k,k)-comb(o.minimum+k-1,k)
        if self.answers+count>self.answer_cap: raise Hold('ANSWER_CAP')
        self.answers+=count
        if type(branches) is not tuple or len(branches)!=count: raise ValueError('incomplete answer cover')
        seen=set(); costs=[]
        for ans,node in branches:
            successor=self.advance(frames,scoped,states,ans)
            if ans in seen: raise ValueError('duplicate answer')
            seen.add(ans); costs.append(self.walk(successor,node,left-1,None if cash is None else cash-o.cost))
        return o.cost+min(a for a,_ in costs),o.cost+max(b for _,b in costs)


def _extract(node,left):
    if not node['guaranteed']: raise ValueError('no selected guarantee')
    if node['status']=='STOP': return ('LEAF',node['classification'])
    if left<=0 or node['status']!='PROVED_POLICY': raise ValueError('invalid selected policy')
    t=node['selected']
    return ('OFFER',t['scoped'],tuple((a,_extract(c,left-1)) for a,c in t['branches']))


def certify(policy_result,*args,**options):
    c=Checker(*args,**options)
    try:
        proof=_extract(policy_result['root'],c.depth); a,b=c.walk(c.frames,proof,c.depth,c.cash)
        if (a,b)!=(policy_result['root']['best_cost'],policy_result['root']['worst_cost']): raise ValueError('claimed costs do not replay')
    except Hold as e: return dict(status='HELD',reason=str(e))
    return dict(status='CERTIFIED',certificate=Certificate(c.digest,proof,a,b,c.nodes,c.answers),grade='SELECTED_POLICY_REPLAY_NOT_OPTIMALITY_OR_SOURCE_AUTHORITY')


def verify(certificate,*args,**options):
    try:
        c=Checker(*args,**options)
        if (type(certificate) is not Certificate or certificate.digest!=c.digest
            or type(certificate.best_cost) is not F or type(certificate.worst_cost) is not F
            or type(certificate.nodes) is not int or type(certificate.answers) is not int): return False
        a,b=c.walk(c.frames,certificate.proof,c.depth,c.cash)
        return (a,b,c.nodes,c.answers)==(certificate.best_cost,certificate.worst_cost,certificate.nodes,certificate.answers)
    except (Hold,ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError): return False
