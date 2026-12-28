"""Independent C3 Round-2e adversarial review of immutable Order 5 R5 (authored by Carbon; zero runtime edits to R5).

Run from the immutable flat R5 tree without modifying R5:
    PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=5  python3 -B    -m pytest -p no:cacheprovider -q /path/to/test_REVIEWER_CARBON_C3_ROUND2E_ORDER5_R5.py
    PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=89 python3 -B -O -m pytest -p no:cacheprovider -q /path/to/test_REVIEWER_CARBON_C3_ROUND2E_ORDER5_R5.py

All assertions use explicit check() guards (zero ast.Assert) so -O strips nothing.
Synthetic generated fixtures only; zero external paths, zero live respondent data, zero runtime monkeypatching.

Structure:
  - 36 passing verification & boundary controls (test_R2E_D01_controls .. test_R2E_D06_controls) demonstrating
    the exact causal boundaries where R5 enforces D01..D06 (including the sorted-component D01 canonical forgery control).
  - 8 reproducible fifth-order adverse witnesses across 4 root-cause-distinct production counterexamples (E01..E04):
      * E01 (2 cases): Post-issuance N9WorldService.withdraw_source leaves wire_store._issued_n9 active, allowing
        withdrawn-source evaluations and public offers to persist and serve across warm, disk, and cold subprocess reopen.
      * E02 (2 cases): G0bAuthorityRegistry.extends(old) omits trusted_issuers root-of-trust invariance/monotonicity,
        permitting untrusted issuer injection into persisted g0b_registry.json and unauthorized epoch/consumer persistence.
      * E03 (2 cases): Public SEAM Offer links directly to private N10E conditional slice via pure API (put without
        private_withheld=True), and read_decision / cold_reopen drops _withheld_private_refs on private Decision and Request.
      * E04 (2 cases): ExactRef object_id aliasing with identical 64-hex content_hash bypasses F6 duplicate release_ref
        and duplicate source_universe_ref checks in both compose_f6_heterogeneous_sources and N9WorldService.serve_n9.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
import json
from pathlib import Path
from threading import Barrier
import pytest

import PYAT_F6_CROSS_SOURCE_COMPOSITION as f6mod
import test_REVIEWER_B_C3_ROUND2_ORDER5 as r
import test_REVIEWER_B_C3_ROUND2B_ORDER5 as b
from rawlsing_next.pre553_empirical_objects import semantic_hash

n, w, h, world = b.n, b.w, b.h, b.world
BLOCK = b.BLOCK


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def save_decision(t, store, bundle, offer=None, label="v1", refs=(r.WORLD, r.RELEASE), registry=None):
    return store.persist_evaluation(
        version_label=label,
        bundle=bundle,
        wire_store=t.store,
        g0b_registry=t.g if registry is None else registry,
        recipient_id=r.USER,
        data_refs_to_recheck=refs,
        public_offer=offer,
    )


def rehash_f6(comp: dict) -> dict:
    updated = deepcopy(comp)
    updated["composition_hash"] = semantic_hash({k: v for k, v in updated.items() if k != "composition_hash"})
    return updated


# ============================================================================
# Section 1: D01..D06 Causal Boundary Controls on R5 (36 cases — all PASS on R5)
# ============================================================================
@pytest.mark.parametrize(
    "d01_case",
    [
        "canonical_sorted_forged_f6_defeated_by_issuance_not_wire_sort",
        "consumption_time_f6_revalidation_catches_in_memory_drift_on_issued_n9",
        "cross_service_wire_store_mismatch_rejected",
        "wrong_recipient_on_issued_n9_rejected",
        "wrong_consumer_use_or_plan_on_issued_n9_rejected",
        "registered_edition_removed_after_legitimate_issuance_rejected",
        "persist_with_issued_n10e_but_unissued_n9_rejected_zero_cas_side_effects",
        "positive_legitimate_issued_n9_and_n10e_control",
    ],
)
def test_R2E_D01_controls(world, d01_case):
    e = r.empirical(world)

    if d01_case == "canonical_sorted_forged_f6_defeated_by_issuance_not_wire_sort":
        a_f6 = r.serve(world, f6_bundle=r.generated_composition())
        bad_f6 = deepcopy(a_f6.f6_composition)
        bad_f6["state"] = "HELD_UNMAPPED_COORDINATES"
        bad_f6["left_source"]["territory_iso3"] = "LBN"
        bad_f6["left_source"]["event_raw_n"] = 999
        bad_f6 = rehash_f6(bad_f6)
        forged_rec = deepcopy(a_f6.n9_record)
        f6_dep = next(d for d in forged_rec["dependencies"] if d["kind"] == "F6_HETEROGENEOUS_COMPOSITION")
        old_dig = f6_dep["ref"]
        new_dig = n._sha256_json(
            {"f6_composition": dict(bad_f6), "f6_source_ids": sorted(world.svc.claim_sources[a_f6.n9_ref])}
        )
        f6_dep["ref"] = new_dig
        # Explicitly sort component digests so validate_n9 and store.put succeed canonically!
        forged_rec["components"] = sorted(new_dig if c == old_dig else c for c in forged_rec["components"])
        canonical_validated = w.validate_n9(forged_rec)
        forged_ref = world.store.put("N9", canonical_validated)
        check(forged_ref != a_f6.n9_ref, "forged N9 digest did not change")
        forged_a = replace(a_f6, n9_ref=forged_ref, n9_record=canonical_validated, f6_composition=bad_f6)
        with pytest.raises(r.HELD, match="N10W_N9_PARENT_NOT_ISSUED_FOR_USE"):
            r.join(world, forged_a, e)
        return

    if d01_case == "consumption_time_f6_revalidation_catches_in_memory_drift_on_issued_n9":
        a_f6 = r.serve(world, f6_bundle=r.generated_composition())
        drifted = deepcopy(a_f6.f6_composition)
        drifted["state"] = "HELD_UNMAPPED_COORDINATES"
        with pytest.raises(r.HELD, match="N9_F6_NONPOSITIVE_OR_HELD_COMPOSITION_STATE"):
            r.join(world, replace(a_f6, f6_composition=rehash_f6(drifted)), e)
        return

    if d01_case == "cross_service_wire_store_mismatch_rejected":
        a = r.serve(world)
        other_store = w.TypedWireStore()
        other_svc = n.N9WorldService(
            external_archive_root=world.tmp.joinpath("other_svc"),
            wire_store=other_store,
            g0b_registry=world.g,
            registered_editions={(r.WORLD, "C3E"): h("edition")},
        )
        other_svc.issued_position_hashes.update(world.svc.issued_position_hashes)
        with pytest.raises(r.HELD, match="N10W_N9_PARENT_NOT_ISSUED_FOR_USE"):
            r.join(world, a, e, n9_service=other_svc)
        return

    if d01_case == "wrong_recipient_on_issued_n9_rejected":
        a = r.serve(world)
        with pytest.raises(r.HELD, match="N10W_N9_PARENT_NOT_ISSUED_FOR_USE"):
            r.join(world, replace(a, recipient_id="WRONG_RECIPIENT"), e)
        return

    if d01_case == "wrong_consumer_use_or_plan_on_issued_n9_rejected":
        a = r.serve(world)
        for bad_kw in (
            {"consumer_id": "WRONG_CONSUMER"},
            {"use_code": "WRONG_OPERATION"},
            {"plan_sha256": h("wrong-plan")},
        ):
            with pytest.raises(r.HELD, match="NOT_ISSUED_FOR_USE"):
                r.join(world, a, e, **bad_kw)
        return

    if d01_case == "registered_edition_removed_after_legitimate_issuance_rejected":
        a = r.serve(world)
        cut = a.n9_record["cut"]
        world.svc.registered_editions.pop((cut["world_root"], cut["edition"]))
        with pytest.raises(r.HELD, match="N10W_N9_UNREGISTERED_WORLD_EDITION"):
            r.join(world, a, e)
        return

    if d01_case == "persist_with_issued_n10e_but_unissued_n9_rejected_zero_cas_side_effects":
        a, _, d = b.case(world)
        dest_store = w.TypedWireStore()
        r.empirical(world, wire_store=dest_store)
        dest_store.put("N9", a.n9_record)
        dest_store.put("Request", d.request_record, private_withheld=True)
        dest_store.put("Decision", d.decision_record, private_withheld=True)
        dest_store.put("Walkback", world.store.require_typed_ref(d.walkback_ref, frozenset({"Walkback"})))
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d01_dest_decisions"))
        with pytest.raises(r.HELD, match="PERSIST_UNISSUED_N9_PARENT"):
            st.persist_evaluation(
                version_label="v1",
                bundle=d,
                wire_store=dest_store,
                g0b_registry=world.g,
                recipient_id=r.USER,
                data_refs_to_recheck=(r.WORLD, r.RELEASE),
            )
        check(
            not any(any(p.iterdir()) for p in (st.cas_dir, st.decisions_dir, st.issuances_dir)),
            "failed unissued-N9 persist wrote side effects",
        )
        return

    a = r.serve(world)
    d = r.join(world, a, e)
    st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d01_ok"))
    env = save_decision(world, st, d, offer=r.public(world))
    cold = n.cold_reopen_decision_in_subprocess(
        store_dir=st.store_dir, decision_ref=d.decision_ref, expected_plan_sha256=r.PLAN
    )
    check(cold["returncode"] == 0 and cold["envelope"] == env, f"positive control failed: {cold}")


@pytest.mark.parametrize(
    "d02_case",
    [
        "producer_preserves_declared_ancestry_fingerprint_and_empty_default",
        "duplicate_nonempty_ancestry_rejected_across_native_and_supplementary",
        "supplementary_sources_duplicating_each_other_rejected",
        "source_a_source_b_exact_mirrors_accepted_but_swapped_or_partial_edit_rejected",
        "omitted_and_empty_ancestry_accepted_when_releases_and_universes_distinct",
        "whitespace_padded_ancestry_fingerprint_rejected",
        "additional_constraint_contributor_withdrawal_revokes_served_n9",
    ],
)
def test_R2E_D02_controls(world, d02_case):
    base_bundle = r.generated_composition()
    comp = deepcopy(base_bundle["composition"])
    left, right = comp["left_source"], comp["right_source"]

    if d02_case == "producer_preserves_declared_ancestry_fingerprint_and_empty_default":
        check(left["ancestry_fingerprint"] == "" and right["ancestry_fingerprint"] == "", "missing default empty ancestry")
        c_left = f6mod.F6SourceContribution(
            source_id="S_ALPHA",
            survey="SURV_A",
            proposition_name="P_A",
            release_ref=n.ExactRef(**left["release_ref"]),
            source_universe_ref=n.ExactRef(**left["source_universe_ref"]),
            target_population="test",
            territory_iso3="BHR",
            period="2006",
            unit="PROBABILITY",
            frame_description="synthetic",
            eligible_raw_n=10,
            event_raw_n=7,
            ancestry_fingerprint="lineage-alpha",
            correspondence_warrant="warranted",
        )
        c_right = f6mod.F6SourceContribution(
            source_id="S_BETA",
            survey="SURV_B",
            proposition_name="P_B",
            release_ref=n.ExactRef(**right["release_ref"]),
            source_universe_ref=n.ExactRef(**right["source_universe_ref"]),
            target_population="test",
            territory_iso3="BHR",
            period="2006",
            unit="PROBABILITY",
            frame_description="synthetic",
            eligible_raw_n=10,
            event_raw_n=6,
            ancestry_fingerprint="lineage-beta",
            correspondence_warrant="warranted",
        )
        built = f6mod.compose_f6_heterogeneous_sources(
            c_left,
            c_right,
            target_construct="pair",
            common_target_population="test",
            common_territory_iso3="BHR",
            common_period="2006",
            common_unit="PROBABILITY",
            common_target_warrant="warranted",
            covered_subprobability=Fraction(3, 4),
            stratum_overlap_state="COMMON_COVERED_SUBPOPULATION_WITH_UNCOVERED_RESIDUAL",
        )
        check(
            built["left_source"]["ancestry_fingerprint"] == "lineage-alpha"
            and built["right_source"]["ancestry_fingerprint"] == "lineage-beta",
            "producer dropped declared ancestry_fingerprint",
        )
        return

    if d02_case == "duplicate_nonempty_ancestry_rejected_across_native_and_supplementary":
        left["ancestry_fingerprint"] = "shared-lineage"
        right["ancestry_fingerprint"] = "shared-lineage"
        with pytest.raises(r.HELD, match="N9_F6_DUPLICATE_SOURCE_ANCESTRY"):
            r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(comp)})

        right["ancestry_fingerprint"] = "distinct-lineage"
        sup = r.generated_composition("third_src", 5)["composition"]["left_source"]
        sup["ancestry_fingerprint"] = "shared-lineage"
        comp["source_contributions"] = [sup]
        with pytest.raises(r.HELD, match="N9_F6_DUPLICATE_SOURCE_ANCESTRY"):
            r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(comp)})
        return

    if d02_case == "supplementary_sources_duplicating_each_other_rejected":
        sup1 = r.generated_composition("sup_one", 5)["composition"]["left_source"]
        sup2 = deepcopy(sup1)
        sup2["source_id"] = "sup_two"
        comp["sources"] = [sup1, sup2]
        with pytest.raises(r.HELD, match="N9_F6_DUPLICATE_SOURCE_REF"):
            r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(comp)})
        return

    if d02_case == "source_a_source_b_exact_mirrors_accepted_but_swapped_or_partial_edit_rejected":
        comp["source_a"] = deepcopy(left)
        comp["source_b"] = deepcopy(right)
        ok_a = r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(comp)})
        check(r.join(world, ok_a, r.empirical(world)).selected_option_id == r.CREDIT, "exact native aliases rejected")

        swapped = deepcopy(comp)
        swapped["source_a"], swapped["source_b"] = deepcopy(right), deepcopy(left)
        with pytest.raises(r.HELD, match="N9_F6_CONFLICTING_NATIVE_ALIAS"):
            r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(swapped)})

        edited = deepcopy(comp)
        edited["source_b"]["frame_description"] = "divergent-frame"
        with pytest.raises(r.HELD, match="N9_F6_CONFLICTING_NATIVE_ALIAS"):
            r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(edited)})
        return

    if d02_case == "omitted_and_empty_ancestry_accepted_when_releases_and_universes_distinct":
        del left["ancestry_fingerprint"]
        right["ancestry_fingerprint"] = ""
        ok_a = r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(comp)})
        check(ok_a.n9_ref != "", "omitted/empty ancestry on distinct sources should be permitted")
        return

    if d02_case == "whitespace_padded_ancestry_fingerprint_rejected":
        left["ancestry_fingerprint"] = " padded "
        with pytest.raises(r.HELD, match="N9_F6_INVALID_ANCESTRY_FINGERPRINT"):
            r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(comp)})
        return

    # additional_constraint_contributor_withdrawal_revokes_served_n9
    comp["additional_assumptions"] = ["ADDITIONAL_CONSTRAINT:aux_constraint_src:narrowed_bound"]
    a_aux = r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(comp)})
    e = r.empirical(world)
    check(r.join(world, a_aux, e).selected_option_id == r.CREDIT, "additional constraint baseline failed")
    world.svc.withdraw_source("aux_constraint_src")
    with pytest.raises(r.HELD):
        r.join(world, a_aux, e)


@pytest.mark.parametrize(
    "d03_case",
    [
        "unknown_option_id_rejected_on_persist",
        "facilitated_vs_prohibited_contradiction_rejected",
        "feasible_vs_unresolved_contradiction_rejected",
        "secondary_alternative_wrong_status_rejected",
        "consistent_local_reencoding_contradiction_rejected_on_warm_disk_and_cold_subprocess",
    ],
)
def test_R2E_D03_controls(world, d03_case):
    e = r.empirical(world)

    if d03_case == "unknown_option_id_rejected_on_persist":
        a, _, d = b.case(world)
        off_unknown = n.export_public_seam_offer_from_n9_and_alternative(
            wire_store=world.store,
            n9_bundle=a,
            public_alternative_option_id="OPT_UNRECOGNIZED_OPTION",
            public_alternative_status="FACILITATED",
            domain="D3",
        )[1]
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d03_unknown"))
        with pytest.raises(r.HELD, match="OFFER_ALTERNATIVE_NOT_SUPPORTED_BY_DECISION"):
            save_decision(world, st, d, offer=off_unknown)
        return

    if d03_case == "facilitated_vs_prohibited_contradiction_rejected":
        a_p = r.serve(world, rights_by_object={**world.args["rights_by_object"], "credit_line": r.right("credit_line", "DENIED")})
        d_p = r.join(world, a_p, e)
        check(d_p.option_statuses[r.CREDIT] == "PROHIBITED", "expected PROHIBITED")
        off_fac = n.export_public_seam_offer_from_n9_and_alternative(
            wire_store=world.store, n9_bundle=a_p, public_alternative_option_id=r.CREDIT, public_alternative_status="FACILITATED", domain="D3"
        )[1]
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d03_fac_proh"))
        with pytest.raises(r.HELD, match="OFFER_ALTERNATIVE_NOT_SUPPORTED_BY_DECISION"):
            save_decision(world, st, d_p, offer=off_fac)
        return

    if d03_case == "feasible_vs_unresolved_contradiction_rejected":
        a_u = r.serve(world, rights_by_object={**world.args["rights_by_object"], "credit_line": r.right("credit_line", "UNKNOWN")})
        d_u = r.join(world, a_u, e)
        check(d_u.option_statuses[r.CREDIT] == "UNRESOLVED", f"expected UNRESOLVED, got {d_u.option_statuses}")
        off_feas = n.export_public_seam_offer_from_n9_and_alternative(
            wire_store=world.store, n9_bundle=a_u, public_alternative_option_id=r.CREDIT, public_alternative_status="FEASIBLE", domain="D3"
        )[1]
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d03_feas_unres"))
        with pytest.raises(r.HELD, match="OFFER_ALTERNATIVE_NOT_SUPPORTED_BY_DECISION"):
            save_decision(world, st, d_u, offer=off_feas)
        return

    if d03_case == "secondary_alternative_wrong_status_rejected":
        a = r.serve(world, rights_by_object={"credit_line": r.right("credit_line", "GRANTED")})
        d = r.join(world, a, e)
        check(d.option_statuses[r.RESERVE] == "UNRESOLVED", "expected RESERVE=UNRESOLVED")
        off_res_fac = n.export_public_seam_offer_from_n9_and_alternative(
            wire_store=world.store, n9_bundle=a, public_alternative_option_id=r.RESERVE, public_alternative_status="FACILITATED", domain="D3"
        )[1]
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d03_sec"))
        with pytest.raises(r.HELD, match="OFFER_ALTERNATIVE_NOT_SUPPORTED_BY_DECISION"):
            save_decision(world, st, d, offer=off_res_fac)
        return

    # consistent_local_reencoding_contradiction_rejected_on_warm_disk_and_cold_subprocess
    _, _, d = b.case(world)
    st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d03_reencode"))
    off = deepcopy(r.public(world))
    env = save_decision(world, st, d, offer=off)
    off["payload"]["status"] = "PROHIBITED"
    off["projection_ref"] = w.compute_record_ref("Alternative", off["payload"])
    ptr = w.compute_record_ref("Offer", off)
    st.cas_dir.joinpath(f"Offer__{ptr}.json").write_bytes(w.canonical_wire_bytes(off))
    env["offer_ref"] = ptr
    raw_env = w.canonical_wire_bytes(env)
    st._warm_cache[d.decision_ref] = raw_env
    for p in st.decisions_dir.glob("*.json"):
        p.write_bytes(raw_env)
    bp = st.issuances_dir.joinpath(f"{d.decision_ref}.json")
    bind = json.loads(bp.read_bytes())
    bind["envelope_sha256"] = n._sha256_json(env)
    bp.write_bytes(w.canonical_wire_bytes(bind))
    for warm in (True, False):
        with pytest.raises(r.HELD, match="OFFER_ALTERNATIVE_NOT_SUPPORTED_BY_DECISION"):
            st.read_decision(d.decision_ref, prefer_warm_cache=warm)
    cold = n.cold_reopen_decision_in_subprocess(
        store_dir=st.store_dir, decision_ref=d.decision_ref, expected_plan_sha256=r.PLAN
    )
    check(cold["returncode"] != 0, f"cold subprocess accepted contradictory re-encoded Offer: {cold}")


@pytest.mark.parametrize(
    "d04_case",
    [
        "single_expired_row_among_valid_evidence_rows_rejected",
        "single_wrong_consumer_row_among_valid_evidence_rows_rejected",
        "single_wrong_operation_row_among_valid_evidence_rows_rejected",
        "inclusive_expiry_boundary_accepted_for_READ_and_REPLAY_OFFER",
        "public_premise_and_d8_request_enforce_evidence_grant_binding",
        "d8_release_preserves_independent_custodian_boundary",
    ],
)
def test_R2E_D04_controls(world, d04_case):
    args = r.boundary(world)

    if d04_case in (
        "single_expired_row_among_valid_evidence_rows_rejected",
        "single_wrong_consumer_row_among_valid_evidence_rows_rejected",
        "single_wrong_operation_row_among_valid_evidence_rows_rejected",
    ):
        bad_ev = deepcopy(args["offer"]["evidence"][0])
        if "expired" in d04_case:
            bad_ev["expiry"] = args["request"]["cut"]["as_of"] - 1
        elif "consumer" in d04_case:
            bad_ev["consumer_id"] = "FOREIGN_CONSUMER"
        else:
            bad_ev["use_code"] = "FOREIGN_OPERATION"
        args["offer"]["evidence"].append(bad_ev)
        for op in ("READ", "REPLAY_OFFER"):
            res = w.evaluate_seam_boundary_request(operation=op, **args)
            check(res["disposition"] == "DENIED" and res["effect_count"] == 0, f"{op} admitted bad evidence row: {res}")
        _, _, d = b.case(world)
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d04_bad_row"))
        with pytest.raises(r.HELD, match="OFFER_REQUEST_SCOPE_OR_CUT_MISMATCH"):
            save_decision(world, st, d, offer=args["offer"])
        return

    if d04_case == "inclusive_expiry_boundary_accepted_for_READ_and_REPLAY_OFFER":
        args["offer"]["evidence"][0]["expiry"] = args["request"]["cut"]["as_of"]
        for op in ("READ", "REPLAY_OFFER"):
            res = w.evaluate_seam_boundary_request(operation=op, **args)
            check(
                res["disposition"] == "ACCEPTED_REPLAY_ONLY" and res["effect_count"] == 0 and args["trap"].total_effects() == 0,
                f"inclusive expiry failed for {op}: {res}",
            )
        return

    if d04_case == "public_premise_and_d8_request_enforce_evidence_grant_binding":
        # 1. PUBLIC_PREMISE Offer kind
        fp = w.validate_fact_proposal({
            "object_id": "credit_buffer_terms",
            "version": 1,
            "kind_code": "INSTITUTIONAL_TERMS",
            "site_id": "BHR_SITE",
            "carrier_id": "PUBLIC_GAZETTE",
            "channel_ids": ["DOC_CHANNEL"],
            "quantities": [],
            "rights": [],
            "expiry": 2010,
            "predecessor_event_refs": [],
        })
        premise_off = deepcopy(args["offer"])
        premise_off.update(kind="PUBLIC_PREMISE", payload=fp, projection_ref=w.compute_record_ref("FactProposal", fp))
        ok_prem = w.evaluate_seam_boundary_request(operation="READ", **{**args, "offer": premise_off})
        check(ok_prem["disposition"] == "ACCEPTED_REPLAY_ONLY", f"valid PUBLIC_PREMISE rejected: {ok_prem}")
        bad_prem = deepcopy(premise_off)
        bad_prem["evidence"][0]["expiry"] = bad_prem["cut"]["as_of"] - 1
        denied_prem = w.evaluate_seam_boundary_request(operation="READ", **{**args, "offer": bad_prem})
        check(denied_prem["disposition"] == "DENIED", f"expired PUBLIC_PREMISE admitted: {denied_prem}")

        # 2. D8_REQUEST Offer kind
        d8_off = r.d8_template(world)
        ok_d8 = w.evaluate_seam_boundary_request(operation="READ", **{**args, "offer": d8_off})
        check(ok_d8["disposition"] == "ACCEPTED_REPLAY_ONLY", f"valid D8_REQUEST rejected: {ok_d8}")
        bad_d8 = deepcopy(d8_off)
        bad_d8["evidence"][0]["consumer_id"] = "FOREIGN_CONSUMER"
        denied_d8 = w.evaluate_seam_boundary_request(operation="READ", **{**args, "offer": bad_d8})
        check(denied_d8["disposition"] == "DENIED", f"foreign-consumer D8_REQUEST admitted: {denied_d8}")
        return

    # d8_release_preserves_independent_custodian_boundary
    d8_req = r.d8_template(world)
    rel_payload = {
        k: h(k)
        for k in ("custodian_release_ref", "stratum_ref", "denominator_ref", "missingness_policy_ref", "disclosure_proof_ref")
    }
    rel_payload.update(
        request_ref=d8_req["projection_ref"],
        cells=[{"category_id": "c1", "mass": [3, 4], "uncertainty_ref": h("u")}],
    )
    d8_rel = deepcopy(d8_req)
    d8_rel.update(kind="D8_RELEASE", payload=rel_payload, projection_ref=w.compute_record_ref("D8Release", rel_payload))
    with pytest.raises(r.WIRE, match="D8_RELEASE_RESTRICTED_TO_INDEPENDENT_CUSTODIAN"):
        w.evaluate_seam_boundary_request(operation="READ", **{**args, "offer": d8_rel})


@pytest.mark.parametrize(
    "d05_case",
    [
        "same_epoch_active_deny_removal_rejected_across_save_and_read",
        "epoch_advancement_combined_with_historical_record_deletion_rejected",
        "historical_grant_substitution_rejected",
        "historical_epoch1_deny_preserved_without_vetoing_legitimate_epoch2_allow",
        "concurrent_and_sequential_handles_enforce_monotonic_registry_history",
    ],
)
def test_R2E_D05_controls(world, d05_case):
    d, st = r.persist(world)
    snap0 = st.load_g0b_registry()

    if d05_case == "same_epoch_active_deny_removal_rejected_across_save_and_read":
        world.g.add_record(r.grant(grant_id="deny_now", decision="DENY"))
        st.save_g0b_registry(world.g)
        with pytest.raises(r.DENIED, match="DROP_REVOCATION_OR_RECORD"):
            st.save_g0b_registry(snap0)
        for warm in (True, False):
            with pytest.raises(r.DENIED, match="DROP_REVOCATION_OR_RECORD"):
                st.read_decision(d.decision_ref, g0b_registry=snap0, prefer_warm_cache=warm)
        return

    if d05_case == "epoch_advancement_combined_with_historical_record_deletion_rejected":
        world.g.add_record(r.grant(grant_id="deny_e1", decision="DENY"))
        st.save_g0b_registry(world.g)
        snap0.advance_epoch(2)
        snap0.add_record(r.grant(grant_id="allow_e2", authority_epoch=2, decision="ALLOW"))
        with pytest.raises(r.DENIED, match="DROP_REVOCATION_OR_RECORD"):
            st.save_g0b_registry(snap0)
        return

    if d05_case == "historical_grant_substitution_rejected":
        substituted = deepcopy(snap0)
        substituted.records = [replace(rec, valid_to=2099) for rec in substituted.records]
        with pytest.raises(r.DENIED, match="DROP_REVOCATION_OR_RECORD"):
            st.save_g0b_registry(substituted)
        with pytest.raises(r.DENIED, match="DROP_REVOCATION_OR_RECORD"):
            st.read_decision(d.decision_ref, g0b_registry=substituted)
        return

    if d05_case == "historical_epoch1_deny_preserved_without_vetoing_legitimate_epoch2_allow":
        world.g.add_record(r.grant(grant_id="deny_e1", authority_epoch=1, decision="DENY"))
        st.save_g0b_registry(world.g)
        world.g.advance_epoch(2)
        world.g.add_record(r.grant(grant_id="allow_e2", authority_epoch=2, decision="ALLOW"))
        st.save_g0b_registry(world.g)
        loaded = st.load_g0b_registry()
        check(
            any(rec.grant_id == "deny_e1" and rec.decision == "DENY" for rec in loaded.records),
            "historical epoch-1 DENY lost after epoch advancement",
        )
        res = loaded.validate_use(
            recipient_id=r.USER,
            consumer_id=r.WHO,
            operation=r.OP,
            data_ref=r.RELEASE,
            query_time=2006,
            expected_plan_sha256=r.PLAN,
            requested_epoch=2,
        )
        check(res["disposition"] == "ALLOWED", f"historical epoch-1 DENY vetoed active epoch-2 ALLOW: {res}")
        return

    # concurrent_and_sequential_handles_enforce_monotonic_registry_history
    h1 = n.VersionedPYATDecisionStore(st.store_dir)
    h2 = n.VersionedPYATDecisionStore(st.store_dir)
    reg_with_deny = h1.load_g0b_registry()
    reg_with_deny.add_record(r.grant(grant_id="handle1_deny", decision="DENY"))
    stale_h2 = h2.load_g0b_registry()
    h1.save_g0b_registry(reg_with_deny)

    barrier = Barrier(2)

    def attempt_stale():
        barrier.wait(timeout=10)
        try:
            h2.save_g0b_registry(stale_h2)
            return "OVERWROTE"
        except r.DENIED:
            return "BLOCKED"

    def read_current():
        barrier.wait(timeout=10)
        try:
            h1.read_decision(d.decision_ref, prefer_warm_cache=False)
            return "SERVED"
        except r.DENIED:
            return "DENIED"

    with ThreadPoolExecutor(2) as pool:
        f1, f2 = pool.submit(attempt_stale), pool.submit(read_current)
        check(f1.result() == "BLOCKED" and f2.result() == "DENIED", f"unexpected handle race: {(f1.result(), f2.result())}")


@pytest.mark.parametrize(
    "d06_case",
    [
        "exact_cas_closure_with_multiple_unrelated_n9_n10e_withheld_and_unapproved_offers_no_attach",
        "exact_cas_closure_with_attached_offer_and_two_hop_public_links_and_cold_reopen",
        "idempotent_repersist_and_unrelated_writes_do_not_pollute_cas_closure",
        "cross_decision_shared_store_selective_invalidation_preserves_sibling_cold_reopen",
        "missing_or_corrupted_required_cas_body_blocks_warm_disk_and_cold_reopen",
    ],
)
def test_R2E_D06_controls(world, d06_case):
    a1, e1, d1 = b.case(world)
    # Populate shared TypedWireStore with unrelated N9, unrelated N10E, withheld private Scope, and unapproved Offer
    _ = r.serve(world, relation_changer={"c": "unrelated_n9_changer"})
    _ = r.empirical(world, q=n.SRC04_C8_Q_Q103_UNARY)
    world.store.put("Scope", dict(r.cut_scope()[1], population_ref=h("withheld_secret")), private_withheld=True)
    bad_off = deepcopy(r.public(world))
    bad_off["scope"]["population_ref"] = h("unapproved_pop")
    world.store.put("Offer", bad_off)

    st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d06_ctrl"))

    if d06_case == "exact_cas_closure_with_multiple_unrelated_n9_n10e_withheld_and_unapproved_offers_no_attach":
        env = save_decision(world, st, d1, offer=None)
        expected = {d1.decision_ref, d1.n9_ref, d1.n10e_ref, d1.request_ref, d1.walkback_ref}
        observed = {p.stem.split("__", 1)[1] for p in st.cas_dir.glob("*.json")}
        check(observed == expected, f"CAS closure mismatch (no offer): {observed ^ expected}")
        cold = n.cold_reopen_decision_in_subprocess(
            store_dir=st.store_dir, decision_ref=d1.decision_ref, expected_plan_sha256=r.PLAN
        )
        check(cold["returncode"] == 0 and cold["envelope"] == env, f"cold reopen failed on minimized CAS: {cold}")
        return

    if d06_case == "exact_cas_closure_with_attached_offer_and_two_hop_public_links_and_cold_reopen":
        off = deepcopy(r.public(world))
        hop2 = world.store.put("Scope", dict(off["scope"], population_ref=h("public_hop2")))
        hop1 = world.store.put("Scope", dict(off["scope"], population_ref=hop2))
        off["evidence"][0]["source_ref"] = hop1
        env = save_decision(world, st, d1, offer=off)
        expected = {
            d1.decision_ref,
            d1.n9_ref,
            d1.n10e_ref,
            d1.request_ref,
            d1.walkback_ref,
            env["offer_ref"],
            off["payload"]["walkback_ref"],
            hop1,
            hop2,
        }
        observed = {p.stem.split("__", 1)[1] for p in st.cas_dir.glob("*.json")}
        check(observed == expected, f"CAS closure mismatch (with 2-hop offer): {observed ^ expected}")
        cold = n.cold_reopen_decision_in_subprocess(
            store_dir=st.store_dir, decision_ref=d1.decision_ref, expected_plan_sha256=r.PLAN
        )
        check(cold["returncode"] == 0 and cold["envelope"] == env, f"cold reopen failed with 2-hop offer: {cold}")
        return

    if d06_case == "idempotent_repersist_and_unrelated_writes_do_not_pollute_cas_closure":
        env1 = save_decision(world, st, d1, offer=None)
        st.write_unrelated_record("scratch_note", {"note": "harmless"})
        world.store.put("Scope", dict(r.cut_scope()[1], population_ref=h("later_withheld")), private_withheld=True)
        env2 = save_decision(world, st, d1, offer=None)
        check(env1 == env2, "idempotent repersist drifted")
        expected = {d1.decision_ref, d1.n9_ref, d1.n10e_ref, d1.request_ref, d1.walkback_ref}
        observed = {p.stem.split("__", 1)[1] for p in st.cas_dir.glob("*.json")}
        check(observed == expected, f"subsequent unrelated writes polluted CAS: {observed ^ expected}")
        return

    if d06_case == "cross_decision_shared_store_selective_invalidation_preserves_sibling_cold_reopen":
        d2 = r.join(world, a1, e1, subject_ref=h("distinct_subject_2"))
        save_decision(world, st, d1, offer=None, label="v1")
        env2 = save_decision(world, st, d2, offer=None, label="v2")
        inv = st.invalidate_dependency_and_descendants(d1.request_ref)
        check(
            d1.decision_ref in inv["transitive_invalidated_refs"]
            and d2.decision_ref in inv["unaffected_persisted_decisions"],
            f"cross-decision selective invalidation error: {inv}",
        )
        with pytest.raises(r.HELD):
            st.read_decision(d1.decision_ref)
        check(st.read_decision(d2.decision_ref, prefer_warm_cache=False)["envelope"] == env2, "sibling d2 disk read lost")
        cold2 = n.cold_reopen_decision_in_subprocess(
            store_dir=st.store_dir, decision_ref=d2.decision_ref, expected_plan_sha256=r.PLAN
        )
        check(cold2["returncode"] == 0 and cold2["envelope"] == env2, f"sibling d2 cold reopen failed: {cold2}")
        return

    # missing_or_corrupted_required_cas_body_blocks_warm_disk_and_cold_reopen
    save_decision(world, st, d1, offer=None)
    req_cas = st.cas_dir.joinpath(f"Request__{d1.request_ref}.json")
    req_cas.unlink()
    for warm in (True, False):
        with pytest.raises(BLOCK):
            st.read_decision(d1.decision_ref, prefer_warm_cache=warm)
    cold = n.cold_reopen_decision_in_subprocess(
        store_dir=st.store_dir, decision_ref=d1.decision_ref, expected_plan_sha256=r.PLAN
    )
    check(cold["returncode"] != 0, f"cold reopen succeeded despite missing Request CAS body: {cold}")


# ============================================================================
# Section 2: Fresh Round-2e Fifth-Order Adverse Witnesses on R5 (8 cases across E01..E04)
# ============================================================================

# E01 (D01 x Source Withdrawal): Post-issuance N9WorldService.withdraw_source
# leaves wire_store._issued_n9 intact, allowing withdrawn-source evaluations and
# public offers to publish and serve across warm, disk, and cold subprocess reopen.
@pytest.mark.parametrize(
    "withdrawal_seam",
    [
        "persist_and_cold_reopen_after_source_withdrawal",
        "export_public_seam_offer_after_source_withdrawal",
    ],
)
def test_E01_withdrawn_n9_cannot_persist_or_project_public_offer(world, withdrawal_seam):
    a = r.serve(world, f6_bundle=r.generated_composition())
    e = r.empirical(world)
    d = r.join(world, a, e)
    check(d.selected_option_id == r.CREDIT, "positive pre-withdrawal baseline failed")

    # Withdraw source_A on N9WorldService BEFORE publication or public offer projection.
    w_receipt = world.svc.withdraw_source("source_A")
    check(a.n9_ref in w_receipt["invalidated_n9_refs"], "withdraw_source failed to mark N9 invalidated")
    with pytest.raises(r.HELD):
        r.join(world, a, e)

    if withdrawal_seam == "export_public_seam_offer_after_source_withdrawal":
        b.expect_hold(
            lambda: n.export_public_seam_offer_from_n9_and_alternative(
                wire_store=world.store,
                n9_bundle=a,
                public_alternative_option_id=r.CREDIT,
                public_alternative_status="FACILITATED",
                domain="D3",
            ),
            "export_public_seam_offer_from_n9_and_alternative projected a public Offer from a withdrawn-source N9",
        )
        return

    st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e01_withdrawn_persist"))
    try:
        save_decision(world, st, d)
        warm = st.read_decision(d.decision_ref, prefer_warm_cache=True)
        disk = st.read_decision(d.decision_ref, prefer_warm_cache=False)
        cold = n.cold_reopen_decision_in_subprocess(
            store_dir=st.store_dir, decision_ref=d.decision_ref, expected_plan_sha256=r.PLAN
        )
    except BLOCK:
        return
    check(
        False,
        f"Decision depending on withdrawn F6 source_A (invalidated N9 {a.n9_ref}) persisted via lingering "
        f"wire_store._issued_n9 and served across warm ({warm['read_source']}), disk ({disk['read_source']}), "
        f"and cold subprocess reopen (returncode={cold['returncode']})",
    )


# E02 (D05 x Root-of-Trust): G0bAuthorityRegistry.extends(old) checks epoch,
# revocations, and records, but omits trusted_issuers root-of-trust invariance/monotonicity,
# allowing an untrusted issuer to be injected into g0b_registry.json on disk.
@pytest.mark.parametrize(
    "trust_vector",
    [
        "save_g0b_registry_with_injected_rogue_issuer",
        "persist_and_cold_reopen_with_injected_rogue_issuer_at_ungranted_epoch",
    ],
)
def test_E02_g0b_registry_extends_cannot_inject_untrusted_issuers(world, trust_vector):
    _, st = r.persist(world)
    # Legitimate owner advances epoch to 2 without granting epoch-2 ALLOW yet.
    world.g.advance_epoch(2)
    st.save_g0b_registry(world.g)
    saved = st.load_g0b_registry()
    with pytest.raises(r.DENIED):
        saved.validate_use(
            recipient_id=r.USER,
            consumer_id=r.WHO,
            operation=r.OP,
            data_ref=r.RELEASE,
            query_time=2006,
            expected_plan_sha256=r.PLAN,
            requested_epoch=2,
        )

    rogue_reg = deepcopy(saved)
    rogue_reg.trusted_issuers = saved.trusted_issuers | frozenset({"rogue_untrusted_issuer"})
    rogue_reg.add_record(
        r.grant(grant_id="forged_epoch2_allow", issuer_id="rogue_untrusted_issuer", authority_epoch=2, decision="ALLOW")
    )

    if trust_vector == "save_g0b_registry_with_injected_rogue_issuer":
        try:
            st.save_g0b_registry(rogue_reg)
            reloaded = st.load_g0b_registry()
        except BLOCK:
            return
        check(
            "rogue_untrusted_issuer" not in reloaded.trusted_issuers,
            f"save_g0b_registry accepted expanded trusted_issuers injecting 'rogue_untrusted_issuer': {reloaded.trusted_issuers}",
        )
        return

    # persist_and_cold_reopen_with_injected_rogue_issuer_at_ungranted_epoch
    rogue_store = w.TypedWireStore()
    rogue_svc = n.N9WorldService(
        external_archive_root=world.tmp.joinpath("rogue_gen"),
        wire_store=rogue_store,
        g0b_registry=rogue_reg,
        registered_editions={(r.WORLD, "C3E"): h("edition")},
    )
    pos = n.build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
    fact = rogue_svc.register_issued_position(pos)
    a_r = rogue_svc.serve_n9(**{**world.args, "position_candidate": fact, "position_input_for_replay": pos})
    e_r = r.empirical(world, wire_store=rogue_store, g0b_registry=rogue_reg)
    d_r = n.evaluate_n10w_world_conditioned_decision(
        wire_store=rogue_store,
        n9_service=rogue_svc,
        n9_bundle=a_r,
        n10e_bundle=e_r,
        subject_ref=h("rogue_subject"),
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=(),
        axis_owner_registry=n.LazyAxisOwnerRegistry({}),
        consumer_id=r.WHO,
        use_code=r.OP,
        plan_sha256=r.PLAN,
        policy_ref=h("policy"),
        authority_epoch=2,
    )
    try:
        st.persist_evaluation(
            version_label="v_rogue_epoch2",
            bundle=d_r,
            wire_store=rogue_store,
            g0b_registry=rogue_reg,
            recipient_id=r.USER,
            data_refs_to_recheck=(r.WORLD, r.RELEASE),
        )
        cold = n.cold_reopen_decision_in_subprocess(
            store_dir=st.store_dir, decision_ref=d_r.decision_ref, expected_plan_sha256=r.PLAN
        )
    except BLOCK:
        return
    check(
        False,
        f"persist_evaluation overwrote owner g0b_registry.json with injected 'rogue_untrusted_issuer' and served "
        f"unauthorized epoch-2 decision across cold subprocess reopen (returncode={cold['returncode']})",
    )


# E03 (D03/D06 x Public/Private Confidentiality):
#   (a) Pure API: serve_n10e_conditional_slice puts private N10E with private_withheld=False,
#       and _offer_closure permits public Offer links of kind 'N10E', publishing private N10E
#       inside public Offer links and accepting it on SEAM READ + cold subprocess reopen.
#   (b) Reopen loss of _withheld_private_refs: read_decision reconstructs public_store = TypedWireStore()
#       with empty _withheld_private_refs, accepting re-encoded public Offers that link directly to
#       private Decision and Request bodies in cas_dir.
@pytest.mark.parametrize(
    "confidentiality_seam",
    [
        "pure_api_public_offer_links_private_n10e_record",
        "reopen_public_store_drops_withheld_flags_on_private_decision_and_request",
    ],
)
def test_E03_public_offer_cannot_link_private_pyat_records(world, confidentiality_seam):
    _, e, d = b.case(world)

    if confidentiality_seam == "pure_api_public_offer_links_private_n10e_record":
        off = deepcopy(r.public(world))
        off["evidence"][0]["source_ref"] = e.n10e_ref
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e03_api_n10e"))
        try:
            save_decision(world, st, d, offer=off)
            seam = w.evaluate_seam_boundary_request(operation="READ", **{**r.boundary(world), "offer": off})
            cold = n.cold_reopen_decision_in_subprocess(
                store_dir=st.store_dir, decision_ref=d.decision_ref, expected_plan_sha256=r.PLAN
            )
        except BLOCK:
            return
        check(
            False,
            f"Pure API public Offer linking directly to private N10E ({e.n10e_ref}) passed persist_evaluation, "
            f"SEAM READ ({seam['disposition']}), and cold reopen (returncode={cold['returncode']})",
        )
        return

    # Confirm in-memory TypedWireStore rightly blocks linking Offer to private Decision (d.decision_ref):
    off_priv = deepcopy(r.public(world))
    off_priv["evidence"][0]["source_ref"] = d.decision_ref
    with pytest.raises(w.WireReverseEdgeError):
        w.validate_offer(off_priv, store=world.store)

    # Persist valid public Offer, then consistently re-encode local Offer to link private Decision & Request
    # (same threat model as test_R5_additional_controls.py::test_reopen_semantics_survive_consistent_local_reencoding).
    st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e03_reopen_withheld"))
    env = save_decision(world, st, d, offer=r.public(world))
    off_priv["dependencies"].append(
        {"kind": "PRIVATE_REQUEST_LEAK", "ref": d.request_ref, "version": "1.0.0",
         "scope_ref": w.compute_record_ref("Scope", off_priv["scope"]), "epoch": 1}
    )
    ptr = w.compute_record_ref("Offer", off_priv)
    st.cas_dir.joinpath(f"Offer__{ptr}.json").write_bytes(w.canonical_wire_bytes(off_priv))
    env["offer_ref"] = ptr
    for p in st.decisions_dir.glob("*.json"):
        p.write_bytes(w.canonical_wire_bytes(env))
    bp = st.issuances_dir.joinpath(f"{d.decision_ref}.json")
    leaked_links = {
        off_priv["payload"]["walkback_ref"]: "Walkback",
        d.decision_ref: "Decision",
        d.n9_ref: "N9",
        d.n10e_ref: "N10E",
        d.request_ref: "Request",
    }
    bp.write_bytes(w.canonical_wire_bytes({"envelope_sha256": n._sha256_json(env), "offer_links": leaked_links}))
    try:
        disk = st.read_decision(d.decision_ref, prefer_warm_cache=False)
        cold = n.cold_reopen_decision_in_subprocess(
            store_dir=st.store_dir, decision_ref=d.decision_ref, expected_plan_sha256=r.PLAN
        )
    except BLOCK:
        return
    check(
        False,
        f"Reopen reconstructed public_store without _withheld_private_refs and accepted public Offer linking private "
        f"Decision + Request + N10E on disk ({disk['read_source']}) and cold subprocess (returncode={cold['returncode']})",
    )


# E04 (D02 x ExactRef Content-Hash Aliasing):
# Both compose_f6_heterogeneous_sources and _check_f6_source_identities compare ExactRef
# tuples (kind, object_id, content_hash) instead of content_hash, allowing identical 64-hex
# release_ref.content_hash and identical source_universe_ref.content_hash to self-pool under
# aliased object_id strings.
@pytest.mark.parametrize(
    "f6_layer",
    [
        "producer_compose_f6_aliased_object_id_same_content_hash",
        "consumer_serve_n9_rehashed_aliased_object_id_same_content_hash",
    ],
)
def test_E04_f6_same_content_hash_self_pooling_rejected(world, f6_layer):
    base = r.generated_composition()["composition"]
    left_rel = base["left_source"]["release_ref"]
    left_uni = base["left_source"]["source_universe_ref"]

    if f6_layer == "producer_compose_f6_aliased_object_id_same_content_hash":
        s1 = f6mod.F6SourceContribution(
            source_id="SRC_ALIAS_1",
            survey="SAME_SURVEY",
            proposition_name="PROP_1",
            release_ref=n.ExactRef(left_rel["kind"], "REL_LABEL_1", left_rel["content_hash"]),
            source_universe_ref=n.ExactRef(left_uni["kind"], "UNI_LABEL_1", left_uni["content_hash"]),
            target_population="test",
            territory_iso3="BHR",
            period="2006",
            unit="PROBABILITY",
            frame_description="same_frame",
            eligible_raw_n=10,
            event_raw_n=7,
            correspondence_warrant="synthetic",
        )
        s2 = f6mod.F6SourceContribution(
            source_id="SRC_ALIAS_2",
            survey="SAME_SURVEY",
            proposition_name="PROP_2",
            release_ref=n.ExactRef(left_rel["kind"], "REL_LABEL_2", left_rel["content_hash"]),
            source_universe_ref=n.ExactRef(left_uni["kind"], "UNI_LABEL_2", left_uni["content_hash"]),
            target_population="test",
            territory_iso3="BHR",
            period="2006",
            unit="PROBABILITY",
            frame_description="same_frame",
            eligible_raw_n=10,
            event_raw_n=6,
            correspondence_warrant="synthetic",
        )
        try:
            pooled = f6mod.compose_f6_heterogeneous_sources(
                s1,
                s2,
                target_construct="self_pooled_pair",
                common_target_population="test",
                common_territory_iso3="BHR",
                common_period="2006",
                common_unit="PROBABILITY",
                common_target_warrant="synthetic",
                covered_subprobability=Fraction(3, 4),
                stratum_overlap_state="COMMON_COVERED_SUBPOPULATION_WITH_UNCOVERED_RESIDUAL",
            )
        except f6mod.F6CompositionError as exc:
            check(
                str(exc) == "SAME_SOURCE_UNIVERSE_MUST_USE_NATIVE_C11_RESPONDENT_JOINT",
                f"Unexpected F6 rejection reason: {exc}",
            )
            return
        check(
            False,
            f"compose_f6_heterogeneous_sources self-pooled identical 64-hex release & universe content_hash "
            f"({left_rel['content_hash'][:16]}...) under aliased object_id -> state={pooled['state']}",
        )
        return

    forged_comp = deepcopy(base)
    forged_comp["right_source"]["release_ref"] = {
        **left_rel,
        "object_id": left_rel["object_id"] + "_ALIASED_LABEL",
    }
    forged_comp["right_source"]["source_universe_ref"] = {
        **left_uni,
        "object_id": left_uni["object_id"] + "_ALIASED_LABEL",
    }
    forged_comp = rehash_f6(forged_comp)
    b.expect_hold(
        lambda: r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": forged_comp}),
        "N9WorldService.serve_n9 accepted F6 composition self-pooling identical 64-hex release_ref & source_universe_ref content_hash",
    )
