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


def _reusable_inputs(args,options):
    """Exact finite value inputs; one-shot or foreign objects keep cold replay."""
    from dataclasses import fields,is_dataclass
    stack=[args,options];seen=set();budget=100000
    while stack:
        budget-=1
        if budget<0:return False
        v=stack.pop();t=type(v)
        if v is None or t in (str,int,bool,F,bytes):continue
        # Do not rescan shared value subtrees; owners validate actual grammar.
        if id(v) in seen:continue
        seen.add(id(v))
        if t in (tuple,list):stack.extend(v);continue
        if t is dict:
            stack.extend(v.keys());stack.extend(v.values());continue
        if (is_dataclass(v) and not isinstance(v,type) and t.__module__.startswith('B')
                and t.__dataclass_params__.frozen):
            stack.extend(getattr(v,f.name) for f in fields(v));continue
        return False
    return True


def _continue_verified(c,stage,prior,stage_count,*,new_stage=False):
    """Same invocation only: no public checkpoint or retained authority."""
    c.nodes=c.answers=0
    if new_stage:
        if not _verified(stage.certificate,c):raise ValueError('stage certificate not verified')
        c.nodes=c.answers=0
    state=follow_verified(stage.certificate,stage.history,c)
    total=prior['total_spent']+state['spent_cost']-(F() if new_stage else prior['spent_cost'])
    attempts=prior['total_attempt_steps']+len(stage.history)-(0 if new_stage else len(prior['history']))
    limit=prior['remaining_depth']+prior['total_attempt_steps']
    initial_cash=None if prior['remaining_cash'] is None else prior['remaining_cash']+prior['total_spent']
    if attempts>limit or state['remaining_depth']!=limit-attempts or initial_cash is not None and state['remaining_cash']!=initial_cash-total:raise AssertionError('chain budget not conserved')
    return dict(state,total_spent=total,total_attempt_steps=attempts,stage_count=stage_count,grade='DECLARED_INQUIRY_CHAIN_NOT_ACTUAL_MEASUREMENT_OR_ISSUER_AUTHORITY')


def advance(chain,scoped,answer,*args,**options):
    reuse=_reusable_inputs(args,options)
    c,old=_replay(chain,*args,**options)
    if old['status']!='NEXT_MEASUREMENT':raise ValueError('no live certified measurement')
    stage=chain.stages[-1];new=InquiryChain(chain.stages[:-1]+(replace(stage,history=stage.history+((scoped,answer),)),))
    state=_continue_verified(c,new.stages[-1],old,len(new.stages)) if reuse else replay(new,*args,**options)
    return dict(chain=new,state=state)


def replan(chain,*args,revised_minimum,offer_budget=16,**options):
    reuse=_reusable_inputs(args,options)
    c,state=_replay(chain,*args,**options);last=chain.stages[-1]
    install_state(c,last.certificate,last.history,state,revised_minimum)
    plan=search_checker(c,offer_budget)
    if not plan['root']['guaranteed']:return dict(status='UNPROVED_POLICY',chain=chain,state=state,plan=plan)
    proof=_extract(plan['root'],c.depth,c);best,worst=c.walk(c.frames,proof,c.depth,c.cash)
    if (best,worst)!=(plan['root']['best_cost'],plan['root']['worst_cost']):raise ValueError('replan cost not verified')
    cert=Certificate(c.digest,proof,best,worst,c.nodes,c.answers);new=InquiryChain(chain.stages+(Stage(cert,(),revised_minimum),))
    final=_continue_verified(c,new.stages[-1],state,len(new.stages),new_stage=True) if reuse else replay(new,*args,**options)
    return dict(status='CERTIFIED',chain=new,state=final,plan=plan)
