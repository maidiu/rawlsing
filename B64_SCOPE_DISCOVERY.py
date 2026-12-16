"""B64: nested discovery of context roles and conditional graph scopes.

A finite predictive search, not a causal or material-role authority.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, prod
from B60_JOINT_PREDICTION import _table, _merge
from B62_CONTEXTUAL_PARTITIONS import _score
from B63_OVERLAPPING_RIVALS import grammar, Kernel


def scopes(n, order, budget):
    """Interleave context cardinalities and total feature cardinalities."""
    if any(type(v) is not int or v < 0 for v in (n, order, budget)) or order > n or n > 16:
        raise ValueError('invalid role budget')
    def stream(k, c):
        for chosen in combinations(range(n), k):
            for ctx in combinations(chosen, c):
                yield ctx, tuple(i for i in chosen if i not in ctx)
    streams = {(k,c): iter(stream(k,c)) for k in range(1,order+1) for c in range(k+1)}
    visited = dict.fromkeys(streams, 0); result = [((),())]
    while streams and len(result)-1 < budget:
        for key in tuple(streams):
            val = next(streams[key], None)
            if val is None: del streams[key]; continue
            result.append(val); visited[key] += 1
            if len(result)-1 == budget: break
    return tuple(result), tuple(visited.items()), tuple((key,comb(n,key[0])*comb(key[0],key[1])-v) for key,v in visited.items())


def discover(rows, axes, targets, features, blocks, domains, *, order, scope_budget,
             partition_budget, forest_budget, alpha=F(1), cell_cap=65536,
             context_cap=256, work_cap=10000000):
    axes,targets,features,blocks=map(tuple,(axes,targets,features,blocks)); roles=targets+features+blocks
    if (not 2<=len(targets)<=8 or not blocks or len(set(roles))!=len(roles) or len(set(axes))!=len(axes)
        or not set(roles)<=set(axes) or set(domains)!=set(roles) or type(alpha) is not F or alpha<=0
        or any(type(v) is not int or v<1 for v in (cell_cap,context_cap,work_cap))):
        raise ValueError('invalid discovery grammar')
    d={a:tuple(domains[a]) for a in roles}
    if any(not v or len(set(v))!=len(v) for v in d.values()): raise ValueError('invalid domains')
    k=prod(len(d[a]) for a in targets)
    if k>cell_cap: raise ValueError('target cell cap')
    ys=tuple(product(*(d[a] for a in targets))); yi={y:i for i,y in enumerate(ys)}
    ss,sv,sr=scopes(len(features),order,scope_budget)
    ms,pv,pr,fv,fr,rejected=grammar(len(targets),partition_budget,forest_budget)
    ix={a:axes.index(a) for a in roles}; allowed={a:set(v) for a,v in d.items()}; counts=defaultdict(int)
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid count cell')
        if any(row[ix[a]] not in allowed[a] for a in roles): raise ValueError('unclassified response')
        if n:
            take=lambda aa:tuple(row[ix[a]] for a in aa)
            counts[take(blocks),take(features),yi[take(targets)]]+=n
    data=tuple((*q,n) for q,n in counts.items()); strata=tuple(dict.fromkeys(b for b,_,_ in counts))
    if len(strata)<3: raise ValueError('at least three positive blocks')
    cells=lambda inds:prod(len(d[features[i]]) for i in inds)
    kept=[]; held=[]; work=0
    for c,x in ss:
        estimate=len(strata)**2*len(data)*k*len(targets)*len(ms)+len(strata)*cells(c)*len(ms)
        if cells(c)>context_cap: held.append(((c,x),'CONTEXT_CAP')); continue
        if work+estimate>work_cap: held.append(((c,x),'WORK_CAP')); continue
        kept.append((c,x)); work+=estimate
    if not kept or kept[0]!=((),()): raise ValueError('baseline work cap')
    kernel=Kernel(ys,ms,alpha); tables=[_table(data,c+x,strata,k) for c,x in kept]
    cd=[tuple(product(*(d[features[i]] for i in c))) for c,x in kept]
    size=lambda g:prod(len(d[targets[i]]) for i in g)-1
    params=tuple(sum(size(g) for g in m.cliques)-sum(size(g) for g in m.separators) for m in ms)
    name=lambda m:(ms[m].kind,tuple(tuple(targets[i] for i in g) for g in ms[m].cliques),tuple(tuple(targets[i] for i in g) for g in ms[m].separators))
    role=lambda q:tuple(tuple(features[i] for i in j) for j in q)
    folds=[]
    for b in strata:
        train=tuple(v for v in strata if v!=b); inner=[]
        for s,((c,x),table,ctx) in enumerate(zip(kept,tables,cd)):
            acc={v:[0,[F()]*len(ms)] for v in ctx}
            for v in train:
                for z,(n,loss,_,_) in _score(kernel,_merge(table,(u for u in train if u!=v),k),table[v],len(c)).items():
                    a=acc[z]; a[0]+=n; a[1]=[i+j for i,j in zip(a[1],loss)]
            total=sum(n for n,_ in acc.values()); glob=tuple(sum(loss[m] for _,loss in acc.values())/total for m in range(len(ms)))
            g=min(range(len(ms)),key=lambda m:(glob[m],params[m],m))
            choices={z:min(range(len(ms)),key=lambda m:(loss[m],params[m],m)) if n else g for z,(n,loss) in acc.items()}
            adaptive=sum(loss[choices[z]] for z,(_,loss) in acc.items())/total
            inner.append((g,glob,choices,adaptive,acc))
        def key(s,kind):
            c,x=kept[s]; g,glob,choices,ad,_=inner[s]; m=0 if kind=='FULL' else g
            cost=cells(x)*(sum(params[v] for v in choices.values()) if kind=='ADAPTIVE' else cells(c)*params[m])
            return (ad if kind=='ADAPTIVE' else glob[m],len(c)+len(x),cost,s)
        selected={kind:min(range(len(kept)),key=lambda s:key(s,kind)) for kind in ('FULL','GLOBAL','ADAPTIVE')}
        cache={s:_score(kernel,_merge(tables[s],train,k),tables[s][b],len(kept[s][0])) for s in {0,*selected.values()}}
        n=sum(v[0] for v in cache[0].values()); results={}
        for kind,s in selected.items():
            g,_,choices,_,acc=inner[s]; m=0 if kind=='FULL' else g
            actual=[]
            for z,(cnt,loss,unseen,fallback) in cache[s].items():
                chosen=(g if fallback else choices[z]) if kind=='ADAPTIVE' else m
                actual.append((z,cnt,name(chosen),loss[chosen],unseen,fallback,acc[z][0]))
            if sum(v[1] for v in actual)!=n: raise AssertionError('held denominator changed')
            results[kind]=dict(scope=role(kept[s]),loss=sum(v[3] for v in actual)/n,
                graph=name(m),context_graphs=tuple((z,name(v)) for z,v in choices.items()) if kind=='ADAPTIVE' else (),
                held=tuple(actual))
        folds.append(dict(block=b,n=n,selected=results,baseline=sum(v[1][0] for v in cache[0].values())/n,
            inner=tuple((role(q),tuple((name(i),v) for i,v in enumerate(a[1])),a[3],tuple((z,name(a[2][z]),n,tuple(l)) for z,(n,l) in a[4].items())) for q,a in zip(kept,inner))))
    n=sum(f['n'] for f in folds)
    return dict(cases=n,folds=tuple(folds),losses={kind:sum(f['n']*f['selected'][kind]['loss'] for f in folds)/n for kind in selected},
        baseline=sum(f['n']*f['baseline'] for f in folds)/n,scope_visited=sv,scope_unvisited=sr,scope_held=tuple((role(q),r) for q,r in held),
        scopes=tuple(map(role,kept)),partition_visited=pv,partition_remaining=pr,forest_visited=fv,forest_remaining=fr,
        rejected_edge_sets=rejected,work_proxy=work,law_evaluations=kernel.laws,grade='NESTED_ROLE_DISCOVERY_NOT_CAUSAL_AUTHORITY')


def discover_study(study,panel,targets,features,blocks,domains,**options):
    from mastra.inquiry import Study
    from mastra.predict import cells
    from mastra.families import Held
    if type(study) is not Study: raise Held('admitted Study required')
    panel=tuple(panel); study._roles(panel); p=study.panels[panel]; answer=study._read(panel)['answer']; meanings=tuple(study.meanings[a] for a in panel)
    if answer.ref!=p.receipt.ref: raise Held('changed retained panel')
    result=discover(cells(answer),panel,targets,features,blocks,domains,**options)
    if study._read(panel)['answer'].ref!=answer.ref or tuple(study.meanings[a] for a in panel)!=meanings: raise Held('changed discovery evidence')
    return dict(receipt=answer.ref,product_root=p.product_root,components=p.components,meanings=meanings,assessment=result)
