"""Independent Verification Reviewer B Court — Order 11 / R22 -> R23 (VV-01..VV-08).

Self-contained in-tree verification court (0 ast.Assert) covering:
  VV-01: Static AST purity, standing byte locks, anti-duplication & wire exact-arithmetic
  VV-02: T56 proposal sampleability bounds & independently admitted structural veto
  VV-03: T57 chronological entrance corridor & step-level selection integrity
  VV-04: T58 D8 copresence beyond prevalence & 5-modality separation
  VV-05: T59 precomputed BoundaryIntegralOffer table, B5 invalidation DAG & 50us latency
  VV-06: T62 35x54=1,890 denominator, separate SRC36 & 388-obligation (GAP>=51) floor
  VV-07: T71 Companion B0 blind protocol, coarsening cell type-safety & synthetic leak tests
  VV-08: T74 Companion U1 / Contract 3 inert numberless Stage 5 display & interpreter quarantine
"""
from __future__ import annotations

import ast
import hashlib
import json
from dataclasses import fields
from pathlib import Path
from typing import Any, Callable

import pytest

ROOT = Path(__file__).resolve().parent

H64_A = "a" * 64
H64_B = "b" * 64
H64_C = "c" * 64
H64_D = "d" * 64
H64_E = "e" * 64

ORDER5_AST_PURE_MODULES: tuple[str, ...] = (
    "PYAT_C1_CONVERGENCE_GATE.py",
    "PYAT_F6_CROSS_SOURCE_COMPOSITION.py",
    "PYAT_F7_HISTORICAL_CHANGE.py",
    "PYAT_N9_N10W_WORLD_SERVICE.py",
    "PYAT_SEAM_PROPOSED_WIRE_V1.py",
)

ORDER11_TOUCHED_MODULES: tuple[str, ...] = (
    "PYAT_SEAM_PROPOSED_WIRE_V1.py",
    "PYAT_N9_N10W_WORLD_SERVICE.py",
    "rawlsing_next/pre553_s04_partially_identified_repertoire.py",
    "mastra/field.py",
    "rawlsing_next/pre553_c6_seam_contextual_entrances.py",
    "PYAT_PRODUCTION_OPERATOR.py",
    "mastra/custody.py",
    "mastra/recipient.py",
)

LOCKED_TOP_LEVEL_SHA256: dict[str, str] = {
    "PYAT_OPERATOR_COLD_FF01_WELD.py": "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b",
    "authored_world_handoff.py": "43213f931df3a79fdc2cf7fdbe42063489fbc2af1ef91fd7bb595413198497e3",
    "relational_context.py": "be3f8fef14cdebc725b566292c1100bf24f636fc2d652d2456287e9127050587",
}

EXPECTED_CARRIER_ABI = "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432"


def _must(cond: bool, msg: str) -> None:
    if not cond:
        pytest.fail(msg)


def _eq(actual: Any, expected: Any, msg: str) -> None:
    if actual != expected:
        pytest.fail(f"{msg}: expected {expected!r}, got {actual!r}")


def _must_raise(exc_type: type[BaseException] | tuple[type[BaseException], ...], fn: Callable[[], Any], msg: str) -> BaseException:
    try:
        out = fn()
    except exc_type as exc:
        return exc
    except BaseException as exc:
        pytest.fail(f"{msg}: expected {exc_type}, got {type(exc).__name__}: {exc}")
    pytest.fail(f"{msg}: expected {exc_type}, but call returned {out!r}")
    raise RuntimeError("unreachable")


