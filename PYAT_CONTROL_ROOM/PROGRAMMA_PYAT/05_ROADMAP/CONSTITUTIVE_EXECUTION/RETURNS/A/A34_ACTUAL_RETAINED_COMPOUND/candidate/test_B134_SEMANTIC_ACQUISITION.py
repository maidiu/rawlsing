"""Actual generated retained Study acquisition failure does not restore call rights."""
import json
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.test_cycle import study
from B125_SEMANTIC_ORIGINATION import read_cut
from B126_SEMANTIC_CONTINUATION import pursue
from test_B128_SEMANTIC_BRIDGE import hypotheses


@pytest.mark.parametrize("kind",["returned_refused","unreturned"])
def test_acquisition_failure_conserves_budget_and_prior_evidence(tmp_path,kind):
    e=acquire(tmp_path,"OPPOSED",edition_suffix="-B134-"+kind)
    s=study(e);s.learn("XWYZ");s.learn("XWPQ")
    before=read_cut(s);offer=("Y","P");calls=[];bank=[]
    def proposer(raw):
        x=json.loads(raw)
        g=next(v for v in x["configurations"] if v.get("kind")=="UNOBSERVED_BRIDGE"
               and set(v["scope"])==set(offer))
        return json.dumps(hypotheses(g,{a:x["roles"][a]["states"] for a in offer}))
    def issuer(q):
        calls.append(q)
        if kind=="unreturned":raise TimeoutError("controlled unknown external effect")
        product=issue_followup(e,targets=q)[0]
        s.meanings.clear()
        return product
    out=pursue(s,proposer,rounds=2,authorized_offers=(offer,),issuer=issuer,jobs=1,
               checkpoint=lambda raw:bank.append(json.loads(raw)),
               scan_budget=48,bridge_budget=64,higher_budget=0,max_signals=32,timeout_ms=10000)
    assert calls==[offer] and len(out["history"])==len(bank)==1
    assert out["remaining_jobs"]==0 and offer not in s.panels
    assert read_cut(s)==before
    action=out["actions"][0]
    assert action["parent"]==bank[0]["id"] and action["scope"]==list(offer)
    if kind=="returned_refused":
        assert action["state"]=="HELD" and action["new_issuances"]==s.calls==1
        assert out["stop"]=="ACQUISITION_HELD"
    else:
        assert action["state"]=="UNSETTLED_EXTERNAL_EFFECT" and action["reserved_unsettled"]==1
        assert action["new_issuances"]==s.calls==0 and out["stop"]=="ACQUISITION_UNSETTLED"
    e["path"].unlink()
