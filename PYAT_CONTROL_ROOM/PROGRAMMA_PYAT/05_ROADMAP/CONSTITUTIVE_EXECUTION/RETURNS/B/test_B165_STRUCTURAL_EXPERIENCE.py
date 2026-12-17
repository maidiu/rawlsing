from dataclasses import replace
from itertools import product
import hashlib
import json
import random
import pytest
from B164_STRUCTURAL_RECEIVING import Result, _bind, _contract
from B165_STRUCTURAL_EXPERIENCE import Alignment, _merge, _build
from test_B164_STRUCTURAL_RECEIVING import fixture


def result(p, r, labels, ident, subset=None):
    if subset:
        r = replace(r, experiments=subset, bindings=tuple(b for b in r.bindings if b.experiment in subset))
    r = replace(r, observation_pin='observation '+ident)
    readings = _bind(p, r, labels, (*r.bindings,r), ValueError)
    c, live, status = _contract(p.outcome_support, readings)
    return Result(r, readings, c, live, status, 'conditional', ident)


def merge(p, rs):
    a = Alignment(p.identity, tuple(r.identity for r in rs), 'independently qualified matched experiment units')
    return _merge(p, rs, a, (a,), ValueError)


def test_separate_single_arm_receipts_can_jointly_discriminate_only_after_alignment():
    p,r,_=fixture()
    a=result(p,r,{'low receipt':'SUPPORTED_ONLY'},'a',('low',))
    b=result(p,r,{'high receipt':'COUNTERSUPPORTED_ONLY'},'b',('high',))
    assert len(a.surviving)==len(b.surviving)==2
    cells, (_, live, status)=merge(p,(a,b))
    assert live==('switch',) and status=='ONE_REMAINING_WITHIN_DESIGN'
    assert [x[4] for x in cells]==['SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY']
    assert cells[0][5][0][1]=='observation a'


def test_conflicting_new_receipt_reopens_narrowed_rival_set():
    p,r,_=fixture()
    a=result(p,r,{'low receipt':'SUPPORTED_ONLY','high receipt':'COUNTERSUPPORTED_ONLY'},'a')
    b=result(p,r,{'high receipt':'SUPPORTED_ONLY'},'b',('high',))
    cells, (_,live,status)=merge(p,(a,b))
    assert a.surviving==('switch',) and live==('same','switch')
    assert status=='MULTIPLE_REMAIN_WITHIN_DESIGN' and cells[1][4]=='CONFLICTED'
    assert tuple(x[0] for x in cells[1][5])==('a','b')


def test_unresolved_reading_does_not_erase_exclusive_reading():
    p,r,_=fixture()
    a=result(p,r,{'low receipt':'SUPPORTED_ONLY','high receipt':'UNRESOLVED'},'a')
    b=result(p,r,{'low receipt':'UNRESOLVED','high receipt':'SUPPORTED_ONLY'},'b')
    cells,(_,live,_)=merge(p,(a,b))
    assert [x[4] for x in cells]==['SUPPORTED_ONLY','SUPPORTED_ONLY'] and live==('same',)


def test_refuse_unadmitted_cross_receipt_join_duplicate_and_changed_order():
    p,r,_=fixture()
    a=result(p,r,{'low receipt':'SUPPORTED_ONLY'},'a',('low',))
    b=result(p,r,{'high receipt':'COUNTERSUPPORTED_ONLY'},'b',('high',))
    al=Alignment(p.identity,('a','b'),'matched')
    with pytest.raises(ValueError):_merge(p,(a,b),al,(),ValueError)
    with pytest.raises(ValueError):_merge(p,(b,a),al,(al,),ValueError)
    dup=replace(al,results=('a','a'))
    with pytest.raises(ValueError):_merge(p,(a,a),dup,(dup,),ValueError)
    foreign=replace(b,receipt=replace(b.receipt,plan='foreign'))
    with pytest.raises(ValueError):_merge(p,(a,foreign),al,(al,),ValueError)


def test_100_random_grade_joins_and_retained_predecessor():
    p,r,_=fixture();rng=random.Random(165)
    grades=('UNRESOLVED','SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY','CONFLICTED')
    for _ in range(100):
        samples=tuple((rng.choice(grades),rng.choice(grades)) for i in range(4))
        rs=tuple(result(p,r,dict(zip(('low receipt','high receipt'),v)),str(i)) for i,v in enumerate(samples))
        cells,(_,live,_)=merge(p,rs)
        expected=tuple(grades[int(any(v[j] in (grades[1],grades[3]) for v in samples))+2*int(any(v[j] in (grades[2],grades[3]) for v in samples))] for j in range(2))
        assert tuple(c[4] for c in cells)==expected
        def compatible(vec):return all(g in (grades[0],grades[3]) or vec[j][0]==(g==grades[1]) for j,g in enumerate(expected))
        assert live==tuple(n for n,_,rows in p.outcome_support if any(compatible(v) for v,w in rows))
    a=Alignment(p.identity,tuple(r.identity for r in rs),'matched')
    digest=lambda obj:hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
    e=_build(p,rs,a,(a,),ValueError,digest,None)
    successor=_build(p,rs,a,(a,),ValueError,digest,e.identity)
    assert e.identity!=successor.identity and successor.predecessor==e.identity
