"""Actual live retained comparison batch, immutable training reuse only."""
from dataclasses import replace
from time import perf_counter
from statistics import median
import pytest
import B66_FROZEN_TRANSFER as b66
from test_D55_ACTUAL_STUDY_TRANSFER import sources,compare
from mastra.inquiry import Study
from mastra.families import Held
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError


def batch(a,bs,**kw):
    s,p,dom=a;opts=dict(event_order=2,event_budget=4,nominations=4,order=0,scope_budget=0,partition_budget=1,forest_budget=0)
    opts.update(kw);mapping={k:(k,tuple((v,v) for v in dom[k])) for k in ('Y','P')}
    reqs=tuple((t,q.axes,q.receipt.ref.content_hash,mapping) for t,q,_ in bs)
    return s.compare_frozen_minority_many(p.axes,p.receipt.ref.content_hash,('Y','P'),(),('X','W'),dom,comparisons=reqs,**opts)


def test_batch_actual_parity_and_economy(tmp_path,monkeypatch):
    a,b,c=sources(tmp_path);orig=b66.freeze;called=[];reads=[];original=Study._scientific_panel
    def tracked(*args,**kw):called.append(1);return orig(*args,**kw)
    def read(self,panel):reads.append(self);return original(self,panel)
    monkeypatch.setattr(b66,'freeze',tracked);monkeypatch.setattr(Study,'_scientific_panel',read)
    before=tuple(compare(a,x) for x in (b,c));assert len(called)==2 and reads.count(a[0])==4
    called.clear();reads.clear();after=batch(a,(b,c));assert before==after and len(called)==1 and reads.count(a[0])==2
    assert reads.count(b[0])==reads.count(c[0])==2
    # Returned training objects do not share mutable descendants.
    after[0]['training']['held']='changed';assert after[1]['training']==before[1]['training']
    assert a[0].calls==b[0].calls==c[0].calls==0
    with pytest.raises(ValueError,match='finite'):batch(a,(b,c),target_budget=1)
    with pytest.raises(Held,match='distinct'):batch(a,(b,a))
    print('BATCH freezes 2->1 source live reads 4->2')


def test_live_refusal_after_later_target(tmp_path,monkeypatch):
    a,b,c=sources(tmp_path);old=b66.evaluate;seen=[]
    def revoke(*args,**kw):
        ans=old(*args,**kw);seen.append(1)
        if len(seen)==2:a[0].meanings['Y']=replace(a[0].meanings['Y'],edition='changed during later target')
        return ans
    monkeypatch.setattr(b66,'evaluate',revoke)
    with pytest.raises(Held,match='changed frozen'):batch(a,(b,c))
    assert len(seen)==2
    monkeypatch.setattr(b66,'evaluate',old)
    r=c[0].acquired[0]._resolver;r.record=replace(r.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):batch(a,(b,c))
