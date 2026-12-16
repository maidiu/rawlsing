"""D15 actual Study batching; compare exact old methods against owner candidate."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
from time import perf_counter
from types import MethodType
from statistics import median
import pytest
import inquiry_original as original
from mastra.inquiry import Study
from mastra.families import Held
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from test_actual_retained_compound import fixture
from rawlsing_next.pre553_saved_durable_delivery import ColdSavedProduct
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError


def summary(out):
    return (out.research.historical_support.conclusion,
        tuple((h.scope,h.prefix,h.exposures,h.historical_support.conclusion,
               tuple((w,r.conclusion,r.packages,r.sources) for w,r in h.prospective))
              for h in out.research.alternatives),
        tuple((h.scope,h.prefix,h.exposures,h.provision.material,
               tuple((p.ref,w.step['state']) for p,w in h.provision.entrances),h.interventions)
              for h in out.recipient.alternatives))


def test_actual_batch_economy(tmp_path,monkeypatch):
    e=fixture(tmp_path,'ALIGNED');s=e.s
    counter=Counter()
    route=ColdSavedProduct.project_retained_questions;live=ColdSavedProduct._live
    def count_route(self,*a,**k):counter['routes']+=1;return route(self,*a,**k)
    def count_live(self,*a,**k):counter['full_admissions']+=1;return live(self,*a,**k)
    monkeypatch.setattr(ColdSavedProduct,'project_retained_questions',count_route)
    monkeypatch.setattr(ColdSavedProduct,'_live',count_live)
    methods=('_read','_live','evidence')
    # The incumbent methods are loaded from its exact preimage, not rewritten.
    def select(cls):
        for name in methods:setattr(s,name,MethodType(getattr(cls,name),s))
    select(original.Study);expected_evidence=s.evidence();expected_live=s._live(e.finding.question)
    select(Study);assert s.evidence()==expected_evidence and s._live(e.finding.question)==expected_live
    measurements={'old':[],'new':[]};observations={}
    for label,cls in [('old',original.Study),('new',Study),('new',Study),('old',original.Study)]:
        select(cls);counter.clear();t=perf_counter();out=e.read();dt=perf_counter()-t
        measurements[label].append((dt,dict(counter)))
        observations[label]=summary(out)
        assert s.calls==1 and not e.e['path'].exists()
    assert observations['old']==observations['new']
    old,new=measurements['old'],measurements['new']
    assert all(x[1]['routes']<old[0][1]['routes'] and x[1]['full_admissions']<old[0][1]['full_admissions'] for x in new)
    print('D15_MEASURES',measurements,'medians',median(x[0] for x in old),median(x[0] for x in new),flush=True)


def test_pinned_smaller_followup_and_revocation(tmp_path):
    e=acquire(tmp_path,'ALIGNED');s=study(e)
    # Earlier panel is a projection of a four-axis source.
    p=s.learn('XWY');s.learn('XWPQ')
    before=s.evidence();fresh,q,_=issue_followup(e,targets=('X','W','Y'))
    s.acquired.append(fresh)
    assert s.project(('X','W','Y'))['selected_product_root']==fresh._question_root()
    read=s._read_many((('X','W','Y'),('X','W','P','Q')))
    assert read[0]['selected_product_root']==p.product_root and read[0]['answer'].ref==p.receipt.ref
    assert s.evidence()==before
    # Original and smaller retained owners must both remain live even though
    # exact panel evidence stays pinned to the original observation.
    fresh._resolver.record=replace(fresh._resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):s.evidence()
