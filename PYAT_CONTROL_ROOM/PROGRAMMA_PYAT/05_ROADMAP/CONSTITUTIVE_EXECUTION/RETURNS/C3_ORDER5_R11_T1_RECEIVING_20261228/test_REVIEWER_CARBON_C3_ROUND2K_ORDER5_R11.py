"""Carbon Independent C3 Round-2k Tenth-Order Falsification & Verification Suite for Immutable Order 5 R11 + T1.

Placed strictly outside the immutable 882-file R11 tree (`6afc7417326044d420e687ad1c88e0c08d5c64bc73e973af8a3d1a1c42d83e3d`).
Zero `ast.Assert` statements so every check executes identically under `python3 -B` and `python3 -B -O`.

Coverage (44 cases total across 5 falsification groups):
  1. `test_R2K_T1_*` (8 cases):
     - Foreign-population root Offer guard BOTH without and WITH internally consistent Evidence (`ev.scope` + `ev.replay_scope_ref`) across `persist_evaluation` (zero CAS/decision/issuance writes) and `evaluate_seam_boundary_request` (`READ` and `REPLAY_OFFER`, `effect_count == 0`).
     - Both linked (`OfferScope` isolated via `evidence[0].source_ref`) and direct (`Request`/`N9`/`Offer` `Scope`) pre-save and post-save invalidation with a co-resident legitimate unrelated Decision + public Offer in the SAME `VersionedPYATDecisionStore`, verifying warm, cold-disk, and fresh child subprocess isolation.
  2. `test_R2K_K01_*` (8 cases):
     - Multi-field callback ordering (early/middle/late reporter across 3 fields), left vs right release reuse, first read vs direct replacement vs callback flip-back, simultaneous multi-source retirement with zero phantom survivors, and superseded `v1` retirement leaving upgraded `v2` active (`v3` publishable) while simultaneously invalidating another field whose latest edition still uses `v1`.
  3. `test_R2K_K02_*` (10 cases):
     - Both supplementary lists (`sources`, `source_contributions`, and both simultaneously + `F6AdditionalConstraint` + verbatim `source_a`/`source_b` mirrors), dependency set parity with `N9WorldService.claim_sources`, early/late/peer-service shared-store withdrawal vs isolated store/standalone catalog, independently inactive supplemental release under equivalent `ExactRef` whitespace variants (`kind`, `object_id`, `content_hash`) vs usable successor release, catalog-local callback retirement vs store-wide withdrawal, and saved-history cold subprocess reopen + F6 dependency invalidation + fresh-interpreter regeneration.
  4. `test_R2K_K03_K04_K05_*` (14 cases):
     - Conflicting native aliases (`source_a=None`, swapped `source_b`, altered field), duplicated release/universe content under brand-new labels across native + `sources` + `source_contributions`, non-mapping `release_ref`, count/marginal/grade/scope tamper, multiline/padded/non-string/duplicate ancestry across native and both supplemental lists, same-edition duplicate `source_id` across all contributor slots, and positive legal `source_id` reuse with distinct sealed releases across editions.
  5. `test_R2K_PURITY_*` (4 cases):
     - Clean-subprocess isolated import of all 5 Order 5 + F6 production modules (even with `um_sorok_organism` available on `PYTHONPATH`), `0` `ast.Assert`/`ast.Div`/float literals, runtime `typing.get_type_hints` resolution across all 294 callables, and standing hard gates (`WP3_SEALED_ROOT_LOCK`, `ARCHITECTURE_ADMISSION_CLOSED`).
"""
from __future__ import annotations

import ast
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys
import typing

import pytest

import PYAT_C1_CONVERGENCE_GATE as c1
import PYAT_F6_CROSS_SOURCE_COMPOSITION as f
import PYAT_F7_HISTORICAL_CHANGE as f7
import PYAT_N9_N10W_WORLD_SERVICE as n
import PYAT_SEAM_PROPOSED_WIRE_V1 as w
from rawlsing_next.pre553_empirical_objects import semantic_hash
import test_REVIEWER_B_C3_R8_CROSSCHECK as x
import test_REVIEWER_B_C3_ROUND2_ORDER5 as p2a
import test_REVIEWER_B_C3_ROUND2B_ORDER5 as b
import test_REVIEWER_B_C3_ROUND2G_ORDER5_R7 as g
import test_REVIEWER_CODEX_C3_ROUND2J_ORDER5_R10 as j

world = p2a.world
ref = w.compute_record_ref


