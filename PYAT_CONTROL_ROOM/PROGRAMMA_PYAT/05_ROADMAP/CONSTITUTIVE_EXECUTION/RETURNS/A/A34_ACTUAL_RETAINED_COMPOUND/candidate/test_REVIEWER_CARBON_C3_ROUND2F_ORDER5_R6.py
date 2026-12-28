"""Independent C3 Round-2f adversarial review of immutable Order 5 R6 (authored by Carbon; zero runtime edits to R6).

Run from the immutable flat R6 tree without modifying R6:
    PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=5  python3 -B    -m pytest -p no:cacheprovider -q /path/to/test_REVIEWER_CARBON_C3_ROUND2F_ORDER5_R6.py
    PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=89 python3 -B -O -m pytest -p no:cacheprovider -q /path/to/test_REVIEWER_CARBON_C3_ROUND2F_ORDER5_R6.py

All assertions use explicit check() guards (zero ast.Assert) so -O strips nothing.
Synthetic generated fixtures only; zero external paths, zero live respondent data, zero runtime monkeypatching.

Structure:
  - 30 passing sixth-order verification controls covering E01..E04 and cross-order B/C/D invariants on R6.
  - 6 reproducible sixth-order P-class production counterexamples across 3 root-cause-distinct finding groups (F01..F03):
      * F01 (2 cases): Shared TypedWireStore / reconstructed N9WorldService split-brain on claim_sources and
        latched_withdrawn_sources fails to revoke prior N9 issuances on peer/reconstructed service withdrawal
        and allows reconstructed services sharing the store to reissue new active N9 claims from withdrawn sources.
      * F02 (2 cases): Inline private_withheld=True typed sub-records of an Offer (Evidence, Cut, Window,
        Dependency, Right) bypass validate_offer and live evaluate_seam_boundary_request READ/REPLAY_OFFER.
      * F03 (2 cases): PYAT_F6_CROSS_SOURCE_COMPOSITION F6SourceContribution / compose_f6_heterogeneous_sources
        omits whitespace-stripping / canonical token validation on ancestry_fingerprint, admitting whitespace-padded
        duplicate ancestry fingerprints and blank whitespace-only ancestry strings.
"""
from __future__ import annotations

import ast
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


def build_public_premise_offer(base_offer: dict, right_list: list[dict] | None = None) -> dict:
    fp = w.validate_fact_proposal({
        "object_id": "credit_buffer_terms",
        "version": 1,
        "kind_code": "INSTITUTIONAL_TERMS",
        "site_id": "BHR_SITE",
        "carrier_id": "PUBLIC_GAZETTE",
        "channel_ids": ["DOC_CHANNEL"],
        "quantities": [],
        "rights": [] if right_list is None else right_list,
        "expiry": 2010,
        "predecessor_event_refs": [],
    })
    out = deepcopy(base_offer)
    out.update(kind="PUBLIC_PREMISE", payload=fp, projection_ref=w.compute_record_ref("FactProposal", fp))
    return out


