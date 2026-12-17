"""CEI-B53: sharp contextual contrast bounds from three measured margins.

Finite integer count laws. Analytic elimination of the 2x2 tables, no new
solver or issuer. Other retained restrictions can tighten these bounds.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, lcm, prod


@dataclass(frozen=True)
class Extreme:
    value: F
    joint: tuple  # context, (n00,n01,n10,n11), one compatible three-margin law


@dataclass(frozen=True)
class MarginProblem:
    context: tuple
    strata: tuple  # context bits, n, A-positive, B-positive
    total_joint: int

    def __post_init__(self):
        expected=tuple(product((0,1),repeat=len(self.context)))
        if (not self.context or len(set(self.context))!=len(self.context)
            or tuple(v for v,_,_,_ in self.strata)!=expected
            or type(self.total_joint) is not int
            or any(type(x) is not int or x<0 for _,n,a,b in self.strata for x in (n,a,b))
            or any(max(a,b)>n for _,n,a,b in self.strata)
            or not sum(n for _,n,_,_ in self.strata)):
            raise ValueError('invalid finite context margins')
        lo,hi=self.limits()
        if not sum(lo)<=self.total_joint<=sum(hi):
            raise ValueError('inconsistent measured joint and context margins')

    def limits(self):
        return (tuple(max(0,a+b-n) for _,n,a,b in self.strata),
                tuple(min(a,b) for _,n,a,b in self.strata))

    def witness(self,x):
        lo,hi=self.limits()
        x=tuple(x)
        if (len(x)!=len(lo) or any(type(v) is not int or not l<=v<=h for v,l,h in zip(x,lo,hi))
            or sum(x)!=self.total_joint):
            raise ValueError('outside measured margins')
        return tuple((v,(n-a-b+j,b-j,a-j,j)) for (v,n,a,b),j in zip(self.strata,x))

    def linear(self,direction,weights):
        """RD = slope * n11 + intercept; undefined if a weighted arm is absent."""
        weights=tuple(weights)
        if direction not in ('forward','reverse') or len(weights)!=len(self.strata) or any(type(w) is not F for w in weights):
            raise ValueError('explicit exact contrast required')
        coeff=[]; offset=F()
        for (_,n,a,b),w in zip(self.strata,weights):
            if direction=='reverse': a,b=b,a
            if not w: coeff.append(F()); continue
            if not a or a==n: return None
            coeff.append(w*(F(1,a)+F(1,n-a)))
            offset-=w*F(b,n-a)
        return tuple(coeff),offset

    def extreme(self,coeff,offset,*,maximize):
        lo,hi=self.limits()
        coeff=tuple(coeff)
        if len(coeff)!=len(lo) or any(type(v) is not F for v in coeff) or type(offset) is not F or type(maximize) is not bool:
            raise ValueError('invalid linear objective')
        x=list(lo); remaining=self.total_joint-sum(x)
        # All free integer increments have unit cost in the sole sum constraint.
        for i in sorted(range(len(x)),key=lambda i:coeff[i],reverse=maximize):
            take=min(hi[i]-x[i],remaining); x[i]+=take; remaining-=take
        if remaining: raise AssertionError('infeasible conservation')
        return Extreme(offset+sum(c*j for c,j in zip(coeff,x)),self.witness(x))

    def bounds(self,direction,weights):
        objective=self.linear(direction,weights)
        if objective is None: return None
        return tuple(self.extreme(*objective,maximize=m) for m in (False,True))

    def factorial(self,direction):
        return self.bounds(direction,tuple(F((-1)**(len(self.context)-sum(v))) for v,_,_,_ in self.strata))

    def observed(self,table):
        """Validate a concrete witness, not a fabricated observation."""
        d=dict(table)
        if len(d)!=len(table) or set(d)!={v for v,_,_,_ in self.strata}:
            raise ValueError('changed context')
        if any(len(t)!=4 or any(type(n) is not int or n<0 for n in t) for t in d.values()):
            raise ValueError('invalid witness cells')
        x=tuple(d[v][3] for v,_,_,_ in self.strata)
        if dict(self.witness(x))!=d: raise ValueError('changed margin')
        return x


def opportunities(axes,panels,*,budget,max_order):
    """Originate missing scopes from existing measured panel memberships.

    Every inspected pair/context is accounted for. Budget is not just hits.
    """
    axes=tuple(axes); panels=tuple(frozenset(p) for p in panels)
    if (len(axes)<3 or len(set(axes))!=len(axes) or type(budget) is not int or budget<0
        or type(max_order) is not int or not 1<=max_order<=len(axes)-2):
        raise ValueError('bounded inquiry scope required')
    def stream(k):
        for pair in combinations(axes,2):
            for context in combinations((a for a in axes if a not in pair),k):
                yield pair,context
    streams={k:iter(stream(k)) for k in range(1,max_order+1)}
    counts={k:[0,0,0,0] for k in range(1,len(axes)-1)} # inspected, missing, observed, insufficient
    total={k:comb(len(axes),2)*comb(len(axes)-2,k) for k in counts}
    result=[]; used=0
    while streams and used<budget:
        for k in tuple(streams):
            task=next(streams[k],None)
            if task is None: del streams[k]; continue
            pair,ctx=task; focus=frozenset(pair+ctx)
            counts[k][0]+=1; used+=1
            if any(focus<=p for p in panels): counts[k][2]+=1
            elif all(any(set(need)<=p for p in panels) for need in (pair,(pair[0],)+ctx,(pair[1],)+ctx)):
                counts[k][1]+=1; result.append(task)
            else: counts[k][3]+=1
            if used==budget: break
    return tuple(result),tuple((k,*n,total[k]-n[0]) for k,n in counts.items())


def _problem(pair,context,ab,ac,bc):
    """Binary margins, zero cells included by explicit domain."""
    if len(pair)!=2 or len(set(pair+context))!=len(pair+context):
        raise ValueError('invalid projected roles')
    keys=tuple(product((0,1),repeat=len(context)))
    def counts(t,v): return t.get((0,*v),0),t.get((1,*v),0)
    if (any(type(n) is not int or n<0 for t in (ab,ac,bc) for n in t.values())
        or any(k not in set(product((0,1),repeat=2)) for k in ab)
        or any(k not in {(a,*v) for a in (0,1) for v in keys} for t in (ac,bc) for k in t)):
        raise ValueError('invalid projected cells')
    strata=[]
    for v in keys:
        a0,a1=counts(ac,v); b0,b1=counts(bc,v)
        if a0+a1!=b0+b1: raise ValueError('different context margin')
        strata.append((v,a0+a1,a1,b1))
    if (sum(n for _,n,_,_ in strata)!=sum(ab.values())
        or sum(a for _,_,a,_ in strata)!=sum(ab.get((1,b),0) for b in (0,1))
        or sum(b for _,_,_,b in strata)!=sum(ab.get((a,1),0) for a in (0,1))):
        raise ValueError('different pooled margin')
    return MarginProblem(context,tuple(strata),ab.get((1,1),0))


class _Reader:
    """One live Study cut, reused across multiple candidate questions."""
    def __init__(self,study):
        from mastra.inquiry import Study
        from mastra.families import Held
        if type(study) is not Study: raise Held('admitted Study required')
        self.study=study
        self.evidence=study.evidence()
        self.basis,self.domains,self.bounds=self.evidence
        self.meanings={a:study.meanings[a] for a in self.domains}
        self.axes=tuple(a for a in study.refs if a in self.domains)
        self.panels=tuple(study.panels)
        self.cache={}; self.rows={}

    def project(self,scope):
        from mastra.predict import cells
        from mastra.families import Held
        s=self.study
        if scope not in self.cache:
            p=next(p for p in s.panels.values() if set(scope)<=set(p.axes))
            if p.axes not in self.rows:
                answer=s._read(p.axes)['answer']
                if answer.ref!=p.receipt.ref: raise Held('changed margin receipt')
                self.rows[p.axes]=cells(answer)
            idx=tuple(p.axes.index(a) for a in scope)
            for a in scope: s._partition(a,self.domains[a])
            t=defaultdict(int)
            for row,n in self.rows[p.axes]:
                t[tuple(int(row[i] in self.meanings[a].positive) for a,i in zip(scope,idx))]+=n
            self.cache[scope]=(p.receipt.ref,dict(t))
        return self.cache[scope]

    def question(self,pair,ctx):
        from mastra.families import Held
        focus=pair+ctx
        if any(set(focus)<=set(p) for p in self.panels):
            raise Held('already observed focus')
        needs=(pair,(pair[0],)+ctx,(pair[1],)+ctx)
        if not all(any(set(q)<=set(p) for p in self.panels) for q in needs):
            raise Held('missing qualifying margins')
        self.study._roles(focus)
        ms=tuple(self.meanings[a] for a in focus)
        refs,ts=zip(*(self.project(q) for q in needs))
        problem=_problem(pair,ctx,*ts)
        limits=tuple(problem.factorial(d) for d in ('forward','reverse'))
        uncertain=any(v is not None and v[0].value!=v[1].value for v in limits)
        state=('THREE_MARGIN_UNRESOLVED' if uncertain else
               'THREE_MARGIN_POINT_OR_UNDEFINED')
        return dict(focus=focus,state=state,problem=problem,limits=limits,grounds=refs,
            meanings=ms,basis=self.basis,proposal=focus if uncertain else None)

    def check(self):
        from mastra.families import Held
        if (self.study.evidence()!=self.evidence or tuple(self.study.panels)!=self.panels
            or any(self.study.meanings[a]!=m for a,m in self.meanings.items())):
            raise Held('changed inquiry evidence')


def nominate(study,*,budget,max_order,cell_budget=65536):
    """Read existing MASTRA Study panels and originate new joint questions.

    Returned witnesses satisfy ONLY the three named margins, never presumed
    compatible with all other retained evidence. No new job is dispatched.
    """
    from mastra.families import Held
    if (type(max_order) is not int or max_order<1 or type(cell_budget) is not int
        or cell_budget<4 or max_order>cell_budget.bit_length() or 4*(2**max_order)>cell_budget):
        raise ValueError('context cell budget exceeded')
    r=_Reader(study)
    todo,census=opportunities(r.axes,r.panels,budget=budget,max_order=max_order)
    outcomes=[]
    for pair,ctx in todo:
        try: outcomes.append(r.question(pair,ctx))
        except (ValueError,Held) as e:
            outcomes.append(dict(focus=pair+ctx,state='HELD_SCOPE',reason=str(e)))
    r.check()
    return tuple(outcomes),census


def adjudicate(study,nomination,*,offer_budget=32,cell_budget=65536,timeout_ms=10000):
    """Existing exact family owner tests the whole retained evidence.

    Generate candidate offers from focus subsets rather than receive a menu.
    The full focus is always included; search is explicitly bounded. No
    solver-selected witness is an observed population or license to acquire.
    """
    from mastra.families import Held, separate_each
    import z3 as z
    if type(offer_budget) is not int or offer_budget<1: raise ValueError('positive offer budget')
    focus=tuple(nomination['focus']); problem=nomination['problem']; context=focus[2:]
    if (not context or len(focus)>12 or type(cell_budget) is not int
        or cell_budget<4*(2**len(context))):
        raise Held('scope too large for bounded inquiry replay')
    # Reconstruct one exact question, not the entire discovery scan.
    r=_Reader(study)
    if r.question(focus[:2],context)!=nomination:
        raise Held('changed or fabricated nomination')
    basis,domains,bounds=r.evidence
    weights=tuple(F((-1)**(len(context)-sum(v))) for v,_,_,_ in problem.strata)
    terms=tuple(problem.linear(d,weights) for d in ('forward','reverse'))
    signs={v:i for i,(v,_,_,_) in enumerate(problem.strata)}
    def decisions(table):
        cells=[0]*len(signs)
        for key,n in table.items():
            if all(key[j] in r.meanings[a].positive for j,a in enumerate(focus[:2])):
                v=tuple(int(x in r.meanings[a].positive) for a,x in zip(context,key[2:]))
                cells[signs[v]]+=n
        values=[]
        for term in terms:
            if term is None: values.append(z.IntVal(0)); continue # fixed undefined, labelled separately
            c,b=term; scale=lcm(b.denominator,*(x.denominator for x in c))
            v=int(b*scale)+sum(int(x*scale)*n for x,n in zip(c,cells))
            values.append(z.If(v>0,3,z.If(v<0,1,2))) # undefined=0, negative=1, zero=2, positive=3
        return tuple(values)
    # Keep a full focus offer even when all cheaper candidates exhaust budget.
    candidates=[]
    for k in range(1,len(focus)):
        for q in combinations(focus,k):
            if not any(set(q)<=set(p) for p in study.panels): candidates.append(q)
    candidates.sort(key=lambda q:(prod(len(domains[a]) for a in q),len(q),q))
    offers=tuple(candidates[:offer_budget-1])+(focus,)
    proof=separate_each(domains,basis,bounds,focus,decisions,offers,cell_budget=cell_budget,timeout_ms=timeout_ms)
    r.check()
    return dict(focus=focus,proof=proof,offers=offers,unsearched=max(0,len(candidates)-offer_budget+1),
                undefined=tuple(t is None for t in terms),grade='FAMILY_SIGN_DECISION_NOT_OBSERVED')
