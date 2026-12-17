from dataclasses import replace
from fractions import Fraction as F
import pytest
from B118_CERTIFIED_POLICY_CONTINUATION import continue_policy
from B106_PARTIAL_QUANTITATIVE_POLICY import policy,certify
from B102_PROOF_WIRE import encode,decode
from test_B106_PARTIAL_QUANTITATIVE_POLICY import args
from test_B115_HYBRID_QUANTITATIVE_COURT import huge

def ready():
    a,k=args(False);k.update(completion_mode='HYBRID',cost_cap=F(3));c=certify(policy(*a,**k),*a,**k)['certificate'];return a,k,decode(encode(c))

def test_answer_continuation_matches_each_certified_leaf(monkeypatch):
    a,k,c=ready();q=continue_policy(c,(),*a,**k);assert q['status']=='NEXT_MEASUREMENT' and q['remaining_cost']==(1,1) and q['spent_cost']==0
    import B106_PARTIAL_QUANTITATIVE_POLICY as m
    monkeypatch.setattr(m,'_search',lambda *a,**k:pytest.fail('adaptive search'))
    for ans,leaf in c.proof[2]:
        q=continue_policy(c,((c.proof[1],ans),),*a,**k)
        assert q['status']=='SETTLED' and q['labels']==leaf[1] and q['spent_cost']==1 and q['remaining_cash']==2
        assert q['remaining_cost']==(0,0) and q['remaining_depth']==0
        assert any(tag==('C',) for f in q['attempt_groups'] for (_,tag),n in f)

def test_failed_response_conserved_without_guarantee():
    a,k,c=ready();s=c.proof[1];q=continue_policy(c,((s,(1,0,0)),),*a,**k)
    assert q['status']=='RESPONSE_PREMISE_BREACH' and not q['guaranteed'] and q['spent_cost']==1 and q['remaining_cash']==2
    assert q['next_offer'] is q['remaining_cost'] is q['labels'] is None
    assert dict(q['attempt_groups'][0])[(s.offer.pattern,('C',))]==1
    assert tuple(sum(f.values()) for f in q['projected'])==(k['left_n'],k['right_n'])
    for ans in ((2,0,0),(True,0,0),(-1,2,0),(0,1)):
        with pytest.raises(ValueError):continue_policy(c,((s,ans),),*a,**k)
    with pytest.raises(ValueError):continue_policy(c,((replace(s,spent=('C',)),(1,0,0)),),*a,**k)

def test_zero_cost_leaf_and_forged_certificate():
    a,k=huge();k['completion_mode']='HYBRID';c=certify(policy(*a,**k),*a,**k)['certificate'];q=continue_policy(c,(),*a,**k)
    assert q['status']=='SETTLED' and q['spent_cost']==0 and q['next_offer'] is None
    with pytest.raises(ValueError,match='not verified'):continue_policy(replace(c,worst_cost=F(99)),(),*a,**k)

def test_multistep_answer_history_and_early_stop():
    from test_B100_QUANTITATIVE_INQUIRY import fixture
    a,k=fixture(depth=2);f,n,l,r,axes=a;row,count=r[0]
    a=(f,n,l,[(row,count-1),((*row[:-1],None),1),*r[1:]],axes)
    k.update(completion_mode='HYBRID',cost_cap=F(3));c=certify(policy(*a,**k),*a,**k)['certificate']
    assert (c.best_cost,c.worst_cost)==(1,2)
    s=c.proof[1]
    for ans,child in c.proof[2]:
        h=((s,ans),);q=continue_policy(c,h,*a,**k)
        if child[0]=='OFFER':
            assert q['remaining_cost']==(1,1) and q['next_offer']==child[1]
            for ans2,leaf in child[2]:
                z=continue_policy(c,h+((child[1],ans2),),*a,**k)
                assert z['status']=='SETTLED' and z['labels']==leaf[1] and z['spent_cost']==2
        else:
            assert q['status']=='SETTLED' and q['spent_cost']==1
            with pytest.raises(ValueError,match='no live'):continue_policy(c,h+((s,ans),),*a,**k)
