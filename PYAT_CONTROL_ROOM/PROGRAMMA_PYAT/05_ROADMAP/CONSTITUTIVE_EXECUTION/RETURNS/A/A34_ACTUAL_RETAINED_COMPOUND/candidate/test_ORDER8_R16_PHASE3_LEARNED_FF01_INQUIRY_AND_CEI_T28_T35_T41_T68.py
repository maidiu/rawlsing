"""Order 8 (R16) Verification Court — T28, T29, T30, T31, T32, T33, T34, T35, T41, T68.

Zero `assert` statements (`0` `ast.Assert` nodes) so `PYTHONHASHSEED=89 python3 -B -O`
executes 100% of checks without bytecode optimization stripping.

Enforces all 4 Architectural Ownership & Anti-Duplication Rules (Plan R5 / Plan R6):
  Rule 1: Slice-scoped demand-driven T03 across Order 8 historical demands + 26 nonadoptions.
  Rule 2: 14 _abi() / C1-pinned carrier & harmonizer files 100% byte-locked (_abi() == 1080e78b...).
  Rule 3: 21 canonical downstream rawlsing_next / mastra / B* / C* / U* owners reconfigured in place
          with 0 ast.Assert and additive opt-in grants conserving the 992-test R15 baseline.
  Rule 4: Zero domain logic added to PYAT_OPERATOR_COLD_FF01_WELD.py (0-byte diff vs R13/R15) +
          programmatic call-graph traversal proof across canonical Order 8 owners.
"""
from __future__ import annotations

import ast
from dataclasses import replace
from fractions import Fraction
from functools import wraps
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any, Callable
import zipfile

from B126_SEMANTIC_CONTINUATION import execute_evidence_led_concept_revision
from B158_OBSERVATION_ACQUISITION import Cell, Outcome
from B197_TYPED_MECHANISM_ACQUISITION import plan as plan_b197, receive as receive_b197
from C174_MATERIAL_SITUATED_RECIPIENT import Demand
from C189_MATERIAL_CONDITIONED_WORLD_PREVIEW import (
    Binding as C189Binding,
    Template as C189Template,
    _signals as c189_signals,
    compile_bounded_c189_correspondence_offers,
    material_read as c189_material_read,
)
from PYAT_PRODUCTION_OPERATOR import (
    HistoricalFunctionDemandSpec,
    OperatorInputError,
    evaluate_historical_function_disposition,
)
from UNIVERSAL_CONCEPT_FORMATION import (
    Concept,
    evaluate_concept_lifecycle_transition,
    induce_concepts,
)
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Bundle,
    Entity,
    EvidenceFabric,
    Source,
    canonical as u_canonical,
    observe,
)
from mastra.families import Held
from mastra.inquiry import Study, disposition_cei_238_inventory
from mastra.recipient import CEIN9BoundedInputEnvelope, execute_cei_reader_pipeline
from rawlsing_next._pre553_country_preparation import _OWNERS, _abi
from rawlsing_next.field_forge_generic_empirical_ingress import (
    FF01GenericIngressError,
    receive_generalized_ff01_descriptive_ingress,
)
from rawlsing_next.field_forge_i05_role_ingress import (
    FF01I05IngressError,
    receive_approved_discovery_at_generalized_ff01,
)
from rawlsing_next.field_forge_observed_research import (
    ObservedResearchError,
    publish_v552_structural_pressure,
)
from rawlsing_next.pre553_analytical_composition import (
    AnalyticalCompositionError,
    read_v552j_at_v553_first_consumer,
)
from rawlsing_next.pre553_discovery_adaptive import (
    AdaptiveDiscoveryError,
    PartialSearchNegativeError,
    recover_v547_v548_recursive_minority_branches,
)
from rawlsing_next.pre553_durable_empirical_closure import (
    AtomicClosurePointerStore,
    CurrentPointerBinding,
)
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from rawlsing_next.pre553_empirical_objects import (
    ExactRef,
    canonical_json,
    semantic_hash,
)
import rawlsing_next.pre553_learned_empirical_adjudication as m1_mod
from rawlsing_next.pre553_learned_empirical_adjudication import (
    LearnedFamilyCandidateSpec,
    M1AdjudicationError,
    M1BlockedError,
)
from rawlsing_next.pre553_learned_product_lifecycle import (
    LearnedProductLifecycleExecutor,
)
from rawlsing_next.pre553_learned_product_release import (
    M2ReleaseError,
    M2Repository,
    adjudicate_and_release_selected_learned_families,
)
from rawlsing_next.pre553_learned_world_composition import (
    LearnedWorldCompositionBlocked,
    LearnedWorldCompositionError,
    compose_learned_world,
    resolve_b5_as_of_and_evaluate_i4_reader,
)
from rawlsing_next.pre553_recursive_handoff import (
    RecursiveHandoffError,
    bind_e0b_recursive_branch_masks,
)
from rawlsing_next.pre553_s04_dhikr_comparative import (
    DHIKRExplorationError,
    derive_v549_v550_signatures_and_clouds,
)
from rawlsing_next.pre553_s04_ff01_consumer import (
    S04FF01SeamError,
    receive_s04_generalized_ff01,
    receive_v551j_at_ff01,
)
from rawlsing_next.pre553_s04_field_forge_v3_bridge import (
    EmpiricalSeamError,
    consume_generalized_ff01_pressure_footprint,
    join_v552j_independent_legs,
)
from rawlsing_next.pre553_s04_first_consumer import (
    F03DirectionalAtomSeal,
    S04OnePassError,
    publish_v551_direct_signed_atoms,
)
from rawlsing_next.pre553_s04_general_joint_algebra import (
    S04GeneralJointWorkspace,
    S04Projection,
    derive_bidirectional_f2_conditionals,
)
from rawlsing_next.pre553_s04_i05_reception import (
    S04I05ReceptionError,
    V551JComponentCertification,
    diff_v551j_packets,
    issue_v551j_joint_packet,
    reconcile_i05_frontier_and_recursive_roles,
)
from rawlsing_next.pre553_s04_observed_research import (
    derive_e0_f1_typed_incidence,
    receive_s04_i03_research,
)
from rawlsing_next.pre553_s04_research_batch import run_s04_signature_cloud_batch
from rawlsing_next.tests import test_pre553_discovery_adaptive as ad_fx
from rawlsing_next.tests import test_pre553_discovery_exact as disc_ex
from rawlsing_next.tests import test_pre553_empirical_query as native_q
from rawlsing_next.tests import test_pre553_learned_empirical_adjudication as m1_fx
from rawlsing_next.tests import test_universal_learned_consumer as ulc_fx
from test_B197_TYPED_MECHANISM_ACQUISITION import answer as b197_answer, counts as b197_counts, setup as b197_setup
from test_C124_FORWARD_RECIPIENT import material as c124_material
from test_D55_ACTUAL_STUDY_TRANSFER import sources as d55_sources


EXPECTED_ABI_1527_CONVERGED = "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432"
EXPECTED_R13_WELD_SHA256 = "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b"
EXPECTED_SMM_SHA256 = "e82b43b5d246d6876955cae157aa395368a764c4851af9b066967ec79b9097c1"
EXPECTED_GOLDDUST_BLOB_SHA1 = "a5e6040a76bec5d793c7ef3355e54ec7f5fff4bd"

ORDER8_RECONFIGURED_MODULES_21 = (
    "rawlsing_next/pre553_recursive_handoff.py",
    "rawlsing_next/pre553_discovery_adaptive.py",
    "rawlsing_next/pre553_s04_dhikr_comparative.py",
    "rawlsing_next/pre553_s04_dynamic_research.py",
    "rawlsing_next/pre553_s04_research_batch.py",
    "rawlsing_next/pre553_s04_first_consumer.py",
    "rawlsing_next/field_forge_observed_research.py",
    "rawlsing_next/pre553_s04_i05_reception.py",
    "rawlsing_next/field_forge_generic_empirical_ingress.py",
    "rawlsing_next/pre553_s04_ff01_consumer.py",
    "rawlsing_next/field_forge_i05_role_ingress.py",
    "rawlsing_next/pre553_s04_field_forge_v3_bridge.py",
    "rawlsing_next/pre553_analytical_composition.py",
    "rawlsing_next/pre553_learned_empirical_adjudication.py",
    "rawlsing_next/pre553_learned_product_release.py",
    "rawlsing_next/pre553_learned_world_composition.py",
    "UNIVERSAL_CONCEPT_FORMATION.py",
    "B126_SEMANTIC_CONTINUATION.py",
    "mastra/inquiry.py",
    "C189_MATERIAL_CONDITIONED_WORLD_PREVIEW.py",
    "mastra/recipient.py",
)

