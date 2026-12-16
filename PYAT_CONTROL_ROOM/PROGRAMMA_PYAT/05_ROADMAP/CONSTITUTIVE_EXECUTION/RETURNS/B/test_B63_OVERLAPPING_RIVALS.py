from fractions import Fraction as F
from itertools import product
import pytest
from B63_OVERLAPPING_RIVALS import compare,grammar,Kernel,Model

AX=('Y','Z','T','D'); DOM={**dict.fromkeys(AX[:-1],(0,1)),'D':tuple(range(4))}

def chain(flip=()):
    return [((y,z,t,d),10*(3 if y==z else 1)*(3 if t==(z^(d in flip)) else 1))
        for d,y,z,t in product(range(4),range(2),range(2),range(2))]

def run(rows,**kw):
    return compare(rows,AX,('Y','Z','T'),(),('D',),DOM,predictor_budget=0,max_order=0,
        partition_budget=3,forest_budget=kw.pop('forest_budget',3),**kw)


def test_overlapping_predictive_structure_beats_disjoint_partition():
    r=run(chain()); loss=dict(r['losses']); assert r['cases']==1280
    assert loss['FOREST']<loss['PARTITION']
    assert all(dict(f.selections)['FOREST']==((),'FOREST',(('Y','Z'),('Z','T')),(('Z',),)) for f in r['folds'])
    assert abs(loss['FOREST']-loss['FULL'])<F(1,1000)


def test_genuine_threeway_parity_defeats_forest_and_partition():
    rs=[((y,z,y^z,d),10) for d,y,z in product(range(4),range(2),range(2))]
    r=run(rs); q=dict(r['losses']); assert q['FULL']<q['FOREST']==q['PARTITION']==F(7,8)


def test_held_reversal_keeps_training_model_and_increases_loss():
    a,b=run(chain()),run(chain((3,)))
    x,y=a['folds'][3],b['folds'][3]
    assert x.inner==y.inner and x.selections==y.selections
    assert dict(y.losses)['FOREST']>dict(x.losses)['FOREST']


def test_grammar_census_and_exact_normalization():
    ms,_,_,fv,fr,bad=grammar(4,100,100)
    assert fv==((2,15),(3,20)) and fr==((2,0),(3,0))
    assert sum(r=='CYCLE' for _,r in bad)==4 and sum(r=='DISJOINT_ALREADY_PARTITION' for _,r in bad)==3
    k=Kernel(tuple(product((0,1),repeat=4)),ms,F(1)); laws=k.distributions(tuple(range(16)))
    assert all(sum(q)==1 for q in laws)
    assert len(ms)==15+28
    assert grammar(3,0,0)[4]==((2,3),)


def test_bounds_and_no_unvisited_forest_claim():
    r=run(chain(),forest_budget=0); assert dict(r['losses'])['FOREST'] is None
    assert r['forest_edge_sets_unvisited']==((2,3),)
    with pytest.raises(ValueError,match='work proxy'): run(chain(),work_cap=1)
    with pytest.raises(ValueError,match='target cell'): run(chain(),cell_cap=4)
    with pytest.raises(ValueError,match='unclassified'): run([((0,0,2,0),1)])


def test_actual_retained_overlapping_rival(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra.predict import cells
    from B63_OVERLAPPING_RIVALS import compare_study
    e=acquire(tmp_path,'ALIGNED'); s=study(e)
    cold,_,_=issue_followup(e,targets=('X','W','Y','Z','P')); s.acquired.append(cold)
    p=s.learn('XWYZP'); e['path'].unlink()
    rs=cells(s._read(p.axes)['answer']); dom={a:tuple(dict.fromkeys(r[i] for r,n in rs)) for i,a in enumerate(p.axes)}
    got=compare_study(s,p.axes,('Y','Z','P'),(),('X','W'),dom,predictor_budget=0,max_order=0,partition_budget=3,forest_budget=3)
    assert got['receipt']==p.receipt.ref and got['assessment']['cases']==16 and s.calls==0
