"""Quantitative rivals under unknown context/exposure membership.

Enumerate bounded nonoutcome count allocations only. Within each compatible
assignment, unknown outcomes remain exact bounded integers in B92/B98.
Global necessity or impossibility requires every assignment; two opposing
witnesses suffice for contingency even if other assignments are unvisited.
No missingness probabilities, selected completions or source authority.
"""
from itertools import product
from json import dumps
from B81_PARTIAL_CONTEXT_TRANSFER import _prepare,_enumerate
from B82_CONTEXT_INQUIRY import _counts
from B99_FROZEN_QUANTITATIVE_BANDS import _problem
from B100_QUANTITATIVE_INQUIRY import _premises
from B98_QUANTITATIVE_RIVALS import classify,_values,_satisfied


def _key(row): return dumps(row,ensure_ascii=False,separators=(',',':'))


def _canonical(rows): return tuple(sorted(rows,key=lambda x:_key(x[0])))


def completions(g,projected,roles,n,*,signature_cap=4096,allocation_cap=1000,pair_cap=256):
    if any(type(x) is not int or x<1 for x in (signature_cap,allocation_cap,pair_cap)): raise ValueError('positive allocation caps required')
    d=dict(g.domains); y=g.parent.outcome; prepared=[]; meta=[]
    for f,total in zip(projected,n):
        a,m=_prepare(_canonical(f.items()),roles,roles,d,y,total,signature_cap,allocation_cap); prepared.append(a); meta.append(m)
    if any(a is None for a in prepared): return None,dict(reason='FRAME_CAP',census=tuple(meta))
    if meta[0]['allocations']*meta[1]['allocations']>pair_cap: return None,dict(reason='PAIR_CAP',census=tuple(meta))
    try: pairs=tuple(tuple(sorted((_canonical(f) for f in _enumerate(a)),key=_key)) for a in prepared)
    except RecursionError: return None,dict(reason='ALLOCATION_RECURSION_CAP',census=tuple(meta))
    return pairs,dict(census=tuple(meta),distinct_frames=tuple(map(len,pairs)),pairs=len(pairs[0])*len(pairs[1]))


def _witness(p,r,w,frames,positive):
    vals=_values(p,r.claims,w); actual=all(_satisfied(c,v) for c,v in zip(r.claims,vals))
    if actual!=positive: raise AssertionError('quantitative witness disagrees with local court')
    return dict(frames=frames,outcome_variables=p.cells,witness=w,values=vals)


def assess_projected(g,rs,projected,roles,n,prep,proof,*,signature_cap=4096,allocation_cap=1000,pair_cap=256):
    pairs,meta=completions(g,projected,roles,n,signature_cap=signature_cap,allocation_cap=allocation_cap,pair_cap=pair_cap)
    if pairs is None: return dict(status='HELD',**meta)
    return assess_pairs(rs,pairs,meta,lambda fs:_problem(g,*fs,roles,n,prep),proof)


def assess_pairs(rs,pairs,meta,make_problem,proof,*,grade='EXACT_PARTIAL_CONTEXT_QUANTITATIVE_COMPLETIONS_NOT_SOURCE_AUTHORITY'):
    """Aggregate exact local courts over an independently justified completion cover."""
    budget=proof.get('query_cap',4096); queries=0; local=[]; positives={}; negatives={}; seen={r.name:[] for r in rs}
    for frames in product(*pairs):
        if queries>=budget: break
        p,m=make_problem(frames)
        if p is None:
            local.append(dict(frames=frames,status='HELD',reason=m['reason']))
            for r in rs: seen[r.name].append('HELD')
            continue
        q=classify(p,rs,**{**proof,'query_cap':budget-queries}); queries+=q['queries']
        local.append(dict(frames=frames,assessment=q))
        for r,label,yes,no in q['classification']:
            seen[r.name].append(label)
            if yes['status']=='FEASIBLE' and r.name not in positives:
                positives[r.name]=_witness(p,r,yes['witness'],frames,True)
            if r.name not in negatives:
                if yes['status']=='INFEASIBLE': negatives[r.name]=_witness(p,r,(0,)*len(p.bounds),frames,False)
                else:
                    neg=next((q for q in no if q['status']=='FEASIBLE'),None)
                    if neg is not None: negatives[r.name]=_witness(p,r,neg['witness'],frames,False)
        # Full census remains explicit. Contingency does not need exclusions
        # for the other assignments, so no need to exhaust a remaining menu.
        if len(positives)==len(negatives)==len(rs): break
    total=meta['pairs']; visited=len(local); out=[]
    for r in rs:
        s=seen[r.name]; y=positives.get(r.name); z=negatives.get(r.name)
        if y is not None and z is not None: label='CONTINGENT'
        elif visited==total and all(v=='NECESSARY' for v in s): label='NECESSARY'
        elif visited==total and all(v=='IMPOSSIBLE' for v in s): label='IMPOSSIBLE'
        else: label='HELD'
        out.append((r,label,y,z))
    return dict(status='HELD' if any(s=='HELD' for _,s,_,_ in out) else 'ASSESSED',classification=tuple(out),local=tuple(local),queries=queries,
                visited=visited,unvisited=total-visited,**meta,grade=grade)


def assess(frozen,names,left,right,axes,*,left_n,right_n,prepare_options=None,proof_options=None,signature_cap=4096,allocation_cap=1000,pair_cap=256):
    g,names,prep,proof,rs=_premises(frozen,names,prepare_options,proof_options)
    roles=g.contexts+(g.parent.exposure,g.parent.outcome); d=dict(g.domains); axes=tuple(axes)
    if len(set(axes))!=len(axes) or not set(roles)<=set(axes): raise ValueError('exact projection axes required')
    n=(left_n,right_n); data=(_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n))
    return assess_projected(g,rs,data,roles,n,prep,proof,signature_cap=signature_cap,allocation_cap=allocation_cap,pair_cap=pair_cap)