# ============================================================================
# Section 1: E01..E04 & Cross-Order B/C/D Controls (30 cases — all PASS on R6)
# ============================================================================
@pytest.mark.parametrize(
    "e01_ctrl",
    [
        "multiple_issuance_tuples_across_recipients_consumers_uses_plans_all_purged_on_withdraw",
        "repeated_and_overlapping_native_and_supplementary_withdrawals_preserve_unaffected_sibling",
        "withdrawal_between_issuance_and_n10w_consumption_blocks_join",
        "withdrawal_before_public_projection_and_persistence_blocks_both",
        "replayed_stale_issuance_tuple_after_withdrawal_still_blocked_by_tombstone",
        "reissue_of_identical_withdrawn_n9_digest_blocked",
        "historical_persisted_decision_obeys_explicit_store_invalidation_contract",
    ],
)
def test_R2F_E01_controls(world, e01_ctrl):
    e = r.empirical(world)

    if e01_ctrl == "multiple_issuance_tuples_across_recipients_consumers_uses_plans_all_purged_on_withdraw":
        a = r.serve(world, f6_bundle=r.generated_composition())
        world.store._issued_n9.update({
            (a.n9_ref, "RECIP_2", r.WHO, r.OP, r.PLAN),
            (a.n9_ref, r.USER, "CONS_2", r.OP, r.PLAN),
            (a.n9_ref, r.USER, r.WHO, "USE_2", r.PLAN),
            (a.n9_ref, r.USER, r.WHO, r.OP, h("plan-2")),
        })
        sibling = r.serve(world)
        world.svc.withdraw_source("source_A")
        check(
            not any(entry[0] == a.n9_ref for entry in world.store._issued_n9)
            and a.n9_ref in world.store._withdrawn_n9_refs,
            "withdrawal left an issuance tuple for withdrawn N9",
        )
        check(
            world.store.has_active_n9(sibling.n9_ref, r.USER, r.WHO, r.OP, r.PLAN),
            "unaffected sibling issuance lost",
        )
        return

    if e01_ctrl == "repeated_and_overlapping_native_and_supplementary_withdrawals_preserve_unaffected_sibling":
        f6_sup = r.generated_composition()
        f6_sup["composition"]["source_contributions"] = [r.generated_composition("sup_C", 5)["composition"]["left_source"]]
        f6_sup["composition"] = rehash_f6(f6_sup["composition"])
        a_sup = r.serve(world, f6_bundle=f6_sup)
        a_clean = r.serve(world, f6_bundle=r.generated_composition("clean_X", 4))
        # Withdraw supplementary contributor twice, then shared common_B
        world.svc.withdraw_source("sup_C")
        world.svc.withdraw_source("sup_C")
        check(not world.store.has_active_n9(a_sup.n9_ref, r.USER, r.WHO, r.OP, r.PLAN), "supplementary withdrawal missed")
        check(world.store.has_active_n9(a_clean.n9_ref, r.USER, r.WHO, r.OP, r.PLAN), "clean sibling prematurely revoked")
        world.svc.withdraw_source("common_B")
        check(not world.store.has_active_n9(a_clean.n9_ref, r.USER, r.WHO, r.OP, r.PLAN), "overlapping common_B withdrawal missed")
        return

    if e01_ctrl == "withdrawal_between_issuance_and_n10w_consumption_blocks_join":
        a = r.serve(world, f6_bundle=r.generated_composition())
        world.svc.withdraw_source("source_A")
        with pytest.raises(r.HELD):
            r.join(world, a, e)
        return

    if e01_ctrl == "withdrawal_before_public_projection_and_persistence_blocks_both":
        a = r.serve(world, f6_bundle=r.generated_composition())
        d = r.join(world, a, e)
        world.svc.withdraw_source("source_A")
        with pytest.raises(r.HELD, match="PUBLIC_OFFER_REQUIRES_ACTIVE_N9_ISSUANCE"):
            n.export_public_seam_offer_from_n9_and_alternative(
                wire_store=world.store, n9_bundle=a, public_alternative_option_id=r.CREDIT, public_alternative_status="FACILITATED", domain="D3"
            )
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e01_ctrl_st"))
        with pytest.raises(r.HELD, match="PERSIST_UNISSUED_N9_PARENT"):
            save_decision(world, st, d)
        return

    if e01_ctrl == "replayed_stale_issuance_tuple_after_withdrawal_still_blocked_by_tombstone":
        a = r.serve(world, f6_bundle=r.generated_composition())
        d = r.join(world, a, e)
        saved_tuples = set(world.store._issued_n9)
        world.svc.withdraw_source("source_A")
        world.store._issued_n9.update(saved_tuples)
        check(not world.store.has_active_n9(a.n9_ref, r.USER, r.WHO, r.OP, r.PLAN), "tombstone bypassed by tuple replay")
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e01_tomb"))
        with pytest.raises(r.HELD, match="PERSIST_UNISSUED_N9_PARENT"):
            save_decision(world, st, d)
        return

    if e01_ctrl == "reissue_of_identical_withdrawn_n9_digest_blocked":
        f6_b = r.generated_composition()
        a = r.serve(world, f6_bundle=f6_b)
        world.svc.withdraw_source("source_A")
        with pytest.raises(r.HELD):
            r.serve(world, f6_bundle=f6_b)
        check(a.n9_ref in world.store._withdrawn_n9_refs, "tombstone missing")
        return

    # historical_persisted_decision_obeys_explicit_store_invalidation_contract
    a = r.serve(world, f6_bundle=r.generated_composition())
    d = r.join(world, a, e)
    st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e01_hist"))
    env = save_decision(world, st, d)
    check(st.read_decision(d.decision_ref, prefer_warm_cache=False)["envelope"] == env, "historical persist failed")
    w_res = world.svc.withdraw_source("source_A")
    for inv_ref in w_res["invalidated_n9_refs"]:
        st.invalidate_dependency_and_descendants(inv_ref)
    for warm in (True, False):
        with pytest.raises(r.HELD):
            st.read_decision(d.decision_ref, prefer_warm_cache=warm)
    cold = n.cold_reopen_decision_in_subprocess(store_dir=st.store_dir, decision_ref=d.decision_ref, expected_plan_sha256=r.PLAN)
    check(cold["returncode"] != 0, f"invalidated historical decision survived cold reopen: {cold}")


