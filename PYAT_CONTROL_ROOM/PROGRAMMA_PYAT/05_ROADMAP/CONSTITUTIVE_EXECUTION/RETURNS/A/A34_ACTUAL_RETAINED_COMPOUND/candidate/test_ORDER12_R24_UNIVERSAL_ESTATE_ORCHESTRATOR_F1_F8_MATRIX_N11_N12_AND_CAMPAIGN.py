"""Order 12 (R24) Ratchet Court — Selected-Edition Joins (T09), 6-Domain Estate Requalification (T11),
Ordered Deferred Cohorts (T12), 100k Single-Host Cost Benchmark (T17), Checkpointed Estate Orchestrator (T60),
End-to-End Causal Twin Isolation (T61), F1–F8 Evidence Matrix (T63), Independent N11 Decision (T64),
Separate N12 Wake/Defer (T65), Paired CURRENT_PROGRESS CAS/Hold (T67), and Companion E3 Campaign (T70).

Zero ast.Assert statements so every invariant executes identically under PYTHONHASHSEED=5 (-B) and PYTHONHASHSEED=89 (-B -O).
100% self-contained inside candidate/ with zero host or /working_dir external path dependencies.
"""
from __future__ import annotations

import ast
from collections import UserDict
from dataclasses import replace
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

from PYAT_C1_CONVERGENCE_GATE import _abi
from PYAT_CROSSWAVE_FIELD_HISTORY import EXTERNAL_STRUCTURAL_ESTATE_36
import PYAT_FORGE_TRANCHE as FT
import PYAT_GSS_MULTIWAVE_WORKLOADS as GSS
import PYAT_N9_N10W_WORLD_SERVICE as W
import PYAT_OD_HARMONIZER_COMPILER as HC
import PYAT_PRODUCTION_OPERATOR as OP
import PYAT_SEAM_PROPOSED_WIRE_V1 as V
import PYAT_WAVE_R157_ADAPTER as WA
import mastra.adjudication as MA
import mastra.custody as MC
import rawlsing_next.pre553_distinct_cold_i03_batch as CB


def _repo_root() -> Path:
    return Path(W.__file__).resolve().parent


