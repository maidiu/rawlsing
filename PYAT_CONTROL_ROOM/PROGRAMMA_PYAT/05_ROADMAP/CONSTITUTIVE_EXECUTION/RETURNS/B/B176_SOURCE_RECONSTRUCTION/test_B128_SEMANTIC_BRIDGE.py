"""Actual retained products: cross-domain origination, inquiry, revision."""
from dataclasses import replace
import json
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.test_cycle import study
from mastra.families import Held
from B125_SEMANTIC_ORIGINATION import originate, read_cut
from B126_SEMANTIC_CONTINUATION import pursue, step
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError


def hypotheses(signal, states, revised=False):
    a,b=states["Y"],states["P"]
    same=[[a[0],b[0]],[a[1],b[1]]]
    different=[[a[0],b[1]],[a[1],b[0]]]
    def rival(name, account, cells, lo, hi):
        return dict(name=name, account=account, grounds=[signal["id"]],
            unmeasured=["institutional mechanism not observed by this survey"],
            claims=[dict(event=dict(axes=["Y","P"],cells=cells),
                 given=dict(axes=[],cells=[[]]),lo=lo,hi=hi,min_n=1)])
    if revised:
        # Operational revision, not a mere change in rhetorical account.
        return dict(reason="Measured discordance defeats universal convergence",
             rivals=[rival("discordance","Domain-specific differentiation",different,"1","1"),
                     rival("partial convergence","A mixed repertoire",same,"1/4","3/4")])
    return dict(reason="Do apparently independent normative domains cohere?",
        rivals=[rival("convergence","A shared normative orientation",same,"1","1"),
                rival("differentiation","Opposing domain orientations",different,"1","1")])


@pytest.mark.parametrize("retained_first",[True,False])
def test_actual_discriminating_bridge_and_revised_account(tmp_path,retained_first):
    e=acquire(tmp_path,"OPPOSED",edition_suffix="-B128")
    s=study(e);s.learn("XWYZ");s.learn("XWPQ")
    offer=("Y","P")
    if retained_first:
        # Existing product available for read but not yet learned as a panel.
        s.acquired.append(issue_followup(e,targets=offer)[0])
        e["path"].unlink()
    prompts=[];bank=[]
    def proposer(raw):
        x=json.loads(raw);prompts.append(x)
        # First round, actual missing joint signal; after observation use the
        # first actual retained profile containing Y and P as fresh ground.
        if len(prompts)==1:
            sig=next(v for v in x["configurations"] if
                v.get("kind")=="UNOBSERVED_BRIDGE" and set(v["scope"])==set(offer))
        else:
            sig=next(v for v in x["configurations"] if set(offer)<=set(v["scope"]))
        states={k:x["roles"][k]["states"] for k in offer}
        return json.dumps(hypotheses(sig,states,len(prompts)>1))
    def issuer(axes):
        assert not retained_first and axes==offer
        return issue_followup(e,targets=axes)[0]
    result=pursue(s,proposer,rounds=2,authorized_offers=(offer,),
        issuer=None if retained_first else issuer,jobs=0 if retained_first else 1,
        checkpoint=lambda raw:bank.append(json.loads(raw)),
        scan_budget=48,bridge_budget=64,max_signals=32,timeout_ms=10000)
    assert len(result["history"])==2 and len(bank)==2
    first,second=result["history"]
    a=first["assessment"]
    assert a["grade"]=="COMPATIBLE_FINITE_LAW_NOT_OBSERVATION"
    assert a["request"]==list(offer)
    assert all(r["status"]=="UNRESOLVED_COMPATIBLE_LAWS" for r in a["rivals"])
    assert all("denominator" not in c for r in a["rivals"] for c in r["claims"])
    assert result["actions"]==[dict(parent=first["id"],scope=list(offer),
        state="RECEIVED",new_issuances=0 if retained_first else 1)]
    assert second["parent"]==first["id"] and second["operational_revision"]
    assert second["retrospective"]["grade"]=="OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY"
    assert [r["status"] for r in second["retrospective"]["rivals"]]==[
        "PREDICTION_CONTRADICTED","PREDICTION_SURVIVES"]
    assert [r["status"] for r in second["assessment"]["rivals"]]==[
        "PREDICTION_SURVIVES","PREDICTION_CONTRADICTED"]
    assert second["assessment"]["observed_n"]==16
    assert s.calls==(0 if retained_first else 1)
    if not retained_first:e["path"].unlink()
    assert s._scientific_panel(offer)[1]
    # A checkpoint with removed historical learned panel must not replay.
    saved=s.panels.pop(tuple("XWYZ"))
    with pytest.raises(Held,match="historical (retained|study meaning or basis)"):
        step(s,proposer,history=result["history"],scan_budget=4)
    s.panels[saved.axes]=saved
    product=s.acquired[-1]
    product._resolver.record=replace(product._resolver.record,currentness="REVOKED")
    with pytest.raises((Held,WorkloadAdmissionError)):
        step(s,proposer,history=result["history"],scan_budget=4)


def test_scan_progress_and_bridge_nomination(tmp_path):
    e=acquire(tmp_path,"ALIGNED",edition_suffix="-B128-cursor")
    s=study(e);s.learn("XWYZ");s.learn("XWPQ")
    a=originate(s,budget=5,bridge_budget=64)
    b=originate(s,budget=5,bridge_budget=64,cursors=a["cursors"])
    assert a["attempted"]==b["attempted"]==5
    assert b["remaining"]==a["remaining"]-5
    assert not set(v["id"] for v in a["signals"])&set(v["id"] for v in b["signals"])
    assert any(v.get("kind")=="UNOBSERVED_BRIDGE" and set(v["scope"])=={"Y","P"}
               for v in a["signals"])
    assert not any(v.get("kind")=="UNOBSERVED_BRIDGE" for v in b["signals"])
    assert s.calls==0
