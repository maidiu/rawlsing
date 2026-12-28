"""Sourcefree GOLDDUST operator boundary tests; never issue a native grant."""
import copy
import hashlib
import json
from pathlib import Path

import pytest

from tools.golddust import Hold, fleet_status, validated_invocations


def test_fleet_status_uses_existing_index_and_selection_not_a_new_catalogue():
    index = {"status": "INDEX_PINS_RESOLVED",
             "rows": [{"source_id": f"SRC{i:02d}"} for i in range(1, 36)]}
    state = {"operational_selection": {"SRC04:construct": {"historical": True},
                                      "SRC35:prepare": {"candidate": True}},
             "source_specific": {"SRC35": {"holds_by_mode": {"prepare": ["OWNER_CHECK"]}}}}
    out = fleet_status(index, state, g4_head="a"*40, resolver_head="b"*40, runtime_head="c"*40)
    assert out["indexed_waves"] == 35 and out["prepare_selections_present"] == 1
    assert out["waves"][3]["status"] == "NOT_SELECTED_AT_G4_CUT"
    assert out["waves"][-1]["status"] == "REQUIRES_LIVE_OWNER_CHECK"
    assert out["waves"][-1]["holds_at_cut"] == ["OWNER_CHECK"]
    assert "NOT_LIVE_AUTHORIZATION" in out["scope"]
    with pytest.raises(Hold, match="ALL35"):
        fleet_status(index | {"rows": index["rows"][:-1]}, state,
                     g4_head="a"*40, resolver_head="b"*40, runtime_head="c"*40)


def fixture(tmp_path):
    profile = tmp_path / "profile.json"
    profile.write_text(json.dumps({"source_id": "SRC35"}))
    pin = hashlib.sha256(profile.read_bytes()).hexdigest()
    head = "a"*40
    argv = ["python", "-m", "tools.pyat_src04_original_preparation", "prepare",
            "--expected-head", head, "--profile-file", str(profile), "--profile-sha256", pin,
            "--partition-plan", str(tmp_path/"plan.json"), "--partition-plan-sha256", "b"*64,
            "--construction-provider", str(tmp_path/"provider.py"), "--construction-provider-sha256", "c"*64,
            "--require-whole-wave"]
    plan = {"source_id": "SRC35", "holds": [], "invocation_ready": True,
            "invocation_available": True, "selection_class": "PROVISIONAL_OWNER_DISPATCH",
            "native_authority": "INCUMBENT_OWNER_GATE_REQUIRED",
            "operational_selection": {"owner_receipt": {"fixture": True},
                "closure": {"implementation_sha": head, "entrypoint": "tools/pyat_src04_original_preparation.py",
                            "source_class": "ORIGINAL_SOURCE", "operation": "source-to-C11"}},
            "invocation_plan": [{"phase": "prepare", "cwd": str(tmp_path), "argv": argv}]}
    return head, plan


def test_exact_owner_selected_command_is_conserved(tmp_path):
    head, plan = fixture(tmp_path)
    result = validated_invocations(plan, tmp_path, head)
    assert result == [("prepare", plan["invocation_plan"][0]["argv"])]


@pytest.mark.parametrize("mutation,reason", [
    ("held", "DISPATCH_NOT_READY"), ("legacy", "WHOLE_WAVE_PLAN_REQUIRED"),
    ("other_runtime", "RUNTIME_SELECTION_REQUIRED"), ("other_source", "SOURCE_MISMATCH"),
    ("shell", "INVOCATION_NOT_BOUND_TO_RUNTIME"), ("no_owner", "OWNER_DISPATCH_REQUIRED"),
])
def test_refusals(tmp_path, mutation, reason):
    head, plan = fixture(tmp_path)
    if mutation == "held":
        plan["holds"] = ["UNRECEIVED"]
    elif mutation == "legacy":
        plan["invocation_plan"][0]["argv"].remove("--require-whole-wave")
    elif mutation == "other_runtime":
        plan["operational_selection"]["closure"]["implementation_sha"] = "d"*40
    elif mutation == "other_source":
        plan["source_id"] = "SRC04"
    elif mutation == "shell":
        plan["invocation_plan"][0]["argv"][0] = "sh"
    elif mutation == "no_owner":
        plan["native_authority"] = "NONE"
    with pytest.raises(Hold, match=reason):
        validated_invocations(plan, tmp_path, head)


