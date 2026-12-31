"""Independent Hostile Reviewer B Court — C3 Order 8 / R16 & Plan R6 (AV-01 .. AV-10).

Zero `assert` statements (`0` `ast.Assert` nodes) so `PYTHONHASHSEED=89 python3 -B -O`
executes 100% of runtime, cryptographic, AST, call-graph, sparse-domain, and boundary
checks without bytecode optimization stripping.

Covers:
  - 6 GREEN_VERIFIED architectural, Anti-Duplication Rules 1-4, live cross-module
    call-graph traversal (Chains 1-6), V551J-D -> V552J -> V553 propagation,
    18,000-cell (> 16,384) sparse S04 -> FF01 zero-I03-rerun, actor-free CEI T41/T68,
    and 75-task Plan DAG positive/control invariants.
  - 10 atomic defect-exposing hostile countermodels across RVB-R16-01 .. RVB-R16-10
    (AV-01 .. AV-10), each failing on unmodified R16 / Plan R6 (BEFORE_REPAIR) for
    its exact documented defect and passing on repaired R17 / Plan R7 (AFTER_REPAIR).
"""
from __future__ import annotations

import ast
import copy
from dataclasses import replace
from functools import wraps
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
from typing import Any, Callable
import zipfile

from B126_SEMANTIC_CONTINUATION import execute_evidence_led_concept_revision
from C174_MATERIAL_SITUATED_RECIPIENT import Demand
import C189_MATERIAL_CONDITIONED_WORLD_PREVIEW as c189_mod
from C189_MATERIAL_CONDITIONED_WORLD_PREVIEW import (
    Binding as C189Binding,
    Template as C189Template,
    _signals as c189_signals,
    compile_bounded_c189_correspondence_offers,
)
from PYAT_OPERATOR_COLD_FF01_WELD import build_synthetic_binary_estate_and_workload
from PYAT_PRODUCTION_OPERATOR import (
    HistoricalFunctionDemandSpec,
    evaluate_historical_function_disposition,
)
import UNIVERSAL_CONCEPT_FORMATION as ucf_mod
from UNIVERSAL_CONCEPT_FORMATION import (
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
from mastra.inquiry import disposition_cei_238_inventory
from mastra.recipient import execute_cei_reader_pipeline
from rawlsing_next._pre553_country_preparation import _OWNERS, _abi
import rawlsing_next.field_forge_generic_empirical_ingress as ff01_gen_mod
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
    read_v552j_at_v553_first_consumer,
)
import rawlsing_next.pre553_discovery_adaptive as da_mod
from rawlsing_next.pre553_discovery_adaptive import (
    AdaptiveDiscoveryError,
    RecursiveMinorityTreeReceipt,
    recover_v547_v548_recursive_minority_branches,
)
from rawlsing_next.pre553_distinct_cold_s04_batch import SOURCEFREE_ONLY_ASSERTION
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from rawlsing_next.pre553_empirical_objects import (
    EmpiricalQuerySpec,
    ExactRef,
    exact_ref,
    semantic_hash,
)
import rawlsing_next.pre553_empirical_query as eq_mod
import rawlsing_next.pre553_learned_empirical_adjudication as m1_mod
from rawlsing_next.pre553_learned_empirical_adjudication import (
    LearnedFamilyCandidateSpec,
    M1AdjudicationError,
    M1BlockedError,
)
from rawlsing_next.pre553_learned_product_lifecycle import (
    LearnedProductLifecycleExecutor,
)
import rawlsing_next.pre553_learned_product_release as m2_mod
from rawlsing_next.pre553_learned_product_release import (
    M2Repository,
    adjudicate_and_release_selected_learned_families,
)
import rawlsing_next.pre553_learned_world_composition as lwc_mod
from rawlsing_next.pre553_learned_world_composition import (
    B5AsOfLifecycleResolutionReceipt,
    LearnedWorldCompositionBlocked,
    LearnedWorldCompositionError,
    compose_learned_world,
    resolve_b5_as_of_and_evaluate_i4_reader,
)
from rawlsing_next.pre553_recursive_handoff import (
    E0BMemoizedBranchMaskTable,
    RecursiveHandoffError,
    bind_e0b_recursive_branch_masks,
)
import rawlsing_next.pre553_s04_dhikr_comparative as dhikr_mod
from rawlsing_next.pre553_s04_dhikr_comparative import (
    DHIKRExplorationError,
    V549_V550_CLOUD_CONTRACT,
    derive_v549_v550_signatures_and_clouds,
)
from rawlsing_next.pre553_s04_dynamic_research import (
    S04DynamicQuestion,
    S04DynamicResearchError,
    S04DynamicResearchSession,
)
from rawlsing_next.pre553_s04_ff01_consumer import (
    S04FF01SeamError,
    receive_s04_generalized_ff01,
    receive_v551j_at_ff01,
)
from rawlsing_next.pre553_s04_field_forge_v3_bridge import (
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
from test_C124_FORWARD_RECIPIENT import material as c124_material
from test_D55_ACTUAL_STUDY_TRANSFER import sources as d55_sources


EXPECTED_ABI_1527_CONVERGED = "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432"
EXPECTED_R13_WELD_SHA256 = "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b"
EXPECTED_R13_WELD_BYTES = 93878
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
    "edition",
    "latinobarometro",
    "wvs",
    "pew",
)


def _check(ok: Any, msg: str = "Reviewer B Order 8 check failed") -> None:
    if not ok:
        raise AssertionError(msg)


def _check_raises(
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
                f"{label}: expected {match!r} in {type(exc).__name__}({exc})"
            ) from exc
        return exc
    except BaseException as exc:
        raise AssertionError(
            f"{label}: expected {exc_types}, got {type(exc).__name__}: {exc}"
        ) from exc
    raise AssertionError(f"{label}: did not raise {exc_types}; returned {res!r}")


def _cand_root() -> Path:
    env_r = os.environ.get("C3_CANDIDATE_ROOT", "").strip()
    if env_r:
        return Path(env_r).resolve()
    return Path(__file__).resolve().parent


def _plan_dir(tmp_path: Path | None = None) -> Path:
    env_p = os.environ.get("C3_PLAN_BUNDLE_DIR", "").strip()
    if env_p and Path(env_p).is_dir():
        return Path(env_p).resolve()
    cand = _cand_root()
    candidates = [
        cand.parent.parent / "plan_r7_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R7",
        cand.parent / "plan_r7_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R7",
        cand.parent.parent / "plan_r6_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R6",
        cand.parent / "plan_r6_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R6",
        Path("/working_dir/c_1b04b5f5ff2e4924/staging/plan_r7_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R7"),
        Path("/working_dir/c_1b04b5f5ff2e4924/staging/plan_r6_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R6"),
        Path("/working_dir/c_dfa7dcc2e0f37213/artifacts/file_generation/ttl=63d/intermediate/_plan_r6_stage/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R6"),
    ]
    for p in candidates:
        if (p / "plan.json").is_file():
            return p.resolve()
    if tmp_path is not None:
        for z_cand in (
            cand.parent / "C3_R11_IMPLEMENTATION_PLAN_6afc7417_R7.zip",
            cand.parent.parent / "C3_R11_IMPLEMENTATION_PLAN_6afc7417_R7.zip",
            cand.parent / "C3_R11_IMPLEMENTATION_PLAN_6afc7417_R6.zip",
            cand.parent.parent / "C3_R11_IMPLEMENTATION_PLAN_6afc7417_R6.zip",
        ):
            if z_cand.is_file():
                out_d = tmp_path / "extracted_plan_bundle"
                with zipfile.ZipFile(z_cand, "r") as zf:
                    zf.extractall(out_d)
                sub = next(out_d.glob("C3_R11_IMPLEMENTATION_PLAN_6afc7417_R*"), None)
                if sub is not None and (sub / "plan.json").is_file():
                    return sub.resolve()
    raise AssertionError("Could not locate C3_R11_IMPLEMENTATION_PLAN_6afc7417_R6/R7 directory")


def _mk_ref(kind: str, tag: str) -> ExactRef:
    h = semantic_hash({"kind": kind, "tag": tag})
    return ExactRef(kind, f"urn:rvb-o8:{kind.lower()}:{tag}:{h[:16]}", h)


def _build_small_s04_workspace(tag: str = "RVB_O8_WS") -> tuple[S04GeneralJointWorkspace, Any, Any, dict[str, Any]]:
    rows = [
        {"id": "R0", "responses": {"X": 0, "Y": 1}},
        {"id": "R1", "responses": {"X": 1, "Y": 1}},
        {"id": "R2", "responses": {"X": 1, "Y": 0}},
        {"id": "R3", "responses": {"X": 0, "Y": 0}},
    ]
    src = native_q._build_source(tag, rows, question_namespace=f"NS_{tag}")
    src["target_domains"] = {"X": ("0", "1"), "Y": ("0", "1")}
    qa = native_q._query_authority(f"{tag}_QA")
    pred = native_q._branch_predicate(src, qa, tag="all")
    q = native_q._query(src, qa, pred, ("X", "Y"), tag=f"{tag.lower()}-q")
    ex = native_q._run(src, qa, pred, q)
    kn = receive_s04_i03_research(query=q, execution=ex)
    ws = S04GeneralJointWorkspace(knowledge=kn, expected_knowledge_ref=kn.ref)
    return ws, q, ex, src


def _make_sparse_query(dense_q: EmpiricalQuerySpec) -> EmpiricalQuerySpec:
    topo = {
        **dict(dense_q.target_arity_and_topology),
        "sparse_observed_support": True,
    }
    sem = {
        **dict(dense_q.semantic_fields),
        "target_arity_and_topology": topo,
    }
    return EmpiricalQuerySpec(
        typed_state=dense_q.typed_state,
        authority_snapshot_refs=dense_q.authority_snapshot_refs,
        dependency_refs=dense_q.dependency_refs,
        producer_replay_locator_or_reference_root=_mk_ref("SparseQReplay", dense_q.content_hash[:16]),
        **sem,
    )


# ===========================================================================
# GROUP A: 6 GREEN_VERIFIED ARCHITECTURAL, CALL-GRAPH, SPARSE & PLAN CONTROLS
# ===========================================================================


