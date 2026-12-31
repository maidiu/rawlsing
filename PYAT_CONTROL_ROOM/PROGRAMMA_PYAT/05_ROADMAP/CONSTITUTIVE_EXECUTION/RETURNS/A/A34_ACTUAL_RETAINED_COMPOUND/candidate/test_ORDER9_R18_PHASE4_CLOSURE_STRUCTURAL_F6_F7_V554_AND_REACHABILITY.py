"""Zero-ast.Assert Order 9 (R18) Phase IV Closure Court: T36, T37, T38, T39, T40, T44, T45, T46, T47, T48, T69."""
from __future__ import annotations

import ast
import copy
from fractions import Fraction
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any, Callable

from PYAT_CROSSWAVE_FIELD_HISTORY import (
    CrossWaveFieldHistoryError,
    ScalarHegemonyBanError,
    audit_crosswave_f7_trio,
    evaluate_t40_seven_power_dimensions,
    read_admitted_external_material_coordinates,
)
from PYAT_F6_CROSS_SOURCE_COMPOSITION import (
    F6AdditionalConstraint,
    F6CompositionError,
    F6ContradictoryConstraintsError,
    F6IssuedSamplingInterval,
    F6SourceContribution,
    compose_qualified_independent_f6_inputs,
    mint_f6_reuse_custody_receipt,
    verify_f6_reuse_custody_receipt,
)
from PYAT_F7_HISTORICAL_CHANGE import (
    F7HistoricalChangeError,
    F7TestHelperAuthorityForbiddenError,
    N8ESourceComparabilityDecision,
    N8EWaveMeasurementSlice,
    N8SDatedInstitutionalEvent,
    bind_n8s_structural_temporal_pressure,
    qualify_f7_comparable_wave_change,
)
from PYAT_N9_N10W_WORLD_SERVICE import (
    N9N10WHoldError,
    VersionedPYATDecisionStore,
    cold_reopen_f6_custody_in_subprocess,
)
from UNIVERSAL_ALIGNMENT import verify_orthogonal_space_separation
from UNIVERSAL_EVIDENCE_INTERFACE import Entity, canonical, digest
from UNIVERSAL_INQUIRY_ENGINE import (
    SubpopulationReachabilityProfile,
    VersionedSemanticJudgment,
    evaluate_reachability_and_contradiction_followup,
)
from UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION import compose_orthogonal_power_modalities
from UNIVERSAL_TRAJECTORY_STRUCTURE import bind_bitemporal_sparse_window_pressure
from native_priority_readers import (
    ExternalMaterialCoordinateError,
    ILO_RDS_93_BODIES,
    inventory_ilo_rds_93_bodies,
    qualify_external_material_coordinate,
)
from rawlsing_next.field_forge_conditional_support import (
    FFIF012D_16_ABLATION_MASKS,
    FieldForgeConditionalSupportError,
    scope_ffx_and_historical_imports,
)
from rawlsing_next.field_forge_observed_research import (
    ObservedResearchError,
    qualify_ff02_material_and_causal_claim,
)
from rawlsing_next.m1_temporal_v554_admission_dedup import (
    M1DecisionState,
    M1SeedAdmissionError,
    V553ReadinessToken,
    admit_measured_relations_into_v554_m1,
)
from rawlsing_next.pre553_discovery_adaptive import (
    AdaptiveDiscoveryError,
    evaluate_observability_and_heldout_discovery,
)
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from rawlsing_next.pre553_empirical_objects import (
    AuthorityRef,
    AuthoritySnapshot,
    ExactRef,
    semantic_hash,
)
from rawlsing_next.pre553_ff_prev3_possibility_navigation import (
    V3ContextNavigationError,
    exercise_ffx_novel_followup_and_replay,
)
from rawlsing_next.pre553_learned_product_lifecycle import (
    LearnedProductLifecycleError,
    LearnedProductLifecycleExecutor,
    LearnedProductLifecycleSubject,
    invalidate_dependent_conclusions_on_contradiction,
)
from rawlsing_next.pre553_s04_dhikr_comparative import DHIKRComparisonRequest
from rawlsing_next.pre553_s04_dynamic_research import (
    S04DynamicResearchError,
    S04DynamicResearchSession,
)
from rawlsing_next.pre553_s04_field_forge_v3_bridge import (
    EmpiricalSeamError,
    SOURCEFREE_ASSERTION,
    build_empirical_field_forge_v3_handoff,
    consume_admitted_v554_structural_seed,
    reconcile_ffp032_source_outcomes,
)
from rawlsing_next.pre553_s04_partially_identified_repertoire import (
    PartialIdentificationError,
    complementary_binary_bounds,
    verify_complementary_binary_bounds_against_independent_table,
)
from rawlsing_next.pre553_service_source_applicability import (
    ApplicabilityAuthorityRecord,
    CandidateClassBinding,
    ServiceApplicabilityRequest,
    ServiceSourceApplicabilityError,
    resolve_service_source_applicability,
)
from rawlsing_next.pre553_source_relations import (
    SourceRelationAuthorizationError,
    SourceRelationIntegrityError,
    SourceRelationResolver,
    authorize_ff02_relation_for_n6,
    guard_f6_qsm_estimand_and_transport,
    guard_f7_wave_pair_comparability,
    make_source_universe_relation,
)
from rawlsing_next.pre553_service_source_applicability import (
    consume_admitted_ff02_relation_at_n6,
)
from rawlsing_next.prev3_objective_position_materializer import (
    PositionMaterializerError,
    materialize_generalized_o08_position_space,
)
from rawlsing_next.prev3_objective_position_v557_v558_publication import (
    M4_CONTEXT_USE,
    PROVING_FACT_ID,
    SOURCE_DOMAIN_USE,
    ObjectivePositionPublicationError,
    publish_and_replay_generalized_o08_position,
    replay_generalized_o08_position_publication,
)
from PYAT_OPERATOR_COLD_FF01_WELD import build_synthetic_binary_estate_and_workload
from rawlsing_next.pre553_distinct_cold_s04_batch import SOURCEFREE_ONLY_ASSERTION
from rawlsing_next.tests.test_pre553_s04_observed_research import _real as _real_s04_obs
from rawlsing_next.tests.test_prev3_objective_position_v557_v558_publication import (
    _input as _j04_proving_input,
)


EXPECTED_ABI_SHA = "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432"
EXPECTED_WELD_SHA = "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b"

ORDER9_RECONFIGURED_22_OWNERS: tuple[str, ...] = (
    "PYAT_CROSSWAVE_FIELD_HISTORY.py",
    "PYAT_F6_CROSS_SOURCE_COMPOSITION.py",
    "PYAT_F7_HISTORICAL_CHANGE.py",
    "PYAT_N9_N10W_WORLD_SERVICE.py",
    "UNIVERSAL_ALIGNMENT.py",
    "UNIVERSAL_INQUIRY_ENGINE.py",
    "UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION.py",
    "UNIVERSAL_TRAJECTORY_STRUCTURE.py",
    "native_priority_readers.py",
    "rawlsing_next/field_forge_conditional_support.py",
    "rawlsing_next/field_forge_observed_research.py",
    "rawlsing_next/m1_temporal_v554_admission_dedup.py",
    "rawlsing_next/pre553_discovery_adaptive.py",
    "rawlsing_next/pre553_ff_prev3_possibility_navigation.py",
    "rawlsing_next/pre553_learned_product_lifecycle.py",
    "rawlsing_next/pre553_s04_dynamic_research.py",
    "rawlsing_next/pre553_s04_field_forge_v3_bridge.py",
    "rawlsing_next/pre553_s04_partially_identified_repertoire.py",
    "rawlsing_next/pre553_service_source_applicability.py",
    "rawlsing_next/pre553_source_relations.py",
    "rawlsing_next/prev3_objective_position_materializer.py",
    "rawlsing_next/prev3_objective_position_v557_v558_publication.py",
)

PINNED_14_CARRIER_FILES: tuple[str, ...] = (
    "rawlsing_next/_pre553_country_preparation.py",
    "rawlsing_next/pre553_country_numeric_carrier.py",
    "rawlsing_next/pre553_source_backed_c11_facade.py",
    "rawlsing_next/pre553_c11_ingest.py",
    "rawlsing_next/pre553_c11_integrity.py",
    "rawlsing_next/pre553_empirical_authority.py",
    "rawlsing_next/pre553_empirical_objects.py",
    "rawlsing_next/_pre553_c11_execution_view.py",
    "rawlsing_next/pre553_r5_codec.py",
    "rawlsing_next/pre553_physical_decoder.py",
    "rawlsing_next/pre553_c11_repository.py",
    "rawlsing_next/pre553_carrier_execution.py",
    "rawlsing_next/pre553_source_mapping_metadata.py",
    "tools/golddust.py",
)


