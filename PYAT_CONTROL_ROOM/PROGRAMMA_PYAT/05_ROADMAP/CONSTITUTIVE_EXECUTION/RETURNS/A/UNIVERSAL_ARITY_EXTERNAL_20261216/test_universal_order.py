"""A112 B131 pure planning court; all fixtures are generated, not source evidence."""
from itertools import combinations, product
from math import comb
import random
import pytest
from B131_HIGHER_ORDER_DISCOVERY import plan, unrank, scan
from B131_preimage import plan as previous

# These roles are arbitrary names, not a system ontology or a survey instrument.
AXES = ('water_custody', 'seasonal_access', 'care_rotation', 'customary_claim',
        'repair_collective', 'meeting_voice', 'seed_exchange', 'archive_use')

def scenario(n):
    axes = AXES[:n]
    return axes, tuple(combinations(axes,n-1)), {a:('0','1') for a in axes}

def row(report, order):
    return next(r for r in report if r['order']==order)

@pytest.mark.parametrize('n', [6,7,8])
def test_generated_arbitrary_order_full_face_cover(n):
    axes, panels, domains = scenario(n)
    # A one-scope budget is allocated to the selected still-unvisited order.
    # Lower orders are exhausted by actual prior planning, not invented offsets.
    offsets={}
    while True:
        nominated, coverage=plan(axes,panels,domains,offsets,budget=1,max_order=n,face_cap=256)
        offsets={r['order']:r['offset'] for r in coverage}
        if nominated: break
        assert sum(r['remaining'] for r in coverage)>0
    assert nominated==((axes,tuple((face,face) for face in panels)),)
    assert row(coverage,n)['nominated']==1
    assert row(coverage,n)['remaining']==0
    # Opposite parity worlds actually have the same observed proper faces.
    even=[x for x in product((0,1),repeat=n) if sum(x)%2==0]
    odd=[x for x in product((0,1),repeat=n) if sum(x)%2==1]
    assert even!=odd
    for face in panels:
        ix=[axes.index(a) for a in face]
        assert sorted(tuple(x[i] for i in ix) for x in even)==sorted(tuple(x[i] for i in ix) for x in odd)

@pytest.mark.parametrize('n', [6,8])
def test_missing_and_observed_and_cell_cap(n):
    axes,panels,domains=scenario(n)
    budget=256
    for offered,cap,state in [(panels[:-1],256,'missing_face'),(panels+(axes,),256,'observed'),(panels,1,'held_face_cap')]:
        found, coverage=plan(axes,offered,domains,{},budget=budget,max_order=n,face_cap=cap)
        assert not any(focus==axes for focus,_ in found)
        assert row(coverage,n)[state]==1
        for r in coverage:
            assert r['attempted']==sum(r[k] for k in ('observed','missing_face','held_face_cap','nominated'))


def test_arbitrary_order_clipped_to_actual_axes_and_zero_budget():
    axes,panels,domains=scenario(8)
    a=plan(axes,panels,domains,{},budget=0,max_order=10**20,face_cap=64)
    assert a==plan(axes,panels,domains,{},budget=0,max_order=8,face_cap=64)
    assert not a[0] and all(r['attempted']==0 for r in a[1])
    assert sum(r['remaining'] for r in a[1])==sum(comb(8,k) for k in range(3,9))

@pytest.mark.parametrize('bad', [2, True, 3.5, '8', None])
def test_bad_order_refused(bad):
    axes,panels,domains=scenario(8)
    with pytest.raises(ValueError): plan(axes,panels,domains,{},budget=1,max_order=bad,face_cap=64)


def test_cursor_bounds_remain_strict():
    axes,panels,domains=scenario(8)
    for offsets in ({9:0},{8:2},{8:-1},{8:True}):
        with pytest.raises(ValueError): plan(axes,panels,domains,offsets,budget=1,max_order=8,face_cap=256)


def test_exact_old_grammar_differential():
    rng=random.Random(161216)
    cases=0
    for n in range(3,9):
        axes,_,domains=scenario(n)
        scopes=[p for k in range(2,n+1) for p in combinations(axes,k)]
        for _ in range(40):
            panels=tuple(rng.sample(scopes,rng.randint(0,min(12,len(scopes)))))
            order=rng.randint(3,5);cap=rng.choice((1,4,16,64));budget=rng.randint(0,256)
            offsets={k:rng.randint(0,comb(n,k)) for k in range(3,min(n,order)+1)}
            kw=dict(budget=budget,max_order=order,face_cap=cap)
            assert plan(axes,panels,domains,offsets,**kw)==previous(axes,panels,domains,offsets,**kw)
            cases+=1
    assert cases==240


def test_unrank_arbitrary_order():
    axes=tuple(f'role_{i}' for i in range(12))
    for k in (6,8,10,12):
        for i,expected in enumerate(combinations(axes,k)):
            assert unrank(axes,k,i)==expected