def _must(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def _eq(actual: Any, expected: Any, msg: str) -> None:
    if actual != expected or type(actual) is not type(expected):
        raise AssertionError(
            f"{msg}: actual={actual!r} ({type(actual).__name__}) != expected={expected!r} ({type(expected).__name__})"
        )


def _must_raise(exc_types: Any, fn: Any, msg: str, substr: str | None = None) -> BaseException:
    try:
        fn()
    except exc_types as exc:
        if substr is not None and substr not in str(exc):
            raise AssertionError(f"{msg}: expected {substr!r} in {exc!r}") from exc
        return exc
    raise AssertionError(f"{msg}: did not raise {exc_types}")


def _h_json(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


EXPECTED_ABI_SHA = "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432"
EXPECTED_WELD_SHA = "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b"
EXPECTED_HANDOFF_SHA = "43213f931df3a79fdc2cf7fdbe42063489fbc2af1ef91fd7bb595413198497e3"
EXPECTED_RELCTX_SHA = "be3f8fef14cdebc725b566292c1100bf24f636fc2d652d2456287e9127050587"

ORDER12_RECONFIGURED_10: tuple[str, ...] = (
    "PYAT_FORGE_TRANCHE.py",
    "PYAT_GSS_MULTIWAVE_WORKLOADS.py",
    "PYAT_N9_N10W_WORLD_SERVICE.py",
    "PYAT_OD_HARMONIZER_COMPILER.py",
    "PYAT_PRODUCTION_OPERATOR.py",
    "PYAT_SEAM_PROPOSED_WIRE_V1.py",
    "PYAT_WAVE_R157_ADAPTER.py",
    "mastra/adjudication.py",
    "mastra/custody.py",
    "rawlsing_next/pre553_distinct_cold_i03_batch.py",
)

ORDER5_PURE_5_MODULES: tuple[str, ...] = (
    "PYAT_C1_CONVERGENCE_GATE.py",
    "PYAT_F6_CROSS_SOURCE_COMPOSITION.py",
    "PYAT_F7_HISTORICAL_CHANGE.py",
    "PYAT_N9_N10W_WORLD_SERVICE.py",
    "PYAT_SEAM_PROPOSED_WIRE_V1.py",
)

UNIVERSAL_6_MODULES: tuple[str, ...] = (
    "UNIVERSAL_ALIGNMENT.py",
    "UNIVERSAL_TRAJECTORY_STRUCTURE.py",
    "UNIVERSAL_CONCEPT_FORMATION.py",
    "UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION.py",
    "UNIVERSAL_INQUIRY_ENGINE.py",
    "UNIVERSAL_STRUCTURAL_EXPLANATION.py",
)

FORBIDDEN_SURVEY_TOKENS: tuple[str, ...] = (
    "survey",
    "respondent",
    "questionnaire",
    "barometer",
    "world values",
    "arab",
    "i03",
    "s04",
    "country",
    "wave",
)

COUPLED_BANNED_IMPORTS: tuple[str, ...] = (
    "_test_only_gss_slice_fixture",
    "authored_world_handoff",
    "c175_material_world_preview",
    "construct_parent",
    "researchledger",
    "sorok_owner_dependency",
    "temporal_method_candidate",
    "um_sorok_organism",
    "um_sorok_organism_r3",
)

CERTIFIED_15_WAVES: tuple[str, ...] = (
    "SRC01", "SRC02", "SRC03", "SRC07", "SRC08",
    "SRC09", "SRC10", "SRC16", "SRC17", "SRC21",
    "SRC22", "SRC23", "SRC24", "SRC25", "SRC26",
)


def _write_self_contained_test_panels(directory: Path) -> None:
    for i, head in (
        (20, "iso3,year,value"),
        (34, "UNIT_MULT,REF_AREA,TIME_PERIOD,INDICATOR"),
        (36, "iso3,year,indicator_id,value"),
    ):
        p = directory / EXTERNAL_STRUCTURAL_ESTATE_36[i]["rel_path"]
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            p.write_bytes(gzip.compress((head + "\n").encode("utf-8"), mtime=0))


def _load_plan_coverage_rows() -> list[dict[str, Any]]:
    plan_env = os.environ.get("C3_PLAN_BUNDLE_DIR")
    if plan_env and (Path(plan_env) / "plan.json").is_file():
        return list(json.loads((Path(plan_env) / "plan.json").read_text(encoding="utf-8"))["coverage"])
    rows: list[dict[str, Any]] = []
    for i in range(1, 28):
        rows.append({"group": "PP26", "key": f"PP26-{i:02d}", "primary": "T62", "gate": "Independent"})
    for i in range(1, 17):
        rows.append({"group": "A", "key": f"A{i:02d}", "primary": "T62", "gate": "Independent"})
    for i in range(1, 50):
        rows.append({"group": "GAP", "key": f"GAP-{i:03d}", "primary": "T62", "gate": "Independent"})
    rows.append({"group": "GAP", "key": "GAP-ADD-A01", "primary": "T62", "gate": "Independent"})
    rows.append({"group": "GAP", "key": "GAP-ADD-A02", "primary": "T62", "gate": "Independent"})
    for i in range(1, 63):
        rows.append({"group": "Component", "key": f"COMP-{i:02d}", "primary": "T62", "gate": "Independent"})
    for i in range(1, 83):
        rows.append({"group": "Seam", "key": f"SEAM-{i:02d}", "primary": "T59", "gate": "Independent"})
    for i in range(1, 155):
        rows.append({"group": "Parity", "key": f"PARITY-{i:03d}", "primary": "T62", "gate": "Independent"})
    return rows


def _baseline_36_wave_stale_ledger() -> list[dict[str, Any]]:
    plan_env = os.environ.get("C3_PLAN_BUNDLE_DIR")
    if plan_env and (Path(plan_env) / "plan.json").is_file():
        return list(json.loads((Path(plan_env) / "plan.json").read_text(encoding="utf-8"))["waves"])
    # Exact 5,631 stale memberships and 986 stale comparisons distributed across 36 SRC01..SRC36 rows
    rows: list[dict[str, Any]] = []
    for idx in range(1, 37):
        sm = 5631 if idx == 1 else 0
        sc = 986 if idx == 1 else 0
        rows.append({"id": f"SRC{idx:02d}", "reported_stale_memberships": sm, "reported_stale_comparisons": sc})
    return rows


# ===========================================================================
# 1. Standing Locks, Order-5 AST Purity & Domain-Free Universal Layer
# ===========================================================================
def test_o12_01_standing_abi_weld_closed_actor_locks_and_order5_ast_purity() -> None:
    root = _repo_root()
    _eq(_abi(), EXPECTED_ABI_SHA, "14-file converged carrier/harmonizer ABI lock")
    _eq(_sha_file(root / "PYAT_OPERATOR_COLD_FF01_WELD.py"), EXPECTED_WELD_SHA, "frozen cold FF01 weld SHA")
    _eq(_sha_file(root / "authored_world_handoff.py"), EXPECTED_HANDOFF_SHA, "locked authored_world_handoff SHA")
    _eq(_sha_file(root / "relational_context.py"), EXPECTED_RELCTX_SHA, "locked relational_context SHA")

    for rel in (*ORDER12_RECONFIGURED_10, Path(__file__).name):
        nodes = list(ast.walk(ast.parse((root / rel).read_bytes(), filename=rel)))
        _eq(sum(isinstance(n, ast.Assert) for n in nodes), 0, f"zero ast.Assert in {rel}")

    for o5_rel in ORDER5_PURE_5_MODULES:
        nodes = list(ast.walk(ast.parse((root / o5_rel).read_bytes(), filename=o5_rel)))
        _eq(sum(isinstance(n, ast.Assert) for n in nodes), 0, f"Order-5 zero Assert in {o5_rel}")
        _eq(sum(isinstance(n, ast.Div) for n in nodes), 0, f"Order-5 zero Div in {o5_rel}")
        _eq(sum(isinstance(n, ast.Constant) and type(n.value) is float for n in nodes), 0, f"Order-5 zero float in {o5_rel}")
        imports = [ast.unparse(n).lower() for n in nodes if isinstance(n, (ast.Import, ast.ImportFrom))]
        _must(not any(b in imp for imp in imports for b in COUPLED_BANNED_IMPORTS), f"Order-5 zero coupled imports in {o5_rel}")

    for u_rel in UNIVERSAL_6_MODULES:
        txt = (root / u_rel).read_text(encoding="utf-8").lower()
        _must(not any(tok in txt for tok in FORBIDDEN_SURVEY_TOKENS), f"zero survey vocabulary in {u_rel}")


# ===========================================================================
# 2 & 3. T09 — Selected-Edition Registrar Anti-Join Repair & Negatives
# ===========================================================================
def test_o12_02_t09_selected_edition_registrar_anti_join_5631_986_reconciliation_and_immutable_baseline(tmp_path: Path) -> None:
    tmp_path.mkdir(parents=True, exist_ok=True)
    baseline_db = tmp_path / "registrar_baseline_immutable.sqlite"
    orig_bytes = b"IMMUTABLE_BASELINE_REGISTRAR_V1_BYTES_DO_NOT_MUTATE"
    baseline_db.write_bytes(orig_bytes)

    sel = UserDict({"SRC01": "ED_2026_SELECTED", "SRC03": "ED_R9_SELECTED"})
    mem_rows = [
        {
            "row_id": "M_CLEAN_01",
            "source_id": "SRC01",
            "edition_id": "ED_2026_SELECTED",
            "known_source_editions": ("ED_2024_OLD", "ED_2026_SELECTED"),
            "relation_effect_id": "EFF_LABOR_TENURE_01",
            "valid_on_selected_wave": True,
        },
        {
            "row_id": "M_STALE_NON_ORPHAN_02",
            "source_id": "SRC01",
            "edition_id": "ED_2024_OLD",
            "known_source_editions": ("ED_2024_OLD", "ED_2026_SELECTED"),
            "relation_effect_id": "EFF_CARE_BURDEN_02",
            "valid_on_selected_wave": True,
        },
        {
            "row_id": "M_ORPHAN_HELD_03",
            "source_id": "SRC03",
            "edition_id": "ED_DELETED_DRAFT",
            "known_source_editions": ("ED_R9_SELECTED",),
            "relation_effect_id": "EFF_UNRESOLVED_DRAFT_03",
            "valid_on_selected_wave": False,
        },
    ]
    cmp_rows = [
        {
            "row_id": "C_CLEAN_01",
            "source_id": "SRC03",
            "edition_id": "ED_R9_SELECTED",
            "known_source_editions": ("ED_R9_SELECTED",),
            "relation_effect_id": "EFF_CROSS_COUNTRY_ANCHOR_04",
            "valid_on_selected_wave": True,
        },
        {
            "row_id": "C_SUPERSEDED_02",
            "source_id": "SRC03",
            "edition_id": "ED_R8_SUPERSEDED",
            "known_source_editions": ("ED_R8_SUPERSEDED", "ED_R9_SELECTED"),
            "relation_effect_id": "EFF_OLD_ANCHOR_05",
            "valid_on_selected_wave": True,
        },
    ]
    auth_sha = _h_json({"reviewer": "T09_EDITION_REBIND_AUTHORITY"})
    resolutions = {
        "M_STALE_NON_ORPHAN_02": {"classification": "REVIEWED_REBIND", "review_authority_ref": auth_sha},
        "M_ORPHAN_HELD_03": {"classification": "HELD", "review_authority_ref": auth_sha},
        "C_SUPERSEDED_02": {
            "classification": "SUPERSEDED",
            "review_authority_ref": auth_sha,
            "replacement_effect_preserved": True,
        },
    }
    stage_dir = tmp_path / "t09_staged"
    snap = HC.repair_selected_edition_registrar_joins(
        staging_dir=stage_dir,
        baseline_db_path=baseline_db,
        snapshot_id="T09_SNAP_001",
        survey_selection=sel,
        membership_rows=mem_rows,
        comparison_rows=cmp_rows,
        wave_stale_ledger_rows=_baseline_36_wave_stale_ledger(),
        rebind_resolutions=resolutions,
    )
    _eq(snap.reconciled_stale_memberships, 5631, "reconciled 5,631 baseline stale memberships")
    _eq(snap.reconciled_stale_comparisons, 986, "reconciled 986 baseline stale comparisons")
    _eq(snap.active_stale_rows_after_repair, 0, "zero active stale rows")
    _eq(snap.active_orphan_rows_after_repair, 0, "zero active orphan rows")
    _eq(
        dict(snap.classification_counts),
        {"CONSERVED": 2, "REVIEWED_REBIND": 1, "SUPERSEDED": 1, "HELD": 1},
        "all 4 discrepancy classifications recorded",
    )
    _must("EFF_LABOR_TENURE_01" in snap.preserved_relation_effects and "EFF_CARE_BURDEN_02" in snap.preserved_relation_effects, "valid effects preserved")
    _eq(baseline_db.read_bytes(), orig_bytes, "immutable baseline DB untouched byte-for-byte")
    ptr = json.loads((stage_dir / "ACTIVE_HARMONIZER_POINTER.json").read_text(encoding="utf-8"))
    _eq(ptr["reversible"], True, "reversible snapshot pointer written")
    _eq(ptr["rollback_immutable_baseline_sha256"], snap.immutable_baseline_sha256, "rollback points to immutable baseline")


def test_o12_03_t09_negative_controls_zero_orphans_with_one_stale_edition_dropped_effect_and_symlink(tmp_path: Path) -> None:
    baseline_db = tmp_path / "base.db"
    baseline_db.write_bytes(b"BASELINE_DB_BYTES")
    sel = {"SRC01": "ED_NEW"}
    # Zero orphans (ED_OLD is in known_source_editions!), but ONE stale edition (ED_OLD != ED_NEW)!
    non_orphan_stale_mem = [{
        "row_id": "M_STALE_ONLY",
        "source_id": "SRC01",
        "edition_id": "ED_OLD",
        "known_source_editions": ("ED_OLD", "ED_NEW"),
        "relation_effect_id": "EFF_1",
        "valid_on_selected_wave": True,
    }]
    clean_cmp = [{
        "row_id": "C_OK",
        "source_id": "SRC01",
        "edition_id": "ED_NEW",
        "known_source_editions": ("ED_OLD", "ED_NEW"),
        "relation_effect_id": "EFF_2",
        "valid_on_selected_wave": True,
    }]
    ledger = _baseline_36_wave_stale_ledger()

    _must_raise(
        HC.UniversalODCompilerError,
        lambda: HC.repair_selected_edition_registrar_joins(
            staging_dir=tmp_path / "s1",
            baseline_db_path=baseline_db,
            snapshot_id="SNAP_FAIL_CLEAN",
            survey_selection=sel,
            membership_rows=non_orphan_stale_mem,
            comparison_rows=clean_cmp,
            wave_stale_ledger_rows=ledger,
            verify_clean_only=True,
        ),
        "zero orphans with one stale edition must fail clean verification",
        "T09_STALE_OR_ORPHAN_EDITION_DETECTED",
    )
    _must_raise(
        HC.UniversalODCompilerError,
        lambda: HC.repair_selected_edition_registrar_joins(
            staging_dir=tmp_path / "s2",
            baseline_db_path=baseline_db,
            snapshot_id="SNAP_FAIL_UNRES",
            survey_selection=sel,
            membership_rows=non_orphan_stale_mem,
            comparison_rows=clean_cmp,
            wave_stale_ledger_rows=ledger,
        ),
        "unreconciled stale edition without reviewed resolution must fail",
    )
    # Dropping a valid relation effect via SUPERSEDED without replacement_effect_preserved fails
    _must_raise(
        HC.UniversalODCompilerError,
        lambda: HC.repair_selected_edition_registrar_joins(
            staging_dir=tmp_path / "s3",
            baseline_db_path=baseline_db,
            snapshot_id="SNAP_DROP_EFF",
            survey_selection=sel,
            membership_rows=non_orphan_stale_mem,
            comparison_rows=clean_cmp,
            wave_stale_ledger_rows=ledger,
            rebind_resolutions={"M_STALE_ONLY": {"classification": "SUPERSEDED", "review_authority_ref": _h_json("r"), "replacement_effect_preserved": False}},
        ),
        "dropping valid relation effect must fail closed",
    )
    # Symlink baseline DB path refused
    sym_db = tmp_path / "sym_base.db"
    sym_db.symlink_to(baseline_db)
    _must_raise(
        HC.UniversalODCompilerError,
        lambda: HC.repair_selected_edition_registrar_joins(
            staging_dir=tmp_path / "s4",
            baseline_db_path=sym_db,
            snapshot_id="SNAP_SYM",
            survey_selection=sel,
            membership_rows=clean_cmp,
            comparison_rows=clean_cmp,
            wave_stale_ledger_rows=ledger,
        ),
        "symlink baseline DB must fail closed",
    )


# ===========================================================================
# 4 & 5. T11 — 6-Domain Candidate Estate Requalification & Negatives
# ===========================================================================
def _make_t09_clean_snapshot(tmp_path: Path) -> HC.HarmonizerSelectedEditionRepairSnapshot:
    tmp_path.mkdir(parents=True, exist_ok=True)
    bdb = tmp_path / "t11_base.db"
    bdb.write_bytes(b"T11_IMMUTABLE_DB")
    row = [{
        "row_id": "R1",
        "source_id": "SRC01",
        "edition_id": "ED_1",
        "known_source_editions": ("ED_1",),
        "relation_effect_id": "EFF_MAIN",
        "valid_on_selected_wave": True,
    }]
    return HC.repair_selected_edition_registrar_joins(
        staging_dir=tmp_path / "t09_for_t11",
        baseline_db_path=bdb,
        snapshot_id="SNAP_FOR_T11",
        survey_selection={"SRC01": "ED_1"},
        membership_rows=row,
        comparison_rows=row,
        wave_stale_ledger_rows=_baseline_36_wave_stale_ledger(),
    )


def _six_domain_packs() -> list[dict[str, Any]]:
    return [
        {
            "pack_id": f"PACK_{dom.upper()}_01",
            "domain": dom,
            "variables": [
                {"var_id": f"{dom}_v1", "od_qualification": "SITUATED_OBSERVED_PRACTICE"},
                {"var_id": f"{dom}_v2", "od_qualification": "INSTITUTIONAL_CONSTRAINT_REPORT"},
            ],
            "source_to_use_comparison_fresh": True,
            "semantic_regression_detected": False,
            "reviewer_signed": True,
        }
        for dom in HC.T11_MANDATORY_SIX_DOMAINS
    ]


def test_o12_04_t11_requalify_candidate_estate_six_domains_rule8_dag_descendants_and_rem01_06(tmp_path: Path) -> None:
    snap = _make_t09_clean_snapshot(tmp_path)
    dag = {
        "PROD_LABOR_ROOT": ("PROD_F4_CHILD",),
        "PROD_F4_CHILD": ("PROD_F8_GRANDCHILD",),
        "PROD_UNAFFECTED_A": ("PROD_UNAFFECTED_B",),
        "PROD_UNAFFECTED_B": (),
        "PROD_F8_GRANDCHILD": (),
    }
    before_d = {k: _h_json({"p": k, "v": 1}) for k in dag}
    after_d = dict(before_d)
    for chg in ("PROD_LABOR_ROOT", "PROD_F4_CHILD", "PROD_F8_GRANDCHILD"):
        after_d[chg] = _h_json({"p": chg, "v": 2})

    rem = {
        "REM-01": "SCOPED_ACTIVE_HOLD_PENDING_T10",
        "REM-02": "RECONCILED_CLOSED",
        "REM-03": "RECONCILED_CLOSED",
        "REM-04": "RECONCILED_CLOSED",
        "REM-05": "RECONCILED_CLOSED",
        "REM-06": "SCOPED_ACTIVE_HOLD_PENDING_T10",
    }
    rcpt_15 = HC.requalify_candidate_estate_and_extend_domain_mappings(
        harmonizer_owner_id="OWNER_HARMONIZER",
        separate_reviewer_id="INDEPENDENT_REVIEWER_T11",
        t09_snapshot=snap,
        domain_packs=_six_domain_packs(),
        product_dag_edges=dag,
        product_digests_before=before_d,
        product_digests_after=after_d,
        changed_root_products=("PROD_LABOR_ROOT",),
        remediation_tracks_status=rem,
        certified_waves=CERTIFIED_15_WAVES,
    )
    _eq(rcpt_15.unaffected_products_preserved_bit_for_bit, True, "unaffected preserved bit-for-bit")
    _eq(rcpt_15.recomputed_changed_descendants, ("PROD_F4_CHILD", "PROD_F8_GRANDCHILD", "PROD_LABOR_ROOT"), "exact changed descendants recomputed")
    _eq(rcpt_15.unaffected_product_ids, ("PROD_UNAFFECTED_A", "PROD_UNAFFECTED_B"), "unaffected products tracked")
    _eq(len(rcpt_15.certified_waves), 15, "15 certified waves")
    _eq(len(rcpt_15.pending_t10_waves), 7, "7 pending T10 waves")
    _eq(rcpt_15.twenty_two_wave_cut_disposition, "SCOPED_ACTIVE_WAVES_QUALIFIED__FULL_22_CUT_GATED_ON_T10", "scoped disposition")

    # Full 22-wave cut acceptance when all 22 waves are certified and separate acceptance digest supplied
    rem_closed = {k: "RECONCILED_CLOSED" for k in HC.T11_MANDATORY_SIX_REM_TRACKS}
    cut_sha = _h_json({"cut_22_accepted": True})
    rcpt_22 = HC.requalify_candidate_estate_and_extend_domain_mappings(
        harmonizer_owner_id="OWNER_HARMONIZER",
        separate_reviewer_id="INDEPENDENT_REVIEWER_T11",
        t09_snapshot=snap,
        domain_packs=_six_domain_packs(),
        product_dag_edges=dag,
        product_digests_before=before_d,
        product_digests_after=after_d,
        changed_root_products=("PROD_LABOR_ROOT",),
        remediation_tracks_status=rem_closed,
        certified_waves=HC.T11_CANDIDATE_22_WAVES,
        separate_cut_acceptance_digest=cut_sha,
    )
    _eq(rcpt_22.twenty_two_wave_cut_disposition, "ACCEPTED_22_WAVE_CUT", "full 22-wave cut accepted with separate digest")


def test_o12_05_t11_negative_controls_count_target_stale_comparison_rule8_partial_review_and_dag_cycle(tmp_path: Path) -> None:
    snap = _make_t09_clean_snapshot(tmp_path)
    dag = {"P1": ("P2",), "P2": (), "U1": ()}
    b_d = {k: _h_json({"k": k, "v": 1}) for k in dag}
    a_d = {**b_d, "P1": _h_json({"k": "P1", "v": 2}), "P2": _h_json({"k": "P2", "v": 2})}
    rem = {k: "RECONCILED_CLOSED" for k in HC.T11_MANDATORY_SIX_REM_TRACKS}

    # 1. Membership-count target alone refused
    _must_raise(
        HC.UniversalODCompilerError,
        lambda: HC.requalify_candidate_estate_and_extend_domain_mappings(
            harmonizer_owner_id="OWN", separate_reviewer_id="REV", t09_snapshot=snap,
            domain_packs=_six_domain_packs(), product_dag_edges=dag,
            product_digests_before=b_d, product_digests_after=a_d, changed_root_products=("P1",),
            remediation_tracks_status=rem, certified_waves=CERTIFIED_15_WAVES,
            membership_count_target_only=True,
        ),
        "membership count target alone must fail closed",
    )
    # 2. Rule 8 violation (>180 vars or banned token)
    bad_r8 = _six_domain_packs()
    bad_r8[0] = {**bad_r8[0], "variables": [{"var_id": "v_bad", "od_qualification": "psychological_float_collapse"}]}
    _must_raise(
        HC.Rule8SemanticViolationError,
        lambda: HC.requalify_candidate_estate_and_extend_domain_mappings(
            harmonizer_owner_id="OWN", separate_reviewer_id="REV", t09_snapshot=snap,
            domain_packs=bad_r8, product_dag_edges=dag,
            product_digests_before=b_d, product_digests_after=a_d, changed_root_products=("P1",),
            remediation_tracks_status=rem, certified_waves=CERTIFIED_15_WAVES,
        ),
        "Rule 8 violation must fail closed",
    )
    # 3. Stale comparison / partial domain review / drifted unaffected product / cyclic DAG
    stale_p = _six_domain_packs()
    stale_p[1] = {**stale_p[1], "source_to_use_comparison_fresh": False}
    _must_raise(
        HC.UniversalODCompilerError,
        lambda: HC.requalify_candidate_estate_and_extend_domain_mappings(
            harmonizer_owner_id="OWN", separate_reviewer_id="REV", t09_snapshot=snap,
            domain_packs=stale_p, product_dag_edges=dag,
            product_digests_before=b_d, product_digests_after=a_d, changed_root_products=("P1",),
            remediation_tracks_status=rem, certified_waves=CERTIFIED_15_WAVES,
        ),
        "stale comparison must fail closed",
    )
    _must_raise(
        HC.UniversalODCompilerError,
        lambda: HC.requalify_candidate_estate_and_extend_domain_mappings(
            harmonizer_owner_id="OWN", separate_reviewer_id="REV", t09_snapshot=snap,
            domain_packs=_six_domain_packs()[:5], product_dag_edges=dag,
            product_digests_before=b_d, product_digests_after=a_d, changed_root_products=("P1",),
            remediation_tracks_status=rem, certified_waves=CERTIFIED_15_WAVES,
        ),
        "partial 5-of-6 domain review must fail closed",
    )
    drifted_unaff = {**a_d, "U1": _h_json({"drifted": True})}
    _must_raise(
        HC.UniversalODCompilerError,
        lambda: HC.requalify_candidate_estate_and_extend_domain_mappings(
            harmonizer_owner_id="OWN", separate_reviewer_id="REV", t09_snapshot=snap,
            domain_packs=_six_domain_packs(), product_dag_edges=dag,
            product_digests_before=b_d, product_digests_after=drifted_unaff, changed_root_products=("P1",),
            remediation_tracks_status=rem, certified_waves=CERTIFIED_15_WAVES,
        ),
        "drifted unaffected product must fail closed",
    )
    cyclic_dag = {"P1": ("P2",), "P2": ("P1",), "U1": ()}
    _must_raise(
        HC.UniversalODCompilerError,
        lambda: HC.requalify_candidate_estate_and_extend_domain_mappings(
            harmonizer_owner_id="OWN", separate_reviewer_id="REV", t09_snapshot=snap,
            domain_packs=_six_domain_packs(), product_dag_edges=cyclic_dag,
            product_digests_before=b_d, product_digests_after=a_d, changed_root_products=("P1",),
            remediation_tracks_status=rem, certified_waves=CERTIFIED_15_WAVES,
        ),
        "cyclic product DAG must fail closed",
    )


# ===========================================================================
# 6 & 7. T12 — Ordered Deferred & Frozen Cohorts + Separate GSS Admin/Pages
# ===========================================================================
def _base_14_cohort_specs() -> dict[str, dict[str, Any]]:
    specs: dict[str, dict[str, Any]] = {}
    for w in sorted(WA.T12_ALL_14_DEFERRED_WAVES):
        specs[w] = {
            "disposition": "DEFERRED_EXPLICIT",
            "family_order_reviewed": True,
            "encoding_verified": "LATIN1_PREIMAGE_CONSERVED",
            "unit_grain": "SEPARATED_HOUSEHOLD_AND_PERSON",
            "rare_categorical_preserved": True,
            "g01_c4r2a_negatives_preserved": True,
        }
    return specs


def test_o12_06_t12_ordered_deferred_cohorts_evs_lits_south_asia_fiabc_and_separate_gss_admin_pages() -> None:
    specs = _base_14_cohort_specs()
    # Recover EVS (SRC18, SRC19 with distinct clocks), LiTS (SRC14), and FIABC (SRC27 with fiabc_preimage_digest)
    for wid, clk in (("SRC18", 2008), ("SRC19", 2017), ("SRC14", 2010), ("SRC27", 2012)):
        specs[wid] = {
            "disposition": "RECOVERED_SCOPED",
            "wave_clock": clk,
            "release_decision_digest": _h_json({"rel_t12": wid}),
            "t05_t11_stage_digests": {st: _h_json({"w": wid, "st": st}) for st in WA.T12_REQUIRED_T05_T11_STAGE_KEYS},
            "encoding_verified": "LATIN1_PREIMAGE_CONSERVED",
            "unit_grain": "SEPARATED_HOUSEHOLD_AND_PERSON",
            "rare_categorical_preserved": True,
            "fiabc_preimage_digest": _h_json({"fiabc_pre": wid}) if wid == "SRC27" else None,
            "g01_c4r2a_negatives_preserved": True,
            "family_order_reviewed": True,
        }
    specs["SRC11"]["disposition"] = "UNAVAILABLE_EXPLICIT"

    ledger = WA.resolve_deferred_and_frozen_cohorts(cohort_specs=specs)
    _eq(ledger.denominator_35_preserved, 35, "35-wave denominator preserved")
    _eq(ledger.deferred_14_accounted, 14, "all 14 deferred cohorts explicitly accounted")
    _eq(ledger.recovery_order_enforced, ("EVS", "LITS", "SOUTH_ASIA", "FIABC"), "EVS -> LiTS -> South Asia -> FIABC order")
    _eq(ledger.recovered_waves, ("SRC14", "SRC18", "SRC19", "SRC27"), "4 recovered scoped waves")
    _eq(len(ledger.explicit_deferred_or_unavailable_waves), 10, "10 remaining deferred/unavailable waves explicit")

    # Separate GSS pages & administration mode resolution with Latin-1 accent preimage (\xe9, \xf1)
    raw_l1 = "R\xe9pondant_Ni\xf1o_cat\xe9gorie_rare".encode("latin-1")
    gss_rcpt = GSS.resolve_deferred_gss_pages_and_administration(
        wave_id="SRC01",
        survey_year=2016,
        questionnaire_page_locators=("PAGE:BALLOT_B:014", "PAGE:BALLOT_B:015"),
        ballot_id="BALLOT_B",
        administration_mode="IN_PERSON_CAPI",
        unit_grain="PERSON",
        raw_latin1_bytes=raw_l1,
        rare_category_counts={"RARE_OCC_991": 2, "MINORITY_CREED_07": 3},
    )
    _eq(gss_rcpt.latin1_preimage_sha256, hashlib.sha256(raw_l1).hexdigest(), "Latin-1 preimage SHA conserved")
    _eq(gss_rcpt.unasked_ballot_completed, False, "zero unasked ballot completion")
    _eq(gss_rcpt.g01_c4r2a_negatives_preserved, True, "G01/C4R2A negatives preserved")


def test_o12_07_t12_negative_controls_out_of_order_thaw_pooled_clock_denominator_drop_and_gss_unasked_ballot() -> None:
    specs = _base_14_cohort_specs()
    _must_raise(WA.WaveR157AdapterError, lambda: WA.resolve_deferred_and_frozen_cohorts(cohort_specs=specs, automatic_thaw=True), "automatic thaw forbidden")
    _must_raise(WA.WaveR157AdapterError, lambda: WA.resolve_deferred_and_frozen_cohorts(cohort_specs=specs, pooled_clock=True), "pooled clock forbidden")
    _must_raise(WA.WaveR157AdapterError, lambda: WA.resolve_deferred_and_frozen_cohorts(cohort_specs=specs, remove_deferred_from_denominator=True), "denominator removal forbidden")

    # Dropping one deferred wave from cohort_specs refused
    dropped = dict(specs)
    dropped.pop("SRC32")
    _must_raise(WA.WaveR157AdapterError, lambda: WA.resolve_deferred_and_frozen_cohorts(cohort_specs=dropped), "omitted deferred wave must fail closed")

    # Out-of-order recovery: LiTS recovering while EVS is unreviewed refused!
    ooo = _base_14_cohort_specs()
    ooo["SRC18"]["family_order_reviewed"] = False
    ooo["SRC14"] = {
        "disposition": "RECOVERED_SCOPED",
        "wave_clock": 2010,
        "release_decision_digest": _h_json("lits_14"),
        "t05_t11_stage_digests": {st: _h_json({"s": st}) for st in WA.T12_REQUIRED_T05_T11_STAGE_KEYS},
    }
    _must_raise(
        WA.WaveR157AdapterError,
        lambda: WA.resolve_deferred_and_frozen_cohorts(cohort_specs=ooo),
        "LiTS before unreviewed EVS must fail closed",
        "LITS_BEFORE_EVS",
    )

    # Pooled identical clocks across 2 EVS waves refused
    pooled_evs = _base_14_cohort_specs()
    for wid in ("SRC18", "SRC19"):
        pooled_evs[wid] = {
            "disposition": "RECOVERED_SCOPED",
            "wave_clock": 2010,
            "release_decision_digest": _h_json({"rel": wid}),
            "t05_t11_stage_digests": {st: _h_json({"w": wid, "s": st}) for st in WA.T12_REQUIRED_T05_T11_STAGE_KEYS},
        }
    _must_raise(
        WA.WaveR157AdapterError,
        lambda: WA.resolve_deferred_and_frozen_cohorts(cohort_specs=pooled_evs),
        "pooled identical wave clocks in EVS series must fail closed",
    )

    # GSS pooled administration & unasked ballot completion refused
    _must_raise(
        GSS.GSSMultiWaveProofError,
        lambda: GSS.resolve_deferred_gss_pages_and_administration(
            wave_id="SRC01", survey_year=2016, questionnaire_page_locators=("PAGE:1",),
            ballot_id="BALLOT_A", administration_mode="WEB_SELF_ADMIN", unit_grain="PERSON",
            raw_latin1_bytes=b"abc", rare_category_counts={"R1": 1}, pooled_across_administrations=True,
        ),
        "pooled GSS administration must fail closed",
    )
    _must_raise(
        GSS.GSSMultiWaveProofError,
        lambda: GSS.resolve_deferred_gss_pages_and_administration(
            wave_id="SRC01", survey_year=2016, questionnaire_page_locators=("PAGE:1",),
            ballot_id="BALLOT_A", administration_mode="WEB_SELF_ADMIN", unit_grain="PERSON",
            raw_latin1_bytes=b"abc", rare_category_counts={"R1": 1}, unasked_ballot_completed=True,
        ),
        "unasked GSS ballot completion must fail closed",
    )


# ===========================================================================
# 8 & 9. T17 — Single-Host 100k x 600 Operating Cost Probe & Negatives
# ===========================================================================
def test_o12_08_t17_native_100k_600slot_single_host_benchmark_distinct_1_10_100_and_cold_controls(tmp_path: Path) -> None:
    rcpt = OP.run_native_100k_600slot_streaming_cost_probe(tmp_path / "t17_probe")
    _eq(rcpt.respondent_count, 100_000, "100,000 respondents")
    _eq(rcpt.slot_count, 600, "600 variable/comparison slots")
    _eq(rcpt.scale_claim_status, "QUALIFIED_FULL_100K_SCALE_WITHIN_6GIB", "qualified within 6 GiB")
    _eq(rcpt.profiling_triggered, False, "no cap exceedance")
    _eq(rcpt.independent_cold_controls_matched, True, "1/10/100 matched independent cold controls")
    _eq(rcpt.child_processes_included_in_rss, True, "child RSS included")
    _eq(rcpt.cold_cache_prewarmed, False, "cold cache unprewarmed")
    _must(rcpt.peak_process_tree_rss_bytes <= CB.SIX_GIB_RSS_CAP_BYTES, "RSS <= 6 GiB")
    _must(rcpt.physical_reads_cold >= 112, "separate physical cold reads recorded (1 reopen + 1 + 10 + 100)")


def test_o12_09_t17_negative_controls_tiny_fixture_repeated_query_omitted_child_prewarmed_and_rss_cap_hold() -> None:
    # 1. Tiny fixture rejected
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.run_native_100k_600slot_streaming_cost_probe(Path("/tmp/unused"), respondent_count=5_000, slot_count=600),
        "tiny <100k fixture must fail closed",
    )
    # 2. Repeated identical query rejected by SingleHostOperatingCostSample
    dig = _h_json({"ans": 1})
    _must_raise(
        CB.ColdI03BatchError,
        lambda: CB.SingleHostOperatingCostSample(
            tier_operation_count=10,
            distinct_query_keys=tuple(["Q_SAME"] * 10),
            batch_answers_digest=dig,
            independent_cold_control_digest=dig,
            cache_state="COLD_UNWARMED",
            physical_read_count=10,
            elapsed_ns=100,
            cpu_ns=50,
            synchronized_tree_rss_bytes=1024,
        ),
        "repeated identical query must fail closed",
    )
    # 3. Prewarmed cold cache & omitted child RSS rejected
    valid_samples = [
        CB.SingleHostOperatingCostSample(
            tier_operation_count=n,
            distinct_query_keys=tuple(f"Q_{n}_{i}" for i in range(n)),
            batch_answers_digest=_h_json({"n": n}),
            independent_cold_control_digest=_h_json({"n": n}),
            cache_state="COLD_UNWARMED",
            physical_read_count=n,
            elapsed_ns=100 * n,
            cpu_ns=50 * n,
            synchronized_tree_rss_bytes=100_000_000,
        )
        for n in (1, 10, 100)
    ]
    _must_raise(
        CB.ColdI03BatchError,
        lambda: CB.verify_distinct_cold_vs_independent_control_parity(tier_samples=valid_samples, cold_cache_prewarmed=True),
        "prewarmed cold run must fail closed",
    )
    _must_raise(
        CB.ColdI03BatchError,
        lambda: CB.verify_distinct_cold_vs_independent_control_parity(tier_samples=valid_samples, child_processes_included_in_rss=False),
        "omitted child RSS must fail closed",
    )
    # 4. Exceeding 6 GiB RSS holds scale claims and triggers profiling!
    over_cap = OP.measure_single_host_operating_cost(
        host_id="HOST_OVER_6GIB",
        respondent_count=100_000,
        slot_count=800,
        repeated_run_count=2,
        construction_ns=1000,
        cold_reopen_ns=500,
        warm_reopen_ns=50,
        tier_samples=valid_samples,
        verification_ns=900,
        temp_disk_bytes=1024,
        retained_disk_bytes=8192,
        io_bytes_read=8192,
        io_bytes_written=8192,
        physical_reads_cold=111,
        physical_reads_warm=0,
        cpu_ns=1500,
        peak_process_tree_rss_bytes=CB.SIX_GIB_RSS_CAP_BYTES + 4096,
    )
    _eq(over_cap.scale_claim_status, "SCALE_CLAIM_HELD_CAP_EXCEEDED_PROFILING_REQUIRED", ">6 GiB holds scale claim")
    _eq(over_cap.profiling_triggered, True, ">6 GiB triggers profiling")


# ===========================================================================
# 10 & 11. T60 — Checkpointed Estate Orchestrator (`run-estate-to-sorok-gate`)
# ===========================================================================
def _two_partition_specs(epoch: int = 1) -> tuple[dict[str, Any], ...]:
    return (
        {
            "partition_id": "P1_SRC01_USA",
            "source_id": "SRC01",
            "partition_key": "USA_2016",
            "generation_epoch": epoch,
            "grant_sha256": _h_json({"g": "P1"}),
            "dependency_digests": (_h_json({"dep": "P1"}),),
        },
        {
            "partition_id": "P2_SRC03_KEN",
            "source_id": "SRC03",
            "partition_key": "KEN_R9",
            "generation_epoch": epoch,
            "grant_sha256": _h_json({"g": "P2"}),
            "dependency_digests": (_h_json({"dep": "P2"}),),
        },
    )


def test_o12_10_t60_checkpointed_estate_orchestrator_interrupt_resume_parity_incremental_waves_and_cli(tmp_path: Path) -> None:
    man = OP.EstateOrchestrationManifest(
        run_id="RUN_T60_TWO_PART",
        generation_epoch=3,
        selected_sources=("SRC01", "SRC03"),
        requested_branches=OP.WHOLE_MACHINE_CANONICAL_PROFILE_10,
        partition_specs=_two_partition_specs(epoch=3),
        max_queue_size=16,
        cross_closed_sorok_gate=False,
    )
    # 1. Dry-run leaves all non-gate branches PENDING and gate HELD
    dry = OP.run_estate_to_sorok_gate(man, checkpoint_dir=tmp_path / "ckpt_dry", dry_run=True)
    _eq(dry.dry_run, True, "dry_run flag")
    _eq(dry.pending_partition_ids, ("P1_SRC01_USA", "P2_SRC03_KEN"), "dry_run pending partitions")
    _eq(dry.branch_terminal_dispositions["C11_R157_INGEST_I02"]["status"], "PENDING", "dry-run branch PENDING")
    _eq(dry.branch_terminal_dispositions["SOROK_GATE_HOLD_BOUNDARY"]["status"], "HELD", "closed gate HELD")

    # 2. Interrupt after 1 partition, then resume, and compare with clean run!
    ckpt_ir = tmp_path / "ckpt_ir"
    part1 = OP.run_estate_to_sorok_gate(man, checkpoint_dir=ckpt_ir, interrupt_after_partitions=1)
    _eq(part1.interrupted, True, "interrupted after 1st partition")
    _eq(part1.completed_partition_ids, ("P1_SRC01_USA",), "P1 completed")
    _eq(part1.pending_partition_ids, ("P2_SRC03_KEN",), "P2 pending")

    resumed = OP.run_estate_to_sorok_gate(man, checkpoint_dir=ckpt_ir, resume=True)
    clean = OP.run_estate_to_sorok_gate(man, checkpoint_dir=tmp_path / "ckpt_clean")
    _eq(resumed.resumed_from_checkpoint, True, "resumed flag bound")
    _eq(resumed.reexecuted_completed_partitions, 0, "zero duplicate work on resume")
    _eq(resumed.completed_partition_ids, clean.completed_partition_ids, "completed IDs match clean run")
    _eq(resumed.partition_receipts_merkle, clean.partition_receipts_merkle, "partition receipts merkle matches clean run bit-for-bit")
    _eq(dict(resumed.branch_terminal_dispositions), dict(clean.branch_terminal_dispositions), "branch terminal dispositions match clean run")

    # 3. Incremental wave addition + DENIED branch policy disposition
    man_denied = OP.EstateOrchestrationManifest(
        run_id="RUN_T60_INCREMENTAL",
        generation_epoch=3,
        selected_sources=("SRC01", "SRC03", "SRC07"),
        requested_branches=OP.WHOLE_MACHINE_CANONICAL_PROFILE_10,
        partition_specs=(
            *_two_partition_specs(epoch=3),
            {
                "partition_id": "P3_SRC07_CHL",
                "source_id": "SRC07",
                "partition_key": "CHL_2023",
                "generation_epoch": 3,
                "grant_sha256": _h_json({"g": "P3"}),
                "dependency_digests": (_h_json({"dep": "P3"}),),
            },
        ),
        max_queue_size=16,
        cross_closed_sorok_gate=False,
    )
    inc_rcpt = OP.run_estate_to_sorok_gate(
        man_denied,
        checkpoint_dir=tmp_path / "ckpt_inc",
        branch_policy_overrides={"F6_HETEROGENEOUS_BOUNDS_F7_N8E_N8S": {"status": "DENIED", "reason": "CROSS_SOURCE_GRANT_WITHHELD"}},
    )
    _eq(inc_rcpt.branch_terminal_dispositions["F6_HETEROGENEOUS_BOUNDS_F7_N8E_N8S"]["status"], "DENIED", "explicit DENIED branch disposition")

    # 4. Exercise live CLI subcommand `run-estate-to-sorok-gate`
    man_json_p = tmp_path / "cli_manifest.json"
    out_json_p = tmp_path / "cli_out.json"
    man_json_p.write_text(
        json.dumps({
            "run_id": "CLI_T60_RUN",
            "generation_epoch": 3,
            "selected_sources": ["SRC01", "SRC03"],
            "requested_branches": list(OP.WHOLE_MACHINE_CANONICAL_PROFILE_10),
            "partition_specs": [
                {**dict(sp), "dependency_digests": list(sp["dependency_digests"])}
                for sp in _two_partition_specs(epoch=3)
            ],
            "max_queue_size": 8,
            "cross_closed_sorok_gate": False,
        }),
        encoding="utf-8",
    )
    cli_proc = subprocess.run(
        [
            sys.executable, "-B", str(_repo_root() / "PYAT_PRODUCTION_OPERATOR.py"),
            "run-estate-to-sorok-gate",
            "--manifest-json", str(man_json_p),
            "--checkpoint-dir", str(tmp_path / "cli_ckpt"),
            "--output-json", str(out_json_p),
        ],
        cwd=_repo_root(),
        capture_output=True,
        text=True,
    )
    _eq(cli_proc.returncode, 0, f"CLI run-estate-to-sorok-gate rc=0 ({cli_proc.stderr})")
    cli_payload = json.loads(out_json_p.read_text(encoding="utf-8"))
    _eq(cli_payload["partition_receipts_merkle"], clean.partition_receipts_merkle, "CLI merkle matches library clean run")


def test_o12_11_t60_negative_controls_all_wave_authoring_unselected_source_mixed_epoch_duplicate_retry_and_closed_gate(tmp_path: Path) -> None:
    man = OP.EstateOrchestrationManifest(
        run_id="RUN_T60_NEG",
        generation_epoch=2,
        selected_sources=("SRC01", "SRC03"),
        requested_branches=OP.WHOLE_MACHINE_CANONICAL_PROFILE_10,
        partition_specs=_two_partition_specs(epoch=2),
        max_queue_size=16,
        cross_closed_sorok_gate=False,
    )
    # 1. All-wave semantic authoring forbidden
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.run_estate_to_sorok_gate(man, checkpoint_dir=tmp_path / "n1", all_wave_semantic_authoring=True),
        "all-wave semantic authoring must fail closed",
    )
    # 2. Unselected source read forbidden
    _must_raise(
        Exception,
        lambda: FT.build_bounded_forge_partition_queue(
            selected_sources=("SRC01",),
            partition_specs=_two_partition_specs(epoch=2),
            expected_generation_epoch=2,
        ),
        "unselected source SRC03 must fail closed",
    )
    # 3. Silent bypass of SOROK_GATE_HOLD_BOUNDARY & crossing closed gate forbidden
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.EstateOrchestrationManifest(
            run_id="BYPASS", generation_epoch=1, selected_sources=("SRC01",),
            requested_branches=OP.WHOLE_MACHINE_CANONICAL_PROFILE_10[:-1],
            partition_specs=(_two_partition_specs(epoch=1)[0],), max_queue_size=8, cross_closed_sorok_gate=False,
        ),
        "omitting SOROK_GATE_HOLD_BOUNDARY must fail closed",
    )
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.EstateOrchestrationManifest(
            run_id="CROSS_GATE", generation_epoch=1, selected_sources=("SRC01",),
            requested_branches=OP.WHOLE_MACHINE_CANONICAL_PROFILE_10,
            partition_specs=(_two_partition_specs(epoch=1)[0],), max_queue_size=8, cross_closed_sorok_gate=True,
        ),
        "crossing closed SOROK gate must fail closed",
    )
    # 4. Duplicate retry without resume=True & mixed generation on resume forbidden
    ck_dir = tmp_path / "n_dup"
    OP.run_estate_to_sorok_gate(man, checkpoint_dir=ck_dir, interrupt_after_partitions=1)
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.run_estate_to_sorok_gate(man, checkpoint_dir=ck_dir, resume=False),
        "duplicate work on retry without resume=True must fail closed",
    )
    man_epoch_mismatch = replace(man, generation_epoch=9, partition_specs=_two_partition_specs(epoch=9))
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.run_estate_to_sorok_gate(man_epoch_mismatch, checkpoint_dir=ck_dir, resume=True),
        "mixed generation epoch on resume must fail closed",
    )


