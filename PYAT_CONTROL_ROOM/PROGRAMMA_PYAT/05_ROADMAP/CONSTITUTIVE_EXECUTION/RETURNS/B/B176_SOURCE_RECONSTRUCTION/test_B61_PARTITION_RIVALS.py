from fractions import Fraction as F
from itertools import product
import pytest
from B61_PARTITION_RIVALS import compare,partitions,Kernel

AX=('A','Y','Z','T','D'); DOM={**dict.fromkeys(AX[:-1],(0,1)),'D':tuple(range(4))}

def parity(flip=()):
    return [((a,y,z,y^z^a^(d in flip),d),10) for d,a,y,z in product(range(4),range(2),range(2),range(2))]

def run(rows,**kw):
    return compare(rows,AX,('Y','Z','T'),('A',),('D',),DOM,predictor_budget=1,max_order=1,partition_budget=kw.pop('partition_budget',3),**kw)


def test_genuine_threeway_relation_beats_every_proper_partition():
    r=run(parity()); assert r['cases']==320
    assert len(r['partitions'])==5 and all(n==0 for _,n in r['partition_remaining'])
    assert r['full']<r['split']==r['baseline']==F(7,8)
    assert all(f.full_model==( ('A',),(('Y','Z','T'),) ) for f in r['folds'])
    assert all(f.split_model==((),(('Y',),('Z',),('T',))) for f in r['folds'])


def test_proper_pair_partition_explains_without_full_triple():
    rows=[((a,y,y,t,d),10) for d,a,y,t in product(range(4),range(2),range(2),range(2))]
    r=run(rows)
    assert r['full']==r['split']<F(7,8)
    assert all(f.selected==((),(('Y','Z'),('T',))) for f in r['folds'])


def test_reversal_does_not_rewrite_inner_selection():
    a,b=run(parity()),run(parity((3,)))
    x,y=a['folds'][3],b['folds'][3]
    assert x.inner==y.inner and x.full_model==y.full_model
    assert x.full_loss<x.split_loss and y.full_loss>y.split_loss


def test_partition_counts_and_bounded_search():
    p,v,r=partitions(5,3)
    assert len(p)==5 and len(set(p))==5 and v==((1,1),(2,1),(3,1),(4,1),(5,1))
    assert sum(n for _,n in r)==47
    p,v,r=partitions(5,100); assert len(p)==52 and not any(n for _,n in r)
    got=run(parity(),partition_budget=0); assert len(got['partitions'])==2 and got['partition_remaining']==((1,0),(2,3),(3,0))
    with pytest.raises(ValueError,match='work proxy'): run(parity(),work_cap=1)
    with pytest.raises(ValueError,match='cell cap'): run(parity(),cell_cap=4)


def test_shared_score_matches_direct_brier_and_no_respondent_expansion():
    out=tuple(product((0,1),repeat=2)); model=(((0,1),),((0,),(1,)))
    k=Kernel(out,model,F(1)); train={():[5,1,2,7]}; test={():[4,3,2,1]}
    n,loss,_=k.score(train,test)
    p=tuple(F(x+1,19) for x in train[()]); q=tuple(sum(p[j] for j,x in enumerate(out) if x[0]==a)*sum(p[j] for j,x in enumerate(out) if x[1]==b) for a,b in out)
    assert loss==tuple(sum(c*sum((v-int(i==j))**2 for i,v in enumerate(l)) for j,c in enumerate(test[()])) for l in (p,q))
    assert n==10 and k.laws==1 and k.projected==3
    assert k.score(train,{():[10**12,0,0,0]})[0]==10**12


def test_actual_retained_partition_prediction(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire
    from mastra.test_cycle import study
    from mastra.predict import cells
    from B61_PARTITION_RIVALS import compare_study
    e=acquire(tmp_path,'ALIGNED'); s=study(e); p=s.learn('XWYZ'); e['path'].unlink()
    rows=cells(s._read(p.axes)['answer']); dom={a:tuple(dict.fromkeys(r[i] for r,n in rows)) for i,a in enumerate(p.axes)}
    got=compare_study(s,p.axes,('Y','Z'),(),('X','W'),dom,predictor_budget=0,max_order=0,partition_budget=0)
    assert got['receipt']==p.receipt.ref and got['assessment']['cases']==16 and s.calls==0
    assert len(got['assessment']['partitions'])==2
