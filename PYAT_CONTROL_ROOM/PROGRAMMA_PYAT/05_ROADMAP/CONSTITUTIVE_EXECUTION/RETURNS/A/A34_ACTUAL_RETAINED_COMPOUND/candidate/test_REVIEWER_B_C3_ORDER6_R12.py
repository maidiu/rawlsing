"""Independent Hostile Reviewer B Court — Order 6 / R12 (First Commission T01-T23 + CEI T42-T43) & Plan R2/R3.

Zero `assert` statements (`0` `ast.Assert` nodes) so `PYTHONHASHSEED=89 python3 -B -O`
executes 100% of checks without bytecode optimization stripping.

22 atomic test functions map 1-to-1 to every adversarial vector (AV-01 .. AV-08),
every itemized Reviewer B defect (16 defect-exposing cases across RVB-R12-01 .. RVB-R12-09),
and 6 GREEN_VERIFIED positive/invariant controls so JUnit XML captures an independent
failure witness for every genuine defect in BEFORE_REPAIR (on unmodified R12 588e5bba...)
and 22/22 PASS across both seeds in AFTER_REPAIR (on repaired R13).
"""
from __future__ import annotations

import ast
from collections import Counter
import gc
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import statistics
import subprocess
import sys
from time import perf_counter
from typing import Any, Callable
from unittest.mock import MagicMock
import zipfile

import B131_HIGHER_ORDER_DISCOVERY as b131
from PYAT_OD_HARMONIZER_COMPILER import (
    parse_code_scalar,
    write_country_issuance_bundle,
)
from PYAT_OPERATOR_COLD_FF01_WELD import (
    A124_UPSTREAM_ADMISSION,
    ARCHITECTURE_ADMISSION,
    ColdFF01WeldError,
    PERMISSION_ORIGINAL_GRANTED,
    PortableObservationHarness,
    RECEIVING_STATUS,
    SCHEMA_EXTERNAL_PIN,
    TreisarF03Coordinate,
    TreisarF08Override,
    build_synthetic_binary_estate_and_workload,
    compile_prospective_wave_form_workload,
    default_prospective_wave_policy,
    extract_external_root_pin_for_custodian,
    freeze_sourcefree_cold_ff01_sidecar_and_pin,
    receive_ff01_from_cold_country_product,
    reconcile_estate_edition_roster,
    verify_treisar_f03_f08_semantic_parity,
)
from PYAT_PRODUCTION_OPERATOR import (
    WaveColdFF01ReadSpec,
    WavePartitionExecutionSpec,
    observe_universal_wave_workload,
    read_cold_ff01_from_wave_closure,
)
from PYAT_R13_COUNTRY_ADAPTER import R13DependencyError, resolve_r13_roots
from PYAT_WAVE_R157_ADAPTER import make_pinned_result_use_resolver
from UNIVERSAL_ALIGNMENT import (
    AttributeTranslation,
    Crosswalk,
    EntityTranslation,
    TemporalTranslation,
    align_fabric,
    align_fabric_qualified,
    translate_concept,
)
from UNIVERSAL_CONCEPT_FORMATION import induce_concepts
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Bundle,
    Entity,
    EvidenceFabric,
    Source,
    canonical,
    observe,
)
from UNIVERSAL_STRUCTURAL_EXPLANATION import Equation, StructuralAccount
from UNIVERSAL_TRAJECTORY_STRUCTURE import (
    TemporalGrain,
    abduce_trajectory,
    derive_point_velocity,
)
from mastra.field import (
    VetoCutCursor,
    solve_veto_cuts,
)
from rawlsing_next.field_forge_generic_empirical_ingress import FF01GenericIngressError
from rawlsing_next.pre553_country_numeric_carrier import (
    CountryReader,
    CountryWorkloadSession,
    _read_dictionary,
    _unpack,
)
from rawlsing_next.pre553_empirical_objects import (
    ExactRef,
    canonical_json,
    semantic_hash,
)
from rawlsing_next.pre553_s04_ff01_consumer import S04FF01SeamError
from rawlsing_next.pre553_saved_c11_admission import SavedC11Admission
from rawlsing_next.pre553_saved_durable_delivery import (
    SavedResumePin,
    execute_publish_saved,
    open_saved_product,
)
from rawlsing_next.pre553_source_direct_parquet_estate import DirectEstateError
from rawlsing_next.universal_grammar.types import (
    DirectionGrant,
    ELIGIBLE,
    GrammarPolicy,
)


def _must(condition: Any, message: str = "hostile check failed") -> None:
    if not condition:
        raise AssertionError(message)


def _must_raise(
    exc_types: type[BaseException] | tuple[type[BaseException], ...],
    fn: Callable[[], Any],
    *,
    match: str | None = None,
    label: str = "expected exception",
) -> BaseException:
    try:
        res = fn()
    except exc_types as exc:
        if match is not None and match.lower() not in str(exc).lower():
            raise AssertionError(
                f"{label}: expected match {match!r}, got {type(exc).__name__}({exc})"
            ) from exc
        return exc
    except BaseException as exc:
        raise AssertionError(
            f"{label}: expected {exc_types}, got unexpected {type(exc).__name__}: {exc}"
        ) from exc
    raise AssertionError(f"{label}: did not raise {exc_types}; returned {res!r}")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _candidate_root() -> Path:
    env_root = os.environ.get("C3_CANDIDATE_ROOT", "").strip()
    if env_root:
        return Path(env_root).resolve()
    here = Path(__file__).resolve().parent
    if (here / "PYAT_OPERATOR_COLD_FF01_WELD.py").is_file():
        return here
    return Path.cwd().resolve()


def _ref_workspace() -> Path:
    env_ws = os.environ.get("PYAT_WORKSPACE_ROOT", "").strip()
    if env_ws and Path(env_ws).is_dir():
        return Path(env_ws).resolve()
    fallback = Path("/working_dir/c_dfa7dcc2e0f37213")
    if fallback.is_dir():
        return fallback
    return Path.cwd().resolve()


def _locate_plan_dir() -> Path:
    env_plan = os.environ.get("C3_PLAN_BUNDLE_DIR", "").strip()
    if env_plan and Path(env_plan).is_dir():
        return Path(env_plan).resolve()
    local_r3 = Path("/working_dir/c_1b04b5f5ff2e4924/staging/plan_r3_stage/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R3")
    if local_r3.is_dir():
        return local_r3
    local_r2 = Path("/working_dir/c_1b04b5f5ff2e4924/staging/plan_r2_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R2")
    if local_r2.is_dir():
        return local_r2
    ref_r2 = _ref_workspace() / "artifacts/file_generation/ttl=63d/intermediate/c3_plan_r2_clean_stage"
    matches = sorted(ref_r2.rglob("plan.json")) if ref_r2.is_dir() else []
    _must(bool(matches), "unable to locate Plan R2/R3 directory")
    return matches[0].parent


def _disk_reserve(path: Path) -> int:
    free_b = shutil.disk_usage(path).free
    return 8 * (1024 ** 3) if free_b >= 9 * (1024 ** 3) else 1 * (1024 ** 3)


def _mk_ref(kind: str, tag: str) -> ExactRef:
    h = semantic_hash({"kind": kind, "tag": tag})
    return ExactRef(kind, f"urn:rawlsing:rvb-order6:{kind.lower()}:{tag}:{h[:16]}", h)


def _direct_sqlite_joint_counter(sqlite_path: Path, var_a: str, var_b: str) -> tuple[Counter, int]:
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


# ===========================================================================
# 0. STANDING LOCKS, AST ZERO-ASSERT, VOCABULARY & IMPORT DECOUPLING (GREEN)
# ===========================================================================


def test_locks_00_standing_governance_ast_zero_assert_vocab_and_order5_decoupling():
    cand = _candidate_root()
    _must(ARCHITECTURE_ADMISSION == "CLOSED", "ARCHITECTURE_ADMISSION lock broken")
    _must(A124_UPSTREAM_ADMISSION == "NONE_PROVEN", "A124_UPSTREAM_ADMISSION lock broken")
    _must(RECEIVING_STATUS == "HQ_CURRENTNESS_HOLD", "RECEIVING_STATUS lock broken")

    import PYAT_SEAM_PROPOSED_WIRE_V1 as seam_mod
    _must(
        dict(seam_mod.WP3_SEALED_ROOT_LOCK) == {
            "contracts_sha256": "cabdfe33212601041a075d436ccad697e5e431af5daf66245f4c2889c58dffe1",
            "integral_sha256": "d539b8053cac457673ef23fc3638178fc1e0f42136e2d813b968c64ea3f52aef",
            "contract0_sha256": "65358cad81dd0cd6d4cac30ee7b35403774f5eae377cb340ffef5f8e9156f28b",
            "contract1_sha256": "463d82bd26817be125a3dad56d621a611425b5f92783e095b20768a21dd5fb24",
        },
        "WP3_SEALED_ROOT_LOCK drifted",
    )

    checked_files = [
        cand / "PYAT_OPERATOR_COLD_FF01_WELD.py",
        cand / "PYAT_PRODUCTION_OPERATOR.py",
        cand / "PYAT_R13_COUNTRY_ADAPTER.py",
        cand / "mastra/field.py",
        cand / "UNIVERSAL_ALIGNMENT.py",
        cand / "UNIVERSAL_TRAJECTORY_STRUCTURE.py",
        Path(__file__).resolve(),
    ]
    for fpath in checked_files:
        tree = ast.parse(fpath.read_bytes(), filename=str(fpath))
        assert_lines = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
        _must(not assert_lines, f"{fpath.name} contains forbidden ast.Assert at {assert_lines}")

    forbidden_tokens = (
        "survey", "respondent", "questionnaire", "barometer", "world values",
        "arab", "i03", "s04", "country", "wave",
    )
    for rel_u in ("UNIVERSAL_ALIGNMENT.py", "UNIVERSAL_TRAJECTORY_STRUCTURE.py"):
        low = (cand / rel_u).read_text(encoding="utf-8").lower()
        leaked = [tok for tok in forbidden_tokens if tok in low]
        _must(not leaked, f"{rel_u} leaked forbidden domain tokens: {leaked}")

    sub_code = (
        "import importlib, json, sys\n"
        "from pathlib import Path\n"
        "mods = [\n"
        "    'PYAT_C1_CONVERGENCE_GATE', 'PYAT_F7_HISTORICAL_CHANGE',\n"
        "    'PYAT_N9_N10W_WORLD_SERVICE', 'PYAT_SEAM_PROPOSED_WIRE_V1',\n"
        "    'PYAT_F6_CROSS_SOURCE_COMPOSITION',\n"
        "]\n"
        "banned = (\n"
        "    '_test_only_gss_slice_fixture', 'authored_world_handoff',\n"
        "    'c175_material_world_preview', 'construct_parent', 'researchledger',\n"
        "    'sorok_owner_dependency', 'temporal_method_candidate',\n"
        "    'um_sorok_organism', 'um_sorok_organism_r3',\n"
        ")\n"
        "for m in mods:\n"
        "    importlib.import_module(m)\n"
        "pins = sys.modules['PYAT_N9_N10W_WORLD_SERVICE'].pin_runtime_import_origins(Path.cwd().resolve())\n"
        "coupled = sorted(k for k in sys.modules if any(b in k.lower() for b in banned))\n"
        "print(json.dumps({'coupled_loaded': coupled, 'pin_count': len(pins)}))\n"
    )
    env = {**os.environ, "PYTHONPATH": str(cand), "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run(
        [sys.executable, "-B", "-c", sub_code],
        cwd=cand,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout)
    _must(payload["coupled_loaded"] == [], f"Order-5 decoupling violated: {payload}")