@pytest.mark.parametrize(
    "e02_ctrl",
    [
        "direct_save_g0b_registry_blocks_issuer_expansion_with_or_without_new_grants",
        "persist_evaluation_blocks_issuer_expansion_and_epoch_advance_with_issuer_injection",
        "warm_disk_and_cold_reads_reject_caller_registry_issuer_expansion",
        "trusted_issuer_reduction_permitted_one_way_and_revokes_detrusted_issuer_authority_across_warm_disk_and_cold",
        "historical_records_deny_grants_revoked_refs_and_epoch_monotonicity_preserved",
        "concurrent_registry_publication_and_stale_snapshot_replay_serialized",
    ],
)
def test_R2F_E02_controls(world, e02_ctrl):
    if e02_ctrl == "direct_save_g0b_registry_blocks_issuer_expansion_with_or_without_new_grants":
        _, st = r.persist(world)
        base = st.load_g0b_registry()
        expanded_no_grant = deepcopy(base)
        expanded_no_grant.trusted_issuers = base.trusted_issuers | frozenset({"new_untrusted"})
        with pytest.raises(r.DENIED):
            st.save_g0b_registry(expanded_no_grant)
        expanded_with_grant = deepcopy(expanded_no_grant)
        expanded_with_grant.add_record(r.grant(grant_id="g_new", issuer_id="new_untrusted"))
        with pytest.raises(r.DENIED):
            st.save_g0b_registry(expanded_with_grant)
        return

    if e02_ctrl == "persist_evaluation_blocks_issuer_expansion_and_epoch_advance_with_issuer_injection":
        _, st = r.persist(world)
        base = st.load_g0b_registry()
        base.advance_epoch(2)
        st.save_g0b_registry(base)
        rogue = deepcopy(base)
        rogue.trusted_issuers = base.trusted_issuers | frozenset({"injected_issuer"})
        rogue.add_record(r.grant(grant_id="g_e2", issuer_id="injected_issuer", authority_epoch=2))
        r_store = w.TypedWireStore()
        r_svc = n.N9WorldService(
            external_archive_root=world.tmp.joinpath("e02_r"), wire_store=r_store, g0b_registry=rogue,
            registered_editions={(r.WORLD, "C3E"): h("edition")},
        )
        pos = n.build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
        fact = r_svc.register_issued_position(pos)
        a_r = r_svc.serve_n9(**{**world.args, "position_candidate": fact, "position_input_for_replay": pos})
        e_r = r.empirical(world, wire_store=r_store, g0b_registry=rogue)
        d_r = n.evaluate_n10w_world_conditioned_decision(
            wire_store=r_store, n9_service=r_svc, n9_bundle=a_r, n10e_bundle=e_r, subject_ref=h("s_r"),
            expected_roster_ref=None, actual_roster_ref=None, requested_axes=(),
            axis_owner_registry=n.LazyAxisOwnerRegistry({}), consumer_id=r.WHO, use_code=r.OP,
            plan_sha256=r.PLAN, policy_ref=h("p"), authority_epoch=2,
        )
        with pytest.raises(r.DENIED):
            st.persist_evaluation(
                version_label="v_rogue", bundle=d_r, wire_store=r_store, g0b_registry=rogue,
                recipient_id=r.USER, data_refs_to_recheck=(r.WORLD, r.RELEASE),
            )
        return

    if e02_ctrl == "warm_disk_and_cold_reads_reject_caller_registry_issuer_expansion":
        d, st = r.persist(world)
        expanded = st.load_g0b_registry()
        expanded.trusted_issuers = expanded.trusted_issuers | frozenset({"extra_issuer"})
        for warm in (True, False):
            with pytest.raises(r.DENIED):
                st.read_decision(d.decision_ref, g0b_registry=expanded, prefer_warm_cache=warm)
        return

    if e02_ctrl == "trusted_issuer_reduction_permitted_one_way_and_revokes_detrusted_issuer_authority_across_warm_disk_and_cold":
        # Persist decision authorized by 'secondary_owner', then narrow trusted_issuers to {'primary_owner'} while keeping all records!
        g_two = n.G0bAuthorityRegistry(frozenset({"primary_owner", "secondary_owner", r.USER, r.WHO}))
        g_two.add_record(r.grant(grant_id="sec_allow", issuer_id="secondary_owner"))
        s2 = w.TypedWireStore()
        svc2 = n.N9WorldService(
            external_archive_root=world.tmp.joinpath("e02_two"), wire_store=s2, g0b_registry=g_two,
            registered_editions={(r.WORLD, "C3E"): h("edition")},
        )
        pos = n.build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
        fact = svc2.register_issued_position(pos)
        a2 = svc2.serve_n9(**{**world.args, "position_candidate": fact, "position_input_for_replay": pos})
        e2 = r.empirical(world, wire_store=s2, g0b_registry=g_two)
        d2 = n.evaluate_n10w_world_conditioned_decision(
            wire_store=s2, n9_service=svc2, n9_bundle=a2, n10e_bundle=e2, subject_ref=h("s2"),
            expected_roster_ref=None, actual_roster_ref=None, requested_axes=(),
            axis_owner_registry=n.LazyAxisOwnerRegistry({}), consumer_id=r.WHO, use_code=r.OP,
            plan_sha256=r.PLAN, policy_ref=h("p2"), authority_epoch=1,
        )
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e02_narrow_st"))
        st.persist_evaluation(
            version_label="v_sec", bundle=d2, wire_store=s2, g0b_registry=g_two,
            recipient_id=r.USER, data_refs_to_recheck=(r.WORLD, r.RELEASE),
        )
        check(st.read_decision(d2.decision_ref, prefer_warm_cache=False)["decision_ref"] == d2.decision_ref, "baseline sec read failed")

        narrowed = st.load_g0b_registry()
        narrowed.trusted_issuers = frozenset({"primary_owner"})
        st.save_g0b_registry(narrowed)
        # Retained historical record from de-trusted 'secondary_owner' NO LONGER confers authority!
        for warm in (True, False):
            with pytest.raises(r.DENIED, match="G0B_FORGED_OR_SELF_ISSUED_TOKEN"):
                st.read_decision(d2.decision_ref, prefer_warm_cache=warm)
        cold = n.cold_reopen_decision_in_subprocess(store_dir=st.store_dir, decision_ref=d2.decision_ref, expected_plan_sha256=r.PLAN)
        check(cold["returncode"] != 0, f"de-trusted issuer record survived cold reopen: {cold}")
        # Re-expanding back to include 'secondary_owner' is forbidden!
        with pytest.raises(r.DENIED):
            st.save_g0b_registry(g_two)
        return

    if e02_ctrl == "historical_records_deny_grants_revoked_refs_and_epoch_monotonicity_preserved":
        _, st = r.persist(world)
        world.g.add_record(r.grant(grant_id="d_e1", decision="DENY"))
        world.g.revoke_data_ref(h("aux_data_ref"))
        world.g.advance_epoch(2)
        st.save_g0b_registry(world.g)
        cur = st.load_g0b_registry()
        for bad in (
            replace(cur, current_epoch=1),
            replace(cur, revoked_data_refs=set()),
            replace(cur, records=[]),
        ):
            with pytest.raises(r.DENIED):
                st.save_g0b_registry(bad)
        return

    # concurrent_registry_publication_and_stale_snapshot_replay_serialized
    _, st = r.persist(world)
    h1 = n.VersionedPYATDecisionStore(st.store_dir)
    h2 = n.VersionedPYATDecisionStore(st.store_dir)
    narrow = h1.load_g0b_registry()
    narrow.trusted_issuers = frozenset({"test_owner"})
    wider_stale = h2.load_g0b_registry()
    h1.save_g0b_registry(narrow)
    barrier = Barrier(2)

    def try_widen():
        barrier.wait(timeout=10)
        try:
            h2.save_g0b_registry(wider_stale)
            return "WIDENED"
        except r.DENIED:
            return "DENIED"

    with ThreadPoolExecutor(2) as pool:
        results = [f.result() for f in (pool.submit(try_widen), pool.submit(try_widen))]
    check(results == ["DENIED", "DENIED"], f"concurrent re-expansion succeeded: {results}")


