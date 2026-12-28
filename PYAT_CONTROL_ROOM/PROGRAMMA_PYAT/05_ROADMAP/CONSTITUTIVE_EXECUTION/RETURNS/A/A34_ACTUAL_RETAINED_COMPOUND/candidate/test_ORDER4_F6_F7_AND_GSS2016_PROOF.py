"""Order 4 Verification Court: F6 Cross-Source Bounds, F7 N8E/N8S Historical Change, & Real Multi-Wave GSS Proof."""
from __future__ import annotations

from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import zipfile

import pytest

from PYAT_CROSSWAVE_FIELD_HISTORY import load_guarded_structural_panel_rows
from PYAT_F6_CROSS_SOURCE_COMPOSITION import (
    F6AdditionalConstraint,
    F6CompositionError,
    F6ContradictoryConstraintsError,
    F6IssuedSamplingInterval,
    F6SourceContribution,
    F6VersionedN9FieldCatalog,
    compose_f6_heterogeneous_sources,
)
from PYAT_F7_HISTORICAL_CHANGE import (
    F7HistoricalChangeError,
    F7TestHelperAuthorityForbiddenError,
    N8ESourceComparabilityDecision,
    N8SDatedInstitutionalEvent,
    N9AsOfTemporalCatalog,
    adjudicate_n8e_measured_change,
    reconstruct_n8s_structural_change,
    verify_no_test_helper_authority,
)
from PYAT_GSS_MULTIWAVE_WORKLOADS import (
    GSSMultiWaveProofError,
    MatchedPositiveConsumerLedger,
    MatchedPositiveState,
    build_selected_slot_gss_r157_estate,
    execute_gss_native_s04_workload,
    extract_n8e_slice_from_gss_estate,
    run_gss2016_surveillance_authority_proof,
)
from PYAT_OD_HARMONIZER_COMPILER import (
    PACK28_HEGEMONY_NODES,
    QueryRecipeSpec,
    load_harmonizer_authority,
)
from rawlsing_next.pre553_country_numeric_carrier import CountryReader, CountryReceipt
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry, AuthoritySnapshot
from rawlsing_next.pre553_empirical_objects import AuthorityRef, ExactRef, semantic_hash
from rawlsing_next.pre553_r5_codec import R5TypedValueCodec
from rawlsing_next.pre553_s04_observed_research import _read, receive_s04_i03_research
from rawlsing_next.pre553_s04_partially_identified_repertoire import (
    BRIDGE_KIND as FINITE_BRIDGE_KIND,
    BRIDGE_OPERATION as FINITE_BRIDGE_OP,
)
from rawlsing_next.pre553_s04_uncertain_repertoire import (
    BRIDGE_KIND as POP_BRIDGE_KIND,
    BRIDGE_OPERATION as POP_BRIDGE_OP,
    INTERVAL_COVERAGE,
    INTERVAL_OPERATION,
)
from rawlsing_next.tests import test_pre553_empirical_query as native_q
import temporal_method_candidate as test_only_tmc


WORKSPACE = Path("/working_dir/c_dfa7dcc2e0f37213")
DL_ROOT = WORKSPACE / "downloads"
EXT_ROOT = WORKSPACE / "external_structural_estate"
GSS_CARRIERS_ROOT = WORKSPACE / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/gss_carriers_ro"


def _ref(kind: str, tag: str) -> ExactRef:
    h = semantic_hash({"kind": kind, "tag": tag})
    return ExactRef(kind, f"urn:rawlsing:order4:{kind.lower()}:{tag}:{h}", h)


def _mk_s04_unary(tag: str, positive_n: int, total_n: int = 10):
    rows = [
        {"id": f"{tag}-R{i:03d}", "responses": {"X": 1 if i < positive_n else 0}}
        for i in range(total_n)
    ]
    src = native_q._build_source(tag, rows, question_namespace=f"{tag}-QNS")
    qa = native_q._query_authority(tag)
    pred = native_q._branch_predicate(src, qa, tag="all")
    q = native_q._query(src, qa, pred, ("X",), tag="unary")
    res = native_q._run(src, qa, pred, q)
    return receive_s04_i03_research(query=q, execution=res)


def _mk_authority_snapshot(
    auth_id: str,
    kind: str,
    operation: str,
    scope_envelope: dict,
) -> AuthoritySnapshot:
    h = semantic_hash({"auth_id": auth_id, "kind": kind, "op": operation, "scope": scope_envelope})
    return AuthoritySnapshot(
        typed_state="ALLOW",
        authority_snapshot_refs=(),
        dependency_refs=(),
        producer_replay_locator_or_reference_root=_ref("REPLAY_ROOT", auth_id),
        authority_id=auth_id,
        authority_version="1.0.0",
        authority_content_hash=h,
        authority_kind=kind,
        decision_state="ALLOW",
        governed_operations=(operation,),
        governed_object_families=("EmpiricalFact@1.0.0",),
        scope_envelope=scope_envelope,
        effective_time_or_interval="2016",
        parent_authority_refs=(),
        negative_limit_refs=(),
        supersession_refs=(),
        interpretation_semantics_fingerprint=semantic_hash({"fp": auth_id}),
        replay_protocol_ref=_ref("REPLAY_PROTOCOL", auth_id),
    )


def _rat_tuple(interval_dict: dict) -> tuple[F, F]:
    lo = F(interval_dict["lower"]["numerator"], interval_dict["lower"]["denominator"])
    hi = F(interval_dict["upper"]["numerator"], interval_dict["upper"]["denominator"])
    return (lo, hi)


