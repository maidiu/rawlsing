"""Jointly attainable signs of overlapping local relational changes.

Two eligible count frames, one shared completion in each frame. Quotient
partial cells by their vectors of local arm/outcome counts; reuse B81's
compressed allocation enumeration. Individually attainable signs need not
coexist. No completion probabilities, source authority or causal assertion.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import comb,prod
from B82_CONTEXT_INQUIRY import _counts
from B81_PARTIAL_CONTEXT_TRANSFER import _enumerate

SIGNS=('NEGATIVE','ZERO','POSITIVE','UNDEFINED')


@dataclass(frozen=True)
class LocalScope:
    name: str
    condition: tuple


@dataclass(frozen=True)
class Rival:
    name: str
    requirements: tuple # (local scope index, required change direction)


def _prepare(rows,roles,d,exposure,outcome,exposed,positive,scopes,signature_cap,allocation_cap,state_cap):
    groups=defaultdict(int); signature_work=0; xi=roles.index(exposure); yi=roles.index(outcome)
    conditions=tuple(tuple((roles.index(a),v) for a,v in s.condition) for s in scopes)
    def signature(r):
        arm=int(r[xi] in exposed); y=int(r[yi] in positive); out=[]
        for c in conditions:
            v=int(all(r[i]==s for i,s in c)); out.extend((v*(1-arm),v*(1-arm)*y,v*arm,v*arm*y))
        return tuple(out)
    for row,n in rows.items():
        options=tuple(d[a] if v is None else (v,) for a,v in zip(roles,row)); cardinality=prod(map(len,options)); signature_work+=cardinality
        if signature_work>signature_cap: return None,dict(reason='SIGNATURE_CAP',signature_work=signature_work)
        ss=tuple(sorted({signature(r) for r in product(*options)})); groups[ss]+=n
    g=tuple(groups.items()); allocations=1
    for ss,n in g:
        allocations*=comb(n+len(ss)-1,len(ss)-1)
        if allocations>allocation_cap: return None,dict(reason='ALLOCATION_CAP',allocations=allocations,signature_work=signature_work)
    states={}; k=4*len(scopes)
    for law in _enumerate(g):
        v=tuple(sum(n*s[i] for s,n in law) for i in range(k))
        if v not in states:
            if len(states)>=state_cap: return None,dict(reason='STATE_CAP',states=len(states),signature_work=signature_work)
            states[v]=law
    return states,dict(groups=g,allocations=allocations,signature_work=signature_work,states=len(states))


def _directions(a,b):
    out=[]
    for j in range(0,len(a),4):
        n0,y0,n1,y1=a[j:j+4]; m0,z0,m1,z1=b[j:j+4]
        if not all((n0,n1,m0,m1)): out.append('UNDEFINED'); continue
        delta=F(z1,m1)-F(z0,m0)-F(y1,n1)+F(y0,n0)
        out.append('POSITIVE' if delta>0 else 'NEGATIVE' if delta<0 else 'ZERO')
    return tuple(out)


def _validate(left,right,axes,contexts,exposure,outcome,domains,exposed,positive,scopes,rivals,*,left_n,right_n,
          signature_cap=4096,allocation_cap=10000,state_cap=10000,pair_cap=100000,scope_cap=64,rival_cap=256):
    axes,contexts,scopes,rivals=map(tuple,(axes,contexts,scopes,rivals)); roles=contexts+(exposure,outcome)
    if (len(set(axes))!=len(axes) or len(set(roles))!=len(roles) or not set(roles)<=set(axes) or set(domains)!=set(roles)
        or any(type(v) is not int or v<1 for v in (signature_cap,allocation_cap,state_cap,pair_cap,scope_cap,rival_cap))
        or not 1<=len(scopes)<=scope_cap or not 1<=len(rivals)<=rival_cap): raise ValueError('explicit bounded joint contrast grammar required')
    d={a:tuple(domains[a]) for a in roles}; exposed,positive=tuple(exposed),tuple(positive)
    if any(not v or len(set(v))!=len(v) or any(type(s) not in (int,str) for s in v) for v in d.values()): raise ValueError('exact domains required')
    if (len(d[exposure])!=2 or len(set(exposed))!=1 or not set(exposed)<set(d[exposure]) or not positive or not set(positive)<set(d[outcome])
        or any(type(v) not in (int,str) for v in exposed+positive)): raise ValueError('explicit contrast required')
    names=set(); conditions=set()
    for s in scopes:
        if (type(s) is not LocalScope or type(s.name) is not str or not s.name or s.name in names or type(s.condition) is not tuple
            or len({a for a,v in s.condition})!=len(s.condition) or any(a not in contexts or type(v) not in (int,str) or v not in d[a] for a,v in s.condition)
            or frozenset(s.condition) in conditions): raise ValueError('distinct qualified local scopes required')
        names.add(s.name); conditions.add(frozenset(s.condition))
    names=set()
    for r in rivals:
        if (type(r) is not Rival or type(r.name) is not str or not r.name or r.name in names or type(r.requirements) is not tuple or not r.requirements
            or len({i for i,s in r.requirements})!=len(r.requirements) or any(type(i) is not int or not 0<=i<len(scopes) or s not in SIGNS for i,s in r.requirements)):
            raise ValueError('distinct explicit rival claims required')
        names.add(r.name)
    frames=(_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n))
    return roles,d,exposed,positive,scopes,rivals,frames


def joint(left,right,axes,contexts,exposure,outcome,domains,exposed,positive,scopes,rivals,*,left_n,right_n,
          signature_cap=4096,allocation_cap=10000,state_cap=10000,pair_cap=100000,scope_cap=64,rival_cap=256):
    roles,d,exposed,positive,scopes,rivals,frames=_validate(left,right,axes,contexts,exposure,outcome,domains,exposed,positive,scopes,rivals,
        left_n=left_n,right_n=right_n,signature_cap=signature_cap,allocation_cap=allocation_cap,state_cap=state_cap,pair_cap=pair_cap,scope_cap=scope_cap,rival_cap=rival_cap)
    prepared=[]; meta=[]
    for f in frames:
        a,m=_prepare(f,roles,d,exposure,outcome,exposed,positive,scopes,signature_cap,allocation_cap,state_cap); prepared.append(a); meta.append(m)
    if any(a is None for a in prepared): return dict(status='HELD',reason='FRAME_CAP',census=tuple(meta))
    a,b=prepared
    if len(a)*len(b)>pair_cap: return dict(status='HELD',reason='PAIR_CAP',census=tuple(meta))
    vectors={}
    for x,y in product(a,b): vectors.setdefault(_directions(x,y),(x,y,a[x],b[y]))
    possible=tuple(tuple(s for s in SIGNS if any(v[i]==s for v in vectors)) for i in range(len(scopes)))
    decisions=[]
    for r in rivals:
        yes=no=None
        for v,w in vectors.items():
            if all(v[i]==s for i,s in r.requirements):
                if yes is None: yes=(v,w)
            elif no is None: no=(v,w)
        state='IMPOSSIBLE' if yes is None else 'NECESSARY' if no is None else 'CONTINGENT'
        decisions.append((r,state,yes,no))
    return dict(status='ASSESSED',eligible=(left_n,right_n),scopes=scopes,possible=possible,
        conclusions=tuple(vectors.items()),classification=tuple(decisions),census=tuple(meta),compared=len(a)*len(b),
        grade='EXACT_BOUNDED_SHARED_COUNT_COMPLETIONS_NOT_CAUSAL_OR_SOURCE_AUTHORITY')
