"""Replay an entire bounded scientific inquiry/replan lineage from initial evidence.

Every stage is a selected proof, followed by declared count-answer events.
No new attempt rights, cash, horizon or stronger success premise on replan.
No actual acquisition or empirical authority is conferred by the wire.
"""
from dataclasses import replace
from fractions import Fraction as F
from B122_INQUIRY_CHAIN_TYPES import Stage,InquiryChain
from B119_CONSERVED_REPLANNING import HybridContinuationChecker,install_state,search_checker,_verified
from B118_CERTIFIED_POLICY_CONTINUATION import follow_verified
from B106_PARTIAL_QUANTITATIVE_POLICY import _extract
from B84_ATTEMPT_POLICY_REPLAY import Certificate,Hold


def _replay(chain,*args,**options):
    c=HybridContinuationChecker(*args,**options);limit=c.depth;initial_cash=c.cash
    if type(chain) is not InquiryChain or type(chain.stages) is not tuple or not 1<=len(chain.stages)<=limit+1:raise ValueError('bounded inquiry chain required')
    total=F();attempts=0;prev=None;state=None
    for stage in chain.stages:
        if type(stage) is not Stage or type(stage.history) is not tuple or type(stage.minimum) is not F:raise ValueError('exact inquiry stage required')
        if prev is None:
            if stage.minimum!=c.minimum:raise ValueError('initial response premise changed')
        else:install_state(c,prev.certificate,prev.history,state,stage.minimum)
        if not _verified(stage.certificate,c):raise ValueError('stage certificate not verified')
        c.nodes=c.answers=0;state=follow_verified(stage.certificate,stage.history,c)
        total+=state['spent_cost'];attempts+=len(stage.history);prev=stage
        if attempts>limit or state['remaining_depth']!=limit-attempts or initial_cash is not None and state['remaining_cash']!=initial_cash-total:raise AssertionError('chain budget not conserved')
    return c,dict(state,total_spent=total,total_attempt_steps=attempts,stage_count=len(chain.stages),grade='DECLARED_INQUIRY_CHAIN_NOT_ACTUAL_MEASUREMENT_OR_ISSUER_AUTHORITY')


def open_chain(certificate,*args,**options):
    c=InquiryChain((Stage(certificate,(),options.get('minimum_fraction',F(1))),))
    _replay(c,*args,**options);return c


def replay(chain,*args,**options):return _replay(chain,*args,**options)[1]


def advance(chain,scoped,answer,*args,**options):
    old=replay(chain,*args,**options)
    if old['status']!='NEXT_MEASUREMENT':raise ValueError('no live certified measurement')
    stage=chain.stages[-1];new=InquiryChain(chain.stages[:-1]+(replace(stage,history=stage.history+((scoped,answer),)),))
    return dict(chain=new,state=replay(new,*args,**options))


def replan(chain,*args,revised_minimum,offer_budget=16,**options):
    c,state=_replay(chain,*args,**options);last=chain.stages[-1]
    install_state(c,last.certificate,last.history,state,revised_minimum)
    plan=search_checker(c,offer_budget)
    if not plan['root']['guaranteed']:return dict(status='UNPROVED_POLICY',chain=chain,state=state,plan=plan)
    proof=_extract(plan['root'],c.depth,c);best,worst=c.walk(c.frames,proof,c.depth,c.cash)
    if (best,worst)!=(plan['root']['best_cost'],plan['root']['worst_cost']):raise ValueError('replan cost not verified')
    cert=Certificate(c.digest,proof,best,worst,c.nodes,c.answers);new=InquiryChain(chain.stages+(Stage(cert,(),revised_minimum),))
    return dict(status='CERTIFIED',chain=new,state=replay(new,*args,**options),plan=plan)