@pytest.mark.parametrize(
    "e03_ctrl",
    [
        "each_private_kind_N10E_Decision_Request_blocked_directly_and_transitively_even_if_withheld_set_cleared",
        "all_public_offer_kinds_PUBLIC_ALTERNATIVE_PUBLIC_PREMISE_D8_REQUEST_block_private_links",
        "relabelled_public_link_kind_for_private_cas_body_rejected_on_reopen",
        "omitted_private_link_and_sibling_decision_private_ancestors_in_shared_cas_rejected_on_warm_disk_and_cold",
        "unordered_multi_hop_public_link_map_validates_every_link_and_services_legitimate_public_offer",
        "authorized_internal_pyat_access_and_strict_cas_closure_minimization_preserved",
        "walkback_parent_record_and_closed_17_key_envelope_tamper_rejected",
        "two_locus_observed_link_pair_requires_affirmative_warrant_not_rival_or_substring",
    ],
)
def test_R2F_E03_controls(world, e03_ctrl):
    a1, e1, d1 = b.case(world)

    if e03_ctrl == "each_private_kind_N10E_Decision_Request_blocked_directly_and_transitively_even_if_withheld_set_cleared":
        for kind, ref in (("N10E", d1.n10e_ref), ("Decision", d1.decision_ref), ("Request", d1.request_ref)):
            check(ref in world.store._withheld_private_refs, f"{kind} missing automatic withhold")
            world.store._withheld_private_refs.discard(ref)
            off_direct = deepcopy(r.public(world))
            off_direct["evidence"][0]["source_ref"] = ref
            with pytest.raises(w.WireReverseEdgeError):
                w.validate_offer(off_direct, store=world.store)
            hop = world.store.put("Scope", dict(off_direct["scope"], population_ref=ref))
            off_hop = deepcopy(r.public(world))
            off_hop["evidence"][0]["source_ref"] = hop
            with pytest.raises(w.WireReverseEdgeError):
                w.validate_offer(off_hop, store=world.store)
            world.store._withheld_private_refs.add(ref)
        return

    if e03_ctrl == "all_public_offer_kinds_PUBLIC_ALTERNATIVE_PUBLIC_PREMISE_D8_REQUEST_block_private_links":
        base_off = r.public(world)
        variants = [
            deepcopy(base_off),
            build_public_premise_offer(base_off),
            r.d8_template(world),
        ]
        for off in variants:
            off["evidence"][0]["source_ref"] = d1.n10e_ref
            with pytest.raises(w.WireReverseEdgeError):
                w.validate_offer(off, store=world.store)
        return

    if e03_ctrl == "relabelled_public_link_kind_for_private_cas_body_rejected_on_reopen":
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e03_relabel"))
        off = deepcopy(r.public(world))
        env = save_decision(world, st, d1, offer=off)
        # Copy N10E bytes under relabelled Scope__<n10e_ref>.json and declare it as Scope in offer_links
        n10e_bytes = st.cas_dir.joinpath(f"N10E__{d1.n10e_ref}.json").read_bytes()
        st.cas_dir.joinpath(f"Scope__{d1.n10e_ref}.json").write_bytes(n10e_bytes)
        off["evidence"][0]["source_ref"] = d1.n10e_ref
        ptr = w.compute_record_ref("Offer", off)
        st.cas_dir.joinpath(f"Offer__{ptr}.json").write_bytes(w.canonical_wire_bytes(off))
        env["offer_ref"] = ptr
        for p in st.decisions_dir.glob("*.json"):
            p.write_bytes(w.canonical_wire_bytes(env))
        bp = st.issuances_dir.joinpath(f"{d1.decision_ref}.json")
        bind = json.loads(bp.read_bytes())
        bind["offer_links"][d1.n10e_ref] = "Scope"
        bind["envelope_sha256"] = n._sha256_json(env)
        bp.write_bytes(w.canonical_wire_bytes(bind))
        with pytest.raises(BLOCK):
            st.read_decision(d1.decision_ref, prefer_warm_cache=False)
        return

    if e03_ctrl == "omitted_private_link_and_sibling_decision_private_ancestors_in_shared_cas_rejected_on_warm_disk_and_cold":
        e2 = r.empirical(world, q=n.SRC04_C8_Q_Q103_UNARY)
        d2 = r.join(world, a1, e2, subject_ref=h("sibling_subj"))
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e03_sib"))
        env1 = save_decision(world, st, d1, offer=r.public(world), label="v1")
        save_decision(world, st, d2, offer=None, label="v2")
        # Re-encode d1's Offer to point via a public Scope to sibling d2's private n10e_ref, omitting d2.n10e_ref from offer_links!
        off = deepcopy(r.public(world))
        bridge_scope = dict(off["scope"], population_ref=d2.n10e_ref)
        bridge_ref = w.compute_record_ref("Scope", bridge_scope)
        st.cas_dir.joinpath(f"Scope__{bridge_ref}.json").write_bytes(w.canonical_wire_bytes(bridge_scope))
        off["evidence"][0]["source_ref"] = bridge_ref
        ptr = w.compute_record_ref("Offer", off)
        st.cas_dir.joinpath(f"Offer__{ptr}.json").write_bytes(w.canonical_wire_bytes(off))
        env1["offer_ref"] = ptr
        raw_env1 = w.canonical_wire_bytes(env1)
        st._warm_cache[d1.decision_ref] = raw_env1
        for p in (st.decisions_dir.joinpath(f"{d1.decision_ref}.json"), st.decisions_dir.joinpath("by_version__v1.json")):
            p.write_bytes(raw_env1)
        bp = st.issuances_dir.joinpath(f"{d1.decision_ref}.json")
        bind = json.loads(bp.read_bytes())
        bind["offer_links"][bridge_ref] = "Scope"
        bind["envelope_sha256"] = n._sha256_json(env1)
        bp.write_bytes(w.canonical_wire_bytes(bind))
        for warm in (True, False):
            with pytest.raises(r.HELD, match="CAS_OFFER_PRIVATE_ANCESTOR"):
                st.read_decision(d1.decision_ref, prefer_warm_cache=warm)
        cold = n.cold_reopen_decision_in_subprocess(store_dir=st.store_dir, decision_ref=d1.decision_ref, expected_plan_sha256=r.PLAN)
        check(cold["returncode"] != 0, f"sibling private N10E survived cold reopen: {cold}")
        return

    if e03_ctrl == "unordered_multi_hop_public_link_map_validates_every_link_and_services_legitimate_public_offer":
        off = deepcopy(r.public(world))
        s_leaf = world.store.put("Scope", dict(off["scope"], population_ref=h("leaf_public")))
        s_mid = world.store.put("Scope", dict(off["scope"], population_ref=s_leaf))
        off["evidence"][0]["source_ref"] = s_mid
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e03_legit"))
        env = save_decision(world, st, d1, offer=off)
        check(st.read_decision(d1.decision_ref, prefer_warm_cache=False)["envelope"] == env, "legitimate 2-hop public Offer failed")
        cold = n.cold_reopen_decision_in_subprocess(store_dir=st.store_dir, decision_ref=d1.decision_ref, expected_plan_sha256=r.PLAN)
        check(cold["returncode"] == 0 and cold["envelope"] == env, f"legitimate 2-hop cold reopen failed: {cold}")
        return

    if e03_ctrl == "authorized_internal_pyat_access_and_strict_cas_closure_minimization_preserved":
        check(world.store.require_typed_ref(d1.n10e_ref, frozenset({"N10E"})) == e1.n10e_record, "internal N10E read blocked")
        check(world.store.require_typed_ref(d1.decision_ref, frozenset({"Decision"})) == d1.decision_record, "internal Decision read blocked")
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e03_min"))
        save_decision(world, st, d1, offer=None)
        observed = {p.stem.split("__", 1)[1] for p in st.cas_dir.glob("*.json")}
        check(observed == {d1.decision_ref, d1.n9_ref, d1.n10e_ref, d1.request_ref, d1.walkback_ref}, f"CAS drift: {observed}")
        return

    if e03_ctrl == "walkback_parent_record_and_closed_17_key_envelope_tamper_rejected":
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e03_env"))
        env = save_decision(world, st, d1, offer=None)
        bad_env = dict(env, extra_key="forbidden")
        for p in st.decisions_dir.glob("*.json"):
            p.write_bytes(w.canonical_wire_bytes(bad_env))
        with pytest.raises(r.INVALID, match="ENVELOPE_SCHEMA_OR_REQUIRED_KEYS_TAMPERED"):
            st.read_decision(d1.decision_ref, prefer_warm_cache=False)
        return

    # two_locus_observed_link_pair_requires_affirmative_warrant_not_rival_or_substring
    rec = r.pair(world)
    ev_warrant = deepcopy(r.public(world)["evidence"][0])
    # Put pair digest ONLY in rival_refs (not affirmative construct_ref / identity_warrant_ref)
    pair_dig = n._sha256_json({"left_ref": rec["left_ref"], "right_ref": rec["right_ref"]})
    ev_warrant["rival_refs"] = [pair_dig]
    ev_ref = world.store.put("Evidence", ev_warrant)
    rec["pairing_basis"] = "OBSERVED_LINK"
    rec["pairing_warrant_ref"] = ev_ref
    with pytest.raises(r.WIRE):
        w.validate_pair(rec, store=world.store, exclusive_account_caps={"account": [120, 1]}, uncovered_residuals_by_account={"account": [30, 1]})