def _must(cond: Any, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def _must_raise(exc_types: type[BaseException] | tuple[type[BaseException], ...], fn: Callable[[], Any], label: str) -> None:
    try:
        fn()
    except exc_types:
        return
    raise AssertionError(f"Expected {exc_types!r} for {label}, but call succeeded")


def _cand_root() -> Path:
    env_c = os.environ.get("C3_CANDIDATE_ROOT", "").strip()
    if env_c and Path(env_c).is_dir():
        return Path(env_c).resolve()
    return Path(__file__).resolve().parent


def _workspace_root() -> Path:
    env_w = os.environ.get("PYAT_WORKSPACE_ROOT", "").strip()
    if env_w and Path(env_w).is_dir():
        return Path(env_w).resolve()
    fb = Path("/working_dir/c_dfa7dcc2e0f37213")
    return fb if fb.is_dir() else _cand_root()


def _plan_dir() -> Path:
    env_p = os.environ.get("C3_PLAN_BUNDLE_DIR", "").strip()
    if env_p and Path(env_p).is_dir():
        return Path(env_p).resolve()
    ws = _workspace_root()
    cand = _cand_root()
    for p in (
        ws / "artifacts/file_generation/ttl=63d/intermediate/_plan_r8_stage/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R8",
        ws / "artifacts/file_generation/ttl=63d/intermediate/_audit_plan_r7/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R7",
        cand.parent / "plan_r8_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R8",
        cand.parent / "plan_r7_wrap/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R7",
    ):
        if (p / "plan.json").is_file():
            return p.resolve()
    raise AssertionError("Could not locate Plan R7/R8 directory")


def _mk_ref(kind: str, tag: str) -> ExactRef:
    h = semantic_hash({"kind": kind, "tag": tag})
    return ExactRef(kind, f"urn:rawlsing:order9:{kind.lower()}:{tag}:{h[:16]}", h)


def _mk_auth_ref(tag: str, version: str = "1.0.0") -> AuthorityRef:
    h = semantic_hash({"auth": tag, "v": version})
    return AuthorityRef(f"urn:rawlsing:order9:auth:{tag}", version, h)


def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ============================================================================
# 1. T03 Rules 1–4 Disposition, AST Purity, Domain-Free U, & Frozen Weld/ABI
# ============================================================================
def test_o9_01_t03_rules_1_to_4_disposition_and_22_owner_invariants() -> None:
    cand = _cand_root()
    _must(
        _sha256_bytes((cand / "PYAT_OPERATOR_COLD_FF01_WELD.py").read_bytes()) == EXPECTED_WELD_SHA,
        "Rule 4 frozen PYAT_OPERATOR_COLD_FF01_WELD.py SHA-256 drifted",
    )

    from rawlsing_next._pre553_country_preparation import _abi

    _must(_abi() == EXPECTED_ABI_SHA, "Converged 12-owner _abi() drifted")

    for rel in (*PINNED_14_CARRIER_FILES, *ORDER9_RECONFIGURED_22_OWNERS):
        _must((cand / rel).is_file(), f"Missing canonical module {rel}")

    # Zero ast.Assert across all 22 Order-9 reconfigured owners + this court
    for rel in (*ORDER9_RECONFIGURED_22_OWNERS, Path(__file__).name):
        nodes = list(ast.walk(ast.parse((cand / rel).read_bytes(), filename=rel)))
        _must(sum(isinstance(n, ast.Assert) for n in nodes) == 0, f"ast.Assert found in {rel}")

    # Order-5 AST purity: 0 Div, 0 float literals, 0 Assert
    for o5 in ("PYAT_F6_CROSS_SOURCE_COMPOSITION.py", "PYAT_F7_HISTORICAL_CHANGE.py", "PYAT_N9_N10W_WORLD_SERVICE.py"):
        nodes = list(ast.walk(ast.parse((cand / o5).read_bytes(), filename=o5)))
        _must(sum(isinstance(n, ast.Div) for n in nodes) == 0, f"ast.Div found in {o5}")
        _must(
            sum(isinstance(n, ast.Constant) and type(n.value) is float for n in nodes) == 0,
            f"float literal found in {o5}",
        )

    # Domain-free UNIVERSAL_* vocabulary check
    forbidden_vocab = ("survey", "respondent", "questionnaire", "barometer", "world values", "arab", "i03", "s04", "country", "wave")
    for u_rel in (
        "UNIVERSAL_ALIGNMENT.py",
        "UNIVERSAL_CONCEPT_FORMATION.py",
        "UNIVERSAL_INQUIRY_ENGINE.py",
        "UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION.py",
        "UNIVERSAL_TRAJECTORY_STRUCTURE.py",
    ):
        raw_txt = (cand / u_rel).read_text(encoding="utf-8").lower()
        hits = [tok for tok in forbidden_vocab if tok in raw_txt]
        _must(not hits, f"Forbidden survey/domain token(s) {hits} in {u_rel}")

    #Closed-actor runtime isolation check
    loaded_actors = [k for k in sys.modules if "um_sorok_organism" in k.lower()]
    _must(not loaded_actors, f"Closed actor organism loaded during Order 9 runtime: {loaded_actors}")


# ============================================================================
# 2. T36 — FFX A/B/C Parity, 16 FFIF012D Ablations, FFP032 185/130/126+371 & Replay
# ============================================================================
def test_o9_02_t36_ffx_parity_16_ffif012d_ablations_and_ffp032_reconciliation() -> None:
    ffx_comparisons = {
        "FFX_A_CONFIGURATIONS": {
            "current_reader_owner": "rawlsing_next/field_forge_generic_empirical_ingress.py",
            "parity_disposition": "COVERED_BY_CURRENT_READER",
            "preserved_semantics": "EXACT_K_TARGET_CONFIGURATION_SUPPORT_AND_ABSTENTION",
        },
        "FFX_B_LOCAL_GEOMETRY": {
            "current_reader_owner": "rawlsing_next/pre553_ff_prev3_possibility_navigation.py",
            "parity_disposition": "BOUNDED_DELTA_ON_CURRENT_OWNER",
            "preserved_semantics": "NOVEL_FOLLOWUP_LOCAL_BRANCH_NAVIGATION_AND_COLD_REPLAY",
        },
        "FFX_C_REDISTRIBUTION": {
            "current_reader_owner": "rawlsing_next/field_forge_conditional_support.py",
            "parity_disposition": "COVERED_BY_CURRENT_READER",
            "preserved_semantics": "CONDITIONAL_SUPPORT_PROFILE_WITHOUT_CAUSAL_REDISTRIBUTION_LEAP",
        },
    }
    candidates = [
        {
            "historical_module": "GT12",
            "has_unmet_behavior": False,
            "changes_first_read": False,
            "requested_action": "RETAIN_CURRENT_OWNER_NO_IMPORT",
            "modern_owner": "rawlsing_next/field_forge_generic_empirical_ingress.py",
        },
        {
            "historical_module": "GT34",
            "has_unmet_behavior": False,
            "changes_first_read": False,
            "requested_action": "RETAIN_CURRENT_OWNER_NO_IMPORT",
            "modern_owner": "rawlsing_next/field_forge_generic_empirical_ingress.py",
        },
        {
            "historical_module": "GF1",
            "has_unmet_behavior": False,
            "changes_first_read": False,
            "requested_action": "RETAIN_CURRENT_OWNER_NO_IMPORT",
            "modern_owner": "rawlsing_next/field_forge_conditional_support.py",
        },
        {
            "historical_module": "SDTF",
            "has_unmet_behavior": True,
            "changes_first_read": True,
            "requested_action": "IMPORT_OR_BUILD",
            "modern_owner": "rawlsing_next/pre553_s04_field_forge_v3_bridge.py",
            "first_read_delta_witness": "FFP032_FOUR_WAY_OUTCOME_PARTITION_185_130_126_PLUS_371",
        },
        {
            "historical_module": "FIABC",
            "has_unmet_behavior": True,
            "changes_first_read": True,
            "requested_action": "IMPORT_OR_BUILD",
            "modern_owner": "rawlsing_next/field_forge_conditional_support.py",
            "first_read_delta_witness": "FFIF012D_16_FOUR_BIT_ABLATION_CAPTURE",
        },
    ]
    ablations = [
        {
            "ablation_mask": mask,
            "retained_cell_count": mask.count("1") * 4,
            "first_read_digest": semantic_hash({"mask": mask}),
        }
        for mask in FFIF012D_16_ABLATION_MASKS
    ]
    disp = scope_ffx_and_historical_imports(
        ffx_reader_comparisons=ffx_comparisons,
        historical_candidates=candidates,
        select_ffif012d_ablations=True,
        ffif012d_ablation_rows=ablations,
    )
    _must(disp.material()["ffif012d_ablation_count"] == 16, "Expected 16 FFIF012D ablations")

    # Negative: named historical module alone without unmet behavior rejected
    bad_named_only = copy.deepcopy(candidates)
    bad_named_only[0]["requested_action"] = "IMPORT_OR_BUILD"
    _must_raise(
        FieldForgeConditionalSupportError,
        lambda: scope_ffx_and_historical_imports(
            ffx_reader_comparisons=ffx_comparisons,
            historical_candidates=bad_named_only,
        ),
        "T36 named historical module without unmet behavior",
    )

    # Negative: alternate path lacking a changed first read rejected
    bad_no_first_read = copy.deepcopy(candidates)
    bad_no_first_read[3]["changes_first_read"] = False
    _must_raise(
        FieldForgeConditionalSupportError,
        lambda: scope_ffx_and_historical_imports(
            ffx_reader_comparisons=ffx_comparisons,
            historical_candidates=bad_no_first_read,
        ),
        "T36 alternate path lacking changed first read",
    )

    # Negative: scalar collapse rejected
    _must_raise(
        FieldForgeConditionalSupportError,
        lambda: scope_ffx_and_historical_imports(
            ffx_reader_comparisons=ffx_comparisons,
            historical_candidates=candidates,
            collapse_to_scalar=True,
        ),
        "T36 scalar collapse",
    )

    # FFP032 reconciliation: 185 persistent + 130 reversed + 126 zero + 371 abstentions = 812
    src_ref = _mk_ref("FFP032_SOURCE_RECEIPT", "ffp032-r1")
    items: list[dict[str, Any]] = []
    for cls, count in (("PERSISTENT", 185), ("REVERSED", 130), ("ZERO_OUTCOME", 126), ("ABSTAINED", 371)):
        for idx in range(count):
            items.append({
                "item_id": f"{cls}_{idx:03d}",
                "outcome_class": cls,
                "source_receipt_hash": src_ref.content_hash,
            })
    rec = reconcile_ffp032_source_outcomes(outcome_items=items, source_receipt_ref=src_ref)
    rmat = rec.material()
    _must(rmat["substantive_evaluated_total"] == 441 and rmat["abstained_held_separate_total"] == 371, "FFP032 totals")
    _must(rmat["partition_total"] == 812 and rmat["abstentions_counted_as_zero"] is False, "FFP032 partition")

    # Negative: abstentions counted as zero rejected
    _must_raise(
        EmpiricalSeamError,
        lambda: reconcile_ffp032_source_outcomes(
            outcome_items=items,
            source_receipt_ref=src_ref,
            count_abstentions_as_zero=True,
        ),
        "T36 abstentions counted as zero",
    )

    # Exercise novel followup & exact replay on live V3 sourcefree handoff
    _, _, _, query, execution = _real_s04_obs(tag="O9-T36-FOLLOWUP")
    c4_build = build_empirical_field_forge_v3_handoff(
        query=query,
        execution=execution,
        comparison_request=DHIKRComparisonRequest(
            target_axis=2,
            predictor_axes=(0, 1),
            min_branch_n=2,
            max_depth=2,
            max_nodes=9,
            max_interaction_order=2,
            bootstrap_replicates=16,
        ),
        conditioner_index=0,
        sourcefree_origin_assertion=SOURCEFREE_ASSERTION,
    )
    followup = exercise_ffx_novel_followup_and_replay(
        reconciliation=rec,
        disposition=disp,
        envelope=c4_build.envelope,
        external_pin=c4_build.external_pin,
        baseline_starting_conditions={},
        novel_followup_steps=[(0, "0")],
        seed=17,
        min_context_n=2,
    )
    _must(followup.material()["exact_replay_verified"] is True, "T36 followup exact replay")
    _must(followup.material()["new_i03_queries"] == 0, "T36 zero new I03 queries on sourcefree followup")


# ============================================================================
# 3. T37 — External Material Coordinates, 93 ILO RDS Bodies & RAS Hold
# ============================================================================
def test_o9_03_t37_external_material_coordinates_93_ilo_rds_and_ras_hold(tmp_path: Path) -> None:
    inv = inventory_ilo_rds_93_bodies(tmp_path)
    _must(inv["total_bodies"] == 93 and len(set(ILO_RDS_93_BODIES)) == 93, "93 ILO RDS bodies required")

    # Symlink refusal on ILO RDS inventory
    rds_dir = tmp_path / "02_ILO_RDS"
    rds_dir.mkdir(parents=True)
    real_target = tmp_path / "dummy.txt"
    real_target.write_text("x", encoding="utf-8")
    (rds_dir / f"{ILO_RDS_93_BODIES[0]}.rds").symlink_to(real_target)
    _must_raise(
        ExternalMaterialCoordinateError,
        lambda: inventory_ilo_rds_93_bodies(tmp_path),
        "T37 symlink RDS body refusal",
    )

    prov = "a" * 64
    base_kw: dict[str, Any] = {
        "source_family": "WBL",
        "indicator_code": "gr4_13obeymrd",
        "decoded_value": 1,
        "reference_decoded_value": 1,
        "unit": "BINARY_LEGAL_INDICATOR",
        "expected_unit": "BINARY_LEGAL_INDICATOR",
        "country_iso3": "BEN",
        "expected_country_iso3": "BEN",
        "population_scope": "STATUTORY_MARRIED_WOMEN",
        "institution_scope": "FAMILY_CIVIL_CODE",
        "place_scope": "NATIONAL_JURISDICTION_BEN",
        "valid_time": "2020",
        "publication_time": "2021-03-01",
        "as_of_time": "2022-01-01",
        "expiry_time": "2025-01-01",
        "rights_status": "RIGHTS_PROVEN_ADMISSIBLE",
        "provenance_sha256": prov,
        "dictionary_spec": {"indicator_code": "gr4_13obeymrd", "unit": "BINARY_LEGAL_INDICATOR"},
        "decode_review_status": "HAND_CHECKED_REFERENCE_VERIFIED",
    }
    c_wbl = qualify_external_material_coordinate(**base_kw)
    c_ilo = qualify_external_material_coordinate(
        **{
            **base_kw,
            "source_family": "ILO_RDS",
            "indicator_code": ILO_RDS_93_BODIES[0],
            "decoded_value": Fraction(37, 100),
            "reference_decoded_value": Fraction(37, 100),
            "unit": "SHARE_0_TO_1",
            "expected_unit": "SHARE_0_TO_1",
            "dictionary_spec": {"indicator_code": ILO_RDS_93_BODIES[0], "unit": "SHARE_0_TO_1"},
        }
    )
    c_ras_held = qualify_external_material_coordinate(
        **{
            **base_kw,
            "source_family": "RAS",
            "indicator_code": "RAS_RELIGION_STATE",
            "rights_status": "RIGHTS_UNPROVEN_HELD",
            "allow_ras_hold_record": True,
        }
    )
    _must(c_ras_held.admission_state == "HELD_RIGHTS_UNPROVEN", "RAS must remain HELD")

    slice_1 = read_admitted_external_material_coordinates(
        records=(c_wbl, c_ilo, c_ras_held),
        expected_country_iso3="BEN",
        as_of_time="2022-01-01",
    )
    _must(len(slice_1["admitted_coordinates"]) == 2 and len(slice_1["held_unproven_rights_coordinates"]) == 1, "RAS kept separate")

    # Change one admissible coordinate -> reader sees changed vector digest
    c_wbl_changed = qualify_external_material_coordinate(
        **{**base_kw, "decoded_value": 0, "reference_decoded_value": 0}
    )
    slice_2 = read_admitted_external_material_coordinates(
        records=(c_wbl_changed, c_ilo, c_ras_held),
        expected_country_iso3="BEN",
        as_of_time="2022-01-01",
    )
    _must(slice_1["admitted_vector_digest"] != slice_2["admitted_vector_digest"], "Reader must observe changed admissible coordinate")

    # Negatives: wrong unit, wrong country, expiry, missing dictionary, unreviewed decode, silent respondent projection, RAS unheld
    _must_raise(ExternalMaterialCoordinateError, lambda: qualify_external_material_coordinate(**{**base_kw, "unit": "WRONG_UNIT"}), "wrong unit")
    _must_raise(ExternalMaterialCoordinateError, lambda: qualify_external_material_coordinate(**{**base_kw, "country_iso3": "GHA"}), "wrong country")
    _must_raise(ExternalMaterialCoordinateError, lambda: qualify_external_material_coordinate(**{**base_kw, "expiry_time": "2021-06-01"}), "expired coordinate")
    _must_raise(ExternalMaterialCoordinateError, lambda: qualify_external_material_coordinate(**{**base_kw, "dictionary_spec": None}), "missing dictionary")
    _must_raise(ExternalMaterialCoordinateError, lambda: qualify_external_material_coordinate(**{**base_kw, "decode_review_status": "UNREVIEWED_AUTO"}), "unreviewed decode")
    _must_raise(ExternalMaterialCoordinateError, lambda: qualify_external_material_coordinate(**{**base_kw, "projection_level": "INDIVIDUAL_RESPONDENT_ROW"}), "respondent projection")
    _must_raise(ExternalMaterialCoordinateError, lambda: qualify_external_material_coordinate(**{**base_kw, "source_family": "RAS"}), "RAS unheld")


# ============================================================================
# 4. T38 — Generalized O08 Objective Position, J04 Exact Use & Orthogonal Spaces
# ============================================================================
def test_o9_04_t38_generalized_o08_objective_position_j04_use_and_orthogonal_spaces() -> None:
    src_a = {
        "source_id": "AFRO_R5_POSITION_OCC",
        "coordinate_axis": "LIVELIHOOD_CONTRACT_TIER",
        "coordinate_value": "INFORMAL_DAY_WAGE",
        "valid_time": "2012",
        "source_ref": _mk_ref("OBJECTIVE_POSITION_SOURCE", "src-a"),
    }
    src_b = {
        "source_id": "EXT_JOIN_POSITION_SECTOR",
        "coordinate_axis": "SECTORAL_FORMALITY_BAND",
        "coordinate_value": "LOW_SOCIAL_SECURITY_COVERAGE",
        "valid_time": "2012",
        "source_ref": _mk_ref("EXTERNAL_MATERIAL_SOURCE", "src-b"),
    }
    cloud = {"q_trust_courts": "LOW", "q_tax_compliance": "CONTESTED"}

    b_two = materialize_generalized_o08_position_space(
        o08_grain="O08_RESPONDENT_IN_HOUSEHOLD",
        respondent_role="PRIMARY_EARNER_RESPONDENT",
        household_role="WAGE_DEPENDENT_HOUSEHOLD",
        observation_time="2012",
        position_sources=(src_a, src_b),
        attitude_disposition_cloud=cloud,
        retained_proving_input=_j04_proving_input(),
        domain_use_binding_token=SOURCE_DOMAIN_USE,
    )
    _must(b_two.retained_j04_fact is not None and b_two.retained_j04_fact.fact_ref.object_id == PROVING_FACT_ID, "J04 fact preserved")

    # Remove one source
    b_one = materialize_generalized_o08_position_space(
        o08_grain="O08_RESPONDENT_IN_HOUSEHOLD",
        respondent_role="PRIMARY_EARNER_RESPONDENT",
        household_role="WAGE_DEPENDENT_HOUSEHOLD",
        observation_time="2012",
        position_sources=(src_a,),
        attitude_disposition_cloud=cloud,
        domain_use_binding_token=SOURCE_DOMAIN_USE,
    )
    _must(b_one.position_space_hash != b_two.position_space_hash, "Removing 1 of 2 position sources changes position space")
    _must(b_one.separated_disposition_cloud_hash == b_two.separated_disposition_cloud_hash, "Disposition cloud remains independent")

    # Hold attitudes fixed while changing position coordinate
    src_a_shifted = {**src_a, "coordinate_value": "FORMAL_SALARIED_CONTRACT"}
    b_shifted = materialize_generalized_o08_position_space(
        o08_grain="O08_RESPONDENT_IN_HOUSEHOLD",
        respondent_role="PRIMARY_EARNER_RESPONDENT",
        household_role="WAGE_DEPENDENT_HOUSEHOLD",
        observation_time="2012",
        position_sources=(src_a_shifted,),
        attitude_disposition_cloud=cloud,
        domain_use_binding_token=SOURCE_DOMAIN_USE,
    )
    _must(b_shifted.position_space_hash != b_one.position_space_hash, "Position coordinate change shifts position_space_hash")
    _must(b_shifted.separated_disposition_cloud_hash == b_one.separated_disposition_cloud_hash, "Fixed attitude cloud hash invariant")

    # Exact publication & deterministic replay
    pub = publish_and_replay_generalized_o08_position(b_two, requested_use=M4_CONTEXT_USE, domain_use_token=SOURCE_DOMAIN_USE)
    rep = replay_generalized_o08_position_publication(b_two, pub, requested_use=M4_CONTEXT_USE, domain_use_token=SOURCE_DOMAIN_USE)
    _must(pub.ref == rep.ref and pub.j04_carrier is not None, "O08 publication exact replay & J04 carrier")

    # Universal orthogonal space separation check
    u_proj = verify_orthogonal_space_separation(
        structural_coordinates=(("SRC_1", "AXIS_1", "VAL_1"), ("SRC_2", "AXIS_2", "VAL_2")),
        orientation_cloud=(("ORIENT_1", "HIGH"),),
    )
    _must(u_proj.spaces_kept_orthogonal and not u_proj.volition_or_assent_inferred, "Universal orthogonal space projection")

    # Negatives: bare context, person bootstrap, word-only crosswalk, wrong role, use widening, agency/endorsement
    _must_raise(
        ObjectivePositionPublicationError,
        lambda: publish_and_replay_generalized_o08_position(b_two, domain_use_token="BARE_CONTEXT"),
        "bare context in publication",
    )
    _must_raise(
        ObjectivePositionPublicationError,
        lambda: publish_and_replay_generalized_o08_position(b_two, requested_use="ACTIVE_CAUSAL"),
        "use widening in publication",
    )
    _must_raise(
        PositionMaterializerError,
        lambda: materialize_generalized_o08_position_space(
            o08_grain="O08_RESPONDENT_IN_HOUSEHOLD",
            respondent_role="PRIMARY_EARNER_RESPONDENT",
            household_role="WAGE_DEPENDENT_HOUSEHOLD",
            observation_time="2012",
            position_sources=({**src_a, "source_ref": _mk_ref("PERSON_TO_OBJECTIVE_BOOTSTRAP", "bad")},),
        ),
        "person-to-objective bootstrap",
    )
    _must_raise(
        PositionMaterializerError,
        lambda: materialize_generalized_o08_position_space(
            o08_grain="O08_RESPONDENT_IN_HOUSEHOLD",
            respondent_role="PRIMARY_EARNER_RESPONDENT",
            household_role="WAGE_DEPENDENT_HOUSEHOLD",
            observation_time="2012",
            position_sources=(src_a,),
            crosswalk_grade="WORD_ONLY",
        ),
        "word-only crosswalk",
    )
    _must_raise(
        PositionMaterializerError,
        lambda: materialize_generalized_o08_position_space(
            o08_grain="O08_RESPONDENT_IN_HOUSEHOLD",
            respondent_role="WAGE_DEPENDENT_HOUSEHOLD",
            household_role="PRIMARY_EARNER_RESPONDENT",
            observation_time="2012",
            position_sources=(src_a,),
        ),
        "swapped respondent/household roles",
    )
    _must_raise(
        PositionMaterializerError,
        lambda: materialize_generalized_o08_position_space(
            o08_grain="O08_RESPONDENT_IN_HOUSEHOLD",
            respondent_role="PRIMARY_EARNER_RESPONDENT",
            household_role="WAGE_DEPENDENT_HOUSEHOLD",
            observation_time="2012",
            position_sources=(src_a,),
            infer_agency_or_endorsement=True,
        ),
        "agency/endorsement inference",
    )


# ============================================================================
# 5. T39 — Qualify FF02 Material/Causal Claims & Publish to N6 Reader
# ============================================================================
def test_o9_05_t39_ff02_material_causal_claims_and_n6_reader_publication() -> None:
    obs_dist = {"COMPLIANT": 120, "CONTESTED": 80}
    full_pkt = qualify_ff02_material_and_causal_claim(
        relation_id="REL_FF02_SANCTION_01",
        author_id="RESEARCH_AUTHOR_01",
        observed_distribution=obs_dist,
        route_effects={"DIRECT_INSPECTION_ROUTE": "3/10"},
        sanction_power={"LICENSE_REVOCATION": "HIGH_STATUTORY_PENALTY"},
        uncertainty_interval={"lower": "1/5", "upper": "2/5"},
        material_evidence={"material_source_ref": "MAT_PAYROLL_AUDIT_2022"},
        institutional_evidence={"institutional_provenance_ref": "INST_MINISTRY_GAZETTE_2022_14"},
        modeled_mechanism_evidence={"mechanism_model_id": "M_SANCTION_THRESHOLD", "association_only": False},
        competent_causal_decision={
            "issuer_id": "EXTERNAL_CAUSAL_BOARD_09",
            "issuer_role": "COMPETENT_EXTERNAL_CAUSAL_AUTHORITY",
            "approved_strong_causal": True,
            "based_on_association_only": False,
        },
        diagnosed_ambiguities=("INFORMAL_SUBCONTRACTOR_UNDERREPORTING",),
    )
    _must(full_pkt.material()["structural_claim_standing"] is True and full_pkt.material()["strong_causal_use_admitted"] is True, "FF02 full causal")

    # Remove mechanism evidence while holding observed_distribution fixed:
    # descriptive support remains identical while structural claim falls!
    no_mech_pkt = qualify_ff02_material_and_causal_claim(
        relation_id="REL_FF02_SANCTION_01",
        author_id="RESEARCH_AUTHOR_01",
        observed_distribution=obs_dist,
        route_effects={"DIRECT_INSPECTION_ROUTE": "3/10"},
        sanction_power={"LICENSE_REVOCATION": "HIGH_STATUTORY_PENALTY"},
        uncertainty_interval={"lower": "1/5", "upper": "2/5"},
        material_evidence={"material_source_ref": "MAT_PAYROLL_AUDIT_2022"},
        institutional_evidence={"institutional_provenance_ref": "INST_MINISTRY_GAZETTE_2022_14"},
        modeled_mechanism_evidence=None,
        diagnosed_ambiguities=("INFORMAL_SUBCONTRACTOR_UNDERREPORTING",),
    )
    _must(
        no_mech_pkt.material()["descriptive_support_retained"] is True
        and no_mech_pkt.material()["descriptive_support_digest"] == full_pkt.material()["descriptive_support_digest"]
        and no_mech_pkt.material()["structural_claim_standing"] is False
        and no_mech_pkt.material()["admitted_claim_tier"] == "DESCRIPTIVE_SUPPORT_ONLY",
        "Removing mechanism drops structural claim while preserving identical descriptive support",
    )

    # Publish admitted relation through SourceRelationResolver to real N6 applicability reader
    from rawlsing_next.tests.test_pre553_source_relations import (
        BASE_EFFECTIVE as _SR_EFF,
        BASE_SCOPE as _SR_SCOPE,
        _authority as _mk_sr_authority,
    )
    u1 = _mk_ref("EmpiricalUniverse@1.0.0", "ff02-u1")
    u2 = _mk_ref("EmpiricalUniverse@1.0.0", "ff02-u2")
    auth_snap = _mk_sr_authority(
        "o9-n6-ff02",
        "SOURCE_EQUIVALENCE",
        "I07_SOURCE_SEMANTIC_EQUIVALENCE",
        sources=(u1, u2),
        operation_scope=_SR_SCOPE,
        target_use="N6_FF02_CONSUMPTION",
    )
    reg = AuthorityRegistry((auth_snap,))
    rel_obj = make_source_universe_relation(
        relation_kind="SOURCE_SEMANTIC_EQUIVALENCE",
        source_universe_refs=(u1, u2),
        authority_snapshot=auth_snap,
        authority_operation="I07_SOURCE_SEMANTIC_EQUIVALENCE",
        operation_scope=_SR_SCOPE,
        target_use="N6_FF02_CONSUMPTION",
        effective_scope=_SR_EFF,
        directionality_or_symmetric="SYMMETRIC",
        operation_authority_material={
            "left_semantic_ref": _mk_ref("SEM", "l").as_dict(),
            "right_semantic_ref": _mk_ref("SEM", "r").as_dict(),
            "equivalence_scope": "EXACT_CONSTRUCT",
            "transformation_authority_refs": [_mk_ref("TRANS", "t").as_dict()],
        },
        producer_replay_locator_or_reference_root=_mk_ref("REPLAY_ROOT", "ff02-rel"),
        decision="AUTHORIZED",
    )
    resolver = SourceRelationResolver(relations=(rel_obj,), authority_registry=reg)
    pub_rec = authorize_ff02_relation_for_n6(
        ff02_packet=full_pkt,
        resolver=resolver,
        relation_ref=rel_obj.ref,
        target_n6_service_id="N6_STRUCTURAL_READER_SVC",
    )

    cand_cls_ref = _mk_ref("CANDIDATE_CLASS", "n6-ff02-class")
    pop_ref = _mk_ref("POPULATION_SCOPE", "pop-ben")
    geo_ref = _mk_ref("GEOGRAPHY_SCOPE", "geo-ben")
    perm_ref = _mk_ref("USE_PERMISSION", "perm-n6")
    app_req = ServiceApplicabilityRequest.build(
        service_id="N6_STRUCTURAL_READER_SVC",
        service_authority_ref=_mk_auth_ref("n6-svc-auth"),
        target_use_ref=_mk_ref("TARGET_USE", "n6-ff02-read"),
        population_scope_ref=pop_ref,
        geography_scope_ref=geo_ref,
        effective_time_or_interval_ref=_mk_ref("EFFECTIVE_TIME", "2022"),
        candidate_class_ref=cand_cls_ref,
        release_identity_ref=_mk_ref("RELEASE_ID", "rel-2022"),
        target_use_permission_refs=(perm_ref,),
        candidate_source_universe_refs=(u1,),
    )
    cand_bind = CandidateClassBinding(
        candidate_class_ref=cand_cls_ref,
        candidate_source_universe_refs=(u1,),
        binding_authority_ref=_mk_auth_ref("n6-bind"),
        declared_population_scope_ref=pop_ref,
        declared_geography_scope_ref=geo_ref,
    )
    app_auth = ApplicabilityAuthorityRecord(
        source_universe_ref=u1,
        decision="ADMITTED",
        admission_authority_ref=_mk_auth_ref("n6-admit"),
        basis_refs=(perm_ref,),
        negative_limit_refs=(),
        reason_code=None,
    )
    app_receipt = resolve_service_source_applicability(app_req, cand_bind, (app_auth,))
    n6_read = consume_admitted_ff02_relation_at_n6(
        publication_receipt=pub_rec,
        applicability_receipt=app_receipt,
        n6_reader_service_id="N6_STRUCTURAL_READER_SVC",
    )
    _must(
        n6_read.material()["admitted_claim_tier"] == "STRONG_CAUSAL_ADMITTED"
        and n6_read.material()["diagnosed_ambiguities"] == ["INFORMAL_SUBCONTRACTOR_UNDERREPORTING"],
        "N6 reader traced admitted FF02 relation and preserved diagnosed ambiguity",
    )

    # Negatives: association-only causal claim, author imitation of issuer, missing institutional provenance
    _must_raise(
        ObservedResearchError,
        lambda: qualify_ff02_material_and_causal_claim(
            relation_id="REL_BAD_ASSOC",
            author_id="RESEARCH_AUTHOR_01",
            observed_distribution=obs_dist,
            route_effects={"R": "1/2"},
            sanction_power={"S": "LOW"},
            uncertainty_interval={"lower": "0", "upper": "1"},
            material_evidence={"material_source_ref": "M1"},
            institutional_evidence={"institutional_provenance_ref": "I1"},
            modeled_mechanism_evidence={"association_only": True},
        ),
        "causal/mechanism from association only",
    )
    _must_raise(
        ObservedResearchError,
        lambda: qualify_ff02_material_and_causal_claim(
            relation_id="REL_BAD_SELF_ISSUER",
            author_id="RESEARCH_AUTHOR_01",
            observed_distribution=obs_dist,
            route_effects={"R": "1/2"},
            sanction_power={"S": "LOW"},
            uncertainty_interval={"lower": "0", "upper": "1"},
            material_evidence={"material_source_ref": "M1"},
            institutional_evidence={"institutional_provenance_ref": "I1"},
            modeled_mechanism_evidence={"mechanism_model_id": "M_OK"},
            competent_causal_decision={
                "issuer_id": "RESEARCH_AUTHOR_01",
                "issuer_role": "COMPETENT_EXTERNAL_CAUSAL_AUTHORITY",
                "approved_strong_causal": True,
            },
        ),
        "author imitation of competent causal issuer",
    )
    _must_raise(
        ObservedResearchError,
        lambda: qualify_ff02_material_and_causal_claim(
            relation_id="REL_BAD_NO_INST_PROV",
            author_id="RESEARCH_AUTHOR_01",
            observed_distribution=obs_dist,
            route_effects={"R": "1/2"},
            sanction_power={"S": "LOW"},
            uncertainty_interval={"lower": "0", "upper": "1"},
            material_evidence={"material_source_ref": "M1"},
            institutional_evidence={"institutional_provenance_ref": ""},
        ),
        "missing institutional provenance",
    )


# ============================================================================
# 6. T40 — Seven Distinct Power Dimensions & Four Relational Modalities
# ============================================================================
def test_o9_06_t40_seven_distinct_power_dimensions_and_four_modalities() -> None:
    modalities = {
        "conversion": {"status": "OBSERVED", "mechanism_note": "Credential-to-wage licensing gate", "trace_ref": "TR_CONV_1"},
        "dependency": {"status": "BOUNDED", "mechanism_note": "Single-employer credit tie", "trace_ref": "TR_DEP_1"},
        "care": {"status": "OBSERVED", "mechanism_note": "Unpaid kin eldercare obligation", "trace_ref": "TR_CARE_1"},
        "gatekeepers": {"status": "OBSERVED", "mechanism_note": "Municipal permit registry clerk", "trace_ref": "TR_GATE_1"},
    }
    base_dims: dict[str, Any] = {
        "prevalence": {"value": "61/100", "authority_trace_ref": "AUTH_D1", "public_recognition": "HIGH_FORMAL", "private_belief": "MIXED_DISSENT"},
        "cross_position_reach": {"value": "44/100", "authority_trace_ref": "AUTH_D2"},
        "high_position_alignment": {"value": "82/100", "authority_trace_ref": "AUTH_D3"},
        "independent_power_alignment": {"value": "LOW_ACCESS", "authority_trace_ref": "AUTH_D4"},
        "centrality": None,  # Explicit unknown!
        "persistence": {"value": "3_WAVES_STABLE", "authority_trace_ref": "AUTH_D6"},
        "organized_countercomplexes": {
            "value": "ACTIVE_UNION_COOP",
            "authority_trace_ref": "AUTH_D7",
            "contradictory_evidence": ["WITNESS_REGIONAL_SUPPRESSION_2021", "WITNESS_LOCAL_STRIKE_WIN_2021"],
        },
    }
    p1 = evaluate_t40_seven_power_dimensions(
        dimension_inputs=base_dims,
        relational_modalities=modalities,
        disposition_attachments=(
            {
                "dimension": "organized_countercomplexes",
                "comparison_authorized": True,
                "authorized_comparison_ref": "COMP_AUTH_77",
                "disposition_cloud_ref": "V550_CLOUD_09",
            },
        ),
    )
    m1 = p1.material()
    _must(m1["dimensions"]["centrality"]["state"] == "EXPLICIT_UNKNOWN", "Explicit unknown preserved without zero-fill")
    _must(len(m1["dimensions"]["organized_countercomplexes"]["contradictory_evidence"]) == 2, "Contradictory evidence preserved")

    # Hold prevalence fixed while varying recognition, institutional access, and opposition
    varied_dims = copy.deepcopy(base_dims)
    varied_dims["prevalence"]["public_recognition"] = "CONTESTED_PUBLIC"
    varied_dims["independent_power_alignment"]["value"] = "BROAD_STATUTORY_ACCESS"
    varied_dims["organized_countercomplexes"]["value"] = "FRAGMENTED_OPPOSITION"
    p2 = evaluate_t40_seven_power_dimensions(
        dimension_inputs=varied_dims,
        relational_modalities=modalities,
    )
    _must(
        p1.content_hash != p2.content_hash
        and p2.material()["dimensions"]["prevalence"]["authorized_value"] == "61/100",
        "Prevalence held fixed while recognition, institutional access & opposition vary",
    )

    # Universal domain-free composition
    u_prof = compose_orthogonal_power_modalities(
        seven_axes={"prevalence": "61/100", "centrality": None, "organized_countercomplexes": "ACTIVE"},
        modalities={k: v["status"] for k, v in modalities.items()},
        contradictions=(("organized_countercomplexes", "W1", "W2"),),
        authorized_orientation_links=(("prevalence", "COMP_1", True),),
    )
    _must(u_prof.scalar_hegemony_value is None and len(u_prof.retained_contradictions) == 1, "Universal 7-axis profile")

    # Negatives: scalar hegemony score, missing-as-zero, public recognition equated to private belief, unauthorized disposition
    _must_raise(
        ScalarHegemonyBanError,
        lambda: evaluate_t40_seven_power_dimensions(
            dimension_inputs=base_dims,
            relational_modalities=modalities,
            requested_scalar_hegemony=True,
        ),
        "scalar hegemony score request",
    )
    _must_raise(
        CrossWaveFieldHistoryError,
        lambda: evaluate_t40_seven_power_dimensions(
            dimension_inputs=base_dims,
            relational_modalities=modalities,
            treat_missing_as_zero=True,
        ),
        "missing evidence treated as zero",
    )
    _must_raise(
        CrossWaveFieldHistoryError,
        lambda: evaluate_t40_seven_power_dimensions(
            dimension_inputs=base_dims,
            relational_modalities=modalities,
            equate_public_recognition_to_private_belief=True,
        ),
        "public recognition equated to private belief",
    )
    _must_raise(
        CrossWaveFieldHistoryError,
        lambda: evaluate_t40_seven_power_dimensions(
            dimension_inputs=base_dims,
            relational_modalities=modalities,
            disposition_attachments=(
                {
                    "dimension": "prevalence",
                    "comparison_authorized": False,
                    "authorized_comparison_ref": "UNAUTH",
                    "disposition_cloud_ref": "V550_X",
                },
            ),
        ),
        "unauthorized disposition attachment",
    )


# ============================================================================
# 7. T44 — Independent F6 Inputs, Q018/Q020 Bounds, Uncovered Mass & Transport
# ============================================================================
def _make_f6_pair() -> tuple[F6SourceContribution, F6SourceContribution]:
    left = F6SourceContribution(
        source_id="F6_LEFT_SURVEY_070",
        survey="AFRO_R5_BEN",
        proposition_name="PROP_FORMAL_TITLE",
        release_ref=_mk_ref("RELEASE", "f6-rel-left"),
        source_universe_ref=_mk_ref("SOURCE_UNIVERSE", "f6-univ-left"),
        target_population="BEN_ADULTS_18_PLUS",
        territory_iso3="BEN",
        period="2021",
        unit="ADULT_PROPORTION",
        frame_description="National household frame A",
        eligible_raw_n=10,
        event_raw_n=7,
        correspondence_grade="EXACT",
        correspondence_warrant="Exact QSM alignment",
        exclusions=("INSTITUTIONAL_BARRACKS",),
        ancestry_fingerprint="ANC_CHAIN_AFRO_R5_BEN_01",
        sampling_interval=F6IssuedSamplingInterval(
            lower=Fraction(13, 20),
            upper=Fraction(15, 20),
            error_probability_upper=Fraction(1, 40),
            design_method="STRATIFIED_BRR",
            authority_warrant="WARRANT_F6_L",
        ),
    )
    right = F6SourceContribution(
        source_id="F6_RIGHT_ADMIN_060",
        survey="FINDEX_BEN",
        proposition_name="PROP_ACCOUNT_ACCESS",
        release_ref=_mk_ref("RELEASE", "f6-rel-right"),
        source_universe_ref=_mk_ref("SOURCE_UNIVERSE", "f6-univ-right"),
        target_population="BEN_ADULTS_18_PLUS",
        territory_iso3="BEN",
        period="2021",
        unit="ADULT_PROPORTION",
        frame_description="National financial inclusion frame B",
        eligible_raw_n=10,
        event_raw_n=6,
        correspondence_grade="EXACT",
        correspondence_warrant="Exact QSM alignment",
        exclusions=("DIPLOMATIC_ENCLAVES",),
        ancestry_fingerprint="ANC_CHAIN_FINDEX_BEN_02",
        sampling_interval=F6IssuedSamplingInterval(
            lower=Fraction(11, 20),
            upper=Fraction(13, 20),
            error_probability_upper=Fraction(1, 40),
            design_method="STRATIFIED_JK1",
            authority_warrant="WARRANT_F6_R",
        ),
    )
    return left, right


def test_o9_07_t44_f6_independent_composition_q018_q020_bounds_and_transport() -> None:
    # Q018 exact point marginals (7/10, 6/10) vs 10-point independent table
    q018 = verify_complementary_binary_bounds_against_independent_table(
        Fraction(7, 10),
        Fraction(6, 10),
        grid_n=10,
    )
    _must(q018["exact_parity_verified"] is True, "Q018 lattice parity")
    ab_018 = q018["analytic_bounds"]["covered_cells"]["A_AND_B"]
    _must(
        (ab_018["lower"]["numerator"], ab_018["lower"]["denominator"]) == (3, 10)
        and (ab_018["upper"]["numerator"], ab_018["upper"]["denominator"]) == (3, 5),
        "Q018 sharp Fréchet [3/10, 3/5]",
    )

    # Q020 interval marginals ([3/5, 4/5], [1/2, 7/10]) vs 10-point independent table
    q020 = verify_complementary_binary_bounds_against_independent_table(
        (Fraction(3, 5), Fraction(4, 5)),
        (Fraction(1, 2), Fraction(7, 10)),
        grid_n=10,
    )
    _must(q020["exact_parity_verified"] is True, "Q020 lattice parity")

    # Impossible intersection rejected
    _must_raise(
        PartialIdentificationError,
        lambda: complementary_binary_bounds(
            Fraction(7, 10),
            Fraction(6, 10),
            impossible_joint_upper_cap=Fraction(1, 5),
        ),
        "impossible binary intersection",
    )

    left, right = _make_f6_pair()
    qsm_dec = {"decision_id": "QSM_BEN_2021", "approved": True}
    est_dec = {"decision_id": "EST_SUBPOP_JOINT", "approved": True}
    trn_dec = {"decision_id": "TRN_BEN_2021", "approved": True, "certified_transport_scope": "BEN_ADULTS_2021"}
    i07_auth = _mk_auth_ref("i07-f6-use")

    f6_rec = compose_qualified_independent_f6_inputs(
        left,
        right,
        target_construct="TITLE_AND_ACCOUNT_ACCESS",
        common_target_population="BEN_ADULTS_18_PLUS",
        common_territory_iso3="BEN",
        common_period="2021",
        common_unit="ADULT_PROPORTION",
        common_target_warrant="WARRANT_COMMON_BEN_2021",
        qsm_decision=qsm_dec,
        estimand_decision=est_dec,
        transport_decision=trn_dec,
        requested_inference_scope="BEN_ADULTS_2021",
        covered_subprobability=Fraction(9, 10),
        i07_use_authority_ref=i07_auth,
    )
    f6_mat = f6_rec.material()
    _must(
        f6_mat["state"] == "PERMITTED_NONPOOLED_PARTIAL_IDENTIFICATION"
        and f6_mat["uncovered_target_mass"] == {"numerator": 1, "denominator": 10}
        and f6_mat["uncovered_mass_renormalized"] is False
        and f6_mat["i07_use_authority_separated"]["carried_separately_from_bounds"] is True,
        "F6 bounded partial result with uncovered mass & separated I07 authority",
    )

    # Impossible intersection via additional_constraints raises F6ContradictoryConstraintsError
    imp_constraint = F6AdditionalConstraint(
        source_id="F6_LEFT_SURVEY_070",
        warrant="Structural mutual exclusion test",
        event_axes=("A", "B"),
        event_cells=((1, 1),),
        lower=Fraction(0, 1),
        upper=Fraction(1, 10),
    )
    _must_raise(
        F6ContradictoryConstraintsError,
        lambda: compose_qualified_independent_f6_inputs(
            left,
            right,
            target_construct="TITLE_AND_ACCOUNT_ACCESS",
            common_target_population="BEN_ADULTS_18_PLUS",
            common_territory_iso3="BEN",
            common_period="2021",
            common_unit="ADULT_PROPORTION",
            common_target_warrant="WARRANT_COMMON_BEN_2021",
            qsm_decision=qsm_dec,
            estimand_decision=est_dec,
            transport_decision=trn_dec,
            requested_inference_scope="BEN_ADULTS_2021",
            additional_constraints=(imp_constraint,),
        ),
        "F6 impossible intersection constraint",
    )

    # Negatives: duplicate content under new labels (same ancestry), pooled respondents, uncovered-mass renormalization, beyond transport
    dup_right = copy.deepcopy(right)
    object.__setattr__(dup_right, "ancestry_fingerprint", left.ancestry_fingerprint)
    _must_raise(
        F6CompositionError,
        lambda: compose_qualified_independent_f6_inputs(
            left,
            dup_right,
            target_construct="TITLE_AND_ACCOUNT_ACCESS",
            common_target_population="BEN_ADULTS_18_PLUS",
            common_territory_iso3="BEN",
            common_period="2021",
            common_unit="ADULT_PROPORTION",
            common_target_warrant="WARRANT_COMMON_BEN_2021",
            qsm_decision=qsm_dec,
            estimand_decision=est_dec,
            transport_decision=trn_dec,
            requested_inference_scope="BEN_ADULTS_2021",
        ),
        "duplicate ancestry under new labels",
    )
    _must_raise(
        F6CompositionError,
        lambda: compose_qualified_independent_f6_inputs(
            left,
            right,
            target_construct="TITLE_AND_ACCOUNT_ACCESS",
            common_target_population="BEN_ADULTS_18_PLUS",
            common_territory_iso3="BEN",
            common_period="2021",
            common_unit="ADULT_PROPORTION",
            common_target_warrant="WARRANT_COMMON_BEN_2021",
            qsm_decision=qsm_dec,
            estimand_decision=est_dec,
            transport_decision=trn_dec,
            requested_inference_scope="BEN_ADULTS_2021",
            renormalize_uncovered_mass=True,
        ),
        "uncovered-mass renormalization",
    )
    _must_raise(
        F6CompositionError,
        lambda: compose_qualified_independent_f6_inputs(
            left,
            right,
            target_construct="TITLE_AND_ACCOUNT_ACCESS",
            common_target_population="BEN_ADULTS_18_PLUS",
            common_territory_iso3="BEN",
            common_period="2021",
            common_unit="ADULT_PROPORTION",
            common_target_warrant="WARRANT_COMMON_BEN_2021",
            qsm_decision=qsm_dec,
            estimand_decision=est_dec,
            transport_decision=trn_dec,
            requested_inference_scope="GLOBAL_EXTRAPOLATION_BEYOND_BEN",
        ),
        "inference beyond certified transport",
    )
    _must_raise(
        F6CompositionError,
        lambda: compose_qualified_independent_f6_inputs(
            left,
            right,
            target_construct="TITLE_AND_ACCOUNT_ACCESS",
            common_target_population="BEN_ADULTS_18_PLUS",
            common_territory_iso3="BEN",
            common_period="2021",
            common_unit="ADULT_PROPORTION",
            common_target_warrant="WARRANT_COMMON_BEN_2021",
            qsm_decision=qsm_dec,
            estimand_decision=est_dec,
            transport_decision=trn_dec,
            requested_inference_scope="BEN_ADULTS_2021",
            attempt_sample_pooling=True,
        ),
        "invented pooled respondents",
    )


# ============================================================================
# 8. T45 — F6 Cross-Process Custody, Subprocess Reopen & Shared-Store Revocation
# ============================================================================
def test_o9_08_t45_f6_cross_process_custody_subprocess_reopen_and_shared_revocation(tmp_path: Path) -> None:
    left, right = _make_f6_pair()
    f6_rec = compose_qualified_independent_f6_inputs(
        left,
        right,
        target_construct="TITLE_AND_ACCOUNT_ACCESS",
        common_target_population="BEN_ADULTS_18_PLUS",
        common_territory_iso3="BEN",
        common_period="2021",
        common_unit="ADULT_PROPORTION",
        common_target_warrant="WARRANT_COMMON_BEN_2021",
        qsm_decision={"decision_id": "QSM_1", "approved": True},
        estimand_decision={"decision_id": "EST_1", "approved": True},
        transport_decision={"decision_id": "TRN_1", "approved": True, "certified_transport_scope": "BEN_2021"},
        requested_inference_scope="BEN_2021",
        covered_subprobability=Fraction(9, 10),
    )
    custody = mint_f6_reuse_custody_receipt(
        qualified_composition=f6_rec,
        trusted_issuer_id="ISSUER_PYAT_F6_CUSTODIAN",
        authority_epoch=5,
        cut_id="CUT_2026_R18",
        parent_grant_refs=("GRANT_LEFT_070", "GRANT_RIGHT_060"),
    )

    store_dir = tmp_path / "shared_f6_store"
    store_svc_a = VersionedPYATDecisionStore(store_dir)
    store_svc_b = VersionedPYATDecisionStore(store_dir)

    persisted = store_svc_a.persist_f6_custody_receipt(
        custody_receipt=custody,
        qualified_composition=f6_rec,
        trusted_issuers=("ISSUER_PYAT_F6_CUSTODIAN",),
        current_epoch=5,
        expected_cut_id="CUT_2026_R18",
        active_grant_refs=("GRANT_LEFT_070", "GRANT_RIGHT_060"),
    )

    # Fresh OS subprocess cold reopen comparing lineage & numeric bounds
    cold_out = cold_reopen_f6_custody_in_subprocess(
        store_dir=store_dir,
        receipt_hash=custody.content_hash,
        trusted_issuer="ISSUER_PYAT_F6_CUSTODIAN",
        minimum_active_epoch=5,
        expected_cut_id="CUT_2026_R18",
    )
    _must(cold_out["returncode"] == 0, f"Subprocess cold reopen failed: {cold_out}")
    _must(
        cold_out["lineage_digest"] == persisted["lineage_digest"]
        and cold_out["n9_world_reader_whole_target_ab_bounds"] == persisted["n9_validated_joint_bounds"],
        "Fresh subprocess reopen preserved exact lineage and numeric bounds for N9 world reader",
    )

    # Negative: stale grant / advanced epoch blocks reopen
    _must_raise(
        N9N10WHoldError,
        lambda: store_svc_b.reopen_f6_custody_for_n9_reader(
            receipt_hash=custody.content_hash,
            trusted_issuers=("ISSUER_PYAT_F6_CUSTODIAN",),
            minimum_active_epoch=6,
            expected_cut_id="CUT_2026_R18",
        ),
        "stale epoch blocks F6 reopen",
    )

    # Negative: missing body, altered ancestry & self-rehashed composition rejected by verify_f6_reuse_custody_receipt
    _must_raise(
        F6CompositionError,
        lambda: verify_f6_reuse_custody_receipt(
            receipt_payload_json=custody.payload_json,
            expected_receipt_hash=custody.content_hash,
            composition_body_json=None,
            trusted_issuers=("ISSUER_PYAT_F6_CUSTODIAN",),
            minimum_active_epoch=5,
            expected_cut_id="CUT_2026_R18",
            active_grant_refs=("GRANT_LEFT_070", "GRANT_RIGHT_060"),
            withdrawn_source_ids=(),
        ),
        "missing CAS body",
    )
    tampered_comp = json.loads(f6_rec.payload_json)
    tampered_comp["left_ancestry_fingerprint"] = "FORGED_ANCESTRY_REHASH"
    tampered_json = json.dumps(tampered_comp, sort_keys=True, separators=(",", ":"))
    _must_raise(
        F6CompositionError,
        lambda: verify_f6_reuse_custody_receipt(
            receipt_payload_json=custody.payload_json,
            expected_receipt_hash=custody.content_hash,
            composition_body_json=tampered_json,
            trusted_issuers=("ISSUER_PYAT_F6_CUSTODIAN",),
            minimum_active_epoch=5,
            expected_cut_id="CUT_2026_R18",
            active_grant_refs=("GRANT_LEFT_070", "GRANT_RIGHT_060"),
            withdrawn_source_ids=(),
        ),
        "altered ancestry / self-rehashed composition",
    )

    # Revoke right source on Service B -> blocks reopen & subprocess reopen on Service A sharing store_dir!
    rev_report = store_svc_b.revoke_f6_parent_source("F6_RIGHT_ADMIN_060")
    _must(custody.content_hash in rev_report["invalidated_f6_receipt_hashes"], "Revocation invalidated custody receipt")
    _must_raise(
        N9N10WHoldError,
        lambda: store_svc_a.reopen_f6_custody_for_n9_reader(
            receipt_hash=custody.content_hash,
            trusted_issuers=("ISSUER_PYAT_F6_CUSTODIAN",),
            minimum_active_epoch=5,
            expected_cut_id="CUT_2026_R18",
        ),
        "cross-service revocation blocks warm/store reopen",
    )
    cold_after_revoke = cold_reopen_f6_custody_in_subprocess(
        store_dir=store_dir,
        receipt_hash=custody.content_hash,
        trusted_issuer="ISSUER_PYAT_F6_CUSTODIAN",
        minimum_active_epoch=5,
        expected_cut_id="CUT_2026_R18",
    )
    _must(cold_after_revoke["returncode"] != 0, "Subprocess cold reopen must fail closed after source revocation")


# ============================================================================
# 9. T46 — F7 Comparable-Wave N8E Change Trio, Wave Swap & Publication Cutoffs
# ============================================================================
def _make_n8e_slice(source_id: str, period: str, count_1: int, count_2: int, *, wording: str = "Household economic situation") -> N8EWaveMeasurementSlice:
    return N8EWaveMeasurementSlice(
        source_id=source_id,
        survey="ASIANBAR_BENCH",
        wave_period=period,
        field_name="q_econ_appraisal",
        release_ref=_mk_ref("RELEASE", f"n8e-{source_id}"),
        source_universe_ref=_mk_ref("UNIVERSE", f"n8e-u-{source_id}"),
        construct="HOUSEHOLD_ECON_APPRAISAL",
        translation_language="zh",
        question_wording=wording,
        response_scale=(("1", "good"), ("2", "bad")),
        exposure_routing="ALL_ELIGIBLE",
        unit="RESPONDENT",
        estimand="RAW_SHARE",
        target_population="ADULTS_18_PLUS",
        sample_design_and_mode="FACE_TO_FACE",
        boundaries="TWN",
        total_wave_rows=count_1 + count_2 + 20,
        inapplicable_iap_rows=0,
        dk_rows=10,
        refused_or_no_answer_rows=5,
        skipped_on_web_or_special_rows=5,
        substantive_counts_by_code={"1": count_1, "2": count_2},
        design_uncertainty_halfwidth=Fraction(1, 50),
    )


def test_o9_09_t46_f7_comparable_wave_n8e_trio_order_swap_and_cutoffs() -> None:
    w_t0 = _make_n8e_slice("W4_2014", "2014", 150, 250)
    w_t1_chg = _make_n8e_slice("W5_2019", "2019", 250, 150)
    w_t1_stb = _make_n8e_slice("W5_2019_STB", "2019", 151, 249)
    w_t1_non = _make_n8e_slice("W5_2019_DRIFT", "2019", 220, 180, wording="Changed stimulus wording")

    dec_chg = N8ESourceComparabilityDecision(
        decision_id="DEC_W4_W5_CHG",
        issuer="HARMONIZER_TEMPORAL_BOARD",
        left_source_id="W4_2014",
        right_source_id="W5_2019",
        left_field_name="q_econ_appraisal",
        right_field_name="q_econ_appraisal",
        approved=True,
        stability_no_change_band=Fraction(3, 50),
        warrant="Exact instrument & frame equivalence",
    )
    r_chg = qualify_f7_comparable_wave_change(
        w_t0,
        w_t1_chg,
        decision=dec_chg,
        focus_code="1",
        publication_cutoff="2020-12-31",
        earlier_published_at="2015-06-01",
        later_published_at="2020-03-01",
        earlier_composition_shares={"URBAN": Fraction(3, 5), "RURAL": Fraction(2, 5)},
        later_composition_shares={"URBAN": Fraction(7, 10), "RURAL": Fraction(3, 10)},
        earlier_regime_tag="REGIME_A",
        later_regime_tag="REGIME_B",
    )
    dec_stb = N8ESourceComparabilityDecision(
        decision_id="DEC_W4_W5_STB",
        issuer="HARMONIZER_TEMPORAL_BOARD",
        left_source_id="W4_2014",
        right_source_id="W5_2019_STB",
        left_field_name="q_econ_appraisal",
        right_field_name="q_econ_appraisal",
        approved=True,
        stability_no_change_band=Fraction(3, 50),
        warrant="Exact instrument & frame equivalence",
    )
    r_stb = qualify_f7_comparable_wave_change(
        w_t0,
        w_t1_stb,
        decision=dec_stb,
        focus_code="1",
        publication_cutoff="2020-12-31",
        earlier_published_at="2015-06-01",
        later_published_at="2020-03-01",
    )
    dec_non = N8ESourceComparabilityDecision(
        decision_id="DEC_W4_W5_NON",
        issuer="HARMONIZER_TEMPORAL_BOARD",
        left_source_id="W4_2014",
        right_source_id="W5_2019_DRIFT",
        left_field_name="q_econ_appraisal",
        right_field_name="q_econ_appraisal",
        approved=True,
        warrant="Audit wording drift",
    )
    r_non = qualify_f7_comparable_wave_change(
        w_t0,
        w_t1_non,
        decision=dec_non,
        focus_code="1",
        publication_cutoff="2020-12-31",
        earlier_published_at="2015-06-01",
        later_published_at="2020-03-01",
    )

    trio = audit_crosswave_f7_trio(comparable_change=r_chg, stable_comparison=r_stb, noncomparable_pair=r_non)
    _must(trio["all_tracks_kept_distinct"] is True, "Attitude, composition & regime tracks kept distinct")
    _must(
        r_chg.material()["composition_change_track"]["status"] == "COMPOSITION_SHIFT_OBSERVED"
        and r_chg.material()["regime_change_track"]["institutional_authority_status"]
        == "SEPARATE_N8S_PRIMARY_RECORD_REQUIRED_NOT_INFERRED_FROM_N8E",
        "Composition and regime tracks preserved distinctly from attitude delta",
    )

    # Swap wave order -> exact sign reversal on delta_substantive_share
    dec_swapped = N8ESourceComparabilityDecision(
        decision_id="DEC_W5_W4_SWAP",
        issuer="HARMONIZER_TEMPORAL_BOARD",
        left_source_id="W5_2019",
        right_source_id="W4_2014",
        left_field_name="q_econ_appraisal",
        right_field_name="q_econ_appraisal",
        approved=True,
        stability_no_change_band=Fraction(3, 50),
        warrant="Swapped order anti-symmetry check",
    )
    r_swap = qualify_f7_comparable_wave_change(
        w_t1_chg,
        w_t0,
        decision=dec_swapped,
        focus_code="1",
        publication_cutoff="2020-12-31",
        earlier_published_at="2020-03-01",
        later_published_at="2015-06-01",
    )
    d_fwd = r_chg.material()["attitude_change_track"]["delta_substantive_share"]
    d_rev = r_swap.material()["attitude_change_track"]["delta_substantive_share"]
    _must(
        Fraction(d_fwd["numerator"], d_fwd["denominator"]) == -Fraction(d_rev["numerator"], d_rev["denominator"]),
        "Swapping wave order reverses N8E delta sign",
    )

    # Publication cutoff withholding
    r_cutoff = qualify_f7_comparable_wave_change(
        w_t0,
        w_t1_chg,
        decision=dec_chg,
        focus_code="1",
        publication_cutoff="2018-12-31",
        earlier_published_at="2015-06-01",
        later_published_at="2020-03-01",
    )
    _must(r_cutoff.material()["outcome"] == "WITHHELD_AFTER_PUBLICATION_CUTOFF", "Publication cutoff enforced")

    # Negatives: nearest-anchor substitution, pooled pseudo-panel, inferred personal history, test-only temporal authority
    _must_raise(
        F7HistoricalChangeError,
        lambda: qualify_f7_comparable_wave_change(
            w_t0, w_t1_chg, decision=dec_chg, focus_code="1",
            publication_cutoff="2020-12-31", earlier_published_at="2015", later_published_at="2020",
            attempt_nearest_anchor_substitution=True,
        ),
        "nearest-anchor substitution",
    )
    _must_raise(
        F7HistoricalChangeError,
        lambda: qualify_f7_comparable_wave_change(
            w_t0, w_t1_chg, decision=dec_chg, focus_code="1",
            publication_cutoff="2020-12-31", earlier_published_at="2015", later_published_at="2020",
            attempt_pooled_pseudo_panel=True,
        ),
        "pooled-wave pseudo-panel",
    )
    _must_raise(
        F7HistoricalChangeError,
        lambda: qualify_f7_comparable_wave_change(
            w_t0, w_t1_chg, decision=dec_chg, focus_code="1",
            publication_cutoff="2020-12-31", earlier_published_at="2015", later_published_at="2020",
            claim_individual_trajectory=True,
        ),
        "inferred personal history from repeated cross-section",
    )
    _must_raise(
        F7TestHelperAuthorityForbiddenError,
        lambda: N8ESourceComparabilityDecision(
            decision_id="BAD_TEST_AUTH",
            issuer="temporal_method_candidate",
            left_source_id="W4_2014",
            right_source_id="W5_2019",
            left_field_name="q_econ_appraisal",
            right_field_name="q_econ_appraisal",
            approved=True,
            warrant="Test helper forbidden",
        ),
        "test-only temporal authority",
    )


# ============================================================================
# 10. T47 — Structural Temporal Pressure, Bitemporal Separation & Anchor Shift
# ============================================================================
def test_o9_10_t47_structural_temporal_pressure_bitemporal_anchors_and_typed_gaps() -> None:
    ev_active = N8SDatedInstitutionalEvent(
        event_id="EV_LAB_REFORM_2018",
        relation_domain="control",
        territory_iso3="BEN",
        controller="MINISTRY_OF_LABOR",
        affected_bearers="FORMAL_AND_CONTRACT_WORKERS",
        event_order=1,
        effective_time="2018-01-01",
        known_at_time="2018-02-15",
        expiry_time="2023-01-01",
        persistence_state="EXPIRED",
        institutional_morphology="CONTINUING_CONTROLLER",
        exogenous_background="Statutory labor decree 2018-04",
        practical_alternatives_before=("UNREGISTERED_WORK",),
        practical_alternatives_after=("REGISTERED_FIXED_TERM", "UNREGISTERED_WORK"),
        evidence_records=("GAZETTE_2018_04",),
        measurement_only_rival_account="Reporting cadence shift rival retained",
        warrant="Primary official gazette",
    )
    ev_future_known = N8SDatedInstitutionalEvent(
        event_id="EV_RETRO_AUDIT_2019",
        relation_domain="burden",
        territory_iso3="BEN",
        controller="TAX_DIRECTORATE",
        affected_bearers="SMALL_TRADERS",
        event_order=2,
        effective_time="2019-01-01",
        known_at_time="2022-06-01",  # After knowledge_cutoff_time 2021-01-01!
        expiry_time=None,
        persistence_state="PERSISTENT",
        institutional_morphology="CONTINUING_CONTROLLER",
        exogenous_background="Retroactive tax circular published 2022",
        practical_alternatives_before=("FLAT_FEE",),
        practical_alternatives_after=("ITEMIZED_LEVY",),
        evidence_records=("CIRCULAR_2022_06",),
        measurement_only_rival_account="Survey awareness lag rival retained",
        warrant="Official tax circular",
    )

    fixed_covariates = {"gdp_per_capita_const": 1250, "cpi_index": 114}
    anchors_v1 = [
        {
            "anchor_id": "ANC_2018_A",
            "comparability_authorized": True,
            "comparability_authority_ref": "COMP_AUTH_A",
            "provenance_ref": "PROV_ANC_A",
            "window_start": "2018-01-01",
            "window_end": "2021-01-01",
            "known_at_time": "2019-01-01",
            "anchor_pressure": Fraction(1, 5),
        },
        {
            "anchor_id": "ANC_2018_B",
            "comparability_authorized": True,
            "comparability_authority_ref": "COMP_AUTH_B",
            "provenance_ref": "PROV_ANC_B",
            "window_start": "2018-06-01",
            "window_end": "2021-01-01",
            "known_at_time": "2019-06-01",
            "anchor_pressure": Fraction(3, 10),
        },
        {
            "anchor_id": "ANC_CTRL_2015",
            "comparability_authorized": True,
            "comparability_authority_ref": "COMP_AUTH_CTRL",
            "provenance_ref": "PROV_ANC_CTRL",
            "window_start": "2015-01-01",
            "window_end": "2017-01-01",
            "known_at_time": "2016-01-01",
            "anchor_pressure": Fraction(1, 10),
        },
    ]
    gaps = [{"gap_start": "2017-01-01", "gap_end": "2018-01-01", "gap_type": "SPARSE_UNOBSERVED_WINDOW"}]

    in_win_1 = bind_n8s_structural_temporal_pressure(
        institutional_events=(ev_active, ev_future_known),
        comparable_anchors=anchors_v1,
        sparse_v553_keys=("V553:BEN:LABOR:2018", "V553:BEN:LABOR:2020"),
        typed_gaps=gaps,
        country_year_covariates=fixed_covariates,
        query_event_time="2019-07-01",
        knowledge_cutoff_time="2021-01-01",
    )
    ctrl_out_1 = bind_n8s_structural_temporal_pressure(
        institutional_events=(ev_active, ev_future_known),
        comparable_anchors=anchors_v1,
        sparse_v553_keys=("V553:BEN:LABOR:2018", "V553:BEN:LABOR:2020"),
        typed_gaps=gaps,
        country_year_covariates=fixed_covariates,
        query_event_time="2016-06-01",
        knowledge_cutoff_time="2021-01-01",
    )

    # Alter two admissible in-window anchors while country-year covariates stay fixed!
    anchors_v2 = copy.deepcopy(anchors_v1)
    anchors_v2[0]["anchor_pressure"] = Fraction(2, 5)
    anchors_v2[1]["anchor_pressure"] = Fraction(1, 2)

    in_win_2 = bind_n8s_structural_temporal_pressure(
        institutional_events=(ev_active, ev_future_known),
        comparable_anchors=anchors_v2,
        sparse_v553_keys=("V553:BEN:LABOR:2018", "V553:BEN:LABOR:2020"),
        typed_gaps=gaps,
        country_year_covariates=fixed_covariates,
        query_event_time="2019-07-01",
        knowledge_cutoff_time="2021-01-01",
    )
    ctrl_out_2 = bind_n8s_structural_temporal_pressure(
        institutional_events=(ev_active, ev_future_known),
        comparable_anchors=anchors_v2,
        sparse_v553_keys=("V553:BEN:LABOR:2018", "V553:BEN:LABOR:2020"),
        typed_gaps=gaps,
        country_year_covariates=fixed_covariates,
        query_event_time="2016-06-01",
        knowledge_cutoff_time="2021-01-01",
    )
    _must(
        in_win_1.material()["applicable_structural_pressure"] != in_win_2.material()["applicable_structural_pressure"],
        "Altering 2 admissible anchors with fixed country-year covariates changes in-window structural result",
    )
    _must(
        ctrl_out_1.content_hash == ctrl_out_2.content_hash,
        "Control query outside altered anchor windows stays completely unchanged",
    )
    _must(
        in_win_1.material()["withheld_future_known_event_ids"] == ["EV_RETRO_AUDIT_2019"],
        "Event time separated from knowledge time (future-known event withheld)",
    )

    # Universal bitemporal sparse window pressure check
    u_win = bind_bitemporal_sparse_window_pressure(
        dated_institutional_events=(
            {"event_id": "E1", "effective_time": "2018", "known_at_time": "2018", "expiry_time": "2022", "provenance_id": "P1"},
        ),
        authorized_anchors=(
            {"anchor_id": "A1", "equivalence_authorized": True, "window_start": "2018", "window_end": "2021", "known_at_time": "2019", "pressure_num": 3, "pressure_den": 10},
        ),
        sparse_keys=("K_2018",),
        typed_gaps=(("2016", "2018", "SPARSE_GAP"),),
        evaluation_event_time="2019",
        epistemic_knowledge_cut="2020",
    )
    _must((u_win.net_window_pressure_num, u_win.net_window_pressure_den) == (3, 10), "Universal bitemporal pressure")

    # Negatives: missing comparability, heuristic pressure, future leakage, undocumented interpolation, attitude-shift-only institutional change
    unauth_anc = copy.deepcopy(anchors_v1)
    unauth_anc[0]["comparability_authorized"] = False
    _must_raise(
        F7HistoricalChangeError,
        lambda: bind_n8s_structural_temporal_pressure(
            institutional_events=(ev_active,),
            comparable_anchors=unauth_anc,
            sparse_v553_keys=("V553:1",),
            typed_gaps=gaps,
            country_year_covariates=fixed_covariates,
            query_event_time="2019-07-01",
            knowledge_cutoff_time="2021-01-01",
        ),
        "missing required anchor comparability",
    )
    _must_raise(
        F7HistoricalChangeError,
        lambda: bind_n8s_structural_temporal_pressure(
            institutional_events=(ev_active,),
            comparable_anchors=anchors_v1,
            sparse_v553_keys=("V553:1",),
            typed_gaps=gaps,
            country_year_covariates=fixed_covariates,
            query_event_time="2019-07-01",
            knowledge_cutoff_time="2021-01-01",
            allow_heuristic_pressure=True,
        ),
        "heuristic pressure",
    )
    _must_raise(
        F7HistoricalChangeError,
        lambda: bind_n8s_structural_temporal_pressure(
            institutional_events=(ev_active,),
            comparable_anchors=anchors_v1,
            sparse_v553_keys=("V553:1",),
            typed_gaps=gaps,
            country_year_covariates=fixed_covariates,
            query_event_time="2019-07-01",
            knowledge_cutoff_time="2021-01-01",
            allow_future_knowledge_leakage=True,
        ),
        "future knowledge leakage",
    )
    _must_raise(
        F7HistoricalChangeError,
        lambda: bind_n8s_structural_temporal_pressure(
            institutional_events=(ev_active,),
            comparable_anchors=anchors_v1,
            sparse_v553_keys=("V553:1",),
            typed_gaps=gaps,
            country_year_covariates=fixed_covariates,
            query_event_time="2019-07-01",
            knowledge_cutoff_time="2021-01-01",
            allow_undocumented_interpolation=True,
        ),
        "undocumented interpolation",
    )
    _must_raise(
        F7HistoricalChangeError,
        lambda: bind_n8s_structural_temporal_pressure(
            institutional_events=(ev_active,),
            comparable_anchors=anchors_v1,
            sparse_v553_keys=("V553:1",),
            typed_gaps=gaps,
            country_year_covariates=fixed_covariates,
            query_event_time="2019-07-01",
            knowledge_cutoff_time="2021-01-01",
            deduce_institutional_change_from_attitude_shift_only=True,
        ),
        "attitude-shift-only institutional change",
    )


# ============================================================================
# 11. T48 — Admit Measured Seeds into Structural V554 M1 (4 Readiness Modes)
# ============================================================================
def test_o9_11_t48_admit_measured_seeds_into_structural_v554_m1() -> None:
    # Build real StructuralTemporalPressureReceipt as predecessor V553 reader
    ev_n8s = N8SDatedInstitutionalEvent(
        event_id="EV_V553_SEED_2020",
        relation_domain="recognition",
        territory_iso3="BEN",
        controller="CIVIL_REGISTRY",
        affected_bearers="RURAL_HOUSEHOLDS",
        event_order=1,
        effective_time="2020-01-01",
        known_at_time="2020-03-01",
        expiry_time=None,
        persistence_state="PERSISTENT",
        institutional_morphology="CONTINUING_CONTROLLER",
        exogenous_background="Civil registry statute",
        practical_alternatives_before=("UNREGISTERED",),
        practical_alternatives_after=("REGISTERED_ID",),
        evidence_records=("STATUTE_2020_11",),
        measurement_only_rival_account="Enumeration coverage rival retained",
        warrant="Primary civil registry statute",
    )
    pred_v553 = bind_n8s_structural_temporal_pressure(
        institutional_events=(ev_n8s,),
        comparable_anchors=[
            {
                "anchor_id": "ANC_SEED_1",
                "comparability_authorized": True,
                "comparability_authority_ref": "COMP_SEED_1",
                "provenance_ref": "PROV_SEED_1",
                "window_start": "2020-01-01",
                "window_end": "2022-01-01",
                "known_at_time": "2020-04-01",
                "anchor_pressure": Fraction(1, 4),
            }
        ],
        sparse_v553_keys=("V553:BEN:REG:2020",),
        typed_gaps=[{"gap_start": "2018-01-01", "gap_end": "2020-01-01", "gap_type": "SPARSE_UNOBSERVED_WINDOW"}],
        country_year_covariates={},
        query_event_time="2020-06-01",
        knowledge_cutoff_time="2021-01-01",
    )

    rule_ref = {"id": "V554_RULE_M1_SEED", "version": "1.0.0", "hash": semantic_hash({"rule": "v554-m1"})}
    cand_a = {
        "candidate_object_id": "CAND_REL_ALIAS_1",
        "semantic_tag": "CIVIL_ID_MEDIATION",
        "scope_tag": "BEN_RURAL_2020",
        "effective_time_tag": "2020",
        "parent_authority_grade": "CERTIFIED_ADMITTED",
        "required_dependency_refs": ["DEP_FF02_01"],
        "source_genealogy_refs": ["GEN_SRC02_AFRO_R5", "GEN_STATUTE_2020_11"],
        "typed_gaps": [{"gap_start": "2018", "gap_end": "2020", "gap_type": "SPARSE_UNOBSERVED_WINDOW"}],
    }
    cand_b_dup = {
        **cand_a,
        "candidate_object_id": "CAND_REL_ALIAS_2",
        "source_genealogy_refs": ["GEN_SRC02_AFRO_R5", "GEN_ARCHIVE_WITNESS_02"],
    }

    # Test all 4 required readiness modes: READY, READY_WITH_GAPS, ANCHOR, LAWFUL_NONTEMPORAL
    for mode in (
        V553ReadinessToken.READY,
        V553ReadinessToken.READY_WITH_GAPS,
        V553ReadinessToken.ANCHOR,
        V553ReadinessToken.LAWFUL_NONTEMPORAL,
    ):
        is_temp = mode is not V553ReadinessToken.LAWFUL_NONTEMPORAL
        seed = admit_measured_relations_into_v554_m1(
            readiness_token=mode.value,
            governed_use_id=f"USE_{mode.name}",
            focal_proposition_ref="PROP_STRUCTURAL_CIVIL_ID",
            v554_rule_ref=rule_ref,
            relation_candidates=(cand_a, cand_b_dup),
            predecessor_v553_reader_ref=pred_v553.content_hash if is_temp else None,
        )
        _must(seed.evaluation.decision_state is M1DecisionState.ELIGIBLE, f"Mode {mode} must be ELIGIBLE")
        _must(len(seed.deduplicated_alias_refs) == 2 and len(seed.source_genealogy_refs) == 3, "Alias dedup + genealogy retention")
        consumed = consume_admitted_v554_structural_seed(
            admitted_seed=seed,
            predecessor_v553_receipt=pred_v553 if is_temp else None,
        )
        _must(consumed.material()["seed_consumed"] is True, f"Consumed seed for {mode}")

    # Negatives: country-year proxy, guessed readiness token, missing dependency, REVIEW_ONLY parent
    _must_raise(
        M1SeedAdmissionError,
        lambda: admit_measured_relations_into_v554_m1(
            readiness_token="GUESSED_FUZZY_READY_TOKEN",
            governed_use_id="USE_BAD_1",
            focal_proposition_ref="PROP_1",
            v554_rule_ref=rule_ref,
            relation_candidates=(cand_a,),
            predecessor_v553_reader_ref=pred_v553.content_hash,
        ),
        "guessed readiness token",
    )
    _must_raise(
        M1SeedAdmissionError,
        lambda: admit_measured_relations_into_v554_m1(
            readiness_token=V553ReadinessToken.READY.value,
            governed_use_id="USE_BAD_2",
            focal_proposition_ref="PROP_1",
            v554_rule_ref=rule_ref,
            relation_candidates=({**cand_a, "is_country_year_proxy": True},),
            predecessor_v553_reader_ref=pred_v553.content_hash,
        ),
        "country-year proxy",
    )
    _must_raise(
        M1SeedAdmissionError,
        lambda: admit_measured_relations_into_v554_m1(
            readiness_token=V553ReadinessToken.READY.value,
            governed_use_id="USE_BAD_3",
            focal_proposition_ref="PROP_1",
            v554_rule_ref=rule_ref,
            relation_candidates=({**cand_a, "required_dependency_refs": []},),
            predecessor_v553_reader_ref=pred_v553.content_hash,
        ),
        "missing dependency",
    )
    _must_raise(
        M1SeedAdmissionError,
        lambda: admit_measured_relations_into_v554_m1(
            readiness_token=V553ReadinessToken.READY.value,
            governed_use_id="USE_BAD_4",
            focal_proposition_ref="PROP_1",
            v554_rule_ref=rule_ref,
            relation_candidates=({**cand_a, "parent_authority_grade": "REVIEW_ONLY"},),
            predecessor_v553_reader_ref=pred_v553.content_hash,
        ),
        "REVIEW_ONLY parent",
    )


# ============================================================================
# 12. T69 — Observability, Silence, Held-Out Reference, Contradiction & B5 Invalidation
# ============================================================================
def _make_b5_subject(
    tag: str,
    *,
    det_ref: ExactRef,
    dep_refs: tuple[ExactRef, ...] = (),
) -> LearnedProductLifecycleSubject:
    auth = _mk_auth_ref(f"b5-subj-auth-{tag}")
    return LearnedProductLifecycleSubject(
        release_ref=_mk_ref("M2Release", f"rel-{tag}"),
        product_ref=_mk_ref("LearnedProduct", f"prod-{tag}"),
        product_family_ref=_mk_ref("ProductFamily", f"fam-{tag}"),
        producer_owner_ref=_mk_ref("ProducerOwner", "owner-t69"),
        producer_contract_ref=_mk_ref("ProducerContract", "contract-t69"),
        semantic_projection_hash=semantic_hash({"proj": tag}),
        authority_snapshot_refs=(auth,),
        direct_dependency_refs=dep_refs,
        determinant_refs=(det_ref,),
        determinant_set_hash=semantic_hash([det_ref.as_dict()]),
        replay_root_ref=_mk_ref("ReplayRoot", f"replay-{tag}"),
        selection_scope_ref=_mk_ref("SelectionScope", "scope-t69"),
        build_or_release_receipt_refs=(_mk_ref("ReleaseReceipt", f"rcpt-{tag}"),),
        producer_permission_ceiling_ref=_mk_ref("PermissionCeiling", "ceil-t69"),
    )


def test_o9_12_t69_observability_silence_heldout_contradiction_and_instrument_change(tmp_path: Path) -> None:
    discovery_rows = [
        {"respondent_id": f"D_MIN_{i}", "subgroup_id": "SG_HIDDEN_MINORITY", "claim_target": "PRESENT" if i < 4 else "ABSENT"}
        for i in range(10)
    ] + [
        {"respondent_id": f"D_NULL_{i}", "subgroup_id": "SG_CONFIRMED_NULL", "claim_target": "ABSENT"}
        for i in range(10)
    ]
    heldout_rows = [
        {"respondent_id": f"H_MIN_{i}", "subgroup_id": "SG_HIDDEN_MINORITY", "claim_target": "PRESENT" if i < 3 else "ABSENT"}
        for i in range(8)
    ] + [
        {"respondent_id": f"H_NULL_{i}", "subgroup_id": "SG_CONFIRMED_NULL", "claim_target": "ABSENT"}
        for i in range(8)
    ]
    specs = [
        {"subgroup_id": "SG_HIDDEN_MINORITY", "in_sampling_frame": True, "instrument_reaches": True, "route_open": True, "uncertainty_band": "EXACT_BINOMIAL_BAND"},
        {"subgroup_id": "SG_UNOBSERVABLE_NOMADIC", "in_sampling_frame": False, "instrument_reaches": True, "route_open": False, "uncertainty_band": "FRAME_EXCLUDED_UNKNOWN"},
        {"subgroup_id": "SG_CONFIRMED_NULL", "in_sampling_frame": True, "instrument_reaches": True, "route_open": True, "uncertainty_band": "EXACT_ZERO_IN_FRAME"},
    ]

    prior_j = VersionedSemanticJudgment(
        concept_id="CONCEPT_COOP_MUTUAL_AID",
        version=1,
        instrument_id="INST_V1_CLOSED_LIST",
        confidence_tier="HIGH_CONFIDENCE_V1",
        concept_scope=("FORMAL_REGISTERED_COOPS", "RURAL_MUTUAL_AID"),
        certified_by_external_authority=True,
        parent_version_digest=None,
        judgment_digest=digest(canonical({"v": 1})),
    )
    profiles = (
        SubpopulationReachabilityProfile("SG_HIDDEN_MINORITY", True, True, True, 4, 10, 80000),
        SubpopulationReachabilityProfile("SG_UNOBSERVABLE_NOMADIC", False, True, False, 0, 0, 1000000),
        SubpopulationReachabilityProfile("SG_CONFIRMED_NULL", True, True, True, 0, 10, 50000),
    )

    # Exercise via open live S04DynamicResearchSession!
    fx_dyn = build_synthetic_binary_estate_and_workload(
        tag="O9T69DYN",
        rows=[{"A": 1, "B": 0, "C": 1}, {"A": 0, "B": 1, "C": 0}],
        variables=("A", "B", "C"),
        estate_root=tmp_path / "o9_t69_dyn_estate",
        joint_targets=("A", "B", "C"),
        conditional_target="C",
        conditional_filters={"A": 1},
    )
    adm_dyn = fx_dyn["make_admission"]()
    with S04DynamicResearchSession(
        executor=adm_dyn._executor,
        sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION,
    ) as session:
        t69_bundle = session.evaluate_observability_and_contradiction(
            discovery_rows=discovery_rows,
            heldout_reference_rows=heldout_rows,
            subgroup_frame_specs=specs,
            target_axis="claim_target",
            positive_target_value="PRESENT",
            external_certifier_id="EXTERNAL_VALIDATION_PANEL_01",
            inquiry_plan_kwargs={
                "profiles": profiles,
                "prior_judgment": prior_j,
                "contradicting_entity": Entity("COHORT", "SG_HIDDEN_MINORITY"),
                "contradicting_predicate": "claim_target",
                "dependent_conclusion_ids": ("CONCL_NATIONAL_HOMOGENEITY_01",),
                "new_instrument_id": "INST_V2_OPEN_ROSTER",
                "revised_scope_on_instrument_change": ("FORMAL_REGISTERED_COOPS",),
                "revised_confidence_on_instrument_change": "REVISED_SCOPED_MODERATE_V2",
            },
        )

    obs_mat = t69_bundle["observability_receipt"].material()
    plan = t69_bundle["contradiction_followup_plan"]
    _must(
        obs_mat["subgroup_outcomes"]["SG_HIDDEN_MINORITY"]["classification"] == "HIDDEN_MINORITY_RECOVERED"
        and obs_mat["subgroup_outcomes"]["SG_UNOBSERVABLE_NOMADIC"]["classification"] == "UNOBSERVABLE_SUBGROUP_SILENCE"
        and obs_mat["subgroup_outcomes"]["SG_UNOBSERVABLE_NOMADIC"]["treated_as_absence"] is False
        and obs_mat["subgroup_outcomes"]["SG_CONFIRMED_NULL"]["classification"] == "CONFIRMED_NULL_OBSERVED_ZERO",
        "Hidden minority, unobservable silence, and confirmed null cleanly separated",
    )
    _must(
        plan.contradiction_detected is True
        and plan.followup_question is not None
        and plan.followup_question.kind == "CONTRADICTION_FOLLOWUP"
        and plan.prior_measurement_flagged_for_review is True
        and plan.invalidated_dependent_conclusion_ids == ("CONCL_NATIONAL_HOMOGENEITY_01",)
        and plan.next_semantic_judgment.version == 2
        and plan.next_semantic_judgment.confidence_tier == "REVISED_SCOPED_MODERATE_V2"
        and plan.next_semantic_judgment.concept_scope == ("FORMAL_REGISTERED_COOPS",),
        "Contradiction followup, prior measurement review, dependent invalidation & versioned instrument scope/confidence revision",
    )

    # Exercise real B5 LearnedProductLifecycleExecutor dependent invalidation on contradiction
    b5_exec = LearnedProductLifecycleExecutor()
    det_contradicted = _mk_ref("MeasurementDeterminant", "det-inst-v1")
    det_unrelated = _mk_ref("MeasurementDeterminant", "det-unrelated")
    subj_parent = _make_b5_subject("parent-meas", det_ref=det_contradicted)
    subj_dependent = _make_b5_subject("dependent-concl", det_ref=_mk_ref("MeasurementDeterminant", "det-child"), dep_refs=(subj_parent.release_ref,))
    subj_unrelated = _make_b5_subject("unrelated-concl", det_ref=det_unrelated)
    ev_auth = _mk_ref("LifecycleAuthority", "t69-b5-auth")
    ev_rule = _mk_ref("LifecycleRule", "t69-b5-rule")
    for s in (subj_parent, subj_dependent, subj_unrelated):
        b5_exec.stage_release(s)
        b5_exec.register_product(s.release_ref, event_authority_ref=ev_auth, event_rule_ref=ev_rule)

    b5_inv = invalidate_dependent_conclusions_on_contradiction(
        executor=b5_exec,
        contradicted_determinant_refs=(det_contradicted,),
        event_authority_ref=ev_auth,
        event_rule_ref=ev_rule,
        dependency_closure_receipt_ref=_mk_ref("ClosureReceipt", "t69-closure"),
        selection_attestation_ref=_mk_ref("SelectionAttestation", "t69-attest"),
        prior_semantic_judgment_version=1,
        prior_instrument_id="INST_V1_CLOSED_LIST",
        new_instrument_id="INST_V2_OPEN_ROSTER",
        prior_confidence_tier="HIGH_CONFIDENCE_V1",
        revised_confidence_tier="REVISED_SCOPED_MODERATE_V2",
        prior_concept_scope=("FORMAL_REGISTERED_COOPS", "RURAL_MUTUAL_AID"),
        revised_concept_scope=("FORMAL_REGISTERED_COOPS",),
    )
    inv_rel_ids = {r["object_id"] for r in b5_inv["versioned_semantic_judgment"]["invalidated_dependent_release_refs"]}
    _must(
        subj_parent.release_ref.object_id in inv_rel_ids
        and subj_dependent.release_ref.object_id in inv_rel_ids
        and subj_unrelated.release_ref.object_id not in inv_rel_ids,
        "B5 contradiction invalidates parent & dependent conclusion while preserving unrelated conclusion",
    )

    # Negatives: unavailable treated as absence, validation cohort used for hypothesis selection, self-certification, closed session
    _must_raise(
        AdaptiveDiscoveryError,
        lambda: evaluate_observability_and_heldout_discovery(
            discovery_rows=discovery_rows,
            heldout_reference_rows=heldout_rows,
            subgroup_frame_specs=specs,
            target_axis="claim_target",
            positive_target_value="PRESENT",
            treat_unavailable_as_absence=True,
        ),
        "unavailable treated as absence",
    )
    _must_raise(
        AdaptiveDiscoveryError,
        lambda: evaluate_observability_and_heldout_discovery(
            discovery_rows=discovery_rows,
            heldout_reference_rows=heldout_rows,
            subgroup_frame_specs=specs,
            target_axis="claim_target",
            positive_target_value="PRESENT",
            use_validation_cohort_for_hypothesis_selection=True,
        ),
        "validation cohort used to select hypothesis",
    )
    _must_raise(
        AdaptiveDiscoveryError,
        lambda: evaluate_observability_and_heldout_discovery(
            discovery_rows=discovery_rows,
            heldout_reference_rows=heldout_rows,
            subgroup_frame_specs=specs,
            target_axis="claim_target",
            positive_target_value="PRESENT",
            self_certify_generated_hypothesis=True,
        ),
        "generated hypothesis self-certification",
    )
    _must_raise(
        LearnedProductLifecycleError,
        lambda: invalidate_dependent_conclusions_on_contradiction(
            executor=b5_exec,
            contradicted_determinant_refs=(det_contradicted,),
            event_authority_ref=ev_auth,
            event_rule_ref=ev_rule,
            dependency_closure_receipt_ref=_mk_ref("ClosureReceipt", "t69-closure-2"),
            selection_attestation_ref=_mk_ref("SelectionAttestation", "t69-attest-2"),
            prior_instrument_id="INST_V1",
            new_instrument_id="INST_V2",
            prior_confidence_tier="SAME_CONF",
            revised_confidence_tier="SAME_CONF",
            prior_concept_scope=("SCOPE_A",),
            revised_concept_scope=("SCOPE_B",),
        ),
        "changed instrument failing to revise confidence",
    )
    closed_session = S04DynamicResearchSession(executor=adm_dyn._executor, sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION)
    _must_raise(
        S04DynamicResearchError,
        lambda: closed_session.evaluate_observability_and_contradiction(
            discovery_rows=discovery_rows,
            heldout_reference_rows=heldout_rows,
            subgroup_frame_specs=specs,
            target_axis="claim_target",
            positive_target_value="PRESENT",
            inquiry_plan_kwargs={},
        ),
        "closed session refusal on T69 entry",
    )


# ============================================================================
# 13. Rule 4 Live Call-Graph Proof Across All 22 Reconfigured Owners
# ============================================================================
def test_o9_13_rule4_live_call_graph_execution_across_all_order9_owners(tmp_path: Path) -> None:
    expected_callables = {
        "scope_ffx_and_historical_imports",
        "reconcile_ffp032_source_outcomes",
        "exercise_ffx_novel_followup_and_replay",
        "inventory_ilo_rds_93_bodies",
        "qualify_external_material_coordinate",
        "read_admitted_external_material_coordinates",
        "materialize_generalized_o08_position_space",
        "publish_and_replay_generalized_o08_position",
        "replay_generalized_o08_position_publication",
        "verify_orthogonal_space_separation",
        "qualify_ff02_material_and_causal_claim",
        "authorize_ff02_relation_for_n6",
        "consume_admitted_ff02_relation_at_n6",
        "evaluate_t40_seven_power_dimensions",
        "compose_orthogonal_power_modalities",
        "complementary_binary_bounds",
        "verify_complementary_binary_bounds_against_independent_table",
        "guard_f6_qsm_estimand_and_transport",
        "compose_qualified_independent_f6_inputs",
        "mint_f6_reuse_custody_receipt",
        "verify_f6_reuse_custody_receipt",
        "persist_f6_custody_receipt",
        "reopen_f6_custody_for_n9_reader",
        "revoke_f6_parent_source",
        "cold_reopen_f6_custody_in_subprocess",
        "guard_f7_wave_pair_comparability",
        "qualify_f7_comparable_wave_change",
        "audit_crosswave_f7_trio",
        "bind_n8s_structural_temporal_pressure",
        "bind_bitemporal_sparse_window_pressure",
        "admit_measured_relations_into_v554_m1",
        "consume_admitted_v554_structural_seed",
        "evaluate_reachability_and_contradiction_followup",
        "evaluate_observability_and_heldout_discovery",
        "invalidate_dependent_conclusions_on_contradiction",
        "evaluate_observability_and_contradiction",
    }
    observed: set[str] = set()

    def _profiler(frame: Any, event: str, arg: Any) -> None:
        if event == "call":
            cname = frame.f_code.co_name
            if cname in expected_callables:
                observed.add(cname)

    prev = sys.getprofile()
    sys.setprofile(_profiler)
    try:
        test_o9_02_t36_ffx_parity_16_ffif012d_ablations_and_ffp032_reconciliation()
        test_o9_03_t37_external_material_coordinates_93_ilo_rds_and_ras_hold(tmp_path / "t37")
        test_o9_04_t38_generalized_o08_objective_position_j04_use_and_orthogonal_spaces()
        test_o9_05_t39_ff02_material_causal_claims_and_n6_reader_publication()
        test_o9_06_t40_seven_distinct_power_dimensions_and_four_modalities()
        test_o9_07_t44_f6_independent_composition_q018_q020_bounds_and_transport()
        test_o9_08_t45_f6_cross_process_custody_subprocess_reopen_and_shared_revocation(tmp_path / "t45")
        # Also exercise guard_f7_wave_pair_comparability via a live SourceRelationResolver on T46
        from rawlsing_next.tests.test_pre553_source_relations import (
            BASE_EFFECTIVE as _BF_EFF,
            BASE_SCOPE as _BF_SCOPE,
            _authority as _mk_bf_auth,
        )
        u_e = _mk_ref("EmpiricalUniverse@1.0.0", "f7-u-e")
        u_l = _mk_ref("EmpiricalUniverse@1.0.0", "f7-u-l")
        snap_bf = _mk_bf_auth(
            "o9-f7-bf",
            "SOURCE_BACKFILL",
            "I07_BACKFILL",
            sources=(u_e, u_l),
            operation_scope=_BF_SCOPE,
            target_use="N8E_COMPARISON",
        )
        reg_bf = AuthorityRegistry((snap_bf,))
        res_bf = SourceRelationResolver(relations=(), authority_registry=reg_bf)
        _must_raise(
            SourceRelationAuthorizationError,
            lambda: guard_f7_wave_pair_comparability(res_bf, u_e, u_l, attempt_nearest_anchor_substitution=True),
            "guard_f7 nearest anchor refusal",
        )
        test_o9_09_t46_f7_comparable_wave_n8e_trio_order_swap_and_cutoffs()
        test_o9_10_t47_structural_temporal_pressure_bitemporal_anchors_and_typed_gaps()
        test_o9_11_t48_admit_measured_seeds_into_structural_v554_m1()
        test_o9_12_t69_observability_silence_heldout_contradiction_and_instrument_change(tmp_path / 't69')
    finally:
        sys.setprofile(prev)

    missing = sorted(expected_callables - observed)
    _must(not missing, f"Rule 4 call-graph violation: uncalled Order 9 functions/methods: {missing}")


# ============================================================================
# 14. Plan R8 Offline Validator, Negative Mutation Controls & Merkle Sync
# ============================================================================
def test_o9_14_plan_r8_synchronization_and_offline_validator_controls() -> None:
    pdir = _plan_dir()
    for seed, flags in (("5", ["-B"]), ("89", ["-B", "-O"])):
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": seed}
        vp = subprocess.run([sys.executable, *flags, "validate.py"], cwd=pdir, env=env, capture_output=True, text=True)
        _must(vp.returncode == 0 and "9 negative controls" in vp.stdout, f"validate.py seed={seed} failed: {vp.stderr}")

    np = subprocess.run(["node", "test_ui.js"], cwd=pdir, capture_output=True, text=True)
    _must(np.returncode == 0, f"node test_ui.js failed: {np.stderr}")

    plan = json.loads((pdir / "plan.json").read_text(encoding="utf-8"))
    meta = plan["metadata"]
    if "r8_order9_r18_pins" in meta:
        r8p = meta["r8_order9_r18_pins"]
        _must(len(r8p["order9_r18_executed_tasks_11"]) == 11, "Expected 11 Order-9 tasks in Plan R8")
        _must(len(r8p["cumulative_completed_tasks_45_of_75"]) == 45, "Expected 45/75 cumulative tasks in Plan R8")
        _must(
            r8p["order9_r18_reconfigured_owner_modules_22"] == list(ORDER9_RECONFIGURED_22_OWNERS),
            "22 Order-9 reconfigured owners mismatch in Plan R8",
        )
        _must(
            "SRC10" in r8p["certified_clean_waves_13"] and len(r8p["certified_clean_waves_13"]) == 13,
            "Expected 13/22 certified clean waves including SRC10 in Plan R8",
        )

        # Verify validate.py proof() actively rejects corrupted r8_order9_r18_pins (RVB-R16-10 standard!)
        tasks_map = {t["id"]: t for t in plan["tasks"]}
        cov = plan["coverage"]
        spec = importlib.util.spec_from_file_location("plan_validate_o9_mod", pdir / "validate.py")
        _must(spec is not None and spec.loader is not None, "failed to load validate.py spec")
        old_argv = list(sys.argv)
        sys.argv = [str(pdir / "validate.py"), str(pdir)]
        try:
            vmod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(vmod)
        finally:
            sys.argv = old_argv

        m_bad_merkle = copy.deepcopy(meta)
        m_bad_merkle["r8_order9_r18_pins"]["order9_r18_candidate_merkle_sha256"] = "0" * 64
        _must_raise(ValueError, lambda: vmod.proof(copy.deepcopy(tasks_map), copy.deepcopy(cov), m_bad_merkle), "corrupted r18 merkle")

        m_bad_waves = copy.deepcopy(meta)
        m_bad_waves["r8_order9_r18_pins"]["certified_clean_waves_13"] = ["SRC02"]
        _must_raise(ValueError, lambda: vmod.proof(copy.deepcopy(tasks_map), copy.deepcopy(cov), m_bad_waves), "corrupted 13 clean waves")

        m_bad_mods = copy.deepcopy(meta)
        m_bad_mods["r8_order9_r18_pins"]["order9_r18_reconfigured_owner_modules_22"] = ["dup.py"] * 22
        _must_raise(ValueError, lambda: vmod.proof(copy.deepcopy(tasks_map), copy.deepcopy(cov), m_bad_mods), "duplicate 22 modules")

    exp_merkle = os.environ.get("C3_EXPECTED_CANDIDATE_MERKLE", "").strip()
    if exp_merkle:
        for fn in ("plan.json", "FIRST_COMMISSION.md", "README.md", "IMPLEMENTATION_PLAN.md", "IMPLEMENTATION_PLAN.html"):
            _must(exp_merkle in (pdir / fn).read_text(encoding="utf-8"), f"{fn} missing Merkle {exp_merkle}")
