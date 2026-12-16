"""B65: originate conditional event hypotheses from held-out rival failures.

Exploratory hypotheses, not population inference, causation or new authority.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations,product
from math import prod
from B64_SCOPE_DISCOVERY import discover
from B63_OVERLAPPING_RIVALS import Kernel, Model


def search(rows,axes,targets,features,blocks,domains,*,event_order,event_budget,
           nominations,min_support=1,minority=F(1,4),alpha=F(1),event_work_cap=10000000,**options):
    axes,targets,features,blocks=map(tuple,(axes,targets,features,blocks)); rows=tuple(rows)
    if (type(event_order) is not int or not 2<=event_order<=len(targets)
        or any(type(v) is not int or v<0 for v in (event_budget,nominations,min_support))
        or type(minority) is not F or not 0<minority<=F(1,2)
        or type(event_work_cap) is not int or event_work_cap<1):
        raise ValueError('invalid event search grammar')
    ds={a:tuple(v) for a,v in domains.items()}
    assessment=discover(rows,axes,targets,features,blocks,ds,alpha=alpha,**options)
    ys=tuple(product(*(ds[a] for a in targets))); yi={y:i for i,y in enumerate(ys)}
    ix={a:axes.index(a) for a in targets+features+blocks}; data=defaultdict(int)
    for row,n in rows:
        if n:
            take=lambda aa:tuple(row[ix[a]] for a in aa)
            data[take(blocks),take(features),yi[take(targets)]]+=n
    events=[]; total_events=sum(prod(len(ds[targets[i]]) for i in sub) for j in range(2,event_order+1) for sub in combinations(range(len(targets)),j))
    estimate=min(total_events,event_budget)*len(ys)*max(1,len(data))*len(assessment['folds'])
    if estimate>event_work_cap: raise ValueError('event work cap')
    for j in range(2,event_order+1):
        for sub in combinations(range(len(targets)),j):
            for values in product(*(ds[targets[i]] for i in sub)):
                if len(events)>=event_budget: break
                events.append((tuple((targets[i],v) for i,v in zip(sub,values)),tuple(i for i,y in enumerate(ys) if all(y[q]==v for q,v in zip(sub,values)))))
            if len(events)>=event_budget: break
        if len(events)>=event_budget: break
    out=[]; aggregates=defaultdict(lambda:[0,0,F(),F(),F(),F(),0,0])
    for fold in assessment['folds']:
        b=fold['block']
        # Best proper predictive rival by training-only inner loss, with fixed ties.
        rivals=[(loss,len(c)+len(x),c+x,graph,c,x) for (c,x),scores,_,_ in fold['inner'] for graph,loss in scores if graph[0]!='FULL']
        if not rivals: raise ValueError('no proper rival in grammar')
        _,_,_,graph,c,x=min(rivals,key=lambda r:(r[0],r[1],sum(len(g) for g in r[3][1])))
        def gidx(groups): return tuple(tuple(targets.index(a) for a in g) for g in groups)
        model=Model(graph[0],gidx(graph[1]),gidx(graph[2])); full=Model('FULL',(tuple(range(len(targets))),))
        kernel=Kernel(ys,(full,model),alpha); fi=tuple(features.index(a) for a in c+x)
        train=defaultdict(lambda:[0]*len(ys)); test=defaultdict(lambda:[0]*len(ys))
        for (block,feat,y),n in data.items():
            (test if block==b else train)[tuple(feat[i] for i in fi)][y]+=n
        candidates=[]; support_held=0; nonminority=0
        for z,ns in train.items():
            N=sum(ns); p,q=kernel.distributions(ns)
            for event,inds in events:
                obs=sum(ns[i] for i in inds); expected=sum(q[i] for i in inds); residual=F(obs,N)-expected
                if max(obs,N*expected)<min_support: support_held+=1; continue
                if min(F(obs,N),expected)>minority: nonminority+=1; continue
                if residual:
                    candidates.append((abs(residual),z,event,inds,obs,N,expected,sum(p[i] for i in inds),residual))
        # Stable enumeration tie; no ordering dependency on response values.
        ranked=sorted(candidates,key=lambda v:v[0],reverse=True); chosen=[]
        for _,z,event,inds,obs,N,q,p,resid in ranked[:nominations]:
            ns=test.get(z); n=sum(ns) if ns is not None else 0
            if not n:
                chosen.append(dict(condition=tuple(zip(c+x,z)),event=event,training=(obs,N,q,p,resid),held=None,status='NO_HELD_SUPPORT')); continue
            y=sum(ns[i] for i in inds); delta=F(y,n)-q
            loss=lambda r:y*(1-r)**2+(n-y)*r*r
            status='REPLICATED_DIRECTION' if delta*resid>0 else 'REVERSED_DIRECTION' if delta*resid<0 else 'NO_RESIDUAL'
            h=(y,n,q,p,delta,loss(q),loss(p)); condition=tuple(zip(c+x,z))
            chosen.append(dict(condition=condition,event=event,training=(obs,N,q,p,resid),held=h,status=status))
            a=aggregates[condition,event]; a[0]+=y; a[1]+=n; a[2]+=n*q; a[3]+=n*p; a[4]+=loss(q); a[5]+=loss(p); a[6]+=1; a[7]+=int(status=='REPLICATED_DIRECTION')
        out.append(dict(block=b,rival=graph,scope=(c,x),n=fold['n'],nominees=tuple(chosen),
                        examined=len(train)*len(events),nonminority=nonminority,support_held=support_held,eligible=len(ranked),not_nominated=max(0,len(ranked)-nominations)))
    return dict(cases=assessment['cases'],folds=tuple(out),event_visited=len(events),event_unvisited=total_events-len(events),
                repeated=tuple((condition,event,tuple(v)) for (condition,event),v in aggregates.items()),
                event_work_proxy=estimate,role_census=(assessment['scope_visited'],assessment['scope_unvisited'],assessment['scope_held']),
                grade='TRAINING_ORIGINATED_EVENT_HELD_FALSIFICATION_NOT_INFERENCE')
