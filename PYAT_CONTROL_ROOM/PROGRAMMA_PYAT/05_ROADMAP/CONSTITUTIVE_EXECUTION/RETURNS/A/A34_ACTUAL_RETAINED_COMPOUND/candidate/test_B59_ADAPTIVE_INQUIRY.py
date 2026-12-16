from fractions import Fraction as F
import pytest
from B58_ROBUST_INQUIRY import Offer,Objective,apply
from B59_ADAPTIVE_INQUIRY import adaptive,receive_first

D={(0,0):4,(0,1):1,(1,0):1,(1,1):4,(0,None):3,(1,None):3}
FRAME=(((),D),); OBJ=Objective('forward','pooled')
L=Offer('left',(),(0,None),(1,),3,F(1)); R=Offer('right',(),(1,None),(1,),3,F(1))


def test_adaptive_stopping_avoids_redundant_second_offer():
    result=adaptive(FRAME,(L,R),OBJ)
    assert result['least_worst_cost']==('left','right')
    assert result['answer_trials']==16
    for p in result['policies']:
        assert p.guaranteed and p.stopped==3 and p.cheapest_cost==1 and p.worst_cost==2
        assert sum(b.disposition=='PROVED_SECOND' for b in p.branches)==1


def test_first_answer_replay_distinguishes_stop_and_followup():
    p=adaptive(FRAME,(L,R),OBJ)['policies'][0]
    f,b,o=receive_first(FRAME,(L,R),OBJ,p,(3,0)); assert b.disposition=='STOP_IDENTIFIED' and o is None
    f,b,o=receive_first(FRAME,(L,R),OBJ,p,(0,3)); assert b.disposition=='PROVED_SECOND' and o==R
    with pytest.raises(ValueError,match='outside'): receive_first(FRAME,(L,R),OBJ,p,(2,2))
    bad=(((),{**D,(1,1):7}),)
    with pytest.raises(ValueError,match='changed'): receive_first(bad,(L,R),OBJ,p,(0,3))


def test_budget_hold_never_claims_adaptive_guarantee():
    r=adaptive(FRAME,(L,R),OBJ,answer_budget=4)
    assert r['answer_trials']==4 and r['held']==(('right','FIRST_ANSWER_BUDGET',4),)
    p=r['policies'][0]; assert not p.guaranteed and p.worst_cost is None and len(p.branches)==4
    assert p.stopped==3 and any(b.disposition=='HELD_SECOND_SEARCH' for b in p.branches)
    r=adaptive(FRAME,(L,R),OBJ,cost_cap=F(1))
    assert all(not p.guaranteed for p in r['policies'])
    assert all(p.all_search_complete for p in r['policies'])


def test_overlap_never_becomes_second_authority():
    L2=Offer('same',(),(0,None),(1,),1,F(1,10))
    r=adaptive(FRAME,(L,L2,R),OBJ,first_budget=1)
    assert r['unvisited']==2
    p=r['policies'][0]
    assert all(b.next_offer!='same' for b in p.branches)
    assert p.guaranteed


def test_no_defined_sign_even_after_full_response():
    f=(((),{(None,None):2}),)
    a=Offer('a',(),(None,None),(0,1),2,F(1))
    p=adaptive(f,(a,),OBJ)['policies'][0]
    assert not p.guaranteed and p.stopped==4 and len(p.branches)==10
    assert any(b.state.may_undefined for b in p.branches)


def test_already_identified_no_measurement():
    f=(((),{(0,0):4,(1,1):4,(0,None):1}),)
    a=Offer('a',(),(0,None),(1,),1,F(1))
    r=adaptive(f,(a,),OBJ)
    assert r['already_identified'] and not r['policies'] and r['answer_trials']==0


def test_exact_ground_and_replay_guard():
    from dataclasses import replace
    p=adaptive(FRAME,(L,R),OBJ)['policies'][0]
    with pytest.raises(ValueError,match='changed'): receive_first(FRAME,(L,replace(R,cost=F(2))),OBJ,p,(0,3))
    with pytest.raises(ValueError,match='not replayed'): receive_first(FRAME,(L,R),OBJ,p,(0,3),replay_budget=0)
    bad=replace(p,branches=tuple(replace(b,next_offer='left') if b.answer==(0,3) else b for b in p.branches))
    with pytest.raises(ValueError,match='invalid continuation'): receive_first(FRAME,(L,R),OBJ,bad,(0,3))
