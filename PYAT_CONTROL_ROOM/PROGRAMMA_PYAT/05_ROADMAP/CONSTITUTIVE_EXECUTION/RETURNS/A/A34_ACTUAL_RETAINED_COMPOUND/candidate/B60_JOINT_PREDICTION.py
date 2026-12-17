"""B60: nested predictive discovery of joint response organization.

Compare respondent-coherent joint laws with a separately selected product of
marginal laws on exactly the same held blocks. No synthetic respondents,
causality, population inference, or new evidence authority.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import prod, comb
from B54_BLOCK_PREDICTION import _candidates

@dataclass(frozen=True)
class Fold:
    block: tuple
    n: int
    joint_selected: tuple
    independent_selected: tuple
    inner: tuple
    joint: F
    independent: F
    baseline: F
    marginal: tuple
    unseen: tuple
    outcomes: tuple


def _table(data,idx,blocks,k):
    by={b:defaultdict(lambda:[0]*k) for b in blocks}
    for b,x,y,n in data: by[b][tuple(x[i] for i in idx)][y]+=n
    return by


def _merge(table,blocks,k):
    out=defaultdict(lambda:[0]*k)
    for b in blocks:
        for x,ns in table[b].items():
            for i,n in enumerate(ns): out[x][i]+=n
    return out


def _score(train,test,outcomes,domains,alpha):
    k=len(outcomes); m=len(domains)
    all_n=tuple(sum(ns[i] for ns in train.values()) for i in range(k))
    def law(ns):
        den=sum(ns)+k*alpha
        return tuple((n+alpha)/den for n in ns)
    def margins(p):
        return tuple({v:sum(q for y,q in zip(outcomes,p) if y[i]==v) for v in d} for i,d in enumerate(domains))
    base=law(all_n); bm=margins(base)
    joint=ind=baseline=F(); n=unseen=0
    ml=[[F(),F(),F()] for _ in domains]
    ol=[[0,F(),F(),F()] for _ in outcomes]
    for x,ns in test.items():
        if x not in train: unseen+=sum(ns)
        p=law(train.get(x,all_n)); pm=margins(p)
        q=tuple(prod(pm[i][y[i]] for i in range(m)) for y in outcomes)
        for j,c in enumerate(ns):
            if not c: continue
            n+=c; y=outcomes[j]
            a=sum((v-int(i==j))**2 for i,v in enumerate(p)); b=sum((v-int(i==j))**2 for i,v in enumerate(q)); z=sum((v-int(i==j))**2 for i,v in enumerate(base))
            joint+=c*a; ind+=c*b; baseline+=c*z
            row=ol[j]; row[0]+=c; row[1]+=c*a; row[2]+=c*b; row[3]+=c*z
            for i,d in enumerate(domains):
                v=sum((pm[i][s]-int(s==y[i]))**2 for s in d)
                w=sum((bm[i][s]-int(s==y[i]))**2 for s in d)
                ml[i][0]+=c*v; ml[i][1]+=c*v; ml[i][2]+=c*w
    return n,joint,ind,baseline,tuple(tuple(x) for x in ml),unseen,tuple(tuple(x) for x in ol)


def assess(rows,axes,targets,predictors,blocks,domains,*,budget,max_order,alpha=F(1),max_cells=65536,max_work=1000000):
    axes=tuple(axes); targets=tuple(targets); predictors=tuple(predictors); blocks=tuple(blocks); roles=targets+predictors+blocks
    if (len(targets)<2 or not blocks or len(set(roles))!=len(roles) or len(set(axes))!=len(axes)
        or not set(roles)<=set(axes) or set(domains)!=set(roles)
        or type(budget) is not int or budget<0 or type(max_order) is not int or not 0<=max_order<=len(predictors)
        or type(alpha) is not F or alpha<=0 or type(max_cells) is not int or max_cells<1 or type(max_work) is not int or max_work<1):
        raise ValueError('invalid joint predictive grammar')
    d={a:tuple(domains[a]) for a in roles}
    if any(not v or len(set(v))!=len(v) for v in d.values()): raise ValueError('invalid exact domains')
    k=prod(len(d[a]) for a in targets)
    if k>max_cells: raise ValueError('joint outcome cell cap')
    nc=1+min(budget,sum(comb(len(predictors),i) for i in range(1,max_order+1)))
    outcomes=tuple(product(*(d[a] for a in targets))); oi={y:i for i,y in enumerate(outcomes)}
    indices={a:axes.index(a) for a in roles}; states={a:set(v) for a,v in d.items()}
    counts=defaultdict(int)
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid count cell')
        if any(row[indices[a]] not in states[a] for a in roles): raise ValueError('unclassified response')
        if n:
            take=lambda aa:tuple(row[indices[a]] for a in aa)
            counts[take(blocks),take(predictors),oi[take(targets)]]+=n
    data=tuple((*key,n) for key,n in counts.items()); strata=tuple(dict.fromkeys(b for b,_,_ in counts))
    if len(strata)<3: raise ValueError('at least three positive blocks')
    work=nc*len(strata)**2*len(data)*k*len(targets)
    if work>max_work: raise ValueError('joint prediction work proxy exceeded')
    candidates,visited,remaining=_candidates(tuple(range(len(predictors))),budget,max_order)
    name=lambda c:tuple(predictors[i] for i in c)
    tables=tuple(_table(data,c,strata,k) for c in candidates); td=tuple(d[a] for a in targets)
    folds=[]
    for held in strata:
        training=tuple(b for b in strata if b!=held); inner=[]
        for t in tables:
            n=0; j=ind=F()
            for v in training:
                s=_score(_merge(t,(b for b in training if b!=v),k),t[v],outcomes,td,alpha)
                n+=s[0]; j+=s[1]; ind+=s[2]
            inner.append((j/n,ind/n))
        winner=lambda c:min(range(len(candidates)),key=lambda i:(inner[i][c],len(candidates[i]),i))
        j,i=winner(0),winner(1)
        a=_score(_merge(tables[j],training,k),tables[j][held],outcomes,td,alpha)
        b=a if i==j else _score(_merge(tables[i],training,k),tables[i][held],outcomes,td,alpha)
        n=a[0]
        if b[0]!=n or a[3]!=b[3] or tuple(x[0] for x in a[6])!=tuple(x[0] for x in b[6]): raise AssertionError('held-frame mismatch')
        folds.append(Fold(held,n,name(candidates[j]),name(candidates[i]),tuple((name(c),*v) for c,v in zip(candidates,inner)),
            a[1]/n,b[2]/n,a[3]/n,tuple((t,x[0]/n,y[1]/n,x[2]/n) for t,x,y in zip(targets,a[4],b[4])),(a[5],b[5]),
            tuple((y,x[0],x[1]/x[0],z[2]/x[0],x[3]/x[0]) if x[0] else (y,0,None,None,None) for y,x,z in zip(outcomes,a[6],b[6]))))
    n=sum(f.n for f in folds)
    return dict(cases=n,folds=tuple(folds),joint=sum(f.n*f.joint for f in folds)/n,
        independent=sum(f.n*f.independent for f in folds)/n,baseline=sum(f.n*f.baseline for f in folds)/n,
        visited_by_order=visited,remaining_by_order=remaining,work_proxy=work,grade='NESTED_JOINT_COUNT_PREDICTION_NOT_EXTERNAL_VALIDATION')


def assess_study(study,panel,targets,predictors,blocks,domains,**options):
    from mastra.inquiry import Study
    from mastra.predict import cells
    from mastra.families import Held
    if type(study) is not Study: raise Held('admitted Study required')
    panel=tuple(panel); study._roles(panel); p=study.panels[panel]; answer=study._read(panel)['answer']
    meanings=tuple(study.meanings[a] for a in panel)
    if answer.ref!=p.receipt.ref: raise Held('changed retained panel')
    result=assess(cells(answer),panel,targets,predictors,blocks,domains,**options)
    if study._read(panel)['answer'].ref!=answer.ref or tuple(study.meanings[a] for a in panel)!=meanings: raise Held('changed predictive grounds')
    return dict(receipt=answer.ref,product_root=p.product_root,components=p.components,meanings=meanings,assessment=result)