@pytest.mark.parametrize(
    "e04_ctrl",
    [
        "producer_rejects_same_release_hash_only_with_intended_invariant",
        "producer_rejects_same_universe_hash_only_with_intended_invariant",
        "consumer_n9_rejects_native_and_multiple_supplementary_content_hash_collisions_with_intended_code",
        "valid_and_conflicting_source_a_source_b_mirrors_and_reordered_inputs",
        "valid_independent_sources_with_distinct_content_hashes_and_empty_or_distinct_ancestry_pass",
        "n9_and_n10e_issuance_parity_and_registered_edition_consumption_revalidation",
        "decision_to_offer_alternative_membership_status_and_evidence_expiry_consumer_use_binding",
        "materially_distinct_warm_cache_cold_disk_and_fresh_subprocess_reopen_sources",
        "five_production_modules_zero_assert_div_float_and_coupled_import_purity",
    ],
)
def test_R2F_E04_and_cross_order_controls(world, e04_ctrl):
    base = r.generated_composition()["composition"]
    left, right = base["left_source"], base["right_source"]

    if e04_ctrl in (
        "producer_rejects_same_release_hash_only_with_intended_invariant",
        "producer_rejects_same_universe_hash_only_with_intended_invariant",
    ):
        same_rel = "release_hash" in e04_ctrl
        s1 = f6mod.F6SourceContribution(
            source_id="S_1", survey="SV_1", proposition_name="P_1",
            release_ref=n.ExactRef(left["release_ref"]["kind"], "REL_A", left["release_ref"]["content_hash"]),
            source_universe_ref=n.ExactRef(left["source_universe_ref"]["kind"], "UNI_A", left["source_universe_ref"]["content_hash"]),
            target_population="test", territory_iso3="BHR", period="2006", unit="PROBABILITY",
            frame_description="f1", eligible_raw_n=10, event_raw_n=7, correspondence_warrant="w1",
        )
        s2 = f6mod.F6SourceContribution(
            source_id="S_2", survey="SV_2", proposition_name="P_2",
            release_ref=n.ExactRef(
                right["release_ref"]["kind"], "REL_B",
                left["release_ref"]["content_hash"] if same_rel else right["release_ref"]["content_hash"],
            ),
            source_universe_ref=n.ExactRef(
                right["source_universe_ref"]["kind"], "UNI_B",
                right["source_universe_ref"]["content_hash"] if same_rel else left["source_universe_ref"]["content_hash"],
            ),
            target_population="test", territory_iso3="BHR", period="2006", unit="PROBABILITY",
            frame_description="f2", eligible_raw_n=10, event_raw_n=6, correspondence_warrant="w2",
        )
        with pytest.raises(f6mod.F6CompositionError) as exc_info:
            f6mod.compose_f6_heterogeneous_sources(
                s1, s2, target_construct="pair", common_target_population="test",
                common_territory_iso3="BHR", common_period="2006", common_unit="PROBABILITY",
                common_target_warrant="w", covered_subprobability=Fraction(3, 4),
                stratum_overlap_state="COMMON_COVERED_SUBPOPULATION_WITH_UNCOVERED_RESIDUAL",
            )
        check(str(exc_info.value) == "SAME_SOURCE_UNIVERSE_MUST_USE_NATIVE_C11_RESPONDENT_JOINT", f"wrong code: {exc_info.value}")
        return

    if e04_ctrl == "consumer_n9_rejects_native_and_multiple_supplementary_content_hash_collisions_with_intended_code":
        sup1 = r.generated_composition("sup_1", 5)["composition"]["left_source"]
        sup2 = r.generated_composition("sup_2", 4)["composition"]["left_source"]
        sup2["release_ref"]["object_id"] = "ALIASED_SUP2_REL"
        sup2["release_ref"]["content_hash"] = sup1["release_ref"]["content_hash"]
        c_sup = deepcopy(base)
        c_sup["source_contributions"] = [sup1, sup2]
        with pytest.raises(r.HELD, match="N9_F6_DUPLICATE_SOURCE_REF:release_ref"):
            r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(c_sup)})
        return

    if e04_ctrl == "valid_and_conflicting_source_a_source_b_mirrors_and_reordered_inputs":
        c_ok = deepcopy(base)
        c_ok["source_a"], c_ok["source_b"] = deepcopy(left), deepcopy(right)
        a_ok = r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(c_ok)})
        check(a_ok.n9_ref != "", "valid mirrors failed")
        c_swap = deepcopy(base)
        c_swap["source_a"], c_swap["source_b"] = deepcopy(right), deepcopy(left)
        with pytest.raises(r.HELD, match="N9_F6_CONFLICTING_NATIVE_ALIAS"):
            r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(c_swap)})
        return

    if e04_ctrl == "valid_independent_sources_with_distinct_content_hashes_and_empty_or_distinct_ancestry_pass":
        c_ind = deepcopy(base)
        c_ind["left_source"]["ancestry_fingerprint"] = "anc_left"
        c_ind["right_source"]["ancestry_fingerprint"] = "anc_right"
        c_ind["sources"] = [r.generated_composition("third_ind", 5)["composition"]["left_source"]]
        a_ind = r.serve(world, f6_bundle={"common_territory_iso3": "BHR", "composition": rehash_f6(c_ind)})
        check(r.join(world, a_ind, r.empirical(world)).selected_option_id == r.CREDIT, "distinct 3-source F6 failed")
        return

    if e04_ctrl == "n9_and_n10e_issuance_parity_and_registered_edition_consumption_revalidation":
        other = w.TypedWireStore()
        e_unissued = r.empirical(world, wire_store=other)
        world.store.put("N10E", e_unissued.n10e_record)
        a = r.serve(world)
        with pytest.raises(r.HELD, match="N10W_N10E_PARENT_NOT_ISSUED_FOR_USE"):
            r.join(world, a, e_unissued)
        return

    if e04_ctrl == "decision_to_offer_alternative_membership_status_and_evidence_expiry_consumer_use_binding":
        _, _, d = b.case(world)
        off = deepcopy(r.public(world))
        off["payload"]["status"] = "PROHIBITED"
        off["projection_ref"] = w.compute_record_ref("Alternative", off["payload"])
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("e04_cross_st"))
        with pytest.raises(r.HELD, match="OFFER_ALTERNATIVE_NOT_SUPPORTED_BY_DECISION"):
            save_decision(world, st, d, offer=off)
        return

    if e04_ctrl == "materially_distinct_warm_cache_cold_disk_and_fresh_subprocess_reopen_sources":
        d, st = r.persist(world)
        w_read = st.read_decision(d.decision_ref, prefer_warm_cache=True)
        d_read = st.read_decision(d.decision_ref, prefer_warm_cache=False)
        c_read = n.cold_reopen_decision_in_subprocess(store_dir=st.store_dir, decision_ref=d.decision_ref, expected_plan_sha256=r.PLAN)
        check(
            w_read["read_source"] == "WARM_CACHE"
            and d_read["read_source"] == "COLD_DISK"
            and c_read["returncode"] == 0
            and c_read["read_source"] == "COLD_DISK"
            and w_read["envelope"] == d_read["envelope"] == c_read["envelope"],
            f"read path parity failure: {(w_read['read_source'], d_read['read_source'], c_read)}",
        )
        return

    for mod_name in (
        "PYAT_C1_CONVERGENCE_GATE.py",
        "PYAT_F7_HISTORICAL_CHANGE.py",
        "PYAT_N9_N10W_WORLD_SERVICE.py",
        "PYAT_SEAM_PROPOSED_WIRE_V1.py",
        "PYAT_F6_CROSS_SOURCE_COMPOSITION.py",
    ):
        mod_path = Path(n.__file__).resolve().parent.joinpath(mod_name)
        tree = ast.parse(mod_path.read_text(encoding="utf-8"), filename=mod_name)
        asserts = sum(isinstance(node, ast.Assert) for node in ast.walk(tree))
        divs = sum(isinstance(node, ast.Div) for node in ast.walk(tree))
        floats = sum(isinstance(node, ast.Constant) and type(node.value) is float for node in ast.walk(tree))
        check(asserts == 0 and divs == 0 and floats == 0, f"{mod_name} purity drift: {(asserts, divs, floats)}")


