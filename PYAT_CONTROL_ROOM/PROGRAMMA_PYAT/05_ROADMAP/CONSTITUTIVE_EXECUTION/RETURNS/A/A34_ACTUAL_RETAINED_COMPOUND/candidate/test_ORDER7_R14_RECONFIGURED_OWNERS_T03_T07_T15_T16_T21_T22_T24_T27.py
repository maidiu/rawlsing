"""Order 7 (R14) Verification Court — T03, T07, T15, T16, T21, T22, T24, T25, T26, T27.

Zero `assert` statements (`0` `ast.Assert` nodes) so `PYTHONHASHSEED=89 python3 -B -O`
executes 100% of checks without bytecode optimization stripping.

Enforces all 4 Architectural Ownership & Anti-Duplication Rules:
  Rule 1: Demand-driven slice T03 (26 PYAT-PC-R9 nonadoptions, 47 AR joins, 164 W1-H assertions, A124=NONE_PROVEN).
  Rule 2: 14 _abi() / C1-pinned carrier & harmonizer files 100% byte-locked (_abi() == 1080e78b...).
  Rule 3: Canonical downstream rawlsing_next / PYAT_* owners reconfigured in place with additive grants,
          preserving all default fail-closed refusals across the 956-test R13 baseline.
  Rule 4: Zero domain logic added to PYAT_OPERATOR_COLD_FF01_WELD.py (0-byte diff vs R13) + programmatic
          call-graph traversal proof across canonical owners.
"""
from __future__ import annotations

import ast
from functools import wraps
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any, Callable

from PYAT_OD_HARMONIZER_COMPILER import write_country_issuance_bundle
from PYAT_OPERATOR_COLD_FF01_WELD import (
    PortableObservationHarness,
    build_synthetic_binary_estate_and_workload,
    compile_prospective_wave_form_workload,
)
from PYAT_PRODUCTION_OPERATOR import (
    HistoricalFunctionDemandSpec,
    LOCKED_26_NONADOPTIONS,
    OperatorInputError,
    evaluate_historical_function_disposition,
)
from PYAT_WAVE_R157_ADAPTER import (
    execute_multi_packet_wave_partition_pipeline,
    make_pinned_result_use_resolver,
)
from rawlsing_next._pre553_country_preparation import _OWNERS, _abi
from rawlsing_next._pre553_query_common import EmpiricalQueryExecutionError
from rawlsing_next.pre553_batch_runner import (
    BatchIntegrityError,
    BatchManifest,
    BatchUnitSpec,
    IssuedUnitAttemptRecord,
    execute_checkpointed_batch_with_fate_accounting,
    reconcile_batch_unit_fates,
)
from rawlsing_next.pre553_carrier_execution import CarrierNeutralResearchExecutor
from rawlsing_next.pre553_distinct_cold_s04_batch import SOURCEFREE_ONLY_ASSERTION
from rawlsing_next.pre553_durable_empirical_closure import (
    AtomicClosurePointerStore,
    CurrentPointerBinding,
    DurableEmpiricalClosureError,
    DurableEmpiricalClosureUntrusted,
)
from rawlsing_next.pre553_empirical_authority import (
    AuthorityRegistry,
    Pre553AuthorityError,
)
from rawlsing_next.pre553_empirical_objects import (
    EmpiricalQuerySpec,
    ExactRef,
    canonical_json,
    exact_ref,
    semantic_hash,
)
from rawlsing_next.pre553_prepared_saved_i03 import (
    AuthorizedScopeSessionKey,
    PreparedSavedI03Error,
    ScopedSavedOperationRequest,
    execute_scoped_prepared_saved_batches,
)
from rawlsing_next.pre553_recursive_handoff import (
    execute_exact_bounded_discovery_with_handoffs,
    recursive_parent_atom,
)
from rawlsing_next.pre553_runtime_authority import (
    SurveyDesignSidecarSpec,
    qualify_survey_design_and_variance_sidecar,
)
from rawlsing_next.pre553_s04_dhikr_comparative import (
    DHIKRExplorationError,
    qualify_s04_statistical_evidence,
    read_dhikr_sample_estimate,
)
from rawlsing_next.pre553_s04_dynamic_research import (
    S04DynamicQuestion,
    S04DynamicResearchSession,
)
from rawlsing_next.pre553_s04_first_consumer import (
    derive_first_consumer_e0_incidence,
)
from rawlsing_next.pre553_s04_general_joint_algebra import (
    S04GeneralAlgebraError,
    S04GeneralJointWorkspace,
    S04Projection,
    derive_bidirectional_f2_conditionals,
)
from rawlsing_next.pre553_s04_i05_reception import (
    S04I05ReceptionError,
    reconcile_i05_frontier_and_recursive_roles,
)
from rawlsing_next.pre553_s04_observed_research import (
    AdaptiveStoppingMethodRecord,
    CommonRiskMIMethodRecord,
    MultiplicityRankStabilityMethodRecord,
    S04KnowledgeError,
    SamplingDesignVarianceMethodRecord,
    ask_s04_common_risk_predictor_evidence,
    classify_sparse_s04_cell_state,
    derive_e0_f1_typed_incidence,
    receive_s04_i03_research,
)
from rawlsing_next.tests import test_pre553_discovery_exact as disc_ex
from rawlsing_next.tests import test_pre553_empirical_query as native_q


EXPECTED_ABI_1527_CONVERGED = "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432"
EXPECTED_R13_WELD_SHA256 = "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b"
EXPECTED_SMM_SHA256 = "e82b43b5d246d6876955cae157aa395368a764c4851af9b066967ec79b9097c1"
EXPECTED_GOLDDUST_BLOB_SHA1 = "a5e6040a76bec5d793c7ef3355e54ec7f5fff4bd"


def _must(ok: Any, msg: str = "Order 7 check failed") -> None:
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
        "artifacts/file_generation/ttl=63d/intermediate/_plan_r4_stage/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R4",
        "artifacts/file_generation/ttl=63d/intermediate/_audit_plan_r3/C3_R11_IMPLEMENTATION_PLAN_6afc7417_R3",
    ):
        cand_p = ws / sub
        if (cand_p / "plan.json").is_file():
            return cand_p
    matches = sorted((ws / "artifacts/file_generation/ttl=63d/intermediate").rglob("plan.json"))
    _must(bool(matches), "could not locate plan.json")
    return matches[-1].parent


def _mk_ref(kind: str, tag: str) -> ExactRef:
    h = semantic_hash({"kind": kind, "tag": tag})
    return ExactRef(kind, f"urn:rawlsing:order7:{kind.lower()}:{tag}:{h[:16]}", h)


def _mk_allow_snapshot(auth_id: str, auth_kind: str, families: tuple[str, ...] = ("EmpiricalFact@1.0.0",)):
    return native_q._auth(auth_id, auth_kind, families=families)


# ===========================================================================
# 0. RULES 2 & 4: 14 ABI/C1 PINS, ZERO WELD BLOAT, ZERO AST.ASSERT, DECOUPLING
# ===========================================================================