@pytest.fixture(scope="module")
def gss_multiwave_proof_fixture(tmp_path_factory):
    """Module-scoped real multi-wave native C11->I03->S04 estates across GSS 2010, 2016, and 2024."""
    root = tmp_path_factory.mktemp("order4_gss_multiwave")

    p28_zip = DL_ROOT / "HARMONIZER_A_HEGEMONY_IMPERIAL_GRAVITY_R4.zip"
    p29_zip = DL_ROOT / "HARMONIZER_AMERICAS_PHASE1_PACK29_H3_H4_RULE8_CANDIDATE_R1.zip"
    with zipfile.ZipFile(p28_zip) as z28, zipfile.ZipFile(p29_zip) as z29:
        d28 = root / "PACK28_R4_DELTA.json"
        l28 = root / "INSTRUMENT_SCOPE_AND_FRAME_LEDGER_R4.json"
        d29 = root / "PACK29_AMERICAS_R1_DELTA.json"
        d28.write_bytes(z28.read("PACK28_HEGEMONY_IMPERIAL_GRAVITY_R4_DELTA.json"))
        l28.write_bytes(z28.read("INSTRUMENT_SCOPE_AND_FRAME_LEDGER_R4.json"))
        d29.write_bytes(z29.read("PACK29_AMERICAS_PHASE1_H3_H4_R1_DELTA.json"))

    harm_bundle = load_harmonizer_authority([d28, d29], ledger_path=l28, enforce_rule8=True)

    src22_ctx = build_selected_slot_gss_r157_estate(
        source_id="SRC22",
        survey_name="GSS2016",
        wave_year_str="2016",
        extracted_carrier_dir=GSS_CARRIERS_ROOT / "SRC22_GSS2016",
        selected_response_fields=(
            "ballot", "givinffor", "givinfusa", "conarmy", "degree", "class", "conpress", "trust",
        ),
        question_texts={
            "ballot": "Ballot used for interview",
            "givinffor": "U.S. authorities monitoring communications of suspected terrorists in foreign countries",
            "givinfusa": "U.S. authorities monitoring communications of ordinary Americans",
            "conarmy": "Confidence in military",
            "degree": "RS highest degree",
            "class": "Subjective class identification",
            "conpress": "Confidence in press",
            "trust": "Can people be trusted or cannot be too careful",
        },
        harmonizer_index=harm_bundle.memberships_by_key,
        work_dir=root / "src22_2016",
    )
    gss2016_proof = run_gss2016_surveillance_authority_proof(
        src22_ctx,
        extra_unary_fields=("conpress", "trust"),
    )

    src21_ctx = build_selected_slot_gss_r157_estate(
        source_id="SRC21",
        survey_name="GSS2010",
        wave_year_str="2010",
        extracted_carrier_dir=GSS_CARRIERS_ROOT / "SRC21_GSS2010",
        selected_response_fields=("conarmy", "conpress"),
        question_texts={
            "conarmy": "Confidence in military",
            "conpress": "Confidence in press",
        },
        harmonizer_index=harm_bundle.memberships_by_key,
        work_dir=root / "src21_2010",
    )
    src21_run = execute_gss_native_s04_workload(
        src21_ctx,
        query_recipes=(
            QueryRecipeSpec("U1_CONARMY", ("conarmy",)),
            QueryRecipeSpec("U1_CONPRESS", ("conpress",)),
        ),
        recipe_id="GSS2010_N8E_BASELINE",
    )

    src23_ctx = build_selected_slot_gss_r157_estate(
        source_id="SRC23",
        survey_name="GSS2024",
        wave_year_str="2024",
        extracted_carrier_dir=GSS_CARRIERS_ROOT / "SRC23_GSS2024",
        selected_response_fields=("conarmy", "trust", "trustv", "trustnv"),
        question_texts={
            "conarmy": "Confidence in military",
            "trust": "Can people be trusted (standard volunteered depends)",
            "trustv": "Can people be trusted (explicit depends option offered)",
            "trustnv": "Can people be trusted (no volunteered depends option)",
        },
        harmonizer_index=harm_bundle.memberships_by_key,
        work_dir=root / "src23_2024",
    )
    src23_run = execute_gss_native_s04_workload(
        src23_ctx,
        query_recipes=(
            QueryRecipeSpec("U1_CONARMY", ("conarmy",)),
            QueryRecipeSpec("U1_TRUST", ("trust",)),
            QueryRecipeSpec("U1_TRUSTV", ("trustv",)),
            QueryRecipeSpec("U1_TRUSTNV", ("trustnv",)),
        ),
        recipe_id="GSS2024_N8E_MODE_AND_VARIANT_CONTROL",
    )

    return {
        "harm_bundle": harm_bundle,
        "src21_ctx": src21_ctx,
        "src21_run": src21_run,
        "src22_ctx": src22_ctx,
        "gss2016_proof": gss2016_proof,
        "src23_ctx": src23_ctx,
        "src23_run": src23_run,
    }