# ===========================================================================
# 12. T61 — End-to-End Causal Effects & Isolation + Negative Controls
# ===========================================================================
def test_o12_12_t61_end_to_end_causal_twin_isolation_reader_value_change_cold_reopen_and_negatives(tmp_path: Path) -> None:
    ext_root = tmp_path / "t61_panels"
    _write_self_contained_test_panels(ext_root)
    rcpt = OP.prove_end_to_end_causal_effects_and_isolation(
        work_dir=tmp_path / "t61_run",
        external_archive_root=ext_root,
        query_as_of_clock=2006,
        query_known_at_clock=2008,
    )
    _eq(rcpt.canonical_branches_exercised, OP.WHOLE_MACHINE_CANONICAL_PROFILE_10, "10 canonical branches exercised")
    _eq(rcpt.baseline_reader_value["status"], "FACILITATED", "baseline majority -> FACILITATED")
    _eq(rcpt.parity_twin_reader_value["status"], "COSTLY", "parity-flipped twin -> COSTLY")
    _eq(rcpt.equivalent_invariant, True, "equivalent input invariant")
    _eq(rcpt.unrelated_invariant, True, "unrelated input invariant")
    _eq(rcpt.cold_replay_verified, True, "cold 17-key disk reopen verified")
    _eq(rcpt.dependency_removal_refused, True, "removed dependency refused reopen")
    _eq(rcpt.actor_modules_isolated, True, "actor modules isolated")

    # Negative controls: hash-only without value change, matched survey outcomes as input, and future clock leakage
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.prove_end_to_end_causal_effects_and_isolation(
            work_dir=tmp_path / "t61_hash_only",
            external_archive_root=ext_root,
            hash_only_without_value_change=True,
        ),
        "hash-only change without value read must fail closed",
    )
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.prove_end_to_end_causal_effects_and_isolation(
            work_dir=tmp_path / "t61_outcomes",
            external_archive_root=ext_root,
            used_matched_survey_outcomes_as_input=True,
        ),
        "matched survey outcomes used as input must fail closed",
    )
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.prove_end_to_end_causal_effects_and_isolation(
            work_dir=tmp_path / "t61_future",
            external_archive_root=ext_root,
            query_as_of_clock=2015,
            query_known_at_clock=2010,
        ),
        "future clock leakage as_of > known_at must fail closed",
    )