# ===========================================================================
# AV-01 (T04): PortableObservationHarness & resolve_r13_roots
# ===========================================================================


def test_av01_rvb_r12_01a_harness_physical_cell_decodes_wired_to_real_decode_events(tmp_path):
    """RVB-R12-01a: ObservationSnapshot.physical_cell_decodes must count real physical cell decodes (not stay dead at 0)."""
    rows = [
        {"X": 0, "Y": 0, "Z": 0},
        {"X": 0, "Y": 1, "Z": 1},
        {"X": 1, "Y": 0, "Z": 1},
        {"X": 1, "Y": 1, "Z": 0},
    ]
    with PortableObservationHarness("outer_h", watched_root=tmp_path / "s2f") as outer_h:
        fx = build_synthetic_binary_estate_and_workload(
            tag="RVB01A",
            rows=rows,
            variables=("X", "Y", "Z"),
            estate_root=tmp_path / "estate",
            joint_targets=("X", "Y", "Z"),
            conditional_target="Z",
            conditional_filters={"X": 0, "Y": 0},
        )
        with PortableObservationHarness("inner_h", watched_root=tmp_path / "s2f") as inner_h:
            pub = execute_publish_saved(
                fx["workload"],
                fx["resolver"],
                host=fx["host"],
                purpose=fx["purpose"],
                saved_admission_factory=fx["make_admission"],
                root_dir=tmp_path / "s2f",
            )
        inner_snap = inner_h.snapshot()
        cold = open_saved_product(
            pub.receipt.root_path,
            expected_root=pub.receipt.root_identity,
            expected_release_ref=fx["estate_receipt"].reconstructed_v1_release_ref,
            expected_saved_manifest_sha256=fx["estate_receipt"].manifest_sha256,
            workload=fx["workload"],
            resolver=fx["resolver"],
            host=fx["host"],
            purpose=fx["purpose"],
        )
        ext_pin = extract_external_root_pin_for_custodian(cold, fx["joint_query"].ref)
        with PortableObservationHarness("cold_inner") as cold_h:
            receive_ff01_from_cold_country_product(cold, external_root=ext_pin, conditioner_index=0)
        cold_snap = cold_h.snapshot(require_value_read=True)

    outer_snap = outer_h.snapshot(require_value_read=True)
    _must(
        outer_snap.physical_cell_decodes >= 16,
        f"physical_cell_decodes remained dead at {outer_snap.physical_cell_decodes}",
    )
    _must(inner_snap.i03_calls == 2 and outer_snap.i03_calls == 2, "nested i03_calls mismatch")
    _must(cold_snap.physical_cell_decodes == 0 and cold_snap.i03_calls == 0, "cold FF01 decoded cells or ran I03")

    gss_dir = _ref_workspace() / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/gss_carriers_ro/SRC22_GSS2016"
    if gss_dir.is_dir():
        from PYAT_GSS_MULTIWAVE_WORKLOADS import build_selected_slot_gss_r157_estate
        ectx = build_selected_slot_gss_r157_estate(
            source_id="SRC22",
            survey_name="GSS2016",
            wave_year_str="2016",
            extracted_carrier_dir=gss_dir,
            selected_response_fields=("conarmy", "conpress"),
            question_texts={"conarmy": "Military", "conpress": "Press"},
            harmonizer_index=None,
            work_dir=tmp_path / "rvb01_src22",
        )
        prep = ectx["prepared"]
        with PortableObservationHarness("sqlite_decode_probe") as h_sql:
            with CountryReader(prep.carrier_path, prep.physical_receipt, require_current=lambda: None) as reader:
                taken = [c for _, c in zip(range(20), reader.iter_cells())]
        s_sql = h_sql.snapshot()
        _must(len(taken) == 20 and s_sql.physical_cell_decodes >= 20, f"CountryReader decodes not counted: {s_sql}")


def test_av01_rvb_r12_01b_harness_exception_unwind_same_instance_reentry_and_zero_magicmock(tmp_path):
    """RVB-R12-01b: PortableObservationHarness must refuse same-instance re-entry (preventing leaked patches) and avoid MagicMock."""
    import rawlsing_next.pre553_carrier_execution as ce_mod
    import rawlsing_next.pre553_durable_empirical_closure as dec_mod
    import rawlsing_next.pre553_prepared_saved_i03 as psi_mod
    import rawlsing_next.pre553_s04_ff01_consumer as ff_mod
    import rawlsing_next.pre553_saved_durable_delivery as sdd_mod

    saved = {
        "connect": sqlite3.connect,
        "cws_init": CountryWorkloadSession.__init__,
        "sca_open": SavedC11Admission.__dict__["open"],
        "cn_exec": ce_mod.CarrierNeutralResearchExecutor.execute_i03,
        "psi_exec": psi_mod.PreparedI03Session.execute_i03,
        "dec_pub": dec_mod.publish_empirical_closure,
        "sdd_pub": sdd_mod.publish_empirical_closure,
        "dec_open": dec_mod.open_empirical_closure,
        "sdd_open": sdd_mod.open_empirical_closure,
        "ff01": ff_mod.receive_ff01_from_s04,
    }

    class _SyntheticCrash(RuntimeError):
        pass

    # Verify exception unwind restores all 10 patched callables cleanly
    h_unwind = PortableObservationHarness("unwind_only", watched_root=tmp_path)

    def _crash_only():
        with h_unwind:
            raise _SyntheticCrash("boom")

    _must_raise(_SyntheticCrash, _crash_only, label="exception unwind")
    _must(sqlite3.connect is saved["connect"], "sqlite3.connect not restored on exception")
    _must(CountryWorkloadSession.__init__ is saved["cws_init"], "CountryWorkloadSession.__init__ not restored")
    _must(SavedC11Admission.__dict__["open"] is saved["sca_open"], "SavedC11Admission.open not restored")

    # Same-instance re-entry must refuse with ColdFF01WeldError AND zero MagicMocks installed
    h_same = PortableObservationHarness("same_instance")
    try:
        with h_same:
            _must(
                not isinstance(sqlite3.connect, MagicMock),
                "PortableObservationHarness installed MagicMock onto sqlite3.connect",
            )
            _must_raise(
                ColdFF01WeldError,
                lambda: h_same.__enter__(),
                match="ALREADY_ACTIVE",
                label="same-instance PortableObservationHarness re-entry",
            )
    finally:
        # Clean up if unpatched R12 leaked an ExitStack during same-instance re-entry
        sqlite3.connect = saved["connect"]
        CountryWorkloadSession.__init__ = saved["cws_init"]
        setattr(SavedC11Admission, "open", saved["sca_open"])
        ce_mod.CarrierNeutralResearchExecutor.execute_i03 = saved["cn_exec"]
        psi_mod.PreparedI03Session.execute_i03 = saved["psi_exec"]
        dec_mod.publish_empirical_closure = saved["dec_pub"]
        sdd_mod.publish_empirical_closure = saved["sdd_pub"]
        dec_mod.open_empirical_closure = saved["dec_open"]
        sdd_mod.open_empirical_closure = saved["sdd_open"]
        ff_mod.receive_ff01_from_s04 = saved["ff01"]


def test_av01_rvb_r12_02_resolve_r13_roots_whitespace_env_file_vs_dir_and_require_existing(tmp_path, monkeypatch):
    """RVB-R12-02: resolve_r13_roots must trim env vars, reject empty overrides, and verify production_root dir."""
    cand = _candidate_root()
    real_wt = tmp_path / "real_wt"
    (real_wt / "tools").mkdir(parents=True)
    shutil.copy2(
        cand / "tools" / "pyat_src04_original_preparation.py",
        real_wt / "tools" / "pyat_src04_original_preparation.py",
    )
    real_proj = tmp_path / "real_proj"
    (real_proj / "provider").mkdir(parents=True)
    (real_proj / "inputs").mkdir(parents=True)
    (real_proj / "provider" / "SRC04_owner_provider.py").write_text("# stub\n", encoding="utf-8")
    (real_proj / "inputs" / "SRC04.bound-profile.candidate.json").write_text("{}\n", encoding="utf-8")
    real_prod = tmp_path / "real_prod"
    real_prod.mkdir()

    monkeypatch.setenv("PYAT_R13_WORKTREE", f"  {real_wt}  \n")
    monkeypatch.setenv("PYAT_R13_PROJECT_ROOT", f"\t{real_proj}  ")
    monkeypatch.setenv("PYAT_PRODUCTION_RUN_ROOT", f" {real_prod} ")
    res_ws = resolve_r13_roots(require_existing=True)
    _must(
        res_ws.worktree_tools_present and res_ws.project_provider_present and res_ws.production_root_present,
        f"whitespace env vars corrupted root resolution: {res_ws}",
    )

    _must_raise(R13DependencyError, lambda: resolve_r13_roots(worktree="   "), label="whitespace worktree")
    _must_raise(R13DependencyError, lambda: resolve_r13_roots(project_root=""), label="empty project_root")
    _must_raise(R13DependencyError, lambda: resolve_r13_roots(production_root=""), label="empty production_root")

    file_not_dir = tmp_path / "not_a_dir.txt"
    file_not_dir.write_text("file\n", encoding="utf-8")
    _must_raise(
        R13DependencyError,
        lambda: resolve_r13_roots(
            worktree=real_wt,
            project_root=real_proj,
            production_root=file_not_dir,
            require_existing=True,
        ),
        label="file-instead-of-directory production_root under require_existing=True",
    )

    sym_wt = tmp_path / "sym_wt"
    sym_wt.symlink_to(real_wt)
    prev_cwd = Path.cwd()
    try:
        os.chdir(tmp_path)
        monkeypatch.setenv("PYAT_R13_WORKTREE", "sym_wt")
        monkeypatch.setenv("PYAT_R13_PROJECT_ROOT", "real_proj")
        monkeypatch.setenv("PYAT_PRODUCTION_RUN_ROOT", "real_prod")
        rel_res = resolve_r13_roots(require_existing=True)
        _must(rel_res.worktree.is_absolute(), f"relative env path stayed relative: {rel_res.worktree}")
    finally:
        os.chdir(prev_cwd)


