"""Constructive contingency with exact count-allocation witnesses.

Do not enumerate every assignment of an unresolved cohort. Search a bounded
menu of corners and balanced allocations; verify explicit conservation and
opposing outcomes directly. No universal or exclusion conclusion follows
from this search, even if its finite menu is exhausted.
"""
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from math import prod
from json import dumps
from B91_REFINEMENT_POLICY_REPLAY import _material
from B99_FROZEN_QUANTITATIVE_BANDS import _problem
from B105_PARTIAL_QUANTITATIVE_LAWS import _canonical,_key
from B110_PARTIAL_ASSESSMENT_RECEIPTS import _prepare as partial_prepare,valid_witness
from B98_QUANTITATIVE_RIVALS import classify


@dataclass(frozen=True)
class AllocationWitnessReceipt:
    digest: str
    labels: tuple
    assignments: tuple
    witnesses: tuple


def _prepare(frozen,names,left,right,axes,*,left_n,right_n,prepare_options=None,proof_options=None,signature_cap=4096,corner_cap=16,pair_cap=64):
    if any(type(x) is not int or x<1 for x in (signature_cap,corner_cap,pair_cap)):raise ValueError('positive constructive search caps required')
    g,rs,data,roles,n,prep,proof,_,base=partial_prepare(frozen,names,left,right,axes,left_n=left_n,right_n=right_n,prepare_options=prepare_options,proof_options=proof_options)
    digest=sha256(dumps(_material(('B111',base,signature_cap,corner_cap,pair_cap)),separators=(',',':')).encode()).hexdigest()
    return g,rs,data,roles,n,prep,proof,signature_cap,corner_cap,pair_cap,digest


def apply_allocation(data,allocation,roles,domains,outcome,*,signature_cap):
    """Check each original cell separately, with no allocation enumeration.

    Unknown outcome cells remain unknown until the bounded-integer witness
    is applied. No observed conditioning value may be altered.
    """
    rows=_canonical(data.items());out={};work=0
    if type(allocation) is not tuple or len(allocation)!=len(rows):raise ValueError('incomplete original-cell allocation')
    for (source,n),entries in zip(rows,allocation):
        if type(entries) is not tuple or not entries:raise ValueError('empty original-cell allocation')
        work+=len(entries)
        if work>signature_cap:raise ValueError('allocation witness signature cap')
        if any(type(z) is not tuple or len(z)!=2 or type(z[0]) is not tuple or len(z[0])!=len(roles) or type(z[1]) is not int or z[1]<=0 for z in entries):raise ValueError('invalid count allocation entry')
        if entries!=_canonical(entries) or len({v for v,_ in entries})!=len(entries) or sum(c for _,c in entries)!=n:raise ValueError('original-cell count conservation failed')
        for target,c in entries:
            for a,x,y in zip(roles,source,target):
                if x is None and a!=outcome:
                    if type(y) not in (int,str) or y not in domains[a]:raise ValueError('unmapped conditioning assignment')
                elif type(x) is not type(y) or x!=y:raise ValueError('observed cell or unknown outcome changed')
            out[target]=out.get(target,0)+c
    return _canonical(out.items())


def _corners(data,roles,domains,outcome,signature_cap,corner_cap):
    groups=[];work=0
    for row,n in _canonical(data.items()):
        options=tuple(domains[a] if x is None and a!=outcome else (x,) for a,x in zip(roles,row));work+=prod(map(len,options))
        if work>signature_cap:return (),dict(reason='SIGNATURE_CAP',signatures=work)
        groups.append((tuple(sorted(product(*options),key=_key)),n))
    baseline=tuple(((keys[0],n),) for keys,n in groups);found={baseline:None}
    def add(v):
        if len(found)<corner_cap:found.setdefault(tuple(v),None)
    # Interleave single-cell extreme and balanced perturbations before the
    # Cartesian corner tail. Counts are integers, never expanded into rows.
    for i,(keys,n) in enumerate(groups):
        if len(found)>=corner_cap:break
        if len(keys)>1:
            q,r=divmod(n,len(keys));entries=tuple((k,q+(j<r)) for j,k in enumerate(keys) if q+(j<r))
            v=list(baseline);v[i]=entries;add(v)
            for key in keys[1:]:
                if len(found)>=corner_cap:break
                v=list(baseline);v[i]=((key,n),);add(v)
    # Joint corner allocations can expose interactions missed by a single
    # cell perturbation. The explicit candidate cap is not an exact census.
    if len(found)<corner_cap:
        for choice in product(*(keys for keys,_ in groups)):
            add(tuple(((k,n),) for k,(_,n) in zip(choice,groups)))
            if len(found)>=corner_cap:break
    return tuple(found),dict(signatures=work,candidates=len(found),corner_space=prod(len(keys) for keys,_ in groups))


