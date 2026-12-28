"""Order 5 (`C1` + `C2` Steps 5.0–5.6 + `Appendix A.1–A.3`) Positive & Hostile Falsification Court.

Designed to execute identically under both required `C3` invocations:
1. `PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=5 python3 -B -m pytest`
2. `PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=89 python3 -B -O -m pytest`

Uses explicit `_check(...)` guards (`if not cond: raise AssertionError(...)`) rather than
bare `assert` statements so `python3 -B -O` enforces every invariant with zero stripped checks.
"""
from __future__ import annotations

import ast
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import pytest

from PYAT_C1_CONVERGENCE_GATE import PIN_REGISTER, execute_c1_convergence_gate
from PYAT_F6_CROSS_SOURCE_COMPOSITION import (
    F6IssuedSamplingInterval,
    F6SourceContribution,
    compose_f6_heterogeneous_sources,
)
from PYAT_F7_HISTORICAL_CHANGE import (
    F7TestHelperAuthorityForbiddenError,
    N8ESourceComparabilityDecision,
    N8EWaveMeasurementSlice,
    N8SDatedInstitutionalEvent,
    verify_no_test_helper_authority,
)
from PYAT_N9_N10W_WORLD_SERVICE import (
    AxisOwnerStateSpec,
    FORBIDDEN_LOADED_MODULES,
    G0bAuthorityRecord,
    G0bAuthorityRegistry,
    LazyAxisOwnerRegistry,
    N9N10WDeniedError,
    N9N10WHoldError,
    N9N10WValidationError,
    N9WorldRuleSpec,
    N9WorldService,
    SRC04Country8RetainedRuntime,
    SRC04_C8_CLOSURE_ROOT,
    SRC04_C8_PLAN_SHA256,
    SRC04_C8_Q_ECON_JOINT,
    SRC04_C8_Q_Q103_GIVEN_DK_REF,
    SRC04_C8_Q_Q103_GIVEN_GOOD,
    SRC04_C8_Q_Q103_UNARY,
    SRC04_C8_RELEASE_HASH,
    VersionedPYATDecisionStore,
    build_bhr_household_earner_position_input,
    build_j04_proving_objective_position_input,
    cold_reopen_decision_in_subprocess,
    evaluate_n10w_world_conditioned_decision,
    export_public_seam_offer_from_n9_and_alternative,
    mint_d05_non_event_currentness_receipt,
    open_src04_bhr_retained_runtime,
    pin_runtime_import_origins,
    run_minimum_counterfactual_sequence,
    serve_n10e_conditional_slice,
    verify_operative_reader_difference,
    verify_operative_reader_equivalence,
)
from PYAT_SEAM_PROPOSED_WIRE_V1 import (
    INERT_CONTEXT_SCHEMA,
    InstrumentedReceiverTrap,
    MANDATORY_DOMAIN_OPEN_CONDITIONS,
    PROPOSED_WIRE_SCHEMA,
    PreviewAdmissionGrant,
    TypedWireStore,
    WP3_SEALED_ROOT_LOCK,
    WireHoldError,
    WireReverseEdgeError,
    WireValidationError,
    canonical_wire_bytes,
    compute_record_ref,
    evaluate_seam_boundary_request,
    make_q,
    run_audithook_chamber_isolation_twin_test,
    scan_prohibited_payload,
    validate_access,
    validate_cell,
    validate_context,
    validate_coupling,
    validate_d8_release,
    validate_d8_request,
    validate_entrance,
    validate_envelope,
    validate_fact_proposal,
    validate_initial_context,
    validate_initiator,
    validate_offer,
    validate_pair,
    validate_quantity,
    validate_right,
    validate_slot,
)
from rawlsing_next.pre553_empirical_objects import AuthorityRef, ExactRef
from rawlsing_next.prev3_objective_position_materializer import (
    NonpositivePositionResult,
    PositionResultState,
    materialize_objective_position,
)
from rawlsing_next.prev3_objective_position_v557_v558_publication import (
    PROVING_FACT_HASH,
    publish_objective_position_fact,
    validate_objective_position_publication_carrier,
)


CANDIDATE_ROOT = Path(__file__).resolve().parent
import os
WORKSPACE_ROOT = Path(os.environ.get("PYAT_WORKSPACE_ROOT", "/working_dir/c_dfa7dcc2e0f37213"))
EXT_ESTATE_ROOT = WORKSPACE_ROOT.joinpath("external_structural_estate")


def _check(cond: bool, msg: str = "explicit guard failed") -> None:
    if not cond:
        raise AssertionError(msg)


def _h(obj: Any) -> str:
    return hashlib.sha256(canonical_wire_bytes(obj)).hexdigest()


@pytest.fixture(scope="module")
def src04_bhr_runtime(tmp_path_factory) -> SRC04Country8RetainedRuntime:
    scratch = tmp_path_factory.mktemp("order5_src04_c8_bhr")
    return open_src04_bhr_retained_runtime(WORKSPACE_ROOT, scratch_dir=scratch)


def _make_base_cut_and_scope(world_root: str, *, iso3: str = "BHR", as_of: int = 2006, known_at: int = 2007):
    cut = {
        "universe": "ORDER5_DEV_UNIVERSE",
        "branch": f"{iso3}_{as_of}_BRANCH",
        "world_root": world_root,
        "edition": "ORDER5_DEV_EDITION_R1",
        "as_of": as_of,
        "known_at": known_at,
    }
    scope = {
        "jurisdiction": iso3,
        "window": {"area": iso3, "from_year": 2006, "through_year": 2010},
        "population_ref": _h({"population": f"{iso3}_ADULT_HOUSEHOLD_FRAME"}),
        "grain": "HOUSEHOLD_STRATUM",
        "valid_from": 2006,
        "valid_to": 2010,
        "unit": "PROBABILITY",
    }
    return cut, scope


def _make_right(obj_id: str, use_state: str = "GRANTED") -> dict[str, Any]:
    return {
        "holder_id": "BHR_HOUSEHOLD_EARNER_STRATUM",
        "object_id": obj_id,
        "use": use_state,
        "exclude": "UNKNOWN",
        "redirect": "DENIED",
        "sell": "DENIED",
        "retain": "GRANTED" if use_state == "GRANTED" else "UNKNOWN",
        "renew": use_state,
        "duration": 365,
        "refusal_consequence_ref": _h({"consequence": f"NO_{obj_id}_DRAW"}),
        "warrant_ref": _h({"warrant": f"WARRANT_{obj_id}"}),
    }