# ===========================================================================
# AV-02 (T05 / T08): Roster Conservation & TREISAR Six-Coordinate F03/F08 Parity
# ===========================================================================


def test_av02_rvb_r12_03a_roster_reconciliation_rejects_bool_negative_and_spoofed_slots():
    """RVB-R12-03a: reconcile_estate_edition_roster must reject bool/negative counts and spoofed empty_slot."""
    plan_dir = _locate_plan_dir()
    base_waves = json.loads((plan_dir / "plan.json").read_text(encoding="utf-8"))["waves"]
    ok = reconcile_estate_edition_roster(base_waves)
    _must(ok["active_partitions"] == 334 and ok["total_slots"] == 336, "valid 36-wave roster failed")

    bool_spoof = [dict(w) for w in base_waves]
    idx_one = next(i for i, w in enumerate(bool_spoof) if w.get("active_reported") == 1)
    bool_spoof[idx_one]["active_reported"] = True
    _must_raise(
        ColdFF01WeldError,
        lambda: reconcile_estate_edition_roster(bool_spoof),
        label="bool True in active_reported",
    )

    neg_spoof = [dict(w) for w in base_waves]
    neg_spoof[0]["active_reported"] = -3
    neg_spoof[1]["active_reported"] = int(neg_spoof[1].get("active_reported") or 0) + 3 + int(base_waves[0].get("active_reported") or 0)
    _must_raise(
        ColdFF01WeldError,
        lambda: reconcile_estate_edition_roster(neg_spoof),
        label="negative active_reported with conserved 334 sum",
    )

    idx_es = next(i for i, w in enumerate(base_waves) if w.get("empty_slot"))
    for bad_slot in (True, "   "):
        spoof_es = [dict(w) for w in base_waves]
        spoof_es[idx_es]["empty_slot"] = bad_slot
        _must_raise(
            ColdFF01WeldError,
            lambda s=spoof_es: reconcile_estate_edition_roster(s),
            label=f"spoofed empty_slot={bad_slot!r}",
        )


def test_av02_rvb_r12_03b_treisar_f08_invalid_polarity_and_modality_domain_bypass():
    """RVB-R12-03b: TreisarF08Override must reject invalid replacement_polarity/modality and bool F03 domain."""
    ov_ref = _mk_ref("TREISAR_F08_DECISION", "v64-f08")
    _must_raise(
        ColdFF01WeldError,
        lambda: TreisarF08Override(
            override_id="OV-BOGUS-POL",
            target_field_name="V64",
            authority_ref=ov_ref,
            override_kind="F08_DIRECTION_OVERRIDE",
            replacement_polarity="BOGUS_POLARITY",
        ),
        label="invalid replacement_polarity on TreisarF08Override",
    )
    _must_raise(
        ColdFF01WeldError,
        lambda: TreisarF08Override(
            override_id="OV-BOGUS-MOD",
            target_field_name="V64",
            authority_ref=ov_ref,
            override_kind="F08_MODALITY_OVERRIDE",
            replacement_modality="BOGUS_MODALITY",
        ),
        label="invalid replacement_modality on TreisarF08Override",
    )
    _must_raise(
        ColdFF01WeldError,
        lambda: TreisarF03Coordinate(
            field_name="V64",
            proposition="p",
            role="PRACTICE_AXIS",
            direction_polarity="ASCENDING",
            source_language="sv",
            category_domain=(True, False),
            modality="OBSERVED_ACTION_PRACTICE",
            evidence_anchor="A",
        ),
        label="bool category_domain in TreisarF03Coordinate",
    )


def test_av02_rvb_r12_03c_treisar_od_case_collision_and_cyclic_or_dangling_supersedes_ref():
    """RVB-R12-03c: verify_treisar_f03_f08_semantic_parity must reject case-colliding OD keys and cyclic/dangling supersedes_ref."""
    f03 = TreisarF03Coordinate(
        field_name="V64",
        proposition="church_attendance_frequency",
        role="PRACTICE_AXIS",
        direction_polarity="ASCENDING",
        source_language="sv",
        category_domain=(1, 2),
        modality="OBSERVED_ACTION_PRACTICE",
        evidence_anchor="WVS1_CODEBOOK_V64",
    )
    ov_ref = _mk_ref("TREISAR_F08_DECISION", "v64-f08")

    od_collide_map = {
        "fields": {
            "v64": {"status": "W6_CONFLICT", "codes": {"1": "A", "2": "B"}},
            "V64": {"status": "CLEAN", "codes": {"1": "A", "2": "B"}},
        }
    }
    _must_raise(
        ColdFF01WeldError,
        lambda: verify_treisar_f03_f08_semantic_parity(
            source_id="SRC33", od_document=od_collide_map, f03=f03
        ),
        label="case-colliding OD mapping keys v64 vs V64",
    )
    od_collide_seq = {
        "records": [
            {"variable": "v64", "status": "AMBIGUOUS", "codes": {"1": "A", "2": "B"}},
            {"variable": "V64", "status": "CLEAN", "codes": {"1": "A", "2": "B"}},
        ]
    }
    _must_raise(
        ColdFF01WeldError,
        lambda: verify_treisar_f03_f08_semantic_parity(
            source_id="SRC33", od_document=od_collide_seq, f03=f03
        ),
        label="case-colliding OD sequence records v64 vs V64",
    )

    clean_od = {"fields": {"V64": {"status": "CLEAN", "codes": {"1": "A", "2": "B"}}}}

    ov_dangling = TreisarF08Override(
        override_id="OV-1",
        target_field_name="V64",
        authority_ref=ov_ref,
        override_kind="F08_DIRECTION_OVERRIDE",
        replacement_polarity="DESCENDING",
        supersedes_ref="GHOST-OV-0",
    )
    _must_raise(
        ColdFF01WeldError,
        lambda: verify_treisar_f03_f08_semantic_parity(
            source_id="SRC33", od_document=clean_od, f03=f03, f08_overrides=(ov_dangling,)
        ),
        label="single override with dangling supersedes_ref",
    )

    ov_cyc_a = TreisarF08Override(
        override_id="OV-A",
        target_field_name="V64",
        authority_ref=ov_ref,
        override_kind="F08_DIRECTION_OVERRIDE",
        replacement_polarity="DESCENDING",
        supersedes_ref="OV-B",
    )
    ov_cyc_b = TreisarF08Override(
        override_id="OV-B",
        target_field_name="V64",
        authority_ref=ov_ref,
        override_kind="F08_DIRECTION_OVERRIDE",
        replacement_polarity="BIPOLAR_SYMMETRIC",
        supersedes_ref="OV-A",
    )
    ov_third = TreisarF08Override(
        override_id="OV-THIRD",
        target_field_name="V64",
        authority_ref=ov_ref,
        override_kind="F08_DIRECTION_OVERRIDE",
        replacement_polarity="NOMINAL_UNORDERED",
    )
    _must_raise(
        ColdFF01WeldError,
        lambda: verify_treisar_f03_f08_semantic_parity(
            source_id="SRC33",
            od_document=clean_od,
            f03=f03,
            f08_overrides=(ov_cyc_a, ov_cyc_b, ov_third),
        ),
        label="2-cycle + third override silently cancelling cycle",
    )


# ===========================================================================
# AV-03 (T13 / T14): Synthetic Binary Estate Domain Guards, Moved Scratch & Resume
# ===========================================================================


def test_av03_rvb_r12_04_synthetic_binary_estate_rejects_bool_missing_keys_and_nonbinary(tmp_path):
    """RVB-R12-04: build_synthetic_binary_estate_and_workload must reject bools, non-{0,1}, and wrong row keys."""
    _must_raise(
        ColdFF01WeldError,
        lambda: build_synthetic_binary_estate_and_workload(
            tag="BOOL-CELL",
            rows=[{"X": True, "Y": 0, "Z": 0}],
            variables=("X", "Y", "Z"),
            estate_root=tmp_path / "e1",
            joint_targets=("X", "Y"),
            conditional_target="Z",
            conditional_filters={"X": 0},
        ),
        label="bool cell value True",
    )
    _must_raise(
        ColdFF01WeldError,
        lambda: build_synthetic_binary_estate_and_workload(
            tag="MISSING-KEY",
            rows=[{"X": 0, "Y": 1}],
            variables=("X", "Y", "Z"),
            estate_root=tmp_path / "e2",
            joint_targets=("X", "Y"),
            conditional_target="Z",
            conditional_filters={"X": 0},
        ),
        label="missing variable key Z in row",
    )
    _must_raise(
        ColdFF01WeldError,
        lambda: build_synthetic_binary_estate_and_workload(
            tag="EXTRA-KEY",
            rows=[{"X": 0, "Y": 1, "Z": 0, "UNDECLARED": 1}],
            variables=("X", "Y", "Z"),
            estate_root=tmp_path / "e3",
            joint_targets=("X", "Y"),
            conditional_target="Z",
            conditional_filters={"X": 0},
        ),
        label="undeclared extra key in row",
    )
    _must_raise(
        ColdFF01WeldError,
        lambda: build_synthetic_binary_estate_and_workload(
            tag="NON-BINARY",
            rows=[{"X": 0, "Y": 1, "Z": 2}],
            variables=("X", "Y", "Z"),
            estate_root=tmp_path / "e4",
            joint_targets=("X", "Y"),
            conditional_target="Z",
            conditional_filters={"X": 0},
        ),
        label="non-binary value 2",
    )
    _must_raise(
        ColdFF01WeldError,
        lambda: build_synthetic_binary_estate_and_workload(
            tag="BOOL-FILTER",
            rows=[{"X": 0, "Y": 1, "Z": 0}],
            variables=("X", "Y", "Z"),
            estate_root=tmp_path / "e5",
            joint_targets=("X", "Y"),
            conditional_target="Z",
            conditional_filters={"X": True},
        ),
        label="bool conditional filter value",
    )