def test_phased_dispatch_requires_independent_successor_and_conserves_selection(tmp_path, monkeypatch):
    from tools import golddust as g
    head, base = fixture(tmp_path)
    provider = tmp_path/"provider.py"
    provider.write_text("# test only\n")
    provider_sha = hashlib.sha256(provider.read_bytes()).hexdigest()
    profile = tmp_path/"profile.json"
    identity = {"source_id": "SRC35", "qualified_config_file_sha256": "b"*64,
                "qualified_config_canonical_sha256": "c"*64, "partition_variable": "country",
                "carrier_directory": str(tmp_path/"carriers")}
    profile.write_text(json.dumps(identity | {"schema": "GOLDDUST_BOUND_SOURCE_INPUTS@1",
                       "receipt_index_path": str(tmp_path/"index.json"), "receipt_index_sha256": "d"*64}))
    psha = hashlib.sha256(profile.read_bytes()).hexdigest()
    closure = base["operational_selection"]["closure"]
    closure.update(execution_protocol=g.PHASED_PROTOCOL, phases=["prepare","reopen"],
                   phase_providers={phase: {"path":str(provider),"sha256":provider_sha}
                                    for phase in ["prepare","reopen"]}, bound_identity=identity)
    pin_bytes=b"fixture-pin"
    receipt_bytes=b"fixture-receipt"
    def plan(phase, suffix=""):
        p = copy.deepcopy(base)
        partition=tmp_path/(phase+suffix+".json")
        partition.write_text(json.dumps({"schema":"GOLDDUST_BOUND_PARTITION_PLAN@1",
            "profile_sha256":psha,"phase":phase,"partitions":[{"partition_key":"key",
            "private_output":str(tmp_path/("output"+suffix)), "pin_file":str(tmp_path/"pin.json"),
            "pin_sha256":None if phase=="prepare" else hashlib.sha256(pin_bytes).hexdigest(),
            "save_receipt_sha256":None if phase=="prepare" else hashlib.sha256(receipt_bytes).hexdigest()}]}))
        p["invocation_plan"]=[{"phase":phase,"cwd":str(tmp_path),
            "argv":["python","-m",g.RUNNER,phase,"--expected-head",head,
                    "--profile-file",str(profile),"--profile-sha256",psha,
                    "--construction-provider",str(provider),"--construction-provider-sha256",provider_sha,
                    "--partition-plan",str(partition),"--partition-plan-sha256",
                    hashlib.sha256(partition.read_bytes()).hexdigest(),"--require-whole-wave"]}]
        return p
    monkeypatch.setattr(g,"git",lambda root,*args: (head+"\n").encode() if args[0]=="rev-parse" else b"")
    calls=[]
    def run(argv,*_):
        calls.append(argv[3])
        if argv[3]=="prepare":
            (tmp_path/"pin.json").write_bytes(pin_bytes)
            (tmp_path/"output").mkdir(exist_ok=True)
            (tmp_path/"output"/"prepare.receipt.json").write_bytes(receipt_bytes)
        return {"worker_exit":0,"stop_reason":None}
    monkeypatch.setattr(g,"run_native_phase",run)
    a,b=plan("prepare"),plan("reopen")
    out,code=g.dispatch(a,tmp_path,resolve_next=lambda:b)
    assert code==0 and out["completed_phases"]==["prepare","reopen"] and calls==["prepare","reopen"], out
    bad=copy.deepcopy(b)
    bad_argv=bad["invocation_plan"][0]["argv"]
    bad_path=tmp_path/"bad-pins.json"
    bad_doc=json.loads(Path(bad_argv[bad_argv.index("--partition-plan")+1]).read_text())
    bad_doc["partitions"][0]["pin_sha256"]="0"*64
    bad_path.write_text(json.dumps(bad_doc))
    bad_argv[bad_argv.index("--partition-plan")+1]=str(bad_path)
    bad_argv[bad_argv.index("--partition-plan-sha256")+1]=hashlib.sha256(bad_path.read_bytes()).hexdigest()
    for successor,reason in [
        (bad,"RECEIPT_DRIFT"),
        ({"holds":["INDEPENDENT_PIN_NOT_ISSUED"]},"INDEPENDENT_PIN_NOT_ISSUED"),
        (a,"EXPECTED_SINGLE_NEXT_PHASE"),
        (plan("reopen","-other"),"CUSTODY_DRIFT"),
        (b|{"source_id":"SRC04"},"OWNER_SELECTION_DRIFT")]:
        calls.clear()
        out,code=g.dispatch(a,tmp_path,resolve_next=lambda:successor)
        assert code==2 and out["completed_phases"]==["prepare"] and calls==["prepare"]
        assert reason in out["holds"][0]
    # A fresh invocation after delayed custody starts at the independently
    # selected reopen. Do not replay prepare or credit it to this invocation.
    calls.clear()
    out,code=g.dispatch(b,tmp_path,resolve_next=lambda:pytest.fail("terminal reopen"))
    assert code==0 and calls==["reopen"]
    assert out["completed_phases"]==["reopen"]
    assert out["prior_phases_not_executed_here"]==["prepare"]
    legacy=copy.deepcopy(a)
    legacy["operational_selection"]["closure"].pop("execution_protocol")
    calls.clear()
    with pytest.raises(Hold,match="PHASED_PROTOCOL_REQUIRED"):
        g.dispatch(legacy,tmp_path)
    assert calls==[]
    calls.clear()
    monkeypatch.setattr(g,"run_native_phase",lambda *a,**k:{"worker_exit":17,"stop_reason":None})
    out,code=g.dispatch(a,tmp_path,resolve_next=lambda:pytest.fail("refused producer must stop"))
    assert code==2 and out["completed_phases"]==[] and "NATIVE_PHASE_REFUSED:17" in out["holds"][0]

