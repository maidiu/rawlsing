"""Actual retained archive + Study chronology + common material/C6 reader.
Generated-only B08 source and alternate libz3 test binding.
"""
from dataclasses import replace
from fractions import Fraction as F
from time import perf_counter
import json,gc,weakref
import pytest
from mastra.inquiry import Finding
from mastra.families import Range,Held
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from rawlsing_next.pre553_empirical_objects import semantic_hash,canonical_json
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,HELD_WORLD_STATE
from c6_provision_replay import PinnedEntrance,replay_provisions
from joined_entrance import Prepared,read_profile
from study_reentry import start,learn_step,attach_step,inquiry_step,recipe,resume
import test_actual_retained_compound as owner_fixture


def signature(out):
    v=out.research.revisions
    revisions=None if v is None else (frozenset(v["conflicts"]),
            frozenset(g for g,w in v["revisions"]),frozenset(v["observational_packages"]),v["record"],v["sources"])
    return (out.research.historical_support.conclusion,
            revisions,
            tuple((h.scope,h.prefix,h.exposures,h.provision.material,
                   tuple(p.ref for p,w in h.provision.entrances),
                   tuple((i.withdrawn,i.joint_material_capacity,
                          tuple((g.packet_ref,g.state) for g in i.profiles)) for i in h.interventions))
                   for h in out.recipient.alternatives))


@pytest.mark.parametrize("mode",["ALIGNED","OPPOSED"])
def test_actual_cold_study_and_compound_reentry(tmp_path,monkeypatch,mode):
    # Record the actual calls in the existing compound court, including a
    # retained bound before the independently issued observed discriminant.
    # Wrappers only capture; incumbent Study bodies perform the operations.
    steps=[]; initial=[]; original=owner_fixture.study
    def recording_factory(source):
        s=original(source);initial.append(start(s))
        learn,investigate=s.learn,s.investigate
        nested=False
        def record_learn(axes,*,budget=32):
            p=learn(axes,budget=budget)
            if not nested:steps.append(learn_step(p,budget=budget))
            return p
        def record_inquire(q,*,issuer=None,require_observed=False):
            nonlocal nested
            nested=True
            try:
                if issuer is not None:
                    prior=investigate(q)
                    assert type(prior) is Range and (prior.lower,prior.upper)==(0,1)
                    steps.append(inquiry_step(s,q,prior))
                n=len(s.acquired)
                f=investigate(q,issuer=issuer,require_observed=require_observed)
                steps.extend(attach_step(p) for p in s.acquired[n:])
                steps.append(inquiry_step(s,q,f,require_observed=require_observed))
                return f
            finally:nested=False
        s.learn,s.investigate=record_learn,record_inquire
        return s
    monkeypatch.setattr(owner_fixture,'study',recording_factory)
    e=owner_fixture.fixture(tmp_path,mode,recorded=mode=='OPPOSED')
    s=e.s;assert s.calls==1 and not e.e['path'].exists()
    out=e.read();expected=signature(out)
    accepted=tuple(PinnedEntrance(p,p.ref,0) for p,w in out.recipient.alternatives[0].provision.entrances)
    slice_ref=out.recipient.alternatives[0].provision.base
    # Capture actual original order, not a retrospective sorted panel list.
    raw=recipe(s,initial[0],steps);pin=semantic_hash(json.loads(raw))
    assert [x['op'] for x in steps]==['learn','learn','inquire','attach','inquire']
    assert [x['result']['kind'] for x in steps if x['op']=='inquire']==['bounds','observed']
    path=tmp_path/'study-itinerary.json';path.write_text(raw)
    # Distinct receiver state: reopen real retained products with independent
    # workload/receipt/authority inputs, construct fresh semantic bindings.
    t=perf_counter()
    cold=owner_fixture.reopen(s.cold,e.e['receipt'])
    products={p._question_root():owner_fixture.reopen(p,e.e['receipt']) for p in s.acquired}
    open_time=perf_counter()-t
    bindings=original({**e.e,'cold':cold})
    prepared,binding,admitted=Prepared(e.joined),e.binding,e.admitted
    source_path=e.e['path']
    old_study,old_finding=weakref.ref(s),weakref.ref(e.finding)
    del s,e,out
    gc.collect()
    assert old_study() is None and old_finding() is None
    args=(cold,bindings.basis_ref,bindings.refs,bindings.meanings,bindings.positions)
    kw=dict(products=products,receipt=path.read_text(),expected_hash=pin)
    t=perf_counter();r=resume(*args,**kw);elapsed=perf_counter()-t
    assert r.study is not bindings and r.study.calls==0 and r.historical_calls==1
    assert type(r.outcomes[0]) is Range and type(r.outcomes[1]) is Finding
    assert r.outcomes[1].rate==(1 if mode=='ALIGNED' else 0) and not source_path.exists()
    restored=r.study;f=r.outcomes[-1]
    t=perf_counter();new=read_profile(restored,f,prepared,binding,{'application':(('apply',),)},
              minimum=1,admitted=admitted,slice_ref=slice_ref,entrance=ENTRY_PARENT,
              slot='test',seed=0,interventions=((),('provider',)))
    reader_time=perf_counter()-t
    assert signature(new)==expected
    replayed=replay_provisions(restored,f,accepted)
    assert {p.ref for p,w in replayed}=={a.expected_ref for a in accepted}
    assert all(w.step['state']==HELD_WORLD_STATE and not w.step['cells'] for p,w in replayed)
    assert restored.calls==0 and not source_path.exists()
    print('COLD_STUDY',mode,len(raw.encode()),'archive reopen',round(open_time,3),'itinerary',round(elapsed,3),
          'compound',round(reader_time,3),'historical calls',r.historical_calls,'new calls',restored.calls,flush=True)
    with pytest.raises(Held,match='exact Study replay pin'):resume(*args,**dict(kw,expected_hash='0'*64))
    with pytest.raises(Held,match='replay budget'):resume(*args,**dict(kw,step_budget=4))
    altered=dict(bindings.meanings,P=replace(bindings.meanings['P'],edition='changed'))
    with pytest.raises(Held,match='interpretation'):resume(cold,bindings.basis_ref,bindings.refs,altered,bindings.positions,**kw)
    # Even with a deliberately newly supplied exact hash, exposing the
    # follow-up before its recorded bound changes an actual owner outcome.
    m=json.loads(raw);m['steps'][2],m['steps'][3]=m['steps'][3],m['steps'][2]
    with pytest.raises(Held,match='outcome replay changed'):
        resume(*args,**dict(kw,receipt=canonical_json(m),expected_hash=semantic_hash(m)))
    p=next(iter(products.values()));p._resolver.record=replace(p._resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):resume(*args,**kw)


