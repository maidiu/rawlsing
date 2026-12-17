#!/usr/bin/env python3
"""Execute, durably retain, reopen and consume the first fresh SRC04 R13 Q103 product.

Uses the same actual CountryWorkloadSession / U43 / I03 path as the runtime
investigation, then the R5 publish_executed_original_country implementation
extracted from eac0b1a123a0a197c4ba7be6f12b32210f6bc412. Mechanical result-use
record is derived from the direct principal authorization.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import pathlib
import sys
import time
from collections.abc import Mapping

W = pathlib.Path("/var/folders/78/60jhm3cd26vfr4mp4kvwk2840000gn/T/opencode/pyat_r13_wt")
P = pathlib.Path("/Users/matthewsmith/Desktop/ANVIL_C11_R13_OPERATION_20261128_DATA/SRC04/GOLDDUST-SRC04-R8-candidate-20261201")
R = pathlib.Path("/Users/matthewsmith/Desktop/PYAT_PRODUCTION_RUN_20261217")
sys.path.insert(0, str(W))
sys.path.insert(0, str(R / "operator"))

from tools import pyat_src04_original_preparation as g  # noqa: E402
from rawlsing_next.pre553_empirical_objects import ExactRef, canonical_json, exact_ref, semantic_hash  # noqa: E402
from rawlsing_next.pre553_issued_workload import admit, material, operation_jobs  # noqa: E402
from rawlsing_next._pre553_country_preparation import CountryPreparationPin  # noqa: E402
from rawlsing_next.pre553_country_numeric_carrier import CountryWorkloadSession, CountryReceipt  # noqa: E402
from rawlsing_next.pre553_durable_empirical_closure import open_empirical_closure  # noqa: E402
import recorded_response_q103 as rr  # noqa: E402

r5 = None


class PinnedResultUse:
    """Exact local result-use currentness callback, same shape as R5 forge owner."""
    def __init__(self, path, pin):
        self.path = pathlib.Path(path)
        self.pin = pin
        if type(pin) is not str or len(pin) != 64 or any(c not in "0123456789abcdef" for c in pin):
            raise SystemExit("RESULT_USE_PIN_REQUIRED")

    def _read(self):
        raw = self.path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != self.pin:
            raise ValueError("RESULT_USE_FILE_PIN_MISMATCH")
        import os, stat
        st = self.path.stat()
        if not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077:
            raise ValueError("PRIVATE_RESULT_USE_FILE_REQUIRED")
        return json.loads(raw)

    def __call__(self, binding, action):
        doc = self._read()
        return (type(doc) is dict and set(doc) == {"schema", "binding", "operations", "currentness", "issuer", "user_decision_ref", "limits"}
                and doc["schema"] == "PYAT_ORIGINAL_COUNTRY_RESULT_USE@1"
                and canonical_json(doc["binding"]) == canonical_json(binding)
                and type(doc["operations"]) is list and action in doc["operations"]
                and set(doc["operations"]) <= {"LOCAL_RESULT_RETAIN", "LOCAL_RESULT_SERVE"}
                and doc["currentness"] == "CURRENT_GRANTED"
                and doc["issuer"] == "HUMAN_USER_VIA_EXISTING_PYAT_HQ"
                and type(doc["user_decision_ref"]) is str and bool(doc["user_decision_ref"].strip())
                and doc["limits"] == {"export": "DENY", "source_access": "DENY"})


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def _private_write(path, data):
    path = pathlib.Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.exists():
        raise SystemExit(f"REFUSE_OVERWRITE_EXISTING_OUTPUT: {path}")
    path.write_bytes(data if isinstance(data, bytes) else data.encode())
    path.chmod(0o600)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fact_summary(fact):
    out = {
        "ref": fact.ref.as_dict(),
        "typed_state": fact.typed_state,
        "measure_kind": getattr(fact, "measure_kind", None),
        "raw_denominator_support": getattr(fact, "raw_denominator_support", None),
        "raw_numerator_support": getattr(fact, "raw_numerator_support", None),
        "detailed_state_or_reason": getattr(fact, "detailed_state_or_reason", None),
    }
    topo = getattr(fact, "target_topology", None)
    if isinstance(topo, Mapping):
        cells = topo.get("complete_cell_semantic_projection")
        if cells is not None:
            out["cells"] = [
                {"cell": row.get("cell"), "raw_numerator_support": row.get("raw_numerator_support")}
                for row in cells
            ]
        out["target_topology_keys"] = sorted(topo.keys())
    return out


def _query_facts(executed):
    res = executed.result
    outputs = []
    for unit_hash, out in (getattr(res, "outputs_by_unit", None) or {}).items():
        facts = getattr(out, "facts", None)
        if facts is not None:
            outputs.append({
                "unit_hash": unit_hash,
                "query_ref": out.query_ref.as_dict(),
                "source_scope_mode": getattr(out, "source_scope_mode", None),
                "facts": [_fact_summary(f) for f in facts],
            })
    return outputs


def default_paths(root: pathlib.Path, country: int, condition_subset: bool) -> dict[str, pathlib.Path]:
    suffix = "q103_subset" if condition_subset else "q103"
    return {
        "record_dir": root / f"records/c{country}_{suffix}_001",
        "root_dir": root / f"durable/SRC04_c{country}_q103_001",
        "out_receipt": root / f"receipts/SRC04_c{country}_{suffix}_persistence_001.json",
    }


def main():
    global r5
    ap = argparse.ArgumentParser()
    ap.add_argument("--country", type=int, choices=(1, 2, 3, 4, 6, 7, 8), default=8)
    ap.add_argument("--record-dir", type=pathlib.Path, default=None)
    ap.add_argument("--root-dir", type=pathlib.Path, default=None)
    ap.add_argument("--out-receipt", type=pathlib.Path, default=None)
    ap.add_argument("--condition-subset", action="store_true",
                    help="second workload: condition on substantive recorded q103 codes 1-4")
    args = ap.parse_args()
    record_dir_arg, root_dir_arg, out_receipt_arg = args.record_dir, args.root_dir, args.out_receipt
    if args.record_dir is None:
        args.record_dir = default_paths(R, args.country, args.condition_subset)["record_dir"]
    # Load the R5 durable closure implementation before the R5 delivery seam.
    dc_spec = importlib.util.spec_from_file_location(
        "rawlsing_next.pre553_durable_empirical_closure",
        R / "operator/pyat_durable_empirical_closure_r5.py")
    dc = importlib.util.module_from_spec(dc_spec)
    sys.modules[dc_spec.name] = dc
    dc_spec.loader.exec_module(dc)
    r5 = _load("pyat_saved_durable_delivery_r5", R / "operator/pyat_saved_durable_delivery_r5.py")
    inv = _load("src04_r13_investigate", R / "src04_r13_investigate.py")
    cip = inv.cip
    provider = _load("src04_owner_provider", inv.PROVIDER)
    profile, config, pairs = g.load_bound_profile(inv.PROFILE, inv.PROFILE_SHA)
    source_current, bind_retention = provider.bind_construction(
        profile=profile, profile_sha256=inv.PROFILE_SHA, config=config)
    g.require(source_current() is True, "SOURCE_NOT_CURRENT")
    plan_args = argparse.Namespace(
        phase="reopen", profile_file=inv.PROFILE, profile_sha256=inv.PROFILE_SHA,
        partition_plan=inv.PLAN, partition_plan_sha256=inv.PLAN_SHA, partition_key=None,
        private_output=None, pin_file=None, pin_sha256=None, save_receipt_sha256=None)
    entries = {e.partition_key: e for e in g.load_bound_partition_plan(plan_args)}
    key = inv.COUNTRY_KEYS[args.country]
    entry = entries[key]
    carriers, cells = g.authenticate_carrier_roster(
        config, pairs, partition_variable=profile["partition_variable"],
        source_current=source_current, collect_native_keys=True)
    keys = g._retained_native_keys(config, cells, source_current=source_current)
    del cells
    selected = carriers[key]
    path, receipt, ordinals = selected
    entry.country = hashlib.sha256(entry.partition_key.encode("utf8")).hexdigest()
    g.require(type(receipt) is CountryReceipt and receipt.country_key == key, "COUNTRY_RECEIPT_MISMATCH")
    projection = g._project_retained_country_with_keys(config, selected, keys, source_current=source_current)
    prep_path = entry.private_output / f"{config.source_id}-country-{entry.country}.headers.gz"
    old_prepare = g.checked_json(entry.private_output / "prepare.receipt.json", entry.save_receipt_sha256)
    pin = CountryPreparationPin(**g.checked_json(entry.pin_file, entry.pin_sha256))
    identity = inv.held_preparation_identity(
        old_prepare, pin, country=entry.country, receipt=receipt, pin_sha=entry.pin_sha256)
    retention_current = bind_retention(
        receipt=receipt, projection=projection, preparation_path=prep_path.resolve(),
        pin_path=entry.pin_file.resolve())
    g.require(retention_current() is True, "RETENTION_NOT_CURRENT")

    issue = json.loads((args.record_dir / "issuance_receipt.json").read_text())
    packet_path = args.record_dir / "issued_packet.json"
    record_path = args.record_dir / "issued_workload_record.json"
    if _sha(packet_path) != issue["issued_packet_sha256"] or _sha(record_path) != issue["issued_workload_record_sha256"]:
        raise SystemExit("ISSUED_FILE_SHA_MISMATCH")
    workload, resolver, wave = cip.load_packet(
        packet_path, issue["issued_packet_sha256"], record_path,
        issue["issued_workload_record_sha256"], projection=projection,
        physical_receipt=receipt, release_identity=identity,
        host=issue["host"], purpose=issue["purpose"])
    record = admit(workload, resolver, host=issue["host"], purpose=issue["purpose"],
                   allow_test_only=False, expected_wave=wave)
    plan = rr.plan_from_workload(workload)
    if plan is None:
        raise SystemExit("RECORDED_PLAN_MISSING_FROM_WORKLOAD")
    condition_subset = bool(plan.get("condition_raw_codes"))
    if int(plan.get("country", -1)) != args.country:
        raise SystemExit("ISSUED_PLAN_COUNTRY_MISMATCH")
    defaults = default_paths(R, args.country, condition_subset)
    if root_dir_arg is None:
        args.root_dir = defaults["root_dir"]
    if out_receipt_arg is None:
        args.out_receipt = defaults["out_receipt"]
    if condition_subset:
        recipe_id = f"SRC04_R13_C{args.country}_Q103_RECORDED_RESPONSE_CONDITIONAL_SUBSET_1_4@1"
    else:
        recipe_id = f"SRC04_R13_C{args.country}_Q103_RECORDED_RESPONSE_UNARY@1"
    recipe_binding = {
        "tranche_sha256": semantic_hash({
            "schema": "SRC04_R13_PRINCIPAL_AUTHORIZED_RECORDED_RESPONSE_TRANCHE@1",
            "principal_decision_ref": issue["principal_decision_ref"],
            "release": identity.as_dict(),
            "recipe_id": recipe_id,
            "recipe_sha256": plan["plan_sha256"],
        }),
        "recipe_id": recipe_id,
        "recipe_sha256": plan["plan_sha256"],
    }
    root_dir = args.root_dir.resolve()
    root_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    binding = {
        "country": r5._country_binding(record, workload, identity.release_ref, receipt),
        "result_store_root": str(root_dir),
        "recipe": recipe_binding,
    }
    use_doc = {
        "schema": "PYAT_ORIGINAL_COUNTRY_RESULT_USE@1",
        "binding": binding,
        "operations": ["LOCAL_RESULT_RETAIN", "LOCAL_RESULT_SERVE"],
        "currentness": "CURRENT_GRANTED",
        "issuer": "HUMAN_USER_VIA_EXISTING_PYAT_HQ",
        "user_decision_ref": "dfc2446f3576817adbb173852e640bd981e13a34/PRINCIPAL_DECISION_SRC04_R13_20261217",
        "limits": {"export": "DENY", "source_access": "DENY"},
    }
    use_path = args.record_dir / "result_use_record.json"
    use_data = (json.dumps(use_doc, indent=2, sort_keys=True) + "\n").encode("utf-8")
    use_sha = hashlib.sha256(use_data).hexdigest()
    if use_path.exists():
        if use_path.read_bytes() != use_data:
            raise SystemExit("REFUSE_DIFFERENT_EXISTING_RESULT_USE_RECORD")
        use_path.chmod(0o600)
    else:
        _private_write(use_path, use_data)
    use = PinnedResultUse(use_path, use_sha)
    if not use(binding, "LOCAL_RESULT_RETAIN") or not use(binding, "LOCAL_RESULT_SERVE"):
        raise SystemExit("RESULT_USE_RECORD_NOT_CURRENT")

    with CountryWorkloadSession(path, receipt, require_current=source_current,
            preparation_path=prep_path, preparation_pin=pin, original_wave=wave,
            require_preparation_retention=retention_current,
            omit_preparation_group_plane=True, omit_preparation_occurrence_plane=True) as session:
        original_repository = session._repository
        def patched_repository(source, proj, authorities, _plan=plan, _orig=original_repository):
            repo, release = _orig(source, proj, authorities)
            rr.inject_recorded_index(repo, release, proj, _plan,
                                     catalog_authorities=workload.catalog.authorities)
            return repo, release
        session._repository = patched_repository
        t = time.monotonic()
        executed = session.execute(workload, resolver, host=issue["host"], purpose=issue["purpose"])
        exec_seconds = time.monotonic() - t
        session._repository = original_repository
        g.require(executed.release_identity == identity, "FRESH_EXECUTION_IDENTITY_DRIFT")
        facts = _query_facts(executed)
        pub = r5.publish_executed_original_country(
            executed, workload, resolver, host=issue["host"], purpose=issue["purpose"],
            country_receipt=receipt, root_dir=root_dir, recipe_binding=recipe_binding,
            original_delivery_current=use)
        publication = {
            "receipt": pub.receipt.as_dict(),
            "execution_seconds": exec_seconds,
            "publication_seconds": pub.publication_seconds,
            "batch_census": pub.batch_census,
            "complete": pub.complete,
            "release_identity": pub.release_identity.as_dict(),
        }
        # Cold full closure verification without source.
        reopened = open_empirical_closure(pub.receipt.root_path, expected_root=pub.receipt.root_identity)
        # Cold real S04 consumer through the R5 selected-country path.
        selected_reads = r5.read_country_s04_selected(
            pub.receipt.root_path, expected_root=pub.receipt.root_identity,
            expected_release_ref=identity.release_ref, country_receipt=receipt,
            workload=workload, resolver=resolver, host=issue["host"], purpose=issue["purpose"],
            requests=((plan["plan_ref"] if False else workload.requests[0].query_ref, None),),
            original_delivery_current=use, recipe_binding=recipe_binding)
        s04 = {
            "root_identity": selected_reads.root_identity,
            "selected_unit_hashes": list(selected_reads.selected_unit_hashes),
            "blobs_read": selected_reads.blobs_read,
            "verification_scope": selected_reads.verification_scope,
            "reads": [
                {
                    "knowledge_ref": r.first_consumer.knowledge.ref.as_dict(),
                    "observation_ref": r.observation_scope.ref.as_dict(),
                    "receipt_ref": r.first_consumer.receipt.ref.as_dict(),
                } for r in selected_reads.reads
            ],
        }
    prior_receipt_path = R / f"receipts/SRC04_c{args.country}_q103_investigation_001.json"
    out = {
        "schema": "SRC04_R13_Q103_PERSISTED_PRODUCT@1",
        "country": args.country,
        "host": issue["host"],
        "purpose": issue["purpose"],
        "principal_decision_ref": issue["principal_decision_ref"],
        "issued_record_sha256": issue["issued_workload_record_sha256"],
        "issued_packet_sha256": issue["issued_packet_sha256"],
        "plan_sha256": plan["plan_sha256"],
        "recipe_binding": recipe_binding,
        "result_use_record_path": str(use_path),
        "result_use_record_sha256": use_sha,
        "facts": facts,
        "durable_publication": publication,
        "reopen": {
            "root_identity": reopened.root_identity,
            "closure_identity": reopened.closure_identity,
            "manifest_verified": True,
            "source_opened": False,
        },
        "s04_consumer": s04,
    }
    if prior_receipt_path.exists():
        out["runtime_only_prior_receipt"] = str(prior_receipt_path.relative_to(R))
    _private_write(args.out_receipt, json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "status": "FRESH_PRODUCT_PERSISTED_REOPENED_AND_S04_CONSUMED",
        "country": args.country,
        "fact_count": sum(len(q["facts"]) for q in facts),
        "query_ref": facts[0]["query_ref"] if facts else None,
        "denominator": facts[0]["facts"][0]["raw_denominator_support"] if facts and facts[0]["facts"] else None,
        "cells": facts[0]["facts"][0].get("cells") if facts and facts[0]["facts"] else None,
        "closure_path": pub.receipt.root_path,
        "root_identity": pub.receipt.root_identity,
        "s04_knowledge_ref": s04["reads"][0]["knowledge_ref"] if s04["reads"] else None,
        "s04_observation_ref": s04["reads"][0]["observation_ref"] if s04["reads"] else None,
        "persistence_receipt": str(args.out_receipt),
        "persistence_receipt_sha256": _sha(args.out_receipt) if args.out_receipt.exists() else None,
    }))


if __name__ == "__main__":
    main()