def test_order4_f6_exact_070_060_bounds_s04_readers_sharpening_and_versioned_n9():
    s04_a = _mk_s04_unary("F6-CTRL-LEFT-070", 7, 10)
    s04_b = _mk_s04_unary("F6-CTRL-RIGHT-060", 6, 10)
    ma, mb = _read(s04_a), _read(s04_b)

    pop_ref = _ref("TARGET_POPULATION", "US_ADULTS_2016_COMMON_STRATUM")
    design_ref = _ref("SURVEY_DESIGN_METHOD", "STRATIFIED_AREA_PROBABILITY_EXACT")
    sel_ref = _ref("SELECTION_COVERAGE_METHOD", "POST_SELECTION_CALIBRATED")
    frame_ref = _ref("COMMON_FINITE_FRAME", "TEN_UNIT_AUDIT_CENSUS")

    finite_bridge_snap = _mk_authority_snapshot(
        "F6-FINITE-BRIDGE-070-060",
        FINITE_BRIDGE_KIND,
        FINITE_BRIDGE_OP,
        {
            "source_universe_refs": [ma["universe_ref"], mb["universe_ref"]],
            "release_refs": [ma["release_ref"], mb["release_ref"]],
            "s04_knowledge_refs": [s04_a.ref.as_dict(), s04_b.ref.as_dict()],
            "risk_set_refs": [ma["risk_set_ref"], mb["risk_set_ref"]],
            "target_refs": [ma["target_refs"][0], mb["target_refs"][0]],
            "response_semantics_refs": [ma["response_semantics_ref"], mb["response_semantics_ref"]],
            "measure_basis_refs": [ma["measure_basis_ref"], mb["measure_basis_ref"]],
            "predicate_refs": [ma["predicate_ref"], mb["predicate_ref"]],
            "finite_population_n": 10,
            "frame_coverage": "BOTH_COMPLETE_FINITE_FRAME_CENSUS",
            "joint_observation": "NO_RESPONDENT_LINKAGE",
            "frame_period": "2016",
            "common_frame_ref": frame_ref.as_dict(),
        },
    )
    left_int_snap = _mk_authority_snapshot(
        "F6-LEFT-INTERVAL-070",
        "UNCERTAINTY_METHOD",
        INTERVAL_OPERATION,
        {
            "source_universe_refs": [ma["universe_ref"]],
            "source_universe_ref": ma["universe_ref"],
            "release_ref": ma["release_ref"],
            "s04_observation_ref": s04_a.ref.as_dict(),
            "risk_set_ref": ma["risk_set_ref"],
            "query_ref": ma["query_ref"],
            "fact_ref": ma["fact_ref"],
            "predicate_ref": ma["predicate_ref"],
            "replay_ref": ma["replay_ref"],
            "target_ref": ma["target_refs"][0],
            "response_semantics_ref": ma["response_semantics_ref"],
            "measure_basis_ref": ma["measure_basis_ref"],
            "event_cell": "1",
            "coverage_kind": INTERVAL_COVERAGE,
            "uses_observed_raw_as_population_prevalence": False,
            "population_period": "2016",
            "target_population_ref": pop_ref.as_dict(),
            "survey_design_method_ref": design_ref.as_dict(),
            "selection_coverage_method_ref": sel_ref.as_dict(),
            "parameter_lower": {"numerator": 13, "denominator": 20},
            "parameter_upper": {"numerator": 15, "denominator": 20},
            "error_probability_upper": {"numerator": 1, "denominator": 40},
        },
    )
    right_int_snap = _mk_authority_snapshot(
        "F6-RIGHT-INTERVAL-060",
        "UNCERTAINTY_METHOD",
        INTERVAL_OPERATION,
        {
            "source_universe_refs": [mb["universe_ref"]],
            "source_universe_ref": mb["universe_ref"],
            "release_ref": mb["release_ref"],
            "s04_observation_ref": s04_b.ref.as_dict(),
            "risk_set_ref": mb["risk_set_ref"],
            "query_ref": mb["query_ref"],
            "fact_ref": mb["fact_ref"],
            "predicate_ref": mb["predicate_ref"],
            "replay_ref": mb["replay_ref"],
            "target_ref": mb["target_refs"][0],
            "response_semantics_ref": mb["response_semantics_ref"],
            "measure_basis_ref": mb["measure_basis_ref"],
            "event_cell": "1",
            "coverage_kind": INTERVAL_COVERAGE,
            "uses_observed_raw_as_population_prevalence": False,
            "population_period": "2016",
            "target_population_ref": pop_ref.as_dict(),
            "survey_design_method_ref": design_ref.as_dict(),
            "selection_coverage_method_ref": sel_ref.as_dict(),
            "parameter_lower": {"numerator": 11, "denominator": 20},
            "parameter_upper": {"numerator": 13, "denominator": 20},
            "error_probability_upper": {"numerator": 1, "denominator": 40},
        },
    )
    pop_bridge_snap = _mk_authority_snapshot(
        "F6-POP-BRIDGE-070-060",
        "SOURCE_UNIVERSE_RELATION",
        POP_BRIDGE_OP,
        {
            "source_universe_refs": [ma["universe_ref"], mb["universe_ref"]],
            "release_refs": [ma["release_ref"], mb["release_ref"]],
            "s04_knowledge_refs": [s04_a.ref.as_dict(), s04_b.ref.as_dict()],
            "risk_set_refs": [ma["risk_set_ref"], mb["risk_set_ref"]],
            "target_refs": [ma["target_refs"][0], mb["target_refs"][0]],
            "response_semantics_refs": [ma["response_semantics_ref"], mb["response_semantics_ref"]],
            "measure_basis_refs": [ma["measure_basis_ref"], mb["measure_basis_ref"]],
            "predicate_refs": [ma["predicate_ref"], mb["predicate_ref"]],
            "interval_authority_refs": [
                left_int_snap.authority_ref.as_dict(),
                right_int_snap.authority_ref.as_dict(),
            ],
            "target_population_ref": pop_ref.as_dict(),
            "population_period": "2016",
            "population_bridge_kind": POP_BRIDGE_KIND,
            "sample_pooling_state": "NO_SOURCE_POOLING",
        },
    )
    reg = AuthorityRegistry((finite_bridge_snap, left_int_snap, right_int_snap, pop_bridge_snap))

    left_active = {"ok": True}
    left_src = F6SourceContribution(
        source_id="SRC_A_070",
        survey="SURVEY_A",
        proposition_name="PROP_A",
        release_ref=ExactRef(**ma["release_ref"]),
        source_universe_ref=ExactRef(**ma["universe_ref"]),
        target_population="US_ADULTS_18_PLUS",
        territory_iso3="USA",
        period="2016",
        unit="RESPONDENT_PROPORTION",
        frame_description="Noninstitutionalized US adults 18+",
        eligible_raw_n=10,
        event_raw_n=7,
        correspondence_grade="EXACT",
        correspondence_warrant="Exact construct and common-stratum correspondence",
        exclusions=("INSTITUTIONALIZED_BARRACKS_PRISONS",),
        ancestry_fingerprint="ANCESTRY_SURVEY_A_V1",
        sampling_interval=F6IssuedSamplingInterval(
            lower=F(13, 20), upper=F(15, 20), error_probability_upper=F(1, 40),
            design_method="STRATIFIED_JACKKNIFE", authority_warrant="F6-LEFT-INTERVAL-070",
        ),
        s04_observation=s04_a,
        s04_positive_cell="1",
        is_active=lambda: left_active["ok"],
    )
    right_src = F6SourceContribution(
        source_id="SRC_B_060",
        survey="SURVEY_B",
        proposition_name="PROP_B",
        release_ref=ExactRef(**mb["release_ref"]),
        source_universe_ref=ExactRef(**mb["universe_ref"]),
        target_population="US_ADULTS_18_PLUS",
        territory_iso3="USA",
        period="2016",
        unit="RESPONDENT_PROPORTION",
        frame_description="Noninstitutionalized US adults 18+",
        eligible_raw_n=10,
        event_raw_n=6,
        correspondence_grade="EXACT",
        correspondence_warrant="Exact construct and common-stratum correspondence",
        exclusions=("ALASKA_REMOTE_OFF_GRID",),
        ancestry_fingerprint="ANCESTRY_SURVEY_B_V1",
        sampling_interval=F6IssuedSamplingInterval(
            lower=F(11, 20), upper=F(13, 20), error_probability_upper=F(1, 40),
            design_method="BRR_DESIGN_CALIBRATED", authority_warrant="F6-RIGHT-INTERVAL-060",
        ),
        s04_observation=s04_b,
        s04_positive_cell="1",
    )

    composed = compose_f6_heterogeneous_sources(
        left_src,
        right_src,
        target_construct="SURVEILLANCE_AND_AUTHORITY_OVERLAP",
        common_target_population="US_ADULTS_18_PLUS",
        common_territory_iso3="USA",
        common_period="2016",
        common_unit="RESPONDENT_PROPORTION",
        common_target_warrant="ISSUED_COMMON_STRATUM_BRIDGE_2016",
        s04_authority_registry=reg,
        s04_common_frame_authority=finite_bridge_snap.authority_ref,
        s04_left_interval_authority=left_int_snap.authority_ref,
        s04_right_interval_authority=right_int_snap.authority_ref,
        s04_common_population_authority=pop_bridge_snap.authority_ref,
    )
    assert composed["state"] == "PERMITTED_NONPOOLED_PARTIAL_IDENTIFICATION"
    assert composed["selected_coupling"] is None
    assert composed["sample_pooling_state"] == "NO_SOURCE_POOLING"
    assert composed["exclusions_union"] == [
        "ALASKA_REMOTE_OFF_GRID",
        "INSTITUTIONALIZED_BARRACKS_PRISONS",
    ]

    id_b = composed["identification_bounds"]
    assert _rat_tuple(id_b["covered_stratum_A_AND_B"]) == (F(3, 10), F(3, 5))
    assert _rat_tuple(id_b["covered_stratum_B_GIVEN_A"]) == (F(3, 7), F(6, 7))
    assert _rat_tuple(id_b["covered_stratum_A_GIVEN_B"]) == (F(1, 2), F(1, 1))
    assert id_b["point_identified"] is False

    assert _rat_tuple(composed["s04_reader_verification"]["s04_partial_b_given_a"]) == (F(3, 7), F(6, 7))
    samp_b = composed["sampling_parameter_bounds"]
    assert _rat_tuple(samp_b["A_AND_B_parameter_interval"]) == (F(1, 5), F(13, 20))
    assert F(
        samp_b["simultaneous_coverage_lower_bound"]["numerator"],
        samp_b["simultaneous_coverage_lower_bound"]["denominator"],
    ) == F(19, 20)
    assert _rat_tuple(composed["s04_reader_verification"]["s04_uncertain_b_given_a"]) == (F(4, 13), F(1, 1))

    sharpened = compose_f6_heterogeneous_sources(
        left_src,
        right_src,
        target_construct="SURVEILLANCE_AND_AUTHORITY_OVERLAP",
        common_target_population="US_ADULTS_18_PLUS",
        common_territory_iso3="USA",
        common_period="2016",
        common_unit="RESPONDENT_PROPORTION",
        common_target_warrant="ISSUED_THREE_SOURCE_TRIANGULATION_2016",
        additional_domains={"C": (0, 1)},
        additional_constraints=(
            F6AdditionalConstraint(
                source_id="SRC_AC_JOINT",
                event_axes=("A", "C"),
                event_cells=((1, 1),),
                lower=F(13, 20),
                upper=F(13, 20),
                warrant="Observed (A=1, C=1) joint share in Source AC",
            ),
            F6AdditionalConstraint(
                source_id="SRC_BC_JOINT",
                event_axes=("B", "C"),
                event_cells=((1, 1),),
                lower=F(3, 10),
                upper=F(3, 10),
                warrant="Observed (B=1, C=1) joint share in Source BC",
            ),
        ),
    )
    sh_b = sharpened["identification_bounds"]
    assert _rat_tuple(sh_b["covered_stratum_A_AND_B"]) == (F(3, 10), F(7, 20))
    assert _rat_tuple(sh_b["covered_stratum_B_GIVEN_A"]) == (F(3, 7), F(1, 2))

    with pytest.raises(F6ContradictoryConstraintsError, match="F6_NO_COMMON_PROBABILITY_LAW"):
        compose_f6_heterogeneous_sources(
            left_src,
            right_src,
            target_construct="SURVEILLANCE_AND_AUTHORITY_OVERLAP",
            common_target_population="US_ADULTS_18_PLUS",
            common_territory_iso3="USA",
            common_period="2016",
            common_unit="RESPONDENT_PROPORTION",
            common_target_warrant="CONTRADICTORY_TEST",
            additional_constraints=(
                F6AdditionalConstraint(
                    source_id="SRC_IMPOSSIBLE",
                    event_axes=("A", "B"),
                    event_cells=((1, 1),),
                    lower=F(3, 4),
                    upper=F(1, 1),
                    warrant="Contradictory joint lower bound > P(B)",
                ),
            ),
        )

    incompat = compose_f6_heterogeneous_sources(
        left_src,
        right_src,
        target_construct="CROSS_FRAME_CONTRAST",
        common_target_population="US_REGISTERED_VOTERS_ONLY",
        common_territory_iso3="USA",
        common_period="2016",
        common_unit="RESPONDENT_PROPORTION",
        common_target_warrant="ATTEMPTED_MISMATCHED_FRAME",
    )
    assert incompat["state"] == "REFUSED_COMMON_TARGET_BOUNDS__SIDE_BY_SIDE_ONLY"
    assert incompat["synthesis_mode"] == "SIDE_BY_SIDE_SOURCE_SPECIFIC_CONTRAST"
    assert incompat["identification_bounds"] is None
    assert incompat["left_source"]["raw_marginal"] == {"numerator": 7, "denominator": 10}
    assert incompat["right_source"]["raw_marginal"] == {"numerator": 3, "denominator": 5}

    unmapped_t = compose_f6_heterogeneous_sources(
        F6SourceContribution(**{**left_src.__dict__, "temporal_mapped": False}),
        right_src,
        target_construct="UNMAPPED_CLOCK",
        common_target_population="US_ADULTS_18_PLUS",
        common_territory_iso3="USA",
        common_period="2016",
        common_unit="RESPONDENT_PROPORTION",
        common_target_warrant="W",
    )
    assert unmapped_t["state"] == "HELD_UNMAPPED_COORDINATES"
    assert unmapped_t["hold_reasons"] == ["TEMPORAL_UNMAPPED"]

    directional = compose_f6_heterogeneous_sources(
        F6SourceContribution(**{**left_src.__dict__, "correspondence_grade": "NARROWER"}),
        F6SourceContribution(**{**right_src.__dict__, "correspondence_grade": "BROADER"}),
        target_construct="DIRECTIONAL_CONTAINMENT",
        common_target_population="US_ADULTS_18_PLUS",
        common_territory_iso3="USA",
        common_period="2016",
        common_unit="RESPONDENT_PROPORTION",
        common_target_warrant="DIRECTIONAL_WARRANT",
    )
    assert directional["synthesis_mode"] == "NONPOOLED_DIRECTIONAL_CONTAINMENT_BOUNDS"
    assert _rat_tuple(directional["identification_bounds"]["covered_stratum_A_AND_B"]) == (F(0, 1), F(3, 5))

    for bad_kw, match_code in (
        ({"attempt_sample_pooling": True}, "SAMPLE_POOLING_FORBIDDEN"),
        ({"attempt_fictitious_respondent_pair": True}, "AC14_FORBIDDEN_CROSS_SOURCE_INFERENCE:FICTITIOUS_RESPONDENT_PAIR"),
        ({"attempt_individual_average_assignment": True}, "AC14_FORBIDDEN_CROSS_SOURCE_INFERENCE:INDIVIDUAL_ASSIGNMENT_FROM_NATIONAL_AVERAGE"),
    ):
        with pytest.raises(F6CompositionError, match=match_code):
            compose_f6_heterogeneous_sources(
                left_src, right_src,
                target_construct="T", common_target_population="US_ADULTS_18_PLUS",
                common_territory_iso3="USA", common_period="2016",
                common_unit="RESPONDENT_PROPORTION", common_target_warrant="W",
                **bad_kw,
            )

    with pytest.raises(F6CompositionError, match="DUPLICATE_SOURCE_ANCESTRY_NOT_INDEPENDENT"):
        compose_f6_heterogeneous_sources(
            left_src,
            F6SourceContribution(**{**right_src.__dict__, "ancestry_fingerprint": "ANCESTRY_SURVEY_A_V1"}),
            target_construct="T", common_target_population="US_ADULTS_18_PLUS",
            common_territory_iso3="USA", common_period="2016",
            common_unit="RESPONDENT_PROPORTION", common_target_warrant="W",
        )

    n9_cat = F6VersionedN9FieldCatalog()
    pub = n9_cat.publish_composed_field(
        field_id="N9_USA_2016_SURV_AUTH_F6",
        left=left_src,
        right=right_src,
        composed_bundle=composed,
        clock_as_of="2016-12-31T00:00:00Z",
    )
    assert pub["version"] == 1
    active_read = n9_cat.read_for_n9_consumer("N9_USA_2016_SURV_AUTH_F6", joint_decision_threshold=F(1, 4))
    assert active_read["state"] == "ACTIVE_VERSIONED_F6_COMPOSED_FIELD"
    assert active_read["consumer_decision"] == "ROBUST_YES_ABOVE_THRESHOLD"

    n9_cat.withdraw_source("SRC_A_070", reason="SOURCE_RELEASE_SUPERSEDED_BY_ERRATA")
    after_withdraw = n9_cat.read_for_n9_consumer("N9_USA_2016_SURV_AUTH_F6", joint_decision_threshold=F(1, 4))
    assert after_withdraw["state"] == "INVALIDATED_COMPOSED_JOINT__SURVIVING_SOURCE_PRESERVED"
    assert after_withdraw["invalidated_by_withdrawn_sources"] == ["SRC_A_070"]
    assert list(after_withdraw["surviving_sources"].keys()) == ["SRC_B_060"]
    assert after_withdraw["fabricated_replacement"] is None
    assert after_withdraw["composed_joint_bounds"] is None
    assert after_withdraw["consumer_decision"] == "LOSS_OF_CROSS_SOURCE_SUPPORT__CANNOT_EVALUATE_JOINT_THRESHOLD"