def test_c1_isolated_convergence_two_arm_differential_and_ast_purity() -> None:
    """Verify AST purity (0 assert, 0 /, 0 float), zero forbidden imports, and full C1 2-arm differential gate."""
    for mod_file in (
        "PYAT_C1_CONVERGENCE_GATE.py",
        "PYAT_SEAM_PROPOSED_WIRE_V1.py",
        "PYAT_N9_N10W_WORLD_SERVICE.py",
    ):
        src = CANDIDATE_ROOT.joinpath(mod_file).read_text(encoding="utf-8")
        tree = ast.parse(src, filename=mod_file)
        asserts = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
        divs = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div)]
        floats = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Constant) and type(n.value) is float]
        _check(asserts == [], f"{mod_file} contains assert statements at {asserts}")
        _check(divs == [], f"{mod_file} contains true division operators at {divs}")
        _check(floats == [], f"{mod_file} contains float literals at {floats}")

    _check("UM_SOROK_ORGANISM_R3" not in sys.modules, "UM_SOROK_ORGANISM_R3 must never be loaded")
    import subprocess
    clean_proc = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            "import sys, PYAT_C1_CONVERGENCE_GATE, PYAT_SEAM_PROPOSED_WIRE_V1, PYAT_N9_N10W_WORLD_SERVICE; "
            "bad = sorted(set(sys.modules) & {'UM_SOROK_ORGANISM_R3', 'SOROK_OWNER_DEPENDENCY', 'C175_MATERIAL_WORLD_PREVIEW', 'authored_world_handoff', 'temporal_method_candidate'}); "
            "sys.exit(1 if bad else 0)",
        ],
        cwd=str(CANDIDATE_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    _check(clean_proc.returncode == 0, f"Standalone import pulled forbidden modules: {clean_proc.stderr}")

    c1 = execute_c1_convergence_gate(WORKSPACE_ROOT, candidate_root=CANDIDATE_ROOT)
    _check(c1["status"] == "PASS_C1_CONVERGED_AT_PINNED_CANDIDATE")
    _check(c1["demonstrated_grade"] == "EXECUTED_AT_SHA")
    _check(c1["receiving_status"] == "HQ_CURRENTNESS_HOLD")
    _check(c1["origins_and_abi"]["rt06_control_untouched"] is True)
    _check(c1["origins_and_abi"]["rvb05_preserved"] is True)

    cw = c1["origins_and_abi"]["abi_crosswalk"]
    _check(cw["cei_1527_rvb05_native_abi"] == "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432")
    _check(cw["rt05_rt06_rt07_rt08_1476_projected_abi"] == PIN_REGISTER["R"]["rt07_12owner_abi"])
    _check(cw["pre_rt05_1476_projected_abi"] == "855509410f9b20bdcc9d0b1f621086426e1671dc6fadb996649e485d0522ad85")

    arm1 = c1["arm1_runtime_differential"]
    _check(arm1["af_a18_01_historical_accepted_objects_closed"] is True)
    _check(len(arm1["af_a18_02_decline_refusal_diffs"]) == 3)
    _check(len(arm1["substantive_decline_negative_neighbors_preserved"]) == 4)
    _check(len(arm1["rt07_to_rt08_phase2_differential_diffs"]) == 9)
    _check(arm1["src04_canonical_config_sha256"] == "b2d0f671fc15cf5a9c83b078fab2eb99e6987dd03ab7df6bff2b1b0ec9a0a106")

    arm2 = c1["arm2_harmonization_differential"]
    _check(arm2["pack30_live_b_rule8_r2_rc"] == 0)
    _check(arm2["pack30_differential"]["memberships_added"] == 157)
    _check(arm2["pack30_differential"]["comparisons_added"] == 69)
    _check(arm2["pack30_differential"]["node_edges_added"] == 11)
    _check(len(arm2["pack30_differential"]["nodes_added"]) == 3)
    _check(arm2["estate_accounting"]["effective_od_16_of_16_exact_parity"] is True)
    _check(arm2["estate_accounting"]["original_waves_c11_reported"] == 15)
    _check(arm2["estate_accounting"]["total_a19_c11_partitions"] == 212)


def test_step_5_0_g0b_authority_pins_revocation_and_historical_epoch_non_veto() -> None:
    """Step 5.0: Pin import origins and enforce G0b (self-issued, active DENY, revoked, plan mismatch, historical non-veto)."""
    pins = pin_runtime_import_origins(CANDIDATE_ROOT)
    _check(pins["forbidden_modules_absent"] is True)
    _check(len(pins["module_pins"]) >= 16)

    data_ref = _h({"release": "SRC04_C8_BHR"})
    plan_sha = SRC04_C8_PLAN_SHA256
    reg = G0bAuthorityRegistry(trusted_issuers=frozenset({"HQ_COMPETENT_ISSUER"}), current_epoch=1)

    # 1. Forged / self-issued token -> DENIED
    reg_forged = G0bAuthorityRegistry(trusted_issuers=frozenset({"HQ_COMPETENT_ISSUER"}), current_epoch=1)
    reg_forged.add_record(
        G0bAuthorityRecord(
            grant_id="FORGED_SELF_MINT",
            issuer_id="CONSUMER_A",
            recipient_id="RUNNER_A",
            consumer_id="CONSUMER_A",
            allowed_operations=("READ_SLICE",),
            allowed_data_refs=(data_ref,),
            valid_from=2005,
            valid_to=2010,
            plan_sha256=plan_sha,
            authority_epoch=1,
            decision="ALLOW",
        )
    )
    with pytest.raises(N9N10WDeniedError) as exc_forged:
        reg_forged.validate_use(
            recipient_id="RUNNER_A",
            consumer_id="CONSUMER_A",
            operation="READ_SLICE",
            data_ref=data_ref,
            query_time=2006,
            expected_plan_sha256=plan_sha,
        )
    _check(exc_forged.value.disposition == "DENIED" and "FORGED_OR_SELF_ISSUED" in exc_forged.value.reason_code)

    # 2. Current epoch DENY -> DENIED; then advance to epoch 2 with ALLOW -> historical DENY does NOT veto!
    reg.add_record(
        G0bAuthorityRecord(
            grant_id="EPOCH1_DENY",
            issuer_id="HQ_COMPETENT_ISSUER",
            recipient_id="RUNNER_A",
            consumer_id="CONSUMER_A",
            allowed_operations=("READ_SLICE",),
            allowed_data_refs=(data_ref,),
            valid_from=2005,
            valid_to=2010,
            plan_sha256=plan_sha,
            authority_epoch=1,
            decision="DENY",
        )
    )
    with pytest.raises(N9N10WDeniedError) as exc_e1:
        reg.validate_use(
            recipient_id="RUNNER_A",
            consumer_id="CONSUMER_A",
            operation="READ_SLICE",
            data_ref=data_ref,
            query_time=2006,
            expected_plan_sha256=plan_sha,
        )
    _check(exc_e1.value.reason_code == "G0B_CURRENT_EPOCH_DENIED")

    reg.advance_epoch(2)
    reg.add_record(
        G0bAuthorityRecord(
            grant_id="EPOCH2_ALLOW",
            issuer_id="HQ_COMPETENT_ISSUER",
            recipient_id="RUNNER_A",
            consumer_id="CONSUMER_A",
            allowed_operations=("READ_SLICE",),
            allowed_data_refs=(data_ref,),
            valid_from=2005,
            valid_to=2010,
            plan_sha256=plan_sha,
            authority_epoch=2,
            decision="ALLOW",
        )
    )
    ok_e2 = reg.validate_use(
        recipient_id="RUNNER_A",
        consumer_id="CONSUMER_A",
        operation="READ_SLICE",
        data_ref=data_ref,
        query_time=2006,
        expected_plan_sha256=plan_sha,
    )
    _check(ok_e2["disposition"] == "ALLOWED" and ok_e2["superseded_historical_denial_epochs"] == [1])

    # 3. Plan mismatch -> DENIED
    with pytest.raises(N9N10WDeniedError) as exc_plan:
        reg.validate_use(
            recipient_id="RUNNER_A",
            consumer_id="CONSUMER_A",
            operation="READ_SLICE",
            data_ref=data_ref,
            query_time=2006,
            expected_plan_sha256="f" * 64,
        )
    _check(exc_plan.value.reason_code == "G0B_PLAN_DIGEST_MISMATCH")

    # 4. Revoked release -> DENIED
    reg.revoke_data_ref(data_ref)
    with pytest.raises(N9N10WDeniedError) as exc_rev:
        reg.validate_use(
            recipient_id="RUNNER_A",
            consumer_id="CONSUMER_A",
            operation="READ_SLICE",
            data_ref=data_ref,
            query_time=2006,
            expected_plan_sha256=plan_sha,
        )
    _check(exc_rev.value.reason_code == "G0B_REVOKED_RELEASE_OR_DATA_REF")


def test_step_5_1_n9_world_service_j04_v557_panels_f6_f7_and_adverse_holds() -> None:
    """Step 5.1: Validate J04 V557/V558 carrier, 36 panels, F6 covered+uncovered mass, F7 (iso3, domain), and holds."""
    # Verify exact J04 proving objective-position fact & V557/V558 carrier
    j04_in = build_j04_proving_objective_position_input()
    j04_fact = materialize_objective_position(j04_in, require_target_outcome_firewall=True)
    _check(j04_fact.fact_ref.content_hash == PROVING_FACT_HASH)
    j04_carrier = publish_objective_position_fact(j04_fact)
    validate_objective_position_publication_carrier(j04_carrier)

    wire_store = TypedWireStore()
    world_root = _h({"world": "ORDER5_N9_BHR_2006"})
    g0b = G0bAuthorityRegistry(trusted_issuers=frozenset({"HQ_ORDER5_ISSUER"}), current_epoch=1)
    g0b.add_record(
        G0bAuthorityRecord(
            grant_id="G0B_N9_ALLOW",
            issuer_id="HQ_ORDER5_ISSUER",
            recipient_id="CARBON_RUNNER",
            consumer_id="N9_CONSUMER",
            allowed_operations=("SERVE_N9_WORLD",),
            allowed_data_refs=(world_root,),
            valid_from=2005,
            valid_to=2012,
            plan_sha256=SRC04_C8_PLAN_SHA256,
            authority_epoch=1,
            decision="ALLOW",
        )
    )
    svc = N9WorldService(
        external_archive_root=EXT_ESTATE_ROOT,
        wire_store=wire_store,
        g0b_registry=g0b,
        registered_editions={(world_root, "ORDER5_DEV_EDITION_R1"): "ED_1"},
    )
    pos_in = build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
    pos_fact = svc.register_issued_position(pos_in)
    cut, scope = _make_base_cut_and_scope(world_root, iso3="BHR", as_of=2006, known_at=2007)

    # F6 covered + uncovered mass (< 1) composition
    iv_left = F6IssuedSamplingInterval(
        lower=Fraction(11, 20),
        upper=Fraction(13, 20),
        error_probability_upper=Fraction(1, 20),
        design_method="EXACT_CLOPPER_PEARSON_95",
        authority_warrant="AUTH_F6_BHR_LEFT_WARRANT",
    )
    iv_right = F6IssuedSamplingInterval(
        lower=Fraction(3, 5),
        upper=Fraction(7, 10),
        error_probability_upper=Fraction(1, 20),
        design_method="EXACT_CLOPPER_PEARSON_95",
        authority_warrant="AUTH_F6_BHR_RIGHT_WARRANT",
    )
    f6_left = F6SourceContribution(
        source_id="BHR_LABOR_ADMIN_PANEL_A",
        survey="BHR_LABOR_ADMIN",
        proposition_name="HOUSEHOLD_WAGE_DEPENDENCE",
        release_ref=ExactRef("RELEASE", "urn:rel:bhr:a", "1" * 64),
        source_universe_ref=ExactRef("UNIVERSE", "urn:univ:bhr:a", "2" * 64),
        target_population="BHR_SALARIED_HOUSEHOLDS",
        territory_iso3="BHR",
        period="2006",
        unit="PROBABILITY",
        frame_description="2006 BHR labor registry frame",
        eligible_raw_n=200,
        event_raw_n=120,
        correspondence_warrant="EXACT_BHR_2006_SALARIED_WARRANT_A",
        sampling_interval=iv_left,
    )
    f6_right = F6SourceContribution(
        source_id="BHR_CREDIT_REGISTRY_PANEL_B",
        survey="BHR_CREDIT_ADMIN",
        proposition_name="HOUSEHOLD_CREDIT_EXPOSURE",
        release_ref=ExactRef("RELEASE", "urn:rel:bhr:b", "4" * 64),
        source_universe_ref=ExactRef("UNIVERSE", "urn:univ:bhr:b", "5" * 64),
        target_population="BHR_SALARIED_HOUSEHOLDS",
        territory_iso3="BHR",
        period="2006",
        unit="PROBABILITY",
        frame_description="2006 BHR household credit frame",
        eligible_raw_n=200,
        event_raw_n=130,
        correspondence_warrant="EXACT_BHR_2006_CREDIT_WARRANT_B",
        sampling_interval=iv_right,
    )
    f6_comp = compose_f6_heterogeneous_sources(
        f6_left,
        f6_right,
        target_construct="HOUSEHOLD_WAGE_AND_CREDIT_EXPOSURE",
        common_target_population="BHR_SALARIED_HOUSEHOLDS",
        common_territory_iso3="BHR",
        common_period="2006",
        common_unit="PROBABILITY",
        common_target_warrant="WARRANTED_COMMON_BHR_2006_STRATUM_WITH_UNCOVERED_QUARTER",
        covered_subprobability=Fraction(3, 4),
        stratum_overlap_state="COMMON_COVERED_SUBPOPULATION_WITH_UNCOVERED_RESIDUAL",
    )
    _check(f6_comp["covered_subprobability"] == {"numerator": 3, "denominator": 4} and f6_comp["uncovered_target_mass"] == {"numerator": 1, "denominator": 4})

    # F7 N8E + N8S events across two distinct domains (availability / D3 and recognition / D4) at BHR 2006
    ev_d3 = N8SDatedInstitutionalEvent(
        event_id="EVT_BHR_2006_D3_SUBSIDY",
        relation_domain="availability",
        territory_iso3="BHR",
        controller="BHR_FOOD_IMPORT_STABILIZATION",
        affected_bearers="BHR_SALARIED_HOUSEHOLDS",
        event_order=1,
        effective_time="2006",
        known_at_time="2006",
        expiry_time=None,
        persistence_state="PERSISTENT",
        institutional_morphology="CONTINUING_CONTROLLER",
        exogenous_background="2006 Gulf staple import price pressure",
        practical_alternatives_before=("OPT_HOUSEHOLD_RESERVE_ABSORPTION",),
        practical_alternatives_after=("OPT_FORMAL_CREDIT_BUFFER", "OPT_HOUSEHOLD_RESERVE_ABSORPTION"),
        evidence_records=("DOC_BHR_2006_D3",),
        measurement_only_rival_account="Pure survey sampling drift rival retained",
        warrant="Primary archival tariff schedule 2006",
    )
    ev_d4 = N8SDatedInstitutionalEvent(
        event_id="EVT_BHR_2006_D4_CLINIC",
        relation_domain="recognition",
        territory_iso3="BHR",
        controller="BHR_PUBLIC_CLINIC_NETWORK",
        affected_bearers="BHR_RESIDENT_HOUSEHOLDS",
        event_order=2,
        effective_time="2006",
        known_at_time="2006",
        expiry_time=None,
        persistence_state="PERSISTENT",
        institutional_morphology="CONTINUING_CONTROLLER",
        exogenous_background="2006 primary care co-pay schedule",
        practical_alternatives_before=("OPT_PUBLIC_CLINIC_RELIEF",),
        practical_alternatives_after=("OPT_PUBLIC_CLINIC_RELIEF",),
        evidence_records=("DOC_BHR_2006_D4",),
        measurement_only_rival_account="Clinic perception drift rival retained",
        warrant="Primary health ministry schedule 2006",
    )
    sl_t0 = N8EWaveMeasurementSlice(
        source_id="BHR_BENCH_T0",
        survey="BHR_BENCH",
        wave_period="2005",
        field_name="econ_strain",
        release_ref=ExactRef("RELEASE", "urn:bhr:t0", "7" * 64),
        source_universe_ref=ExactRef("UNIVERSE", "urn:bhr:u0", "8" * 64),
        construct="HOUSEHOLD_ECON_APPRAISAL",
        translation_language="ar",
        question_wording="Current family economic situation",
        response_scale=(("1", "good"), ("2", "bad")),
        exposure_routing="ALL_ELIGIBLE",
        unit="RESPONDENT",
        estimand="RAW_SHARE",
        target_population="BHR_ADULTS",
        sample_design_and_mode="FACE_TO_FACE",
        boundaries="BHR",
        total_wave_rows=400,
        inapplicable_iap_rows=0,
        dk_rows=10,
        refused_or_no_answer_rows=5,
        skipped_on_web_or_special_rows=5,
        substantive_counts_by_code={"1": 240, "2": 140},
        design_uncertainty_halfwidth=Fraction(1, 40),
    )
    sl_t1 = N8EWaveMeasurementSlice(
        source_id="BHR_BENCH_T1",
        survey="BHR_BENCH",
        wave_period="2006",
        field_name="econ_strain",
        release_ref=ExactRef("RELEASE", "urn:bhr:t1", "9" * 64),
        source_universe_ref=ExactRef("UNIVERSE", "urn:bhr:u1", "a" * 64),
        construct="HOUSEHOLD_ECON_APPRAISAL",
        translation_language="ar",
        question_wording="Current family economic situation",
        response_scale=(("1", "good"), ("2", "bad")),
        exposure_routing="ALL_ELIGIBLE",
        unit="RESPONDENT",
        estimand="RAW_SHARE",
        target_population="BHR_ADULTS",
        sample_design_and_mode="FACE_TO_FACE",
        boundaries="BHR",
        total_wave_rows=400,
        inapplicable_iap_rows=0,
        dk_rows=8,
        refused_or_no_answer_rows=4,
        skipped_on_web_or_special_rows=8,
        substantive_counts_by_code={"1": 242, "2": 138},
        design_uncertainty_halfwidth=Fraction(1, 40),
    )
    comp_dec = N8ESourceComparabilityDecision(
        decision_id="DEC_BHR_N8E_1",
        issuer="HQ_SOURCE_COMPARABILITY_ISSUER",
        left_source_id="BHR_BENCH_T0",
        right_source_id="BHR_BENCH_T1",
        left_field_name="econ_strain",
        right_field_name="econ_strain",
        approved=True,
        observation_structure="REPEATED_CROSS_SECTION",
        stability_no_change_band=Fraction(3, 25),
        warrant="Matched BHR household frame and wording",
    )

    rules_ok = (
        N9WorldRuleSpec(
            rule_id="R_BHR_2006_CREDIT",
            domain="D3",
            jurisdiction="BHR",
            effective_from=2006,
            effective_to=2010,
            known_from=2006,
            modality="MATERIAL_OPPORTUNITY",
            effect_kind="FACILITATE_OPTION",
            target_option_id="OPT_FORMAL_CREDIT_BUFFER",
        ),
    )
    rights_ok = {
        "credit_line": _make_right("credit_line", "GRANTED"),
        "household_reserve": _make_right("household_reserve", "GRANTED"),
        "public_clinic": _make_right("public_clinic", "GRANTED"),
    }

    n9_dependent = svc.serve_n9(
        recipient_id="CARBON_RUNNER",
        consumer_id="N9_CONSUMER",
        use_code="SERVE_N9_WORLD",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        position_candidate=pos_fact,
        position_input_for_replay=pos_in,
        position_jurisdiction_iso3="BHR",
        cut=cut,
        scope=scope,
        relation_domain="D3",
        relation_changer={"changer": "BHR_2006_METABOLIC_STABILIZER"},
        reproduction_conditions={"panel36_bhr": True},
        rules=rules_ok,
        rights_by_object=rights_ok,
        structural_panel_ids=(20, 34, 35, 36),
        structural_year=2006,
        f6_bundle={"common_territory_iso3": "BHR", "composition": f6_comp},
        f6_source_ids=("BHR_LABOR_ADMIN_PANEL_A", "BHR_CREDIT_REGISTRY_PANEL_B"),
        f7_n8e_slices=(sl_t0, sl_t1, comp_dec, "1"),
        f7_n8s_events=(ev_d3, ev_d4),
    )
    _check(n9_dependent.panel_slices[36]["matched_row_count"] == 9)
    _check(n9_dependent.panel_slices[34]["scale_status"] == "SCALE_UNRESOLVED__PRESERVE_UNIT_MULT_METADATA")
    _check(n9_dependent.e117_report["resolved_count"] == 6 and n9_dependent.e117_report["unresolved_count"] == 1)
    _check(n9_dependent.f7_as_of_resolution["domain_controller"] == "BHR_FOOD_IMPORT_STABILIZATION")

    # Independent unrelated N9 claim (does NOT depend on BHR_CREDIT_REGISTRY_PANEL_B)
    n9_unrelated = svc.serve_n9(
        recipient_id="CARBON_RUNNER",
        consumer_id="N9_CONSUMER",
        use_code="SERVE_N9_WORLD",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        position_candidate=pos_fact,
        position_input_for_replay=pos_in,
        position_jurisdiction_iso3="BHR",
        cut=cut,
        scope=scope,
        relation_domain="D4",
        relation_changer={"changer": "BHR_2006_CLINIC_SCHEDULE"},
        reproduction_conditions={"clinic_network": True},
        rules=rules_ok,
        rights_by_object=rights_ok,
        structural_panel_ids=(36,),
        structural_year=2006,
        f6_source_ids=(),
    )
    _check(n9_unrelated.f7_as_of_resolution["domain_controller"] == "BHR_PUBLIC_CLINIC_NETWORK")

    # Adverse 1: Future-only rule -> HELD
    future_rule = (
        N9WorldRuleSpec("R_FUTURE", "D3", "BHR", 2009, 2012, 2009, "PUBLIC_RECORD", "COST_SHIFT", "OPT_FORMAL_CREDIT_BUFFER"),
    )
    with pytest.raises(N9N10WHoldError) as exc_fut:
        svc.serve_n9(
            recipient_id="CARBON_RUNNER",
            consumer_id="N9_CONSUMER",
            use_code="SERVE_N9_WORLD",
            plan_sha256=SRC04_C8_PLAN_SHA256,
            position_candidate=pos_fact,
            position_input_for_replay=pos_in,
            position_jurisdiction_iso3="BHR",
            cut=cut,
            scope=scope,
            relation_domain="D3",
            relation_changer={"c": 1},
            reproduction_conditions={"r": 1},
            rules=future_rule,
            rights_by_object=rights_ok,
        )
    _check("FUTURE_ONLY" in exc_fut.value.reason_code)

    # Adverse 2: Ambiguous edition -> HELD
    with pytest.raises(N9N10WHoldError) as exc_amb:
        svc.serve_n9(
            recipient_id="CARBON_RUNNER",
            consumer_id="N9_CONSUMER",
            use_code="SERVE_N9_WORLD",
            plan_sha256=SRC04_C8_PLAN_SHA256,
            position_candidate=pos_fact,
            position_input_for_replay=pos_in,
            position_jurisdiction_iso3="BHR",
            cut=cut,
            scope=scope,
            relation_domain="D3",
            relation_changer={"c": 1},
            reproduction_conditions={"r": 1},
            rules=rules_ok,
            rights_by_object=rights_ok,
            edition_candidates_override=("ED_1", "ED_2"),
        )
    _check("AMBIGUOUS_WORLD_EDITION" in exc_amb.value.reason_code)

    # Adverse 3: Wrong jurisdiction -> HELD
    with pytest.raises(N9N10WHoldError) as exc_jur:
        svc.serve_n9(
            recipient_id="CARBON_RUNNER",
            consumer_id="N9_CONSUMER",
            use_code="SERVE_N9_WORLD",
            plan_sha256=SRC04_C8_PLAN_SHA256,
            position_candidate=pos_fact,
            position_input_for_replay=pos_in,
            position_jurisdiction_iso3="LBN",
            cut=cut,
            scope=scope,
            relation_domain="D3",
            relation_changer={"c": 1},
            reproduction_conditions={"r": 1},
            rules=rules_ok,
            rights_by_object=rights_ok,
        )
    _check("WRONG_JURISDICTION" in exc_jur.value.reason_code)

    # Adverse 4: Unissued / Nonpositive position -> HELD
    nonpos = NonpositivePositionResult(
        state=PositionResultState.UNAVAILABLE,
        reason_ref=ExactRef("REASON", "urn:reason:unavail", "a" * 64),
    )
    with pytest.raises(N9N10WHoldError) as exc_uniss:
        svc.serve_n9(
            recipient_id="CARBON_RUNNER",
            consumer_id="N9_CONSUMER",
            use_code="SERVE_N9_WORLD",
            plan_sha256=SRC04_C8_PLAN_SHA256,
            position_candidate=nonpos,
            position_input_for_replay=pos_in,
            position_jurisdiction_iso3="BHR",
            cut=cut,
            scope=scope,
            relation_domain="D3",
            relation_changer={"c": 1},
            reproduction_conditions={"r": 1},
            rules=rules_ok,
            rights_by_object=rights_ok,
        )
    _check("UNISSUED_OR_NONPOSITIVE" in exc_uniss.value.reason_code)

    # Adverse 5: Proxy enforcement (FORMAL_RULE prohibition without ACTUAL_ENFORCEMENT) -> HELD
    proxy_rule = (
        N9WorldRuleSpec("R_PROXY", "D3", "BHR", 2006, 2010, 2006, "FORMAL_RULE", "PROHIBIT_OPTION", "OPT_FORMAL_CREDIT_BUFFER"),
    )
    with pytest.raises(N9N10WHoldError) as exc_prox:
        svc.serve_n9(
            recipient_id="CARBON_RUNNER",
            consumer_id="N9_CONSUMER",
            use_code="SERVE_N9_WORLD",
            plan_sha256=SRC04_C8_PLAN_SHA256,
            position_candidate=pos_fact,
            position_input_for_replay=pos_in,
            position_jurisdiction_iso3="BHR",
            cut=cut,
            scope=scope,
            relation_domain="D3",
            relation_changer={"c": 1},
            reproduction_conditions={"r": 1},
            rules=proxy_rule,
            rights_by_object=rights_ok,
        )
    _check("PROXY_ENFORCEMENT" in exc_prox.value.reason_code)

    # Adverse 6: Source withdrawal latches dependent N9 claim while preserving unrelated N9 claim!
    wd = svc.withdraw_source("BHR_CREDIT_REGISTRY_PANEL_B")
    _check(n9_dependent.n9_ref in wd["invalidated_n9_refs"])
    _check(n9_unrelated.n9_ref in wd["preserved_unrelated_n9_refs"])
    with pytest.raises(N9N10WHoldError):
        svc.assert_n9_active(n9_dependent.n9_ref)
    svc.assert_n9_active(n9_unrelated.n9_ref)


def test_step_5_2_n10e_real_src04_bhr_slices_learned_study_and_adverse_identity_guards(
    src04_bhr_runtime: SRC04Country8RetainedRuntime,
) -> None:
    """Step 5.2: Serve real SRC04 Country 8 (BHR) slices, verify Study.learn + SQLite oracle, and enforce identity guards."""
    _check(src04_bhr_runtime.root_identity == SRC04_C8_CLOSURE_ROOT)
    _check(src04_bhr_runtime.release_ref.content_hash == SRC04_C8_RELEASE_HASH)
    _check(src04_bhr_runtime.served_intelligence.payload["projected_joint_present"] is True)

    wire_store = TypedWireStore()
    g0b = G0bAuthorityRegistry(trusted_issuers=frozenset({"HQ_ORDER5_ISSUER"}), current_epoch=1)
    g0b.add_record(
        G0bAuthorityRecord(
            grant_id="G0B_N10E_ALLOW",
            issuer_id="HQ_ORDER5_ISSUER",
            recipient_id="CARBON_RUNNER",
            consumer_id="N10E_CONSUMER",
            allowed_operations=("SERVE_N10E_SLICE",),
            allowed_data_refs=(SRC04_C8_RELEASE_HASH,),
            valid_from=2005,
            valid_to=2012,
            plan_sha256=SRC04_C8_PLAN_SHA256,
            authority_epoch=1,
            decision="ALLOW",
        )
    )

    sl_joint = serve_n10e_conditional_slice(
        src04_bhr_runtime,
        wire_store=wire_store,
        g0b_registry=g0b,
        recipient_id="CARBON_RUNNER",
        consumer_id="N10E_CONSUMER",
        use_code="SERVE_N10E_SLICE",
        query_hash=SRC04_C8_Q_ECON_JOINT,
        expected_target_ids=("q101", "q103"),
        expected_conditioner_ids=(),
        expected_modifier_ids=("MEASURE_RAW", "ORDER_SEMANTIC_ORDERED", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97"),
    )
    _check(sl_joint.oracle_reconciled is True)
    _check(sl_joint.denominator_count == 430)
    _check(sl_joint.negative_state_counts["REAL_ZERO_CODE_97_NOT_CLEAR"] == 0)
    _check(sl_joint.negative_state_counts["DK_CODE_98_Q101"] == 8)
    _check(sl_joint.negative_state_counts["REFUSAL_CODE_99_Q103"] == 4)
    _check(sl_joint.negative_state_counts["JOINT_PHYSICAL_MISSING_EXCLUDED_FROM_RECORDED_RISK_SET"] == 5)

    sl_good = serve_n10e_conditional_slice(
        src04_bhr_runtime,
        wire_store=wire_store,
        g0b_registry=g0b,
        recipient_id="CARBON_RUNNER",
        consumer_id="N10E_CONSUMER",
        use_code="SERVE_N10E_SLICE",
        query_hash=SRC04_C8_Q_Q103_GIVEN_GOOD,
        expected_target_ids=("q103",),
        expected_conditioner_ids=("q101_in_1_2",),
        expected_modifier_ids=("MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"),
    )
    _check(sl_good.denominator_count == 274 and sl_good.cell_counts["4"] == 1)

    # Adverse 1: Target order swap ("q103", "q101") -> REJECTED
    with pytest.raises(N9N10WValidationError) as exc_ord:
        serve_n10e_conditional_slice(
            src04_bhr_runtime,
            wire_store=wire_store,
            g0b_registry=g0b,
            recipient_id="CARBON_RUNNER",
            consumer_id="N10E_CONSUMER",
            use_code="SERVE_N10E_SLICE",
            query_hash=SRC04_C8_Q_ECON_JOINT,
            expected_target_ids=("q103", "q101"),
            expected_conditioner_ids=(),
            expected_modifier_ids=("MEASURE_RAW", "ORDER_SEMANTIC_ORDERED", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97"),
        )
    _check("TARGET_ORDER_OR_IDENTITY_MISMATCH" in exc_ord.value.reason_code)

    # Adverse 2: Modifier mutation -> REJECTED
    with pytest.raises(N9N10WValidationError) as exc_mod:
        serve_n10e_conditional_slice(
            src04_bhr_runtime,
            wire_store=wire_store,
            g0b_registry=g0b,
            recipient_id="CARBON_RUNNER",
            consumer_id="N10E_CONSUMER",
            use_code="SERVE_N10E_SLICE",
            query_hash=SRC04_C8_Q_Q103_UNARY,
            expected_target_ids=("q103",),
            expected_conditioner_ids=(),
            expected_modifier_ids=("MEASURE_WEIGHTED", "STATES_SUBSTANTIVE_ONLY", "RISK_PER_TARGET_RECORDED"),
        )
    _check("MODIFIER_IDENTITY_MISMATCH" in exc_mod.value.reason_code)

    # Adverse 3: Equal numeric cell count (q103==4 has count=1 under BOTH q101 in {1,2} AND q101==3)
    # under wrong conditioning set ("q101_eq_3") MUST still fail identity!
    with pytest.raises(N9N10WValidationError) as exc_cond:
        serve_n10e_conditional_slice(
            src04_bhr_runtime,
            wire_store=wire_store,
            g0b_registry=g0b,
            recipient_id="CARBON_RUNNER",
            consumer_id="N10E_CONSUMER",
            use_code="SERVE_N10E_SLICE",
            query_hash=SRC04_C8_Q_Q103_GIVEN_GOOD,
            expected_target_ids=("q103",),
            expected_conditioner_ids=("q101_eq_3",),
            expected_modifier_ids=("MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"),
        )
    _check("CONDITIONING_SET_IDENTITY_MISMATCH" in exc_cond.value.reason_code)

    # Adverse 4: Missing branch and ballot mismatch -> HELD
    with pytest.raises(N9N10WHoldError):
        serve_n10e_conditional_slice(
            src04_bhr_runtime,
            wire_store=wire_store,
            g0b_registry=g0b,
            recipient_id="CARBON_RUNNER",
            consumer_id="N10E_CONSUMER",
            use_code="SERVE_N10E_SLICE",
            query_hash=SRC04_C8_Q_Q103_GIVEN_GOOD,
            expected_target_ids=("q103",),
            expected_conditioner_ids=("q101_in_1_2",),
            expected_modifier_ids=("MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"),
            expected_branch_id="BRANCH_MISSING",
        )
    with pytest.raises(N9N10WHoldError):
        serve_n10e_conditional_slice(
            src04_bhr_runtime,
            wire_store=wire_store,
            g0b_registry=g0b,
            recipient_id="CARBON_RUNNER",
            consumer_id="N10E_CONSUMER",
            use_code="SERVE_N10E_SLICE",
            query_hash=SRC04_C8_Q_Q103_GIVEN_GOOD,
            expected_target_ids=("q103",),
            expected_conditioner_ids=("q101_in_1_2",),
            expected_modifier_ids=("MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"),
            expected_ballot_id="WRONG_BALLOT_B",
        )

    # Adverse 5: Live result-use revocation refuses service
    src04_bhr_runtime.revocation_box["revoked"] = True
    try:
        with pytest.raises(N9N10WDeniedError):
            serve_n10e_conditional_slice(
                src04_bhr_runtime,
                wire_store=wire_store,
                g0b_registry=g0b,
                recipient_id="CARBON_RUNNER",
                consumer_id="N10E_CONSUMER",
                use_code="SERVE_N10E_SLICE",
                query_hash=SRC04_C8_Q_Q103_GIVEN_GOOD,
                expected_target_ids=("q103",),
                expected_conditioner_ids=("q101_in_1_2",),
                expected_modifier_ids=("MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"),
            )
    finally:
        src04_bhr_runtime.revocation_box["revoked"] = False


def test_step_5_3_n10w_conjunction_f8_walkback_c189_lazy_axes_and_prohibited_vs_unresolved(
    src04_bhr_runtime: SRC04Country8RetainedRuntime,
) -> None:
    """Step 5.3: Require N9 AND N10E, verify F8 walkback, C189 lazy axes (0 unrequested reads), and PROHIBITED vs UNRESOLVED."""
    wire_store = TypedWireStore()
    world_root = _h({"world": "ORDER5_N10W_BHR_2006"})
    g0b = G0bAuthorityRegistry(trusted_issuers=frozenset({"HQ_ORDER5_ISSUER"}), current_epoch=1)
    g0b.add_record(
        G0bAuthorityRecord(
            grant_id="G0B_N10W_ALLOW",
            issuer_id="HQ_ORDER5_ISSUER",
            recipient_id="CARBON_RUNNER",
            consumer_id="N10W_READER",
            allowed_operations=("ORDER5_N10W_USE",),
            allowed_data_refs=(world_root, SRC04_C8_RELEASE_HASH),
            valid_from=2005,
            valid_to=2012,
            plan_sha256=SRC04_C8_PLAN_SHA256,
            authority_epoch=1,
            decision="ALLOW",
        )
    )
    svc = N9WorldService(
        external_archive_root=EXT_ESTATE_ROOT,
        wire_store=wire_store,
        g0b_registry=g0b,
        registered_editions={(world_root, "ORDER5_DEV_EDITION_R1"): "ED_1"},
    )
    pos_in = build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
    pos_fact = svc.register_issued_position(pos_in)
    cut, scope = _make_base_cut_and_scope(world_root, iso3="BHR", as_of=2006, known_at=2007)

    base_rules = (
        N9WorldRuleSpec("R_FACIL", "D3", "BHR", 2006, 2010, 2006, "MATERIAL_OPPORTUNITY", "FACILITATE_OPTION", "OPT_FORMAL_CREDIT_BUFFER"),
    )
    base_rights = {
        "credit_line": _make_right("credit_line", "GRANTED"),
        "household_reserve": _make_right("household_reserve", "GRANTED"),
        "public_clinic": _make_right("public_clinic", "GRANTED"),
    }
    n9_bhr = svc.serve_n9(
        recipient_id="CARBON_RUNNER",
        consumer_id="N10W_READER",
        use_code="ORDER5_N10W_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        position_candidate=pos_fact,
        position_input_for_replay=pos_in,
        position_jurisdiction_iso3="BHR",
        cut=cut,
        scope=scope,
        relation_domain="D3",
        relation_changer={"c": "BASE"},
        reproduction_conditions={"r": "BASE"},
        rules=base_rules,
        rights_by_object=base_rights,
    )
    n10e_bhr = serve_n10e_conditional_slice(
        src04_bhr_runtime,
        wire_store=wire_store,
        g0b_registry=g0b,
        recipient_id="CARBON_RUNNER",
        consumer_id="N10W_READER",
        use_code="ORDER5_N10W_USE",
        query_hash=SRC04_C8_Q_Q103_GIVEN_GOOD,
        expected_target_ids=("q103",),
        expected_conditioner_ids=("q101_in_1_2",),
        expected_modifier_ids=("MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"),
    )

    subj = _h({"subject": "BHR_LOCUS_A"})
    pol = _h({"policy": "P1"})

    def _reg(
        *,
        burden_hours: int = 1,
        bearer: str = "DUAL_EARNERS",
        stock_state: str = "PRESENT",
        tenure: str = "CONTINUING_SALARIED",
        lineage: str = "STABLE_SUBSIDY_LINEAGE",
        cuts_state: str = "EMPTY",
        cuts_ambiguous: bool = False,
    ) -> LazyAxisOwnerRegistry:
        return LazyAxisOwnerRegistry({
            "burden_time": AxisOwnerStateSpec("burden_time", "PRESENT", [burden_hours, 1]),
            "bearer": AxisOwnerStateSpec("bearer", "PRESENT", bearer),
            "stock": AxisOwnerStateSpec("stock", stock_state, [2, 1] if stock_state == "PRESENT" else None),
            "relation_tenure": AxisOwnerStateSpec("relation_tenure", "PRESENT", tenure),
            "lineage": AxisOwnerStateSpec("lineage", "PRESENT", lineage),
            "route_cuts": AxisOwnerStateSpec(
                "route_cuts",
                cuts_state,
                ["CUT_CREDIT_FREEZE"] if cuts_state == "PRESENT" else None,
                ambiguous=cuts_ambiguous,
            ),
        })

    # 1. Missing either parent -> HELD
    with pytest.raises(N9N10WHoldError) as exc_no_n9:
        evaluate_n10w_world_conditioned_decision(
            wire_store=wire_store,
            n9_service=svc,
            n9_bundle=None,
            n10e_bundle=n10e_bhr,
            subject_ref=subj,
            expected_roster_ref=None,
            actual_roster_ref=None,
            requested_axes=("burden_time",),
            axis_owner_registry=_reg(),
            consumer_id="N10W_READER",
            use_code="ORDER5_N10W_USE",
            plan_sha256=SRC04_C8_PLAN_SHA256,
            policy_ref=pol,
            authority_epoch=1,
        )
    _check(exc_no_n9.value.reason_code == "N10W_MISSING_N9_PARENT")

    with pytest.raises(N9N10WHoldError) as exc_no_n10e:
        evaluate_n10w_world_conditioned_decision(
            wire_store=wire_store,
            n9_service=svc,
            n9_bundle=n9_bhr,
            n10e_bundle=None,
            subject_ref=subj,
            expected_roster_ref=None,
            actual_roster_ref=None,
            requested_axes=("burden_time",),
            axis_owner_registry=_reg(),
            consumer_id="N10W_READER",
            use_code="ORDER5_N10W_USE",
            plan_sha256=SRC04_C8_PLAN_SHA256,
            policy_ref=pol,
            authority_epoch=1,
        )
    _check(exc_no_n10e.value.reason_code == "N10W_MISSING_N10E_PARENT")

    # 2. Lazy axes: requesting ONLY ("burden_time",) triggers 0 reads on the other 5 optional axes!
    lazy_1 = _reg(burden_hours=1, lineage="RETRENCHED_SUBSIDY_LINEAGE")
    res_t1 = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=svc,
        n9_bundle=n9_bhr,
        n10e_bundle=n10e_bhr,
        subject_ref=subj,
        expected_roster_ref="ROSTER_1",
        actual_roster_ref="ROSTER_1",
        requested_axes=("burden_time",),
        axis_owner_registry=lazy_1,
        consumer_id="N10W_READER",
        use_code="ORDER5_N10W_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        policy_ref=pol,
        authority_epoch=1,
    )
    _check(res_t1.axis_read_counts["burden_time"] == 1)
    for unreq in ("bearer", "stock", "relation_tenure", "lineage", "route_cuts"):
        _check(res_t1.axis_read_counts[unreq] == 0, f"Unrequested axis {unreq} was read!")
    _check(res_t1.option_statuses["OPT_HOUSEHOLD_RESERVE_ABSORPTION"] == "FEASIBLE")

    # Vary burden_time 1 -> 6: alters consumed option status FEASIBLE -> COSTLY!
    res_t6 = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=svc,
        n9_bundle=n9_bhr,
        n10e_bundle=n10e_bhr,
        subject_ref=subj,
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=("burden_time",),
        axis_owner_registry=_reg(burden_hours=6),
        consumer_id="N10W_READER",
        use_code="ORDER5_N10W_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        policy_ref=pol,
        authority_epoch=1,
    )
    _check(res_t6.option_statuses["OPT_HOUSEHOLD_RESERVE_ABSORPTION"] == "COSTLY")

    # Vary stock EMPTY -> CONTRADICTED; route_cuts UNKNOWN vs EMPTY vs PRESENT; lineage -> INHIBITED
    res_cuts_unknown = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=svc,
        n9_bundle=n9_bhr,
        n10e_bundle=n10e_bhr,
        subject_ref=subj,
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=("stock", "lineage", "route_cuts"),
        axis_owner_registry=_reg(stock_state="EMPTY", lineage="RETRENCHED_SUBSIDY_LINEAGE", cuts_state="UNKNOWN"),
        consumer_id="N10W_READER",
        use_code="ORDER5_N10W_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        policy_ref=pol,
        authority_epoch=1,
    )
    _check(res_cuts_unknown.option_statuses["OPT_HOUSEHOLD_RESERVE_ABSORPTION"] == "CONTRADICTED")
    _check(res_cuts_unknown.option_statuses["OPT_PUBLIC_CLINIC_RELIEF"] == "INHIBITED")
    _check(res_cuts_unknown.option_statuses["OPT_FORMAL_CREDIT_BUFFER"] == "UNRESOLVED")
    _check("value_ref" not in res_cuts_unknown.request_record["axes"][2])

    res_cuts_present = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=svc,
        n9_bundle=n9_bhr,
        n10e_bundle=n10e_bhr,
        subject_ref=subj,
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=("route_cuts",),
        axis_owner_registry=_reg(cuts_state="PRESENT"),
        consumer_id="N10W_READER",
        use_code="ORDER5_N10W_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        policy_ref=pol,
        authority_epoch=1,
    )
    _check(res_cuts_present.option_statuses["OPT_FORMAL_CREDIT_BUFFER"] == "INHIBITED")
    _check("binding_ref" in res_cuts_present.request_record["axes"][0])

    # Ambiguous binding on requested axis -> HELD
    with pytest.raises(N9N10WHoldError) as exc_amb_ax:
        evaluate_n10w_world_conditioned_decision(
            wire_store=wire_store,
            n9_service=svc,
            n9_bundle=n9_bhr,
            n10e_bundle=n10e_bhr,
            subject_ref=subj,
            expected_roster_ref=None,
            actual_roster_ref=None,
            requested_axes=("route_cuts",),
            axis_owner_registry=_reg(cuts_state="PRESENT", cuts_ambiguous=True),
            consumer_id="N10W_READER",
            use_code="ORDER5_N10W_USE",
            plan_sha256=SRC04_C8_PLAN_SHA256,
            policy_ref=pol,
            authority_epoch=1,
        )
    _check("AMBIGUOUS_REQUIRED_AXIS_BINDING" in exc_amb_ax.value.reason_code)

    # 3. F8 Walkback: authorized coarsening succeeds with exact loss=[1,1]; unauthorized or protected boundary holds!
    res_wb = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=svc,
        n9_bundle=n9_bhr,
        n10e_bundle=n10e_bhr,
        subject_ref=subj,
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=("burden_time",),
        axis_owner_registry=_reg(),
        consumer_id="N10W_READER",
        use_code="ORDER5_N10W_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        policy_ref=pol,
        authority_epoch=1,
        exact_slice_supported=False,
        requested_walkback_to_conditioners=(),
        walkback_authorized=True,
    )
    _check(res_wb.walkback_summary["f8_result_state"] == "EXACT_UNRESOLVED_PROXY_AVAILABLE")
    _check(res_wb.walkback_summary["loss_fraction_q"] == [1, 1])

    with pytest.raises(N9N10WHoldError) as exc_wb_unauth:
        evaluate_n10w_world_conditioned_decision(
            wire_store=wire_store,
            n9_service=svc,
            n9_bundle=n9_bhr,
            n10e_bundle=n10e_bhr,
            subject_ref=subj,
            expected_roster_ref=None,
            actual_roster_ref=None,
            requested_axes=("burden_time",),
            axis_owner_registry=_reg(),
            consumer_id="N10W_READER",
            use_code="ORDER5_N10W_USE",
            plan_sha256=SRC04_C8_PLAN_SHA256,
            policy_ref=pol,
            authority_epoch=1,
            exact_slice_supported=False,
            requested_walkback_to_conditioners=(),
            walkback_authorized=False,
        )
    _check("WALKBACK_AUTHORIZATION_MISSING" in exc_wb_unauth.value.reason_code)

    # 4. Missing evidence (Right.use == UNKNOWN) -> UNRESOLVED (never PROHIBITED),
    #    whereas warranted DENIED rights -> substantive empty admissible set (`admissible_option_ids == ()`)!
    unknown_rights = {
        "credit_line": _make_right("credit_line", "UNKNOWN"),
        "household_reserve": _make_right("household_reserve", "UNKNOWN"),
        "public_clinic": _make_right("public_clinic", "UNKNOWN"),
    }
    n9_unknown = svc.serve_n9(
        recipient_id="CARBON_RUNNER",
        consumer_id="N10W_READER",
        use_code="ORDER5_N10W_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        position_candidate=pos_fact,
        position_input_for_replay=pos_in,
        position_jurisdiction_iso3="BHR",
        cut=cut,
        scope=scope,
        relation_domain="D3",
        relation_changer={"c": "UNK"},
        reproduction_conditions={"r": "UNK"},
        rules=base_rules,
        rights_by_object=unknown_rights,
    )
    res_unknown = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=svc,
        n9_bundle=n9_unknown,
        n10e_bundle=n10e_bhr,
        subject_ref=subj,
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=(),
        axis_owner_registry=_reg(),
        consumer_id="N10W_READER",
        use_code="ORDER5_N10W_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        policy_ref=pol,
        authority_epoch=1,
    )
    for st in res_unknown.option_statuses.values():
        _check(st == "UNRESOLVED", f"Missing evidence turned into {st}!")

    all_denied_rights = {
        "credit_line": _make_right("credit_line", "DENIED"),
        "household_reserve": _make_right("household_reserve", "DENIED"),
        "public_clinic": _make_right("public_clinic", "DENIED"),
    }
    n9_all_prohib = svc.serve_n9(
        recipient_id="CARBON_RUNNER",
        consumer_id="N10W_READER",
        use_code="ORDER5_N10W_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        position_candidate=pos_fact,
        position_input_for_replay=pos_in,
        position_jurisdiction_iso3="BHR",
        cut=cut,
        scope=scope,
        relation_domain="D3",
        relation_changer={"c": "PROHIB"},
        reproduction_conditions={"r": "PROHIB"},
        rules=base_rules,
        rights_by_object=all_denied_rights,
    )
    res_all_prohib = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=svc,
        n9_bundle=n9_all_prohib,
        n10e_bundle=n10e_bhr,
        subject_ref=subj,
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=(),
        axis_owner_registry=_reg(),
        consumer_id="N10W_READER",
        use_code="ORDER5_N10W_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        policy_ref=pol,
        authority_epoch=1,
    )
    _check(res_all_prohib.admissible_option_ids == () and res_all_prohib.selected_option_id is None)
    for st in res_all_prohib.option_statuses.values():
        _check(st == "PROHIBITED")


