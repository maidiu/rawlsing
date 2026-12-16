"""Joint local change feasibility without enumerating missing-outcome counts.

When all contextual and exposure states are observed, each arm denominator is
fixed. Unknown outcomes contribute one bounded integer positive count per cell.
Compile exact rational risk-difference changes into integer inequalities and
reuse B70's proof-producing box kernel. Other missing roles are explicitly held
for B88; no substitution of marginal endpoints or population/source authority.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import lcm,gcd
from json import dumps
from B88_JOINT_CONTEXT_CONCLUSIONS import _validate,SIGNS
from B70_EXCLUSION_CERTIFICATES import prove_box,verify_box


@dataclass(frozen=True)
class FixedProblem:
    scopes: tuple
    rivals: tuple
    eligible: tuple
    cells: tuple # (side, exact projected partial row, count)
    terms: tuple # None = undefined, otherwise (constant, coefficients)
    denominators: tuple

    @property
    def bounds(self): return tuple(n for _,_,n in self.cells)


def prepare(left,right,axes,contexts,exposure,outcome,domains,exposed,positive,scopes,rivals,*,left_n,right_n,
            variable_cap=4096,compile_cap=262144,scope_cap=64,rival_cap=256):
    if any(type(v) is not int or v<1 for v in (variable_cap,compile_cap)): raise ValueError('explicit positive compile caps required')
    roles,d,exposed,positive,scopes,rivals,frames=_validate(left,right,axes,contexts,exposure,outcome,domains,exposed,positive,scopes,rivals,
        left_n=left_n,right_n=right_n,scope_cap=scope_cap,rival_cap=rival_cap)
    xi,yi=roles.index(exposure),roles.index(outcome)
    if any(any(v is None for i,v in enumerate(row) if i!=yi) for f in frames for row in f): return None,dict(reason='NONOUTCOME_UNKNOWN')
    cells=tuple(sorted(((side,row,n) for side,f in enumerate(frames) for row,n in f.items() if row[yi] is None),
                       key=lambda v:(v[0],dumps(v[1],ensure_ascii=False,separators=(',',':')))))
    if len(cells)>variable_cap: return None,dict(reason='VARIABLE_CAP',variables=len(cells))
    if len(scopes)*(sum(map(len,frames))+len(cells))>compile_cap: return None,dict(reason='COMPILE_CAP',variables=len(cells))
    terms=[]; denoms=[]
    for scope in scopes:
        condition=tuple((roles.index(a),v) for a,v in scope.condition)
        def matches(row): return all(row[i]==v for i,v in condition)
        n=[[0,0],[0,0]]; y=[[0,0],[0,0]]
        for side,f in enumerate(frames):
            for row,count in f.items():
                if not matches(row): continue
                arm=int(row[xi] in exposed); n[side][arm]+=count
                if row[yi] in positive: y[side][arm]+=count
        denoms.append(tuple(map(tuple,n)))
        if not all(v for side in n for v in side): terms.append(None); continue
        # (right exposed - right unexposed) - (left exposed - left unexposed).
        weights=tuple(tuple(F((2*side-1)*(2*arm-1),n[side][arm]) for arm in range(2)) for side in range(2))
        constant=sum(weights[s][a]*y[s][a] for s in range(2) for a in range(2))
        coeff=tuple(weights[s][int(row[xi] in exposed)] if matches(row) else F() for s,row,_ in cells)
        terms.append((constant,coeff))
    return FixedProblem(scopes,rivals,(left_n,right_n),cells,tuple(terms),tuple(denoms)),dict(variables=len(cells))


def _requirements(p,requirements):
    if type(p) is not FixedProblem: raise ValueError('prepared fixed denominator problem required')
    claims=tuple(requirements)
    if len({i for i,s in claims})!=len(claims) or any(type(i) is not int or not 0<=i<len(p.terms) or s not in SIGNS for i,s in claims): raise ValueError('invalid local direction requirements')
    return tuple(sorted(claims))


def _compile(p,claims):
    k=len(p.cells); cs=[]
    def add(c,b):
        # Every left side is an integer multiple of gcd; ceil preserves >=.
        div=gcd(*c)
        if div>1: c=tuple(v//div for v in c); b=-((-b)//div)
        cs.append((c,b))
    for i,s in claims:
        t=p.terms[i]
        if t is None or s=='UNDEFINED':
            if (t is None)!=(s=='UNDEFINED'): add((0,)*k,1)
            continue
        b,c=t; scale=lcm(b.denominator,*(v.denominator for v in c)); c=tuple(int(scale*v) for v in c); b=int(scale*b)
        if s in ('POSITIVE','ZERO'): add(c,(1 if s=='POSITIVE' else 0)-b)
        if s in ('NEGATIVE','ZERO'): add(tuple(-v for v in c),(1 if s=='NEGATIVE' else 0)+b)
    return tuple(cs)


def _directions(p,w):
    out=[]
    for t in p.terms:
        if t is None: out.append('UNDEFINED'); continue
        b,c=t; q=b+sum(v*x for v,x in zip(c,w)); out.append('POSITIVE' if q>0 else 'NEGATIVE' if q<0 else 'ZERO')
    return tuple(out)


def query(p,requirements,*,step_cap=10000,work_cap=1000000):
    claims=_requirements(p,requirements); cs=_compile(p,claims)
    result=prove_box(p.bounds,cs,step_cap=step_cap,work_cap=work_cap)
    if result['status']=='FEASIBLE': result=dict(result,directions=_directions(p,result['witness']))
    return dict(result,requirements=claims)


def verify(p,receipt,*,step_cap=10000,work_cap=1000000):
    """Replay an exclusion tape or check the actual bounded integer witness."""
    try:
        claims=_requirements(p,receipt['requirements'])
        if receipt['status']=='FEASIBLE':
            w=receipt['witness']
            if type(w) is not tuple or len(w)!=len(p.cells) or any(type(v) is not int or not 0<=v<=n for v,n in zip(w,p.bounds)): return False
            signs=_directions(p,w)
            return signs==receipt['directions'] and all(signs[i]==s for i,s in claims)
        if receipt['status']!='INFEASIBLE': return False
        return verify_box(p.bounds,_compile(p,claims),receipt['certificate'],step_cap=step_cap,work_cap=work_cap)
    except (KeyError,TypeError,IndexError,AttributeError,ValueError,OverflowError): return False


def classify(p,*,query_cap=4096,step_cap=10000,work_cap=1000000):
    if any(type(v) is not int or v<1 for v in (query_cap,step_cap,work_cap)): raise ValueError('explicit positive proof caps required')
    cache={}; tried=0
    def ask(requirements):
        nonlocal tried
        k=_requirements(p,requirements)
        if k not in cache:
            if tried>=query_cap: return dict(status='HELD',reason='QUERY_CAP',requirements=k)
            tried+=1; cache[k]=query(p,k,step_cap=step_cap,work_cap=work_cap)
        return cache[k]
    decisions=[]
    for r in p.rivals:
        yes=ask(r.requirements); no=[]
        if yes['status']=='INFEASIBLE': label='IMPOSSIBLE'
        else:
            # Negation of conjunction is a disjunction of alternative local signs.
            for i,s in r.requirements:
                for other in SIGNS:
                    if other!=s:
                        q=ask(((i,other),)); no.append(q)
                        if q['status']=='FEASIBLE': break
                if no and no[-1]['status']=='FEASIBLE': break
            negative=any(q['status']=='FEASIBLE' for q in no)
            excluded=all(q['status']=='INFEASIBLE' for q in no)
            if yes['status']!='FEASIBLE': label='HELD'
            elif negative: label='CONTINGENT'
            elif excluded: label='NECESSARY'
            else: label='HELD'
        decisions.append((r,label,yes,tuple(no)))
    return dict(status='HELD' if any(s=='HELD' for _,s,_,_ in decisions) else 'ASSESSED',eligible=p.eligible,
        classification=tuple(decisions),queries=tried,variables=len(p.cells),grade='EXACT_FIXED_DENOMINATOR_PROOF_NOT_ENUMERATED_VECTORS_OR_SOURCE_AUTHORITY')