def test_rvb_r16_green_01_anti_duplication_ast_abi_weld_and_universal_purity(tmp_path: Path):
    """AV-01 Rules 1-4: Verify 14 _abi() locks, 0-byte weld diff, 0 ast.Assert, U-series purity, and T03 demands."""
    cand = _cand_root()
    pdir = _plan_dir(tmp_path)
    plan_doc = json.loads((pdir / "plan.json").read_text(encoding="utf-8"))

    _check(len(_OWNERS) == 12, f"expected 12 _OWNERS, got {len(_OWNERS)}")
    _check(_abi() == EXPECTED_ABI_1527_CONVERGED, f"_abi() drifted: {_abi()}")

    smm = cand / "rawlsing_next/pre553_source_mapping_metadata.py"
    _check(hashlib.sha256(smm.read_bytes()).hexdigest() == EXPECTED_SMM_SHA256, "SMM SHA-256 drifted")

    gd_bytes = (cand / "tools/golddust.py").read_bytes()
    gd_blob = hashlib.sha1(f"blob {len(gd_bytes)}\0".encode("utf-8") + gd_bytes).hexdigest()
    _check(gd_blob == EXPECTED_GOLDDUST_BLOB_SHA1, f"tools/golddust.py blob drifted: {gd_blob}")

    weld_path = cand / "PYAT_OPERATOR_COLD_FF01_WELD.py"
    weld_bytes = weld_path.read_bytes()
    _check(len(weld_bytes) == EXPECTED_R13_WELD_BYTES, f"weld size drifted: {len(weld_bytes)}")
    _check(
        hashlib.sha256(weld_bytes).hexdigest() == EXPECTED_R13_WELD_SHA256,
        "Rule 4 violation: PYAT_OPERATOR_COLD_FF01_WELD.py mutated",
    )

    self_tree = ast.parse(Path(__file__).read_bytes(), filename=Path(__file__).name)
    _check(
        not any(isinstance(n, ast.Assert) for n in ast.walk(self_tree)),
        "Reviewer B court itself contains ast.Assert",
    )
    author_court = cand / "test_ORDER8_R16_PHASE3_LEARNED_FF01_INQUIRY_AND_CEI_T28_T35_T41_T68.py"
    author_tree = ast.parse(author_court.read_bytes(), filename=author_court.name)
    _check(
        not any(isinstance(n, ast.Assert) for n in ast.walk(author_tree)),
        "Author Order 8 court contains ast.Assert",
    )
    for rel in ORDER8_RECONFIGURED_MODULES_21:
        mod_path = cand / rel
        _check(mod_path.is_file() and not mod_path.is_symlink(), f"missing or symlinked owner {rel}")
        tree = ast.parse(mod_path.read_bytes(), filename=rel)
        _check(
            not any(isinstance(n, ast.Assert) for n in ast.walk(tree)),
            f"Rule 3 violation: ast.Assert found in {rel}",
        )

    for u_rel in (
        "UNIVERSAL_ALIGNMENT.py",
        "UNIVERSAL_TRAJECTORY_STRUCTURE.py",
        "UNIVERSAL_CONCEPT_FORMATION.py",
    ):
        u_txt = (cand / u_rel).read_text(encoding="utf-8").lower()
        for tok in FORBIDDEN_SURVEY_TOKENS:
            _check(tok not in u_txt, f"forbidden survey token {tok!r} leaked into {u_rel}")

    demands = (
        HistoricalFunctionDemandSpec(
            demand_id="RVB-O8-T28",
            old_executable_or_symbol="legacy_v548_minority_tree",
            historical_pin_sha256="53517c4acecf6246",
            modern_owner_module="rawlsing_next.pre553_discovery_adaptive",
            modern_owner_callable="recover_v547_v548_recursive_minority_branches",
            disposition="REUSE_EXISTING_OWNER",
            matched_positive_example={"e0b_subset_masks": True},
            discriminating_counterexample={"budget_stop_negative": "REFUSED"},
        ),
        HistoricalFunctionDemandSpec(
            demand_id="RVB-O8-T32",
            old_executable_or_symbol="legacy_v552j_diamond_join",
            historical_pin_sha256="4270be0c21b0c46b",
            modern_owner_module="rawlsing_next.pre553_s04_field_forge_v3_bridge",
            modern_owner_callable="join_v552j_independent_legs",
            disposition="REUSE_EXISTING_OWNER",
            matched_positive_example={"lmx022_pressure_conserved": True},
            discriminating_counterexample={"review_only_joint_leg": "REFUSED"},
        ),
    )
    t03_out = evaluate_historical_function_disposition(
        demands=demands,
        plan_coverage_rows=plan_doc["coverage"],
        candidate_root=cand,
    )
    _check(t03_out["preserved_nonadoptions_count"] == 26, "26 nonadoptions must remain conserved")


def test_rvb_r16_green_02_live_call_graph_traversal_s04_t28_t29_t30_t31_t32(monkeypatch):
    """AV-01 Chains 1-3 + T31/T32: Live call-graph proof and V551J-D link-swap -> V552J -> V553 propagation."""
    counts: dict[str, int] = {"e0b": 0, "adapt": 0, "dhikr": 0}

    orig_e0b = da_mod.bind_e0b_recursive_branch_masks
    @wraps(orig_e0b)
    def _wrap_e0b(*a, **kw):
        counts["e0b"] += 1
        return orig_e0b(*a, **kw)
    monkeypatch.setattr(da_mod, "bind_e0b_recursive_branch_masks", _wrap_e0b)

    orig_adapt = da_mod.execute_adaptive_exploration
    @wraps(orig_adapt)
    def _wrap_adapt(*a, **kw):
        counts["adapt"] += 1
        return orig_adapt(*a, **kw)
    monkeypatch.setattr(da_mod, "execute_adaptive_exploration", _wrap_adapt)

    orig_dhikr = dhikr_mod.derive_v549_v550_signatures_and_clouds
    @wraps(orig_dhikr)
    def _wrap_dhikr(*a, **kw):
        counts["dhikr"] += 1
        return orig_dhikr(*a, **kw)
    monkeypatch.setattr(dhikr_mod, "derive_v549_v550_signatures_and_clouds", _wrap_dhikr)

    # Chain 1: T28 -> execute_adaptive_exploration & bind_e0b_recursive_branch_masks
    d_auth, reg_t28, _, _ = ad_fx._authority("rvb-o8-t28")
    d_rows = [
        *[{"respondent_id": f"da_{i}", "g": "A", "out": "0"} for i in range(6)],
        *[{"respondent_id": f"db_{i}", "g": "B", "out": "0"} for i in range(5)],
        *[{"respondent_id": f"dc_{i}", "g": "C", "out": "1"} for i in range(4)],
    ]
    h_rows = [
        *[{"respondent_id": f"ha_{i}", "g": "A", "out": "0"} for i in range(3)],
        *[{"respondent_id": f"hb_{i}", "g": "B", "out": "0"} for i in range(3)],
        *[{"respondent_id": f"hc_{i}", "g": "C", "out": "1"} for i in range(3)],
    ]
    rec_t28 = recover_v547_v548_recursive_minority_branches(
        discovery_rows=d_rows,
        heldout_rows=h_rows,
        target_axis="out",
        candidate_split_axes=("g",),
        cohort_epoch="EP_RVB_T28",
        discovery_authority=d_auth,
        authority_registry=reg_t28,
        determinant_state_ref=_mk_ref("Det", "rvb-t28"),
        min_branch_support_n=3,
        max_depth=1,
        exploration_budget=16,
    )
    _check(
        counts["adapt"] == 1 and counts["e0b"] == 1,
        f"recover_v547_v548_recursive_minority_branches missed canonical owners: {counts}",
    )
    _check(rec_t28.e0b_mask_table.mask_set("ROOT/g=C").issubset(rec_t28.e0b_mask_table.mask_set("ROOT")), "E0B subset failed")

    # Chain 2: T29 batch -> derive_v549_v550_signatures_and_clouds
    ws, _, _, _ = _build_small_s04_workspace("RVB_O8_T29")
    rows_29 = [
        {"respondent_id": "r1", "att_a": "yes", "att_b": "pro", "pos1": "worker"},
        {"respondent_id": "r2", "att_a": "no", "att_b": "con", "pos1": "owner"},
    ]
    clouds = run_s04_signature_cloud_batch(
        workspace=ws,
        batch_specs=[{
            "respondent_rows": rows_29,
            "anchor_axis": "att_a",
            "anchor_substantive_value": "yes",
            "co_response_axes": ("att_b",),
            "position_axes": ("pos1",),
            "e0b_branch_node_ids": ("r1",),
            "source_stratum_kind": "COUNTRY_SPECIFIC",
            "requested_evidence_scope": "COUNTRY_SPECIFIC",
            "empirical_parent_ref": _mk_ref("E0Parent", "rvb-t29"),
            "primary_star_cap": 4,
        }],
    )
    _check(counts["dhikr"] >= 1 and len(clouds) == 1, "Chain 2 batch -> dhikr traversal failed")

    # Chain 3: V551 -> V552 + V551J-D link swap -> V552J -> V553 propagation
    src32 = native_q._build_source(
        "RVB_T32",
        [{"id": "R0", "responses": {"A": 0}}, {"id": "R1", "responses": {"A": 1}}],
        question_namespace="NS_RVB_T32",
    )
    qa32 = native_q._query_authority("RVB_T32_QA")
    pr32 = native_q._branch_predicate(src32, qa32, tag="all")
    qu32 = native_q._query(src32, qa32, pr32, ("A",), tag="rvb-t32-u", asked_eligible_raw=True)
    ex32 = native_q._run(src32, qa32, pr32, qu32)
    e0_32 = derive_e0_f1_typed_incidence(
        query=qu32, execution=ex32, declared_substantive_menu=("0", "1"), scope_grain="POOLED_WAVE"
    )
    seals32 = (
        F03DirectionalAtomSeal("0", ("S", "E", "A", "0", "ACT", "EN"), "NEGATIVE_OPPOSED", _mk_ref("F03", "s0")),
        F03DirectionalAtomSeal("1", ("S", "E", "A", "1", "ACT", "EN"), "POSITIVE_ALIGNED", _mk_ref("F03", "s1")),
    )
    scope_b = {
        "source_id": "SRC24",
        "edition_sha256": "c" * 64,
        "partition_id": "CL",
        "authority_epoch": "EP_RVB",
        "risk_set_id": "ELIGIBLE",
    }
    v551_pkt = publish_v551_direct_signed_atoms(
        e0_incidence_receipt=e0_32,
        f03_directional_seals=seals32,
        cell_support_counts={"0": 1, "1": 3},
        excluded_audit_reasons={},
    )
    v552_leg1 = publish_v552_structural_pressure(
        v551_packet=v551_pkt,
        denominator_vector={
            "raw_universe_n": 10,
            "eligible_frame_n": 8,
            "asked_n": 6,
            "answered_complete_case_n": 5,
            "conditioned_stratum_n": 4,
        },
        scope_binding=scope_b,
    )
    ca0 = native_q._auth("rvb-v551j-0", "TARGET_USE_PERMISSION", families=("EmpiricalFact@1.0.0",))
    ca1 = native_q._auth("rvb-v551j-1", "TARGET_USE_PERMISSION", families=("EmpiricalFact@1.0.0",))
    reg_j = AuthorityRegistry((ca0, ca1))
    comps_j = (
        V551JComponentCertification("cx", 0, ca0.authority_ref, 4),
        V551JComponentCertification("cy", 1, ca1.authority_ref, 4),
    )
    risk_j = {
        "raw_universe_n": 10,
        "eligible_frame_n": 8,
        "co_asked_n": 6,
        "co_answered_joint_n": 5,
        "outside_conditioned_n": 4,
    }
    j_run1 = issue_v551j_joint_packet(
        ordered_components=comps_j,
        outside_family_conditioners=("cond_z",),
        five_risk_columns=risk_j,
        e0_parent_ref=_mk_ref("E0", "rvb-j-e0"),
        e2_parent_ref=_mk_ref("E2", "rvb-j-e2"),
        respondent_joint_membership={"r1": ("0", "1"), "r2": ("1", "0"), "r3": ("0", "1"), "r4": ("1", "0")},
        scope_binding=scope_b,
        authority_registry=reg_j,
    )
    j_run2 = issue_v551j_joint_packet(
        ordered_components=comps_j,
        outside_family_conditioners=("cond_z",),
        five_risk_columns=risk_j,
        e0_parent_ref=_mk_ref("E0", "rvb-j-e0"),
        e2_parent_ref=_mk_ref("E2", "rvb-j-e2"),
        respondent_joint_membership={"r1": ("1", "0"), "r2": ("0", "1"), "r3": ("0", "1"), "r4": ("1", "0")},
        scope_binding=scope_b,
        authority_registry=reg_j,
    )
    diff_j = diff_v551j_packets(j_run1, j_run2)
    _check(diff_j["aggregates_equal"] is True and diff_j["respondent_links_equal"] is False, "V551J-D link swap not detected")

    ff01_j1 = receive_v551j_at_ff01(v551j_packet=j_run1, original_root_pin=_mk_ref("Pin", "j1"))
    _check(ff01_j1.semantic_projection()["total_supported_mass"] == 4, "V551J -> FF01 mass mismatch")

    v552j_1 = join_v552j_independent_legs(pressure_leg=v552_leg1, joint_leg=j_run1)
    v552j_2 = join_v552j_independent_legs(pressure_leg=v552_leg1, joint_leg=j_run2)
    v553_1 = read_v552j_at_v553_first_consumer(
        v552j_packet=v552j_1, expected_pressure_leg_ref=v552_leg1.ref, expected_joint_leg_ref=j_run1.ref
    )
    v553_2 = read_v552j_at_v553_first_consumer(
        v552j_packet=v552j_2, expected_pressure_leg_ref=v552_leg1.ref, expected_joint_leg_ref=j_run2.ref
    )
    _check(
        v553_1.material()["conserved_net_signed_pressure"] == "1/2"
        and v553_2.material()["conserved_net_signed_pressure"] == "1/2",
        "LMX-022 net signed pressure (+3 - 1)/4 == 1/2 must be conserved across respondent-link swap",
    )
    _check(
        v553_1.material()["receiving_value_digest"] != v553_2.material()["receiving_value_digest"],
        "V551J-D respondent-link swap failed to propagate through V552J into V553 receiving_value_digest",
    )