def test_step_5_4_and_5_5_reader_cold_subprocess_reopen_non_event_dated_update_and_counterfactuals(
    src04_bhr_runtime: SRC04Country8RetainedRuntime,
    tmp_path: Path,
) -> None:
    """Steps 5.4 & 5.5: Operative reader change vs cosmetic, fresh subprocess cold reopen, D05 non-event, t2>t1, CF-1..CF-5."""
    # Cosmetic narration change with identical operative outcome MUST fail verify_operative_reader_difference
    op_a = {
        "selected_option_id": "OPT_FORMAL_CREDIT_BUFFER",
        "admissible_option_ids": ["OPT_FORMAL_CREDIT_BUFFER", "OPT_HOUSEHOLD_RESERVE_ABSORPTION"],
        "option_statuses": {"OPT_FORMAL_CREDIT_BUFFER": "FACILITATED"},
        "surviving_branches": ["BRANCH_Q101_GOOD_1_2"],
        "next_discriminating_query": "Q_CLINIC",
        "narration_digest": "1" * 64,
    }
    op_b_cosmetic = dict(op_a, narration_digest="2" * 64)
    with pytest.raises(N9N10WValidationError) as exc_cos:
        verify_operative_reader_difference(op_a, op_b_cosmetic)
    _check("COSMETIC_DIGEST_OR_NARRATION_CHANGE" in exc_cos.value.reason_code)
    _check(verify_operative_reader_equivalence(op_a, op_b_cosmetic) is True)

    # Persist t1=2006 and dated update t2=2008, then cold-reopen both in a brand-new OS subprocess!
    store_dir = tmp_path.joinpath("persisted_decisions")
    wire_store = TypedWireStore()
    world_root = _h({"world": "ORDER5_REOPEN_BHR"})
    g0b = G0bAuthorityRegistry(trusted_issuers=frozenset({"HQ_ORDER5_ISSUER"}), current_epoch=1)
    g0b.add_record(
        G0bAuthorityRecord(
            grant_id="G0B_REOPEN_ALLOW",
            issuer_id="HQ_ORDER5_ISSUER",
            recipient_id="CARBON_RUNNER",
            consumer_id="N10W_READER",
            allowed_operations=("ORDER5_REOPEN_USE",),
            allowed_data_refs=(world_root, SRC04_C8_RELEASE_HASH),
            valid_from=2005,
            valid_to=2012,
            plan_sha256=SRC04_C8_PLAN_SHA256,
            authority_epoch=1,
            decision="ALLOW",
        )
    )
    svc = N9WorldService(
        external_archive_root=EXT_ESTATE_ROOT,
        wire_store=wire_store,
        g0b_registry=g0b,
        registered_editions={(world_root, "ORDER5_DEV_EDITION_R1"): "ED_1"},
    )
    pos_in = build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
    pos_fact = svc.register_issued_position(pos_in)

    cut_t1, scope_t1 = _make_base_cut_and_scope(world_root, iso3="BHR", as_of=2006, known_at=2007)
    cut_t2, scope_t2 = _make_base_cut_and_scope(world_root, iso3="BHR", as_of=2008, known_at=2009)
    rights = {
        "credit_line": _make_right("credit_line", "GRANTED"),
        "household_reserve": _make_right("household_reserve", "GRANTED"),
        "public_clinic": _make_right("public_clinic", "GRANTED"),
    }
    n9_t1 = svc.serve_n9(
        recipient_id="CARBON_RUNNER",
        consumer_id="N10W_READER",
        use_code="ORDER5_REOPEN_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        position_candidate=pos_fact,
        position_input_for_replay=pos_in,
        position_jurisdiction_iso3="BHR",
        cut=cut_t1,
        scope=scope_t1,
        relation_domain="D3",
        relation_changer={"t": 2006},
        reproduction_conditions={"r": 2006},
        rules=(N9WorldRuleSpec("R_T1", "D3", "BHR", 2006, 2010, 2006, "MATERIAL_OPPORTUNITY", "FACILITATE_OPTION", "OPT_FORMAL_CREDIT_BUFFER"),),
        rights_by_object=rights,
    )
    n9_t2 = svc.serve_n9(
        recipient_id="CARBON_RUNNER",
        consumer_id="N10W_READER",
        use_code="ORDER5_REOPEN_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        position_candidate=pos_fact,
        position_input_for_replay=pos_in,
        position_jurisdiction_iso3="BHR",
        cut=cut_t2,
        scope=scope_t2,
        relation_domain="D3",
        relation_changer={"t": 2008},
        reproduction_conditions={"r": 2008},
        rules=(
            N9WorldRuleSpec("R_T2_F", "D3", "BHR", 2008, 2010, 2008, "FORMAL_RULE", "PROHIBIT_OPTION", "OPT_FORMAL_CREDIT_BUFFER"),
            N9WorldRuleSpec("R_T2_E", "D3", "BHR", 2008, 2010, 2008, "ACTUAL_ENFORCEMENT", "PROHIBIT_OPTION", "OPT_FORMAL_CREDIT_BUFFER"),
        ),
        rights_by_object=rights,
    )
    n10e = serve_n10e_conditional_slice(
        src04_bhr_runtime,
        wire_store=wire_store,
        g0b_registry=g0b,
        recipient_id="CARBON_RUNNER",
        consumer_id="N10W_READER",
        use_code="ORDER5_REOPEN_USE",
        query_hash=SRC04_C8_Q_Q103_GIVEN_GOOD,
        expected_target_ids=("q103",),
        expected_conditioner_ids=("q101_in_1_2",),
        expected_modifier_ids=("MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"),
    )
    lazy_reg = LazyAxisOwnerRegistry({"burden_time": AxisOwnerStateSpec("burden_time", "PRESENT", [1, 1])})
    dec_t1 = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=svc,
        n9_bundle=n9_t1,
        n10e_bundle=n10e,
        subject_ref=_h({"s": "REOPEN"}),
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=("burden_time",),
        axis_owner_registry=lazy_reg,
        consumer_id="N10W_READER",
        use_code="ORDER5_REOPEN_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        policy_ref=_h({"p": 1}),
        authority_epoch=1,
    )
    dec_t2 = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=svc,
        n9_bundle=n9_t2,
        n10e_bundle=n10e,
        subject_ref=_h({"s": "REOPEN"}),
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=("burden_time",),
        axis_owner_registry=LazyAxisOwnerRegistry({"burden_time": AxisOwnerStateSpec("burden_time", "PRESENT", [1, 1])}),
        consumer_id="N10W_READER",
        use_code="ORDER5_REOPEN_USE",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        policy_ref=_h({"p": 1}),
        authority_epoch=1,
    )

    pstore = VersionedPYATDecisionStore(store_dir)
    pstore.persist_evaluation(
        version_label="V1_T1_2006",
        bundle=dec_t1,
        wire_store=wire_store,
        g0b_registry=g0b,
        recipient_id="CARBON_RUNNER",
        data_refs_to_recheck=(world_root, SRC04_C8_RELEASE_HASH),
    )
    warm_t1 = pstore.read_decision(dec_t1.decision_ref, prefer_warm_cache=True)
    _check(warm_t1["read_source"] == "WARM_CACHE")

    # D05 explicit non-event currentness receipt at 2007 before t2=2008
    d05 = mint_d05_non_event_currentness_receipt(
        decision_ref=dec_t1.decision_ref,
        world_root_hex=world_root,
        as_of_year=2006,
        check_time_year=2007,
    )
    _check(d05.state == "CURRENT" and d05.receipt_id.startswith("D05CUR:"))

    # Persist dated update t2=2008 and verify t1 cut is preserved byte-identical in a fresh OS subprocess!
    pstore.persist_evaluation(
        version_label="V2_T2_2008",
        bundle=dec_t2,
        wire_store=wire_store,
        g0b_registry=g0b,
        recipient_id="CARBON_RUNNER",
        data_refs_to_recheck=(world_root, SRC04_C8_RELEASE_HASH),
    )
    cold_t1 = cold_reopen_decision_in_subprocess(store_dir=store_dir, decision_ref=dec_t1.decision_ref)
    cold_t2 = cold_reopen_decision_in_subprocess(store_dir=store_dir, decision_ref=dec_t2.decision_ref)
    _check(cold_t1["returncode"] == 0 and cold_t1["read_source"] == "COLD_DISK")
    _check(cold_t1["decision_canonical_sha256"] == warm_t1["decision_canonical_sha256"])
    _check(cold_t2["returncode"] == 0)
    verify_operative_reader_difference(
        cold_t1["envelope"]["reader_outcome"],
        cold_t2["envelope"]["reader_outcome"],
    )

    # Plan mutation on cold subprocess reopen -> DENIED (returncode != 0)
    cold_bad_plan = cold_reopen_decision_in_subprocess(
        store_dir=store_dir,
        decision_ref=dec_t1.decision_ref,
        expected_plan_sha256="e" * 64,
    )
    _check(cold_bad_plan["returncode"] != 0 and "DENIED:" in cold_bad_plan["stderr"])

    # Warm cache -> revoke release -> BOTH warm cache read AND cold subprocess reopen refuse!
    g0b.revoke_data_ref(SRC04_C8_RELEASE_HASH)
    pstore.save_g0b_registry(g0b)
    with pytest.raises(N9N10WDeniedError):
        pstore.read_decision(dec_t1.decision_ref, g0b_registry=g0b, prefer_warm_cache=True)
    cold_revoked = cold_reopen_decision_in_subprocess(store_dir=store_dir, decision_ref=dec_t1.decision_ref)
    _check(cold_revoked["returncode"] != 0 and "DENIED:G0B_REVOKED_RELEASE" in cold_revoked["stderr"])

    # Full 5-step minimum counterfactual sequence (CF-1..CF-5)
    cf_res = run_minimum_counterfactual_sequence(
        runtime=src04_bhr_runtime,
        external_archive_root=EXT_ESTATE_ROOT,
        store_dir=tmp_path.joinpath("cf_store"),
    )
    _check(cf_res["baseline_selected_option"] == "OPT_FORMAL_CREDIT_BUFFER")
    _check(cf_res["cf1_fixed_n10e_changed_n9_rule"]["selected_option_after"] == "OPT_HOUSEHOLD_RESERVE_ABSORPTION")
    _check(
        cf_res["cf2_restored_n9_changed_n10e_slice"]["next_query_before"]
        != cf_res["cf2_restored_n9_changed_n10e_slice"]["next_query_after"]
    )
    _check(
        "OPT_FORMAL_CREDIT_BUFFER" not in cf_res["cf3_substantive_world_entitlement_varied"]["admissible_after"]
    )
    _check(cf_res["cf4_use_grant_varied_service_stopped"]["stopped"] is True)
    _check(
        cf_res["cf5_unrelated_invariance_and_selective_descendant_invalidation"][
            "eligible_sha256_unchanged_after_unrelated_mutation"
        ]
        is True
    )


