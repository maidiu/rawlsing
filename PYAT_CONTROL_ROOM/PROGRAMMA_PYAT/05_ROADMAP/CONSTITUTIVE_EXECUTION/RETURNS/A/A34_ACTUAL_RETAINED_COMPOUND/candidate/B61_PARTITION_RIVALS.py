"""B61: bounded nested discovery of conditional factorization rivals.

A partition is an explicit predictive hypothesis, not an observed joint or
causal structure. Full and independent models always survive the search.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import comb,prod
from B54_BLOCK_PREDICTION import _candidates
from B60_JOINT_PREDICTION import _table,_merge


def _stirling(n):
    row=[1]
    for _ in range(n): row=[0]+[(row[k] if k<len(row) else 0)*k+row[k-1] for k in range(1,len(row)+1)]
    return tuple(row)


def _partition_stream(n,k):
    def visit(i,groups):
        if i==n:
            if len(groups)==k: yield groups
            return
        if len(groups)+n-i<k: return
        for j in range(len(groups)):
            yield from visit(i+1,groups[:j]+(groups[j]+(i,),)+groups[j+1:])
        if len(groups)<k: yield from visit(i+1,groups+((i,),))
    yield from visit(1,((0,),))


def partitions(n,budget):
    if type(n) is not int or not 2<=n<=8 or type(budget) is not int or budget<0:
        raise ValueError('bounded target partition grammar')
    full=(tuple(range(n)),); independent=tuple((i,) for i in range(n))
    selected=[full,independent]; visited={k:int(k in (1,n)) for k in range(1,n+1)}
    streams={k:iter(_partition_stream(n,k)) for k in range(2,n)}
    while streams and len(selected)-2<budget:
        for k in tuple(streams):
            p=next(streams[k],None)
            if p is None: del streams[k]; continue
            selected.append(p); visited[k]+=1
            if len(selected)-2==budget: break
    counts=_stirling(n)
    return tuple(selected),tuple(visited.items()),tuple((k,counts[k]-v) for k,v in visited.items())


class Kernel:
    """Shared target projections, exact count-weighted Brier, no person rows."""
    def __init__(self,outcomes,models,alpha):
        self.outcomes=outcomes; self.models=models; self.alpha=alpha
        groups=tuple(dict.fromkeys(g for p in models for g in p))
        self.projections={g:tuple(tuple(y[i] for i in g) for y in outcomes) for g in groups}
        self.laws=0; self.projected=0

    def score(self,train,test):
        k=len(self.outcomes); base=tuple(sum(ns[i] for ns in train.values()) for i in range(k))
        loss=[F() for _ in self.models]; n=unseen=0
        for x,obs in test.items():
            count=sum(obs); n+=count
            if x not in train: unseen+=count
            ns=train.get(x,base); den=sum(ns)+k*self.alpha
            joint=tuple((v+self.alpha)/den for v in ns); self.laws+=1
            margins={}
            for g,projection in self.projections.items():
                m=defaultdict(F)
                for key,p in zip(projection,joint): m[key]+=p
                margins[g]=tuple(m[key] for key in projection); self.projected+=1
            for j,p in enumerate(self.models):
                q=tuple(prod(margins[g][i] for g in p) for i in range(k))
                # Equivalent to a sum of per-outcome squared losses, O(k).
                loss[j]+=count*(1+sum(v*v for v in q))-2*sum(c*v for c,v in zip(obs,q))
        return n,tuple(loss),unseen

@dataclass(frozen=True)
class Fold:
    block: tuple
    n: int
    full_model: tuple
    split_model: tuple
    selected: tuple
    inner: tuple
    full_loss: F
    split_loss: F
    baseline_loss: F
    selected_loss: F
    unseen: tuple


def compare(rows,axes,targets,predictors,blocks,domains,*,predictor_budget,max_order,partition_budget,alpha=F(1),cell_cap=65536,work_cap=10000000):
    axes,targets,predictors,blocks=map(tuple,(axes,targets,predictors,blocks)); roles=targets+predictors+blocks
    if (not 2<=len(targets)<=8 or not blocks or len(set(roles))!=len(roles) or len(set(axes))!=len(axes)
        or not set(roles)<=set(axes) or set(domains)!=set(roles)
        or type(predictor_budget) is not int or predictor_budget<0 or type(max_order) is not int or not 0<=max_order<=len(predictors)
        or type(partition_budget) is not int or partition_budget<0 or type(alpha) is not F or alpha<=0
        or type(cell_cap) is not int or cell_cap<1 or type(work_cap) is not int or work_cap<1):
        raise ValueError('invalid partition comparison grammar')
    d={a:tuple(domains[a]) for a in roles}
    if any(not v or len(set(v))!=len(v) for v in d.values()): raise ValueError('invalid exact domains')
    k=prod(len(d[a]) for a in targets)
    if k>cell_cap: raise ValueError('target cell cap')
    outcomes=tuple(product(*(d[a] for a in targets))); oi={y:i for i,y in enumerate(outcomes)}
    ps,pv,pr=partitions(len(targets),partition_budget)
    nc=1+min(predictor_budget,sum(comb(len(predictors),i) for i in range(1,max_order+1)))
    ix={a:axes.index(a) for a in roles}; states={a:set(v) for a,v in d.items()}; counts=defaultdict(int)
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid count cell')
        if any(row[ix[a]] not in states[a] for a in roles): raise ValueError('unclassified response')
        if n:
            take=lambda aa:tuple(row[ix[a]] for a in aa)
            counts[take(blocks),take(predictors),oi[take(targets)]]+=n
    data=tuple((*q,n) for q,n in counts.items()); strata=tuple(dict.fromkeys(b for b,_,_ in counts))
    if len(strata)<3: raise ValueError('at least three positive blocks')
    work=nc*len(strata)**2*len(data)*k*len(targets)*len(ps)
    if work>work_cap: raise ValueError('partition work proxy exceeded')
    cs,cv,cr=_candidates(tuple(range(len(predictors))),predictor_budget,max_order)
    tables=tuple(_table(data,c,strata,k) for c in cs); kernel=Kernel(outcomes,ps,alpha)
    def name(c,p): return tuple(predictors[i] for i in cs[c]),tuple(tuple(targets[i] for i in g) for g in ps[p])
    folds=[]
    for held in strata:
        training=tuple(b for b in strata if b!=held); inner=[]
        for t in tables:
            losses=[F()]*len(ps); n=0
            for v in training:
                a,b,_=kernel.score(_merge(t,(q for q in training if q!=v),k),t[v]); n+=a
                losses=[x+y for x,y in zip(losses,b)]
            inner.append(tuple(x/n for x in losses))
        models=tuple(product(range(len(cs)),range(len(ps))))
        # Prefer fewer predictors and more factor blocks only for exact ties.
        def key(cp):
            c,p=cp; return inner[c][p],len(cs[c]),-len(ps[p]),c,p
        full=min((q for q in models if q[1]==0),key=key)
        split=min((q for q in models if q[1]!=0),key=key); selected=min((full,split),key=key)
        cache={}
        for c in {0,full[0],split[0]}:
            cache[c]=kernel.score(_merge(tables[c],training,k),tables[c][held])
        n=cache[0][0]
        if any(v[0]!=n for v in cache.values()): raise AssertionError('held denominator changed')
        def loss(cp): return cache[cp[0]][1][cp[1]]/n
        folds.append(Fold(held,n,name(*full),name(*split),name(*selected),tuple((name(c,p),inner[c][p]) for c,p in models),
            loss(full),loss(split),loss((0,0)),loss(selected),(cache[full[0]][2],cache[split[0]][2])))
    n=sum(f.n for f in folds)
    return dict(cases=n,folds=tuple(folds),full=sum(f.n*f.full_loss for f in folds)/n,split=sum(f.n*f.split_loss for f in folds)/n,
        baseline=sum(f.n*f.baseline_loss for f in folds)/n,selected=sum(f.n*f.selected_loss for f in folds)/n,
        partitions=tuple(name(0,p)[1] for p in range(len(ps))),partition_visited=pv,partition_remaining=pr,
        predictor_visited=cv,predictor_remaining=cr,work_proxy=work,law_evaluations=kernel.laws,
        group_projections=kernel.projected,grade='NESTED_PARTITION_RIVALS_NOT_CAUSAL_STRUCTURE')


def compare_study(study,panel,targets,predictors,blocks,domains,**options):
    from mastra.inquiry import Study
    from mastra.predict import cells
    from mastra.families import Held
    if type(study) is not Study: raise Held('admitted Study required')
    panel=tuple(panel); study._roles(panel); p=study.panels[panel]; answer=study._read(panel)['answer']
    meanings=tuple(study.meanings[a] for a in panel)
    if answer.ref!=p.receipt.ref: raise Held('changed retained panel')
    result=compare(cells(answer),panel,targets,predictors,blocks,domains,**options)
    if study._read(panel)['answer'].ref!=answer.ref or tuple(study.meanings[a] for a in panel)!=meanings: raise Held('changed partition evidence')
    return dict(receipt=answer.ref,product_root=p.product_root,components=p.components,meanings=meanings,assessment=result)
