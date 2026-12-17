"""B62: discover context-dependent factorization hypotheses, then falsify them.

Reuse B61's bounded partition grammar and shared scoring kernel. Contextual
partitions are predictive rivals, not independently issued causal structures.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import prod,comb
from B54_BLOCK_PREDICTION import _candidates
from B60_JOINT_PREDICTION import _table,_merge
from B61_PARTITION_RIVALS import partitions,Kernel

@dataclass(frozen=True)
class Fold:
    block: tuple
    n: int
    global_model: tuple
    contextual_model: tuple
    full_predictors: tuple
    inner: tuple
    global_loss: F
    contextual_loss: F
    full_loss: F
    contexts: tuple
    unseen: tuple


def _split(table,n_context,k):
    by=defaultdict(dict); pooled=defaultdict(lambda:[0]*k)
    for key,counts in table.items():
        c,x=key[:n_context],key[n_context:]; by[c][x]=counts
        for i,n in enumerate(counts): pooled[x][i]+=n
    return by,pooled


def _score(kernel,train,test,n_context):
    k=len(kernel.outcomes); tr,all_train=_split(train,n_context,k); te,_=_split(test,n_context,k)
    result={}
    for c,t in te.items():
        fallback=c not in tr
        n,loss,unseen=kernel.score(all_train if fallback else tr[c],t)
        result[c]=(n,loss,unseen,n if fallback else 0)
    return result


def compare(rows,axes,targets,contexts,predictors,blocks,domains,*,predictor_budget,max_order,partition_budget,
            alpha=F(1),cell_cap=65536,context_cap=256,work_cap=10000000):
    axes,targets,contexts,predictors,blocks=map(tuple,(axes,targets,contexts,predictors,blocks))
    roles=targets+contexts+predictors+blocks
    if (not 2<=len(targets)<=8 or not contexts or not blocks or len(set(roles))!=len(roles)
        or len(set(axes))!=len(axes) or not set(roles)<=set(axes) or set(domains)!=set(roles)
        or type(predictor_budget) is not int or predictor_budget<0 or type(max_order) is not int or not 0<=max_order<=len(predictors)
        or type(partition_budget) is not int or partition_budget<0 or type(alpha) is not F or alpha<=0
        or any(type(v) is not int or v<1 for v in (cell_cap,context_cap,work_cap))):
        raise ValueError('invalid contextual model grammar')
    d={a:tuple(domains[a]) for a in roles}
    if any(not v or len(set(v))!=len(v) for v in d.values()): raise ValueError('invalid exact domains')
    k=prod(len(d[a]) for a in targets); cnum=prod(len(d[a]) for a in contexts)
    if k>cell_cap or cnum>context_cap: raise ValueError('target or context cap')
    outcomes=tuple(product(*(d[a] for a in targets))); oi={y:i for i,y in enumerate(outcomes)}
    ctx=tuple(product(*(d[a] for a in contexts))); ps,pv,pr=partitions(len(targets),partition_budget)
    ix={a:axes.index(a) for a in roles}; allowed={a:set(v) for a,v in d.items()}; counts=defaultdict(int)
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid count cell')
        if any(row[ix[a]] not in allowed[a] for a in roles): raise ValueError('unclassified response')
        if n:
            take=lambda aa:tuple(row[ix[a]] for a in aa)
            counts[take(blocks),take(contexts+predictors),oi[take(targets)]]+=n
    data=tuple((*q,n) for q,n in counts.items()); strata=tuple(dict.fromkeys(b for b,_,_ in counts))
    if len(strata)<3: raise ValueError('at least three positive blocks')
    nc=1+min(predictor_budget,sum(comb(len(predictors),i) for i in range(1,max_order+1)))
    work=nc*len(strata)**2*len(data)*k*len(targets)*len(ps)+nc*len(strata)*cnum*len(ps)
    if work>work_cap: raise ValueError('contextual work proxy exceeded')
    cs,cv,cr=_candidates(tuple(range(len(predictors))),predictor_budget,max_order)
    tables=tuple(_table(data,tuple(range(len(contexts)))+tuple(len(contexts)+i for i in c),strata,k) for c in cs)
    kernel=Kernel(outcomes,ps,alpha); names=tuple(tuple(tuple(targets[i] for i in g) for g in p) for p in ps)
    pn=lambda c:tuple(predictors[i] for i in cs[c])
    def tie(p): return -len(ps[p]),p
    folds=[]
    for held in strata:
        training=tuple(b for b in strata if b!=held); inner=[]
        for table in tables:
            accum={c:[0,[F()]*len(ps)] for c in ctx}
            for v in training:
                scored=_score(kernel,_merge(table,(b for b in training if b!=v),k),table[v],len(contexts))
                for c,(n,loss,_,_) in scored.items():
                    a=accum[c]; a[0]+=n; a[1]=[x+y for x,y in zip(a[1],loss)]
            total=sum(n for n,_ in accum.values())
            glob=tuple(sum(loss[p] for _,loss in accum.values())/total for p in range(len(ps)))
            g=min(range(len(ps)),key=lambda p:(glob[p],*tie(p)))
            choices={c:min(range(len(ps)),key=lambda p:(loss[p],*tie(p))) if n else g for c,(n,loss) in accum.items()}
            adaptive=sum(loss[choices[c]] for c,(_,loss) in accum.items())/total
            inner.append((g,glob,choices,adaptive,accum))
        gidx=min(range(len(cs)),key=lambda i:(inner[i][1][inner[i][0]],len(cs[i]),i))
        aidx=min(range(len(cs)),key=lambda i:(inner[i][3],len(cs[i]),i))
        fidx=min(range(len(cs)),key=lambda i:(inner[i][1][0],len(cs[i]),i))
        gp=inner[gidx][0]; choices=inner[aidx][2]
        cache={i:_score(kernel,_merge(tables[i],training,k),tables[i][held],len(contexts)) for i in {gidx,aidx,fidx}}
        n=sum(v[0] for v in cache[gidx].values()); gs=ads=fs=F(); contexts_out=[]; unseen=[0,0,0,0,0,0]
        for c in ctx:
            g=cache[gidx].get(c); a=cache[aidx].get(c); f=cache[fidx].get(c)
            if g is None:
                if a is not None or f is not None: raise AssertionError('held context changed')
                contexts_out.append((c,0,names[choices[c]],None,None,None,inner[aidx][4][c][0])); continue
            if a is None or f is None or not g[0]==a[0]==f[0]: raise AssertionError('held context changed')
            g_loss=g[1][gp]; a_loss=a[1][choices[c]]; f_loss=f[1][0]
            gs+=g_loss; ads+=a_loss; fs+=f_loss
            unseen=[u+v for u,v in zip(unseen,(g[2],a[2],f[2],g[3],a[3],f[3]))]
            contexts_out.append((c,g[0],names[choices[c]],g_loss/g[0],a_loss/a[0],f_loss/f[0],inner[aidx][4][c][0]))
        summary=tuple((pn(i),tuple((names[p],x) for p,x in enumerate(v[1])),
            tuple((c,names[v[2][c]],cnt,tuple(loss)) for c,(cnt,loss) in v[4].items()),v[3]) for i,v in enumerate(inner))
        folds.append(Fold(held,n,(pn(gidx),names[gp]),(pn(aidx),tuple((c,names[p]) for c,p in choices.items())),pn(fidx),summary,
            gs/n,ads/n,fs/n,tuple(contexts_out),tuple(unseen)))
    n=sum(f.n for f in folds)
    return dict(cases=n,folds=tuple(folds),global_loss=sum(f.n*f.global_loss for f in folds)/n,
        contextual_loss=sum(f.n*f.contextual_loss for f in folds)/n,full_loss=sum(f.n*f.full_loss for f in folds)/n,
        partitions=names,partition_visited=pv,partition_remaining=pr,predictor_visited=cv,predictor_remaining=cr,
        work_proxy=work,law_evaluations=kernel.laws,grade='NESTED_CONTEXTUAL_PARTITIONS_NOT_CAUSAL_STRUCTURE')


def compare_study(study,panel,targets,contexts,predictors,blocks,domains,**options):
    from mastra.inquiry import Study
    from mastra.predict import cells
    from mastra.families import Held
    if type(study) is not Study: raise Held('admitted Study required')
    panel=tuple(panel); study._roles(panel); p=study.panels[panel]; answer=study._read(panel)['answer']
    meanings=tuple(study.meanings[a] for a in panel)
    if answer.ref!=p.receipt.ref: raise Held('changed retained panel')
    result=compare(cells(answer),panel,targets,contexts,predictors,blocks,domains,**options)
    if study._read(panel)['answer'].ref!=answer.ref or tuple(study.meanings[a] for a in panel)!=meanings: raise Held('changed contextual evidence')
    return dict(receipt=answer.ref,product_root=p.product_root,components=p.components,meanings=meanings,assessment=result)