def test_av03_green_moved_scratch_cold_reopen_resume_pin_tampering_and_revocation(tmp_path):
    """GREEN control: moved scratch root after deleting original staging root + SavedResumePin tampering & revocation."""
    orig_stage = tmp_path / "orig_stage"
    moved_stage = tmp_path / "moved_stage"
    rows = [
        {"X": 0, "Y": 0, "Z": 0},
        {"X": 0, "Y": 1, "Z": 1},
        {"X": 1, "Y": 0, "Z": 1},
        {"X": 1, "Y": 1, "Z": 0},
    ]
    fx = build_synthetic_binary_estate_and_workload(
        tag="AV03-CTRL",
        rows=rows,
        variables=("X", "Y", "Z"),
        estate_root=orig_stage / "estate",
        joint_targets=("X", "Y", "Z"),
        conditional_target="Z",
        conditional_filters={"X": 0, "Y": 0},
    )
    shutil.copytree(orig_stage, moved_stage)
    shutil.rmtree(orig_stage)
    _must(not orig_stage.exists(), "orig_stage should be deleted")

    moved_root = moved_stage / "estate"
    rel_dir = Path(fx["estate_receipt"].path).relative_to(orig_stage / "estate")
    moved_exact = moved_root / rel_dir
    live_flag = {"ok": True}

    def _admission():
        return SavedC11Admission.open(
            root=moved_root,
            exact_path=moved_exact,
            independently_held_manifest_sha256=fx["estate_receipt"].manifest_sha256,
            independently_held_i02=fx["estate_receipt"].i02,
            release_ref=fx["estate_receipt"].reconstructed_v1_release_ref,
            runtime_catalog=fx["catalog"],
            current_authorizer=lambda _i02: live_flag["ok"],
        )

    pins: list[SavedResumePin] = []
    partial = execute_publish_saved(
        fx["workload"],
        fx["resolver"],
        host=fx["host"],
        purpose=fx["purpose"],
        saved_admission_factory=_admission,
        root_dir=moved_stage / "s2f",
        max_units=1,
        checkpoint_every=1,
        checkpoint_observer=lambda p, _pub: pins.append(p),
    )
    _must(not partial.complete and len(pins) == 1, "expected 1 checkpoint pin")
    p0 = pins[0]

    for bad_pin, lbl in (
        (SavedResumePin(p0.closure_path, "0" * 64, p0.expected_release_ref, p0.expected_saved_manifest_sha256), "swapped root"),
        (SavedResumePin(p0.closure_path, p0.expected_root, p0.expected_release_ref, "f" * 64), "swapped manifest sha"),
        (SavedResumePin(p0.closure_path, p0.expected_root, _mk_ref("REL", "swap"), p0.expected_saved_manifest_sha256), "swapped release ref"),
    ):
        _must_raise(
            Exception,
            lambda bp=bad_pin: execute_publish_saved(
                fx["workload"],
                fx["resolver"],
                host=fx["host"],
                purpose=fx["purpose"],
                saved_admission_factory=_admission,
                root_dir=moved_stage / "s2f",
                resume_from=bp,
            ),
            label=lbl,
        )

    live_flag["ok"] = False
    _must_raise(
        DirectEstateError,
        lambda: execute_publish_saved(
            fx["workload"],
            fx["resolver"],
            host=fx["host"],
            purpose=fx["purpose"],
            saved_admission_factory=_admission,
            root_dir=moved_stage / "s2f",
            resume_from=p0,
        ),
        label="mid-checkpoint authority revocation",
    )


# ===========================================================================
# AV-04 (T18 / T19): Prospective universal_grammar Lowering & execution_budget
# ===========================================================================


def test_av04_rvb_r12_05a_prospective_lowering_f2_without_unary_f1_defers_discovery_without_crash(tmp_path):
    """RVB-R12-05a: conditioned F2 without baseline unary F1 must defer discovery rule rather than crashing."""
    from PYAT_GSS_MULTIWAVE_WORKLOADS import build_selected_slot_gss_r157_estate

    gss_dir = _ref_workspace() / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/gss_carriers_ro/SRC22_GSS2016"
    _must(gss_dir.is_dir(), f"missing GSS carrier at {gss_dir}")
    ectx = build_selected_slot_gss_r157_estate(
        source_id="SRC22",
        survey_name="GSS2016",
        wave_year_str="2016",
        extracted_carrier_dir=gss_dir,
        selected_response_fields=("conarmy", "conpress", "conbus"),
        question_texts={"conarmy": "Military", "conpress": "Press", "conbus": "Business"},
        harmonizer_index=None,
        work_dir=tmp_path / "av04a_src22",
    )
    prep = ectx["prepared"]
    ax_map = dict(ectx["axis_specs_by_name"])

    def _compile(**kw):
        args = dict(
            source_id="SRC22",
            wave_label="GSS_2016",
            edition_sha256=prep.physical_receipt.source_sha256,
            partition_key=prep.partition_key,
            projection=prep.projection,
            release_identity=prep.release_identity,
            physical_receipt=prep.physical_receipt,
            od_document={},
            candidate_fields=("conarmy", "conpress", "conbus"),
            axis_specs_override=ax_map,
            principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", "av04a"),
            source_permission_ref=_mk_ref("SOURCE_PERMISSION", "av04a"),
            scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", "av04a"),),
            source_factory_ref=_mk_ref("SOURCE_FACTORY", "av04a"),
            expected_projection_cache_identity=prep.projection.cache_identity,
        )
        args.update(kw)
        return compile_prospective_wave_form_workload(**args)

    for bad_b in (True, False, 0, -1):
        _must_raise(
            ColdFF01WeldError,
            lambda b=bad_b: _compile(execution_budget=b),
            label=f"execution_budget={bad_b!r}",
        )

    f2_no_f1_policy = GrammarPolicy(
        policy_id="R61-F2-WITHOUT-F1",
        grade="PROPOSED_TEST_ONLY",
        allowed_classes=("CONDITIONAL", "JOINT"),
        separate_classes=("TEMPORAL_TRAJECTORY",),
        target_roles=("SUBSTANTIVE_FIELD",),
        conditioner_roles=("SUBSTANTIVE_FIELD",),
        administrative_roles=("ADMINISTRATIVE_ID",),
        direction_grants=(
            DirectionGrant(("SUBSTANTIVE_FIELD",), ("SUBSTANTIVE_FIELD",), "CONDITIONAL", "DIR-F2"),
            DirectionGrant(("SUBSTANTIVE_FIELD", "SUBSTANTIVE_FIELD"), (), "JOINT", "DIR-F4"),
        ),
        bounds={"J": 2, "K": 1, "D": 1},
        population_requires_weight=True,
        validation_policy="EXACT_RAW_SAMPLE_DESCRIPTIVE",
        exploration_policy="DETERMINISTIC_COMPLETE_FRONTIER",
        stop_policy="BOUNDED_J_K_D",
        owner_refs=("urn:rawlsing:owner:prospective-grammar",),
        authority_refs=("urn:rawlsing:authority:prospective-grammar",),
        recursion_relation_ref="urn:rawlsing:recursion:subgroup-fork",
        baseline_policy_ref="urn:rawlsing:baseline:unconditioned-risk",
        risk_set_policy="UNKNOWN",
    )
    res_budget = _compile(policy=f2_no_f1_policy, execution_budget=7)
    _must(
        len(res_budget.query_recipes) == 7
        and len(res_budget.discovery_rules) == 0
        and len(res_budget.pending_discovery_rules) > 0,
        "F2-without-F1 budget=7 failed to defer discovery rules cleanly",
    )
    res_all = _compile(policy=f2_no_f1_policy, execution_budget=None)
    _must(
        len(res_all.discovery_rules) == 0 and len(res_all.pending_discovery_rules) > 0,
        "F2-without-F1 unbounded failed to defer discovery rules cleanly",
    )


def test_av04_rvb_r12_05b_prospective_lowering_case_collision_case_mismatch_and_k2_conservation(tmp_path):
    """RVB-R12-05b: reject case-colliding candidate_fields ('conarmy','CONARMY') and reconcile uppercase candidate_fields."""
    from PYAT_GSS_MULTIWAVE_WORKLOADS import build_selected_slot_gss_r157_estate

    gss_dir = _ref_workspace() / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/gss_carriers_ro/SRC22_GSS2016"
    _must(gss_dir.is_dir(), f"missing GSS carrier at {gss_dir}")
    ectx = build_selected_slot_gss_r157_estate(
        source_id="SRC22",
        survey_name="GSS2016",
        wave_year_str="2016",
        extracted_carrier_dir=gss_dir,
        selected_response_fields=("conarmy", "conpress", "conbus"),
        question_texts={"conarmy": "Military", "conpress": "Press", "conbus": "Business"},
        harmonizer_index=None,
        work_dir=tmp_path / "av04b_src22",
    )
    prep = ectx["prepared"]
    ax_map = dict(ectx["axis_specs_by_name"])

    def _compile(**kw):
        args = dict(
            source_id="SRC22",
            wave_label="GSS_2016",
            edition_sha256=prep.physical_receipt.source_sha256,
            partition_key=prep.partition_key,
            projection=prep.projection,
            release_identity=prep.release_identity,
            physical_receipt=prep.physical_receipt,
            od_document={},
            candidate_fields=("conarmy", "conpress", "conbus"),
            axis_specs_override=ax_map,
            principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", "av04b"),
            source_permission_ref=_mk_ref("SOURCE_PERMISSION", "av04b"),
            scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", "av04b"),),
            source_factory_ref=_mk_ref("SOURCE_FACTORY", "av04b"),
            expected_projection_cache_identity=prep.projection.cache_identity,
        )
        args.update(kw)
        return compile_prospective_wave_form_workload(**args)

    _must_raise(
        ColdFF01WeldError,
        lambda: _compile(candidate_fields=("conarmy", "CONARMY")),
        label="case-colliding candidate_fields ('conarmy', 'CONARMY')",
    )

    res_upper = _compile(candidate_fields=("CONARMY", "CONPRESS"), execution_budget=5)
    _must(len(res_upper.query_recipes) == 5, "uppercase candidate_fields failed reconciliation")

    pol_k2 = default_prospective_wave_policy(max_target_arity_j=2, max_conditioner_arity_k=2)
    res_k2 = _compile(policy=pol_k2, execution_budget=5)
    _must(
        len(res_k2.operation_reconciliation) == len(res_k2.frontier.operations),
        "K=2 frontier operation conservation broken",
    )
    k2_elig = {op.claim_class for op in res_k2.frontier.operations if op.disposition == ELIGIBLE}
    _must("FORK" in k2_elig and "INTERACTION" in k2_elig, f"K=2 missing FORK/INTERACTION: {k2_elig}")


# ===========================================================================
# AV-05 (T20 / T23): Cold S04 -> S04ExternalRootPin -> FF01 Weld & CLI Custody
# ===========================================================================


