from fractions import Fraction as F
from dataclasses import replace
from B83_ATTEMPT_AWARE_POLICY import policy
from B84_ATTEMPT_POLICY_REPLAY import certify,verify
import pytest

D={a:(0,1) for a in 'CXY'}


def setup(**kw):
    a=[((0,0,0),1),((0,1,None),3)]; b=[((0,0,0),1),((0,1,0),1),((0,1,1),1)]
    args=(a,b,tuple('CXY'),('C',),'X','Y',D,(1,),(1,)); opts=dict(left_n=4,right_n=3,field_costs={a:F(1) for a in 'CXY'},sizes=(1,),max_order=1,metric='pooled_change',depth=3); opts.update(kw)
    p=policy(*args,**opts); return p,args,opts


def test_replay_without_search_or_original_successor(monkeypatch):
    p,args,opts=setup(); c=certify(p,*args,**opts)['certificate']
    assert (c.best_cost,c.worst_cost)==(2,3)
    import B83_ATTEMPT_AWARE_POLICY as b
    def fail(*a,**k): raise AssertionError('search called')
    monkeypatch.setattr(b,'policy',fail); monkeypatch.setattr(b,'originate',fail); monkeypatch.setattr(b,'successor',fail)
    assert verify(c,*args,**opts)


def test_answer_cover_cost_and_attempt_rights_tampering():
    p,args,opts=setup(); c=certify(p,*args,**opts)['certificate']; tag,o,branches=c.proof
    assert not verify(replace(c,proof=(tag,o,branches[:-1])),*args,**opts)
    assert not verify(replace(c,proof=(tag,o,(branches[0],branches[0]))),*args,**opts)
    assert not verify(replace(c,proof=(tag,replace(o,offer=replace(o.offer,cost=F(1,2))),branches)),*args,**opts)
    assert not verify(replace(c,proof=(tag,replace(o,spent=('Y',)),branches)),*args,**opts)
    assert not verify(replace(c,worst_cost=F(2)),*args,**opts)


def test_digest_binds_eligible_frame_and_success_premise():
    p,args,opts=setup(); c=certify(p,*args,**opts)['certificate']
    assert not verify(c,*args,**{**opts,'minimum_fraction':F(1,2)})
    a,b,*rest=args; b=[((0,0,1),1),*b[1:]]
    assert not verify(c,a,b,*rest,**opts)
    assert verify(c,tuple(reversed(a)),args[1],*rest,**opts)
    assert not verify(c,*args,**{**opts,'node_cap':1})
    assert not verify(c,*args,**{**opts,'answer_cap':1})


def test_nonresponse_cannot_certify_unproved_policy():
    p,args,opts=setup(minimum_fraction=F(0))
    with pytest.raises(ValueError,match='no selected guarantee'): certify(p,*args,**opts)


def test_undefined_decision_not_defined_certificate():
    args=([((0,None,1),2)],[((0,0,0),1),((0,1,1),1)],tuple('CXY'),('C',),'X','Y',D,(1,),(1,))
    opts=dict(left_n=2,right_n=2,field_costs={a:F(1) for a in 'CXY'},sizes=('ALL',),max_order=1,metric='pooled_change',depth=1)
    p=policy(*args,**opts); c=certify(p,*args,**opts)['certificate']; assert verify(c,*args,**opts)
    assert not verify(c,*args,**{**opts,'goal':'DEFINED'})
