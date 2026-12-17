from dataclasses import replace
from fractions import Fraction as F
import pytest
from B78_COMPOSITION_TRANSFER import Interval
from B86_FROZEN_CONTEXT_LAWS import FrozenLaw,LocalClaim
from B89_REFINEMENT_RIVALS import compile
from B90_REFINEMENT_INQUIRY import policy
from B91_REFINEMENT_POLICY_REPLAY import certify,verify
from test_B89_REFINEMENT_RIVALS import setup,frames,AX


def majority(**kw):
    p=FrozenLaw(('t0','t1'),'generated',('C',),'X','Y',tuple((a,(0,1)) for a in 'CXY'),(1,),(1,),(LocalClaim((0,),'POSITIVE',Interval(F(1),F(1)),()),),F(),())
    args=(compile(p,())['grammar'],('v0','v1'),[((0,0,0),1),((0,1,None),3)],[((0,0,0),1),((0,1,0),1),((0,1,1),1)],tuple('CXY'))
    opts=dict(left_n=4,right_n=3,field_costs={k:F(1) for k in 'CXY'},sizes=(1,),max_order=1,depth=3); opts.update(kw)
    return policy(*args,**opts),args,opts


def test_independent_selected_replay(monkeypatch):
    p,args,opts=majority(); c=certify(p,*args,**opts)['certificate']
    assert (c.best_cost,c.worst_cost)==(2,3)
    import B90_REFINEMENT_INQUIRY as b
    import B83_ATTEMPT_AWARE_POLICY as a
    def fail(*a,**k): raise AssertionError('original search/transition called')
    monkeypatch.setattr(b,'policy',fail); monkeypatch.setattr(b,'_search',fail); monkeypatch.setattr(a,'successor',fail)
    assert verify(c,*args,**opts)


def test_tampering_and_caps():
    p,args,opts=majority(); c=certify(p,*args,**opts)['certificate']; t,o,bs=c.proof
    assert not verify(replace(c,proof=(t,o,bs[:-1])),*args,**opts)
    assert not verify(replace(c,proof=(t,o,(bs[0],bs[0]))),*args,**opts)
    assert not verify(replace(c,proof=(t,replace(o,spent=('Y',)),bs)),*args,**opts)
    assert not verify(replace(c,proof=(t,replace(o,offer=replace(o.offer,cost=F(0))),bs)),*args,**opts)
    assert not verify(replace(c,worst_cost=F(2)),*args,**opts)
    assert not verify(c,*args,**{**opts,'node_cap':1})
    assert certify(p,*args,**{**opts,'answer_cap':1})['status']=='HELD'


def test_frozen_identity_and_frames_bound():
    p,args,opts=majority(); c=certify(p,*args,**opts)['certificate']; g,n,a,b,axes=args
    g2=compile(replace(g.parent,digest='different'),())['grammar']
    assert not verify(c,g2,n,a,b,axes,**opts)
    assert not verify(c,g,('v2','v3'),a,b,axes,**opts)
    assert not verify(c,g,g.parent.frames,a,b,axes,**opts)
    assert not verify(c,*args,**{**opts,'minimum_fraction':F(0)})
    assert verify(c,g,n,list(reversed(a)),b,axes,**opts)


def test_refined_multiple_necessary_and_partial():
    _,g=setup(); a,b=frames(); args=(g,('v0','v1'),a,b,AX)
    opts=dict(left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),field_costs={k:F(1) for k,_ in g.domains},sizes=(1,),max_order=1,depth=1)
    p=policy(*args,**opts); c=certify(p,*args,**opts)['certificate']; assert verify(c,*args,**opts)
    with pytest.raises(ValueError,match='not unique'): certify(p,*args,**{**opts,'goal':'UNIQUE'})
    row,n=b[0]; b=[(row,n-1),((*row[:-1],None),1),*b[1:]]; args=(g,('v0','v1'),a,b,AX)
    p=policy(*args,**opts); c=certify(p,*args,**opts)['certificate']; assert verify(c,*args,**opts)
    with pytest.raises(ValueError,match='no selected guarantee'): certify(policy(*args,minimum_fraction=F(0),**opts),*args,minimum_fraction=F(0),**opts)