def _pairs(a,b,cap):
    seen=0
    for d in range(len(a)+len(b)-1):
        for i in range(max(0,d-len(b)+1),min(len(a)-1,d)+1):
            if seen>=cap:return
            seen+=1;yield a[i],b[d-i]


def _problem_for(g,data,roles,n,prep,signature_cap,pair):
    if type(pair) is not tuple or len(pair)!=2:raise ValueError('two allocation frames required')
    d=dict(g.domains);y=g.parent.outcome
    frames=tuple(apply_allocation(f,a,roles,d,y,signature_cap=signature_cap) for f,a in zip(data,pair))
    return _problem(g,*frames,roles,n,prep)


def discover(frozen,names,left,right,axes,**options):
    prepared=_prepare(frozen,names,left,right,axes,**options)
    g,rs,data,roles,n,prep,proof,sig,corner,pair_cap,digest=prepared
    candidates=tuple(_corners(f,roles,dict(g.domains),g.parent.outcome,sig,corner) for f in data)
    if any(not v[0] for v in candidates):return dict(status='HELD',reason='SIGNATURE_CAP',census=tuple(v[1] for v in candidates))
    yes={};no={};queries=0;visited=0;budget=proof.get('query_cap',4096);work=proof.get('work_cap',1000000)
    for pair in _pairs(candidates[0][0],candidates[1][0],pair_cap):
        if queries>=budget:break
        visited+=1;p,m=_problem_for(g,data,roles,n,prep,sig,pair)
        if p is None:continue
        outstanding=tuple(r for r in rs if r.name not in yes or r.name not in no)
        q=classify(p,outstanding,**{**proof,'query_cap':budget-queries});queries+=q['queries']
        for r,s,y,ns in q['classification']:
            if y['status']=='FEASIBLE' and r.name not in yes and valid_witness(p,r,y['witness'],True,work_cap=work):yes[r.name]=(pair,y['witness'])
            if r.name not in no:
                w=(0,)*len(p.bounds) if y['status']=='INFEASIBLE' else next((z['witness'] for z in ns if z['status']=='FEASIBLE'),None)
                if w is not None and valid_witness(p,r,w,False,work_cap=work):no[r.name]=(pair,w)
        if all(r.name in yes and r.name in no for r in rs):break
    labels=tuple((r.name,'CONTINGENT' if r.name in yes and r.name in no else 'HELD') for r in rs);assignments=[];index={}
    def pack(item):
        pair,w=item
        if pair not in index:index[pair]=len(assignments);assignments.append(pair)
        return index[pair],w
    witnesses=tuple((name,pack(yes[name]),pack(no[name])) for name,label in labels if label=='CONTINGENT')
    c=AllocationWitnessReceipt(digest,labels,tuple(assignments),witnesses)
    if witnesses and _verify(c,prepared)!=labels:raise ValueError('generated allocation witnesses did not replay')
    return dict(status=('VERIFIED' if all(s=='CONTINGENT' for _,s in labels) else 'PARTIALLY_VERIFIED') if witnesses else 'HELD',labels=labels,receipt=c if witnesses else None,visited=visited,queries=queries,census=tuple(v[1] for v in candidates),grade='CONSTRUCTIVE_CONTINGENCY_NOT_EXHAUSTIVE_OR_SOURCE_AUTHORITY')


def _verify(c,prepared):
    g,rs,data,roles,n,prep,proof,sig,corner,pair_cap,digest=prepared
    if type(c) is not AllocationWitnessReceipt or c.digest!=digest or type(c.labels) is not tuple or type(c.assignments) is not tuple or type(c.witnesses) is not tuple:return None
    if len(c.labels)!=len(rs) or any(type(z) is not tuple or len(z)!=2 or z[0]!=r.name or z[1] not in ('CONTINGENT','HELD') for r,z in zip(rs,c.labels)):return None
    if not c.witnesses or not 1<=len(c.assignments)<=pair_cap or len(set(c.assignments))!=len(c.assignments):return None
    contingent=tuple(r for r,(_,s) in zip(rs,c.labels) if s=='CONTINGENT')
    if len(c.witnesses)!=len(contingent):return None
    cache={};used=set();work=proof.get('work_cap',1000000)
    def check(r,item,positive):
        if type(item) is not tuple or len(item)!=2:return False
        i,w=item
        if type(i) is not int or not 0<=i<len(c.assignments):return False
        if i not in cache:cache[i]=_problem_for(g,data,roles,n,prep,sig,c.assignments[i])[0]
        p=cache[i];used.add(i)
        return p is not None and valid_witness(p,r,w,positive,work_cap=work)
    for r,v in zip(contingent,c.witnesses):
        if type(v) is not tuple or len(v)!=3 or v[0]!=r.name or not check(r,v[1],True) or not check(r,v[2],False):return None
    return c.labels if used==set(range(len(c.assignments))) else None


def verify(c,frozen,names,left,right,axes,**options):
    try:return _verify(c,_prepare(frozen,names,left,right,axes,**options))
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError,RecursionError):return None
