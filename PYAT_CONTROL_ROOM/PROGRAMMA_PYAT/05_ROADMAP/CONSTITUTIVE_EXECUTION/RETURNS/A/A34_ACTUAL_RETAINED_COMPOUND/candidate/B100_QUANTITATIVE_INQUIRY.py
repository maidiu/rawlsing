"""Use existing attempt-conserving inquiry for frozen quantitative bands.

Fixed-denominator leaves only. Unobserved exposure/context roles are held
until modeled measurements resolve them. Reuse B84 independent transition
and answer-cover replay; terminal quantitative courts are recomputed.
"""
from fractions import Fraction as F
from hashlib import sha256
from json import dumps
from B82_CONTEXT_INQUIRY import _grammar,_counts
from B83_ATTEMPT_AWARE_POLICY import _search
from B84_ATTEMPT_POLICY_REPLAY import Checker,Certificate,Hold,_extract
from B91_REFINEMENT_POLICY_REPLAY import _material
from B99_FROZEN_QUANTITATIVE_BANDS import FrozenBands,_check,_problem,_caps,rivals
from B98_QUANTITATIVE_RIVALS import classify


def _premises(frozen,names,prepare_options,proof_options):
    if type(frozen) is not FrozenBands: raise ValueError('frozen quantitative bands required')
    g=frozen.grammar; names=_check(g,names,frozen.calibration_frames); prep=_caps(prepare_options); proof=dict(proof_options or {})
    if set(proof)-{'query_cap','step_cap','work_cap'} or any(type(v) is not int or v<1 for v in proof.values()): raise ValueError('exact positive proof limits required')
    return g,names,prep,proof,rivals(frozen)


def _assessment(g,rs,projected,roles,n,prep,proof):
    p,m=_problem(g,projected[0].items(),projected[1].items(),roles,n,prep)
    if p is None: return dict(status='HELD',**m)
    return classify(p,rs,**proof)


def policy(frozen,names,left,right,axes,*,left_n,right_n,field_costs,sizes,max_order,
           minimum_fraction=F(1),depth=2,cost_cap=None,offer_budget=16,node_cap=256,answer_cap=2000,outcome_cap=256,
           prepare_options=None,proof_options=None):
    g,names,prep,proof,rs=_premises(frozen,names,prepare_options,proof_options)
    if (type(depth) is not int or not 0<=depth<=4 or any(type(v) is not int or v<1 for v in (offer_budget,node_cap,answer_cap,outcome_cap))
        or cost_cap is not None and (type(cost_cap) is not F or cost_cap<0)): raise ValueError('explicit bounded inquiry limits required')
    p=g.parent; axes=tuple(axes); roles,d,sizes,exposed,positive=_grammar(axes,g.contexts,p.exposure,p.outcome,dict(g.domains),p.exposed,p.positive,field_costs,sizes,max_order,minimum_fraction)
    n=(left_n,right_n); data=(_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n)); frames=tuple({(r,()):c for r,c in f.items()} for f in data)
    def assess(projected): return _assessment(g,rs,projected,roles,n,prep,proof)
    def decide(q):
        if q['status']!='ASSESSED': return tuple((r.name,'HELD') for r in rs),False,False,True,'UNSETTLED'
        labels=tuple((r.name,s) for r,s,_,_ in q['classification']); settled=all(s in ('NECESSARY','IMPOSSIBLE') for _,s in labels)
        return labels,settled,settled,False,'UNSETTLED'
    result=_search(frames,roles,d,field_costs,sizes,max_order,minimum_fraction,depth,cost_cap,offer_budget,node_cap,answer_cap,outcome_cap,assess,decide)
    return dict(result,frozen=frozen,frames=names,grade='QUANTITATIVE_MODELED_INQUIRY_NOT_ACTUAL_MEASUREMENT')


class QuantitativeChecker(Checker):
    def __init__(self,frozen,names,left,right,axes,*,prepare_options=None,proof_options=None,**options):
        g,names,self.prep,self.proof_options,self.rivals=_premises(frozen,names,prepare_options,proof_options)
        self.g=g; p=g.parent
        super().__init__(left,right,axes,g.contexts,p.exposure,p.outcome,dict(g.domains),p.exposed,p.positive,**options)
        self.digest=sha256(dumps(_material(('B100',self.digest,frozen,names,tuple(sorted(self.prep.items())),tuple(sorted(self.proof_options.items())))),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

    def leaf(self,frames):
        ds=[]
        for f in frames:
            d={}
            for (r,_),n in f.items(): d[r]=d.get(r,0)+n
            ds.append(d)
        q=_assessment(self.g,self.rivals,ds,self.roles,self.n,self.prep,self.proof_options)
        if q['status']!='ASSESSED': raise Hold(q.get('reason','QUANTITATIVE_COURT_HELD'))
        labels=tuple((r.name,s) for r,s,_,_ in q['classification'])
        if not all(s in ('NECESSARY','IMPOSSIBLE') for _,s in labels): raise ValueError('quantitative leaf not settled')
        return labels


def certify(policy_result,*args,**options):
    c=QuantitativeChecker(*args,**options)
    try:
        proof=_extract(policy_result['root'],c.depth); a,b=c.walk(c.frames,proof,c.depth,c.cash)
        if (a,b)!=(policy_result['root']['best_cost'],policy_result['root']['worst_cost']): raise ValueError('claimed costs do not replay')
    except Hold as e: return dict(status='HELD',reason=str(e))
    return dict(status='CERTIFIED',certificate=Certificate(c.digest,proof,a,b,c.nodes,c.answers),grade='SELECTED_QUANTITATIVE_POLICY_NOT_OPTIMALITY_OR_ACTUAL_MEASUREMENT')


def verify(certificate,*args,**options):
    try:
        c=QuantitativeChecker(*args,**options)
        if (type(certificate) is not Certificate or certificate.digest!=c.digest or type(certificate.best_cost) is not F or type(certificate.worst_cost) is not F
            or type(certificate.nodes) is not int or type(certificate.answers) is not int): return False
        a,b=c.walk(c.frames,certificate.proof,c.depth,c.cash)
        return (a,b,c.nodes,c.answers)==(certificate.best_cost,certificate.worst_cost,certificate.nodes,certificate.answers)
    except (Hold,ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError): return False
