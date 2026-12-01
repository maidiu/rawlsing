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