def test_later_smaller_owner_cannot_rewrite_earlier_learning(tmp_path):
    e=acquire(tmp_path,'ALIGNED');s=study(e);initial=start(s)
    original=s.learn('XWY',budget=4);steps=[learn_step(original,budget=4)]
    # Independently issued smaller covering result wins ordinary routing but
    # not the historical panel pin. The recipe must preserve availability order.
    fresh,_,_=issue_followup(e,targets=tuple('XWY'));s.acquired.append(fresh)
    steps.append(attach_step(fresh));again=s.learn('XWY',budget=6)
    assert s.project(tuple('XWY'))['selected_product_root']==fresh._question_root()
    assert again.product_root==original.product_root and again.receipt.ref==original.receipt.ref
    steps.append(learn_step(again,budget=6));e['path'].unlink()
    raw=recipe(s,initial,steps);pin=semantic_hash(json.loads(raw))
    cold=owner_fixture.reopen(s.cold,e['receipt']);f=owner_fixture.reopen(fresh,e['receipt'])
    args=(cold,s.basis_ref,s.refs,s.meanings,s.positions);products={f._question_root():f}
    recovered=resume(*args,products=products,receipt=raw,expected_hash=pin)
    assert recovered.study.panels[tuple('XWY')]==again and recovered.study.calls==0
    m=json.loads(raw);m['steps'][0],m['steps'][1]=m['steps'][1],m['steps'][0]
    with pytest.raises(Held,match='panel replay changed'):
        resume(*args,products=products,receipt=canonical_json(m),expected_hash=semantic_hash(m))
