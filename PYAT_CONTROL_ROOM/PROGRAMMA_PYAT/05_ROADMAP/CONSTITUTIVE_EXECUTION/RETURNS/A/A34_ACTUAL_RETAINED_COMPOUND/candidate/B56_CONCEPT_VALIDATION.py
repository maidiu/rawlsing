"""B56: frozen conceptual refinement, followed by held-block falsification.

B55 supplies the empirical refinement. This module never fits on the test
outcomes. Count frames are not automatically independent populations.
"""
from dataclasses import dataclass
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import prod
from B55_CONCEPT_FRACTURES import fracture, Revision


@dataclass(frozen=True)
class Frozen:
    revision: Revision
    roles: tuple
    domains: tuple
    alpha: F
    # Raw, context-specific integer profiles are retained in revision.


@dataclass(frozen=True)
class Score:
    n: int
    coarse: F
    refined: F
    by_state: tuple
    fallback: tuple
    grade: str = 'FROZEN_MODEL_HELD_COUNTS_NOT_INDEPENDENT_SOURCE_AUTHORITY'


def fit(rows, axes, concept, targets, contexts, domains, groups, *, alpha=F(1), **limits):
    targets, contexts = tuple(targets), tuple(contexts)
    if type(alpha) is not F or alpha<=0:
        raise ValueError('positive exact prior required')
    roles=(concept,*targets,*contexts)
    d={a:tuple(domains[a]) for a in roles}
    if set(d)!=set(domains): raise ValueError('unexpected fit domain')
    rev=fracture(rows,axes,concept,targets,contexts,d,groups,**limits)
    return Frozen(rev,roles,tuple(d.items()),alpha)


def evaluate(model, rows, axes):
    if type(model) is not Frozen: raise ValueError('frozen concept required')
    rev=model.revision; domains=dict(model.domains); axes=tuple(axes)
    if len(set(axes))!=len(axes) or not set(model.roles)<=set(axes):
        raise ValueError('changed scoring roles')
    idx=tuple(axes.index(a) for a in model.roles); k=len(rev.targets)
    outcomes=tuple(product(*(domains[a] for a in rev.targets)))
    oi={y:i for i,y in enumerate(outcomes)}; size=len(outcomes)
    states={a:set(v) for a,v in model.domains}
    raw={(s,c):tuple(n for _,n in p) for s,c,p in rev.profiles}
    def pool(group, c):
        return tuple(sum(raw[s,c][i] for s in group) for i in range(size))
    groups=(rev.original,rev.proposed)
    mapping=tuple({s:g for g in gs for s in g} for gs in groups)
    cvals=tuple(product(*(domains[a] for a in rev.contexts)))
    coarse_cache={}; fine_cache={}; all_states=domains[rev.concept]
    def prob(count):
        den=sum(count)+size*model.alpha
        return tuple((n+model.alpha)/den for n in count)
    def model_law(s,c):
        key=(s,c)
        if key not in coarse_cache:
            g,h=(m[s] for m in mapping)
            coarse=pool(g,c); fine=pool(h,c)
            ckind='CONTEXT_GROUP'
            if not sum(coarse):
                coarse=pool(all_states,c); ckind='CONTEXT_ALL'
            if not sum(coarse):
                coarse=tuple(sum(pool(all_states,x)[i] for x in cvals) for i in range(size))
                ckind='FRAME_ALL'
            fkind='CONTEXT_REFINED'
            if not sum(fine): fine=coarse; fkind='COARSE_FALLBACK'
            coarse_cache[key]=(prob(coarse),ckind); fine_cache[key]=(prob(fine),fkind)
        return coarse_cache[key],fine_cache[key]
    totals=defaultdict(lambda:[0,F(),F()]); fall=defaultdict(int)
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid held count')
        vals=tuple(row[i] for i in idx)
        if any(v not in states[a] for a,v in zip(model.roles,vals)): raise ValueError('unclassified held response')
        if not n: continue
        s,y,c=vals[0],vals[1:k+1],vals[k+1:]; j=oi[y]
        (p,pc),(q,qc)=model_law(s,c)
        a=sum((v-int(i==j))**2 for i,v in enumerate(p))
        b=sum((v-int(i==j))**2 for i,v in enumerate(q))
        t=totals[s]; t[0]+=n; t[1]+=n*a; t[2]+=n*b
        fall[pc,qc]+=n
    n=sum(v[0] for v in totals.values())
    if not n: raise ValueError('empty held frame')
    by=tuple((s,t[0],t[1]/t[0],t[2]/t[0]) if (t:=totals.get(s)) else (s,0,None,None) for s in all_states)
    return Score(n,sum(t[1] for t in totals.values())/n,sum(t[2] for t in totals.values())/n,by,tuple(fall.items()))


def crossfit(rows,axes,concept,targets,contexts,blocks,domains,groups,*,max_work=1000000,**options):
    """Fixed block grammar; fit/refine afresh on all other blocks.

    The returned fold-specific proposals are not one settled ontology.
    """
    axes=tuple(axes); targets=tuple(targets); contexts=tuple(contexts); blocks=tuple(blocks)
    roles=(concept,*targets,*contexts,*blocks)
    if not blocks or len(set(roles))!=len(roles) or len(set(axes))!=len(axes) or not set(roles)<=set(axes):
        raise ValueError('invalid block roles')
    bi=tuple(axes.index(a) for a in blocks); by=defaultdict(list)
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid count cell')
        if n: by[tuple(row[i] for i in bi)].append((tuple(row),n))
    if len(by)<2: raise ValueError('at least two positive blocks required')
    if type(max_work) is not int or max_work<1 or len(by)*(sum(map(len,by.values()))+prod(len(v) for v in domains.values()))>max_work:
        raise ValueError('crossfit work proxy exceeded')
    out=[]
    for b,held in by.items():
        train=(r for c,rs in by.items() if c!=b for r in rs)
        f=fit(train,axes,concept,targets,contexts,domains,groups,**options)
        out.append((b,f,evaluate(f,held,axes)))
    n=sum(s.n for _,_,s in out)
    return dict(folds=tuple(out),cases=n,coarse=sum(s.n*s.coarse for _,_,s in out)/n,
        refined=sum(s.n*s.refined for _,_,s in out)/n,grade='WITHIN_FRAME_BLOCKED_FALSIFICATION')


def crossfit_study(study,panel,concept,targets,contexts,blocks,domains,groups,**options):
    from mastra.inquiry import Study
    from mastra.predict import cells
    from mastra.families import Held
    if type(study) is not Study: raise Held('admitted Study required')
    panel=tuple(panel); study._roles(panel)
    p=study.panels[panel]; answer=study._read(panel)['answer']
    meanings=tuple(study.meanings[a] for a in panel)
    if answer.ref!=p.receipt.ref: raise Held('changed retained panel')
    result=crossfit(cells(answer),panel,concept,targets,contexts,blocks,domains,groups,**options)
    if study._read(panel)['answer'].ref!=answer.ref or tuple(study.meanings[a] for a in panel)!=meanings:
        raise Held('changed conceptual evidence')
    return dict(receipt=answer.ref,product_root=p.product_root,components=p.components,meanings=meanings,assessment=result)
