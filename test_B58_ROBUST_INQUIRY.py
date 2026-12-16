from fractions import Fraction as F
import pytest
from B58_ROBUST_INQUIRY import Offer,Objective,apply,plan

D={(0,0):4,(0,1):1,(1,0):1,(1,1):4,(0,None):3,(1,None):3}
FRAME=(((),D),)
OBJ=Objective('forward','pooled')
O0=Offer('left',(),(0,None),(1,),3,F(1))
O1=Offer('right',(),(1,None),(1,),3,F(1))


def test_package_guarantees_sign_after_either_answer():
    p=plan(FRAME,(O0,O1),OBJ)
    singles=[t for t in p['trials'] if len(t.offers)==1]
    pair=next(t for t in p['trials'] if len(t.offers)==2)
    assert p['baseline'].width==F(3,4)
    assert pair.answers==16 and pair.worst_width==0 and pair.guarantees_sign
    assert all(t.worst_width==F(3,8) for t in singles)
    # Some possible answers settle different signs; guarantee is not a
    # prediction of the eventual sign. Here all completions are nonnegative.
    assert pair.ambiguous==0 and p['answer_trials']==24
    assert p['unvisited']==0 and not p['held']


def test_both_unknown_resolution_fixes_undefined_not_necessarily_sign():
    f=(((),{(None,None):3}),)
    a=Offer('a',(),(None,None),(0,),3,F(1))
    ab=Offer('ab',(),(None,None),(0,1),3,F(2))
    p=plan(f,(a,ab),OBJ)
    ta,tb=p['trials']
    assert ta.answers==4 and ta.undefined==2 and ta.ambiguous==4
    assert tb.answers==20 and tb.undefined==8 and tb.ambiguous==8
    assert tb.worst_width==0 and not tb.guarantees_sign
    assert p['held']==((('a','ab'),'OVERLAPPING_PREIMAGE',0),)


def test_replay_conservation_and_no_answer_choice():
    f=apply(FRAME,(O0,O1),((0,3),(3,0)))
    assert sum(f[0][1].values())==16 and f[0][1][(0,None)]==0 and f[0][1][(1,None)]==0
    assert f[0][1][(0,1)]==4 and f[0][1][(1,0)]==4
    assert D[(0,None)]==3 and D[(1,None)]==3
    with pytest.raises(ValueError,match='conserve'): apply(FRAME,(O0,),((0,2),))
    with pytest.raises(ValueError,match='overlapping'): apply(FRAME,(O0,O0),((0,3),(3,0)))


def test_held_budget_is_not_optimality_and_cost_frontier():
    p=plan(FRAME,(O0,O1),OBJ,candidate_budget=2,answer_budget=4)
    assert p['inspected']==2 and p['unvisited']==1 and p['answer_trials']==4
    assert len(p['trials'])==1 and p['held']==((('left','right'),'ANSWER_BUDGET',16),)
    # Interleaving means first single, then first pair; right unvisited.
    assert p['trials'][0].offers==('left',)
    p=plan(FRAME,(O0,O1),OBJ,cost_cap=F(1))
    assert all(len(t.offers)==1 for t in p['frontier'])
    assert p['held']==((('left','right'),'COST_CAP',0),)


def test_context_factorial_and_large_answer_refusal():
    f=(((0,),D),((1,),D))
    o=Offer('ctx0', (0,), (0,None), (1,), 3, F(1))
    p=plan(f,(o,),Objective('forward','factorial'))
    assert p['baseline'].width==F(3,2) and p['trials'][0].worst_width==F(9,8)
    f=(((),{(None,None):10**12}),)
    o=Offer('huge',(),(None,None),(0,1),10**12,F(1))
    p=plan(f,(o,),OBJ,answer_budget=1000)
    assert p['answer_trials']==0 and p['held'][0][1]=='ANSWER_BUDGET'


def test_full_resolution_discriminates_rival_signs_without_predicting_answer():
    d={(0,0):3,(0,1):2,(1,0):2,(1,1):3,(0,None):3,(1,None):3}
    f=(((),d),)
    p=plan(f,(O0,O1),OBJ)
    assert p['baseline'].lower<0<p['baseline'].upper
    pair=next(t for t in p['trials'] if len(t.offers)==2)
    assert pair.guarantees_sign
    from B57_PARTIAL_RESPONSE import pair_bounds
    lo=pair_bounds(apply(f,(O0,O1),((0,3),(3,0)))[0][1])
    hi=pair_bounds(apply(f,(O0,O1),((3,0),(0,3)))[0][1])
    assert lo.sign=='NEGATIVE' and hi.sign=='POSITIVE'
    bad=Offer('bad',(),(False,None),(1,),1,F(1))
    with pytest.raises(ValueError,match='invalid modeled'): plan(f,(bad,),OBJ)
