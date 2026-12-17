#!/usr/bin/env python3
"""Mechanical principal-decision issuance of SRC04 R13 Q103 recorded-response workload.

Consumes the direct principal decision and the established historical Q103
owner interpretation, constructs the exact NativeWorkload / IssuedWorkloadRecord
and exports PYAT_COUNTRY_EXISTING_ISSUED_ENVELOPE@1. It does not claim new
independent scientific qualification and never modifies the retained release.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import pathlib
import sys

W = pathlib.Path("/var/folders/78/60jhm3cd26vfr4mp4kvwk2840000gn/T/opencode/pyat_r13_wt")
P = pathlib.Path("/Users/matthewsmith/Desktop/ANVIL_C11_R13_OPERATION_20261128_DATA/SRC04/GOLDDUST-SRC04-R8-candidate-20261201")
R = pathlib.Path("/Users/matthewsmith/Desktop/PYAT_PRODUCTION_RUN_20261217")
sys.path.insert(0, str(W))
sys.path.insert(0, str(R / "operator"))

from tools import pyat_src04_original_preparation as g  # noqa: E402
from rawlsing_next.pre553_empirical_objects import (  # noqa: E402
    AuthorityRef, ExactRef, canonical_json, exact_ref, semantic_hash,
)
from rawlsing_next.pre553_issued_workload import (  # noqa: E402
    I03ExecutionRequest, IssuedWorkloadRecord, NativeWorkload, OriginalWaveIdentity,
    material, operation_jobs,
)
from rawlsing_next.pre553_carrier_execution import RuntimeObjectCatalog  # noqa: E402
from rawlsing_next.pre553_native_workload_binding import DESCRIPTOR_FIELDS  # noqa: E402
from rawlsing_next._pre553_country_preparation import CountryPreparationPin  # noqa: E402
from rawlsing_next.pre553_durable_empirical_closure import ReleaseIdentity  # noqa: E402
import recorded_response_q103 as rr  # noqa: E402

PROFILE = P / "inputs/SRC04.bound-profile.candidate.json"
PROFILE_SHA = "49f153aab25362444b78a2ddaa97664f88819e9b4f1185ed4d0b66b08d368bd4"
PLAN = P / "owner-derived-plans/reopen-1e7aed3a9891a68145b52250b8e465540b4632efa99b675a14e0098aede6ad02.json"
PLAN_SHA = "1e7aed3a9891a68145b52250b8e465540b4632efa99b675a14e0098aede6ad02"
PROVIDER = P / "provider/SRC04_owner_provider.py"
PROVIDER_SHA = "f017827ae3015998eefd6668bf94f3acf7542bd8a2b1091d44d77b0b48e743d7"
COUNTRY_KEYS = {
    1: '{"bits":"3ff0000000000000","t":"float64_finite"}',
    2: '{"bits":"4000000000000000","t":"float64_finite"}',
    3: '{"bits":"4008000000000000","t":"float64_finite"}',
    4: '{"bits":"4010000000000000","t":"float64_finite"}',
    6: '{"bits":"4018000000000000","t":"float64_finite"}',
    7: '{"bits":"401c000000000000","t":"float64_finite"}',
    8: '{"bits":"4020000000000000","t":"float64_finite"}',
}
HOST = "USER_LOCAL_MAC"
PURPOSE = "SRC04_R13_ORIGINAL_FORGE_EMPIRICAL_INVESTIGATION"
DECISION_PATH = R / "authorizations/PRINCIPAL_DECISION_SRC04_R13_20261217.json"
INTERPRETATION_PATH = R / "semantic_inputs/Q103_RECORDED_INTERPRETATION.json"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _sha(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_private(path: pathlib.Path, data: bytes) -> str:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.exists():
        raise SystemExit(f"REFUSE_OVERWRITE_EXISTING_OUTPUT: {path}")
    path.write_bytes(data)
    path.chmod(0o600)
    return hashlib.sha256(data).hexdigest()


def default_record_dir(root: pathlib.Path, country: int, condition_subset: bool) -> pathlib.Path:
    suffix = "q103_subset" if condition_subset else "q103"
    return root / f"records/c{country}_{suffix}_001"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--country", type=int, choices=sorted(COUNTRY_KEYS), default=8)
    ap.add_argument("--output-dir", type=pathlib.Path, default=None)
    ap.add_argument("--condition-subset", action="store_true",
                    help="second workload: condition on substantive recorded q103 codes 1-4")
    args = ap.parse_args()
    if args.output_dir is None:
        args.output_dir = default_record_dir(R, args.country, args.condition_subset)
    cip = _load("tools.pyat_country_issued_packet", R / "operator/pyat_country_issued_packet_r5.py")
    if g.digest(PROVIDER) != PROVIDER_SHA:
        raise SystemExit("SRC04_PROVIDER_SHA_MISMATCH")
    spec = importlib.util.spec_from_file_location("src04_owner_provider", PROVIDER)
    provider = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = provider
    spec.loader.exec_module(provider)
    profile, config, pairs = g.load_bound_profile(PROFILE, PROFILE_SHA)
    source_current, bind_retention = provider.bind_construction(
        profile=profile, profile_sha256=PROFILE_SHA, config=config)
    g.require(source_current() is True, "SOURCE_NOT_CURRENT")
    plan_args = argparse.Namespace(
        phase="reopen", profile_file=PROFILE, profile_sha256=PROFILE_SHA,
        partition_plan=PLAN, partition_plan_sha256=PLAN_SHA, partition_key=None,
        private_output=None, pin_file=None, pin_sha256=None, save_receipt_sha256=None,
    )
    entries = {e.partition_key: e for e in g.load_bound_partition_plan(plan_args)}
    key = COUNTRY_KEYS[args.country]
    entry = entries[key]
    carriers, cells = g.authenticate_carrier_roster(
        config, pairs, partition_variable=profile["partition_variable"],
        source_current=source_current, collect_native_keys=True)
    keys = g._retained_native_keys(config, cells, source_current=source_current)
    del cells
    selected = carriers[key]
    path, receipt, ordinals = selected
    entry.country = hashlib.sha256(entry.partition_key.encode("utf8")).hexdigest()
    projection = g._project_retained_country_with_keys(config, selected, keys, source_current=source_current)
    prep_path = entry.private_output / f"{config.source_id}-country-{entry.country}.headers.gz"
    old_prepare = g.checked_json(entry.private_output / "prepare.receipt.json", entry.save_receipt_sha256)
    pin = CountryPreparationPin(**g.checked_json(entry.pin_file, entry.pin_sha256))
    # Reuse investigate adapter's exact preparation identity helper.
    inv = _load("src04_r13_investigate", R / "src04_r13_investigate.py")
    identity = inv.held_preparation_identity(
        old_prepare, pin, country=entry.country, receipt=receipt, pin_sha=entry.pin_sha256)
    retention_current = bind_retention(
        receipt=receipt, projection=projection, preparation_path=prep_path.resolve(),
        pin_path=entry.pin_file.resolve())
    g.require(retention_current() is True, "RETENTION_NOT_CURRENT")

    decision_sha = _sha(DECISION_PATH)
    interp_sha = _sha(INTERPRETATION_PATH)
    decision_doc = json.loads(DECISION_PATH.read_text())
    interp_doc = json.loads(INTERPRETATION_PATH.read_text())
    if decision_doc["first_scope"]["interpretation_input_sha256"] != interp_sha:
        raise SystemExit("INTERPRETATION_INPUT_SHA_MISMATCH")
    decision_ref = ExactRef("PRINCIPAL_DECISION", "SRC04_R13_CONTINUING_BOUNDED_SCIENTIFIC_USE_20261217", decision_sha)

    q103_slots = [s for s in projection.response_slots if s.slot.name.lower() == "q103"]
    if len(q103_slots) != 1:
        raise SystemExit("EXACT_Q103_SLOT_REQUIRED")
    q103_slot = q103_slots[0]
    question_ref = exact_ref(q103_slot.question_binding.native_question_ref, "q103 question ref")
    universe_ref = projection.universes[0].ref
    allowed = tuple(str(x) for x in interp_doc["allowed_raw_codes"])
    interpretation = {str(k): (str(v[0]), str(v[1])) for k, v in interp_doc["interpretation"].items()}
    if tuple(sorted(interpretation)) != tuple(sorted(allowed)):
        raise SystemExit("INTERPRETATION_CODE_SET_MISMATCH")

    condition_raw_codes = ("1", "2", "3", "4") if args.condition_subset else None
    plan, auths = rr.build_plan_material(
        question_id="q103", native_question_ref=question_ref, universe_ref=universe_ref,
        source_sha256=receipt.source_sha256, release_ref=identity.release_ref,
        replay_ref=identity.replay_ref, allowed_raw_codes=allowed,
        interpretation=interpretation, principal_decision_ref=decision_ref,
        historical_interpretation_sha256="e3de52e027cc5418544f3f9bf72f62995ea81ce6ae6148faa000fa3b9f6a96f5",
        country=args.country, release_identity=identity.as_dict(),
        condition_raw_codes=condition_raw_codes)
    predicate, query, grain = rr.build_q103_query_and_predicate(
        plan=plan, authorities=auths, universe_ref=universe_ref, question_ref=question_ref,
        respondents=projection.respondents, principal_decision_ref=decision_ref)
    overlays = tuple(rr.positive_projection_overlay(s, principal_decision_ref=decision_ref)
                     for s in projection.authority_snapshots)
    catalog = RuntimeObjectCatalog(
        authorities=(*overlays, auths["source"], auths["routing"], auths["query"]),
        predicates=(predicate,), queries=(query,), discovery_authorities=())
    native_items = tuple(sorted({str(getattr(s.question_binding, "native_question_ref", s.slot.name))
                                 for s in projection.response_slots}))
    descriptor = {
        "source_edition": receipt.source_sha256,
        "native_item_ids": list(native_items),
        "release_tag": projection.instrument_release_id,
        "routing_and_risk": {
            "routing_facts": len(projection.routing),
            "risk_tag": plan["risk_set_ref"]["object_id"],
            "risk_policy": plan["policy"],
            "asked_eligibility": "HELD_ROUTING_UNKNOWN__NOT_ESTABLISHED",
        },
        "carrier": {
            "source_format": "COUNTRY_NUMERIC",
            "source_artifact_id": projection.source_artifact_id,
            "physical_sha256": receipt.sha256,
        },
        "country_and_population": {
            "country": projection.universes[0].country_geography,
            "population": projection.universes[0].target_population_and_sample_frame,
        },
        "weight_design_estimand": {
            "weight_basis": "NO_WEIGHT_DECLARED",
            "estimand": "UNWEIGHTED_RECORDED_RESPONSE_DISTRIBUTION__NO_POPULATION_INFERENCE",
        },
        "missing_and_occurrence_policy": {
            "missing": "SEPARATE_PHYSICAL_MISSING_TALLY",
            "occurrence": "SCALAR_SINGULAR",
        },
        "target_conditioner_roles": {
            "target": "q103", "conditioner": None, "measure_kind": "RAW",
        },
    }
    if set(descriptor) != DESCRIPTOR_FIELDS:
        raise SystemExit("DESCRIPTOR_FIELD_SET_MISMATCH")
    descriptor_bytes = canonical_json(descriptor).encode("utf-8")
    wave = OriginalWaveIdentity("SRC04", "SRC04_ARAB_BAROMETER_I_PREPARATION", "Arab Barometer", "I")
    source_factory_ref = ExactRef(
        "SOURCE_FACTORY", f"urn:rawlsing:src04:r13:country-{args.country}:q103",
        semantic_hash({"country": args.country, "release": identity.as_dict(),
                       "physical_sha256": receipt.sha256}))
    original_u_root = semantic_hash({
        "source_id": "SRC04", "country": args.country,
        "release": identity.as_dict(), "projection": projection.cache_identity,
        "question_ref": question_ref.as_dict(),
    })
    expected_frontier_root = semantic_hash({
        "original_u_root": original_u_root, "descriptor": descriptor,
        "query_ref": query.ref.as_dict(), "predicate_ref": predicate.ref.as_dict(),
        "plan_sha256": plan["plan_sha256"], "operation": plan["operation"],
    })
    request = I03ExecutionRequest(query.ref, predicate.ref)
    workload = NativeWorkload(
        decision_ref=decision_ref, source_factory_ref=source_factory_ref,
        descriptor=descriptor_bytes, projection=projection, catalog=catalog,
        requests=(request,), discoveries=(), original_u_root=original_u_root,
        expected_frontier_root=expected_frontier_root, original_wave_identity=wave)
    env_sha = semantic_hash(workload.envelope())
    record = IssuedWorkloadRecord(
        decision_ref=decision_ref,
        source_permission_ref=ExactRef("SOURCE_PERMISSION",
            f"urn:rawlsing:src04:r13:country-{args.country}:q103:source-permission",
            semantic_hash({"decision_ref": decision_ref.as_dict(), "kind": "SOURCE_PERMISSION",
                           "release": identity.as_dict(), "plan_sha256": plan["plan_sha256"]})),
        scientific_permission_refs=(ExactRef("SCIENTIFIC_PERMISSION",
            f"urn:rawlsing:src04:r13:country-{args.country}:q103:scientific-permission",
            semantic_hash({"decision_ref": decision_ref.as_dict(), "kind": "SCIENTIFIC_PERMISSION",
                           "operation": plan["operation"], "plan_sha256": plan["plan_sha256"]})),),
        host=HOST, purpose=PURPOSE, source_sha256=receipt.source_sha256,
        envelope_sha256=env_sha, original_u_root=original_u_root,
        expected_frontier_root=expected_frontier_root,
        expected_jobs=operation_jobs((request,), ()),
        currentness="CURRENT_GRANTED", scope="ORIGINAL_SOURCE_GRANTED",
        original_wave_identity=wave, native_universe_refs=(universe_ref,))
    outdir = args.output_dir.resolve()
    outdir.mkdir(mode=0o700, parents=True, exist_ok=True)
    record_path = outdir / "issued_workload_record.json"
    record_sha = _write_private(record_path, (canonical_json(material(record)) + "\n").encode())
    resolver = cip.PinnedCurrentRecordReader(record_path, record_sha)
    packet, record_doc = cip.export_owner_packet(
        workload, resolver, physical_receipt=receipt, release_identity=identity,
        host=HOST, purpose=PURPOSE)
    packet_path = outdir / "issued_packet.json"
    packet_sha = _write_private(packet_path, (canonical_json(packet) + "\n").encode())
    meta = {
        "schema": "SRC04_R13_Q103_ISSUANCE_EXECUTION@1",
        "issued_by": "MECHANICAL_PRINCIPAL_DECISION_TRANSLATION",
        "independent_scientific_qualification_claimed": False,
        "principal_decision_ref": decision_ref.as_dict(),
        "principal_decision_file_sha256": decision_sha,
        "historical_interpretation_sha256": "e3de52e027cc5418544f3f9bf72f62995ea81ce6ae6148faa000fa3b9f6a96f5",
        "country": args.country,
        "host": HOST,
        "purpose": PURPOSE,
        "projection_identity": projection.cache_identity,
        "release_identity": identity.as_dict(),
        "physical_sha256": receipt.sha256,
        "preparation_sha256": pin.artifact_sha256,
        "query_ref": query.ref.as_dict(),
        "predicate_ref": predicate.ref.as_dict(),
        "plan": plan,
        "workload_envelope_sha256": env_sha,
        "issued_workload_record_path": str(record_path),
        "issued_workload_record_sha256": record_sha,
        "issued_packet_path": str(packet_path),
        "issued_packet_sha256": packet_sha,
    }
    meta_path = outdir / "issuance_receipt.json"
    meta_sha = _write_private(meta_path, (json.dumps(meta, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps({
        "status": "MECHANICALLY_ISSUED_SRC04_R13_Q103",
        "country": args.country,
        "record_sha256": record_sha,
        "packet_sha256": packet_sha,
        "query_ref": query.ref.as_dict(),
        "predicate_ref": predicate.ref.as_dict(),
        "plan_sha256": plan["plan_sha256"],
        "issuance_receipt_sha256": meta_sha,
        "note": "Mechanical translation of principal decision; independent qualification requested in PR #1451.",
    }))


if __name__ == "__main__":
    main()
