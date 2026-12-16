"""B75: independently checkable modeled inquiry-policy certificates.

Certifies a selected finite policy, not search optimality, native eligibility,
actual acquisition permission or independent empirical provenance.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import comb
from B69_CONCLUSION_FEASIBILITY import prepare
from B70_EXCLUSION_CERTIFICATES import prove,verify as verify_exclusion
from B71_JOINT_INQUIRY import DIR,WIN,_rivals,_counts,_options,apply


@dataclass(frozen=True)
class Limits:
    nodes:int=256
    answers:int=2000
    proofs:int=10000
    steps:int=10000
    work:int=1000000
    signature:int=65536
    outcomes:int=256


class Held(Exception): pass


def _alternatives(r):
    return tuple(c for i,d,w in r.claims for c in (
        tuple((i,a,None) for a in DIR if d is not None and a!=d)+
        tuple((i,None,a) for a in WIN if w is not None and a!=w)))


def _witness(p,claims,x):
    # Check the witness in original signature-count semantics, not the
    # compiler's inequalities. Direction and winner share a denominator.
    if type(x) is not tuple or len(x)!=sum(len(ss) for ss,_ in p.groups) or any(type(n) is not int or n<0 for n in x): return False
    j=0; ns=[0]*len(p.hypotheses); ys=ns.copy()
    for ss,n in p.groups:
        v=x[j:j+len(ss)]; j+=len(ss)
        if sum(v)!=n: return False
        for s,a in zip(ss,v):
            for i in range(len(ns)):
                ns[i]+=a*s[2*i]; ys[i]+=a*s[2*i+1]
    for i,d,w in claims:
        h=p.hypotheses[i]; n=ns[i]
        if not n: actual_d=actual_w='UNDEFINED'
        else:
            r=F(ys[i],n); sign=(r-h.q)*h.direction
            actual_d='REPLICATE' if sign>0 else 'REVERSE' if sign<0 else 'ZERO'
            diff=h.p*h.p-h.q*h.q-2*(h.p-h.q)*r
            actual_w='FULL' if diff<0 else 'PROPER' if diff>0 else 'TIE'
        if (d is not None and d!=actual_d) or (w is not None and w!=actual_w): return False
    return True


class Checker:
    def __init__(self,frozen,frame,axes,mapping,rivals,eligible_n,field_costs,sizes,max_order,depth,goal,cost_cap,limits):
        if type(limits) is not Limits or any(type(v) is not int or v<1 for v in vars(limits).values()): raise ValueError('positive limits required')
        if type(depth) is not int or not 0<=depth<=4 or goal not in ('DECISION','UNIQUE') or type(max_order) is not int or max_order<1 or (cost_cap is not None and (type(cost_cap) is not F or cost_cap<0)): raise ValueError('invalid policy grammar')
        self.f=frozen; self.frame=frame; self.axes=tuple(axes); self.mapping={a:(b,tuple(p)) for a,(b,p) in mapping.items()}; self.rs=_rivals(rivals,len(frozen.hypotheses)); self.n=eligible_n
        self.costs=dict(field_costs); self.sizes=tuple(sizes); self.order=max_order; self.depth=depth; self.goal=goal; self.cash=cost_cap; self.l=limits
        if set(self.costs)!={b for b,_ in self.mapping.values()} or any(type(c) is not F or c<=0 for c in self.costs.values()) or not self.sizes or any(s!='ALL' and (type(s) is not int or s<1) for s in self.sizes): raise ValueError('explicit field costs and sizes required')
        self.nodes=self.answers=self.proofs=0
    def problem(self,counts):
        p,m=prepare(self.f,self.frame,counts.items(),self.axes,self.mapping,eligible_n=self.n,signature_cap=self.l.signature)
        if p is None: raise Held(m['hold'])
        return p
    def visit(self):
        self.nodes+=1
        if self.nodes>self.l.nodes: raise Held('NODE_CAP')
    def one(self,p,claims,expected,evidence=None):
        self.proofs+=1
        if self.proofs>self.l.proofs: raise Held('PROOF_CAP')
        if evidence is None:
            r=prove(p,claims,step_cap=self.l.steps,work_cap=self.l.work)
            if r['status']=='HELD': raise Held(r['reason'])
            if r['status']!=expected: raise ValueError('classification proof contradicted')
            evidence=r['witness'] if expected=='FEASIBLE' else r['certificate']
        ok=_witness(p,claims,evidence) if expected=='FEASIBLE' else verify_exclusion(p,claims,evidence,step_cap=self.l.steps,work_cap=self.l.work)
        if not ok: raise ValueError('invalid proof')
        return evidence
    def offer(self,counts,o,states,left,cash,branches):
        if not left or o.cost<=0 or cash is not None and o.cost>cash: raise ValueError('invalid policy horizon or cost')
        opts=_options(o,self.axes,counts,self.mapping,self.l.outcomes)
        if opts is None: raise Held('OUTCOME_CAP')
        if states!=opts or len(o.axes)>self.order or o.n not in {counts[o.pattern] if s=='ALL' else s for s in self.sizes} or o.cost!=o.n*sum((self.costs[a] for a in o.axes),F()): raise ValueError('offer outside declared grammar')
        expected=comb(o.n+len(opts)-1,len(opts)-1)
        if self.answers+expected>self.l.answers: raise Held('ANSWER_CAP')
        self.answers+=expected
        if type(branches) is not tuple or len(branches)!=expected: raise ValueError('incomplete answer cover')
        seen=set(); out=[]
        for a,b in branches:
            if type(a) is not tuple or a in seen: raise ValueError('duplicate answer branch')
            seen.add(a); out.append((a,b,_counts(apply(counts,o,opts,a),self.axes)))
        return tuple(out)
    def leaf(self,p,labels,evidence=None):
        if type(labels) is not tuple or tuple(n for n,_ in labels)!=tuple(r.name for r in self.rs) or any(s not in ('NECESSARY','IMPOSSIBLE') for _,s in labels): raise ValueError('leaf not fully decided')
        if self.goal=='UNIQUE' and sum(s=='NECESSARY' for _,s in labels)!=1: raise ValueError('nonunique leaf')
        if evidence is not None and (type(evidence) is not tuple or len(evidence)!=len(labels)): raise ValueError('incomplete leaf evidence')
        results=[]
        for i,(r,(_,s)) in enumerate(zip(self.rs,labels)):
            expected='FEASIBLE' if s=='NECESSARY' else 'INFEASIBLE'; alternatives=_alternatives(r) if s=='NECESSARY' else ()
            e=None if evidence is None else evidence[i]
            if e is not None and (type(e) is not tuple or len(e)!=1+len(alternatives)): raise ValueError('incomplete complement evidence')
            first=self.one(p,r.claims,expected,None if e is None else e[0])
            rest=tuple(self.one(p,(c,),'INFEASIBLE',None if e is None else e[j+1]) for j,c in enumerate(alternatives))
            results.append((first,*rest))
        return tuple(results)


def certify(result,frozen,frame,rows,axes,mapping,rivals,*,eligible_n,field_costs,sizes,max_order,depth,goal='DECISION',cost_cap=None,limits=Limits()):
    c=Checker(frozen,frame,axes,mapping,rivals,eligible_n,field_costs,sizes,max_order,depth,goal,cost_cap,limits)
    def visit(counts,node,left,cash):
        c.visit()
        if not node['guaranteed']: raise ValueError('selected policy not guaranteed')
        if node['status']=='STOP':
            labels=node['classification']; e=c.leaf(c.problem(counts),labels)
            return ('LEAF',labels,e),F(),F()
        if node['status']!='PROVED_POLICY': raise ValueError('invalid guaranteed node')
        s=node['selected']; o=s['offer']; states=s['answer_states']; branches=[]; costs=[]
        for a,b,d in c.offer(counts,o,states,left,cash,s['branches']):
            proof,lo,hi=visit(d,b,left-1,None if cash is None else cash-o.cost); branches.append((a,proof)); costs.append((lo,hi))
        return ('MEASURE',o,states,tuple(branches)),o.cost+min(x for x,_ in costs),o.cost+max(y for _,y in costs)
    try:
        proof,lo,hi=visit(_counts(rows,c.axes),result['root'],depth,cost_cap)
        if (lo,hi)!=(result['root']['best_cost'],result['root']['worst_cost']): raise ValueError('policy cost mismatch')
        return dict(status='CERTIFIED',proof=proof,best_cost=lo,worst_cost=hi,nodes=c.nodes,answers=c.answers,proofs=c.proofs)
    except Held as e: return dict(status='HELD',reason=str(e))


def verify(certificate,frozen,frame,rows,axes,mapping,rivals,*,eligible_n,field_costs,sizes,max_order,depth,goal='DECISION',cost_cap=None,limits=Limits()):
    c=Checker(frozen,frame,axes,mapping,rivals,eligible_n,field_costs,sizes,max_order,depth,goal,cost_cap,limits)
    def visit(counts,node,left,cash):
        c.visit()
        if type(node) is not tuple or not node: raise ValueError('invalid proof node')
        if node[0]=='LEAF' and len(node)==3:
            if type(node[2]) is not tuple or any(type(e) is not tuple or any(v is None for v in e) for e in node[2]): raise ValueError('missing proof evidence')
            c.leaf(c.problem(counts),node[1],node[2]); return F(),F()
        if node[0]!='MEASURE' or len(node)!=4: raise ValueError('invalid proof node')
        _,o,states,branches=node; costs=[]
        for a,b,d in c.offer(counts,o,states,left,cash,branches): costs.append(visit(d,b,left-1,None if cash is None else cash-o.cost))
        return o.cost+min(x for x,_ in costs),o.cost+max(y for _,y in costs)
    try:
        if certificate['status']!='CERTIFIED': return False
        lo,hi=visit(_counts(rows,c.axes),certificate['proof'],depth,cost_cap)
        return (lo,hi)==(certificate['best_cost'],certificate['worst_cost'])
    except (Held,ValueError,TypeError,KeyError,IndexError,AttributeError): return False
