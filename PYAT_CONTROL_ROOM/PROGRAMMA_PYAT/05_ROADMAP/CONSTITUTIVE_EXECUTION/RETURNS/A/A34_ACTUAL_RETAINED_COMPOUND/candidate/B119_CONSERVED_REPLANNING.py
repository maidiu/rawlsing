"""Replan from certified declared-answer history, without restoring spent rights.

The prior proof and history are replayed, not caller-supplied state. The new
response premise may weaken, not strengthen, the original minimum. Remaining
horizon and cost ceiling can only decrease. No actual acquisition authority.
"""
from fractions import Fraction as F
from hashlib import sha256
from json import dumps
from B84_ATTEMPT_POLICY_REPLAY import Certificate,Hold
from B106_PARTIAL_QUANTITATIVE_POLICY import CoverChecker,_extract
from B118_CERTIFIED_POLICY_CONTINUATION import continue_policy,follow_verified
from B83_ATTEMPT_AWARE_POLICY import _search
from B115_HYBRID_QUANTITATIVE_COURT import assess
from B91_REFINEMENT_POLICY_REPLAY import _material
from B102_PROOF_WIRE import encode


def install_state(c,prior,history,state,revised_minimum):
    """Rebase an already verified hybrid checker onto its replayed state."""
    if not history or state['status']=='SETTLED':raise ValueError('replan requires a nonterminal attempted history')
    if type(revised_minimum) is not F or not 0<=revised_minimum<=c.minimum:raise ValueError('response premise may only weaken')
    c.minimum=revised_minimum;c.frames=tuple(dict(f) for f in state['attempt_groups'])
    c.depth=state['remaining_depth'];c.cash=state['remaining_cash'];c.prior_spent=state['spent_cost']
    c.prior_status=state['status'];c.nodes=c.answers=0
    c.digest=sha256(dumps(_material(('B119',c.digest,sha256(encode(prior)).hexdigest(),history,revised_minimum,c.depth,c.cash)),separators=(',',':')).encode()).hexdigest()


class HybridContinuationChecker(CoverChecker):
    def __init__(self,*args,**options):
        if options.get('completion_mode')!='HYBRID':raise ValueError('explicit HYBRID replanning required')
        super().__init__(*args,**options);self.frozen,self.names=args[:2]

    def assess(self,projected):
        return assess(self.g,self.rivals,projected,self.roles,self.n,self.prep,self.proof_options,self.alloc,self.frozen,self.names)

    def decide(self,q):
        labels=tuple((r.name,s) for r,s,_,_ in q['classification'])
        held=any(s=='HELD' for _,s in labels)
        settled=all(s in ('NECESSARY','IMPOSSIBLE') for _,s in labels)
        return labels,settled,settled,held,'UNSETTLED'


class ReplanChecker(HybridContinuationChecker):
    def __init__(self,prior,history,*args,revised_minimum,**options):
        state=continue_policy(prior,history,*args,**options)
        super().__init__(*args,**options)
        install_state(self,prior,history,state,revised_minimum)


def search_checker(c,offer_budget):
    if type(offer_budget) is not int or offer_budget<1:raise ValueError('positive offer budget required')
    return _search(c.frames,c.roles,c.d,c.costs,c.sizes,c.order,c.minimum,c.depth,c.cash,offer_budget,c.node_cap,c.answer_cap,c.outcome_cap,c.assess,c.decide)


def replan(prior,history,*args,revised_minimum,offer_budget=16,**options):
    c=ReplanChecker(prior,history,*args,revised_minimum=revised_minimum,**options)
    q=search_checker(c,offer_budget)
    return dict(q,prior_spent=c.prior_spent,prior_status=c.prior_status,remaining_cash=c.cash,remaining_depth=c.depth,grade='MODELED_REPLAN_NOT_ACTUAL_ACQUISITION')


def certify(result,prior,history,*args,revised_minimum,**options):
    c=ReplanChecker(prior,history,*args,revised_minimum=revised_minimum,**options)
    try:
        p=_extract(result['root'],c.depth,c);a,b=c.walk(c.frames,p,c.depth,c.cash)
        if (a,b)!=(result['root']['best_cost'],result['root']['worst_cost']):raise ValueError('claimed residual costs not verified')
    except Hold as e:return dict(status='HELD',reason=str(e))
    return dict(status='CERTIFIED',certificate=Certificate(c.digest,p,a,b,c.nodes,c.answers))


def _verified(certificate,c):
    if (type(certificate) is not Certificate or certificate.digest!=c.digest or type(certificate.best_cost) is not F or type(certificate.worst_cost) is not F or type(certificate.nodes) is not int or type(certificate.answers) is not int):return False
    a,b=c.walk(c.frames,certificate.proof,c.depth,c.cash)
    return (a,b,c.nodes,c.answers)==(certificate.best_cost,certificate.worst_cost,certificate.nodes,certificate.answers)


def verify(certificate,prior,history,*args,revised_minimum,**options):
    try:return _verified(certificate,ReplanChecker(prior,history,*args,revised_minimum=revised_minimum,**options))
    except (Hold,ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError,RecursionError):return False


def continue_replanned(certificate,additional_history,prior,history,*args,revised_minimum,**options):
    c=ReplanChecker(prior,history,*args,revised_minimum=revised_minimum,**options)
    if not _verified(certificate,c):raise ValueError('replanned policy not verified')
    c.nodes=c.answers=0
    q=follow_verified(certificate,additional_history,c)
    return dict(q,total_spent=c.prior_spent+q['spent_cost'],original_history=history,prior_status=c.prior_status)
