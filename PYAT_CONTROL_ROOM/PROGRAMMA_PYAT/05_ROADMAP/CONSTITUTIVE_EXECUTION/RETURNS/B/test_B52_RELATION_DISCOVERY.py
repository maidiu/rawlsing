from fractions import Fraction as F
from itertools import product
import pytest
from B52_RELATION_DISCOVERY import scan


def run(rows,axes='ABXY',**kw):
    return scan(rows,tuple(axes),{a:({1},{0}) for a in axes},
                budget=kw.pop('budget',100),max_order=kw.pop('max_order',len(axes)-2),**kw)


def find(atlas,pair='AB',context='XY'):
    return next(r for r in atlas.relations if r.pair==tuple(pair) and r.context==tuple(context))


def test_pure_context_interaction_both_directions():
    rows=[((a,a^x^y,x,y),2) for a,x,y in product((0,1),repeat=3)]
    atlas=run(rows)
    r=find(atlas)
    assert r.pooled==(0,0) and r.interaction==(4,4)
    assert set(r.local)=={((0,0),(1,1)),((0,1),(-1,-1)),((1,0),(-1,-1)),((1,1),(1,1))}
    assert all(find(atlas,context=x).interaction==(0,0) for x in 'XY')
    assert all(base==(0,0) for _,_,_,base,_ in r.edges)
    assert {v.kind for v in r.rivals}=={'SIGN_FRACTURE','HETEROGENEITY','HIGHER_ORDER'}
    assert sum(n for _,n in atlas.remaining_by_order)==0


def test_simpson_both_denominators_and_minority():
    rows=[((a,b,x),n) for x,t in enumerate(((8,1,1,0),(0,1,1,8)))
          for (a,b),n in zip(product((0,1),repeat=2),t)]
    r=find(run(rows,'ABX'),context='X')
    assert r.pooled==(F(4,5)-F(1,5),)*2
    assert r.local==(((0,),(F(-1,9),F(-1,9))),((1,),(F(-1,9),F(-1,9))))
    assert sum(v.kind=='POOLED_REVERSAL' for v in r.rivals)==2
    assert ('forward',(0,),0,1,1,9) in r.minorities


def test_undefined_arm_and_no_false_higher_order():
    rows=[((a,a^x^y,x,y),1) for a,x,y in product((0,1),repeat=3) if (a,x,y)!=(1,1,1)]
    r=find(run(rows))
    assert r.interaction==(None,None)
    assert all(v.kind!='HIGHER_ORDER' for v in r.rivals)
    assert dict(r.local)[(1,1)]==(None,None)


def test_budget_interleaves_and_counts_unsearched_orders():
    rows=[((a,a^x^y,x,y),1) for a,x,y in product((0,1),repeat=3)]
    atlas=run(rows,budget=3)
    assert atlas.visited_by_order==((0,1),(1,1),(2,1))
    assert atlas.remaining_by_order==((0,5),(1,11),(2,5))
    assert atlas.row_passes==24
    with pytest.raises(ValueError,match='bounded search'):
        run(rows,cell_budget=15)
    assert run(rows,budget=100,max_order=0).remaining_by_order==((0,0),(1,12),(2,6))


def test_asymmetry_counts_and_invalid_states():
    rows=[((a,b),n) for (a,b),n in zip(product((0,1),repeat=2),(8,2,1,3))]
    r=find(run(rows,'AB'),context='')
    assert r.pooled==(F(11,20),F(22,45))
    with pytest.raises(ValueError,match='unclassified'):
        run([((0,2),1)],'AB')
    with pytest.raises(ValueError,match='count cell'):
        run([((0,1),True)],'AB')


def test_actual_retained_study_parity(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire
    from mastra.test_cycle import study
    from B52_RELATION_DISCOVERY import discover_study
    e=acquire(tmp_path,'ALIGNED'); s=study(e)
    p=s.learn('XWYZ'); e['path'].unlink()
    a=discover_study(s,p.axes,budget=100,max_order=2)
    r=find(a['atlas'],'YZ','XW')
    assert a['receipt']==p.receipt.ref and a['atlas'].cases==16
    assert r.interaction==(4,4) and r.pooled==(0,0)
    assert s.calls==0
