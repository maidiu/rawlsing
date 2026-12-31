"""Independent Hostile Reviewer B (C3 Adversarial Review & Two-Arm Proof) — Order 9 / R18 -> R19.

Covers AV-01 through AV-12 with ZERO ast.Assert statements so both
PYTHONHASHSEED=5 python3 -B and PYTHONHASHSEED=89 python3 -B -O execute 100% of checks.
"""
from __future__ import annotations

import ast
import hashlib
import importlib
import json
import operator
import os
import subprocess
import sys
import tempfile
import zipfile
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest


# ---------------------------------------------------------------------------
# Zero-ast.Assert check helpers (100% active under python3 -B -O)
# ---------------------------------------------------------------------------
def _must(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def _must_raise(exc_types: type[BaseException] | tuple[type[BaseException], ...], fn, msg: str) -> BaseException:
    try:
        fn()
    except exc_types as exc:
        return exc
    except BaseException as exc:
        raise AssertionError(f"{msg}: expected {exc_types}, got {type(exc).__name__}: {exc}") from exc
    raise AssertionError(f"{msg}: expected {exc_types}, but call succeeded without raising")


def _repo_root() -> Path:
    return Path(__file__).resolve().parent


def _sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ===========================================================================
# AV-01 — Anti-Duplication Call-Graph Veto, Order-5 AST Purity & Locks
# ===========================================================================
def test_av01_locks_ast_purity_universal_vocabulary_and_call_graph() -> None:
    root = _repo_root()
    # 1. Frozen cold weld and closed-actor boundary locks
    expected_locks = {
        "PYAT_OPERATOR_COLD_FF01_WELD.py": "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b",
        "authored_world_handoff.py": "43213f931df3a79fdc2cf7fdbe42063489fbc2af1ef91fd7bb595413198497e3",
        "relational_context.py": "be3f8fef14cdebc725b566292c1100bf24f636fc2d652d2456287e9127050587",
        "rawlsing_next/pre553_source_mapping_metadata.py": "e82b43b5d246d6876955cae157aa395368a764c4851af9b066967ec79b9097c1",
    }
    for rel, exp in expected_locks.items():
        got = _sha256_file(root / rel)
        _must(got == exp, f"AV-01 lock violation on {rel}: {got} != {exp}")

    # 2. _abi() lock check
    from rawlsing_next import _pre553_country_preparation
    _must(
        _pre553_country_preparation._abi() == "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432",
        "AV-01 _abi() digest drift",
    )

    # 3. Order-5 AST purity (0 Assert, 0 Div, 0 float literals, 0 coupled imports)
    order5_files = (
        "PYAT_C1_CONVERGENCE_GATE.py",
        "PYAT_F6_CROSS_SOURCE_COMPOSITION.py",
        "PYAT_F7_HISTORICAL_CHANGE.py",
        "PYAT_N9_N10W_WORLD_SERVICE.py",
        "PYAT_SEAM_PROPOSED_WIRE_V1.py",
    )
    coupled_mods = {
        "_test_only_gss_slice_fixture",
        "authored_world_handoff",
        "c175_material_world_preview",
        "construct_parent",
        "researchledger",
        "sorok_owner_dependency",
        "temporal_method_candidate",
        "um_sorok_organism",
        "um_sorok_organism_r3",
    }
    for rel in order5_files:
        tree = ast.parse((root / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            _must(not isinstance(node, ast.Assert), f"AV-01 ast.Assert forbidden in {rel}")
            _must(not isinstance(node, ast.Div), f"AV-01 ast.Div forbidden in {rel}")
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                raise AssertionError(f"AV-01 float literal forbidden in {rel}")
            if isinstance(node, ast.Import):
                for alias in node.names:
                    _must(alias.name.split(".")[0] not in coupled_mods, f"AV-01 coupled import {alias.name} in {rel}")
            if isinstance(node, ast.ImportFrom) and node.module:
                _must(node.module.split(".")[0] not in coupled_mods, f"AV-01 coupled import {node.module} in {rel}")

    # 4. UNIVERSAL_* domain-free vocabulary lock & zero ast.Assert
    univ_files = (
        "UNIVERSAL_ALIGNMENT.py",
        "UNIVERSAL_TRAJECTORY_STRUCTURE.py",
        "UNIVERSAL_CONCEPT_FORMATION.py",
        "UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION.py",
        "UNIVERSAL_INQUIRY_ENGINE.py",
    )
    forbidden_tokens = (
        "survey", "respondent", "questionnaire", "barometer",
        "world values", "arab", "i03", "s04", "country", "wave",
    )
    for rel in univ_files:
        src = (root / rel).read_text(encoding="utf-8")
        low = src.lower()
        for tok in forbidden_tokens:
            _must(tok not in low, f"AV-01 forbidden domain token {tok!r} in {rel}")
        tree = ast.parse(src)
        _must(not any(isinstance(n, ast.Assert) for n in ast.walk(tree)), f"AV-01 ast.Assert in {rel}")

    # 5. Zero ast.Assert in this Reviewer B court itself
    self_tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    _must(not any(isinstance(n, ast.Assert) for n in ast.walk(self_tree)), "AV-01 ast.Assert in Reviewer B court")

    # 6. Zero closed-actor / forbidden organism imports in sys.modules
    for mod_name in list(sys.modules):
        _must(not mod_name.startswith("um_sorok_organism"), f"AV-01 forbidden {mod_name} loaded")
        _must(mod_name != "temporal_method_candidate", "AV-01 temporal_method_candidate loaded")
        _must(mod_name != "authored_world_handoff", "AV-01 closed-actor authored_world_handoff loaded")


# ===========================================================================
# AV-02 — T36 FFX A/B/C Historical Disposition, Ablations & FFP032 Conservation
# ===========================================================================
def test_av02_t36_ffx_historical_disposition_and_ffp032_conservation() -> None:
    from rawlsing_next.field_forge_conditional_support import (
        FFIF012D_16_ABLATION_MASKS,
        FFXHistoricalDispositionReceipt,
        FieldForgeConditionalSupportError,
        scope_ffx_and_historical_imports,
    )
    from rawlsing_next.pre553_empirical_objects import ExactRef
    from rawlsing_next.pre553_s04_field_forge_v3_bridge import (
        EmpiricalSeamError,
        FFP032OutcomeReconciliationReceipt,
        reconcile_ffp032_source_outcomes,
    )
    from rawlsing_next.pre553_ff_prev3_possibility_navigation import (
        FFXFollowupNavigationReceipt,
        V3ContextNavigationError,
        exercise_ffx_novel_followup_and_replay,
    )

    # Tampered receipt construction must fail closed
    _must_raise(
        FieldForgeConditionalSupportError,
        lambda: FFXHistoricalDispositionReceipt('{"a":1}', "0" * 64),
        "AV-02 tampered FFXHistoricalDispositionReceipt hash",
    )
    _must_raise(
        EmpiricalSeamError,
        lambda: FFP032OutcomeReconciliationReceipt('{"a":1}', "0" * 64),
        "AV-02 tampered FFP032OutcomeReconciliationReceipt hash",
    )
    _must_raise(
        V3ContextNavigationError,
        lambda: FFXFollowupNavigationReceipt('{"a":1}', "0" * 64),
        "AV-02 tampered FFXFollowupNavigationReceipt hash",
    )

    ffx_cmp = {
        fam: {
            "current_reader_owner": "rawlsing_next.field_forge_conditional_support",
            "parity_disposition": "COVERED_BY_CURRENT_READER",
            "preserved_semantics": "exact_conditional_support",
        }
        for fam in ("FFX_A_CONFIGURATIONS", "FFX_B_LOCAL_GEOMETRY", "FFX_C_REDISTRIBUTION")
    }
    valid_hist = [
        {
            "historical_module": m,
            "has_unmet_behavior": False,
            "changes_first_read": False,
            "requested_action": "RETAIN_CURRENT_OWNER_NO_IMPORT",
            "modern_owner": "rawlsing_next.field_forge_conditional_support",
        }
        for m in ("GT12", "GT34", "GF1", "SDTF", "FIABC")
    ]

    # Green control
    ok_disp = scope_ffx_and_historical_imports(
        ffx_reader_comparisons=ffx_cmp,
        historical_candidates=valid_hist,
    )
    _must(ok_disp.material()["scalar_collapse_rejected"] is True, "AV-02 green disposition")
    # MappingProxyType immutability on material()
    _must_raise(TypeError, lambda: operator.setitem(ok_disp.material(), "x", 1), "AV-02 material() must be frozen")

    # RVB-R18-06a: Closed-actor / test-only modern_owner must be rejected
    closed_actor_hist = [dict(r) for r in valid_hist]
    closed_actor_hist[0]["modern_owner"] = "authored_world_handoff"
    _must_raise(
        FieldForgeConditionalSupportError,
        lambda: scope_ffx_and_historical_imports(
            ffx_reader_comparisons=ffx_cmp,
            historical_candidates=closed_actor_hist,
        ),
        "RVB-R18-06a closed-actor modern_owner must fail closed",
    )
    test_owner_hist = [dict(r) for r in valid_hist]
    test_owner_hist[1]["modern_owner"] = "test_fake_owner"
    _must_raise(
        FieldForgeConditionalSupportError,
        lambda: scope_ffx_and_historical_imports(
            ffx_reader_comparisons=ffx_cmp,
            historical_candidates=test_owner_hist,
        ),
        "RVB-R18-06a test-only modern_owner must fail closed",
    )

    # RVB-R18-06b: Non-empty ablation rows when select_ffif012d_ablations=False must not be silently dropped
    _must_raise(
        FieldForgeConditionalSupportError,
        lambda: scope_ffx_and_historical_imports(
            ffx_reader_comparisons=ffx_cmp,
            historical_candidates=valid_hist,
            select_ffif012d_ablations=False,
            ffif012d_ablation_rows=[{"ablation_mask": "0000", "retained_cell_count": 5, "first_read_digest": "a" * 64}],
        ),
        "RVB-R18-06b silent drop of ablation rows when unselected must fail closed",
    )

    # Incomplete ablations (< 16) and bool retained_cell_count must fail closed
    _must_raise(
        FieldForgeConditionalSupportError,
        lambda: scope_ffx_and_historical_imports(
            ffx_reader_comparisons=ffx_cmp,
            historical_candidates=valid_hist,
            select_ffif012d_ablations=True,
            ffif012d_ablation_rows=[
                {"ablation_mask": m, "retained_cell_count": 1, "first_read_digest": "a" * 64}
                for m in FFIF012D_16_ABLATION_MASKS[:15]
            ],
        ),
        "AV-02 15/16 ablations must fail closed",
    )

    # FFP032 bool-is-int & abstention collapse refusal
    src_ref = ExactRef("FFP032_SOURCE", "urn:rawlsing:ffp032:src", "b" * 64)
    items = (
        [{"item_id": f"p{i}", "outcome_class": "PERSISTENT", "source_receipt_hash": "b" * 64} for i in range(185)]
        + [{"item_id": f"r{i}", "outcome_class": "REVERSED", "source_receipt_hash": "b" * 64} for i in range(130)]
        + [{"item_id": f"z{i}", "outcome_class": "ZERO_OUTCOME", "source_receipt_hash": "b" * 64} for i in range(126)]
        + [{"item_id": f"a{i}", "outcome_class": "ABSTAINED", "source_receipt_hash": "b" * 64} for i in range(371)]
    )
    rec = reconcile_ffp032_source_outcomes(outcome_items=items, source_receipt_ref=src_ref)
    _must(rec.material()["abstained_held_separate_total"] == 371, "AV-02 FFP032 371 abstentions conserved")
    _must_raise(
        EmpiricalSeamError,
        lambda: reconcile_ffp032_source_outcomes(
            outcome_items=items, source_receipt_ref=src_ref, claimed_abstentions=True  # type: ignore[arg-type]
        ),
        "AV-02 bool claimed_abstentions must fail closed",
    )
    _must_raise(
        EmpiricalSeamError,
        lambda: reconcile_ffp032_source_outcomes(
            outcome_items=items, source_receipt_ref=src_ref, count_abstentions_as_zero=True
        ),
        "AV-02 abstention-to-zero collapse must fail closed",
    )

    # RVB-R18-06c: bool seed / min_context_n in exercise_ffx_novel_followup_and_replay
    _must_raise(
        V3ContextNavigationError,
        lambda: exercise_ffx_novel_followup_and_replay(
            reconciliation=rec,
            disposition=ok_disp,
            envelope=None,  # type: ignore[arg-type]
            external_pin=None,  # type: ignore[arg-type]
            baseline_starting_conditions={},
            novel_followup_steps=[("k", "v")],
            seed=True,  # type: ignore[arg-type]
        ),
        "RVB-R18-06c bool seed must fail closed",
    )


# ===========================================================================
# AV-03 — T37 External Material Coordinates, 93 ILO RDS Symlinks & RAS Hold
# ===========================================================================
def test_av03_t37_ilo_rds_symlinks_ras_smuggling_and_record_integrity(tmp_path: Path) -> None:
    from native_priority_readers import (
        ExternalMaterialCoordinateError,
        ILO_RDS_93_BODIES,
        QualifiedExternalCoordinateRecord,
        inventory_ilo_rds_93_bodies,
        qualify_external_material_coordinate,
    )
    from PYAT_CROSSWAVE_FIELD_HISTORY import read_admitted_external_material_coordinates

    # RVB-R18-01a: Symlinked 02_ILO_RDS directory traversal must fail closed
    outside = tmp_path / "outside_rds"
    outside.mkdir()
    (outside / f"{ILO_RDS_93_BODIES[0]}.rds").write_bytes(b"RDS_BODY")
    arch_symdir = tmp_path / "arch_symdir"
    arch_symdir.mkdir()
    (arch_symdir / "02_ILO_RDS").symlink_to(outside)
    _must_raise(
        ExternalMaterialCoordinateError,
        lambda: inventory_ilo_rds_93_bodies(archive_root=arch_symdir),
        "RVB-R18-01a symlinked 02_ILO_RDS directory traversal must fail closed",
    )

    # RVB-R18-01b: 0-byte .rds file must NOT be counted as present_on_disk
    arch_empty = tmp_path / "arch_empty"
    (arch_empty / "02_ILO_RDS").mkdir(parents=True)
    (arch_empty / "02_ILO_RDS" / f"{ILO_RDS_93_BODIES[0]}.rds").write_bytes(b"")
    (arch_empty / "02_ILO_RDS" / f"{ILO_RDS_93_BODIES[1]}.rds").write_bytes(b"NONEMPTY")
    inv_empty = inventory_ilo_rds_93_bodies(archive_root=arch_empty)
    _must(inv_empty["present_on_disk_count"] == 1, f"RVB-R18-01b 0-byte RDS counted as present: {inv_empty['present_on_disk_count']}")

    base_kw: dict[str, Any] = {
        "source_family": "WBL",
        "indicator_code": "wbl_01",
        "decoded_value": Fraction(3, 4),
        "reference_decoded_value": Fraction(3, 4),
        "unit": "ratio",
        "expected_unit": "ratio",
        "country_iso3": "USA",
        "expected_country_iso3": "USA",
        "population_scope": "adult_women",
        "institution_scope": "statutory_law",
        "place_scope": "USA_national",
        "valid_time": "2020-01-01",
        "publication_time": "2021-01-01",
        "as_of_time": "2022-01-01",
        "expiry_time": "2025-01-01",
        "rights_status": "RIGHTS_PROVEN_ADMISSIBLE",
        "provenance_sha256": "c" * 64,
        "dictionary_spec": {"indicator_code": "wbl_01", "unit": "ratio"},
        "decode_review_status": "HAND_CHECKED_REFERENCE_VERIFIED",
    }
    good_wbl = qualify_external_material_coordinate(**base_kw)
    # RVB-R18-01c: Deep immutability of metadata nested dict (Fraction value dict)
    _must_raise(
        TypeError,
        lambda: operator.setitem(good_wbl.metadata["value"], "numerator", 999),
        "RVB-R18-01c nested metadata dict must be deeply frozen",
    )

    # RVB-R18-01d: QualifiedExternalCoordinateRecord field-vs-payload spoofing must fail closed
    ras_hold = qualify_external_material_coordinate(
        **{**base_kw, "source_family": "RAS", "rights_status": "HELD", "allow_ras_hold_record": True}
    )
    _must_raise(
        ExternalMaterialCoordinateError,
        lambda: QualifiedExternalCoordinateRecord(
            source_family="EPR",
            indicator_code="SPOOF",
            admission_state="ADMITTED_EXTERNAL_COORDINATE",
            metadata={"country_iso3": "USA", "unit": "ratio", "valid_time": "2020-01-01",
                      "publication_time": "2021-01-01", "expiry_time": None,
                      "population_scope": "p", "institution_scope": "i", "place_scope": "USA", "value": 1},
            payload_json=ras_hold.payload_json,
            content_hash=ras_hold.content_hash,
        ),
        "RVB-R18-01d smuggled HELD RAS payload under ADMITTED_EXTERNAL_COORDINATE must fail closed",
    )

    # RVB-R18-01e: expiry_time == valid_time, bool reference_decoded_value, non-bool allow_ras_hold_record, RAS alias
    _must_raise(
        ExternalMaterialCoordinateError,
        lambda: qualify_external_material_coordinate(**{**base_kw, "expiry_time": "2020-01-01", "as_of_time": "2019-01-01"}),
        "RVB-R18-01e expiry_time <= valid_time must fail closed",
    )
    _must_raise(
        ExternalMaterialCoordinateError,
        lambda: qualify_external_material_coordinate(**{**base_kw, "decoded_value": 1, "reference_decoded_value": True}),
        "RVB-R18-01e bool reference_decoded_value (1 == True) must fail closed",
    )
    _must_raise(
        ExternalMaterialCoordinateError,
        lambda: qualify_external_material_coordinate(**{**base_kw, "source_family": "RAS", "rights_status": "HELD", "allow_ras_hold_record": 1}),
        "RVB-R18-01e non-bool allow_ras_hold_record must fail closed",
    )
    _must_raise(
        ExternalMaterialCoordinateError,
        lambda: qualify_external_material_coordinate(**{**base_kw, "source_family": "RAS_RELIGION_AND_STATE"}),
        "RVB-R18-01e RAS alias variant must be held",
    )

    # Duck-typed fake record refused at reader
    class _FakeRec:
        source_family = "WBL"
        indicator_code = "wbl_01"
        admission_state = "ADMITTED_EXTERNAL_COORDINATE"
        metadata = good_wbl.metadata
        content_hash = good_wbl.content_hash

    _must_raise(
        ExternalMaterialCoordinateError,
        lambda: read_admitted_external_material_coordinates(
            records=[_FakeRec()], expected_country_iso3="USA", as_of_time="2022-01-01"
        ),
        "AV-03 duck-typed coordinate record must fail closed",
    )


# ===========================================================================
# AV-04 — T38 Generalized O08 Objective Position & Orthogonal U05 Separation
# ===========================================================================
def test_av04_t38_o08_orthogonal_separation_and_j04_guard() -> None:
    from UNIVERSAL_ALIGNMENT import verify_orthogonal_space_separation
    from rawlsing_next.pre553_empirical_objects import ExactRef
    from rawlsing_next.prev3_objective_position_materializer import (
        O08GeneralizedPositionCoordinate,
        PositionMaterializerError,
        materialize_generalized_o08_position_space,
    )
    from rawlsing_next.prev3_objective_position_v557_v558_publication import (
        ObjectivePositionPublicationError,
        publish_and_replay_generalized_o08_position,
        replay_generalized_o08_position_publication,
    )

    # RVB-R18-02a: UNIVERSAL_ALIGNMENT overlapping axes and bool values must fail closed
    _must_raise(
        ValueError,
        lambda: verify_orthogonal_space_separation(
            structural_coordinates=(("EPR", "shared_axis", "val1"),),
            orientation_cloud=(("shared_axis", "val2"),),
        ),
        "RVB-R18-02a non-disjoint structural and orientation axes must fail closed",
    )
    _must_raise(
        ValueError,
        lambda: verify_orthogonal_space_separation(
            structural_coordinates=(("EPR", "tenure_axis", True),),
            orientation_cloud=(("other_axis", "v"),),
        ),
        "RVB-R18-02a bool structural coordinate value must fail closed",
    )
    _must_raise(
        ValueError,
        lambda: verify_orthogonal_space_separation(
            structural_coordinates=(("EPR", "tenure_axis", "high"),),
            orientation_cloud=(("", "v"),),
        ),
        "RVB-R18-02a empty orientation cloud key must fail closed",
    )

    # RVB-R18-02b: Attitude/disposition axis smuggling into O08 position space must fail closed
    src_ref = ExactRef("EXTERNAL_COORDINATE", "urn:rawlsing:ext:wbl:1", "d" * 64)
    _must_raise(
        PositionMaterializerError,
        lambda: materialize_generalized_o08_position_space(
            o08_grain="O08_HOUSEHOLD_UNIT",
            respondent_role="PRIMARY_EARNER_RESPONDENT",
            household_role="WAGE_DEPENDENT_HOUSEHOLD",
            observation_time="2020-01-01",
            position_sources=[{
                "source_id": "s1",
                "coordinate_axis": "attitude_trust_index",
                "coordinate_value": "high",
                "valid_time": "2020-01-01",
                "source_ref": src_ref,
            }],
            attitude_disposition_cloud={"attitude_trust_index": "high"},
        ),
        "RVB-R18-02b attitude/disposition axis smuggled into O08 position coordinates must fail closed",
    )

    # RVB-R18-02c: O08GeneralizedPositionCoordinate direct construction validation
    _must_raise(
        PositionMaterializerError,
        lambda: O08GeneralizedPositionCoordinate("s1", "disposition_cloud_axis", "x", "2020", src_ref),
        "RVB-R18-02c direct O08GeneralizedPositionCoordinate attitude/disposition axis must fail closed",
    )

    # Green control + publication replay tamper detection
    b1 = materialize_generalized_o08_position_space(
        o08_grain="O08_HOUSEHOLD_UNIT",
        respondent_role="PRIMARY_EARNER_RESPONDENT",
        household_role="WAGE_DEPENDENT_HOUSEHOLD",
        observation_time="2020-01-01",
        position_sources=[{
            "source_id": "s1",
            "coordinate_axis": "statutory_tenure_tier",
            "coordinate_value": "formal_wage",
            "valid_time": "2020-01-01",
            "source_ref": src_ref,
        }],
        attitude_disposition_cloud={"civic_trust": "low"},
    )
    b2 = materialize_generalized_o08_position_space(
        o08_grain="O08_HOUSEHOLD_UNIT",
        respondent_role="PRIMARY_EARNER_RESPONDENT",
        household_role="WAGE_DEPENDENT_HOUSEHOLD",
        observation_time="2020-01-01",
        position_sources=[{
            "source_id": "s1",
            "coordinate_axis": "statutory_tenure_tier",
            "coordinate_value": "formal_wage",
            "valid_time": "2020-01-01",
            "source_ref": src_ref,
        }],
        attitude_disposition_cloud={"civic_trust": "high"},
    )
    _must(b1.position_space_hash == b2.position_space_hash, "AV-04 disposition mutation must not perturb position_space_hash")
    pub1 = publish_and_replay_generalized_o08_position(b1)
    _must_raise(
        ObjectivePositionPublicationError,
        lambda: replay_generalized_o08_position_publication(b2, pub1),
        "AV-04 publication replay against altered bundle must fail closed",
    )


# ===========================================================================
# AV-05 — T39 FF02 Material vs. Causal Qualification & N6 Applicability Gate
# ===========================================================================
def test_av05_t39_ff02_causal_qualification_and_n6_gate() -> None:
    from rawlsing_next.field_forge_observed_research import (
        ObservedResearchError,
        qualify_ff02_material_and_causal_claim,
    )
    from rawlsing_next.pre553_service_source_applicability import (
        ServiceSourceApplicabilityError,
        consume_admitted_ff02_relation_at_n6,
    )

    base = dict(
        relation_id="rel_t39",
        author_id="alice_author",
        observed_distribution={"A": 12, "B": 8},
        route_effects={"r1": "pos"},
        sanction_power={"s1": "moderate"},
        uncertainty_interval={"lo": "1/5", "hi": "4/5"},
        material_evidence={"material_source_ref": "mat_ref_1"},
        institutional_evidence={"institutional_provenance_ref": "inst_ref_1"},
    )

    # RVB-R18-07a: association_only=1 / based_on_association_only=1 non-bool bypass must fail closed
    _must_raise(
        ObservedResearchError,
        lambda: qualify_ff02_material_and_causal_claim(
            **base,
            modeled_mechanism_evidence={"association_only": 1, "mech": "m1"},
            competent_causal_decision={
                "issuer_id": "ext_causal_board",
                "issuer_role": "COMPETENT_EXTERNAL_CAUSAL_AUTHORITY",
                "based_on_association_only": 1,
                "approved_strong_causal": True,
            },
            requested_use_mode="STRONG_CAUSAL",
        ),
        "RVB-R18-07a non-bool association_only=1 bypass must fail closed",
    )

    # RVB-R18-07b: bare str diagnosed_ambiguities must fail closed
    _must_raise(
        ObservedResearchError,
        lambda: qualify_ff02_material_and_causal_claim(**base, diagnosed_ambiguities="unobserved_confounder"),
        "RVB-R18-07b bare str diagnosed_ambiguities must fail closed",
    )

    # RVB-R18-07c: case-variant author self-issuance must fail closed
    _must_raise(
        ObservedResearchError,
        lambda: qualify_ff02_material_and_causal_claim(
            **base,
            modeled_mechanism_evidence={"association_only": False, "mech": "m1"},
            competent_causal_decision={
                "issuer_id": "ALICE_AUTHOR",
                "issuer_role": "COMPETENT_EXTERNAL_CAUSAL_AUTHORITY",
                "based_on_association_only": False,
                "approved_strong_causal": True,
            },
            requested_use_mode="STRONG_CAUSAL",
        ),
        "RVB-R18-07c case-variant author self-issuance must fail closed",
    )

    # Mechanism removal conserves descriptive support verbatim while downgrading causal tier
    p_full = qualify_ff02_material_and_causal_claim(
        **base,
        modeled_mechanism_evidence={"association_only": False, "mech": "m1"},
        competent_causal_decision={
            "issuer_id": "ext_causal_board",
            "issuer_role": "COMPETENT_EXTERNAL_CAUSAL_AUTHORITY",
            "based_on_association_only": False,
            "approved_strong_causal": True,
        },
        requested_use_mode="AUTO_QUALIFY_MAX_WARRANTED",
    )
    p_desc = qualify_ff02_material_and_causal_claim(**base, requested_use_mode="AUTO_QUALIFY_MAX_WARRANTED")
    _must(p_full.material()["admitted_claim_tier"] == "STRONG_CAUSAL_ADMITTED", "AV-05 full strong causal")
    _must(p_desc.material()["admitted_claim_tier"] == "DESCRIPTIVE_SUPPORT_ONLY", "AV-05 downgraded without mechanism")
    _must(
        p_full.material()["descriptive_support_digest"] == p_desc.material()["descriptive_support_digest"],
        "AV-05 descriptive support digest must be conserved verbatim on mechanism removal",
    )

    # Duck-typed publication receipt refused at N6
    _must_raise(
        ServiceSourceApplicabilityError,
        lambda: consume_admitted_ff02_relation_at_n6(
            publication_receipt=object(),
            applicability_receipt=object(),  # type: ignore[arg-type]
            n6_reader_service_id="svc_n6",
        ),
        "AV-05 duck-typed publication receipt must fail closed at N6",
    )


# ===========================================================================
# AV-06 — T40 7 Power Dimensions & 4 Orthogonal Modalities Without Hegemony
# ===========================================================================
def test_av06_t40_seven_power_dimensions_and_four_modalities() -> None:
    from PYAT_CROSSWAVE_FIELD_HISTORY import (
        CrossWaveFieldHistoryError,
        ScalarHegemonyBanError,
        T40_RELATIONAL_MODALITIES,
        T40_SEVEN_POWER_DIMENSIONS,
        evaluate_t40_seven_power_dimensions,
    )
    from UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION import (
        FOUR_RELATIONAL_MODALITIES,
        MultiAxisPowerRelationProfile,
        compose_orthogonal_power_modalities,
    )

    mods = {m: {"status": "OBSERVED", "mechanism_note": f"note_{m}", "trace_ref": f"tr_{m}"} for m in T40_RELATIONAL_MODALITIES}
    dims = {
        "prevalence": {"value": "moderate", "authority_trace_ref": "auth_1", "contradictory_evidence": ["c1", "c2"]},
        "cross_position_reach": None,
    }
    prof = evaluate_t40_seven_power_dimensions(dimension_inputs=dims, relational_modalities=mods)
    mat = prof.material()
    _must(mat["dimensions"]["prevalence"]["state"] == "AUTHORIZED_CONTESTED", "AV-06 contested dimension")
    _must(mat["dimensions"]["cross_position_reach"]["state"] == "EXPLICIT_UNKNOWN", "AV-06 unknown dimension")

    # RVB-R18-08a: bool/float value and truthy non-bool missing_as_zero=1 must fail closed
    _must_raise(
        CrossWaveFieldHistoryError,
        lambda: evaluate_t40_seven_power_dimensions(
            dimension_inputs={"prevalence": {"value": True, "authority_trace_ref": "auth_1"}},
            relational_modalities=mods,
        ),
        "RVB-R18-08a bool value in T40 dimension must fail closed",
    )
    _must_raise(
        CrossWaveFieldHistoryError,
        lambda: evaluate_t40_seven_power_dimensions(
            dimension_inputs={"prevalence": {"value": 0.5, "authority_trace_ref": "auth_1"}},
            relational_modalities=mods,
        ),
        "RVB-R18-08a float value in T40 dimension must fail closed",
    )
    _must_raise(
        CrossWaveFieldHistoryError,
        lambda: evaluate_t40_seven_power_dimensions(
            dimension_inputs={"prevalence": {"value": "hi", "authority_trace_ref": "auth_1", "missing_as_zero": 1}},
            relational_modalities=mods,
        ),
        "RVB-R18-08a non-bool missing_as_zero=1 must fail closed",
    )

    # RVB-R18-08b: UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION bool/float & CONTRADICTED state & anti-tamper
    u_mods = {m: "OBSERVED" for m in FOUR_RELATIONAL_MODALITIES}
    _must_raise(
        ValueError,
        lambda: compose_orthogonal_power_modalities(seven_axes={"prevalence": True}, modalities=u_mods),
        "RVB-R18-08b bool axis value must fail closed",
    )
    _must_raise(
        ValueError,
        lambda: compose_orthogonal_power_modalities(seven_axes={"prevalence": 0.75}, modalities=u_mods),
        "RVB-R18-08b float axis value must fail closed",
    )
    u_prof = compose_orthogonal_power_modalities(
        seven_axes={"prevalence": "mid", "centrality": None},
        modalities=u_mods,
        contradictions=[("prevalence", "w1", "w2")],
    )
    state_by_ax = {ax: st for ax, st, _ in u_prof.axis_states}
    _must(state_by_ax["prevalence"] == "CONTRADICTED", f"RVB-R18-08b contradicted axis must be CONTRADICTED, got {state_by_ax['prevalence']}")
    _must(state_by_ax["centrality"] == "EXPLICIT_UNKNOWN", "AV-06 universal unknown preserved")

    _must_raise(
        ValueError,
        lambda: MultiAxisPowerRelationProfile(
            axis_states=u_prof.axis_states,
            modality_states=u_prof.modality_states,
            retained_contradictions=u_prof.retained_contradictions,
            authorized_orientation_links=u_prof.authorized_orientation_links,
            scalar_hegemony_value=0.9,  # type: ignore[arg-type]
            profile_digest="0" * 64,
        ),
        "RVB-R18-08b forged scalar_hegemony_value / profile_digest must fail closed",
    )


# ===========================================================================
# AV-07 — T44 Q018/Q020 Fréchet Lattice Parity & F6 Uncovered-Mass Separation
# ===========================================================================
def test_av07_t44_frechet_crease_soundness_and_f6_independence() -> None:
    from rawlsing_next.pre553_s04_partially_identified_repertoire import (
        PartialIdentificationError,
        complementary_binary_bounds,
        verify_complementary_binary_bounds_against_independent_table,
    )

    # RVB-R18-03: Mathematical soundness on a = b crease: p_a = [0, 1/2], p_b = 1/4
    # Feasible point (a=1/4, b=1/4, x=1/4) -> P(B|A)=1/1 and disagreement=0 (may_be_undefined=True)!
    b = complementary_binary_bounds((Fraction(0, 1), Fraction(1, 2)), Fraction(1, 4))
    b_given_a_hi = b["covered_B_GIVEN_A"]["interval"]["upper"]
    _must(
        (b_given_a_hi["numerator"], b_given_a_hi["denominator"]) == (1, 1),
        f"RVB-R18-03 unsound P(B|A) upper bound on a=b crease: got {b_given_a_hi}, expected 1/1",
    )
    _must(
        b["covered_A_ONLY_GIVEN_DISAGREEMENT"]["may_be_undefined"] is True,
        "RVB-R18-03 unsound may_be_undefined=False when a=b=1/4, x=1/4 yields zero disagreement",
    )

    # Symmetric crease: p_a = 1/4, p_b = [0, 1/2] -> P(A|B) upper bound must be 1/1
    b_sym = complementary_binary_bounds(Fraction(1, 4), (Fraction(0, 1), Fraction(1, 2)))
    a_given_b_hi = b_sym["covered_A_GIVEN_B"]["interval"]["upper"]
    _must(
        (a_given_b_hi["numerator"], a_given_b_hi["denominator"]) == (1, 1),
        f"RVB-R18-03 unsound P(A|B) upper bound on symmetric crease: got {a_given_b_hi}, expected 1/1",
    )

    # Lattice parity verification
    lat = verify_complementary_binary_bounds_against_independent_table(
        (Fraction(0, 1), Fraction(1, 2)), Fraction(1, 4), grid_n=8
    )
    _must(lat["exact_parity_verified"] is True, "AV-07 lattice parity verified")

    # Degenerate marginals, impossible intersection, float/bool refusal
    b_zero = complementary_binary_bounds(Fraction(0, 1), Fraction(0, 1))
    _must(b_zero["covered_B_GIVEN_A"]["defined"] is False, "AV-07 P(A)=0 undefined conditional")
    _must_raise(
        PartialIdentificationError,
        lambda: complementary_binary_bounds(Fraction(3, 4), Fraction(3, 4), impossible_joint_upper_cap=Fraction(1, 4)),
        "AV-07 impossible intersection must fail closed",
    )
    _must_raise(
        PartialIdentificationError,
        lambda: complementary_binary_bounds(0.5, Fraction(1, 2)),  # type: ignore[arg-type]
        "AV-07 float input must fail closed",
    )


# ===========================================================================
# AV-08 — T45 F6 Custody, Cold Reopen Without Regeneration & Symlink Safety
# ===========================================================================
def test_av08_t45_f6_custody_symlinks_corrupt_json_and_revocation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import PYAT_F6_CROSS_SOURCE_COMPOSITION as f6_mod
    from PYAT_F6_CROSS_SOURCE_COMPOSITION import (
        F6SourceContribution,
        compose_qualified_independent_f6_inputs,
        mint_f6_reuse_custody_receipt,
    )
    from PYAT_N9_N10W_WORLD_SERVICE import (
        N9N10WHoldError,
        N9N10WValidationError,
        VersionedPYATDecisionStore,
        cold_reopen_f6_custody_in_subprocess,
    )
    from rawlsing_next.pre553_empirical_objects import ExactRef

    # RVB-R18-04a: Symlinked f6_custody directory must fail closed with N9N10WValidationError/HoldError
    store_sym = VersionedPYATDecisionStore(tmp_path / "store_sym")
    outside = tmp_path / "outside_f6"
    outside.mkdir()
    fake_h = "a" * 64
    (outside / f"receipt__{fake_h}.json").write_text("{}", encoding="utf-8")
    (outside / f"meta__{fake_h}.json").write_text("{}", encoding="utf-8")
    (tmp_path / "store_sym" / "f6_custody").symlink_to(outside)
    _must_raise(
        (N9N10WHoldError, N9N10WValidationError),
        lambda: store_sym.reopen_f6_custody_for_n9_reader(
            receipt_hash=fake_h, trusted_issuers=("iss_1",), minimum_active_epoch=1, expected_cut_id="cut_1"
        ),
        "RVB-R18-04a symlinked f6_custody directory must fail closed",
    )

    # RVB-R18-04b: Symlinked store_dir passed to cold_reopen_f6_custody_in_subprocess must fail closed
    real_store_dir = tmp_path / "real_store"
    real_store_dir.mkdir()
    sym_store_dir = tmp_path / "sym_store_link"
    sym_store_dir.symlink_to(real_store_dir)
    _must_raise(
        (N9N10WHoldError, N9N10WValidationError, ValueError),
        lambda: cold_reopen_f6_custody_in_subprocess(
            store_dir=sym_store_dir,
            receipt_hash=fake_h,
            trusted_issuer="iss_1",
            minimum_active_epoch=1,
            expected_cut_id="cut_1",
        ),
        "RVB-R18-04b symlinked store_dir in cold_reopen_f6_custody_in_subprocess must fail closed",
    )

    # Build a real F6 custody receipt, persist, test cold reopen with regeneration disabled, corrupt 1 byte, and revoke
    left = F6SourceContribution(
        source_id="SRC_LEFT_R18",
        survey="WVS",
        proposition_name="prop_a",
        release_ref=ExactRef("RELEASE", "urn:pyat:rel:left", "1" * 64),
        source_universe_ref=ExactRef("SOURCE_UNIVERSE", "urn:pyat:univ:left", "2" * 64),
        target_population="adults_18_plus",
        territory_iso3="USA",
        period="2020",
        unit="adult",
        frame_description="national_probability_frame_left",
        eligible_raw_n=500,
        event_raw_n=300,
        correspondence_warrant="harmonized_left_warrant",
        ancestry_fingerprint="ancestry_left_distinct_01",
    )
    right = F6SourceContribution(
        source_id="SRC_RIGHT_R18",
        survey="GSS",
        proposition_name="prop_b",
        release_ref=ExactRef("RELEASE", "urn:pyat:rel:right", "3" * 64),
        source_universe_ref=ExactRef("SOURCE_UNIVERSE", "urn:pyat:univ:right", "4" * 64),
        target_population="adults_18_plus",
        territory_iso3="USA",
        period="2020",
        unit="adult",
        frame_description="national_probability_frame_right",
        eligible_raw_n=600,
        event_raw_n=240,
        correspondence_warrant="harmonized_right_warrant",
        ancestry_fingerprint="ancestry_right_distinct_02",
    )
    q_comp = compose_qualified_independent_f6_inputs(
        left,
        right,
        target_construct="joint_civic_index",
        common_target_population="adults_18_plus",
        common_territory_iso3="USA",
        common_period="2020",
        common_unit="adult",
        common_target_warrant="warrant_exact_1",
        qsm_decision={"decision_id": "qsm_1", "approved": True},
        estimand_decision={"decision_id": "est_1", "approved": True},
        transport_decision={"decision_id": "tr_1", "approved": True, "certified_transport_scope": "USA_2020_ADULT"},
        requested_inference_scope="USA_2020_ADULT",
    )
    custody = mint_f6_reuse_custody_receipt(
        qualified_composition=q_comp,
        trusted_issuer_id="issuer_main",
        authority_epoch=3,
        cut_id="CUT_2026_Q4",
        parent_grant_refs=("grant_L", "grant_R"),
    )

    store_a = VersionedPYATDecisionStore(tmp_path / "shared_store")
    store_a.persist_f6_custody_receipt(
        custody_receipt=custody,
        qualified_composition=q_comp,
        trusted_issuers=("issuer_main",),
        current_epoch=3,
        expected_cut_id="CUT_2026_Q4",
        active_grant_refs=("grant_L", "grant_R"),
    )

    # Cold reopen in fresh store with compose_f6_heterogeneous_sources disabled
    monkeypatch.setattr(
        f6_mod,
        "compose_f6_heterogeneous_sources",
        lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("REGENERATION_FORBIDDEN")),
    )
    store_b = VersionedPYATDecisionStore(tmp_path / "shared_store")
    reopened = store_b.reopen_f6_custody_for_n9_reader(
        receipt_hash=custody.content_hash,
        trusted_issuers=("issuer_main",),
        minimum_active_epoch=3,
        expected_cut_id="CUT_2026_Q4",
    )
    _must(reopened["mode"] == "REUSE_WITHOUT_REGENERATION_VERIFIED", "AV-08 reopen without regeneration")

    # Fresh OS subprocess cold reopen
    sub_ok = cold_reopen_f6_custody_in_subprocess(
        store_dir=tmp_path / "shared_store",
        receipt_hash=custody.content_hash,
        trusted_issuer="issuer_main",
        minimum_active_epoch=3,
        expected_cut_id="CUT_2026_Q4",
    )
    _must(sub_ok["returncode"] == 0, f"AV-08 subprocess cold reopen failed: {sub_ok}")

    # RVB-R18-04c: Corrupt 1 byte of persisted receipt JSON -> must raise N9N10WHoldError (not raw JSONDecodeError!)
    r_file = tmp_path / "shared_store" / "f6_custody" / f"receipt__{custody.content_hash}.json"
    orig_bytes = r_file.read_bytes()
    r_file.write_bytes(b"!" + orig_bytes[1:])
    _must_raise(
        N9N10WHoldError,
        lambda: store_b.reopen_f6_custody_for_n9_reader(
            receipt_hash=custody.content_hash,
            trusted_issuers=("issuer_main",),
            minimum_active_epoch=3,
            expected_cut_id="CUT_2026_Q4",
        ),
        "RVB-R18-04c 1-byte corrupt receipt JSON must raise fail-closed N9N10WHoldError",
    )
    sub_bad = cold_reopen_f6_custody_in_subprocess(
        store_dir=tmp_path / "shared_store",
        receipt_hash=custody.content_hash,
        trusted_issuer="issuer_main",
        minimum_active_epoch=3,
        expected_cut_id="CUT_2026_Q4",
    )
    _must(sub_bad["returncode"] == 2, f"RVB-R18-04c subprocess must exit cleanly with rc=2 on corrupt JSON, got {sub_bad}")
    r_file.write_bytes(orig_bytes)

    # Parent-source revocation across shared-store reopen + subprocess
    store_a.revoke_f6_parent_source("SRC_LEFT_R18")
    store_c = VersionedPYATDecisionStore(tmp_path / "shared_store")
    _must_raise(
        N9N10WHoldError,
        lambda: store_c.reopen_f6_custody_for_n9_reader(
            receipt_hash=custody.content_hash,
            trusted_issuers=("issuer_main",),
            minimum_active_epoch=3,
            expected_cut_id="CUT_2026_Q4",
        ),
        "AV-08 parent revocation must block fresh store reopen",
    )
    sub_rev = cold_reopen_f6_custody_in_subprocess(
        store_dir=tmp_path / "shared_store",
        receipt_hash=custody.content_hash,
        trusted_issuer="issuer_main",
        minimum_active_epoch=3,
        expected_cut_id="CUT_2026_Q4",
    )
    _must(sub_rev["returncode"] == 2, f"AV-08 parent revocation must block subprocess reopen: {sub_rev}")


# ===========================================================================
# AV-09 — T46 & T47 F7 N8E Composition Shares & N8S Bitemporal Knowledge Cut
# ===========================================================================
def test_av09_t46_t47_f7_composition_shares_and_n8s_bitemporal_guards() -> None:
    from PYAT_F7_HISTORICAL_CHANGE import (
        F7HistoricalChangeError,
        N8SDatedInstitutionalEvent,
        N8ESourceComparabilityDecision,
        N8EWaveMeasurementSlice,
        bind_n8s_structural_temporal_pressure,
        qualify_f7_comparable_wave_change,
    )
    from UNIVERSAL_TRAJECTORY_STRUCTURE import bind_bitemporal_sparse_window_pressure
    from rawlsing_next.pre553_empirical_objects import ExactRef

    w1 = N8EWaveMeasurementSlice(
        source_id="W1",
        survey="WVS",
        wave_period="2010",
        field_name="trust_courts",
        release_ref=ExactRef("RELEASE", "urn:f7:w1", "5" * 64),
        source_universe_ref=ExactRef("SOURCE_UNIVERSE", "urn:f7:u1", "6" * 64),
        construct="institutional_trust_courts",
        translation_language="en",
        question_wording="How much confidence do you have in the courts?",
        response_scale=(("HIGH", "A great deal"), ("LOW", "Not very much")),
        exposure_routing="all_respondents",
        unit="adult",
        estimand="proportion_high_trust",
        target_population="adults_18_plus_USA",
        sample_design_and_mode="probability_face_to_face",
        boundaries="national_2010",
        total_wave_rows=105,
        inapplicable_iap_rows=0,
        dk_rows=5,
        refused_or_no_answer_rows=0,
        skipped_on_web_or_special_rows=0,
        substantive_counts_by_code={"HIGH": 40, "LOW": 60},
        design_uncertainty_halfwidth=Fraction(1, 50),
    )
    w2 = N8EWaveMeasurementSlice(
        source_id="W2",
        survey="WVS",
        wave_period="2020",
        field_name="trust_courts",
        release_ref=ExactRef("RELEASE", "urn:f7:w2", "7" * 64),
        source_universe_ref=ExactRef("SOURCE_UNIVERSE", "urn:f7:u2", "8" * 64),
        construct="institutional_trust_courts",
        translation_language="en",
        question_wording="How much confidence do you have in the courts?",
        response_scale=(("HIGH", "A great deal"), ("LOW", "Not very much")),
        exposure_routing="all_respondents",
        unit="adult",
        estimand="proportion_high_trust",
        target_population="adults_18_plus_USA",
        sample_design_and_mode="probability_face_to_face",
        boundaries="national_2020",
        total_wave_rows=105,
        inapplicable_iap_rows=0,
        dk_rows=5,
        refused_or_no_answer_rows=0,
        skipped_on_web_or_special_rows=0,
        substantive_counts_by_code={"HIGH": 65, "LOW": 35},
        design_uncertainty_halfwidth=Fraction(1, 50),
    )
    dec = N8ESourceComparabilityDecision(
        decision_id="dec_f7_1",
        issuer="N8E_BOARD",
        left_source_id="W1",
        right_source_id="W2",
        left_field_name="trust_courts",
        right_field_name="trust_courts",
        approved=True,
        warrant="exact_harmonized_item_2010_2020",
    )

    # RVB-R18-09a: Negative or bool composition shares summing to 1 must fail closed
    _must_raise(
        F7HistoricalChangeError,
        lambda: qualify_f7_comparable_wave_change(
            w1, w2, decision=dec, focus_code="HIGH",
            publication_cutoff="2025-01-01", earlier_published_at="2011-01-01", later_published_at="2021-01-01",
            earlier_composition_shares={"urban": Fraction(-1, 2), "rural": Fraction(3, 2)},
            later_composition_shares={"urban": Fraction(1, 2), "rural": Fraction(1, 2)},
        ),
        "RVB-R18-09a negative composition share must fail closed",
    )
    _must_raise(
        F7HistoricalChangeError,
        lambda: qualify_f7_comparable_wave_change(
            w1, w2, decision=dec, focus_code="HIGH",
            publication_cutoff="2025-01-01", earlier_published_at="2011-01-01", later_published_at="2021-01-01",
            earlier_composition_shares={"urban": True, "rural": False},  # type: ignore[dict-item]
            later_composition_shares={"urban": Fraction(1, 2), "rural": Fraction(1, 2)},
        ),
        "RVB-R18-09a bool composition share must fail closed",
    )
    _must_raise(
        F7HistoricalChangeError,
        lambda: qualify_f7_comparable_wave_change(
            w1, w2, decision=dec, focus_code="HIGH",
            publication_cutoff="2025-01-01", earlier_published_at="2011-01-01", later_published_at="2021-01-01",
            earlier_composition_shares={"urban": Fraction(1, 2), "rural": Fraction(1, 2)},
            later_composition_shares=None,
        ),
        "RVB-R18-09a one-sided composition shares must fail closed",
    )

    # RVB-R18-09b: bind_n8s_structural_temporal_pressure interpolated=1 & bare str typed_gaps must fail closed
    ev_known = N8SDatedInstitutionalEvent(
        event_id="EV_1995",
        relation_domain="control",
        territory_iso3="USA",
        controller="legislature",
        affected_bearers="adults",
        event_order=1,
        effective_time="1995-01-01",
        known_at_time="1995-06-01",
        expiry_time=None,
        persistence_state="PERSISTENT",
        institutional_morphology="CONTINUING_CONTROLLER",
        exogenous_background="baseline",
        practical_alternatives_before=("opt_a",),
        practical_alternatives_after=("opt_a", "opt_b"),
        evidence_records=("rec_1",),
        measurement_only_rival_account="rival_1",
        warrant="statute_record_1995",
    )
    ev_future = N8SDatedInstitutionalEvent(
        event_id="EV_RETRO_LEAK",
        relation_domain="control",
        territory_iso3="USA",
        controller="archive",
        affected_bearers="adults",
        event_order=2,
        effective_time="1994-01-01",
        known_at_time="2024-01-01",
        expiry_time=None,
        persistence_state="PERSISTENT",
        institutional_morphology="CONTINUING_CONTROLLER",
        exogenous_background="baseline",
        practical_alternatives_before=("opt_a",),
        practical_alternatives_after=("opt_c",),
        evidence_records=("rec_2",),
        measurement_only_rival_account="rival_2",
        warrant="declassified_2024",
    )
    anc = {
        "anchor_id": "ANC_1",
        "comparability_authorized": True,
        "comparability_authority_ref": "auth_anc_1",
        "provenance_ref": "prov_anc_1",
        "window_start": "1990-01-01",
        "window_end": "2000-01-01",
        "known_at_time": "1995-01-01",
        "anchor_pressure": Fraction(1, 2),
    }
    _must_raise(
        F7HistoricalChangeError,
        lambda: bind_n8s_structural_temporal_pressure(
            institutional_events=(ev_known,),
            comparable_anchors=(anc,),
            sparse_v553_keys=("k1",),
            typed_gaps=({"gap_start": "1996-01-01", "gap_end": "1997-01-01", "gap_type": "SPARSE_UNOBSERVED_WINDOW", "interpolated": 1},),
            country_year_covariates={"gdp": 1},
            query_event_time="1995-07-01",
            knowledge_cutoff_time="2000-01-01",
        ),
        "RVB-R18-09b non-bool interpolated=1 in typed_gaps must fail closed",
    )

    # Bitemporal zero retrospective leakage check
    n8s = bind_n8s_structural_temporal_pressure(
        institutional_events=(ev_known, ev_future),
        comparable_anchors=(anc,),
        sparse_v553_keys=("k1",),
        typed_gaps=(),
        country_year_covariates={"gdp": 1},
        query_event_time="1995-07-01",
        knowledge_cutoff_time="2000-01-01",
    )
    _must(n8s.material()["active_n8s_event_ids"] == ["EV_1995"], "AV-09 known event active")
    _must(n8s.material()["withheld_future_known_event_ids"] == ["EV_RETRO_LEAK"], "AV-09 future-known event withheld")

    # Universal trajectory bitemporal check
    u_bt = bind_bitemporal_sparse_window_pressure(
        dated_institutional_events=(
            {"event_id": "E1", "effective_time": "1995-01-01", "known_at_time": "1995-06-01", "provenance_id": "p1"},
            {"event_id": "E2", "effective_time": "1994-01-01", "known_at_time": "2024-01-01", "provenance_id": "p2"},
        ),
        authorized_anchors=({
            "anchor_id": "A1", "equivalence_authorized": True, "window_start": "1990-01-01",
            "window_end": "2000-01-01", "known_at_time": "1995-01-01", "pressure_num": 1, "pressure_den": 2,
        },),
        sparse_keys=("k1",),
        typed_gaps=(("1996-01-01", "1997-01-01", "SPARSE_UNOBSERVED_WINDOW"),),
        evaluation_event_time="1995-07-01",
        epistemic_knowledge_cut="2000-01-01",
    )
    _must(u_bt.active_event_ids == ("E1",) and u_bt.withheld_future_event_ids == ("E2",), "AV-09 universal bitemporal")


# ===========================================================================
# AV-10 — T48 V554 M1 Structural Seed Admission, Dedup & Proxy Refusal
# ===========================================================================
def test_av10_t48_v554_seed_admission_dedup_and_proxy_refusal() -> None:
    from rawlsing_next.m1_temporal_v554_admission_dedup import (
        AdmittedV554StructuralSeed,
        M1SeedAdmissionError,
        V553ReadinessToken,
        admit_measured_relations_into_v554_m1,
    )

    rule = {"id": "rule_v554_1", "version": "1.0.0", "hash": "e" * 64}
    def _cand(cid: str, gen: str, **extra: Any) -> dict[str, Any]:
        d: dict[str, Any] = {
            "candidate_object_id": cid,
            "semantic_tag": "sem_x",
            "scope_tag": "scope_usa",
            "effective_time_tag": "2020",
            "parent_authority_grade": "CERTIFIED_ADMITTED",
            "required_dependency_refs": ["dep_1"],
            "source_genealogy_refs": [gen],
        }
        d.update(extra)
        return d

    # Order-invariant dedup with 100% retained genealogy
    cA, cB, cC = _cand("obj_A", "gen_A"), _cand("obj_B", "gen_B"), _cand("obj_C", "gen_C")
    s1 = admit_measured_relations_into_v554_m1(
        readiness_token="DIRECT_LAWFUL_NONTEMPORAL",
        governed_use_id="use_t48",
        focal_proposition_ref="prop_t48",
        v554_rule_ref=rule,
        relation_candidates=[cA, cB, cC],
    )
    s2 = admit_measured_relations_into_v554_m1(
        readiness_token="DIRECT_LAWFUL_NONTEMPORAL",
        governed_use_id="use_t48",
        focal_proposition_ref="prop_t48",
        v554_rule_ref=rule,
        relation_candidates=[cC, cA, cB],
    )
    _must(s1.content_hash == s2.content_hash, "AV-10 dedup must be arrival-order invariant")
    _must(set(s1.source_genealogy_refs) == {"gen_A", "gen_B", "gen_C"}, "AV-10 100% genealogy retained")

    # RVB-R18-10a: AdmittedV554StructuralSeed field-vs-payload spoofing must fail closed
    _must_raise(
        M1SeedAdmissionError,
        lambda: AdmittedV554StructuralSeed(
            readiness_token=V553ReadinessToken.READY,  # Mismatches DIRECT_LAWFUL_NONTEMPORAL in payload_json!
            evaluation=s1.evaluation,
            source_genealogy_refs=("forged_gen",),
            deduplicated_alias_refs=s1.deduplicated_alias_refs,
            payload_json=s1.payload_json,
            content_hash=s1.content_hash,
        ),
        "RVB-R18-10a AdmittedV554StructuralSeed field-vs-payload spoofing must fail closed",
    )

    # RVB-R18-10b: Non-bool is_country_year_proxy=1, missing_dependency=1, is_proxy=True, SURROGATE_PROXY must fail closed
    for label, bad_extra in (
        ("is_country_year_proxy=1", {"is_country_year_proxy": 1}),
        ("missing_dependency=1", {"missing_dependency": 1}),
        ("is_proxy=True", {"is_proxy": True}),
        ("proxy_kind=SURROGATE_PROXY", {"proxy_kind": "SURROGATE_PROXY"}),
    ):
        _must_raise(
            M1SeedAdmissionError,
            lambda be=bad_extra: admit_measured_relations_into_v554_m1(
                readiness_token="DIRECT_LAWFUL_NONTEMPORAL",
                governed_use_id="use_t48",
                focal_proposition_ref="prop_t48",
                v554_rule_ref=rule,
                relation_candidates=[_cand("obj_bad", "gen_bad", **be)],
            ),
            f"RVB-R18-10b {label} must fail closed",
        )


# ===========================================================================
# AV-11 — T69 Epistemic Silence, Disjoint Held-Out, B5 Invalidation & Scope
# ===========================================================================
def test_av11_t69_epistemic_silence_scope_revision_and_session_guards() -> None:
    from UNIVERSAL_INQUIRY_ENGINE import (
        Entity,
        SubpopulationReachabilityProfile,
        VersionedSemanticJudgment,
        evaluate_reachability_and_contradiction_followup,
    )
    from rawlsing_next.pre553_discovery_adaptive import (
        AdaptiveDiscoveryError,
        evaluate_observability_and_heldout_discovery,
    )
    from rawlsing_next.pre553_learned_product_lifecycle import (
        LearnedProductLifecycleError,
        LearnedProductLifecycleExecutor,
        invalidate_dependent_conclusions_on_contradiction,
    )
    from rawlsing_next.pre553_empirical_objects import ExactRef

    # RVB-R18-05a: Impossible counts (positive > eligible), negative counts, and bool-is-int must fail closed
    _must_raise(
        ValueError,
        lambda: SubpopulationReachabilityProfile("sg1", True, True, True, 50, 10, 100),
        "RVB-R18-05a observed_positive_count > observed_eligible_count must fail closed",
    )
    _must_raise(
        ValueError,
        lambda: SubpopulationReachabilityProfile("sg1", True, True, True, -1, 10, 100),
        "RVB-R18-05a negative observed_positive_count must fail closed",
    )
    _must_raise(
        ValueError,
        lambda: SubpopulationReachabilityProfile("sg1", True, True, True, True, 10, 100),  # type: ignore[arg-type]
        "RVB-R18-05a bool count must fail closed",
    )
    _must_raise(
        ValueError,
        lambda: SubpopulationReachabilityProfile("sg1", 1, True, True, 1, 10, 100),  # type: ignore[arg-type]
        "RVB-R18-05a int flag must fail closed",
    )

    # RVB-R18-05b: Reordered identical scope on instrument change & half-specified contradiction must fail closed
    pj = VersionedSemanticJudgment("c1", 1, "inst1", "TIER_A", ("A", "B"), False, None, "0" * 64)
    good_prof = SubpopulationReachabilityProfile("sg1", True, True, True, 2, 10, 50)
    _must_raise(
        ValueError,
        lambda: evaluate_reachability_and_contradiction_followup(
            profiles=(good_prof,),
            prior_judgment=pj,
            contradicting_entity=None,
            contradicting_predicate=None,
            dependent_conclusion_ids=(),
            new_instrument_id="inst2",
            revised_scope_on_instrument_change=("B", "A"),  # Same set, reordered!
            revised_confidence_on_instrument_change="TIER_B",
        ),
        "RVB-R18-05b reordered identical scope must fail closed on instrument change",
    )
    _must_raise(
        ValueError,
        lambda: evaluate_reachability_and_contradiction_followup(
            profiles=(good_prof,),
            prior_judgment=pj,
            contradicting_entity=Entity("GROUP", "e1"),
            contradicting_predicate=None,
            dependent_conclusion_ids=("d1",),
            new_instrument_id="inst1",
            revised_scope_on_instrument_change=("A", "B"),
            revised_confidence_on_instrument_change="TIER_A",
        ),
        "RVB-R18-05b half-specified contradiction (entity without predicate) must fail closed",
    )

    # Disjoint held-out reference check
    _must_raise(
        AdaptiveDiscoveryError,
        lambda: evaluate_observability_and_heldout_discovery(
            discovery_rows=[{"respondent_id": "R1", "subgroup_id": "sg1", "ax": "YES"}],
            heldout_reference_rows=[{"respondent_id": "R1", "subgroup_id": "sg1", "ax": "YES"}],
            subgroup_frame_specs=[{"subgroup_id": "sg1", "in_sampling_frame": True, "instrument_reaches": True, "route_open": True, "uncertainty_band": "±2%"}],
            target_axis="ax",
            positive_target_value="YES",
        ),
        "AV-11 overlapping discovery/heldout respondents must fail closed",
    )

    # RVB-R18-05c: bare str concept_scope in invalidate_dependent_conclusions_on_contradiction must fail closed
    ex = LearnedProductLifecycleExecutor()
    ref_x = ExactRef("REF", "urn:rawlsing:x", "f" * 64)
    _must_raise(
        LearnedProductLifecycleError,
        lambda: invalidate_dependent_conclusions_on_contradiction(
            executor=ex,
            contradicted_determinant_refs=(ref_x,),
            event_authority_ref=ref_x,
            event_rule_ref=ref_x,
            dependency_closure_receipt_ref=ref_x,
            selection_attestation_ref=ref_x,
            prior_instrument_id="i1",
            new_instrument_id="i2",
            prior_confidence_tier="HIGH",
            revised_confidence_tier="LOW",
            prior_concept_scope="bare_string_scope",  # type: ignore[arg-type]
            revised_concept_scope=("scope_new",),
        ),
        "RVB-R18-05c bare str prior_concept_scope must fail closed",
    )


# ===========================================================================
# AV-12 — Plan R8 / R9 Offline Validator & Hostile Mutation Self-Checks
# ===========================================================================
def test_av12_plan_bundle_validator_and_hostile_mutations() -> None:
    plan_dir_env = os.environ.get("REVIEWER_B_PLAN_DIR")
    if not plan_dir_env:
        # When run inside candidate/ without external plan dir, verify self-contained R18/R19 tree integrity
        root = _repo_root()
        _must((root / "PYAT_F6_CROSS_SOURCE_COMPOSITION.py").is_file(), "AV-12 repo root sanity")
        return
    plan_dir = Path(plan_dir_env)
    _must(plan_dir.is_dir(), f"AV-12 plan dir missing: {plan_dir}")

    # 1. shasum -a 256 -c SHA256SUMS
    r_sha = subprocess.run(["shasum", "-a", "256", "-c", "SHA256SUMS"], cwd=plan_dir, capture_output=True, text=True)
    _must(r_sha.returncode == 0, f"AV-12 SHA256SUMS failed: {r_sha.stderr}")

    # 2. validate.py under seeds 5 -B and 89 -B -O
    for seed, flags in (("5", ["-B"]), ("89", ["-B", "-O"])):
        env = dict(os.environ, PYTHONHASHSEED=seed, PYTHONDONTWRITEBYTECODE="1")
        rv = subprocess.run([sys.executable, *flags, "validate.py"], cwd=plan_dir, env=env, capture_output=True, text=True)
        _must(rv.returncode == 0, f"AV-12 validate.py seed={seed} failed: {rv.stderr}")

    # 3. node test_ui.js
    rn = subprocess.run(["node", "test_ui.js"], cwd=plan_dir, capture_output=True, text=True)
    _must(rn.returncode == 0, f"AV-12 node test_ui.js failed: {rn.stderr}")

    # 4. Inner zip byte-parity
    inner_zip = plan_dir / "PYAT_R11_IMPLEMENTATION_PLAN.zip"
    _must(inner_zip.is_file(), "AV-12 inner zip missing")
    with zipfile.ZipFile(inner_zip) as zf:
        for name in zf.namelist():
            if name.endswith("/"):
                continue
            outer = plan_dir / name
            _must(outer.is_file(), f"AV-12 outer file missing for inner entry {name}")
            _must(outer.read_bytes() == zf.read(name), f"AV-12 inner/outer mismatch on {name}")

    # 5. Hostile mutation on r8_order9_r18_pins in temp copy must be rejected by validate.py
    with tempfile.TemporaryDirectory() as td:
        tmp_plan = Path(td) / "plan_mut"
        tmp_plan.mkdir()
        for item in plan_dir.iterdir():
            if item.is_file():
                (tmp_plan / item.name).write_bytes(item.read_bytes())
        pj_path = tmp_plan / "plan.json"
        pj = json.loads(pj_path.read_text(encoding="utf-8"))
        pj["metadata"]["r8_order9_r18_pins"]["cumulative_completed_tasks_45_of_75"] = 44
        pj_path.write_text(json.dumps(pj, indent=2), encoding="utf-8")
        rm = subprocess.run([sys.executable, "-B", "validate.py"], cwd=tmp_plan, capture_output=True, text=True)
        _must(rm.returncode != 0, "AV-12 hostile mutation on r8_order9_r18_pins must be rejected by validate.py")