def test_av05_rvb_r12_06_symlinked_held_preparation_pin_and_receipt_refusal(tmp_path):
    """RVB-R12-06: read_cold_ff01_from_retained_wave_closure must reject symlinked pin.json / prepare.receipt.json."""
    from PYAT_GSS_MULTIWAVE_WORKLOADS import build_selected_slot_gss_r157_estate

    gss_dir = _ref_workspace() / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/gss_carriers_ro/SRC22_GSS2016"
    _must(gss_dir.is_dir(), f"missing GSS carrier at {gss_dir}")
    reserve_b = _disk_reserve(tmp_path)

    ectx = build_selected_slot_gss_r157_estate(
        source_id="SRC22",
        survey_name="GSS2016",
        wave_year_str="2016",
        extracted_carrier_dir=gss_dir,
        selected_response_fields=("conarmy", "conpress"),
        question_texts={"conarmy": "Military", "conpress": "Press"},
        harmonizer_index=None,
        work_dir=tmp_path / "rvb06_src22",
    )
    estate22 = ectx["estate"]
    prep22 = ectx["prepared"]
    src22_prof = Path(ectx["profile_path"])
    src22_prof_sha = ectx["profile_sha256"]
    src22_lroot = prep22.preparation_path.parent.parent
    src22_proot = prep22.pin_path.parent.parent
    part_sel = prep22.partition_scalar
    ax_map = dict(ectx["axis_specs_by_name"])

    prospective = compile_prospective_wave_form_workload(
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
        principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", "rvb06"),
        source_permission_ref=_mk_ref("SOURCE_PERMISSION", "rvb06"),
        scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", "rvb06"),),
        source_factory_ref=_mk_ref("SOURCE_FACTORY", "rvb06"),
        execution_budget=2,
    )
    bundle_files = write_country_issuance_bundle(
        prospective.compiled_bundle,
        output_dir=tmp_path / "rvb06_iss",
        physical_receipt=prep22.physical_receipt,
        release_identity=prep22.release_identity,
        product_root=tmp_path / "rvb06_prod",
    )
    ru_fn = make_pinned_result_use_resolver(
        bundle_files["result_use_path"], bundle_files["result_use_sha256"]
    )
    exec_res, _ = observe_universal_wave_workload(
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
            product_root=tmp_path / "rvb06_prod",
            recipe_binding=bundle_files["recipe_binding"],
            result_use_current=ru_fn,
            disk_reserve_bytes=reserve_b,
            estate=estate22,
            prepared=prep22,
        )
    )
    joint_rid = next(
        r.recipe_id for r in prospective.query_recipes if r.axes == ("conarmy", "conpress") and r.condition_axis is None
    )
    ext_pin = extract_external_root_pin_for_custodian(
        exec_res["cold_product"], prospective.compiled_bundle["queries_by_recipe"][joint_rid].ref
    )
    pin_file = tmp_path / "rvb06.pin.json"
    pin_bytes = (
        canonical_json({
            "schema": SCHEMA_EXTERNAL_PIN,
            "query_ref": ext_pin.query_ref.as_dict(),
            "fact_ref": ext_pin.fact_ref.as_dict(),
            "release_ref": ext_pin.release_ref.as_dict(),
        })
        + "\n"
    ).encode("utf-8")
    pin_file.write_bytes(pin_bytes)
    pin_sha = _sha256_bytes(pin_bytes)

    csha = prep22.pin_path.parent.name
    spoof_proot = tmp_path / "spoof_pin_root"
    (spoof_proot / csha).mkdir(parents=True)
    (spoof_proot / csha / "pin.json").symlink_to(prep22.pin_path)

    _must_raise(
        ColdFF01WeldError,
        lambda: read_cold_ff01_from_wave_closure(
            WaveColdFF01ReadSpec(
                profile_path=src22_prof,
                profile_sha256=src22_prof_sha,
                partition_selector=part_sel,
                logical_root=src22_lroot,
                pin_root=spoof_proot,
                packet_path=bundle_files["packet_path"],
                packet_sha256=bundle_files["packet_sha256"],
                decision_path=bundle_files["decision_path"],
                decision_sha256=bundle_files["decision_sha256"],
                result_use_path=bundle_files["result_use_path"],
                result_use_sha256=bundle_files["result_use_sha256"],
                closure_path=exec_res["closure_path"],
                expected_closure_root=exec_res["root_identity"],
                external_pin_path=pin_file,
                external_pin_sha256=pin_sha,
                disk_reserve_bytes=reserve_b,
                verify_od_binding=False,
            )
        ),
        match="SYMLINK",
        label="symlinked held preparation pin.json",
    )


def test_av05_green_cold_ff01_dual_grade_reserved_ceilings_prejson_cli_and_sqlite_parity(tmp_path):
    """GREEN control: partial refusal, 10 reserved ceiling tokens, pre-JSON SHA CLI refusal, 0-I03 cold subprocess SQLite parity."""
    from PYAT_GSS_MULTIWAVE_WORKLOADS import build_selected_slot_gss_r157_estate

    cand = _candidate_root()
    gss_dir = _ref_workspace() / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/gss_carriers_ro/SRC22_GSS2016"
    _must(gss_dir.is_dir(), f"missing GSS carrier at {gss_dir}")
    reserve_b = _disk_reserve(tmp_path)

    rows_sf = [
        {"X": 0, "Y": 0, "Z": 0},
        {"X": 0, "Y": 1, "Z": 1},
        {"X": 1, "Y": 0, "Z": 1},
        {"X": 1, "Y": 1, "Z": 0},
    ]
    fx_sf = build_synthetic_binary_estate_and_workload(
        tag="AV05-GREEN",
        rows=rows_sf,
        variables=("X", "Y", "Z"),
        estate_root=tmp_path / "sf_estate",
        joint_targets=("X", "Y", "Z"),
        conditional_target="Z",
        conditional_filters={"X": 0, "Y": 0},
    )
    pins_sf: list[SavedResumePin] = []
    execute_publish_saved(
        fx_sf["workload"],
        fx_sf["resolver"],
        host=fx_sf["host"],
        purpose=fx_sf["purpose"],
        saved_admission_factory=fx_sf["make_admission"],
        root_dir=tmp_path / "sf_part",
        max_units=1,
        checkpoint_every=1,
        checkpoint_observer=lambda p, _pub: pins_sf.append(p),
    )
    cold_partial = open_saved_product(
        pins_sf[0].closure_path,
        expected_root=pins_sf[0].expected_root,
        expected_release_ref=pins_sf[0].expected_release_ref,
        expected_saved_manifest_sha256=pins_sf[0].expected_saved_manifest_sha256,
        workload=fx_sf["workload"],
        resolver=fx_sf["resolver"],
        host=fx_sf["host"],
        purpose=fx_sf["purpose"],
        allow_partial=True,
    )
    ext_partial = extract_external_root_pin_for_custodian(cold_partial, fx_sf["joint_query"].ref)
    _must_raise(
        ColdFF01WeldError,
        lambda: receive_ff01_from_cold_country_product(cold_partial, external_root=ext_partial, conditioner_index=0),
        match="COMPLETE_COLD_SAVED_PRODUCT_REQUIRED",
        label="partial checkpoint refusal",
    )

    pub_sf = execute_publish_saved(
        fx_sf["workload"],
        fx_sf["resolver"],
        host=fx_sf["host"],
        purpose=fx_sf["purpose"],
        saved_admission_factory=fx_sf["make_admission"],
        root_dir=tmp_path / "sf_full",
    )
    cold_sf = open_saved_product(
        pub_sf.receipt.root_path,
        expected_root=pub_sf.receipt.root_identity,
        expected_release_ref=fx_sf["estate_receipt"].reconstructed_v1_release_ref,
        expected_saved_manifest_sha256=fx_sf["estate_receipt"].manifest_sha256,
        workload=fx_sf["workload"],
        resolver=fx_sf["resolver"],
        host=fx_sf["host"],
        purpose=fx_sf["purpose"],
    )
    ext_sf = extract_external_root_pin_for_custodian(cold_sf, fx_sf["joint_query"].ref)

    for tok in ("CAUSAL", "STRUCTURAL", "FF02", "WORLD", "ACTOR", "SOROK", "N9", "N10W", "V3", "PRODUCTION"):
        for variant in (tok, tok.lower(), f"x_{tok.lower()}_y"):
            _must_raise(
                (FF01GenericIngressError, S04FF01SeamError),
                lambda v=variant: receive_ff01_from_cold_country_product(
                    cold_sf, external_root=ext_sf, conditioner_index=0, relation_permission_ceiling=(v,)
                ),
                label=f"reserved permission ceiling {variant!r}",
            )

    ectx = build_selected_slot_gss_r157_estate(
        source_id="SRC22",
        survey_name="GSS2016",
        wave_year_str="2016",
        extracted_carrier_dir=gss_dir,
        selected_response_fields=("conarmy", "conpress"),
        question_texts={"conarmy": "Military", "conpress": "Press"},
        harmonizer_index=None,
        work_dir=tmp_path / "av05_g_src22",
    )
    estate22 = ectx["estate"]
    prep22 = ectx["prepared"]
    src22_prof = Path(ectx["profile_path"])
    src22_prof_sha = ectx["profile_sha256"]
    src22_lroot = prep22.preparation_path.parent.parent
    src22_proot = prep22.pin_path.parent.parent
    part_sel = prep22.partition_scalar
    ax_map = dict(ectx["axis_specs_by_name"])

    prospective = compile_prospective_wave_form_workload(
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
        principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", "av05g"),
        source_permission_ref=_mk_ref("SOURCE_PERMISSION", "av05g"),
        scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", "av05g"),),
        source_factory_ref=_mk_ref("SOURCE_FACTORY", "av05g"),
        execution_budget=2,
    )
    bundle_files = write_country_issuance_bundle(
        prospective.compiled_bundle,
        output_dir=tmp_path / "av05g_iss",
        physical_receipt=prep22.physical_receipt,
        release_identity=prep22.release_identity,
        product_root=tmp_path / "av05g_prod",
    )
    ru_fn = make_pinned_result_use_resolver(
        bundle_files["result_use_path"], bundle_files["result_use_sha256"]
    )
    exec_res, _ = observe_universal_wave_workload(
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
            product_root=tmp_path / "av05g_prod",
            recipe_binding=bundle_files["recipe_binding"],
            result_use_current=ru_fn,
            disk_reserve_bytes=reserve_b,
            estate=estate22,
            prepared=prep22,
        )
    )
    joint_rid = next(
        r.recipe_id for r in prospective.query_recipes if r.axes == ("conarmy", "conpress") and r.condition_axis is None
    )
    qref_fwd = prospective.compiled_bundle["queries_by_recipe"][joint_rid].ref

    _must_raise(
        ColdFF01WeldError,
        lambda: freeze_sourcefree_cold_ff01_sidecar_and_pin(
            cold_product=exec_res["cold_product"],
            query_ref=qref_fwd,
            sidecar_dir=tmp_path / "bad_sc",
            external_pin_path=tmp_path / "bad.pin.json",
        ),
        match="FORBIDS_ORIGINAL_SOURCE_SCOPE",
        label="freeze_sourcefree_cold_ff01_sidecar_and_pin on ORIGINAL_SOURCE_GRANTED",
    )

    ext_pin = extract_external_root_pin_for_custodian(exec_res["cold_product"], qref_fwd)
    pin_file = tmp_path / "ok.pin.json"
    pin_bytes = (
        canonical_json({
            "schema": SCHEMA_EXTERNAL_PIN,
            "query_ref": ext_pin.query_ref.as_dict(),
            "fact_ref": ext_pin.fact_ref.as_dict(),
            "release_ref": ext_pin.release_ref.as_dict(),
        })
        + "\n"
    ).encode("utf-8")
    pin_file.write_bytes(pin_bytes)
    pin_sha = _sha256_bytes(pin_bytes)

    malformed_ru = tmp_path / "malformed_ru.bin"
    malformed_ru.write_bytes(b"\xff\xfe{{NOT_JSON")
    malformed_pin = tmp_path / "malformed_pin.bin"
    malformed_pin.write_bytes(b"\x80\x81{{NOT_JSON")
    env = {**os.environ, "PYTHONPATH": str(cand), "PYTHONDONTWRITEBYTECODE": "1"}
    base_cli = [
        sys.executable, "-B", str(cand / "PYAT_PRODUCTION_OPERATOR.py"), "wave-read-ff01",
        "--profile-file", str(src22_prof), "--profile-sha256", src22_prof_sha,
        "--partition", str(part_sel), "--logical-root", str(src22_lroot), "--pin-root", str(src22_proot),
        "--issued-packet", str(bundle_files["packet_path"]), "--issued-packet-sha256", bundle_files["packet_sha256"],
        "--issued-decision", str(bundle_files["decision_path"]), "--issued-decision-sha256", bundle_files["decision_sha256"],
        "--closure-path", str(exec_res["closure_path"]), "--expected-closure-root", exec_res["root_identity"],
        "--disk-reserve-bytes", str(reserve_b), "--skip-od-file-check",
    ]
    p_ru = subprocess.run(
        base_cli + [
            "--result-use-grant", str(malformed_ru), "--result-use-sha256", bundle_files["result_use_sha256"],
            "--external-pin-file", str(pin_file), "--external-pin-sha256", pin_sha,
        ],
        env=env, capture_output=True, text=True,
    )
    _must(p_ru.returncode != 0 and "RESULT_USE_GRANT_SHA256_MISMATCH" in (p_ru.stderr + p_ru.stdout), "pre-JSON ru sha check")

    p_pin = subprocess.run(
        base_cli + [
            "--result-use-grant", str(bundle_files["result_use_path"]), "--result-use-sha256", bundle_files["result_use_sha256"],
            "--external-pin-file", str(malformed_pin), "--external-pin-sha256", pin_sha,
        ],
        env=env, capture_output=True, text=True,
    )
    _must(p_pin.returncode != 0 and "EXTERNAL_ROOT_PIN_SHA256_MISMATCH" in (p_pin.stderr + p_pin.stdout), "pre-JSON pin sha check")

    p_ok = subprocess.run(
        base_cli + [
            "--result-use-grant", str(bundle_files["result_use_path"]), "--result-use-sha256", bundle_files["result_use_sha256"],
            "--external-pin-file", str(pin_file), "--external-pin-sha256", pin_sha,
        ],
        env=env, capture_output=True, text=True, check=True,
    )
    doc = json.loads(p_ok.stdout)
    _must(doc["i03_calls_during_reception"] == 0 and doc["physical_opens_during_reception"] == 0, "0-I03 / 0-SQLite check")
    sub_a = {str(c) for c in ax_map["conarmy"].substantive_codes}
    sub_b = {str(c) for c in ax_map["conpress"].substantive_codes}
    raw_sql, _ = _direct_sqlite_joint_counter(prep22.carrier_path, "conarmy", "conpress")
    oracle = Counter({(a, b): n for (a, b), n in raw_sql.items() if a in sub_a and b in sub_b})
    got = Counter({
        (str(r["cell"][0]), str(r["cell"][1])): int(r["raw_support"])
        for r in doc["ff01_projection"]["complete_cells"]
        if int(r["raw_support"]) > 0 and str(r["cell"][0]) in sub_a and str(r["cell"][1]) in sub_b
    })
    _must(got == oracle and sum(got.values()) > 1000, "SQLite cell parity failed")