FORBIDDEN_SURVEY_TOKENS = (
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


def _must(ok: Any, msg: str = "Order 8 check failed") -> None:
    if not ok:
        raise AssertionError(msg)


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
            raise AssertionError(f"{label}: expected {match!r} in {type(exc).__name__}({exc})") from exc
        return exc
    except BaseException as exc:
        raise AssertionError(f"{label}: expected {exc_types}, got {type(exc).__name__}: {exc}") from exc
    raise AssertionError(f"{label}: did not raise {exc_types}; returned {res!r}")


def _cand_root() -> Path:
    env_r = os.environ.get("C3_CANDIDATE_ROOT", "").strip()
    if env_r:
        return Path(env_r).resolve()
    return Path(__file__).resolve().parent


def _workspace_root() -> Path:
    env_w = os.environ.get("PYAT_WORKSPACE_ROOT", "").strip()
    if env_w and Path(env_w).is_dir():
        return Path(env_w).resolve()
    fb = Path("/working_dir/c_dfa7dcc2e0f37213")
    return fb if fb.is_dir() else Path.cwd().resolve()


def _plan_dir() -> Path:
    env_p = os.environ.get("C3_PLAN_BUNDLE_DIR", "").strip()
    if env_p and Path(env_p).is_dir():
        return Path(env_p).resolve()
    ws = _workspace_root()
    for sub in (
        "artifacts/file_generation/ttl=63d/intermediate/_plan_r6_stage/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R6",
        "artifacts/file_generation/ttl=63d/intermediate/_audit_plan_r5/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R5",
    ):
        p = ws / sub
        if (p / "plan.json").is_file():
            return p.resolve()
    raise AssertionError("Could not locate Plan R5/R6 directory")


def _mk_ref(kind: str, tag: str) -> ExactRef:
    h = semantic_hash({"kind": kind, "tag": tag})
    return ExactRef(kind, f"urn:rawlsing:order8:{kind.lower()}:{tag}:{h[:16]}", h)


def _build_xor_s04_workspace(parity: int) -> tuple[S04GeneralJointWorkspace, Any, Any]:
    """Construct a real 3-target (X, Y, Z) XOR twin workspace through I03 -> S04."""
    rows_xyz = (
        (("0", "0", "0"), ("0", "1", "1"), ("1", "0", "1"), ("1", "1", "0"))
        if parity == 0
        else (("0", "0", "1"), ("0", "1", "0"), ("1", "0", "0"), ("1", "1", "1"))
    )
    rows = [
        {"id": f"R{i}", "responses": {"X": int(x), "Y": int(y), "Z": int(z)}}
        for i, (x, y, z) in enumerate(rows_xyz)
    ]
    tag = f"O8_XOR_{parity}"
    src = native_q._build_source(tag, rows, question_namespace=f"NS_{tag}")
    qa = native_q._query_authority(tag)
    pred = native_q._branch_predicate(src, qa, tag="all")
    q = native_q._query(src, qa, pred, ("X", "Y", "Z"), tag=f"xor-{parity}")
    ex = native_q._run(src, qa, pred, q)
    kn = receive_s04_i03_research(query=q, execution=ex)
    ws = S04GeneralJointWorkspace(knowledge=kn, expected_knowledge_ref=kn.ref)
    return ws, q, ex


# ===========================================================================
# 1. RULES 1-4: SLICE T03 DEMAND GATE, 14 ABI PINS, ZERO WELD DIFF, 0 ASSERT
# ===========================================================================

def test_o8_01_rules_1_to_4_slice_t03_demand_disposition_14_abi_locks_and_zero_weld_diff():
    cand = _cand_root()
    _must(_abi() == EXPECTED_ABI_1527_CONVERGED, f"_abi() drifted: {_abi()}")
    _must(len(_OWNERS) == 12, f"expected 12 _OWNERS, got {len(_OWNERS)}")

    smm_sha = hashlib.sha256((cand / "rawlsing_next/pre553_source_mapping_metadata.py").read_bytes()).hexdigest()
    _must(smm_sha == EXPECTED_SMM_SHA256, "pre553_source_mapping_metadata.py mutated")

    gd_bytes = (cand / "tools/golddust.py").read_bytes()
    gd_blob = hashlib.sha1(f"blob {len(gd_bytes)}\0".encode("utf-8") + gd_bytes).hexdigest()
    _must(gd_blob == EXPECTED_GOLDDUST_BLOB_SHA1, "tools/golddust.py mutated")

    weld_sha = hashlib.sha256((cand / "PYAT_OPERATOR_COLD_FF01_WELD.py").read_bytes()).hexdigest()
    _must(weld_sha == EXPECTED_R13_WELD_SHA256, "Rule 4 violation: PYAT_OPERATOR_COLD_FF01_WELD.py modified")

    for rel in (*ORDER8_RECONFIGURED_MODULES_21, Path(__file__).name):
        raw = (cand / rel).read_bytes()
        tree = ast.parse(raw, filename=rel)
        na = sum(isinstance(n, ast.Assert) for n in ast.walk(tree))
        _must(na == 0, f"{rel} contains {na} ast.Assert statements")

    ucf_low = (cand / "UNIVERSAL_CONCEPT_FORMATION.py").read_text(encoding="utf-8").lower()
    _must(not any(t in ucf_low for t in FORBIDDEN_SURVEY_TOKENS), "UNIVERSAL_CONCEPT_FORMATION.py leaked survey tokens")

    plan_doc = json.loads((_plan_dir() / "plan.json").read_text(encoding="utf-8"))
    demands = (
        HistoricalFunctionDemandSpec(
            demand_id="DEM-O8-T28-V548-MINORITY",
            old_executable_or_symbol="build_recursive_breakage_tree_nodes_v548.py",
            historical_pin_sha256="5ef8786178f6f756fc869b18b7ac04cd618f8a0cee7650347a20c8fb1647a2a3",
            modern_owner_module="rawlsing_next.pre553_discovery_adaptive",
            modern_owner_callable="recover_v547_v548_recursive_minority_branches",
            disposition="ADAPT_IN_PLACE_WITH_BUGFIX",
            matched_positive_example={"categories": 3, "recovered": "rare_c"},
            discriminating_counterexample={"greedy_2way_truncation": "MISSED"},
        ),
        HistoricalFunctionDemandSpec(
            demand_id="DEM-O8-T32-V552J-DIAMOND",
            old_executable_or_symbol="compile_v552j_structural_handoff.py",
            historical_pin_sha256="ffc824f5cf060ac71744913ac4a26a6e0a802fa0644d1d6cb04c92f5129fe8e5",
            modern_owner_module="rawlsing_next.pre553_s04_field_forge_v3_bridge",
            modern_owner_callable="join_v552j_independent_legs",
            disposition="ADAPT_IN_PLACE_WITH_BUGFIX",
            matched_positive_example={"leg1": "V552", "leg2": "V551J_ALLOW"},
            discriminating_counterexample={"leg2": "V551J_REVIEW_ONLY", "refused": True},
        ),
        HistoricalFunctionDemandSpec(
            demand_id="DEM-O8-T68-CEI-238",
            old_executable_or_symbol="CEI_130B_101C_7U_READER_DISPOSITION",
            historical_pin_sha256="d35339a91889deeb885fcdd2b072d2a6dadf7eef",
            modern_owner_module="mastra.recipient",
            modern_owner_callable="execute_cei_reader_pipeline",
            disposition="REUSE_EXISTING_OWNER",
            matched_positive_example={"b198_b200_b203_active": True},
            discriminating_counterexample={"bulk_import_or_closed_actor": "REFUSED"},
        ),
        HistoricalFunctionDemandSpec(
            demand_id="DEM-O8-NONADOPT-R9-12",
            old_executable_or_symbol="legacy_rejected_r9_12",
            historical_pin_sha256="d35339a91889deeb885fcdd2b072d2a6dadf7eef",
            modern_owner_module="mastra.inquiry",
            modern_owner_callable="disposition_cei_238_inventory",
            disposition="REJECT_NONADOPTION",
            nonadoption_id="PYAT-PC-R9-12",
            matched_positive_example={"id": "PYAT-PC-R9-12", "status": "NOT_ADOPTED"},
            discriminating_counterexample={"id": "PYAT-PC-R9-12", "attempt": "BUILD"},
        ),
    )
    t03_rec = evaluate_historical_function_disposition(
        demands=demands,
        plan_coverage_rows=plan_doc["coverage"],
        candidate_root=cand,
    )
    _must(t03_rec["preserved_nonadoptions_count"] == 26, "26 nonadoptions not conserved")
    _must(len(t03_rec["demands_evaluated"]) == 4, "expected 4 Order 8 T03 demand dispositions")


# ===========================================================================
# 2. T28: V547 PAIRED SEARCH, V548 3+ CATEGORY MINORITY & E0B MASKS
# ===========================================================================

def test_o8_02_t28_v547_v548_3cat_minority_recovery_e0b_masks_and_budget_holdout_guards():
    d_auth, reg, _, _ = ad_fx._authority('o8-t28')
    det_ref = _mk_ref("DeterminantState", "t28-det")

    # 3-category predictor `group` ("modal_a": 10->"0", "modal_b": 9->"0", "rare_c": 4->"1", "tiny_d": 2->"1")
    # Plus secondary axis `sub` inside `rare_c` where `sub=conv` converges back to root modal "0"!
    d_rows = []
    for i in range(10):
        d_rows.append({"respondent_id": f"d_a_{i}", "group": "modal_a", "sub": "s1", "outcome": "0"})
    for i in range(9):
        d_rows.append({"respondent_id": f"d_b_{i}", "group": "modal_b", "sub": "s1", "outcome": "0"})
    for i in range(5):
        d_rows.append({"respondent_id": f"d_c_dev_{i}", "group": "rare_c", "sub": "s_dev", "outcome": "1"})
    for i in range(3):
        d_rows.append({"respondent_id": f"d_c_conv_{i}", "group": "rare_c", "sub": "s_conv", "outcome": "0"})
    for i in range(2):
        d_rows.append({"respondent_id": f"d_d_tiny_{i}", "group": "tiny_d", "sub": "s1", "outcome": "1"})

    h_rows = []
    for i in range(4):
        h_rows.append({"respondent_id": f"h_a_{i}", "group": "modal_a", "sub": "s1", "outcome": "0"})
    for i in range(4):
        h_rows.append({"respondent_id": f"h_b_{i}", "group": "modal_b", "sub": "s1", "outcome": "0"})
    for i in range(3):
        h_rows.append({"respondent_id": f"h_c_dev_{i}", "group": "rare_c", "sub": "s_dev", "outcome": "1"})
    for i in range(2):
        h_rows.append({"respondent_id": f"h_c_conv_{i}", "group": "rare_c", "sub": "s_conv", "outcome": "0"})

    rec = recover_v547_v548_recursive_minority_branches(
        discovery_rows=d_rows,
        heldout_rows=h_rows,
        target_axis="outcome",
        candidate_split_axes=("group", "sub"),
        cohort_epoch="EPOCH_2026_O8",
        discovery_authority=d_auth,
        authority_registry=reg,
        determinant_state_ref=det_ref,
        min_branch_support_n=3,
        max_depth=2,
        exploration_budget=32,
    )
    by_id = {n.node_id: n for n in rec.nodes}
    _must(by_id["ROOT/group=modal_a"].deviation_mode == "CONFORMS" and by_id["ROOT/group=modal_a"].heldout_verified, "modal_a conforms")
    _must(by_id["ROOT/group=rare_c"].deviation_mode == "DEVIATES" and by_id["ROOT/group=rare_c"].heldout_verified, "rare_c 3rd category deviates")
    _must(by_id["ROOT/group=rare_c/sub=s_conv"].deviation_mode == "MINORITY_CONVERGES" and by_id["ROOT/group=rare_c/sub=s_conv"].heldout_verified, "minority_converges")
    _must(by_id["ROOT/group=tiny_d"].branch_status == "UNDERPOWERED_HELD", "underpowered tiny_d must hold")
    _must(rec.e0b_mask_table.mask_set("ROOT/group=rare_c/sub=s_conv").issubset(rec.e0b_mask_table.mask_set("ROOT/group=rare_c")), "E0B subset conservation")

    # Budget stop is never a negative finding
    rec_b = recover_v547_v548_recursive_minority_branches(
        discovery_rows=d_rows,
        heldout_rows=h_rows,
        target_axis="outcome",
        candidate_split_axes=("group", "sub"),
        cohort_epoch="EPOCH_2026_O8",
        discovery_authority=d_auth,
        authority_registry=reg,
        determinant_state_ref=det_ref,
        min_branch_support_n=3,
        max_depth=2,
        exploration_budget=2,
    )
    mat_b = rec_b.material()
    _must(mat_b["adaptive_completeness_state"] == "PARTIAL_BUDGET_EXHAUSTED" and mat_b["budget_stop_reported_as_negative_finding"] is False, "budget stop")
    _must(len(mat_b["unexamined_budget_stopped_unit_ids"]) >= 1, "unexamined units retained")

    _must_raise(
        PartialSearchNegativeError,
        lambda: recover_v547_v548_recursive_minority_branches(
            discovery_rows=d_rows,
            heldout_rows=h_rows,
            target_axis="outcome",
            candidate_split_axes=("group",),
            cohort_epoch="EPOCH_2026_O8",
            discovery_authority=d_auth,
            authority_registry=reg,
            determinant_state_ref=det_ref,
            claim_budget_stop_is_negative_finding=True,
        ),
        match="budget stop",
    )
    # Wrong-parent E0B mask & stale cohort epoch & overlapping heldout refusals
    _must_raise(
        AdaptiveDiscoveryError,
        lambda: recover_v547_v548_recursive_minority_branches(
            discovery_rows=d_rows,
            heldout_rows=h_rows,
            target_axis="outcome",
            candidate_split_axes=("group",),
            cohort_epoch="EPOCH_2026_O8",
            discovery_authority=d_auth,
            authority_registry=reg,
            determinant_state_ref=det_ref,
            parent_mask_override={"ROOT/group=rare_c": ("ROGUE_ID",)},
        ),
        match="wrong-parent",
    )
    _must_raise(
        RecursiveHandoffError,
        lambda: bind_e0b_recursive_branch_masks(
            root_universe_ids=("r1", "r2"),
            branch_specs=[{"node_id": "n1", "parent_node_id": "ROOT", "cohort_epoch": "STALE", "respondent_ids": ("r1",)}],
            cohort_epoch="CURRENT",
        ),
        match="stale cohort epoch",
    )
    _must_raise(
        AdaptiveDiscoveryError,
        lambda: recover_v547_v548_recursive_minority_branches(
            discovery_rows=d_rows,
            heldout_rows=[d_rows[0]],
            target_axis="outcome",
            candidate_split_axes=("group",),
            cohort_epoch="EPOCH_2026_O8",
            discovery_authority=d_auth,
            authority_registry=reg,
            determinant_state_ref=det_ref,
        ),
        match="disjoint",
    )


# ===========================================================================
# 3. T29: V549/V549b 3-ANCHOR CLOUDS, V550 SIGNATURES, k<=12 STARS & PARENTS
# ===========================================================================

def test_o8_03_t29_v549_v550_three_anchors_paired_cloud_k12_stars_and_parent_recovery():
    ws, _, _ = _build_xor_s04_workspace(0)
    emp_parent = _mk_ref("E0EmpiricalParent", "t29-parent")

    rows_a = [
        {"respondent_id": "r1", "att_a": "yes", "att_b": "pro", "pos1": "worker", "pos2": "urban"},
        {"respondent_id": "r2", "att_a": "yes", "att_b": "con", "pos1": "worker", "pos2": "rural"},
        {"respondent_id": "r3", "att_a": "no", "att_b": "pro", "pos1": "owner", "pos2": "urban"},
        {"respondent_id": "r4", "att_a": "no", "att_b": "con", "pos1": "owner", "pos2": "rural"},
        {"respondent_id": "r5", "att_a": "DK", "att_b": "pro", "pos1": "worker", "pos2": "urban"},
    ]
    # Marginal-preserving co-response swap between r1 and r3 on att_b (r1: pro->pro, r2: con->pro, r3: pro->con)
    rows_b = [
        {"respondent_id": "r1", "att_a": "yes", "att_b": "pro", "pos1": "worker", "pos2": "urban"},
        {"respondent_id": "r2", "att_a": "yes", "att_b": "pro", "pos1": "worker", "pos2": "rural"},
        {"respondent_id": "r3", "att_a": "no", "att_b": "con", "pos1": "owner", "pos2": "urban"},
        {"respondent_id": "r4", "att_a": "no", "att_b": "con", "pos1": "owner", "pos2": "rural"},
        {"respondent_id": "r5", "att_a": "DK", "att_b": "pro", "pos1": "worker", "pos2": "urban"},
    ]

    c1 = derive_v549_v550_signatures_and_clouds(
        workspace=ws,
        respondent_rows=rows_a,
        anchor_axis="att_a",
        anchor_substantive_value="yes",
        co_response_axes=("att_b",),
        position_axes=("pos1", "pos2"),
        e0b_branch_node_ids=("r1", "r3"),
        source_stratum_kind="COUNTRY_SPECIFIC",
        requested_evidence_scope="COUNTRY_SPECIFIC",
        empirical_parent_ref=emp_parent,
        primary_star_cap=12,
    )
    c2 = derive_v549_v550_signatures_and_clouds(
        workspace=ws,
        respondent_rows=rows_b,
        anchor_axis="att_a",
        anchor_substantive_value="yes",
        co_response_axes=("att_b",),
        position_axes=("pos1", "pos2"),
        e0b_branch_node_ids=("r1", "r3"),
        source_stratum_kind="COUNTRY_SPECIFIC",
        requested_evidence_scope="COUNTRY_SPECIFIC",
        empirical_parent_ref=emp_parent,
        primary_star_cap=12,
    )
    m1 = c1.material()
    m2 = c2.material()
    _must(m1["three_anchors"]["V549b_binary_answer_presence"]["present_n"] == 4, "binary presence n=4")
    _must(m1["three_anchors"]["V549b_binary_answer_presence"]["absent_n"] == 1, "binary absence n=1")
    _must(m1["three_anchors"]["V549b_single_answer_cohort"]["cohort_n"] == 2, "single answer n=2")
    _must(m1["three_anchors"]["V548_branch_node_e0b_cohort"]["branch_cohort_n"] == 2, "branch cohort n=2")
    _must(m1["v550_paired_attitude_cloud"] != m2["v550_paired_attitude_cloud"], "marginal-preserving co-response swap must change V550 paired cloud")

    # Lossless E0-E2 recovery from retained parent workspace
    f2_direct = derive_bidirectional_f2_conditionals(ws, left_axes=(0,), right_axes=(1,))
    _must(m1["retained_e2_bidirectional_f2_ref"] == f2_direct.ref.as_dict(), "retained E2 F2 parent ref mismatch")

    batch_out = run_s04_signature_cloud_batch(
        workspace=ws,
        batch_specs=[{
            "respondent_rows": rows_a,
            "anchor_axis": "att_a",
            "anchor_substantive_value": "yes",
            "co_response_axes": ("att_b",),
            "position_axes": ("pos1", "pos2"),
            "e0b_branch_node_ids": ("r1",),
            "source_stratum_kind": "COUNTRY_SPECIFIC",
            "requested_evidence_scope": "COUNTRY_SPECIFIC",
            "empirical_parent_ref": emp_parent,
            "primary_star_cap": 2,
        }],
    )
    _must(len(batch_out) == 1, "batch signature cloud execution")

    # Adverse controls: derived cloud as parent, k=13 stars, pooled-as-country, duplicate respondent, blanked position
    _must_raise(
        DHIKRExplorationError,
        lambda: derive_v549_v550_signatures_and_clouds(
            workspace=ws,
            respondent_rows=rows_a,
            anchor_axis="att_a",
            anchor_substantive_value="yes",
            co_response_axes=("att_b",),
            position_axes=("pos1",),
            e0b_branch_node_ids=("r1",),
            source_stratum_kind="COUNTRY_SPECIFIC",
            requested_evidence_scope="COUNTRY_SPECIFIC",
            empirical_parent_ref=c1,
        ),
        match="DERIVED_CLOUD_CANNOT_BE_EMPIRICAL_PARENT",
    )
    _must_raise(
        DHIKRExplorationError,
        lambda: derive_v549_v550_signatures_and_clouds(
            workspace=ws,
            respondent_rows=rows_a,
            anchor_axis="att_a",
            anchor_substantive_value="yes",
            co_response_axes=("att_b",),
            position_axes=("pos1",),
            e0b_branch_node_ids=("r1",),
            source_stratum_kind="COUNTRY_SPECIFIC",
            requested_evidence_scope="COUNTRY_SPECIFIC",
            empirical_parent_ref=emp_parent,
            primary_star_cap=13,
        ),
        match="primary_star_cap",
    )
    _must_raise(
        DHIKRExplorationError,
        lambda: derive_v549_v550_signatures_and_clouds(
            workspace=ws,
            respondent_rows=rows_a,
            anchor_axis="att_a",
            anchor_substantive_value="yes",
            co_response_axes=("att_b",),
            position_axes=("pos1",),
            e0b_branch_node_ids=("r1",),
            source_stratum_kind="POOLED_CROSS_PARTITION",
            requested_evidence_scope="COUNTRY_SPECIFIC",
            empirical_parent_ref=emp_parent,
        ),
        match="POOLED_AS_COUNTRY_REFUSED",
    )
    _must_raise(
        DHIKRExplorationError,
        lambda: derive_v549_v550_signatures_and_clouds(
            workspace=ws,
            respondent_rows=[{**rows_a[0], "pos1": "DK"}],
            anchor_axis="att_a",
            anchor_substantive_value="yes",
            co_response_axes=("att_b",),
            position_axes=("pos1",),
            e0b_branch_node_ids=("r1",),
            source_stratum_kind="COUNTRY_SPECIFIC",
            requested_evidence_scope="COUNTRY_SPECIFIC",
            empirical_parent_ref=emp_parent,
        ),
        match="blanked/missing position",
    )


# ===========================================================================
# 4. T30: V551 DIRECT SIGNED ATOMS, AUX SOCKET & V552 5-DENOMINATOR PRESSURE
# ===========================================================================

def test_o8_04_t30_v551_signed_atoms_aux_socket_and_v552_five_denominator_pressure():
    # Build real unary E0 incidence receipt + bidirectional F2 receipt
    rows_30 = [
        {"id": "R0", "responses": {"A": 0, "B": 1}},
        {"id": "R1", "responses": {"A": 1, "B": 1}},
        {"id": "R2", "responses": {"A": 1, "B": 0}},
        {"id": "R3", "responses": {"A": 2, "B": 0}},
    ]
    src = native_q._build_source("O8_T30_AB", rows_30, question_namespace="T30_Q")
    src["target_domains"] = {"A": ("0", "1", "2"), "B": ("0", "1")}
    qa = native_q._query_authority("O8_T30_QA")
    pred = native_q._branch_predicate(src, qa, tag="all")
    q_u = native_q._query(src, qa, pred, ("A",), tag="o8-t30-u", asked_eligible_raw=True)
    ex_u = native_q._run(src, qa, pred, q_u)
    e0 = derive_e0_f1_typed_incidence(
        query=q_u,
        execution=ex_u,
        declared_substantive_menu=("0", "1", "2"),
        scope_grain="COUNTRY_PARTITION",
        country_or_partition_id="CL_2026",
    )

    q_j = native_q._query(src, qa, pred, ("A", "B"), tag="o8-t30-j")
    ex_j = native_q._run(src, qa, pred, q_j)
    kn_j = receive_s04_i03_research(query=q_j, execution=ex_j)
    ws_j = S04GeneralJointWorkspace(knowledge=kn_j, expected_knowledge_ref=kn_j.ref)
    f2_rec = derive_bidirectional_f2_conditionals(ws_j, left_axes=(0,), right_axes=(1,))

    f03_ref = _mk_ref("F03Rule", "t30-f03")
    seals_signed = (
        F03DirectionalAtomSeal("a0", ("SRC", "ED", "A", "0", "ACT", "EN"), "NEGATIVE_OPPOSED", f03_ref),
        F03DirectionalAtomSeal("a1", ("SRC", "ED", "A", "1", "ACT", "EN"), "POSITIVE_ALIGNED", f03_ref),
        F03DirectionalAtomSeal("a2", ("SRC", "ED", "A", "2", "ACT", "EN"), "NEUTRAL_UNSIGNED", f03_ref),
    )
    seals_neutral = tuple(replace(s, direction_polarity="NEUTRAL_UNSIGNED") for s in seals_signed)

    v551_signed = publish_v551_direct_signed_atoms(
        e0_incidence_receipt=e0,
        f03_directional_seals=seals_signed,
        cell_support_counts={"a0": 1, "a1": 2, "a2": 1},
        excluded_audit_reasons={"r_out": "FRAME_INELIGIBLE"},
        demand_conditional_socket=True,
        aux_conditional_f2_receipt=f2_rec,
        consumer_socket_demand_ref=_mk_ref("SocketDemand", "t30-sock"),
    )
    v551_neutral = publish_v551_direct_signed_atoms(
        e0_incidence_receipt=e0,
        f03_directional_seals=seals_neutral,
        cell_support_counts={"a0": 1, "a1": 2, "a2": 1},
        excluded_audit_reasons={},
        demand_conditional_socket=False,
    )
    _must(v551_signed.material()["aux_socket_credit"] is True, "demanded socket earns credit")
    _must(v551_neutral.material()["aux_socket_credit"] is False, "unused socket earns zero credit")

    scope_b = {
        "source_id": "SRC22",
        "edition_sha256": "a" * 64,
        "partition_id": "CL",
        "authority_epoch": "EPOCH_1",
        "risk_set_id": "ELIGIBLE_ADULTS",
    }
    denoms_5 = {
        "raw_universe_n": 10,
        "eligible_frame_n": 8,
        "asked_n": 6,
        "answered_complete_case_n": 5,
        "conditioned_stratum_n": 4,
    }
    v552_s = publish_v552_structural_pressure(v551_packet=v551_signed, denominator_vector=denoms_5, scope_binding=scope_b)
    v552_n = publish_v552_structural_pressure(v551_packet=v551_neutral, denominator_vector=denoms_5, scope_binding=scope_b)
    # Hand-computed signed pressure: (+2 - 1) / 4 = 1/4; neutral = 0/1; coverage = 4/8 = 1/2
    _must(v552_s.material()["net_signed_pressure"] == "1/4", f"expected 1/4, got {v552_s.material()['net_signed_pressure']}")
    _must(v552_n.material()["net_signed_pressure"] == "0/1", "neutral pressure must be 0/1")
    _must(v552_s.material()["eligible_coverage_ratio"] == "1/2", "coverage 4/8 == 1/2")
    _must(v552_s.material()["aux_conditional_socket_carried"] is True, "socket carried")

    # Adverse refusals: undemanded socket payload, single-denominator collapse, missing seal, causal elevation
    _must_raise(
        S04OnePassError,
        lambda: publish_v551_direct_signed_atoms(
            e0_incidence_receipt=e0,
            f03_directional_seals=seals_neutral,
            cell_support_counts={"a0": 1, "a1": 2, "a2": 1},
            excluded_audit_reasons={},
            demand_conditional_socket=False,
            aux_conditional_f2_receipt=f2_rec,
        ),
        match="undemanded",
    )
    _must_raise(
        ObservedResearchError,
        lambda: publish_v552_structural_pressure(
            v551_packet=v551_signed,
            denominator_vector={"conditioned_stratum_n": 4},
            scope_binding=scope_b,
        ),
        match="single-denominator collapse",
    )
    _must_raise(
        S04OnePassError,
        lambda: publish_v551_direct_signed_atoms(
            e0_incidence_receipt=e0,
            f03_directional_seals=seals_signed,
            cell_support_counts={"a0": 1, "a1": 2, "a2": 1},
            excluded_audit_reasons={},
            claim_causal_elevation=True,
        ),
        match="causal",
    )


# ===========================================================================
# 5 & 6. T31 & T32: V551J RESPONDENT-LINK DIFF & V552J TWO-PRODUCER DIAMOND JOIN
# ===========================================================================

def test_o8_05_06_t31_v551j_link_diff_and_t32_v552j_two_producer_diamond_join_v553_read():
    c_auth_0 = native_q._auth("o8-v551j-c0", "TARGET_USE_PERMISSION", families=("EmpiricalFact@1.0.0",))
    c_auth_1 = native_q._auth("o8-v551j-c1", "TARGET_USE_PERMISSION", families=("EmpiricalFact@1.0.0",))
    reg = AuthorityRegistry((c_auth_0, c_auth_1))

    comps = (
        V551JComponentCertification("comp_x", 0, c_auth_0.authority_ref, 4),
        V551JComponentCertification("comp_y", 1, c_auth_1.authority_ref, 4),
    )
    risk_5 = {
        "raw_universe_n": 10,
        "eligible_frame_n": 8,
        "co_asked_n": 6,
        "co_answered_joint_n": 5,
        "outside_conditioned_n": 4,
    }
    scope_b = {
        "source_id": "SRC22",
        "edition_sha256": "b" * 64,
        "partition_id": "CL",
        "authority_epoch": "EPOCH_2",
        "risk_set_id": "ELIGIBLE_ADULTS",
    }
    e0_ref = _mk_ref("E0", "t31-e0")
    e2_ref = _mk_ref("E2", "t31-e2")

    # Identical cell-count aggregates (two ["0","0"] and two ["1","1"]), swapped respondent links!
    pkt_run1 = issue_v551j_joint_packet(
        ordered_components=comps,
        outside_family_conditioners=("region_cond",),
        five_risk_columns=risk_5,
        e0_parent_ref=e0_ref,
        e2_parent_ref=e2_ref,
        respondent_joint_membership={"r1": ("0", "0"), "r2": ("0", "0"), "r3": ("1", "1"), "r4": ("1", "1")},
        scope_binding=scope_b,
        authority_registry=reg,
    )
    pkt_run2 = issue_v551j_joint_packet(
        ordered_components=comps,
        outside_family_conditioners=("region_cond",),
        five_risk_columns=risk_5,
        e0_parent_ref=e0_ref,
        e2_parent_ref=e2_ref,
        respondent_joint_membership={"r1": ("1", "1"), "r2": ("0", "0"), "r3": ("0", "0"), "r4": ("1", "1")},
        scope_binding=scope_b,
        authority_registry=reg,
    )
    d_audit = diff_v551j_packets(pkt_run1, pkt_run2)
    _must(d_audit["aggregates_equal"] is True and d_audit["respondent_links_equal"] is False and d_audit["detectable_difference"] is True, "V551J-D link diff")
    _must(pkt_run1.review_only_sidecar.material()["positive_authority_granted"] is False, "review-only sidecar")

    pkt_review_only = issue_v551j_joint_packet(
        ordered_components=comps,
        outside_family_conditioners=("region_cond",),
        five_risk_columns=risk_5,
        e0_parent_ref=e0_ref,
        e2_parent_ref=e2_ref,
        respondent_joint_membership={"r1": ("0", "0"), "r2": ("0", "0"), "r3": ("1", "1"), "r4": ("1", "1")},
        scope_binding=scope_b,
        authority_registry=AuthorityRegistry(()),
        certification_grade="REVIEW_ONLY",
    )
    _must_raise(
        S04FF01SeamError,
        lambda: receive_v551j_at_ff01(v551j_packet=pkt_review_only, original_root_pin=_mk_ref("Root", "pin")),
        match="REVIEW_ONLY",
    )

    # Build V552 Leg 1 on identical scope_b to test T32 two-producer V552J diamond join
    src = native_q._build_source("O8_T32_A", [{"id": "R0", "responses": {"A": 0}}, {"id": "R1", "responses": {"A": 1}}], question_namespace="T32_Q")
    qa = native_q._query_authority("O8_T32_QA")
    pr_a = native_q._branch_predicate(src, qa, tag="all")
    qu_a = native_q._query(src, qa, pr_a, ("A",), tag="o8-t32-qu", asked_eligible_raw=True)
    ex_a = native_q._run(src, qa, pr_a, qu_a)
    e0_a = derive_e0_f1_typed_incidence(query=qu_a, execution=ex_a, declared_substantive_menu=("0", "1"), scope_grain="COUNTRY_PARTITION", country_or_partition_id="CL")

    seals_a = (
        F03DirectionalAtomSeal("0", ("S", "E", "A", "0", "ACT", "EN"), "NEGATIVE_OPPOSED", _mk_ref("F03", "0")),
        F03DirectionalAtomSeal("1", ("S", "E", "A", "1", "ACT", "EN"), "POSITIVE_ALIGNED", _mk_ref("F03", "1")),
    )
    v551_leg1_a = publish_v551_direct_signed_atoms(e0_incidence_receipt=e0_a, f03_directional_seals=seals_a, cell_support_counts={"0": 1, "1": 3}, excluded_audit_reasons={})
    v551_leg1_b = publish_v551_direct_signed_atoms(e0_incidence_receipt=e0_a, f03_directional_seals=seals_a, cell_support_counts={"0": 3, "1": 1}, excluded_audit_reasons={})
    denoms_5 = {"raw_universe_n": 10, "eligible_frame_n": 8, "asked_n": 6, "answered_complete_case_n": 5, "conditioned_stratum_n": 4}
    v552_a = publish_v552_structural_pressure(v551_packet=v551_leg1_a, denominator_vector=denoms_5, scope_binding=scope_b)
    v552_b = publish_v552_structural_pressure(v551_packet=v551_leg1_b, denominator_vector=denoms_5, scope_binding=scope_b)

    join_11 = join_v552j_independent_legs(pressure_leg=v552_a, joint_leg=pkt_run1)
    join_21 = join_v552j_independent_legs(pressure_leg=v552_b, joint_leg=pkt_run1)
    join_12 = join_v552j_independent_legs(pressure_leg=v552_a, joint_leg=pkt_run2)

    # LMX-022: attaching joint never mutates Leg 1 pressure
    _must(join_11.material()["conserved_v552_net_signed_pressure"] == v552_a.material()["net_signed_pressure"], "LMX-022 pressure conservation")

    read_11 = read_v552j_at_v553_first_consumer(v552j_packet=join_11, expected_pressure_leg_ref=v552_a.ref, expected_joint_leg_ref=pkt_run1.ref)
    read_21 = read_v552j_at_v553_first_consumer(v552j_packet=join_21, expected_pressure_leg_ref=v552_b.ref, expected_joint_leg_ref=pkt_run1.ref)
    read_12 = read_v552j_at_v553_first_consumer(v552j_packet=join_12, expected_pressure_leg_ref=v552_a.ref, expected_joint_leg_ref=pkt_run2.ref)

    _must(read_11.material()["receiving_value_digest"] != read_21.material()["receiving_value_digest"], "V553 read must change when Leg 1 changes")
    _must(read_11.material()["receiving_value_digest"] != read_12.material()["receiving_value_digest"], "V553 read must change when Leg 2 changes")

    # Valid-empty retention & adverse refusals (review-only leg, scope mismatch, single-leg substitute)
    pkt_empty = issue_v551j_joint_packet(
        ordered_components=comps,
        outside_family_conditioners=("region_cond",),
        five_risk_columns={**risk_5, "outside_conditioned_n": 0},
        e0_parent_ref=e0_ref,
        e2_parent_ref=e2_ref,
        respondent_joint_membership={},
        scope_binding=scope_b,
        authority_registry=reg,
    )
    join_emp = join_v552j_independent_legs(pressure_leg=v552_a, joint_leg=pkt_empty)
    read_emp = read_v552j_at_v553_first_consumer(v552j_packet=join_emp, expected_pressure_leg_ref=v552_a.ref, expected_joint_leg_ref=pkt_empty.ref)
    _must(read_emp.material()["valid_empty_retained"] is True and read_emp.material()["receiving_value_digest"] is None, "valid-empty V552J")

    _must_raise(EmpiricalSeamError, lambda: join_v552j_independent_legs(pressure_leg=v552_a, joint_leg=pkt_review_only), match="REVIEW_ONLY")
    _must_raise(EmpiricalSeamError, lambda: join_v552j_independent_legs(pressure_leg=v552_a, joint_leg=v552_a), match="V551JJointPacket")


# ===========================================================================
# 7 & 8. T33 & T34: MULTI-FAMILY M1->M2 RELEASE & B5 AS-OF / I4 FIRST USE
# ===========================================================================

def test_o8_07_08_t33_multi_family_m1_m2_and_t34_b5_as_of_i4_swap_and_revocation(tmp_path: Path):
    # T33: Build one RULE_SATISFIED family, one abstaining family, and one omitted unselected family
    auth_sup = m1_fx._m1_authority("o8-m1-sup")
    _, _, bundle_sup = m1_fx._bundle(validator_authorities=(auth_sup,))
    bind_sup = m1_fx._binding(auth_sup)

    auth_abs = m1_fx._m1_authority("o8-m1-abs")
    _, _, bundle_abs = m1_fx._bundle(validator_authorities=(auth_abs,))
    bundle_abs_2 = replace(bundle_abs, requested_claim_family_id="FAMILY_ABSTAIN_2")
    bind_abs = replace(m1_fx._binding(auth_abs), claim_family_id="FAMILY_ABSTAIN_2")

    reg_m1 = m1_mod.M1ValidatorRegistry((
        m1_mod.FamilyValidatorRegistration.from_binding(bind_sup, m1_fx._validator(outcome="RULE_SATISFIED")),
        m1_mod.FamilyValidatorRegistration.from_binding(bind_abs, m1_fx._validator(outcome="INSUFFICIENT_SUPPORT")),
    ))
    adj_ref = _mk_ref("IndependentAdjudicator", "panel-alpha")

    cands = (
        LearnedFamilyCandidateSpec(
            family_id=bundle_sup.requested_claim_family_id,
            rule_id=bundle_sup.requested_claim_rule_id,
            intended_use="S05_LEARNED_DESCRIPTIVE_RELEASE",
            evidence_grade="EMPIRICAL_SAMPLE_VERIFIED",
            adjudication_clock_utc="2026-12-29T18:00:00Z",
            independent_adjudicator_ref=adj_ref,
            input_bundle=bundle_sup,
            family_rule_binding=bind_sup,
        ),
        LearnedFamilyCandidateSpec(
            family_id="FAMILY_ABSTAIN_2",
            rule_id=bundle_abs_2.requested_claim_rule_id,
            intended_use="S05_LEARNED_DESCRIPTIVE_RELEASE",
            evidence_grade="EMPIRICAL_SAMPLE_VERIFIED",
            adjudication_clock_utc="2026-12-29T18:00:00Z",
            independent_adjudicator_ref=adj_ref,
            input_bundle=bundle_abs_2,
            family_rule_binding=bind_abs,
        ),
        LearnedFamilyCandidateSpec(
            family_id="FAMILY_UNSELECTED_3",
            rule_id="RULE_OMITTED_3",
            intended_use="S05_DEFERRED_SCOPE",
            evidence_grade="NOT_EVALUATED",
            adjudication_clock_utc="2026-12-29T18:00:00Z",
            independent_adjudicator_ref=adj_ref,
            input_bundle=None,
            family_rule_binding=None,
            unselected_reason_if_omitted="OUT_OF_TRANCHE_SCOPE",
        ),
    )

    repo_a = M2Repository()
    rel_a = adjudicate_and_release_selected_learned_families(
        repository=repo_a,
        candidates=cands,
        validator_registry=reg_m1,
        expected_scope_token="SCOPE_O8_T33",
    )
    repo_b = M2Repository()
    rel_b = adjudicate_and_release_selected_learned_families(
        repository=repo_b,
        candidates=cands,
        validator_registry=reg_m1,
        expected_scope_token="SCOPE_O8_T33",
    )
    _must(rel_a.content_hash == rel_b.content_hash, "T33 deterministic M1->M2 reproduction")
    _must(rel_a.material()["supported_family_ids"] == [bundle_sup.requested_claim_family_id], "supported family released")
    _must("FAMILY_ABSTAIN_2" in rel_a.material()["unselected_family_reasons"], "abstaining family reason recorded")
    _must("FAMILY_UNSELECTED_3" in rel_a.material()["unselected_family_reasons"], "omitted family reason recorded")
    _must("FAMILY_ABSTAIN_2" not in rel_a.released_by_family, "abstaining family must never mint M2 release")

    # Test-rule / self-issued adjudicator & unpublished release refusals
    _must_raise(
        M1BlockedError,
        lambda: LearnedFamilyCandidateSpec(
            family_id="FAM_BAD",
            rule_id="TEST_ONLY_RULE",
            intended_use="USE",
            evidence_grade="GRADE",
            adjudication_clock_utc="2026-12-29T18:00:00Z",
            independent_adjudicator_ref=adj_ref,
            input_bundle=None,
            family_rule_binding=None,
            unselected_reason_if_omitted="NONE",
        ),
        match="test rule",
    )
    _must_raise(
        M2ReleaseError,
        lambda: adjudicate_and_release_selected_learned_families(
            repository=M2Repository(),
            candidates=(cands[0],),
            validator_registry=reg_m1,
            expected_scope_token="SCOPE_O8_T33",
            publish_supported=False,
        ),
        match="unpublished M2 release",
    )

    # T34: B5 current vs prior-as-of selection & live I4 consumer swap
    case_v1 = ulc_fx._build_case(valid_empty=False)
    # Use distinct second composition_b + producer_query_b so swapping B5 release v1 -> v2 changes I4 reader output!
    comp_v2 = case_v1["composition_b"]
    cq2 = case_v1["consumer_query"]
    mrule2 = case_v1["model_rule"]
    pq2 = case_v1["producer_query_b"]
    pred2 = case_v1["predicate"]

    # Ensure learned_result carries b5_current_selection_effect=True for CURRENT_EXACT
    auth_b5 = m1_fx._m1_authority("o8-b5-sel")
    _, _, bun_b5 = m1_fx._bundle(validator_authorities=(auth_b5,))
    bind_b5 = m1_fx._binding(auth_b5)
    disp_b5 = m1_mod.adjudicate_learned_empirical(bun_b5, bind_b5, validator_registry=m1_fx._registry(bind_b5, m1_fx._validator(outcome="RULE_SATISFIED")))
    contract_b5 = ulc_fx._contract(
        route="M1_M2_B5",
        binding=bind_b5,
        actions=("REGISTER", "PUBLISH", "SELECT_CURRENT"),
        tag="o8-b5-cur",
    )
    learned_cur = compose_learned_world(
        contract_b5,
        m2_repository=M2Repository(),
        lifecycle_executor=LearnedProductLifecycleExecutor(),
        m1_disposition=disp_b5,
    )

    dep_1 = _mk_ref("ConstituentDep", "dep-1")
    dep_2 = _mk_ref("ConstituentDep", "dep-2")
    rel_ref_v1 = _mk_ref("B5Release", "v1")
    rel_ref_v2 = _mk_ref("B5Release", "v2")

    history_v1_only = [
        {
            "release_ref": rel_ref_v1,
            "issue_epoch": 10,
            "expiry_epoch": 200,
            "supersedes_release_ref": None,
            "promoted_current": True,
            "revoked": False,
            "dependency_refs": (dep_1,),
            "learned_result": learned_cur,
            "composition": case_v1["composition"],
        }
    ]
    res_cur_v1 = resolve_b5_as_of_and_evaluate_i4_reader(
        release_history=history_v1_only,
        query_mode="CURRENT_EXACT",
        active_dependency_refs=frozenset({dep_1, dep_2}),
        current_clock_epoch=50,
        consumer_query=case_v1["consumer_query"],
        model_rule=case_v1["model_rule"],
        producer_query_ref=case_v1["producer_query"].ref,
        producer_predicate_ref=case_v1["predicate"].ref,
    )

    history_v1_v2 = [
        *history_v1_only,
        {
            "release_ref": rel_ref_v2,
            "issue_epoch": 20,
            "expiry_epoch": 200,
            "supersedes_release_ref": rel_ref_v1,
            "promoted_current": True,
            "revoked": False,
            "dependency_refs": (dep_1, dep_2),
            "learned_result": learned_cur,
            "composition": comp_v2,
        },
    ]
    res_cur_v2 = resolve_b5_as_of_and_evaluate_i4_reader(
        release_history=history_v1_v2,
        query_mode="CURRENT_EXACT",
        active_dependency_refs=frozenset({dep_1, dep_2}),
        current_clock_epoch=50,
        consumer_query=cq2,
        model_rule=mrule2,
        producer_query_ref=pq2.ref,
        producer_predicate_ref=pred2.ref,
    )
    _must(res_cur_v2.selected_release_ref == rel_ref_v2, "swap selected v2")
    _must(res_cur_v1.i4_consumer_result.result_hash != res_cur_v2.i4_consumer_result.result_hash, "swapping B5 release changes I4 reader output")
    _must(res_cur_v2.i01k_audit.implicit_latest_global_overlay_permitted is False, "I01K distinction recorded")

    # Authorized prior-as-of at epoch=15 recovers v1
    res_as_of_15 = resolve_b5_as_of_and_evaluate_i4_reader(
        release_history=history_v1_v2,
        query_mode="PRIOR_AS_OF",
        requested_as_of_epoch=15,
        allow_authorized_prior_as_of=True,
        active_dependency_refs=frozenset({dep_1, dep_2}),
        current_clock_epoch=50,
        consumer_query=case_v1["consumer_query"],
        model_rule=case_v1["model_rule"],
        producer_query_ref=case_v1["producer_query"].ref,
        producer_predicate_ref=case_v1["predicate"].ref,
    )
    _must(res_as_of_15.selected_release_ref == rel_ref_v1, "prior-as-of recovered v1")
    _must(res_as_of_15.i4_consumer_result.result_hash == res_cur_v1.i4_consumer_result.result_hash, "restart/as-of parity")

    # Durable cold restart parity via AtomicClosurePointerStore
    pstore = AtomicClosurePointerStore(tmp_path / "b5_pointer_store")
    src_dir = tmp_path / "b5_body"
    src_dir.mkdir()
    (src_dir / "b5_receipt.json").write_text(res_cur_v2.payload_json, encoding="utf-8")
    root_hex = res_cur_v2.content_hash
    ptr_binding = CurrentPointerBinding(
        source_ref=rel_ref_v2,
        transport_id="B5_DURABLE_POINTER",
        pointer_slot="b5_current",
        authority_digest="a" * 64,
        registry_digest="b" * 64,
        semantics_ref=res_cur_v2.ref,
        schema_version="1.0.0",
        compiler_digest="c" * 64,
    )
    pstore.stage_and_promote(
        binding=ptr_binding,
        source_closure_dir=src_dir,
        root_identity=root_hex,
        expected_previous_root=None,
        expected_generation=0,
    )
    reopened = AtomicClosurePointerStore(tmp_path / "b5_pointer_store").read_current(
        pointer_slot="b5_current",
        expected_binding=ptr_binding,
    )
    _must(reopened is not None and reopened["root_identity"] == root_hex, "cold restart B5 pointer parity")

    # Adverse refusals: dropped dependency, expired epoch, revoked constituent, unpromoted implicit latest
    _must_raise(
        LearnedWorldCompositionBlocked,
        lambda: resolve_b5_as_of_and_evaluate_i4_reader(
            release_history=history_v1_v2,
            query_mode="CURRENT_EXACT",
            active_dependency_refs=frozenset({dep_1}),
            current_clock_epoch=50,
            consumer_query=cq2,
            model_rule=mrule2,
            producer_query_ref=pq2.ref,
            producer_predicate_ref=pred2.ref,
        ),
        match="dropped constituent dependency",
    )
    _must_raise(
        LearnedWorldCompositionBlocked,
        lambda: resolve_b5_as_of_and_evaluate_i4_reader(
            release_history=history_v1_v2,
            query_mode="CURRENT_EXACT",
            active_dependency_refs=frozenset({dep_1, dep_2}),
            revoked_constituent_refs=frozenset({dep_2}),
            current_clock_epoch=50,
            consumer_query=cq2,
            model_rule=mrule2,
            producer_query_ref=pq2.ref,
            producer_predicate_ref=pred2.ref,
        ),
        match="revoked constituent",
    )
    _must_raise(
        LearnedWorldCompositionBlocked,
        lambda: resolve_b5_as_of_and_evaluate_i4_reader(
            release_history=history_v1_v2,
            query_mode="CURRENT_EXACT",
            active_dependency_refs=frozenset({dep_1, dep_2}),
            current_clock_epoch=250,
            consumer_query=cq2,
            model_rule=mrule2,
            producer_query_ref=pq2.ref,
            producer_predicate_ref=pred2.ref,
        ),
        match="expired",
    )


# ===========================================================================
# 9. T35: GENERALIZED k-TARGET FF01 INGRESS (XOR TWINS, REVERSE F2, I05, 0 I03)
# ===========================================================================

def test_o8_09_t35_generalized_k_target_ff01_ingress_xor_footprint_and_zero_i03_reruns(monkeypatch):
    ws_a, _, _ = _build_xor_s04_workspace(0)
    ws_b, _, _ = _build_xor_s04_workspace(1)

    rows_d = [
        {"id": "R0a", "responses": {"G": 0, "Y": 1}},
        {"id": "R0b", "responses": {"G": 0, "Y": 1}},
        {"id": "R1a", "responses": {"G": 1, "Y": 0}},
        {"id": "R1b", "responses": {"G": 1, "Y": 0}},
    ]
    src_d = native_q._build_source("O8_T35_DISC", rows_d, question_namespace="T35_D")
    qa_d = native_q._query_authority("O8_T35_QA")
    da_d = disc_ex._d_auth("o8-t35-disc")
    all_pd = native_q._branch_predicate(src_d, qa_d, tag="all")
    yq_d = native_q._query(src_d, qa_d, all_pd, ("Y",), tag="y-tmpl")
    g0_pd = native_q._predicate(src_d, qa_d, native_q._response_leaf(src_d, qa_d, "G", 0), tag="g_0")
    g1_pd = native_q._predicate(src_d, qa_d, native_q._response_leaf(src_d, qa_d, "G", 1), tag="g_1")
    gram_d = disc_ex._grammar(
        operation="I03-OP-o8-t35-disc",
        atoms=[disc_ex._atom("ALL", all_pd, "BRANCH"), disc_ex._atom("G_0", g0_pd, "RESPONSE"), disc_ex._atom("G_1", g1_pd, "RESPONSE")],
        templates=[disc_ex._qt("Y", yq_d)],
        rules=[disc_ex._rule("r_t35", "PAIR_RESPONSE_COTRAVEL", "SINGLE_ATOM", atom_ids=("G_0", "G_1"), baseline_atom_id="ALL", query_template_id="Y", validation={"kind": "DISTRIBUTION_DIFFERS_FROM_BASELINE"})],
    )
    dauth_d = disc_ex._discovery_authority(src_d, gram_d, da_d, tag="o8-t35")
    reg_d = native_q._registry(src_d, qa_d, da_d)
    disc_res = disc_ex.execute_exact_bounded_discovery(
        repository=src_d["repo"],
        discovery_authority=dauth_d,
        authority_registry=reg_d,
        release_refs=(src_d["release_ref"],),
        predicate_catalog=(all_pd, g0_pd, g1_pd),
        query_template_catalog=(yq_d,),
    )
    rec_t21 = reconcile_i05_frontier_and_recursive_roles(discovery=disc_res, discovery_authority=dauth_d)

    # Forbid any new execute_empirical_query call during S04 -> generalized FF01 reception!
    def _forbid_i03(*_a, **_kw):
        raise AssertionError("T35 violated: reran I03 during generalized FF01 ingress!")

    monkeypatch.setattr(native_q, "execute_empirical_query", _forbid_i03)

    pin_a = _mk_ref("ExternalRootPin", "xor-a")
    pin_b = _mk_ref("ExternalRootPin", "xor-b")

    ing_a = receive_s04_generalized_ff01(
        workspace=ws_a,
        original_root_pin=pin_a,
        expected_knowledge_ref=ws_a._knowledge.ref,
        target_names=("X", "Y", "Z"),
        conditioner_indices=(0, 1),
    )
    ing_b = receive_s04_generalized_ff01(
        workspace=ws_b,
        original_root_pin=pin_b,
        expected_knowledge_ref=ws_b._knowledge.ref,
        target_names=("X", "Y", "Z"),
        conditioner_indices=(0, 1),
    )
    fp_a = consume_generalized_ff01_pressure_footprint(ingress=ing_a, expected_root_pin=pin_a)
    fp_b = consume_generalized_ff01_pressure_footprint(ingress=ing_b, expected_root_pin=pin_b)
    _must(fp_a["total_supported_mass"] == 4 and fp_a["observed_empty_count"] == 4, "4 supported + 4 empty XOR cells")
    _must(fp_a["cell_pressure_footprint"] != fp_b["cell_pressure_footprint"], "XOR twins produce distinct 3-target pressure footprints")

    # Reverse conditional F2 ingress
    f2_rev = derive_bidirectional_f2_conditionals(ws_a, left_axes=(0, 1), right_axes=(2,))
    ing_f2 = receive_s04_generalized_ff01(
        workspace=ws_a,
        original_root_pin=pin_a,
        expected_knowledge_ref=ws_a._knowledge.ref,
        target_names=("X", "Y", "Z"),
        conditioner_indices=(2,),
        reverse_f2_receipt=f2_rev,
    )
    _must(ing_f2.semantic_projection()["ingress_mode"] == "REVERSE_CONDITIONAL_F2", "reverse F2 mode")

    # Build discovery result BEFORE monkeypatching execute_empirical_query!
    sup_cid = rec_t21["supported"][0]
    ing_disc = receive_approved_discovery_at_generalized_ff01(
        reconciled_frontier=rec_t21,
        selected_candidate_id=sup_cid,
        original_root_pin=pin_a,
    )
    _must(ing_disc.semantic_projection()["ingress_mode"] == "APPROVED_DISCOVERY_ROLE", "approved discovery ingress")

    # Adverse refusals: binary pair-hop approximation, aggregate marginals only, causal mechanism, reserved permission token
    _must_raise(
        FF01GenericIngressError,
        lambda: receive_s04_generalized_ff01(
            workspace=ws_a,
            original_root_pin=pin_a,
            expected_knowledge_ref=ws_a._knowledge.ref,
            from_pairwise_hop_approximation=True,
        ),
        match="pair-hop",
    )
    _must_raise(
        FF01GenericIngressError,
        lambda: receive_s04_generalized_ff01(
            workspace=ws_a,
            original_root_pin=pin_a,
            expected_knowledge_ref=ws_a._knowledge.ref,
            aggregate_marginals_only=True,
        ),
        match="aggregate-only",
    )
    _must_raise(
        FF01GenericIngressError,
        lambda: receive_s04_generalized_ff01(
            workspace=ws_a,
            original_root_pin=pin_a,
            expected_knowledge_ref=ws_a._knowledge.ref,
            claim_causal_mechanism=True,
        ),
        match="causal",
    )
    _must_raise(
        FF01GenericIngressError,
        lambda: receive_s04_generalized_ff01(
            workspace=ws_a,
            original_root_pin=pin_a,
            expected_knowledge_ref=ws_a._knowledge.ref,
            producer_permission_ceiling=("FF02_CAUSAL_PROMOTION",),
        ),
        match="protected use",
    )


# ===========================================================================
# 10. T41: RECIPROCAL INQUIRY LOOP, CONCEPT SPLIT & TEXT SELF-CERT REFUSAL
# ===========================================================================

def test_o8_10_t41_reciprocal_inquiry_loop_concept_split_and_text_self_cert_refusal(tmp_path: Path):
    first, _, _ = d55_sources(tmp_path)
    study, _, _ = first

    src_u = Source("register", "1", "archive://u03/1", "pin", "custodian")
    e1 = Entity("unit", "u1")
    e2 = Entity("unit", "u2")
    e3 = Entity("unit", "u3")
    e4 = Entity("unit", "u4")

    b_init = Bundle(
        "initial",
        src_u,
        (
            observe("position", e1, "artisan", src_u, "t0"),
            observe("position", e2, "artisan", src_u, "t0"),
            observe("position", e3, "artisan", src_u, "t0"),
            observe("position", e4, "artisan", src_u, "t0"),
        ),
    )
    fab_0 = EvidenceFabric.empty().admit(b_init)
    lat_0 = induce_concepts(fab_0, "unit")
    origin_c = next(c for c in lat_0.concepts if c.intent and c.support == 4)

    # Counterexample splits the 4 units into two distinct sub-concepts (guild_bound vs contract_free)
    b_split = Bundle(
        "countercase",
        src_u,
        (
            observe("tenure", e1, "guild_bound", src_u, "t1"),
            observe("tenure", e2, "guild_bound", src_u, "t1"),
            observe("tenure", e3, "contract_free", src_u, "t1"),
            observe("tenure", e4, "contract_free", src_u, "t1"),
        ),
    )
    fab_1 = fab_0.admit(b_split)

    res_1 = study.execute_reciprocal_inquiry_cycle(
        origin_concept=origin_c,
        updated_fabric=fab_1,
        entity_kind="unit",
        minority_signal={"split_axis": "tenure", "split_category": "contract_free", "target_axis": "solidarity"},
        proposer_text_claim="Hypothetical LLM narrative",
        dependent_claim_ids=("claim_homogeneous_artisan",),
        untested_frontier_ids=("front_rural_1",),
        confirmed_null_ids=("null_region_2",),
        denied_probe_ids=("denied_secret_3",),
        requested_action="SPLIT",
    )
    res_2 = study.execute_reciprocal_inquiry_cycle(
        origin_concept=origin_c,
        updated_fabric=fab_1,
        entity_kind="unit",
        minority_signal={"split_axis": "tenure", "split_category": "contract_free", "target_axis": "solidarity"},
        proposer_text_claim="Hypothetical LLM narrative",
        dependent_claim_ids=("claim_homogeneous_artisan",),
        untested_frontier_ids=("front_rural_1",),
        confirmed_null_ids=("null_region_2",),
        denied_probe_ids=("denied_secret_3",),
        requested_action="SPLIT",
    )
    _must(res_1["replay_digest"] == res_2["replay_digest"], "independent replay recovers identical decisions")
    _must(res_1["lifecycle_action"] == "SPLIT" and len(res_1["resulting_concept_ids"]) == 2, "concept split into 2 subconcepts")
    _must(res_1["invalidated_claim_ids"] == ("claim_homogeneous_artisan",), "dependent claim invalidated")
    _must(res_1["spawned_followup_question"] is not None, "unexpected minority spawned unlisted follow-up test")
    _must(res_1["proposer_text_issued_meaning"] is False, "proposer text never issues meaning")

    # Refusals: text self-certification and overlapping frontier/null/denied buckets
    _must_raise(
        Held,
        lambda: study.execute_reciprocal_inquiry_cycle(
            origin_concept=origin_c,
            updated_fabric=fab_1,
            entity_kind="unit",
            allow_text_self_certification=True,
        ),
        match="PROPOSER_TEXT_CANNOT_ISSUE_EVIDENCE",
    )
    _must_raise(
        Held,
        lambda: study.execute_reciprocal_inquiry_cycle(
            origin_concept=origin_c,
            updated_fabric=fab_1,
            entity_kind="unit",
            untested_frontier_ids=("dup_id",),
            confirmed_null_ids=("dup_id",),
        ),
        match="disjoint",
    )


# ===========================================================================
# 11 & 12. T68: 238-MODULE CEI DISPOSITION & LIVE B197/B198/B200/B203/C189 -> N9
# ===========================================================================

def test_o8_11_t68_238_module_cei_disposition_zero_bulk_import_and_zero_closed_actors():
    cand = _cand_root()
    ledger = disposition_cei_238_inventory(cand)
    _must(ledger["b_count"] == 130 and ledger["c_count"] == 101 and ledger["u_count"] == 7, "130 B + 101 C + 7 U")
    _must(ledger["total_modules"] == 238, "238 total CEI modules")
    _must(ledger["newly_imported_modules_during_scan"] == 0, "zero bulk imports during scan")
    _must(ledger["closed_actor_modules_invoked"] is False, "zero closed actor invocations")

    by_mod = {r["module"]: r for r in ledger["records"]}
    _must(by_mod["C175_MATERIAL_WORLD_PREVIEW.py"]["disposition"] == "INAPPLICABLE_CLOSED_BOUNDARY", "C175 marked closed actor boundary")
    for active_m in (
        "B197_TYPED_MECHANISM_ACQUISITION.py",
        "B198_RELATIONAL_SCIENCE.py",
        "B200_RELATIONAL_TIMELINE.py",
        "B203_RELATIONAL_ACTION_DESIGN.py",
        "C189_MATERIAL_CONDITIONED_WORLD_PREVIEW.py",
        "UNIVERSAL_CONCEPT_FORMATION.py",
    ):
        _must(by_mod[active_m]["disposition"] == "SELECTED_ACTIVE_CAPABILITY", f"{active_m} active")

    _must_raise(Held, lambda: disposition_cei_238_inventory(cand, attempt_bulk_import=True), match="T68_BULK_IMPORT_REFUSED")


def test_o8_12_t68_live_cei_b197_b198_b200_b203_c189_to_n9_pipeline_source_change_and_ablation():
    # 1. Source change alters B198 concepts, B200/B169 temporal mechanism counts, B203 proposal, and N9 modality
    env_denied = execute_cei_reader_pipeline(late_work_status="DENIED")
    env_asserted = execute_cei_reader_pipeline(late_work_status="ASSERTED")
    env_unknown = execute_cei_reader_pipeline(late_work_status="UNKNOWN")

    _must(env_denied.n9_offer_modality == "INHIBITED", "DENIED -> INHIBITED")
    _must(env_asserted.n9_offer_modality == "FACILITATED", "ASSERTED -> FACILITATED")
    _must(env_unknown.n9_offer_modality == "FEASIBLE", "UNKNOWN != DENIED -> FEASIBLE")
    _must(env_denied.compatible_temporal_mechanisms == (("change", 1), ("persist", 0)), "temporal mechanism discrimination (1,0)")
    _must(env_asserted.compatible_temporal_mechanisms == (("change", 0), ("persist", 1)), "temporal mechanism flip (0,1)")
    _must(env_unknown.compatible_temporal_mechanisms == (("change", 1), ("persist", 1)), "UNKNOWN keeps both mechanisms open (1,1)")

    # 2. Removing/ablating selected CEI output produces a specific changed decision (LMX-041 zero decorative ontology)
    env_ablated = execute_cei_reader_pipeline(late_work_status="ASSERTED", ablate_cei_output=True)
    _must(
        env_ablated.n9_offer_modality == "UNRESOLVED" and env_ablated.bounded_action_proposal_id is None,
        "ablating CEI output must change decision from FACILITATED to UNRESOLVED",
    )

    # 3. Live B197 rival-directed mechanism acquisition on U01 EvidenceFabric
    r197, f197, ad197, offers197, _ = b197_setup()
    p197 = plan_b197((r197,), ((f197, ad197),), offers197)
    _must(p197.base == (("same", 4), ("reverse", 4)), "B197 base rival counts")
    g197, ch197, rc197, new197 = b197_answer(r197, f197, ad197, p197, offers197[0], 0, offers197[0].outcomes[0])
    rec197 = receive_b197((r197,), ((f197, ad197),), p197, rc197, g197, ch197, admitted=new197).record
    _must(b197_counts(rec197) == (2, 2), "B197 narrows compatible rival mechanisms from (4,4) to (2,2)")

    # 4. Actor-free C189 bounded conditional offer compilation
    h124, ad124, _ = c124_material(resolved=True)
    dem = Demand(h124, "worker", "generated material course", activities=("labor", "care"))
    ad_c = (*ad124, dem)
    reading = c189_material_read(dem, admitted=ad_c)
    axes_c = ("course_state", "exhaustive", "historical_uncertainty", "material_challenges", "recipe_challenges", "known")
    rows_c = {}
    for case in reading.cases:
        for course in case.courses:
            if course.activities != dem.activities:
                continue
            s = c189_signals(case, course)
            vals = tuple(u_canonical(s[k]) for k in axes_c)
            rows_c[vals] = "member" if (course.state == "FEASIBLE" and course.known) else "excluded"
    pos_json = u_canonical({"id": "pos-1", "actor": "fictional-worker", "field": "work-access", "effective_from": 0, "effective_until": None})
    b_c189 = C189Binding(pos_json, axes_c, tuple(rows_c.items()), "qualified conditional binding")
    rules_json = u_canonical([{"id": "g1", "operation": "WORK", "location": "workshop", "all_of": [{"kind": "RECORDED_POSITION", "field": "work-access", "equals": "member"}], "effective_from": 0, "effective_until": None}])
    t_c189 = C189Template(dem.activities, "fictional-worker", "WORK", "workshop", (b_c189,), rules_json, "qualified template")
    c189_out = compile_bounded_c189_correspondence_offers(dem, (t_c189,), admitted=(*ad_c, b_c189, t_c189), warrant="actor-free local offer")
    _must(c189_out["feasible_count"] >= 1 and c189_out["inhibited_count"] >= 1 and c189_out["closed_actor_invoked"] is False, "C189 actor-free offers")
    _must(not any("um_sorok_organism" in m.lower() for m in sys.modules), "zero closed actor dependencies loaded")

    # 5. Adverse refusals: causal promotion, unused axes, inferred universality across unmapped regimes
    _must_raise(Held, lambda: execute_cei_reader_pipeline(claim_causal_promotion=True), match="causal promotion")
    _must_raise(Held, lambda: execute_cei_reader_pipeline(used_axes=("works", "controls")), match="unused")
    _must_raise(
        Held,
        lambda: execute_cei_reader_pipeline(target_regime="REGIME_MODERN_2020", crosswalk_admitted=False),
        match="universality",
    )


# ===========================================================================
# 13 & 14. RULE 4 CALL-GRAPH TRAVERSAL PROOF & PLAN R6 OFFLINE VALIDATION
# ===========================================================================

def test_o8_13_rule4_programmatic_call_graph_traversal_across_order8_canonical_owners(monkeypatch, tmp_path: Path):
    import B198_RELATIONAL_SCIENCE as b198_mod
    import B203_RELATIONAL_ACTION_DESIGN as b203_mod
    import UNIVERSAL_CONCEPT_FORMATION as ucf_mod
    import rawlsing_next.field_forge_generic_empirical_ingress as ffg_mod
    import rawlsing_next.pre553_discovery_adaptive as da_mod

    counts = {"adaptive": 0, "ff01_gen": 0, "ucf": 0, "b198": 0, "b203": 0}

    def _wrap(mod, attr: str, key: str):
        orig = getattr(mod, attr)

        @wraps(orig)
        def _counted(*a, **kw):
            counts[key] += 1
            return orig(*a, **kw)

        monkeypatch.setattr(mod, attr, _counted)

    _wrap(da_mod, "execute_adaptive_exploration", "adaptive")
    _wrap(ffg_mod, "receive_generalized_ff01_descriptive_ingress", "ff01_gen")
    _wrap(ucf_mod, "evaluate_concept_lifecycle_transition", "ucf")
    _wrap(b198_mod, "assess", "b198")
    _wrap(b203_mod, "propose", "b203")

    # Trigger T28 -> execute_adaptive_exploration
    d_auth, reg, _, _ = ad_fx._authority('o8-t28')
    recover_v547_v548_recursive_minority_branches(
        discovery_rows=[
            {"respondent_id": "d1", "g": "a", "y": "0"},
            {"respondent_id": "d2", "g": "b", "y": "1"},
        ],
        heldout_rows=[{"respondent_id": "h1", "g": "a", "y": "0"}],
        target_axis="y",
        candidate_split_axes=("g",),
        cohort_epoch="E1",
        discovery_authority=d_auth,
        authority_registry=reg,
        determinant_state_ref=_mk_ref("Det", "cg"),
        min_branch_support_n=1,
    )

    # Trigger T35 -> receive_generalized_ff01_descriptive_ingress
    ws, _, _ = _build_xor_s04_workspace(0)
    receive_s04_generalized_ff01(
        workspace=ws,
        original_root_pin=_mk_ref("Pin", "cg"),
        expected_knowledge_ref=ws._knowledge.ref,
    )

    # Trigger T41 -> evaluate_concept_lifecycle_transition
    first, _, _ = d55_sources(tmp_path)
    study, _, _ = first
    s_u = Source("r", "1", "archive://cg", "p", "c")
    e_u = Entity("u", "1")
    fab = EvidenceFabric.empty().admit(Bundle("b", s_u, (observe("k", e_u, "v", s_u, "t"),)))
    c0 = next(c for c in induce_concepts(fab, "u").concepts if c.intent)
    study.execute_reciprocal_inquiry_cycle(origin_concept=c0, updated_fabric=fab, entity_kind="u")

    # Trigger T68 -> B198.assess & B203.propose
    execute_cei_reader_pipeline()

    for k, v in counts.items():
        _must(v >= 1, f"Canonical owner {k} was bypassed (call count={v})!")


def test_o8_14_plan_bundle_offline_validation_and_candidate_merkle_sync():
    pdir = _plan_dir()
    sp = subprocess.run(["shasum", "-a", "256", "-c", "SHA256SUMS"], cwd=pdir, capture_output=True, text=True)
    _must(sp.returncode == 0, f"Plan SHA256SUMS failed: {sp.stdout} {sp.stderr}")

    for seed, flags in (("5", ["-B"]), ("89", ["-B", "-O"])):
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": seed}
        vp = subprocess.run([sys.executable, *flags, "validate.py"], cwd=pdir, env=env, capture_output=True, text=True)
        _must(vp.returncode == 0 and "9 negative controls" in vp.stdout, f"validate.py seed={seed}: {vp.stderr}")

    np = subprocess.run(["node", "test_ui.js"], cwd=pdir, capture_output=True, text=True)
    _must(np.returncode == 0, f"node test_ui.js failed: {np.stderr}")

    exp_merkle = os.environ.get("C3_EXPECTED_CANDIDATE_MERKLE", "").strip()
    if exp_merkle:
        for fn in ("plan.json", "FIRST_COMMISSION.md", "README.md", "IMPLEMENTATION_PLAN.md", "IMPLEMENTATION_PLAN.html"):
            _must(exp_merkle in (pdir / fn).read_text(encoding="utf-8"), f"{fn} missing Merkle {exp_merkle}")
