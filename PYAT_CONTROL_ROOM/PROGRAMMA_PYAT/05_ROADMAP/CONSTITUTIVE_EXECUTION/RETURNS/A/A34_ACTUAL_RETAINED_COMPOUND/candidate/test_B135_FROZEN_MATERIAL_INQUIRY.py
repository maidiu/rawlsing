"""One actual retained scientific investigation feeds an independent formation challenge."""
import json
from dataclasses import replace
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from mastra.families import Held
from B125_SEMANTIC_ORIGINATION import read_cut
from B133_SEMANTIC_MODEL_PROPOSER import ModelProposer,ProposalHeld
from test_B128_SEMANTIC_BRIDGE import hypotheses
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C115_BECOMING_FORMATIONS import roots
from C117_COMPOUND_FORMATION_INQUIRY import originate,screen,MaterialObservation
from test_C99_INTERINSTITUTIONAL_REPRODUCTION import fixture
from C94_SITUATED_REPRODUCTION import prepare,receive,dependencies


def test_actual_reopened_science_and_independent_material_challenge(tmp_path):
    e=acquire(tmp_path,"OPPOSED",edition_suffix="-B135")
    s=study(e);s.learn("XWYZ");s.learn("XWPQ")
    offer=("Y","P");science_bank=[];material_bank=[];science_calls=[]
    def science_transport(q):
        x=json.loads(q["prompt"].split("\nPacket:\n",1)[1]);science_calls.append(q)
        if x["previous_rivals"]:
            packet=dict(rivals=[],reason="Retain and test the frozen scientific claims")
        else:
            g=next(v for v in x["configurations"] if v.get("kind")=="UNOBSERVED_BRIDGE"
                   and set(v["scope"])==set(offer))
            packet=hypotheses(g,{a:x["roles"][a]["states"] for a in offer})
        return dict(text=json.dumps(packet),model="generated-test-transport",usage=None)
    p=ModelProposer(science_transport,model="fixture",provider="test",series="B135-science",
        authorize=lambda d:"generated-only-test-decision",receipt_sink=science_bank.append,max_calls=2)
    out=s.pursue_semantic_science(p,rounds=2,authorized_offers=(offer,),
        issuer=lambda q:issue_followup(e,targets=q)[0],jobs=1,scan_budget=48,
        bridge_budget=64,higher_budget=0,max_signals=32,timeout_ms=10000)
    history=out["history"];assert len(history)==2 and len(science_calls)==2 and s.calls==1
    assert [r["status"] for r in history[-1]["assessment"]["rivals"]]==[
        "PREDICTION_CONTRADICTED","PREDICTION_SURVIVES"]
    assert history[-1]["model_receipt"]==science_bank[-1]
    e["path"].unlink()
    cut=read_cut(s)
    q,ad=fixture();pr=prepare(q,admitted=ad);ad=(*ad,*dependencies(pr))
    i=receive(pr,admitted=ad,withdrawals=((),),warrant="modeled course");ad=(*ad,i)
    parent,field=roots(i,admitted=ad)[0];ad=(*ad,parent)
    actor=next(iter(field.rules.values())).parties[0]
    material_calls=[]
    def material_transport(q):
        material_calls.append(q)
        x=json.loads(q["prompt"].split("\nPacket:\n",1)[1])
        assert x["empirical"]["frozen_rivals"]==history[-1]["active"]
        assert x["empirical"]["history_record"]==history[-1]["id"]
        assert x["empirical"]["current_challenge"]["grade"]=="OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY"
        assert "empirical" not in x["output_contract"]
        forms=[]
        for n,r in enumerate(x["empirical"]["frozen_rivals"]):
            edit=dict(account="Independent resource provision alternative "+r["name"],
                carry=[],retire=list(field.rules),
                additions=[dict(key="provide",offset=0,parties=[actor],veto=[],uses={},
                                yields={"new-stock":1-n},requires={},burdens={actor:1},excludes=[])],
                new_resources=["new-stock"],
                claims={**{k:dict(bearer=b,alternatives=[]) for k,b,_ in parent.claims},
                        "provision":dict(bearer=actor,alternatives=[["provide"]])},
                trigger=dict(occurred=[],missing=[],stock_min={},lifetime_burden_min={},repetitions={},
                    needs_met=[],needs_unmet=[],relations_exercised=[]),
                relations=[dict(key="provision",kind="provision",bearers=[actor],controllers=[],
                                activities=["provide"],resources=["new-stock"])],
                lineage=[dict(before=[],after=["provision"],account="modeled emergence")])
            forms.append(dict(name=r["name"],edit=edit))
        return dict(text=json.dumps(dict(formations=forms)),model="generated-test-transport",usage=None)
    def model(auth,bank,series):
        return ModelProposer(material_transport,model="fixture",provider="test",series=series,
            authorize=auth,receipt_sink=bank.append,max_calls=1)
    p2=model(lambda d:"material-test-decision",material_bank,"B135-material")
    j=originate(s,parent,field,p2,history=history)
    assert json.loads(j.model_receipt)==material_bank[-1]
    assert [rid for _,rid,_ in j.rivals]==[r["id"] for r in history[-1]["active"]]
    ps=tuple(replace(p,warrant="independently admitted modeled premise") for _,_,p in j.rivals)
    one=MaterialObservation(j.parent_id,"closing_stock","new-stock",1,1,"independent fixture one","same unit/time")
    zero=replace(one,lo=0,hi=0,source="independent fixture zero")
    admitted=(*ad,j,*ps,one,zero)
    first=screen(s,parent,field,j,ps,history=history,admitted=admitted,observations=(one,))
    second=screen(s,parent,field,j,ps,history=history,admitted=admitted,observations=(zero,))
    assert first["empirical"]==second["empirical"]
    assert [r["material"] for r in first["rivals"]]==["COMPATIBLE_WITNESS","MATERIAL_PREDICTION_CONTRADICTED"]
    assert all(r["joint"]=="COMPOUND_ACCOUNT_CONTRADICTED" for r in first["rivals"])
    assert second["rivals"][1]["material"]=="COMPATIBLE_WITNESS"
    assert second["rivals"][1]["joint"]=="COMPOUND_ACCOUNT_NOT_ESTABLISHED"
    assert first["scientific_history_record"]==history[-1]["id"]
    assert first["model_receipt"]==material_bank[-1] and first["actual_history"] is None
    with pytest.raises((Held,DiscoveryHold)):
        screen(s,parent,field,j,ps,admitted=admitted,observations=(one,))
    changed=json.loads(json.dumps(history));changed[-1]["active"][0]["account"]="changed"
    with pytest.raises((Held,DiscoveryHold)):
        screen(s,parent,field,j,ps,history=changed,admitted=admitted,observations=(one,))
    denied=model(lambda d:None,[],"B135-denied")
    with pytest.raises(ProposalHeld):
        originate(s,parent,field,denied,history=history)
    assert len(material_calls)==1
    decisions=iter(("granted","granted","changed"));refusal=[]
    revoked=model(lambda d:next(decisions),refusal,"B135-revoked")
    with pytest.raises(ProposalHeld):
        originate(s,parent,field,revoked,history=history)
    assert len(material_calls)==2 and refusal[-1]["reason"]=="AUTHORIZATION_CHANGED"
    assert read_cut(s)==cut and s.calls==1
