"""Courts 9 & 10 — Tacit Non-Instrumental Confrontation and Germ.routines vs. Mode 2 Formative Ordinary Compression."""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from .manifest import ENGINE_AUTHORITY, setup_paths, sha256_json
from .smr_household import initialize_smr_dunya_household
from .transaction import DunyaRuntime, load_participant, serialize_participant

setup_paths()
from fixture import view as r102_view  # type: ignore
from germ import Result, View  # type: ignore


def run_tacit_non_instrumental_confrontation(work_dir: Path) -> dict[str, Any]:
    """Rev 2 §7.D.2: Test unexpressed non-instrumental shared experience (capabilities + exact frozen-kernel boundary)."""
    work_dir.mkdir(parents=True, exist_ok=True)
    db_path = work_dir / "tacit_smr.sqlite"
    rt, _ = initialize_smr_dunya_household(str(db_path))
    wv, world = rt.ledger.world(rt.world_id)
    avs, actors = rt.ledger.actors_with_versions()
    mariam = actors["Mariam"]
    p = load_participant(mariam)

    # Part A: Tacit unexpressed somatic relief carving a Gate.exception in Rima's presence without speech or proposal
    # 1. Mariam experiences acute strain on an evening mending/choral motif under 'late_lamp', gating that center
    motif = ("do", "re")
    for call_tok, surf in (("t1", "play"), ("t2", "play"), ("t2", "play")):
        p.settle(
            p.prepare(r102_view("play", "workroom_corner", pulse=(call_tok,), handles=(call_tok,), milieu=("workroom",))),
            Result(True, (0, 0, 0)),
        )
        p.settle(
            p.prepare(
                r102_view(
                    "brass" if call_tok == "t1" else surf,
                    "workroom_corner",
                    matter=(call_tok, *motif, call_tok),
                    beside=(call_tok,),
                    milieu=("workroom",),
                )
            ),
            Result(True, (0, 0, 0)),
        )

    v_exhausting = r102_view(
        "play",
        "workroom_corner",
        matter=("hum", *motif, "hum"),
        milieu=("workroom", "late_lamp"),
    )
    p.settle(p.prepare(v_exhausting), Result(True, (0, 10, 10)))
    blocked_alone_before = p.prepare(v_exhausting).words == ()

    # 2. Unexpected shared moment of quiet laughter/relief with Rima ('rima_shared_laughter') —
    # NO speech issued (issued == ()), NO project, NO _orient/_compose proposal!
    v_shared_laughter = r102_view(
        "play",
        "workroom_corner",
        matter=("hum", *motif, "hum"),
        milieu=("workroom", "late_lamp", "rima_shared_laughter"),
    )
    att_laughter = p.prepare(v_shared_laughter)  # blocked, so words == (), proposal is None!
    rec_laughter = p.settle(
        att_laughter,
        Result(False, (10, 10, 3), (), (("comfort", 680, 790), ("rest", 610, 690))),
    )
    pkt_first_felt = p.packet()
    unexpressed = rec_laughter.issued == () and att_laughter.proposal is None

    # Repeat the exact same quiet shared moment -> Person._pressure habituates (packet() becomes None)
    p.settle(
        p.prepare(r102_view("play", "quiet_tea", matter=("cup",), milieu=("workroom", "rima_shared_laughter"))),
        Result(False, (0, 0, 0), (), (("comfort", 790, 830),)),
    )
    pkt_tea_1 = p.packet()
    p.settle(
        p.prepare(r102_view("play", "quiet_tea", matter=("cup",), milieu=("workroom", "rima_shared_laughter"))),
        Result(False, (0, 0, 0), (), (("comfort", 830, 860),)),
    )
    pkt_tea_2_habituated = p.packet()

    # 3. Subsequent effect in Rima's presence vs. Rima's absence (with ZERO articulated proposal!)
    issued_when_rima_present = list(p.prepare(v_shared_laughter).words)
    issued_when_rima_absent = list(p.prepare(v_exhausting).words)

    # Part B: Probe ungated _courses() rivalry after an unexpressed positive Result.changes (comfort gain at 0 strain)
    p_ungated = load_participant(mariam)
    for handle, mil, rep in (
        ("kettle", "morning_kettle", ("boil", "tea")),
        ("notebook", "morning_book", ("open", "page")),
    ):
        for surf in ("hall", "weave", "hall"):
            p_ungated.settle(
                p_ungated.prepare(r102_view(surf, "table", pulse=(handle,), handles=(handle,), milieu=(mil,))),
                Result(True, (0, 0, 0)),
            )
            p_ungated.settle(
                p_ungated.prepare(
                    r102_view(
                        "weave" if surf == "hall" else "hall",
                        "table",
                        matter=(handle, *rep, handle),
                        beside=(handle,),
                        milieu=(mil,),
                    )
                ),
                Result(True, (0, 0, 0)),
            )

    v_rival_table = r102_view(
        "hall",
        "table",
        handles=("kettle", "notebook"),
        milieu=("morning_kettle", "morning_book", "rima_shared_laughter"),
    )
    att_r1 = p_ungated.prepare(v_rival_table)
    # Settle with positive comfort Result.changes, leaving the felt/rivalry packet UNEXPRESSED (no _orient proposal)
    p_ungated.settle(att_r1, Result(False, (0, 0, 0), (), (("comfort", 700, 820),)))
    pkt_ungated = p_ungated.packet()
    att_r2_after_unexpressed = p_ungated.prepare(v_rival_table)
    ungated_boundary_exposed = (
        pkt_ungated is not None
        and len(att_r1.motion.contenders) == 2
        and att_r1.words == ()
        and len(att_r2_after_unexpressed.motion.contenders) == 2
        and att_r2_after_unexpressed.words == ()
    )

    mariam["dunya_participant"] = serialize_participant(p)
    world["clock"] += 1
    rt.ledger.commit(
        rt.world_id,
        wv,
        world,
        {"Mariam": mariam},
        {"Mariam": avs["Mariam"]},
        "ACTOR_LIFE_TRANSITION",
        "Mariam",
        {
            "engine_authority": ENGINE_AUTHORITY,
            "actor_selection_grade": "ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
            "actual": {
                "actor": "Mariam",
                "action": "REST",
                "target": None,
                "status": "PERFORMED",
                "clock": world["clock"],
                "outcome": "TACIT_SHARED_RELIEF_INCORPORATED",
            },
            "sourcefree": True,
        },
    )
    rt.close()

    if not (
        blocked_alone_before
        and unexpressed
        and pkt_first_felt is not None
        and pkt_tea_1 is not None
        and pkt_tea_2_habituated is None
        and issued_when_rima_present == list(motif)
        and issued_when_rima_absent == []
        and ungated_boundary_exposed
    ):
        raise RuntimeError("TACIT_NON_INSTRUMENTAL_CONFRONTATION_UNEXPECTED_STATE")

    return {
        "genuinely_experienced_changes": [list(x) for x in rec_laughter.result.changes],
        "remained_unexpressed_zero_speech_zero_proposal": unexpressed,
        "felt_packet_opened_then_habituated_on_repeat": {
            "first_tea_packet_opened": pkt_tea_1 is not None,
            "second_tea_packet_opened": pkt_tea_2_habituated is not None,
        },
        "tacit_gate_exception_effect": {
            "blocked_before_shared_laughter": blocked_alone_before,
            "subsequent_issued_when_rima_present": issued_when_rima_present,
            "subsequent_issued_when_rima_absent": issued_when_rima_absent,
        },
        "ungated_rivalry_boundary": {
            "contenders_before": [list(c) for c in att_r1.motion.contenders],
            "issued_before": list(att_r1.words),
            "contenders_after_unexpressed_comfort_gain": [list(c) for c in att_r2_after_unexpressed.motion.contenders],
            "issued_after_unexpressed_comfort_gain": list(att_r2_after_unexpressed.words),
            "flag": "TACIT_UNEXPRESSED_UNGATED_RECRUITMENT_BOUNDARY",
        },
    }


