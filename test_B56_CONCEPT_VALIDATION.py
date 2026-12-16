from fractions import Fraction as F
from itertools import product
import pytest
from B56_CONCEPT_VALIDATION import fit,evaluate,crossfit

AX=('A','Y','Z','D')
DOM={'A':('a','b','c'),'Y':(0,1),'Z':(0,1)}
GROUP=(('a','b','c'),)

def rows(flip=()):
    return [((a,y,y^(a=='b')^(d in flip),d),10) for a,y,d in product(DOM['A'],(0,1),range(4))]

def run(rs,**kw):
    return crossfit(rs,AX,'A',('Y','Z'),(),('D',),DOM,GROUP,**kw)

def test_joint_refinement_predicts_held_blocks():
    r=run(rows())
    assert r['cases']==240 and r['refined']<r['coarse']
    assert all(f.revision.proposed==(('a','c'),('b',)) and s.refined<s.coarse for _,f,s in r['folds'])
    assert all(sum(n for _,n,_,_ in s.by_state)==s.n for _,_,s in r['folds'])

def test_held_reversal_cannot_rewrite_training_concept():
    a=run(rows()); b=run(rows((3,)))
    x=next((f,s) for d,f,s in a['folds'] if d==(3,))
    y=next((f,s) for d,f,s in b['folds'] if d==(3,))
    assert x[0]==y[0] and y[1].refined>y[1].coarse and x[1].refined<x[1].coarse

def test_unseen_state_uses_same_coarse_law_not_fabricated_law():
    train=[r for r in rows() if r[0][0]!='c']
    held=[r for r in rows() if r[0][0]=='c']
    m=fit(train,AX,'A',('Y','Z'),(),DOM,GROUP)
    s=evaluate(m,held,AX)
    assert s.refined==s.coarse and s.fallback==((('CONTEXT_GROUP','COARSE_FALLBACK'),80),)
    assert s.by_state[:2]==(('a',0,None,None),('b',0,None,None))

def test_context_absence_falls_back_to_frame_not_held():
    dom={**DOM,'D':(0,1,2,3)}
    m=fit([r for r in rows() if r[0][-1]==0],AX,'A',('Y','Z'),('D',),dom,GROUP)
    s=evaluate(m,[r for r in rows() if r[0][-1]==1],AX)
    assert s.fallback==((('FRAME_ALL','COARSE_FALLBACK'),60),)
    assert s.coarse==s.refined

def test_adverse_domains_and_work_limits():
    m=fit(rows(),AX,'A',('Y','Z'),(),DOM,GROUP)
    with pytest.raises(ValueError,match='unclassified'): evaluate(m,[(('d',0,0,0),1)],AX)
    with pytest.raises(ValueError,match='empty held'): evaluate(m,[],AX)
    with pytest.raises(ValueError,match='prior'): fit(rows(),AX,'A',('Y','Z'),(),DOM,GROUP,alpha=F(0))
    with pytest.raises(ValueError,match='work proxy'): run(rows(),max_work=1)

def test_actual_retained_concept_validation(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire
    from mastra.test_cycle import study
    from mastra.predict import cells
    from B56_CONCEPT_VALIDATION import crossfit_study
    e=acquire(tmp_path,'ALIGNED'); s=study(e); p=s.learn('XWYZ'); e['path'].unlink()
    rows=cells(s._read(p.axes)['answer']); dom={a:tuple(dict.fromkeys(r[p.axes.index(a)] for r,n in rows)) for a in ('X','Y','Z')}
    got=crossfit_study(s,p.axes,'X',('Y','Z'),(),('W',),dom,(dom['X'],))
    a=got['assessment']; assert got['receipt']==p.receipt.ref and a['cases']==16 and s.calls==0
    assert all(z.refined>z.coarse for _,_,z in a['folds'])
