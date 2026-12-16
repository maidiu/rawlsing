from fractions import Fraction as F
from itertools import product
from B99_FROZEN_QUANTITATIVE_BANDS import calibrate,evaluate
from B86_FROZEN_CONTEXT_LAWS import FrozenLaw,LocalClaim
from B78_COMPOSITION_TRANSFER import Interval
from B89_REFINEMENT_RIVALS import compile
import pytest

AX=tuple('CKXY'); GRID=tuple(F(i,2) for i in range(-8,9))


def setup(flip=False,unstable=False):
    g=compile(FrozenLaw(('t0','t1'),'model',('C',),'X','Y',tuple((a,(0,1)) for a in 'CXY'),(1,),(1,),
       tuple(LocalClaim((i,),'ZERO',Interval(F(),F()),()) for i in (0,1)),F(),()),())['grammar']
    a=[]; b=[]
    for c,k,x in product(range(2),repeat=3):
        a.append(((c,k,x,0),4)); b.append(((c,k,x,x^c^int(flip)^int(unstable and k==1)),4))
    return g,a,b


def train(g,a,b,**opts):
    return calibrate(g,('c0','c1'),a,b,AX,'K',(0,1),GRID,left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**opts)


def test_magnitude_and_relative_context_band_freezes_and_adverse_validation():
    g,a,b=setup(); r=train(g,a,b); f=r['frozen']; assert r['status']=='FROZEN' and len(f.bands)==3
    assert tuple((z.interval.low,z.interval.high) for z in f.bands)==((F(1),F(1)),(F(2),F(2)),(F(-1),F(-1)))
    def val(a,b): return evaluate(f,('v0','v1'),a,b,AX,left_n=sum(n for _,n in a),right_n=sum(n for _,n in b))
    x=val(a,b); y=val(*setup(True)[1:]); assert x['frozen']==y['frozen']==f
    assert all(s=='NECESSARY' for r,s,*_ in x['assessment']['classification'] if r.name.endswith(':inside'))
    assert all(s=='IMPOSSIBLE' for r,s,*_ in y['assessment']['classification'] if r.name.endswith(':inside'))


def test_unstable_internal_calibration_does_not_nominate():
    assert train(*setup(unstable=True))['status']=='NO_STABLE_BAND'


def test_missing_support_and_limits():
    g,a,b=setup(); assert train(g,a,b,candidate_cap=1)['census']==((1,1,1),(2,0,1))
    assert train(g,a,b,work_cap=1)['status']=='NO_STABLE_BAND'
    assert train(g,a,b,block_cap=1)['reason']=='BLOCK_CAP'
    assert train(g,[v for v in a if v[0][1]==0],b)['reason']=='BLOCK_PREPARATION'


def test_row_order_and_reuse_refusal():
    g,a,b=setup(); f=train(g,a,b)['frozen']; assert train(g,a[::-1],b[::-1])['frozen']==f
    with pytest.raises(ValueError,match='separate'): evaluate(f,f.calibration_frames,a,b,AX,left_n=32,right_n=32)
    a[0]=((None,*a[0][0][1:]),4); assert train(g,a,b)['reason']=='NONOUTCOME_UNKNOWN'
