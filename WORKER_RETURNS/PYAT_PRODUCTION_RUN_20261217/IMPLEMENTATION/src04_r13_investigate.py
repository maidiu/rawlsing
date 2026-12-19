#!/usr/bin/env python3
"""R13 bound-profile adapter for the existing R5 original-country investigate path.

Consumes independently issued PYAT_COUNTRY_EXISTING_ISSUED_ENVELOPE@1 packets
and current IssuedWorkloadRecord files, authenticates the retained country
preparation and executes existing CountryWorkloadSession/execute_issued_workload.
It mints no authority. With no issued packets it refuses truthfully.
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
from rawlsing_next.pre553_empirical_objects import canonical_json  # noqa: E402
from rawlsing_next._pre553_country_preparation import CountryPreparationPin, _abi  # noqa: E402
from rawlsing_next.pre553_durable_empirical_closure import ReleaseIdentity  # noqa: E402


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


cip = _load("tools.pyat_country_issued_packet", R / "operator/pyat_country_issued_packet_r5.py")
rr = _load("recorded_response_q103", R / "operator/recorded_response_q103.py")

PROFILE = P / "inputs/SRC04.bound-profile.candidate.json"
PROFILE_SHA = "49f153aab25362444b78a2ddaa97664f88819e9b4f1185ed4d0b66b08d368bd4"
PLAN = P / "owner-derived-plans/reopen-1e7aed3a9891a68145b52250b8e465540b4632efa99b675a14e0098aede6ad02.json"
PLAN_SHA = "1e7aed3a9891a68145b52250b8e465540b4632efa99b675a14e0098aede6ad02"
PROVIDER = P / "provider/SRC04_owner_provider.py"
PROVIDER_SHA = "5090e37e9a1715cb9d1316e9152d57565a96d438118d7a54ebde83bfacacd50f"
COUNTRY_KEYS = {
    1: '{"bits":"3ff0000000000000","t":"float64_finite"}',
    2: '{"bits":"4000000000000000","t":"float64_finite"}',
    3: '{"bits":"4008000000000000","t":"float64_finite"}',
    4: '{"bits":"4010000000000000","t":"float64_finite"}',
    6: '{"bits":"4018000000000000","t":"float64_finite"}',
    7: '{"bits":"401c000000000000","t":"float64_finite"}',
    8: '{"bits":"4020000000000000","t":"float64_finite"}',
}


def held_preparation_identity(old, pin, *, country, receipt, pin_sha):
    g.require(type(old) is dict and old.get("phase") == "I02_PREPARE_EXECUTED__NO_INVESTIGATION"
              and old.get("investigation_executed") is False
              and old.get("country") == country
              and old.get("physical_sha256") == receipt.sha256
              and old.get("physical_bytes") == receipt.bytes
              and old.get("preparation_sha256") == pin.artifact_sha256
              and old.get("preparation_bytes") == pin.artifact_bytes
              and old.get("pin_sha256") == pin_sha
              and pin.owner_abi == _abi(),
              "HELD_PREPARATION_RECEIPT_MISMATCH")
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


def investigate_prepared(path, receipt, preparation, pin, identity, cases, *, host, purpose,
                         source_current, retention_current, on_result):
    from rawlsing_next.pre553_country_numeric_carrier import CountryWorkloadSession
    g.require(bool(cases) and callable(on_result), "ISSUED_INVESTIGATION_REQUIRED")
    wave = cases[0][2]
    g.require(all(w == wave for _, _, w in cases), "ISSUED_WAVE_DRIFT")
    with CountryWorkloadSession(path, receipt, require_current=source_current,
            preparation_path=preparation, preparation_pin=pin,
            original_wave=wave, require_preparation_retention=retention_current,
            omit_preparation_group_plane=True, omit_preparation_occurrence_plane=True) as session:
        original_repository = session._repository
        for workload, resolver, _ in cases:
            plan = rr.plan_from_workload(workload)
            if plan is not None:
                def patched_repository(source, projection, authorities, _plan=plan, _orig=original_repository):
                    repo, release = _orig(source, projection, authorities)
                    rr.inject_recorded_index(repo, release, projection, _plan,
                                             catalog_authorities=workload.catalog.authorities)
                    return repo, release
                session._repository = patched_repository
            else:
                session._repository = original_repository
            t = time.monotonic()
            executed = session.execute(workload, resolver, host=host, purpose=purpose)
            session._repository = original_repository
            g.require(executed.release_identity == identity and session.preparation_pin == pin,
                      "INVESTIGATIVE_RESTORE_IDENTITY_DRIFT")
            g.require(retention_current() is True and source_current() is True,
                      "INVESTIGATIVE_CUSTODY_CHANGED")
            on_result(executed, time.monotonic() - t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--country", type=int, choices=sorted(COUNTRY_KEYS), default=8)
    ap.add_argument("--workload-purpose", required=True)
    ap.add_argument("--issued-packet", action="append", default=[])
    ap.add_argument("--issued-packet-sha256", action="append", default=[])
    ap.add_argument("--issued-decision", action="append", default=[])
    ap.add_argument("--issued-decision-sha256", action="append", default=[])
    ap.add_argument("--output", type=pathlib.Path)
    args = ap.parse_args()
    n = len(args.issued_packet)
    g.require((n > 0) and n == len(args.issued_packet_sha256) == len(args.issued_decision)
              == len(args.issued_decision_sha256),
              "HOLD_EXACT_INDEPENDENT_ISSUED_PACKET_AND_CURRENT_DECISION_REQUIRED")
    g.require(g.digest(PROVIDER) == PROVIDER_SHA, "SRC04_PROVIDER_SHA_MISMATCH")
    spec = importlib.util.spec_from_file_location("src04_owner_provider", PROVIDER)
    provider = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = provider
    spec.loader.exec_module(provider)
    profile, config, pairs = g.load_bound_profile(PROFILE, PROFILE_SHA)
    source_current, bind_retention = provider.bind_construction(profile=profile, profile_sha256=PROFILE_SHA, config=config)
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
        source_current=source_current, collect_native_keys=True,
    )
    keys = g._retained_native_keys(config, cells, source_current=source_current)
    del cells
    selected = carriers[key]
    path, receipt, ordinals = selected
    entry.country = hashlib.sha256(entry.partition_key.encode("utf8")).hexdigest()
    projection = g._project_retained_country_with_keys(config, selected, keys, source_current=source_current)
    prep_path = entry.private_output / f"{config.source_id}-country-{entry.country}.headers.gz"
    old_prepare = g.checked_json(entry.private_output / "prepare.receipt.json", entry.save_receipt_sha256)
    pin = CountryPreparationPin(**g.checked_json(entry.pin_file, entry.pin_sha256))
    identity = held_preparation_identity(
        old_prepare, pin, country=entry.country, receipt=receipt, pin_sha=entry.pin_sha256,
    )
    retention_current = bind_retention(
        receipt=receipt, projection=projection,
        preparation_path=prep_path.resolve(), pin_path=entry.pin_file.resolve(),
    )
    g.require(retention_current() is True, "RETENTION_NOT_CURRENT")
    host = "USER_LOCAL_MAC"
    cases = tuple(
        cip.load_packet(p, ps, d, ds, projection=projection, physical_receipt=receipt,
                        release_identity=identity, host=host, purpose=args.workload_purpose)
        for p, ps, d, ds in zip(args.issued_packet, args.issued_packet_sha256,
                                args.issued_decision, args.issued_decision_sha256)
    )
    g.require(all(w.atlas_id == "SRC04" for _, _, w in cases), "EXACT_SRC04_WAVE_REQUIRED")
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
                          "country": args.country, **row}), flush=True)

    investigate_prepared(path, receipt, prep_path, pin, identity, cases,
                         host=host, purpose=args.workload_purpose,
                         source_current=source_current, retention_current=retention_current,
                         on_result=report)
    out = {
        "schema": "PYAT_SRC04_R13_ORIGINAL_INVESTIGATION_EXECUTION@1",
        "source_id": "SRC04", "country": args.country, "country_key": key,
        "country_key_sha256": entry.country, "physical_sha256": receipt.sha256,
        "preparation_sha256": pin.artifact_sha256, "release_identity": identity.as_dict(),
        "projection_identity": projection.cache_identity, "workload_purpose": args.workload_purpose,
        "packets": n, "results": results,
        "empirical_output_persisted": False,
    }
    if args.output is not None:
        args.output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if args.output.exists():
            raise SystemExit("REFUSE_OVERWRITE_EXISTING_OUTPUT")
        args.output.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
        args.output.chmod(0o600)
        out["output_sha256"] = hashlib.sha256(args.output.read_bytes()).hexdigest()
    print(json.dumps({"status": "INVESTIGATION_EXECUTED_RUNTIME_ONLY", "country": args.country,
                      "units": sum(r["unit_count"] for r in results),
                      "full_coverage": all(r["full_coverage"] for r in results),
                      "output": str(args.output) if args.output else None,
                      "output_sha256": out.get("output_sha256")}), flush=True)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        print(json.dumps({"status": "REFUSED", "error_type": type(exc).__name__, "reason": str(exc)}))
        raise SystemExit(2)