def test_order4_real_cross_survey_f6_gss2016_and_arabbar9_and_uncovered_mass(gss_multiwave_proof_fixture):
    fx = gss_multiwave_proof_fixture
    cold22 = fx["gss2016_proof"]["native_workload_ctx"]["cold_product"]
    q22 = fx["gss2016_proof"]["native_workload_ctx"]["compiled"]["queries_by_recipe"]
    conarmy_2016 = extract_n8e_slice_from_gss_estate(
        fx["src22_ctx"],
        cold_product=cold22,
        unary_query_ref=q22["U1_CONARMY"].ref,
        field_name="conarmy",
        construct="CONFIDENCE_IN_MILITARY",
        question_wording="Confidence in military",
        response_scale=(("1", "a great deal"), ("2", "only some"), ("3", "hardly any")),
        exposure_routing="GSS_SPLIT_BALLOT_TWO_THIRDS",
        sample_design_and_mode="NORC_CAPI_2016",
        design_uncertainty_halfwidth=F(13, 1000),
    )
    assert conarmy_2016.substantive_rows == 1937
    assert conarmy_2016.substantive_counts_by_code["1"] == 1027

    gss_contrib = F6SourceContribution(
        source_id="SRC22_GSS2016",
        survey="GSS2016",
        proposition_name="GREAT_DEAL_CONFIDENCE_IN_MILITARY",
        release_ref=conarmy_2016.release_ref,
        source_universe_ref=conarmy_2016.source_universe_ref,
        target_population="US_ADULTS_18_PLUS",
        territory_iso3="USA",
        period="2016",
        unit="RESPONDENT_PROPORTION",
        frame_description="NORC GSS 2016 noninstitutionalized US adults",
        eligible_raw_n=conarmy_2016.substantive_rows,
        event_raw_n=conarmy_2016.substantive_counts_by_code["1"],
        correspondence_grade="EXACT",
        correspondence_warrant="NORC GSS 2016 verified C11->S04 substantive marginal",
        exclusions=("INSTITUTIONALIZED_POPULATION",),
    )

    ab9_dir = WORKSPACE / "artifacts/file_generation/ttl=63d/intermediate/order4_persisted/ab9_carriers_ro"
    if not (ab9_dir / "receipts/country_receipts.json").is_file():
        with zipfile.ZipFile(DL_ROOT / "SRC36_AB9_PHYSICAL_NATIVE_R2.zip") as z:
            z.extractall(ab9_dir)
        for sq in (ab9_dir / "physical").glob("*.sqlite"):
            sq.chmod(0o444)
    codec = R5TypedValueCodec()
    rec_doc = json.loads((ab9_dir / "receipts/country_receipts.json").read_text())
    lbn_entry = next(
        it for it in rec_doc["receipts"]
        if int(codec.decode(json.loads(it["receipt"]["country_key"]))) == 10
    )
    lbn_rec = CountryReceipt(**lbn_entry["receipt"])
    lbn_sq = ab9_dir / "physical" / Path(lbn_entry["path"]).name
    q738_counts: Counter = Counter()
    with CountryReader(lbn_sq, lbn_rec, require_current=lambda: True) as r:
        r.verify_full()
        q738_ord = {v: k for k, v in r.variables.items()}["Q738"]
        for bm in r.iter_columns("Q738"):
            for cell in bm["Q738"].cells(q738_ord, "Q738"):
                if cell.raw_value in (1.0, 2.0, 3.0, 90.0):
                    q738_counts[int(cell.raw_value)] += 1
    assert sum(q738_counts.values()) == 1038 and q738_counts[1] == 603

    ab9_lbn_contrib = F6SourceContribution(
        source_id="SRC36_AB9_LBN",
        survey="ArabBar9",
        proposition_name="Q738_TWO_STATE_1967_BORDERS",
        release_ref=_ref("RELEASE", "SRC36_AB9_LBN_R2"),
        source_universe_ref=_ref("UNIVERSE", "SRC36_AB9_LBN_ADULTS"),
        target_population="LBN_ADULTS_18_PLUS",
        territory_iso3="LBN",
        period="2025",
        unit="RESPONDENT_PROPORTION",
        frame_description="Arab Barometer Wave 9 Lebanon national face-to-face sample",
        eligible_raw_n=1038,
        event_raw_n=603,
        correspondence_grade="RELATED",
        correspondence_warrant="Cross-national comparative contrast only (not common population)",
    )

    cross_nat = compose_f6_heterogeneous_sources(
        gss_contrib,
        ab9_lbn_contrib,
        target_construct="CROSS_NATIONAL_FOREIGN_POLICY_AND_MILITARY_CONTRAST",
        common_target_population="US_ADULTS_18_PLUS",
        common_territory_iso3="USA",
        common_period="2016",
        common_unit="RESPONDENT_PROPORTION",
        common_target_warrant="CROSS_NATIONAL_ATTEMPT",
    )
    assert cross_nat["state"] == "REFUSED_COMMON_TARGET_BOUNDS__SIDE_BY_SIDE_ONLY"
    assert cross_nat["identification_bounds"] is None
    assert cross_nat["left_source"]["raw_marginal"] == {"numerator": 79, "denominator": 149}
    assert cross_nat["right_source"]["raw_marginal"] == {"numerator": 201, "denominator": 346}

    usa_second_2016 = F6SourceContribution(
        source_id="INDEPENDENT_USA_CIVLIB_2016",
        survey="USA_CIVLIB_2016",
        proposition_name="SUPPORT_WARRANT_REQUIREMENT",
        release_ref=_ref("RELEASE", "USA_CIVLIB_2016_R1"),
        source_universe_ref=_ref("UNIVERSE", "USA_CIVLIB_2016_ADULTS"),
        target_population="US_ADULTS_18_PLUS",
        territory_iso3="USA",
        period="2016",
        unit="RESPONDENT_PROPORTION",
        frame_description="Independent 2016 US noninstitutionalized adult survey",
        eligible_raw_n=2000,
        event_raw_n=1200,
        correspondence_grade="EXACT",
        correspondence_warrant="Warranted 2016 US noninstitutionalized adult common stratum (90% target coverage)",
        exclusions=("NON_TELEPHONE_OR_INSTITUTIONALIZED_10PCT",),
    )
    usa_composed = compose_f6_heterogeneous_sources(
        gss_contrib,
        usa_second_2016,
        target_construct="MILITARY_CONFIDENCE_AND_WARRANT_SUPPORT_2016",
        common_target_population="US_ADULTS_18_PLUS",
        common_territory_iso3="USA",
        common_period="2016",
        common_unit="RESPONDENT_PROPORTION",
        common_target_warrant="ISSUED_2016_USA_90PCT_COVERED_STRATUM",
        covered_subprobability=F(9, 10),
    )
    assert usa_composed["state"] == "PERMITTED_NONPOOLED_PARTIAL_IDENTIFICATION"
    exp_lo = F(1027, 1937) + F(3, 5) - F(1, 1)
    exp_hi = F(1027, 1937)
    assert _rat_tuple(usa_composed["identification_bounds"]["covered_stratum_A_AND_B"]) == (exp_lo, exp_hi)
    assert _rat_tuple(
        usa_composed["identification_bounds"]["whole_target_A_AND_B_including_uncovered_mass"]
    ) == (F(9, 10) * exp_lo, F(9, 10) * exp_hi + F(1, 10))


