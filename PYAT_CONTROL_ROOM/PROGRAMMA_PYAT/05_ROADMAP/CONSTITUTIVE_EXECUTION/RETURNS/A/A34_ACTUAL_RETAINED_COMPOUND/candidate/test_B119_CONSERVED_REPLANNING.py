from fractions import Fraction as F
from dataclasses import replace
import pytest
from B106_PARTIAL_QUANTITATIVE_POLICY import policy,certify as first_certify
from B119_CONSERVED_REPLANNING import replan,certify,verify,continue_replanned
from B102_PROOF_WIRE import encode,decode
from test_B100_QUANTITATIVE_INQUIRY import fixture


def ready():
    a,k=fixture(depth=2);f,n,l,r,axes=a;row,count=r[0]
    a=(f,n,l,[(row,count-1),((*row[:-1],None),1),*r[1:]],axes)
    k.update(completion_mode='HYBRID',cost_cap=F(2))
    c=first_certify(policy(*a,**k),*a,**k)['certificate'];return a,k,c


def test_replan_after_answer_then_continue_with_same_budget():
    a,k,p=ready();ans,child=next((ans,child) for ans,child in p.proof[2] if child[0]=='OFFER');h=((p.proof[1],ans),)
    q=replan(p,h,*a,revised_minimum=F(1),**k);assert q['root']['guaranteed'] and q['prior_spent']==1 and q['remaining_cash']==1 and q['remaining_depth']==1
    c=decode(encode(certify(q,p,h,*a,revised_minimum=F(1),**k)['certificate']))
    assert verify(c,p,h,*a,revised_minimum=F(1),**k)
    for answer,leaf in c.proof[2]:
        v=continue_replanned(c,((c.proof[1],answer),),p,h,*a,revised_minimum=F(1),**k)
        assert v['status']=='SETTLED' and v['labels']==leaf[1] and v['total_spent']==2 and v['remaining_cash']==0
    assert not verify(c,p,h,*a,revised_minimum=F(0),**k)
    assert not verify(c,p,(),*a,revised_minimum=F(1),**k)


def test_breach_cannot_retry_spent_cases_or_renew_cost():
    a,k,p=ready();s=p.proof[1];h=((s,(1,0,0)),)
    q=replan(p,h,*a,revised_minimum=F(0),**k);assert q['prior_status']=='RESPONSE_PREMISE_BREACH' and q['prior_spent']==1 and q['remaining_cash']==1
    assert not q['root']['guaranteed']
    assert any(tag==('Y',) for f in q['root']['attempt_groups'] for (_,tag),n in f)
    for trial in q['root']['trials']:
        offer=trial['scoped'];assert not set(offer.spent)&set(offer.offer.fields) and offer.offer.cost<=1
    with pytest.raises(ValueError,match='may only weaken'):replan(p,h,*a,revised_minimum=F(2),**k)


def test_replan_proof_tampering_and_terminal_refusal():
    a,k,p=ready();s=p.proof[1];ans,child=next((ans,child) for ans,child in p.proof[2] if child[0]=='OFFER');h=((s,ans),)
    q=replan(p,h,*a,revised_minimum=F(1),**k);c=certify(q,p,h,*a,revised_minimum=F(1),**k)['certificate']
    assert not verify(replace(c,worst_cost=F(99)),p,h,*a,revised_minimum=F(1),**k)
    terminal=next(ans for ans,child in p.proof[2] if child[0]!='OFFER')
    with pytest.raises(ValueError,match='nonterminal'):replan(p,((s,terminal),),*a,revised_minimum=F(1),**k)
