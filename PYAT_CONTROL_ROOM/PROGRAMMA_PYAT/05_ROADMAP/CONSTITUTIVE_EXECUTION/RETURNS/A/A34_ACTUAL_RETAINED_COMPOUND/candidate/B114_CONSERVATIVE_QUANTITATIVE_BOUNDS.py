"""Conservative universal proofs without conditioning allocation enumeration.

Each individual arm has exact marginal rate bounds over nonempty completions.
Combining arms and scopes drops their coupling, so the resulting outer bounds
are not jointly attainable intervals. Only universal/exclusion conclusions
follow; overlap never establishes contingency. No source authority.
"""
from fractions import Fraction as F
from hashlib import sha256
from B110_PARTIAL_ASSESSMENT_RECEIPTS import _prepare
from B88_JOINT_CONTEXT_CONCLUSIONS import _validate
from B92_FIXED_DENOMINATOR_FEASIBILITY import FixedProblem
from B98_QUANTITATIVE_RIVALS import _admit

GRADE='CONSERVATIVE_QUANTITATIVE_OUTER_BOUND_NOT_JOINT_ATTAINABILITY_OR_SOURCE_AUTHORITY'


def arm(frame,conditions,xi,yi,exposed,positive,a):
    m=mp=mu=op=on=possible=0
    for row,n in frame.items():
        if any(row[i] is not None and row[i]!=v for i,v in conditions):continue
        x=row[xi]
        if x is not None and int(x in exposed)!=a:continue
        possible+=n;y=row[yi];p=y in positive;u=y is None
        if x is not None and all(row[i]==v for i,v in conditions):
            m+=n;mp+=n*p;mu+=n*u
        else:
            op+=n*(p or u);on+=n*(not p)
    if not possible:return (False,True,None,None)
    if not m:return (True,True,F(0 if on else 1),F(1 if op else 0))
    return (True,False,F(mp,m+on),F(mp+mu+op,m+op))


def _combine(terms):
    """Return (may_be_defined, may_be_undefined, lower, upper)."""
    if any(not t[0] for w,t in terms):return (False,True,None,None)
    lo=sum((w*(t[2] if w>0 else t[3]) for w,t in terms),F())
    hi=sum((w*(t[3] if w>0 else t[2]) for w,t in terms),F())
    return (True,any(t[1] for w,t in terms),lo,hi)


def _label(c,t):
    defined,undefined,lo,hi=t
    if c.relation=='DEFINED':return 'NECESSARY' if not undefined else 'IMPOSSIBLE' if not defined else 'HELD'
    if c.relation=='UNDEFINED':return 'NECESSARY' if not defined else 'IMPOSSIBLE' if not undefined else 'HELD'
    if not defined:return 'IMPOSSIBLE'
    k=c.threshold
    all_true,all_false={'GE':(lo>=k,hi<k),'GT':(lo>k,hi<=k),'LE':(hi<=k,lo>k),'LT':(hi<k,lo>=k),'EQ':(lo==hi==k,k<lo or k>hi)}[c.relation]
    return 'IMPOSSIBLE' if all_false else 'NECESSARY' if all_true and not undefined else 'HELD'


def assess_projected(g,rs,data,roles,n,*,work_cap=1000000):
    if type(work_cap) is not int or work_cap<1:raise ValueError('positive work cap required')
    p=g.parent
    roles,d,exposed,positive,scopes,_,frames=_validate(data[0].items(),data[1].items(),roles,g.contexts,p.exposure,p.outcome,dict(g.domains),p.exposed,p.positive,g.scopes,g.rivals,left_n=n[0],right_n=n[1],scope_cap=g.scope_cap,rival_cap=g.rival_budget)
    dummy=FixedProblem(scopes,(),n,(),(None,)*len(scopes),())
    for r in rs:_admit(dummy,r.claims)
    work=4*sum(1+len(s.condition) for s in scopes)*sum(map(len,frames))+sum(len(c.weights) for r in rs for c in r.claims)
    if work>work_cap:return dict(status='HELD',reason='WORK_CAP',work=work,grade=GRADE)
    xi=roles.index(p.exposure);yi=roles.index(p.outcome);bounds=[];arms=[]
    for s in scopes:
        conditions=tuple((roles.index(k),v) for k,v in s.condition)
        terms=tuple((F((2*i-1)*(2*a-1)),arm(f,conditions,xi,yi,exposed,positive,a)) for i,f in enumerate(frames) for a in (0,1))
        arms.append(terms);bounds.append(_combine(terms))
    labels=[];claims=[]
    for r in rs:
        local=tuple(_combine(tuple((w,bounds[i]) for i,w in c.weights)) for c in r.claims)
        ls=tuple(_label(c,t) for c,t in zip(r.claims,local));claims.append(local)
        labels.append((r.name,'IMPOSSIBLE' if 'IMPOSSIBLE' in ls else 'NECESSARY' if all(l=='NECESSARY' for l in ls) else 'HELD'))
    return dict(status='HELD' if any(l=='HELD' for _,l in labels) else 'ASSESSED',labels=tuple(labels),arms=tuple(arms),bounds=tuple(bounds),claims=tuple(claims),work=work,grade=GRADE)


def certify_counts(frozen,names,left,right,axes,*,work_cap=1000000,**options):
    g,rs,data,roles,n,prep,proof,alloc,base=_prepare(frozen,names,left,right,axes,**options)
    q=assess_projected(g,rs,data,roles,n,work_cap=work_cap)
    if 'labels' not in q:return q
    digest=sha256(('B114:'+base+':'+str(work_cap)).encode()).hexdigest()
    return dict(q,receipt=('B114',digest,q['labels'],q['arms'],q['bounds'],q['claims']))


def verify(c,*args,**options):
    try:
        q=certify_counts(*args,**options)
        return q['labels'] if type(c) is tuple and c==q.get('receipt') else None
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError):return None
