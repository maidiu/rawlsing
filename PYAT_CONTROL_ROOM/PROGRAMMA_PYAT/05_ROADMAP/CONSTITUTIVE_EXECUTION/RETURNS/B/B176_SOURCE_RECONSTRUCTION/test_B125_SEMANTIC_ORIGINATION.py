"""B125 compiler and real retained scientific question court."""
import json
from fractions import Fraction as F
import pytest
from B125_SEMANTIC_ORIGINATION import compile_rivals, decode_proposal, originate
from test_D55_ACTUAL_STUDY_TRANSFER import sources


def proposal(signal, axis, values):
    def rival(name, value):
        return dict(name=name, account="Different relational account "+name,
            grounds=[signal["id"]], unmeasured=["material mechanism remains unmeasured"],
            claims=[dict(event=dict(axes=[axis],cells=[[value]]),
                         given=dict(axes=[],cells=[[]]),lo="1/2",hi="1",min_n=1)])
    return dict(reason="Competing nominal predictions",rivals=[
        rival("a",values[0]),rival("b",values[1])])


def test_compiler_nominal_nonbinary_and_refusals():
    d={"occupation":("a","b","c"),"care":("low","high")}
    s={"id":"signal","scope":["occupation","care"]}
    p=proposal(s,"occupation",d["occupation"])
    p["rivals"][0]["claims"][0]["event"]["cells"].append(["c"])
    r=compile_rivals(p,d,[s])
    assert len(r["rivals"][0]["claims"][0]["event"]["cells"])==2
    p["rivals"][1]["claims"][0]["event"]["cells"]=[["a"],["c"]]
    with pytest.raises(ValueError,match="identical"):
        compile_rivals(p,d,[s])
    p["rivals"][1]["claims"][0]["event"]["cells"]=[["unmeasured"]]
    with pytest.raises(ValueError,match="unbound"):
        compile_rivals(p,d,[s])
    with pytest.raises(ValueError,match="duplicate"):
        decode_proposal('{"rivals":[],"rivals":[],"reason":"x"}')


def test_real_nominal_origination(tmp_path):
    first,_,_=sources(tmp_path)
    s,p,d=first
    result=originate(s,budget=8)
    assert result["attempted"]==8
    assert result["signals"] and s.calls==0
    assert all(x["cases"]==16 for x in result["signals"])
    assert sum(x[1] for x in result["coverage"])==8
    signal=result["signals"][0]
    axis=signal["scope"][0]
    assert len(compile_rivals(proposal(signal,axis,d[axis]),d,[signal])["rivals"])==2
