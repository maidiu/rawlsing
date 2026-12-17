from fractions import Fraction as F
from itertools import product
import pytest
from B60_JOINT_PREDICTION import assess

AX=('A','X','Y','Z','D')
DOM={**dict.fromkeys(AX[:-1],(0,1)),'D':tuple(range(4))}

def rows(flip=()):
    return [((a,x,y,y^a^x^(d in flip),d),10) for d,a,x,y in product(range(4),range(2),range(2),range(2))]

def run(rs,**kw):
    return assess(rs,AX,('Y','Z'),('A','X'),('D',),DOM,budget=kw.pop('budget',3),max_order=kw.pop('max_order',2),**kw)


def test_joint_configuration_discovered_without_marginal_gain():
    r=run(rows()); assert r['cases']==320
    assert all(f.joint_selected==('A','X') and f.independent_selected==() for f in r['folds'])
    assert r['joint']<r['baseline']==r['independent']==F(3,4)
    assert all(all(a==b==c==F(1,2) for _,a,b,c in f.marginal) for f in r['folds'])
    assert all(sum(x[1] for x in f.outcomes)==f.n for f in r['folds'])


def test_reversed_held_joint_fails_without_selection_leak():
    a=run(rows()); b=run(rows((3,)))
    x,y=a['folds'][3],b['folds'][3]
    assert x.joint_selected==y.joint_selected and x.inner==y.inner
    assert x.joint<x.independent and y.joint>y.independent
    assert y.marginal==x.marginal


def test_multistate_outcome_and_unseen_predictor_fallback():
    dom={'A':(0,1,2),'Y':(0,1,2),'Z':(0,1),'D':tuple(range(4))}
    rs=[((a,a,(a%2),d),10) for d,a in product(range(3),range(2))]+[((2,2,0,3),20)]
    r=assess(rs,tuple(dom),('Y','Z'),('A',),('D',),dom,budget=1,max_order=1)
    f=r['folds'][3]; assert f.joint_selected==('A',) and f.unseen[0]==20
    assert f.joint==f.baseline and len(f.outcomes)==6
    assert all(x[2:] == (None,None,None) for x in f.outcomes if x[1]==0)


def test_caps_and_no_false_unsearched_order():
    r=run(rows(),budget=2)
    assert r['visited_by_order']==((1,1),(2,1)) and r['remaining_by_order']==((1,1),(2,0))
    with pytest.raises(ValueError,match='cell cap'): run(rows(),max_cells=3)
    with pytest.raises(ValueError,match='work proxy'): run(rows(),max_work=1)
    with pytest.raises(ValueError,match='unclassified'): run([((0,0,0,2,0),1)])
    with pytest.raises(ValueError,match='three positive'): run([r for r in rows() if r[0][-1]<2])


def test_no_predictor_joint_can_still_beat_factorized():
    dom={'Y':(0,1),'Z':(0,1),'D':tuple(range(4))}
    rs=[((y,y,d),10) for y,d in product(range(2),range(4))]
    r=assess(rs,tuple(dom),('Y','Z'),(),('D',),dom,budget=0,max_order=0)
    assert r['joint']==r['baseline']<r['independent']


def test_actual_retained_joint_prediction(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire
    from mastra.test_cycle import study
    from mastra.predict import cells
    from B60_JOINT_PREDICTION import assess_study
    e=acquire(tmp_path,'ALIGNED'); s=study(e); p=s.learn('XWYZ'); e['path'].unlink()
    rows=cells(s._read(p.axes)['answer']); dom={a:tuple(dict.fromkeys(r[i] for r,n in rows)) for i,a in enumerate(p.axes)}
    got=assess_study(s,p.axes,('Y','Z'),(),('X','W'),dom,budget=0,max_order=0)
    assert got['receipt']==p.receipt.ref and got['assessment']['cases']==16 and s.calls==0
    assert len(got['assessment']['folds'])==4