# ===========================================================================
# AV-06 (T42): mastra/field.py Veto-Cut Solver, Fast Path 0/1/2 & Z3 Cursor
# ===========================================================================


def _paginate_all(
    edges: list[set[str]],
    *,
    scope: tuple,
    page_size: int,
    method: str = "BERGE_LEXICOGRAPHIC_WITH_Z3_MAXSAT",
    max_pages: int | None = None,
) -> list[frozenset[str]]:
    collected: list[frozenset[str]] = []
    cur: VetoCutCursor | None = None
    pages = 0
    while True:
        rep = solve_veto_cuts(edges, scope=scope, cut_budget=page_size, cursor=cur, method=method)
        _must(rep.solver_method == method, f"solver_method drifted: {rep.solver_method}")
        collected.extend(rep.cuts or ())
        pages += 1
        if rep.cut_complete:
            _must(rep.next_cursor is None, "cut_complete=True must have next_cursor=None")
            break
        _must(rep.next_cursor is not None, "cut_complete=False must emit next_cursor")
        cur = VetoCutCursor.from_dict(rep.next_cursor.as_dict())
        if max_pages is not None and pages >= max_pages:
            break
    _must(len(set(collected)) == len(collected), f"duplicate cuts emitted across pages under {method}")
    keys = [(len(c), tuple(sorted(c))) for c in collected]
    for idx in range(len(keys) - 1):
        _must(keys[idx] < keys[idx + 1], f"non-monotonic cut order at {idx}: {keys[idx]} >= {keys[idx + 1]}")
    return collected


def test_av06_rvb_r12_07a_z3_mus_marco_cursor_pagination_and_no_silent_berge_fallthrough():
    """RVB-R12-07a: Z3_MUS_MARCO_INCREMENTAL with cursor!=None must execute Z3 (not Berge) with exact lex pagination."""
    import mastra.field as mf_mod

    scope = ("rvb", "z3cur", 1, "a" * 64)
    edges_fp0 = [{"a0", "a1"}, {"b0", "b1", "b2"}, {"c0", "c1"}, {"d0", "d1", "d2"}]
    edges_fp1 = [
        {"v0", "v1", "v2"}, {"v1", "v3"}, {"v2", "v4", "v5"},
        {"v3", "v5", "v6"}, {"v0", "v4", "v7"}, {"v6", "v7", "v8"}, {"v1", "v8", "v9"},
    ]
    full_fp0 = list(solve_veto_cuts(edges_fp0, scope=scope, cut_budget=256).cuts)
    full_fp1 = list(solve_veto_cuts(edges_fp1, scope=scope, cut_budget=4096).cuts)

    z3_calls = {"n": 0}
    orig_z3_fn = mf_mod._z3_mus_marco_minimal_cuts

    def _traced_z3(*args, **kwargs):
        z3_calls["n"] += 1
        return orig_z3_fn(*args, **kwargs)

    mf_mod._z3_mus_marco_minimal_cuts = _traced_z3
    try:
        p1 = solve_veto_cuts(edges_fp0, scope=scope, cut_budget=5, method="Z3_MUS_MARCO_INCREMENTAL")
        _must(z3_calls["n"] == 1 and p1.next_cursor is not None, "page 1 did not invoke Z3 MUS/MARCO")
        p2 = solve_veto_cuts(
            edges_fp0, scope=scope, cut_budget=5, cursor=p1.next_cursor, method="Z3_MUS_MARCO_INCREMENTAL"
        )
        _must(
            z3_calls["n"] == 2 and len(p2.cuts) == 5,
            f"Z3_MUS_MARCO_INCREMENTAL with cursor!=None silently fell through to Berge (z3_calls={z3_calls['n']})",
        )
    finally:
        mf_mod._z3_mus_marco_minimal_cuts = orig_z3_fn

    for bsz in (1, 3, 5, 17):
        paged_z3_0 = _paginate_all(edges_fp0, scope=scope, page_size=bsz, method="Z3_MUS_MARCO_INCREMENTAL")
        _must(paged_z3_0 == full_fp0, f"Z3 MUS/MARCO cursor pagination mismatch on fp0 at budget={bsz}")
        paged_z3_1 = _paginate_all(edges_fp1, scope=scope, page_size=bsz, method="Z3_MUS_MARCO_INCREMENTAL")
        _must(paged_z3_1 == full_fp1, f"Z3 MUS/MARCO cursor pagination mismatch on fp1 at budget={bsz}")


def test_av06_rvb_r12_07b_fast_path_0_unknown_controller_in_cursor_refusal():
    """RVB-R12-07b: Fast path 0 must raise ValueError (not silently accept) when cursor.last_cut has unknown controller."""
    scope = ("rvb", "unk_fp0", 1, "b" * 64)
    edges_fp0 = [{"a0", "a1"}, {"b0", "b1", "b2"}, {"c0", "c1"}, {"d0", "d1", "d2"}]
    cur = solve_veto_cuts(edges_fp0, scope=scope, cut_budget=1).next_cursor
    _must(cur is not None, "expected fp0 cursor")
    bad_exact = VetoCutCursor(
        cur.scope_digest, cur.edge_signature, 4,
        tuple(sorted((*cur.last_cut[:-1], "__UNKNOWN_FP0_CTRL__"))), 1,
    )
    _must_raise(
        ValueError,
        lambda: solve_veto_cuts(edges_fp0, scope=scope, cut_budget=4, cursor=bad_exact),
        match="unknown veto controller",
        label="unknown controller on Fast path 0 (exact cardinality)",
    )
    bad_sub = VetoCutCursor(cur.scope_digest, cur.edge_signature, 1, ("__UNKNOWN_FP0_CTRL__",), 1)
    _must_raise(
        ValueError,
        lambda: solve_veto_cuts(edges_fp0, scope=scope, cut_budget=4, cursor=bad_sub),
        match="unknown veto controller",
        label="unknown controller on Fast path 0 (cardinality < m)",
    )


def test_av06_rvb_r12_07c_fast_path_2_and_z3_unknown_controller_value_error_not_keyerror():
    """RVB-R12-07c: Fast path 2 (>4096 cuts) and Z3 must raise ValueError (not KeyError or silent pass) on unknown controller."""
    scope = ("rvb", "unk_fp2", 1, "d" * 64)
    edges_fp1 = [{"v0", "v1"}, {"v1", "v2"}, {"v2", "v3"}, {"v0", "v3", "v4"}]
    edges_fp2 = [{f"p{i:02d}_0", f"p{i:02d}_1"} for i in range(13)] + [{"p00_0", "p01_0", "z_bridge"}]

    cur2 = solve_veto_cuts(edges_fp2, scope=scope, cut_budget=1).next_cursor
    _must(cur2 is not None, "expected fp2 cursor")
    bad_fp2_exact = VetoCutCursor(
        cur2.scope_digest, cur2.edge_signature, cur2.cardinality,
        tuple(sorted((*cur2.last_cut[:-1], "__UNKNOWN_FP2_CTRL__"))), 1,
    )
    _must_raise(
        ValueError,
        lambda: solve_veto_cuts(edges_fp2, scope=scope, cut_budget=4, cursor=bad_fp2_exact),
        match="unknown veto controller",
        label="unknown controller on Fast path 2 (exact cardinality)",
    )
    bad_fp2_sub = VetoCutCursor(cur2.scope_digest, cur2.edge_signature, 1, ("__UNKNOWN_FP2_CTRL__",), 1)
    _must_raise(
        ValueError,
        lambda: solve_veto_cuts(edges_fp2, scope=scope, cut_budget=4, cursor=bad_fp2_sub),
        match="unknown veto controller",
        label="unknown controller on Fast path 2 (cardinality < k_min)",
    )

    cur1 = solve_veto_cuts(edges_fp1, scope=scope, cut_budget=1).next_cursor
    _must(cur1 is not None, "expected fp1 cursor")
    bad_z3 = VetoCutCursor(
        cur1.scope_digest, cur1.edge_signature, cur1.cardinality,
        tuple(sorted((*cur1.last_cut[:-1], "__UNKNOWN_Z3_CTRL__"))), 1,
    )
    _must_raise(
        ValueError,
        lambda: solve_veto_cuts(edges_fp1, scope=scope, cut_budget=4, cursor=bad_z3, method="Z3_MUS_MARCO_INCREMENTAL"),
        match="unknown veto controller",
        label="unknown controller on Z3_MUS_MARCO_INCREMENTAL",
    )