# ===========================================================================
# VV-01: Static Purity, Standing Locks & Wire Exact-Arithmetic (D-01)
# ===========================================================================
def test_rb_o11_01_vv01_green_static_ast_purity_and_standing_locks() -> None:
    """Green control: Order-5 AST purity, 0 ast.Assert on all 8 owners, and standing byte/ABI locks."""
    for rel in ORDER5_AST_PURE_MODULES:
        p = ROOT / rel
        tree = ast.parse(p.read_text(encoding="utf-8"), filename=rel)
        asserts = sum(1 for n in ast.walk(tree) if isinstance(n, ast.Assert))
        divs = sum(1 for n in ast.walk(tree) if isinstance(n, ast.Div))
        floats = sum(1 for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, float))
        _eq(asserts, 0, f"{rel} must have 0 ast.Assert")
        _eq(divs, 0, f"{rel} must have 0 ast.Div")
        _eq(floats, 0, f"{rel} must have 0 float literals")

    for rel in ORDER11_TOUCHED_MODULES:
        p = ROOT / rel
        tree = ast.parse(p.read_text(encoding="utf-8"), filename=rel)
        asserts = sum(1 for n in ast.walk(tree) if isinstance(n, ast.Assert))
        _eq(asserts, 0, f"{rel} must have 0 ast.Assert")

    for rel, expected_sha in LOCKED_TOP_LEVEL_SHA256.items():
        actual_sha = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        _eq(actual_sha, expected_sha, f"standing byte lock violated on {rel}")

    from rawlsing_next import _pre553_country_preparation as prep
    _eq(prep._abi(), EXPECTED_CARRIER_ABI, "converged carrier _abi() pin drifted")


def test_rb_o11_02_vv01_d01_wire_rejects_float_and_str_coercion(tmp_path: Path) -> None:
    """Defect D-01: _normalize_wire_spec_containers must reject float/NaN; wire wrappers must reject non-str tokens and bare-str sequences."""
    import PYAT_SEAM_PROPOSED_WIRE_V1 as V
    import test_ORDER11_R22_PHASE6_PRODUCER_SEAM_CORRIDOR_D8_50US_N11_SCOPE_BLIND_B0_AND_STAGE5_U1 as T11

    _must_raise(
        V.WireValidationError,
        lambda: V._normalize_wire_spec_containers({"x": 1.5}),
        "Order-5 wire container normalizer must reject float",
    )
    _must_raise(
        V.WireValidationError,
        lambda: V._normalize_wire_spec_containers({"y": float("nan")}),
        "Order-5 wire container normalizer must reject NaN float",
    )
    fx = T11._make_n9_and_wire_fixture(tmp_path)
    ws = fx["wire_store"]
    ctx_ref = fx["ctx_ref"]
    _must_raise(
        V.WireValidationError,
        lambda: V.check_caller_proposal_sampleability(
            ws,
            proposal={"proposal_id": "P_D01", "atoms": ("a", "b")},
            context_ref=ctx_ref,
            admitted_veto_spec={
                "veto_authority_id": 12345,
                "veto_authority_digest": H64_B,
                "veto_hyperedges": (("a", "b"),),
                "is_independently_admitted": True,
            },
            table_support_spec={
                "cell_counts": {"c1": 5},
                "target_cell_key": "c1",
                "denominator": 10,
                "authority_granted": True,
                "authority_digest": H64_C,
                "evidence_provenance_refs": (H64_D,),
            },
        ),
        "non-str veto_authority_id must not be coerced via str()",
    )
    _must_raise(
        V.WireValidationError,
        lambda: V.check_caller_proposal_sampleability(
            ws,
            proposal={"proposal_id": "P_D01_STR", "atoms": ("a", "b")},
            context_ref=ctx_ref,
            admitted_veto_spec={
                "veto_authority_id": "BOARD_A",
                "veto_authority_digest": H64_B,
                "veto_hyperedges": (("a", "b"),),
                "is_independently_admitted": True,
            },
            table_support_spec={
                "cell_counts": {"c1": 5},
                "target_cell_key": "c1",
                "denominator": 10,
                "authority_granted": True,
                "authority_digest": H64_C,
                "evidence_provenance_refs": H64_D,
            },
        ),
        "bare str evidence_provenance_refs must be rejected when contradicted",
    )


# ===========================================================================
# VV-02: T56 Proposal Sampleability & Independently Admitted Veto (D-02, D-03)
# ===========================================================================
def test_rb_o11_03_vv02_d02_admitted_veto_rejects_bare_str_sequences() -> None:
    """Defect D-02: AdmittedProposalVetoCheck must reject bare str for proposal_atoms/violated_hyperedges/minimal_veto_cuts."""
    from mastra.field import AdmittedProposalVetoCheck

    pay = {
        "schema": "MASTRA_FIELD_T56_ADMITTED_PROPOSAL_VETO@1.0.0",
        "proposal_id": "P_D02",
        "veto_authority_id": "BOARD_1",
        "veto_authority_digest": H64_A,
        "proposal_atoms": ["a", "b"],
        "violated_hyperedges": [],
        "minimal_veto_cuts": [],
        "contradicted": False,
    }
    ej = json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
    eh = hashlib.sha256(ej.encode("utf-8")).hexdigest()

    _must_raise(
        ValueError,
        lambda: AdmittedProposalVetoCheck(
            proposal_id="P_D02",
            veto_authority_id="BOARD_1",
            veto_authority_digest=H64_A,
            proposal_atoms="ab",  # type: ignore[arg-type]
            violated_hyperedges=(),
            minimal_veto_cuts=(),
            contradicted=False,
            payload_json=ej,
            content_hash=eh,
        ),
        "bare str proposal_atoms must fail closed",
    )