def test_rule2_and_rule4_14_abi_carrier_byte_lock_zero_weld_diff_and_zero_ast_assert():
    cand = _cand_root()
    _must(_abi() == EXPECTED_ABI_1527_CONVERGED, f"_abi() drifted: {_abi()}")
    _must(len(_OWNERS) == 12, "expected 12 _OWNERS files")
    for owner_name in _OWNERS:
        _must((cand / "rawlsing_next" / owner_name).is_file(), f"missing _OWNERS file {owner_name}")

    smm_bytes = (cand / "rawlsing_next/pre553_source_mapping_metadata.py").read_bytes()
    _must(hashlib.sha256(smm_bytes).hexdigest() == EXPECTED_SMM_SHA256, "pre553_source_mapping_metadata.py mutated")

    gd_bytes = (cand / "tools/golddust.py").read_bytes()
    gd_blob = hashlib.sha1(f"blob {len(gd_bytes)}\0".encode("utf-8") + gd_bytes).hexdigest()
    _must(gd_blob == EXPECTED_GOLDDUST_BLOB_SHA1, "tools/golddust.py mutated")

    weld_sha = hashlib.sha256((cand / "PYAT_OPERATOR_COLD_FF01_WELD.py").read_bytes()).hexdigest()
    _must(
        weld_sha == EXPECTED_R13_WELD_SHA256,
        f"Rule 4 violated: PYAT_OPERATOR_COLD_FF01_WELD.py mutated ({weld_sha})",
    )

    touched_and_court = (
        "rawlsing_next/pre553_runtime_authority.py",
        "rawlsing_next/pre553_prepared_saved_i03.py",
        "PYAT_WAVE_R157_ADAPTER.py",
        "rawlsing_next/pre553_durable_empirical_closure.py",
        "rawlsing_next/pre553_s04_i05_reception.py",
        "rawlsing_next/pre553_batch_runner.py",
        "rawlsing_next/_pre553_query_common.py",
        "rawlsing_next/_pre553_query_eval.py",
        "rawlsing_next/pre553_s04_observed_research.py",
        "rawlsing_next/pre553_s04_first_consumer.py",
        "rawlsing_next/pre553_s04_general_joint_algebra.py",
        "rawlsing_next/pre553_s04_dynamic_research.py",
        "rawlsing_next/pre553_s04_dhikr_comparative.py",
        "PYAT_PRODUCTION_OPERATOR.py",
        Path(__file__).name,
    )
    for rel in touched_and_court:
        fp = cand / rel
        tree = ast.parse(fp.read_bytes(), filename=rel)
        assert_lines = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
        _must(not assert_lines, f"{rel} has forbidden ast.Assert at lines {assert_lines}")

    sub_code = (
        "import importlib, json, sys\n"
        "from pathlib import Path\n"
        "for m in ('PYAT_C1_CONVERGENCE_GATE','PYAT_F7_HISTORICAL_CHANGE','PYAT_N9_N10W_WORLD_SERVICE','PYAT_SEAM_PROPOSED_WIRE_V1','PYAT_F6_CROSS_SOURCE_COMPOSITION'):\n"
        "    importlib.import_module(m)\n"
        "pins = sys.modules['PYAT_N9_N10W_WORLD_SERVICE'].pin_runtime_import_origins(Path.cwd().resolve())\n"
        "banned = ('_test_only_gss_slice_fixture','authored_world_handoff','c175_material_world_preview','sorok_owner_dependency','temporal_method_candidate','um_sorok_organism','um_sorok_organism_r3')\n"
        "coupled = sorted(k for k in sys.modules if any(b in k.lower() for b in banned))\n"
        "print(json.dumps({'pin_count': len(pins['module_pins']), 'coupled': coupled}))\n"
    )
    proc = subprocess.run(
        [sys.executable, "-B", "-c", sub_code],
        cwd=cand,
        env={**os.environ, "PYTHONPATH": str(cand), "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(proc.stdout)
    _must(out["pin_count"] == 16 and out["coupled"] == [], f"Order-5 decoupling drift: {out}")


# ===========================================================================
# 1. T03: DEMAND-DRIVEN HISTORICAL DISPOSITION & 26 NONADOPTIONS
# ===========================================================================


def test_t03_demand_driven_historical_disposition_26_nonadoptions_and_bug_refusals():
    cand = _cand_root()
    plan_doc = json.loads((_plan_dir() / "plan.json").read_text(encoding="utf-8"))
    cov = plan_doc["coverage"]

    demands = (
        HistoricalFunctionDemandSpec(
            demand_id="DEM-O7-T07-DESIGN-SIDECAR",
            old_executable_or_symbol="ANVIL_R3_EXTERNAL_VARIANCE_SIDECAR",
            historical_pin_sha256="53517c4acecf6246ee6ed3ba7974bc7e6297d8ff",
            modern_owner_module="rawlsing_next.pre553_runtime_authority",
            modern_owner_callable="qualify_survey_design_and_variance_sidecar",
            disposition="ADAPT_IN_PLACE_WITH_BUGFIX",
            matched_positive_example={"r03_leaves": 2, "scheme": "TAYLOR_LINEARIZED"},
            discriminating_counterexample={"r03_leaves": 1, "surrogate": "KISH_EFFECTIVE_N"},
        ),
        HistoricalFunctionDemandSpec(
            demand_id="DEM-O7-T15-SHARED-SESSION",
            old_executable_or_symbol="VOSKRES_M01_M02_M04_SHARED_SESSION",
            historical_pin_sha256="53517c4acecf6246ee6ed3ba7974bc7e6297d8ff",
            modern_owner_module="rawlsing_next.pre553_prepared_saved_i03",
            modern_owner_callable="execute_scoped_prepared_saved_batches",
            disposition="REUSE_EXISTING_OWNER",
            matched_positive_example={"same_scope_ops": 3, "sessions": 1},
            discriminating_counterexample={"changed_epoch": True, "refused": True},
        ),
        HistoricalFunctionDemandSpec(
            demand_id="DEM-O7-T26-SPARSE-V550J",
            old_executable_or_symbol="ddm_v550j_joint_patterns.py",
            historical_pin_sha256="5ef8786178f6f756fc869b18b7ac04cd618f8a0cee7650347a20c8fb1647a2a3",
            modern_owner_module="rawlsing_next.pre553_s04_observed_research",
            modern_owner_callable="classify_sparse_s04_cell_state",
            disposition="ADAPT_IN_PLACE_WITH_BUGFIX",
            matched_positive_example={"grid": [128, 129], "positive_cells": 4},
            discriminating_counterexample={"all_false_substantive": "REJECTED"},
            historical_bug_guard="PYAT_PC_R15_23_ALL_FALSE_SUBSTANTIVE_INCLUSION",
        ),
        HistoricalFunctionDemandSpec(
            demand_id="DEM-O7-T27-COMMON-RISK-MI",
            old_executable_or_symbol="ddm_v550_distributions.py::indicator_summary_rows",
            historical_pin_sha256="098ea6bea0ef3177fecb185a5c97dd8824216ba0",
            modern_owner_module="rawlsing_next.pre553_s04_dhikr_comparative",
            modern_owner_callable="qualify_s04_statistical_evidence",
            disposition="ADAPT_IN_PLACE_WITH_BUGFIX",
            matched_positive_example={"risk_set": "COMMON_XY_COMPLETE_CASES", "constant_mi": 0},
            discriminating_counterexample={"whole_question_hy_on_subset": "REFUSED"},
            historical_bug_guard="ZAK02_WHOLE_QUESTION_ENTROPY_SUBTRACTION",
        ),
        HistoricalFunctionDemandSpec(
            demand_id="DEM-O7-NONADOPT-R15-23",
            old_executable_or_symbol="legacy_v550j_all_false_substantive",
            historical_pin_sha256="d35339a91889deeb885fcdd2b072d2a6dadf7eef",
            modern_owner_module="rawlsing_next.pre553_s04_observed_research",
            modern_owner_callable="receive_s04_i03_research",
            disposition="REJECT_NONADOPTION",
            nonadoption_id="PYAT-PC-R15-23",
            matched_positive_example={"nonadoption": "PYAT-PC-R15-23", "status": "NOT_ADOPTED"},
            discriminating_counterexample={"revive_attempt": "BLOCKED"},
        ),
    )

    res = evaluate_historical_function_disposition(
        demands=demands,
        plan_coverage_rows=cov,
        candidate_root=cand,
    )
    _must(res["preserved_nonadoptions_count"] == 26, "expected 26 preserved nonadoptions")
    _must(res["conserved_ar_authority_joins"] == 47 and res["conserved_w1h_unjoined_assertions"] == 164, "AR/W1-H counts")
    _must(len(res["demands_evaluated"]) == 5, "expected 5 evaluated demands")

    _must_raise(
        OperatorInputError,
        lambda: evaluate_historical_function_disposition(
            demands=demands, plan_coverage_rows=cov, candidate_root=cand,
            attempt_revive_nonadoption="PYAT-PC-R9-04",
        ),
        match="NONADOPTION_REVIVAL_REFUSED",
        label="reviving locked PYAT-PC-R9-04 nonadoption",
    )
    _must_raise(
        OperatorInputError,
        lambda: evaluate_historical_function_disposition(
            demands=demands, plan_coverage_rows=cov, candidate_root=cand,
            attempt_missing_filename_as_loss=True,
        ),
        match="ABSENT_FILENAME",
        label="absent filename claimed as functional loss",
    )
    bad_nonadopt = HistoricalFunctionDemandSpec(
        demand_id="BAD-REVIVE",
        old_executable_or_symbol="old_fn",
        historical_pin_sha256="d35339a91889deeb885fcdd2b072d2a6dadf7eef",
        modern_owner_module="rawlsing_next.pre553_s04_observed_research",
        modern_owner_callable="receive_s04_i03_research",
        disposition="REUSE_EXISTING_OWNER",
        nonadoption_id=sorted(LOCKED_26_NONADOPTIONS)[0],
        matched_positive_example={"a": 1},
        discriminating_counterexample={"b": 2},
    )
    _must_raise(
        OperatorInputError,
        lambda: evaluate_historical_function_disposition(
            demands=(bad_nonadopt,), plan_coverage_rows=cov, candidate_root=cand
        ),
        match="LOCKED_NONADOPTION_MUST_REJECT",
        label="nonadoption marked REUSE instead of REJECT",
    )


# ===========================================================================
# 2. T07: EXTERNAL SURVEY DESIGN SIDECAR, R-03 TWO-LEAF GATE & VARIANCE
# ===========================================================================


def test_t07_external_survey_design_r03_two_leaf_gate_taylor_brr_and_surrogate_refusals():
    rel_ref = _mk_ref("C11LogicalRelease", "t07-roster-rel")
    pop_snap = _mk_allow_snapshot("AUTH_T07_POP_ESTIMAND", "WEIGHT_DESIGN_ESTIMAND")
    var_snap = _mk_allow_snapshot("AUTH_T07_VAR_DESIGN", "WEIGHT_DESIGN_ESTIMAND")
    reg = AuthorityRegistry((pop_snap, var_snap))

    # 4 respondents across 2 strata x 2 PSUs, independent exact hand-counted values:
    # R1(w=1, y=0), R2(w=3, y=1), R3(w=2, y=1), R4(w=4, y=0)
    # raw_total = 2, raw_mean = 1/2; weight_sum = 10, weighted_total = 5, weighted_mean = 1/2
    roster = {"R1": 0, "R2": 1, "R3": 1, "R4": 0}
    weights = {"R1": "1", "R2": "3", "R3": "2", "R4": "4"}
    strata = {"R1": "S1", "R2": "S1", "R3": "S2", "R4": "S2"}
    psus = {"R1": "P11", "R2": "P12", "R3": "P21", "R4": "P22"}
    households = {"R1": "HH1", "R2": "HH2", "R3": "HH3", "R4": "HH3"}

    spec_taylor = SurveyDesignSidecarSpec(
        release_ref=rel_ref,
        operation_id="OP_T07_TAYLOR",
        respondent_key_field="resp_id",
        household_key_field="hh_id",
        sample_frame_id="NATIONAL_DWELLING_FRAME_2024",
        eligibility_rule_id="ADULT_18_PLUS_RESIDENT",
        target_population_estimand="ADULT_RESIDENT_PROPORTION",
        variance_rule="STRATIFIED_CLUSTER_TAYLOR_RATIO",
        replicate_scheme="TAYLOR_LINEARIZED",
        psu_by_respondent=psus,
        stratum_by_respondent=strata,
        weight_by_respondent=weights,
        household_by_respondent=households,
        population_estimand_authority_ref=pop_snap.authority_ref,
        variance_design_authority_ref=var_snap.authority_ref,
    )
    rec_taylor = qualify_survey_design_and_variance_sidecar(
        sidecar=spec_taylor, roster_outcomes=roster, authority_registry=reg
    )
    mt = rec_taylor.material()
    _must(mt["raw_total"] == {"$exact_fraction": [2, 1]} and mt["raw_mean"] == {"$exact_fraction": [1, 2]}, "raw totals")
    _must(mt["weight_sum"] == {"$exact_fraction": [10, 1]} and mt["weighted_total"] == {"$exact_fraction": [5, 1]}, "weighted totals")
    _must(mt["weighted_mean"] == {"$exact_fraction": [1, 2]}, "weighted mean")
    _must(mt["household_summary"] == {"distinct_households": 3}, "household summary")
    # Hand-count Taylor variance:
    # W=10, y_bar=1/2 -> S1 contrib 1/25, S2 contrib 9/100 -> Total Var(y_bar_w) = 13/100!
    _must(
        mt["sampling_variance"]["sampling_variance_of_mean"] == {"$exact_fraction": [13, 100]},
        f"Taylor variance mismatch: {mt['sampling_variance']}",
    )
    _must(mt["r03_two_leaf_gate"] == "R03_TWO_LEAF_POPULATION_AND_VARIANCE_GRANTED", "R-03 gate state")
    _must(
        mt["kish_weight_concentration_diagnostic"]["grade"]
        == "DIAGNOSTIC_WEIGHT_CONCENTRATION_ONLY__NOT_SAMPLING_PRECISION",
        "Kish grade must explicitly forbid precision substitution",
    )

    # BRR replicate scheme check
    spec_brr = SurveyDesignSidecarSpec(
        release_ref=rel_ref,
        operation_id="OP_T07_BRR",
        respondent_key_field="resp_id",
        household_key_field=None,
        sample_frame_id="NATIONAL_FRAME",
        eligibility_rule_id="ADULT_18_PLUS",
        target_population_estimand="PROPORTION",
        variance_rule="HADAMARD_BRR",
        replicate_scheme="BRR",
        weight_by_respondent=weights,
        replicate_weights_by_respondent={
            "R1": ("2", "1"),
            "R2": ("1", "6"),
            "R3": ("4", "1"),
            "R4": ("1", "8"),
        },
        population_estimand_authority_ref=pop_snap.authority_ref,
        variance_design_authority_ref=var_snap.authority_ref,
    )
    rec_brr = qualify_survey_design_and_variance_sidecar(
        sidecar=spec_brr, roster_outcomes=roster, authority_registry=reg
    )
    _must(rec_brr.material()["sampling_variance"]["scheme"] == "BRR", "BRR variance failed")

    # Explicit design absence record
    spec_abs = SurveyDesignSidecarSpec(
        release_ref=rel_ref,
        operation_id="OP_T07_ABSENT",
        respondent_key_field="resp_id",
        household_key_field=None,
        sample_frame_id=None,
        eligibility_rule_id=None,
        target_population_estimand=None,
        variance_rule=None,
        explicit_design_absence_reason="C11 carrier lacks original PSU and replicate columns",
    )
    rec_abs = qualify_survey_design_and_variance_sidecar(
        sidecar=spec_abs,
        roster_outcomes=roster,
        requested_inference="EXPLICIT_ABSENCE_RECORD_ONLY",
    )
    _must(rec_abs.material()["state"] == "DESIGN_EXPLICITLY_ABSENT__RAW_MEASUREMENT_ONLY", "explicit absence failed")

    # Negative controls: same leaf authority for R-03, surrogate precision
    bad_same_leaf = SurveyDesignSidecarSpec(
        release_ref=rel_ref,
        operation_id="OP_BAD_R03",
        respondent_key_field="resp_id",
        household_key_field=None,
        sample_frame_id="F",
        eligibility_rule_id="E",
        target_population_estimand="P",
        variance_rule="TAYLOR",
        replicate_scheme="TAYLOR_LINEARIZED",
        psu_by_respondent=psus,
        stratum_by_respondent=strata,
        weight_by_respondent=weights,
        population_estimand_authority_ref=pop_snap.authority_ref,
        variance_design_authority_ref=pop_snap.authority_ref,
    )
    _must_raise(
        Pre553AuthorityError,
        lambda: qualify_survey_design_and_variance_sidecar(
            sidecar=bad_same_leaf, roster_outcomes=roster, authority_registry=reg
        ),
        match="DISTINCT_POPULATION_AND_VARIANCE_DECISIONS",
        label="R-03 single authority leaf reused for both population and variance",
    )
    for surrogate in ("RAW_SUPPORT", "CONFIDENCE_SCORE", "KISH_EFFECTIVE_N"):
        _must_raise(
            Pre553AuthorityError,
            lambda s=surrogate: qualify_survey_design_and_variance_sidecar(
                sidecar=spec_taylor,
                roster_outcomes=roster,
                authority_registry=reg,
                precision_surrogate_attempt=s,
            ),
            match="PRECISION_SURROGATE_REFUSED",
            label=f"surrogate {surrogate}",
        )


# ===========================================================================
# 3. T15: SCOPED PREPARED-SESSION REUSE & LIVE R157 MULTI-PACKET REUSE
# ===========================================================================


def test_t15_scoped_prepared_session_reuse_access_modes_live_r157_and_drift_refusals(tmp_path):
    rows = [
        {"X": 0, "Y": 0, "Z": 0},
        {"X": 0, "Y": 1, "Z": 1},
        {"X": 1, "Y": 0, "Z": 1},
        {"X": 1, "Y": 1, "Z": 0},
    ]
    fx = build_synthetic_binary_estate_and_workload(
        tag="O7T15",
        rows=rows,
        variables=("X", "Y", "Z"),
        estate_root=tmp_path / "t15_estate",
        joint_targets=("X", "Y", "Z"),
        conditional_target="Z",
        conditional_filters={"X": 0, "Y": 0},
    )
    rel_ref = exact_ref(fx["estate_receipt"].reconstructed_v1_release_ref)
    jq = fx["joint_query"]
    cq = fx["cond_query"]
    sem_ref = exact_ref(jq.requested_output_grain["response_state_semantics_ref"])

    key_rm = AuthorizedScopeSessionKey(
        edition_sha256="a" * 64,
        scope_id="SCOPE_A",
        permission_digest="b" * 64,
        release_ref=rel_ref,
        selector_digest="sel_1",
        authority_epoch=1,
        registry_digest="reg_1",
        semantics_ref=sem_ref,
        schema_version="C11@1",
        compiler_digest="comp_1",
        transport_id="S2C_PARQUET",
        access_mode="RESPONDENT_MAJOR",
    )
    key_qm = AuthorizedScopeSessionKey(
        edition_sha256="a" * 64,
        scope_id="SCOPE_A",
        permission_digest="b" * 64,
        release_ref=rel_ref,
        selector_digest="sel_1",
        authority_epoch=1,
        registry_digest="reg_1",
        semantics_ref=sem_ref,
        schema_version="C11@1",
        compiler_digest="comp_1",
        transport_id="S2C_PARQUET",
        access_mode="QUESTION_MAJOR",
    )

    reqs_same = (
        ScopedSavedOperationRequest(
            operation_id="OP_JOINT",
            scope_key=key_rm,
            job_kind="QUERY",
            query_ref=jq.ref,
            predicate_ref=jq.condition_predicate_ref,
        ),
        ScopedSavedOperationRequest(
            operation_id="OP_COND",
            scope_key=key_rm,
            job_kind="QUERY",
            query_ref=cq.ref,
            predicate_ref=cq.condition_predicate_ref,
        ),
    )
    batch_res = execute_scoped_prepared_saved_batches(
        requests=reqs_same,
        admission_factories_by_group={key_rm.compatibility_tuple(): fx["make_admission"]},
        production_mode=True,
        allow_test_only=False,
        strict_single_group=True,
        verify_against_single_query_reference=True,
    )
    _must(
        batch_res["group_count"] == 1
        and batch_res["prepared_sessions_built"] == 1
        and batch_res["actual_operation_reads"] == 2
        and batch_res["reference_parity_checked"] == 2,
        f"T15 shared session reuse failed: {batch_res}",
    )

    # Separated access modes (RESPONDENT_MAJOR vs QUESTION_MAJOR) must miss/split groups
    reqs_mixed = reqs_same + (
        ScopedSavedOperationRequest(
            operation_id="OP_QM",
            scope_key=key_qm,
            job_kind="QUERY",
            query_ref=jq.ref,
            predicate_ref=jq.condition_predicate_ref,
        ),
    )
    _must_raise(
        PreparedSavedI03Error,
        lambda: execute_scoped_prepared_saved_batches(
            requests=reqs_mixed,
            admission_factories_by_group={
                key_rm.compatibility_tuple(): fx["make_admission"],
                key_qm.compatibility_tuple(): fx["make_admission"],
            },
            strict_single_group=True,
        ),
        match="SCOPE_DRIFT_REFUSED",
        label="changed access_mode under strict_single_group",
    )
    split_res = execute_scoped_prepared_saved_batches(
        requests=reqs_mixed,
        admission_factories_by_group={
            key_rm.compatibility_tuple(): fx["make_admission"],
            key_qm.compatibility_tuple(): fx["make_admission"],
        },
        strict_single_group=False,
    )
    _must(split_res["group_count"] == 2 and split_res["prepared_sessions_built"] == 2, "distinct access modes did not split")

    # Refusal of allow_test_only=True in production
    _must_raise(
        PreparedSavedI03Error,
        lambda: execute_scoped_prepared_saved_batches(
            requests=reqs_same,
            admission_factories_by_group={key_rm.compatibility_tuple(): fx["make_admission"]},
            production_mode=True,
            allow_test_only=True,
        ),
        match="PRODUCTION_REFUSES_ALLOW_TEST_ONLY",
        label="allow_test_only in production",
    )

    # Live non-SRC04 R157 country carrier multi-packet 1-session reuse proof (SRC22 GSS2016)
    gss_dir = _workspace_root() / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/gss_carriers_ro/SRC22_GSS2016"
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
            work_dir=tmp_path / "t15_src22",
        )
        prep = ectx["prepared"]
        ax_map = dict(ectx["axis_specs_by_name"])
        packets_in = []
        for idx_p, budget_p in enumerate((1, 2)):
            prosp = compile_prospective_wave_form_workload(
                source_id="SRC22",
                wave_label="GSS_2016",
                edition_sha256=prep.physical_receipt.source_sha256,
                partition_key=prep.partition_key,
                projection=prep.projection,
                release_identity=prep.release_identity,
                physical_receipt=prep.physical_receipt,
                od_document={},
                candidate_fields=("conarmy", "conpress"),
                axis_specs_override=ax_map,
                principal_decision_ref=_mk_ref("PRINCIPAL_DECISION", f"t15p{idx_p}"),
                source_permission_ref=_mk_ref("SOURCE_PERMISSION", f"t15p{idx_p}"),
                scientific_permission_refs=(_mk_ref("SCIENTIFIC_PERMISSION", f"t15p{idx_p}"),),
                source_factory_ref=_mk_ref("SOURCE_FACTORY", f"t15p{idx_p}"),
                execution_budget=budget_p,
            )
            p_prod = tmp_path / f"t15_prod_{idx_p}"
            bf = write_country_issuance_bundle(
                prosp.compiled_bundle,
                output_dir=tmp_path / f"t15_iss_{idx_p}",
                physical_receipt=prep.physical_receipt,
                release_identity=prep.release_identity,
                product_root=p_prod,
            )
            packets_in.append({
                "packet_path": bf["packet_path"],
                "packet_sha256": bf["packet_sha256"],
                "decision_path": bf["decision_path"],
                "decision_sha256": bf["decision_sha256"],
                "product_root": p_prod,
                "recipe_binding": bf["recipe_binding"],
                "result_use_current": make_pinned_result_use_resolver(bf["result_use_path"], bf["result_use_sha256"]),
            })
        with PortableObservationHarness("t15_multi_pkt") as h15:
            mp_out = execute_multi_packet_wave_partition_pipeline(
                ectx["estate"], prep, packets=tuple(packets_in)
            )
        snap15 = h15.snapshot()
        _must(
            mp_out["packet_count"] == 2 and snap15.session_builds == 1 and snap15.publications == 2,
            f"expected 1 CountryWorkloadSession across 2 packets, got {snap15}",
        )


# ===========================================================================
# 4. T16: RESTART-SAFE ATOMIC POINTER STORE, INTERRUPTS, RACE & REVOCATIONS
# ===========================================================================


def test_t16_restart_safe_atomic_pointer_cas_race_interrupt_revocation_and_eviction(tmp_path):
    store = AtomicClosurePointerStore(tmp_path / "t16_store")
    binding = CurrentPointerBinding(
        source_ref=_mk_ref("C11LogicalRelease", "t16-src"),
        transport_id="S2F_DURABLE_CLOSURE",
        pointer_slot="SRC22_MAIN",
        authority_digest="1" * 64,
        registry_digest="2" * 64,
        semantics_ref=_mk_ref("ResponseSemantics", "t16-sem"),
        schema_version="S2F@1",
        compiler_digest="3" * 64,
    )

    def _mk_closure_body(tag: str) -> tuple[Path, str]:
        rid = hashlib.sha256(tag.encode("utf-8")).hexdigest()
        d = tmp_path / f"raw_{tag}"
        d.mkdir(parents=True)
        (d / "ROOT_IDENTITY.txt").write_text(rid + "\n", encoding="utf-8")
        (d / "payload.json").write_text(canonical_json({"tag": tag, "root": rid}), encoding="utf-8")
        return d, rid

    d1, r1 = _mk_closure_body("v1")
    d2, r2 = _mk_closure_body("v2")
    d2_race, r2_race = _mk_closure_body("v2_race")
    d_unreferenced, r_unref = _mk_closure_body("v_unref")

    # Promote v1 and double-replay idempotently
    p1 = store.stage_and_promote(binding=binding, source_closure_dir=d1, root_identity=r1, expected_previous_root=None)
    _must(p1["generation"] == 1 and p1["root_identity"] == r1 and p1["replayed_idempotent"] is False, "v1 promote")
    p1_replay = store.stage_and_promote(binding=binding, source_closure_dir=d1, root_identity=r1, expected_previous_root=None)
    p1_replay2 = store.stage_and_promote(binding=binding, source_closure_dir=d1, root_identity=r1, expected_previous_root=None)
    _must(p1_replay["replayed_idempotent"] is True and p1_replay2["generation"] == 1, "idempotent double replay")

    # Interrupt BEFORE pointer swap leaves v1 current and complete
    class _SimCrash(RuntimeError):
        pass

    _must_raise(
        _SimCrash,
        lambda: store.stage_and_promote(
            binding=binding, source_closure_dir=d2, root_identity=r2, expected_previous_root=r1,
            interrupt_hook=lambda stage: (_ for _ in ()).throw(_SimCrash("pre")) if stage == "BEFORE_POINTER_SWAP" else None,
        ),
        label="pre-swap crash",
    )
    cur_after_pre = store.read_current(pointer_slot="SRC22_MAIN", expected_binding=binding)
    _must(cur_after_pre["root_identity"] == r1 and cur_after_pre["generation"] == 1, "pre-swap crash corrupted v1")

    # Interrupt AFTER pointer swap leaves v2 current and complete
    _must_raise(
        _SimCrash,
        lambda: store.stage_and_promote(
            binding=binding, source_closure_dir=d2, root_identity=r2, expected_previous_root=r1,
            interrupt_hook=lambda stage: (_ for _ in ()).throw(_SimCrash("post")) if stage == "AFTER_POINTER_SWAP" else None,
        ),
        label="post-swap crash",
    )
    cur_after_post = store.read_current(pointer_slot="SRC22_MAIN", expected_binding=binding)
    _must(cur_after_post["root_identity"] == r2 and cur_after_post["generation"] == 2, "post-swap crash lost v2")

    # Competing writer racing against stale expected_previous_root=r1 fails closed with CAS conflict
    _must_raise(
        DurableEmpiricalClosureError,
        lambda: store.stage_and_promote(
            binding=binding, source_closure_dir=d2_race, root_identity=r2_race, expected_previous_root=r1
        ),
        match="CAS_CONFLICT",
        label="competing writer stale CAS base",
    )
    _must(store.read_current(pointer_slot="SRC22_MAIN")["root_identity"] == r2, "race altered current winner")

    # Unreferenced private body in bodies_dir must be refused before use
    shutil.copytree(d_unreferenced, store.bodies_dir / r_unref)
    _must_raise(
        DurableEmpiricalClosureUntrusted,
        lambda: store.read_body_by_root(pointer_slot="SRC22_MAIN", root_identity=r_unref),
        match="UNREFERENCED_PRIVATE_BODY_REFUSED",
        label="unreferenced private body read",
    )

    # Rollback requires live current permission recheck
    perm_ok = {"allow": False}
    _must_raise(
        DurableEmpiricalClosureUntrusted,
        lambda: store.rollback_pointer(
            binding=binding, target_root_identity=r1, current_permission_check=lambda _b, _r: perm_ok["allow"]
        ),
        match="ROLLBACK_CURRENT_PERMISSION_DENIED",
        label="rollback when current permission denied",
    )
    perm_ok["allow"] = True
    rb = store.rollback_pointer(
        binding=binding, target_root_identity=r1, current_permission_check=lambda _b, _r: perm_ok["allow"]
    )
    _must(rb["root_identity"] == r1 and rb["generation"] == 3, "rollback to v1 failed")

    # Revoke v2 permanently; rollback to v2 and rollback of revocation MUST fail closed
    store.revoke_root(r2, reason="CUSTODIAN_WITHDRAWAL")
    _must_raise(
        DurableEmpiricalClosureError,
        lambda: store.rollback_revocation(r2),
        match="REVOCATION_ROLLBACK_FORBIDDEN",
        label="rolling back a revocation",
    )
    _must_raise(
        DurableEmpiricalClosureUntrusted,
        lambda: store.rollback_pointer(
            binding=binding, target_root_identity=r2, current_permission_check=lambda _b, _r: True
        ),
        match="ROLLBACK_TO_REVOKED_ROOT_REFUSED",
        label="rolling back data pointer onto revoked v2",
    )

    # Lawful eviction removes unreferenced bodies while keeping current r1 and revocation ledger intact
    ev = store.evict_unreferenced(retain_history=False)
    _must(r_unref in ev["evicted_bodies"] and r2 in ev["evicted_bodies"], f"eviction missed unreferenced bodies: {ev}")
    _must(ev["revocations_intact"] == 1 and store.read_current(pointer_slot="SRC22_MAIN")["root_identity"] == r1, "active root lost")


# ===========================================================================
# 5. T21: I05 8-CELL CONTROL (4 SUPPORTED + 4 EMPTY) & RECURSIVE HANDOFF
# ===========================================================================


def test_t21_i05_eight_cell_control_heterogeneous_frontier_recursive_roles_and_refusals():
    # 10 respondents across G in {0, 1, 2, 3} with baseline ALL P(Y=1) = 4/10 = 2/5:
    #   G=0: 3 cases -> P(Y=1) = 2/3 != 2/5 (SUPPORTED; H=1 gives P(Y=1)=1 != 2/3 in Gen N+1!)
    #   G=1: 2 cases -> P(Y=1) = 1   != 2/5 (SUPPORTED)
    #   G=2: 2 cases -> P(Y=1) = 0   != 2/5 (SUPPORTED)
    #   G=3: 3 cases -> P(Y=1) = 0   != 2/5 (SUPPORTED)
    #   G in {4, 5, 6, 7}: 0 cases -> raw_denominator=0 (4 ELIGIBLE_EMPTY!)
    rows = [
        {"id": "R0a", "responses": {"G": 0, "H": 1, "Y": 1}},
        {"id": "R0b", "responses": {"G": 0, "H": 0, "Y": 1}},
        {"id": "R0c", "responses": {"G": 0, "H": 0, "Y": 0}},
        {"id": "R1a", "responses": {"G": 1, "H": 1, "Y": 1}},
        {"id": "R1b", "responses": {"G": 1, "H": 0, "Y": 1}},
        {"id": "R2a", "responses": {"G": 2, "H": 1, "Y": 0}},
        {"id": "R2b", "responses": {"G": 2, "H": 0, "Y": 0}},
        {"id": "R3a", "responses": {"G": 3, "H": 1, "Y": 0}},
        {"id": "R3b", "responses": {"G": 3, "H": 0, "Y": 0}},
        {"id": "R3c", "responses": {"G": 3, "H": 0, "Y": 0}},
    ]
    src = native_q._build_source("O7_T21_8CELL", rows, question_namespace="T21_Q")
    qauth = native_q._query_authority("O7_T21_QA")
    dauth = disc_ex._d_auth("o7-t21-8cell")
    dauth_gen2 = disc_ex._d_auth("o7-t21-gen2")
    all_p = native_q._branch_predicate(src, qauth, tag="all")
    yq = native_q._query(src, qauth, all_p, ("Y",), tag="y-tmpl")

    g_preds = [
        native_q._predicate(src, qauth, native_q._response_leaf(src, qauth, "G", val), tag=f"g_{val}")
        for val in range(8)
    ]
    h1_pred = native_q._predicate(src, qauth, native_q._response_leaf(src, qauth, "H", 1), tag="h_1")

    atoms = [disc_ex._atom("ALL", all_p, "BRANCH")] + [
        disc_ex._atom(f"G_{v}", g_preds[v], "RESPONSE") for v in range(8)
    ]
    grammar = disc_ex._grammar(
        operation="I03-OP-o7-t21-8cell",
        atoms=atoms,
        templates=[disc_ex._qt("Y", yq)],
        rules=[
            disc_ex._rule(
                "rule_8cell",
                "RECURSIVE_SUBGROUP_FORK",
                "SINGLE_ATOM",
                atom_ids=tuple(f"G_{v}" for v in range(8)),
                baseline_atom_id="ALL",
                query_template_id="Y",
                validation={"kind": "DISTRIBUTION_DIFFERS_FROM_BASELINE"},
            )
        ],
        k=2,
    )
    disc_auth = disc_ex._discovery_authority(src, grammar, dauth, tag="o7-t21-8cell")
    reg = native_q._registry(src, qauth, dauth, dauth_gen2)
    pred_tuple = (all_p, *g_preds)

    ho_res = execute_exact_bounded_discovery_with_handoffs(
        repository=src["repo"],
        discovery_authority=disc_auth,
        authority_registry=reg,
        release_refs=(src["release_ref"],),
        predicate_catalog=pred_tuple,
        query_template_catalog=(yq,),
    )
    _must(len(ho_res.handoffs) == 4, f"expected 4 recursive handoffs on 8-cell control, got {len(ho_res.handoffs)}")

    rec21 = reconcile_i05_frontier_and_recursive_roles(
        discovery=ho_res.discovery_result,
        discovery_authority=disc_auth,
        recursive_handoffs=ho_res.handoffs,
        require_complete_coverage=True,
    )
    _must(
        len(rec21["supported"]) == 4
        and len(rec21["eligible_empty"]) == 4
        and len(rec21["rejected"]) == 0
        and len(rec21["untested_pending"]) == 0
        and rec21["untested_counted_as_measured_null"] is False
        and len(rec21["verified_recursive_handoffs"]) == 4,
        f"8-cell reconciliation mismatch: {rec21}",
    )

    # Generation N+1 recursive child consuming generation N G=0 parent handoff
    g0_ho = next(
        ho for ho in ho_res.handoffs
        if '"exact_value":"0"' in canonical_json(ho.winning_predicate.predicate_ast)
    )
    parent_atom_dict = recursive_parent_atom(g0_ho, "PARENT_G0")
    yq_child = native_q._query(src, qauth, g0_ho.winning_predicate, ("Y",), tag="y-child")
    child_grammar = disc_ex._grammar(
        operation="I03-OP-o7-t21-gen2",
        atoms=[parent_atom_dict, disc_ex._atom("H1", h1_pred, "RESPONSE")],
        templates=[disc_ex._qt("YC", yq_child)],
        rules=[
            disc_ex._rule(
                "rule_gen2",
                "RECURSIVE_SUBGROUP_FORK",
                "SINGLE_ATOM",
                atom_ids=("H1",),
                baseline_atom_id="PARENT_G0",
                query_template_id="YC",
                validation={"kind": "DISTRIBUTION_DIFFERS_FROM_BASELINE"},
            )
        ],
        k=2,
    )
    child_auth = disc_ex._discovery_authority(src, child_grammar, dauth_gen2, tag="o7-t21-gen2")
    child_res = execute_exact_bounded_discovery_with_handoffs(
        repository=src["repo"],
        discovery_authority=child_auth,
        authority_registry=reg,
        release_refs=(src["release_ref"],),
        predicate_catalog=(g0_ho.winning_predicate, h1_pred, *pred_tuple),
        query_template_catalog=(yq_child,),
    )
    child_cid = str(child_res.discovery_result.receipts[0].candidate_identity["candidate_id"])
    rec_child = reconcile_i05_frontier_and_recursive_roles(
        discovery=child_res.discovery_result,
        discovery_authority=child_auth,
        recursive_handoffs=child_res.handoffs,
        parent_handoffs_by_candidate={child_cid: (g0_ho,)},
    )
    _must(len(rec_child["supported"]) == 1, f"generation N+1 child reconciliation failed: {rec_child}")

    # Negative controls: truncated coverage with untested hypothesis must refuse completion & never become measured null
    cids_plus_untested = tuple(sorted(rec21["supported"] + rec21["eligible_empty"])) + ("CAND_UNTESTED_99",)
    _must_raise(
        S04I05ReceptionError,
        lambda: reconcile_i05_frontier_and_recursive_roles(
            discovery=ho_res.discovery_result,
            discovery_authority=disc_auth,
            expected_candidate_ids=cids_plus_untested,
            require_complete_coverage=True,
        ),
        match="TRUNCATED_FRONTIER_COVERAGE_REFUSED",
        label="untested candidate disguised as complete frontier",
    )
    partial_rec = reconcile_i05_frontier_and_recursive_roles(
        discovery=ho_res.discovery_result,
        discovery_authority=disc_auth,
        expected_candidate_ids=cids_plus_untested,
        require_complete_coverage=False,
    )
    _must(
        partial_rec["untested_pending"] == ("CAND_UNTESTED_99",)
        and "CAND_UNTESTED_99" not in partial_rec["eligible_empty"],
        "untested candidate leaked into measured null",
    )
    # Heterogeneous 4-state frontier: G_0 (SUPPORTED, P(Y=1)=2/3 != 2/5), G_4 (ELIGIBLE_EMPTY, n=0),
    # H_0 (REJECTED: 6 cases with 2 Y=1 -> wait: H=1 has 4 cases: R0a(1), R1a(1), R2a(0), R3a(0) -> P(Y=1|H=1)=2/4=1/2 != 2/5;
    # let's build exact cohort EQUAL_2_5 with 5 members R0a(1), R1a(1), R2a(0), R2b(0), R3a(0) -> P(Y=1)=2/5 == baseline -> REJECTED!)
    eq_pred = native_q._branch_predicate(
        src, qauth,
        members=(src["respondents"]["R0a"], src["respondents"]["R1a"], src["respondents"]["R2a"], src["respondents"]["R2b"], src["respondents"]["R3a"]),
        tag="eq_2_5",
    )
    dauth_het = disc_ex._d_auth("o7-t21-het4")
    het_grammar = disc_ex._grammar(
        operation="I03-OP-o7-t21-het4",
        atoms=[
            disc_ex._atom("ALL", all_p, "BRANCH"),
            disc_ex._atom("G_0", g_preds[0], "RESPONSE"),
            disc_ex._atom("G_4", g_preds[4], "RESPONSE"),
            disc_ex._atom("EQ_BASE", eq_pred, "BRANCH"),
        ],
        templates=[disc_ex._qt("Y", yq)],
        rules=[
            disc_ex._rule(
                "rule_het4",
                "RECURSIVE_SUBGROUP_FORK",
                "SINGLE_ATOM",
                atom_ids=("G_0", "G_4", "EQ_BASE"),
                baseline_atom_id="ALL",
                query_template_id="Y",
                validation={"kind": "DISTRIBUTION_DIFFERS_FROM_BASELINE"},
            )
        ],
        k=2,
    )
    het_auth = disc_ex._discovery_authority(src, het_grammar, dauth_het, tag="o7-t21-het4")
    het_res = execute_exact_bounded_discovery_with_handoffs(
        repository=src["repo"],
        discovery_authority=het_auth,
        authority_registry=native_q._registry(src, qauth, dauth_het),
        release_refs=(src["release_ref"],),
        predicate_catalog=(all_p, g_preds[0], g_preds[4], eq_pred),
        query_template_catalog=(yq,),
    )
    het_cids = tuple(sorted(str(r.candidate_identity["candidate_id"]) for r in het_res.discovery_result.receipts)) + ("CAND_UNTESTED_HET",)
    het_rec = reconcile_i05_frontier_and_recursive_roles(
        discovery=het_res.discovery_result,
        discovery_authority=het_auth,
        recursive_handoffs=het_res.handoffs,
        expected_candidate_ids=het_cids,
        require_complete_coverage=False,
    )
    _must(
        len(het_rec["supported"]) == 1
        and len(het_rec["eligible_empty"]) == 1
        and len(het_rec["rejected"]) == 1
        and het_rec["untested_pending"] == ("CAND_UNTESTED_HET",),
        f"heterogeneous 4-state partition failed: {het_rec}",
    )


# ===========================================================================
# 6. T22: FIVE-FATE BATCH ACCOUNTING & INTERRUPTED RESUME EQUIVALENCE
# ===========================================================================


def test_t22_batch_unit_five_disjoint_fates_interrupted_resume_parity_and_refusals():
    rel_ref = _mk_ref("C11LogicalRelease", "t22-rel-a")
    rel_other = _mk_ref("C11LogicalRelease", "t22-rel-b")
    units = tuple(
        BatchUnitSpec(
            job_kind="QUERY" if i < 4 else "DISCOVERY",
            job_ref=_mk_ref("EmpiricalQuerySpec", f"t22-u{i}"),
            release_refs=(rel_ref,),
        )
        for i in range(5)
    )
    manifest = BatchManifest(units=units)
    sorted_hashes = tuple(u.unit_hash for u in manifest.units)

    def _fate_for(uh: str) -> tuple[str, str | None, str]:
        idx = sorted_hashes.index(uh)
        if idx == 0:
            return ("COMPLETED", hashlib.sha256(b"root0").hexdigest(), "ok0")
        if idx == 1:
            return ("REFUSED", None, "UNGRANTED_SELECTOR")
        if idx == 2:
            return ("HELD", None, "LOW_SUPPORT_HOLD")
        if idx == 3:
            return ("EXCLUDED", None, "NOT_ADMINISTERED_ON_FORM")
        return ("COMPLETED", hashlib.sha256(b"root4").hexdigest(), "ok4")

    # Uninterrupted reference run
    uninterrupted = execute_checkpointed_batch_with_fate_accounting(
        manifest=manifest,
        expected_release_refs=(rel_ref,),
        unit_evaluator=lambda u, _att: _fate_for(u.unit_hash),
        claim_complete=True,
    )
    _must(
        len(uninterrupted["completed"]) == 2
        and len(uninterrupted["refused"]) == 1
        and len(uninterrupted["held"]) == 1
        and len(uninterrupted["excluded"]) == 1
        and len(uninterrupted["pending"]) == 0
        and uninterrupted["retry_attempts"] == 0,
        f"uninterrupted 5-fate counts wrong: {uninterrupted}",
    )

    # Interrupted pass 1 (budget=3, with unit[1] suffering TRANSIENT_INTERRUPT on attempt 1)
    def _interrupted_eval_p1(u: BatchUnitSpec, att: int) -> tuple[str, str | None, str]:
        if u.unit_hash == sorted_hashes[1] and att == 1:
            return ("TRANSIENT_INTERRUPT", None, "SIMULATED_WORKER_KILL")
        return _fate_for(u.unit_hash)

    pass1 = execute_checkpointed_batch_with_fate_accounting(
        manifest=manifest,
        expected_release_refs=(rel_ref,),
        unit_evaluator=_interrupted_eval_p1,
        max_units_budget=3,
        claim_complete=False,
    )
    _must(len(pass1["pending"]) == 3 and pass1["is_complete"] is False, f"pass1 pending mismatch: {pass1}")

    # Changed budget disguised as complete must refuse
    _must_raise(
        BatchIntegrityError,
        lambda: execute_checkpointed_batch_with_fate_accounting(
            manifest=manifest,
            expected_release_refs=(rel_ref,),
            unit_evaluator=_interrupted_eval_p1,
            max_units_budget=3,
            claim_complete=True,
        ),
        match="TRUNCATED_BUDGET_DISGUISED_AS_COMPLETE",
        label="budget truncation disguised as complete",
    )

    # Resume against wrong C11LogicalRelease must refuse
    _must_raise(
        BatchIntegrityError,
        lambda: execute_checkpointed_batch_with_fate_accounting(
            manifest=manifest,
            expected_release_refs=(rel_other,),
            unit_evaluator=lambda u, _a: _fate_for(u.unit_hash),
            prior_checkpoint=pass1,
        ),
        match="release",
        label="cross-release batch resume",
    )

    # Pass 2 resumes from pass1 checkpoint, retries interrupted unit[1] as RETRY, completes remaining NEW_WORK
    resumed = execute_checkpointed_batch_with_fate_accounting(
        manifest=manifest,
        expected_release_refs=(rel_ref,),
        unit_evaluator=lambda u, _att: _fate_for(u.unit_hash),
        prior_checkpoint=pass1,
        claim_complete=True,
    )
    _must(
        resumed["is_complete"] is True
        and resumed["retry_attempts"] == 1
        and resumed["new_work_attempts"] == 5
        and resumed["deduplicated_terminal_history_hash"] == uninterrupted["deduplicated_terminal_history_hash"],
        "interrupted+resumed run did not match uninterrupted deduplicated terminal history",
    )

    # Foreign / missing unit ID refusals
    _must_raise(
        BatchIntegrityError,
        lambda: reconcile_batch_unit_fates(
            manifest=manifest,
            expected_release_refs=(rel_ref,),
            attempts=(),
            declared_unit_hashes=sorted_hashes[:-1],
        ),
        match="MISSING_ISSUED_UNIT_ID",
        label="missing issued unit ID",
    )
    _must_raise(
        BatchIntegrityError,
        lambda: reconcile_batch_unit_fates(
            manifest=manifest,
            expected_release_refs=(rel_ref,),
            attempts=(IssuedUnitAttemptRecord("f" * 64, 1, "NEW_WORK", "HELD"),),
        ),
        match="FOREIGN_ATTEMPT_UNIT_ID",
        label="foreign unit ID in attempts",
    )


# ===========================================================================
# 7. T24: E0 TYPED INCIDENCE, F1 ASKED-ELIGIBLE RECOMPUTATION & ZERO PRESERVATION
# ===========================================================================


def test_t24_e0_typed_incidence_asked_eligible_f1_actual_zeros_and_nonanswer_refusals():
    rows = [
        {"id": "R1", "responses": {"Y": 1}},
        {"id": "R2", "responses": {"Y": 2}},
        {"id": "R3", "responses": {"Y": "98"}},
        {"id": "R4", "responses": {"Y": "99"}},
        {"id": "R5", "responses": {"Y": "source-recorded-no-answer"}},
        {"id": "R6", "responses": {"Y": "97"}},
        {"id": "R7", "responses": {"Y": 1}},
        {"id": "R8", "responses": {"Y": 2}},
    ]
    src = native_q._build_source(
        "O7_T24_E0_F1",
        rows,
        question_namespace="T24_Q",
        risk_sets={"R": {"Y": {"R1", "R2", "R3", "R4", "R5", "R6"}}},
        nonmember_routing_state="NOT_ASKED",
        event_states={
            ("R3", "Y"): "DK",
            ("R4", "Y"): "REFUSAL",
            ("R5", "Y"): "MISSING",
            ("R6", "Y"): "SOURCE_SPECIFIC_SPECIAL",
        },
    )
    src["target_domains"] = {"Y": ("1", "2", "3")}
    qa = native_q._query_authority("O7_T24_QA")
    pred_all = native_q._branch_predicate(src, qa, tag="all")
    q_ae = native_q._query(src, qa, pred_all, ("Y",), tag="t24-ae", asked_eligible_raw=True)
    exec_ae = native_q._run(src, qa, pred_all, q_ae)

    e0_country = derive_first_consumer_e0_incidence(
        query=q_ae,
        execution=exec_ae,
        declared_substantive_menu=("1", "2", "3"),
        scope_grain="COUNTRY_PARTITION",
        country_or_partition_id="USA_2016",
        strata_label="BALLOT_A",
        inapplicable_excluded_n=2,
    )
    em = e0_country.material()
    _must(em["totals"]["raw_frame_total_n"] == 8 and em["totals"]["eligible_n"] == 6, f"frame/eligible totals: {em['totals']}")
    _must(em["totals"]["answered_substantive_n"] == 2 and em["totals"]["typed_nonanswer_n"] == 4, "answered vs nonanswer")
    _must(em["actual_substantive_zeros_retained"] == 1, "menu value '3' actual zero was collapsed")
    _must(em["asked_eligible_raw_distribution_v1"] is not None, "ASKED_ELIGIBLE_RAW_DISTRIBUTION_V1 missing")
    _must(
        em["typed_nonanswer_cells"] == {"DK": 1, "REFUSAL": 1, "MISSING": 1, "SOURCE_SPECIFIC_SPECIAL": 1, "MULTIPLE_MENTIONS": 0},
        f"nonanswer breakdown wrong: {em['typed_nonanswer_cells']}",
    )

    # Pooled vs Country separation refusal & nonresponse-as-substantive refusals
    _must_raise(
        S04KnowledgeError,
        lambda: derive_e0_f1_typed_incidence(
            query=q_ae, execution=exec_ae, declared_substantive_menu=("1", "2", "3"),
            scope_grain="POOLED_WAVE", country_or_partition_id="USA_2016",
        ),
        match="POOLED_WAVE cannot be mislabeled",
        label="pooled wave mislabeled as country",
    )
    for bad_state in ("REFUSAL", "DK", "NO_OPINION", "INAPPLICABLE_SKIP", "MULTIPLE_MENTIONS", "NONRESPONSE"):
        _must_raise(
            S04KnowledgeError,
            lambda b=bad_state: derive_e0_f1_typed_incidence(
                query=q_ae, execution=exec_ae, declared_substantive_menu=("1", "2", b),
                scope_grain="POOLED_WAVE",
            ),
            match="smuggled",
            label=f"nonanswer {bad_state} smuggled as substantive outcome",
        )


# ===========================================================================
# 8. T25: BIDIRECTIONAL F2 P(A,B,C | D) AND P(D | A,B,C) ON ASYMMETRIC SUPPORT
# ===========================================================================


def test_t25_bidirectional_f2_asymmetric_handcount_double_conditioned_and_refusals(tmp_path):
    rows = [
        {"id": "R1", "responses": {"A": 1, "B": 0, "C": 1, "D": 1, "S": 1}},
        {"id": "R2", "responses": {"A": 1, "B": 0, "C": 1, "D": 1, "S": 1}},
        {"id": "R3", "responses": {"A": 1, "B": 0, "C": 1, "D": 0, "S": 1}},
        {"id": "R4", "responses": {"A": 0, "B": 1, "C": 0, "D": 1, "S": 1}},
        {"id": "R5", "responses": {"A": 0, "B": 0, "C": 0, "D": 0, "S": 0}},
        {"id": "R6", "responses": {"A": 1, "B": 0, "C": 1, "D": 0, "S": 0}},
    ]
    src = native_q._build_source("O7_T25_ASYM", rows, question_namespace="T25_Q")
    qa = native_q._query_authority("O7_T25_QA")
    pred = native_q._branch_predicate(src, qa, tag="all")
    q5 = native_q._query(src, qa, pred, ("A", "B", "C", "D", "S"), tag="q5")
    actual5 = native_q._run(src, qa, pred, q5)
    s04_5 = receive_s04_i03_research(query=q5, execution=actual5)
    ws5 = S04GeneralJointWorkspace(knowledge=s04_5, expected_knowledge_ref=s04_5.ref)

    pooled_f2 = derive_bidirectional_f2_conditionals(
        ws5,
        left_axes=(0, 1, 2),
        right_axes=(3,),
        scope_grain="POOLED_WAVE",
    ).material()
    _must(pooled_f2["shared_overlap_resolved_n"] == 6, "pooled overlap n")
    fwd_d1 = next(t for t in pooled_f2["forward_left_given_right"] if t["given_right_states"] == ["1"])
    _must(fwd_d1["conditional_denominator_n"] == 3, "P(A,B,C | D=1) denom")
    c_101_d1 = next(c for c in fwd_d1["distribution_cells"] if c["output_states"] == ["1", "0", "1"])
    _must(c_101_d1["raw_fraction_of_selected_full_cases"] == {"$exact_fraction": [2, 3]}, "P(1,0,1 | D=1) != 2/3")

    rev_101 = next(t for t in pooled_f2["reverse_right_given_left"] if t["given_left_states"] == ["1", "0", "1"])
    _must(rev_101["conditional_denominator_n"] == 4, "P(D | 1,0,1) denom != 4")
    d1_given_101 = next(c for c in rev_101["distribution_cells"] if c["output_states"] == ["1"])
    _must(d1_given_101["raw_fraction_of_selected_full_cases"] == {"$exact_fraction": [1, 2]}, "P(D=1 | 1,0,1) != 1/2")

    # Double-conditioned country-specific table (given S="1")
    country_f2 = derive_bidirectional_f2_conditionals(
        ws5,
        left_axes=(0, 1, 2),
        right_axes=(3,),
        fixed_strata={4: "1"},
        scope_grain="COUNTRY_PARTITION",
        country_or_partition_id="C_S1",
    ).material()
    _must(country_f2["shared_overlap_resolved_n"] == 4, "country S=1 overlap n")
    rev_101_s1 = next(t for t in country_f2["reverse_right_given_left"] if t["given_left_states"] == ["1", "0", "1"])
    d1_s1 = next(c for c in rev_101_s1["distribution_cells"] if c["output_states"] == ["1"])
    _must(d1_s1["raw_fraction_of_selected_full_cases"] == {"$exact_fraction": [2, 3]}, "P(D=1 | 1,0,1, S=1) != 2/3")

    # Also verify S04DynamicResearchSession.ask_bidirectional_f2 over a VerifiedDirectEstate
    fx25 = build_synthetic_binary_estate_and_workload(
        tag="O7T25DYN",
        rows=[{k: v for k, v in r["responses"].items()} for r in rows],
        variables=("A", "B", "C", "D", "S"),
        estate_root=tmp_path / "t25_dyn_estate",
        joint_targets=("A", "B", "C", "D", "S"),
        conditional_target="D",
        conditional_filters={"A": 1},
    )
    adm25 = fx25["make_admission"]()
    jq25 = fx25["joint_query"]
    with S04DynamicResearchSession(
        executor=adm25._executor,
        sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION,
    ) as dyn_sess:
        _, dyn_f2 = dyn_sess.ask_bidirectional_f2(
            S04DynamicQuestion(query_ref=jq25.ref, predicate_ref=exact_ref(jq25.condition_predicate_ref)),
            left_axes=(0, 1, 2),
            right_axes=(3,),
            fixed_strata={4: "1"},
            scope_grain="COUNTRY_PARTITION",
            country_or_partition_id="C_S1",
        )
    _must(dyn_f2.material()["shared_overlap_resolved_n"] == 4, "S04DynamicResearchSession.ask_bidirectional_f2 failed")

    # Refusals: causal interpretation, matrix transposition, out-of-domain conditioner
    _must_raise(
        S04GeneralAlgebraError,
        lambda: derive_bidirectional_f2_conditionals(ws5, left_axes=(0, 1, 2), right_axes=(3,), claim_causal_direction=True),
        match="CAUSAL_INTERPRETATION",
        label="causal interpretation of F2 conditional",
    )
    _must_raise(
        S04GeneralAlgebraError,
        lambda: derive_bidirectional_f2_conditionals(
            ws5, left_axes=(0, 1, 2), right_axes=(3,), reject_transposition_matrix={"transposed": True}
        ),
        match="TRANSPOSITION_REFUSED",
        label="inversion by matrix transposition",
    )
    _must_raise(
        S04GeneralAlgebraError,
        lambda: derive_bidirectional_f2_conditionals(ws5, left_axes=(0, 1, 2), right_axes=(3,), fixed_strata={4: "999"}),
        match="outside exact source domain",
        label="conditioning outside declared domain",
    )


# ===========================================================================
# 9. T26: SPARSE EXACT F4 (<=16,384 PARITY, 128x129, XOR TRIPLES, CELL STATES)
# ===========================================================================


def _make_sparse_query_from_dense(dense_q: EmpiricalQuerySpec, *, structural_impossibility_cells=(), suppressed_cells=()):
    topo = {
        **dict(dense_q.target_arity_and_topology),
        "sparse_observed_support": True,
    }
    if structural_impossibility_cells:
        topo["structural_impossibility_cells"] = list(structural_impossibility_cells)
    if suppressed_cells:
        topo["suppressed_cells"] = list(suppressed_cells)
    sem_fields = {
        **dict(dense_q.semantic_fields),
        "target_arity_and_topology": topo,
    }
    return EmpiricalQuerySpec(
        typed_state=dense_q.typed_state,
        authority_snapshot_refs=dense_q.authority_snapshot_refs,
        dependency_refs=dense_q.dependency_refs,
        producer_replay_locator_or_reference_root=_mk_ref("SparseQReplay", dense_q.content_hash[:16]),
        **sem_fields,
    )


def test_t26_sparse_exact_f4_16384_agreement_128x129_xor_triples_and_cell_state_refusals():
    # 1. Dense vs Sparse exact equivalence on 3-way XOR triples + opposite XOR triple separation
    def _build_xor(parity: int, tag: str):
        r = [
            {"id": f"R{x}{y}", "responses": {"X": x, "Y": y, "Z": x ^ y ^ parity}}
            for x, y in product((0, 1), repeat=2)
        ]
        s = native_q._build_source(tag, r, question_namespace=f"NS_{tag}")
        qa = native_q._query_authority(tag)
        pr = native_q._branch_predicate(s, qa, tag="all")
        qd = native_q._query(s, qa, pr, ("X", "Y", "Z"), tag="dense")
        qs = _make_sparse_query_from_dense(qd)
        ed = native_q._run(s, qa, pr, qd)
        es = native_q._run(s, qa, pr, qs)
        sd = receive_s04_i03_research(query=qd, execution=ed)
        ss = receive_s04_i03_research(query=qs, execution=es)
        return s, qa, pr, sd, ss

    _, _, _, sd0, ss0 = _build_xor(0, "T26_XOR0")
    _, _, _, sd1, ss1 = _build_xor(1, "T26_XOR1")

    dense_pos0 = [r for r in sd0.material()["complete_cells"] if r["raw_count"] > 0]
    _must(ss0.material()["complete_cells"] == dense_pos0, "dense vs sparse positive cell mismatch")
    ws_d0 = S04GeneralJointWorkspace(knowledge=sd0, expected_knowledge_ref=sd0.ref)
    ws_s0 = S04GeneralJointWorkspace(knowledge=ss0, expected_knowledge_ref=ss0.ref)
    ws_s1 = S04GeneralJointWorkspace(knowledge=ss1, expected_knowledge_ref=ss1.ref)

    for pair in ((0, 1), (1, 2), (0, 2)):
        pd0 = ws_d0.query(S04Projection(pair, {})).material()["complete_output_cells"]
        ps0 = ws_s0.query(S04Projection(pair, {})).material()["complete_output_cells"]
        ps1 = ws_s1.query(S04Projection(pair, {})).material()["complete_output_cells"]
        _must(pd0 == ps0 == ps1, f"XOR pairwise marginals differed on {pair}")
    _must(ss0.material()["complete_cells"] != ss1.material()["complete_cells"], "opposite XOR 3-way joints collapsed")

    # 2. 128 x 129 (16,512 cells > MAX_CELLS=16,384) represented cleanly in S04 without inventing missing cells!
    observed_pairs = ((0, 0), (0, 128), (127, 128), (64, 65))
    rows26 = [
        {"id": f"R{i}", "responses": {"A": va, "B": vb}}
        for i, (va, vb) in enumerate(observed_pairs)
    ]
    src26 = native_q._build_source("O7_T26_128x129", rows26, question_namespace="T26_WIDE")
    src26["target_domains"] = {
        "A": tuple(str(i) for i in range(128)),
        "B": tuple(str(i) for i in range(129)),
    }
    qa26 = native_q._query_authority("O7_T26_128x129")
    pred26 = native_q._branch_predicate(src26, qa26, tag="all")
    dense_128x129 = native_q._query(src26, qa26, pred26, ("A", "B"), tag="128x129")
    q_128x129 = _make_sparse_query_from_dense(
        dense_128x129,
        structural_impossibility_cells=[["127", "0"]],
        suppressed_cells=[["1", "1"]],
    )
    # Confirm dense S04 reception still refuses > 16,384 complete cells
    ex_dense_128x129 = native_q._run(src26, qa26, pred26, dense_128x129)
    _must_raise(
        S04KnowledgeError,
        lambda: receive_s04_i03_research(query=dense_128x129, execution=ex_dense_128x129),
        match="exceeds bounded",
        label="dense S04 128x129 without sparse opt-in",
    )
    ex_128x129 = native_q._run(src26, qa26, pred26, q_128x129)
    s04_wide = receive_s04_i03_research(query=q_128x129, execution=ex_128x129)
    wm = s04_wide.material()
    _must(
        wm["representation_mode"] == "SPARSE_OBSERVED_SUPPORT@1"
        and wm["sparse_full_domain_descriptor"]["total_declared_domain_cardinality"] == 128 * 129
        and len(wm["complete_cells"]) == 4,
        f"128x129 sparse representation invented cells or lost descriptor: {len(wm['complete_cells'])}",
    )
    _must(classify_sparse_s04_cell_state(s04_wide, ["0", "128"]) == "OBSERVED_POSITIVE", "observed positive state")
    _must(classify_sparse_s04_cell_state(s04_wide, ["2", "3"]) == "SAMPLING_ZERO", "sampling zero state")
    _must(classify_sparse_s04_cell_state(s04_wide, ["127", "0"]) == "STRUCTURAL_IMPOSSIBILITY", "structural impossibility state")
    _must(classify_sparse_s04_cell_state(s04_wide, ["1", "1"]) == "SUPPRESSED", "suppressed state")
    _must(classify_sparse_s04_cell_state(s04_wide, ["500", "0"]) == "OUT_OF_SCOPE", "out of scope state")

    ws_wide = S04GeneralJointWorkspace(knowledge=s04_wide, expected_knowledge_ref=s04_wide.ref)
    proj_wide = ws_wide.query(S04Projection((0, 1), {}), sparse_output=True).material()
    _must(len(proj_wide["complete_output_cells"]) == 4 and proj_wide["raw_selected_full_case_n"] == 4, "sparse workspace query")
    _must_raise(
        S04GeneralAlgebraError,
        lambda: ws_wide.query(S04Projection((0, 1), {}), sparse_output=False),
        match="exceeds 16384",
        label="dense projection over 128x129 without sparse_output=True",
    )

    # Unbounded sparse component domain (> 4096) must refuse in I03
    src_unb = dict(src26)
    src_unb["target_domains"] = {
        "A": tuple(str(i) for i in range(5000)),
        "B": tuple(str(i) for i in range(129)),
    }
    q_unb = _make_sparse_query_from_dense(native_q._query(src_unb, qa26, pred26, ("A", "B"), tag="unb"))
    res_unb = native_q._run(src_unb, qa26, pred26, q_unb)
    _must(
        res_unb.facts[0].typed_state == "INTEGRITY_FAILURE"
        and "bounded cardinality limit" in str(res_unb.facts[0].execution_detail),
        f"unbounded component domain > 4096 did not emit INTEGRITY_FAILURE: {res_unb.facts[0]}",
    )
    _must_raise(
        S04KnowledgeError,
        lambda: receive_s04_i03_research(query=q_unb, execution=res_unb),
        match="bounded cardinality limit",
        label="S04 refusing unbounded sparse component domain > 4096",
    )


# ===========================================================================
# 10. T27: QUALIFIED STATISTICS & PRESERVING THE FOUR REFUSALS
# ===========================================================================


def test_t27_qualified_statistics_four_preserved_refusals_common_risk_mi_and_controls():
    rows = []
    idx = 0
    for xs in (0, 1):
        for xn in (0, 1):
            for _rep in range(2):
                idx += 1
                rows.append({"id": f"R{idx}", "responses": {"XS": xs, "XN": xn, "XC": 1, "Y": xs}})
    src = native_q._build_source("O7_T27_STATS", rows, question_namespace="T27_Q")
    qa = native_q._query_authority("O7_T27_QA")
    pred = native_q._branch_predicate(src, qa, tag="all")
    q = native_q._query(src, qa, pred, ("XS", "XN", "XC", "Y"), tag="q4")
    ex = native_q._run(src, qa, pred, q)
    s04 = receive_s04_i03_research(query=q, execution=ex)
    ws = S04GeneralJointWorkspace(knowledge=s04, expected_knowledge_ref=s04.ref)

    # 1. Default ungranted call preserves ALL FOUR issuable *_NOT_ISSUED refusals!
    base_s04 = ask_s04_common_risk_predictor_evidence(
        knowledge=s04, target_index=3, candidate_indices=(0, 1, 2), context={}
    ).material()
    _must(base_s04["state"] == "COUNTS_AVAILABLE__SCIENTIFIC_METHOD_HELD", "baseline S04 state changed")
    ungranted = qualify_s04_statistical_evidence(workspace=ws, target_axis=3, predictor_axes=(0, 1, 2)).material()
    for gate in (
        "COMPARATIVE_DETERMINICITY_METRIC_NOT_ISSUED",
        "SAMPLING_DESIGN_AND_VARIANCE_NOT_ISSUED",
        "MULTIPLICITY_POSTSELECTION_AND_RANK_STABILITY_NOT_ISSUED",
        "DATA_ADAPTIVE_RECURSIVE_MINORITY_STOPPING_NOT_ISSUED",
    ):
        _must(gate in ungranted["unissued"], f"ungranted gate {gate} was prematurely cleared")

    # 2. Issue all 4 separate method records with frozen AUTHORITY_KINDS grants + T07 R-03 variance receipt
    unc_snap = _mk_allow_snapshot("AUTH_T27_UNC_METHOD", "UNCERTAINTY_METHOD")
    stop_snap = _mk_allow_snapshot("AUTH_T27_STOP_FRONTIER", "DISCOVERY_FRONTIER")
    pop_snap = _mk_allow_snapshot("AUTH_T27_POP", "WEIGHT_DESIGN_ESTIMAND")
    var_snap = _mk_allow_snapshot("AUTH_T27_VAR", "WEIGHT_DESIGN_ESTIMAND")
    reg27 = AuthorityRegistry((unc_snap, stop_snap, pop_snap, var_snap))

    t07_sidecar = SurveyDesignSidecarSpec(
        release_ref=src["release_ref"],
        operation_id="OP_T27_DESIGN",
        respondent_key_field="id",
        household_key_field=None,
        sample_frame_id="FRAME27",
        eligibility_rule_id="ELIG27",
        target_population_estimand="PROP_Y",
        variance_rule="TAYLOR_CLUSTER",
        replicate_scheme="TAYLOR_LINEARIZED",
        psu_by_respondent={f"R{i}": f"P{(i - 1) % 4}" for i in range(1, 9)},
        stratum_by_respondent={f"R{i}": ("S1" if i <= 4 else "S2") for i in range(1, 9)},
        weight_by_respondent={f"R{i}": ("1" if i % 2 else "2") for i in range(1, 9)},
        population_estimand_authority_ref=pop_snap.authority_ref,
        variance_design_authority_ref=var_snap.authority_ref,
    )
    t07_rec = qualify_survey_design_and_variance_sidecar(
        sidecar=t07_sidecar,
        roster_outcomes={r["id"]: r["responses"]["Y"] for r in rows},
        authority_registry=reg27,
    )

    mi_rec = CommonRiskMIMethodRecord(
        method_id="M_COMMON_RISK_MI_V1",
        authority_ref=unc_snap.authority_ref,
        estimand_kind="INCREMENTAL_INFORMATION",
    )
    des_rec = SamplingDesignVarianceMethodRecord(
        method_id="M_DESIGN_VAR_V1",
        authority_ref=var_snap.authority_ref,
        design_receipt_ref=t07_rec.ref,
        design_receipt_material=t07_rec.material(),
    )
    mult_rec = MultiplicityRankStabilityMethodRecord(
        method_id="M_HOLM_SPLIT_V1",
        authority_ref=unc_snap.authority_ref,
        family_size_m=6,
    )
    stop_rec = AdaptiveStoppingMethodRecord(
        method_id="M_ADAPTIVE_STOP_V1",
        authority_ref=stop_snap.authority_ref,
        min_branch_support_n=4,
        min_information_gain_bits_milli=50,
    )

    qualified = qualify_s04_statistical_evidence(
        workspace=ws,
        target_axis=3,
        predictor_axes=(0, 1, 2),
        authority_registry=reg27,
        mi_method=mi_rec,
        design_method=des_rec,
        multiplicity_method=mult_rec,
        stopping_method=stop_rec,
        heldout_workspace=ws,
    ).material()

    _must(qualified["state"] == "QUALIFIED_STATISTICAL_METHODS_APPLIED", "qualified state")
    _must(
        qualified["unissued"] == [
            "MATERIAL_POWER_CAUSALITY_NOT_INFERRED_FROM_ATTITUDE_COTRAVEL",
            "INTERPERSONAL_RELATIONSHIP_OR_ACTOR_NOT_OBSERVED_BY_SAME_PERSON_SURVEY",
        ],
        f"only the 2 permanent nonobservability laws should remain in unissued, got {qualified['unissued']}",
    )
    preds = qualified["common_risk_mi_diagnostics"]["predictors"]
    _must(read_dhikr_sample_estimate(preds["0"]["common_risk_mi_bits"]) == 1, "XS exact 1 bit MI")
    _must(read_dhikr_sample_estimate(preds["1"]["common_risk_mi_bits"]) == 0, "XN orthogonal 0 bit MI")
    _must(read_dhikr_sample_estimate(preds["2"]["common_risk_mi_bits"]) == 0, "XC constant 0 bit MI")
    _must(qualified["multiplicity_and_rank_stability"]["heldout_rank_stable"] is True, "heldout rank stability")

    # Constant target Y on selected subset (XS="1" -> Y is constantly "1"!) MUST give exact 0 MI
    const_y = qualify_s04_statistical_evidence(
        workspace=ws,
        target_axis=3,
        predictor_axes=(1,),
        fixed_context={0: "1"},
        authority_registry=reg27,
        mi_method=CommonRiskMIMethodRecord("M_ASSOC", unc_snap.authority_ref, "ASSOCIATION"),
    ).material()
    _must(
        read_dhikr_sample_estimate(const_y["common_risk_mi_diagnostics"]["predictors"]["1"]["common_risk_mi_bits"]) == 0,
        "constant target on selected support must yield 0 MI",
    )

    # Rare-support stopping control (min_branch_support_n=20 > n=8 -> STOP_UNDERPOWERED_SUPPORT)
    rare = qualify_s04_statistical_evidence(
        workspace=ws,
        target_axis=3,
        predictor_axes=(0,),
        authority_registry=reg27,
        stopping_method=AdaptiveStoppingMethodRecord("M_RARE", stop_snap.authority_ref, min_branch_support_n=20),
    ).material()
    _must(
        rare["adaptive_stopping"]["branch_decisions"][0]["stopping_decision"] == "STOP_UNDERPOWERED_SUPPORT",
        "rare support did not trigger STOP_UNDERPOWERED_SUPPORT",
    )

    # Mandatory negative refusals: ZAK02 whole-question entropy, log-ratio as MI, causal claim, confidence as precision, code-only clear
    _must_raise(
        DHIKRExplorationError,
        lambda: qualify_s04_statistical_evidence(
            workspace=ws, target_axis=3, predictor_axes=(0,), attempt_whole_question_entropy_on_subset=True
        ),
        match="WHOLE_QUESTION_ENTROPY_ON_SUBSET_REFUSED",
        label="ZAK02 whole-question entropy on subset",
    )
    _must_raise(
        DHIKRExplorationError,
        lambda: qualify_s04_statistical_evidence(
            workspace=ws,
            target_axis=3,
            predictor_axes=(0,),
            authority_registry=reg27,
            mi_method=CommonRiskMIMethodRecord("M_BAD_LR", unc_snap.authority_ref, "ASSOCIATION", "SCALED_LOG_RATIO"),
        ),
        match="LOG_RATIO_OR_NON_MI_FORMULA_REFUSED",
        label="scaled log-ratio mislabeled as MI",
    )
    _must_raise(
        DHIKRExplorationError,
        lambda: qualify_s04_statistical_evidence(
            workspace=ws,
            target_axis=3,
            predictor_axes=(0,),
            authority_registry=reg27,
            mi_method=CommonRiskMIMethodRecord("M_CAUSAL", unc_snap.authority_ref, "CAUSAL_CLAIM"),
        ),
        match="CAUSAL_ESTIMAND_REFUSED",
        label="causal claim smuggled into MI estimand",
    )
    _must_raise(
        DHIKRExplorationError,
        lambda: qualify_s04_statistical_evidence(
            workspace=ws, target_axis=3, predictor_axes=(0,), attempt_confidence_score_as_precision=True
        ),
        match="CONFIDENCE_SCORE_AS_DESIGN_PRECISION_REFUSED",
        label="confidence score as design precision",
    )
    _must_raise(
        DHIKRExplorationError,
        lambda: qualify_s04_statistical_evidence(
            workspace=ws, target_axis=3, predictor_axes=(0,),
            attempt_clear_gate_without_authority="COMPARATIVE_DETERMINICITY_METRIC_NOT_ISSUED",
        ),
        match="CODE_ONLY_CLEAR_REFUSED",
        label="clearing unissued gate by code alone",
    )


# ===========================================================================
# 11. RULE 4: PROGRAMMATIC CALL-GRAPH ANTI-DUPLICATION TRAVERSAL PROOF
# ===========================================================================


def test_rule4_programmatic_call_graph_owner_traversal_proof(tmp_path):
    """Instrument canonical owner modules and verify live execution traverses them directly (Rule 4)."""
    import PYAT_PRODUCTION_OPERATOR as op_mod
    import rawlsing_next.pre553_batch_runner as br_mod
    import rawlsing_next.pre553_durable_empirical_closure as dec_mod
    import rawlsing_next.pre553_prepared_saved_i03 as psi_mod
    import rawlsing_next.pre553_runtime_authority as ra_mod
    import rawlsing_next.pre553_s04_dhikr_comparative as dh_mod
    import rawlsing_next.pre553_s04_general_joint_algebra as gja_mod
    import rawlsing_next.pre553_s04_i05_reception as i05_mod
    import rawlsing_next.pre553_s04_observed_research as obs_mod

    targets = [
        (op_mod, "evaluate_historical_function_disposition"),
        (ra_mod, "qualify_survey_design_and_variance_sidecar"),
        (psi_mod, "execute_scoped_prepared_saved_batches"),
        (dec_mod.AtomicClosurePointerStore, "stage_and_promote"),
        (i05_mod, "reconcile_i05_frontier_and_recursive_roles"),
        (br_mod, "execute_checkpointed_batch_with_fate_accounting"),
        (obs_mod, "derive_e0_f1_typed_incidence"),
        (obs_mod, "classify_sparse_s04_cell_state"),
        (gja_mod, "derive_bidirectional_f2_conditionals"),
        (dh_mod, "qualify_s04_statistical_evidence"),
    ]
    counts = {f"{m.__name__}.{fn}": 0 for m, fn in targets}
    originals = []
    for mod_or_cls, fn_name in targets:
        orig = getattr(mod_or_cls, fn_name)
        originals.append((mod_or_cls, fn_name, orig))
        key = f"{mod_or_cls.__name__}.{fn_name}"

        @wraps(orig)
        def _wrapped(*args, _orig=orig, _key=key, **kwargs):
            counts[_key] += 1
            return _orig(*args, **kwargs)

        setattr(mod_or_cls, fn_name, _wrapped)
        if fn_name in globals():
            globals()[fn_name] = _wrapped

    try:
        test_t03_demand_driven_historical_disposition_26_nonadoptions_and_bug_refusals()
        test_t07_external_survey_design_r03_two_leaf_gate_taylor_brr_and_surrogate_refusals()
        test_t15_scoped_prepared_session_reuse_access_modes_live_r157_and_drift_refusals(tmp_path / "cg15")
        test_t16_restart_safe_atomic_pointer_cas_race_interrupt_revocation_and_eviction(tmp_path / "cg16")
        test_t21_i05_eight_cell_control_heterogeneous_frontier_recursive_roles_and_refusals()
        test_t22_batch_unit_five_disjoint_fates_interrupted_resume_parity_and_refusals()
        test_t24_e0_typed_incidence_asked_eligible_f1_actual_zeros_and_nonanswer_refusals()
        test_t25_bidirectional_f2_asymmetric_handcount_double_conditioned_and_refusals(tmp_path / "cg25")
        test_t26_sparse_exact_f4_16384_agreement_128x129_xor_triples_and_cell_state_refusals()
        test_t27_qualified_statistics_four_preserved_refusals_common_risk_mi_and_controls()
    finally:
        for mod_or_cls, fn_name, orig in originals:
            setattr(mod_or_cls, fn_name, orig)
            if fn_name in globals():
                globals()[fn_name] = orig

    unhit = [k for k, v in counts.items() if v < 1]
    _must(not unhit, f"Rule 4 canonical owners bypassed (0 calls): {unhit}")
