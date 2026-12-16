"""B69: exact bounded integer feasibility of joint frozen conclusions.

Reuse B67 validation and B68 signature quotient. Prove feasibility by an
attained allocation, or infeasibility by exhaustive interval-box pruning.
A cap is a hold, never an exclusion. No completion is chosen as fact.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import prod
from B67_PARTIAL_TRANSFER import assess

@dataclass(frozen=True)
class Problem:
    hypotheses: tuple
    groups: tuple
    signature_work: int


def prepare(frozen,frame,rows,axes,mapping,*,eligible_n,signature_cap=65536):
    if type(signature_cap) is not int or signature_cap<1: raise ValueError('positive signature cap required')
    axes=tuple(axes); rows=tuple((tuple(r),n) for r,n in rows)
    mapping={a:(b,tuple(pairs)) for a,(b,pairs) in mapping.items()}
    independent=assess(frozen,frame,rows,axes,mapping,eligible_n=eligible_n)
    hs=frozen.hypotheses; domains=dict(frozen.domains); needed=tuple(a for a in domains if a in mapping)
    for h in hs:
        if (type(h.direction) is not int or h.direction not in (-1,1)
            or any(type(v) is not F or not 0<=v<=1 for v in (h.p,h.q))
            or any(v not in domains[a] for a,v in h.condition+h.event)):
            raise ValueError('invalid frozen hypothesis')
    lookup={a:(axes.index(mapping[a][0]),dict(mapping[a][1])) for a in needed}
    partial=defaultdict(int)
    for row,n in rows:
        if n: partial[tuple(None if row[i] is None else m[row[i]] for i,m in lookup.values())]+=n
    groups=defaultdict(int); work=0
    for pattern,n in partial.items():
        choices=tuple(domains[a] if v is None else (v,) for a,v in zip(needed,pattern)); cardinality=prod(map(len,choices))
        if work+cardinality>signature_cap:
            return None,dict(independent=independent,hold='SIGNATURE_CAP',signature_work=work)
        work+=cardinality; signatures=set()
        for states in product(*choices):
            values=dict(zip(needed,states)); s=[]
            for h in hs:
                c=int(all(values[a]==v for a,v in h.condition)); y=c*int(all(values[a]==v for a,v in h.event)); s.extend((c,y))
            signatures.add(tuple(s))
        groups[tuple(sorted(signatures))]+=n
    return Problem(hs,tuple(groups.items()),work),dict(independent=independent)


def _compile(p,claims):
    if type(p) is not Problem: raise ValueError('prepared problem required')
    claims=tuple(claims); signatures=tuple(s for ss,_ in p.groups for s in ss)
    bounds=tuple(n for ss,n in p.groups for _ in ss); constraints=[]; group_ranges=[]
    j=0
    for ss,n in p.groups:
        start=j; idx=tuple(range(j,j+len(ss))); j+=len(ss); group_ranges.append((idx,n))
        c=(0,)*start+(1,)*len(ss)+(0,)*(len(bounds)-j); constraints.extend(((c,n),(tuple(-x for x in c),-n)))
    seen=set()
    def add(c,b): constraints.append((tuple(c),b))
    def zero(c): add(c,0); add((-v for v in c),0)
    for i,d,w in claims:
        if type(i) is not int or not 0<=i<len(p.hypotheses) or i in seen or (d is None and w is None): raise ValueError('invalid conclusion identity')
        seen.add(i); h=p.hypotheses[i]
        if d not in (None,'REPLICATE','REVERSE','ZERO','UNDEFINED') or w not in (None,'FULL','PROPER','TIE','UNDEFINED'): raise ValueError('invalid conclusion label')
        ns=tuple(s[2*i] for s in signatures); ys=tuple(s[2*i+1] for s in signatures)
        if 'UNDEFINED' in (d,w):
            zero(ns)
            if d not in (None,'UNDEFINED') or w not in (None,'UNDEFINED'): add(ns,1)
            continue
        add(ns,1)
        if d is not None:
            c=tuple(h.direction*(h.q.denominator*y-h.q.numerator*n) for n,y in zip(ns,ys))
            if d=='ZERO': zero(c)
            else: add((v if d=='REPLICATE' else -v for v in c),1)
        if w is not None:
            # Full-minus-proper Brier difference times positive denominator.
            a=h.p*h.p-h.q*h.q; b=2*(h.p-h.q)
            from math import lcm
            scale=lcm(a.denominator,b.denominator)
            c=tuple(int(a*scale)*n-int(b*scale)*y for n,y in zip(ns,ys))
            if w=='TIE': zero(c)
            else: add((v if w=='PROPER' else -v for v in c),1)
    return bounds,tuple(constraints),tuple(group_ranges)


def query(p,claims,*,node_cap=10000,work_cap=1000000,variable_cap=4096):
    """Claims are (hypothesis index, residual label or None, winner or None)."""
    if any(type(v) is not int or v<1 for v in (node_cap,work_cap,variable_cap)): raise ValueError('explicit positive feasibility caps required')
    claims=tuple(claims)
    if type(p) is not Problem: raise ValueError('prepared problem required')
    variables=sum(len(ss) for ss,_ in p.groups)
    if variables>variable_cap: return dict(status='HELD',reason='VARIABLE_CAP',nodes=0,work=0)
    if max(1,variables)*(2*len(p.groups)+5*len(claims))>work_cap:
        return dict(status='HELD',reason='COMPILE_WORK_CAP',nodes=0,work=0)
    bounds,cs,groups=_compile(p,claims); k=len(bounds); stack=[((0,)*k,bounds)]; nodes=work=pruned=0
    def result(status,**extra): return dict(status=status,nodes=nodes,work=work,pruned=pruned,claims=claims,**extra)
    # Preserve the dense certificate ABI and logical work accounting; skip
    # arithmetic on zero coefficients during this query's propagation/replay.
    sparse=tuple((tuple((i,a) for i,a in enumerate(c) if a),b) for c,b in cs)
    def valid(x): return all(sum(a*x[i] for i,a in c)>=b for c,b in sparse)
    while stack:
        if nodes>=node_cap: return result('HELD',reason='NODE_CAP')
        lo,hi=map(list,stack.pop()); nodes+=1; impossible=False
        # Bounded propagation passes; incompletely tightened boxes still split.
        for _ in range(8):
            changed=False
            for c,b in sparse:
                work+=max(1,k)
                if work>work_cap: return result('HELD',reason='WORK_CAP')
                M=sum(a*(hi[i] if a>0 else lo[i]) for i,a in c)
                if M<b: impossible=True; break
                for i,a in c:
                    if a>0:
                        v=-((M-a*hi[i]-b)//a)
                        if v>lo[i]: lo[i]=v; changed=True
                    elif a<0:
                        v=(M-a*lo[i]-b)//(-a)
                        if v<hi[i]: hi[i]=v; changed=True
                    if lo[i]>hi[i]: impossible=True; break
                if impossible: break
            if impossible or not changed: break
        if impossible: pruned+=1; continue
        # Construct an exact group-conserving candidate before branching.
        x=lo.copy()
        for idx,n in groups:
            left=n-sum(x[i] for i in idx)
            for i in idx:
                take=max(0,min(left,hi[i]-x[i])); x[i]+=take; left-=take
        work+=max(1,k)*len(cs)
        if work>work_cap: return result('HELD',reason='WORK_CAP')
        if valid(x):
            witness=tuple(tuple(x[i] for i in idx) for idx,_ in groups)
            return result('FEASIBLE',witness=witness)
        widths=[u-l for l,u in zip(lo,hi)]
        if not any(widths): pruned+=1; continue
        i=max(range(k),key=lambda i:widths[i]); mid=(lo[i]+hi[i])//2
        low_hi=hi.copy(); low_hi[i]=mid; high_lo=lo.copy(); high_lo[i]=mid+1
        stack.append((tuple(high_lo),tuple(hi))); stack.append((tuple(lo),tuple(low_hi)))
    return result('INFEASIBLE')
