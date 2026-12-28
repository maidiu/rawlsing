"""Independent C3 Round-2d adversarial review of R4 (authored by Carbon; zero runtime edits to R4).

Run from the immutable flat R4 tree without modifying R4:
    PYTHONHASHSEED=5  python3 -B    -m pytest -p no:cacheprovider -q /path/to/test_REVIEWER_CARBON_C3_ROUND2D_ORDER5_R4.py
    PYTHONHASHSEED=89 python3 -B -O -m pytest -p no:cacheprovider -q /path/to/test_REVIEWER_CARBON_C3_ROUND2D_ORDER5_R4.py

All assertions use explicit check() guards (zero ast.Assert) so -O strips nothing.
Synthetic generated fixtures only; zero external paths, zero live respondent data, zero runtime monkeypatching.
"""
from __future__ import annotations

import ast
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import pytest

import test_REVIEWER_B_C3_ROUND2_ORDER5 as r
import test_REVIEWER_B_C3_ROUND2B_ORDER5 as b
from rawlsing_next.pre553_empirical_objects import semantic_hash

n, w, h, world = b.n, b.w, b.h, b.world
BLOCK = b.BLOCK


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def save_decision(t, store, bundle, offer=None, label="v1", refs=(r.WORLD, r.RELEASE)):
    return store.persist_evaluation(
        version_label=label,
        bundle=bundle,
        wire_store=t.store,
        g0b_registry=t.g,
        recipient_id=r.USER,
        data_refs_to_recheck=refs,
        public_offer=offer,
    )


def rehash_f6(comp: dict) -> dict:
    updated = deepcopy(comp)
    updated["composition_hash"] = semantic_hash({k: v for k, v in updated.items() if k != "composition_hash"})
    return updated


# ============================================================================
# D00: Positive Controls on Immutable R4 (6 cases — must all PASS)
# ============================================================================
@pytest.mark.parametrize(
    "control",
    [
        "valid_n9_n10e_join",
        "valid_f6_distinct_sources_and_universes",
        "valid_facilitated_public_offer_persistence_and_cold_reopen",
        "valid_seam_boundary_read_and_write_rejection",
        "valid_g0b_active_deny_enforced_when_registry_current",
        "valid_ast_zero_assert_div_float_purity",
    ],
)
def test_D00_positive_r4_controls(world, control):
    if control == "valid_n9_n10e_join":
        _, _, d = b.case(world)
        check(d.selected_option_id == r.CREDIT and d.option_statuses[r.CREDIT] == "FACILITATED", "baseline join failed")
        return

    if control == "valid_f6_distinct_sources_and_universes":
        f6_ok = r.generated_composition()
        a = r.serve(world, f6_bundle=f6_ok)
        e = r.empirical(world)
        d = r.join(world, a, e)
        check(d.selected_option_id == r.CREDIT, "distinct-source F6 join failed")
        return

    if control == "valid_facilitated_public_offer_persistence_and_cold_reopen":
        _, _, d = b.case(world)
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d00_decisions"))
        off = r.public(world)
        env = save_decision(world, st, d, offer=off)
        cold = n.cold_reopen_decision_in_subprocess(
            store_dir=st.store_dir, decision_ref=d.decision_ref, expected_plan_sha256=r.PLAN
        )
        check(cold["returncode"] == 0 and cold["envelope"] == env, f"cold reopen failed: {cold}")
        return

    if control == "valid_seam_boundary_read_and_write_rejection":
        args = r.boundary(world)
        rd = w.evaluate_seam_boundary_request(operation="READ", **args)
        wr = w.evaluate_seam_boundary_request(operation="WRITE", **args)
        check(rd["disposition"] == "ACCEPTED_REPLAY_ONLY" and rd["effect_count"] == 0, f"bad read: {rd}")
        check(wr["disposition"] == "REJECTED" and wr["effect_count"] == 0, f"bad write: {wr}")
        return

    if control == "valid_g0b_active_deny_enforced_when_registry_current":
        d, st = r.persist(world)
        world.g.add_record(r.grant(grant_id="d00_active_deny", decision="DENY"))
        st.save_g0b_registry(world.g)
        with pytest.raises(r.DENIED):
            st.read_decision(d.decision_ref, prefer_warm_cache=False)
        return

    for mod_name in (
        "PYAT_C1_CONVERGENCE_GATE.py",
        "PYAT_F7_HISTORICAL_CHANGE.py",
        "PYAT_N9_N10W_WORLD_SERVICE.py",
        "PYAT_SEAM_PROPOSED_WIRE_V1.py",
    ):
        mod_path = Path(n.__file__).resolve().parent.joinpath(mod_name)
        tree = ast.parse(mod_path.read_text(encoding="utf-8"), filename=mod_name)
        asserts = sum(isinstance(node, ast.Assert) for node in ast.walk(tree))
        divs = sum(isinstance(node, ast.Div) for node in ast.walk(tree))
        floats = sum(isinstance(node, ast.Constant) and type(node.value) is float for node in ast.walk(tree))
        check(asserts == 0 and divs == 0 and floats == 0, f"{mod_name} purity drift: {(asserts, divs, floats)}")


