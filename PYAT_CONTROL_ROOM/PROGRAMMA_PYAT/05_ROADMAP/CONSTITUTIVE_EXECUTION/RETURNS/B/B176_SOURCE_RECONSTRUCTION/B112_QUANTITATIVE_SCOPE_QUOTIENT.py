"""Exact scope-signature quotient for partial quantitative assessments.

A signature records membership in every frozen local scope, exposure arm,
and observed positive/negative/unknown outcome. All rows with the same
possible signature set may share aggregate allocation counts. For any such
aggregate allocation, distributing its column totals over original row
sizes is possible because each row admits each signature in the group.
Unknown outcome counts remain bounded integer variables. Representative rows
are computational encodings of signatures, NOT observed or imputed people.
"""
from hashlib import sha256
from itertools import product
from math import prod,comb
from json import dumps
from B91_REFINEMENT_POLICY_REPLAY import _material
from B81_PARTIAL_CONTEXT_TRANSFER import _enumerate
from B105_PARTIAL_QUANTITATIVE_LAWS import _canonical,_key,assess_pairs
from B110_PARTIAL_ASSESSMENT_RECEIPTS import _prepare as partial_prepare,extract_cover,verify_cover
from B99_FROZEN_QUANTITATIVE_BANDS import _problem
from B88_JOINT_CONTEXT_CONCLUSIONS import _validate

GRADE='EXACT_SCOPE_SIGNATURE_QUOTIENT_NOT_OBSERVED_ROW_COMPLETIONS_OR_SOURCE_AUTHORITY'


def _signature_frame(g,data,roles,total,signature_cap,allocation_cap):
    d=dict(g.domains);p=g.parent;xi=roles.index(p.exposure);yi=roles.index(p.outcome)
    conditions=tuple(tuple((roles.index(a),v) for a,v in s.condition) for s in g.scopes)
    relevant={i:set() for i in range(len(roles))}
    for c in conditions:
        for i,v in c:relevant[i].add(v)
    # Every omitted value has the same truth vector for all equality
    # predicates on that role. Use one representative of that complement.
    choices={}
    for i,a in enumerate(roles):
        dom=d[a]
        if i==xi:choices[i]=dom
        elif i==yi:choices[i]=(None,)
        else:
            exact=tuple(v for v in dom if v in relevant[i]);other=next((v for v in dom if v not in relevant[i]),None)
            choices[i]=exact+(() if other is None else (other,))
    positive=set(p.positive);outcomes={True:next(v for v in d[p.outcome] if v in positive),False:next(v for v in d[p.outcome] if v not in positive)}
    # Normalize known values on an axis only when every scope distinguishes
    # them identically. The representative is still in the declared domain.
    def options(row):
        out=[]
        for i,(a,v) in enumerate(zip(roles,row)):
            if i==yi:out.append((None if v is None else outcomes[v in positive],))
            elif i==xi:out.append(choices[i] if v is None else (v,))
            elif v is None:out.append(choices[i])
            elif v in relevant[i]:out.append((v,))
            else:out.append((next(x for x in choices[i] if x not in relevant[i]),))
        return tuple(out)
    def signature(row):
        return tuple(int(all(row[i]==v for i,v in c)) for c in conditions)+(int(row[xi] in p.exposed),None if row[yi] is None else int(row[yi] in positive))
    groups={};reps={};work=0
    for row,n in _canonical(data.items()):
        opts=options(row);work+=prod(map(len,opts))
        if work>signature_cap:return None,dict(reason='SIGNATURE_CAP',signature_work=work)
        ss=set()
        for r in product(*opts):
            sig=signature(r);ss.add(sig)
            if sig not in reps or _key(r)<_key(reps[sig]):reps[sig]=r
        key=tuple(sorted(ss,key=_key));groups[key]=groups.get(key,0)+n
    if sum(groups.values())!=total:raise ValueError('quotient lost eligible count')
    grouped=tuple(sorted(groups.items(),key=lambda v:_key(v[0])));allocations=1
    for ss,n in grouped:
        allocations*=comb(n+len(ss)-1,len(ss)-1)
        if allocations>allocation_cap:return None,dict(reason='ALLOCATION_CAP',allocations=allocations,signature_work=work,groups=len(grouped))
    return (grouped,reps),dict(signature_work=work,allocations=allocations,groups=len(grouped),signatures=len(reps),source_cells=len(data))


def quotient(g,data,roles,n,*,signature_cap=4096,allocation_cap=1000,pair_cap=256):
    if any(type(v) is not int or v<1 for v in (signature_cap,allocation_cap,pair_cap)):raise ValueError('positive quotient caps required')
    p=g.parent
    checked=_validate(data[0].items(),data[1].items(),roles,g.contexts,p.exposure,p.outcome,dict(g.domains),p.exposed,p.positive,g.scopes,g.rivals,left_n=n[0],right_n=n[1],scope_cap=g.scope_cap,rival_cap=g.rival_budget)
    roles=checked[0];data=checked[-1]
    a=tuple(_signature_frame(g,f,roles,total,signature_cap,allocation_cap) for f,total in zip(data,n));meta=tuple(v[1] for v in a)
    if any(v[0] is None for v in a):return None,dict(reason='FRAME_CAP',census=meta)
    if prod(v['allocations'] for v in meta)>pair_cap:return None,dict(reason='PAIR_CAP',census=meta)
    try:
        pairs=tuple(tuple(sorted((_canonical((reps[sig],c) for sig,c in frame) for frame in _enumerate(groups)),key=_key)) for (groups,reps),_ in a)
    except RecursionError:return None,dict(reason='ALLOCATION_RECURSION_CAP',census=meta)
    return pairs,dict(census=meta,distinct_frames=tuple(map(len,pairs)),pairs=prod(map(len,pairs)))


def _prepare(frozen,names,left,right,axes,**options):
    g,rs,data,roles,n,prep,proof,alloc,base=partial_prepare(frozen,names,left,right,axes,**options)
    digest=sha256(dumps(_material(('B112',base)),separators=(',',':')).encode()).hexdigest()
    pairs,meta=quotient(g,data,roles,n,**alloc)
    return g,rs,roles,n,prep,proof,digest,pairs,meta


def certify_counts(frozen,names,left,right,axes,**options):
    g,rs,roles,n,prep,proof,digest,pairs,meta=_prepare(frozen,names,left,right,axes,**options)
    if pairs is None:return dict(status='HELD',**meta,grade=GRADE)
    make=lambda fs:_problem(g,*fs,roles,n,prep);q=assess_pairs(rs,pairs,meta,make,proof,grade=GRADE)
    if all(s=='HELD' for _,s,_,_ in q['classification']):return dict(status='HELD',assessment=q,grade=GRADE)
    frames=tuple(product(*pairs));c=extract_cover(q,rs,frames,make,digest);labels=verify_cover(c,rs,frames,make,proof,digest)
    if labels is None:raise ValueError('generated quotient proof did not replay')
    return dict(status='PARTIALLY_VERIFIED' if any(s=='HELD' for _,s in labels) else 'VERIFIED',labels=labels,receipt=c,assessment=q,grade=GRADE)


def verify(c,frozen,names,left,right,axes,**options):
    try:
        g,rs,roles,n,prep,proof,digest,pairs,_=_prepare(frozen,names,left,right,axes,**options)
        if pairs is None:return None
        return verify_cover(c,rs,tuple(product(*pairs)),lambda fs:_problem(g,*fs,roles,n,prep),proof,digest)
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError,RecursionError):return None
