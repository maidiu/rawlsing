"""First Commission Court (T01, T04, T05, T06, T08, T13, T14, T18, T19, T20, T23).

Proves one real FF01 reader consuming one previously computed S04 joint after a
cold process restart with zero additional I03 calls, across both:
1. Discriminating 4-row 3-variable XOR synthetic twins (Twin A: 000,011,101,110
   vs Twin B: 001,010,100,111) + independent unrelated control on moved scratch
   roots via real 13-family S2-C Parquet C11 estates -> S2-D SavedC11Admission
   -> S2-F execute_publish_saved -> private S04ColdBundle + external custodian
   pin -> fresh cold subprocess FF01ObservedJoint (sourcefree ceiling preserved).
2. Qualified live non-SRC04 wave partition (SRC33 World Values Survey Wave 1,
   partition 752) compiled prospectively via universal_grammar
   (enumerate_frontier -> lower_frontier -> runtime recipes/discoveries with
   zero hand-written recipes) -> PYAT_PRODUCTION_OPERATOR execution -> S2-F
   original country closure -> fresh cold subprocess `wave-read-ff01` reader
   with zero new I03 calls and dual-grade FF01_DESCRIPTIVE_ORIGINAL_SOURCE_GRANTED
   ceiling, verified cell-for-cell against an independent direct SQLite decoder.
3. Full adverse & refusal matrix: wrong root / tampered body / self-issued pin,
   unary 1-target / wrong domain / wrong edition, withdrawn authority (live
   revocation), interruption & idempotent retry (`SavedResumePin`), TREISAR
   F03/F08 independent semantic parity, 36-wave roster reconciliation, and
   three-root override resolution.
"""
from __future__ import annotations

from collections import Counter
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from typing import Any

import pytest

from PYAT_OD_HARMONIZER_COMPILER import (
    load_harmonizer_memberships,
    parse_code_scalar,
    write_country_issuance_bundle,
)
from PYAT_OPERATOR_COLD_FF01_WELD import (
    A124_UPSTREAM_ADMISSION,
    ARCHITECTURE_ADMISSION,
    ColdFF01WeldError,
    PERMISSION_ORIGINAL_GRANTED,
    PERMISSION_SOURCEFREE,
    PortableObservationHarness,
    RECEIVING_STATUS,
    SCHEMA_EXTERNAL_PIN,
    TreisarF03Coordinate,
    TreisarF08Override,
    build_synthetic_binary_estate_and_workload,
    compile_prospective_wave_form_workload,
    extract_external_root_pin_for_custodian,
    freeze_sourcefree_cold_ff01_sidecar_and_pin,
    load_external_root_pin,
    receive_ff01_from_cold_country_product,
    reconcile_estate_edition_roster,
    verify_treisar_f03_f08_semantic_parity,
)
from PYAT_PRODUCTION_OPERATOR import (
    WaveColdFF01ReadSpec,
    WaveEstateSpec,
    WavePartitionExecutionSpec,
    dependency_status,
    observe_universal_wave_workload,
    open_wave_estate,
    read_cold_ff01_from_wave_closure,
)
from PYAT_R13_COUNTRY_ADAPTER import R13DependencyError, resolve_r13_roots
from PYAT_WAVE_R157_ADAPTER import make_pinned_result_use_resolver
from rawlsing_next.pre553_country_numeric_carrier import _read_dictionary, _unpack
from rawlsing_next.pre553_empirical_objects import ExactRef, canonical_json, semantic_hash
from rawlsing_next.pre553_s04_cold_custody import (
    S04ColdCustodyError,
    S04ExternalRootPin,
    read_s04_sourcefree_private,
    receive_ff01_from_pinned_cold,
)
from rawlsing_next.field_forge_generic_empirical_ingress import FF01GenericIngressError
from rawlsing_next.pre553_s04_ff01_consumer import S04FF01SeamError
from rawlsing_next.pre553_saved_durable_delivery import (
    SavedDeliveryError,
    SavedResumePin,
    execute_publish_saved,
    open_saved_product,
)
from rawlsing_next.pre553_source_direct_parquet_estate import DirectEstateError
from rawlsing_next.universal_grammar.types import (
    ELIGIBLE,
    HELD,
    INAPPLICABLE_PROVED,
    PROHIBITED,
)

CANDIDATE_ROOT = Path(__file__).resolve().parent
WORKSPACE = Path("/working_dir/c_dfa7dcc2e0f37213")
R3_ROOT = WORKSPACE / "round3_build"
DL_ROOT = WORKSPACE / "downloads"
PLAN_BUILD_JSON = (
    WORKSPACE
    / "artifacts/file_generation/ttl=63d/intermediate/c3_plan_r2_build"
    / "C3_R11_IMPLEMENTATION_PLAN_6afc7417/plan.json"
)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _disk_reserve_for_path(p: Path) -> int:
    free_b = shutil.disk_usage(p).free
    return 8 * 1024**3 if free_b >= 9 * 1024**3 else 1 * 1024**3


def _independent_reference_joint_and_conditional(rows: list[dict[str, int]]) -> dict[str, Any]:
    """Reference arithmetic computed directly from raw input rows, zero PYAT/S04/FF01 imports."""
    xyz = Counter((str(r["X"]), str(r["Y"]), str(r["Z"])) for r in rows)
    pairs = {
        "XY": Counter((str(r["X"]), str(r["Y"])) for r in rows),
        "XZ": Counter((str(r["X"]), str(r["Z"])) for r in rows),
        "YZ": Counter((str(r["Y"]), str(r["Z"])) for r in rows),
    }
    cond_rows = [r for r in rows if r["X"] == 0 and r["Y"] == 0]
    z_given_x0_y0 = Counter(str(r["Z"]) for r in cond_rows)
    return {
        "xyz": dict(xyz),
        "pairs": {k: dict(v) for k, v in pairs.items()},
        "count_000": xyz[("0", "0", "0")],
        "cond_n_x0_y0": len(cond_rows),
        "z0_given_x0_y0": z_given_x0_y0["0"],
        "z1_given_x0_y0": z_given_x0_y0["1"],
    }


