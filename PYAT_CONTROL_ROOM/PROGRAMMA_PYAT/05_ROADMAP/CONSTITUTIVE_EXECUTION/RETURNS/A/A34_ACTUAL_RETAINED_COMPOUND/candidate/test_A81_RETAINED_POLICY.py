"""Exact retained Study reaches B70–75 without fabricating incomplete observations."""
from dataclasses import replace
from fractions import Fraction as F
import pytest
from test_D55_ACTUAL_STUDY_TRANSFER import sources
from mastra.families import Held
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError


def test_retained_training_rivals_and_certified_decisions(tmp_path):
    a,b,c=sources(tmp_path)
    s,p,dom=a
    mapping={k:(k,tuple((v,v) for v in dom[k])) for k in ('Y','P')}
    discovery=dict(event_order=2,event_budget=4,nominations=4,order=0,
                   scope_budget=0,partition_budget=1,forest_budget=0)
    inquiry=dict(field_costs={k:F(1) for k in mapping},sizes=(1,),max_order=1,depth=1)
    def run(target,**kw):
        t,q,_=target
        args=dict(target_study=t,target_panel=q.axes,target_frame=q.receipt.ref.content_hash,
                  mapping=mapping,discovery_options=discovery,inquiry_options=inquiry)
        args.update(kw)
        return s.plan_frozen_scientific_inquiry(p.axes,p.receipt.ref.content_hash,
                   ('Y','P'),(),('X','W'),dom,**args)
    x,y=run(b),run(c)
    assert x['frozen']==y['frozen'] and x['rivals']==y['rivals']
    assert len(x['frozen'].hypotheses)==4
    assert dict(x['inquiry']['root']['classification'])['global:replication']=='NECESSARY'
    assert dict(y['inquiry']['root']['classification'])['global:reversal']=='NECESSARY'
    assert x['certificate']['status']==y['certificate']['status']=='CERTIFIED'
    assert x['certificate']['worst_cost']==y['certificate']['worst_cost']==0
    assert x['target_pin']!=y['target_pin'] and x['source_pin']==y['source_pin']
    assert s.calls==b[0].calls==c[0].calls==0
    with pytest.raises(Held,match='target frame'):
        run(b,target_frame='forged')
    with pytest.raises(ValueError,match='eligible count'):
        run(b,inquiry_options={**inquiry,'eligible_n':17})
    resolver=c[0].acquired[0]._resolver
    resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):
        run(c)