def test_order4_f7_n8e_real_gss_2010_2016_2024_and_no_test_helper_authority(gss_multiwave_proof_fixture):
    fx = gss_multiwave_proof_fixture

    dummy_auth_ref = AuthorityRef("TMC-AUTH", "1.0.0", "a" * 64)
    tmc_point = test_only_tmc.TimeExtent.point(
        time_ref=_ref("TIME", "2016"),
        authority_ref=dummy_auth_ref,
        grain_ref=_ref("GRAIN", "YEAR"),
        value=2016,
    )
    with pytest.raises(F7TestHelperAuthorityForbiddenError, match="TEST_HELPER_CANNOT_SUPPLY_PRODUCTION_AUTHORITY"):
        verify_no_test_helper_authority(tmc_point)
    with pytest.raises(F7TestHelperAuthorityForbiddenError, match="FORBIDDEN_TEST_ISSUER"):
        N8ESourceComparabilityDecision(
            decision_id="BAD_DEC",
            issuer="temporal_method_candidate.fake_issuer",
            left_source_id="SRC21",
            right_source_id="SRC22",
            left_field_name="conarmy",
            right_field_name="conarmy",
            approved=True,
            warrant="Illegal test helper authority attempt",
        )

    con_scale = (("1", "a great deal"), ("2", "only some"), ("3", "hardly any"))
    cold21 = fx["src21_run"]["cold_product"]
    q21 = fx["src21_run"]["compiled"]["queries_by_recipe"]
    cold22 = fx["gss2016_proof"]["native_workload_ctx"]["cold_product"]
    q22 = fx["gss2016_proof"]["native_workload_ctx"]["compiled"]["queries_by_recipe"]
    cold23 = fx["src23_run"]["cold_product"]
    q23 = fx["src23_run"]["compiled"]["queries_by_recipe"]

    conarmy_2010 = extract_n8e_slice_from_gss_estate(
        fx["src21_ctx"],
        cold_product=cold21,
        unary_query_ref=q21["U1_CONARMY"].ref,
        field_name="conarmy",
        construct="CONFIDENCE_IN_MILITARY",
        question_wording="As far as the people running the Military are concerned, would you say you have a great deal of confidence, only some confidence, or hardly any confidence at all in them?",
        response_scale=con_scale,
        exposure_routing="GSS_SPLIT_BALLOT_TWO_THIRDS",
        sample_design_and_mode="NORC_MULTI_STAGE_AREA_PROBABILITY_IN_PERSON_CAPI",
        design_uncertainty_halfwidth=F(15, 1000),
    )
    conarmy_2016 = extract_n8e_slice_from_gss_estate(
        fx["src22_ctx"],
        cold_product=cold22,
        unary_query_ref=q22["U1_CONARMY"].ref,
        field_name="conarmy",
        construct="CONFIDENCE_IN_MILITARY",
        question_wording="As far as the people running the Military are concerned, would you say you have a great deal of confidence, only some confidence, or hardly any confidence at all in them?",
        response_scale=con_scale,
        exposure_routing="GSS_SPLIT_BALLOT_TWO_THIRDS",
        sample_design_and_mode="NORC_MULTI_STAGE_AREA_PROBABILITY_IN_PERSON_CAPI",
        design_uncertainty_halfwidth=F(13, 1000),
    )
    assert conarmy_2010.denominator_ledger() == {
        "total_wave_rows": 2044,
        "inapplicable_iap_rows": 667,
        "eligible_asked_rows": 1377,
        "dk_rows": 19,
        "refused_or_no_answer_rows": 2,
        "skipped_on_web_or_special_rows": 0,
        "substantive_rows": 1356,
    }
    assert conarmy_2016.denominator_ledger() == {
        "total_wave_rows": 2867,
        "inapplicable_iap_rows": 911,
        "eligible_asked_rows": 1956,
        "dk_rows": 16,
        "refused_or_no_answer_rows": 3,
        "skipped_on_web_or_special_rows": 0,
        "substantive_rows": 1937,
    }

    dec_army_10_16 = N8ESourceComparabilityDecision(
        decision_id="NORC_GSS_CONARMY_2010_2016_CAPI",
        issuer="PYAT_SOURCE_COMPARABILITY_BOARD",
        left_source_id="SRC21",
        right_source_id="SRC22",
        left_field_name="conarmy",
        right_field_name="conarmy",
        approved=True,
        stability_no_change_band=F(3, 100),
        warrant="Identical NORC CAPI wording, 3-point scale, split-ballot routing, and US adult frame.",
    )
    res_army_10_16 = adjudicate_n8e_measured_change(
        conarmy_2010, conarmy_2016, decision=dec_army_10_16, focus_code="1",
    )
    assert res_army_10_16["outcome"] == "SUPPORTED_NO_CHANGE"
    assert res_army_10_16["earlier_wave"]["focus_share"] == {"numerator": 60, "denominator": 113}
    assert res_army_10_16["later_wave"]["focus_share"] == {"numerator": 79, "denominator": 149}
    assert res_army_10_16["individual_level_change_inferred"] is False

    with pytest.raises(F7HistoricalChangeError, match="REPEATED_CROSS_SECTION_CANNOT_IDENTIFY_SAME_PERSON_INDIVIDUAL_CHANGE"):
        adjudicate_n8e_measured_change(
            conarmy_2010, conarmy_2016,
            decision=dec_army_10_16, focus_code="1", claim_individual_trajectory=True,
        )

    conpress_2010 = extract_n8e_slice_from_gss_estate(
        fx["src21_ctx"],
        cold_product=cold21,
        unary_query_ref=q21["U1_CONPRESS"].ref,
        field_name="conpress",
        construct="CONFIDENCE_IN_PRESS",
        question_wording="As far as the people running the Press are concerned...",
        response_scale=con_scale,
        exposure_routing="GSS_SPLIT_BALLOT_TWO_THIRDS",
        sample_design_and_mode="NORC_MULTI_STAGE_AREA_PROBABILITY_IN_PERSON_CAPI",
        design_uncertainty_halfwidth=F(15, 1000),
    )
    conpress_2016 = extract_n8e_slice_from_gss_estate(
        fx["src22_ctx"],
        cold_product=cold22,
        unary_query_ref=q22["U1_CONPRESS"].ref,
        field_name="conpress",
        construct="CONFIDENCE_IN_PRESS",
        question_wording="As far as the people running the Press are concerned...",
        response_scale=con_scale,
        exposure_routing="GSS_SPLIT_BALLOT_TWO_THIRDS",
        sample_design_and_mode="NORC_MULTI_STAGE_AREA_PROBABILITY_IN_PERSON_CAPI",
        design_uncertainty_halfwidth=F(13, 1000),
    )
    dec_press_10_16 = N8ESourceComparabilityDecision(
        decision_id="NORC_GSS_CONPRESS_2010_2016_CAPI",
        issuer="PYAT_SOURCE_COMPARABILITY_BOARD",
        left_source_id="SRC21",
        right_source_id="SRC22",
        left_field_name="conpress",
        right_field_name="conpress",
        approved=True,
        warrant="Identical NORC CAPI wording, 3-point scale, split-ballot routing, and US adult frame.",
    )
    res_press_10_16 = adjudicate_n8e_measured_change(
        conpress_2010, conpress_2016, decision=dec_press_10_16, focus_code="3",
    )
    assert res_press_10_16["outcome"] == "MEASURED_CHANGE"
    delta_press = F(
        res_press_10_16["delta_substantive_share"]["numerator"],
        res_press_10_16["delta_substantive_share"]["denominator"],
    )
    assert delta_press == F(963, 1937) - F(594, 1355)
    assert delta_press > F(5, 100)

    conarmy_2024 = extract_n8e_slice_from_gss_estate(
        fx["src23_ctx"],
        cold_product=cold23,
        unary_query_ref=q23["U1_CONARMY"].ref,
        field_name="conarmy",
        construct="CONFIDENCE_IN_MILITARY",
        question_wording="As far as the people running the Military are concerned, would you say you have a great deal of confidence, only some confidence, or hardly any confidence at all in them?",
        response_scale=con_scale,
        exposure_routing="GSS_SPLIT_BALLOT_TWO_THIRDS",
        sample_design_and_mode="NORC_2024_MIXED_WEB_61PCT_AND_CAPI_MULTIMODE",
        design_uncertainty_halfwidth=F(12, 1000),
    )
    assert conarmy_2024.denominator_ledger() == {
        "total_wave_rows": 3986,
        "inapplicable_iap_rows": 1341,
        "eligible_asked_rows": 2645,
        "dk_rows": 25,
        "refused_or_no_answer_rows": 1,
        "skipped_on_web_or_special_rows": 15,
        "substantive_rows": 2604,
    }
    dec_army_16_24_unbridged = N8ESourceComparabilityDecision(
        decision_id="NORC_GSS_CONARMY_2016_2024_UNBRIDGED",
        issuer="PYAT_SOURCE_COMPARABILITY_BOARD",
        left_source_id="SRC22",
        right_source_id="SRC23",
        left_field_name="conarmy",
        right_field_name="conarmy",
        approved=True,
        mode_bridge_authorized=False,
        warrant="Testing unbridged CAPI-to-Web transition guard.",
    )
    res_army_16_24 = adjudicate_n8e_measured_change(
        conarmy_2016, conarmy_2024, decision=dec_army_16_24_unbridged, focus_code="1",
    )
    assert res_army_16_24["outcome"] == "NONCOMPARABLE"
    assert any("UNBRIDGED_SAMPLE_DESIGN_OR_MODE_SHIFT" in r for r in res_army_16_24["noncomparability_reasons"])

    trust_2016 = extract_n8e_slice_from_gss_estate(
        fx["src22_ctx"],
        cold_product=cold22,
        unary_query_ref=q22["U1_TRUST"].ref,
        field_name="trust",
        construct="INTERPERSONAL_SOCIAL_TRUST",
        question_wording="Generally speaking, would you say that most people can be trusted or that you can't be too careful in dealing with people? (depends volunteered only)",
        response_scale=(("1", "can trust"), ("2", "can't be too careful"), ("3", "depends_volunteered")),
        exposure_routing="GSS_SPLIT_BALLOT",
        sample_design_and_mode="NORC_MULTI_STAGE_AREA_PROBABILITY_IN_PERSON_CAPI",
        design_uncertainty_halfwidth=F(14, 1000),
    )
    trustv_2024 = extract_n8e_slice_from_gss_estate(
        fx["src23_ctx"],
        cold_product=cold23,
        unary_query_ref=q23["U1_TRUSTV"].ref,
        field_name="trustv",
        construct="INTERPERSONAL_SOCIAL_TRUST",
        question_wording="Generally speaking, would you say that most people can be trusted, that you can't be too careful, or that it depends? (explicit depends offered)",
        response_scale=(("1", "can trust"), ("2", "can't be too careful"), ("3", "depends_explicit_menu")),
        exposure_routing="GSS_2024_WEB_EXPERIMENT_ARM_V",
        sample_design_and_mode="NORC_2024_MIXED_WEB_61PCT_AND_CAPI_MULTIMODE",
        design_uncertainty_halfwidth=F(18, 1000),
    )
    assert trustv_2024.substantive_counts_by_code == {"1": 130, "2": 384, "3": 280}
    dec_trust_mismatch = N8ESourceComparabilityDecision(
        decision_id="NORC_GSS_TRUST_2016_VS_TRUSTV_2024",
        issuer="PYAT_SOURCE_COMPARABILITY_BOARD",
        left_source_id="SRC22",
        right_source_id="SRC23",
        left_field_name="trust",
        right_field_name="trustv",
        approved=False,
        warrant="Explicitly offered 'depends' in trustv (35.26%) is noncomparable with volunteered 'depends' in 2016 trust.",
    )
    res_trust_nc = adjudicate_n8e_measured_change(
        trust_2016, trustv_2024, decision=dec_trust_mismatch, focus_code="1",
    )
    assert res_trust_nc["outcome"] == "NONCOMPARABLE"
    assert "QUESTION_WORDING_OR_VARIANT_STIMULUS_CHANGED" in res_trust_nc["noncomparability_reasons"]
    assert "RESPONSE_SCALE_OR_VOLUNTEERED_CODING_CHANGED" in res_trust_nc["noncomparability_reasons"]


