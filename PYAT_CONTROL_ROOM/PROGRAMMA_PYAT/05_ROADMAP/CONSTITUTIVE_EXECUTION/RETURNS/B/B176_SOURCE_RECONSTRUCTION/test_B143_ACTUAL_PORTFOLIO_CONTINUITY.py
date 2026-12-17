"""B143: real retained Study, displaced research survives new active family."""
import json
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from B126_SEMANTIC_CONTINUATION import step
from B132_RESEARCH_PORTFOLIO import family,index
from test_B128_SEMANTIC_BRIDGE import hypotheses
from test_B126_SEMANTIC_CONTINUATION import packet


@pytest.mark.parametrize('direct',[True,False])
def test_displaced_family_keeps_actual_authorized_request(tmp_path,direct):
    e=acquire(tmp_path,"OPPOSED",edition_suffix="-B143")
    s=study(e);s.learn("XWYZ");s.learn("XWPQ")
    offer=("Y","P")
    def first(raw):
        x=json.loads(raw)
        g=next(v for v in x["configurations"] if v.get("kind")=="UNOBSERVED_BRIDGE"
               and set(v["scope"])==set(offer))
        return json.dumps(hypotheses(g,{a:x["roles"][a]["states"] for a in offer}))
    opts=dict(scan_budget=64,bridge_budget=64,higher_budget=0,max_signals=32,timeout_ms=10000)
    a=step(s,first,**opts);old=family(a["active"])
    assert a["assessment"]["request"] is None
    def second(raw):
        x=json.loads(raw)
        g=next(v for v in x["configurations"] if v.get("panel") and v["scope"])
        axis=g["scope"][0]
        return json.dumps(packet(g,axis,x["roles"][axis]["states"]))
    def none(raw):
        return json.dumps(dict(rivals=[],reason="Continue existing scientific questions"))
    opts["authorized_offers"]=(offer,)
    if direct:
        calls=[]
        def revise(raw):
            calls.append(True)
            return second(raw) if len(calls)==1 else none(raw)
        prior=(a,);proposer=revise
    else:
        b=step(s,second,history=(a,),**opts)
        assert b["inquiry_selection"]==dict(kind="RETROSPECTIVE",family=old,request=list(offer))
        assert s.calls==0
        prior=(a,b);proposer=none
    result=s.pursue_semantic_science(proposer,rounds=2,history=prior,
        issuer=lambda q:issue_followup(e,targets=q)[0],jobs=1,**opts)
    c,d=result["history"][-2:]
    assert family(c["active"])!=old and c["assessment"]["request"] is None
    assert c["inquiry_selection"]==dict(kind="RETROSPECTIVE" if direct else "REOPENED",
                                        family=old,request=list(offer))
    assert result["actions"][0]["investigation"]==old and s.calls==1
    assert result["remaining_jobs"]==0
    row=index(result["history"])[old]
    assert row["last"]["id"]==d["id"]
    assert row["assessment"]["grade"]=="OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY"
    assert [r["status"] for r in row["assessment"]["rivals"]]==[
        "PREDICTION_CONTRADICTED","PREDICTION_SURVIVES"]
    e["path"].unlink()
    assert s._scientific_panel(offer)[1]
