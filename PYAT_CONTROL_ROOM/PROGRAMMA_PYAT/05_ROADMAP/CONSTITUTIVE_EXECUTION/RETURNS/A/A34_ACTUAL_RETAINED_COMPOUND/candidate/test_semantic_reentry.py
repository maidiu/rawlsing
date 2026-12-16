"""Actual retained chronology across independently admitted reading editions.
Generated only. No new scientific authority or unheld world/actor output.
"""
from dataclasses import replace
from time import perf_counter
import gc,json,weakref
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from mastra.inquiry import Finding
from mastra.families import Held,Range
from mastra import recipient
from rawlsing_next.pre553_empirical_objects import canonical_json,semantic_hash
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT
from test_actual_retained_compound import reopen
from study_reentry import (start,learn_step,attach_step,inquiry_step,recipe,resume,
                           propose_revision,revise_step)


def packet(s,f):
    p=recipient.c6(s,f,('0','0'),entrance=ENTRY_PARENT,seed=0,slot='test',min_disclosure_cell_n=2)
    m=p.material();assert m['world_or_actor_issuer'] is None and m['actor_state_transition'] is None
    return p.ref


def test_actual_semantic_revision_cold_reentry(tmp_path):
    e=acquire(tmp_path,'ALIGNED');s=study(e);initial=start(s);initial_meanings=dict(s.meanings)
    steps=[learn_step(s.learn('XWYZ')),learn_step(s.learn('XWPQ'))]
    q=s.propose()[0];prior=s.investigate(q);assert isinstance(prior,Range) and (prior.lower,prior.upper)==(0,1)
    steps.append(inquiry_step(s,q,prior))
    f1=s.investigate(q,issuer=lambda axes:issue_followup(e,targets=axes)[0]);assert f1.rate==1
    steps.extend((attach_step(s.acquired[0]),inquiry_step(s,q,f1)))
    e['path'].unlink();assert not e['path'].exists()
    raw_evidence=s.evidence();root=s.panels[q.axes].product_root;ref=packet(s,f1)
    historical_cache=set(s.numerical)
    # Explicitly admitted new interpretation of the same response domain.
    old=s.meanings['P'];m2=dict(s.meanings,P=replace(old,edition='test-2',positive=old.negative,negative=old.positive))
    r2=propose_revision(s,m2,warrant='independently stipulated generated polarity reinterpretation')
    with pytest.raises(Held,match='independent interpretation'):
        revise_step(s,r2,m2,admitted=())
    assert s.meanings==initial_meanings
    steps.append(revise_step(s,r2,m2,admitted=(r2,),prior_steps=steps))
    with pytest.raises(Held,match='meaning changed'):recipient._resolve(s,f1)
    with pytest.raises(Held,match='meaning changed'):packet(s,f1)
    q2=next(x for x in s.propose() if x.axes==q.axes);f2=s.investigate(q2)
    steps.append(inquiry_step(s,q2,f2));assert f2.rate==0 and f2.disposition=='NEGATE'
    assert f2.receipt.ref==f1.receipt.ref and f2.diagnostics.ref==f1.diagnostics.ref
    assert packet(s,f2)==ref and s.evidence()==raw_evidence and set(s.numerical)==historical_cache
    # Restoring a substantive reading is allowed only as a new edition. The
    # previously issued interpretation is not silently revived.
    stale=propose_revision(s,initial_meanings,warrant='attempted old edition reuse')
    with pytest.raises(Held,match='historical interpretation edition reused'):
        revise_step(s,stale,initial_meanings,admitted=(stale,),prior_steps=steps)
    assert s.meanings==m2
    m3=dict(s.meanings,P=replace(old,edition='test-3'))
    r3=propose_revision(s,m3,warrant='independently stipulated revised polarity, new edition')
    steps.append(revise_step(s,r3,m3,admitted=(r3,),prior_steps=steps))
    q3=next(x for x in s.propose() if x.axes==q.axes);f3=s.investigate(q3)
    steps.append(inquiry_step(s,q3,f3));assert f3.rate==1 and f3.receipt.ref==f1.receipt.ref
    assert packet(s,f3)==ref and s.calls==1
    revisions={r2.after:(r2,m2),r3.after:(r3,m3)};admitted=(r2,r3)
    raw=recipe(s,initial,steps);parsed=json.loads(raw);pin=semantic_hash(parsed)
    assert parsed['kind']=='STUDY_REENTRY@2' and parsed['final']['finding_states']==['HISTORICAL_INTERPRETATION','HISTORICAL_INTERPRETATION','CURRENT_INTERPRETATION']
    path=tmp_path/'versioned-itinerary.json';path.write_text(raw)
    # Independent receiver retains authority/product contexts and expected
    # pins, not an existing Study, Finding or its numerical cache.
    cold=reopen(s.cold,e['receipt']);products={p._question_root():reopen(p,e['receipt']) for p in s.acquired}
    args=(cold,s.basis_ref,dict(s.refs),initial_meanings,s.positions)
    oldobjects=tuple(weakref.ref(o) for o in (s,f1,f2,f3));del s,f1,f2,f3;gc.collect()
    assert all(w() is None for w in oldobjects)
    kw=dict(products=products,receipt=path.read_text(),expected_hash=pin,revisions=revisions,admitted_revisions=admitted)
    t=perf_counter();restored=resume(*args,**kw);elapsed=perf_counter()-t
    n=restored.study;assert n.calls==0 and restored.historical_calls==1 and n.meanings==m3
    assert restored.finding_states==('HISTORICAL_INTERPRETATION','HISTORICAL_INTERPRETATION','CURRENT_INTERPRETATION')
    assert isinstance(restored.outcomes[0],Range) and [f.rate for f in n.findings]==[1,0,1]
    assert all(f.receipt.ref==n.findings[-1].receipt.ref and f.diagnostics.ref==n.findings[-1].diagnostics.ref for f in n.findings)
    assert n.evidence()==raw_evidence and n.panels[q.axes].product_root==root
    for f in n.findings[:-1]:
        with pytest.raises(Held,match='meaning changed'):recipient._resolve(n,f)
    assert recipient._resolve(n,n.findings[-1])[0]._question_root()==root
    assert packet(n,n.findings[-1])==ref and not e['path'].exists()
    # Missing/wrong independent revision binding and altered chronology refuse
    # even when the caller supplies an exact hash of the altered receipt.
    with pytest.raises(Held,match='independent interpretation revision admission'):
        resume(*args,**dict(kw,admitted_revisions=(r2,)))
    with pytest.raises(Held,match='exact independently supplied interpretation'):
        resume(*args,**dict(kw,revisions={r2.after:(r2,m2)}))
    wrong=dict(revisions);wrong[r2.after]=(r2,m3)
    with pytest.raises(Held,match='changed interpretation revision binding'):
        resume(*args,**dict(kw,revisions=wrong))
    reordered=json.loads(raw);i=next(i for i,x in enumerate(reordered['steps']) if x['op']=='interpret');reordered['steps'][i],reordered['steps'][i+1]=reordered['steps'][i+1],reordered['steps'][i]
    with pytest.raises(Held,match='changed replay question'):
        resume(*args,**dict(kw,receipt=canonical_json(reordered),expected_hash=semantic_hash(reordered)))
    altered=dict(m3,P=replace(m3['P'],edition='test-4',ancestry=('Y',)))
    with pytest.raises(Held,match='stable-role'):propose_revision(n,altered,warrant='changed ancestry')
    p=next(iter(products.values()));p._resolver.record=replace(p._resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):resume(*args,**kw)
    print('SEMANTIC REENTRY',len(raw.encode()),'bytes; findings',[f.rate for f in n.findings], 'currentness',restored.finding_states,'replay seconds',round(elapsed,3),'historical/new calls',restored.historical_calls,n.calls,flush=True)


