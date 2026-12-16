"""Originate stable magnitude bands on a predeclared calibration grid.

One common completion law supplies exact affine extrema. Each leave-block-out
fold nominates a band without its held block; only stable supported nominations
survive. A distinct later pair tests the entire band and its alternatives.
Grid/tolerances and block identities are premises, not scientific authority.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations,zip_longest
from json import dumps
from B78_COMPOSITION_TRANSFER import Interval
from B82_CONTEXT_INQUIRY import _counts
from B86_FROZEN_CONTEXT_LAWS import _frames
from B89_REFINEMENT_RIVALS import Grammar,compile
from B91_REFINEMENT_POLICY_REPLAY import _material
from B92_FIXED_DENOMINATOR_FEASIBILITY import prepare
from B98_QUANTITATIVE_RIVALS import Claim,Rival,_term,classify


@dataclass(frozen=True)
class Band:
    weights: tuple
    interval: Interval
    folds: tuple


@dataclass(frozen=True)
class FrozenBands:
    grammar: Grammar
    calibration_frames: tuple
    digest: str
    grid: tuple
    bands: tuple


def _check(g,names,extra=()):
    if type(g) is not Grammar or compile(g.parent,g.refinements,scope_cap=g.scope_cap,rival_budget=g.rival_budget).get('grammar')!=g:
        raise ValueError('exact frozen scope grammar required')
    names=_frames(names); used=set(g.parent.frames)|set(extra)
    for r in g.refinements: used.update(r.revision_frames)
    if set(names)&used: raise ValueError('separate declared comparison pair required')
    return names


def _problem(g,left,right,axes,n,caps):
    p=g.parent
    return prepare(left,right,axes,g.contexts,p.exposure,p.outcome,dict(g.domains),p.exposed,p.positive,
        g.scopes,g.rivals,left_n=n[0],right_n=n[1],scope_cap=g.scope_cap,rival_cap=g.rival_budget,**caps)


def _range(p,w):
    t=_term(p,Claim(w,'DEFINED'))
    if t is None: return None
    b,c=t; ends=tuple(x*n for x,n in zip(c,p.bounds))
    return Interval(b+sum(min(F(),v) for v in ends),b+sum(max(F(),v) for v in ends))


def _band(interval,grid):
    if interval is None: return None
    lo=tuple(v for v in grid if v<=interval.low); hi=tuple(v for v in grid if v>=interval.high)
    return Interval(lo[-1],hi[0]) if lo and hi else None


def _covers(a,b): return a is not None and b is not None and a.low<=b.low<=b.high<=a.high


def _caps(caps):
    caps=dict(caps or {})
    if set(caps)-{'variable_cap','compile_cap'} or any(type(n) is not int or n<1 for n in caps.values()): raise ValueError('exact positive preparation limits required')
    return caps


def calibrate(g,names,left,right,axes,block,block_domain,grid,*,left_n,right_n,candidate_cap=64,block_cap=32,work_cap=1000000,prepare_options=None):
    names=_check(g,names); axes=tuple(axes); roles=g.contexts+(g.parent.exposure,g.parent.outcome); d=dict(g.domains)
    if (type(block) is not str or block in roles or block not in axes or len(set(axes))!=len(axes) or not set(roles)<=set(axes)
        or type(block_domain) is not tuple or len(set(block_domain))!=len(block_domain) or any(type(v) not in (int,str) for v in block_domain)
        or type(grid) is not tuple or len(grid)<2 or any(type(v) is not F for v in grid) or tuple(sorted(set(grid)))!=grid
        or any(type(v) is not int or v<1 for v in (candidate_cap,block_cap,work_cap))): raise ValueError('bounded calibration grammar required')
    caps=_caps(prepare_options); data=(_counts(left,axes,roles+(block,),dict(d,**{block:block_domain}),left_n),_counts(right,axes,roles+(block,),dict(d,**{block:block_domain}),right_n))
    blocks=tuple(k for k in block_domain if any(r[-1]==k for f in data for r in f))
    if any(r[-1] is None for f in data for r in f): raise ValueError('observed calibration block required')
    if len(blocks)<2: raise ValueError('at least two calibration blocks required')
    if len(blocks)>block_cap: return dict(status='HELD',reason='BLOCK_CAP',frozen=None)
    def prep(predicate):
        fs=tuple(tuple((r[:-1],n) for r,n in f.items() if predicate(r[-1])) for f in data)
        ns=tuple(sum(n for _,n in f) for f in fs)
        if not all(ns): return None,dict(reason='ABSENT_FRAME_IN_BLOCK')
        return _problem(g,*fs,roles,ns,caps)
    full,meta=prep(lambda k:True)
    if full is None: return dict(status='HELD',reason=meta['reason'],frozen=None)
    folds=[]
    for k in blocks:
        a,am=prep(lambda v:v!=k); b,bm=prep(lambda v:v==k)
        if a is None or b is None: return dict(status='HELD',reason='BLOCK_PREPARATION',block=k,details=(am,bm),frozen=None)
        folds.append((k,a,b))
    single=(((i,F(1)),) for i in range(len(g.scopes)))
    pairs=(((i,F(1)),(j,F(-1))) for i,j in combinations(range(len(g.scopes)),2))
    seen=[0,0]; bands=[]; held=[]; work=0
    for pair in zip_longest(single,pairs):
        for index,w in enumerate(pair):
            if w is None or sum(seen)>=candidate_cap: continue
            seen[index]+=1
            effort=len(w)*(1+len(full.bounds)+sum(2+len(a.bounds)+len(b.bounds) for _,a,b in folds))
            if work+effort>work_cap: held.append((w,'WORK_CAP')); continue
            work+=effort; fr=tuple((k,_band(_range(a,w),grid),_range(b,w)) for k,a,b in folds)
            band=fr[0][1]
            if band is None or any(x!=band or not _covers(band,y) for _,x,y in fr) or not _covers(band,_range(full,w)):
                held.append((w,'UNSTABLE_OR_UNSUPPORTED_BAND')); continue
            # A band containing the entire theoretical range is not discovery.
            limit=2*sum(abs(v) for _,v in w)
            if band.low<=-limit and band.high>=limit: held.append((w,'UNINFORMATIVE_BAND')); continue
            bands.append(Band(w,band,fr))
        if sum(seen)>=candidate_cap: break
    totals=(len(g.scopes),len(g.scopes)*(len(g.scopes)-1)//2)
    packed=tuple(tuple(sorted((dumps(r,ensure_ascii=False,separators=(',',':')),n) for r,n in f.items())) for f in data)
    digest=sha256(dumps(_material((g,names,roles,block,block_domain,grid,packed,candidate_cap,block_cap,work_cap,tuple(sorted(caps.items())))),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    frozen=FrozenBands(g,names,digest,grid,tuple(bands)) if bands else None
    return dict(status='FROZEN' if frozen else 'NO_STABLE_BAND',frozen=frozen,held=tuple(held),census=tuple((i+1,seen[i],totals[i]-seen[i]) for i in range(2)),work=work)


def rivals(frozen):
    if type(frozen) is not FrozenBands or not frozen.bands or any(type(b) is not Band for b in frozen.bands): raise ValueError('frozen quantitative bands required')
    rivals=[]
    for i,b in enumerate(frozen.bands):
        lo,hi=b.interval.low,b.interval.high
        if lo not in frozen.grid or hi not in frozen.grid: raise ValueError('band outside frozen grid')
        rivals.extend((Rival(f'band{i}:inside',(Claim(b.weights,'GE',lo),Claim(b.weights,'LE',hi))),
                       Rival(f'band{i}:below',(Claim(b.weights,'LT',lo),)),Rival(f'band{i}:above',(Claim(b.weights,'GT',hi),)),
                       Rival(f'band{i}:undefined',(Claim(b.weights,'UNDEFINED'),))))
    return tuple(rivals)


def evaluate(frozen,names,left,right,axes,*,left_n,right_n,prepare_options=None,proof_options=None):
    if type(frozen) is not FrozenBands or not frozen.bands or any(type(b) is not Band for b in frozen.bands): raise ValueError('frozen quantitative bands required')
    g=frozen.grammar; names=_check(g,names,frozen.calibration_frames); caps=_caps(prepare_options)
    p,meta=_problem(g,left,right,axes,(left_n,right_n),caps)
    if p is None: return dict(status='HELD',reason=meta['reason'],frozen=frozen)
    result=classify(p,rivals(frozen),**dict(proof_options or {}))
    return dict(status=result['status'],assessment=result,frozen=frozen,frames=names,grade='FROZEN_QUANTITATIVE_BANDS_NOT_CAUSAL_OR_EXTERNAL_SAMPLING_AUTHORITY')