# ============================================================================
# D01: Decisive Counterexample — Unissued N9 store.put() bypasses serve_n9
#      issuance, registered_editions, and F6 validation (missing N9 twin of F11)
# ============================================================================
@pytest.mark.parametrize(
    "vector",
    [
        "foreign_wire_store_unissued_n9",
        "unregistered_world_edition_forged_n9_persists_and_cold_reopens",
        "forged_f6_unmapped_foreign_inverted_bounds_n9",
    ],
)
def test_D01_unissued_n9_store_put_rejected(world, vector):
    e = r.empirical(world)

    if vector == "foreign_wire_store_unissued_n9":
        other_store = w.TypedWireStore()
        other_svc = n.N9WorldService(
            external_archive_root=world.tmp.joinpath("other_gen"),
            wire_store=other_store,
            g0b_registry=world.g,
            registered_editions={(r.WORLD, "C3E"): h("edition")},
        )
        pos = n.build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
        fact = other_svc.register_issued_position(pos)
        # Register position hash on world.svc too, isolating N9 wire_store issuance itself (exact twin of F11).
        world.svc.register_issued_position(pos)
        other_a = other_svc.serve_n9(**{**world.args, "position_candidate": fact, "position_input_for_replay": pos})
        check(world.store.put("N9", other_a.n9_record) == other_a.n9_ref, "N9 wire hash changed")
        b.expect_hold(
            lambda: r.join(world, other_a, e),
            "N9 put() into serving TypedWireStore without serve_n9 issuance in that store was accepted by N10W",
        )
        return

    a = r.serve(world)
    if vector == "unregistered_world_edition_forged_n9_persists_and_cold_reopens":
        bad_cut = dict(a.n9_record["cut"], edition="UNREGISTERED_FAKE_EDITION")
        with pytest.raises(r.HELD):
            r.serve(world, cut=bad_cut)
        forged_rec = deepcopy(a.n9_record)
        forged_rec["cut"] = bad_cut
        forged_ref = world.store.put("N9", forged_rec)
        forged_a = replace(a, n9_ref=forged_ref, n9_record=forged_rec)
        try:
            d = r.join(world, forged_a, e)
            st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d01_forged_edition"))
            save_decision(world, st, d)
            cold = n.cold_reopen_decision_in_subprocess(
                store_dir=st.store_dir, decision_ref=d.decision_ref, expected_plan_sha256=r.PLAN
            )
        except BLOCK:
            return
        check(
            False,
            f"forged N9 with UNREGISTERED_FAKE_EDITION bypassed serve_n9, evaluated ({d.selected_option_id}), "
            f"persisted, and cold-reopened (returncode={cold['returncode']})",
        )
        return

    # forged_f6_unmapped_foreign_inverted_bounds_n9
    a_f6 = r.serve(world, f6_bundle=r.generated_composition())
    bad_f6 = deepcopy(a_f6.f6_composition)
    bad_f6["state"] = "HELD_UNMAPPED_COORDINATES"
    bad_f6["left_source"]["territory_iso3"] = "LBN"
    bad_f6["left_source"]["event_raw_n"] = 999
    bad_f6["identification_bounds"]["covered_stratum_A_AND_B"] = {
        "lower": {"numerator": 1, "denominator": 1},
        "upper": {"numerator": 0, "denominator": 1},
    }
    bad_f6 = rehash_f6(bad_f6)
    with pytest.raises(r.HELD):
        r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": bad_f6})
    old_f6_dig = [dep["ref"] for dep in a_f6.n9_record["dependencies"] if dep["kind"] == "F6_HETEROGENEOUS_COMPOSITION"][0]
    new_f6_dig = n._sha256_json({
        "f6_composition": dict(bad_f6),
        "f6_source_ids": sorted(["source_A", "common_B"]),
    })
    forged_rec = deepcopy(a_f6.n9_record)
    forged_rec["components"] = [new_f6_dig if c == old_f6_dig else c for c in forged_rec["components"]]
    for dep in forged_rec["dependencies"]:
        if dep["kind"] == "F6_HETEROGENEOUS_COMPOSITION":
            dep["ref"] = new_f6_dig
    forged_ref = world.store.put("N9", forged_rec)
    forged_a = replace(a_f6, n9_ref=forged_ref, n9_record=forged_rec, f6_composition=bad_f6)
    b.expect_hold(
        lambda: r.join(world, forged_a, e),
        "forged N9 carrying HELD_UNMAPPED_COORDINATES / LBN / 999>10 / inverted [1,0] F6 composition accepted by N10W",
    )


