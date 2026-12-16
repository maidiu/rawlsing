"""B132 actual retained inquiry across distinct successive research questions."""
import json
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from B126_SEMANTIC_CONTINUATION import step
from B132_RESEARCH_PORTFOLIO import family,index
from test_B128_SEMANTIC_BRIDGE import hypotheses
from test_B126_SEMANTIC_CONTINUATION import packet


def test_archive_reopens_after_new_authorized_scope_and_retests_after_acquisition(tmp_path):
    e=acquire(tmp_path,"OPPOSED",edition_suffix="-B132")
    s=study(e);s.learn("XWYZ");s.learn("XWPQ")
    offer=("Y","P")
    def first(raw):
        x=json.loads(raw)
        g=next(v for v in x["configurations"] if v.get("kind")=="UNOBSERVED_BRIDGE"
               and set(v["scope"])==set(offer))
        return json.dumps(hypotheses(g,{a:x["roles"][a]["states"] for a in offer}))
    opts=dict(scan_budget=64,bridge_budget=64,higher_budget=0,max_signals=32,timeout_ms=10000)
    a=step(s,first,**opts)
    old_family=family(a["active"])
    assert all(r["status"]=="UNRESOLVED_COMPATIBLE_LAWS" for r in a["assessment"]["rivals"])
    def second(raw):
        x=json.loads(raw)
        g=next(v for v in x["configurations"] if v.get("panel") and v["scope"])
        axis=g["scope"][0]
        return json.dumps(packet(g,axis,x["roles"][axis]["states"]))
    b=step(s,second,history=(a,),**opts)
    assert family(b["active"])!=old_family and b["assessment"]["request"] is None
    assert b["retrospective"]["rivals"]==a["assessment"]["rivals"]
    # Reopen older family even though the currently active question is different.
    seen=[]
    def none(raw):
        x=json.loads(raw);seen.append(x)
        return json.dumps(dict(rivals=[],reason="Continue prior investigations"))
    result=s.pursue_semantic_science(none,rounds=2,history=(a,b),
        authorized_offers=(offer,),issuer=lambda q:issue_followup(e,targets=q)[0],
        jobs=1,**opts)
    c,d=result["history"][-2:]
    assert c["inquiry_selection"]==dict(kind="REOPENED",family=old_family,request=list(offer))
    assert result["actions"][0]["investigation"]==old_family and s.calls==1
    assert c["reopened_investigations"][0]["origin_record_id"]==a["id"]
    reread=next(r for r in d["reopened_investigations"] if r["family"]==old_family)
    assert reread["assessment"]["grade"]=="OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY"
    assert [r["status"] for r in reread["assessment"]["rivals"]]==[
        "PREDICTION_CONTRADICTED","PREDICTION_SURVIVES"]
    assert index(result["history"])[old_family]["last"]["id"]==d["id"]
    assert all(family(r["active"])!=old_family for r in (b,c,d))
    assert seen and seen[0]["historical_research"]
    e["path"].unlink()