def test_order4_f7_n8s_structural_timeline_as_of_serving_and_revision_invariance(gss_multiwave_proof_fixture):
    fx = gss_multiwave_proof_fixture
    c11_pin = fx["src22_ctx"]["prepared"].pin_sha256

    gsdb_2015 = load_guarded_structural_panel_rows(EXT_ROOT, 24, year=2015)
    assert gsdb_2015["matched_row_count"] > 10

    with pytest.raises(F7HistoricalChangeError, match="N8S_CANNOT_DEDUCE_STRUCTURAL_MECHANISM_FROM_SURVEY_TREND_ALONE"):
        reconstruct_n8s_structural_change((), deduce_from_survey_trend_only=True)

    ev_freedom_act = N8SDatedInstitutionalEvent(
        event_id="USA_FREEDOM_ACT_2015_SEC215_END",
        relation_domain="control",
        territory_iso3="USA",
        controller="US_CONGRESS_AND_FISC",
        affected_bearers="US_DOMESTIC_TELECOM_SUBSCRIBERS",
        event_order=20,
        effective_time="2015-06-02",
        known_at_time="2015-06-02",
        expiry_time="2020-03-15",
        persistence_state="EXPIRED",
        institutional_morphology="CONTINUING_CONTROLLER",
        exogenous_background=f"Post-2013 disclosures; paired archival GSDB 2015 active sanctions rows={gsdb_2015['matched_row_count']}",
        practical_alternatives_before=("BULK_SEC215_TELEPHONY_COLLECTION", "SEC702_FOREIGN_TARGETING"),
        practical_alternatives_after=("SPECIFIC_SELECTION_TERM_QUERY_ONLY", "SEC702_FOREIGN_TARGETING"),
        evidence_records=("PUB_L_114_23_129_STAT_268", "R3_PANEL24_GSDB_R5_2015"),
        measurement_only_rival_account="Observed 2010->2016 attitude shifts could reflect ballot/media salience without direct respondent statutory exposure.",
        warrant="Enacted statutory text Pub. L. 114-23 (June 2, 2015).",
    )
    ev_sec702_reauth = N8SDatedInstitutionalEvent(
        event_id="FISA_AMENDMENTS_REAUTH_2018_OPEN_HORIZON",
        relation_domain="control",
        territory_iso3="USA",
        controller="ODNI_NSA_FISC_SECTION702",
        affected_bearers="FOREIGN_TARGETS_AND_INCIDENTAL_US_COMMUNICANTS",
        event_order=30,
        effective_time="2018-01-19",
        known_at_time="2018-01-19",
        expiry_time=None,
        persistence_state="PERSISTENT",
        institutional_morphology="NEW_INSTITUTIONAL_POWER",
        exogenous_background="Statutory codification of querying procedures under 50 U.S.C. 1881a.",
        practical_alternatives_before=("SPECIFIC_SELECTION_TERM_QUERY_ONLY", "SEC702_FOREIGN_TARGETING"),
        practical_alternatives_after=("CODIFIED_SEC702_BACKDOOR_QUERY_WITH_FISC_RECORDKEEPING", "SEC702_FOREIGN_TARGETING"),
        evidence_records=("PUB_L_115_118_132_STAT_3",),
        measurement_only_rival_account="Public survey distributions on foreign surveillance remain stable or driven by partisan cueing rather than statutory text.",
        warrant="Enacted statutory text Pub. L. 115-118 (Jan 19, 2018).",
    )

    cat = N9AsOfTemporalCatalog(
        c11_observed_evidence_pin=c11_pin,
        baseline_alternatives=("BULK_SEC215_TELEPHONY_COLLECTION", "SEC702_FOREIGN_TARGETING"),
    )
    ed1 = cat.admit_event(ev_freedom_act)
    ed2 = cat.admit_event(ev_sec702_reauth)
    assert ed1["edition_number"] == 1 and ed2["edition_number"] == 2

    before_2015 = cat.query_as_of(world_time="2015-06-01", known_at_cut="2016-12-31")
    at_2015 = cat.query_as_of(world_time="2015-06-02", known_at_cut="2016-12-31")
    after_2015 = cat.query_as_of(world_time="2016-06-01", known_at_cut="2016-12-31")

    assert before_2015["active_event_ids"] == []
    assert cat.audit_withheld_after_cut("2016-12-31") == ("FISA_AMENDMENTS_REAUTH_2018_OPEN_HORIZON",)
    assert "BULK_SEC215_TELEPHONY_COLLECTION" in before_2015["available_practical_alternatives"]

    assert at_2015["active_event_ids"] == ["USA_FREEDOM_ACT_2015_SEC215_END"]
    assert "SPECIFIC_SELECTION_TERM_QUERY_ONLY" in at_2015["available_practical_alternatives"]
    assert after_2015["active_event_ids"] == ["USA_FREEDOM_ACT_2015_SEC215_END"]
    assert len(after_2015["retained_measurement_only_rivals"]) == 1

    view_2014_at_2016_cut = cat.query_as_of(world_time="2014-01-01", known_at_cut="2016-12-31")

    ev_declassified_2013 = N8SDatedInstitutionalEvent(
        event_id="FISC_2013_MINIMIZATION_MODIFICATION_DECLASSIFIED_2019",
        relation_domain="control",
        territory_iso3="USA",
        controller="FISC_MINIMIZATION_DOCKET",
        affected_bearers="US_PERSON_QUERY_SUBJECTS",
        event_order=10,
        effective_time="2013-10-01",
        known_at_time="2019-05-01",
        expiry_time="2015-06-02",
        persistence_state="SUPERSEDED",
        institutional_morphology="CONTINUING_CONTROLLER",
        exogenous_background="Declassified 2013 FISC minimization order released in May 2019.",
        practical_alternatives_before=("BULK_SEC215_TELEPHONY_COLLECTION", "SEC702_FOREIGN_TARGETING"),
        practical_alternatives_after=("MINIMIZATION_RESTRICTED_CONTACT_CHAIN_2_HOP", "SEC702_FOREIGN_TARGETING"),
        evidence_records=("ODNI_DECLASSIFIED_FISC_DOCKET_2019_05",),
        measurement_only_rival_account="Classified docket modification was unknown to survey respondents in 2014-2016.",
        warrant="Declassified FISC primary order.",
    )
    ed3 = cat.admit_event(
        ev_declassified_2013,
        revision_reason="LATE_DECLASSIFICATION_OF_2013_INSTITUTIONAL_ORDER",
    )
    assert ed3["edition_number"] == 3
    assert ed3["previous_edition_hash"] == ed2["edition_hash"]

    view_2014_at_2016_cut_after = cat.query_as_of(world_time="2014-01-01", known_at_cut="2016-12-31")
    assert view_2014_at_2016_cut_after == view_2014_at_2016_cut
    assert "FISC_2013_MINIMIZATION_MODIFICATION_DECLASSIFIED_2019" in cat.audit_withheld_after_cut("2016-12-31")

    view_2014_at_2019_cut = cat.query_as_of(world_time="2014-01-01", known_at_cut="2019-06-01")
    assert view_2014_at_2019_cut["active_event_ids"] == ["FISC_2013_MINIMIZATION_MODIFICATION_DECLASSIFIED_2019"]
    assert "MINIMIZATION_RESTRICTED_CONTACT_CHAIN_2_HOP" in view_2014_at_2019_cut["available_practical_alternatives"]
    assert len(cat.revision_history) == 3

    ed4 = cat.revise_modeled_mechanism_only(
        "ALLOSTATIC_INSTITUTIONAL_TRUST_BUFFER_V2",
        reason="Updated theoretical mechanism hypothesis without altering archival or survey facts",
    )
    assert ed4["c11_observed_evidence_pin"] == c11_pin
    assert cat.c11_observed_evidence_pin == c11_pin