def test_rvb_r16_green_03_live_call_graph_traversal_s05_t33_t34_and_restart_parity(monkeypatch):
    """AV-01 Chain 4: Live M1 -> M2 -> B5 -> I4 call-graph proof."""
    calls = {"m1": 0, "m2_rel": 0, "m2_read": 0, "i4": 0}

    orig_m1 = m1_mod.adjudicate_learned_empirical
    @wraps(orig_m1)
    def _w_m1(*a, **kw):
        calls["m1"] += 1
        return orig_m1(*a, **kw)
    monkeypatch.setattr(m1_mod, "adjudicate_learned_empirical", _w_m1)

    orig_rel = m2_mod.constitute_release
    @wraps(orig_rel)
    def _w_rel(*a, **kw):
        calls["m2_rel"] += 1
        return orig_rel(*a, **kw)
    monkeypatch.setattr(m2_mod, "constitute_release", _w_rel)

    orig_read = m2_mod.resolve_release_exact
    @wraps(orig_read)
    def _w_read(*a, **kw):
        calls["m2_read"] += 1
        return orig_read(*a, **kw)
    monkeypatch.setattr(m2_mod, "resolve_release_exact", _w_read)

    orig_i4 = lwc_mod.evaluate_learned_world_consumer
    @wraps(orig_i4)
    def _w_i4(*a, **kw):
        calls["i4"] += 1
        return orig_i4(*a, **kw)
    monkeypatch.setattr(lwc_mod, "evaluate_learned_world_consumer", _w_i4)

    auth_sup = m1_fx._m1_authority("rvb-m1-sup")
    _, _, bundle_sup = m1_fx._bundle(validator_authorities=(auth_sup,))
    bind_sup = m1_fx._binding(auth_sup)
    reg_m1 = m1_mod.M1ValidatorRegistry((
        m1_mod.FamilyValidatorRegistration.from_binding(bind_sup, m1_fx._validator(outcome="RULE_SATISFIED")),
    ))
    spec_ok = LearnedFamilyCandidateSpec(
        family_id=bundle_sup.requested_claim_family_id,
        rule_id=bundle_sup.requested_claim_rule_id,
        intended_use="S05_LEARNED_DESCRIPTIVE_RELEASE",
        evidence_grade="EMPIRICAL_SAMPLE_VERIFIED",
        adjudication_clock_utc="2026-12-29T20:00:00Z",
        independent_adjudicator_ref=_mk_ref("IndependentPanel", "rvb-panel"),
        input_bundle=bundle_sup,
        family_rule_binding=bind_sup,
    )
    m2_rec = adjudicate_and_release_selected_learned_families(
        repository=M2Repository(),
        candidates=(spec_ok,),
        validator_registry=reg_m1,
        expected_scope_token="RVB_SCOPE_T33",
    )
    _check(calls["m1"] == 1 and calls["m2_rel"] == 1 and calls["m2_read"] == 1, f"unexpected M1/M2 counts: {calls}")
    _check(len(m2_rec.released_by_family) == 1, "expected 1 released family")

    case_v1 = ulc_fx._build_case(valid_empty=False)
    disp_b5 = orig_m1(bundle_sup, bind_sup, validator_registry=reg_m1)
    contract_b5 = ulc_fx._contract(
        route="M1_M2_B5",
        binding=bind_sup,
        actions=("REGISTER", "PUBLISH", "SELECT_CURRENT"),
        tag="rvb-b5-cur",
    )
    learned_cur = compose_learned_world(
        contract_b5,
        m2_repository=M2Repository(),
        lifecycle_executor=LearnedProductLifecycleExecutor(),
        m1_disposition=disp_b5,
    )
    dep_1 = _mk_ref("Dep", "rvb-d1")
    rel_v1 = _mk_ref("B5Rel", "rvb-v1")
    b5_res = resolve_b5_as_of_and_evaluate_i4_reader(
        release_history=[{
            "release_ref": rel_v1,
            "issue_epoch": 10,
            "expiry_epoch": 100,
            "supersedes_release_ref": None,
            "promoted_current": True,
            "revoked": False,
            "dependency_refs": (dep_1,),
            "learned_result": learned_cur,
            "composition": case_v1["composition"],
        }],
        query_mode="CURRENT_EXACT",
        active_dependency_refs=frozenset({dep_1}),
        current_clock_epoch=25,
        consumer_query=case_v1["consumer_query"],
        model_rule=case_v1["model_rule"],
        producer_query_ref=case_v1["producer_query"].ref,
        producer_predicate_ref=case_v1["predicate"].ref,
    )
    _check(calls["i4"] == 1 and b5_res.i4_consumer_result.state == "LEARNED_CONSUMER_EXACT_SUPPORTED", "I4 not traversed")


def test_rvb_r16_green_04_sparse_18000_cell_s04_to_generalized_ff01_zero_i03_reruns(monkeypatch):
    """AV-01 Chain 5 + AV-08: 150x120 = 18,000-cell (> 16,384) sparse S04 -> generalized FF01 with 0 I03 reruns."""
    rows_sp = [
        {"id": "RS0", "responses": {"AX0": 0, "AX1": 0}},
        {"id": "RS1", "responses": {"AX0": 149, "AX1": 119}},
        {"id": "RS2", "responses": {"AX0": 149, "AX1": 119}},
        {"id": "RS3", "responses": {"AX0": 42, "AX1": 77}},
    ]
    src_sp = native_q._build_source("RVB_SPARSE_18K", rows_sp, question_namespace="NS_RVB_18K")
    src_sp["target_domains"] = {
        "AX0": tuple(str(i) for i in range(150)),
        "AX1": tuple(str(j) for j in range(120)),
    }
    qa_sp = native_q._query_authority("RVB_18K_QA")
    pred_sp = native_q._branch_predicate(src_sp, qa_sp, tag="all")
    dense_q = native_q._query(src_sp, qa_sp, pred_sp, ("AX0", "AX1"), tag="rvb-18k")
    sparse_q = _make_sparse_query(dense_q)
    ex_sp = native_q._run(src_sp, qa_sp, pred_sp, sparse_q)
    kn_sp = receive_s04_i03_research(query=sparse_q, execution=ex_sp)
    ws_sp = S04GeneralJointWorkspace(knowledge=kn_sp, expected_knowledge_ref=kn_sp.ref)

    ff01_calls = {"gen": 0}
    orig_gen = ff01_gen_mod.receive_generalized_ff01_descriptive_ingress
    @wraps(orig_gen)
    def _w_gen(*a, **kw):
        ff01_calls["gen"] += 1
        return orig_gen(*a, **kw)
    monkeypatch.setattr(ff01_gen_mod, "receive_generalized_ff01_descriptive_ingress", _w_gen)

    def _forbid_i03_rerun(*_a, **_kw):
        raise RuntimeError("Forbidden I03 rerun during sparse S04 -> generalized FF01 reception")
    monkeypatch.setattr(eq_mod, "execute_empirical_query", _forbid_i03_rerun)
    monkeypatch.setattr(native_q, "execute_empirical_query", _forbid_i03_rerun)

    pin_sp = _mk_ref("SparseRootPin", "18k")
    ing_sp = receive_s04_generalized_ff01(
        workspace=ws_sp,
        original_root_pin=pin_sp,
        expected_knowledge_ref=ws_sp._knowledge.ref,
        target_names=("AX0", "AX1"),
        conditioner_indices=(0,),
    )
    fp_sp = consume_generalized_ff01_pressure_footprint(ingress=ing_sp, expected_root_pin=pin_sp)
    _check(ff01_calls["gen"] == 1, "receive_generalized_ff01_descriptive_ingress not traversed")
    _check(fp_sp["total_supported_mass"] == 4, f"expected total mass 4, got {fp_sp['total_supported_mass']}")
    _check(len(fp_sp["cell_pressure_footprint"]) == 3, "expected 3 positive cells out of 18,000")
    _check(
        fp_sp["cell_pressure_footprint"]['["149","119"]'] == "1/2",
        f"expected exact rational 1/2 on ['149','119'], got {fp_sp['cell_pressure_footprint']}",
    )


