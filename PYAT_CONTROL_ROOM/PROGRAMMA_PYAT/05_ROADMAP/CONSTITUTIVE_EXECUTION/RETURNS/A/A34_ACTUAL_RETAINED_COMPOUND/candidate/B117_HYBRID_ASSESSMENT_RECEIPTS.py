"""Portable evidence-bound mixed scientific assessment, including partial success.

Reuse the B115 court. Universal bounds are recomputed, quotient certificates
replayed, direct contingency witnesses independently checked. A HELD label
makes no scientific assertion. No acquisition or evidence ownership.
"""
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from B110_PARTIAL_ASSESSMENT_RECEIPTS import _prepare,extract_cover,verify_cover
from B115_HYBRID_QUANTITATIVE_COURT import assess,_analytic,_digest
from B112_QUANTITATIVE_SCOPE_QUOTIENT import quotient
from B99_FROZEN_QUANTITATIVE_BANDS import _problem
from B111_DIRECT_ALLOCATION_WITNESSES import verify as verify_direct

@dataclass(frozen=True)
class HybridReceipt:
    digest: str
    labels: tuple
    cover: object
    direct: object
    direct_budget: int


def _identity(base):return sha256(('B117:'+base).encode()).hexdigest()


def _verify(c,p,frozen,names):
    g,rs,data,roles,n,prep,proof,alloc,base=p
    if type(c) is not HybridReceipt or c.digest!=_identity(base) or type(c.labels) is not tuple:return None
    if type(c.direct_budget) is not int or c.direct_budget<0:return None
    _,outer,remaining=_analytic(g,rs,data,roles,n,proof); result=dict(outer)
    used=0
    if c.cover is not None:
        if not remaining:return None
        pairs,_=quotient(g,data,roles,n,**alloc)
        if pairs is None:return None
        labels=verify_cover(c.cover,remaining,tuple(product(*pairs)),lambda fs:_problem(g,*fs,roles,n,prep),proof,_digest(remaining,data,roles,n))
        if labels is None:return None
        result.update(labels)
        used=sum(len({q.claims for z in row.proofs for q in (z.positive,*z.negatives)}) for row in c.cover.cover)
    if c.direct is not None:
        if not 1<=c.direct_budget<=proof.get('query_cap',4096)-used:return None
        labels=verify_direct(c.direct,frozen,names,data[0].items(),data[1].items(),roles,left_n=n[0],right_n=n[1],prepare_options=prep,proof_options={**proof,'query_cap':c.direct_budget},signature_cap=alloc['signature_cap'],corner_cap=16,pair_cap=alloc['pair_cap'])
        if labels is None:return None
        for name,s in labels:
            if s=='CONTINGENT':
                if result[name] in ('NECESSARY','IMPOSSIBLE'):return None
                result[name]=s
    elif c.direct_budget!=0:return None
    labels=tuple((r.name,result[r.name]) for r in rs)
    return labels if labels==c.labels else None


def certify(frozen,names,left,right,axes,**options):
    p=_prepare(frozen,names,left,right,axes,**options)
    g,rs,data,roles,n,prep,proof,alloc,base=p
    q=assess(g,rs,data,roles,n,prep,proof,alloc,frozen,names)
    labels=tuple((r.name,s) for r,s,_,_ in q['classification'])
    if all(s=='HELD' for _,s in labels):return dict(status='HELD',labels=labels,assessment=q)
    _,outer,remaining=_analytic(g,rs,data,roles,n,proof);cover=None
    exact=q['exact'] or {};direct=(q['direct'] or {}).get('receipt')
    if 'classification' in exact and any(s!='HELD' for _,s,_,_ in exact['classification']):
        pairs,_=quotient(g,data,roles,n,**alloc)
        cover=extract_cover(exact,remaining,tuple(product(*pairs)),lambda fs:_problem(g,*fs,roles,n,prep),_digest(remaining,data,roles,n))
    budget=proof.get('query_cap',4096)-exact.get('queries',0) if direct is not None else 0
    c=HybridReceipt(_identity(base),labels,cover,direct,budget)
    if _verify(c,p,frozen,names)!=labels:raise ValueError('generated hybrid assessment did not replay')
    return dict(status='PARTIALLY_VERIFIED' if any(s=='HELD' for _,s in labels) else 'VERIFIED',labels=labels,receipt=c,assessment=q,grade='HYBRID_MODELED_ASSESSMENT_NOT_SOURCE_AUTHORITY')


def verify(c,frozen,names,left,right,axes,**options):
    try:return _verify(c,_prepare(frozen,names,left,right,axes,**options),frozen,names)
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError,RecursionError):return None
