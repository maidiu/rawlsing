from types import SimpleNamespace as N
import json
import pytest
from B133_SEMANTIC_MODEL_PROPOSER import ProposalHeld
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C141_FRONTIER_FORMATION_CONTINUATION import _solicit


def fixture(modes,budget=8,requests=None):
    parents={k:(N(id=k,scope=(k,)),N()) for k in modes}
    plan=N(requests=tuple(modes) if requests is None else requests,attempt_budget=budget)
    proposer=N(attempts=0,last_receipt={'prior':'unrelated'})
    entered=[];checks=[]
    def originate(parent,field):
        mode=modes[parent.id];entered.append(parent.id)
        if mode=='preflight':raise DiscoveryHold('material preflight refused')
        if mode=='denied':proposer.last_receipt=None;raise ProposalHeld('denied')
        if mode=='owner-fault':raise RuntimeError('owner fault')
        proposer.attempts+=1
        if mode=='unsettled':
            proposer.last_receipt={'status':'TRANSPORT_ATTEMPT_UNSETTLED','parent':parent.id}
            raise RuntimeError('transport')
        if mode=='refused':
            proposer.last_receipt={'status':'RETURNED_RESPONSE_REFUSED','parent':parent.id}
            raise ProposalHeld('returned refusal')
        receipt={'status':'CANDIDATE_TEXT_RETURNED_NOT_EMPIRICAL_WARRANT','parent':parent.id}
        proposer.last_receipt=receipt
        return N(parent_id=parent.id,rivals=(('a','id',N(warrant='forged' if mode=='forged' else '')),),
                 model_receipt=json.dumps(receipt))
    return plan,parents,originate,proposer,lambda:checks.append(True),entered,checks


def test_held_opportunities_are_not_converted_to_admitted_or_silent_absence():
    args=fixture({'a':'preflight','b':'denied','c':'unsettled','d':'refused','e':'ok','f':'ok'},budget=5)
    out,n,attempts=_solicit(*args[:5]);rows={x.parent:x for x in out}
    assert n==5 and attempts==3 and len(args[-1])==5 and args[-2]==list('abcde')
    assert rows['a'].model_receipt is rows['b'].model_receipt is None
    assert rows['a'].entered_attempts==rows['b'].entered_attempts==0
    assert rows['c'].state=='HELD_TRANSPORT_ATTEMPT_UNSETTLED' and rows['c'].entered_attempts==1
    assert rows['d'].state=='HELD_MODEL_OR_CONJECTURE' and rows['d'].entered_attempts==1
    assert rows['e'].state=='PROPOSED_NOT_ADMITTED' and rows['e'].joint.rivals[0][2].warrant==''
    assert rows['f'].state=='UNSEARCHED_MODEL_BATCH_BUDGET' and rows['f'].joint is None
    assert all(rows[k].joint is None for k in 'abcdf')


def test_explicit_unrequested_frontier_and_forged_receipt_refused():
    args=fixture({'a':'ok','b':'ok'},requests=('b',))
    rows,n,attempts=_solicit(*args[:5]);assert n==attempts==1
    assert [(x.parent,x.state) for x in rows]==[('b','PROPOSED_NOT_ADMITTED'),('a','UNSEARCHED_NO_MODEL_REQUEST')]
    assert args[-2]==['b']
    for mode,error in [('forged',DiscoveryHold),('owner-fault',RuntimeError)]:
        with pytest.raises(error):_solicit(*fixture({'x':mode})[:5])


def test_closing_live_source_failure_does_not_return_positive():
    args=fixture({'a':'ok','b':'ok'})
    def revoked():raise DiscoveryHold('source revoked')
    with pytest.raises(DiscoveryHold):_solicit(*args[:4],revoked)
    assert args[-2]==['a']
