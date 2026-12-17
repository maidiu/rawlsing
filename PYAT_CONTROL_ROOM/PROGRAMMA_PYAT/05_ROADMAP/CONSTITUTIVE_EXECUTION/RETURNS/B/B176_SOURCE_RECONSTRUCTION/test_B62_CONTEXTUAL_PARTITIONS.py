from fractions import Fraction as F
from itertools import product
import pytest
from B62_CONTEXTUAL_PARTITIONS import compare

AX=('Y','Z','T','C','D'); DOM={**dict.fromkeys(AX[:-1],(0,1)),'D':tuple(range(4))}

def rows(flip=()):
    return [((y,y if c^(d in flip)==0 else t,t,c,d),10) for d,c,y,t in product(range(4),range(2),range(2),range(2))]

def run(rs,**kw):
    return compare(rs,AX,('Y','Z','T'),('C',),(),('D',),DOM,predictor_budget=0,max_order=0,partition_budget=3,**kw)


def test_contextual_reorganization_with_same_full_joint_score():
    r=run(rows()); assert r['cases']==320
    assert r['global_loss']==r['contextual_loss']==r['full_loss']
    for f in r['folds']:
        assert f.global_model==((),(('Y','Z','T'),))
        assert f.contextual_model==((),(((0,),(('Y','Z'),('T',))),((1,),(('Y',),('Z','T')))))
        assert all(x[1]==40 for x in f.contexts)


def test_held_contextual_reversal_has_same_training_partition():
    a,b=run(rows()),run(rows((3,)))
    x,y=a['folds'][3],b['folds'][3]
    assert x.inner==y.inner and x.contextual_model==y.contextual_model
    assert y.contextual_loss>x.contextual_loss and y.full_loss>x.full_loss


def test_unseen_context_and_absent_held_context():
    r=run([q for q in rows() if q[0][-2]==(q[0][-1]==3)])
    f=r['folds'][3]; assert f.contexts[0][1]==0 and f.contexts[0][3:6]==(None,None,None)
    assert f.contexts[1][-1]==0 and f.unseen[3:]==(40,40,40)
    assert sum(x[1] for x in f.contexts)==f.n


def test_contextual_grammar_and_caps():
    with pytest.raises(ValueError,match='context cap'): run(rows(),context_cap=1)
    with pytest.raises(ValueError,match='work proxy'): run(rows(),work_cap=1)
    with pytest.raises(ValueError,match='unclassified'): run([((0,0,0,2,0),1)])
    with pytest.raises(ValueError,match='invalid count'): run([((0,0,0,0,0),True)])


def test_conditional_predictor_discovery_preserves_context_roles():
    ax=('Y','Z','T','C','A','D'); dom={**dict.fromkeys(ax[:-1],(0,1)),'D':tuple(range(4))}
    rs=[((y,y^a if c==0 else t,t^a if c==1 else t,c,a,d),10)
        for d,c,a,y,t in product(range(4),range(2),range(2),range(2),range(2))]
    r=compare(rs,ax,('Y','Z','T'),('C',),('A',),('D',),dom,predictor_budget=1,max_order=1,partition_budget=3)
    assert r['cases']==640 and r['predictor_visited']==((1,1),)
    assert all(f.contextual_model[0]==('A',) for f in r['folds'])


def test_actual_retained_contextual_partition(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra.predict import cells
    from B62_CONTEXTUAL_PARTITIONS import compare_study
    e=acquire(tmp_path,'ALIGNED'); s=study(e)
    cold,_,_=issue_followup(e,targets=('X','W','Y','Z','P')); s.acquired.append(cold)
    p=s.learn('XWYZP'); e['path'].unlink()
    rs=cells(s._read(p.axes)['answer']); dom={a:tuple(dict.fromkeys(r[i] for r,n in rs)) for i,a in enumerate(p.axes)}
    got=compare_study(s,p.axes,('Y','Z'),('P',),(),('X','W'),dom,predictor_budget=0,max_order=0,partition_budget=0)
    assert got['receipt']==p.receipt.ref and got['assessment']['cases']==16 and s.calls==0