# ============================================================================
# Section 2: Sixth-Order P-Class Production Counterexamples on R6 (F01..F03, 6 cases)
# ============================================================================

# F01 (E01 x Shared TypedWireStore / Service Reconstruction):
# TypedWireStore holds _issued_n9 and _withdrawn_n9_refs, while claim_sources and
# latched_withdrawn_sources remain isolated on each N9WorldService instance.
@pytest.mark.parametrize(
    "shared_store_seam",
    [
        "withdrawal_on_reconstructed_or_peer_service_revokes_shared_store_n9_issuance",
        "reconstructed_service_on_shared_store_cannot_reissue_new_n9_from_withdrawn_source",
    ],
)
def test_F01_shared_wire_store_and_reconstructed_service_withdrawal_coherence(world, shared_store_seam):
    if shared_store_seam == "withdrawal_on_reconstructed_or_peer_service_revokes_shared_store_n9_issuance":
        a1 = r.serve(world, f6_bundle=r.generated_composition())
        e1 = r.empirical(world)
        d1 = r.join(world, a1, e1)

        # Reconstructed / peer N9WorldService bound to the exact same shared wire_store and g0b_registry
        svc_peer = n.N9WorldService(
            external_archive_root=world.tmp.joinpath("peer_gen"),
            wire_store=world.store,
            g0b_registry=world.g,
            registered_editions={(r.WORLD, "C3E"): h("edition")},
        )
        svc_peer.withdraw_source("source_A")

        check(
            not world.store.has_active_n9(a1.n9_ref, r.USER, r.WHO, r.OP, r.PLAN),
            f"svc_peer.withdraw_source('source_A') on shared wire_store left prior N9 {a1.n9_ref} active in wire_store._issued_n9",
        )
        b.expect_hold(
            lambda: n.export_public_seam_offer_from_n9_and_alternative(
                wire_store=world.store, n9_bundle=a1,
                public_alternative_option_id=r.CREDIT, public_alternative_status="FACILITATED", domain="D3",
            ),
            "public Offer exported from N9 whose source_A was withdrawn via peer service on shared wire_store",
        )
        st = n.VersionedPYATDecisionStore(world.tmp.joinpath("f01a_st"))
        b.expect_hold(
            lambda: save_decision(world, st, d1),
            "persist_evaluation succeeded after source_A was withdrawn via peer service on shared wire_store",
        )
        return

    # reconstructed_service_on_shared_store_cannot_reissue_new_n9_from_withdrawn_source
    _ = r.serve(world, f6_bundle=r.generated_composition())
    world.svc.withdraw_source("source_A")

    svc_reconstructed = n.N9WorldService(
        external_archive_root=world.tmp.joinpath("recon_gen"),
        wire_store=world.store,
        g0b_registry=world.g,
        registered_editions={(r.WORLD, "C3E"): h("edition")},
    )
    pos = n.build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
    fact = svc_reconstructed.register_issued_position(pos)
    b.expect_hold(
        lambda: svc_reconstructed.serve_n9(
            **{
                **world.args,
                "position_candidate": fact,
                "position_input_for_replay": pos,
                "relation_changer": {"c": "C3_distinct_changer"},
                "f6_bundle": r.generated_composition(),
            }
        ),
        "reconstructed N9WorldService on shared wire_store reissued a new active N9 from already-withdrawn source_A",
    )


