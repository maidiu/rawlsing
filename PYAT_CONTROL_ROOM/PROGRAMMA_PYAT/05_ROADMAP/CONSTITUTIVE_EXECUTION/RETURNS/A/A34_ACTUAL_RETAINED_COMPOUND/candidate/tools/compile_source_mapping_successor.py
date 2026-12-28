#!/usr/bin/env python3
"""Emit one versioned source-configuration mapping successor.

The tool is deliberately source-free.  It reads only a serialized R157 source
configuration and a native codebook CSV, validates both under the caller's
exact pins, compiles declared native missing-state bindings, and writes the
successor and its derivation record to a new private path.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any, Sequence

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from rawlsing_next.pre553_r157_projection_adapter import (  # noqa: E402
    canonical_config_hash,
    validate_source_config,
)
from rawlsing_next.pre553_source_mapping_metadata import (  # noqa: E402
    CompiledMappingSuccessor,
    apply_carrier_coordinate_holds,
    compile_source_mapping_successor,
    compile_received_od,
    verify_received_od_projection,
    verify_effective_od_local_binding,
    reconcile_ownership_memberships,
    serialize_source_config,
)


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_codebook(path: Path) -> tuple[list[dict[str, Any]], str]:
    raw = path.read_bytes()
    csv.field_size_limit(100_000_000)
    text = raw.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text), strict=True)
    headers = reader.fieldnames
    if (not headers or any(not name or not name.strip() for name in headers)
            or len(headers) != len(set(headers)) or "var_name" not in headers):
        raise SystemExit("CODEBOOK_CSV_HEADERS_INVALID_OR_DUPLICATE")
    rows = []
    for row in reader:
        if None in row or any(value is None for value in row.values()):
            raise SystemExit(f"CODEBOOK_CSV_ROW_WIDTH_CONFLICT: line {reader.line_num}")
        rows.append(dict(row))
    return rows, _sha256_bytes(raw)


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary_path = Path(temporary)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary_path, 0o600)
        os.replace(temporary_path, path)
    except BaseException:
        temporary_path.unlink(missing_ok=True)
        raise


def _public_summary(result: CompiledMappingSuccessor) -> dict[str, Any]:
    derivation = result.derivation
    return {
        "schema": "PYAT_SOURCE_MAPPING_SUCCESSOR_EMISSION@1.0.0",
        "compiler_id": derivation["compiler_id"],
        "mapping_compilation_id": derivation["mapping_compilation_id"],
        "source_id": derivation["source"]["source_id"],
        "source_sha256": derivation["source"]["source_sha256"],
        "parent_config_file_sha256": derivation["parent"]["file_sha256"],
        "parent_config_canonical_sha256": derivation["parent"]["canonical_sha256"],
        "codebook_sha256": derivation["codebook"]["sha256"],
        "successor_config_revision": derivation["successor"]["config_revision"],
        "successor_config_file_sha256": derivation["successor"]["file_sha256"],
        "successor_config_canonical_sha256": derivation["successor"]["canonical_sha256"],
        "totals": derivation["totals"],
        "unresolved_policy": derivation["unresolved_policy"],
        "authority_expansion": False,
        "source_reopened": False,
        "respondent_records_emitted": False,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--codebook", type=Path)
    mode.add_argument("--received-od", type=Path)
    parser.add_argument("--expected-inheritance-sha256")
    parser.add_argument("--expected-receipt-id")
    parser.add_argument("--expected-receipt-artifact-sha256")
    parser.add_argument("--received-od-incidence-parent", type=Path)
    parser.add_argument("--expected-incidence-parent-file-sha256")
    mode.add_argument("--coordinate-hold-report", type=Path,
                      help="Apply a separately pinned whole-source physical binding report")
    parser.add_argument("--expected-coordinate-hold-report-sha256")
    parser.add_argument("--expected-receipt-set-sha256")
    parser.add_argument("--allow-partial-coordinate-holds", action="store_true",
                        help="Diagnostic only: emit with explicit unconsumed report slots")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--derivation-out", type=Path, default=None)
    parser.add_argument("--expected-config-file-sha256", default=None)
    parser.add_argument("--expected-config-canonical-sha256", default=None)
    parser.add_argument("--expected-source-id", default=None)
    parser.add_argument("--expected-source-sha256", default=None)
    parser.add_argument("--expected-codebook-sha256", default=None)
    parser.add_argument("--expected-codebook-source", default=None)
    parser.add_argument("--expected-codebook-wave", default=None)
    parser.add_argument("--parent-commit", default=None)
    parser.add_argument("--ownership-bridge", type=Path, default=None,
                        help="Require exact emitting-family membership parity before output")
    parser.add_argument("--ownership-bridge-sha256", default=None)
    parser.add_argument("--replace", action="store_true")
    args = parser.parse_args(argv)
    if (args.ownership_bridge is None) != (args.ownership_bridge_sha256 is None):
        raise SystemExit("OWNERSHIP_BRIDGE_AND_INDEPENDENT_PIN_REQUIRED")
    config_path = args.config.absolute()
    codebook_path = args.codebook.absolute() if args.codebook is not None else None
    out_path = args.out.absolute()
    derivation_path = (args.derivation_out or out_path.with_suffix(out_path.suffix + ".derivation.json")).absolute()
    inputs = (config_path, codebook_path, args.ownership_bridge, args.coordinate_hold_report, args.received_od, args.received_od_incidence_parent)
    input_paths = {path.resolve() for path in inputs if path is not None}
    if out_path.resolve() in input_paths or derivation_path.resolve() in input_paths:
        raise SystemExit("successor output must not overwrite any input")
    if out_path.resolve() == derivation_path.resolve():
        raise SystemExit("successor and derivation outputs must differ")
    if not args.replace:
        for path in (out_path, derivation_path):
            if path.exists():
                raise SystemExit(f"refusing to replace existing output without --replace: {path}")
    parent_raw = config_path.read_bytes()
    parent_sha = _sha256_bytes(parent_raw)
    if args.expected_config_file_sha256 is not None and parent_sha != args.expected_config_file_sha256:
        raise SystemExit("PARENT_CONFIG_FILE_PIN_MISMATCH")
    parent = json.loads(parent_raw)
    validate_source_config(parent)
    actual_canonical = canonical_config_hash(parent)
    if args.expected_config_canonical_sha256 is not None and actual_canonical != args.expected_config_canonical_sha256:
        raise SystemExit("PARENT_CONFIG_CANONICAL_PIN_MISMATCH")
    if args.ownership_bridge is not None:
        audit = reconcile_ownership_memberships(
            parent, args.ownership_bridge.read_bytes(),
            expected_bridge_sha256=args.ownership_bridge_sha256)
        if not audit["emitting_memberships_match"]:
            print(json.dumps(audit, sort_keys=True), file=sys.stderr)
            raise SystemExit("OWNERSHIP_EMITTING_MEMBERSHIP_MISMATCH")
    od_pins = (args.expected_inheritance_sha256, args.expected_receipt_id,
               args.expected_receipt_artifact_sha256, args.received_od_incidence_parent,
               args.expected_incidence_parent_file_sha256)
    if args.received_od is None and any(od_pins):
        raise SystemExit("RECEIVED_OD_OPTIONS_REQUIRE_INPUT")
    if args.received_od is not None:
        if not all((*od_pins, args.expected_config_file_sha256,
                    args.expected_config_canonical_sha256, args.expected_source_sha256,
                    args.expected_codebook_sha256)):
            raise SystemExit("RECEIVED_OD_REQUIRES_ALL_INDEPENDENT_PINS")
        if any((args.expected_coordinate_hold_report_sha256, args.expected_receipt_set_sha256,
                args.allow_partial_coordinate_holds)):
            raise SystemExit("COORDINATE_HOLD_OPTIONS_REQUIRE_REPORT")
        if args.expected_source_id is not None and parent["identity"]["source_id"] != args.expected_source_id:
            raise SystemExit("SOURCE_ID_PIN_MISMATCH")
        inheritance_raw = args.received_od.read_bytes()
        result = compile_received_od(parent, inheritance_raw,
            expected_parent_canonical_sha256=args.expected_config_canonical_sha256,
            expected_source_sha256=args.expected_source_sha256,
            expected_inheritance_sha256=args.expected_inheritance_sha256,
            expected_receipt_id=args.expected_receipt_id,
            expected_receipt_artifact_sha256=args.expected_receipt_artifact_sha256,
            expected_documentary_codebook_sha256=args.expected_codebook_sha256)
        document = result.pop("document")
        validate_source_config(document)
        incidence_raw = args.received_od_incidence_parent.read_bytes()
        if _sha256_bytes(incidence_raw) != args.expected_incidence_parent_file_sha256:
            raise SystemExit("RECEIVED_OD_INDEPENDENT_INCIDENCE_PARENT_PIN_MISMATCH")
        incidence = json.loads(incidence_raw)
        validate_source_config(incidence)
        extraction = json.loads(inheritance_raw)
        guard = verify_effective_od_local_binding(document, extraction,
            expected_extraction_sha256=canonical_config_hash(extraction),
            expected_config_sha256=canonical_config_hash(document),
            expected_source_sha256=args.expected_source_sha256,
            parent_document=incidence, expected_parent_sha256=canonical_config_hash(incidence),
            expected_input_sha256=args.expected_inheritance_sha256)
        verify_received_od_projection(document)
        result["independent_incidence_parent_file_sha256"] = args.expected_incidence_parent_file_sha256
        result["consumer_guard"] = guard
        emitted = serialize_source_config(document)
        receipt = {**result, "parent_file_sha256": parent_sha,
            "successor_file_sha256": _sha256_bytes(emitted),
            "successor_canonical_sha256": canonical_config_hash(document),
            "input_sha256": args.expected_inheritance_sha256,
            "source_reopened": False, "respondent_records_emitted": False}
        _atomic_write(out_path, emitted)
        _atomic_write(derivation_path, (json.dumps(receipt, sort_keys=True, indent=2)+"\n").encode())
        print(json.dumps(receipt, sort_keys=True))
        return 0
    if args.coordinate_hold_report is not None:
        if not all((args.expected_config_file_sha256, args.expected_config_canonical_sha256,
                    args.expected_coordinate_hold_report_sha256, args.expected_receipt_set_sha256)):
            raise SystemExit("COORDINATE_HOLD_APPLICATION_REQUIRES_ALL_INDEPENDENT_PINS")
        if any((args.expected_codebook_sha256, args.expected_codebook_source, args.expected_codebook_wave)):
            raise SystemExit("CODEBOOK_OPTIONS_NOT_APPLICABLE_TO_COORDINATE_HOLD_APPLICATION")
        if args.expected_source_id is not None and parent["identity"]["source_id"] != args.expected_source_id:
            raise SystemExit("SOURCE_ID_PIN_MISMATCH")
        if args.expected_source_sha256 is not None and parent["binding"]["source_sha256"] != args.expected_source_sha256:
            raise SystemExit("SOURCE_SHA_PIN_MISMATCH")
        raw_report = args.coordinate_hold_report.read_bytes()
        result = apply_carrier_coordinate_holds(
            parent, json.loads(raw_report), expected_config_sha256=args.expected_config_canonical_sha256,
            expected_report_sha256=args.expected_coordinate_hold_report_sha256,
            expected_receipts_sha256=args.expected_receipt_set_sha256)
        document = result.pop("document")
        if result["unconsumed_slots"] and not args.allow_partial_coordinate_holds:
            print(json.dumps(result, sort_keys=True), file=sys.stderr)
            raise SystemExit("COORDINATE_HOLD_REPORT_HAS_UNQUALIFIED_OR_UNCONSUMED_SLOTS")
        validate_source_config(document)
        emitted = serialize_source_config(document)
        receipt = {"schema": "PYAT_COORDINATE_PHYSICAL_HOLD_APPLICATION@1.0.0",
                   "source_id": document["identity"]["source_id"],
                   "source_sha256": document["binding"]["source_sha256"],
                   "parent_file_sha256": parent_sha,
                   "parent_canonical_sha256": actual_canonical,
                   "report_file_sha256": _sha256_bytes(raw_report),
                   "report_canonical_sha256": args.expected_coordinate_hold_report_sha256,
                   "receipt_set_sha256": args.expected_receipt_set_sha256,
                   "successor_file_sha256": _sha256_bytes(emitted),
                   "successor_canonical_sha256": canonical_config_hash(document),
                   "partial_diagnostic": bool(result["unconsumed_slots"]),
                   "source_reopened": False, "respondent_records_emitted": False, **result}
        _atomic_write(out_path, emitted)
        _atomic_write(derivation_path, (json.dumps(receipt, indent=2, sort_keys=True,
                      ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8"))
        print(json.dumps(receipt, sort_keys=True))
        return 0
    if args.expected_coordinate_hold_report_sha256 is not None or args.expected_receipt_set_sha256 is not None or args.allow_partial_coordinate_holds:
        raise SystemExit("COORDINATE_HOLD_OPTIONS_REQUIRE_REPORT")
    rows, codebook_sha = _read_codebook(codebook_path)
    if args.expected_codebook_sha256 is not None and codebook_sha != args.expected_codebook_sha256:
        raise SystemExit("CODEBOOK_SHA_PIN_MISMATCH")
    result = compile_source_mapping_successor(
        parent,
        rows,
        codebook_sha256=codebook_sha,
        parent_file_sha256=parent_sha,
        expected_parent_file_sha256=args.expected_config_file_sha256,
        expected_parent_canonical_sha256=args.expected_config_canonical_sha256,
        expected_source_id=args.expected_source_id,
        expected_source_sha256=args.expected_source_sha256,
        expected_codebook_sha256=args.expected_codebook_sha256,
        expected_codebook_source=args.expected_codebook_source,
        expected_codebook_wave=args.expected_codebook_wave,
        parent_commit=args.parent_commit,
    )
    validate_source_config(result.document)
    if result.file_sha256 != _sha256_bytes(serialize_source_config(result.document)):
        raise SystemExit("SUCCESSOR_FILE_IDENTITY_UNSTABLE")
    _atomic_write(out_path, serialize_source_config(result.document))
    derivation = json.dumps(result.derivation, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"
    _atomic_write(derivation_path, derivation.encode("utf-8"))
    print(json.dumps(_public_summary(result), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
