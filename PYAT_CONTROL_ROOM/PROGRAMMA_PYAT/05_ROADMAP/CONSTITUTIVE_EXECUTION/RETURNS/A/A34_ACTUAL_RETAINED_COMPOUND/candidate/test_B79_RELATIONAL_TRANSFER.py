from fractions import Fraction as F
from itertools import product
from B78_COMPOSITION_TRANSFER import Interval
from B79_RELATIONAL_TRANSFER import compare,bidirectional

D={a:(0,1) for a in 'CXY'}

def run(a,b): return compare(a,b,tuple('CXY'),('C',),'X','Y',D,(1,),(1,),left_n=sum(n for _,n in a),right_n=sum(n for _,n in b))
def point(v): return Interval(F(v),F(v))


def test_sign_reversal_from_contextual_composition_alone():
    # Every contextual directional rate contrast is exactly zero, but the
    # two exposure arms occupy opposite contexts in the two frames.
    a=[((0,0,0),9),((0,1,0),1),((1,0,1),1),((1,1,1),9)]
    b=[((0,0,0),1),((0,1,0),9),((1,0,1),9),((1,1,1),1)]
    r=run(a,b); assert r['pooled']==(point(F(4,5)),point(F(-4,5)))
    assert r['standardized_change']==r['common_change']==point(0)
    assert r['pooled_change']==r['composition_change']==point(F(-8,5))
    assert r['excluded']==(0,0)


def test_actual_within_context_shift():
    a=[((c,x,x),5) for c,x in product(range(2),repeat=2)]
    b=[((c,x,1-x),5) for c,x in product(range(2),repeat=2)]
    r=run(a,b); assert r['pooled_change']==r['standardized_change']==point(-2)
    assert r['composition_change']==point(0)


def test_absent_context_arm_not_zero_or_dropped():
    a=[((0,0,0),5),((1,1,1),5)]; b=[((0,0,1),5),((1,1,0),5)]
    r=run(a,b); assert r['pooled_change']==point(-2)
    assert r['common_support']==(0,0) and r['common_change'] is None
    assert r['standardized_change']==Interval(F(-2),F(0))
    assert run([((0,0,0),5)],b)['reason']=='ABSENT_GLOBAL_EXPOSURE_ARM'


def test_exact_partial_outcome_bounds_match_exhaustive_completions():
    a=[((0,0,None),2),((0,1,1),1),((1,0,0),1),((1,1,1),2)]
    b=[((0,0,0),1),((0,1,None),2),((1,0,0),2),((1,1,1),1)]
    r=run(a,b); outcomes=[]
    for y,z in product(range(3),repeat=2):
        outcomes.append(run([((0,0,1),y),((0,0,0),2-y)]+a[1:],b[:1]+[((0,1,1),z),((0,1,0),2-z)]+b[2:]))
    for k in ('pooled_change','standardized_change','composition_change','common_change'):
        assert r[k]==Interval(min(q[k].low for q in outcomes),max(q[k].high for q in outcomes))


def test_bidirectional_partial_role_is_not_dropped():
    a=[((0,0,None),2),((0,1,1),2)]; b=[((0,0,0),2),((0,1,1),2)]
    f,r=bidirectional(a,b,tuple('CXY'),('C',),('X','Y'),D,{'X':(1,),'Y':(1,)},left_n=4,right_n=4)
    assert f[1]['status']=='ASSESSED' and r[1]['reason']=='UNKNOWN_CONDITIONING_ROLE'
