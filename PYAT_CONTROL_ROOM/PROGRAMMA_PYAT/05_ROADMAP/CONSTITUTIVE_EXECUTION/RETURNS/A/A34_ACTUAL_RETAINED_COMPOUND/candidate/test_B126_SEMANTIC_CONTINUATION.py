"""Controlled algebra and actual retained incumbent Study product courts."""
import json
from dataclasses import replace
from fractions import Fraction as F
import pytest
import z3
from mastra.families import Held
from B125_SEMANTIC_ORIGINATION import compile_rivals
from B126_SEMANTIC_CONTINUATION import _prepare, _concrete, _symbolic, pursue, step
from test_D55_ACTUAL_STUDY_TRANSFER import sources
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError


def packet(signal, axis, states):
    def rival(name, value):
        return dict(name=name,account="Alternative mechanism "+name,
            grounds=[signal["id"]],unmeasured=["independent institutional relation"],
            claims=[dict(event=dict(axes=[axis],cells=[[value]]),
              given=dict(axes=[],cells=[[]]),lo="3/4",hi="1",min_n=1)])
    return dict(reason="Separate rival predictions",rivals=[
        rival("first",states[0]),rival("second",states[1])])


def test_symbolic_matches_nominal_concrete_all_counts():
    d={"occupation":("a","b","c")}
    sig={"id":"s","scope":["occupation"]}
    rivals=compile_rivals(packet(sig,"occupation",d["occupation"]),d,[sig])["rivals"]
    prepared,groups=_prepare(rivals,("occupation",))
    for a in range(4):
        for b in range(4):
            for c in range(4):
                t={("a",):a,("b",):b,("c",):c}
                i,j,_=_concrete(t,prepared,groups)
                symbolic=_symbolic({k:z3.IntVal(v) for k,v in t.items()},prepared,groups)
                assert tuple(z3.simplify(v).as_long() for v in symbolic[:-1])==i+j
                assert z3.simplify(symbolic[-1]).as_long()==sum(v*3**n for n,v in enumerate(i+j))


def test_real_retained_semantic_cycle_and_resistance(tmp_path):
    first,_,_=sources(tmp_path)
    s,p,d=first
    prompts=[]
    def proposer(raw):
        x=json.loads(raw);prompts.append(x)
        signal=x["configurations"][0]
        axis=signal["scope"][0]
        return json.dumps(packet(signal,axis,x["roles"][axis]["states"]))
    result=pursue(s,proposer,rounds=3,scan_budget=8)
    assert len(result["history"])==3
    assert result["stop"]=="ROUND_LIMIT"
    assert sum(r["origin"]["attempted"] for r in result["history"])==24
    assert all(r["origin"]["remaining"]>0 for r in result["history"])
    assert prompts[1]["previous_dispositions"]
    for row in result["history"]:
        a=row["assessment"]
        assert a["grade"]=="OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY"
        assert a["observed_n"]==16 and a["request"] is None
        assert all(r["claims"][0]["denominator"]==16 for r in a["rivals"])
        assert any(r["status"]=="PREDICTION_CONTRADICTED" for r in a["rivals"])
    assert s.calls==0
    changed=json.loads(json.dumps(result["history"]))
    changed[0]["active"][0]["account"]="changed"
    with pytest.raises(Held,match="changed inquiry"):
        step(s,proposer,history=changed,scan_budget=8)
    resolver=s.acquired[0]._resolver
    resolver.record=replace(resolver.record,currentness="REVOKED")
    with pytest.raises((Held,WorkloadAdmissionError)):
        step(s,proposer,history=result["history"],scan_budget=8)


def test_model_cannot_mutate_study(tmp_path):
    first,_,_=sources(tmp_path)
    s,p,d=first
    prior=dict(s.meanings)
    def corrupt(raw):
        s.meanings.clear()
        return '{"reason":"none","rivals":[]}'
    with pytest.raises(Held,match="mutated"):
        step(s,corrupt,scan_budget=4)
    assert s.meanings==prior and s.calls==0
