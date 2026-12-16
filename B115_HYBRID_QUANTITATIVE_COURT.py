"""Hybrid partial scientific court: outer proof, exact quotient, constructive witness.

Each rival is settled only by a sound universal bound, complete exact cover,
or two opposing completions. A contingent witness never proves a policy leaf.
All work is bounded; the direct menu uses remaining exact-query budget.
"""
from hashlib import sha256
from itertools import product
from json import dumps
from B91_REFINEMENT_POLICY_REPLAY import _material
from B114_CONSERVATIVE_QUANTITATIVE_BOUNDS import assess_projected as bounds
from B112_QUANTITATIVE_SCOPE_QUOTIENT import quotient
from B105_PARTIAL_QUANTITATIVE_LAWS import assess_pairs,_canonical
from B110_PARTIAL_ASSESSMENT_RECEIPTS import extract_cover,verify_cover
from B99_FROZEN_QUANTITATIVE_BANDS import _problem

GRADE='HYBRID_QUANTITATIVE_COURT_NOT_SOURCE_AUTHORITY'


def _digest(rs,data,roles,n):
    return sha256(dumps(_material(('B115',rs,tuple(_canonical(f.items()) for f in data),roles,n)),separators=(',',':')).encode()).hexdigest()


def _analytic(g,rs,data,roles,n,proof):
    q=bounds(g,rs,data,roles,n,work_cap=proof.get('work_cap',1000000))
    labels=q.get('labels',tuple((r.name,'HELD') for r in rs))
    return q,labels,tuple(r for r,(_,s) in zip(rs,labels) if s=='HELD')


def assess(g,rs,data,roles,n,prep,proof,alloc,frozen,names):
    analytic,labels,remaining=_analytic(g,rs,data,roles,n,proof)
    result=dict(labels); exact=None; direct=None; cover=None; queries=0
    if remaining:
        pairs,meta=quotient(g,data,roles,n,**alloc)
        if pairs is not None:
            make=lambda fs:_problem(g,*fs,roles,n,prep)
            exact=assess_pairs(remaining,pairs,meta,make,proof)
            queries=exact['queries']
            for r,s,_,_ in exact['classification']:result[r.name]=s
            if all(result[r.name] in ('NECESSARY','IMPOSSIBLE') for r in rs):
                cover=extract_cover(exact,remaining,tuple(product(*pairs)),make,_digest(remaining,data,roles,n))
        else:exact=dict(status='HELD',**meta)
        # Witness-only fallback: reuse B111's verified constructive menu, not
        # another scientific solver. It cannot turn a held law into a universal.
        budget=proof.get('query_cap',4096)-queries
        if budget>0 and any(s=='HELD' for s in result.values()):
            from B111_DIRECT_ALLOCATION_WITNESSES import discover
            direct=discover(frozen,names,data[0].items(),data[1].items(),roles,
                left_n=n[0],right_n=n[1],prepare_options=prep,proof_options={**proof,'query_cap':budget},
                signature_cap=alloc['signature_cap'],corner_cap=16,pair_cap=alloc['pair_cap'])
            queries+=direct.get('queries',0)
            for name,s in direct.get('labels',()):
                if s=='CONTINGENT':
                    if result[name] in ('NECESSARY','IMPOSSIBLE'):raise ValueError('contradictory scientific witnesses')
                    result[name]=s
    labels=tuple((r.name,result[r.name]) for r in rs)
    settled=all(s in ('NECESSARY','IMPOSSIBLE') for _,s in labels)
    return dict(status='HELD' if any(s=='HELD' for _,s in labels) else 'ASSESSED',
        classification=tuple((r,result[r.name],None,None) for r in rs),analytic=analytic,exact=exact,direct=direct,
        queries=queries,leaf=('HYBRID_QUANT_LEAF',labels,cover) if settled else None,grade=GRADE)


def verify_leaf(g,rs,data,roles,n,prep,proof,alloc,leaf):
    if type(leaf) is not tuple or len(leaf)!=3 or leaf[0]!='HYBRID_QUANT_LEAF':return False
    labels,cover=leaf[1:]; _,outer,remaining=_analytic(g,rs,data,roles,n,proof)
    result=dict(outer)
    if remaining:
        pairs,_=quotient(g,data,roles,n,**alloc)
        if pairs is None:return False
        exact=verify_cover(cover,remaining,tuple(product(*pairs)),lambda fs:_problem(g,*fs,roles,n,prep),proof,_digest(remaining,data,roles,n))
        if exact is None or any(s not in ('NECESSARY','IMPOSSIBLE') for _,s in exact):return False
        result.update(exact)
    elif cover is not None:return False
    expected=tuple((r.name,result[r.name]) for r in rs)
    return labels==expected and all(s in ('NECESSARY','IMPOSSIBLE') for _,s in expected)
