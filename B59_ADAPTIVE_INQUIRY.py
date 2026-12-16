"""B59: answer-conditioned two-stage partial-response inquiry.

Compose B58's exact answer enumeration and minimax planner. No actual answer
is chosen, no expected cost is invented, and no offer is authorized here.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import comb
from B58_ROBUST_INQUIRY import Offer, _frame, _offer, _compositions, _objective, apply, plan

@dataclass(frozen=True)
class Branch:
    answer: tuple
    state: object
    disposition: str
    next_offer: str | None
    continuation_cost: F | None
    second_trials: tuple
    held: tuple

@dataclass(frozen=True)
class Policy:
    first: str
    first_cost: F
    branches: tuple
    guaranteed: bool
    worst_cost: F | None
    cheapest_cost: F | None
    stopped: int
    all_search_complete: bool
    grounds: tuple


def adaptive(strata,offers,objective,*,first_budget=32,answer_budget=10000,cost_cap=None):
    """Evaluate first offers and complete answer-conditioned second menus.

    Each branch stops only on an identified sign (including exact zero).
    Otherwise choose least cost among evaluated second offers that guarantee
    identification for *all* their possible answers. No later offer may use
    the first's original partial cell. Budget exhaustion is an epistemic hold.
    """
    rs=_frame(strata); frame=dict(rs); offers=tuple(offers)
    if (type(first_budget) is not int or first_budget<0 or type(answer_budget) is not int or answer_budget<0
        or (cost_cap is not None and (type(cost_cap) is not F or cost_cap<=0))):
        raise ValueError('explicit bounded adaptive search required')
    if len({o.name for o in offers})!=len(offers): raise ValueError('duplicate offer identity')
    keys={o.name:_offer(o,frame) for o in offers}
    base=_objective(rs,objective); policies=[]; held=[]; spent=0
    grounds=(tuple((c,tuple(d.items())) for c,d in rs),offers,objective)
    if base.sign is not None:
        return dict(baseline=base,policies=(),held=(),unvisited=len(offers),answer_trials=0,
            already_identified=True,grade='MODELED_ADAPTIVE_INQUIRY_NOT_ISSUANCE')
    for first in offers[:first_budget]:
        if cost_cap is not None and first.cost>cost_cap:
            held.append((first.name,'COST_CAP',0)); continue
        count=comb(first.n+len(keys[first.name])-1,len(keys[first.name])-1)
        if count>answer_budget-spent:
            held.append((first.name,'FIRST_ANSWER_BUDGET',count)); continue
        # Reserve all first-answer computations, even if second-stage budget
        # runs out. No early answer branches silently disappear.
        spent+=count; branches=[]; paths=[]; complete=True; stopped=0
        for ans in _compositions(first.n,len(keys[first.name])):
            successor=apply(rs,(first,),(ans,)); current=_objective(successor,objective)
            if current.sign is not None:
                branches.append(Branch(ans,current,'STOP_IDENTIFIED',None,F(),(),()))
                stopped+=1; paths.append(first.cost); continue
            second=tuple(o for o in offers if (o.context,o.pattern)!=(first.context,first.pattern)
                         and (cost_cap is None or first.cost+o.cost<=cost_cap))
            result=plan(successor,second,objective,max_package=1,candidate_budget=len(second),answer_budget=answer_budget-spent)
            spent+=result['answer_trials']; trials=result['trials']; holds=result['held']
            search_complete=not holds and not result['unvisited']; complete &= search_complete
            good=tuple(t for t in trials if t.guarantees_sign)
            if good:
                winner=min(good,key=lambda t:(t.cost,t.offers))
                branches.append(Branch(ans,current,'PROVED_SECOND' if search_complete else 'PROVED_SECOND_PARTIAL_MENU',
                    winner.offers[0],winner.cost,trials,holds)); paths.append(first.cost+winner.cost)
            else:
                state='NO_GUARANTEE_IN_MENU' if search_complete else 'HELD_SECOND_SEARCH'
                branches.append(Branch(ans,current,state,None,None,trials,holds))
        guaranteed=len(paths)==len(branches)
        policies.append(Policy(first.name,first.cost,tuple(branches),guaranteed,
            max(paths) if guaranteed else None,min(paths) if guaranteed else None,stopped,complete,grounds))
    good=tuple(p for p in policies if p.guaranteed)
    # Preserve all evaluated policies, including adverse branches. This is
    # a minimax cost ordering among proven policies, not a universal optimum.
    best=tuple(p.first for p in good if p.worst_cost==min(q.worst_cost for q in good))
    return dict(baseline=base,policies=tuple(policies),least_worst_cost=best,held=tuple(held),
        unvisited=max(0,len(offers)-first_budget),answer_trials=spent,already_identified=False,
        grade='MODELED_ADAPTIVE_INQUIRY_NOT_ISSUANCE')


def receive_first(strata,offers,objective,policy,answer,*,replay_budget=10000):
    """Replay a specified first answer and retrieve its advisory continuation.

    This checks the exact count-law state of the branch, not native evidence
    provenance. The returned answer never grants permission for a second job.
    """
    if type(policy) is not Policy: raise ValueError('adaptive policy required')
    offers=tuple(offers); rs=_frame(strata)
    if policy.grounds!=(tuple((c,tuple(d.items())) for c,d in rs),offers,objective):
        raise ValueError('changed first-answer grounds')
    first=next(o for o in offers if o.name==policy.first)
    answer=tuple(answer)
    branch=next((b for b in policy.branches if b.answer==answer),None)
    if branch is None: raise ValueError('answer outside evaluated first policy')
    next_frame=apply(rs,(first,),(answer,))
    if _objective(next_frame,objective)!=branch.state:
        raise ValueError('changed first-answer decision grounds')
    second=None if branch.next_offer is None else next(o for o in offers if o.name==branch.next_offer)
    if second is not None:
        if ((second.context,second.pattern)==(first.context,first.pattern)
            or branch.continuation_cost!=second.cost or branch.state.sign is not None):
            raise ValueError('invalid continuation')
        checked=plan(next_frame,(second,),objective,max_package=1,candidate_budget=1,answer_budget=replay_budget)
        if (len(checked['trials'])!=1 or not checked['trials'][0].guarantees_sign
            or checked['trials'][0] not in branch.second_trials):
            raise ValueError('continuation proof not replayed')
    elif branch.disposition=='STOP_IDENTIFIED' and branch.state.sign is None:
        raise ValueError('unidentified stopping state')
    return next_frame,branch,second