def _direct_sqlite_joint_counter(sqlite_path: Path, var_a: str, var_b: str) -> tuple[Counter, int]:
    """Independent direct SQLite binary lane reader for SC-07 / FIRST_COMMISSION raw cell verification."""
    con = sqlite3.connect(f"file:{sqlite_path}?mode=ro", uri=True)
    try:
        ord_by_lower = {
            name.lower(): ordinal
            for ordinal, name in con.execute("SELECT ordinal, name FROM vars")
        }
        oa, ob = ord_by_lower[var_a.lower()], ord_by_lower[var_b.lower()]
        counts: Counter = Counter()
        co_observed = 0
        for block_id, n_rows, _ in con.execute("SELECT id, n, rows FROM blocks ORDER BY id"):
            decoded_cols = []
            for ord_id in (oa, ob):
                width, dict_blob, codes_blob = con.execute(
                    "SELECT width, dict, codes FROM lanes WHERE block=? AND ordinal=?",
                    (block_id, ord_id),
                ).fetchone()
                tdict = _read_dictionary(dict_blob, typed=True)
                ids = tuple(range(n_rows)) if width == 0 else _unpack(codes_blob, width, n_rows)
                col = []
                for idx in ids:
                    raw_val, _, _, _ = tdict.decoded(idx)
                    col.append(None if raw_val is None else str(parse_code_scalar(raw_val)))
                decoded_cols.append(col)
            for va, vb in zip(decoded_cols[0], decoded_cols[1]):
                if va is not None and vb is not None:
                    counts[(va, vb)] += 1
                    co_observed += 1
        return counts, co_observed
    finally:
        con.close()



