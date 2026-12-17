from itertools import product
from fractions import Fraction as F
from B80_COMPOSITION_DISCOVERY import discover

AX=('C','D','N','K','X','Y'); DOM={a:(0,1) for a in AX}

def rows(adverse=False):
    a=[]; b=[]
    for c,d,n,k,x in product(range(2),repeat=5):
        y=c^d
        a.append(((c,d,n,k,x,y),9 if x==y else 1))
        if adverse and k==1:
            # Same exposure-context composition as left, but establish a strong
            # within-context response contrast.
            b.append(((c,d,n,k,x,x),9 if x==y else 1))
        else: b.append(((c,d,n,k,x,y),1 if x==y else 9))
    return a,b


def run(a,b,**opts):
    args=dict(max_order=2,scope_budget=6); args.update(opts)
    return discover(a,b,AX,('C','D','N'),'K','X','Y',DOM,(1,),(1,),left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**args)


def test_joint_context_explains_reversal_without_unary_signal():
    r=run(*rows()); assert r['scope_census']==((1,3,0),(2,3,0))
    for f in r['folds']:
        assert f['selected']==('C','D') and f['training_gain']==F(8,5)
        assert f['held_gain']==F(8,5) and f['disposition']=='REPLICATED_ATTENUATION'
        assert all(g==0 for s,q,g in f['training_candidates'] if len(s)==1)


def test_adverse_held_block_does_not_change_training_nomination():
    a=run(*rows()); b=run(*rows(True)); x,y=a['folds'][1],b['folds'][1]
    assert x['training_candidates']==y['training_candidates'] and x['selected']==y['selected']
    assert y['disposition']=='ADVERSE_NO_ATTENUATION' and y['held_gain']==-F(4,5)


def test_missing_context_not_complete_case_selection():
    a,b=rows(); a=[((None,*r[1:]),n) for r,n in a]
    r=run(a,b)
    for f in r['folds']:
        assert f['disposition']=='NO_TRAINING_NOMINATION'
        assert all(q['reason']=='UNKNOWN_CONTEXT' for s,q,g in f['training_candidates'] if 'C' in s)


def test_interleaved_scope_cap_and_work_hold():
    a,b=rows(); r=run(a,b,scope_budget=2)
    assert r['scope_census']==((1,1,2),(2,1,2))
    assert all(f['selected']==('C','D') for f in r['folds'])
    r=run(a,b,work_cap=1); assert len(r['scope_held'])==6
    assert all(f['disposition']=='NO_TRAINING_NOMINATION' for f in r['folds'])


def test_unseen_held_support_explicit():
    a,b=rows(); a=[(r,n) for r,n in a if not (r[3]==1 and r[0]==0 and r[4]==1)]
    r=run(a,b); f=r['folds'][1]
    assert f['selected']==('C','D') and f['disposition']=='HELD_COMPARABILITY'
    assert f['held']['excluded']!=(0,0)
