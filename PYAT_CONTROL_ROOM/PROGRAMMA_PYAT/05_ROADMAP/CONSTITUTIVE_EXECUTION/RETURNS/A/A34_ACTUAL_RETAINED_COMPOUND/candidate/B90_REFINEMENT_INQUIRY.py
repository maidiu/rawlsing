"""Attempt-aware adaptive discrimination of frozen contextual rival laws.

Compose B89's exact frozen grammar, B88's shared count-completion classifier
and B83's shared attempt-conserving search. No source issuance, response
probability, semantic equivalence, causal truth or actual measurement rights.
"""
from fractions import Fraction as F
from B83_ATTEMPT_AWARE_POLICY import _search
from B82_CONTEXT_INQUIRY import _grammar,_counts
from B89_REFINEMENT_RIVALS import Grammar,compile
from B86_FROZEN_CONTEXT_LAWS import _frames
from B93_REFINEMENT_ASSESSMENT import assess as assess_rivals,limits as assessment_limits


def policy(grammar,frames,left,right,axes,*,left_n,right_n,field_costs,sizes,max_order,
           minimum_fraction=F(1),goal='DECISION',depth=2,cost_cap=None,
           offer_budget=16,node_cap=256,answer_cap=2000,outcome_cap=256,assessment_options=None,method='EXHAUSTIVE',proof_options=None):
    if type(grammar) is not Grammar or compile(grammar.parent,grammar.refinements,scope_cap=grammar.scope_cap,rival_budget=grammar.rival_budget).get('grammar')!=grammar:
        raise ValueError('exact frozen rival grammar required')
    frames=_frames(frames); used=set(grammar.parent.frames)
    for v in grammar.refinements: used.update(v.revision_frames)
    if set(frames)&used: raise ValueError('separate validation pair required')
    if (goal not in ('DECISION','UNIQUE') or type(depth) is not int or not 0<=depth<=4
        or any(type(v) is not int or v<1 for v in (offer_budget,node_cap,answer_cap,outcome_cap))
        or (cost_cap is not None and (type(cost_cap) is not F or cost_cap<0))): raise ValueError('explicit bounded joint inquiry limits required')
    p=grammar.parent; axes=tuple(axes)
    roles,d,sizes,exposed,positive=_grammar(axes,grammar.contexts,p.exposure,p.outcome,dict(grammar.domains),p.exposed,p.positive,field_costs,sizes,max_order,minimum_fraction)
    counts=(_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n)); state=tuple({(r,()):n for r,n in f.items()} for f in counts)
    limits,proofs=assessment_limits(method,assessment_options,proof_options)
    def assess(projected):
        return assess_rivals(grammar,projected,roles,d,exposed,positive,(left_n,right_n),method=method,assessment_options=limits,proof_options=proofs)
    def decide(q):
        if q['status']!='ASSESSED': return tuple((r.name,'HELD') for r in grammar.rivals),False,False,True,'SETTLED_NONUNIQUE'
        labels=tuple((r.name,s) for r,s,_,_ in q['classification']); settled=all(s in ('NECESSARY','IMPOSSIBLE') for _,s in labels)
        return labels,settled,goal=='DECISION' or sum(s=='NECESSARY' for _,s in labels)==1,False,'SETTLED_NONUNIQUE'
    result=_search(state,roles,d,field_costs,sizes,max_order,minimum_fraction,depth,cost_cap,offer_budget,node_cap,answer_cap,outcome_cap,assess,decide)
    return dict(result,grammar=grammar,frames=frames,goal=goal,minimum_fraction=minimum_fraction,method=method,
        grade='FROZEN_JOINT_REFINEMENT_INQUIRY_NOT_ACTUAL_ACQUISITION')
