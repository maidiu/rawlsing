"""R13 country preparation, request and execution adapter for the operator.

Reuses the incumbent R13 source-local preparation and country carrier. It
constructs request-only dossiers and executes only independently issued
original-country packets. It mints no authority and never writes a decision.
The integrated candidate rawlsing_next package takes precedence over the R13
worktree; only the pinned R13 tools module is imported from that worktree.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import time

from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next._pre553_country_preparation import CountryPreparationPin, _abi, _pin_abi_valid
from rawlsing_next.pre553_durable_empirical_closure import ReleaseIdentity
from PYAT_COUNTRY_ISSUED_PACKET import load_packet

DEFAULT_WORKTREE = Path(
    "/var/folders/78/60jhm3cd26vfr4mp4kvwk2840000gn/T/opencode/pyat_r13_wt"
)
DEFAULT_PROJECT = Path(
    "/Users/matthewsmith/Desktop/ANVIL_C11_R13_OPERATION_20261128_DATA/"
    "SRC04/GOLDDUST-SRC04-R8-candidate-20261201"
)
DEFAULT_PRODUCTION_ROOT = Path("/Users/matthewsmith/Desktop/PYAT_PRODUCTION_RUN_20261217")
LOCAL_CANDIDATE_ROOT = Path(__file__).resolve().parent

PROFILE_SHA = "49f153aab25362444b78a2ddaa97664f88819e9b4f1185ed4d0b66b08d368bd4"
PLAN_SHA = "1e7aed3a9891a68145b52250b8e465540b4632efa99b675a14e0098aede6ad02"
PROVIDER_SHA = "f017827ae3015998eefd6668bf94f3acf7542bd8a2b1091d44d77b0b48e743d7"
PROVIDER_REL = Path("provider/SRC04_owner_provider.py")
PROFILE_REL = Path("inputs/SRC04.bound-profile.candidate.json")
PLAN_REL = Path("owner-derived-plans/reopen-1e7aed3a9891a68145b52250b8e465540b4632efa99b675a14e0098aede6ad02.json")
COUNTRY_KEYS = {
    1: '{"bits":"3ff0000000000000","t":"float64_finite"}',
    2: '{"bits":"4000000000000000","t":"float64_finite"}',
    3: '{"bits":"4008000000000000","t":"float64_finite"}',
    4: '{"bits":"4010000000000000","t":"float64_finite"}',
    6: '{"bits":"4018000000000000","t":"float64_finite"}',
    7: '{"bits":"401c000000000000","t":"float64_finite"}',
    8: '{"bits":"4020000000000000","t":"float64_finite"}',
}
PURPOSE = "SRC04_R13_ORIGINAL_FORGE_EMPIRICAL_INVESTIGATION"


class R13DependencyError(RuntimeError):
    pass


@dataclass(frozen=True)
class R13RootResolution:
    worktree: Path
    worktree_source: str
    worktree_tools_present: bool
    project_root: Path
    project_source: str
    project_provider_present: bool
    production_root: Path
    production_source: str
    production_root_present: bool

    def as_dict(self) -> dict:
        return {
            "worktree": str(self.worktree),
            "worktree_source": self.worktree_source,
            "worktree_tools_present": self.worktree_tools_present,
            "project_root": str(self.project_root),
            "project_source": self.project_source,
            "project_provider_present": self.project_provider_present,
            "production_root": str(self.production_root),
            "production_source": self.production_source,
            "production_root_present": self.production_root_present,
        }


def resolve_r13_roots(
    *,
    worktree: str | Path | None = None,
    project_root: str | Path | None = None,
    production_root: str | Path | None = None,
    require_existing: bool = False,
) -> R13RootResolution:
    """Resolve the three R13 root overrides explicitly (T04).

    Precedence per root: explicit argument > environment variable > local
    candidate worktree fallback (for tools/pyat_src04_original_preparation.py
    only when DEFAULT_WORKTREE is absent) > historical host default.
    Never invents missing project providers or production roots.
    """
    def _explicit_root(raw: str | Path, label: str) -> Path:
        _require(isinstance(raw, (str, Path)), f"R13 {label} override must be str or Path")
        text = str(raw).strip()
        _require(bool(text), f"R13 {label} override must not be empty or whitespace")
        return Path(text).expanduser().absolute()

    if worktree is not None:
        wt_path = _explicit_root(worktree, "worktree")
        wt_src = "EXPLICIT_ARGUMENT"
    elif "PYAT_R13_WORKTREE" in os.environ and os.environ["PYAT_R13_WORKTREE"].strip():
        wt_path = Path(os.environ["PYAT_R13_WORKTREE"].strip()).expanduser().absolute()
        wt_src = "ENV:PYAT_R13_WORKTREE"
    elif (DEFAULT_WORKTREE / "tools" / "pyat_src04_original_preparation.py").is_file():
        wt_path = DEFAULT_WORKTREE
        wt_src = "DEFAULT_WORKTREE"
    elif (LOCAL_CANDIDATE_ROOT / "tools" / "pyat_src04_original_preparation.py").is_file():
        wt_path = LOCAL_CANDIDATE_ROOT
        wt_src = "LOCAL_CANDIDATE_TOOLS_FALLBACK"
    else:
        wt_path = DEFAULT_WORKTREE
        wt_src = "DEFAULT_WORKTREE_MISSING"

    if project_root is not None:
        proj_path = _explicit_root(project_root, "project_root")
        proj_src = "EXPLICIT_ARGUMENT"
    elif "PYAT_R13_PROJECT_ROOT" in os.environ and os.environ["PYAT_R13_PROJECT_ROOT"].strip():
        proj_path = Path(os.environ["PYAT_R13_PROJECT_ROOT"].strip()).expanduser().absolute()
        proj_src = "ENV:PYAT_R13_PROJECT_ROOT"
    else:
        proj_path = DEFAULT_PROJECT
        proj_src = "DEFAULT_PROJECT"

    if production_root is not None:
        prod_path = _explicit_root(production_root, "production_root")
        prod_src = "EXPLICIT_ARGUMENT"
    elif "PYAT_PRODUCTION_RUN_ROOT" in os.environ and os.environ["PYAT_PRODUCTION_RUN_ROOT"].strip():
        prod_path = Path(os.environ["PYAT_PRODUCTION_RUN_ROOT"].strip()).expanduser().absolute()
        prod_src = "ENV:PYAT_PRODUCTION_RUN_ROOT"
    else:
        prod_path = DEFAULT_PRODUCTION_ROOT
        prod_src = "DEFAULT_PRODUCTION_ROOT"

    tools_ok = wt_path.is_dir() and (wt_path / "tools" / "pyat_src04_original_preparation.py").is_file()
    provider_ok = proj_path.is_dir() and (proj_path / PROVIDER_REL).is_file()
    prod_ok = prod_path.is_dir()

    if require_existing:
        _require(tools_ok, f"R13 worktree tools module missing at {wt_path}; set PYAT_R13_WORKTREE")
        _require(provider_ok, f"R13 owner provider missing at {proj_path / PROVIDER_REL}; set PYAT_R13_PROJECT_ROOT")
        _require((proj_path / PROFILE_REL).is_file(), f"R13 bound profile missing at {proj_path / PROFILE_REL}")
        _require(prod_ok, f"R13 production run root directory missing at {prod_path}; set PYAT_PRODUCTION_RUN_ROOT")

    return R13RootResolution(
        worktree=wt_path,
        worktree_source=wt_src,
        worktree_tools_present=tools_ok,
        project_root=proj_path,
        project_source=proj_src,
        project_provider_present=provider_ok,
        production_root=prod_path,
        production_source=prod_src,
        production_root_present=prod_ok,
    )


def _paths(worktree=None, project_root=None, production_root=None):
    resolved = resolve_r13_roots(
        worktree=worktree, project_root=project_root, production_root=production_root
    )
    return resolved.worktree, resolved.project_root, resolved.production_root


def _require(ok, message):
    if not ok:
        raise R13DependencyError(message)


def _rt(ok, message):
    if not ok:
        raise RuntimeError(message)


def _load_g(worktree=None):
    wt, _, _ = _paths(worktree=worktree)
    if not (wt / "tools" / "pyat_src04_original_preparation.py").is_file():
        raise R13DependencyError(
            "R13 worktree tools module missing at %s; set PYAT_R13_WORKTREE" % wt
        )
    text = str(wt)
    if text not in sys.path:
        sys.path.append(text)
    from tools import pyat_src04_original_preparation as g
    return g


def _load_provider(project, *, worktree=None):
    provider_path = Path(project) / PROVIDER_REL
    _require(provider_path.is_file(), "R13 owner provider missing: " + str(provider_path))
    g = _load_g(worktree=worktree)
    _require(g.digest(provider_path) == PROVIDER_SHA, "SRC04_PROVIDER_SHA_MISMATCH")
    spec = importlib.util.spec_from_file_location("src04_owner_provider", provider_path)
    provider = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = provider
    spec.loader.exec_module(provider)
    return provider


def held_preparation_identity(old, pin, *, country, receipt, pin_sha):
    _rt(
        type(old) is dict and old.get("phase") == "I02_PREPARE_EXECUTED__NO_INVESTIGATION"
        and old.get("investigation_executed") is False
        and old.get("country") == country
        and old.get("physical_sha256") == receipt.sha256
        and old.get("physical_bytes") == receipt.bytes
        and old.get("preparation_sha256") == pin.artifact_sha256
        and old.get("preparation_bytes") == pin.artifact_bytes
        and old.get("pin_sha256") == pin_sha
        and _pin_abi_valid(pin),
        "HELD_PREPARATION_RECEIPT_OR_ABI_MISMATCH",
    )
    identity = ReleaseIdentity.from_dict(old["release_identity"])
    _rt(
        identity.as_dict() == old["release_identity"]
        and identity.source_artifact_ref is not None
        and identity.source_artifact_ref.content_hash == receipt.source_sha256
        and pin.release_identity == canonical_json({
            "release": identity.release_ref.as_dict(),
            "replay": identity.replay_ref.as_dict(),
            "source": identity.source_artifact_ref.as_dict(),
            "source_manifest": identity.source_release_manifest_hash,
            "semantic_release": identity.semantic_release_hash,
        }),
        "HELD_PREPARATION_RELEASE_OR_REPLAY_MISMATCH",
    )
    return identity


def _country_context(country=8, *, worktree=None, project_root=None, production_root=None):
    g = _load_g(worktree=worktree)
    wt, project, production = _paths(
        worktree=worktree, project_root=project_root, production_root=production_root
    )
    provider = _load_provider(project, worktree=wt)
    profile_path = project / PROFILE_REL
    plan_path = project / PLAN_REL
    profile, config, pairs = g.load_bound_profile(profile_path, PROFILE_SHA)
    source_current, bind_retention = provider.bind_construction(
        profile=profile, profile_sha256=PROFILE_SHA, config=config
    )
    g.require(source_current() is True, "SOURCE_NOT_CURRENT")
    plan_args = argparse.Namespace(
        phase="reopen", profile_file=profile_path, profile_sha256=PROFILE_SHA,
        partition_plan=plan_path, partition_plan_sha256=PLAN_SHA, partition_key=None,
        private_output=None, pin_file=None, pin_sha256=None, save_receipt_sha256=None,
    )
    entries = {e.partition_key: e for e in g.load_bound_partition_plan(plan_args)}
    key = COUNTRY_KEYS[country]
    entry = entries[key]
    carriers, cells = g.authenticate_carrier_roster(
        config, pairs, partition_variable=profile["partition_variable"],
        source_current=source_current, collect_native_keys=True,
    )
    keys = g._retained_native_keys(config, cells, source_current=source_current)
    del cells
    selected = carriers[key]
    path, receipt, ordinals = selected
    entry.country = hashlib.sha256(entry.partition_key.encode("utf8")).hexdigest()
    projection = g._project_retained_country_with_keys(
        config, selected, keys, source_current=source_current
    )
    prep_path = entry.private_output / f"{config.source_id}-country-{entry.country}.headers.gz"
    old_prepare = g.checked_json(entry.private_output / "prepare.receipt.json", entry.save_receipt_sha256)
    pin = CountryPreparationPin(**g.checked_json(entry.pin_file, entry.pin_sha256))
    identity = held_preparation_identity(
        old_prepare, pin, country=entry.country, receipt=receipt, pin_sha=entry.pin_sha256
    )
    retention_current = bind_retention(
        receipt=receipt, projection=projection,
        preparation_path=prep_path.resolve(), pin_path=entry.pin_file.resolve(),
    )
    g.require(retention_current() is True, "RETENTION_NOT_CURRENT")
    return {
        "g": g, "worktree": wt, "project": project, "production": production,
        "provider": provider, "profile": profile, "config": config, "pairs": pairs,
        "source_current": source_current, "retention_current": retention_current,
        "entry": entry, "key": key, "path": path, "receipt": receipt, "ordinals": ordinals,
        "projection": projection, "prep_path": prep_path, "old_prepare": old_prepare,
        "old_reopen": (entry.private_output / "reopen.receipt.json"),
        "pin": pin, "identity": identity,
    }


def _recipe_set():
    from PYAT_FORGE_TRANCHE import FA_TRANCHE
    recipes = {
        "SRC04_C8_RAW_Q103": {
            "id": "SRC04_C8_RAW_Q103", "axes": ["q103"],
            "operation": "unary_observed_distribution",
            "scope": "RAW_UNWEIGHTED_RECORDED_OUTCOME_DISTRIBUTION",
            "request_status": "PROPOSED_REQUEST_ONLY__CURRENT_FIELD_AUTHORITY_QUALIFICATION_REQUIRED",
        },
        "SRC04_C8_RAW_Q101_Q103_JOINT_CONDITIONAL": {
            "id": "SRC04_C8_RAW_Q101_Q103_JOINT_CONDITIONAL", "axes": ["q101", "q103"],
            "operation": "exact_same_respondent_joint_and_bidirectional_conditional",
            "scope": "EXACT_SAME_RESPONDENT_JOINT_AND_BOTH_DIRECTIONS_RAW",
            "request_status": "PROPOSED_REQUEST_ONLY__CURRENT_FIELD_AUTHORITY_QUALIFICATION_REQUIRED",
        },
        "SRC04_C8_RAW_Q703_Q704_JOINT_CONDITIONAL": {
            "id": "SRC04_C8_RAW_Q703_Q704_JOINT_CONDITIONAL", "axes": ["q703", "q704"],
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
            "id": "SRC04_C8_RAW_Q2133_Q2474_Q611_JOINT", "axes": ["q2133", "q2474", "q611"],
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
            "id": "SRC04_C8_HELD_Q612_ATTRIBUTION", "axes": ["q612"],
            "operation": "held_candidate",
            "scope": "HELD_NO_EXECUTABLE_RECIPE_UNTIL_SOURCE_SEMANTICS_QUALIFIED",
            "request_status": "HELD_REFERENCE_ONLY__CURRENT_SEMANTIC_QUALIFICATION_REQUIRED",
        },
    }
    for rid, recipe in recipes.items():
        recipe["recipe_sha256"] = hashlib.sha256(canonical_json(recipe).encode()).hexdigest()
    proposed = hashlib.sha256(canonical_json(recipes).encode()).hexdigest()
    return recipes, proposed


def construct_issuance_request(output=None, *, country=8, host_label="USER_LOCAL_MAC",
                               purpose=PURPOSE, worktree=None, project_root=None,
                               production_root=None):
    from PYAT_FORGE_TRANCHE import issuance_request
    ctx = _country_context(
        country, worktree=worktree, project_root=project_root, production_root=production_root
    )
    g, entry, receipt, identity, projection = (
        ctx["g"], ctx["entry"], ctx["receipt"], ctx["identity"], ctx["projection"]
    )
    g.require(ctx["old_reopen"].is_file(), "R13_REOPEN_RECEIPT_MISSING")
    old_reopen = g.checked_json(ctx["old_reopen"], entry.reopen_receipt_sha256)
    recipes, proposed_sha = _recipe_set()
    dossier = issuance_request(
        recipes, projection, receipt, identity, country=country,
        host=host_label, purpose=purpose, recipe_ids=tuple(recipes),
    )
    dossier["tranche_sha256"] = proposed_sha
    dossier["tranche_sha256_semantics"] = (
        "sha256 of the proposed request-level recipe set; NOT the invalid historical FIELD-AUTHORITY tranche"
    )
    owner_inputs = json.loads((ctx["project"] / "provider/SRC04.owner-inputs.json").read_text())
    host = owner_inputs.get("verified_host_name", "mainMac.lan")
    dossier.update({
        "dossier_schema": "PYAT_SRC04_R13_FORGE_ISSUANCE_REQUEST_DOSSIER@1",
        "dossier_not_a_decision": True,
        "source_id": "SRC04",
        "source_sha256": ctx["config"].active_source_sha256,
        "source_rows_full_wave": ctx["config"].active_row_count,
        "country_code": country,
        "country_key": ctx["key"],
        "country_key_sha256": entry.country,
        "country_rows": receipt.country_rows,
        "country_partition": {
            "physical_carrier_path": str(ctx["path"]),
            "physical_sha256": receipt.sha256,
            "physical_bytes": receipt.bytes,
            "preparation_path": str(ctx["prep_path"]),
            "preparation_sha256": ctx["pin"].artifact_sha256,
            "preparation_bytes": ctx["pin"].artifact_bytes,
            "preparation_pin_path": str(entry.pin_file),
            "preparation_pin_sha256": entry.pin_sha256,
            "prepare_receipt_path": str(entry.private_output / "prepare.receipt.json"),
            "prepare_receipt_sha256": entry.save_receipt_sha256,
            "reopen_receipt_path": str(ctx["old_reopen"]),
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
            "construction_retention_decision": json.loads(
                (ctx["project"] / "issued-retention/country-8.json").read_text()
            ),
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
            "proposed_workload_purpose": purpose,
        },
        "requested_decisions": {
            "investigation": {
                "owner": "HUMAN_USER_VIA_EXISTING_PYAT_HQ with competent source-science/FIELD-AUTHORITY qualification",
                "scope": "continuation-bounded original SRC04 country empirical investigation over the seven retained R13 country releases; start country 8",
                "methods": ["UNARY_OBSERVED_DISTRIBUTION", "BIDIRECTIONAL_CONDITIONAL_DISTRIBUTION",
                            "EXACT_SAME_RESPONDENT_JOINT_DISTRIBUTION", "BOUNDED_RECURSIVE_DISCOVERY"],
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
                "result_store_root": str((ctx["production"] / "products/SRC04").resolve()),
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
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "note": "This is an exact request dossier. It mints no authority and executes no query.",
    })
    dossier.setdefault("native_universe_refs", [u.ref.as_dict() for u in projection.universes])
    summary = {
        "status": "ISSUANCE_REQUEST_CONSTRUCTED_NOT_A_DECISION",
        "country": country,
        "release": identity.release_ref.content_hash,
        "replay": identity.replay_ref.content_hash,
        "projection_identity": projection.cache_identity,
        "fields_bound": len(dossier["field_bindings"]),
        "recipes": len(dossier["recipes"]),
        "missing_native_fields": {
            r["recipe"]["id"]: r["missing_native_fields"]
            for r in dossier["recipes"] if r["missing_native_fields"]
        },
        "authority_issued": False,
        "query_executed": False,
    }
    if output is not None:
        out = Path(output)
        out.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if out.exists():
            raise FileExistsError("REFUSE_OVERWRITE_EXISTING_REQUEST:" + str(out))
        raw = json.dumps(dossier, sort_keys=True, indent=2, default=str) + "\n"
        out.write_text(raw)
        out.chmod(0o600)
        summary["output"] = str(out)
        summary["sha256"] = hashlib.sha256(out.read_bytes()).hexdigest()
    else:
        summary["dossier"] = dossier
    return summary


def investigate_prepared(path, receipt, preparation, pin, identity, cases, *, host, purpose,
                         source_current, retention_current, on_result,
                         before_case=None, on_case=None):
    """Execute independently issued workloads through the live R13 session."""
    from rawlsing_next.pre553_country_numeric_carrier import CountryWorkloadSession
    _rt(bool(cases) and callable(on_result), "ISSUED_INVESTIGATION_REQUIRED")
    wave = cases[0][2]
    _rt(all(w == wave for _, _, w in cases), "ISSUED_WAVE_DRIFT")
    from PYAT_RECORDED_RESPONSE_PLAN import plan_from_workload, inject_recorded_index
    with CountryWorkloadSession(
        path, receipt, require_current=source_current,
        preparation_path=preparation, preparation_pin=pin, original_wave=wave,
        require_preparation_retention=retention_current,
        omit_preparation_group_plane=True, omit_preparation_occurrence_plane=True,
    ) as session:
        original_repository = session._repository
        for index, (workload, resolver, _) in enumerate(cases):
            if before_case is not None and before_case(index, workload, resolver):
                continue
            plan = plan_from_workload(workload)
            if plan is not None:
                def patched_repository(source, projection, authorities, _plan=plan,
                                       _orig=original_repository, _workload=workload):
                    repo, release = _orig(source, projection, authorities)
                    inject_recorded_index(repo, release, projection, _plan,
                                          catalog_authorities=_workload.catalog.authorities)
                    return repo, release
                session._repository = patched_repository
            else:
                session._repository = original_repository
            t = time.monotonic()
            try:
                executed = session.execute(workload, resolver, host=host, purpose=purpose)
            finally:
                session._repository = original_repository
            _rt(executed.release_identity == identity and session.preparation_pin == pin,
                "INVESTIGATIVE_RESTORE_IDENTITY_DRIFT")
            _rt(retention_current() is True and source_current() is True,
                "INVESTIGATIVE_CUSTODY_CHANGED")
            seconds = time.monotonic() - t
            if on_case is not None:
                on_case(index, workload, resolver, executed, seconds)
            on_result(executed, seconds)
            del executed


def _load_cases(ctx, country, purpose, packet_paths, packet_shas, decision_paths, decision_shas,
                host="USER_LOCAL_MAC"):
    g = ctx["g"]
    n = len(packet_paths)
    g.require(
        n > 0 and n == len(packet_shas) == len(decision_paths) == len(decision_shas),
        "HOLD_EXACT_INDEPENDENT_ISSUED_PACKET_AND_CURRENT_DECISION_REQUIRED",
    )
    cases = tuple(
        load_packet(
            p, ps, d, ds, projection=ctx["projection"], physical_receipt=ctx["receipt"],
            release_identity=ctx["identity"], host=host, purpose=purpose,
        )
        for p, ps, d, ds in zip(packet_paths, packet_shas, decision_paths, decision_shas)
    )
    g.require(all(w.atlas_id == "SRC04" for _, _, w in cases), "EXACT_SRC04_WAVE_REQUIRED")
    return cases


def execute_country(country=8, *, purpose=PURPOSE, packet_paths=(), packet_shas=(),
                    decision_paths=(), decision_shas=(), output=None,
                    forge_plan=None, forge_plan_sha256=None, field_authority_archive=None,
                    product_root=None, host="USER_LOCAL_MAC", forge=False,
                    worktree=None, project_root=None, production_root=None):
    ctx = _country_context(
        country, worktree=worktree, project_root=project_root, production_root=production_root
    )
    cases = _load_cases(ctx, country, purpose, tuple(packet_paths), tuple(packet_shas),
                        tuple(decision_paths), tuple(decision_shas), host=host)
    g = ctx["g"]
    results = []

    def report(executed, seconds):
        result = executed.result
        row = {
            "release_identity": executed.release_identity.as_dict(),
            "decision_ref": result.decision_ref.as_dict(),
            "envelope_sha256": result.envelope_sha256,
            "unit_count": len(result.receipts),
            "output_ref_count": len(result.output_refs),
            "full_coverage": result.summary.full_coverage,
            "seconds": seconds,
            "respondent_values_emitted": False,
        }
        results.append(row)
        print(json.dumps({"phase": "ORIGINAL_PREPARED_NATIVE_BATCH_EXECUTED__RUNTIME_ONLY",
                          "country": country, **row}), flush=True)

    if forge:
        from PYAT_FORGE_TRANCHE import run_forge
        args = argparse.Namespace(
            country=country, product_root=Path(product_root) if product_root else None,
            forge_plan=Path(forge_plan) if forge_plan else None,
            forge_plan_sha256=forge_plan_sha256,
            field_authority_archive=Path(field_authority_archive) if field_authority_archive else None,
        )
        g.require(args.forge_plan is not None and args.field_authority_archive is not None
                  and args.product_root is not None,
                  "EXACT_FORGE_PLAN_ARCHIVE_AND_ROOT_REQUIRED")
        run_forge(
            args, path=ctx["path"], receipt=ctx["receipt"], preparation=ctx["prep_path"],
            pin=ctx["pin"], identity=ctx["identity"], cases=cases, host=host, purpose=purpose,
            source_current=ctx["source_current"], retention_current=ctx["retention_current"],
            investigate_prepared=investigate_prepared,
        )
        return {"mode": "FORGE", "country": country, "results": results}

    investigate_prepared(
        ctx["path"], ctx["receipt"], ctx["prep_path"], ctx["pin"], ctx["identity"], cases,
        host=host, purpose=purpose, source_current=ctx["source_current"],
        retention_current=ctx["retention_current"], on_result=report,
    )
    out = {
        "schema": "PYAT_SRC04_R13_ORIGINAL_INVESTIGATION_EXECUTION@1",
        "source_id": "SRC04", "country": country, "country_key": ctx["key"],
        "country_key_sha256": ctx["entry"].country,
        "physical_sha256": ctx["receipt"].sha256,
        "preparation_sha256": ctx["pin"].artifact_sha256,
        "release_identity": ctx["identity"].as_dict(),
        "projection_identity": ctx["projection"].cache_identity,
        "workload_purpose": purpose, "packets": len(cases), "results": results,
        "empirical_output_persisted": False,
    }
    if output is not None:
        target = Path(output)
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if target.exists():
            raise FileExistsError("REFUSE_OVERWRITE_EXISTING_OUTPUT")
        target.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
        target.chmod(0o600)
        out["output_sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    issue = sub.add_parser("issuance-request")
    issue.add_argument("--country", type=int, choices=sorted(COUNTRY_KEYS), default=8)
    issue.add_argument("--output", type=Path)
    issue.add_argument("--host-label", default="USER_LOCAL_MAC")
    issue.add_argument("--purpose", default=PURPOSE)
    inv = sub.add_parser("execute")
    inv.add_argument("--country", type=int, choices=sorted(COUNTRY_KEYS), default=8)
    inv.add_argument("--workload-purpose", default=PURPOSE)
    inv.add_argument("--issued-packet", action="append", default=[])
    inv.add_argument("--issued-packet-sha256", action="append", default=[])
    inv.add_argument("--issued-decision", action="append", default=[])
    inv.add_argument("--issued-decision-sha256", action="append", default=[])
    inv.add_argument("--output", type=Path)
    inv.add_argument("--forge", action="store_true")
    inv.add_argument("--forge-plan", type=Path)
    inv.add_argument("--forge-plan-sha256")
    inv.add_argument("--field-authority-archive", type=Path)
    inv.add_argument("--product-root", type=Path)
    inv.add_argument("--host", default="USER_LOCAL_MAC")
    args = ap.parse_args(argv)
    try:
        if args.command == "issuance-request":
            summary = construct_issuance_request(
                args.output, country=args.country, host_label=args.host_label, purpose=args.purpose
            )
            print(json.dumps({k: v for k, v in summary.items() if k != "dossier"}, indent=2))
            return 0
        summary = execute_country(
            args.country, purpose=args.workload_purpose, packet_paths=args.issued_packet,
            packet_shas=args.issued_packet_sha256, decision_paths=args.issued_decision,
            decision_shas=args.issued_decision_sha256, output=args.output,
            forge_plan=args.forge_plan, forge_plan_sha256=args.forge_plan_sha256,
            field_authority_archive=args.field_authority_archive,
            product_root=args.product_root, host=args.host, forge=args.forge,
        )
        print(json.dumps(summary, indent=2, default=str))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "REFUSED", "error_type": type(exc).__name__, "reason": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
