"""Actual generated retained contextual itinerary, not original-source authority."""
from dataclasses import replace
import json,gc,weakref
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from mastra.families import Held
from rawlsing_next.pre553_empirical_objects import canonical_json,semantic_hash
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from test_actual_retained_compound import reopen
from study_reentry import (start,learn_step,attach_step,context_step,recipe,resume,
                          propose_revision,revise_step)


def pin(raw):
    return dict(receipt=raw,expected_hash=semantic_hash(json.loads(raw)))


def reopen_all(s,e,meanings):
    return ((reopen(s.cold,e['receipt']),s.basis_ref,dict(s.refs),meanings,s.positions),
            {p._question_root():reopen(p,e['receipt']) for p in s.acquired})


def test_actual_contextual_cold_continuation(tmp_path):
    e=acquire(tmp_path,'ALIGNED');s=study(e);initial=start(s);meanings=dict(s.meanings)
    steps=[learn_step(s.learn('XWYZ')),learn_step(s.learn('XWPQ'))]
    fresh,_,_=issue_followup(e,targets=('Y','Q'))
    s.acquired.append(fresh);steps.extend((attach_step(fresh),learn_step(s.learn(('Y','Q')))))
    focus=('Y','Q','X','W')
    opts=dict(budget=1000,max_order=2,rounds=2,focus=focus,offer_budget=1)
    denied,step=context_step(s,**opts);steps.append(step)
    assert denied[-1]['state']=='NO_AUTHORIZED_DISCRIMINANT'
    pending,step=context_step(s,**opts,authorized_offers=(focus,));steps.append(step)
    assert pending[-1]['state']=='NO_ISSUER_OR_BUDGET'
    done,step=context_step(s,**opts,authorized_offers=(focus,),jobs=1,
                            issuer=lambda q:issue_followup(e,targets=q)[0]);steps.append(step)
    assert [x['state'] for x in done]==['RECEIVED','OBSERVED_FOCUS']
    assert len(step['products'])==1 and s.calls==1
    raw=recipe(s,initial,steps)
    assert json.loads(raw)['kind']=='STUDY_REENTRY@3'
    with pytest.raises(Held,match='contextual inquiry chronology'):
        recipe(s,initial,steps[:-2]+steps[-1:])
    e['path'].unlink();args,products=reopen_all(s,e,meanings)
    old=weakref.ref(s);del s,done,denied,pending;gc.collect();assert old() is None
    recovered=resume(*args,products=products,**pin(raw));s=recovered.study
    assert s.calls==0 and recovered.historical_calls==1 and not e['path'].exists()
    assert recipe(s,initial,steps)==raw
    assert [x[-1]['state'] for x in recovered.outcomes]==[
        'NO_AUTHORIZED_DISCRIMINANT','NO_ISSUER_OR_BUDGET','OBSERVED_FOCUS']
    assert s.discover_relations(focus,budget=100,max_order=2)['atlas'].cases==16
    with pytest.raises(Held,match='context replay'):
        resume(*args,products=products,context_scan_budget=1,**pin(raw))
    bad=json.loads(raw);bad['historical_calls']=0
    with pytest.raises(Held,match='historical contextual acquisition'):
        resume(*args,products=products,**pin(canonical_json(bad)))
    bad=json.loads(raw);bad['steps'][-1]['result'][0]['state']='ROUND_LIMIT'
    with pytest.raises(Held,match='context inquiry outcome replay changed'):
        resume(*args,products=products,**pin(canonical_json(bad)))
    # Continue under an independently admitted reading revision, retaining the
    # old contextual steps at their actual earlier interpretation.
    new=dict(s.meanings,P=replace(s.meanings['P'],edition='context-test-2',
        positive=s.meanings['P'].negative,negative=s.meanings['P'].positive))
    revision=propose_revision(s,new,warrant='generated contextual interpretation change')
    steps.append(revise_step(s,revision,new,admitted=(revision,)))
    observed,step=context_step(s,**opts);steps.append(step)
    assert observed[-1]['state']=='OBSERVED_FOCUS'
    raw2=recipe(s,initial,steps)
    args2,products2=reopen_all(s,e,meanings)
    again=resume(*args2,products=products2,revisions={revision.after:(revision,new)},
        admitted_revisions=(revision,),predecessor_receipt=raw,
        predecessor_hash=pin(raw)['expected_hash'],**pin(raw2))
    assert again.study.calls==0 and again.historical_calls==1
    assert recipe(again.study,initial,steps)==raw2
    p=next(iter(products.values()));p._resolver.record=replace(p._resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):
        resume(*args,products=products,**pin(raw))
