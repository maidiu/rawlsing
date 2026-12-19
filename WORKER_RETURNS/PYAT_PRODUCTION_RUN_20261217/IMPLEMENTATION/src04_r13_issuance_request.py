#!/usr/bin/env python3
"""Construct the SRC04 R13 country-8 FORGE issuance request (not a decision).

Reuses the R5 issuance_request function (eac0b1a1) with the R13 bound-profile
projection/preparation. The historical FA tranche is explicitly reference-only
and invalid for current FORGE input; recipes below are request-level proposed
operations awaiting current FIELD-AUTHORITY/HARMONIZER qualification.
"""
from __future__ import annotations

import argparse
import os
import hashlib
import importlib.util
import json
import pathlib
import sys
import time

def _required_path(env_name):
    raw = os.environ.get(env_name)
    if not raw:
        raise SystemExit(env_name + "_REQUIRED")
    return pathlib.Path(raw)


W = _required_path("PYAT_R13_WORKTREE")
P = _required_path("PYAT_R13_PROJECT_ROOT")
R = _required_path("PYAT_PRODUCTION_RUN_ROOT")
sys.path.insert(0, str(W))
from tools import pyat_src04_original_preparation as g  # noqa: E402


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


cip = _load("tools.pyat_country_issued_packet", R / "operator/pyat_country_issued_packet_r5.py")
ft = _load("tools.pyat_forge_tranche", R / "operator/pyat_forge_tranche_r5_compat.py")

from rawlsing_next.pre553_empirical_objects import canonical_json, exact_ref, semantic_hash  # noqa: E402
from rawlsing_next.pre553_issued_workload import material  # noqa: E402
from rawlsing_next._pre553_country_preparation import CountryPreparationPin, _abi  # noqa: E402
from rawlsing_next.pre553_durable_empirical_closure import ReleaseIdentity  # noqa: E402


def held_preparation_identity(old, pin, *, country, receipt, pin_sha):
    """Exact R5 held_preparation_identity check (eac0b1a1), reused unchanged."""
    g.require(type(old) is dict and old.get("phase") == "I02_PREPARE_EXECUTED__NO_INVESTIGATION"
              and old.get("investigation_executed") is False
              and old.get("country") == country
              and old.get("physical_sha256") == receipt.sha256
              and old.get("physical_bytes") == receipt.bytes
              and old.get("preparation_sha256") == pin.artifact_sha256
              and old.get("preparation_bytes") == pin.artifact_bytes
              and old.get("pin_sha256") == pin_sha
              and pin.owner_abi == _abi(), "HELD_PREPARATION_RECEIPT_OR_ABI_MISMATCH")
    identity = ReleaseIdentity.from_dict(old["release_identity"])
    g.require(identity.as_dict() == old["release_identity"]
              and identity.source_artifact_ref is not None
              and identity.source_artifact_ref.content_hash == receipt.source_sha256
              and pin.release_identity == canonical_json({
                  "release": identity.release_ref.as_dict(),
                  "replay": identity.replay_ref.as_dict(),
                  "source": identity.source_artifact_ref.as_dict(),
                  "source_manifest": identity.source_release_manifest_hash,
                  "semantic_release": identity.semantic_release_hash}),
              "HELD_PREPARATION_RELEASE_OR_REPLAY_MISMATCH")
    return identity

def explicit_or_env_path(value, env_name):
    if value is not None:
        return pathlib.Path(value)
    return _required_path(env_name)


PROFILE = P / "inputs/SRC04.bound-profile.candidate.json"
PROFILE_SHA = "49f153aab25362444b78a2ddaa97664f88819e9b4f1185ed4d0b66b08d368bd4"
PLAN = P / "owner-derived-plans/reopen-1e7aed3a9891a68145b52250b8e465540b4632efa99b675a14e0098aede6ad02.json"
PLAN_SHA = "1e7aed3a9891a68145b52250b8e465540b4632efa99b675a14e0098aede6ad02"
PROVIDER = P / "provider/SRC04_owner_provider.py"
PROVIDER_SHA = "5090e37e9a1715cb9d1316e9152d57565a96d438118d7a54ebde83bfacacd50f"
COUNTRY_KEY = '{"bits":"4020000000000000","t":"float64_finite"}'
COUNTRY_CODE = 8
PURPOSE = "SRC04_R13_ORIGINAL_FORGE_EMPIRICAL_INVESTIGATION"