def run_routines_and_formative_compression_comparison(work_dir: Path) -> dict[str, Any]:
    """Rev 2 §7.B.2: Qualify 3-return Germ.routines(c), then compare 21-day Detailed vs. Mode 2 Compressed courses."""
    work_dir.mkdir(parents=True, exist_ok=True)
    seed_db = work_dir / "compression_seed.sqlite"
    rt, _ = initialize_smr_dunya_household(str(seed_db))
    wv, world = rt.ledger.world(rt.world_id)
    avs, actors = rt.ledger.actors_with_versions()
    mariam = actors["Mariam"]
    p = load_participant(mariam)

    # 1. Qualify a 3-return single-handle household market provisioning routine ('oak' -> ('ma', 'ka')) on Mariam
    buy_reply = ("ma", "ka")
    routines_after_two = None
    for idx, surf in enumerate(("hall", "weave", "hall")):
        p.settle(
            p.prepare(r102_view(surf, "market_stall", pulse=("oak",), handles=("oak",), milieu=("morning_market",))),
            Result(True, (0, 0, 0)),
        )
        p.settle(
            p.prepare(
                r102_view(
                    "weave" if surf == "hall" else "hall",
                    "market_stall",
                    matter=("oak", *buy_reply, "oak"),
                    beside=("oak",),
                    milieu=("morning_market",),
                )
            ),
            Result(True, (0, 0, 0)),
        )
        if idx == 1:
            routines_after_two = [
                [list(part), list(refs)]
                for c in p.germ.centers.values()
                for part, refs in p.germ.routines(c)
            ]

    market_center_id, qualified_routines = next(
        (cid, [[list(part), list(refs)] for part, refs in p.germ.routines(c)])
        for cid, c in p.germ.centers.items()
        if list(p.germ.routines(c))
    )
    openings_on_market_center = list(p.germ.openings(p.germ.centers[market_center_id]))

    # Verify autonomous post-qualification routine execution opens ZERO Person.packet() invitations!
    auto_att = p.prepare(r102_view("hall", "market_stall", handles=("oak",), milieu=("morning_market",)))
    p.settle(auto_att, Result(True, (0, 0, 0)))
    auto_packet_opened = p.packet() is not None

    if not (
        routines_after_two == []
        and len(qualified_routines) == 1
        and openings_on_market_center == []
        and auto_att.words == ("oak",)
        and not auto_packet_opened
    ):
        raise RuntimeError("GERM_ROUTINES_THREE_RETURN_QUALIFICATION_FAILED")

    # Also seed a new progressive decorative border stitch ('b1' .. 'b6') at 2-mark power
    # so 4 intervening practice sessions over 3 weeks measurably grow Germ.power(via, target) in Detailed life!
    border_target = ("b1", "b2", "b3", "b4", "b5", "b6")
    for idx, call_tok in enumerate(("s1", "s2")):
        p.settle(
            p.prepare(r102_view("play", "border_frame", pulse=(call_tok,), handles=(call_tok,), milieu=("workroom",))),
            Result(True, (0, 0, 0)),
        )
        p.settle(
            p.prepare(
                r102_view(
                    "brass" if idx == 0 else "play",
                    "border_frame",
                    matter=(call_tok, *border_target, call_tok),
                    beside=(call_tok,),
                    milieu=("workroom",),
                )
            ),
            Result(True, (0, 0, 0)),
        )

    mariam["dunya_participant"] = serialize_participant(p)
    world["dunya_household"]["cloth_stock_pieces"] = 20
    world["clock"] += 1
    rt.ledger.commit(
        rt.world_id,
        wv,
        world,
        {"Mariam": mariam},
        {"Mariam": avs["Mariam"]},
        "ACTOR_LIFE_TRANSITION",
        "Mariam",
        {
            "engine_authority": ENGINE_AUTHORITY,
            "actor_selection_grade": "ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
            "actual": {
                "actor": "Mariam",
                "action": "BUY_FOOD",
                "target": None,
                "status": "PERFORMED",
                "clock": world["clock"],
                "outcome": "THREE_RETURN_ROUTINE_QUALIFIED",
            },
            "qualified_routines": qualified_routines,
            "sourcefree": True,
        },
    )
    rt.close()

    detailed_db = work_dir / "arm_detailed_21d.sqlite"
    compressed_db = work_dir / "arm_compressed_21d.sqlite"
    shutil.copyfile(seed_db, detailed_db)
    shutil.copyfile(seed_db, compressed_db)

    # --- Arm D: Detailed 21-day ordinary course (6 piecework hems + 4 border practice turns + enacted REST + claim maturity) ---
    rt_d = DunyaRuntime(str(detailed_db))
    for session_idx in range(6):
        rt_d.allocate_window({"Salwa": 40, "Mariam": 40, "Rima": 45}, machine_minutes=60)
        hem_id = f"wk_hem_{session_idx}"
        rt_d.lay_surface(hem_id, "linen", 0, 24)
        rt_d.execute_surface_turn(
            "Mariam",
            hem_id,
            private_initiation=True,
            cost_minutes=20,
            requires_machine=True,
            piece_contract=True,
        )
        # Enacted REST recovery so Mariam never hits H196 FATIGUE lockout across weeks
        rt_d.step("Mariam")
        if session_idx < 4:
            # Progressive ordinary practice on the decorative border motif
            wv_d, w_d = rt_d.ledger.world(rt_d.world_id)
            avs_d, acts_d = rt_d.ledger.actors_with_versions()
            m_d = acts_d["Mariam"]
            p_d = load_participant(m_d)
            v_prac = r102_view(
                "play",
                "border_frame",
                matter=("s2", *border_target, "s2"),
                beside=("s2",),
                milieu=("workroom",),
            )
            p_d.settle(p_d.prepare(v_prac), Result(True, (0, 0, 0)))
            m_d["dunya_participant"] = serialize_participant(p_d)
            w_d["clock"] += 1
            rt_d.ledger.commit(
                rt_d.world_id,
                wv_d,
                w_d,
                {"Mariam": m_d},
                {"Mariam": avs_d["Mariam"]},
                "ACTOR_LIFE_TRANSITION",
                "Mariam",
                {
                    "engine_authority": ENGINE_AUTHORITY,
                    "actor_selection_grade": "ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
                    "actual": {
                        "actor": "Mariam",
                        "action": "PRACTICE",
                        "target": None,
                        "status": "PERFORMED",
                        "clock": w_d["clock"],
                        "outcome": "ORDINARY_BORDER_PRACTICE",
                    },
                    "sourcefree": True,
                },
            )
    # Advance final 3 ticks so all 6 piecework claims mature
    rt_d.advance_to_discontinuity(horizon=3)
    w_detailed_end = rt_d.ledger.world(rt_d.world_id)[1]
    m_detailed_rec = rt_d.ledger.actors()["Mariam"]
    p_detailed = load_participant(m_detailed_rec)

    # --- Arm C: Mode 2 Compressed 21-day course (1 truthful aggregate world-course + opening/closing boundary receipts) ---
    rt_c = DunyaRuntime(str(compressed_db))
    # Warranted opening boundary receipt (piece 0)
    rt_c.allocate_window({"Salwa": 40, "Mariam": 40, "Rima": 45}, machine_minutes=60)
    rt_c.lay_surface("boundary_open_hem", "linen", 0, 24)
    rt_c.execute_surface_turn(
        "Mariam", "boundary_open_hem", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
    )
    rt_c.step("Mariam")

    # Truthful aggregate Mode 2 period record conserving the intervening 4 garments + rest + clock advance,
    # with zero fabricated microevents and explicit unsedimented_intervening_practice ledger!
    wv_c, w_c = rt_c.ledger.world(rt_c.world_id)
    avs_c, acts_c = rt_c.ledger.actors_with_versions()
    hh_c = w_c["dunya_household"]
    hh_c["cloth_stock_pieces"] -= 4
    for k_idx in range(4):
        hh_c["claims"].append(
            {
                "id": f"compressed_period_claim_{k_idx}",
                "by": "Mariam",
                "surface_id": f"compressed_period_batch_{k_idx}",
                "created_clock": w_c["clock"] + k_idx + 1,
                "due_clock": w_c["clock"] + k_idx + 3,
                "gross": int(hh_c["order_terms"]["fee"]),
                "paid": False,
            }
        )
    target_pre_close_clock = w_detailed_end["clock"] - 6
    elapsed_mid = max(1, target_pre_close_clock - w_c["clock"])
    w_c["clock"] += elapsed_mid
    matured_mid = rt_c.settle_matured_claims(w_c)
    period_row = {
        "id": "mode2_smr_21d_course",
        "start_clock": w_c["clock"] - elapsed_mid,
        "end_clock": w_c["clock"],
        "qualified_routine_basis": qualified_routines,
        "intervening_garments_settled": 4,
        "intervening_border_practices_not_replayed": 4,
        "matured_claims": matured_mid,
        "no_unwritten_microevents": True,
        "not_actor_conscious_history_or_formation": True,
        "unsedimented_intervening_practice": {
            "flag": "MODE2_UNSEDIMENTED_INTERVENING_PRACTICE",
            "unreplayed_border_practice_sessions": 4,
            "reason": "Person.replay() reconstructs discrete turns only; aggregate material/bodily effects conserved without fabricating micro-receipts.",
        },
    }
    w_c.setdefault("historical_periods", []).append(period_row)
    rt_c.ledger.commit(
        rt_c.world_id,
        wv_c,
        w_c,
        acts_c,
        avs_c,
        "COMPRESSED_ORDINARY_LIFE",
        None,
        {"period": period_row, "no_unwritten_microevents": True},
    )

    # Warranted closing boundary receipt (piece 5) + final claim maturity
    rt_c.allocate_window({"Salwa": 40, "Mariam": 40, "Rima": 45}, machine_minutes=60)
    rt_c.lay_surface("boundary_close_hem", "linen", 0, 24)
    rt_c.execute_surface_turn(
        "Mariam", "boundary_close_hem", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
    )
    rt_c.step("Mariam")
    rem_ticks = max(3, w_detailed_end["clock"] - rt_c.ledger.world(rt_c.world_id)[1]["clock"])
    rt_c.advance_to_discontinuity(horizon=rem_ticks)

    w_compressed_end = rt_c.ledger.world(rt_c.world_id)[1]
    m_compressed_rec = rt_c.ledger.actors()["Mariam"]
    p_compressed = load_participant(m_compressed_rec)

    # Verify 100% material & financial conservation + cold replay integrity across Detailed and Mode 2 Compressed courses!
    material_accounting_equal = (
        w_detailed_end["dunya_household"]["purses_lbp"] == w_compressed_end["dunya_household"]["purses_lbp"]
        and w_detailed_end["dunya_household"]["house_account_lbp"] == w_compressed_end["dunya_household"]["house_account_lbp"]
        and w_detailed_end["dunya_household"]["cloth_stock_pieces"] == w_compressed_end["dunya_household"]["cloth_stock_pieces"]
    )
    if not material_accounting_equal:
        raise RuntimeError(
            f"MATERIAL_ACCOUNTING_DIVERGED:det={w_detailed_end['dunya_household']} vs comp={w_compressed_end['dunya_household']}"
        )

    # Subsequent conduct & developmental comparison on the border motif:
    # Detailed Arm D practiced 4 intervening sessions -> issues full 6-mark border_target!
    # Mode 2 Compressed Arm C conserved boundary receipts honestly without fabricating microevents -> issues only 3 marks!
    v_subsequent_border = r102_view(
        "play",
        "border_commission",
        matter=("new_hem", *border_target, "new_hem"),
        beside=("new_hem",),
        milieu=("workroom",),
    )
    detailed_subsequent_issued = list(p_detailed.prepare(v_subsequent_border).words)
    compressed_subsequent_issued = list(p_compressed.prepare(v_subsequent_border).words)

    rt_d.close()
    rt_c.close()

    if not (
        len(detailed_subsequent_issued) > len(compressed_subsequent_issued)
        and detailed_subsequent_issued == list(border_target)
    ):
        raise RuntimeError(
            f"EXPECTED_CONDUCTUAL_SEDIMENTATION_GAP:det={detailed_subsequent_issued}:comp={compressed_subsequent_issued}"
        )

    return {
        "germ_routines_three_return_qualification": {
            "routines_after_two_returns": routines_after_two,
            "qualified_routines_after_third_return": qualified_routines,
            "openings_remained_empty_single_handle": openings_on_market_center == [],
            "autonomous_post_qualification_issued": list(auto_att.words),
            "autonomous_packet_opened": auto_packet_opened,
        },
        "twenty_one_day_comparison": {
            "material_and_financial_conservation_exact": material_accounting_equal,
            "detailed_purses_lbp": w_detailed_end["dunya_household"]["purses_lbp"],
            "compressed_purses_lbp": w_compressed_end["dunya_household"]["purses_lbp"],
            "detailed_house_lbp": w_detailed_end["dunya_household"]["house_account_lbp"],
            "detailed_cloth_stock": w_detailed_end["dunya_household"]["cloth_stock_pieces"],
            "detailed_receipt_count": len(p_detailed.germ.history),
            "compressed_receipt_count": len(p_compressed.germ.history),
            "subsequent_border_commission_issued": {
                "detailed_mode1_full_mastery": detailed_subsequent_issued,
                "compressed_mode2_boundary_only": compressed_subsequent_issued,
                "measured_unsedimented_stroke_gap": len(detailed_subsequent_issued) - len(compressed_subsequent_issued),
            },
            "unsedimented_intervening_practice_record": period_row["unsedimented_intervening_practice"],
        },
    }
