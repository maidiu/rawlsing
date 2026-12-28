"""Carbon Independent C3 Round-2i Eighth-Order Falsification & Positive Control Suite for Immutable Order 5 R9.

Placed strictly outside the immutable 880-file R9 tree (`27c20a1208cea2f0a81336399eb951bfe079fb9bc656a142e78af1e30af44ccd`).
Zero `ast.Assert` statements so every check executes identically under `python3 -B` and `python3 -B -O`.

Structure (40 cases total):
  - Positive eighth-order controls (28 cases, `test_J_POS01..05`):
      * I01 nested edition snapshot, sampling bounds, active/inactive reads, and edition-hash consistency (4 cases)
      * I02 same-label varied sealed releases/universes across multiple fields, both orders, and independent liveness (4 cases)
      * I03 fresh-interpreter regeneration from authorized S04 inputs + persisted F6 Decision cold-reopen across subprocesses (4 cases)
      * I03 simultaneous multi-surface tamper of receipts, target domains, constraints, provenance, bounds, and legacy rows (6 cases)
      * I04 shared-wire-store catalog withdrawal binding (early/late, primary/auxiliary/panel, peer/reconstructed, join/project/persist) + isolated controls (10 cases)
  - Negative eighth-order falsification witnesses (12 cases, `test_J01..J03`):
      * J01 (4 cases): Plain & one-sided `producer_ref` receipts permit post-hoc `ancestry_fingerprint` forgery, duplicate-ancestry catalog publication, and whitespace/non-string ancestry acceptance
      * J02 (3 cases): `F6VersionedN9FieldCatalog` multi-edition field poisoning on superseded v1 retirement/withdrawal & unlatched inactivated-release resurrection across fields
      * J03 (5 cases): Token-validation asymmetry between `F6SourceContribution`/`F6AdditionalConstraint`/`F6VersionedN9FieldCatalog` and `TypedWireStore.withdraw_source_claims` admits permanently un-withdrawable fields on service-owned catalogs and whitespace-padded no-op withdrawals on standalone catalogs
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
import json
import subprocess
import sys

import pytest

import PYAT_F6_CROSS_SOURCE_COMPOSITION as f
import PYAT_N9_N10W_WORLD_SERVICE as n
import PYAT_SEAM_PROPOSED_WIRE_V1 as w
from rawlsing_next.pre553_empirical_objects import semantic_hash
import test_REVIEWER_B_C3_R8_CROSSCHECK as x
import test_REVIEWER_B_C3_ROUND2_ORDER5 as p2a
import test_REVIEWER_B_C3_ROUND2B_ORDER5 as b
import test_REVIEWER_B_C3_ROUND2G_ORDER5_R7 as g
import test_REVIEWER_CARBON_C3_ROUND2F_ORDER5_R6 as r2f

world = p2a.world


def check(cond: object, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def _rehash(comp: dict) -> dict:
    comp["composition_hash"] = semantic_hash({k: v for k, v in comp.items() if k != "composition_hash"})
    return comp


# ============================================================================
# POSITIVE CONTROLS (28 cases): I01..I04 Verification & Carrier Boundary Suitability
# ============================================================================
@pytest.mark.parametrize(
    "mutation_surface",
    ["b_given_a", "covered_b_given_a", "simultaneous_coverage", "inactive_survivor_nested"],
)
def test_J_POS01_edition_snapshot_sampling_and_inactive_hash_consistency(world, mutation_surface: str) -> None:
    si_l = f.F6IssuedSamplingInterval(F(3, 5), F(4, 5), F(1, 40), "clopper_pearson", "auth_l")
    si_r = f.F6IssuedSamplingInterval(F(1, 2), F(7, 10), F(1, 40), "clopper_pearson", "auth_r")
    p_raw = x.pair()
    p = (replace(p_raw[0], sampling_interval=si_l), replace(p_raw[1], sampling_interval=si_r))
    comp = f.compose_f6_heterogeneous_sources(
        *p,
        target_construct="pair_cov",
        common_target_population="test",
        common_territory_iso3="BHR",
        common_period="2006",
        common_unit="PROBABILITY",
        common_target_warrant="warrant_cov",
        covered_subprobability=F(4, 5),
        stratum_overlap_state="COMMON_COVERED_SUBPOPULATION_WITH_UNCOVERED_RESIDUAL",
    )
    cat = world.svc.f6_catalog
    pub = x.publish(cat, p, comp, "FIELD_SNAP")
    expected_ed_hash = semantic_hash({k: v for k, v in pub.items() if k != "n9_edition_hash"})
    check(pub["n9_edition_hash"] == expected_ed_hash, "Edition hash mismatch at publication")

    # Verify threshold consistency against the exact frozen edition bounds [6/25, 4/5] (lo=0.24, hi=0.80)
    r_low = cat.read_for_n9_consumer("FIELD_SNAP", joint_decision_threshold=F(1, 5))
    r_mid = cat.read_for_n9_consumer("FIELD_SNAP", joint_decision_threshold=F(1, 2))
    r_high = cat.read_for_n9_consumer("FIELD_SNAP", joint_decision_threshold=F(9, 10))
    check(
        r_low["consumer_decision"] == "ROBUST_YES_ABOVE_THRESHOLD"
        and r_mid["consumer_decision"] == "DISCRIMINATING_JOINT_EVIDENCE_NEEDED"
        and r_high["consumer_decision"] == "ROBUST_NO_BELOW_THRESHOLD"
        and r_low["n9_edition_hash"] == r_mid["n9_edition_hash"] == r_high["n9_edition_hash"] == expected_ed_hash,
        "Threshold decisions or edition hashes inconsistent",
    )

    baseline_json = json.dumps(r_mid, sort_keys=True)
    if mutation_surface == "b_given_a":
        r_mid["b_given_a_bounds"]["lower"]["numerator"] = 999
        pub["identification_bounds"]["whole_target_B_GIVEN_A_including_uncovered_mass"]["lower"]["numerator"] = 999
    elif mutation_surface == "covered_b_given_a":
        r_mid["covered_stratum_b_given_a_bounds"]["upper"]["numerator"] = 0
    elif mutation_surface == "simultaneous_coverage":
        r_mid["sampling_parameter_bounds"]["simultaneous_coverage_lower_bound"]["numerator"] = 0
        comp["sampling_parameter_bounds"]["simultaneous_coverage_lower_bound"]["numerator"] = 0
    else:
        cat.withdraw_source(p[1].source_id, reason="retire_b")
        inv_first = cat.read_for_n9_consumer("FIELD_SNAP")
        inv_expected = json.dumps(inv_first, sort_keys=True)
        inv_first["surviving_sources"][p[0].source_id]["sampling_interval"]["lower"]["numerator"] = 999
        inv_first["invalidated_by_withdrawn_sources"].append("bogus")
        check(
            json.dumps(cat.read_for_n9_consumer("FIELD_SNAP"), sort_keys=True) == inv_expected,
            "Mutating inactive survivor dict corrupted subsequent catalog reads",
        )
        return

    after = cat.read_for_n9_consumer("FIELD_SNAP", joint_decision_threshold=F(1, 2))
    check(json.dumps(after, sort_keys=True) == baseline_json, "External nested dict mutation leaked into catalog edition")


@pytest.mark.parametrize("reverse_order", [False, True])
@pytest.mark.parametrize("inactivate_which", ["high_release", "low_release"])
def test_J_POS02_same_label_multi_field_sealed_releases_both_orders_and_liveness(
    world, reverse_order: bool, inactivate_which: str
) -> None:
    cat = f.F6VersionedN9FieldCatalog()
    live = {"high_release": True, "low_release": True}
    b_src = x.source("shared_B", 8, "B", "b_v1")
    a_high = replace(x.source("shared_A", 9, "A", "a_high_rel"), is_active=lambda: live["high_release"])
    a_low = replace(x.source("shared_A", 1, "A", "a_low_rel"), is_active=lambda: live["low_release"])
    check(
        a_high.release_ref.content_hash != a_low.release_ref.content_hash
        and a_high.source_universe_ref.content_hash != a_low.source_universe_ref.content_hash,
        "Expected distinct sealed releases and universes under same source_id",
    )

    c_high = x.compose((a_high, b_src))
    c_low = x.compose((a_low, b_src))
    items = [("FIELD_HIGH", (a_high, b_src), c_high), ("FIELD_LOW", (a_low, b_src), c_low)]
    if reverse_order:
        items = list(reversed(items))
    for fid, pair_i, comp_i in items:
        x.publish(cat, pair_i, comp_i, fid)

    check(
        cat.read_for_n9_consumer("FIELD_HIGH", joint_decision_threshold=F(3, 5))["consumer_decision"]
        == "ROBUST_YES_ABOVE_THRESHOLD"
        and cat.read_for_n9_consumer("FIELD_LOW", joint_decision_threshold=F(3, 5))["consumer_decision"]
        == "ROBUST_NO_BELOW_THRESHOLD",
        "Same-label distinct sealed releases conflated across fields",
    )

    live[inactivate_which] = False
    dead_fid = "FIELD_HIGH" if inactivate_which == "high_release" else "FIELD_LOW"
    kept_fid = "FIELD_LOW" if inactivate_which == "high_release" else "FIELD_HIGH"
    check(cat.read_for_n9_consumer(dead_fid)["composed_joint_bounds"] is None, "Inactivated release remained active")
    check(cat.read_for_n9_consumer(kept_fid)["composed_joint_bounds"] is not None, "Sibling release wrongly invalidated")


@pytest.mark.parametrize("with_aux", [False, True])
@pytest.mark.parametrize("surface", ["fresh_interpreter_regeneration", "persisted_decision_cold_subprocess"])
def test_J_POS03_fresh_interpreter_regeneration_and_persisted_f6_decision_cold_reopen(
    world, with_aux: bool, surface: str
) -> None:
    p = x.pair()
    comp = x.compose(p, aux=with_aux)
    if surface == "fresh_interpreter_regeneration":
        wire_json = json.dumps(comp, sort_keys=True)
        sub_code = (
            "import json, sys\n"
            "import PYAT_F6_CROSS_SOURCE_COMPOSITION as f\n"
            "import test_REVIEWER_B_C3_R8_CROSSCHECK as x\n"
            "incoming = json.loads(sys.stdin.read())\n"
            "blocked = False\n"
            "try:\n"
            "    f.f6_constraint_source_ids(incoming)\n"
            "except f.F6CompositionError as exc:\n"
            "    blocked = 'UNKNOWN_OR_MISMATCHED_PRODUCER_RECEIPT' in str(exc)\n"
            "if not blocked:\n"
            "    raise SystemExit(3)\n"
            f"regen = x.compose(x.pair(), aux={with_aux!r})\n"
            "if regen != incoming:\n"
            "    raise SystemExit(4)\n"
            "sids = f.f6_constraint_source_ids(incoming)\n"
            f"if ('aux:a' in sids) != {with_aux!r}:\n"
            "    raise SystemExit(5)\n"
            "sys.stdout.write(json.dumps({'regenerated_hash': regen['composition_hash'], 'sids': sorted(sids)}))\n"
        )
        cmd = [sys.executable, "-B"] + (["-O"] if sys.flags.optimize else []) + ["-c", sub_code]
        proc = subprocess.run(cmd, input=wire_json, text=True, capture_output=True, check=False)
        check(proc.returncode == 0, f"Subprocess regeneration check failed ({proc.returncode}): {proc.stderr}")
        out = json.loads(proc.stdout)
        check(out["regenerated_hash"] == comp["composition_hash"], "Regenerated composition_hash drifted")
        return

    served = p2a.serve(world, f6_bundle=x.wrap(comp))
    emp = p2a.empirical(world)
    dec = p2a.join(world, served, emp)
    _, pub_off = n.export_public_seam_offer_from_n9_and_alternative(
        wire_store=world.store,
        n9_bundle=served,
        public_alternative_option_id=dec.selected_option_id,
        public_alternative_status=dec.option_statuses[dec.selected_option_id],
    )
    st = n.VersionedPYATDecisionStore(world.tmp / f"st_cold_f6_{with_aux}")
    r2f.save_decision(world, st, dec, offer=pub_off)
    cold = b.cold_read(st, dec)
    check(
        cold["returncode"] == 0 and cold["decision_ref"] == dec.decision_ref,
        f"Persisted F6 Decision failed subprocess cold-reopen: {cold}",
    )


@pytest.mark.parametrize(
    "attack",
    [
        "swap_receipt_and_bounds_together",
        "edit_target_territory_with_rehash",
        "edit_covered_subprobability_with_rehash",
        "swap_constraint_warrant_and_bounds",
        "inject_nonstring_producer_ref",
        "legacy_additive_with_intact_premises_on_plain",
    ],
)
def test_J_POS04_joint_tamper_of_receipt_domain_constraints_provenance_and_bounds(world, attack: str) -> None:
    p = x.pair()
    plain = x.compose(p, aux=False)
    constrained = x.compose(p, aux=True)

    if attack == "legacy_additive_with_intact_premises_on_plain":
        leg = deepcopy(plain)
        leg["additional_assumptions"] = [*plain["additional_assumptions"], "ADDITIONAL_CONSTRAINT:legacy_aux:warrant1"]
        _rehash(leg)
        check(f.f6_constraint_source_ids(leg) == {"legacy_aux"}, "Additive legacy constraint on plain bundle failed")
        pub = x.publish(world.svc.f6_catalog, p, leg, "LEGACY_PLAIN_ADD")
        check("legacy_aux" in pub["source_dependencies"], "Catalog omitted additive legacy dependency")
        served = p2a.serve(world, f6_bundle=x.wrap(leg))
        world.svc.f6_catalog.withdraw_source("legacy_aux", reason="retire_legacy")
        check(x.read(world.svc.f6_catalog, "LEGACY_PLAIN_ADD")["composed_joint_bounds"] is None, "Catalog stayed live")
        with pytest.raises(p2a.HELD):
            g.project(world, served)
        return

    bad = deepcopy(constrained)
    if attack == "swap_receipt_and_bounds_together":
        other_p = (x.source("source_A", 8, "A", "alt"), p[1])
        other_c = x.compose(other_p, aux=True)
        bad["producer_ref"] = other_c["producer_ref"]
        bad["identification_bounds"] = deepcopy(other_c["identification_bounds"])
    elif attack == "edit_target_territory_with_rehash":
        bad["requested_common_target"]["territory_iso3"] = "LBN"
    elif attack == "edit_covered_subprobability_with_rehash":
        bad["covered_subprobability"] = {"numerator": 1, "denominator": 2}
        bad["uncovered_target_mass"] = {"numerator": 1, "denominator": 2}
    elif attack == "swap_constraint_warrant_and_bounds":
        bad["additional_assumptions"][-1]["warrant"] = "forged_warrant"
        bad["identification_bounds"] = deepcopy(plain["identification_bounds"])
    else:
        bad["producer_ref"] = 12345

    _rehash(bad)
    with pytest.raises(f.F6CompositionError):
        x.publish(world.svc.f6_catalog, p, bad, "TAMPER_FIELD")
    with pytest.raises(p2a.BLOCK):
        p2a.serve(world, f6_bundle=x.wrap(bad))


@pytest.mark.parametrize("timing", ["early", "late"])
@pytest.mark.parametrize(
    "target_and_actor",
    [
        ("source_A", "own_catalog"),
        ("aux:a", "peer_catalog"),
        ("source_B", "reconstructed_catalog"),
        ("isolated_standalone_control", "standalone"),
        ("separate_wire_store_control", "other_store"),
    ],
)
def test_J_POS05_shared_wire_store_catalog_withdrawal_matrix_and_isolation_controls(
    world, timing: str, target_and_actor: str,
) -> None:
    target, actor = target_and_actor
    p = x.pair()
    c_main = x.compose(p, aux=True)
    p_unrel = (x.source("unrel_X", 7, "A", "u1"), x.source("unrel_Y", 6, "B", "u1"))
    c_unrel = x.compose(p_unrel, aux=False)

    emp = p2a.empirical(world)
    unrel_n9 = p2a.serve(world, f6_bundle=x.wrap(c_unrel))
    x.publish(world.svc.f6_catalog, p_unrel, c_unrel, "UNRELATED_FIELD")

    if actor in ("standalone", "other_store"):
        iso_cat = (
            f.F6VersionedN9FieldCatalog()
            if actor == "standalone"
            else n.N9WorldService(
                external_archive_root=world.tmp / f"other_{timing}",
                wire_store=w.TypedWireStore(),
                g0b_registry=world.g,
                registered_editions={(p2a.WORLD, "C3E"): p2a.h("edition")},
            ).f6_catalog
        )
        if timing == "early":
            iso_cat.withdraw_source("aux:a", reason="isolated_early")
        else:
            x.publish(iso_cat, p, c_main, "ISO_MAIN")
            iso_cat.withdraw_source("aux:a", reason="isolated_late")
            check(x.read(iso_cat, "ISO_MAIN")["composed_joint_bounds"] is None, "Isolated catalog failed to withdraw")
        x.publish(world.svc.f6_catalog, p, c_main, "WORLD_MAIN")
        main_n9 = p2a.serve(world, f6_bundle=x.wrap(c_main))
        main_dec = p2a.join(world, main_n9, emp)
        check(x.read(world.svc.f6_catalog, "WORLD_MAIN")["composed_joint_bounds"] is not None, "Cross-store leak")
        check(g.project(world, main_n9)["kind"] == "PUBLIC_ALTERNATIVE", "Cross-store blocked public projection")
        st_ok = n.VersionedPYATDecisionStore(world.tmp / f"st_iso_ok_{actor}_{timing}")
        check(r2f.save_decision(world, st_ok, main_dec)["decision_ref"] == main_dec.decision_ref, "Persist blocked")
        return

    peer_svc = g.peer(world)
    if timing == "early":
        cat_actor = world.svc.f6_catalog if actor == "own_catalog" else peer_svc.f6_catalog
        cat_actor.withdraw_source(target, reason="early_shared_withdrawal")
        with pytest.raises(f.F6CompositionError):
            x.publish(world.svc.f6_catalog, p, c_main, "MAIN_EARLY")
        with pytest.raises(f.F6CompositionError):
            x.publish(g.peer(world).f6_catalog, p, c_main, "MAIN_EARLY_RECON")
        with pytest.raises(p2a.HELD):
            p2a.serve(world, f6_bundle=x.wrap(c_main))
    else:
        x.publish(world.svc.f6_catalog, p, c_main, "MAIN_LATE")
        x.publish(peer_svc.f6_catalog, p, c_main, "MAIN_LATE")
        served = p2a.serve(world, f6_bundle=x.wrap(c_main))
        dec = p2a.join(world, served, emp)
        recon_svc = g.peer(world)
        cat_actor = {
            "own_catalog": world.svc.f6_catalog,
            "peer_catalog": peer_svc.f6_catalog,
            "reconstructed_catalog": recon_svc.f6_catalog,
        }[actor]
        cat_actor.withdraw_source(target, reason="late_shared_withdrawal")
        for cat_i in (world.svc.f6_catalog, peer_svc.f6_catalog):
            check(x.read(cat_i, "MAIN_LATE")["composed_joint_bounds"] is None, "Shared catalog missed withdrawal")
        with pytest.raises(p2a.HELD):
            p2a.join(world, served, emp)
        with pytest.raises(p2a.HELD):
            g.project(world, served)
        st_blk = n.VersionedPYATDecisionStore(world.tmp / f"st_blk_{actor}")
        with pytest.raises(p2a.HELD):
            r2f.save_decision(world, st_blk, dec)

    # Unrelated claims on the same store must stay active
    check(
        x.read(world.svc.f6_catalog, "UNRELATED_FIELD")["composed_joint_bounds"] is not None,
        "Unrelated catalog field invalidated",
    )
    check(p2a.join(world, unrel_n9, emp).selected_option_id == p2a.CREDIT, "Unrelated N9 join blocked")


# ============================================================================
# NEGATIVE FALSIFICATION WITNESSES (12 cases): Eighth-Order P-Class Findings J01..J03
# ============================================================================

# --- J01 (4 cases): Plain & One-Sided producer_ref Ancestry Forgery & Duplicate-Ancestry Catalog Publication ---
@pytest.mark.parametrize(
    "j01_case",
    [
        "plain_receipt_duplicate_ancestry_published_in_catalog",
        "derived_one_sided_receipt_duplicate_ancestry_published_in_catalog",
        "plain_receipt_whitespace_or_nonstr_ancestry_accepted_by_f6_constraint_source_ids",
        "plain_receipt_unissued_nonempty_ancestry_published_in_catalog_without_producer_ref",
    ],
)
def test_J01_f6_receipt_and_catalog_reject_forged_duplicate_or_malformed_ancestry(world, j01_case: str) -> None:
    p = x.pair()
    cat = f.F6VersionedN9FieldCatalog()

    if j01_case == "plain_receipt_duplicate_ancestry_published_in_catalog":
        dup_l = replace(p[0], ancestry_fingerprint="SHARED_WAVE_ANCESTRY_1")
        dup_r = replace(p[1], ancestry_fingerprint="SHARED_WAVE_ANCESTRY_1")
        with pytest.raises(f.F6CompositionError, match="DUPLICATE_SOURCE_ANCESTRY"):
            x.compose((dup_l, dup_r))

        forged = deepcopy(x.compose(p))
        forged["left_source"]["ancestry_fingerprint"] = "SHARED_WAVE_ANCESTRY_1"
        forged["right_source"]["ancestry_fingerprint"] = "SHARED_WAVE_ANCESTRY_1"
        _rehash(forged)
        with pytest.raises(f.F6CompositionError):
            x.publish(cat, (dup_l, dup_r), forged, "FORGED_DUP_PLAIN")
        return

    if j01_case == "derived_one_sided_receipt_duplicate_ancestry_published_in_catalog":
        left_anc = replace(p[0], ancestry_fingerprint="ANC_ONE_SIDED_DUP")
        dup_r = replace(p[1], ancestry_fingerprint="ANC_ONE_SIDED_DUP")
        issued_one_sided = x.compose((left_anc, p[1]))
        check("producer_ref" in issued_one_sided, "Expected producer_ref when left ancestry is non-empty")

        forged = deepcopy(issued_one_sided)
        forged["right_source"]["ancestry_fingerprint"] = "ANC_ONE_SIDED_DUP"
        _rehash(forged)
        with pytest.raises(f.F6CompositionError):
            x.publish(cat, (left_anc, dup_r), forged, "FORGED_DUP_DERIVED")
        return

    if j01_case == "plain_receipt_whitespace_or_nonstr_ancestry_accepted_by_f6_constraint_source_ids":
        for bad_fp in ("  padded_ancestry  ", "\u00a0anc", 0, None):
            forged = deepcopy(x.compose(p))
            forged["left_source"]["ancestry_fingerprint"] = bad_fp
            _rehash(forged)
            with pytest.raises(f.F6CompositionError):
                f.f6_constraint_source_ids(forged)
        return

    # plain_receipt_unissued_nonempty_ancestry_published_in_catalog_without_producer_ref
    anc_l = replace(p[0], ancestry_fingerprint="UNISSUED_ANC_L")
    anc_r = replace(p[1], ancestry_fingerprint="UNISSUED_ANC_R")
    forged = deepcopy(x.compose(p))
    check("producer_ref" not in forged, "Plain receipt should omit producer_ref")
    forged["left_source"]["ancestry_fingerprint"] = "UNISSUED_ANC_L"
    forged["right_source"]["ancestry_fingerprint"] = "UNISSUED_ANC_R"
    _rehash(forged)
    with pytest.raises(f.F6CompositionError):
        x.publish(cat, (anc_l, anc_r), forged, "FORGED_NO_PRODUCER_REF")


# --- J02 (3 cases): Multi-Edition Superseded Field Poisoning & Unlatched Release Resurrection ---
@pytest.mark.parametrize(
    "j02_case",
    [
        "active_v2_field_locked_out_of_v3_after_superseded_v1_release_retired",
        "active_v2_field_locked_out_of_v3_after_superseded_v1_aux_source_withdrawn",
        "inactivated_release_callback_resurrected_on_second_field",
    ],
)
def test_J02_catalog_multi_edition_progression_and_release_inactivation_latch(world, j02_case: str) -> None:
    p_base = x.pair()
    cat = f.F6VersionedN9FieldCatalog()

    if j02_case == "active_v2_field_locked_out_of_v3_after_superseded_v1_release_retired":
        live = {"2006": True, "2009": True, "2012": True}
        s_2006 = replace(x.source("source_A", 7, "A", "rel_2006"), is_active=lambda: live["2006"])
        s_2009 = replace(x.source("source_A", 6, "A", "rel_2009"), is_active=lambda: live["2009"])
        s_2012 = replace(x.source("source_A", 8, "A", "rel_2012"), is_active=lambda: live["2012"])

        x.publish(cat, (s_2006, p_base[1]), x.compose((s_2006, p_base[1])), "Q_SERIES")
        x.publish(cat, (s_2009, p_base[1]), x.compose((s_2009, p_base[1])), "Q_SERIES")
        live["2006"] = False
        cur = cat.read_for_n9_consumer("Q_SERIES")
        check(
            cur["version"] == 2 and cur["state"] == "ACTIVE_VERSIONED_F6_COMPOSED_FIELD",
            "Version 2 should remain active when superseded 2006 release retires",
        )
        v3 = x.publish(cat, (s_2012, p_base[1]), x.compose((s_2012, p_base[1])), "Q_SERIES")
        check(v3["version"] == 3, f"Expected version 3 on active Q_SERIES, got {v3}")
        return

    if j02_case == "active_v2_field_locked_out_of_v3_after_superseded_v1_aux_source_withdrawn":
        s_2012 = x.source("source_A", 8, "A", "rel_2012")
        x.publish(cat, p_base, x.compose(p_base, aux=True), "Q_EVOLVED")
        x.publish(cat, p_base, x.compose(p_base, aux=False), "Q_EVOLVED")
        cat.withdraw_source("aux:a", reason="retire_v1_only_aux")
        cur = cat.read_for_n9_consumer("Q_EVOLVED")
        check(
            cur["version"] == 2 and cur["state"] == "ACTIVE_VERSIONED_F6_COMPOSED_FIELD",
            "Version 2 without aux:a should remain active",
        )
        v3 = x.publish(cat, (s_2012, p_base[1]), x.compose((s_2012, p_base[1])), "Q_EVOLVED")
        check(v3["version"] == 3, f"Expected version 3 on active Q_EVOLVED, got {v3}")
        return

    # inactivated_release_callback_resurrected_on_second_field
    flags = {"r1": True}
    s_flaky = replace(p_base[0], is_active=lambda: flags["r1"])
    c_flaky = x.compose((s_flaky, p_base[1]))
    x.publish(cat, (s_flaky, p_base[1]), c_flaky, "F_FIRST")
    flags["r1"] = False
    check(cat.read_for_n9_consumer("F_FIRST")["composed_joint_bounds"] is None, "F_FIRST did not latch inactive")
    flags["r1"] = True
    check(cat.read_for_n9_consumer("F_FIRST")["composed_joint_bounds"] is None, "F_FIRST reopened after latch")
    with pytest.raises(f.F6CompositionError):
        x.publish(cat, (s_flaky, p_base[1]), c_flaky, "F_RESURRECT_SAME_RELEASE")


# --- J03 (5 cases): Un-Withdrawable Non-Token source_id Injection & Standalone Whitespace Asymmetry ---
@pytest.mark.parametrize(
    "j03_case,bad_source_id,is_auxiliary",
    [
        ("padded_primary_source_id", " source_A ", False),
        ("slash_path_primary_source_id", "/source_A", False),
        ("url_auxiliary_constraint_source_id", "http://aux", True),
        ("multiline_auxiliary_constraint_source_id", "aux\na", True),
        ("standalone_padded_withdraw_source", " aux:a ", True),
    ],
)
def test_J03_f6_source_and_catalog_enforce_withdrawable_token_grammar(
    world, j03_case: str, bad_source_id: str, is_auxiliary: bool
) -> None:
    p = x.pair()
    if j03_case == "standalone_padded_withdraw_source":
        solo = f.F6VersionedN9FieldCatalog()
        x.publish(solo, p, x.compose(p, aux=True), "F_SOLO")
        with pytest.raises((f.F6CompositionError, w.WireValidationError)):
            solo.withdraw_source(bad_source_id, reason="padded_withdrawal_must_fail_closed")
        return

    # Either producer/catalog construction/publication rejects bad_source_id up front,
    # OR if admitted, service-owned catalog withdrawal MUST succeed without crashing and invalidate the field!
    try:
        if not is_auxiliary:
            bad_left = replace(p[0], source_id=bad_source_id)
            comp = x.compose((bad_left, p[1]))
            x.publish(world.svc.f6_catalog, (bad_left, p[1]), comp, "F_BAD_ID")
        else:
            ac = f.F6AdditionalConstraint(
                source_id=bad_source_id,
                event_axes=("A", "B"),
                event_cells=((1, 1),),
                lower=F(2, 5),
                upper=F(2, 5),
                warrant="warrant_ok",
            )
            comp = f.compose_f6_heterogeneous_sources(
                *p,
                target_construct="pair",
                common_target_population="test",
                common_territory_iso3="BHR",
                common_period="2006",
                common_unit="PROBABILITY",
                common_target_warrant="generated",
                additional_constraints=(ac,),
            )
            x.publish(world.svc.f6_catalog, p, comp, "F_BAD_ID")
    except (f.F6CompositionError, w.WireValidationError):
        return

    # If publication succeeded, withdraw_source MUST NOT crash and MUST transition the field to invalidated!
    world.svc.f6_catalog.withdraw_source(bad_source_id, reason="errata_revocation")
    after = world.svc.f6_catalog.read_for_n9_consumer("F_BAD_ID")
    check(
        after["composed_joint_bounds"] is None,
        f"Published {j03_case} ({bad_source_id!r}) remained active and un-withdrawable on service-owned catalog!",
    )