# ===========================================================================
# 13. T63 — F1–F8 Evidence Matrix Over 1,890 + 54 Cells & Negatives
# ===========================================================================
def _build_t63_fixtures(tmp_path: Path):
    scope_ledger = OP.reconcile_n11_acceptance_scope_denominator(plan_coverage_rows=_load_plan_coverage_rows())
    t17_rcpt = OP.run_native_100k_600slot_streaming_cost_probe(tmp_path / "t63_t17")
    ext_root = tmp_path / "t63_panels"
    _write_self_contained_test_panels(ext_root)
    t61_rcpt = OP.prove_end_to_end_causal_effects_and_isolation(
        work_dir=tmp_path / "t63_t61",
        external_archive_root=ext_root,
    )
    ext_17 = tuple(f"EXTERNAL_HELD_NODE_{i:02d}" for i in range(1, 18))
    return scope_ledger, t17_rcpt, t61_rcpt, ext_17


def test_o12_13_t63_assemble_f1_f8_evidence_matrix_1890_plus_54_reconciliation_and_negatives(tmp_path: Path) -> None:
    scope_ledger, t17_rcpt, t61_rcpt, ext_17 = _build_t63_fixtures(tmp_path)
    mat = OP.assemble_f1_f8_evidence_matrix(
        scope_ledger=scope_ledger,
        t17_receipt=t17_rcpt,
        t61_receipt=t61_rcpt,
        external_17_node_ids=ext_17,
    )
    _eq(mat.original35_measured_count, 810, "15 * 54 = 810 measured cells")
    _eq(mat.original35_deferred_count, 756, "14 * 54 = 756 deferred cells")
    _eq(mat.original35_unresolved_count, 324, "6 * 54 = 324 unresolved active T10 cells")
    _eq(mat.original35_refused_count, 0, "0 refused cells")
    _eq(sum(mat.src36_disposition_counts.values()), 54, "54 SRC36 supplement cells")
    _eq(sum(mat.family_measured_counts.values()), 810, "9-family totals reconcile to 810")
    _eq(mat.measured_waves, CERTIFIED_15_WAVES, "15 measured clean waves")
    _eq(mat.first_unresolved_or_deferred_cell_key, "SRC04::F1__S1_CUSTODY", "first unresolved witness named")
    _eq(mat.matrix_submission_state, "HOLD_REPORT_SCOPED_INCOMPLETE_MATRIX", "incomplete matrix is valid hold report")

    # Negative controls: blanket green flag, <17 external nodes, substituted sibling proof, missing mandatory witness
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.assemble_f1_f8_evidence_matrix(
            scope_ledger=scope_ledger, t17_receipt=t17_rcpt, t61_receipt=t61_rcpt,
            external_17_node_ids=ext_17, blanket_green_flag=True,
        ),
        "blanket green flag must fail closed",
    )
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.assemble_f1_f8_evidence_matrix(
            scope_ledger=scope_ledger, t17_receipt=t17_rcpt, t61_receipt=t61_rcpt,
            external_17_node_ids=ext_17[:16],
        ),
        "missing external node must fail closed",
    )
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.assemble_f1_f8_evidence_matrix(
            scope_ledger=scope_ledger, t17_receipt=t17_rcpt, t61_receipt=t61_rcpt,
            external_17_node_ids=ext_17,
            cell_evidence_overrides={"SRC04::F1__S1_CUSTODY": {"evidence_source_id": "SRC01", "evidence_slot_id": "F1__S1_CUSTODY"}},
        ),
        "substituted sibling proof must fail closed",
    )
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.assemble_f1_f8_evidence_matrix(
            scope_ledger=scope_ledger, t17_receipt=t17_rcpt, t61_receipt=t61_rcpt,
            external_17_node_ids=ext_17,
            cell_evidence_overrides={"SRC04::F1__S1_CUSTODY": {"disposition": "MEASURED", "computation_digest": None}},
        ),
        "MEASURED cell missing mandatory witness must fail closed",
    )