def test_status_cannot_advertise_retired_static_dispatch_as_ready(tmp_path, monkeypatch, capsys):
    from tools import golddust as g
    _, plan = fixture(tmp_path)
    monkeypatch.setattr(g,"resolve",lambda *a,**k:plan)
    code=g.main(["SRC35","--status","--g4-root",str(tmp_path)])
    out=json.loads(capsys.readouterr().out)
    assert code==2 and not out["invocation_ready"]
    assert "GOLDDUST_PHASED_PROTOCOL_REQUIRED" in out["holds"]


def test_native_resource_supervisor_actual_process_and_prelaunch_hold(tmp_path):
    import sys
    from tools.pyat_country_campaign_court import supervise_native_phase
    output=tmp_path/"result"
    argv=[sys.executable,"-c",f"from pathlib import Path; import time; Path({str(output)!r}).write_bytes(b'x'*8192); time.sleep(.3)"]
    good=supervise_native_phase(argv,cwd=tmp_path,write_roots=[output],
                                interval=.05,disk_reserve=0)
    assert good["worker_exit"]==0 and good["stop_reason"] is None
    assert good["samples"]>=1 and good["sampled_peak_worker_tree_rss_bytes"]>0
    assert good["final_selected_workspace"]["workspace_logical_bytes"]==8192
    output.unlink()
    held=supervise_native_phase(argv,cwd=tmp_path,write_roots=[output],
                                interval=.05,disk_reserve=10**18)
    assert held["worker_exit"] is None and held["stop_reason"]=="SAFE_DISK_RESERVE_8GIB"
    assert not output.exists()
    # Actual child stopped by a sampled RSS limit; test-only threshold.
    held=supervise_native_phase([sys.executable,"-c","import time; time.sleep(30)"],
                                cwd=tmp_path,write_roots=[output],interval=.05,
                                disk_reserve=0,rss_limit=1)
    assert held["stop_reason"]=="PROCESS_TREE_RSS_6GIB"
    assert held["worker_exit"]!=0 and held["sampled_peak_worker_tree_rss_bytes"]>1


