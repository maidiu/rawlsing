"""End-to-end Deliverable 1 verification suite for DUNYĀ I (Checks 1–6)."""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
from typing import Any

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))

from dunya_i.manifest import (  # type: ignore
    CONSTRUCTION_ROOT,
    ENGINE_AUTHORITY,
    canonical_json,
    setup_paths,
    sha256_file,
    sha256_json,
    verify_frozen_controls,
)
from dunya_i.neighbor_port import (  # type: ignore
    DunyaLiveTurnSession,
    SALWA_HOUSE_SENSORY_GEOMETRY,
    assert_zero_private_leakage,
    research_audit_surface,
)
from dunya_i.situation import SituationAuditor, SituationBuilder  # type: ignore
from dunya_i.smr_household import (  # type: ignore
    initialize_smr_dunya_household,
    run_three_arm_rima_witnessing_comparison,
)
from dunya_i.transaction import (  # type: ignore
    DunyaRuntime,
    guard_foreign_runtime_mutation,
    load_participant,
    remove_center_exercise,
)

setup_paths()
from germ import View  # type: ignore
from neighbor_runtime import EncounterRefusal, NeighborEncounter  # type: ignore
from um_sorok_organism.storage import Conflict  # type: ignore


def _need(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def _run_wp2_and_wp1_against_priority_fixture() -> tuple[dict[str, Any], dict[str, Any]]:
    """Run Astra High's exact ('bell','lamp') vs ('bell','lamp','cart') and 99->100 checks."""
    extra_dirs = [str(CONSTRUCTION_ROOT / "astra_nucleus"), str(CONSTRUCTION_ROOT / "astra_smr")]
    added = []
    for d in reversed(extra_dirs):
        if d not in sys.path:
            sys.path.insert(1, d)
            added.append(d)
    try:
        import priority  # type: ignore

        world_pair, _, _ = priority._pair(("bell", "lamp"), ("cart",))
        p_m = world_pair.people[priority.M]
        room = tuple(priority.ROOM)

        # Case 1: Present cues ('bell', 'lamp') -> ambiguous cue for Course 1, 2 contenders, shared start 16/48
        priority._fresh(world_pair)
        v_bl = world_pair.surfaces["same"].view("same", room + ("bell", "lamp"), False, True, True)
        att_bl = p_m.prepare(v_bl)
        wp2_bl = SituationAuditor.audit_wp2(p_m, v_bl, att_bl)
        _need(
            wp2_bl["surviving_precedence_contenders"] == 2
            and att_bl.words == ("16/48",)
            and any(wp2_bl["course_cue_derivation_ambiguous"].values()),
            f"WP-2 ('bell','lamp') mismatch: {wp2_bl}, words={att_bl.words}",
        )

        # Case 2: Present cues ('bell', 'lamp', 'cart') -> Course 1 cue still ambiguous, yet 'cart' selects 1 course (51/13)!
        v_blc = world_pair.surfaces["same"].view("same", room + ("bell", "lamp", "cart"), False, True, True)
        att_blc = p_m.prepare(v_blc)
        wp2_blc = SituationAuditor.audit_wp2(p_m, v_blc, att_blc)
        _need(
            wp2_blc["surviving_precedence_contenders"] == 1
            and att_blc.words[-1] == "51/13"
            and any(wp2_blc["course_cue_derivation_ambiguous"].values())
            and wp2_blc["final_resolution_state"] == "unique_course",
            f"WP-2 ('bell','lamp','cart') false-positive separation failed: {wp2_blc}, words={att_blc.words}",
        )

        # WP-1 check: change unreached tray capacity 99 -> 100 on 'same'
        v_wp1 = View(
            (16, 100),
            (0, 0),
            v_blc.milieu,
            "same",
            matter=v_blc.matter,
            beside=v_blc.beside,
            pulse=(),
            handles=v_blc.handles,
            sample=(16, 100, 48, 0),
        )
        wp1_audit = SituationAuditor.audit_wp1(p_m, v_wp1)
        att_wp1 = p_m.prepare(v_wp1)
        _need(
            wp1_audit["flag"] == "WP1_SAMPLE_DRIFT_WITHOUT_LOCAL_GRAPH_CHANGE"
            and att_wp1.words == ("16/48",),
            f"WP-1 99->100 audit mismatch: {wp1_audit}, words={att_wp1.words}",
        )
        return (
            {
                "bell_lamp_present": {"issued": list(att_bl.words), "telemetry": wp2_bl},
                "bell_lamp_cart_present": {"issued": list(att_blc.words), "telemetry": wp2_blc},
            },
            {"issued_under_bound_100": list(att_wp1.words), "telemetry": wp1_audit},
        )
    finally:
        for d in added:
            if d in sys.path:
                sys.path.remove(d)


def check_1_frozen_control_parity() -> dict[str, Any]:
    report = verify_frozen_controls()
    _need(report["verified"] is True, "frozen controls failed verification")
    _need(report["git_diff_bytes_against_cdd68bb7"] in (0, None), "frozen files modified")
    return report


def check_2_wp3_wp2_wp1_and_permutation_invariance(work_dir: Path) -> dict[str, Any]:
    work_dir.mkdir(parents=True, exist_ok=True)
    order_matrix = []
    for budget in (30, 40):
        for first_act in ("arithmetic_first", "sewing_first"):
            db = work_dir / f"wp3_seq_{budget}_{first_act}.sqlite"
            rt, _ = initialize_smr_dunya_household(str(db))
            rt.allocate_window({"Salwa": 40, "Mariam": budget, "Rima": 45}, machine_minutes=60)
            rt.lay_surface("seq_page", "graphite", 16, 48)
            rt.lay_surface("seq_cloth", "linen", 0, 24)
            if first_act == "arithmetic_first":
                arith = rt.execute_surface_turn("Mariam", "seq_page", private_initiation=True, cost_minutes=15)
                sew = rt.execute_surface_turn(
                    "Mariam", "seq_cloth", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
                )
            else:
                sew = rt.execute_surface_turn(
                    "Mariam", "seq_cloth", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
                )
                arith = rt.execute_surface_turn("Mariam", "seq_page", private_initiation=True, cost_minutes=15)
            _, world = rt.ledger.world(rt.world_id)
            rem = world["dunya_household"]["free_minutes"]["Mariam"]
            order_matrix.append(
                {
                    "budget_minutes": budget,
                    "first_presented": first_act,
                    "arithmetic_issued": arith["layer1_made"],
                    "paid_sewing_accepted": sew["commercial_accepted"] is True,
                    "remaining_minutes": rem,
                }
            )
            rt.close()

    _need(
        [(r["arithmetic_issued"], r["paid_sewing_accepted"], r["remaining_minutes"]) for r in order_matrix]
        == [(True, False, 15), (False, True, 10), (True, True, 5), (True, True, 5)],
        f"unexpected WP-3 sequential order matrix: {order_matrix}",
    )

    permutations = [
        (["perm_cloth_a", "perm_page_b", "perm_cloth_c"], ("soft tread", "scraping stool")),
        (["perm_cloth_c", "perm_cloth_a", "perm_page_b"], ("scraping stool", "soft tread")),
        (["perm_page_b", "perm_cloth_a", "perm_cloth_c"], ("soft tread", "scraping stool")),
        (["perm_page_b", "perm_cloth_c", "perm_cloth_a"], ("scraping stool", "soft tread")),
        (["perm_cloth_a", "perm_cloth_c", "perm_page_b"], ("soft tread", "scraping stool")),
        (["perm_cloth_c", "perm_page_b", "perm_cloth_a"], ("scraping stool", "soft tread")),
    ]
    perm_digests = []
    wp3_audit_sample = None
    for idx, (surf_order, cue_order) in enumerate(permutations):
        db = work_dir / f"wp3_perm_{idx}.sqlite"
        rt, _ = initialize_smr_dunya_household(str(db))
        rt.allocate_window({"Salwa": 40, "Mariam": 30, "Rima": 45}, machine_minutes=60)
        specs = {
            "perm_cloth_a": ("linen", 0, 24),
            "perm_page_b": ("graphite", 16, 48),
            "perm_cloth_c": ("linen", 5, 20),
        }
        for sid in surf_order:
            med, org, ln = specs[sid]
            rt.lay_surface(sid, med, org, ln)
        _, world = rt.ledger.world(rt.world_id)
        mariam_rec = rt.ledger.actors()["Mariam"]
        mariam_p = load_participant(mariam_rec)
        views = SituationBuilder.build_room_heterogeneous_views(
            world, mariam_rec, surf_order, company_signs=cue_order, include_rest_affordance=True
        )
        wp3_audit = SituationAuditor.audit_wp3(mariam_p, views["non_field"], views["links_field"])
        if wp3_audit_sample is None:
            wp3_audit_sample = wp3_audit
        perm_digests.append(sha256_json(wp3_audit))
        rt.close()

    _need(len(set(perm_digests)) == 1, f"Python collection order changed WP-3 output: {perm_digests}")
    if wp3_audit_sample is None:
        raise RuntimeError("MISSING_WP3_AUDIT_SAMPLE")
    _need(
        wp3_audit_sample["flag"] == "WP3_HETEROGENEOUS_SURFACE_BOUNDARY",
        f"expected WP3_HETEROGENEOUS_SURFACE_BOUNDARY, got {wp3_audit_sample}",
    )

    db_busy = work_dir / "wp3_salwa_treadle_busy.sqlite"
    rt_b, _ = initialize_smr_dunya_household(str(db_busy))
    rt_b.allocate_window({"Salwa": 25, "Mariam": 30, "Rima": 45}, machine_minutes=20)
    rt_b.lay_surface("salwa_urgent", "linen", 0, 24)
    rt_b.lay_surface("mariam_paid", "linen", 0, 24)
    rt_b.lay_surface("rima_help_page", "graphite", 14, 10)
    salwa_use = rt_b.execute_surface_turn(
        "Salwa", "salwa_urgent", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
    )
    mariam_blocked_sew = rt_b.execute_surface_turn(
        "Mariam", "mariam_paid", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
    )
    mariam_helps_rima = rt_b.execute_surface_turn(
        "Mariam", "rima_help_page", private_initiation=True, cost_minutes=15
    )
    _need(salwa_use["layer1_made"] is True, "Salwa should occupy machine")
    _need(mariam_blocked_sew["layer1_made"] is False, "Mariam sewing should block when Salwa exhausts treadle window")
    _need(mariam_helps_rima["layer1_made"] is True, "Mariam still has full time/power to complete arithmetic")
    rt_b.close()

    wp2_comp, wp1_comp = _run_wp2_and_wp1_against_priority_fixture()

    return {
        "sequential_order_matrix": order_matrix,
        "collection_permutation_count": len(permutations),
        "collection_permutation_unique_digests": len(set(perm_digests)),
        "collection_permutation_sha256": perm_digests[0],
        "wp3_two_regime_audit": wp3_audit_sample,
        "salwa_treadle_contention_verified": True,
        "wp2_four_field_comparison": wp2_comp,
        "wp1_unreached_bound_audit": wp1_comp,
    }


def check_3_two_layer_hem_and_c117_six_stage(work_dir: Path) -> dict[str, Any]:
    work_dir.mkdir(parents=True, exist_ok=True)
    db = work_dir / "c117_two_layer.sqlite"
    rt, _ = initialize_smr_dunya_household(str(db))

    _, w_check = rt.ledger.world(rt.world_id)
    foreign_caught = False
    try:
        guard_foreign_runtime_mutation(w_check, "CONSTITUTIVE_RUNTIME_LEGACY")
    except Conflict:
        foreign_caught = True
    _need(foreign_caught, "Single-writer engine_authority guard did not fire")

    rt.allocate_window({"Salwa": 40, "Mariam": 45, "Rima": 45}, machine_minutes=60)
    rt.lay_surface("slipped_hem", "linen", 0, 24)
    bad_hem = rt.execute_surface_turn(
        "Mariam",
        "slipped_hem",
        private_initiation=True,
        cost_minutes=20,
        requires_machine=True,
        pin_slip=1,
        piece_contract=True,
        turn_nonce="hem_attempt_1",
    )
    retry_bad = rt.execute_surface_turn(
        "Mariam",
        "slipped_hem",
        private_initiation=True,
        cost_minutes=20,
        requires_machine=True,
        pin_slip=1,
        piece_contract=True,
        turn_nonce="hem_attempt_1",
    )
    _need(retry_bad.get("idempotent_replay") is True, "turn_nonce idempotency failed")
    _need(bad_hem["layer1_made"] is True, "slipped hem must preserve Layer-1 physical completion")
    _need(bad_hem["commercial_accepted"] is False, "slipped hem must fail Layer-2 commercial inspection")
    _need(
        bool(bad_hem["c117_six_stage"]["5_incorporated_exercise_delta"]),
        "slipped hem must still incorporate into Center.exercise",
    )

    rt.lay_surface("reworked_hem", "linen", 0, 24)
    good_hem = rt.execute_surface_turn(
        "Mariam",
        "reworked_hem",
        private_initiation=True,
        cost_minutes=20,
        requires_machine=True,
        pin_slip=0,
        piece_contract=True,
    )
    _need(good_hem["layer1_made"] is True and good_hem["commercial_accepted"] is True, "reworked hem failed")

    rt.lay_surface("exhausted_time_page", "graphite", 16, 48)
    blocked_arith = rt.execute_surface_turn(
        "Mariam", "exhausted_time_page", private_initiation=True, cost_minutes=15
    )
    c117_blocked = blocked_arith["c117_six_stage"]
    _need(
        6 in c117_blocked["2_recruited_in_preparation"]["via"]
        and c117_blocked["4_issued_activity"]["layer1_physical_made"] is False
        and c117_blocked["5_incorporated_exercise_delta"] == {},
        f"Astra High C117-J via-vs-exercise separation failed: {c117_blocked}",
    )

    mariam_p = load_participant(rt.ledger.actors()["Mariam"])
    ref_to_cut = good_hem["participant_receipt_ref"]
    before_sha = sha256_json(mariam_p.germ.state())
    restore_fn = remove_center_exercise(mariam_p, ref_to_cut)
    cut_sha = sha256_json(mariam_p.germ.state())
    _need(before_sha != cut_sha, "Center.exercise cut did not alter state")
    _need(ref_to_cut in mariam_p.germ.history, "C118-J 1a surgery must preserve underlying event in history")
    restore_fn()
    restored_sha = sha256_json(mariam_p.germ.state())
    _need(before_sha == restored_sha, "Center.exercise restoration failed exact parity")
    rt.close()

    return {
        "single_writer_foreign_authority_refused": foreign_caught,
        "idempotent_retry_conserved": True,
        "slipped_hem_c117": bad_hem["c117_six_stage"],
        "reworked_hem_c117": good_hem["c117_six_stage"],
        "time_exhausted_via_without_exercise_c117": c117_blocked,
        "reversible_exercise_surgery": {
            "cut_receipt_ref": ref_to_cut,
            "before_sha256": before_sha,
            "cut_sha256": cut_sha,
            "restored_sha256": restored_sha,
        },
    }


def check_4_three_arm_rima_witnessing(work_dir: Path) -> dict[str, Any]:
    res = run_three_arm_rima_witnessing_comparison(work_dir / "three_arm")
    _need(res["rima_identical_across_all_three_arms"] is True, "Rima state differed across witnessing arms")
    _need(res["arm3_had_zero_unearned_notebook_receipt_at_branch"] is True, "Arm 3 leaked unearned receipt")
    _need(
        res["arm1_vs_arm2_distinguished_witnessed_movement_from_static_product"] is True,
        "Arm 1 vs Arm 2 failed to separate witnessed movement from finished product",
    )
    return res


def check_5_neighbor_continuity_and_zero_llm_custody(work_dir: Path) -> dict[str, Any]:
    work_dir.mkdir(parents=True, exist_ok=True)
    db = work_dir / "neighbor_smr.sqlite"
    custody_file = work_dir / "neighbor_custody.sqlite"
    rt, _ = initialize_smr_dunya_household(str(db))
    rt.allocate_window({"Salwa": 60, "Mariam": 60, "Rima": 60}, machine_minutes=80)
    rt.lay_surface("active_hem", "linen", 0, 24)
    rt.lay_surface("absence_hem", "linen", 0, 24)
    rt.lay_surface("active_notebook", "graphite", 14, 10)
    wv, w = rt.ledger.world(rt.world_id)
    w["dunya_surfaces"]["active_hem"]["active_in_room"] = True
    w["dunya_surfaces"]["absence_hem"]["active_in_room"] = True
    w["dunya_surfaces"]["active_notebook"]["active_in_room"] = True
    rt.ledger.commit(rt.world_id, wv, w, {}, {}, "DUNYA_ROOM_READY", None, {"ready": True})

    impersonation_blocked = False
    try:
        NeighborEncounter(rt, "Mariam")
    except EncounterRefusal as exc:
        impersonation_blocked = "USER_CANNOT_IMPERSONATE_ACTOR" in str(exc)
    _need(impersonation_blocked, "Impersonation guard failed")

    session = DunyaLiveTurnSession(rt, str(custody_file), sourcefree_attested=True)
    neighbor = session.bind_neighbor("neighbor_visitor")
    neighbor.install_sourcefree_conditions(deepcopy(SALWA_HOUSE_SENSORY_GEOMETRY), request_id="init_salwa_light")

    pre_beat = neighbor.independent_actor_beat("Mariam")
    _need(pre_beat["status"] == "PERFORMED", "pre-visit Mariam beat failed")

    arr = neighbor.contribute("visit_1_arrive", "MOVE", destination="home")
    _need(arr["status"] == "PERFORMED", "visitor arrival failed")
    profile = neighbor.new_private_profile()
    mii_view_1 = neighbor.private_surface(profile, command="look")
    _need(mii_view_1["schema"] == "SOROK_MII_SURFACE@1", "unexpected MII schema")
    assert_zero_private_leakage(mii_view_1)

    said = neighbor.contribute("visit_1_say", "SAY", text="Peace on this house; are the holiday hems ready?")
    _need(said["status"] == "PERFORMED", "visitor speech failed")

    during_visit = session.after_user_contribution(neighbor, profile=profile)
    _need(during_visit["status"] == "INDEPENDENT_ACTOR_WORLD_EVENT_COMMITTED", f"visit beat failed: {during_visit}")
    assert_zero_private_leakage(during_visit["visitor_surface"])

    dep = neighbor.contribute("visit_1_leave", "LEAVE")
    _need(dep["status"] == "PERFORMED", "visitor leave failed")
    w_before_abs = rt.ledger.world(rt.world_id)[1]
    purse_before_absence = w_before_abs["dunya_household"]["purses_lbp"]["Mariam"]
    house_before_absence = w_before_abs["dunya_household"]["house_account_lbp"]
    rest_before_absence = rt.ledger.actors()["Mariam"]["body"]["rest"]
    now_clock = w_before_abs["clock"]
    absent_res = neighbor.continue_absent_life_until(dep["event_ref"], now_clock + 6)
    _need(absent_res["status"] == "AT_OR_PAST_ABSENCE_TARGET", f"absence continuation failed: {absent_res}")

    w_after_abs = rt.ledger.world(rt.world_id)[1]
    purse_after_absence = w_after_abs["dunya_household"]["purses_lbp"]["Mariam"]
    house_after_absence = w_after_abs["dunya_household"]["house_account_lbp"]
    rest_after_absence = rt.ledger.actors()["Mariam"]["body"]["rest"]
    _need(
        (purse_after_absence + house_after_absence) > (purse_before_absence + house_before_absence),
        f"delayed piecework receivable did not mature during absence: before=({purse_before_absence},{house_before_absence}) after=({purse_after_absence},{house_after_absence})",
    )
    for period in w_after_abs.get("historical_periods", ()):
        for aid, bounds in period.get("body_boundaries", {}).items():
            _need(
                bounds["after"]["rest"] <= bounds["before"]["rest"],
                f"H196 violation: background period auto-healed rest for {aid}: {bounds}",
            )

    ret = neighbor.contribute("visit_2_return", "MOVE", destination="home")
    _need(ret["status"] == "PERFORMED", "visitor return failed")
    mii_view_2 = neighbor.private_surface(profile)
    assert_zero_private_leakage(mii_view_2)

    audit = research_audit_surface(rt)
    _need(audit["engine_authority"] == ENGINE_AUTHORITY and audit["transition_count"] >= 2, "audit surface incomplete")

    custody_rows = session.custody.receipts()
    local_outcomes = [
        row["outcome"]
        for row in custody_rows
        if isinstance(row, dict) and "outcome" in row
    ]
    _need("ACTUAL_LOCAL_TURN_COMMITTED" in local_outcomes, f"missing zero-LLM custody outcome: {custody_rows}")

    session.close()
    rt.close()
    return {
        "impersonation_refused": impersonation_blocked,
        "mii_schema": mii_view_1["schema"],
        "zero_private_leakage_verified": True,
        "mariam_purse_before_absence_lbp": purse_before_absence,
        "mariam_purse_after_absence_lbp": purse_after_absence,
        "h196_no_auto_fatigue_heal_verified": True,
        "custody_local_turn_outcomes": local_outcomes,
        "final_clock": audit["clock"],
        "transition_count": audit["transition_count"],
    }


def check_6_cold_reopen_parity(work_dir: Path) -> dict[str, Any]:
    work_dir.mkdir(parents=True, exist_ok=True)
    db_continuous = work_dir / "continuous.sqlite"
    db_cold = work_dir / "cold_reopen.sqlite"

    rt_a, _ = initialize_smr_dunya_household(str(db_continuous))
    rt_a.allocate_window({"Salwa": 40, "Mariam": 40, "Rima": 45}, machine_minutes=60)
    rt_a.lay_surface("job_1", "linen", 0, 24)
    rt_a.execute_surface_turn(
        "Mariam", "job_1", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
    )
    rt_a.lay_surface("rima_hw", "graphite", 14, 10)
    rt_a.execute_surface_turn("Rima", "rima_hw", private_initiation=True)
    rt_a.advance_to_discontinuity(horizon=3)
    rt_a.lay_surface("job_2", "linen", 0, 24)
    rt_a.execute_surface_turn(
        "Salwa", "job_2", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
    )
    final_world_a = rt_a.ledger.world(rt_a.world_id)[1]
    final_actors_a = rt_a.ledger.actors()
    chain_a = rt_a.verify()
    rt_a.close()

    rt_b1, _ = initialize_smr_dunya_household(str(db_cold))
    rt_b1.allocate_window({"Salwa": 40, "Mariam": 40, "Rima": 45}, machine_minutes=60)
    rt_b1.lay_surface("job_1", "linen", 0, 24)
    rt_b1.execute_surface_turn(
        "Mariam", "job_1", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
    )
    rt_b1.close()
    del rt_b1

    rt_b2 = DunyaRuntime(str(db_cold))
    _need(rt_b2.verify()["valid"] is True, "cold-reopened ledger chain invalid")
    rt_b2.lay_surface("rima_hw", "graphite", 14, 10)
    rt_b2.execute_surface_turn("Rima", "rima_hw", private_initiation=True)
    rt_b2.advance_to_discontinuity(horizon=3)
    rt_b2.lay_surface("job_2", "linen", 0, 24)
    rt_b2.execute_surface_turn(
        "Salwa", "job_2", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
    )
    final_world_b = rt_b2.ledger.world(rt_b2.world_id)[1]
    final_actors_b = rt_b2.ledger.actors()
    chain_b = rt_b2.verify()
    rt_b2.close()

    _need(canonical_json(final_world_a) == canonical_json(final_world_b), "cold reopen world state diverged")
    _need(canonical_json(final_actors_a) == canonical_json(final_actors_b), "cold reopen actor/Participant state diverged")
    _need(chain_a == chain_b and chain_b["valid"] is True, "cold reopen chain hashes diverged")

    return {
        "cold_equals_continuous_world": True,
        "cold_equals_continuous_actors_and_participants": True,
        "final_chain_hash": chain_b["last_hash"],
        "events_committed": chain_b["events"],
        "final_world_sha256": sha256_json(final_world_b),
        "final_actors_sha256": sha256_json(final_actors_b),
    }


def run_all() -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="dunya_i_verify_") as tmp:
        work_dir = Path(tmp)
        c1 = check_1_frozen_control_parity()
        c2 = check_2_wp3_wp2_wp1_and_permutation_invariance(work_dir / "c2")
        c3 = check_3_two_layer_hem_and_c117_six_stage(work_dir / "c3")
        c4 = check_4_three_arm_rima_witnessing(work_dir / "c4")
        c5 = check_5_neighbor_continuity_and_zero_llm_custody(work_dir / "c5")
        c6 = check_6_cold_reopen_parity(work_dir / "c6")

    return {
        "deliverable": "DUNYA_I_DELIVERABLE_1_CONTINUING_SMR_HOUSEHOLD",
        "engine_authority": ENGINE_AUTHORITY,
        "checks": {
            "1_frozen_control_parity": c1,
            "2_wp3_wp2_wp1_and_permutation_invariance": c2,
            "3_two_layer_hem_and_c117_six_stage": c3,
            "4_three_arm_rima_witnessing": c4,
            "5_neighbor_continuity_and_zero_llm_custody": c5,
            "6_cold_reopen_parity": c6,
        },
        "all_six_checks_passed": True,
    }


def main() -> None:
    evidence = run_all()
    evidence_path = HERE / "evidence.json"
    formatted = json.dumps(evidence, ensure_ascii=False, allow_nan=False, indent=2, sort_keys=True) + "\n"
    evidence_path.write_text(formatted, encoding="utf-8")
    json_sha = sha256_json(evidence)
    file_sha = sha256_file(evidence_path)
    print(f"ALL_SIX_CHECKS_PASSED json_sha256={json_sha} file_sha256={file_sha}")


if __name__ == "__main__":
    main()