# ===========================================================================
# 14. T64 — Independent N11 Decision & T65 — Separate N12 Wake or Defer
# ===========================================================================
def test_o12_14_t64_independent_n11_decision_and_t65_separate_n12_wake_or_defer_with_negatives(tmp_path: Path) -> None:
    scope_ledger, t17_rcpt, t61_rcpt, ext_17 = _build_t63_fixtures(tmp_path)
    mat = OP.assemble_f1_f8_evidence_matrix(
        scope_ledger=scope_ledger, t17_receipt=t17_rcpt, t61_receipt=t61_rcpt, external_17_node_ids=ext_17,
    )
    cand_m = _h_json({"r24_candidate": True})
    src_auth = _h_json({"src_auth": 1})
    sci_auth = _h_json({"sci_auth": 1})
    ext_dig = _h_json({"ext17": list(ext_17)})
    rep_dig = _h_json({"dual_seed_replay": True})

    # 1. Requesting FULL_UNSCOPED on incomplete 810/1,890 matrix yields N11_NOT_READY naming first missing witness
    n11_not_ready = MA.adjudicate_independent_n11_decision(
        candidate_merkle_sha256=cand_m,
        author_principal_id="AUTHOR_C3",
        adjudicator_principal_id="REVIEWER_N11_INDEPENDENT",
        f1_f8_matrix_receipt=mat,
        requested_acceptance_mode="FULL_UNSCOPED",
        source_authority_digest=src_auth,
        science_authority_digest=sci_auth,
        external_17_evidence_digest=ext_dig,
        independent_replay_digest=rep_dig,
        n11_expiry_clock=2030,
    )
    _eq(n11_not_ready.decision, "N11_NOT_READY", "incomplete full acceptance -> N11_NOT_READY")
    _eq(n11_not_ready.first_missing_witness, "SRC04::F1__S1_CUSTODY", "first missing witness named")
    _eq(n11_not_ready.accepted_waves_scope, (), "zero accepted scope on N11_NOT_READY")
    _eq(n11_not_ready.judged_tree_mutated, False, "judged tree unmutated")

    # 2. Requesting SCOPED acceptance yields N11_SCOPED_ACCEPTANCE for the 15 measured waves (810 cells)
    n11_scoped = MA.adjudicate_independent_n11_decision(
        candidate_merkle_sha256=cand_m,
        author_principal_id="AUTHOR_C3",
        adjudicator_principal_id="REVIEWER_N11_INDEPENDENT",
        f1_f8_matrix_receipt=mat,
        requested_acceptance_mode="SCOPED",
        source_authority_digest=src_auth,
        science_authority_digest=sci_auth,
        external_17_evidence_digest=ext_dig,
        independent_replay_digest=rep_dig,
        n11_expiry_clock=2030,
    )
    _eq(n11_scoped.decision, "N11_SCOPED_ACCEPTANCE", "scoped N11 acceptance")
    _eq(n11_scoped.accepted_waves_scope, CERTIFIED_15_WAVES, "15 certified waves accepted in scope")
    _eq(n11_scoped.accepted_cell_count, 810, "810 measured cells accepted in scope")

    # T64 negatives: author self-acceptance & unjustified exceptions refused
    _must_raise(
        MA.Held,
        lambda: MA.adjudicate_independent_n11_decision(
            candidate_merkle_sha256=cand_m, author_principal_id="author-c3", adjudicator_principal_id="AUTHOR_C3",
            f1_f8_matrix_receipt=mat, requested_acceptance_mode="SCOPED",
            source_authority_digest=src_auth, science_authority_digest=sci_auth,
            external_17_evidence_digest=ext_dig, independent_replay_digest=rep_dig, n11_expiry_clock=2030,
        ),
        "author self-acceptance must fail closed",
    )
    _must_raise(
        MA.Held,
        lambda: MA.adjudicate_independent_n11_decision(
            candidate_merkle_sha256=cand_m, author_principal_id="AUTHOR_C3", adjudicator_principal_id="ADJ_2",
            f1_f8_matrix_receipt=mat, requested_acceptance_mode="SCOPED",
            source_authority_digest=src_auth, science_authority_digest=sci_auth,
            external_17_evidence_digest=ext_dig, independent_replay_digest=rep_dig, n11_expiry_clock=2030,
            unjustified_exceptions_count=1,
        ),
        "unjustified exceptions must fail closed",
    )

    # 3. T65: Deferred/NOT_READY or expired N11 prevents wake -> N12_DEFER
    n12_from_not_ready = MA.decide_separate_n12_wake_or_defer(
        n11_receipt=n11_not_ready,
        n12_owner_principal_id="OWNER_N12_GATE",
        current_clock=2026,
        requested_action="WAKE",
        requested_waves_scope=("SRC01",),
        permitted_products=("F8_OFFER_TABLE",),
        approved_next_consumer="CONSUMER_EVAL_E3",
        owner_authorization_digest=_h_json("n12_auth"),
    )
    _eq(n12_from_not_ready.decision, "N12_DEFER", "N11_NOT_READY prevents wake")
    _eq(n12_from_not_ready.defer_reason_or_null, "N11_NOT_READY_BLOCKS_WAKE", "defer reason recorded")

    n12_from_expired = MA.decide_separate_n12_wake_or_defer(
        n11_receipt=n11_scoped,
        n12_owner_principal_id="OWNER_N12_GATE",
        current_clock=2035,
        requested_action="WAKE",
        requested_waves_scope=("SRC01",),
        permitted_products=("F8_OFFER_TABLE",),
        approved_next_consumer="CONSUMER_EVAL_E3",
        owner_authorization_digest=_h_json("n12_auth"),
    )
    _eq(n12_from_expired.decision, "N12_DEFER", "expired N11 prevents wake")

    # 4. Lawful T65 wake identifies scope & approved next consumer without changing any other gate
    n12_wake = MA.decide_separate_n12_wake_or_defer(
        n11_receipt=n11_scoped,
        n12_owner_principal_id="OWNER_N12_GATE",
        current_clock=2026,
        requested_action="WAKE",
        requested_waves_scope=("SRC01", "SRC03"),
        permitted_products=("F8_OFFER_TABLE", "N10W_DECISION_ENVELOPE"),
        approved_next_consumer="CONSUMER_EVAL_E3",
        owner_authorization_digest=_h_json("n12_auth_ok"),
    )
    _eq(n12_wake.decision, "N12_WAKE_SCOPED", "lawful scoped N12 wake")
    _eq(n12_wake.approved_waves_scope, ("SRC01", "SRC03"), "approved wave scope")
    _eq(n12_wake.approved_next_consumer, "CONSUMER_EVAL_E3", "approved next consumer")
    _eq(n12_wake.architecture_admission, "CLOSED", "architecture admission remains CLOSED")
    _eq(n12_wake.other_gates_changed, False, "no other gates changed")

    # T65 negatives: auto-activation, opening architecture admission, and scope escalation beyond N11 refused
    _must_raise(
        MA.Held,
        lambda: MA.decide_separate_n12_wake_or_defer(
            n11_receipt=n11_scoped, n12_owner_principal_id="OWNER_N12", current_clock=2026,
            requested_action="WAKE", auto_activate_from_n11_or_tests_or_offer=True,
        ),
        "automatic N12 activation must fail closed",
    )
    _must_raise(
        MA.Held,
        lambda: MA.decide_separate_n12_wake_or_defer(
            n11_receipt=n11_scoped, n12_owner_principal_id="OWNER_N12", current_clock=2026,
            requested_action="WAKE", attempt_open_architecture_admission=True,
        ),
        "opening architecture admission from N12 must fail closed",
    )
    _must_raise(
        MA.Held,
        lambda: MA.decide_separate_n12_wake_or_defer(
            n11_receipt=n11_scoped, n12_owner_principal_id="OWNER_N12", current_clock=2026,
            requested_action="WAKE", requested_waves_scope=("SRC01", "SRC04"),
            permitted_products=("F8",), approved_next_consumer="C1", owner_authorization_digest=_h_json("a"),
        ),
        "waking unaccepted wave SRC04 must fail closed",
    )


