#!/usr/bin/env python3
"""Read-only cold reopen of the retained SRC04 R13 country preparations.

Uses the exact R13 incumbent functions and the independently selected owner
provider/digests. The packaged CLI refused only at INSUFFICIENT_DISK_RESERVE
(8 GiB write reserve) after preflight; a reopen with existing pinned receipts
writes no new preparation bytes. This driver keeps every other native check.
"""
from __future__ import annotations

import argparse
import os
import dataclasses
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

from tools import pyat_src04_original_preparation as g
from rawlsing_next.pre553_country_numeric_carrier import prepare_country_release
from rawlsing_next._pre553_country_preparation import CountryPreparationPin

def explicit_or_env_path(value, env_name):
    if value is not None:
        return pathlib.Path(value)
    return _required_path(env_name)


PROFILE_SHA = "49f153aab25362444b78a2ddaa97664f88819e9b4f1185ed4d0b66b08d368bd4"
PLAN = P / "owner-derived-plans/reopen-1e7aed3a9891a68145b52250b8e465540b4632efa99b675a14e0098aede6ad02.json"
PLAN_SHA = "1e7aed3a9891a68145b52250b8e465540b4632efa99b675a14e0098aede6ad02"
PROVIDER = P / "provider/SRC04_owner_provider.py"
PROVIDER_SHA = "5090e37e9a1715cb9d1316e9152d57565a96d438118d7a54ebde83bfacacd50f"
HEAD = "eded4c7d038b1474e7c8994ecfa70aa043b038a8"


def digest(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--out-receipt", type=pathlib.Path, default=None)
    args = ap.parse_args()
    out_receipt = explicit_or_env_path(args.out_receipt, "PYAT_REOPEN_VERIFY_RECEIPT")
    assert g.digest(PROVIDER) == PROVIDER_SHA
    entry_bytes = (W / "tools/pyat_src04_original_preparation.py").read_bytes()
    entry_blob = hashlib.sha1(b"blob " + str(len(entry_bytes)).encode() + b"\0" + entry_bytes).hexdigest()
    assert entry_blob == "cf513337dfabb6ace13ac193a01a99883403f001"
    spec = importlib.util.spec_from_file_location("src04_owner_provider", PROVIDER)
    provider = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = provider
    spec.loader.exec_module(provider)
    profile, config, pairs = g.load_bound_profile(P / "inputs/SRC04.bound-profile.candidate.json", PROFILE_SHA)
    source_current, bind_retention = provider.bind_construction(profile=profile, profile_sha256=PROFILE_SHA, config=config)
    assert source_current() is True
    plan_args = argparse.Namespace(
        phase="reopen", profile_file=P / "inputs/SRC04.bound-profile.candidate.json",
        profile_sha256=PROFILE_SHA, partition_plan=PLAN, partition_plan_sha256=PLAN_SHA,
        partition_key=None, private_output=None, pin_file=None, pin_sha256=None,
        save_receipt_sha256=None,
    )
    entries = g.load_bound_partition_plan(plan_args)
    if args.limit is not None:
        entries = entries[: args.limit]
    carriers, cells = g.authenticate_carrier_roster(
        config, pairs, partition_variable=profile["partition_variable"],
        source_current=source_current, collect_native_keys=True,
    )
    keys = g._retained_native_keys(config, cells, source_current=source_current)
    del cells
    out = {
        "schema": "PYAT_PRODUCTION_SRC04_COUNTRY_REOPEN_VERIFY@1",
        "code_head": HEAD,
        "profile_sha256": PROFILE_SHA,
        "plan_sha256": PLAN_SHA,
        "provider_sha256": PROVIDER_SHA,
        "source_id": config.source_id,
        "source_sha256": config.active_source_sha256,
        "partitions_authenticated": len(carriers),
        "rows": sum(r.country_rows for _, r, _ in carriers.values()),
        "countries": [],
    }
    for entry in entries:
        selected = carriers[entry.partition_key]
        path, receipt, ordinals = selected
        entry.country = hashlib.sha256(entry.partition_key.encode("utf8")).hexdigest()
        t0 = time.monotonic()
        projection = g._project_retained_country_with_keys(config, selected, keys, source_current=source_current)
        prep_path = entry.private_output / f"{config.source_id}-country-{entry.country}.headers.gz"
        old_prepare = g.checked_json(entry.private_output / "prepare.receipt.json", entry.save_receipt_sha256)
        pin = CountryPreparationPin(**g.checked_json(entry.pin_file, entry.pin_sha256))
        old_reopen = g.checked_json(entry.private_output / "reopen.receipt.json", entry.reopen_receipt_sha256)
        retention_current = bind_retention(
            receipt=receipt, projection=projection,
            preparation_path=prep_path.resolve(), pin_path=entry.pin_file.resolve(),
        )
        assert retention_current() is True
        before = (pathlib.Path(entry.private_output / "reopen.receipt.json").stat().st_mtime_ns,
                  pathlib.Path(entry.private_output / "prepare.receipt.json").stat().st_mtime_ns,
                  prep_path.stat().st_mtime_ns)
        identity, produced = prepare_country_release(
            path, receipt, projection,
            require_source_current=source_current,
            require_preparation_current=retention_current,
            preparation_path=prep_path, preparation_pin=pin,
        )
        assert produced == pin
        assert old_prepare["release_identity"] == identity.as_dict()
        assert old_prepare["physical_sha256"] == receipt.sha256
        assert old_prepare["preparation_sha256"] == produced.artifact_sha256
        assert all(old_reopen.get(k) == old_prepare.get(k) for k in (
            "country", "physical_sha256", "physical_bytes", "preparation_sha256",
            "preparation_bytes", "pin_sha256", "pin_bytes", "routing_proof_present",
            "release_identity"))
        after = (pathlib.Path(entry.private_output / "reopen.receipt.json").stat().st_mtime_ns,
                 pathlib.Path(entry.private_output / "prepare.receipt.json").stat().st_mtime_ns,
                 prep_path.stat().st_mtime_ns)
        assert before == after, "read-only reopen changed retained artifact mtimes"
        row = {
            "country": entry.country,
            "physical_sha256": receipt.sha256,
            "physical_bytes": receipt.bytes,
            "country_rows": receipt.country_rows,
            "preparation_sha256": produced.artifact_sha256,
            "preparation_bytes": produced.artifact_bytes,
            "pin_sha256": entry.pin_sha256,
            "prepare_receipt_sha256": entry.save_receipt_sha256,
            "reopen_receipt_sha256": entry.reopen_receipt_sha256,
            "release_identity": identity.as_dict(),
            "seconds": round(time.monotonic() - t0, 3),
            "retained_files_unchanged": True,
        }
        out["countries"].append(row)
        print(json.dumps({"country": entry.country, "seconds": row["seconds"],
                          "release": identity.release_ref.content_hash,
                          "replay": identity.replay_ref.content_hash}), flush=True)
    assert source_current() is True
    target = out_receipt
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    target.chmod(0o600)
    print(json.dumps({"status": "ALL_REOPEN_VERIFIED", "countries": len(out["countries"]),
                      "receipt": str(target), "receipt_sha256": digest(target)}))


if __name__ == "__main__":
    main()
