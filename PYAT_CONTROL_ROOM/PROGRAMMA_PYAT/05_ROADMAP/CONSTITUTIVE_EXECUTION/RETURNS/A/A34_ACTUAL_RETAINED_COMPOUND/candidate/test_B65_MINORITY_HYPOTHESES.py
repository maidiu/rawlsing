from fractions import Fraction as F
from itertools import product
from B65_MINORITY_HYPOTHESES import search


def rows(flip=()):
    return [((a,b,c^int(k in flip),k),10) for a,b,k in product(range(2),range(2),range(4)) for c in [a^b]]


def run(rs,**kw):
    opts=dict(event_order=3,event_budget=20,nominations=8,order=0,scope_budget=0,partition_budget=3,forest_budget=3,minority=F(1,4))
    opts.update(kw)
    return search(rs,('A','B','C','K'),('A','B','C'),(),('K',),{**{a:range(2) for a in 'ABC'},'K':range(4)},**opts)


def test_parity_minority_contradictions_and_exact_losses():
    out=run(rows()); assert out['event_visited']==20 and out['event_unvisited']==0
    for fold in out['folds']:
        assert len(fold['nominees'])==8 and all(len(x['event'])==3 for x in fold['nominees'])
        assert all(x['status']=='REPLICATED_DIRECTION' for x in fold['nominees'])
        assert all(x['held'][6]<x['held'][5] for x in fold['nominees'])
    assert len(out['repeated'])==8 and all(v[-2:]==(4,4) for _,_,v in out['repeated'])


def test_outer_adverse_unchanged_training_nominations():
    a,b=run(rows()),run(rows((3,)))
    x,y=a['folds'][3],b['folds'][3]
    assert x['rival']==y['rival'] and x['scope']==y['scope']
    assert [(v['event'],v['training']) for v in x['nominees']]==[(v['event'],v['training']) for v in y['nominees']]
    assert all(v['status']=='REVERSED_DIRECTION' for v in y['nominees'])


def test_cap_and_zero_nomination():
    out=run(rows(),event_budget=5,nominations=0)
    assert out['event_visited']==5 and out['event_unvisited']==15
    assert all(not f['nominees'] for f in out['folds'])


def test_no_residual_independent_complete_cells():
    rs=[((a,b,c,k),10) for a,b,c,k in product(range(2),range(2),range(2),range(4))]
    out=run(rs); assert all(not f['nominees'] for f in out['folds'])


def test_support_hold_not_silent():
    out=run(rows(),min_support=1000)
    assert all(f['support_held']==20 and not f['nominees'] for f in out['folds'])


def test_event_work_cap_refuses_search():
    import pytest
    with pytest.raises(ValueError,match='event work cap'):
        run(rows(),event_work_cap=1)
