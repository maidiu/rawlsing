"""Actual continuing Study replay, not source or interpretation authority."""
from dataclasses import replace
from fractions import Fraction as F
import gc,json,weakref
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from mastra.families import Held,Range
from mastra.inquiry import Finding
from mastra import recipient
from rawlsing_next.pre553_empirical_objects import canonical_json,semantic_hash
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from test_actual_retained_compound import reopen
from test_semantic_reentry import packet
from study_reentry import start,learn_step,attach_step,inquiry_step,recipe,resume,propose_revision,revise_step


def pinned(raw):
    return dict(receipt=raw,expected_hash=semantic_hash(json.loads(raw)))


def open_again(s,e,initial_meanings):
    return ((reopen(s.cold,e['receipt']),s.basis_ref,dict(s.refs),dict(initial_meanings),s.positions),
            {p._question_root():reopen(p,e['receipt']) for p in s.acquired})


def first(e):
    s=study(e);initial=start(s);meanings=dict(s.meanings)
    steps=[learn_step(s.learn('XWYZ')),learn_step(s.learn('XWPQ'))]
    q=s.propose()[0];bound=s.investigate(q)
    assert type(bound) is Range and (bound.lower,bound.upper)==(0,1)
    steps.append(inquiry_step(s,q,bound))
    f=s.investigate(q,issuer=lambda axes:issue_followup(e,targets=axes)[0])
    assert f.rate==0 and s.calls==1
    steps.extend((attach_step(s.acquired[0]),inquiry_step(s,q,f)))
    return s,initial,meanings,steps,recipe(s,initial,steps)


def test_continued_acquisition_after_cold_resume(tmp_path):
    e=acquire(tmp_path,'OPPOSED');s,initial,meanings,steps,raw1=first(e)
    packet1=packet(s,s.findings[-1]);args,products=open_again(s,e,meanings)
    old=weakref.ref(s);del s;gc.collect();assert old() is None
    r=resume(*args,products=products,**pinned(raw1));s=r.study
    assert s.calls==0 and r.historical_calls==1
    assert recipe(s,initial,steps)==raw1 # exact unchanged re-emission
    # A second independently issued observation after the cold boundary.
    q2=next(q for q in s.propose() if q.axes==tuple('XWYQ'))
    b=s.investigate(q2);assert type(b) is Range and b.lower==b.upper==F(1,2)
    steps.append(inquiry_step(s,q2,b));f=s.investigate(q2,require_observed=True,issuer=lambda axes:issue_followup(e,targets=axes)[0]);assert f.rate==F(1,2) and s.calls==1
    steps.extend((attach_step(s.acquired[-1]),inquiry_step(s,q2,f,require_observed=True)))
    e['path'].unlink();assert not e['path'].exists();packet2=packet(s,f)
    # Advance meaning after the two observations. Earlier editions remain history.
    m2=dict(s.meanings,P=replace(s.meanings['P'],edition='test-2',positive=s.meanings['P'].negative,negative=s.meanings['P'].positive))
    revision=propose_revision(s,m2,warrant='admitted generated reinterpretation after second acquisition')
    steps.append(revise_step(s,revision,m2,admitted=(revision,)))
    q3=next(q for q in s.propose() if q.axes==tuple('XWYP'));f3=s.investigate(q3)
    steps.append(inquiry_step(s,q3,f3));assert f3.rate==1 and packet(s,f3)==packet1
    raw2=recipe(s,initial,steps);assert json.loads(raw2)['historical_calls']==2
    # Removing the earlier bound would leave final observed state unchanged;
    # the accepted prefix must nonetheless be conserved.
    with pytest.raises(Held,match='accepted Study itinerary'):
        recipe(s,initial,steps[:2]+steps[3:])
    args2,products2=open_again(s,e,meanings);rev={revision.after:(revision,m2)}
    prior=dict(predecessor_receipt=raw1,predecessor_hash=pinned(raw1)['expected_hash'])
    kw=dict(products=products2,revisions=rev,admitted_revisions=(revision,),**pinned(raw2),**prior)
    old=weakref.ref(s);del r,s,f,f3;gc.collect();assert old() is None
    rr=resume(*args2,**kw);n=rr.study
    assert n.calls==0 and rr.historical_calls==2 and [f.rate for f in n.findings]==[0,F(1,2),1]
    assert rr.finding_states==('HISTORICAL_INTERPRETATION','CURRENT_INTERPRETATION','CURRENT_INTERPRETATION')
    assert packet(n,n.findings[1])==packet2 and packet(n,n.findings[-1])==packet1
    with pytest.raises(Held,match='meaning changed'):recipient._resolve(n,n.findings[0])
    # A second cold reopen and no new calls must preserve total history.
    assert recipe(n,initial,steps)==raw2
    # The predecessor pins are external, not taken from the new receipt.
    forged=json.loads(raw2);forged['steps'].pop(2);raw_bad=canonical_json(forged)
    with pytest.raises(Held,match='accepted Study itinerary'):
        resume(*args2,**dict(kw,**pinned(raw_bad)))
    forged=json.loads(raw2);forged['historical_calls']=0
    with pytest.raises(Held,match='historical acquisition count'):
        resume(*args2,**dict(kw,**pinned(canonical_json(forged))))
    with pytest.raises(Held,match='predecessor pin'):
        resume(*args2,**dict(kw,predecessor_hash='0'*64))
    # A separately pinned but internally false predecessor result cannot be
    # accepted merely because its prefix and total count match.
    bad_prior=json.loads(raw1);bad_prior['final']['evidence']='0'*64
    bad_raw=canonical_json(bad_prior)
    with pytest.raises(Held,match='predecessor state changed'):
        resume(*args2,**dict(kw,predecessor_receipt=bad_raw,predecessor_hash=semantic_hash(bad_prior)))
    # Third independent cold reentry, now extending an already versioned
    # itinerary. No source acquisition; do not double count historical calls.
    m3=dict(n.meanings,P=replace(meanings['P'],edition='test-3'))
    rev3=propose_revision(n,m3,warrant='new admitted reading after second cold boundary')
    steps.append(revise_step(n,rev3,m3,admitted=(rev3,)))
    q4=next(q for q in n.propose() if q.axes==tuple('XWYP'));f4=n.investigate(q4)
    steps.append(inquiry_step(n,q4,f4));assert f4.rate==0
    raw3=recipe(n,initial,steps);assert json.loads(raw3)['historical_calls']==2
    args3,products3=open_again(n,e,meanings)
    all_rev={**rev,rev3.after:(rev3,m3)}
    rrr=resume(*args3,products=products3,revisions=all_rev,admitted_revisions=(revision,rev3),
        predecessor_receipt=raw2,predecessor_hash=pinned(raw2)['expected_hash'],**pinned(raw3))
    assert rrr.study.calls==0 and rrr.historical_calls==2
    assert [f.rate for f in rrr.study.findings]==[0,F(1,2),1,0]
    assert recipe(rrr.study,initial,steps)==raw3
    p=next(iter(products2.values()));p._resolver.record=replace(p._resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):resume(*args2,**kw)
    print('CONTINUING STUDY',len(raw1.encode()),'->',len(raw2.encode()),'bytes; historical acquisitions',1,'->',rr.historical_calls,'; new cold calls',n.calls,'; findings',[f.rate for f in rrr.study.findings],flush=True)