def test_av06_green_berge_fast_paths_0_1_2_pagination_latency_and_terminal_states():
    """GREEN control: Berge Fast path 0, 1, 2 cross-budget equivalence, <5ms/<15ms latency, and terminal states."""
    scope = ("rvb", "berge_green", 1, "c" * 64)
    edges_fp0 = [{"a0", "a1"}, {"b0", "b1", "b2"}, {"c0", "c1"}, {"d0", "d1", "d2"}]
    edges_fp1 = [
        {"v0", "v1", "v2"}, {"v1", "v3"}, {"v2", "v4", "v5"},
        {"v3", "v5", "v6"}, {"v0", "v4", "v7"}, {"v6", "v7", "v8"}, {"v1", "v8", "v9"},
    ]
    edges_fp2 = [{f"p{i:02d}_0", f"p{i:02d}_1"} for i in range(13)] + [{"p00_0", "p01_0", "z_bridge"}]

    full_fp0 = list(solve_veto_cuts(edges_fp0, scope=scope, cut_budget=256).cuts)
    full_fp1 = list(solve_veto_cuts(edges_fp1, scope=scope, cut_budget=4096).cuts)
    full_fp2 = list(solve_veto_cuts(edges_fp2, scope=scope, cut_budget=16384).cuts)
    _must(len(full_fp0) == 36 and len(full_fp2) > 4096, "unexpected cut counts")

    for bsz in (1, 3, 5, 17):
        _must(_paginate_all(edges_fp0, scope=scope, page_size=bsz) == full_fp0, f"fp0 budget={bsz}")
        _must(_paginate_all(edges_fp1, scope=scope, page_size=bsz) == full_fp1, f"fp1 budget={bsz}")
        n_p = (68 + bsz - 1) // bsz
        _must(_paginate_all(edges_fp2, scope=scope, page_size=bsz, max_pages=n_p)[:68] == full_fp2[:68], f"fp2 budget={bsz}")

    edges_12 = [{f"c{i:02d}_0", f"c{i:02d}_1"} for i in range(12)]
    edges_30 = [{f"p{i:02d}_0", f"p{i:02d}_1"} for i in range(30)]
    gc.collect()
    was_gc = gc.isenabled()
    gc.disable()
    try:
        t12 = []
        for _ in range(51):
            t0 = perf_counter()
            r12 = solve_veto_cuts(edges_12, scope=scope, cut_budget=4096)
            t12.append((perf_counter() - t0) * 1000.0)
            _must(len(r12.cuts) == 4096, "4096 cuts")
        t30 = []
        for _ in range(31):
            t0 = perf_counter()
            r30 = solve_veto_cuts(edges_30, scope=scope, cut_budget=64)
            t30.append((perf_counter() - t0) * 1000.0)
            _must(len(r30.cuts) == 64 and r30.exact_total_cuts == (1 << 30), "2^30 cuts")
    finally:
        if was_gc:
            gc.enable()
    t12.sort()
    t30.sort()
    _must(statistics.median(t12) < 5.0 and t12[int(0.99 * len(t12))] < 15.0, f"12-pair latency {t12[-3:]}")
    _must(statistics.median(t30) < 5.0 and t30[int(0.99 * len(t30))] < 15.0, f"30-pair latency {t30[-3:]}")

    _must(solve_veto_cuts(edges_12, scope=scope, route_complete=False).cut_status == "HELD_INCOMPLETE_ROUTE_SEARCH", "incomp")
    _must(solve_veto_cuts([frozenset()], scope=scope).cut_status == "IMMUNE_PROTECTED_ROUTE_NO_CUT", "immune")
    _must(
        solve_veto_cuts([], scope=scope, has_guaranteed_routes=False, has_unresolved_routes=False).cut_status
        == "PROVEN_EMPTY_CUT_NO_FEASIBLE_ROUTES",
        "empty",
    )
    _must(
        solve_veto_cuts([frozenset({"a"})], scope=scope, has_guaranteed_routes=False, has_unresolved_routes=True).cut_status
        == "HELD_UNRESOLVED_CONTINGENT_EDGES",
        "contingent",
    )


# ===========================================================================
# AV-07 (T43): UNIVERSAL_ALIGNMENT.py & UNIVERSAL_TRAJECTORY_STRUCTURE.py
# ===========================================================================


def test_av07_rvb_r12_08a_universal_alignment_bool_and_int_valid_time_spoofing_refusal():
    """RVB-R12-08a: Crosswalk, TemporalTranslation, and translate_concept must reject bool/int timestamps cleanly."""
    src = Source("reg-a", "v1", "mem://a", "sha256:a", "steward")
    e_u1 = Entity("unit", "U1")
    e_n1 = Entity("node", "N1")

    _must_raise(ValueError, lambda: Crosswalk("bad-vt", valid_times=(True,)), label="bool valid_times")
    _must_raise(ValueError, lambda: Crosswalk("bad-idt-bool", identity_temporal=(True,)), label="bool identity_temporal")
    _must_raise(ValueError, lambda: Crosswalk("bad-idt-int", identity_temporal=(1,)), label="int identity_temporal")
    _must_raise(ValueError, lambda: TemporalTranslation(True, "2020"), label="bool TemporalTranslation.source_at")  # type: ignore[arg-type]
    _must_raise(ValueError, lambda: Crosswalk("bad-win", valid_window=("2025", "2020")), label="inverted valid_window")

    cw_2020 = Crosswalk(
        "scoped-2020",
        entity_map=(EntityTranslation("unit", "U1", e_n1),),
        attribute_map=(AttributeTranslation("tier", "1", "band", "high"),),
        temporal_map=(TemporalTranslation("2020", "2020", "EXACT"),),
        valid_window=("2020", "2020"),
    )
    obs_2020 = observe("tier", e_u1, "1", src, "loc-1", at="2020")
    fab_src = EvidenceFabric.empty().admit(Bundle("b-src", src, (obs_2020,)))
    aligned = align_fabric(fab_src, cw_2020)
    concept_2020 = induce_concepts(fab_src, "unit", at="2020").concepts[0]

    _must_raise(
        ValueError,
        lambda: translate_concept(concept_2020, cw_2020, aligned.fabric, "node", at=True),
        label="bool at=True in translate_concept",
    )
    _must_raise(
        ValueError,
        lambda: translate_concept(concept_2020, cw_2020, aligned.fabric, "node", at="2020", source_at=True),
        label="bool source_at=True in translate_concept",
    )


def test_av07_rvb_r12_08b_translate_concept_source_at_and_target_regime_scope_bypass():
    """RVB-R12-08b: translate_concept must block out-of-window source_at/at and conflicting target context regime."""
    src = Source("reg-b", "v1", "mem://b", "sha256:b", "steward")
    e_u1 = Entity("unit", "U1")
    e_n1 = Entity("node", "N1")

    cw_2020 = Crosswalk(
        "scoped-2020",
        entity_map=(EntityTranslation("unit", "U1", e_n1),),
        attribute_map=(AttributeTranslation("tier", "1", "band", "high"),),
        temporal_map=(TemporalTranslation("2020", "2020", "EXACT"),),
        identity_context_keys=("regime",),
        valid_times=("2020",),
        valid_window=("2020", "2020"),
        required_regime=(("regime", "R1"),),
    )
    obs_2020 = observe("tier", e_u1, "1", src, "loc-1", context={"regime": "R1"}, at="2020")
    fab_src = EvidenceFabric.empty().admit(Bundle("b-src", src, (obs_2020,)))
    aligned = align_fabric(fab_src, cw_2020)
    concept_2020 = induce_concepts(fab_src, "unit", at="2020", context={"regime": "R1"}).concepts[0]

    tr_bad_src = translate_concept(
        concept_2020, cw_2020, aligned.fabric, "node",
        source_at="1950", at="2020", context={"regime": "R1"},
    )
    _must(
        tr_bad_src.status == "HELD_OUTSIDE_VALID_TIME" and tr_bad_src.target is None,
        f"source_at='1950' bypassed valid_times=('2020',): {tr_bad_src}",
    )

    tr_bad_dst = translate_concept(
        concept_2020, cw_2020, aligned.fabric, "node",
        source_at="2020", at="1950", context={"regime": "R1"},
    )
    _must(
        tr_bad_dst.status == "HELD_OUTSIDE_VALID_TIME" and tr_bad_dst.target is None,
        f"target at='1950' bypassed valid_times=('2020',): {tr_bad_dst}",
    )

    tr_reg_conflict = translate_concept(
        concept_2020, cw_2020, aligned.fabric, "node",
        source_at="2020", at="2020", source_regime={"regime": "R1"}, context={"regime": "R2"},
    )
    _must(
        tr_reg_conflict.status == "HELD_OUTSIDE_REGIME_SCOPE" and tr_reg_conflict.target is None,
        f"conflicting target context regime bypassed required_regime: {tr_reg_conflict}",
    )


def test_av07_rvb_r12_09a_derive_point_velocity_3step_intermediate_observation_conditioning():
    """RVB-R12-09a: derive_point_velocity on >=3 time slices must condition on intermediate observations without crashing."""
    acc = StructuralAccount(
        "vel-acc",
        (("driver", ("lo", "hi")), ("shock", ("off", "on")), ("state", ("calm", "strained"))),
        (
            Equation(
                "state",
                ("driver", "shock"),
                (
                    (("lo", "off"), "calm"),
                    (("lo", "on"), "strained"),
                    (("hi", "off"), "strained"),
                    (("hi", "on"), "strained"),
                ),
            ),
        ),
        "account for 3-step trajectory test",
    )
    g0 = TemporalGrain("t0", kind="POINT", start="2016", end="2016")
    g1 = TemporalGrain("t1", kind="POINT", start="2018", end="2018")
    g2 = TemporalGrain("t2", kind="POINT", start="2020", end="2020")

    obs_3step = {"t0": {"state": "strained"}, "t1": {"state": "calm"}}
    vel_3step = derive_point_velocity(
        acc,
        obs_3step,
        ("t0", "t1", "t2"),
        "state",
        time_grains=(g0, g1, g2),
        from_time="t0",
        to_time="t2",
        persistent=("driver",),
    )
    _must(
        vel_3step.status == "EXACT_POINT_TRANSITIONS"
        and vel_3step.compatible_paths == 2
        and dict(vel_3step.transitions) == {
            (canonical("strained"), canonical("calm")): 1,
            (canonical("strained"), canonical("strained")): 1,
        },
        f"3-step derive_point_velocity failed or dropped intermediate t1 constraint: {vel_3step}",
    )