RECIPES = {
    "SRC04_C8_RAW_Q103": {
        "id": "SRC04_C8_RAW_Q103",
        "axes": ["q103"],
        "operation": "unary_observed_distribution",
        "scope": "RAW_UNWEIGHTED_RECORDED_OUTCOME_DISTRIBUTION",
        "request_status": "PROPOSED_REQUEST_ONLY__CURRENT_FIELD_AUTHORITY_QUALIFICATION_REQUIRED",
    },
    "SRC04_C8_RAW_Q101_Q103_JOINT_CONDITIONAL": {
        "id": "SRC04_C8_RAW_Q101_Q103_JOINT_CONDITIONAL",
        "axes": ["q101", "q103"],
        "operation": "exact_same_respondent_joint_and_bidirectional_conditional",
        "scope": "EXACT_SAME_RESPONDENT_JOINT_AND_BOTH_DIRECTIONS_RAW",
        "request_status": "PROPOSED_REQUEST_ONLY__CURRENT_FIELD_AUTHORITY_QUALIFICATION_REQUIRED",
    },
    "SRC04_C8_RAW_Q703_Q704_JOINT_CONDITIONAL": {
        "id": "SRC04_C8_RAW_Q703_Q704_JOINT_CONDITIONAL",
        "axes": ["q703", "q704"],
        "operation": "exact_same_respondent_joint_and_bidirectional_conditional",
        "scope": "EXACT_SAME_RESPONDENT_JOINT_AND_BOTH_DIRECTIONS_RAW",
        "request_status": "PROPOSED_REQUEST_ONLY__CURRENT_FIELD_AUTHORITY_QUALIFICATION_REQUIRED",
    },
    "SRC04_C8_RAW_Q2474_Q5071_Q5072_Q5073_JOINT": {
        "id": "SRC04_C8_RAW_Q2474_Q5071_Q5072_Q5073_JOINT",
        "axes": ["q2474", "q5071", "q5072", "q5073"],
        "operation": "exact_same_respondent_joint_and_bidirectional_conditional",
        "scope": "EXACT_SAME_RESPONDENT_JOINT_AND_DIRECTED_CONDITIONALS_RAW",
        "request_status": "PROPOSED_REQUEST_ONLY__CURRENT_FIELD_AUTHORITY_QUALIFICATION_REQUIRED",
    },
    "SRC04_C8_RAW_Q2133_Q2474_Q611_JOINT": {
        "id": "SRC04_C8_RAW_Q2133_Q2474_Q611_JOINT",
        "axes": ["q2133", "q2474", "q611"],
        "operation": "exact_same_respondent_joint_and_bidirectional_conditional",
        "scope": "EXACT_SAME_RESPONDENT_JOINT_AND_DIRECTED_CONDITIONALS_RAW",
        "request_status": "PROPOSED_REQUEST_ONLY__CURRENT_FIELD_AUTHORITY_QUALIFICATION_REQUIRED",
    },
    "SRC04_C8_BOUNDED_DISCOVERY_Q704_Q703_Q103_Q101_Q102": {
        "id": "SRC04_C8_BOUNDED_DISCOVERY_Q704_Q703_Q103_Q101_Q102",
        "axes": ["q704", "q703", "q103", "q101", "q102"],
        "operation": "bounded_recursive_discovery",
        "scope": "EXACT_BOUNDED_RECURSIVE_DISCOVERY_RAW_WITH_UNVISITED_AND_NEGATIVE",
        "request_status": "PROPOSED_REQUEST_ONLY__CURRENT_FIELD_AUTHORITY_DISCOVERY_GRAMMAR_REQUIRED",
    },
    "SRC04_C8_HELD_Q612_ATTRIBUTION": {
        "id": "SRC04_C8_HELD_Q612_ATTRIBUTION",
        "axes": ["q612"],
        "operation": "held_candidate",
        "scope": "HELD_NO_EXECUTABLE_RECIPE_UNTIL_SOURCE_SEMANTICS_QUALIFIED",
        "request_status": "HELD_REFERENCE_ONLY__CURRENT_SEMANTIC_QUALIFICATION_REQUIRED",
    },
}
for rid, recipe in RECIPES.items():
    recipe["recipe_sha256"] = hashlib.sha256(canonical_json(recipe).encode()).hexdigest()
