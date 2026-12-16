"""Originate context-local refinements of an existing frozen relational law.

A parent-level relation does not logically assert the same direction in every
subcontext. The uniform parent extension is therefore a NEW predictive rival,
not a reinterpretation of the old coarse law. Revision uses separate declared
frames; internal held performance is not external validation.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from json import dumps
from B79_RELATIONAL_TRANSFER import compare
from B80_COMPOSITION_DISCOVERY import _scopes
from B82_CONTEXT_INQUIRY import _counts
from B86_FROZEN_CONTEXT_LAWS import FrozenLaw,_frames,_direction,_local,evaluate


@dataclass(frozen=True)
class Refinement:
    parent: FrozenLaw
    revision_frames: tuple
    digest: str
    scope: tuple
    domains: tuple
    claims: tuple  # exact subcontext, direction, full revision interval
    held_scores: tuple


def _signs(q): return {k:_direction(v) for k,v in _local(q).items()}


def _score(q,prediction):
    if q['status']!='ASSESSED': return None
    sign=_signs(q); right=wrong=unresolved=0
    for c,counts,_,_,_ in q['contexts']:
        n=sum(v[0] for fs in counts for v in fs)
        if not n: continue
        truth=sign.get(c,'UNDEFINED'); pred=prediction.get(c,'UNDEFINED')
        if truth in ('UNDEFINED','UNRESOLVED') or pred in ('UNDEFINED','UNRESOLVED'): unresolved+=n
        elif truth==pred: right+=n
        else: wrong+=n
    if right+wrong+unresolved!=sum(q['eligible']): raise AssertionError('held mass changed')
    return right,wrong,unresolved


def refine(parent,frames,left,right,axes,extras,block,domains,*,left_n,right_n,max_order,scope_budget,cell_cap=4096,work_cap=10000000):
    if type(parent) is not FrozenLaw: raise ValueError('frozen parent law required')
    frames=_frames(frames)
    if set(frames)&set(parent.frames): raise ValueError('separate revision pair required')
    axes,extras=tuple(axes),tuple(extras); roles=parent.context+extras+(block,parent.exposure,parent.outcome)
    if (len(set(roles))!=len(roles) or len(set(axes))!=len(axes) or not set(roles)<=set(axes) or set(domains)!=set(roles)
        or type(max_order) is not int or not 1<=max_order<=len(extras) or type(scope_budget) is not int or scope_budget<0
        or any(type(v) is not int or v<1 for v in (cell_cap,work_cap,left_n,right_n))): raise ValueError('bounded revision grammar required')
    d={a:tuple(domains[a]) for a in roles}
    if any(not v or len(set(v))!=len(v) or any(type(x) not in (str,int) for x in v) for v in d.values()): raise ValueError('explicit state domains required')
    if any(d[a]!=v for a,v in parent.domains): raise ValueError('parent role domain changed')
    counts=(_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n)); ix=roles.index(block)
    if any(r[ix] is None for f in counts for r in f): raise ValueError('observed revision block required')
    blocks=tuple(k for k in d[block] if any(r[ix]==k for f in counts for r in f))
    if len(blocks)<2: raise ValueError('at least two revision blocks required')
    def assess(fs,scope):
        ds={a:d[a] for a in scope+(parent.exposure,parent.outcome)}; inds=tuple(roles.index(a) for a in scope+(parent.exposure,))
        ns=tuple(sum(n for _,n in f) for f in fs)
        if not all(ns): return dict(status='HELD',reason='ABSENT_FRAME_IN_BLOCK',eligible=ns)
        if any(r[i] is None for f in fs for r,n in f for i in inds): return dict(status='HELD',reason='UNKNOWN_CONTEXT_OR_CONDITIONING',eligible=ns)
        return compare(fs[0],fs[1],roles,scope,parent.exposure,parent.outcome,ds,parent.exposed,parent.positive,left_n=ns[0],right_n=ns[1],cell_cap=cell_cap)
    allrows=tuple(tuple(f.items()) for f in counts)
    split=tuple((k,tuple(tuple((r,n) for r,n in f if r[ix]!=k) for f in allrows),tuple(tuple((r,n) for r,n in f if r[ix]==k) for f in allrows)) for k in blocks)
    coarse=tuple((k,_signs(assess(train,parent.context))) for k,train,_ in split)
    parent_result=evaluate(parent,frames,allrows[0],allrows[1],roles,left_n=left_n,right_n=right_n,cell_cap=cell_cap)
    scopes,census=_scopes(extras,max_order,scope_budget); out=[]; held=[]; work=0
    from math import prod
    packed=tuple(sorted((dumps(r,separators=(',',':'),ensure_ascii=False),n) for r,n in f.items()) for f in counts)
    digest=sha256(dumps((parent.digest,frames,roles,tuple(d.items()),packed,max_order,scope_budget,cell_cap,work_cap),separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
    for extra in scopes:
        scope=parent.context+extra; cells=2*prod(len(d[a]) for a in scope)
        estimate=(2*len(blocks)+1)*(sum(len(f) for f in counts)+cells)
        if cells>cell_cap: held.append((scope,'CELL_CAP')); continue
        if work+estimate>work_cap: held.append((scope,'WORK_CAP')); continue
        work+=estimate; folds=[]
        for (k,train,test),(_,cp) in zip(split,coarse):
            a,b=assess(train,scope),assess(test,scope); pred=_signs(a); observed=_signs(b)
            # Coarse training direction extended uniformly is an explicit
            # additional rival, not the parent law's own fine-scale claim.
            uniform={c:cp.get(c[:len(parent.context)],'UNDEFINED') for c in observed}
            u,v=_score(b,uniform),_score(b,pred)
            folds.append(dict(block=k,coarse_extension=u,refined=v,training=pred,observed=observed,assessment=b))
        full=assess(allrows,scope); stable=[]; rejected=[]
        for c,i in _local(full).items():
            sig=_direction(i)
            if sig in ('UNDEFINED','UNRESOLVED') or any(f['training'].get(c)!=sig or f['observed'].get(c)!=sig for f in folds): rejected.append((c,i,'UNSTABLE_OR_UNSUPPORTED')); continue
            stable.append((c,sig,i))
        groups={}
        for c,s,_ in stable: groups.setdefault(c[:len(parent.context)],set()).add(s)
        heterogeneous=tuple(c for c,s in groups.items() if len(s)>1)
        comparable=all(f['coarse_extension'] is not None and f['refined'] is not None for f in folds)
        improvement=(comparable and all(v['refined'][0]>=v['coarse_extension'][0] and v['refined'][1]<=v['coarse_extension'][1] and v['refined'][2]<=v['coarse_extension'][2] for v in folds)
                     and any(v['refined'][0]>v['coarse_extension'][0] for v in folds))
        law=None
        if improvement and heterogeneous:
            law=Refinement(parent,frames,digest,scope,tuple((a,d[a]) for a in scope+(parent.exposure,parent.outcome)),tuple(stable),tuple((f['block'],f['coarse_extension'],f['refined']) for f in folds))
        out.append(dict(scope=scope,folds=tuple(folds),stable=tuple(stable),rejected=tuple(rejected),heterogeneous=heterogeneous,
            improves_uniform_extension=bool(improvement),refinement=law))
    return dict(parent_comparison=parent_result,candidates=tuple(out),held=tuple(held),census=census,work_proxy=work,
        proposals=tuple(x['refinement'] for x in out if x['refinement'] is not None),grade='INTERNAL_REVISION_PROPOSALS_NOT_EXTERNAL_VALIDATION')


def validate(law,frames,left,right,axes,*,left_n,right_n,cell_cap=4096):
    if type(law) is not Refinement: raise ValueError('frozen refinement required')
    frames=_frames(frames)
    if set(frames)&set(law.revision_frames+law.parent.frames): raise ValueError('separate validation pair required')
    left,right=tuple(left),tuple(right); p=law.parent; roles=law.scope+(p.exposure,p.outcome); d=dict(law.domains)
    l,r=_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n)
    if any(x is None for f in (l,r) for row in f for x in row[:-1]): return dict(status='HELD',reason='UNKNOWN_CONTEXT_OR_CONDITIONING',law=law)
    q=compare(l.items(),r.items(),roles,law.scope,p.exposure,p.outcome,d,p.exposed,p.positive,left_n=left_n,right_n=right_n,cell_cap=cell_cap)
    loc=_local(q); scores=[]
    for c,sig,train in law.claims:
        i=loc.get(c); actual=_direction(i)
        disposition=('HELD_SUPPORT' if i is None else 'REPLICATED' if actual==sig else
            'CONTRADICTED' if (sig=='POSITIVE' and i.high<=0 or sig=='NEGATIVE' and i.low>=0 or sig=='ZERO' and (i.low>0 or i.high<0)) else 'UNRESOLVED')
        scores.append((c,sig,train,i,disposition))
    old=evaluate(p,frames,left,right,axes,left_n=left_n,right_n=right_n,cell_cap=cell_cap)
    return dict(status='ASSESSED',law=law,frames=frames,comparison=q,local=tuple(scores),parent_comparison=old,
        grade='SEPARATE_DECLARED_VALIDATION_PAIR_NOT_SOURCE_INDEPENDENCE')
