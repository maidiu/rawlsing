"""Quantitative overlapping-law rivals on B92's shared count completion.

Exact rational linear combinations of local risk-difference changes support
thresholds, equality, bounded bands, and differences between contexts. The
caller supplies scientific tolerances; they are not estimated or warranted here.
Undefined contrasts are explicit outcomes, not zeros. B70 proves feasibility
or exclusion over the common integer box. No causal or sampling authority.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import lcm,gcd
from B92_FIXED_DENOMINATOR_FEASIBILITY import FixedProblem
from B70_EXCLUSION_CERTIFICATES import prove_box,verify_box


@dataclass(frozen=True)
class Claim:
    weights: tuple   # sorted (local scope index, nonzero exact rational weight)
    relation: str
    threshold: F=F()


@dataclass(frozen=True)
class Rival:
    name: str
    claims: tuple


def _admit(p,claims):
    if type(p) is not FixedProblem or type(claims) is not tuple: raise ValueError('fixed problem and exact claim tuple required')
    for c in claims:
        if (type(c) is not Claim or type(c.weights) is not tuple or not c.weights
            or any(type(i) is not int or not 0<=i<len(p.terms) or type(w) is not F or not w for i,w in c.weights)
            or tuple(sorted(c.weights))!=c.weights or len({i for i,w in c.weights})!=len(c.weights)
            or type(c.threshold) is not F or c.relation not in ('GE','GT','LE','LT','EQ','DEFINED','UNDEFINED')
            or c.relation in ('DEFINED','UNDEFINED') and c.threshold): raise ValueError('exact quantitative claim required')
    if len(set(claims))!=len(claims): raise ValueError('duplicate claims')
    return claims


def _term(p,c):
    if any(p.terms[i] is None for i,w in c.weights): return None
    return (sum((w*p.terms[i][0] for i,w in c.weights),F()),
            tuple(sum((w*p.terms[i][1][j] for i,w in c.weights),F()) for j in range(len(p.bounds))))


def _satisfied(c,value):
    if c.relation=='UNDEFINED': return value is None
    if c.relation=='DEFINED': return value is not None
    if value is None: return False
    t=c.threshold
    return {'GE':value>=t,'GT':value>t,'LE':value<=t,'LT':value<t,'EQ':value==t}[c.relation]


def _compile(p,claims):
    cs=[]; k=len(p.bounds)
    def add(a,b):
        d=gcd(*a)
        if d>1: a=tuple(x//d for x in a); b=-((-b)//d)
        cs.append((a,b))
    for c in claims:
        term=_term(p,c)
        if term is None or c.relation in ('DEFINED','UNDEFINED'):
            if not _satisfied(c,None if term is None else F()): add((0,)*k,1)
            continue
        b,a=term; b-=c.threshold
        scale=lcm(b.denominator,*(x.denominator for x in a)); a=tuple(int(scale*x) for x in a); b=int(scale*b)
        if c.relation in ('GE','GT','EQ'): add(a,int(c.relation=='GT')-b)
        if c.relation in ('LE','LT','EQ'): add(tuple(-x for x in a),int(c.relation=='LT')+b)
    return tuple(cs)


def _values(p,claims,witness):
    result=[]
    for c in claims:
        t=_term(p,c)
        result.append(None if t is None else t[0]+sum(a*v for a,v in zip(t[1],witness)))
    return tuple(result)


def query(p,claims,*,step_cap=10000,work_cap=1000000):
    _admit(p,claims)
    if any(type(n) is not int or n<1 for n in (step_cap,work_cap)): raise ValueError('positive proof limits required')
    # Bound coefficient assembly as well as proof search.
    if max(1,len(p.bounds))*sum(len(c.weights) for c in claims)>work_cap:
        return dict(status='HELD',reason='COMPILE_CAP',claims=claims)
    q=prove_box(p.bounds,_compile(p,claims),step_cap=step_cap,work_cap=work_cap)
    if q['status']=='FEASIBLE': q=dict(q,values=_values(p,claims,q['witness']))
    return dict(q,claims=claims)


def verify(p,q,*,step_cap=10000,work_cap=1000000):
    try:
        claims=_admit(p,q['claims'])
        if any(type(n) is not int or n<1 for n in (step_cap,work_cap)) or max(1,len(p.bounds))*sum(len(c.weights) for c in claims)>work_cap: return False
        if q['status']=='INFEASIBLE': return verify_box(p.bounds,_compile(p,claims),q['certificate'],step_cap=step_cap,work_cap=work_cap)
        if q['status']!='FEASIBLE': return False
        w=q['witness']
        if type(w) is not tuple or len(w)!=len(p.bounds) or any(type(x) is not int or not 0<=x<=n for x,n in zip(w,p.bounds)): return False
        v=_values(p,claims,w)
        return v==q['values'] and all(_satisfied(c,x) for c,x in zip(claims,v))
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError): return False


def alternatives(c):
    if c.relation=='DEFINED': return (Claim(c.weights,'UNDEFINED'),)
    if c.relation=='UNDEFINED': return (Claim(c.weights,'DEFINED'),)
    complement={'GE':('LT',),'GT':('LE',),'LE':('GT',),'LT':('GE',),'EQ':('LT','GT')}
    return tuple(Claim(c.weights,r,c.threshold) for r in complement[c.relation])+(Claim(c.weights,'UNDEFINED'),)


def classify(p,rivals,*,query_cap=4096,step_cap=10000,work_cap=1000000):
    if (type(rivals) is not tuple or not rivals or any(type(r) is not Rival or type(r.name) is not str or not r.name or not r.claims for r in rivals)
        or len({r.name for r in rivals})!=len(rivals) or any(type(n) is not int or n<1 for n in (query_cap,step_cap,work_cap))): raise ValueError('explicit bounded rival family required')
    for r in rivals: _admit(p,r.claims)
    cache={}
    def ask(cs):
        if cs not in cache:
            if len(cache)>=query_cap: return dict(status='HELD',reason='QUERY_CAP',claims=cs)
            cache[cs]=query(p,cs,step_cap=step_cap,work_cap=work_cap)
        return cache[cs]
    out=[]
    for r in rivals:
        yes=ask(r.claims); no=[]
        if yes['status']=='INFEASIBLE': label='IMPOSSIBLE'
        elif yes['status']=='HELD': label='HELD'
        else:
            for c in r.claims:
                for a in alternatives(c):
                    no.append(ask((a,)))
                    if no[-1]['status']=='FEASIBLE': break
                if no[-1]['status']=='FEASIBLE': break
            label='CONTINGENT' if any(q['status']=='FEASIBLE' for q in no) else 'NECESSARY' if all(q['status']=='INFEASIBLE' for q in no) else 'HELD'
        out.append((r,label,yes,tuple(no)))
    return dict(status='HELD' if any(s=='HELD' for _,s,_,_ in out) else 'ASSESSED',classification=tuple(out),queries=len(cache),
        grade='EXACT_QUANTITATIVE_RIVALS_CONDITIONAL_ON_DECLARED_THRESHOLDS')