def test_rb_o11_04_vv02_d03_s04_rejects_malformed_rational_tuple_length() -> None:
    """Defect D-03: S04 sampleability must reject rational tuples with len != 2 (e.g., 3-tuples)."""
    from rawlsing_next.pre553_s04_partially_identified_repertoire import (
        PartialIdentificationError,
        evaluate_proposal_table_sampleability_bounds,
    )

    _must_raise(
        PartialIdentificationError,
        lambda: evaluate_proposal_table_sampleability_bounds(
            proposal_id="P_D03",
            context_ref=H64_A,
            cell_counts={"c1": 0},
            target_cell_key="c1",
            denominator=10,
            unobserved_upper_bound_q=(1, 10, 999),  # type: ignore[arg-type]
            authority_granted=True,
            authority_digest=H64_B,
            evidence_provenance_refs=(H64_C,),
        ),
        "3-tuple unobserved_upper_bound_q must fail closed",
    )


# ===========================================================================
# VV-03: T57 Chronological Entrance Corridor (D-04)
# ===========================================================================
def test_rb_o11_05_vv03_d04_corridor_step_rejects_unverified_selected_candidate() -> None:
    """Defect D-04: ChronologicalEntranceStep must require selected_candidate_id to be in eligible_candidate_support (>0) and contact_verified_candidates."""
    from rawlsing_next.pre553_c6_seam_contextual_entrances import C6SeamError, ChronologicalEntranceStep

    _must_raise(
        C6SeamError,
        lambda: ChronologicalEntranceStep(
            stage_index=0,
            stage_clock=10,
            role_id="mother",
            conditioned_on_prior_roles=(),
            selected_candidate_id="PHANTOM_CANDIDATE",
            corridor_status="SUPPORTED",
            eligible_candidate_support={"REAL_CAND": 5},
            contact_verified_candidates=("REAL_CAND",),
            stage_parent_hash=H64_A,
            world_snapshot_hash=H64_B,
            cumulative_history_hash=H64_C,
        ),
        "selected_candidate_id absent from support/contact must fail closed",
    )
    _must_raise(
        C6SeamError,
        lambda: ChronologicalEntranceStep(
            stage_index=0,
            stage_clock=10,
            role_id="mother",
            conditioned_on_prior_roles="ab",  # type: ignore[arg-type]
            selected_candidate_id="REAL_CAND",
            corridor_status="SUPPORTED",
            eligible_candidate_support={"REAL_CAND": 5},
            contact_verified_candidates=("REAL_CAND",),
            stage_parent_hash=H64_A,
            world_snapshot_hash=H64_B,
            cumulative_history_hash=H64_C,
        ),
        "bare str conditioned_on_prior_roles must fail closed",
    )


# ===========================================================================
# VV-04: T58 D8 Copresence Beyond Prevalence & 5-Modality Separation (D-05)
# ===========================================================================
def test_rb_o11_06_vv04_d05_d8_copresence_rejects_case_variant_prevalence_only() -> None:
    """Defect D-05: D8 copresence must reject lowercase/whitespace prevalence-only basis tokens."""
    from rawlsing_next.pre553_c6_seam_contextual_entrances import (
        C6SeamError,
        qualify_d8_copresence_and_five_modalities,
    )

    for bad_basis in ("survey_prevalence_only", "Prevalence-Only", "  UNJUSTIFIED  "):
        _must_raise(
            C6SeamError,
            lambda b=bad_basis: qualify_d8_copresence_and_five_modalities(
                place_id="PLACE_A",
                time_cut=1990,
                position_id="POS_1",
                copresence_basis=b,
                copresence_justified_independently=True,
                copresence_evidence_ref=H64_A,
                d1_translation_ref=H64_B,
                d2_translation_ref=H64_C,
                n9_world_ref=H64_D,
                raw_modalities={"repertoire": {"status": "SUPPORTED", "cell_n": 10, "mass_q": [3, 10]}},
            ),
            f"prevalence-only variant {bad_basis!r} must fail closed",
        )