# ============================================================================
# D02: Decisive Counterexample — Rehashed F6 self-pools identical release_ref
#      or source_universe_ref under aliased source_id
# ============================================================================
@pytest.mark.parametrize(
    "self_pool_mode",
    [
        "duplicate_release_ref",
        "duplicate_source_universe_ref",
        "supplementary_contributor_duplicates_native_release_and_universe",
    ],
)
def test_D02_rehashed_f6_self_pooling_rejected(world, self_pool_mode):
    bundle = r.generated_composition()
    comp = deepcopy(bundle["composition"])
    left, right = comp["left_source"], comp["right_source"]

    if self_pool_mode == "duplicate_release_ref":
        right["release_ref"] = deepcopy(left["release_ref"])
    elif self_pool_mode == "duplicate_source_universe_ref":
        right["source_universe_ref"] = deepcopy(left["source_universe_ref"])
    else:
        # Supplementary contributor aliases source_id="aux" while duplicating left_source's release & universe.
        comp["source_contributions"] = [dict(deepcopy(left), source_id="aux")]

    bundle["composition"] = rehash_f6(comp)
    b.expect_hold(
        lambda: r.serve(world, f6_bundle=bundle),
        f"rehashed F6 admitted self-pooled sources ({self_pool_mode}) that PYAT_F6_CROSS_SOURCE_COMPOSITION forbids",
    )


# ============================================================================
# D03: Boundary Consistency — Contradictory PUBLIC_ALTERNATIVE Offer status
#      persisted alongside Decision under the same version and issuance
# ============================================================================
def test_D03_contradictory_public_offer_status_rejected_on_persist(world):
    e = r.empirical(world)
    denied_rights = {**world.args["rights_by_object"], "credit_line": r.right("credit_line", "DENIED")}
    a_prohib = r.serve(world, rights_by_object=denied_rights)
    d_prohib = r.join(world, a_prohib, e)
    check(d_prohib.option_statuses[r.CREDIT] == "PROHIBITED", f"expected PROHIBITED control, got {d_prohib.option_statuses}")

    # Build a syntactically valid PUBLIC_ALTERNATIVE Offer at the identical cut & scope claiming CREDIT is FACILITATED.
    contradictory_offer = n.export_public_seam_offer_from_n9_and_alternative(
        wire_store=world.store,
        n9_bundle=a_prohib,
        public_alternative_option_id=r.CREDIT,
        public_alternative_status="FACILITATED",
        domain="D3",
    )[1]
    st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d03_contradictory_offer"))
    b.expect_hold(
        lambda: save_decision(world, st, d_prohib, offer=contradictory_offer),
        "Decision with OPT_FORMAL_CREDIT_BUFFER=PROHIBITED published a PUBLIC_ALTERNATIVE Offer claiming FACILITATED",
    )


