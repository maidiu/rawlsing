"""Replay declared answer history through an existing certified inquiry policy.

An out-of-premise response conserves actual counts, consumed rights and cost,
but ends the original guarantee. This is not a measurement issuer or an
attestation that the declared answers were observed in the world.
"""
from dataclasses import replace
from fractions import Fraction as F
from B84_ATTEMPT_POLICY_REPLAY import Hold
from B106_PARTIAL_QUANTITATIVE_POLICY import CoverChecker,verify
from B91_REFINEMENT_POLICY_REPLAY import _material
from B83_ATTEMPT_AWARE_POLICY import project


def continue_policy(certificate,history,*args,**options):
    if not verify(certificate,*args,**options):raise ValueError('original policy not verified')
    c=CoverChecker(*args,**options)
    return follow_verified(certificate,history,c)


def follow_verified(certificate,history,c):
    """Internal continuation over an independently verified certificate."""
    if type(history) is not tuple or len(history)>c.depth:raise ValueError('bounded answer history required')
    fs=c.frames;node=certificate.proof;left=c.depth;cash=c.cash;spent=F();breach=False
    for item in history:
        if breach or node[0]!='OFFER':raise ValueError('no live certified measurement')
        if type(item) is not tuple or len(item)!=2:raise ValueError('exact scoped offer and answer required')
        scoped,answer=item;_,expected,branches=node
        if _material(scoped)!=_material(expected):raise ValueError('answer belongs to different measurement')
        states=c.offer(fs,expected,cash);o=expected.offer
        if type(answer) is not tuple or len(answer)!=len(states)+1 or any(type(n) is not int or n<0 for n in answer) or sum(answer)!=o.attempts:
            raise ValueError('answer counts not conserved')
        # The guarantee's minimum is not a license to discard failed attempts.
        # The relaxed transition changes no costs, eligibility or spent fields.
        breach=o.attempts-answer[0]<o.minimum
        actual=replace(expected,offer=replace(o,minimum=0)) if breach else expected
        fs=c.advance(fs,actual,states,answer);spent+=o.cost;left-=1
        cash=None if cash is None else cash-o.cost
        if breach:node=None
        else:
            children=tuple(child for ans,child in branches if ans==answer)
            if len(children)!=1:raise ValueError('verified answer branch missing or duplicated')
            node=children[0]
    if tuple(sum(f.values()) for f in fs)!=c.n:raise AssertionError('eligible counts changed')
    base=dict(history=history,spent_cost=spent,remaining_cash=cash,remaining_depth=left,
              attempt_groups=tuple(tuple(f.items()) for f in fs),projected=project(fs),
              grade='DECLARED_ANSWER_CONTINUATION_NOT_OBSERVED_MEASUREMENT_OR_ISSUER_AUTHORITY')
    if breach:return dict(base,status='RESPONSE_PREMISE_BREACH',guaranteed=False,next_offer=None,remaining_cost=None,labels=None)
    # Full verification above binds every branch; the residual cost is still
    # recomputed with the independent checker, not accepted from caller state.
    best,worst=c.walk(fs,node,left,cash)
    if node[0]=='OFFER':
        return dict(base,status='NEXT_MEASUREMENT',guaranteed=True,next_offer=node[1],answer_states=c.offer(fs,node[1],cash),remaining_cost=(best,worst),labels=None)
    return dict(base,status='SETTLED',guaranteed=True,next_offer=None,remaining_cost=(best,worst),labels=node[1])