def test_rvb_r16_green_05_live_call_graph_t41_t68_actor_free_cei_pipeline(tmp_path: Path, monkeypatch):
    """AV-01 Chain 6: Live T41/T68 call-graph traversal, 238-module AST scan, and zero closed-actor imports."""
    calls = {"ucf_induce": 0, "ucf_eval": 0, "c174_read": 0}

    orig_induce = ucf_mod.induce_concepts
    @wraps(orig_induce)
    def _w_induce(*a, **kw):
        calls["ucf_induce"] += 1
        return orig_induce(*a, **kw)
    monkeypatch.setattr(ucf_mod, "induce_concepts", _w_induce)

    orig_eval = ucf_mod.evaluate_concept_lifecycle_transition
    @wraps(orig_eval)
    def _w_eval(*a, **kw):
        calls["ucf_eval"] += 1
        return orig_eval(*a, **kw)
    monkeypatch.setattr(ucf_mod, "evaluate_concept_lifecycle_transition", _w_eval)

    orig_c174 = c189_mod.material_read
    @wraps(orig_c174)
    def _w_c174(*a, **kw):
        calls["c174_read"] += 1
        return orig_c174(*a, **kw)
    monkeypatch.setattr(c189_mod, "material_read", _w_c174)

    first, _, _ = d55_sources(tmp_path)
    study, _, _ = first
    src_u = Source("register", "1", "archive://rvb/u03", "pin", "custodian")
    units = tuple(Entity("unit", f"u{i}") for i in range(4))
    fab0 = EvidenceFabric.empty().admit(
        Bundle("init", src_u, tuple(observe("role", u, "weaver", src_u, "t0") for u in units))
    )
    origin_c = next(c for c in orig_induce(fab0, "unit").concepts if c.intent and c.support == 4)
    fab1 = fab0.admit(
        Bundle(
            "split",
            src_u,
            (
                observe("shop", units[0], "guild", src_u, "t1"),
                observe("shop", units[1], "guild", src_u, "t1"),
                observe("shop", units[2], "putting_out", src_u, "t1"),
                observe("shop", units[3], "putting_out", src_u, "t1"),
            ),
        )
    )
    rev = study.execute_reciprocal_inquiry_cycle(
        origin_concept=origin_c,
        updated_fabric=fab1,
        entity_kind="unit",
        minority_signal={"split_axis": "shop", "split_category": "putting_out", "target_axis": "wage"},
        requested_action="SPLIT",
    )
    _check(calls["ucf_eval"] >= 1 and calls["ucf_induce"] >= 1 and rev["lifecycle_action"] == "SPLIT", "Chain 6 T41 failed")

    h124, ad124, _ = c124_material(resolved=True)
    dem = Demand(h124, "worker", "generated material course", activities=("labor", "care"))
    ad_c = (*ad124, dem)
    reading = orig_c174(dem, admitted=ad_c)
    axes_c = ("course_state", "exhaustive", "historical_uncertainty", "material_challenges", "recipe_challenges", "known")
    rows_c = {}
    for case in reading.cases:
        for course in case.courses:
            if course.activities == dem.activities:
                s = c189_signals(case, course)
                vals = tuple(u_canonical(s[k]) for k in axes_c)
                rows_c[vals] = "member" if (course.state == "FEASIBLE" and course.known) else "excluded"
    pos_json = u_canonical({"id": "p1", "actor": "fictional-worker", "field": "access", "effective_from": 0, "effective_until": None})
    b_c189 = C189Binding(pos_json, axes_c, tuple(rows_c.items()), "qualified binding")
    rules_json = u_canonical([{
        "id": "r1",
        "operation": "WORK",
        "location": "workshop",
        "all_of": [{"kind": "RECORDED_POSITION", "field": "access", "equals": "member"}],
        "effective_from": 0,
        "effective_until": None,
    }])
    t_c189 = C189Template(dem.activities, "fictional-worker", "WORK", "workshop", (b_c189,), rules_json, "qualified template")
    out_c189 = compile_bounded_c189_correspondence_offers(
        dem, (t_c189,), admitted=(*ad_c, b_c189, t_c189), warrant="rvb actor-free offer"
    )
    _check(calls["c174_read"] >= 1 and out_c189["offer_count"] >= 1, "Chain 6 C189 -> C174 traversal failed")
    _check(not any("um_sorok_organism" in m.lower() for m in sys.modules), "closed actor module imported")


def test_rvb_r16_green_06_plan_bundle_75_task_dag_and_34_of_75_closure(tmp_path: Path):
    """AV-10 Positive Control: Verify 75-task DAG acyclicity, closed 34/75 prefix, T68 layer=11, and SHA256SUMS."""
    pdir = _plan_dir(tmp_path)
    plan = json.loads((pdir / "plan.json").read_text(encoding="utf-8"))
    meta = plan["metadata"]
    tasks = plan["tasks"]
    _check(len(tasks) == 75 and len(plan["coverage"]) == 854, "expected 75 tasks and 854 coverage rows")
    by_id = {t["id"]: t for t in tasks}
    _check(len(by_id) == 75, "duplicate task IDs in plan.json")

    expected_34 = [
        "T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08",
        "T13", "T14", "T15", "T16", "T18", "T19", "T20", "T21",
        "T22", "T23", "T24", "T25", "T26", "T27", "T28", "T29",
        "T30", "T31", "T32", "T33", "T34", "T35", "T41", "T42",
        "T43", "T68",
    ]
    r6_pins = meta["r6_order8_r16_pins"]
    _check(
        r6_pins["cumulative_completed_tasks_34_of_75"] == expected_34,
        f"unexpected 34/75 task closure list: {r6_pins['cumulative_completed_tasks_34_of_75']}",
    )
    done_set = set(expected_34)
    for tid in expected_34:
        missing_reqs = set(by_id[tid]["requires"]) - done_set
        _check(not missing_reqs, f"completed task {tid} has uncompleted prerequisites {sorted(missing_reqs)}")

    t68_layer_1based = next(idx + 1 for idx, layer in enumerate(plan["required_layers"]) if "T68" in layer)
    _check(
        t68_layer_1based == 11 and "T35" in by_id["T68"]["requires"] and "T41" in by_id["T68"]["requires"],
        f"T68 layer/requires drifted: layer={t68_layer_1based}, reqs={by_id['T68']['requires']}",
    )

    sums_lines = [ln.strip() for ln in (pdir / "SHA256SUMS").read_text(encoding="utf-8").splitlines() if ln.strip()]
    _check(len(sums_lines) >= 13, "SHA256SUMS incomplete")
    for ln in sums_lines:
        expected_sha, fname = ln.split()
        actual_sha = hashlib.sha256((pdir / fname.lstrip("*")).read_bytes()).hexdigest()
        _check(actual_sha == expected_sha, f"Plan SHA256SUMS mismatch on {fname}")


# ===========================================================================
# GROUP B: 10 DEFECT-EXPOSING HOSTILE COUNTERMODELS (RVB-R16-01 .. RVB-R16-10)
# ===========================================================================


def test_rvb_r16_01_t28_e0b_mask_table_immutability_receipt_hash_and_ghost_override_refusal():
    """RVB-R16-01 (AV-02/T28):
    1. E0BMemoizedBranchMaskTable must freeze masks_by_node_id & parent_by_node_id against post-init mutation
       and verify content_hash + subset invariants in __post_init__.
    2. RecursiveMinorityTreeReceipt must reject tampered payload_json / content_hash in __post_init__.
    3. recover_v547_v548_recursive_minority_branches must refuse unknown/unvisited keys in parent_mask_override.
    """
    tbl = bind_e0b_recursive_branch_masks(
        root_universe_ids=("r1", "r2", "r3"),
        branch_specs=[{"node_id": "ROOT/g=A", "parent_node_id": "ROOT", "respondent_ids": ("r1", "r2")}],
        cohort_epoch="EP_RVB_01",
    )

    def _mutate_masks():
        tbl.masks_by_node_id["ROOT"] = ("TAMPERED_POST_INIT",)  # type: ignore[index]

    _check_raises(
        TypeError,
        _mutate_masks,
        label="RVB-R16-01a E0BMemoizedBranchMaskTable.masks_by_node_id mutable post-init",
    )

    _check_raises(
        RecursiveHandoffError,
        lambda: E0BMemoizedBranchMaskTable(
            cohort_epoch="EP_RVB_01",
            root_universe_ids=("r1", "r2"),
            masks_by_node_id={"ROOT": ("r1", "r2")},
            parent_by_node_id={"ROOT": None},
            content_hash="0" * 64,
        ),
        label="RVB-R16-01b E0BMemoizedBranchMaskTable accepted forged content_hash",
    )

    d_auth, reg_t28, _, _ = ad_fx._authority("rvb-01-t28")
    d_rows = [
        *[{"respondent_id": f"da_{i}", "g": "A", "out": "0"} for i in range(5)],
        *[{"respondent_id": f"db_{i}", "g": "B", "out": "1"} for i in range(4)],
    ]
    h_rows = [
        *[{"respondent_id": f"ha_{i}", "g": "A", "out": "0"} for i in range(3)],
        *[{"respondent_id": f"hb_{i}", "g": "B", "out": "1"} for i in range(3)],
    ]
    rec = recover_v547_v548_recursive_minority_branches(
        discovery_rows=d_rows,
        heldout_rows=h_rows,
        target_axis="out",
        candidate_split_axes=("g",),
        cohort_epoch="EP_RVB_01",
        discovery_authority=d_auth,
        authority_registry=reg_t28,
        determinant_state_ref=_mk_ref("Det", "rvb-01"),
        min_branch_support_n=3,
        max_depth=1,
        exploration_budget=16,
    )
    _check_raises(
        AdaptiveDiscoveryError,
        lambda: RecursiveMinorityTreeReceipt(
            payload_json=rec.payload_json,
            content_hash="f" * 64,
            adaptive_result=rec.adaptive_result,
            e0b_mask_table=rec.e0b_mask_table,
            nodes=rec.nodes,
        ),
        label="RVB-R16-01c RecursiveMinorityTreeReceipt accepted tampered content_hash",
    )

    _check_raises(
        AdaptiveDiscoveryError,
        lambda: recover_v547_v548_recursive_minority_branches(
            discovery_rows=d_rows,
            heldout_rows=h_rows,
            target_axis="out",
            candidate_split_axes=("g",),
            cohort_epoch="EP_RVB_01",
            discovery_authority=d_auth,
            authority_registry=reg_t28,
            determinant_state_ref=_mk_ref("Det", "rvb-01-ghost"),
            min_branch_support_n=3,
            max_depth=1,
            exploration_budget=16,
            parent_mask_override={"ROOT/g=NONEXISTENT_GHOST_BRANCH": ("da_0",)},
        ),
        label="RVB-R16-01d parent_mask_override silently ignored unknown branch key",
    )