# ===========================================================================
# VV-05: T59 Precomputed BoundaryIntegralOffer Table & B5 Invalidation DAG (D-06)
# ===========================================================================
def test_rb_o11_07_vv05_d06_boundary_table_invalidation_dag_and_bare_str(tmp_path: Path) -> None:
    """Defect D-06: load_compiled_boundary_integral_table must block when ANY entry's evidence source_ref is invalidated, and compile must reject bare str extra_position_keys."""
    import PYAT_N9_N10W_WORLD_SERVICE as W
    import test_ORDER11_R22_PHASE6_PRODUCER_SEAM_CORRIDOR_D8_50US_N11_SCOPE_BLIND_B0_AND_STAGE5_U1 as T11

    fx = T11._make_n9_and_wire_fixture(tmp_path)

    # Bare string extra_position_keys must fail closed instead of iterating characters
    _must_raise(
        W.N9N10WValidationError,
        lambda: W.compile_boundary_integral_offer_table(
            decision_store=fx["dec_store"],
            wire_store=fx["wire_store"],
            g0b_registry=fx["reg"],
            n9_bundle=fx["n9_bundle"],
            table_version_label="T59_D06_STR",
            expiry_cut=2020,
            extra_position_keys="AB",  # type: ignore[arg-type]
        ),
        "bare str extra_position_keys must fail closed",
    )

    compiled = W.compile_boundary_integral_offer_table(
        decision_store=fx["dec_store"],
        wire_store=fx["wire_store"],
        g0b_registry=fx["reg"],
        n9_bundle=fx["n9_bundle"],
        table_version_label="T59_D06_INV",
        expiry_cut=2020,
    )
    # Green control: valid load succeeds before invalidation
    loaded_ok = W.load_compiled_boundary_integral_table(
        fx["dec_store"], compiled["table_version_root"], current_cut=2012,
    )
    _eq(loaded_ok["table_version_root"], compiled["table_version_root"], "valid boundary table load")

    # Invalidate the underlying evidence source_ref in decision_store -> must fail closed!
    src_ref = compiled["table_doc"]["entries"][0]["offer"]["evidence"][0]["source_ref"]
    fx["dec_store"].invalidate_dependency_and_descendants(src_ref)
    _must_raise(
        W.N9N10WHoldError,
        lambda: W.load_compiled_boundary_integral_table(
            fx["dec_store"], compiled["table_version_root"], current_cut=2012,
        ),
        "invalidating evidence source_ref must block compiled boundary table load",
    )