def test_av07_rvb_r12_09b_derive_point_velocity_inverted_point_timestamps_and_undeclared_interventions():
    """RVB-R12-09b: derive_point_velocity must refuse inverted explicit POINT start coordinates, undeclared interventions, and bool grains."""
    acc = StructuralAccount(
        "vel-acc-b",
        (("driver", ("lo", "hi")), ("shock", ("off", "on")), ("state", ("calm", "strained"))),
        (
            Equation(
                "state",
                ("driver", "shock"),
                (
                    (("lo", "off"), "calm"),
                    (("lo", "on"), "strained"),
                    (("hi", "off"), "strained"),
                    (("hi", "on"), "strained"),
                ),
            ),
        ),
        "account for timestamp guard test",
    )
    g0 = TemporalGrain("t0", kind="POINT", start="2016", end="2016")
    g1 = TemporalGrain("t1", kind="POINT", start="2018", end="2018")
    g2 = TemporalGrain("t2", kind="POINT", start="2020", end="2020")

    g_late = TemporalGrain("slot_a", kind="POINT", start="2022", end="2022")
    g_early = TemporalGrain("slot_b", kind="POINT", start="2018", end="2018")
    _must_raise(
        ValueError,
        lambda: derive_point_velocity(acc, {}, ("slot_a", "slot_b"), "state", time_grains=(g_late, g_early)),
        label="inverted explicit POINT start timestamps 2022 -> 2018",
    )
    _must_raise(
        ValueError,
        lambda: abduce_trajectory(acc, {}, ("   ", "t2")),
        label="whitespace-only time label",
    )
    _must_raise(
        ValueError,
        lambda: abduce_trajectory(acc, {}, ("t0", "t2"), time_grains=False),  # type: ignore[arg-type]
        label="bool time_grains=False",
    )
    _must_raise(
        ValueError,
        lambda: derive_point_velocity(
            acc, {}, ("t0", "t1", "t2"), "state",
            time_grains=(g0, g1, g2), from_time="t0", to_time="t2",
            interventions={"BOGUS_UNDECLARED": {"shock": "off"}},
        ),
        label="undeclared intervention time key in derive_point_velocity",
    )


def test_av07_green_multihop_denial_partial_unmapped_pooled_refusal_and_b131_faces():
    """GREEN control: multi-hop denial propagation, partial unmapped hold, POOLED_INTERVAL refusal, B131 faces."""
    src = Source("reg-g", "v1", "mem://g", "sha256:g", "steward")
    e_u1 = Entity("unit", "U1")
    e_n1 = Entity("node", "N1")
    e_h1 = Entity("hub", "H1")
    cw1 = Crosswalk(
        "hop1",
        entity_map=(EntityTranslation("unit", "U1", e_n1),),
        attribute_map=(AttributeTranslation("tier", "1", "band", "high"),),
        temporal_map=(TemporalTranslation("2020", "2020", "EXACT"),),
        identity_context_keys=("regime",),
        valid_times=("2020",),
        required_regime=(("regime", "R1"),),
    )
    cw2 = Crosswalk(
        "hop2",
        entity_map=(EntityTranslation("node", "N1", e_h1),),
        attribute_map=(AttributeTranslation("band", "high", "level", "peak"),),
        temporal_map=(TemporalTranslation("2020", "2020", "EXACT"),),
        identity_context_keys=("regime",),
        valid_times=("2020",),
        required_regime=(("regime", "R1"),),
    )
    obs1 = observe("tier", e_u1, "1", src, "l1", context={"regime": "R1"}, at="2020")
    obs_unmap = observe("extra", e_u1, "x", src, "l2", context={"regime": "R1"}, at="2020")
    f_part = EvidenceFabric.empty().admit(Bundle("bp", src, (obs1, obs_unmap)))
    c_part = induce_concepts(f_part, "unit", at="2020", context={"regime": "R1"}).concepts[0]
    a1 = align_fabric(EvidenceFabric.empty().admit(Bundle("b1", src, (obs1,))), cw1)
    tr_unmap = translate_concept(c_part, cw1, a1.fabric, "node", at="2020", context={"regime": "R1"})
    _must(tr_unmap.status == "HELD_UNMAPPED_ATTRIBUTES" and tr_unmap.target is None, "partial promoted")

    a2 = align_fabric_qualified(a1.fabric, (cw2,))
    c_n1 = induce_concepts(a1.fabric, "node", at="2020", context={"regime": "R1"}).concepts[0]
    deny_h1 = observe("level", e_h1, "peak", src, "ld", context={"regime": "R1"}, at="2020", status="DENIED")
    tr_deny = translate_concept(
        c_n1, cw2, a2.fabric.admit(Bundle("bd", src, (deny_h1,))), "hub", at="2020", context={"regime": "R1"}
    )
    _must(tr_deny.status == "CONFLICTED" and tr_deny.target is None, "multi-hop denial missed")

    acc = StructuralAccount(
        "g-acc",
        (("d", ("0", "1")), ("s", ("0", "1"))),
        (Equation("s", ("d",), ((("0",), "0"), (("1",), "1"))),),
        "g",
    )
    gp = TemporalGrain("tp", kind="POOLED_INTERVAL", start="2015", end="2018")
    g2 = TemporalGrain("t2", kind="POINT", start="2020", end="2020")
    vp = derive_point_velocity(acc, {}, ("tp", "t2"), "s", time_grains=(gp, g2), persistent=("d",))
    _must(vp.status == "HELD_POOLED_INTERVAL_NO_POINT_VELOCITY", "pooled not refused")
    _must_raise(ValueError, lambda: abduce_trajectory(acc, {}, (True, "t2")), label="bool time")  # type: ignore[arg-type]

    nom, cov = b131.plan(
        ("A", "B", "C", "D"),
        (("A", "B"), ("B", "C"), ("A", "C"), ("A", "D")),
        {"A": (0, 1), "B": (0, 1), "C": (0, 1), "D": (0, 1, 2)},
        {},
        budget=10,
        max_order=3,
        face_cap=8,
    )
    _must(len(nom) == 1 and nom[0][0] == ("A", "B", "C") and cov[0]["missing_face"] == 3, "B131 faces")


# ===========================================================================
# AV-08: Plan R2 / Synchronized Plan R3 Offline Validation & Drift Audit (GREEN)
# ===========================================================================


def test_av08_plan_offline_validation_inner_zip_and_six_amendments():
    plan_dir = _locate_plan_dir()

    sp = subprocess.run(["shasum", "-a", "256", "-c", "SHA256SUMS"], cwd=plan_dir, capture_output=True, text=True)
    _must(sp.returncode == 0, f"SHA256SUMS failed: {sp.stdout} {sp.stderr}")

    for seed, flags in (("5", ["-B"]), ("89", ["-B", "-O"])):
        env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONDONTWRITEBYTECODE": "1"}
        vp = subprocess.run([sys.executable, *flags, "validate.py"], cwd=plan_dir, env=env, capture_output=True, text=True)
        _must(vp.returncode == 0 and "9 negative controls" in vp.stdout, f"validate.py seed={seed}: {vp.stderr}")

    np = subprocess.run(["node", "test_ui.js"], cwd=plan_dir, capture_output=True, text=True)
    _must(np.returncode == 0, f"node test_ui.js failed: {np.stderr}")

    inner_zip = plan_dir / "PYAT_R11_IMPLEMENTATION_PLAN.zip"
    outer_shas = {
        p.name: _sha256_file(p)
        for p in sorted(plan_dir.iterdir())
        if p.is_file() and p.name not in ("PYAT_R11_IMPLEMENTATION_PLAN.zip", "SHA256SUMS")
    }
    with zipfile.ZipFile(inner_zip, "r") as zf:
        inner_shas = {Path(n).name: _sha256_bytes(zf.read(n)) for n in zf.namelist() if not n.endswith("/")}
    _must(inner_shas == outer_shas, "inner PYAT_R11_IMPLEMENTATION_PLAN.zip drifted from outer files")

    plan_doc = json.loads((plan_dir / "plan.json").read_text(encoding="utf-8"))
    tasks = {t["id"]: t for t in plan_doc["tasks"]}
    waves = plan_doc["waves"]
    _must(len(tasks) == 75 and all(t["grade"] == "PROPOSED" for t in tasks.values()), "grades")
    _must(all(tasks[k]["gate"] == "Closed" for k in ("T66", "T72", "T73", "T75")), "closed gates")
    _must("345bb89f37ec00f4304cbb36c2c5f745c9ffdbdfff238071cece2d6a96cd8cf4" in tasks["T02"]["positive"], "T02 pin")
    _must("FF01_DESCRIPTIVE_SOURCEFREE" in tasks["T23"]["positive"], "T23 sourcefree pin")
    _must("FF01_DESCRIPTIVE_ORIGINAL_SOURCE_GRANTED" in tasks["T23"]["positive"], "T23 original pin")
    _must(all("WHOLE_MACHINE_CANONICAL_PROFILE" in tasks[k]["positive"] for k in ("T60", "T61")), "T60/T61 profile")
    _must(all("53517c4acecf6246ee6ed3ba7974bc7e6297d8ff" in tasks[k]["positive"] for k in ("T13", "T14", "T18", "T19")), "PR 1247")
    _must("af3d08a2e2fd75e69e7ab8fd6a2b9ad24a97d5c169b6077ea7a4cd9f9407d750" in tasks["T05"]["positive"], "SRC24 pin")
    _must(
        sum(w["reported_stale_memberships"] or 0 for w in waves) == 5631
        and sum(w["reported_stale_comparisons"] or 0 for w in waves) == 986,
        "5631/986 sums",
    )
    _must("5ef8786178f6f756fc869b18b7ac04cd618f8a0cee7650347a20c8fb1647a2a3" in tasks["T08"]["positive"], "T08 TREISAR")

    exp_merkle = os.environ.get("C3_EXPECTED_CANDIDATE_MERKLE", "").strip()
    if exp_merkle:
        for fname in ("plan.json", "FIRST_COMMISSION.md", "README.md", "IMPLEMENTATION_PLAN.md", "IMPLEMENTATION_PLAN.html"):
            _must(exp_merkle in (plan_dir / fname).read_text(encoding="utf-8"), f"{fname} missing candidate Merkle {exp_merkle}")