def test_owner_bound_phase_uses_independent_pins_and_keeps_destinations(tmp_path, monkeypatch):
    import argparse
    import types
    from tools import pyat_src04_original_preparation as r
    key='{"bits":"3ff0000000000000","t":"float64_finite"}'
    out=tmp_path/"out"
    pin=tmp_path/"pins"/"pin.json"
    out.mkdir()
    pin.parent.mkdir()
    cfg=types.SimpleNamespace(source_id="SRC04",active_source_sha256="a"*64,active_row_count=1,
                              document={**{k:[] for k in ("physical_slots","response_slots","coordinate_slots","weight_slots","questions")},
                                        "evidence":{"pinned_inputs":[]}})
    receipt=types.SimpleNamespace(country_key=key,source_sha256="a"*64,source_rows=1,
                                   country_rows=1,country_variable="country",metadata_digest="b"*64)
    identity={"source_id":"SRC04","qualified_config_file_sha256":"c"*64,
              "qualified_config_canonical_sha256":"d"*64,"partition_variable":"country",
              "carrier_directory":str(tmp_path/"carriers")}
    profile=identity|{"qualified_config_path":str(tmp_path/"config.json"),
                       "receipt_index_path":str(tmp_path/"index.json"),
                       "receipt_index_sha256":"e"*64,"schema":"GOLDDUST_BOUND_SOURCE_INPUTS@1"}
    profile_path=tmp_path/"profile.json"
    profile_path.write_text(json.dumps(profile,sort_keys=True))
    profile_pin=r.digest(profile_path)
    original={"schema":"GOLDDUST_BOUND_PARTITION_PLAN@1","profile_sha256":profile_pin,"phase":"prepare",
              "partitions":[{"partition_key":key,"private_output":str(out),"pin_file":str(pin),
                             "pin_sha256":None,"save_receipt_sha256":None}]}
    initial=tmp_path/"initial.json"
    initial.write_text(json.dumps(original,sort_keys=True))
    monkeypatch.setattr(r,"load_bound_profile",lambda *a:(profile,cfg,[(tmp_path/"carrier.sqlite",receipt)]))
    selection={"closure":{"execution_protocol":"GOLDDUST_PHASED_OWNER_DISPATCH@1",
                          "bound_identity":identity,"phases":["prepare","reopen"]}}
    independent={}
    calls=[]
    def materialize(kind,doc):
        b=json.dumps(doc,sort_keys=True).encode()
        p=tmp_path/(kind+"-"+hashlib.sha256(b).hexdigest()+".json")
        if not p.exists():p.write_bytes(b)
        calls.append(kind)
        return p,r.digest(p)
    def resolve():
        return r.resolve_owner_bound_phase(selection=selection,current_owner=lambda:True,
                held_sha256=independent.get,materialize_derived=materialize,
                profile_path=profile_path,profile_sha256=profile_pin,
                prepare_plan_path=initial,prepare_plan_sha256=r.digest(initial))
    assert resolve()["phase"]=="prepare"
    (out/f"SRC04-country-{hashlib.sha256(key.encode()).hexdigest()}.headers.gz").write_bytes(b"header")
    pin.write_text("{}")
    save=out/"prepare.receipt.json"
    save.write_text("{}")
    with pytest.raises(RuntimeError,match="UNRECEIPTED_PREPARATION"):
        resolve()
    independent[pin]=r.digest(pin)
    with pytest.raises(RuntimeError,match="INCOMPLETE_INDEPENDENT"):
        resolve()
    independent[save]=r.digest(save)
    result=resolve()
    assert result["phase"]=="reopen"
    entry=json.loads(Path(result["inputs"]["partition_plan"]).read_text())["partitions"][0]
    assert (entry["private_output"],entry["pin_file"])==(str(out),str(pin))
    assert (entry["pin_sha256"],entry["save_receipt_sha256"])==(independent[pin],independent[save])
    save.write_text("changed")
    with pytest.raises(RuntimeError,match="INDEPENDENT_CUSTODY_FILE_PIN_MISMATCH"):
        resolve()