# ============================================================================
# D04: Boundary Consistency — offer_matches_request / seam READ / persist
#      admits expired or foreign-consumer / foreign-use Offer.evidence
# ============================================================================
@pytest.mark.parametrize(
    "tamper",
    [
        "expired_evidence_at_cut_as_of",
        "foreign_consumer_id_evidence",
        "foreign_use_code_evidence",
    ],
)
def test_D04_offer_evidence_grant_binding_enforced(world, tamper):
    args = r.boundary(world)
    ev = args["offer"]["evidence"][0]
    if tamper == "expired_evidence_at_cut_as_of":
        ev["expiry"] = args["offer"]["cut"]["as_of"] - 1
    elif tamper == "foreign_consumer_id_evidence":
        ev["consumer_id"] = "UNISSUED_FOREIGN_CONSUMER"
    else:
        ev["use_code"] = "UNISSUED_FOREIGN_USE"

    seam_out = w.evaluate_seam_boundary_request(operation="READ", **args)
    check(
        seam_out["disposition"] != "ACCEPTED_REPLAY_ONLY",
        f"evaluate_seam_boundary_request READ accepted Offer with {tamper}: {seam_out}",
    )


# ============================================================================
# D05: Decisive Counterexample — Stale G0bAuthorityRegistry snapshot drops
#      recorded active-epoch DENY grants and restores denied reads
# ============================================================================
@pytest.mark.parametrize(
    "replay_mode",
    [
        "save_stale_registry_overwrites_active_deny",
        "read_decision_with_stale_registry_bypasses_saved_deny",
    ],
)
def test_D05_stale_g0b_registry_cannot_drop_recorded_deny(world, replay_mode):
    d, st = r.persist(world)
    stale = st.load_g0b_registry()

    # Record and persist an active-epoch DENY grant (same epoch=1, revoked_data_refs still empty).
    world.g.add_record(r.grant(grant_id="active_epoch_deny", decision="DENY"))
    st.save_g0b_registry(world.g)
    with pytest.raises(r.DENIED):
        st.read_decision(d.decision_ref, prefer_warm_cache=False)

    if replay_mode == "save_stale_registry_overwrites_active_deny":
        try:
            st.save_g0b_registry(stale)
            restored = st.read_decision(d.decision_ref, prefer_warm_cache=False)
            cold = n.cold_reopen_decision_in_subprocess(
                store_dir=st.store_dir, decision_ref=d.decision_ref, expected_plan_sha256=r.PLAN
            )
        except BLOCK:
            return
        check(
            False,
            f"saving pre-denial G0bAuthorityRegistry silently erased active DENY and restored warm/disk/cold reads "
            f"(read_source={restored['read_source']}, cold_rc={cold['returncode']})",
        )
        return

    # read_decision_with_stale_registry_bypasses_saved_deny
    b.expect_hold(
        lambda: st.read_decision(d.decision_ref, g0b_registry=stale, prefer_warm_cache=False),
        "read_decision(..., g0b_registry=stale) bypassed persisted active-epoch DENY grant",
    )


# ============================================================================
# D06: Decisive Counterexample — persist_evaluation dumps unrelated
#      private_withheld=True and unapproved Offer records from wire_store
#      into persisted cas_dir on disk
# ============================================================================
@pytest.mark.parametrize(
    "leak_kind",
    [
        "unrelated_withheld_private_record_exported_to_cas_dir",
        "unreferenced_unapproved_offer_exported_when_public_offer_none",
    ],
)
def test_D06_unrelated_or_withheld_store_records_never_exported_to_cas(world, leak_kind):
    _, _, d = b.case(world)
    st = n.VersionedPYATDecisionStore(world.tmp.joinpath("d06_cas_leak"))

    if leak_kind == "unrelated_withheld_private_record_exported_to_cas_dir":
        secret_scope = dict(r.cut_scope()[1], population_ref=h("withheld-unrelated-adult-private-history"))
        secret_ref = world.store.put("Scope", secret_scope, private_withheld=True)
        save_decision(world, st, d, offer=None)
        leaked_file = st.cas_dir.joinpath(f"Scope__{secret_ref}.json")
        check(
            not leaked_file.exists(),
            f"persist_evaluation exported unrelated private_withheld=True record {leaked_file.name} to disk CAS",
        )
        return

    unapproved_offer = deepcopy(r.public(world))
    unapproved_offer["scope"]["population_ref"] = h("unapproved-foreign-population")
    unapproved_ref = world.store.put("Offer", unapproved_offer)
    save_decision(world, st, d, offer=None)
    leaked_offer = st.cas_dir.joinpath(f"Offer__{unapproved_ref}.json")
    check(
        not leaked_offer.exists(),
        f"persist_evaluation(..., public_offer=None) exported unapproved Offer {leaked_offer.name} to disk CAS",
    )
