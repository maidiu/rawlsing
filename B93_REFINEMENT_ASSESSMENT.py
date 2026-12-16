"""Explicit bounded assessment routing for frozen contextual rival inquiry.

The fixed-denominator proof route returns the same rival labels, not an
enumeration of all joint vectors. AUTO falls back only for missing nonoutcome
roles; a computational proof cap remains a hold, not a scientific exclusion.
"""
from B88_JOINT_CONTEXT_CONCLUSIONS import joint
from B92_FIXED_DENOMINATOR_FEASIBILITY import prepare,classify


def limits(method,assessment_options=None,proof_options=None):
    a,b=dict(assessment_options or {}),dict(proof_options or {})
    if method not in ('EXHAUSTIVE','FIXED','AUTO'): raise ValueError('explicit joint assessment method required')
    if set(a)-{'signature_cap','allocation_cap','state_cap','pair_cap'} or set(b)-{'variable_cap','compile_cap','query_cap','step_cap','work_cap'}:
        raise ValueError('explicit joint assessment caps required')
    if any(type(v) is not int or v<1 for v in (*a.values(),*b.values())): raise ValueError('positive assessment caps required')
    if method=='EXHAUSTIVE' and b or method=='FIXED' and a: raise ValueError('unused assessment limits')
    return a,b


def assess(grammar,projected,roles,d,exposed,positive,n,*,method='EXHAUSTIVE',assessment_options=None,proof_options=None):
    a,b=limits(method,assessment_options,proof_options); p=grammar.parent
    args=(projected[0].items(),projected[1].items(),roles,grammar.contexts,p.exposure,p.outcome,d,exposed,positive,grammar.scopes,grammar.rivals)
    kw=dict(left_n=n[0],right_n=n[1],scope_cap=grammar.scope_cap,rival_cap=grammar.rival_budget)
    if method!='EXHAUSTIVE':
        f,meta=prepare(*args,**kw,**{k:v for k,v in b.items() if k in ('variable_cap','compile_cap')})
        if f is not None:
            q=classify(f,**{k:v for k,v in b.items() if k not in ('variable_cap','compile_cap')})
            return dict(q,backend='FIXED')
        if method=='FIXED' or meta['reason']!='NONOUTCOME_UNKNOWN': return dict(status='HELD',backend='FIXED',**meta)
        return dict(joint(*args,**kw,**a),backend='EXHAUSTIVE',fallback=meta['reason'])
    return dict(joint(*args,**kw,**a),backend='EXHAUSTIVE')
