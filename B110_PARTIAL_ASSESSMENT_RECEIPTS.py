"""Proof-bearing partial-context quantitative assessments.

Universal labels require a proof for every canonical conditioning completion;
contingency requires two valid opposing witnesses, not an exhaustive search.
HELD is explicitly an unproved disposition. No original-source authority.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from json import dumps
from B91_REFINEMENT_POLICY_REPLAY import _material
from B82_CONTEXT_INQUIRY import _counts
from B99_FROZEN_QUANTITATIVE_BANDS import _problem
from B100_QUANTITATIVE_INQUIRY import _premises
from B101_QUANTITATIVE_PROOF_REPLAY import receipt as fixed_receipt,verify_receipt
from B105_PARTIAL_QUANTITATIVE_LAWS import _canonical,completions,assess_projected
from B106_PARTIAL_QUANTITATIVE_POLICY import _limits
from B98_QUANTITATIVE_RIVALS import _admit,_values,_satisfied


@dataclass(frozen=True)
class PartialAssessmentReceipt:
    digest: str
    labels: tuple
    cover: tuple
    witnesses: tuple


def _prepare(frozen,names,left,right,axes,*,left_n,right_n,prepare_options=None,proof_options=None,allocation_options=None):
    g,names,prep,proof,rs=_premises(frozen,names,prepare_options,proof_options); alloc=_limits(allocation_options)
    roles=g.contexts+(g.parent.exposure,g.parent.outcome); d=dict(g.domains); axes=tuple(axes)
    if len(set(axes))!=len(axes) or not set(roles)<=set(axes):raise ValueError('exact projection axes required')
    n=(left_n,right_n); data=(_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n))
    digest=sha256(dumps(_material(('B110',frozen,names,roles,tuple(_canonical(f.items()) for f in data),n,tuple(sorted(prep.items())),tuple(sorted(proof.items())),tuple(sorted(alloc.items())))),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    return g,rs,data,roles,n,prep,proof,alloc,digest


def _extract(q,prepared):
    g,rs,data,roles,n,prep,proof,alloc,digest=prepared
    pairs,meta=completions(g,data,roles,n,**alloc)
    if pairs is None:raise ValueError('no conditioning cover')
    return extract_cover(q,rs,tuple(product(*pairs)),lambda fs:_problem(g,*fs,roles,n,prep),digest)


def extract_cover(q,rs,frames,make_problem,digest):
    indices={f:i for i,f in enumerate(frames)}
    labels=tuple((r.name,s) for r,s,_,_ in q['classification'])
    definite=tuple(r for r,s,_,_ in q['classification'] if s in ('NECESSARY','IMPOSSIBLE'))
    cover=[]
    if definite:
        if len(q['local'])!=len(frames):raise ValueError('universal claim without complete conditioning cover')
        for fs,row in zip(frames,q['local']):
            if row['frames']!=fs:raise ValueError('conditioning order changed')
            p,m=make_problem(fs)
            if p is None:raise ValueError(m['reason'])
            selected=tuple(z for z in row['assessment']['classification'] if z[0] in definite)
            cover.append(fixed_receipt(p,definite,dict(status='ASSESSED',classification=selected)))
    witnesses=tuple((r.name,(indices[y['frames']],y['witness']),(indices[z['frames']],z['witness'])) for r,s,y,z in q['classification'] if s=='CONTINGENT')
    return PartialAssessmentReceipt(digest,labels,tuple(cover),witnesses)


def valid_witness(p,r,w,positive,*,work_cap=1000000):
    """Shared exact arithmetic witness check, independent of discovery."""
    _admit(p,r.claims)
    if type(w) is not tuple or len(w)!=len(p.bounds) or any(type(x) is not int or not 0<=x<=b for x,b in zip(w,p.bounds)):return False
    if max(1,len(p.bounds))*sum(len(v.weights) for v in r.claims)>work_cap:return False
    vals=_values(p,r.claims,w)
    return all(_satisfied(v,x) for v,x in zip(r.claims,vals))==positive


def _verify(c,prepared):
    g,rs,data,roles,n,prep,proof,alloc,digest=prepared
    pairs,meta=completions(g,data,roles,n,**alloc)
    if pairs is None:return None
    return verify_cover(c,rs,tuple(product(*pairs)),lambda fs:_problem(g,*fs,roles,n,prep),proof,digest)


def verify_cover(c,rs,frames,make_problem,proof,digest):
    if type(c) is not PartialAssessmentReceipt or c.digest!=digest or type(c.labels) is not tuple or type(c.cover) is not tuple or type(c.witnesses) is not tuple:return None
    if len(c.labels)!=len(rs) or any(type(z) is not tuple or len(z)!=2 or z[0]!=r.name or z[1] not in ('NECESSARY','IMPOSSIBLE','CONTINGENT','HELD') for r,z in zip(rs,c.labels)):return None
    cache={}
    def problem(i):
        if type(i) is not int or not 0<=i<len(frames):raise ValueError('invalid conditioning completion index')
        if i not in cache:cache[i]=make_problem(frames[i])[0]
        if cache[i] is None:raise ValueError('conditioning preparation held')
        return cache[i]
    definite=tuple(r for r,(_,s) in zip(rs,c.labels) if s in ('NECESSARY','IMPOSSIBLE')); expected=tuple(z for z in c.labels if z[1] in ('NECESSARY','IMPOSSIBLE'))
    if len(c.cover)!=(len(frames) if definite else 0):return None
    budget=proof.get('query_cap',4096)
    for i,local in enumerate(c.cover):
        if budget<1 or verify_receipt(problem(i),definite,local,**{**proof,'query_cap':budget})!=expected:return None
        budget-=len({q.claims for z in local.proofs for q in (z.positive,*z.negatives)})
    contingent=tuple(r for r,(_,s) in zip(rs,c.labels) if s=='CONTINGENT')
    if len(c.witnesses)!=len(contingent):return None
    # Witness arithmetic is not feasibility search. Bound each witness's
    # compilation/inspection work just as B98 does, and verify integer bounds.
    def witness(r,item,positive):
        if type(item) is not tuple or len(item)!=2:return False
        i,w=item
        return valid_witness(problem(i),r,w,positive,work_cap=proof.get('work_cap',1000000))
    for r,w in zip(contingent,c.witnesses):
        if type(w) is not tuple or len(w)!=3 or w[0]!=r.name or not witness(r,w[1],True) or not witness(r,w[2],False):return None
    return c.labels


def certify_counts(frozen,names,left,right,axes,**options):
    p=_prepare(frozen,names,left,right,axes,**options)
    g,rs,data,roles,n,prep,proof,alloc,digest=p
    q=assess_projected(g,rs,data,roles,n,prep,proof,**alloc)
    if 'classification' not in q or all(s=='HELD' for _,s,_,_ in q['classification']):return dict(status='HELD',assessment=q)
    c=_extract(q,p); labels=_verify(c,p)
    if labels is None:raise ValueError('generated partial assessment receipt did not replay')
    return dict(status='PARTIALLY_VERIFIED' if any(s=='HELD' for _,s in labels) else 'VERIFIED',labels=labels,receipt=c,assessment=q,grade='MODELED_PARTIAL_ASSESSMENT_NOT_SOURCE_AUTHORITY')


def verify(c,frozen,names,left,right,axes,**options):
    try:return _verify(c,_prepare(frozen,names,left,right,axes,**options))
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError,RecursionError):return None
