"""Exact owner excerpts; constructor, leaf assessment and wire supplied by test."""
from collections import defaultdict
from dataclasses import dataclass,fields,is_dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from json import dumps
from math import ceil,comb,prod

@dataclass(frozen=True)
class Offer:
    name: str
    side: int
    pattern: tuple
    fields: tuple
    attempts: int
    minimum: int
    cost: F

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

@dataclass(frozen=True)
class Certificate:
    digest: str
    proof: tuple
    best_cost: F
    worst_cost: F
    nodes: int
    answers: int


class Hold(Exception): pass


class Checker:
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


def _material(v):
    if type(v) in (int,str) or v is None: return v
    if type(v) is F: return ['fraction',v.numerator,v.denominator]
    if type(v) is tuple: return ['tuple',*map(_material,v)]
    if is_dataclass(v) and not isinstance(v,type):
        return ['record',type(v).__module__,type(v).__name__,[[f.name,_material(getattr(v,f.name))] for f in fields(v)]]
    raise ValueError('unsupported frozen receipt material')


def install_state(c,prior,history,state,revised_minimum):
    """Rebase an already verified hybrid checker onto its replayed state."""
    if not history or state['status']=='SETTLED':raise ValueError('replan requires a nonterminal attempted history')
    if type(revised_minimum) is not F or not 0<=revised_minimum<=c.minimum:raise ValueError('response premise may only weaken')
    c.minimum=revised_minimum;c.frames=tuple(dict(f) for f in state['attempt_groups'])
    c.depth=state['remaining_depth'];c.cash=state['remaining_cash'];c.prior_spent=state['spent_cost']
    c.prior_status=state['status'];c.nodes=c.answers=0
    c.digest=sha256(dumps(_material(('B119',c.digest,sha256(encode(prior)).hexdigest(),history,revised_minimum,c.depth,c.cash)),separators=(',',':')).encode()).hexdigest()


def _verified(certificate,c):
    if (type(certificate) is not Certificate or certificate.digest!=c.digest or type(certificate.best_cost) is not F or type(certificate.worst_cost) is not F or type(certificate.nodes) is not int or type(certificate.answers) is not int):return False
    a,b=c.walk(c.frames,certificate.proof,c.depth,c.cash)
    return (a,b,c.nodes,c.answers)==(certificate.best_cost,certificate.worst_cost,certificate.nodes,certificate.answers)