# F02 (E03 x Inline Withheld Typed Sub-Records of Offer):
# _offer_closure checks compute_record_ref(kind, body) for inline Cut, Scope, Window,
# RootLock, Evidence, Dependency, Right, Quantity, and Cell against _withheld_private_refs,
# whereas validate_offer / evaluate_seam_boundary_request inspect only hex64 string leaves.
@pytest.mark.parametrize(
    "inline_withheld_seam",
    [
        "inline_withheld_evidence_and_cut_rejected_by_validate_offer_and_seam_read",
        "inline_withheld_window_dependency_and_public_premise_right_rejected_across_offer_kinds",
    ],
)
def test_F02_inline_withheld_offer_subrecords_rejected_at_live_validation_and_seam_boundary(world, inline_withheld_seam):
    args = r.boundary(world)

    if inline_withheld_seam == "inline_withheld_evidence_and_cut_rejected_by_validate_offer_and_seam_read":
        for kind, sub_body in (("Evidence", args["offer"]["evidence"][0]), ("Cut", args["offer"]["cut"])):
            sub_store = deepcopy(world.store)
            sub_store.put(kind, sub_body, private_withheld=True)
            b.expect_hold(
                lambda: w.validate_offer(args["offer"], store=sub_store),
                f"validate_offer accepted Offer embedding private_withheld=True inline {kind}",
            )
            b.expect_hold(
                lambda: w.evaluate_seam_boundary_request(operation="READ", **{**args, "store": sub_store}),
                f"SEAM READ accepted Offer embedding private_withheld=True inline {kind}",
            )
        return

    # Window on D8_REQUEST + Dependency on PUBLIC_ALTERNATIVE + Right on PUBLIC_PREMISE
    d8_off = r.d8_template(world)
    s_win = deepcopy(world.store)
    s_win.put("Window", d8_off["scope"]["window"], private_withheld=True)
    b.expect_hold(
        lambda: w.evaluate_seam_boundary_request(operation="REPLAY_OFFER", **{**args, "offer": d8_off, "store": s_win}),
        "SEAM REPLAY_OFFER accepted D8_REQUEST embedding private_withheld=True inline Window",
    )

    s_dep = deepcopy(world.store)
    s_dep.put("Dependency", args["offer"]["dependencies"][0], private_withheld=True)
    b.expect_hold(
        lambda: w.evaluate_seam_boundary_request(operation="READ", **{**args, "store": s_dep}),
        "SEAM READ accepted PUBLIC_ALTERNATIVE embedding private_withheld=True inline Dependency",
    )

    non_granted_right = r.right("credit_terms", "UNKNOWN")
    prem_off = build_public_premise_offer(args["offer"], right_list=[non_granted_right])
    s_right = deepcopy(world.store)
    s_right.put("Right", non_granted_right, private_withheld=True)
    b.expect_hold(
        lambda: w.evaluate_seam_boundary_request(operation="READ", **{**args, "offer": prem_off, "store": s_right}),
        "SEAM READ accepted PUBLIC_PREMISE embedding private_withheld=True inline Right",
    )