PROPOSED_RECIPE_SET_SHA256 = hashlib.sha256(canonical_json(RECIPES).encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=pathlib.Path, default=None)
    args = ap.parse_args()
    args.output = explicit_or_env_path(args.output, "PYAT_Q103_FORGE_REQUEST_OUTPUT")
    assert g.digest(PROVIDER) == PROVIDER_SHA
    spec = importlib.util.spec_from_file_location("src04_owner_provider", PROVIDER)
    provider = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = provider
    spec.loader.exec_module(provider)
    profile, config, pairs = g.load_bound_profile(PROFILE, PROFILE_SHA)
    source_current, bind_retention = provider.bind_construction(profile=profile, profile_sha256=PROFILE_SHA, config=config)
    assert source_current() is True
    plan_args = argparse.Namespace(
        phase="reopen", profile_file=PROFILE, profile_sha256=PROFILE_SHA,
        partition_plan=PLAN, partition_plan_sha256=PLAN_SHA, partition_key=None,
        private_output=None, pin_file=None, pin_sha256=None, save_receipt_sha256=None,
    )
    entries = {e.partition_key: e for e in g.load_bound_partition_plan(plan_args)}
    assert set(entries) == {r.country_key for _, r in pairs}
    entry = entries[COUNTRY_KEY]
    carriers, cells = g.authenticate_carrier_roster(
        config, pairs, partition_variable=profile["partition_variable"],
        source_current=source_current, collect_native_keys=True,
    )
    keys = g._retained_native_keys(config, cells, source_current=source_current)
    del cells
    selected = carriers[COUNTRY_KEY]
    path, receipt, ordinals = selected
    entry.country = hashlib.sha256(entry.partition_key.encode("utf8")).hexdigest()
    t0 = time.monotonic()
    projection = g._project_retained_country_with_keys(config, selected, keys, source_current=source_current)
    projection_seconds = round(time.monotonic() - t0, 3)
    prep_path = entry.private_output / f"{config.source_id}-country-{entry.country}.headers.gz"
    old_prepare = g.checked_json(entry.private_output / "prepare.receipt.json", entry.save_receipt_sha256)
    old_reopen = g.checked_json(entry.private_output / "reopen.receipt.json", entry.reopen_receipt_sha256)
    pin = CountryPreparationPin(**g.checked_json(entry.pin_file, entry.pin_sha256))
    identity = held_preparation_identity(
        old_prepare, pin, country=entry.country, receipt=receipt, pin_sha=entry.pin_sha256,
    )
    retention_current = bind_retention(
        receipt=receipt, projection=projection,
        preparation_path=prep_path.resolve(), pin_path=entry.pin_file.resolve(),
    )
    assert retention_current() is True
    # Source read request host and original decision from the exact owner adapter.
    owner_inputs = json.loads((P / "provider/SRC04.owner-inputs.json").read_text())
    host = owner_inputs.get("verified_host_name", "mainMac.lan")
    # The owner adapter/request uses USER_LOCAL_MAC as the semantic host label.
    host_label = "USER_LOCAL_MAC"
    dossier = ft.issuance_request(
        RECIPES, projection, receipt, identity, country=COUNTRY_CODE,
        host=host_label, purpose=PURPOSE, recipe_ids=tuple(RECIPES),
    )
    dossier["tranche_sha256"] = PROPOSED_RECIPE_SET_SHA256
    dossier["tranche_sha256_semantics"] = (
        "sha256 of the proposed request-level recipe set; NOT the invalid historical FIELD-AUTHORITY tranche"
    )
    dossier.update({
        "dossier_schema": "PYAT_SRC04_R13_FORGE_ISSUANCE_REQUEST_DOSSIER@1",
        "dossier_not_a_decision": True,
        "source_id": "SRC04",
        "source_sha256": config.active_source_sha256,
        "source_rows_full_wave": config.active_row_count,
        "country_code": COUNTRY_CODE,
        "country_key": COUNTRY_KEY,
        "country_key_sha256": entry.country,
        "country_rows": receipt.country_rows,
        "country_partition": {
            "physical_carrier_path": str(path),
            "physical_sha256": receipt.sha256,
            "physical_bytes": receipt.bytes,
            "preparation_path": str(prep_path),
            "preparation_sha256": pin.artifact_sha256,
            "preparation_bytes": pin.artifact_bytes,
            "preparation_pin_path": str(entry.pin_file),
            "preparation_pin_sha256": entry.pin_sha256,
            "prepare_receipt_path": str(entry.private_output / "prepare.receipt.json"),
            "prepare_receipt_sha256": entry.save_receipt_sha256,
            "reopen_receipt_path": str(entry.private_output / "reopen.receipt.json"),
            "reopen_receipt_sha256": entry.reopen_receipt_sha256,
        },
        "release_identity": identity.as_dict(),
        "replay_identity": identity.replay_ref.as_dict(),
        "projection_identity": projection.cache_identity,
        "projection_response_slots": len(projection.response_slots),
        "projection_coordinate_slots": len(projection.coordinate_slots),
        "projection_weight_slots": len(projection.weight_slots),
        "projection_identities": {
            "projection_identity_ref": projection.projection_identity_ref.as_dict(),
            "projection_authority_ref": {
                "authority_id": projection.projection_authority_ref.authority_id,
                "authority_version": projection.projection_authority_ref.authority_version,
                "authority_content_hash": projection.projection_authority_ref.authority_content_hash,
            },
            "replay_authority_ref": {
                "authority_id": projection.replay_authority_ref.authority_id,
                "authority_version": projection.replay_authority_ref.authority_version,
                "authority_content_hash": projection.replay_authority_ref.authority_content_hash,
            },
        },
        "qualification_context": {
            "code_head": "eded4c7d038b1474e7c8994ecfa70aa043b038a8",
            "profile_sha256": PROFILE_SHA,
            "partition_plan_sha256": PLAN_SHA,
            "owner_provider_sha256": PROVIDER_SHA,
            "construction_grant_ref": owner_inputs.get("source_grant", {}),
            "construction_retention_decision": json.loads((P / "issued-retention/country-8.json").read_text()),
            "existing_q103_decision": {
                "owner_decision_sha256": "e3de52e027cc5418544f3f9bf72f62995ea81ce6ae6148faa000fa3b9f6a96f5",
                "disposition": "HISTORICAL_SCOPE_ONLY__OLD_STREAM_RELEASE_ROOTS__NOT_TRANSFERABLE_TO_R13_COUNTRY_RELEASE",
            },
            "historical_fa_tranche": {
                "archive_sha256": "bf90c1433c8c95a102abc7e39e19c2020ac414294242a8aad0bf3602387a1033",
                "tranche_sha256": "ff7dbaab68e3d56aac7e3a4c6f5bbdf0f5da487f6adcaa41db0a64ed63c49e17",
                "disposition": "REFERENCE_ONLY__INVALID_FOR_CURRENT_FORGE_INPUT",
            },
            "current_field_authority_inputs_required": [
                "current qualified FIELD-AUTHORITY recipe/tranche resource aligned to the current HARMONIZER issue/definition schema; 2026-12-14/15 HARMONIZER ArabBar1 author candidates are not received/operative",
                "current source-semantic qualification for each proposed recipe axes; q612 attribution remains held",
                "current discovery grammar and bounded discovery recipe for the proposed discovery axes",
            ],
            "host_label": host_label,
            "verified_machine_hostname": host,
            "proposed_workload_purpose": PURPOSE,
        },
        "requested_decisions": {
            "investigation": {
                "owner": "HUMAN_USER_VIA_EXISTING_PYAT_HQ with competent source-science/FIELD-AUTHORITY qualification",
                "scope": "continuation-bounded original SRC04 country empirical investigation over the seven retained R13 country releases; start country 8",
                "methods": [
                    "UNARY_OBSERVED_DISTRIBUTION",
                    "BIDIRECTIONAL_CONDITIONAL_DISTRIBUTION",
                    "EXACT_SAME_RESPONDENT_JOINT_DISTRIBUTION",
                    "BOUNDED_RECURSIVE_DISCOVERY",
                ],
                "condition_observation": "ALL_REFERENCED_RESPONSE_VARIABLES_OBSERVED",
                "denominators": ["PER_TARGET_OBSERVED", "CO_OBSERVED_TARGETS"],
                "missing_states": ["DK", "REFUSAL", "SOURCE_SPECIFIC_SPECIAL", "SUBSTANTIVE_RESPONSE"],
                "nonanswer_policy": "distinct recorded states; physical missing excluded and separately tallied; UNKNOWN routing not eligible",
                "weights": "NONE (no active weight slot in R13 source-local slice)",
            },
            "result_use": {
                "schema": "PYAT_ORIGINAL_COUNTRY_RESULT_USE@1",
                "owner": "HUMAN_USER_VIA_EXISTING_PYAT_HQ",
                "operations": ["LOCAL_RESULT_RETAIN", "LOCAL_RESULT_SERVE"],
                "limits": {"export": "DENY", "source_access": "DENY"},
                "result_store_root": str((R / "products/SRC04").resolve()),
            },
            "issued_records_required": [
                "IssuedWorkloadRecord with exact decision_ref, source_permission_ref, scientific_permission_refs, original_wave_identity, native_universe_refs, expected_jobs, scope=ORIGINAL_SOURCE_GRANTED, currentness=CURRENT_GRANTED",
                "NativeWorkload envelope exported through existing owner export_owner_packet machinery",
                "PYAT_COUNTRY_EXISTING_ISSUED_ENVELOPE@1 packet per recipe/issued workload",
                "independent current decision record readable by PinnedCurrentRecordReader",
                "PYAT_ORIGINAL_COUNTRY_RESULT_USE@1 for LOCAL_RESULT_RETAIN/LOCAL_RESULT_SERVE",
                "current qualified FIELD-AUTHORITY/HARMONIZER recipe/tranche resource for the proposed axes",
            ],
            "competent_owners": [
                "principal / HUMAN_USER_VIA_EXISTING_PYAT_HQ for bounded investigative and result-use grant",
                "FIELD-AUTHORITY / HARMONIZER custodian for current qualified recipe/semantic resource",
                "independent S01/S02 owner for current IssuedWorkloadRecord and exported packet",
                "G4/paired progress owner for exact scoped receiving",
            ],
            "no_transferable_history": [
                "historical Q103 owner decision is bound to the old full-wave stream release/replay roots and is not transferable",
                "existing R13 construction/retention decisions explicitly exclude new investigation",
                "2026-11-29 ArabBar1 FORGE tranche is invalid for current FORGE input",
            ],
        },
        "projection_seconds": projection_seconds,
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "note": "This is an exact request dossier. It mints no authority and executes no query.",
    })
    # Add native universe refs if issuance_request omitted them (it includes them).
    dossier.setdefault("native_universe_refs", [u.ref.as_dict() for u in projection.universes])
    args.output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if args.output.exists():
        raise SystemExit("REFUSE_OVERWRITE_EXISTING_REQUEST:" + str(args.output))
    raw = json.dumps(dossier, sort_keys=True, indent=2, default=str) + "\n"
    args.output.write_text(raw)
    args.output.chmod(0o600)
    digest = hashlib.sha256(args.output.read_bytes()).hexdigest()
    print(json.dumps({
        "status": "ISSUANCE_REQUEST_CONSTRUCTED_NOT_A_DECISION",
        "output": str(args.output),
        "sha256": digest,
        "country": COUNTRY_CODE,
        "release": identity.release_ref.content_hash,
        "replay": identity.replay_ref.content_hash,
        "projection_identity": projection.cache_identity,
        "fields_bound": len(dossier["field_bindings"]),
        "recipes": len(dossier["recipes"]),
        "missing_native_fields": {r["recipe"]["id"]: r["missing_native_fields"] for r in dossier["recipes"] if r["missing_native_fields"]},
        "authority_issued": False,
        "query_executed": False,
    }, indent=1))


if __name__ == "__main__":
    main()
