"""CEI-B54: nested held-context predictive discovery on retained count cells.

No reconstructed people, no new issuer and no independent-source or causal
claim. The grammar and block identities must be fixed before assessment.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from math import comb


@dataclass(frozen=True)
class Fold:
    block: tuple
    selected: tuple
    inner_losses: tuple
    test_n: int
    selected_loss: F
    baseline_loss: F
    unseen_n: int
    outcomes: tuple  # state, count, selected mean loss, baseline mean loss


@dataclass(frozen=True)
class Assessment:
    target: str
    blocks: tuple
    cases: int
    folds: tuple
    selected_loss: F
    baseline_loss: F
    visited_by_order: tuple
    remaining_by_order: tuple
    work_bound: int
    grade: str = 'NESTED_WITHIN_RETAINED_FRAME_NOT_EXTERNAL_VALIDATION'


def _candidates(predictors, budget, max_order):
    streams={k:iter(combinations(predictors,k)) for k in range(1,max_order+1)}
    out=[()]; visited={k:0 for k in range(1,len(predictors)+1)}
    while streams and len(out)-1<budget:
        for k in tuple(streams):
            c=next(streams[k],None)
            if c is None: del streams[k]; continue
            out.append(c); visited[k]+=1
            if len(out)-1==budget: break
    return (tuple(out),tuple(visited.items()),
            tuple((k,comb(len(predictors),k)-n) for k,n in visited.items()))


def _tables(rows, candidate, blocks):
    by={b:defaultdict(lambda:[0,0]) for b in blocks}
    for block,r,y,n in rows:
        by[block][tuple(r[i] for i in candidate)][y]+=n
    return by


def _combine(by, blocks):
    result=defaultdict(lambda:[0,0])
    for b in blocks:
        for k,(n0,n1) in by[b].items():
            result[k][0]+=n0; result[k][1]+=n1
    return result


def _score(train, test):
    n0=sum(t[0] for t in train.values()); n1=sum(t[1] for t in train.values())
    baseline=F(n1+1,n0+n1+2)
    loss=[F(),F()]; base=[F(),F()]; count=[0,0]; unseen=0
    for k,t in test.items():
        c=train.get(k)
        if c is None:
            p=baseline; unseen+=sum(t)
        else: p=F(c[1]+1,sum(c)+2)
        for y,n in enumerate(t):
            count[y]+=n
            loss[y]+=n*(p-y)**2; base[y]+=n*(baseline-y)**2
    return loss,base,count,unseen


def assess(rows, axes, target, predictors, blocks, partition, *, budget,
           max_order, max_work=1000000):
    """Inner leave-block-out selection, outer held-block assessment.

    All outer folds redo selection exclusively on other blocks. Binary target
    states are explicitly partitioned; predictor/block states remain exact.
    Candidate ties prefer fewer predictors, then declared grammar order.
    Unseen configurations fall back to the training-only baseline and are
    counted. The estimate is internal and conditional on grammar, frame and
    supplied blocks; correlated blocks can still invalidate generalization.
    """
    axes=tuple(axes); predictors=tuple(predictors); blocks=tuple(blocks)
    roles=(target,*predictors,*blocks)
    if (len(set(axes))!=len(axes) or not blocks or len(set(roles))!=len(roles)
        or not set(roles)<=set(axes) or type(budget) is not int or budget<0
        or type(max_order) is not int or not 0<=max_order<=len(predictors)
        or type(max_work) is not int or max_work<1):
        raise ValueError('invalid prediction roles or bounds')
    pos,neg=map(frozenset,partition)
    if not pos or not neg or pos&neg: raise ValueError('ambiguous target partition')
    state={**dict.fromkeys(pos,1),**dict.fromkeys(neg,0)}
    bi=tuple(axes.index(a) for a in blocks); ti=axes.index(target)
    pi=tuple(axes.index(a) for a in predictors)
    compressed=defaultdict(int)
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0:
            raise ValueError('invalid count cell')
        if row[ti] not in state: raise ValueError('unclassified target state')
        if n:
            compressed[(tuple(row[i] for i in bi),tuple(row[i] for i in pi),state[row[ti]])]+=n
    data=tuple((*k,n) for k,n in compressed.items())
    strata=tuple(dict.fromkeys(k[0] for k in compressed))
    if len(strata)<3: raise ValueError('at least three positive measured blocks required')
    # Bound candidate enumeration itself before constructing candidate tuples.
    n_candidates=1+min(budget,sum(comb(len(pi),k) for k in range(1,max_order+1)))
    bound=n_candidates*len(strata)**2*len(data)
    if bound>max_work: raise ValueError('prediction work bound exceeded')
    candidates,visited,remaining=_candidates(tuple(range(len(pi))),budget,max_order)
    by=tuple(_tables(data,c,strata) for c in candidates)
    names=lambda c:tuple(predictors[i] for i in c)
    folds=[]
    for held in strata:
        outer_train=tuple(b for b in strata if b!=held)
        inner=[]
        for table in by:
            total=F(); count=0
            for validation in outer_train:
                fit=_combine(table,(b for b in outer_train if b!=validation))
                loss,_,n,_=_score(fit,table[validation]); total+=sum(loss); count+=sum(n)
            inner.append(total/count)
        winner=min(range(len(candidates)),key=lambda i:(inner[i],len(candidates[i]),i))
        table=by[winner]
        loss,base,n,unseen=_score(_combine(table,outer_train),table[held])
        total=sum(n)
        folds.append(Fold(held,names(candidates[winner]),
            tuple((names(c),v) for c,v in zip(candidates,inner)),total,
            sum(loss)/total,sum(base)/total,unseen,
            tuple((y,n[y],loss[y]/n[y] if n[y] else None,
                   base[y]/n[y] if n[y] else None) for y in (0,1))))
    cases=sum(f.test_n for f in folds)
    return Assessment(target,blocks,cases,tuple(folds),
        sum(f.test_n*f.selected_loss for f in folds)/cases,
        sum(f.test_n*f.baseline_loss for f in folds)/cases,visited,remaining,bound)


def assess_study(study,panel,target,predictors,blocks,**options):
    """Read the existing admitted Study owner, not an alternate data route."""
    from mastra.inquiry import Study
    from mastra.predict import cells
    from mastra.families import Held
    if type(study) is not Study: raise Held('admitted Study required')
    panel=tuple(panel); study._roles(panel)
    p=study.panels[panel]; before=study._read(panel)['answer']
    meanings=tuple(study.meanings[a] for a in panel)
    if before.ref!=p.receipt.ref: raise Held('changed retained panel')
    rows=cells(before); i=panel.index(target); m=study.meanings[target]
    study._partition(target,{r[i] for r,n in rows})
    result=assess(rows,panel,target,predictors,blocks,(m.positive,m.negative),**options)
    if (study._read(panel)['answer'].ref!=before.ref or
        tuple(study.meanings[a] for a in panel)!=meanings):
        raise Held('changed retained predictive grounds')
    return dict(receipt=before.ref,product_root=p.product_root,components=p.components,
                meanings=meanings,assessment=result)
