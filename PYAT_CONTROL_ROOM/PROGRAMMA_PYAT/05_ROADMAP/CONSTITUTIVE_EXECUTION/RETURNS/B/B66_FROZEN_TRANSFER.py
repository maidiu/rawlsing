"""B66: freeze discovered event predictions and evaluate a separately mapped frame.

Frame identities and a bijection are explicit caller claims, not proof of
independent source authority or population transportability.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from B65_MINORITY_HYPOTHESES import search
from B63_OVERLAPPING_RIVALS import Kernel, Model


@dataclass(frozen=True)
class Hypothesis:
    condition: tuple
    event: tuple
    rival: tuple
    p: F
    q: F
    direction: int
    training_n: int
    training_y: int
    internal_supported: int
    internal_replicated: int


@dataclass(frozen=True)
class Frozen:
    frame: str
    digest: str
    domains: tuple
    hypotheses: tuple
    grade: str='FROZEN_EXPLORATORY_PREDICTIONS'


def _state(v):
    if type(v) not in (int,str): raise ValueError('freeze supports exact integer/string states')
    return [type(v).__name__,v]


def _digest(axes,domains,rows):
    count=defaultdict(int)
    for r,n in rows:
        if len(r)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid source count')
        count[tuple(r)]+=n
    encode=lambda r:json.dumps([_state(v) for v in r],ensure_ascii=False,separators=(',',':'))
    material=[list(axes),[[a,[_state(v) for v in vs]] for a,vs in domains],sorted((encode(r),n) for r,n in count.items() if n)]
    return sha256(json.dumps(material,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def freeze(frame,rows,axes,targets,features,blocks,domains,*,min_blocks=2,limit=32,alpha=F(1),**options):
    if type(frame) is not str or not frame or type(min_blocks) is not int or min_blocks<1 or type(limit) is not int or limit<0:
        raise ValueError('invalid freeze request')
    axes,targets,features,blocks=map(tuple,(axes,targets,features,blocks)); rows=tuple((tuple(r),n) for r,n in rows)
    if any(type(a) is not str for a in axes): raise ValueError('string axis names required')
    ds={a:tuple(v) for a,v in domains.items()}; manifest=tuple((a,ds[a]) for a in targets+features+blocks)
    digest=_digest(axes,manifest,rows)
    result=search(rows,axes,targets,features,blocks,ds,alpha=alpha,**options)
    evidence=defaultdict(list)
    for fold in result['folds']:
        for h in fold['nominees']:
            evidence[h['condition'],h['event'],fold['rival']].append(h)
    ys=tuple(product(*(ds[a] for a in targets))); yi={v:i for i,v in enumerate(ys)}; ix={a:axes.index(a) for a in axes}
    out=[]; held=[]
    for (condition,event,graph),hs in evidence.items():
        supported=[h for h in hs if h['held'] is not None]; repeated=[h for h in supported if h['status']=='REPLICATED_DIRECTION']
        directions={1 if h['training'][-1]>0 else -1 for h in supported}
        if len(supported)<min_blocks or len(repeated)!=len(supported) or len(directions)!=1:
            held.append((condition,event,graph,'INTERNAL_DIRECTION_OR_SUPPORT')); continue
        count=[0]*len(ys)
        for row,n in rows:
            if all(row[ix[a]]==v for a,v in condition): count[yi[tuple(row[ix[a]] for a in targets)]]+=n
        N=sum(count); inds=tuple(i for i,y in enumerate(ys) if all(y[targets.index(a)]==v for a,v in event)); y=sum(count[i] for i in inds)
        idx=lambda gs:tuple(tuple(targets.index(a) for a in g) for g in gs)
        m=Model(graph[0],idx(graph[1]),idx(graph[2])); full=Model('FULL',(tuple(range(len(targets))),))
        p,q=Kernel(ys,(full,m),alpha).distributions(count); p,q=sum(p[i] for i in inds),sum(q[i] for i in inds)
        direction=next(iter(directions)); residual=F(y,N)-q
        if residual*direction<=0:
            held.append((condition,event,graph,'FULL_TRAIN_DIRECTION_CHANGED')); continue
        out.append((abs(residual),Hypothesis(condition,event,graph,p,q,direction,N,y,len(supported),len(repeated))))
    ranked=sorted(out,key=lambda x:x[0],reverse=True)
    return Frozen(frame,digest,manifest,tuple(h for _,h in ranked[:limit])),dict(held=tuple(held),unselected=max(0,len(ranked)-limit),internal=result)


def evaluate(frozen,frame,rows,axes,mapping):
    """mapping: source role -> (target axis, tuple of (target state, source state)).

    Require complete explicit one-to-one state translation for every role used
    by predictions; do not silently exclude unmapped positive-count cases.
    """
    if type(frozen) is not Frozen or type(frame) is not str or not frame or frame==frozen.frame:
        raise ValueError('distinct declared target frame required')
    axes=tuple(axes); source=dict(frozen.domains); needed={a for h in frozen.hypotheses for a,_ in h.condition+h.event}
    if len(set(axes))!=len(axes) or set(mapping)!=needed: raise ValueError('complete explicit role mapping required')
    dest={}; trans={}
    for a,(b,pairs) in mapping.items():
        pairs=tuple(pairs); lookup=dict(pairs)
        if b not in axes or len(lookup)!=len(pairs) or len(set(lookup.values()))!=len(pairs) or set(lookup.values())!=set(source[a]):
            raise ValueError('state mapping must be bijective onto source domain')
        for x,y in pairs: _state(x); _state(y)
        dest[a]=axes.index(b); trans[a]=lookup
    if len(set(dest.values()))!=len(dest): raise ValueError('target axis reused')
    totals=[[0,0] for h in frozen.hypotheses]; n_all=0
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0: raise ValueError('invalid transfer count')
        if not n: continue
        for i in dest.values(): _state(row[i])
        try: values={a:trans[a][row[i]] for a,i in dest.items()}
        except KeyError: raise ValueError('unmapped positive target state') from None
        n_all+=n
        for h,t in zip(frozen.hypotheses,totals):
            if all(values[a]==v for a,v in h.condition):
                t[0]+=n; t[1]+=n*all(values[a]==v for a,v in h.event)
    out=[]
    for h,(n,y) in zip(frozen.hypotheses,totals):
        if not n: out.append((h,None,'NO_TARGET_SUPPORT')); continue
        delta=F(y,n)-h.q; loss=lambda p:y*(1-p)**2+(n-y)*p*p
        status='REPLICATED_DIRECTION' if delta*h.direction>0 else 'REVERSED_DIRECTION' if delta*h.direction<0 else 'NO_RESIDUAL'
        out.append((h,(y,n,delta,loss(h.q),loss(h.p)),status))
    return dict(training_frame=frozen.frame,training_digest=frozen.digest,target_frame=frame,cases=n_all,
                results=tuple(out),grade='SEPARATE_DECLARED_FRAME_NOT_PROOF_OF_INDEPENDENCE')