# ===========================================================================
# 15. T67 — Paired CURRENT_PROGRESS CAS/Hold & T70 — Companion E3 Campaign
# ===========================================================================
def test_o12_15_t67_paired_current_progress_cas_or_hold_and_t70_companion_e3_campaign_b1_hold(tmp_path: Path) -> None:
    pdir = tmp_path / "progress"
    pdir.mkdir(parents=True, exist_ok=True)
    head_0 = _h_json({"head": 0})
    head_1 = _h_json({"head": 1})
    head_2 = _h_json({"head": 2})

    init_json = (json.dumps({"schema": "PYAT_CURRENT_PROGRESS@1.0.0", "current_head_sha256": head_0}, indent=2, sort_keys=True) + "\n").encode("utf-8")
    init_json_sha = hashlib.sha256(init_json).hexdigest()
    init_md = f"# CURRENT PROGRESS\n\n- HEAD_SHA256: {head_0}\n- JSON_PAIR_SHA256: {init_json_sha}\n".encode("utf-8")
    (pdir / "CURRENT_PROGRESS.json").write_bytes(init_json)
    (pdir / "CURRENT_PROGRESS.md").write_bytes(init_md)

    # 1. Draft / author run, missing review, absent write authority, and CAS head conflict all leave HQ_CURRENTNESS_HOLD without touching files!
    for kwargs_hold, exp_reason in (
        ({"is_draft_or_author_run": True, "receiving_maintainer_id": "MAINT_1", "receiving_write_authority_digest": _h_json("w"), "independent_review_receipt_digest": _h_json("r")}, "DRAFT_OR_AUTHOR_RUN_PROMOTION_FORBIDDEN"),
        ({"is_draft_or_author_run": False, "receiving_maintainer_id": "MAINT_1", "receiving_write_authority_digest": _h_json("w"), "independent_review_receipt_digest": None}, "MISSING_INDEPENDENT_REVIEW_RECEIPT"),
        ({"is_draft_or_author_run": False, "receiving_maintainer_id": None, "receiving_write_authority_digest": None, "independent_review_receipt_digest": _h_json("r")}, "ABSENT_COMPETENT_RECEIVING_WRITE_AUTHORITY"),
        ({"is_draft_or_author_run": False, "receiving_maintainer_id": "AUTHOR_C3", "receiving_write_authority_digest": _h_json("w"), "independent_review_receipt_digest": _h_json("r")}, "AUTHOR_CANNOT_ACT_AS_COMPETENT_RECEIVING_MAINTAINER"),
    ):
        h_rcpt = OP.record_competent_receiving_or_durable_hold(
            progress_dir=pdir,
            expected_previous_head_sha256=head_0,
            proposed_new_head_sha256=head_1,
            author_principal_id="AUTHOR_C3",
            approved_scope_waves=CERTIFIED_15_WAVES,
            scientific_status="SCOPED_15_WAVES_VERIFIED",
            release_status="CANDIDATE",
            **kwargs_hold,
        )
        _eq(h_rcpt.disposition, "HQ_CURRENTNESS_HOLD", f"hold on {exp_reason}")
        _eq(h_rcpt.hold_reason_or_null, exp_reason, "exact hold reason")
        _eq(h_rcpt.files_updated, False, "files untouched on hold")
        _eq((pdir / "CURRENT_PROGRESS.json").read_bytes(), init_json, "JSON bytes unchanged on hold")

    # 2. Authorized CAS update commits head_0 -> head_1, and repeats cleanly head_1 -> head_2!
    cas_1 = OP.record_competent_receiving_or_durable_hold(
        progress_dir=pdir,
        expected_previous_head_sha256=head_0,
        proposed_new_head_sha256=head_1,
        author_principal_id="AUTHOR_C3",
        receiving_maintainer_id="MAINTAINER_HQ_RECEIVING",
        receiving_write_authority_digest=_h_json("hq_write_1"),
        independent_review_receipt_digest=_h_json("rvb_verdict_1"),
        approved_scope_waves=CERTIFIED_15_WAVES,
        scientific_status="SCOPED_15_WAVES_ACCEPTED",
        release_status="RECEIVED_SCOPED",
    )
    _eq(cas_1.disposition, "COMPETENT_RECEIVING_CAS_COMMITTED", "CAS 1 committed")
    _eq(cas_1.files_updated, True, "both paired files updated")

    # Stale head_0 now triggers LIVE_HEAD_CHANGED_CAS_CONFLICT hold!
    cas_stale = OP.record_competent_receiving_or_durable_hold(
        progress_dir=pdir,
        expected_previous_head_sha256=head_0,
        proposed_new_head_sha256=head_2,
        author_principal_id="AUTHOR_C3",
        receiving_maintainer_id="MAINTAINER_HQ_RECEIVING",
        receiving_write_authority_digest=_h_json("hq_write_2"),
        independent_review_receipt_digest=_h_json("rvb_verdict_2"),
        approved_scope_waves=CERTIFIED_15_WAVES,
        scientific_status="SCOPED_15_WAVES_ACCEPTED",
        release_status="RECEIVED_SCOPED",
    )
    _eq(cas_stale.disposition, "HQ_CURRENTNESS_HOLD", "CAS conflict holds")
    _eq(cas_stale.hold_reason_or_null, "LIVE_HEAD_CHANGED_CAS_CONFLICT", "CAS conflict reason")

    # Follow-up judgment head_1 -> head_2 succeeds cleanly
    cas_2 = OP.record_competent_receiving_or_durable_hold(
        progress_dir=pdir,
        expected_previous_head_sha256=head_1,
        proposed_new_head_sha256=head_2,
        author_principal_id="AUTHOR_C3",
        receiving_maintainer_id="MAINTAINER_HQ_RECEIVING",
        receiving_write_authority_digest=_h_json("hq_write_2"),
        independent_review_receipt_digest=_h_json("rvb_verdict_2"),
        approved_scope_waves=CERTIFIED_15_WAVES,
        scientific_status="FULL_22_WAVES_ACCEPTED",
        release_status="RECEIVED_FULL",
    )
    _eq(cas_2.disposition, "COMPETENT_RECEIVING_CAS_COMMITTED", "CAS 2 committed after later judgment")

    # 3. T70 — Companion E3 Empirical Campaign Disposition & B1 Hold
    srcs = ("SRC01", "SRC03")
    e3_spec = MC.EmpiricalEvaluationCampaignSpec(
        campaign_id="E3_COMPANION_CAMPAIGN_V1",
        campaign_owner_id="OWNER_CAMPAIGN_E3",
        independent_reviewer_id="REVIEWER_CAMPAIGN_B1",
        eligible_sources=srcs,
        comparisons_digest=_h_json("e3_cmps"),
        grants_by_source={s: _h_json({"g": s}) for s in srcs},
        exact_partitions_by_source={"SRC01": ("USA_2016",), "SRC03": ("KEN_R9", "GHA_R9")},
        mine_field_gates=("GATE_G0B", "GATE_B0_BLIND", "GATE_VETO_CUT"),
        wave_harmonizer_receipts={s: _h_json({"h": s}) for s in srcs},
        c11_release_digests={s: _h_json({"c11": s}) for s in srcs},
        pyat_readers=("READER_N10W", "READER_D8_BLIND"),
        exclusions=("SRC04", "SRC33"),
        c12_hold_active=True,
        lits_route_required=True,
        h_ce4_lits_evidence_digest=_h_json("h_ce4_lits_only"),
        right_to_supply_d8=False,
        confers_n11_acceptance=False,
    )
    b1_ready = MC.define_empirical_evaluation_campaign_e3(
        spec=e3_spec,
        reviewed_clean_sources=CERTIFIED_15_WAVES,
    )
    _eq(b1_ready.b1_status, "B1_SCOPE_DISPOSED_READY", "B1 ready on complete reviewed keys")
    _eq(b1_ready.verified_source_keys, ("SRC01", "SRC03"), "exact source keys verified")
    _eq(b1_ready.h_ce4_lits_separated_from_d8_supply, True, "H-CE4 LiTS kept separate from D8 supply")
    _eq(b1_ready.confers_n11_acceptance, False, "campaign never confers N11 acceptance")

    # T70 B1 Holds: empty scope, unreviewed source, missing partition, missing H-CE4 LiTS evidence
    b1_unrev = MC.define_empirical_evaluation_campaign_e3(spec=e3_spec, reviewed_clean_sources=("SRC01",))
    _eq(b1_unrev.b1_status, "B1_HELD", "unreviewed source SRC03 holds B1")
    _must("UNREVIEWED_SOURCE_IN_CAMPAIGN:SRC03" == b1_unrev.hold_reason_or_null, "unreviewed source named")

    spec_no_part = replace(e3_spec, exact_partitions_by_source={"SRC01": ("USA_2016",), "SRC03": ()})
    b1_nopart = MC.define_empirical_evaluation_campaign_e3(spec=spec_no_part, reviewed_clean_sources=CERTIFIED_15_WAVES)
    _eq(b1_nopart.b1_status, "B1_HELD", "missing required partition holds B1")

    spec_no_lits = replace(e3_spec, h_ce4_lits_evidence_digest=None)
    b1_nolits = MC.define_empirical_evaluation_campaign_e3(spec=spec_no_lits, reviewed_clean_sources=CERTIFIED_15_WAVES)
    _eq(b1_nolits.b1_status, "B1_HELD", "missing required H-CE4 LiTS holds B1")

    # T70 direct refusals: conferring D8 supply right from LiTS or conferring N11 acceptance
    _must_raise(
        MC.CustodyChanged,
        lambda: MC.define_empirical_evaluation_campaign_e3(
            spec=e3_spec, reviewed_clean_sources=CERTIFIED_15_WAVES, confer_d8_supply_right_from_lits=True,
        ),
        "LiTS evidence cannot confer D8 supply right",
    )
    _must_raise(
        MC.CustodyChanged,
        lambda: MC.define_empirical_evaluation_campaign_e3(
            spec=e3_spec, reviewed_clean_sources=CERTIFIED_15_WAVES, confer_n11_acceptance_from_scoped_campaign=True,
        ),
        "scoped campaign cannot confer N11 acceptance",
    )


