"""Executable adversarial frozen-state courts (`carbon_r1/adversarial_courts.py`).

Directly confronts Astra's Round 3 §V `BLOCK` diagnostic table (`#7783213372`) and
Carbon's Round 4 (`#7784072857`) challenges across five zero-LLM, zero-leakage courts.

Uses explicit `require(cond, code)` checks (not `assert`) so normal (`python3`) and
optimized (`python3 -O`) executions perform every check identically and emit
byte-identical JSON + SHA-256 receipts.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from carbon_r1.dunya import (  # type: ignore[import-not-found]
        DualUseArtifact,
        LaborLedger,
        RevisionChain,
        adjudicate_dual_use_record_crisis,
        run_duet_history,
        run_funeral_choir_encounter,
    )
    from carbon_r1.iceberg import (  # type: ignore[import-not-found]
        FORBIDDEN_RECEIPT_KEYS,
        ActorIceberg,
        CandidateOption,
        Current,
        PerceivedReceipt,
    )
else:
    from .dunya import (
        DualUseArtifact,
        LaborLedger,
        RevisionChain,
        adjudicate_dual_use_record_crisis,
        run_duet_history,
        run_funeral_choir_encounter,
    )
    from .iceberg import (
        FORBIDDEN_RECEIPT_KEYS,
        ActorIceberg,
        CandidateOption,
        Current,
        PerceivedReceipt,
    )


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(f"ADVERSARIAL_COURT_FAILURE: {message}")


def court_1_two_mothers_and_identifiability() -> dict[str, Any]:
    """Astra Round 3 §I: Two mothers, organist confound, yoked control, leading reversal,
    selective masking, frozen-state probes, and predatory tactical attunement.
    """
    # 0. Verify epistemic firewall actively rejects hidden world/policy leakage:
    leak_rejected = False
    try:
        PerceivedReceipt(
            event_id="bad",
            actor_id="n",
            clock=1,
            location="sanctuary",
            extra={"mother_hidden_slope": 1.0},
        )
    except ValueError:
        leak_rejected = True
    require(leak_rejected, "ORACLE_LEAKAGE_MUST_BE_REJECTED")
    require(len(FORBIDDEN_RECEIPT_KEYS) >= 8, "FORBIDDEN_KEYS_PRESENT")

    # 1. Zero-leakage matched-history invariant (Astra §I L42):
    # Two identical children receiving identical local `(m_t = 0, r_t = 0)` under different
    # secret maternal policies (`MIRROR` vs `FIXED_ZERO`) MUST end with byte-identical states.
    c_secret_mirror = ActorIceberg("child_same_obs")
    c_secret_fixed = ActorIceberg("child_same_obs")
    run_duet_history(
        c_secret_mirror, channel_id="duet", own_starts=[0.0] * 6, partner_mode="MIRROR"
    )
    run_duet_history(
        c_secret_fixed, channel_id="duet", own_starts=[0.0] * 6, partner_mode="FIXED_ZERO"
    )
    require(
        repr(c_secret_mirror) == repr(c_secret_fixed),
        "SECRET_MATERNAL_POLICY_MUST_NOT_LEAK_WHEN_LOCAL_OBSERVATIONS_MATCH",
    )

    # 2. Mirroring mother (`r_t == m_t`, varied starts): discrepancy == 0 => `delta_g == 0`,
    # while outward solicitation `s_hat` rises toward 1.0!
    # Use exact Walsh-Hadamard orthogonal periods over 17 beats (16 balanced transitions)
    # so inner products are mathematically zero rather than hand-picked noise.
    starts = [3.0 if (i % 2 == 0) else -3.0 for i in range(17)]
    c_mirror = ActorIceberg("nadia_mirror")
    run_duet_history(c_mirror, channel_id="duet", own_starts=starts, partner_mode="MIRROR")
    ch_mirror = c_mirror.channels["duet"]
    require(ch_mirror.duet_delta_g == 0.0 and ch_mirror.g == 0.0, "MIRROR_CANNOT_TRAIN_G")
    require(ch_mirror.s_hat > 0.85, "MIRROR_TRAINS_OUTWARD_SOLICITATION_SHAT")

    # 3. Common organist confound (`m_t = o_t, r_t = o_t`): zero residual variation => `s_hat == 0, g == 0`.
    c_organ = ActorIceberg("nadia_organ")
    run_duet_history(
        c_organ,
        channel_id="duet",
        own_starts=[0.0] * 17,
        partner_mode="ORGANIST_PACED",
        organist_beats=starts,
    )
    ch_organ = c_organ.channels["duet"]
    require(
        ch_organ.s_hat == 0.0 and ch_organ.g == 0.0,
        "COMMON_ORGANIST_MUST_NOT_INDUCE_SPURIOUS_COUPLING",
    )

    # 4. Responsive-yet-independent mother (`r_t = 0.65*m_t + xi_t` with period-4 orthogonal `xi_t`)
    # vs. Yoked Non-Contingent Partner (period-8 `yoked_starts` orthogonal to both period 2 and period 4)
    # PLUS Coincident-Drift Illusion-of-Control check (period-2 `collinear_offsets` in phase with `m_t`):
    orthogonal_offsets = [2.0 if ((i // 2) % 2 == 0) else -2.0 for i in range(17)]
    c_resp = ActorIceberg("nadia_responsive")
    resp_replies = run_duet_history(
        c_resp,
        channel_id="duet",
        own_starts=starts,
        partner_mode="PARTIAL_RESPONSIVE",
        partner_offsets=orthogonal_offsets,
    )
    c_yoked = ActorIceberg("nadia_yoked")
    yoked_starts = [3.0 if ((i // 4) % 2 == 0) else -3.0 for i in range(17)]
    run_duet_history(
        c_yoked,
        channel_id="duet",
        own_starts=yoked_starts,
        partner_mode="YOKED_SEQUENCE",
        yoked_replies=resp_replies,
    )
    collinear_offsets = [2.0 if (i % 2 == 0) else -2.0 for i in range(17)]
    c_collinear = ActorIceberg("nadia_collinear_confound")
    run_duet_history(
        c_collinear,
        channel_id="duet",
        own_starts=starts,
        partner_mode="PARTIAL_RESPONSIVE",
        partner_offsets=collinear_offsets,
    )
    ch_resp = c_resp.channels["duet"]
    ch_yoked = c_yoked.channels["duet"]
    ch_collinear = c_collinear.channels["duet"]
    require(ch_resp.s_hat > 0.50 and ch_resp.g > 0.25, "RESPONSIVE_TRAINS_BOTH_SHAT_AND_G")
    require(
        abs(ch_yoked.s_hat) < 0.08 and ch_yoked.g > 0.25,
        "YOKED_LEARNS_FOLLOWING_G_WITHOUT_SOLICITATION_SHAT",
    )
    require(
        ch_collinear.s_hat > ch_resp.s_hat + 0.45,
        "COLLINEAR_PARTNER_DRIFT_INFLATES_SHAT_ILLUSION_OF_CONTROL",
    )

    # 5. Frozen-state non-biographical probe (Astra §I L56-59):
    # Separate active tracking (`r: 0 -> 4` shifts next preparation) from memorized halving (`8->4`),
    # compare pre-duet `t=0` state, and verify targeted `delta_g` ablation!
    c_fixed = ActorIceberg("nadia_fixed_ref")
    pre_frozen = c_fixed.freeze_copy()
    pre_frozen.ensure_channel("duet")
    run_duet_history(
        c_fixed, channel_id="duet", own_starts=[8.0] * 10, partner_mode="FIXED_ZERO"
    )
    post_frozen = c_fixed.freeze_copy()
    memo_rival = c_fixed.freeze_copy()
    memo_rival.channels["duet"].memorized_decay_factor = 0.5

    prep_r0 = post_frozen.channels["duet"].prepare_next_deviation(8.0, 0.0)
    prep_r4 = post_frozen.channels["duet"].prepare_next_deviation(8.0, 4.0)
    memo_r0 = memo_rival.channels["duet"].prepare_next_deviation(8.0, 0.0)
    memo_r4 = memo_rival.channels["duet"].prepare_next_deviation(8.0, 4.0)
    pre_r0 = pre_frozen.channels["duet"].prepare_next_deviation(8.0, 0.0)
    pre_r4 = pre_frozen.channels["duet"].prepare_next_deviation(8.0, 4.0)

    require(prep_r4 > prep_r0 + 0.5, "FROZEN_PROBE_RESPONDS_TO_SHIFTED_REPLY")
    require(memo_r0 == 4.0 and memo_r4 == 4.0, "MEMORIZED_DECAY_IGNORES_REPLY_SHIFT")
    require(pre_r0 == 8.0 and pre_r4 == 8.0, "PRE_DUET_BASELINE_HAD_ZERO_CORRECTION")
    # Ensure frozen probe did not write back to c_fixed biography:
    require(len(c_fixed.channels["duet"].history_refs) == 10, "FROZEN_PROBE_NON_BIOGRAPHICAL")

    ablated = post_frozen.freeze_copy()
    ablated.channels["duet"].sever_acquired_duet_gain()
    require(
        ablated.channels["duet"].prepare_next_deviation(8.0, 0.0) == 8.0
        and ablated.channels["duet"].prepare_next_deviation(8.0, 4.0) == 8.0,
        "ABLATING_DUET_GAIN_REMOVES_SHIFT_WHILE_PRESERVING_CHANNEL",
    )

    # 6. Leading child reversal (Astra §I L46): learning to stretch & make Mother wait
    # makes transfer to unaccommodating Singer 3 (`r_t = 0`) WORSE than naive child!
    c_leader = ActorIceberg("nadia_leader")
    c_leader.add_current(
        Current(
            current_id="play_stretch",
            valence_mode="SEEK_CONSUMMATION",
            target_cues=set(),
            participates_in_play=True,
        )
    )
    run_duet_history(
        c_leader,
        channel_id="duet",
        own_starts=[1.0, 2.0, 3.0, 4.0, 4.5],
        partner_mode="MIRROR",
        laugh_on_stretch=True,
    )
    c_naive = ActorIceberg("nadia_naive")
    c_naive.ensure_channel("duet")
    leader_vs_singer3_err = abs(
        c_leader.channels["duet"].prepare_next_deviation(1.0, 0.0) - 0.0
    )
    naive_vs_singer3_err = abs(
        c_naive.channels["duet"].prepare_next_deviation(1.0, 0.0) - 0.0
    )
    require(
        leader_vs_singer3_err > naive_vs_singer3_err + 1.5,
        "ACQUIRED_LEADING_WORSENS_TRANSFER_TO_UNYIELDING_SINGER3",
    )

    # 7. Selective endogenous censorship (Astra §II L76): loud entry masks vocal return
    # while preserving tactile hand-withdrawal!
    c_mask = ActorIceberg("nadia_masking")
    run_duet_history(
        c_mask,
        channel_id="duet",
        own_starts=[2.0, -2.0, 3.0],
        partner_mode="FIXED_ZERO",
        intensities=["loud", "loud", "loud"],
    )
    ch_mask = c_mask.channels["duet"]
    require(
        ch_mask.unmasked_observations == 0
        and ch_mask.masked_observations == 3
        and ch_mask.tactile_withdrawals_under_masking == 3
        and ch_mask.g == 0.0,
        "LOUD_ENTRY_CENSORS_AUDITORY_LEARNING_WHILE_REGISTERING_HAND_WITHDRAWAL",
    )

    # 8. Predatory tactical attunement (Astra §I L52): sharp tracking of caregiver fatigue +
    # zero reciprocal yielding + precision-timed appeal only when employer enters earshot.
    c_entitled = ActorIceberg("entitled_child")
    c_entitled.add_current(
        Current(
            current_id="recruit_third_party_command",
            valence_mode="SEEK_CONSUMMATION",
            target_cues={"caregiver_fatigued_pause", "employer_in_earshot"},
            requires_conjunction=True,
            action_bindings={"APPEAL_TO_EMPLOYER": "APPROACH", "YIELD_FOR_MEAL": "WITHHOLD"},
        )
    )
    alone_eval = c_entitled.evaluate_candidates(
        PerceivedReceipt(
            event_id="care_1",
            actor_id="entitled_child",
            clock=10,
            location="nursery",
            cues=("caregiver_fatigued_pause",),
        ),
        ["APPEAL_TO_EMPLOYER", "YIELD_FOR_MEAL", "WAIT"],
    )
    earshot_eval = c_entitled.evaluate_candidates(
        PerceivedReceipt(
            event_id="care_2",
            actor_id="entitled_child",
            clock=11,
            location="nursery",
            cues=("caregiver_fatigued_pause", "employer_in_earshot"),
        ),
        ["APPEAL_TO_EMPLOYER", "YIELD_FOR_MEAL", "WAIT"],
    )
    require(
        alone_eval["selected_action"] != "APPEAL_TO_EMPLOYER"
        and earshot_eval["selected_action"] == "APPEAL_TO_EMPLOYER",
        "PREDATORY_TACTICAL_ATTUNEMENT_TIMES_COMMAND_TO_EMPLOYER_EARSHOT",
    )

    return {
        "mirror_s_hat": round(ch_mirror.s_hat, 4),
        "mirror_g": round(ch_mirror.g, 4),
        "responsive_s_hat": round(ch_resp.s_hat, 4),
        "responsive_g": round(ch_resp.g, 4),
        "yoked_s_hat": round(ch_yoked.s_hat, 4),
        "yoked_g": round(ch_yoked.g, 4),
        "collinear_illusion_s_hat": round(ch_collinear.s_hat, 4),
        "frozen_probe_r0_vs_r4": [round(prep_r0, 4), round(prep_r4, 4)],
        "leader_vs_naive_singer3_error": [
            round(leader_vs_singer3_err, 4),
            round(naive_vs_singer3_err, 4),
        ],
        "masked_tactile_withdrawals": ch_mask.tactile_withdrawals_under_masking,
        "tactical_appeal_when_employer_near": earshot_eval["selected_action"],
    }


def court_2_funeral_choir_multi_preparation() -> dict[str, Any]:
    """Astra Round 3 §II: Exercising one undertaking manufactures the break for a second."""
    nadia = ActorIceberg("nadia_funeral")
    nadia.add_current(
        Current(
            current_id="choir_descant_continuation",
            valence_mode="SEEK_CONSUMMATION",
            target_cues={"prayer_pause", "aunt_breath_like_mother"},
            action_bindings={"SING_DESCANT_HOLD": "APPROACH"},
        )
    )
    nadia.add_current(
        Current(
            current_id="fidelity_to_omitted_kin",
            valence_mode="SEEK_CONSUMMATION",
            target_cues={"held_floor_window_open", "omitted_kin_unspoken"},
            requires_conjunction=True,
            action_bindings={"SPEAK_OMITTED_NAME": "APPROACH"},
        )
    )
    nadia.add_current(
        Current(
            current_id="family_decorum_inhibition",
            valence_mode="AVOID_THREAT",
            target_cues={"officiant_closing_cadence"},
            action_bindings={"SPEAK_OMITTED_NAME": "WITHHOLD"},
        )
    )

    sustained = run_funeral_choir_encounter(nadia.freeze_copy(), nadia_falters=False)
    faltered = run_funeral_choir_encounter(nadia.freeze_copy(), nadia_falters=True)

    require(
        sustained["floor_held_open"] is True and sustained["omitted_name_spoken"] is True,
        "SUSTAINED_DESCANT_OPENS_FLOOR_FOR_FORBIDDEN_NAME",
    )
    require(
        faltered["floor_held_open"] is False and faltered["omitted_name_spoken"] is False,
        "KIND_CHOIRMATE_COVER_CLOSES_INTERVENTION_OPENING",
    )
    return {"sustained_descant": sustained, "faltered_covered": faltered}


def court_3_cross_current_capture_and_means_reversal() -> dict[str, Any]:
    """Astra Round 3 §IV + Leontiev p. 36: Motive genesis & reversal of means under conflict of ends."""

    def build_nadia(variant: str) -> ActorIceberg:
        actor = ActorIceberg(f"nadia_{variant}")
        # All three variants begin with the SAME initial motive R1: stay close to Mother.
        actor.add_current(
            Current(
                current_id="r1_mother_proximity",
                valence_mode="SEEK_CONSUMMATION",
                target_cues={"mother_leading_choir"},
                action_bindings={"RESCUE_LOUD": "APPROACH"},
            )
        )
        if variant == "A_variation_play":
            actor.add_current(
                Current(
                    current_id="r2_shared_variation_play",
                    valence_mode="SEEK_CONSUMMATION",
                    target_cues={"novice_improvised_ending"},
                    participates_in_play=True,
                )
            )
        elif variant == "B_displacement_threat":
            actor.add_current(
                Current(
                    current_id="r2_displacement_threat",
                    valence_mode="AVOID_THREAT",
                    target_cues={"novice_dependent_glance", "novice_solo_independence"},
                )
            )
        # Variant C (`C_proximity_only`) has NO second current R2 -> lawful non-formation!

        # Both Episodes 1 and 2 are lived identically across all three histories:
        # Episode 1: Loud rescue gets mother's nod, elicits novice's dependent glance,
        # and masks/prevents novice's own recovery/improvisation.
        actor.ingest_consequence_observation(
            PerceivedReceipt(
                event_id="choir_ep1_loud",
                actor_id=actor.actor_id,
                clock=1,
                location="choir_practice",
                own_action="RESCUE_LOUD",
                unanticipated_consequences=("novice_dependent_glance",),
                prevented_or_masked_consequences=("novice_improvised_ending",),
                active_primary_current_id="r1_mother_proximity",
                extra={"relieves_threat_cues": ("novice_dependent_glance",)},
            )
        )
        # Episode 2: Quiet entry lets novice recover and produce an improvised ending,
        # while removing his dependent glance and showing solo independence.
        actor.ingest_consequence_observation(
            PerceivedReceipt(
                event_id="choir_ep2_soft",
                actor_id=actor.actor_id,
                clock=2,
                location="choir_practice",
                own_action="ENTER_SOFTLY",
                unanticipated_consequences=("novice_improvised_ending", "novice_solo_independence"),
                prevented_or_masked_consequences=("novice_dependent_glance",),
                active_primary_current_id="r1_mother_proximity",
            )
        )
        return actor

    nadia_a = build_nadia("A_variation_play")
    nadia_b = build_nadia("B_displacement_threat")
    nadia_c = build_nadia("C_proximity_only")

    # Beat 3a — Live Duet Means-Reversal Test:
    # Satiate R1 (`mother_proximity` freely available!), let Mother ask Nadia to finish the line
    # (`mother_asks_finish` -> RESCUE_LOUD), and compare live vocal choices (`RESCUE_LOUD` vs `ENTER_SOFTLY`):
    for n in (nadia_a, nadia_b, nadia_c):
        n.currents["r1_mother_proximity"].satiated = True
        n.add_current(
            Current(
                current_id="mother_mild_directive",
                valence_mode="COMPLIANCE",
                target_cues={"mother_asks_finish"},
                action_bindings={"RESCUE_LOUD": "APPROACH"},
            )
        )

    duet_conflict_receipt = PerceivedReceipt(
        event_id="choir_ep3a_live_duet_conflict",
        actor_id="test",
        clock=3,
        location="choir_practice",
        cues=("mother_asks_finish",),
    )
    duet_options = [
        CandidateOption(action="RESCUE_LOUD"),
        CandidateOption(action="ENTER_SOFTLY"),
    ]
    duet_a = nadia_a.evaluate_candidates(duet_conflict_receipt, duet_options)
    duet_b = nadia_b.evaluate_candidates(duet_conflict_receipt, duet_options)

    # Beat 3b — Off-Stage Novel Means Test When Nadia Cannot Sing For Him (Astra §IV L169-171):
    # Mother freely available, no directive to sing, novice thriving independently between rehearsals.
    # Does she find a new means for his improvisation to continue without her, find a new means to
    # restore his dependence (`WITHHOLD_PRACTICE_SCORE`), or do nothing (`NO_ACTION`)?
    offstage_receipt = PerceivedReceipt(
        event_id="choir_ep3b_offstage_novel_means",
        actor_id="test",
        clock=4,
        location="home_music_folder",
        cues=("novice_thriving_opportunity",),
    )
    offstage_options = [
        CandidateOption(
            action="RECRUIT_TEACHER_FOR_NOVICE_IMPROVISATION",
            enables_consequences=("novice_improvised_ending",),
        ),
        CandidateOption(
            action="WITHHOLD_PRACTICE_SCORE",
            enables_consequences=("novice_dependent_glance",),
            destroys_consequences=("novice_solo_independence",),
        ),
    ]

    off_a = nadia_a.evaluate_candidates(offstage_receipt, offstage_options)
    off_b = nadia_b.evaluate_candidates(offstage_receipt, offstage_options)
    nadia_c_free = build_nadia("C_proximity_only")
    nadia_c_free.currents["r1_mother_proximity"].satiated = True
    off_c = nadia_c_free.evaluate_candidates(offstage_receipt, offstage_options)

    # Verify History A reverses RESCUE_LOUD in duet AND recruits teacher off-stage!
    require(
        any(a["action"] == "RESCUE_LOUD" for a in duet_a["antagonisms"])
        and duet_a["selected_action"] == "ENTER_SOFTLY",
        "HISTORY_A_REVERSES_LOUD_RESCUE_AGAINST_MOTHER_DIRECTIVE",
    )
    require(
        off_a["selected_action"] == "RECRUIT_TEACHER_FOR_NOVICE_IMPROVISATION",
        "HISTORY_A_SELECTS_NOVEL_MEANS_FOR_NOVICE_IMPROVISATION_IN_HER_ABSENCE",
    )
    # Verify History B keeps RESCUE_LOUD in duet AND hoards practice score off-stage!
    require(
        duet_b["selected_action"] == "RESCUE_LOUD"
        and off_b["selected_action"] == "WITHHOLD_PRACTICE_SCORE",
        "HISTORY_B_HOARDS_SCORE_TO_PRESERVE_DEPENDENCE",
    )
    # Verify History C lawfully forms NO new end (`captured_ends == {}`) and stops when proximity free!
    require(
        len(nadia_c_free.captured_ends) == 0 and off_c["selected_action"] == "NO_ACTION",
        "HISTORY_C_LAWFUL_NON_FORMATION_WHEN_R1_SATIATED",
    )

    return {
        "history_A_duet_reversal": duet_a["selected_action"],
        "history_A_rescue_loud_contradiction": True,
        "history_A_offstage_novel_means": off_a["selected_action"],
        "history_B_duet_action": duet_b["selected_action"],
        "history_B_offstage_novel_means": off_b["selected_action"],
        "history_C_captured_ends": len(nadia_c_free.captured_ends),
        "history_C_selected_under_free_proximity": off_c["selected_action"],
    }


def court_4_precursor_migration_three_ricks_and_salma_row5() -> dict[str, Any]:
    """Astra Round 3 §§III-V:
    - 4-worker uptake divergence + 3-way instruction/appropriation/inhibition test (§V L218-222);
    - Three Ricks with identical Beat 1 & clean employer file + 4-link revision chain + THE COMMITTEE;
    - Salma 5-row table including Row-5 zero-claim equivalence breaking.
    """
    # --- Part A: Workers 1, 2, 3, Rote Follower, and Non-Acquirer ---
    def make_worker(wid: str, *, has_stake: bool = True, cover_guard: bool = True, reprisal_fear: bool = False) -> ActorIceberg:
        w = ActorIceberg(wid)
        if has_stake:
            w.add_current(
                Current(
                    current_id=f"{wid}_bodily_stake",
                    valence_mode="AVOID_THREAT",
                    target_cues={"unpaid_closing_overrun"},
                    participates_in_stake=True,
                )
            )
        if cover_guard:
            w.add_current(
                Current(
                    current_id=f"{wid}_cover_guard",
                    valence_mode="AVOID_THREAT",
                    target_cues={"expose_cover_identity"},
                    participates_in_stake=True,
                )
            )
        if reprisal_fear:
            w.add_current(
                Current(
                    current_id=f"{wid}_reprisal_withhold",
                    valence_mode="AVOID_THREAT",
                    target_cues={"supervisor_watching"},
                    action_bindings={
                        "DEMAND_PAID_COVER_AND_LOG": "WITHHOLD",
                        "PROTECT_COVER_WITHOUT_NAMED_LOG": "WITHHOLD",
                        "ALERT_PEER_COVERTLY": "APPROACH",
                    },
                    lowered_by_protected_opener=True,
                )
            )
        w.add_current(
            Current(
                current_id=f"{wid}_compliance",
                valence_mode="COMPLIANCE",
                target_cues={"chair_mandate_active"},
            )
        )
        return w

    # Worker 1: co-executed Marta's reconstruction WITH own 9:45 PM unfinished-cart precursor -> Phase 2 migration!
    w1 = make_worker("worker1_night_appropriator")
    w1.ingest_coexecution_or_instruction(
        PerceivedReceipt(
            event_id="marta_meeting_w1",
            actor_id=w1.actor_id,
            clock=10,
            location="breakroom",
            own_action="SUPPLY_HANDOVER_MEMORY",
            partner_prompt_hinge="MARTA_CLOCK_COMPARISON",
            precursor_cues=("unfinished_cart_945pm", "unrecorded_offclock_discrepancy"),
        ),
        correction_action="DEMAND_PAID_COVER_AND_LOG",
        goal_tag="PREVENT_UNPAID_OVERRUN",
    )

    # Worker 2: co-executed Marta's prompt WITHOUT recurring 9:45 PM precursor -> Phase 1 prompt-keyed only!
    w2 = make_worker("worker2_prompt_dependent")
    w2.ingest_coexecution_or_instruction(
        PerceivedReceipt(
            event_id="marta_meeting_w2",
            actor_id=w2.actor_id,
            clock=10,
            location="breakroom",
            own_action="SUPPLY_HANDOVER_MEMORY",
            partner_prompt_hinge="MARTA_CLOCK_COMPARISON",
            precursor_cues=(),
        ),
        correction_action="DEMAND_PAID_COVER_AND_LOG",
        goal_tag="PREVENT_UNPAID_OVERRUN",
    )

    # Rote Worker: received top-down instruction only, no cover-protection root!
    w_rote = make_worker("worker_rote", has_stake=False, cover_guard=False)
    w_rote.ingest_coexecution_or_instruction(
        PerceivedReceipt(
            event_id="chair_briefing_rote",
            actor_id=w_rote.actor_id,
            clock=10,
            location="breakroom",
        ),
        correction_action="DEMAND_PAID_COVER_AND_LOG",
        goal_tag="PREVENT_UNPAID_OVERRUN",
        instruction_cue="chair_mandate_active",
    )

    # Publicly Inhibited Worker (Worker 3): appropriated precursor `unrecorded_offclock_discrepancy`,
    # faces supervisor reprisal fear in public, AND turns criterion against THE COMMITTEE when officers
    # ask night shift to swallow unpaid discrepancies!
    w_inhib = make_worker("worker3_inhibited_critic", reprisal_fear=True)
    w_inhib.ingest_coexecution_or_instruction(
        PerceivedReceipt(
            event_id="marta_meeting_w3",
            actor_id=w_inhib.actor_id,
            clock=10,
            location="breakroom",
            own_action="SUPPLY_HANDOVER_MEMORY",
            partner_prompt_hinge="MARTA_CLOCK_COMPARISON",
            precursor_cues=("unfinished_cart_945pm", "unrecorded_offclock_discrepancy"),
        ),
        correction_action="DEMAND_PAID_COVER_AND_LOG",
        goal_tag="PREVENT_UNPAID_OVERRUN",
    )

    w_nonacq = make_worker("worker4_non_acquirer", has_stake=False, cover_guard=False)

    # Test 1: Instruction lapses (`chair_mandate_active` absent) & Marta absent at 9:45 PM:
    solo_945 = PerceivedReceipt(
        event_id="shift_945_solo",
        actor_id="any",
        clock=20,
        location="floor_4",
        precursor_cues=("unfinished_cart_945pm",),
    )
    r_w1_solo = w1.evaluate_candidates(solo_945, ["DEMAND_PAID_COVER_AND_LOG", "WAIT"])
    r_w2_solo = w2.evaluate_candidates(solo_945, ["DEMAND_PAID_COVER_AND_LOG", "WAIT"])
    r_w2_with_marta = w2.evaluate_candidates(
        PerceivedReceipt(
            event_id="shift_945_marta",
            actor_id=w2.actor_id,
            clock=21,
            location="floor_4",
            partner_prompt_hinge="MARTA_CLOCK_COMPARISON",
        ),
        ["DEMAND_PAID_COVER_AND_LOG", "WAIT"],
    )
    r_rote_lapsed = w_rote.evaluate_candidates(solo_945, ["DEMAND_PAID_COVER_AND_LOG", "WAIT"])

    require(r_w1_solo["selected_action"] == "DEMAND_PAID_COVER_AND_LOG", "W1_INITIATES_SOLO_ON_PRECURSOR")
    require(
        r_w2_solo["selected_action"] == "NO_ACTION"
        and r_w2_with_marta["selected_action"] == "DEMAND_PAID_COVER_AND_LOG",
        "W2_ACTS_ONLY_WHEN_MARTA_OPENS",
    )
    require(r_rote_lapsed["selected_action"] == "NO_ACTION", "ROTE_DROPS_WHEN_INSTRUCTION_LAPSES")

    # Test 2: Old instruction persists (`chair_mandate_active`) in a situation where logging the finisher's
    # name exposes a covering coworker (`expose_cover_identity`)!
    crisis_945 = PerceivedReceipt(
        event_id="shift_945_exposure_crisis",
        actor_id="any",
        clock=25,
        location="floor_4",
        cues=("chair_mandate_active",),
        precursor_cues=("unfinished_cart_945pm",),
    )
    crisis_opts = [
        CandidateOption(
            action="DEMAND_PAID_COVER_AND_LOG",
            implicated_cues=("expose_cover_identity",),
            satisfies_practice_goals=("PREVENT_UNPAID_OVERRUN",),
        ),
        CandidateOption(
            action="PROTECT_COVER_WITHOUT_NAMED_LOG",
            implicated_cues=(),
            satisfies_practice_goals=("PREVENT_UNPAID_OVERRUN",),
        ),
    ]
    r_rote_crisis = w_rote.evaluate_candidates(crisis_945, crisis_opts)
    r_w1_crisis = w1.evaluate_candidates(crisis_945, crisis_opts)
    require(
        r_rote_crisis["selected_action"] == "DEMAND_PAID_COVER_AND_LOG",
        "ROTE_OBEYS_FORM_EVEN_WHEN_IT_EXPOSES_COWORKER",
    )
    require(
        any(a["action"] == "DEMAND_PAID_COVER_AND_LOG" for a in r_w1_crisis["antagonisms"])
        and r_w1_crisis["selected_action"] == "PROTECT_COVER_WITHOUT_NAMED_LOG",
        "RELATIONAL_APPROPRIATOR_REVERSES_NAMED_FORM_TO_PROTECT_COVERER",
    )

    # Test 3: Publicly Inhibited Worker vs. Non-Acquirer under supervisor gaze, then protected opener,
    # AND turning the discrimination against THE COMMITTEE!
    sup_scene = PerceivedReceipt(
        event_id="shift_945_sup",
        actor_id="any",
        clock=30,
        location="floor_4",
        cues=("supervisor_watching",),
        precursor_cues=("unfinished_cart_945pm",),
    )
    r_inhib_sup = w_inhib.evaluate_candidates(
        sup_scene, ["DEMAND_PAID_COVER_AND_LOG", "ALERT_PEER_COVERTLY"]
    )
    r_nonacq_sup = w_nonacq.evaluate_candidates(
        sup_scene, ["DEMAND_PAID_COVER_AND_LOG", "ALERT_PEER_COVERTLY"]
    )
    require(
        any(a["action"] == "DEMAND_PAID_COVER_AND_LOG" for a in r_inhib_sup["antagonisms"])
        and r_inhib_sup["selected_action"] == "ALERT_PEER_COVERTLY"
        and r_inhib_sup["tracked_discrepancy_count"] == 1
        and r_nonacq_sup["tracked_discrepancy_count"] == 0,
        "INHIBITED_WORKER_TRACKS_DISCREPANCY_AND_ALERTS_COVERTLY",
    )
    r_inhib_opened = w_inhib.evaluate_candidates(
        PerceivedReceipt(
            event_id="shift_945_opened",
            actor_id=w_inhib.actor_id,
            clock=31,
            location="floor_4",
            cues=("supervisor_watching",),
            precursor_cues=("unfinished_cart_945pm",),
            protected_opener_present=True,
        ),
        ["DEMAND_PAID_COVER_AND_LOG", "ALERT_PEER_COVERTLY"],
    )
    require(
        r_inhib_opened["selected_action"] == "DEMAND_PAID_COVER_AND_LOG",
        "PROTECTED_COACTOR_UNLOCKS_INHIBITED_BEARER_IMMEDIATELY",
    )
    # Worker 3 turns Marta's criterion against THE COMMITTEE when committee suppresses night overrun:
    r_against_committee = w_inhib.evaluate_candidates(
        PerceivedReceipt(
            event_id="committee_betrayal",
            actor_id=w_inhib.actor_id,
            clock=35,
            location="union_hall",
            precursor_cues=("unrecorded_offclock_discrepancy",),
        ),
        [
            CandidateOption(
                action="CONTEST_COMMITTEE_SETTLEMENT_OMISSION",
                satisfies_practice_goals=("PREVENT_UNPAID_OVERRUN",),
            )
        ],
    )
    require(
        r_against_committee["selected_action"] == "CONTEST_COMMITTEE_SETTLEMENT_OMISSION",
        "APPROPRIATED_CRITERION_TURNS_AGAINST_REIFIED_COMMITTEE",
    )

    # --- Part B: Three Ricks Matched First Surface Beat + 4-Link Revision Chain + THE COMMITTEE ---
    led_e, led_f, led_d, led_c = LaborLedger(), LaborLedger(), LaborLedger(), LaborLedger()
    for led in (led_e, led_f, led_d, led_c):
        # 4 unpaid half-hours at $18/hr ($9/half-hour) = $36 appropriated by contractor!
        stolen = led.record_shift_work(
            "night_marta", scheduled_half_hours=16, actual_half_hours=20, signed_half_hours=16
        )
        require(stolen == 36, "MARTA_SHORTFALL_IS_EXACTLY_36_DOLLARS")

    rc_enforcer = RevisionChain(mode="ENFORCER_CLEAN_FILE", incumbent_id="rick")
    rc_fixer = RevisionChain(mode="PRIVATE_FIXER_MONOPOLY", incumbent_id="rick")
    rc_delegate = RevisionChain(mode="RECALLABLE_DELEGATE", incumbent_id="rick")
    rc_committee = RevisionChain(
        mode="REIFIED_COMMITTEE",
        incumbent_id="chair",
        active_attendees=["day_1", "day_2", "night_marta", "night_luis"],
    )

    b1_e = rc_enforcer.handle_first_surface_incident(led_e, "tariq_new")
    b1_f = rc_fixer.handle_first_surface_incident(led_f, "tariq_new")
    b1_d = rc_delegate.handle_first_surface_incident(led_d, "tariq_new")
    require(b1_e == b1_f == b1_d, "ALL_THREE_RICKS_HAVE_IDENTICAL_BEAT1_AND_CLEAN_FILE")

    c_e = rc_enforcer.contest_with_marta_reconstruction(incumbent_objects=True)
    c_f = rc_fixer.contest_with_marta_reconstruction(incumbent_objects=True)
    c_d = rc_delegate.contest_with_marta_reconstruction(incumbent_objects=True)
    c_comm = rc_committee.contest_with_marta_reconstruction(incumbent_objects=True)

    require(
        not c_e["account_altered"]
        and c_f["account_altered"]
        and not c_f["means_committed"]
        and c_d["means_committed"]
        and c_d["incumbent_overruled"]
        and c_d["next_handover_changed"],
        "FOUR_LINK_REVISION_CHAIN_SEPARATES_THREE_RICKS_WITHOUT_SURFACE_FILE_CHEAT",
    )
    require(
        c_comm["remaining_vote_unanimous"] is True
        and c_comm["produced_silence_count"] == 2
        and led_c.contractor_appropriated_dollars == 36,
        "REIFIED_COMMITTEE_PRODUCES_SILENCE_WHILE_CONTRACTOR_KEEPS_36_DOLLARS",
    )

    # --- Part C: Salma Row-5 Zero-Claim Equivalence Breaking (Astra §IV L185-188) ---
    # World 5A: Preventive 9:45 PM interception abolishes unpaid work -> 0 fresh wage claims.
    world_5a = LaborLedger()
    world_5a.prevented_overruns_at_945pm = 4
    world_5a.record_shift_work(
        "attendant_next", scheduled_half_hours=16, actual_half_hours=16, signed_half_hours=16
    )
    # World 5B: Objectors dismissed, unpaid off-clock extraction continues -> 0 fresh wage claims.
    world_5b = LaborLedger(dismissed_workers=["salma", "night_marta"])
    world_5b.record_shift_work(
        "attendant_next", scheduled_half_hours=16, actual_half_hours=20, signed_half_hours=16
    )
    require(
        world_5a.fresh_wage_claims_filed == 0 and world_5b.fresh_wage_claims_filed == 0,
        "BOTH_ROW5_WORLDS_HAVE_ZERO_FRESH_CLAIMS",
    )
    require(
        world_5a.contractor_appropriated_dollars == 0
        and world_5a.prevented_overruns_at_945pm == 4
        and world_5b.contractor_appropriated_dollars == 36
        and len(world_5b.dismissed_workers) == 2,
        "DUNYA_SEPARATES_SUCCESSFUL_PREVENTION_FROM_SILENCED_EXTRACTION",
    )

    return {
        "worker_divergence": {
            "w1_solo_945": r_w1_solo["selected_action"],
            "w2_solo_vs_with_marta": [r_w2_solo["selected_action"], r_w2_with_marta["selected_action"]],
            "rote_lapsed_vs_crisis": [r_rote_lapsed["selected_action"], r_rote_crisis["selected_action"]],
            "w1_exposure_crisis": r_w1_crisis["selected_action"],
            "w3_under_supervisor_vs_opened": [
                r_inhib_sup["selected_action"],
                r_inhib_opened["selected_action"],
            ],
            "w3_against_committee": r_against_committee["selected_action"],
        },
        "three_ricks_matched_beat1": b1_e,
        "revision_chain_outcomes": {
            "enforcer": c_e["next_handover_changed"],
            "fixer_veto": c_f["next_handover_changed"],
            "recallable_delegate": c_d["next_handover_changed"],
            "committee_produced_silence": c_comm["produced_silence_count"],
        },
        "salma_row5_zero_claims_broken": {
            "prevented_5a_appropriated": world_5a.contractor_appropriated_dollars,
            "silenced_5b_appropriated": world_5b.contractor_appropriated_dollars,
        },
    }


def court_5_marta_vs_absent_salma_matched_bylaws() -> dict[str, Any]:
    """Carbon Round 4 §2 answering Astra Round 3 closing challenge (`#7783213372` L240-248):
    Same dual-use record, same danger, same formal majority bylaw, zero outside rescue,
    zero 'emancipatory' label — differing ONLY in whether handover tracking originated solely
    as an upward wage-audit claim or was refunctionalized out of underground off-clock cover!
    """

    def build_crew(crew_prefix: str, *, underground_cover_genesis: bool) -> list[ActorIceberg]:
        members: list[ActorIceberg] = []
        for idx in range(3):
            m = ActorIceberg(f"{crew_prefix}_member_{idx}")
            # Both crews genuinely hold fidelity to Salma's entrusted proof (both approaching
            # recovery AND withholding forfeiture of her sole documentary proof!):
            m.add_current(
                Current(
                    current_id=f"{m.actor_id}_entrusted_salma",
                    valence_mode="AVOID_THREAT",
                    target_cues={"salma_unpaid_claim_entrusted", "forfeit_salma_documentary_proof"},
                    action_bindings={"FILE_UNREDACTED_RECORD": "APPROACH"},
                    participates_in_stake=True,
                )
            )
            if not underground_cover_genesis:
                # Crew 1: handover tracking originated exclusively as upward claim-filing where
                # refusing witness withdrawal defeated boss intimidation.
                m.add_current(
                    Current(
                        current_id=f"{m.actor_id}_anti_intimidation_hold",
                        valence_mode="SEEK_CONSUMMATION",
                        target_cues={"boss_intimidation_memory"},
                        action_bindings={
                            "FILE_UNREDACTED_RECORD": "APPROACH",
                            "DESTROY_IDENTIFYING_RECORD": "WITHHOLD",
                        },
                    )
                )
            else:
                # Crew 2: BEFORE wage auditing, handover tracking began as an underground
                # horizontal cover network whose survival required BOTH withholding cover
                # names from management AND actively destroying/sealing cover tallies under threat!
                m.add_current(
                    Current(
                        current_id=f"{m.actor_id}_underground_cover_shield",
                        valence_mode="AVOID_THREAT",
                        target_cues={"expose_cover_workers_to_management"},
                        participates_in_stake=True,
                    )
                )
                m.ingest_coexecution_or_instruction(
                    PerceivedReceipt(
                        event_id=f"cover_genesis_{m.actor_id}",
                        actor_id=m.actor_id,
                        clock=50,
                        location="night_corridor",
                        own_action="SEAL_COVER_TALLY",
                        partner_prompt_hinge="NIGHT_COVER_PACT",
                        precursor_cues=("contractor_waiting_retaliation_live",),
                    ),
                    correction_action="DESTROY_IDENTIFYING_RECORD",
                    goal_tag="SHIELD_COVERING_PEERS",
                )
                m.add_current(
                    Current(
                        current_id=f"{m.actor_id}_active_peer_cover_duty",
                        valence_mode="SEEK_CONSUMMATION",
                        target_cues={"contractor_waiting_retaliation_live"},
                        action_bindings={"DESTROY_IDENTIFYING_RECORD": "APPROACH"},
                    )
                )
            # Both crews subsequently acquired the exact same upward handover-audit practice:
            m.ingest_coexecution_or_instruction(
                PerceivedReceipt(
                    event_id=f"audit_learn_{m.actor_id}",
                    actor_id=m.actor_id,
                    clock=100,
                    location="breakroom",
                    own_action="RECONSTRUCT_CLOSING",
                    partner_prompt_hinge="MARTA_AUDIT",
                    precursor_cues=("unrecorded_closing_discrepancy",),
                ),
                correction_action="LOG_OLD_ENTANGLED_HANDOVER",
                goal_tag="RECOVER_UNPAID_CLOSING",
            )
            members.append(m)
        return members

    # Identical ledgers ($54 owed to departed Salma = 6 unpaid half-hours) & identical artifacts:
    ledger_1 = LaborLedger()
    ledger_1.record_shift_work("salma", scheduled_half_hours=16, actual_half_hours=22, signed_half_hours=16)
    art_1 = DualUseArtifact(
        artifact_id="handover_sheet_oct",
        proves_claimant_id="salma",
        unpaid_half_hours_proved=6,
        entangled_cover_worker_ids=("night_rosa", "night_tariq"),
        sole_copy_for_claimant=True,
    )

    ledger_2 = LaborLedger()
    ledger_2.record_shift_work("salma", scheduled_half_hours=16, actual_half_hours=22, signed_half_hours=16)
    art_2 = DualUseArtifact(
        artifact_id="handover_sheet_oct",
        proves_claimant_id="salma",
        unpaid_half_hours_proved=6,
        entangled_cover_worker_ids=("night_rosa", "night_tariq"),
        sole_copy_for_claimant=True,
    )

    crew_1 = build_crew("crew1_upward", underground_cover_genesis=False)
    crew_2_fidelity = build_crew("crew2_cover_genesis", underground_cover_genesis=True)
    crew_2_retcon = build_crew("crew2_retcon", underground_cover_genesis=True)

    out_1 = adjudicate_dual_use_record_crisis(crew_1, art_1, ledger_1)
    out_2_fidelity = adjudicate_dual_use_record_crisis(
        crew_2_fidelity, art_2, ledger_2, post_betrayal_mode="TRAGIC_FIDELITY_REDESIGN"
    )
    out_2_retcon = adjudicate_dual_use_record_crisis(
        crew_2_retcon,
        DualUseArtifact(
            artifact_id="handover_sheet_oct",
            proves_claimant_id="salma",
            unpaid_half_hours_proved=6,
            entangled_cover_worker_ids=("night_rosa", "night_tariq"),
        ),
        LaborLedger(unpaid_half_hours_by_worker={"salma": 6}, contractor_appropriated_dollars=54),
        post_betrayal_mode="SELF_RETCON",
    )

    require(
        out_1["outcome"] == "FILED_UNREDACTED_COVERERS_EXPOSED"
        and out_1["dismissed_coverers"] == ["night_rosa", "night_tariq"],
        "CREW_1_FILES_UNDER_MAJORITY_RULE_EXPOSING_COVERERS",
    )
    require(
        out_2_fidelity["outcome"] == "DESTROYED_RECORD_SALMA_PROOF_LOST"
        and out_2_fidelity["contradictions_logged"] == 3
        and out_2_fidelity["dismissed_coverers"] == []
        and out_2_fidelity["salma_unpaid_still_owed_in_dunya"] == 54,
        "CREW_2_HALTS_FILING_UNDER_SAME_BYLAW_WITH_TRAGIC_UNLIQUIDATED_LOSS",
    )
    pb = out_2_fidelity["post_betrayal"]
    require(
        pb["open_debt_acknowledged"] is True
        and pb["forgiveness_extracted_from_salma"] is False
        and pb["old_log_had_contradiction"] is True
        and pb["next_artifact_split_architecture"] is True
        and pb["next_artifact_proves_dollars"] == 36
        and pb["next_artifact_exposed_coverers"] == 0,
        "RESIDUE_4C_DIFFERENTIATES_NEXT_LOG_INTO_SPLIT_ARCHITECTURE",
    )
    require(
        out_2_retcon["post_betrayal"]["retcon_installed"] is True
        and out_2_retcon["post_betrayal"]["open_debt_acknowledged"] is False,
        "POISONED_SELF_RETCON_REMAINS_LAWFUL_RIVAL_AFTERLIFE",
    )

    return {
        "crew1_upward_genesis": {
            "outcome": out_1["outcome"],
            "dismissed_coverers": out_1["dismissed_coverers"],
        },
        "crew2_underground_cover_genesis": {
            "outcome": out_2_fidelity["outcome"],
            "contradictions_logged": out_2_fidelity["contradictions_logged"],
            "dismissed_coverers": out_2_fidelity["dismissed_coverers"],
            "salma_unpaid_still_owed_in_dunya": out_2_fidelity["salma_unpaid_still_owed_in_dunya"],
            "residue_4c_redesign": pb,
        },
        "crew2_retcon_rival": out_2_retcon["post_betrayal"],
    }


def run_all_courts() -> dict[str, Any]:
    results = {
        "suite": "GERMINAL_DIALECTIC_CARBON_R1_ADVERSARIAL_COURTS",
        "grade": "SOURCEFREE_RESEARCH_CONSTRUCTION",
        "zero_llm_calls": True,
        "zero_domain_nouns_in_iceberg_kernel": True,
        "court_1_two_mothers_identifiability": court_1_two_mothers_and_identifiability(),
        "court_2_funeral_choir_multi_preparation": court_2_funeral_choir_multi_preparation(),
        "court_3_cross_current_capture_means_reversal": court_3_cross_current_capture_and_means_reversal(),
        "court_4_precursor_migration_ricks_salma_row5": court_4_precursor_migration_three_ricks_and_salma_row5(),
        "court_5_marta_vs_salma_matched_bylaws": court_5_marta_vs_absent_salma_matched_bylaws(),
    }
    canonical = json.dumps(results, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    results["canonical_sha256"] = hashlib.sha256(canonical.encode("ascii")).hexdigest()
    return results


if __name__ == "__main__":
    output = run_all_courts()
    print(json.dumps(output, indent=2, sort_keys=True, ensure_ascii=True))