def test_live_interpretation_history_cannot_be_omitted(tmp_path):
    e=acquire(tmp_path,'ALIGNED');s=study(e);initial=start(s);original=dict(s.meanings)
    steps=[learn_step(s.learn('XWYZ'))];e['path'].unlink();old=s.meanings['P']
    m2=dict(original,P=replace(old,edition='test-2',positive=old.negative,negative=old.positive))
    r2=propose_revision(s,m2,warrant='admitted generated reinterpretation without a finding')
    steps.append(revise_step(s,r2,m2,admitted=(r2,)))
    m3=dict(original,P=replace(old,edition='test-3'))
    r3=propose_revision(s,m3,warrant='admitted new edition without a finding')
    steps.append(revise_step(s,r3,m3,admitted=(r3,)))
    assert not s.findings and s.calls==0
    revive=propose_revision(s,m2,warrant='attempt to revive intermediate edition without itinerary')
    with pytest.raises(Held,match='historical interpretation edition reused'):
        revise_step(s,revive,m2,admitted=(revive,))
    assert s.meanings==m3
    # A coherent invented short path cannot replace the actual transitions.
    direct=replace(r3,before=r2.before,changes=(('P',old.edition,'test-3'),))
    forged=dict(op='interpret',revision=json.loads(canonical_json(vars(direct))))
    with pytest.raises(Held,match='interpretation chronology'):
        recipe(s,initial,(steps[0],forged))
    raw=recipe(s,initial,steps);kw=dict(products={},receipt=raw,expected_hash=semantic_hash(json.loads(raw)),
        revisions={r2.after:(r2,m2),r3.after:(r3,m3)},admitted_revisions=(r2,r3))
    n=resume(reopen(s.cold,e['receipt']),s.basis_ref,s.refs,original,s.positions,**kw).study
    assert n.meanings==m3 and n.calls==0 and not n.findings
    revive=propose_revision(n,m2,warrant='attempt after independent cold reentry')
    with pytest.raises(Held,match='historical interpretation edition reused'):
        revise_step(n,revive,m2,admitted=(revive,))
    m4=dict(original,P=replace(old,edition='test-4'));r4=propose_revision(n,m4,warrant='fresh admitted edition')
    steps.append(revise_step(n,r4,m4,admitted=(r4,)))
    assert n.meanings==m4 and json.loads(recipe(n,initial,steps))['final']['interpretation']==r4.after