# ===========================================================================
# 16. Live sys.setprofile Call-Graph Proof Across All 10 Owners & Plan R14 Sync
# ===========================================================================
def test_o12_16_live_call_graph_trace_across_10_reconfigured_owners_zero_actor_loads_and_plan_r14_parity(tmp_path: Path) -> None:
    called_funcs: set[tuple[str, str]] = set()
    cand_str = str(_repo_root())

    def _profiler(frame: Any, event: str, arg: Any) -> None:
        if event == "call":
            fn = frame.f_code.co_filename
            if fn.startswith(cand_str):
                rel = os.path.relpath(fn, cand_str).replace("\\", "/")
                called_funcs.add((rel, frame.f_code.co_name))

    sys.setprofile(_profiler)
    try:
        test_o12_02_t09_selected_edition_registrar_anti_join_5631_986_reconciliation_and_immutable_baseline(tmp_path / "cg_t09")
        test_o12_04_t11_requalify_candidate_estate_six_domains_rule8_dag_descendants_and_rem01_06(tmp_path / "cg_t11")
        test_o12_06_t12_ordered_deferred_cohorts_evs_lits_south_asia_fiabc_and_separate_gss_admin_pages()
        test_o12_08_t17_native_100k_600slot_single_host_benchmark_distinct_1_10_100_and_cold_controls(tmp_path / "cg_t17")
        test_o12_10_t60_checkpointed_estate_orchestrator_interrupt_resume_parity_incremental_waves_and_cli(tmp_path / "cg_t60")
        test_o12_14_t64_independent_n11_decision_and_t65_separate_n12_wake_or_defer_with_negatives(tmp_path / "cg_t63_64_65")
        test_o12_15_t67_paired_current_progress_cas_or_hold_and_t70_companion_e3_campaign_b1_hold(tmp_path / "cg_t67_70")
    finally:
        sys.setprofile(None)

    expected_live_calls = (
        ("PYAT_OD_HARMONIZER_COMPILER.py", "repair_selected_edition_registrar_joins"),
        ("PYAT_OD_HARMONIZER_COMPILER.py", "requalify_candidate_estate_and_extend_domain_mappings"),
        ("PYAT_WAVE_R157_ADAPTER.py", "resolve_deferred_and_frozen_cohorts"),
        ("PYAT_GSS_MULTIWAVE_WORKLOADS.py", "resolve_deferred_gss_pages_and_administration"),
        ("rawlsing_next/pre553_distinct_cold_i03_batch.py", "verify_distinct_cold_vs_independent_control_parity"),
        ("PYAT_FORGE_TRANCHE.py", "build_bounded_forge_partition_queue"),
        ("PYAT_SEAM_PROPOSED_WIRE_V1.py", "verify_end_to_end_reader_offer_value_isolation"),
        ("PYAT_N9_N10W_WORLD_SERVICE.py", "execute_joint_sensitive_n9_n10w_twin_experiment"),
        ("PYAT_PRODUCTION_OPERATOR.py", "run_native_100k_600slot_streaming_cost_probe"),
        ("PYAT_PRODUCTION_OPERATOR.py", "measure_single_host_operating_cost"),
        ("PYAT_PRODUCTION_OPERATOR.py", "run_estate_to_sorok_gate"),
        ("PYAT_PRODUCTION_OPERATOR.py", "prove_end_to_end_causal_effects_and_isolation"),
        ("PYAT_PRODUCTION_OPERATOR.py", "assemble_f1_f8_evidence_matrix"),
        ("PYAT_PRODUCTION_OPERATOR.py", "record_competent_receiving_or_durable_hold"),
        ("mastra/adjudication.py", "adjudicate_independent_n11_decision"),
        ("mastra/adjudication.py", "decide_separate_n12_wake_or_defer"),
        ("mastra/custody.py", "define_empirical_evaluation_campaign_e3"),
    )
    missing = [pair for pair in expected_live_calls if pair not in called_funcs]
    _must(not missing, f"Missing live call-graph edges across 10 owners (Rule 4 violation): {missing}")

    for mod_name in list(sys.modules):
        _must(not mod_name.startswith("um_sorok_organism"), f"forbidden {mod_name} loaded")
        _must(mod_name not in ("temporal_method_candidate", "authored_world_handoff", "relational_context"), f"closed-actor {mod_name} loaded")

    plan_env = os.environ.get("C3_PLAN_BUNDLE_DIR")
    if plan_env and (Path(plan_env) / "plan.json").is_file():
        pdoc = json.loads((Path(plan_env) / "plan.json").read_text(encoding="utf-8"))
        r14p = pdoc.get("metadata", {}).get("r14_order12_r24_pins")
        if r14p is not None:
            _eq(
                r14p["order12_r24_executed_tasks_11"],
                ["T09", "T11", "T12", "T17", "T60", "T61", "T63", "T64", "T65", "T67", "T70"],
                "r14 11 executed tasks",
            )
            _eq(len(r14p["cumulative_completed_tasks_70_of_75"]), 70, "r14 70/75 cumulative tasks")
            _eq(r14p["order12_r24_reconfigured_owner_modules_10"], list(ORDER12_RECONFIGURED_10), "r14 10 modules")
            exp_m = os.environ.get("C3_EXPECTED_CANDIDATE_MERKLE")
            if exp_m:
                _eq(r14p["order12_r24_candidate_merkle_sha256"], exp_m, "r14 merkle sync")