# F03 (E04 x F6 Producer Whitespace-Padded / Blank Ancestry Fingerprint):
# PYAT_F6_CROSS_SOURCE_COMPOSITION compares unstripped ancestry_fingerprint strings
# and allows leading/trailing/blank whitespace that _check_f6_source_identities forbids.
@pytest.mark.parametrize(
    "ancestry_seam",
    [
        "whitespace_padded_duplicate_ancestry_fingerprint_rejected_by_producer",
        "whitespace_only_blank_ancestry_fingerprint_rejected_by_producer_and_consumer",
    ],
)
def test_F03_f6_producer_rejects_whitespace_padded_or_blank_ancestry_fingerprint_bypass(world, ancestry_seam):
    c = r.generated_composition()["composition"]
    left, right = c["left_source"], c["right_source"]

    def mk_src(tag: str, src_dict: dict, anc: str, ev_n: int):
        return f6mod.F6SourceContribution(
            source_id=tag,
            survey=tag,
            proposition_name="P_" + tag,
            release_ref=n.ExactRef(**src_dict["release_ref"]),
            source_universe_ref=n.ExactRef(**src_dict["source_universe_ref"]),
            target_population="test",
            territory_iso3="BHR",
            period="2006",
            unit="PROBABILITY",
            frame_description="synthetic",
            eligible_raw_n=10,
            event_raw_n=ev_n,
            ancestry_fingerprint=anc,
            correspondence_warrant="synthetic",
        )

    if ancestry_seam == "whitespace_padded_duplicate_ancestry_fingerprint_rejected_by_producer":
        with pytest.raises(f6mod.F6CompositionError):
            s1 = mk_src("S_PAD_1", left, "shared_wave_ancestry", 7)
            s2 = mk_src("S_PAD_2", right, " shared_wave_ancestry ", 6)
            f6mod.compose_f6_heterogeneous_sources(
                s1, s2, target_construct="pair", common_target_population="test",
                common_territory_iso3="BHR", common_period="2006", common_unit="PROBABILITY",
                common_target_warrant="synthetic", covered_subprobability=Fraction(3, 4),
                stratum_overlap_state="COMMON_COVERED_SUBPOPULATION_WITH_UNCOVERED_RESIDUAL",
            )
        return

    with pytest.raises(f6mod.F6CompositionError):
        s_blank = mk_src("S_BLANK", left, "   ", 7)
        s_other = mk_src("S_OTHER", right, "valid_ancestry", 6)
        f6mod.compose_f6_heterogeneous_sources(
            s_blank, s_other, target_construct="pair", common_target_population="test",
            common_territory_iso3="BHR", common_period="2006", common_unit="PROBABILITY",
            common_target_warrant="synthetic", covered_subprobability=Fraction(3, 4),
            stratum_overlap_state="COMMON_COVERED_SUBPOPULATION_WITH_UNCOVERED_RESIDUAL",
        )
