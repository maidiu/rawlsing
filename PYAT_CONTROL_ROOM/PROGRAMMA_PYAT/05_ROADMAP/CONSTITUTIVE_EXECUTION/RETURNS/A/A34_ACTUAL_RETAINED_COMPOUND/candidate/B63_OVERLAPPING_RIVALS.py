"""B63: overlapping forest rivals over existing joint-response counts.

A normalized conditional factorization is a predictive hypothesis, never a
causal mediation claim or a substitute for a measured joint.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations,product
from math import comb,prod
from B54_BLOCK_PREDICTION import _candidates
from B60_JOINT_PREDICTION import _table,_merge
from B61_PARTITION_RIVALS import partitions

@dataclass(frozen=True)
class Model:
    kind: str
    cliques: tuple
    separators: tuple=()


def _forest(n,edges):
    parent=list(range(n)); degree=[0]*n
    def root(i):
        while parent[i]!=i: i=parent[i]
        return i
    for i,j in edges:
        a,b=root(i),root(j)
        if a==b: return None,'CYCLE'
        parent[a]=b; degree[i]+=1; degree[j]+=1
    if max(degree,default=0)<2: return None,'DISJOINT_ALREADY_PARTITION'
    return Model('FOREST',tuple(edges)+tuple((i,) for i,d in enumerate(degree) if d==0),
                 tuple((i,) for i,d in enumerate(degree) for _ in range(max(0,d-1)))),None


def grammar(n,partition_budget,forest_budget):
    if type(forest_budget) is not int or forest_budget<0: raise ValueError('bounded forest budget')
    ps,pv,pr=partitions(n,partition_budget)
    models=[Model('FULL' if i==0 else 'PARTITION',p) for i,p in enumerate(ps)]
    edges=tuple(combinations(range(n),2)); streams={k:iter(combinations(edges,k)) for k in range(2,n)}
    visited={k:0 for k in streams}; rejected=[]; used=0
    while streams and used<forest_budget:
        for k in tuple(streams):
            es=next(streams[k],None)
            if es is None: del streams[k]; continue
            used+=1; visited[k]+=1; m,reason=_forest(n,es)
            if m is None: rejected.append((es,reason))
            else: models.append(m)
            if used==forest_budget: break
    return tuple(models),pv,pr,tuple(visited.items()),tuple((k,comb(len(edges),k)-v) for k,v in visited.items()),tuple(rejected)


class Kernel:
    def __init__(self,outcomes,models,alpha):
        self.outcomes=outcomes; self.models=models; self.alpha=alpha
        groups=tuple(dict.fromkeys(g for m in models for g in (*m.cliques,*m.separators)))
        self.projections={g:tuple(tuple(y[i] for i in g) for y in outcomes) for g in groups}
        self.laws=0; self.projections_done=0

    def distributions(self,ns):
        k=len(self.outcomes); den=sum(ns)+k*self.alpha
        p=tuple((n+self.alpha)/den for n in ns); margins={}; self.laws+=1
        for g,projection in self.projections.items():
            m=defaultdict(F)
            for key,v in zip(projection,p): m[key]+=v
            margins[g]=tuple(m[key] for key in projection); self.projections_done+=1
        laws=[]
        for m in self.models:
            q=tuple(prod(margins[g][i] for g in m.cliques)/prod(margins[g][i] for g in m.separators) for i in range(k))
            if sum(q)!=1 or any(v<=0 for v in q): raise ValueError('invalid conditional factorization')
            laws.append(q)
        return tuple(laws)

    def score(self,train,test):
        k=len(self.outcomes); base=tuple(sum(ns[i] for ns in train.values()) for i in range(k))
        loss=[F() for _ in self.models]; n=unseen=0
        for x,obs in test.items():
            count=sum(obs); n+=count
            if x not in train: unseen+=count
            for j,q in enumerate(self.distributions(train.get(x,base))):
                loss[j]+=count*(1+sum(v*v for v in q))-2*sum(c*v for c,v in zip(obs,q))
        return n,tuple(loss),unseen

@dataclass(frozen=True)
class Fold:
    block: tuple
    n: int
    selections: tuple
    losses: tuple
    inner: tuple
    unseen: tuple


def compare(rows,axes,targets,predictors,blocks,domains,*,predictor_budget,max_order,partition_budget,forest_budget,
            alpha=F(1),cell_cap=65536,work_cap=10000000):
    axes,targets,predictors,blocks=map(tuple,(axes,targets,predictors,blocks)); roles=targets+predictors+blocks
    if (not 2<=len(targets)<=8 or not blocks or len(set(roles))!=len(roles) or len(set(axes))!=len(axes)
        or not set(roles)<=set(axes) or set(domains)!=set(roles)
        or type(predictor_budget) is not int or predictor_budget<0 or type(max_order) is not int or not 0<=max_order<=len(predictors)
        or type(alpha) is not F or alpha<=0 or any(type(v) is not int or v<1 for v in (cell_cap,work_cap))):
        raise ValueError('invalid overlapping rival grammar')
    d={a:tuple(domains[a]) for a in roles}
    if any(not v or len(set(v))!=len(v) for v in d.values()): raise ValueError('invalid exact domains')
    k=prod(len(d[a]) for a in targets)
    if k>cell_cap: raise ValueError('target cell cap')
    outcomes=tuple(product(*(d[a] for a in targets))); oi={y:i for i,y in enumerate(outcomes)}
    ms,pv,pr,fv,fr,rejected=grammar(len(targets),partition_budget,forest_budget)
    ix={a:axes.index(a) for a in roles}; allowed={a:set(v) for a,v in d.items()}; counts=defaultdict(int)
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid count cell')
        if any(row[ix[a]] not in allowed[a] for a in roles): raise ValueError('unclassified response')
        if n:
            take=lambda aa:tuple(row[ix[a]] for a in aa)
            counts[take(blocks),take(predictors),oi[take(targets)]]+=n
    data=tuple((*q,n) for q,n in counts.items()); strata=tuple(dict.fromkeys(b for b,_,_ in counts))
    if len(strata)<3: raise ValueError('at least three positive blocks')
    nc=1+min(predictor_budget,sum(comb(len(predictors),i) for i in range(1,max_order+1)))
    work=nc*len(strata)**2*len(data)*k*len(targets)*len(ms)
    if work>work_cap: raise ValueError('overlapping work proxy exceeded')
    cs,cv,cr=_candidates(tuple(range(len(predictors))),predictor_budget,max_order)
    tables=tuple(_table(data,c,strata,k) for c in cs); kernel=Kernel(outcomes,ms,alpha)
    def name(c,m):
        q=ms[m]; return tuple(predictors[i] for i in cs[c]),q.kind,tuple(tuple(targets[i] for i in g) for g in q.cliques),tuple(tuple(targets[i] for i in g) for g in q.separators)
    size=lambda g:prod(len(d[targets[i]]) for i in g)-1
    parameters=tuple(sum(size(g) for g in m.cliques)-sum(size(g) for g in m.separators) for m in ms)
    classes=('FULL','PARTITION','FOREST','ANY'); grid=tuple(product(range(len(cs)),range(len(ms))))
    folds=[]
    for held in strata:
        training=tuple(b for b in strata if b!=held); inner=[]
        for t in tables:
            n=0; loss=[F()]*len(ms)
            for v in training:
                a,b,_=kernel.score(_merge(t,(q for q in training if q!=v),k),t[v]); n+=a; loss=[x+y for x,y in zip(loss,b)]
            inner.append(tuple(x/n for x in loss))
        def key(cp):
            c,m=cp; return inner[c][m],len(cs[c]),parameters[m],c,m
        choices={cl:min((q for q in grid if cl=='ANY' or ms[q[1]].kind==cl),key=key,default=None) for cl in classes}
        cache={c:kernel.score(_merge(tables[c],training,k),tables[c][held]) for c in {0,*(q[0] for q in choices.values() if q is not None)}}
        n=cache[0][0]
        if any(v[0]!=n for v in cache.values()): raise AssertionError('held denominator changed')
        folds.append(Fold(held,n,tuple((cl,None if q is None else name(*q)) for cl,q in choices.items()),
            tuple((cl,None if q is None else cache[q[0]][1][q[1]]/n) for cl,q in choices.items())+(('BASELINE',cache[0][1][0]/n),),
            tuple((name(c,m),inner[c][m]) for c,m in grid),tuple((cl,None if q is None else cache[q[0]][2]) for cl,q in choices.items())))
    n=sum(f.n for f in folds)
    overall=tuple((cl,None if any(dict(f.losses)[cl] is None for f in folds) else sum(f.n*dict(f.losses)[cl] for f in folds)/n) for cl in (*classes,'BASELINE'))
    return dict(cases=n,folds=tuple(folds),losses=overall,partition_visited=pv,partition_remaining=pr,
        forest_edge_sets_visited=fv,forest_edge_sets_unvisited=fr,rejected_edge_sets=rejected,
        models=tuple(name(0,i)[1:] for i in range(len(ms))),predictor_visited=cv,predictor_remaining=cr,
        law_evaluations=kernel.laws,group_projections=kernel.projections_done,work_proxy=work,
        grade='NESTED_OVERLAPPING_PREDICTIVE_RIVALS_NOT_CAUSAL_MEDIATION')


def compare_study(study,panel,targets,predictors,blocks,domains,**options):
    from mastra.inquiry import Study
    from mastra.predict import cells
    from mastra.families import Held
    if type(study) is not Study: raise Held('admitted Study required')
    panel=tuple(panel); study._roles(panel); p=study.panels[panel]; answer=study._read(panel)['answer']; meanings=tuple(study.meanings[a] for a in panel)
    if answer.ref!=p.receipt.ref: raise Held('changed retained panel')
    result=compare(cells(answer),panel,targets,predictors,blocks,domains,**options)
    if study._read(panel)['answer'].ref!=answer.ref or tuple(study.meanings[a] for a in panel)!=meanings: raise Held('changed rival evidence')
    return dict(receipt=answer.ref,product_root=p.product_root,components=p.components,meanings=meanings,assessment=result)