def check(cond: object, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def _rehash(comp: dict) -> dict:
    comp["composition_hash"] = semantic_hash({k: v for k, v in comp.items() if k != "composition_hash"})
    return comp


def _all_three_readers(st: n.VersionedPYATDecisionStore, dec: n.N10WEvaluationBundle) -> tuple[list[str], list[str]]:
    live: list[str] = []
    blocked: list[str] = []
    for warm in (True, False):
        try:
            res = st.read_decision(dec.decision_ref, prefer_warm_cache=warm, expected_plan_sha256=p2a.PLAN)
        except b.BLOCK as exc:
            blocked.append(str(exc))
        else:
            live.append(res["read_source"])
    child = b.cold_read(st, dec)
    if child["returncode"] == 0:
        live.append("subprocess")
    else:
        blocked.append((child["stderr"] or child["stdout"]).splitlines()[-1])
    return live, blocked


def _build_distinct_population_case(world, tag: str) -> tuple[n.N9ServedBundle, n.N10EServedBundle, n.N10WEvaluationBundle, dict]:
    _, base_scope = p2a.cut_scope()
    alt_scope = deepcopy(base_scope)
    alt_scope["population_ref"] = b.h(f"distinct-pop-{tag}")
    a2 = p2a.serve(world, scope=alt_scope)
    e2 = p2a.empirical(world)
    d2 = p2a.join(world, a2, e2)
    _, off2 = n.export_public_seam_offer_from_n9_and_alternative(
        wire_store=world.store,
        n9_bundle=a2,
        public_alternative_option_id=d2.selected_option_id,
        public_alternative_status=d2.option_statuses[d2.selected_option_id],
    )
    return a2, e2, d2, off2


# ============================================================================
# 1. T1 INDEPENDENT FALSIFICATION (8 cases)
# ============================================================================
@pytest.mark.parametrize("consistent_evidence", [False, True])
@pytest.mark.parametrize("grant_matches", ["request_scope", "foreign_offer_scope"])
def test_R2K_T1_foreign_population_guard_with_and_without_consistent_evidence(
    world, consistent_evidence: bool, grant_matches: str
) -> None:
    _, _, d = b.case(world)
    bad = deepcopy(p2a.public(world))
    bad["scope"]["population_ref"] = b.h("offer-only-scope")
    foreign_scope_ref = ref("Scope", bad["scope"])
    if consistent_evidence:
        for ev in bad["evidence"]:
            ev["scope"] = deepcopy(bad["scope"])
            ev["replay_scope_ref"] = foreign_scope_ref
        check(
            w.offer_matches_request(bad, dict(d.request_record, scope=deepcopy(bad["scope"]))),
            "Foreign offer should be internally self-consistent",
        )
    w.validate_offer(bad, store=world.store)
    check(not w.offer_matches_request(bad, d.request_record), "Foreign population must not match original request")

    st = n.VersionedPYATDecisionStore(world.tmp / f"t1_guard_{consistent_evidence}_{grant_matches}")
    with pytest.raises(n.N9N10WHoldError, match="^OFFER_REQUEST_SCOPE_OR_CUT_MISMATCH$"):
        st.persist_evaluation(
            version_label="t1_foreign",
            bundle=d,
            wire_store=world.store,
            g0b_registry=world.g,
            recipient_id=p2a.USER,
            data_refs_to_recheck=(p2a.WORLD, p2a.RELEASE),
            public_offer=bad,
        )
    check(
        not any(st.cas_dir.iterdir())
        and not any(st.decisions_dir.iterdir())
        and not any(st.issuances_dir.iterdir()),
        "Rejected foreign-population Offer wrote CAS, decision, or issuance bytes",
    )

    req_scope_ref = ref("Scope", d.request_record["scope"])
    chosen_scope_ref = req_scope_ref if grant_matches == "request_scope" else foreign_scope_ref
    grant = w.PreviewAdmissionGrant(
        grant_id="G_T1_FOREIGN",
        issuer="INDEPENDENT_SEAM_AUTHORITY",
        consumer_id=d.request_record["consumer_id"],
        authority_epoch=1,
        scope_ref=chosen_scope_ref,
        allowed_operations=("READ", "REPLAY_OFFER"),
    )
    for op in ("READ", "REPLAY_OFFER"):
        trap = w.InstrumentedReceiverTrap()
        res = w.evaluate_seam_boundary_request(
            request=d.request_record,
            offer=bad,
            operation=op,
            preview_grant=grant,
            trap=trap,
            store=world.store,
        )
        check(
            res["disposition"] == "DENIED"
            and res["reason_code"] == "PREVIEW_GRANT_OR_SCOPE_DENIED"
            and res["effect_count"] == 0
            and trap.total_effects() == 0,
            f"Foreign-population Offer admitted at SEAM boundary ({op}): {res}",
        )


@pytest.mark.parametrize("target_kind", ["linked_offer_scope", "direct_request_offer_scope"])
@pytest.mark.parametrize("timing", ["before", "after"])
def test_R2K_T1_linked_and_direct_scope_invalidation_preserve_unrelated_decision_and_offer(
    world, target_kind: str, timing: str
) -> None:
    a1, _, d1 = b.case(world)
    off1 = deepcopy(p2a.public(world))
    direct_scope_ref = ref("Scope", d1.request_record["scope"])
    check(
        direct_scope_ref == ref("Scope", a1.n9_record["scope"]) == ref("Scope", off1["scope"]),
        "Original population binding drifted",
    )

    inner = deepcopy(off1)
    inner["scope"]["population_ref"] = b.h("offer-only-scope")
    isolated_scope_ref = ref("Scope", inner["scope"])
    for ev in inner["evidence"]:
        ev["scope"] = deepcopy(inner["scope"])
        ev["replay_scope_ref"] = isolated_scope_ref
    inner_ref = world.store.put("Offer", inner)
    off1["evidence"][0]["source_ref"] = inner_ref
    w.validate_offer(off1, store=world.store)
    off1_ref = ref("Offer", off1)

    # Persist an unrelated legitimate Decision + public Offer in the SAME store
    _, _, d_unrel, off_unrel = _build_distinct_population_case(world, f"{target_kind}_{timing}")
    off_unrel_ref = ref("Offer", off_unrel)
    unrel_scope_ref = ref("Scope", off_unrel["scope"])
    check(
        len({direct_scope_ref, isolated_scope_ref, unrel_scope_ref}) == 3,
        "Scopes across primary, linked, and unrelated Offers must be distinct",
    )

    st = n.VersionedPYATDecisionStore(world.tmp / f"t1_iso_{target_kind}_{timing}")
    st.persist_evaluation(
        version_label="v_unrelated",
        bundle=d_unrel,
        wire_store=world.store,
        g0b_registry=world.g,
        recipient_id=p2a.USER,
        data_refs_to_recheck=(p2a.WORLD, p2a.RELEASE),
        public_offer=off_unrel,
    )
    check(len(_all_three_readers(st, d_unrel)[0]) == 3, "Baseline unrelated Decision+Offer failed")

    inv_root = isolated_scope_ref if target_kind == "linked_offer_scope" else direct_scope_ref

    if timing == "before":
        st.invalidate_dependency_and_descendants(inv_root)
        with pytest.raises(
            n.N9N10WHoldError,
            match=f"^CANNOT_PERSIST_DECISION_WITH_INVALIDATED_DEPENDENCY:{inv_root}$",
        ):
            st.persist_evaluation(
                version_label="v_target",
                bundle=d1,
                wire_store=world.store,
                g0b_registry=world.g,
                recipient_id=p2a.USER,
                data_refs_to_recheck=(p2a.WORLD, p2a.RELEASE),
                public_offer=off1,
            )
        check(
            not (st.decisions_dir / f"{d1.decision_ref}.json").exists()
            and not (st.cas_dir / f"Offer__{off1_ref}.json").exists(),
            "Blocked pre-invalidated save wrote target Decision or Offer",
        )
        live_unrel, blocked_unrel = _all_three_readers(st, d_unrel)
        check(len(live_unrel) == 3 and not blocked_unrel, f"Unrelated Decision+Offer harmed: {blocked_unrel}")
        return

    st.persist_evaluation(
        version_label="v_target",
        bundle=d1,
        wire_store=world.store,
        g0b_registry=world.g,
        recipient_id=p2a.USER,
        data_refs_to_recheck=(p2a.WORLD, p2a.RELEASE),
        public_offer=off1,
    )
    check(len(_all_three_readers(st, d1)[0]) == 3, "Baseline target Decision+Offer failed")

    rep = st.invalidate_dependency_and_descendants(inv_root)
    hit = set(rep["transitive_invalidated_refs"])
    check(off1_ref in hit and off_unrel_ref not in hit, f"Offer invalidation set wrong: {hit}")
    if target_kind == "linked_offer_scope":
        check(d1.decision_ref not in hit, "Offer-only linked Scope leaked into Decision node")
    else:
        check(d1.decision_ref in hit and d1.request_ref in hit and d1.n9_ref in hit, "Direct Scope missed Decision/Request/N9")
    check(d_unrel.decision_ref in rep["unaffected_persisted_decisions"], "Unrelated Decision missing from unaffected list")

    live_d1, blocked_d1 = _all_three_readers(st, d1)
    check(not live_d1 and len(blocked_d1) == 3, f"Invalidated target remained readable: {live_d1}")
    if target_kind == "linked_offer_scope":
        check(
            all("ANCESTOR_DEPENDENCY_INVALIDATED:" in msg for msg in blocked_d1),
            f"Expected ANCESTOR_DEPENDENCY_INVALIDATED on linked OfferScope: {blocked_d1}",
        )
    else:
        check(
            all("DECISION_TRANSITIVELY_INVALIDATED:" in msg for msg in blocked_d1),
            f"Expected DECISION_TRANSITIVELY_INVALIDATED on direct Scope: {blocked_d1}",
        )

    live_unrel, blocked_unrel = _all_three_readers(st, d_unrel)
    check(len(live_unrel) == 3 and not blocked_unrel, f"Unrelated Decision+Offer denied after invalidation: {blocked_unrel}")


# ============================================================================
# 2. K01 TENTH-ORDER FALSIFICATION (8 cases)
# ============================================================================
@pytest.mark.parametrize("reporter_pos", [0, 1, 2])
@pytest.mark.parametrize("first_action", ["first_read_earliest", "first_replace_earliest"])
def test_R2K_K01_three_field_late_callback_closes_before_first_read_or_replacement(
    world, reporter_pos: int, first_action: str
) -> None:
    cat = world.svc.f6_catalog
    p = x.pair()
    c = x.compose(p)
    live = {"flag": True}
    fields = ["F_EARLY", "F_MID", "F_LATE"]
    for idx, fid in enumerate(fields):
        cur = (p[0], replace(p[1], is_active=lambda: live["flag"])) if idx == reporter_pos else p
        x.publish(cat, cur, c, fid)

    successor_pair = (p[0], x.source("source_B", 8, "B", "succ_v2"))
    successor_comp = x.compose(successor_pair)
    live["flag"] = False

    if first_action == "first_replace_earliest":
        with pytest.raises(f.F6CompositionError, match="CANNOT_SILENTLY_REPLACE_WITHDRAWN_SOURCE_ON_INVALIDATED_N9_FIELD:F_EARLY"):
            x.publish(cat, successor_pair, successor_comp, "F_EARLY")
    else:
        first_out = x.read(cat, "F_EARLY")
        live["flag"] = True  # Flip callback back to True: latch must remain irreversible
        for fid in fields:
            out = x.read(cat, fid)
            check(
                first_out["composed_joint_bounds"] is None
                and out["composed_joint_bounds"] is None
                and out["invalidated_by_withdrawn_sources"] == ["source_B"]
                and set(out["surviving_sources"]) == {"source_A"},
                f"Late callback failed or unlatched on {fid}: {out}",
            )


@pytest.mark.parametrize("retire_mode", ["simultaneous_cross_edition_both_sides", "superseded_v1_vs_stale_sibling"])
def test_R2K_K01_simultaneous_cross_edition_and_superseded_edition_isolation(
    world, retire_mode: str
) -> None:
    cat = f.F6VersionedN9FieldCatalog()
    p_v1 = x.pair()
    c_v1 = x.compose(p_v1)

    if retire_mode == "simultaneous_cross_edition_both_sides":
        flags = {"a": True, "b": True}
        c_ext = j.extend(p_v1, "sources")
        x.publish(cat, p_v1, c_ext, "F_TARGET")
        x.publish(cat, (replace(p_v1[0], is_active=lambda: flags["a"]), p_v1[1]), c_v1, "F_WATCH_A")
        x.publish(cat, (p_v1[0], replace(p_v1[1], is_active=lambda: flags["b"])), c_v1, "F_WATCH_B")
        flags["a"] = False
        flags["b"] = False
        cat.withdraw_source("source_C", reason="retire_supp")
        out = x.read(cat, "F_TARGET")
        check(
            out["composed_joint_bounds"] is None
            and out["invalidated_by_withdrawn_sources"] == ["source_A", "source_B", "source_C"]
            and out["surviving_sources"] == {},
            f"Simultaneous 3-way retirement left survivor or wrong order: {out}",
        )
        return

    flag_v1 = {"live": True}
    watched_v1 = (replace(p_v1[0], is_active=lambda: flag_v1["live"]), p_v1[1])
    x.publish(cat, watched_v1, c_v1, "F_UPGRADED")
    x.publish(cat, p_v1, c_v1, "F_STALE_SIBLING")

    p_v2 = (x.source("source_A", 8, "A", "v2_fresh"), p_v1[1])
    c_v2 = x.compose(p_v2)
    x.publish(cat, p_v2, c_v2, "F_UPGRADED")

    # Retire v1 AFTER F_UPGRADED moved to v2, while F_STALE_SIBLING is still on v1
    flag_v1["live"] = False
    stale_out = x.read(cat, "F_STALE_SIBLING")
    live_out = x.read(cat, "F_UPGRADED")
    check(stale_out["composed_joint_bounds"] is None, "Stale sibling on v1 escaped retirement")
    check(live_out["composed_joint_bounds"] is not None, "Upgraded v2 field poisoned by superseded v1 retirement")

    with pytest.raises(f.F6CompositionError, match="CANNOT_SILENTLY_REPLACE"):
        x.publish(cat, p_v2, c_v2, "F_STALE_SIBLING")

    p_v3 = (x.source("source_A", 9, "A", "v3_fresh"), p_v1[1])
    pub_v3 = x.publish(cat, p_v3, x.compose(p_v3), "F_UPGRADED")
    check(pub_v3["version"] == 4 and x.read(cat, "F_UPGRADED")["composed_joint_bounds"] is not None, "v3 upgrade blocked")


# ============================================================================
# 3. K02 TENTH-ORDER FALSIFICATION (10 cases)
# ============================================================================
@pytest.mark.parametrize("withdraw_target", ["source_C", "source_D", "aux:a"])
@pytest.mark.parametrize("actor", ["primary_svc", "peer_svc_catalog"])
def test_R2K_K02_dual_supplementary_lists_store_wide_vs_isolated_withdrawal(
    world, withdraw_target: str, actor: str
) -> None:
    p = x.pair()
    comp = x.compose(p, True)
    comp["sources"] = [x.source("source_C", 5, "C", "s1").summary_dict()]
    comp["source_contributions"] = [x.source("source_D", 6, "D", "s2").summary_dict()]
    comp["source_a"] = deepcopy(comp["left_source"])
    comp["source_b"] = deepcopy(comp["right_source"])
    _rehash(comp)

    peer_svc = g.peer(world)
    # Isolated store + isolated service + standalone catalog
    iso_store = w.TypedWireStore()
    iso_svc = n.N9WorldService(
        external_archive_root=world.svc.external_archive_root,
        wire_store=iso_store,
        g0b_registry=world.g,
        registered_editions=world.svc.registered_editions,
    )
    iso_pos_in = n.build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
    iso_pos = iso_svc.register_issued_position(iso_pos_in)
    standalone_cat = f.F6VersionedN9FieldCatalog()

    rec1 = x.publish(world.svc.f6_catalog, p, comp, "SHARED_1")
    rec2 = x.publish(peer_svc.f6_catalog, p, comp, "SHARED_2")
    x.publish(iso_svc.f6_catalog, p, comp, "ISO_SVC_FIELD")
    x.publish(standalone_cat, p, comp, "STANDALONE_FIELD")

    served_shared = p2a.serve(world, f6_bundle=x.wrap(comp))
    emp_shared = p2a.empirical(world)
    unpersisted_dec = p2a.join(world, served_shared, emp_shared)

    served_iso = iso_svc.serve_n9(
        **{
            **world.args,
            "position_candidate": iso_pos,
            "position_input_for_replay": iso_pos_in,
            "f6_bundle": x.wrap(comp),
        }
    )

    expected_deps = {"source_A", "source_B", "source_C", "source_D", "aux:a"}
    check(
        set(rec1["source_dependencies"]) == expected_deps
        and set(rec2["source_dependencies"]) == expected_deps
        and expected_deps <= set(world.svc.claim_sources[served_shared.n9_ref])
        and len(rec1["release_dependencies"]) == 4,
        "Catalog dependencies or N9 claim_sources out of sync",
    )

    if actor == "primary_svc":
        world.svc.withdraw_source(withdraw_target)
    else:
        peer_svc.f6_catalog.withdraw_source(withdraw_target, reason="peer_retire")

    for cat_i, fid in ((world.svc.f6_catalog, "SHARED_1"), (peer_svc.f6_catalog, "SHARED_2")):
        out = x.read(cat_i, fid)
        check(
            out["composed_joint_bounds"] is None
            and out["invalidated_by_withdrawn_sources"] == [withdraw_target]
            and set(out["surviving_sources"]) == {"source_A", "source_B"},
            f"Shared catalog {fid} missed withdrawal: {out}",
        )
    with pytest.raises(p2a.HELD):
        p2a.serve(world, f6_bundle=x.wrap(comp))
    with pytest.raises(p2a.HELD):
        p2a.join(world, served_shared, emp_shared)
    with pytest.raises(p2a.HELD):
        g.project(world, served_shared)
    st_late = n.VersionedPYATDecisionStore(world.tmp / f"unpersisted_{withdraw_target}_{actor}")
    with pytest.raises(p2a.HELD):
        st_late.persist_evaluation(
            version_label="v_blocked",
            bundle=unpersisted_dec,
            wire_store=world.store,
            g0b_registry=world.g,
            recipient_id=p2a.USER,
            data_refs_to_recheck=(p2a.WORLD, p2a.RELEASE),
        )

    # Isolated store and standalone catalog must remain completely unaffected
    check(x.read(iso_svc.f6_catalog, "ISO_SVC_FIELD")["composed_joint_bounds"] is not None, "Isolated service catalog polluted")
    check(x.read(standalone_cat, "STANDALONE_FIELD")["composed_joint_bounds"] is not None, "Standalone catalog polluted")
    n.export_public_seam_offer_from_n9_and_alternative(
        wire_store=iso_store,
        n9_bundle=served_iso,
        public_alternative_option_id="OPT_FORMAL_CREDIT_BUFFER",
        public_alternative_status="FACILITATED",
    )


@pytest.mark.parametrize(
    "scenario",
    [
        "padded_exact_ref_early_block",
        "padded_exact_ref_late_invalidation_and_catalog_locality",
        "distinct_successor_release_usable",
        "saved_history_cold_reopen_invalidation_and_regeneration",
    ],
)
def test_R2K_K02_equivalent_exact_ref_whitespace_catalog_locality_and_saved_history(
    world, scenario: str
) -> None:
    p = x.pair()
    peer_svc = g.peer(world)
    cat = world.svc.f6_catalog

    if scenario == "saved_history_cold_reopen_invalidation_and_regeneration":
        comp = j.extend(p, "source_contributions")
        served_f6 = p2a.serve(world, f6_bundle=x.wrap(comp))
        emp = p2a.empirical(world)
        dec_f6 = p2a.join(world, served_f6, emp)
        _, off_f6 = n.export_public_seam_offer_from_n9_and_alternative(
            wire_store=world.store,
            n9_bundle=served_f6,
            public_alternative_option_id=dec_f6.selected_option_id,
            public_alternative_status=dec_f6.option_statuses[dec_f6.selected_option_id],
        )
        _, _, dec_plain = b.case(world)
        st = n.VersionedPYATDecisionStore(world.tmp / "k02_saved_history")
        st.persist_evaluation(
            version_label="v_f6",
            bundle=dec_f6,
            wire_store=world.store,
            g0b_registry=world.g,
            recipient_id=p2a.USER,
            data_refs_to_recheck=(p2a.WORLD, p2a.RELEASE),
            public_offer=off_f6,
        )
        st.persist_evaluation(
            version_label="v_plain",
            bundle=dec_plain,
            wire_store=world.store,
            g0b_registry=world.g,
            recipient_id=p2a.USER,
            data_refs_to_recheck=(p2a.WORLD, p2a.RELEASE),
        )
        check(len(_all_three_readers(st, dec_f6)[0]) == 3, "Saved F6 Decision+Offer failed baseline reopen")

        # Catalog-local callback retirement must NOT pollute store._withdrawn_sources or saved history
        live_flag = {"ok": True}
        x.publish(cat, (replace(p[0], is_active=lambda: live_flag["ok"]), p[1]), x.compose(p), "LOCAL_CB")
        live_flag["ok"] = False
        check(x.read(cat, "LOCAL_CB")["composed_joint_bounds"] is None, "Catalog callback did not retire field")
        check(not world.store._withdrawn_sources, "Catalog-local callback retirement leaked into wire_store")
        check(len(_all_three_readers(st, dec_f6)[0]) == 3, "Catalog-local callback retirement broke saved Decision")

        # Explicit dependency invalidation of F6_HETEROGENEOUS_COMPOSITION digest revokes dec_f6 + off_f6 across all 3 readers
        f6_dep_ref = next(d["ref"] for d in served_f6.n9_record["dependencies"] if d["kind"] == "F6_HETEROGENEOUS_COMPOSITION")
        st.invalidate_dependency_and_descendants(f6_dep_ref)
        check(not _all_three_readers(st, dec_f6)[0], "F6 dependency invalidation failed to revoke saved F6 Decision")
        check(len(_all_three_readers(st, dec_plain)[0]) == 3, "F6 dependency invalidation harmed sibling plain Decision")
        return

    extra = x.source("source_C", 5, "C", "extra")
    live = {"ok": True}
    native_watch = (replace(extra, is_active=lambda: live["ok"]), p[1])
    x.publish(cat, native_watch, x.compose(native_watch), "WATCH_C")
    x.publish(peer_svc.f6_catalog, native_watch, x.compose(native_watch), "PEER_WATCH_C")

    comp_padded = j.extend(p, "sources")
    rref = comp_padded["sources"][0]["release_ref"]
    rref["kind"] = "  " + rref["kind"] + "\t"
    rref["object_id"] = "\t" + rref["object_id"] + "  "
    rref["content_hash"] = "  " + rref["content_hash"] + "  "
    _rehash(comp_padded)

    if scenario == "padded_exact_ref_early_block":
        live["ok"] = False
        x.read(cat, "WATCH_C")
        with pytest.raises(f.F6CompositionError, match="WITHDRAWN_OR_INACTIVE_SOURCE_CANNOT_PUBLISH_TO_N9:source_C"):
            x.publish(cat, p, comp_padded, "PADDED_EARLY")
    elif scenario == "padded_exact_ref_late_invalidation_and_catalog_locality":
        x.publish(cat, p, comp_padded, "PADDED_LATE")
        live["ok"] = False
        out = x.read(cat, "PADDED_LATE")
        check(
            out["composed_joint_bounds"] is None
            and out["invalidated_by_withdrawn_sources"] == ["source_C"],
            f"Equivalent whitespace ExactRef evaded late retirement: {out}",
        )
        check("source_C" not in world.store._withdrawn_sources, "Callback retirement leaked to shared store")
    else:
        live["ok"] = False
        x.read(cat, "WATCH_C")
        comp_succ = x.compose(p)
        comp_succ["source_contributions"] = [x.source("source_C", 7, "C", "successor_v2").summary_dict()]
        _rehash(comp_succ)
        pub = x.publish(cat, p, comp_succ, "SUCCESSOR_OK")
        check(
            pub["version"] == 2 and x.read(cat, "SUCCESSOR_OK")["composed_joint_bounds"] is not None,
            "Distinct successor release under same source_id was wrongly poisoned",
        )


# ============================================================================
# 4. K03–K05 TENTH-ORDER FALSIFICATION (14 cases)
# ============================================================================
@pytest.mark.parametrize(
    "case_id",
    [
        "alias_source_a_none",
        "alias_source_b_swapped",
        "alias_source_a_warrant_drift",
        "supp_release_ref_none",
        "supp_universe_ref_list",
        "supp_dup_native_release_under_new_label",
        "supp_dup_cross_list_universe_under_new_label",
        "supp_related_nonpositive_grade",
        "supp_marginal_drift",
        "supp_multiline_lf_ancestry_in_contributions",
        "supp_padded_ancestry_in_sources",
        "supp_dup_native_ancestry_across_lists",
        "same_edition_dup_source_id_native_and_supp",
        "legal_cross_edition_same_source_id_reuse",
    ],
)
def test_R2K_K03_K04_K05_contributor_alias_ancestry_and_identity_matrix(world, case_id: str) -> None:
    p = x.pair()
    cat = world.svc.f6_catalog

    if case_id == "legal_cross_edition_same_source_id_reuse":
        p1 = (replace(p[0], ancestry_fingerprint="anc:A1"), replace(p[1], ancestry_fingerprint="anc:B1"))
        c1_comp = x.compose(p1)
        c1_comp["sources"] = [replace(x.source("source_C", 5, "C", "v1"), ancestry_fingerprint="anc:C1").summary_dict()]
        _rehash(c1_comp)
        r1 = x.publish(cat, p1, c1_comp, "EVOLVING")
        s1 = p2a.serve(world, f6_bundle=x.wrap(c1_comp))

        p2 = (
            replace(x.source("source_A", 8, "A", "v2"), ancestry_fingerprint="anc:A2"),
            replace(x.source("source_B", 4, "B", "v2"), ancestry_fingerprint="anc:B2"),
        )
        c2_comp = x.compose(p2)
        c2_comp["source_contributions"] = [
            replace(x.source("source_C", 9, "C", "v2"), ancestry_fingerprint="anc:C2").summary_dict()
        ]
        _rehash(c2_comp)
        r2 = x.publish(cat, p2, c2_comp, "EVOLVING")
        s2 = p2a.serve(world, f6_bundle=x.wrap(c2_comp))
        check(
            r1["version"] == 1
            and r2["version"] == 2
            and s1.n9_ref != s2.n9_ref
            and x.read(cat, "EVOLVING")["version"] == 2,
            "Legal cross-edition source_id reuse with distinct releases failed",
        )
        return

    p_use = (replace(p[0], ancestry_fingerprint="anc:native_L"), p[1]) if case_id == "supp_dup_native_ancestry_across_lists" else p
    comp = x.compose(p_use)
    comp["sources"] = [x.source("source_C", 5, "C", "s_one").summary_dict()]
    comp["source_contributions"] = [x.source("source_D", 6, "D", "s_two").summary_dict()]

    if case_id == "alias_source_a_none":
        comp["source_a"] = None
    elif case_id == "alias_source_b_swapped":
        comp["source_b"] = deepcopy(comp["left_source"])
    elif case_id == "alias_source_a_warrant_drift":
        comp["source_a"] = dict(deepcopy(comp["left_source"]), correspondence_warrant="tampered")
    elif case_id == "supp_release_ref_none":
        comp["sources"][0]["release_ref"] = None
    elif case_id == "supp_universe_ref_list":
        comp["source_contributions"][0]["source_universe_ref"] = ["not", "a", "mapping"]
    elif case_id == "supp_dup_native_release_under_new_label":
        comp["sources"][0]["source_id"] = "brand_new_label_1"
        comp["sources"][0]["release_ref"] = deepcopy(comp["left_source"]["release_ref"])
    elif case_id == "supp_dup_cross_list_universe_under_new_label":
        comp["source_contributions"][0]["source_id"] = "brand_new_label_2"
        comp["source_contributions"][0]["source_universe_ref"] = deepcopy(comp["sources"][0]["source_universe_ref"])
    elif case_id == "supp_related_nonpositive_grade":
        comp["sources"][0]["correspondence_grade"] = "RELATED"
    elif case_id == "supp_marginal_drift":
        comp["source_contributions"][0]["raw_marginal"] = {"numerator": 1, "denominator": 10}
    elif case_id == "supp_multiline_lf_ancestry_in_contributions":
        comp["source_contributions"][0]["ancestry_fingerprint"] = "anc_1\nanc_2"
    elif case_id == "supp_padded_ancestry_in_sources":
        comp["sources"][0]["ancestry_fingerprint"] = " anc_padded "
    elif case_id == "supp_dup_native_ancestry_across_lists":
        comp["source_contributions"][0]["ancestry_fingerprint"] = "anc:native_L"
    elif case_id == "same_edition_dup_source_id_native_and_supp":
        comp["source_contributions"][0]["source_id"] = "source_A"

    _rehash(comp)
    with pytest.raises(f.F6CompositionError):
        x.publish(cat, p_use, comp, "REJECT_CAT")
    with pytest.raises(p2a.BLOCK):
        p2a.serve(world, f6_bundle=x.wrap(comp))
    check(len(cat._editions) == 0, f"Rejected case {case_id} mutated catalog editions")


# ============================================================================
# 5. STATIC, TYPE-HINT, ISOLATED-IMPORT & STANDING-GATE PURITY (4 cases)
# ============================================================================
def test_R2K_PURITY_five_module_ast_zero_assert_div_float_and_coupled_calls() -> None:
    mods = (c1, f7, n, w, f)
    banned = (
        "_test_only_gss_slice_fixture",
        "authored_world_handoff",
        "c175_material_world_preview",
        "construct_parent",
        "researchledger",
        "sorok_owner_dependency",
        "temporal_method_candidate",
        "um_sorok_organism",
    )
    for mod in mods:
        src_path = Path(mod.__file__).resolve()
        tree = ast.parse(src_path.read_text(encoding="utf-8"), filename=src_path.name)
        nodes = list(ast.walk(tree))
        check(not any(isinstance(nd, ast.Assert) for nd in nodes), f"ast.Assert in {src_path.name}")
        check(not any(isinstance(nd, ast.Div) for nd in nodes), f"ast.Div in {src_path.name}")
        check(
            not any(isinstance(nd, ast.Constant) and type(nd.value) is float for nd in nodes),
            f"float literal in {src_path.name}",
        )
        for nd in nodes:
            if isinstance(nd, (ast.Import, ast.ImportFrom)):
                text = ast.unparse(nd).lower()
                check(not any(b_tok in text for b_tok in banned), f"Coupled import in {src_path.name}: {text}")


def test_R2K_PURITY_runtime_type_hints_resolve_across_all_five_production_modules() -> None:
    resolved_total = 0
    for mod in (c1, f7, n, w, f):
        mod_count = 0
        for _, obj in inspect.getmembers(mod):
            if inspect.isfunction(obj) and obj.__module__ == mod.__name__:
                typing.get_type_hints(obj)
                mod_count += 1
            elif inspect.isclass(obj) and obj.__module__ == mod.__name__:
                for _, meth in inspect.getmembers(obj):
                    fn = meth.__func__ if isinstance(meth, (classmethod, staticmethod)) else meth
                    if inspect.isfunction(fn) and fn.__module__ == mod.__name__:
                        typing.get_type_hints(fn)
                        mod_count += 1
        check(mod_count > 0, f"Zero callables inspected in {mod.__name__}")
        resolved_total += mod_count
    check(resolved_total >= 290, f"Expected >=290 resolved callables across 5 modules, got {resolved_total}")


def test_R2K_PURITY_isolated_subprocess_import_loads_zero_coupled_modules_even_when_available() -> None:
    cand_root = Path(n.__file__).resolve().parent
    code = (
        "import importlib, json, sys\n"
        "mods = ['PYAT_C1_CONVERGENCE_GATE','PYAT_F7_HISTORICAL_CHANGE','PYAT_N9_N10W_WORLD_SERVICE',"
        "'PYAT_SEAM_PROPOSED_WIRE_V1','PYAT_F6_CROSS_SOURCE_COMPOSITION']\n"
        "banned = ('_test_only_gss_slice_fixture','authored_world_handoff','c175_material_world_preview',"
        "'construct_parent','researchledger','sorok_owner_dependency','temporal_method_candidate','um_sorok_organism')\n"
        "for m in mods:\n"
        "    importlib.import_module(m)\n"
        "coupled = sorted(k for k in sys.modules if any(b in k.lower() for b in banned))\n"
        "origins = {m: sys.modules[m].__file__ for m in mods}\n"
        "print(json.dumps({'coupled': coupled, 'origins': origins}))\n"
    )
    env = {
        k: v for k, v in os.environ.items() if k in ("HOME", "PATH", "LANG", "LC_ALL", "TMPDIR")
    }
    py_entries = [str(cand_root), *[p for p in sys.path if p and Path(p).exists()]]
    env.update(
        PYTHONDONTWRITEBYTECODE="1",
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        PYTHONHASHSEED=os.environ.get("PYTHONHASHSEED", "5"),
        PYTHONPATH=os.pathsep.join(py_entries),
    )
    cmd = [sys.executable, "-B", *(["-O"] if sys.flags.optimize else []), "-c", code]
    proc = subprocess.run(cmd, cwd=str(cand_root), env=env, capture_output=True, text=True, check=False)
    check(proc.returncode == 0, f"Isolated import subprocess failed: {proc.stderr}")
    payload = json.loads(proc.stdout)
    check(payload["coupled"] == [], f"Coupled modules loaded in isolated process: {payload['coupled']}")
    for m_name, m_file in payload["origins"].items():
        check(Path(m_file).resolve().parent == cand_root, f"Shadow origin for {m_name}: {m_file}")


def test_R2K_PURITY_standing_hard_gates_and_wp3_sealed_root_lock_unchanged(world) -> None:
    expected_lock = {
        "contracts_sha256": "cabdfe33212601041a075d436ccad697e5e431af5daf66245f4c2889c58dffe1",
        "integral_sha256": "d539b8053cac457673ef23fc3638178fc1e0f42136e2d813b968c64ea3f52aef",
        "contract0_sha256": "65358cad81dd0cd6d4cac30ee7b35403774f5eae377cb340ffef5f8e9156f28b",
        "contract1_sha256": "463d82bd26817be125a3dad56d621a611425b5f92783e095b20768a21dd5fb24",
    }
    check(dict(w.WP3_SEALED_ROOT_LOCK) == expected_lock, "WP3_SEALED_ROOT_LOCK mutated")
    check(c1.PIN_REGISTER["P"]["receiving_hold"] == "HQ_CURRENTNESS_HOLD", "HQ_CURRENTNESS_HOLD mutated")
    args = p2a.boundary(world)
    res_write = w.evaluate_seam_boundary_request(operation="WRITE", **args)
    check(
        res_write["disposition"] == "REJECTED"
        and res_write["reason_code"] == "ARCHITECTURE_ADMISSION_CLOSED"
        and res_write["effect_count"] == 0,
        f"Standing SEAM WRITE gate weakened: {res_write}",
    )
    with pytest.raises(w.WireValidationError, match="STANDING_GATE_VIOLATION_ADMISSION_MUST_REMAIN_CLOSED"):
        w.evaluate_seam_boundary_request(operation="READ", architecture_admission_state="OPEN", **args)