def test_rvb_r16_02_t29_mapping_derived_cloud_parent_bypass_overlapping_axes_and_dynamic_session_seam(tmp_path: Path):
    """RVB-R16-02 (AV-03/T29 + Rule 4 pre553_s04_dynamic_research.py):
    1. Passing cloud_receipt.ref.as_dict() (Mapping form of ExactRef) as empirical_parent_ref must NOT bypass
       DERIVED_CLOUD_CANNOT_BE_EMPIRICAL_PARENT (G3A:CROSS:003).
    2. Overlapping or duplicate anchor_axis / co_response_axes / position_axes must fail closed.
    3. S04DynamicResearchSession.derive_signatures_and_clouds must resolve an open session question via self.ask(...)
       instead of crashing on missing _workspace_for_basis, and closed sessions must refuse recover_minority_branches.
    """
    ws, _, _, _ = _build_small_s04_workspace("RVB_02_T29")
    rows = [
        {"respondent_id": "r1", "att_a": "yes", "att_b": "pro", "pos1": "worker"},
        {"respondent_id": "r2", "att_a": "no", "att_b": "con", "pos1": "owner"},
    ]
    c1 = derive_v549_v550_signatures_and_clouds(
        workspace=ws,
        respondent_rows=rows,
        anchor_axis="att_a",
        anchor_substantive_value="yes",
        co_response_axes=("att_b",),
        position_axes=("pos1",),
        e0b_branch_node_ids=("r1",),
        source_stratum_kind="COUNTRY_SPECIFIC",
        requested_evidence_scope="COUNTRY_SPECIFIC",
        empirical_parent_ref=_mk_ref("E0EmpiricalParent", "rvb-02"),
    )
    _check(c1.ref.kind == V549_V550_CLOUD_CONTRACT, "unexpected cloud contract kind")

    # 1. Mapping-form ExactRef of a derived V549/V550 cloud smuggled as empirical_parent_ref!
    _check_raises(
        DHIKRExplorationError,
        lambda: derive_v549_v550_signatures_and_clouds(
            workspace=ws,
            respondent_rows=rows,
            anchor_axis="att_a",
            anchor_substantive_value="yes",
            co_response_axes=("att_b",),
            position_axes=("pos1",),
            e0b_branch_node_ids=("r1",),
            source_stratum_kind="COUNTRY_SPECIFIC",
            requested_evidence_scope="COUNTRY_SPECIFIC",
            empirical_parent_ref=c1.ref.as_dict(),  # type: ignore[arg-type]
        ),
        match="DERIVED_CLOUD_CANNOT_BE_EMPIRICAL_PARENT",
        label="RVB-R16-02a Mapping-form derived cloud ExactRef bypassed DERIVED_CLOUD_CANNOT_BE_EMPIRICAL_PARENT",
    )

    # 2. Overlapping anchor_axis in co_response_axes, and overlapping co_response_axes & position_axes
    _check_raises(
        DHIKRExplorationError,
        lambda: derive_v549_v550_signatures_and_clouds(
            workspace=ws,
            respondent_rows=rows,
            anchor_axis="att_a",
            anchor_substantive_value="yes",
            co_response_axes=("att_a", "att_b"),
            position_axes=("pos1",),
            e0b_branch_node_ids=("r1",),
            source_stratum_kind="COUNTRY_SPECIFIC",
            requested_evidence_scope="COUNTRY_SPECIFIC",
            empirical_parent_ref=_mk_ref("E0EmpiricalParent", "rvb-02-ov1"),
        ),
        label="RVB-R16-02b anchor_axis overlapping co_response_axes accepted",
    )
    _check_raises(
        DHIKRExplorationError,
        lambda: derive_v549_v550_signatures_and_clouds(
            workspace=ws,
            respondent_rows=rows,
            anchor_axis="att_a",
            anchor_substantive_value="yes",
            co_response_axes=("att_b",),
            position_axes=("att_b", "pos1"),
            e0b_branch_node_ids=("r1",),
            source_stratum_kind="COUNTRY_SPECIFIC",
            requested_evidence_scope="COUNTRY_SPECIFIC",
            empirical_parent_ref=_mk_ref("E0EmpiricalParent", "rvb-02-ov2"),
        ),
        label="RVB-R16-02c co_response_axes overlapping position_axes accepted",
    )

    # 3. Live S04DynamicResearchSession.derive_signatures_and_clouds & unopened-session custody refusal
    fx = build_synthetic_binary_estate_and_workload(
        tag="RVB02DYN",
        rows=[{"A": 1, "B": 0, "C": 1}, {"A": 0, "B": 1, "C": 0}],
        variables=("A", "B", "C"),
        estate_root=tmp_path / "rvb02_dyn_estate",
        joint_targets=("A", "B", "C"),
        conditional_target="C",
        conditional_filters={"A": 1},
    )
    adm = fx["make_admission"]()
    jq = fx["joint_query"]
    dyn_q = S04DynamicQuestion(query_ref=jq.ref, predicate_ref=exact_ref(jq.condition_predicate_ref))
    unopened_sess = S04DynamicResearchSession(
        executor=adm._executor,
        sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION,
    )
    _check_raises(
        S04DynamicResearchError,
        lambda: unopened_sess.recover_minority_branches(
            discovery_rows=[],
            heldout_rows=[],
            target_axis="out",
            candidate_split_axes=("g",),
            cohort_epoch="EP",
            discovery_authority=None,
            authority_registry=None,
            determinant_state_ref=_mk_ref("Det", "closed"),
        ),
        label="RVB-R16-02d closed S04DynamicResearchSession did not refuse recover_minority_branches",
    )
    with unopened_sess as open_sess:
        dyn_cloud = open_sess.derive_signatures_and_clouds(
            basis_query_ref=dyn_q,
            respondent_rows=rows,
            anchor_axis="att_a",
            anchor_substantive_value="yes",
            co_response_axes=("att_b",),
            position_axes=("pos1",),
            e0b_branch_node_ids=("r1",),
            source_stratum_kind="COUNTRY_SPECIFIC",
            requested_evidence_scope="COUNTRY_SPECIFIC",
            empirical_parent_ref=_mk_ref("E0EmpiricalParent", "rvb-02-dyn"),
        )
        _check(dyn_cloud.ref.kind == V549_V550_CLOUD_CONTRACT, "dynamic session failed to derive V549/V550 cloud")


def test_rvb_r16_03_t30_duck_typed_fake_receipts_duplicate_6part_key_not_administered_and_cross_risk_f2_refusal():
    """RVB-R16-03 (AV-04/T30):
    1. publish_v551_direct_signed_atoms and publish_v552_structural_pressure must reject duck-typed fake receipts/packets.
    2. Duplicate 6-part item/response keys across distinct F03DirectionalAtomSeal atoms must fail closed.
    3. Cross-source / cross-risk-set aux_conditional_f2_receipt splicing must fail closed.
    """
    src_a = native_q._build_source(
        "RVB_03_SRC_A",
        [{"id": "R0", "responses": {"A": 0, "B": 1}}, {"id": "R1", "responses": {"A": 1, "B": 0}}],
        question_namespace="NS_RVB_03_A",
    )
    src_a["target_domains"] = {"A": ("0", "1"), "B": ("0", "1")}
    qa_a = native_q._query_authority("RVB_03_QA_A")
    pred_a = native_q._branch_predicate(src_a, qa_a, tag="all")
    q_ua = native_q._query(src_a, qa_a, pred_a, ("A",), tag="rvb-03-ua", asked_eligible_raw=True)
    ex_ua = native_q._run(src_a, qa_a, pred_a, q_ua)
    e0_a = derive_e0_f1_typed_incidence(
        query=q_ua, execution=ex_ua, declared_substantive_menu=("0", "1"), scope_grain="POOLED_WAVE"
    )

    f03_ref = _mk_ref("F03", "rvb-03")
    seals_ok = (
        F03DirectionalAtomSeal("a0", ("S", "E", "A", "0", "ACT", "EN"), "NEGATIVE_OPPOSED", f03_ref),
        F03DirectionalAtomSeal("a1", ("S", "E", "A", "1", "ACT", "EN"), "POSITIVE_ALIGNED", f03_ref),
    )

    # 1. Duck-typed fake E0 receipt & duck-typed fake V551 packet
    class _FakeReceipt:
        def __init__(self, ref_obj: ExactRef, mat_doc: dict[str, Any]):
            self.ref = ref_obj
            self._mat = mat_doc

        def material(self) -> dict[str, Any]:
            return dict(self._mat)

    fake_e0 = _FakeReceipt(e0_a.ref, e0_a.material())
    _check_raises(
        S04OnePassError,
        lambda: publish_v551_direct_signed_atoms(
            e0_incidence_receipt=fake_e0,
            f03_directional_seals=seals_ok,
            cell_support_counts={"a0": 1, "a1": 1},
            excluded_audit_reasons={},
        ),
        label="RVB-R16-03a publish_v551_direct_signed_atoms accepted duck-typed fake E0 receipt",
    )

    real_v551 = publish_v551_direct_signed_atoms(
        e0_incidence_receipt=e0_a,
        f03_directional_seals=seals_ok,
        cell_support_counts={"a0": 1, "a1": 1},
        excluded_audit_reasons={},
    )
    fake_v551 = _FakeReceipt(real_v551.ref, real_v551.material())
    _check_raises(
        ObservedResearchError,
        lambda: publish_v552_structural_pressure(
            v551_packet=fake_v551,
            denominator_vector={
                "raw_universe_n": 6,
                "eligible_frame_n": 5,
                "asked_n": 4,
                "answered_complete_case_n": 3,
                "conditioned_stratum_n": 2,
            },
            scope_binding={
                "source_id": "SRC24",
                "edition_sha256": "a" * 64,
                "partition_id": "CL",
                "authority_epoch": "EP1",
                "risk_set_id": "RS1",
            },
        ),
        label="RVB-R16-03b publish_v552_structural_pressure accepted duck-typed fake V551 packet",
    )

    # 2. Duplicate 6-part key across distinct atom_ids with conflicting polarities
    seals_dup_key = (
        F03DirectionalAtomSeal("a0", ("S", "E", "A", "SAME_RESP", "ACT", "EN"), "NEGATIVE_OPPOSED", f03_ref),
        F03DirectionalAtomSeal("a1", ("S", "E", "A", "SAME_RESP", "ACT", "EN"), "POSITIVE_ALIGNED", f03_ref),
    )
    _check_raises(
        S04OnePassError,
        lambda: publish_v551_direct_signed_atoms(
            e0_incidence_receipt=e0_a,
            f03_directional_seals=seals_dup_key,
            cell_support_counts={"a0": 1, "a1": 1},
            excluded_audit_reasons={},
        ),
        label="RVB-R16-03c duplicate six_part_key with opposite F03 polarities accepted",
    )

    # 3. Cross-source / cross-risk-set aux_conditional_f2_receipt spliced onto e0_a
    src_b = native_q._build_source(
        "RVB_03_SRC_ALIEN",
        [{"id": "Z0", "responses": {"A": 0, "B": 0}}, {"id": "Z1", "responses": {"A": 1, "B": 1}}],
        question_namespace="NS_RVB_03_ALIEN",
    )
    src_b["target_domains"] = {"A": ("0", "1"), "B": ("0", "1")}
    qa_b = native_q._query_authority("RVB_03_QA_B")
    pred_b = native_q._branch_predicate(src_b, qa_b, tag="all")
    q_jb = native_q._query(src_b, qa_b, pred_b, ("A", "B"), tag="rvb-03-jb")
    ex_jb = native_q._run(src_b, qa_b, pred_b, q_jb)
    kn_jb = receive_s04_i03_research(query=q_jb, execution=ex_jb)
    ws_jb = S04GeneralJointWorkspace(knowledge=kn_jb, expected_knowledge_ref=kn_jb.ref)
    f2_alien = derive_bidirectional_f2_conditionals(ws_jb, left_axes=(0,), right_axes=(1,))

    _check_raises(
        S04OnePassError,
        lambda: publish_v551_direct_signed_atoms(
            e0_incidence_receipt=e0_a,
            f03_directional_seals=seals_ok,
            cell_support_counts={"a0": 1, "a1": 1},
            excluded_audit_reasons={},
            demand_conditional_socket=True,
            aux_conditional_f2_receipt=f2_alien,
            consumer_socket_demand_ref=_mk_ref("SockDemand", "rvb-03"),
        ),
        label="RVB-R16-03d alien-source aux_conditional_f2_receipt spliced onto E0 incidence receipt",
    )