def test_order4_gss2016_givinffor_givinfusa_conarmy_proof_and_matched_positive(
    gss_multiwave_proof_fixture, tmp_path
):
    fx = gss_multiwave_proof_fixture
    proof = fx["gss2016_proof"]

    with pytest.raises(GSSMultiWaveProofError, match="BLIND_EVALUATION_TARGET_ACCESS_FORBIDDEN"):
        run_gss2016_surveillance_authority_proof(
            fx["src22_ctx"],
            requested_target_tags=("AC-14", "H-CE2"),
        )
    assert proof["blind_targets_separated"] is True

    specs22 = fx["src22_ctx"]["axis_specs_by_name"]
    for fn in ("givinffor", "givinfusa"):
        p28_forces = {
            m.force for m in specs22[fn].harmonizer_memberships
            if m.node_id in PACK28_HEGEMONY_NODES
        }
        assert p28_forces == {"possible_bridge"}
        assert any(m.node_id == "pol_rights_norm" and m.force == "direct" for m in specs22[fn].harmonizer_memberships)

    audit = proof["routing_and_coadministration_audit"]
    assert audit["total_wave_rows"] == 2867
    assert audit["givinffor_x_givinfusa_inapplicable_iap_rows"] == 1477
    assert audit["givinffor_x_givinfusa_eligible_asked_rows"] == 1390
    assert audit["givinffor_x_givinfusa_nonresponse_dk_na_rows"] == 48
    assert audit["givinffor_x_givinfusa_substantive_rows"] == 1342
    assert audit["givinffor_x_givinfusa_x_conarmy_coadministered_ballot_b_eligible_rows"] == 479
    assert audit["givinffor_x_givinfusa_x_conarmy_substantive_rows"] == 461

    assert len(proof["original_16_cell_4x4_counts"]) == 16
    assert sum(proof["original_16_cell_4x4_counts"].values()) == 1342
    assert proof["four_quadrant_surveillance_counts"] == {
        "BOTH_SURVEILLANCE": 442,
        "FOREIGN_ONLY_EXCEPTION": 151,
        "DOMESTIC_ONLY": 224,
        "NEITHER_ANTI_SURVEILLANCE": 525,
    }

    assert proof["bidirectional_by_degree"]["substantive_n"] == 1340
    assert proof["bidirectional_by_class"]["substantive_n"] == 1330
    conarmy_by_q = proof["state_authority_discriminator_conarmy"]["position_given_repertoire"]
    assert conarmy_by_q["FOREIGN_ONLY_EXCEPTION"]["1"] == {"numerator": 29, "denominator": 54}
    assert conarmy_by_q["NEITHER_ANTI_SURVEILLANCE"]["1"] == {"numerator": 77, "denominator": 191}
    assert conarmy_by_q["NEITHER_ANTI_SURVEILLANCE"]["3"] == {"numerator": 28, "denominator": 191}
    assert proof["recruited_study_panel_axes"] == ("degree", "givinffor", "givinfusa")

    assert proof["correspondence_state"] == "SEPARATE_RESULTS_EXPOSED__INSTITUTIONAL_CORRESPONDENCE_WARRANT_MISSING"
    assert proof["linked_conclusion"] is None
    assert proof["missing_warrant"] is not None

    init_state = MatchedPositiveState(
        arena_id="USA_SURVEILLANCE_GOVERNANCE_2016",
        period="2016",
        actor_who_acted="US_CONGRESS_PUB_L_114_23",
        empirical_support_share=F(593, 1342),
        empirical_source_pin=fx["src22_ctx"]["prepared"].pin_sha256,
        statutory_warrant_required_domestic=True,
        statutory_foreign_warrantless_permitted=True,
        statutory_substitute_redress_available=False,
        correspondence_active=True,
        correspondence_warrant="ISSUED_DOMESTIC_VS_FOREIGN_SURVEILLANCE_REGIME_LINK_V1",
        unknown_elements=("CLASSIFIED_FISC_UPSTREAM_QUERY_VOLUME_2016",),
    )
    ledger = MatchedPositiveConsumerLedger(init_state)
    ev0 = ledger.evaluate_consumer_possibilities()
    assert ev0["linked_conclusion_active"] is True
    assert ev0["empirical_support_status"] == "MAJORITY_OR_PLURALITY_PUBLIC_BACKING"
    assert "CHALLENGE_BLOCKED_STANDING_OR_SECRECY_VETO" in ev0["feasible_institutional_options"]

    snap_a = ledger.update_empirical_distribution_only(
        F(151, 1342),
        fx["src22_ctx"]["prepared"].pin_sha256,
        actor="EMPIRICAL_REESTIMATION_FOREIGN_ONLY_SLICE",
    )
    assert snap_a["evaluation"]["empirical_support_status"] == "CONTESTED_MINORITY_PUBLIC_BACKING"
    assert snap_a["evaluation"]["feasible_institutional_options"] == ev0["feasible_institutional_options"]

    snap_b = ledger.update_statutory_rights_only(
        domestic_warrant_required=True,
        substitute_redress_available=True,
        actor="STATUTORY_STANDING_REFORM_AMICUS_RIGHT",
    )
    assert snap_b["evaluation"]["empirical_support_status"] == "CONTESTED_MINORITY_PUBLIC_BACKING"
    assert "JUDICIAL_OR_OVERSIGHT_CHALLENGE_FEASIBLE" in snap_b["evaluation"]["feasible_institutional_options"]

    ledger_path = tmp_path / "matched_positive_ledger.json"
    sha_before = ledger.persist_to_disk(ledger_path)
    restarted = MatchedPositiveConsumerLedger.cold_restart_from_disk(ledger_path, expected_sha=sha_before)
    assert restarted.evaluate_consumer_possibilities() == snap_b["evaluation"]
    assert restarted.state.unknown_elements == ("CLASSIFIED_FISC_UPSTREAM_QUERY_VOLUME_2016",)

    snap_c = restarted.withdraw_correspondence(actor="HARMONIZER_CORRESPONDENCE_REVOCATION")
    assert snap_c["evaluation"]["linked_conclusion_active"] is False
    assert snap_c["evaluation"]["missing_link"] == "CORRESPONDENCE_WITHDRAWN_OR_UNISSUED"
    sha_after = restarted.persist_to_disk(ledger_path)
    restarted_2 = MatchedPositiveConsumerLedger.cold_restart_from_disk(ledger_path, expected_sha=sha_after)
    assert restarted_2.evaluate_consumer_possibilities()["linked_conclusion_active"] is False