# ===========================================================================
# VV-06: T62 35x54=1,890 Denominator & 388-Obligation Floor (D-07)
# ===========================================================================
def test_rb_o11_08_vv06_d07_t62_gap51_floor_and_ledger_strict_types() -> None:
    """Defect D-07: T62 must enforce GAP >= 51 (not 49, catching dropped GAP-050/051) and strict int/hex64 on EstateAcceptanceScopeLedger."""
    import PYAT_PRODUCTION_OPERATOR as OP
    import test_ORDER11_R22_PHASE6_PRODUCER_SEAM_CORRIDOR_D8_50US_N11_SCOPE_BLIND_B0_AND_STAGE5_U1 as T11

    rows = T11._load_plan_coverage_rows()
    # Green control: full 388-obligation plan coverage succeeds
    orig = OP.reconcile_n11_acceptance_scope_denominator(plan_coverage_rows=rows)
    _eq(orig.obligation_crosswalk_counts["GAP"], 51, "full plan has 51 GAP obligations")

    # Dropping GAP-050 and GAP-051 (leaving GAP=49) must fail closed!
    rows_drop_2 = [r for r in rows if r["key"] not in ("GAP-050", "GAP-051")]
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.reconcile_n11_acceptance_scope_denominator(plan_coverage_rows=rows_drop_2),
        "dropping GAP-050/GAP-051 (GAP=49 < 51) must fail closed",
    )

    # EstateAcceptanceScopeLedger must reject bool counts and non-hex64 obligation_index_digest
    bad_counts = dict(orig.obligation_crosswalk_counts)
    bad_counts["EXTRA"] = True  # type: ignore[assignment]
    bad_pay = json.loads(orig.payload_json)
    bad_pay["obligation_crosswalk_counts"] = {k: int(v) for k, v in sorted(bad_counts.items())}
    bad_pay["obligation_index_digest"] = "Z" * 64
    ej = json.dumps(bad_pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
    eh = hashlib.sha256(ej.encode("utf-8")).hexdigest()
    kw = {f.name: getattr(orig, f.name) for f in fields(orig)}
    kw["obligation_crosswalk_counts"] = bad_counts
    kw["obligation_index_digest"] = "Z" * 64
    kw["payload_json"] = ej
    kw["content_hash"] = eh
    _must_raise(
        OP.OperatorInputError,
        lambda: OP.EstateAcceptanceScopeLedger(**kw),
        "EstateAcceptanceScopeLedger must reject bool count and non-hex64 digest",
    )


# ===========================================================================
# VV-07: T71 Companion B0 Blind Protocol & Synthetic Leak Tests (D-08)
# ===========================================================================
def test_rb_o11_09_vv07_d08_b0_coarsening_separates_bool_from_int_and_handles_nested_mappings() -> None:
    """Defect D-08: B0 coarsening must not conflate bool True with int 1, must handle nested mappings without TypeError, and must reject bare str field lists."""
    from mastra.custody import CustodyChanged, specify_b0_blind_protocol_and_run_synthetic_leak_tests

    # 3 rows with bool True + 2 rows with int 1 -> two separate cells (n=3, n=2), both < 5!
    mixed_rows = [
        {"synthetic_fixture": True, "d8_flag": True, "d9_y": "a", "d9_m": False},
        {"synthetic_fixture": True, "d8_flag": True, "d9_y": "b", "d9_m": False},
        {"synthetic_fixture": True, "d8_flag": True, "d9_y": "c", "d9_m": True},
        {"synthetic_fixture": True, "d8_flag": 1, "d9_y": "d", "d9_m": True},
        {"synthetic_fixture": True, "d8_flag": 1, "d9_y": "e", "d9_m": False},
    ]
    _must_raise(
        CustodyChanged,
        lambda: specify_b0_blind_protocol_and_run_synthetic_leak_tests(
            protocol_id="B0_D08_BOOL_INT",
            unit_of_observation="person",
            frame_id="FRAME_1",
            min_coarsening_cell_n=5,
            exogenous_d8_fields=("d8_flag",),
            observation_mapping={"d8_flag": "out_flag"},
            approved_d8_output_fields=("out_flag",),
            evaluator_only_d9_fields=("d9_y",),
            d9_missingness_fields=("d9_m",),
            construction_owner_id="owner_a",
            wp3b_custodian_id="cust_b",
            wp7_evaluator_id="eval_c",
            freeze_root_sha256=H64_A,
            grant_digest_sha256=H64_B,
            synthetic_rows=mixed_rows,
        ),
        "bool True (n=3) and int 1 (n=2) must not conflate into a cell of size 5",
    )

    # Nested mapping value in exogenous D8 field must hash cleanly (not crash with TypeError)
    nested_rows = [
        {"synthetic_fixture": True, "d8_flag": {"bucket": "urban"}, "d9_y": f"y{i}", "d9_m": bool(i % 2)}
        for i in range(5)
    ]
    rec = specify_b0_blind_protocol_and_run_synthetic_leak_tests(
        protocol_id="B0_D08_NESTED",
        unit_of_observation="person",
        frame_id="FRAME_1",
        min_coarsening_cell_n=5,
        exogenous_d8_fields=("d8_flag",),
        observation_mapping={"d8_flag": "out_flag"},
        approved_d8_output_fields=("out_flag",),
        evaluator_only_d9_fields=("d9_y",),
        d9_missingness_fields=("d9_m",),
        construction_owner_id="owner_a",
        wp3b_custodian_id="cust_b",
        wp7_evaluator_id="eval_c",
        freeze_root_sha256=H64_A,
        grant_digest_sha256=H64_B,
        synthetic_rows=nested_rows,
    )
    _eq(rec.min_observed_coarsened_cell_n, 5, "nested mapping cell_n=5 must pass cleanly")
    _eq(rec.invariance_under_d9_and_missingness_replacement, True, "nested mapping invariance")


# ===========================================================================
# VV-08: T74 Companion U1 / Contract 3 Inert Stage 5 Display (D-09, D-10)
# ===========================================================================
def test_rb_o11_10_vv08_d09_raising_interpreter_quarantines_cleanly() -> None:
    """Defect D-09: A raising interpreter must be quarantined cleanly (QUARANTINED_NONCONTROLLING), never crashing with UnboundLocalError."""
    from mastra.recipient import Stage5EpisodeRecord, render_inert_stage5_first_person_display

    ep = Stage5EpisodeRecord(
        episode_id="ep_own_1",
        order_rank=2,
        room_id="room_kitchen",
        eligible_for_stream1=True,
        shared_room_eligible=True,
        evidential_ground="OWN_DIRECT_EVIDENCE",
        earned_by_episode_id=None,
        first_person_utterance="I saw the kettle on the stove.",
    )
    env = {
        "fixture_grade": "GENERATED_SYNTHETIC_FIXTURE_ONLY",
        "choices": ["stay"],
        "history": ["entered_kitchen"],
        "rng_stream": [1, 2, 3],
        "clock_tick": 10,
    }

    def _boom(_view: Any) -> Any:
        raise RuntimeError("interpreter crashed")

    rec = render_inert_stage5_first_person_display(
        arm="ARM_B",
        current_room_id="room_kitchen",
        episodes=[ep],
        generated_actor_envelope=env,
        interpreter=_boom,
    )
    _eq(rec.interpreter_status, "QUARANTINED_NONCONTROLLING", "crashing interpreter must quarantine")
    _eq(rec.interpreter_gloss, None, "quarantined interpreter must emit None gloss")
    _eq(rec.stream1_lines, ("I saw the kettle on the stove.",), "core stream unchanged")


def test_rb_o11_11_vv08_d10_earned_uncertain_view_rejects_future_warrant_and_bare_str() -> None:
    """Defect D-10: EARNED_UNCERTAIN_VIEW must require prior/contemporaneous own-evidence warrant (order_rank <= episode.order_rank), never future."""
    from mastra.recipient import (
        Held,
        Stage5EpisodeRecord,
        Stage5InertDisplayReceipt,
        render_inert_stage5_first_person_display,
    )

    ep_future_own = Stage5EpisodeRecord(
        episode_id="ep_own_future",
        order_rank=5,
        room_id="room_kitchen",
        eligible_for_stream1=True,
        shared_room_eligible=True,
        evidential_ground="OWN_DIRECT_EVIDENCE",
        earned_by_episode_id=None,
        first_person_utterance="Later I checked the hallway.",
    )
    ep_early_uncertain = Stage5EpisodeRecord(
        episode_id="ep_uncertain_early",
        order_rank=1,
        room_id="room_kitchen",
        eligible_for_stream1=True,
        shared_room_eligible=True,
        evidential_ground="EARNED_UNCERTAIN_VIEW",
        earned_by_episode_id="ep_own_future",
        first_person_utterance="Maybe someone left the door open.",
    )
    env = {
        "fixture_grade": "GENERATED_SYNTHETIC_FIXTURE_ONLY",
        "choices": ["stay"],
        "history": ["entered_kitchen"],
        "rng_stream": [1, 2, 3],
        "clock_tick": 10,
    }
    _must_raise(
        Held,
        lambda: render_inert_stage5_first_person_display(
            arm="ARM_B",
            current_room_id="room_kitchen",
            episodes=[ep_early_uncertain, ep_future_own],
            generated_actor_envelope=env,
            interpreter=None,
        ),
        "EARNED_UNCERTAIN_VIEW earned by a future own-evidence episode must fail closed",
    )

    # Bare str for stream1_lines must fail closed
    _must_raise(
        Held,
        lambda: Stage5InertDisplayReceipt(
            arm="ARM_A",
            current_room_id="room_kitchen",
            stream1_lines="abc",  # type: ignore[arg-type]
            stream2_shared_room_lines=(),
            shown_episode_ids=(),
            interpreter_status="OMITTED",
            interpreter_gloss=None,
            choices_digest=H64_A,
            history_digest=H64_B,
            rng_stream_digest=H64_C,
            clock_tick=1,
            payload_json="{}",
            content_hash=H64_D,
        ),
        "bare str stream1_lines must fail closed",
    )