def test_rvb_r16_04_t31_v551j_parent_collapse_component_denom_bounds_and_bare_str_notes_refusal():
    """RVB-R16-04 (AV-05/T31):
    1. issue_v551j_joint_packet must refuse collapsed e0_parent_ref == e2_parent_ref and derived-cloud / sidecar parent refs.
    2. Component denominators must satisfy outside_conditioned_n <= component_denominator_n <= raw_universe_n.
    3. Bare str review_notes must fail closed instead of splitting character-by-character.
    """
    ca0 = native_q._auth("rvb-04-c0", "TARGET_USE_PERMISSION", families=("EmpiricalFact@1.0.0",))
    ca1 = native_q._auth("rvb-04-c1", "TARGET_USE_PERMISSION", families=("EmpiricalFact@1.0.0",))
    reg = AuthorityRegistry((ca0, ca1))
    comps = (
        V551JComponentCertification("cx", 0, ca0.authority_ref, 4),
        V551JComponentCertification("cy", 1, ca1.authority_ref, 4),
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
        "edition_sha256": "d" * 64,
        "partition_id": "CL",
        "authority_epoch": "EP2",
        "risk_set_id": "ELIG",
    }
    links = {"r1": ("0", "0"), "r2": ("0", "1"), "r3": ("1", "0"), "r4": ("1", "1")}
    same_ref = _mk_ref("E0", "same-parent")

    # 1. Collapsed e0_parent_ref == e2_parent_ref & derived-cloud parent ref
    _check_raises(
        S04I05ReceptionError,
        lambda: issue_v551j_joint_packet(
            ordered_components=comps,
            outside_family_conditioners=("cond_1",),
            five_risk_columns=risk_5,
            e0_parent_ref=same_ref,
            e2_parent_ref=same_ref,
            respondent_joint_membership=links,
            scope_binding=scope_b,
            authority_registry=reg,
        ),
        label="RVB-R16-04a collapsed e0_parent_ref == e2_parent_ref accepted",
    )
    cloud_ref = ExactRef(V549_V550_CLOUD_CONTRACT, f"urn:cloud:{'e'*64}", "e" * 64)
    _check_raises(
        S04I05ReceptionError,
        lambda: issue_v551j_joint_packet(
            ordered_components=comps,
            outside_family_conditioners=("cond_1",),
            five_risk_columns=risk_5,
            e0_parent_ref=cloud_ref,
            e2_parent_ref=_mk_ref("E2", "rvb-04-e2"),
            respondent_joint_membership=links,
            scope_binding=scope_b,
            authority_registry=reg,
        ),
        label="RVB-R16-04b derived V549/V550 cloud ref accepted as V551J e0_parent_ref",
    )

    # 2. Impossible component_denominator_n (< outside_conditioned_n=4 or > raw_universe_n=10)
    comps_too_small = (
        V551JComponentCertification("cx", 0, ca0.authority_ref, 2),
        V551JComponentCertification("cy", 1, ca1.authority_ref, 4),
    )
    _check_raises(
        S04I05ReceptionError,
        lambda: issue_v551j_joint_packet(
            ordered_components=comps_too_small,
            outside_family_conditioners=("cond_1",),
            five_risk_columns=risk_5,
            e0_parent_ref=_mk_ref("E0", "rvb-04-e0"),
            e2_parent_ref=_mk_ref("E2", "rvb-04-e2"),
            respondent_joint_membership=links,
            scope_binding=scope_b,
            authority_registry=reg,
        ),
        label="RVB-R16-04c component_denominator_n=2 < outside_conditioned_n=4 accepted",
    )

    # 3. Bare string review_notes="NOTE" silently split into ['N', 'O', 'T', 'E']
    _check_raises(
        S04I05ReceptionError,
        lambda: issue_v551j_joint_packet(
            ordered_components=comps,
            outside_family_conditioners=("cond_1",),
            five_risk_columns=risk_5,
            e0_parent_ref=_mk_ref("E0", "rvb-04-e0"),
            e2_parent_ref=_mk_ref("E2", "rvb-04-e2"),
            respondent_joint_membership=links,
            scope_binding=scope_b,
            authority_registry=reg,
            review_notes="BARE_STRING_NOT_SEQUENCE",  # type: ignore[arg-type]
        ),
        label="RVB-R16-04d bare str review_notes split character-by-character instead of refusing",
    )


def test_rvb_r16_05_t33_m1_adjudicator_kind_family_tokens_iso_clock_asymmetric_omission_and_m2_receipt_immutability():
    """RVB-R16-05 (AV-06/T33):
    1. LearnedFamilyCandidateSpec must scan family_id AND independent_adjudicator_ref.kind for FORBIDDEN_ADJUDICATOR_TOKENS.
    2. Malformed timestamps ('TZ', '2026-99-99T99:99:99Z') must fail closed under real ISO-8601 UTC parsing.
    3. Half-populated (input_bundle, family_rule_binding) pairs must fail closed instead of silently skipping adjudication.
    4. MultiFamilyM1M2ReleaseReceipt must freeze released_by_family & first_reads_by_family and verify content_hash.
    """
    clean_adj = _mk_ref("IndependentPanel", "panel-rvb-05")

    # 1. Forbidden token smuggled in independent_adjudicator_ref.kind or family_id
    self_issued_kind_ref = ExactRef("SELF_ISSUED_TEST_ONLY_ADJUDICATOR", "urn:panel:clean", "a" * 64)
    _check_raises(
        M1BlockedError,
        lambda: LearnedFamilyCandidateSpec(
            family_id="FAM_CLEAN_05",
            rule_id="RULE_CLEAN_05",
            intended_use="S05_LEARNED_RELEASE",
            evidence_grade="EMPIRICAL_VERIFIED",
            adjudication_clock_utc="2026-12-29T18:00:00Z",
            independent_adjudicator_ref=self_issued_kind_ref,
            input_bundle=None,
            family_rule_binding=None,
            unselected_reason_if_omitted="DEFERRED",
        ),
        label="RVB-R16-05a SELF_ISSUED_TEST_ONLY token in independent_adjudicator_ref.kind bypassed M1BlockedError",
    )
    _check_raises(
        M1BlockedError,
        lambda: LearnedFamilyCandidateSpec(
            family_id="TEST_ONLY_SELF_ISSUED_FAMILY",
            rule_id="RULE_CLEAN_05",
            intended_use="S05_LEARNED_RELEASE",
            evidence_grade="EMPIRICAL_VERIFIED",
            adjudication_clock_utc="2026-12-29T18:00:00Z",
            independent_adjudicator_ref=clean_adj,
            input_bundle=None,
            family_rule_binding=None,
            unselected_reason_if_omitted="DEFERRED",
        ),
        label="RVB-R16-05b TEST_ONLY_SELF_ISSUED token in family_id bypassed M1BlockedError",
    )

    # 2. Invalid ISO-8601 UTC clocks ("TZ", "2026-99-99T99:99:99Z")
    for bad_clk in ("TZ", "2026-99-99T99:99:99Z", "not-a-date-T-not-a-timeZ"):
        _check_raises(
            M1AdjudicationError,
            lambda c=bad_clk: LearnedFamilyCandidateSpec(
                family_id="FAM_CLK_05",
                rule_id="RULE_CLK_05",
                intended_use="S05_LEARNED_RELEASE",
                evidence_grade="EMPIRICAL_VERIFIED",
                adjudication_clock_utc=c,
                independent_adjudicator_ref=clean_adj,
                input_bundle=None,
                family_rule_binding=None,
                unselected_reason_if_omitted="DEFERRED",
            ),
            label=f"RVB-R16-05c malformed adjudication_clock_utc {bad_clk!r} accepted",
        )

    # 3. Asymmetric half-omission (input_bundle supplied while family_rule_binding is None)
    auth_sup = m1_fx._m1_authority("rvb-05-sup")
    _, _, bundle_sup = m1_fx._bundle(validator_authorities=(auth_sup,))
    bind_sup = m1_fx._binding(auth_sup)
    _check_raises(
        M1AdjudicationError,
        lambda: LearnedFamilyCandidateSpec(
            family_id=bundle_sup.requested_claim_family_id,
            rule_id=bundle_sup.requested_claim_rule_id,
            intended_use="S05_LEARNED_RELEASE",
            evidence_grade="EMPIRICAL_VERIFIED",
            adjudication_clock_utc="2026-12-29T18:00:00Z",
            independent_adjudicator_ref=clean_adj,
            input_bundle=bundle_sup,
            family_rule_binding=None,
            unselected_reason_if_omitted="ACCIDENTALLY_DROPPED_BINDING",
        ),
        label="RVB-R16-05d asymmetric half-omitted input_bundle/family_rule_binding accepted",
    )

    # 4. MultiFamilyM1M2ReleaseReceipt post-init mutability
    reg_m1 = m1_mod.M1ValidatorRegistry((
        m1_mod.FamilyValidatorRegistration.from_binding(bind_sup, m1_fx._validator(outcome="RULE_SATISFIED")),
    ))
    spec_ok = LearnedFamilyCandidateSpec(
        family_id=bundle_sup.requested_claim_family_id,
        rule_id=bundle_sup.requested_claim_rule_id,
        intended_use="S05_LEARNED_RELEASE",
        evidence_grade="EMPIRICAL_VERIFIED",
        adjudication_clock_utc="2026-12-29T18:00:00Z",
        independent_adjudicator_ref=clean_adj,
        input_bundle=bundle_sup,
        family_rule_binding=bind_sup,
    )
    rel_rec = adjudicate_and_release_selected_learned_families(
        repository=M2Repository(),
        candidates=(spec_ok,),
        validator_registry=reg_m1,
        expected_scope_token="RVB_05_SCOPE",
    )

    def _mutate_rel():
        rel_rec.released_by_family["ROGUE_FAM"] = clean_adj  # type: ignore[index]

    _check_raises(
        TypeError,
        _mutate_rel,
        label="RVB-R16-05e MultiFamilyM1M2ReleaseReceipt.released_by_family mutable post-init",
    )


