"""Hybrid mathematical receipt on the incumbent retained complete-case owner.

All counts and frame identities come from B97's exact Study reader. Genuine
partial eligible cohorts require a separate owner-qualified ingress. No
imputation, acquisition, extra eligible rows, or replacement evidence owner.
"""
from dataclasses import dataclass
from B99_FROZEN_QUANTITATIVE_BANDS import FrozenBands
from B97_RETAINED_PROOF_RECEPTION import read_pair,recheck_pair
from B117_HYBRID_ASSESSMENT_RECEIPTS import certify,verify,HybridReceipt
from B102_PROOF_WIRE import encode,decode


@dataclass(frozen=True)
class RetainedHybrid:
    grounds: tuple
    wire: bytes


def receive(source,panel,source_pin,request,frozen,*,receipt=None,prepare_options=None,proof_options=None,allocation_options=None,wire_options=None):
    from mastra.families import Held
    if type(frozen) is not FrozenBands:raise ValueError('frozen quantitative bands required')
    panel,tp,l,r,x,roles,a,b,names,n=read_pair(source,panel,source_pin,request,frozen.grammar)
    grounds=(l[0],r[0],panel,tp,x);args=(frozen,names,a,b,roles)
    opts=dict(left_n=n[0],right_n=n[1],prepare_options=prepare_options,proof_options=proof_options,allocation_options=allocation_options)
    wire_opts=dict(wire_options or {})
    if receipt is None:
        q=certify(*args,**opts)
        if q['status']!='HELD':
            try:wire=encode(q['receipt'],**wire_opts)
            except ValueError as e:q=dict(status='HELD',reason='WIRE_LIMIT_OR_FORMAT',detail=str(e))
            else:q=dict(q,receipt=RetainedHybrid(grounds,wire))
    else:
        if type(receipt) is not RetainedHybrid or receipt.grounds!=grounds:raise Held('changed hybrid proof grounds')
        try:c=decode(receipt.wire,**wire_opts)
        except (ValueError,TypeError) as e:raise Held('hybrid receipt wire refused') from e
        if type(c) is not HybridReceipt:raise Held('wrong hybrid receipt type')
        labels=verify(c,*args,**opts)
        if labels is None:raise Held('retained hybrid proof not verified')
        q=dict(status='PARTIALLY_VERIFIED' if any(s=='HELD' for _,s in labels) else 'VERIFIED',labels=labels,receipt=receipt)
    recheck_pair(source,request,panel,tp,l,r)
    return dict(q,observed_n=n,partial_ingress='NOT_ADMITTED_COMPLETE_CASE_OWNER_ONLY',grade='INCUMBENT_RETAINED_HYBRID_PROOF_NOT_TOTAL_ELIGIBILITY_OR_SOURCE_AUTHORITY')