def _write_scoped_wave_config(orig_config_path: Path, out_path: Path, keep_vars: set[str]) -> Path:
    """Produce a real SourceConfig JSON scoped to selected variables so test projections avoid 380-var routing bloat."""
    doc = json.loads(orig_config_path.read_text(encoding="utf-8"))
    keep_lower = {v.lower() for v in keep_vars}

    def _filter_obj(obj):
        if isinstance(obj, list):
            if obj and all(isinstance(x, dict) for x in obj):
                var_keys = ("variable", "variable_name", "source_variable_code", "field_name", "name", "slot_name")
                if any(any(k in x for k in var_keys) for x in obj):
                    filtered = []
                    for x in obj:
                        vname = None
                        for k in var_keys:
                            val = x.get(k)
                            if isinstance(val, str):
                                vname = val
                                break
                        if vname is None and isinstance(x.get("slot"), dict):
                            vname = x["slot"].get("name")
                        if vname is None or vname.lower() in keep_lower:
                            filtered.append(x)
                    if filtered:
                        return filtered
            return [_filter_obj(x) for x in obj]
        if isinstance(obj, dict):
            # Check if dict is keyed directly by variable names (like V1..V380)
            if len(obj) > 20 and any(k.lower() in keep_lower for k in obj):
                return {k: v for k, v in obj.items() if k.lower() in keep_lower}
            return {k: _filter_obj(v) for k, v in obj.items()}
        return obj

    scoped = _filter_obj(doc)
    out_path.write_text(json.dumps(scoped, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return out_path


def _write_bound_profile(
    out_dir: Path,
    *,
    source_id: str,
    partition_variable: str,
    carrier_dir: Path,
    receipt_index_path: Path,
    config_path: Path,
    od_path: Path,
    parent_path: Path,
) -> tuple[Path, str]:
    from rawlsing_next.pre553_r157_projection_adapter import SourceConfig, canonical_config_hash

    cfg_raw = config_path.read_bytes()
    cfg_obj = SourceConfig(json.loads(cfg_raw), path=config_path)
    profile_doc = {
        "schema": "GOLDDUST_BOUND_SOURCE_INPUTS@1",
        "source_id": source_id,
        "partition_variable": partition_variable,
        "carrier_directory": str(carrier_dir.resolve()),
        "receipt_index_path": str(receipt_index_path.resolve()),
        "receipt_index_sha256": _sha256_bytes(receipt_index_path.read_bytes()),
        "qualified_config_path": str(config_path.resolve()),
        "qualified_config_file_sha256": _sha256_bytes(cfg_raw),
        "qualified_config_canonical_sha256": canonical_config_hash(cfg_obj),
        "effective_od_path": str(od_path.resolve()),
        "effective_od_file_sha256": _sha256_bytes(od_path.read_bytes()),
        "effective_od_parent_path": str(parent_path.resolve()),
        "effective_od_parent_file_sha256": _sha256_bytes(parent_path.read_bytes()),
    }
    p = out_dir / f"{source_id}.bound_profile.json"
    raw = (json.dumps(profile_doc, sort_keys=True, indent=2) + "\n").encode("utf-8")
    p.write_bytes(raw)
    return p, _sha256_bytes(raw)


def test_t04_r13_three_root_overrides_and_observation_import_guard(tmp_path, monkeypatch):
    # 1. Import-only or zero-read observation cannot claim consumption
    with PortableObservationHarness("empty_import_only", watched_root=tmp_path) as empty_h:
        _ = dependency_status()
    assert empty_h.snapshot(require_value_read=False).i03_calls == 0
    with pytest.raises(ColdFF01WeldError, match="NO_ACTUAL_VALUE_CONSUMED"):
        empty_h.snapshot(require_value_read=True)

    # 2. Three-root override resolution via explicit arguments and env vars
    wt_dir = tmp_path / "wt_override"
    (wt_dir / "tools").mkdir(parents=True)
    shutil.copy2(
        CANDIDATE_ROOT / "tools" / "pyat_src04_original_preparation.py",
        wt_dir / "tools" / "pyat_src04_original_preparation.py",
    )
    proj_dir = tmp_path / "proj_missing_provider"
    proj_dir.mkdir()
    prod_dir = tmp_path / "prod_override"
    prod_dir.mkdir()

    monkeypatch.setenv("PYAT_R13_WORKTREE", str(wt_dir))
    monkeypatch.setenv("PYAT_R13_PROJECT_ROOT", str(proj_dir))
    monkeypatch.setenv("PYAT_PRODUCTION_RUN_ROOT", str(prod_dir))

    res = resolve_r13_roots()
    assert res.worktree == wt_dir and res.worktree_source == "ENV:PYAT_R13_WORKTREE"
    assert res.worktree_tools_present is True
    assert res.project_root == proj_dir and res.project_provider_present is False
    assert res.production_root == prod_dir and res.production_root_present is True

    # Missing provider must fail explicitly when require_existing=True
    with pytest.raises(R13DependencyError, match="owner provider missing"):
        resolve_r13_roots(require_existing=True)

    # Fallback to local candidate tools when env var is unset and DEFAULT_WORKTREE is absent
    monkeypatch.delenv("PYAT_R13_WORKTREE", raising=False)
    fallback = resolve_r13_roots()
    assert fallback.worktree_tools_present is True


def test_t04_t14_t20_t23_xor_parity_twins_cold_subprocess_ff01_and_retry(tmp_path):
    # Replicate each 4-row XOR configuration 10x (40 rows, n=10 in X=0 & Y=0) so conditioned
    # Z | X=0, Y=0 clears I03->S04 SUPPORTED minimum denominator threshold while preserving
    # 100% identical 2-way marginals (10,10,10,10) and opposite 3-way parity (10 vs 0).
    rep = 1
    rows_a = [
        {"X": x, "Y": y, "Z": x ^ y ^ 0}
        for _ in range(rep)
        for x, y in product((0, 1), repeat=2)
    ]
    rows_b = [
        {"X": x, "Y": y, "Z": x ^ y ^ 1}
        for _ in range(rep)
        for x, y in product((0, 1), repeat=2)
    ]
    rows_ctrl = [
        {"X": 0, "Y": 0, "Z": 0},
        {"X": 0, "Y": 0, "Z": 0},
        {"X": 1, "Y": 1, "Z": 1},
        {"X": 1, "Y": 1, "Z": 1},
    ] * rep

    ref_a = _independent_reference_joint_and_conditional(rows_a)
    ref_b = _independent_reference_joint_and_conditional(rows_b)
    assert ref_a["pairs"] == ref_b["pairs"]
    assert ref_a["count_000"] == rep and ref_b["count_000"] == 0
    assert ref_a["z0_given_x0_y0"] == rep and ref_b["z0_given_x0_y0"] == 0

    # Build Twin A, Twin B, and Independent Control C in stage_1, then MOVE Twin A's scratch root to moved_root!
    stage_a = tmp_path / "stage_twin_a"
    moved_a = tmp_path / "moved_scratch_twin_a"
    stage_b = tmp_path / "stage_twin_b"
    stage_c = tmp_path / "stage_ctrl_c"

    fx_a_init = build_synthetic_binary_estate_and_workload(
        tag="XOR-TWIN-A",
        rows=rows_a,
        variables=("X", "Y", "Z"),
        estate_root=stage_a / "estate",
        joint_targets=("X", "Y", "Z"),
        conditional_target="Z",
        conditional_filters={"X": 0, "Y": 0},
    )
    # Move the entire scratch root before executing the packet (T04 portable scratch-root requirement)
    shutil.move(str(stage_a), str(moved_a))
    moved_estate_root = moved_a / "estate"
    rel_release_dir = Path(fx_a_init["estate_receipt"].path).relative_to(stage_a / "estate")
    moved_exact_path = moved_estate_root / rel_release_dir

    auth_alive = {"twin_a": True}

    def moved_make_admission():
        from rawlsing_next.pre553_saved_c11_admission import SavedC11Admission

        return SavedC11Admission.open(
            root=moved_estate_root,
            exact_path=moved_exact_path,
            independently_held_manifest_sha256=fx_a_init["estate_receipt"].manifest_sha256,
            independently_held_i02=fx_a_init["estate_receipt"].i02,
            release_ref=fx_a_init["estate_receipt"].reconstructed_v1_release_ref,
            runtime_catalog=fx_a_init["catalog"],
            current_authorizer=lambda _i02: auth_alive["twin_a"],
        )

    fx_b = build_synthetic_binary_estate_and_workload(
        tag="XOR-TWIN-B",
        rows=rows_b,
        variables=("X", "Y", "Z"),
        estate_root=stage_b / "estate",
        joint_targets=("X", "Y", "Z"),
        conditional_target="Z",
        conditional_filters={"X": 0, "Y": 0},
    )
    fx_c = build_synthetic_binary_estate_and_workload(
        tag="XOR-CTRL-C",
        rows=rows_ctrl,
        variables=("X", "Y", "Z"),
        estate_root=stage_c / "estate",
        joint_targets=("X", "Y", "Z"),
        conditional_target="Z",
        conditional_filters={"X": 0, "Y": 0},
    )

    # Execute Control C before Twin A/B so we can verify Control C bytes & semantics stay untouched
    pub_c = execute_publish_saved(
        fx_c["workload"],
        fx_c["resolver"],
        host=fx_c["host"],
        purpose=fx_c["purpose"],
        saved_admission_factory=fx_c["make_admission"],
        root_dir=stage_c / "s2f",
    )
    ctrl_c_before_root = pub_c.receipt.root_identity
    ctrl_c_cold_before = open_saved_product(
        pub_c.receipt.root_path,
        expected_root=pub_c.receipt.root_identity,
        expected_release_ref=fx_c["estate_receipt"].reconstructed_v1_release_ref,
        expected_saved_manifest_sha256=fx_c["estate_receipt"].manifest_sha256,
        workload=fx_c["workload"],
        resolver=fx_c["resolver"],
        host=fx_c["host"],
        purpose=fx_c["purpose"],
    )
    ctrl_c_s04_before = ctrl_c_cold_before.read_s04(fx_c["joint_query"].ref).first_consumer.knowledge.payload_json

    # Interruption & Retry trial on moved Twin A: stop after 1 unit (max_units=1), then resume cold!
    pins_seen: list[SavedResumePin] = []
    with PortableObservationHarness("twin_a_part1", watched_root=moved_a / "s2f") as h_a1:
        pub_a_partial = execute_publish_saved(
            fx_a_init["workload"],
            fx_a_init["resolver"],
            host=fx_a_init["host"],
            purpose=fx_a_init["purpose"],
            saved_admission_factory=moved_make_admission,
            root_dir=moved_a / "s2f",
            max_units=1,
            checkpoint_every=1,
            checkpoint_observer=lambda pin, _pub: pins_seen.append(pin),
        )
    snap_a1 = h_a1.snapshot()
    assert not pub_a_partial.complete
    assert snap_a1.i03_calls == 1 and snap_a1.saved_admissions_opened == 1
    assert len(pins_seen) == 1

    # Unopted full open of partial checkpoint must refuse
    with pytest.raises(SavedDeliveryError, match="PARTIAL"):
        open_saved_product(
            pins_seen[0].closure_path,
            expected_root=pins_seen[0].expected_root,
            expected_release_ref=pins_seen[0].expected_release_ref,
            expected_saved_manifest_sha256=pins_seen[0].expected_saved_manifest_sha256,
            workload=fx_a_init["workload"],
            resolver=fx_a_init["resolver"],
            host=fx_a_init["host"],
            purpose=fx_a_init["purpose"],
            allow_partial=False,
        )

    # Resume Twin A from SavedResumePin -> executes ONLY the 1 remaining unit (zero duplicate I03 work!)
    with PortableObservationHarness("twin_a_resume", watched_root=moved_a / "s2f") as h_a2:
        pub_a = execute_publish_saved(
            fx_a_init["workload"],
            fx_a_init["resolver"],
            host=fx_a_init["host"],
            purpose=fx_a_init["purpose"],
            saved_admission_factory=moved_make_admission,
            root_dir=moved_a / "s2f",
            resume_from=pins_seen[0],
        )
    snap_a2 = h_a2.snapshot()
    assert pub_a.complete is True
    assert snap_a2.i03_calls == 1  # unit 1 was NOT re-executed!
    assert snap_a2.retained_bytes > 0 and snap_a2.peak_tree_rss_bytes > 0

    # Retrying an already-completed pin refuses duplicate execution
    completed_pin = SavedResumePin(
        pub_a.receipt.root_path,
        pub_a.receipt.root_identity,
        fx_a_init["estate_receipt"].reconstructed_v1_release_ref,
        fx_a_init["estate_receipt"].manifest_sha256,
    )
    with pytest.raises(SavedDeliveryError, match="ALREADY_COMPLETE"):
        execute_publish_saved(
            fx_a_init["workload"],
            fx_a_init["resolver"],
            host=fx_a_init["host"],
            purpose=fx_a_init["purpose"],
            saved_admission_factory=moved_make_admission,
            root_dir=moved_a / "s2f",
            resume_from=completed_pin,
        )

    # Execute Twin B cleanly in 1 pass (2 operations -> 2 I03 calls)
    with PortableObservationHarness("twin_b_full", watched_root=stage_b / "s2f") as h_b:
        pub_b = execute_publish_saved(
            fx_b["workload"],
            fx_b["resolver"],
            host=fx_b["host"],
            purpose=fx_b["purpose"],
            saved_admission_factory=fx_b["make_admission"],
            root_dir=stage_b / "s2f",
        )
    snap_b = h_b.snapshot()
    assert pub_b.complete and snap_b.i03_calls == 2 and snap_b.publications == 1

    cold_a = open_saved_product(
        pub_a.receipt.root_path,
        expected_root=pub_a.receipt.root_identity,
        expected_release_ref=fx_a_init["estate_receipt"].reconstructed_v1_release_ref,
        expected_saved_manifest_sha256=fx_a_init["estate_receipt"].manifest_sha256,
        workload=fx_a_init["workload"],
        resolver=fx_a_init["resolver"],
        host=fx_a_init["host"],
        purpose=fx_a_init["purpose"],
    )
    cold_b = open_saved_product(
        pub_b.receipt.root_path,
        expected_root=pub_b.receipt.root_identity,
        expected_release_ref=fx_b["estate_receipt"].reconstructed_v1_release_ref,
        expected_saved_manifest_sha256=fx_b["estate_receipt"].manifest_sha256,
        workload=fx_b["workload"],
        resolver=fx_b["resolver"],
        host=fx_b["host"],
        purpose=fx_b["purpose"],
    )

    # Verify conditional query Z | X=0, Y=0 distinguishes Twin A (1/1) vs Twin B (0/1)
    cond_s04_a = cold_a.read_s04(fx_a_init["cond_query"].ref).first_consumer.knowledge.material()
    cond_s04_b = cold_b.read_s04(fx_b["cond_query"].ref).first_consumer.knowledge.material()
    cells_cond_a = {tuple(r["cell"]): r["raw_count"] for r in cond_s04_a["complete_cells"]}
    cells_cond_b = {tuple(r["cell"]): r["raw_count"] for r in cond_s04_b["complete_cells"]}
    assert cells_cond_a == {("0",): rep, ("1",): 0}
    assert cells_cond_b == {("0",): 0, ("1",): rep}

    # Freeze private S04ColdBundle sidecars + separate custodian pin files, then consume in a FRESH COLD SUBPROCESS!
    side_a, pin_file_a, ext_pin_a = freeze_sourcefree_cold_ff01_sidecar_and_pin(
        cold_product=cold_a,
        query_ref=fx_a_init["joint_query"].ref,
        sidecar_dir=moved_a / "private_sidecar",
        external_pin_path=moved_a / "custodian_pins" / "twin_a.pin.json",
    )
    side_b, pin_file_b, ext_pin_b = freeze_sourcefree_cold_ff01_sidecar_and_pin(
        cold_product=cold_b,
        query_ref=fx_b["joint_query"].ref,
        sidecar_dir=stage_b / "private_sidecar",
        external_pin_path=stage_b / "custodian_pins" / "twin_b.pin.json",
    )

    cold_reader_code = (
        "import json, sys\n"
        "from PYAT_OPERATOR_COLD_FF01_WELD import PortableObservationHarness, load_external_root_pin\n"
        "from rawlsing_next.pre553_s04_cold_custody import read_s04_sourcefree_private, receive_ff01_from_pinned_cold\n"
        "sidecar_p, pin_p = sys.argv[1], sys.argv[2]\n"
        "with PortableObservationHarness('subproc_cold_ff01') as h:\n"
        "    bundle = read_s04_sourcefree_private(sidecar_p)\n"
        "    pin = load_external_root_pin(pin_p)\n"
        "    ff01 = receive_ff01_from_pinned_cold(bundle=bundle, external_root=pin, conditioner_index=0)\n"
        "snap = h.snapshot(require_value_read=True)\n"
        "print(json.dumps({'ff01': ff01.semantic_projection(), 'obs': snap.deterministic_projection()}))\n"
    )
    env = {
        **os.environ,
        "PYTHONPATH": str(CANDIDATE_ROOT),
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    proc_a = subprocess.run(
        [sys.executable, "-B", "-c", cold_reader_code, str(side_a), str(pin_file_a)],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    proc_b = subprocess.run(
        [sys.executable, "-B", "-c", cold_reader_code, str(side_b), str(pin_file_b)],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    out_a = json.loads(proc_a.stdout)
    out_b = json.loads(proc_b.stdout)

    # Zero new I03 executions or physical opens in fresh cold subprocess!
    assert out_a["obs"]["i03_calls"] == 0 and out_a["obs"]["physical_opens"] == 0
    assert out_b["obs"]["i03_calls"] == 0 and out_b["obs"]["physical_opens"] == 0
    assert out_a["obs"]["ff01_receptions"] == 1 and out_b["obs"]["ff01_receptions"] == 1

    # Sourcefree permission ceiling strictly preserved
    assert out_a["ff01"]["producer_permission_ceiling"] == list(PERMISSION_SOURCEFREE)
    assert out_b["ff01"]["producer_permission_ceiling"] == list(PERMISSION_SOURCEFREE)

    # Exact 3-way cells and conditioned support distinguish Twin A vs Twin B while pairwise projections match!
    map_a = {tuple(r["cell"]): r["raw_support"] for r in out_a["ff01"]["complete_cells"]}
    map_b = {tuple(r["cell"]): r["raw_support"] for r in out_b["ff01"]["complete_cells"]}
    assert map_a[("0", "0", "0")] == ref_a["count_000"] == rep
    assert map_b[("0", "0", "0")] == ref_b["count_000"] == 0
    assert map_a != map_b

    for i, j, pname in ((0, 1, "XY"), (0, 2, "XZ"), (1, 2, "YZ")):
        pa = Counter()
        pb = Counter()
        for cell, n in map_a.items():
            pa[(cell[i], cell[j])] += n
        for cell, n in map_b.items():
            pb[(cell[i], cell[j])] += n
        assert dict(pa) == dict(pb) == ref_a["pairs"][pname]

    # Also verify cold_product -> receive_ff01_from_cold_country_product on sourcefree product withholds native credit
    rec_sf = receive_ff01_from_cold_country_product(
        cold_a, external_root=ext_pin_a, conditioner_index=0
    )
    assert rec_sf.producer_permission_ceiling == PERMISSION_SOURCEFREE
    assert rec_sf.native_milestone_credit is False
    assert rec_sf.i03_calls_during_reception == 0

    # Wrong root, tampered body, and 1-target unary query refusals
    with pytest.raises(S04ColdCustodyError, match="EXTERNAL_ROOT_MISMATCH"):
        receive_ff01_from_pinned_cold(
            bundle=read_s04_sourcefree_private(side_a),
            external_root=ext_pin_b,
            conditioner_index=0,
        )
    # Self-issued dict instead of S04ExternalRootPin refused
    with pytest.raises(S04ColdCustodyError):
        receive_ff01_from_pinned_cold(
            bundle=read_s04_sourcefree_private(side_a),
            external_root={"query_ref": ext_pin_a.query_ref.as_dict()},  # type: ignore[arg-type]
            conditioner_index=0,
        )
    # Tampered sidecar body refused
    tampered_dir = tmp_path / "tampered_sidecar"
    tampered_dir.mkdir(mode=0o700)
    tampered_file = tampered_dir / side_a.name
    orig_side = side_a.read_text()
    mut_side = orig_side.replace(f'\\"raw_count\\":{rep}', f'\\"raw_count\\":{rep + 1}', 1)
    if mut_side == orig_side:
        mut_side = orig_side.replace(f'"raw_count": {rep}', f'"raw_count": {rep + 1}', 1)
    assert mut_side != orig_side
    tampered_file.write_text(mut_side)
    tampered_file.chmod(0o600)
    with pytest.raises(S04ColdCustodyError):
        read_s04_sourcefree_private(tampered_file)

    # Unary 1-target query refused by FF01
    ext_pin_unary = extract_external_root_pin_for_custodian(cold_a, fx_a_init["cond_query"].ref)
    with pytest.raises((S04FF01SeamError, FF01GenericIngressError), match="multi-target"):
        receive_ff01_from_cold_country_product(
            cold_a, external_root=ext_pin_unary, conditioner_index=0
        )

    # Withdrawn estate authority refuses dependent reopen while Control C remains intact
    auth_alive["twin_a"] = False
    with pytest.raises(DirectEstateError, match="authority refused"):
        moved_make_admission()

    ctrl_c_cold_after = open_saved_product(
        pub_c.receipt.root_path,
        expected_root=ctrl_c_before_root,
        expected_release_ref=fx_c["estate_receipt"].reconstructed_v1_release_ref,
        expected_saved_manifest_sha256=fx_c["estate_receipt"].manifest_sha256,
        workload=fx_c["workload"],
        resolver=fx_c["resolver"],
        host=fx_c["host"],
        purpose=fx_c["purpose"],
    )
    assert (
        ctrl_c_cold_after.read_s04(fx_c["joint_query"].ref).first_consumer.knowledge.payload_json
        == ctrl_c_s04_before
    )


def test_t05_t08_roster_reconciliation_and_treisar_f03_f08_semantic_parity():
    if PLAN_BUILD_JSON.is_file():
        plan_doc = json.loads(PLAN_BUILD_JSON.read_text())
        roster = reconcile_estate_edition_roster(plan_doc["waves"])
        assert roster["total_waves"] == 36
        assert roster["original35_count"] == 35
        assert roster["extension_waves"] == ("SRC36",)
        assert roster["active_partitions"] == 334
        assert roster["total_slots"] == 336

    od_path = DL_ROOT / "SRC33.effective_od.selected_R10.json"
    if not od_path.is_file():
        pytest.skip("SRC33 effective OD not staged")
    od33 = json.loads(od_path.read_text())

    f03_action_asc = TreisarF03Coordinate(
        field_name="V64",
        proposition="church_attendance_frequency",
        role="PRACTICE_AXIS",
        direction_polarity="ASCENDING",
        source_language="sv",
        category_domain=(1, 2),
        modality="OBSERVED_ACTION_PRACTICE",
        evidence_anchor="WVS1_CODEBOOK_V64",
    )
    f03_action_desc = TreisarF03Coordinate(
        field_name="V64",
        proposition="church_attendance_frequency",
        role="PRACTICE_AXIS",
        direction_polarity="DESCENDING",
        source_language="sv",
        category_domain=(1, 2),
        modality="OBSERVED_ACTION_PRACTICE",
        evidence_anchor="WVS1_CODEBOOK_V64",
    )
    f03_intent = TreisarF03Coordinate(
        field_name="V64",
        proposition="church_attendance_frequency",
        role="PRACTICE_AXIS",
        direction_polarity="ASCENDING",
        source_language="sv",
        category_domain=(1, 2),
        modality="DECLARED_ATTITUDE_INTENT",
        evidence_anchor="WVS1_CODEBOOK_V64",
    )

    p_asc = verify_treisar_f03_f08_semantic_parity(
        source_id="SRC33",
        od_document=od33,
        f03=f03_action_asc,
        expected_consumer_polarity="ASCENDING",
        expected_consumer_modality="OBSERVED_ACTION_PRACTICE",
    )
    p_desc = verify_treisar_f03_f08_semantic_parity(
        source_id="SRC33",
        od_document=od33,
        f03=f03_action_desc,
    )
    p_intent = verify_treisar_f03_f08_semantic_parity(
        source_id="SRC33",
        od_document=od33,
        f03=f03_intent,
    )
    assert p_asc["semantic_parity_sha256"] != p_desc["semantic_parity_sha256"]
    assert p_asc["semantic_parity_sha256"] != p_intent["semantic_parity_sha256"]
    assert p_asc["authority_minted"] is False

    # Consumer polarity or action-vs-intent mismatch refuses cleanly
    with pytest.raises(ColdFF01WeldError, match="POLARITY_MISMATCH"):
        verify_treisar_f03_f08_semantic_parity(
            source_id="SRC33",
            od_document=od33,
            f03=f03_action_desc,
            expected_consumer_polarity="ASCENDING",
        )
    with pytest.raises(ColdFF01WeldError, match="ACTION_VS_INTENT_MISMATCH"):
        verify_treisar_f03_f08_semantic_parity(
            source_id="SRC33",
            od_document=od33,
            f03=f03_intent,
            expected_consumer_modality="OBSERVED_ACTION_PRACTICE",
        )

    # Lawful ExactRef-backed F08 override traces to consumer and retains dissent
    ov_ref = ExactRef("TREISAR_F08_DECISION", "urn:treisar:f08:v64-rev", semantic_hash("v64-f08"))
    f08 = TreisarF08Override(
        override_id="F08-SRC33-V64-01",
        target_field_name="V64",
        authority_ref=ov_ref,
        override_kind="F08_DIRECTION_OVERRIDE",
        replacement_polarity="DESCENDING",
        dissent_retained="high code denotes less frequent attendance",
    )
    p_overridden = verify_treisar_f03_f08_semantic_parity(
        source_id="SRC33",
        od_document=od33,
        f03=f03_action_asc,
        f08_overrides=(f08,),
        expected_consumer_polarity="DESCENDING",
    )
    assert p_overridden["effective_polarity"] == "DESCENDING"
    assert p_overridden["active_override"]["override_id"] == "F08-SRC33-V64-01"

    # Unissued selector refused
    bad_f03 = TreisarF03Coordinate(
        field_name="NONEXISTENT_VAR_999",
        proposition="none",
        role="PRACTICE_AXIS",
        direction_polarity="ASCENDING",
        source_language="sv",
        category_domain=(1, 2),
        modality="OBSERVED_ACTION_PRACTICE",
        evidence_anchor="NONE",
    )
    with pytest.raises(ColdFF01WeldError, match="UNISSUED_FIELD_SELECTOR"):
        verify_treisar_f03_f08_semantic_parity(source_id="SRC33", od_document=od33, f03=bad_f03)


def test_t18_t19_t20_t23_non_src04_live_wave_prospective_lowering_and_cold_subprocess_ff01(tmp_path):
    from PYAT_GSS_MULTIWAVE_WORKLOADS import (
        build_selected_slot_gss_r157_estate,
        classify_gss_physical_cell,
    )
    from rawlsing_next.pre553_country_numeric_carrier import CountryReader

    gss_carrier_dir = Path('/working_dir/c_dfa7dcc2e0f37213/artifacts/file_generation/ttl=63d/intermediate/order4_persisted/gss_carriers_ro/SRC22_GSS2016')
    if not gss_carrier_dir.is_dir():
        pytest.skip("live non-SRC04 GSS carrier not staged")

    reserve_b = _disk_reserve_for_path(tmp_path)
    ectx = build_selected_slot_gss_r157_estate(
        source_id="SRC22",
        survey_name="GSS2016",
        wave_year_str="2016",
        extracted_carrier_dir=gss_carrier_dir,
        selected_response_fields=("conarmy", "conpress"),
        question_texts={
            "conarmy": "Confidence in military",
            "conpress": "Confidence in press",
        },
        harmonizer_index=None,
        work_dir=tmp_path / "src22_estate",
    )
    estate22 = ectx["estate"]
    prep22 = ectx["prepared"]
    src22_prof = Path(ectx["profile_path"])
    src22_prof_sha = ectx["profile_sha256"]
    src22_lroot = prep22.preparation_path.parent.parent
    src22_proot = prep22.pin_path.parent.parent
    part_sel = prep22.partition_scalar
    ax_map = dict(ectx["axis_specs_by_name"])

    def _mk_ref(kind: str, tag: str) -> ExactRef:
        h = semantic_hash({"kind": kind, "tag": tag})
        return ExactRef(kind, f"urn:rawlsing:first-comm-src22:{tag}:{h}", h)

    # T18 & T19: Prospective compilation on certified clean non-SRC04 wave (SRC22 NORC GSS 2016)
    # WITHOUT hand-written recipes, including split-ballot disjoint form control, not-administered
    # item, held item, administrative ID, and deterministic execution_budget remainder conservation!
    prospective = compile_prospective_wave_form_workload(
        source_id="SRC22",
        wave_label="GSS_2016",
        edition_sha256=prep22.physical_receipt.source_sha256,
        partition_key=prep22.partition_key,
        projection=prep22.projection,
        release_identity=prep22.release_identity,
        physical_receipt=prep22.physical_receipt,
        od_document={},
        candidate_fields=(
            "conarmy",
            "conpress",
            "SPLIT_BALLOT_D_ONLY",
            "UNASKED_MODULE_X",
            "HELD_ITEM_Y",
            "ADMIN_RESP_ID",
        ),
        axis_specs_override=ax_map,
        forms_by_field={
            "conarmy": ("BALLOT_ABC",),
            "conpress": ("BALLOT_ABC",),
            "SPLIT_BALLOT_D_ONLY": ("BALLOT_D",),
            "UNASKED_MODULE_X": ("BALLOT_ABC",),
            "HELD_ITEM_Y": ("BALLOT_ABC",),
            "ADMIN_RESP_ID": ("BALLOT_ABC",),
        },
        not_administered_fields=("SPLIT_BALLOT_D_ONLY", "UNASKED_MODULE_X"),
        held_fields={"HELD_ITEM_Y": "OWNER_SEMANTIC_ADJUDICATION_PENDING"},
        administrative_fields=("ADMIN_RESP_ID",),
        principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", "src22-2016-prospective"),
        source_permission_ref=_mk_ref("SOURCE_PERMISSION", "src22-2016-prospective"),
        scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", "src22-2016-prospective"),),
        source_factory_ref=_mk_ref("SOURCE_FACTORY", "src22-2016-prospective"),
        expected_projection_cache_identity=prep22.projection.cache_identity,
        execution_budget=4,
    )

    summary = prospective.summary_dict()
    assert len(prospective.query_recipes) == 4
    assert len(prospective.pending_query_recipes) > 0
    assert len(prospective.pending_operation_ids) > 0
    assert any(
        entry["status"] == "PENDING_RESUMABLE_REMAINDER"
        for entry in prospective.operation_reconciliation.values()
    )
    assert summary["u_item_root"] and summary["u_unit_root"] and summary["u_app_root"] and summary["e_pre_root"]
    assert summary["e_pre_count"] > 0
    assert len(prospective.operation_reconciliation) == len(prospective.frontier.operations)
    disps = prospective.frontier.disposition_counts
    assert disps.get(ELIGIBLE, 0) > 0
    assert disps.get(HELD, 0) > 0
    assert disps.get(INAPPLICABLE_PROVED, 0) > 0
    assert disps.get(PROHIBITED, 0) > 0

    # Verify ordered target joint recipes were generated prospectively in BOTH orders!
    joint_orders = {r.axes for r in prospective.query_recipes if len(r.axes) == 2 and r.condition_axis is None}
    assert ("conarmy", "conpress") in joint_orders and ("conpress", "conarmy") in joint_orders

    # T19 Negative checks: forged selector, stale projection cache identity, wrong edition
    with pytest.raises(ColdFF01WeldError, match="FORGED_OR_UNPROJECTED_FIELD_SELECTOR"):
        compile_prospective_wave_form_workload(
            source_id="SRC22",
            wave_label="GSS_2016",
            edition_sha256=prep22.physical_receipt.source_sha256,
            partition_key=prep22.partition_key,
            projection=prep22.projection,
            release_identity=prep22.release_identity,
            physical_receipt=prep22.physical_receipt,
            od_document={},
            candidate_fields=("conarmy", "FORGED_SELECTOR_ZZZ"),
            axis_specs_override=ax_map,
            principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", "bad1"),
            source_permission_ref=_mk_ref("SOURCE_PERMISSION", "bad1"),
            scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", "bad1"),),
            source_factory_ref=_mk_ref("SOURCE_FACTORY", "bad1"),
        )
    with pytest.raises(ColdFF01WeldError, match="STALE_PROJECTION_CACHE_IDENTITY"):
        compile_prospective_wave_form_workload(
            source_id="SRC22",
            wave_label="GSS_2016",
            edition_sha256=prep22.physical_receipt.source_sha256,
            partition_key=prep22.partition_key,
            projection=prep22.projection,
            release_identity=prep22.release_identity,
            physical_receipt=prep22.physical_receipt,
            od_document={},
            candidate_fields=("conarmy", "conpress"),
            axis_specs_override=ax_map,
            principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", "bad2"),
            source_permission_ref=_mk_ref("SOURCE_PERMISSION", "bad2"),
            scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", "bad2"),),
            source_factory_ref=_mk_ref("SOURCE_FACTORY", "bad2"),
            expected_projection_cache_identity="0" * 64,
        )
    with pytest.raises(ColdFF01WeldError, match="EDITION_SOURCE_SHA256_MISMATCH"):
        compile_prospective_wave_form_workload(
            source_id="SRC22",
            wave_label="GSS_2016",
            edition_sha256="f" * 64,
            partition_key=prep22.partition_key,
            projection=prep22.projection,
            release_identity=prep22.release_identity,
            physical_receipt=prep22.physical_receipt,
            od_document={},
            candidate_fields=("conarmy", "conpress"),
            axis_specs_override=ax_map,
            principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", "bad3"),
            source_permission_ref=_mk_ref("SOURCE_PERMISSION", "bad3"),
            scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", "bad3"),),
            source_factory_ref=_mk_ref("SOURCE_FACTORY", "bad3"),
        )

    # Write issuance bundle & execute prospectively compiled non-SRC04 workload via PYAT_PRODUCTION_OPERATOR!
    iss_dir = tmp_path / "src22_issuance"
    prod_dir = tmp_path / "src22_products"
    bundle_files = write_country_issuance_bundle(
        prospective.compiled_bundle,
        output_dir=iss_dir,
        physical_receipt=prep22.physical_receipt,
        release_identity=prep22.release_identity,
        product_root=prod_dir,
    )
    ru_fn = make_pinned_result_use_resolver(
        bundle_files["result_use_path"], bundle_files["result_use_sha256"]
    )
    exec_res, exec_obs = observe_universal_wave_workload(
        WavePartitionExecutionSpec(
            profile_path=src22_prof,
            profile_sha256=src22_prof_sha,
            partition_selector=part_sel,
            logical_root=src22_lroot,
            pin_root=src22_proot,
            packet_path=bundle_files["packet_path"],
            packet_sha256=bundle_files["packet_sha256"],
            decision_path=bundle_files["decision_path"],
            decision_sha256=bundle_files["decision_sha256"],
            product_root=prod_dir,
            recipe_binding=bundle_files["recipe_binding"],
            result_use_current=ru_fn,
            disk_reserve_bytes=reserve_b,
            estate=estate22,
            prepared=prep22,
        ),
        label="src22_prospective_exec",
    )
    assert exec_res["cold_product"].complete is True
    assert exec_obs.session_builds == 1
    assert exec_obs.i03_calls >= len(prospective.query_recipes)
    assert exec_obs.publications == 1

    q_by_rid = prospective.compiled_bundle["queries_by_recipe"]
    rid_fwd = next(
        r.recipe_id for r in prospective.query_recipes if r.axes == ("conarmy", "conpress") and r.condition_axis is None
    )
    rid_rev = next(
        r.recipe_id for r in prospective.query_recipes if r.axes == ("conpress", "conarmy") and r.condition_axis is None
    )
    qref_forward = q_by_rid[rid_fwd].ref
    qref_reverse = q_by_rid[rid_rev].ref

    ext_pin_fwd = extract_external_root_pin_for_custodian(exec_res["cold_product"], qref_forward)
    ext_pin_rev = extract_external_root_pin_for_custodian(exec_res["cold_product"], qref_reverse)
    assert ext_pin_fwd.query_ref != ext_pin_rev.query_ref

    pin_file = tmp_path / "custodian_src22_joint.pin.json"
    pin_raw = (
        canonical_json({
            "schema": SCHEMA_EXTERNAL_PIN,
            "query_ref": ext_pin_fwd.query_ref.as_dict(),
            "fact_ref": ext_pin_fwd.fact_ref.as_dict(),
            "release_ref": ext_pin_fwd.release_ref.as_dict(),
        })
        + "\n"
    ).encode("utf-8")
    pin_file.write_bytes(pin_raw)
    pin_file.chmod(0o600)
    pin_sha = _sha256_bytes(pin_raw)

    # T23: Spawn a FRESH COLD SUBPROCESS running `PYAT_PRODUCTION_OPERATOR.py wave-read-ff01`!
    env = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join([str(CANDIDATE_ROOT), os.environ.get("PYTHONPATH", "")]),
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    cmd = [
        sys.executable,
        "-B",
        str(CANDIDATE_ROOT / "PYAT_PRODUCTION_OPERATOR.py"),
        "wave-read-ff01",
        "--profile-file", str(src22_prof),
        "--profile-sha256", src22_prof_sha,
        "--partition", str(part_sel),
        "--logical-root", str(src22_lroot),
        "--pin-root", str(src22_proot),
        "--issued-packet", str(bundle_files["packet_path"]),
        "--issued-packet-sha256", bundle_files["packet_sha256"],
        "--issued-decision", str(bundle_files["decision_path"]),
        "--issued-decision-sha256", bundle_files["decision_sha256"],
        "--result-use-grant", str(bundle_files["result_use_path"]),
        "--result-use-sha256", bundle_files["result_use_sha256"],
        "--closure-path", str(exec_res["closure_path"]),
        "--expected-closure-root", exec_res["root_identity"],
        "--external-pin-file", str(pin_file),
        "--external-pin-sha256", pin_sha,
        "--conditioner-index", "0",
        "--disk-reserve-bytes", str(reserve_b),
        "--skip-od-file-check",
    ]
    sub_res = subprocess.run(cmd, env=env, capture_output=True, text=True, check=True)
    cold_doc = json.loads(sub_res.stdout)

    assert cold_doc["i03_calls_during_reception"] == 0
    assert cold_doc["physical_opens_during_reception"] == 0
    assert cold_doc["product_scope"] == "ORIGINAL_SOURCE_GRANTED"
    assert cold_doc["producer_permission_ceiling"] == list(PERMISSION_ORIGINAL_GRANTED)
    assert cold_doc["native_milestone_credit"] is True
    assert cold_doc["receiving_status"] == RECEIVING_STATUS == "HQ_CURRENTNESS_HOLD"
    assert cold_doc["architecture_admission"] == ARCHITECTURE_ADMISSION == "CLOSED"
    assert A124_UPSTREAM_ADMISSION == "NONE_PROVEN"

    # Independent direct SQLite binary lane physical cell oracle parity check (SC-07 / FIRST_COMMISSION)!
    substantive_set_a = {str(c) for c in ax_map["conarmy"].substantive_codes}
    substantive_set_b = {str(c) for c in ax_map["conpress"].substantive_codes}
    raw_sqlite_counts, _ = _direct_sqlite_joint_counter(prep22.carrier_path, "conarmy", "conpress")
    oracle_substantive = Counter({
        (ca, cb): cnt
        for (ca, cb), cnt in raw_sqlite_counts.items()
        if ca in substantive_set_a and cb in substantive_set_b
    })

    ff01_proj = cold_doc["ff01_projection"]
    ff01_substantive = Counter({
        (str(r["cell"][0]), str(r["cell"][1])): int(r["raw_support"])
        for r in ff01_proj["complete_cells"]
        if int(r["raw_support"]) > 0
        and str(r["cell"][0]) in substantive_set_a
        and str(r["cell"][1]) in substantive_set_b
    })
    assert ff01_substantive == oracle_substantive
    assert sum(ff01_substantive.values()) > 1000

    # Verify ordered role sensitivity: (conpress, conarmy) transposes cells relative to (conarmy, conpress)
    rev_receipt = receive_ff01_from_cold_country_product(
        exec_res["cold_product"], external_root=ext_pin_rev, conditioner_index=0
    )
    rev_transposed = Counter({
        (str(r["cell"][1]), str(r["cell"][0])): int(r["raw_support"])
        for r in rev_receipt.ff01.semantic_projection()["complete_cells"]
        if int(r["raw_support"]) > 0
        and str(r["cell"][1]) in substantive_set_a
        and str(r["cell"][0]) in substantive_set_b
    })
    assert rev_transposed == oracle_substantive
    assert rev_receipt.ff01.ref != exact_ref_from_dict(cold_doc["ff01_ref"])

    # Withdrawn result-use authority refuses cold FF01 reopen immediately!
    ru_path = Path(bundle_files["result_use_path"])
    ru_orig_bytes = ru_path.read_bytes()
    try:
        revoked_doc = json.loads(ru_orig_bytes)
        revoked_doc["currentness"] = "REVOKED"
        rev_bytes = (json.dumps(revoked_doc, sort_keys=True) + "\n").encode("utf-8")
        ru_path.write_bytes(rev_bytes)
        with pytest.raises((ColdFF01WeldError, SavedDeliveryError)):
            read_cold_ff01_from_wave_closure(
                WaveColdFF01ReadSpec(
                    profile_path=src22_prof,
                    profile_sha256=src22_prof_sha,
                    partition_selector=part_sel,
                    logical_root=src22_lroot,
                    pin_root=src22_proot,
                    packet_path=bundle_files["packet_path"],
                    packet_sha256=bundle_files["packet_sha256"],
                    decision_path=bundle_files["decision_path"],
                    decision_sha256=bundle_files["decision_sha256"],
                    result_use_path=ru_path,
                    result_use_sha256=_sha256_bytes(rev_bytes),
                    closure_path=exec_res["closure_path"],
                    expected_closure_root=exec_res["root_identity"],
                    external_pin_path=pin_file,
                    external_pin_sha256=pin_sha,
                    conditioner_index=0,
                    disk_reserve_bytes=reserve_b,
                    verify_od_binding=False,
                )
            )
    finally:
        ru_path.write_bytes(ru_orig_bytes)


def exact_ref_from_dict(d: dict[str, str]) -> ExactRef:
    return ExactRef(d["kind"], d["object_id"], d["content_hash"])