def test_rvb_r16_06_t34_b5_refused_i4_consumer_forked_supersession_untyped_deps_and_receipt_integrity():
    """RVB-R16-06 (AV-07/T34):
    1. resolve_b5_as_of_and_evaluate_i4_reader must refuse to wrap a REFUSED I4 consumer result into a positive B5 receipt.
    2. Forked supersession histories (two distinct releases both superseding v1) must fail closed.
    3. Tampered B5AsOfLifecycleResolutionReceipt digests must fail closed.
    """
    case_v1 = ulc_fx._build_case(valid_empty=False)
    auth_b5 = m1_fx._m1_authority("rvb-06-b5")
    _, _, bun_b5 = m1_fx._bundle(validator_authorities=(auth_b5,))
    bind_b5 = m1_fx._binding(auth_b5)
    disp_b5 = m1_mod.adjudicate_learned_empirical(
        bun_b5, bind_b5, validator_registry=m1_fx._registry(bind_b5, m1_fx._validator(outcome="RULE_SATISFIED"))
    )
    contract_b5 = ulc_fx._contract(
        route="M1_M2_B5",
        binding=bind_b5,
        actions=("REGISTER", "PUBLISH", "SELECT_CURRENT"),
        tag="rvb-06-cur",
    )
    learned_cur = compose_learned_world(
        contract_b5,
        m2_repository=M2Repository(),
        lifecycle_executor=LearnedProductLifecycleExecutor(),
        m1_disposition=disp_b5,
    )
    dep_1 = _mk_ref("Dep", "rvb-06-d1")
    rel_v1 = _mk_ref("B5Rel", "rvb-06-v1")
    rel_v2a = _mk_ref("B5Rel", "rvb-06-v2a")
    rel_v2b = _mk_ref("B5Rel", "rvb-06-v2b")

    entry_v1 = {
        "release_ref": rel_v1,
        "issue_epoch": 10,
        "expiry_epoch": 200,
        "supersedes_release_ref": None,
        "promoted_current": True,
        "revoked": False,
        "dependency_refs": (dep_1,),
        "learned_result": learned_cur,
        "composition": case_v1["composition"],
    }

    # 1. Mismatched producer_query_ref causes evaluate_learned_world_consumer to return state='REFUSED';
    #    resolve_b5_as_of_and_evaluate_i4_reader must fail closed instead of issuing a positive receipt!
    _check_raises(
        LearnedWorldCompositionBlocked,
        lambda: resolve_b5_as_of_and_evaluate_i4_reader(
            release_history=[entry_v1],
            query_mode="CURRENT_EXACT",
            active_dependency_refs=frozenset({dep_1}),
            current_clock_epoch=30,
            consumer_query=case_v1["consumer_query"],
            model_rule=case_v1["model_rule"],
            producer_query_ref=_mk_ref("WrongProducerQuery", "mismatch"),
            producer_predicate_ref=case_v1["predicate"].ref,
        ),
        label="RVB-R16-06a B5 resolver wrapped REFUSED I4 consumer result into a positive B5 receipt",
    )

    # 2. Forked supersession DAG: both v2a and v2b claim supersedes_release_ref=rel_v1!
    forked_history = [
        entry_v1,
        {
            **entry_v1,
            "release_ref": rel_v2a,
            "issue_epoch": 20,
            "supersedes_release_ref": rel_v1,
            "promoted_current": False,
        },
        {
            **entry_v1,
            "release_ref": rel_v2b,
            "issue_epoch": 25,
            "supersedes_release_ref": rel_v1,
            "promoted_current": True,
        },
    ]
    _check_raises(
        LearnedWorldCompositionError,
        lambda: resolve_b5_as_of_and_evaluate_i4_reader(
            release_history=forked_history,
            query_mode="CURRENT_EXACT",
            active_dependency_refs=frozenset({dep_1}),
            current_clock_epoch=30,
            consumer_query=case_v1["consumer_query"],
            model_rule=case_v1["model_rule"],
            producer_query_ref=case_v1["producer_query"].ref,
            producer_predicate_ref=case_v1["predicate"].ref,
        ),
        label="RVB-R16-06b forked supersession DAG (two releases superseding rel_v1) accepted",
    )

    # 3. Tampered B5AsOfLifecycleResolutionReceipt content_hash
    good_res = resolve_b5_as_of_and_evaluate_i4_reader(
        release_history=[entry_v1],
        query_mode="CURRENT_EXACT",
        active_dependency_refs=frozenset({dep_1}),
        current_clock_epoch=30,
        consumer_query=case_v1["consumer_query"],
        model_rule=case_v1["model_rule"],
        producer_query_ref=case_v1["producer_query"].ref,
        producer_predicate_ref=case_v1["predicate"].ref,
    )
    _check_raises(
        LearnedWorldCompositionError,
        lambda: B5AsOfLifecycleResolutionReceipt(
            payload_json=good_res.payload_json,
            content_hash="0" * 64,
            selected_release_ref=good_res.selected_release_ref,
            i4_consumer_result=good_res.i4_consumer_result,
            i01k_audit=good_res.i01k_audit,
        ),
        label="RVB-R16-06c B5AsOfLifecycleResolutionReceipt accepted tampered content_hash",
    )


def test_rvb_r16_07_t35_forged_t21_frontier_hash_overlapping_padded_ff01_slices_and_fake_reverse_f2_refusal():
    """RVB-R16-07 (AV-08/T35):
    1. receive_approved_discovery_at_generalized_ff01 must recompute and verify reconciled_frontier['content_hash']
       so forged 'supported' candidates cannot enter FF01.
    2. receive_generalized_ff01_descriptive_ingress must refuse overlapping keys across supported_cells,
       observed_empty_cells, explicit_null_slices, and abstained_slices as well as padded slice strings.
    3. receive_s04_generalized_ff01 must reject duck-typed fake reverse_f2_receipt objects.
    """
    rows_d = [
        {"id": "R0a", "responses": {"G": 0, "Y": 1}},
        {"id": "R0b", "responses": {"G": 0, "Y": 1}},
        {"id": "R1a", "responses": {"G": 1, "Y": 0}},
        {"id": "R1b", "responses": {"G": 1, "Y": 0}},
    ]
    src_d = native_q._build_source("RVB_07_DISC", rows_d, question_namespace="NS_RVB_07_D")
    qa_d = native_q._query_authority("RVB_07_QA")
    da_d = disc_ex._d_auth("rvb-07-disc")
    all_pd = native_q._branch_predicate(src_d, qa_d, tag="all")
    yq_d = native_q._query(src_d, qa_d, all_pd, ("Y",), tag="y-tmpl")
    g0_pd = native_q._predicate(src_d, qa_d, native_q._response_leaf(src_d, qa_d, "G", 0), tag="g_0")
    g1_pd = native_q._predicate(src_d, qa_d, native_q._response_leaf(src_d, qa_d, "G", 1), tag="g_1")
    gram_d = disc_ex._grammar(
        operation="I03-OP-rvb-07-disc",
        atoms=[
            disc_ex._atom("ALL", all_pd, "BRANCH"),
            disc_ex._atom("G_0", g0_pd, "RESPONSE"),
            disc_ex._atom("G_1", g1_pd, "RESPONSE"),
        ],
        templates=[disc_ex._qt("Y", yq_d)],
        rules=[
            disc_ex._rule(
                "r_rvb07",
                "PAIR_RESPONSE_COTRAVEL",
                "SINGLE_ATOM",
                atom_ids=("G_0", "G_1"),
                baseline_atom_id="ALL",
                query_template_id="Y",
                validation={"kind": "DISTRIBUTION_DIFFERS_FROM_BASELINE"},
            )
        ],
    )
    dauth_d = disc_ex._discovery_authority(src_d, gram_d, da_d, tag="rvb-07")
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

    # 1. Tamper rec_t21 by injecting a forged candidate into "supported" while keeping old content_hash!
    forged_t21 = {
        **rec_t21,
        "supported": (*rec_t21["supported"], "FORGED_UNAPPROVED_CANDIDATE"),
    }
    _check_raises(
        FF01I05IngressError,
        lambda: receive_approved_discovery_at_generalized_ff01(
            reconciled_frontier=forged_t21,
            selected_candidate_id="FORGED_UNAPPROVED_CANDIDATE",
            original_root_pin=_mk_ref("Pin", "rvb-07"),
        ),
        label="RVB-R16-07a forged candidate in tampered reconciled_frontier admitted into FF01",
    )

    # 2. Overlapping cell/slice across supported_cells, explicit_null_slices, and abstained_slices + padded key
    _check_raises(
        FF01GenericIngressError,
        lambda: receive_generalized_ff01_descriptive_ingress(
            ingress_mode="DIRECT_K_TARGET_JOINT",
            target_names=("A", "B"),
            conditioner_indices=(0,),
            supported_cells={'["0","0"]': 3},
            observed_empty_cells=(),
            explicit_null_slices=('["0","0"]',),
            abstained_slices=('["0","0"]',),
            original_root_pin=_mk_ref("Pin", "rvb-07-ov"),
            source_evidence_ref=_mk_ref("Ev", "rvb-07-ov"),
            producer_permission_ceiling=("FF01_DESCRIPTIVE_SOURCEFREE",),
        ),
        label="RVB-R16-07b overlapping supported_cells / explicit_null_slices / abstained_slices accepted",
    )
    _check_raises(
        FF01GenericIngressError,
        lambda: receive_generalized_ff01_descriptive_ingress(
            ingress_mode="DIRECT_K_TARGET_JOINT",
            target_names=("A", "B"),
            conditioner_indices=(0,),
            supported_cells={"  padded_cell  ": 2},
            observed_empty_cells=(),
            explicit_null_slices=(),
            abstained_slices=(),
            original_root_pin=_mk_ref("Pin", "rvb-07-pad"),
            source_evidence_ref=_mk_ref("Ev", "rvb-07-pad"),
            producer_permission_ceiling=("FF01_DESCRIPTIVE_SOURCEFREE",),
        ),
        label="RVB-R16-07c whitespace-padded supported_cells key accepted",
    )

    # 3. Duck-typed fake reverse_f2_receipt in receive_s04_generalized_ff01
    ws, _, _, _ = _build_small_s04_workspace("RVB_07_F2")
    real_f2 = derive_bidirectional_f2_conditionals(ws, left_axes=(0,), right_axes=(1,))

    class _FakeF2:
        ref = real_f2.ref

        def material(self):
            return real_f2.material()

    _check_raises(
        S04FF01SeamError,
        lambda: receive_s04_generalized_ff01(
            workspace=ws,
            original_root_pin=_mk_ref("Pin", "rvb-07-f2"),
            expected_knowledge_ref=ws._knowledge.ref,
            target_names=("X", "Y"),
            conditioner_indices=(1,),
            reverse_f2_receipt=_FakeF2(),
        ),
        label="RVB-R16-07d duck-typed fake reverse_f2_receipt accepted by receive_s04_generalized_ff01",
    )


