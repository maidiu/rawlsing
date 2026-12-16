"""B129: actual retained source, resistance and separate validation frames."""
import json
from dataclasses import replace
import pytest
from test_D55_ACTUAL_STUDY_TRANSFER import sources
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence,Request
from B126_SEMANTIC_CONTINUATION import step
from B129_SEMANTIC_TRANSPORT import compare
from mastra.families import Held
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from test_B128_SEMANTIC_BRIDGE import hypotheses


def test_actual_semantic_transport_revision_and_separate_validation(tmp_path):
    source,validation,adverse=sources(tmp_path)
    s,p,d=source;v,q,_=validation;t,r,_=adverse
    roles=("X","Y","P")
    def initial(raw):
        x=json.loads(raw)
        g=next(k for k in x["configurations"] if {"Y","P"}<=set(k["scope"]))
        return json.dumps(hypotheses(g,{a:x["roles"][a]["states"] for a in ("Y","P")}))
    record=step(s,initial,scan_budget=64,max_signals=32)
    assert [r["status"] for r in record["assessment"]["rivals"]]==[
        "PREDICTION_SURVIVES","PREDICTION_CONTRADICTED"]
    left=s._scientific_panel(p.axes)
    def req(target,panel):
        right=target._scientific_panel(panel.axes)
        c=Correspondence(left[0],right[0],
            tuple((a,a,tuple((x,x) for x in d[a])) for a in roles),
            "generated fixture state correspondence, not real semantic authority")
        return Request(target,panel.axes,c)
    training,holdout=req(t,r),req(v,q)
    seen=[]
    def revise(raw):
        x=json.loads(raw);seen.append(x)
        assert "validation" not in x
        c=x["configurations"][0]
        assert [r["disposition"] for r in c["dispositions"]]==[
            "OBSERVED_TRANSPORT_FAILURE","OBSERVED_CONTEXTUAL_REVERSAL"]
        packet=hypotheses(c,{a:x["roles"][a]["states"] for a in ("Y","P")},True)
        # New contextual operational construct, not just a new label.
        for rv in packet["rivals"]:
            rv["claims"][0]["given"]={"axes":["X"],"cells":[[d["X"][0]]]}
        return json.dumps(packet)
    out=compare(s,p.axes,(record,),(training,),roles=roles,proposer=revise,validation=holdout)
    assert len(seen)==1 and out["revision"]["changed_operation"]
    x=out["revision"]
    assert [r["status"] for r in x["revision_frames"][0]["rivals"]]==[
        "PREDICTION_SURVIVES","PREDICTION_CONTRADICTED"]
    assert [r["status"] for r in x["validation"]["rivals"]]==[
        "PREDICTION_CONTRADICTED","PREDICTION_CONTRADICTED"]
    assert x["source"]["observed_n"]==x["validation"]["observed_n"]==16
    assert all(z.calls==0 for z in (s,t,v))
    with pytest.raises(Held,match="distinct"):
        compare(s,p.axes,(record,),(training,),roles=roles,proposer=revise,validation=training)
    corrupt=replace(training,correspondence=replace(training.correspondence,target_pin=left[0]))
    with pytest.raises(Held,match="changed semantic"):
        compare(s,p.axes,(record,),(corrupt,),roles=roles)
    v.acquired[0]._resolver.record=replace(v.acquired[0]._resolver.record,currentness="REVOKED")
    with pytest.raises((Held,WorkloadAdmissionError)):
        compare(s,p.axes,(record,),(training,),roles=roles,proposer=revise,validation=holdout)
