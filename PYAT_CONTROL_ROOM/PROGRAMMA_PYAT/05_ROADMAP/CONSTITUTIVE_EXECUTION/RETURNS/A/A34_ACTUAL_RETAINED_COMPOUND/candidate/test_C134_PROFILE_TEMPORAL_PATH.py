"""Exact conditional predecessor, local profile support, no trajectory inference."""
from types import SimpleNamespace as N
from dataclasses import replace
import pytest
from C134_PROFILE_TEMPORAL_PATH import TransitionRule,_join

def fixture():
    def packet(ref,ent='parent'):
        return N(ref=ref,material=lambda:dict(entrance=ent,scenario_slot_not_actor_id='fictional'))
    def side(scope,packets):
        return N(cases=(N(scope=scope,provisions=((None,N(entrances=tuple((p,None) for p in packets))),)),))
    def witness(e,yes=False):return N(episode=e,qualified_without_unresolved_history=yes)
    def profile(scope,ref,cell,ws):
        return N(scope=scope,entrance_ref=ref,profile=cell,upper=bool(ws),witnesses=tuple(ws))
    l,r=('L',),('R',)
    lp=packet('lp');ln=packet('ln','nadia');rp=packet('rp');rn=packet('rn','nadia')
    left=N(state='COMPLETE_BOUNDED_FORWARD_PROFILE_STAFFING',profiles=(
        profile(l,'lp',('a',),(witness('pre'),witness('not-traversed',True))),
        profile(l,'ln',('a',),(witness('pre',True),))))
    right=N(state=left.state,profiles=(
        profile(r,'rp',('b',),(witness('post'),)),
        profile(r,'rn',('b',),(witness('post',True),)),
        profile(r,'rp',('c',),())))
    transitions=(N(predecessor='pre',successor='post',left_scope=l,right_scope=r),
                 N(predecessor='pre',successor='blocked',left_scope=l,right_scope=r))
    base=N(state='COMPLETE_CONDITIONAL_TEMPORAL_MATERIAL_READ',profile_readings=(left,right),
           left=side(l,(lp,ln)),right=side(r,(rp,rn)),transitions=transitions,
           temporal={'state':'NONCOMPARABLE__NO_MOVEMENT','movement':None})
    return base,TransitionRule(None,None,None,'worker',None,'explicit open fictional transition')

def test_exact_pairing_separate_from_temporal_science():
    base,rule=fixture()
    out=_join(base,rule,budget=10)
    assert out.state=='COMPLETE_BOUNDED_HYPOTHETICAL_PROFILE_PATHS'
    assert len(out.witnesses)==2 and out.visited==4
    assert {w.historical_qualification for w in out.witnesses}=={
        'BOTH_LOCAL_PATHS_QUALIFIED','CONDITIONAL_HISTORY_UNRESOLVED'}
    assert all(w.material.successor=='post' and all(a.episode=='pre' for a in w.earlier_staffing)
               for w in out.witnesses)
    assert out.unmatched==(('pre','blocked','NO_LATER_PROFILE_STAFFING'),)
    assert out.individual_transition is out.trajectory_probability is None
    assert base.temporal['movement'] is None
    bad=_join(base,replace(rule,allowed=()),budget=10)
    assert not bad.witnesses and bad.unmatched[0][-1]=='NO_ADMITTED_PROFILE_PAIR'
    good=_join(base,replace(rule,allowed=((('a',),('b',)),)),budget=10)
    assert good.witnesses==out.witnesses
    held=_join(base,rule,budget=3)
    assert held.state=='HELD_PAIRED_PROFILE_BUDGET' and not held.witnesses