def test_rvb_r16_08_t41_silent_split_downgrade_non_concept_origin_padded_claims_and_bool_minority_signal_refusal():
    """RVB-R16-08 (AV-09a/T41):
    1. evaluate_concept_lifecycle_transition must fail closed when requested_action='SPLIT' cannot partition into >=2 sub-concepts
       (instead of silently downgrading SPLIT -> REVISE), when origin is not Concept|None, or when dependent_claim_ids are padded/duplicated.
    2. execute_evidence_led_concept_revision must refuse bool/non-str or padded strings in minority_signal and non-str proposer_text_claim.
    """
    src_u = Source("register", "1", "archive://rvb08/1", "pin", "custodian")
    e1 = Entity("unit", "u1")
    e2 = Entity("unit", "u2")
    fab = EvidenceFabric.empty().admit(
        Bundle("b0", src_u, (observe("role", e1, "artisan", src_u, "t0"), observe("role", e2, "artisan", src_u, "t0")))
    )
    origin_c = next(c for c in induce_concepts(fab, "unit").concepts if c.intent and c.support == 2)

    # 1. Explicit requested_action="SPLIT" on unchanging homogeneous fabric must NOT silently return action="REVISE"!
    _check_raises(
        ValueError,
        lambda: evaluate_concept_lifecycle_transition(
            origin_c,
            fab,
            "unit",
            requested_action="SPLIT",
        ),
        label="RVB-R16-08a requested_action='SPLIT' silently downgraded to 'REVISE' without counterevidence split",
    )

    # 2. Non-Concept origin object & padded/duplicate dependent_claim_ids
    _check_raises(
        ValueError,
        lambda: evaluate_concept_lifecycle_transition(
            "NOT_A_CONCEPT",  # type: ignore[arg-type]
            fab,
            "unit",
        ),
        label="RVB-R16-08b non-Concept origin did not raise ValueError",
    )
    _check_raises(
        ValueError,
        lambda: evaluate_concept_lifecycle_transition(
            origin_c,
            fab,
            "unit",
            dependent_claim_ids=("  padded_claim  ",),
        ),
        label="RVB-R16-08c whitespace-padded dependent_claim_ids accepted",
    )

    # 3. bool split_axis=True / padded split_category / non-str proposer_text_claim in execute_evidence_led_concept_revision
    _check_raises(
        Held,
        lambda: execute_evidence_led_concept_revision(
            origin_concept=origin_c,
            updated_fabric=fab,
            entity_kind="unit",
            minority_signal={"split_axis": True, "split_category": "cat"},  # type: ignore[dict-item]
        ),
        label="RVB-R16-08d bool split_axis=True coerced to 'True' in execute_evidence_led_concept_revision",
    )
    _check_raises(
        Held,
        lambda: execute_evidence_led_concept_revision(
            origin_concept=origin_c,
            updated_fabric=fab,
            entity_kind="unit",
            proposer_text_claim=12345,  # type: ignore[arg-type]
        ),
        label="RVB-R16-08e non-str proposer_text_claim=12345 accepted",
    )


def test_rvb_r16_09_t68_c189_canonical_compile_schema_symlink_cei_module_and_envelope_digest_verification(tmp_path: Path):
    """RVB-R16-09 (AV-09b/T68):
    1. compile_bounded_c189_correspondence_offers must enforce C189's canonical _compile/Template schema rules
       (rejecting malformed position_json, 'source_ref' in rules_json, duplicate meaning keys, or wrong tuple arity).
    2. disposition_cei_238_inventory must refuse symlinked B*/C*/UNIVERSAL_* Python files inside candidate_root.
    3. CEIN9BoundedInputEnvelope must reject tampered envelope_digest in __post_init__.
    """
    h124, ad124, _ = c124_material(resolved=True)
    dem = Demand(h124, "worker", "generated material course", activities=("labor", "care"))
    ad_c = (*ad124, dem)
    axes_c = ("course_state", "exhaustive", "historical_uncertainty", "material_challenges", "recipe_challenges", "known")

    # 1a. Malformed position_json ("NOT_VALID_JSON") & duplicate meaning keys
    b_bad_pos = C189Binding("NOT_VALID_JSON", axes_c, (((u_canonical("FEASIBLE"),) * 6, "member"),), "warrant")
    valid_rules = u_canonical([{
        "id": "g1",
        "operation": "WORK",
        "location": "workshop",
        "all_of": [],
        "effective_from": 0,
        "effective_until": None,
    }])
    t_bad_pos = C189Template(dem.activities, "fictional-worker", "WORK", "workshop", (b_bad_pos,), valid_rules, "warrant")
    _check_raises(
        ValueError,
        lambda: compile_bounded_c189_correspondence_offers(
            dem, (t_bad_pos,), admitted=(*ad_c, b_bad_pos, t_bad_pos), warrant="bad-pos"
        ),
        label="RVB-R16-09a compile_bounded_c189_correspondence_offers accepted non-JSON position_json",
    )

    good_pos = u_canonical({"id": "p1", "actor": "fictional-worker", "field": "access", "effective_from": 0, "effective_until": None})
    dup_key = tuple(u_canonical(x) for x in ("FEASIBLE", True, False, (), (), True))
    b_dup_meanings = C189Binding(good_pos, axes_c, ((dup_key, "member"), (dup_key, "excluded")), "warrant")
    t_dup = C189Template(dem.activities, "fictional-worker", "WORK", "workshop", (b_dup_meanings,), valid_rules, "warrant")
    _check_raises(
        ValueError,
        lambda: compile_bounded_c189_correspondence_offers(
            dem, (t_dup,), admitted=(*ad_c, b_dup_meanings, t_dup), warrant="dup-meanings"
        ),
        label="RVB-R16-09b compile_bounded_c189_correspondence_offers silently overwrote duplicate meaning keys via dict()",
    )

    # 2. Symlinked CEI module inside a fake candidate_root directory
    cand = _cand_root()
    fake_root = tmp_path / "fake_cei_root"
    fake_root.mkdir()
    outside_py = tmp_path / "outside_rogue.py"
    outside_py.write_text("X = 1\n", encoding="utf-8")
    for pattern in ("B[0-9]*_*.py", "C[0-9]*_*.py", "UNIVERSAL_*.py"):
        for idx, p in enumerate(sorted(cand.glob(pattern))):
            dst = fake_root / p.name
            if pattern.startswith("B") and idx == 0:
                dst.symlink_to(outside_py)
            else:
                dst.write_bytes(p.read_bytes())
    _check_raises(
        Held,
        lambda: disposition_cei_238_inventory(fake_root),
        label="RVB-R16-09c disposition_cei_238_inventory followed symlinked B*.py module inside candidate_root",
    )

    # 3. Tampered CEIN9BoundedInputEnvelope.envelope_digest
    env_ok = execute_cei_reader_pipeline()
    _check_raises(
        Held,
        lambda: replace(env_ok, envelope_digest="0" * 64),
        label="RVB-R16-09d CEIN9BoundedInputEnvelope accepted tampered envelope_digest",
    )


def test_rvb_r16_10_plan_validator_enforces_order8_merkle_tasks_modules_and_clean_waves_pins(tmp_path: Path):
    """RVB-R16-10 (AV-10/Plan):
    validate.py proof() must enforce Order 8 metadata pins (candidate Merkle SHA-256, 10 Order-8 tasks,
    34/75 cumulative completed tasks, 21 reconfigured owner modules, and 12 certified clean waves).
    """
    pdir = _plan_dir(tmp_path)
    plan = json.loads((pdir / "plan.json").read_text(encoding="utf-8"))
    tasks = {t["id"]: t for t in plan["tasks"]}
    cov = plan["coverage"]
    meta = plan["metadata"]

    spec = importlib.util.spec_from_file_location("plan_validate_o8_mod", pdir / "validate.py")
    _check(spec is not None and spec.loader is not None, "failed to load validate.py spec")
    old_argv = list(sys.argv)
    sys.argv = [str(pdir / "validate.py"), str(pdir)]
    try:
        vmod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(vmod)
    finally:
        sys.argv = old_argv

    # 1. Corrupt r6_order8_r16_pins.order8_r16_candidate_merkle_sha256
    m_bad_merkle = copy.deepcopy(meta)
    m_bad_merkle["r6_order8_r16_pins"]["order8_r16_candidate_merkle_sha256"] = "0" * 64
    _check_raises(
        ValueError,
        lambda: vmod.proof(copy.deepcopy(tasks), copy.deepcopy(cov), m_bad_merkle),
        label="RVB-R16-10a validate.py accepted corrupted order8_r16_candidate_merkle_sha256",
    )

    # 2. Corrupt r6_order8_r16_pins.certified_clean_waves_12
    m_bad_waves = copy.deepcopy(meta)
    m_bad_waves["r6_order8_r16_pins"]["certified_clean_waves_12"] = ["SRC02"]
    _check_raises(
        ValueError,
        lambda: vmod.proof(copy.deepcopy(tasks), copy.deepcopy(cov), m_bad_waves),
        label="RVB-R16-10b validate.py accepted truncated certified_clean_waves_12",
    )

    # 3. Corrupt r6_order8_r16_pins.order8_r16_reconfigured_owner_modules_21 with duplicate fake paths
    m_bad_mods = copy.deepcopy(meta)
    m_bad_mods["r6_order8_r16_pins"]["order8_r16_reconfigured_owner_modules_21"] = ["fake_owner.py"] * 21
    _check_raises(
        ValueError,
        lambda: vmod.proof(copy.deepcopy(tasks), copy.deepcopy(cov), m_bad_mods),
        label="RVB-R16-10c validate.py accepted 21 duplicate fake filenames in order8_r16_reconfigured_owner_modules_21",
    )