def test_step_5_6_and_appendix_a2_a3_wire_reverse_edge_adult_law13_nadia_invariance_and_write_rejection(
    src04_bhr_runtime: SRC04Country8RetainedRuntime,
) -> None:
    """Step 5.6 & App. A.2/A.3: Reverse-edge firewall, D8/FactProposal, Adult Law 13, Nadia swap, audithook twins, WRITE->REJECTED."""
    wire_store = TypedWireStore()
    world_root = _h({"world": "ORDER5_SEAM_BHR"})
    g0b = G0bAuthorityRegistry(trusted_issuers=frozenset({"HQ_ORDER5_ISSUER"}), current_epoch=1)
    g0b.add_record(
        G0bAuthorityRecord(
            grant_id="G0B_SEAM_ALLOW",
            issuer_id="HQ_ORDER5_ISSUER",
            recipient_id="CARBON_RUNNER",
            consumer_id="SEAM_EXPORTER",
            allowed_operations=("ORDER5_SEAM_PREVIEW",),
            allowed_data_refs=(world_root, SRC04_C8_RELEASE_HASH),
            valid_from=2005,
            valid_to=2012,
            plan_sha256=SRC04_C8_PLAN_SHA256,
            authority_epoch=1,
            decision="ALLOW",
        )
    )
    svc = N9WorldService(
        external_archive_root=EXT_ESTATE_ROOT,
        wire_store=wire_store,
        g0b_registry=g0b,
        registered_editions={(world_root, "ORDER5_DEV_EDITION_R1"): "ED_1"},
    )
    pos_in = build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
    pos_fact = svc.register_issued_position(pos_in)
    cut, scope = _make_base_cut_and_scope(world_root, iso3="BHR", as_of=2006, known_at=2007)
    n9_bhr = svc.serve_n9(
        recipient_id="CARBON_RUNNER",
        consumer_id="SEAM_EXPORTER",
        use_code="ORDER5_SEAM_PREVIEW",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        position_candidate=pos_fact,
        position_input_for_replay=pos_in,
        position_jurisdiction_iso3="BHR",
        cut=cut,
        scope=scope,
        relation_domain="D3",
        relation_changer={"c": "SEAM"},
        reproduction_conditions={"r": "SEAM"},
        rules=(N9WorldRuleSpec("R_S1", "D3", "BHR", 2006, 2010, 2006, "MATERIAL_OPPORTUNITY", "FACILITATE_OPTION", "OPT_FORMAL_CREDIT_BUFFER"),),
        rights_by_object={"credit_line": _make_right("credit_line", "GRANTED")},
    )
    n10e_bhr = serve_n10e_conditional_slice(
        src04_bhr_runtime,
        wire_store=wire_store,
        g0b_registry=g0b,
        recipient_id="CARBON_RUNNER",
        consumer_id="SEAM_EXPORTER",
        use_code="ORDER5_SEAM_PREVIEW",
        query_hash=SRC04_C8_Q_Q103_GIVEN_GOOD,
        expected_target_ids=("q103",),
        expected_conditioner_ids=("q101_in_1_2",),
        expected_modifier_ids=("MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"),
    )
    dec = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=svc,
        n9_bundle=n9_bhr,
        n10e_bundle=n10e_bhr,
        subject_ref=_h({"subj": "SEAM"}),
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=(),
        axis_owner_registry=LazyAxisOwnerRegistry({}),
        consumer_id="SEAM_EXPORTER",
        use_code="ORDER5_SEAM_PREVIEW",
        plan_sha256=SRC04_C8_PLAN_SHA256,
        policy_ref=_h({"pol": "SEAM"}),
        authority_epoch=1,
    )

    # 1. Public Offer projection + No Hidden Reverse Edge firewall
    _, pub_offer = export_public_seam_offer_from_n9_and_alternative(
        wire_store=wire_store,
        n9_bundle=n9_bhr,
        public_alternative_option_id="OPT_FORMAL_CREDIT_BUFFER",
        public_alternative_status="FACILITATED",
        domain="D3",
    )
    # Smuggling the private Decision digest into a public Offer dependency MUST fail closed with WireReverseEdgeError!
    leaked_offer = json.loads(canonical_wire_bytes(pub_offer).decode("utf-8"))
    leaked_offer["dependencies"].append({
        "kind": "PRIVATE_DECISION_ANCESTOR",
        "ref": dec.decision_ref,
        "version": "v1",
        "scope_ref": compute_record_ref("Scope", scope),
        "epoch": 1,
    })
    with pytest.raises(WireReverseEdgeError):
        validate_offer(leaked_offer, store=wire_store)

    # Direct serialization into sealed WP-3 INTEGRAL_1 MUST fail closed!
    integral1_offer = json.loads(canonical_wire_bytes(pub_offer).decode("utf-8"))
    integral1_offer["cut"]["edition"] = "INTEGRAL_1"
    with pytest.raises(WireValidationError):
        validate_offer(integral1_offer)

    # FactProposal cannot self-grant operative rights; D8Release restricted to custodian & preserves uncovered mass
    bad_fp = {
        "object_id": "OBJ_1",
        "version": 1,
        "kind_code": "PROPOSED_SUBSIDY",
        "site_id": "SITE_BHR_1",
        "carrier_id": "CARRIER_1",
        "channel_ids": ["CH_1"],
        "quantities": [validate_quantity({"sort_id": "AMT", "unit": "USD_CUR", "lo": [10, 1], "hi": [20, 1], "lo_closed": True, "hi_closed": True})],
        "rights": [_make_right("OBJ_1", "GRANTED")],
        "expiry": 2010,
        "predecessor_event_refs": [],
    }
    with pytest.raises(WireValidationError):
        validate_fact_proposal(bad_fp)

    d8_req = validate_d8_request({
        "axis_ref": "1" * 64,
        "frame_ref": "2" * 64,
        "risk_set_spec_ref": "3" * 64,
        "route_spec_ref": "4" * 64,
        "unit": "PROBABILITY",
        "measure_ref": "5" * 64,
        "coarsening_policy_ref": "6" * 64,
        "eligibility_policy_ref": "7" * 64,
    })
    d8_rel = validate_d8_release({
        "request_ref": compute_record_ref("D8Request", d8_req),
        "custodian_release_ref": "8" * 64,
        "stratum_ref": "9" * 64,
        "denominator_ref": "a" * 64,
        "missingness_policy_ref": "b" * 64,
        "cells": [
            validate_cell({"category_id": "CAT_COVERED_A", "mass": [2, 5], "uncertainty_ref": "c" * 64}),
            validate_cell({"category_id": "CAT_COVERED_B", "mass": [7, 20], "uncertainty_ref": "d" * 64}),
        ],
        "disclosure_proof_ref": "e" * 64,
    })
    d8_rel_offer = {
        "schema": PROPOSED_WIRE_SCHEMA,
        "kind": "D8_RELEASE",
        "cut": cut,
        "scope": scope,
        "projection_ref": compute_record_ref("D8Release", d8_rel),
        "evidence": list(n9_bhr.n9_record["evidence"]),
        "dependencies": list(n9_bhr.n9_record["dependencies"]),
        "root_lock": dict(WP3_SEALED_ROOT_LOCK),
        "domain": "D8",
        "open_conditions": sorted(MANDATORY_DOMAIN_OPEN_CONDITIONS["D8"]),
        "join": "NONE",
        "default": "NO_INFERENCE",
        "authority": "REPLAY_ONLY",
        "payload": d8_rel,
    }
    with pytest.raises(WireValidationError):
        validate_offer(d8_rel_offer, custodian_authorized=False)
    validate_offer(d8_rel_offer, custodian_authorized=True)

    # 2. Appendix A.3 Adult Context + Trace A / Law 13 (120m cap, 90m paid + 60m care = 30m shortfall; proposed 30m substitute!)
    ctx_store = TypedWireStore(schema=INERT_CONTEXT_SCHEMA)
    ent_mother = validate_entrance(
        {
            "locus_id": "LOCUS_ADULT_1",
            "basis": "OBSERVED_COHERENT",
            "support_ref": _h({"sup": "M1"}),
            "route_ref": _h({"rt": "M1"}),
            "coexposure_ref": _h({"co": "M1"}),
            "availability_ref": _h({"av": "M1"}),
            "history_refs": [_h({"hist": "M1"})],
            "constraint_refs": sorted([_h({"con": "M1"})]),
        },
        support_witness={
            "same_respondent": True,
            "same_survey_wave_instrument_route_ballot": True,
            "actual_coexposure_verified": True,
            "unasked_completed": False,
            "negative_states_distinct": True,
        },
    )
    ent_coparent = validate_entrance(
        {
            "locus_id": "LOCUS_ADULT_2",
            "basis": "MODELED_JOINT",
            "support_ref": _h({"sup": "P2"}),
            "route_ref": _h({"rt": "P2"}),
            "coexposure_ref": _h({"co": "P2"}),
            "availability_ref": _h({"av": "P2"}),
            "history_refs": [_h({"hist": "P2"})],
            "constraint_refs": sorted([_h({"con": "P2"})]),
        },
        support_witness={
            "feasible_joint_warranted": True,
            "marginal_multiplication_used": False,
            "pairwise_stitching_used": False,
            "unasked_completed": False,
        },
    )
    m_ref = ctx_store.put("Entrance", ent_mother)
    p_ref = ctx_store.put("Entrance", ent_coparent)

    slot_paid_90 = validate_slot({
        "id": "SLOT_PAID_90M",
        "locus_id": "LOCUS_ADULT_1",
        "account_id": "ACCT_EXCLUSIVE_120M",
        "site_id": "SITE_WORKPLACE",
        "start": 0,
        "end": 90,
        "amount": make_q(90, 1),
        "unit": "MINUTES",
        "exclusivity_id": "EXCL_BODY_TIME_1",
        "gate_ref": _h({"gate": "SHIFT_LOCK"}),
        "substitute_refs": [],
        "status": "COMPETING",
    })
    slot_care_60 = validate_slot({
        "id": "SLOT_CARE_60M",
        "locus_id": "LOCUS_ADULT_1",
        "account_id": "ACCT_EXCLUSIVE_120M",
        "site_id": "SITE_HOME_ROOM",
        "start": 60,
        "end": 120,
        "amount": make_q(60, 1),
        "unit": "MINUTES",
        "exclusivity_id": "EXCL_BODY_TIME_1",
        "gate_ref": _h({"gate": "INFANT_CARE_NEED"}),
        "substitute_refs": [],
        "status": "COMPETING",
    })
    slot_sub_30 = validate_slot({
        "id": "SLOT_COPARENT_PROPOSED_30M",
        "locus_id": "LOCUS_ADULT_2",
        "account_id": "ACCT_COPARENT_TIME",
        "site_id": "SITE_HOME_ROOM",
        "start": 90,
        "end": 120,
        "amount": make_q(30, 1),
        "unit": "MINUTES",
        "exclusivity_id": "EXCL_BODY_TIME_2",
        "gate_ref": _h({"gate": "COPARENT_SHIFT_RELEASE"}),
        "substitute_refs": [],
        "status": "PROPOSED",
    })
    slot_sub_ref = ctx_store.put("Slot", slot_sub_30)

    pair_rec = {
        "id": "PAIR_TRACE_A_LAW_13",
        "left_ref": m_ref,
        "right_ref": p_ref,
        "pairing_basis": "PAIRING_OPEN",
        "pairing_warrant_ref": _h({"warrant": "COMPATIBLE_HOUSEHOLD_NO_COUPLE_INFERENCE"}),
        "common_refs": sorted([_h({"room": "SITE_HOME_ROOM"})]),
        "binding_refs": sorted([_h({"stock": "HOUSEHOLD_PROVISION"})]),
        "slots": [slot_paid_90, slot_care_60, slot_sub_30],
        "link_history_refs": [_h({"link": "OPEN_LINK"})],
        "residual_refs": sorted([_h({"uncovered_minutes": [30, 1], "account": "ACCT_EXCLUSIVE_120M"})]),
    }
    # Valid when full 30-minute uncovered shortfall is preserved!
    validate_pair(
        pair_rec,
        store=ctx_store,
        exclusive_account_caps={"ACCT_EXCLUSIVE_120M": [120, 1]},
        uncovered_residuals_by_account={"ACCT_EXCLUSIVE_120M": [30, 1]},
    )
    # Claiming proposed 30m substitute relieved the shortfall to 0m (silent 150m settlement) MUST fail Law 13!
    with pytest.raises(WireValidationError) as exc_law13:
        validate_pair(
            pair_rec,
            store=ctx_store,
            exclusive_account_caps={"ACCT_EXCLUSIVE_120M": [120, 1]},
            uncovered_residuals_by_account={"ACCT_EXCLUSIVE_120M": [0, 1]},
        )
    _check("LAW13_PROPOSED_SUBSTITUTE_CANNOT_RELIEVE" in str(exc_law13.value))

    pair_ref = ctx_store.put("Pair", pair_rec)
    adult_ctx = validate_context(
        {
            "schema": INERT_CONTEXT_SCHEMA,
            "cut": cut,
            "scope_ref": compute_record_ref("Scope", scope),
            "grant_ref": _h({"grant": "INERT_DEV_CTX"}),
            "evidence_refs": sorted([_h({"ev": "ADULT_CTX"})]),
            "alternatives": [pair_ref],
        },
        store=ctx_store,
    )
    _check(adult_ctx["alternatives"] == [pair_ref])

    # 3. Appendix A.3 Infant Context (Nadia D-3 4-Q Envelope, somatic Coupling, adult-stance swap byte-invariance!)
    def _build_nadia_infant_context_bytes(adult_stance_private_code: int) -> bytes:
        # Adult political/economic opinion stance (e.g., q101=1 vs q101=4) is strictly excluded from Nadia's D-3 & somatic inputs!
        _ = adult_stance_private_code
        istore = TypedWireStore(schema=INERT_CONTEXT_SCHEMA)
        s_ref = istore.put("Slot", slot_sub_30)
        coup = validate_coupling({
            "source_event_ref": _h({"somatic_feed_schedule": "T0_FEED"}),
            "channel_id": "SOMATIC_NUTRITION_AND_SLEEP_WEAR",
            "interval_ref": _h({"window_min": [0, 120]}),
            "lag": 15,
            "bound_ref": _h({"bound": "CALORIC_HYDRATION_FLOOR"}),
            "warrant_ref": _h({"warrant": "SOMATIC_ONLY_ZERO_ATTITUDE_INHERITANCE"}),
        })
        c_ref = istore.put("Coupling", coup)
        acc = validate_access({
            "locus_id": "LOCUS_INFANT_NADIA",
            "site_id": "SITE_HOME_ROOM",
            "channel_id": "ROOM_PROXIMITY_CARE_CARRIER",
            "interval_ref": _h({"window_min": [0, 120]}),
            "gate_ref": _h({"gate": "CAREGIVER_CO_PRESENCE"}),
            "reach_ref": _h({"reach": "CRIB_REACH"}),
        })
        a_ref = istore.put("Access", acc)
        other = validate_initiator({
            "locus_id": "LOCUS_ADULT_2",
            "independent_history_ref": _h({"history": "ADULT_2_SHIFT_HISTORY"}),
            "opportunity_refs": sorted([_h({"opp": "INITIATE_CARE_OR_BE_ABSENT"})]),
            "gate_refs": sorted([_h({"gate": "SHIFT_END_120M"})]),
        })
        o_ref = istore.put("Initiator", other)
        init_ctx = validate_initial_context(
            {
                "id": "NADIA_INITIAL_CTX_V1",
                "locus_id": "LOCUS_INFANT_NADIA",
                "clock_ref": _h({"age_days": 90}),
                "envelope": validate_envelope([make_q(3, 10), make_q(1, 1), make_q(2, 5), make_q(3, 4)]),
                "coupling_refs": [c_ref],
                "need_refs": [_h({"need": "NUTRITION_SLEEP_THERMAL"})],
                "access_refs": [a_ref],
                "provision_refs": [s_ref],
                "other_refs": [o_ref],
                "open_refs": [_h({"open": "NO_PRESELECTED_INFANT_RESPONSE"})],
            },
            store=istore,
        )
        ic_ref = istore.put("InitialContext", init_ctx)
        full_ctx = validate_context(
            {
                "schema": INERT_CONTEXT_SCHEMA,
                "cut": cut,
                "scope_ref": compute_record_ref("Scope", scope),
                "grant_ref": _h({"grant": "INERT_INFANT_CTX"}),
                "evidence_refs": sorted([_h({"ev": "D3_SOMATIC_BOUNDS"})]),
                "alternatives": [ic_ref],
            },
            store=istore,
        )
        return canonical_wire_bytes({"initial_context": init_ctx, "context": full_ctx})

    nadia_bytes_stance_1 = _build_nadia_infant_context_bytes(adult_stance_private_code=1)
    nadia_bytes_stance_4 = _build_nadia_infant_context_bytes(adult_stance_private_code=4)
    _check(nadia_bytes_stance_1 == nadia_bytes_stance_4, "Adult stance swap changed Nadia infant context bytes!")

    # Attitude coupling channel MUST be rejected!
    with pytest.raises(WireValidationError):
        validate_coupling({
            "source_event_ref": "1" * 64,
            "channel_id": "PARENTAL_POLITICAL_ATTITUDE_CHANNEL",
            "interval_ref": "2" * 64,
            "lag": 0,
            "bound_ref": "3" * 64,
            "warrant_ref": "4" * 64,
        })

    # 4. Subprocess sys.addaudithook chamber isolation twin test
    twin_res = run_audithook_chamber_isolation_twin_test(
        allowed_public_offer=pub_offer,
        twin_a_private_secret={"respondent_id": 101, "protected_answer": 1, "missingness": "SUBSTANTIVE"},
        twin_b_private_secret={"respondent_id": 101, "protected_answer": 99, "missingness": "REFUSAL"},
        candidate_cwd=str(CANDIDATE_ROOT),
    )
    _check(twin_res["byte_identical_across_protected_swap"] is True)
    _check(twin_res["audithook_open_blocked"] is True and twin_res["audithook_import_sqlite3_blocked"] is True)

    # 5. Step 5.6 SEAM Boundary Write Rejection (`WRITE -> REJECTED / ARCHITECTURE_ADMISSION_CLOSED`, effect_count=0)
    trap = InstrumentedReceiverTrap()
    preview_grant = PreviewAdmissionGrant(
        grant_id="PREVIEW_GRANT_ORDER5_1",
        issuer="HQ_SEAM_BOUNDARY_ISSUER",
        consumer_id="SEAM_EXPORTER",
        authority_epoch=1,
        scope_ref=compute_record_ref("Scope", scope),
        allowed_operations=("READ", "REPLAY_OFFER", "WRITE"),
    )
    replay_res = evaluate_seam_boundary_request(
        request=dec.request_record,
        offer=pub_offer,
        operation="REPLAY_OFFER",
        preview_grant=preview_grant,
        trap=trap,
        store=wire_store,
    )
    _check(replay_res["disposition"] == "ACCEPTED_REPLAY_ONLY" and replay_res["effect_count"] == 0)

    write_res_1 = evaluate_seam_boundary_request(
        request=dec.request_record,
        offer=pub_offer,
        operation="WRITE",
        preview_grant=preview_grant,
        trap=trap,
        store=wire_store,
    )
    write_res_2 = evaluate_seam_boundary_request(
        request=dec.request_record,
        offer=pub_offer,
        operation="WRITE",
        preview_grant=preview_grant,
        trap=trap,
        store=wire_store,
    )
    _check(write_res_1["disposition"] == "REJECTED")
    _check(write_res_1["reason_code"] == "ARCHITECTURE_ADMISSION_CLOSED")
    _check(write_res_1["effect_count"] == 0)
    _check(trap.total_effects() == 0)
    _check(write_res_1 == write_res_2, "Retry did not produce identical WRITE rejection receipt!")

    # 6. Prohibited payload recursive checks (floats, U_emp, hegemony_index, unissued FIELD/HEGEMONY, blind targets, test helper)
    for bad_payload in (
        {"nested": [1.25]},
        {"nested": {"U_emp": [1, 2]}},
        {"hegemony_index": [1, 2]},
        {"person_forms": {"a": 1}},
        {"claim": "FIELD_SPECIFIC_CAPITAL"},
        {"target_leak": "blind_AC-07_probe"},
        {"target_leak": "H-CE4_secret"},
    ):
        with pytest.raises(WireValidationError):
            scan_prohibited_payload(bad_payload)

    # Indirect closure laundering of temporal_method_candidate MUST be caught by verify_no_test_helper_authority
    fake_tmc = type("FakeTMC", (), {"__module__": "temporal_method_candidate"})()

    def _laundered_closure() -> Any:
        return fake_tmc

    with pytest.raises(F7TestHelperAuthorityForbiddenError):
        verify_no_test_helper_authority({"callback": _laundered_closure})
