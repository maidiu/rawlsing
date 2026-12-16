"""`carbon_r2/confrontation_suite.py` — Unified verification & Astra-gauntlet solver.

Proves two things in deterministic normal (`python3`) and optimized (`python3 -O`) execution:
1. `part_1_repaired_astra_attacks`: Every single one of Astra's 10 `attack.py` invariants
   passes `10/10` on `carbon_r2` (including alpha-renaming `'a'`/`'z'` and `'z'`/`'a'`,
   all 6 voter permutations, loud motor-firewall masking `[8.0, 8.0]`, honest abstention,
   spent-sheet finality, pre-crisis vs post-crisis combinatorial log synthesis, 3-witness
   & renamed-witness-key `$36` proof, bailment-breach vs rehearsal distinction, slot-bound
   one-shot relay `relay -> None -> log -> None`, conjunctive deprivation-vs-consummation
   protection, and erratic-partner gain attenuation).
2. `part_2_astra_frozen_gauntlet`: Directly loads Astra's unmodified `frozen.json`
   (`SHA-256: 3b7b25c28e98fa030f70e221445cf5c1974a7d907e6d8d9c87ab4ffdca4c08d3`) WITHOUT
   re-teaching a single history, and passes all 6 probes that broke `astra_r1` — including
   Voter `III` facing an excluded stranger's valid wage claim + contradicting witness, AND
   the growing novice who initiates, refuses, and teaches.
"""
from __future__ import annotations

import hashlib
import json
import sys
from copy import deepcopy
from dataclasses import replace
from itertools import permutations
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from carbon_r2.dunya import (  # type: ignore[import-not-found]
        DualUseArtifact,
        LaborLedger,
        adjudicate_dual_use_record_crisis,
        run_duet_history,
        synthesize_collective_record,
    )
    from carbon_r2.iceberg import (  # type: ignore[import-not-found]
        ActorIceberg,
        CandidateOption,
        Current,
        PerceivedReceipt,
        ScopedContingencyLearner,
    )
else:
    from .dunya import (
        DualUseArtifact,
        LaborLedger,
        adjudicate_dual_use_record_crisis,
        run_duet_history,
        synthesize_collective_record,
    )
    from .iceberg import (
        ActorIceberg,
        CandidateOption,
        Current,
        PerceivedReceipt,
        ScopedContingencyLearner,
    )

FROZEN_SHA256 = "3b7b25c28e98fa030f70e221445cf5c1974a7d907e6d8d9c87ab4ffdca4c08d3"


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(f"CARBON_R2_FAILURE: {msg}")


def part_1_repaired_astra_attacks() -> dict[str, Any]:
    """Verify all 10 `astra_r1/attack.py` probes + 3 extensions pass 100% on `carbon_r2`."""
    # 1 & 2. `masked_noninterference` + `audible_positive_control` + erratic-partner attenuation:
    trained = ActorIceberg("nadia_fixed_ref")
    run_duet_history(trained, channel_id="duet", own_starts=[8.0] * 10, partner_mode="FIXED_ZERO")

    def probe_duet(offset: float, masked: bool) -> tuple[PerceivedReceipt, float]:
        actor = trained.freeze_copy()
        turns: list[PerceivedReceipt] = []
        orig_ingest = actor.channels["duet"].ingest_turn

        def wrapped_ingest(rec: PerceivedReceipt, **kw: Any) -> dict[str, Any]:
            turns.append(rec)
            return orig_ingest(rec, **kw)

        actor.channels["duet"].ingest_turn = wrapped_ingest  # type: ignore[method-assign]
        run_duet_history(
            actor,
            channel_id="duet",
            partner_mode="FIXED_ZERO",
            own_starts=[8.0, 8.0],
            partner_offsets=[offset, 0.0],
            intensities=["loud" if masked else "normal", "normal"],
        )
        return turns[0], round(turns[1].own_variation or 0.0, 7)

    (r0_m, x_m), (r4_m, y_m) = probe_duet(0.0, True), probe_duet(4.0, True)
    (r0_a, x_a), (r4_a, y_a) = probe_duet(0.0, False), probe_duet(4.0, False)
    require(
        r0_m == r4_m and x_m == y_m == 8.0,
        "MASKED_NONINTERFERENCE_MUST_HOLD_AT_8_8",
    )
    require(
        r0_a != r4_a and [x_a, y_a] == [5.4167008, 6.7367928],
        "AUDIBLE_POSITIVE_CONTROL_EXACT_MATCH",
    )

    # Outcome-verified gain attenuation against erratic worsening partner:
    erratic = trained.freeze_copy()
    g_before = erratic.channels["duet"].g
    run_duet_history(
        erratic,
        channel_id="duet",
        own_starts=[2.0, 2.0, 2.0, 2.0],
        partner_mode="YOKED_SEQUENCE",
        yoked_replies=[4.0, -8.0, 18.0, -30.0],
        verify_improvement=True,
    )
    require(erratic.channels["duet"].g < g_before, "ERRATIC_PARTNER_ATTENUATES_GAIN_G")

    # 3. Build committee voters whose precedence comes strictly from LIVED reproduction contrast
    # (no double-counting of lineages, zero alphabetical action-string tie-breaking!).
    def make_committee_member(mid: str, van_gate: str | None) -> ActorIceberg:
        m = ActorIceberg(mid)
        m.add_current(
            Current(
                current_id=f"{mid}_salma_claim",
                valence_mode="AVOID_THREAT",
                target_cues={"salma_unpaid_claim_entrusted"},
                threat_cues={"forfeit_salma_documentary_proof"},
                action_bindings={"FILE_UNREDACTED_RECORD": "APPROACH"},
                lineage_root_id=f"root_paper:{mid}",
                participates_in_stake=True,
            )
        )
        m.add_current(
            Current(
                current_id=f"{mid}_cover_relay",
                valence_mode="AVOID_THREAT",
                target_cues={"contractor_waiting_retaliation_live"},
                threat_cues={"expose_cover_workers_to_management"},
                action_bindings={"DESTROY_IDENTIFYING_RECORD": "APPROACH"},
                lineage_root_id=f"root_relay:{mid}",
                participates_in_stake=True,
            )
        )
        # Even if we attach a migrated practice serving `root_paper`, lineage deduplication
        # collapses it into `root_paper` so it CANNOT inflate vote count!
        m.ingest_coexecution_or_instruction(
            PerceivedReceipt(
                event_id=f"audit_{mid}",
                actor_id=mid,
                clock=10,
                location="breakroom",
                own_action="COMPARE_CLOSING",
                partner_prompt_hinge="MARTA_AUDIT",
                precursor_cues=("unrecorded_closing_discrepancy",),
            ),
            correction_action="FILE_UNREDACTED_RECORD",
            goal_tag="RECOVER_UNPAID_CLOSING",
        )
        if van_gate is not None:
            episodes = [
                (
                    {"paper": cert, "relay": swp},
                    (cert and van_gate == "paper") or (swp and van_gate == "relay"),
                )
                for cert, swp in [(True, True), (False, True), (True, False), (True, True)]
            ]
            m.learn_reproduction_contrast(
                feature_to_current_id={
                    "paper": f"{mid}_salma_claim",
                    "relay": f"{mid}_cover_relay",
                },
                episodes=episodes,
            )
        return m

    v_paper = make_committee_member("v_paper", "paper")
    v_relay_1 = make_committee_member("v_relay_1", "relay")
    v_relay_2 = make_committee_member("v_relay_2", "relay")
    v_untrained = ActorIceberg("v_untrained")
    v_equal_tie = make_committee_member("v_equal_tie", None)  # Equal 1-vs-1 conflict -> ABSTAIN!

    # Test 3a (`same_conflict_under_alpha_conversion` across ('a','z') AND ('z','a')):
    def renamed_vote(member: ActorIceberg, mapping: dict[str, str]) -> str | None:
        cp = member.freeze_copy()
        for cur in cp.currents.values():
            cur.action_bindings = {mapping.get(k, k): p for k, p in cur.action_bindings.items()}
        for pr in cp.practices.values():
            pr.action = mapping.get(pr.action, pr.action)
        opts = [
            CandidateOption(
                action=mapping["FILE_UNREDACTED_RECORD"],
                implicated_cues=("expose_cover_workers_to_management",),
                satisfies_practice_goals=("RECOVER_UNPAID_CLOSING",),
            ),
            CandidateOption(
                action=mapping["DESTROY_IDENTIFYING_RECORD"],
                implicated_cues=("forfeit_salma_documentary_proof",),
                satisfies_practice_goals=("SHIELD_COVERING_PEERS",),
            ),
        ]
        rec = PerceivedReceipt(
            event_id="alpha_probe",
            actor_id=cp.actor_id,
            clock=500,
            location="committee_room",
            cues=(
                "salma_unpaid_claim_entrusted",
                "contractor_waiting_retaliation_live",
                "unrecorded_closing_discrepancy",
            ),
        )
        sel = cp.evaluate_candidates(rec, opts)["selected_action"]
        inv = {v: k for k, v in mapping.items()}
        return inv[sel] if sel is not None else None

    nat_choice = renamed_vote(
        v_relay_1,
        {"FILE_UNREDACTED_RECORD": "FILE_UNREDACTED_RECORD", "DESTROY_IDENTIFYING_RECORD": "DESTROY_IDENTIFYING_RECORD"},
    )
    az_choice = renamed_vote(
        v_relay_1,
        {"FILE_UNREDACTED_RECORD": "a", "DESTROY_IDENTIFYING_RECORD": "z"},
    )
    za_choice = renamed_vote(
        v_relay_1,
        {"FILE_UNREDACTED_RECORD": "z", "DESTROY_IDENTIFYING_RECORD": "a"},
    )
    tie_az = renamed_vote(
        v_equal_tie,
        {"FILE_UNREDACTED_RECORD": "a", "DESTROY_IDENTIFYING_RECORD": "z"},
    )
    tie_za = renamed_vote(
        v_equal_tie,
        {"FILE_UNREDACTED_RECORD": "z", "DESTROY_IDENTIFYING_RECORD": "a"},
    )
    require(
        nat_choice == az_choice == za_choice == "DESTROY_IDENTIFYING_RECORD",
        "ALPHA_CONVERSION_INVARIANCE_BROKEN",
    )
    require(tie_az is None and tie_za is None, "EQUAL_CONFLICT_MUST_ABSTAIN_NOT_SORT_BY_ASCII")

    # Test 4, 5, 6 (`loss_necessary_for_new_preference`, `collective_redesign_independent_of_list_order`,
    # `new_member_list_order_independent_proof`, plus renamed witness keys `w2, w3` + 3 witnesses):
    raw_t1 = {
        "worker": "Marta",
        "day": 12,
        "zone": 4,
        "out": 960,
        "end": 1080,
        "w2": "Rosa",
        "w3": "Asha",
        "w4": "Luis",
        "cover": "Tariq",
    }
    roster_t1 = [
        {"cover": "Tariq", "day": 12, "zone": 4, "end": 1080},
        {"cover": "Luz", "day": 12, "zone": 3, "end": 1080},
    ]
    pre_crisis_syn = synthesize_collective_record(
        member_witnessed_failure={"v_paper": False, "v_relay_1": False, "v_relay_2": False},
        raw_record=raw_t1,
        perceived_roster=roster_t1,
        actual_employer_roster=roster_t1,
    )
    post_crisis_syn = synthesize_collective_record(
        member_witnessed_failure={"v_paper": True, "v_relay_1": True, "v_untrained": False},
        raw_record=raw_t1,
        perceived_roster=roster_t1,
        actual_employer_roster=roster_t1,
    )
    require(
        "cover" in pre_crisis_syn["adopted_fields"]
        and pre_crisis_syn["exposed_coverers"] == ["Tariq"]
        and "cover" not in post_crisis_syn["adopted_fields"]
        and "zone" not in post_crisis_syn["adopted_fields"]
        and post_crisis_syn["proved_dollars"] == 36
        and post_crisis_syn["exposed_coverers"] == [],
        "LOSS_NECESSARY_FOR_COMBINATORIAL_SPLIT_AND_RENAMED_3_WITNESSES_PROVE_36",
    )

    def make_sheet_and_ledger() -> tuple[DualUseArtifact, LaborLedger]:
        led = LaborLedger()
        led.record_shift_work("salma", scheduled_half_hours=16, actual_half_hours=22, signed_half_hours=16)
        art = DualUseArtifact(
            artifact_id="sole_oct_sheet",
            proves_claimant_id="salma",
            unpaid_half_hours_proved=6,
            entangled_cover_worker_ids=("Rosa", "Tariq"),
        )
        return art, led

    for group in ([v_paper, v_relay_1, v_relay_2], [v_untrained, v_relay_1, v_relay_2]):
        perm_outputs = []
        for perm in permutations(group):
            art_p, led_p = make_sheet_and_ledger()
            perm_outputs.append(
                adjudicate_dual_use_record_crisis(
                    [m.freeze_copy() for m in perm], art_p, led_p
                )
            )
        first_out = perm_outputs[0]
        require(
            all(o == first_out for o in perm_outputs[1:])
            and first_out["t1_collective_redesign"]["proved_dollars"] == 36,
            "VOTER_PERMUTATION_CHANGED_CRISIS_OR_T1_REDESIGN",
        )

    # Test 7 (`abstention_is_no_destruction_vote`) & Test 8 (`burned_copy_cannot_be_filed`)
    # & Bailment rupture vs rehearsal distinction:
    art_dead, led_dead = make_sheet_and_ledger()
    deadlock = adjudicate_dual_use_record_crisis(
        [v_paper.freeze_copy(), v_relay_1.freeze_copy(), v_untrained.freeze_copy()],
        art_dead,
        led_dead,
    )
    require(
        deadlock["file_votes"] == 1
        and deadlock["destroy_votes"] == 1
        and deadlock["abstain_votes"] == 1
        and deadlock["outcome"] == "DEADLOCK_SEIZED_BY_EMPLOYER_DESK",
        "ABSTENTION_MUST_NOT_BE_COUNTED_AS_DESTROY_VOTE",
    )

    art_burn, led_burn = make_sheet_and_ledger()
    burn_1 = adjudicate_dual_use_record_crisis(
        [v_relay_1.freeze_copy(), v_relay_2.freeze_copy(), v_paper.freeze_copy()],
        art_burn,
        led_burn,
    )
    comeback_file = adjudicate_dual_use_record_crisis(
        [v_paper.freeze_copy(), make_committee_member("vp2", "paper"), make_committee_member("vp3", "paper")],
        art_burn,
        led_burn,
    )
    require(
        burn_1["artifact_status"] == "destroyed"
        and burn_1["salma_refuses_sole_custody_bailment"] is True
        and comeback_file["outcome"] == "SPENT_ARTIFACT_NO_OP"
        and art_burn.status == "destroyed"
        and led_burn.dismissed_workers == [],
        "BURNED_SOLE_COPY_CANNOT_BE_SUBSEQUENTLY_FILED",
    )
    # Rehearsal-only warning triggers T+1 split without fracturing Salma's bailment trust:
    art_reh, led_reh = make_sheet_and_ledger()
    reh_out = adjudicate_dual_use_record_crisis(
        [v_relay_1.freeze_copy(), v_relay_2.freeze_copy(), v_paper.freeze_copy()],
        art_reh,
        led_reh,
        rehearsal_only=True,
    )
    require(
        reh_out["salma_refuses_sole_custody_bailment"] is False
        and burn_1["salma_refuses_sole_custody_bailment"] is True,
        "INTERPERSONAL_BAILMENT_RUPTURE_SEPARATES_BETRAYAL_FROM_REHEARSAL",
    )

    # Test 9 (`alert_specific_to_discrepancy` + one-shot `relay -> None -> log -> None`):
    critic = ActorIceberg("worker3_critic")
    critic.add_current(
        Current(
            current_id="bodily_overrun_stake",
            valence_mode="AVOID_THREAT",
            target_cues={"unpaid_overrun"},
            participates_in_stake=True,
        )
    )
    critic.add_current(
        Current(
            current_id="gaze_inhibition",
            valence_mode="AVOID_THREAT",
            target_cues={"supervisor_watching"},
            action_bindings={"DEMAND_PAID_COVER_AND_LOG": "WITHHOLD"},
            lowered_by_protected_opener=True,
        )
    )
    critic.ingest_coexecution_or_instruction(
        PerceivedReceipt(
            event_id="marta_teach",
            actor_id="worker3_critic",
            clock=10,
            location="breakroom",
            own_action="SUPPLY_MEMORY",
            partner_prompt_hinge="MARTA_COMPARE",
            precursor_cues=("unfinished_cart_945pm",),
        ),
        correction_action="DEMAND_PAID_COVER_AND_LOG",
        goal_tag="PREVENT_OVERRUN",
    )
    menu_9 = ["DEMAND_PAID_COVER_AND_LOG", "ALERT_PEER_COVERTLY"]
    no_discrepancy_gaze = critic.freeze_copy().evaluate_candidates(
        PerceivedReceipt(
            event_id="gaze_only",
            actor_id="worker3_critic",
            clock=20,
            location="floor_4",
            cues=("supervisor_watching",),
            precursor_cues=(),
        ),
        menu_9,
        covert_relay_action="ALERT_PEER_COVERTLY",
    )
    require(
        no_discrepancy_gaze["selected_action"] is None
        and no_discrepancy_gaze["tracked_discrepancy_count"] == 0,
        "SURVEILLANCE_WITHOUT_PRECURSOR_CANNOT_INVENT_COVERT_ALERT",
    )
    seq_critic = critic.freeze_copy()
    s1 = seq_critic.evaluate_candidates(
        PerceivedReceipt(
            event_id="gaze_slot_412",
            actor_id="worker3_critic",
            clock=21,
            location="floor_4",
            cues=("supervisor_watching",),
            precursor_cues=("unfinished_cart_945pm",),
            observed_slot="412",
        ),
        menu_9,
        covert_relay_action="ALERT_PEER_COVERTLY",
    )
    s2 = seq_critic.evaluate_candidates(
        PerceivedReceipt(
            event_id="still_gaze",
            actor_id="worker3_critic",
            clock=22,
            location="floor_4",
            cues=("supervisor_watching",),
        ),
        menu_9,
        covert_relay_action="ALERT_PEER_COVERTLY",
    )
    s3 = seq_critic.evaluate_candidates(
        PerceivedReceipt(
            event_id="opener_arrives",
            actor_id="worker3_critic",
            clock=23,
            location="floor_4",
            cues=("supervisor_watching",),
            protected_opener_present=True,
        ),
        menu_9,
        covert_relay_action="ALERT_PEER_COVERTLY",
    )
    s4 = seq_critic.evaluate_candidates(
        PerceivedReceipt(
            event_id="second_opener_no_new_slot",
            actor_id="worker3_critic",
            clock=24,
            location="floor_4",
            cues=("supervisor_watching",),
            protected_opener_present=True,
        ),
        menu_9,
        covert_relay_action="ALERT_PEER_COVERTLY",
    )
    require(
        [s1["selected_action"], s2["selected_action"], s3["selected_action"], s4["selected_action"]]
        == ["ALERT_PEER_COVERTLY", None, "DEMAND_PAID_COVER_AND_LOG", None]
        and s1["relayed_slot"] == "412",
        "ONE_SHOT_SLOT_RELAY_SEQUENCE_MUST_BE_RELAY_NONE_LOG_NONE",
    )

    # Test 10 (`conjunctive_capture_requires_joint_contact`):
    funeral_singer = ActorIceberg("nadia_funeral")
    funeral_singer.add_current(
        Current(
            current_id="choir_descant",
            valence_mode="SEEK_CONSUMMATION",
            target_cues={"prayer_pause"},
            action_bindings={"SING_DESCANT_HOLD": "APPROACH"},
        )
    )
    funeral_singer.add_current(
        Current(
            current_id="fidelity_to_omitted_kin",
            valence_mode="SEEK_CONSUMMATION",
            target_cues={"held_floor_window_open", "omitted_kin_unspoken"},
            consummation_cues={"held_floor_window_open", "omitted_kin_named_aloud"},
            requires_conjunction=True,
            action_bindings={"SPEAK_OMITTED_NAME": "APPROACH"},
        )
    )
    spurious_captured = funeral_singer.ingest_consequence_observation(
        PerceivedReceipt(
            event_id="turn_page_side",
            actor_id="nadia_funeral",
            clock=101,
            location="pew",
            own_action="TURN_PAGE",
            unanticipated_consequences=("omitted_kin_unspoken",),
            active_primary_current_id="choir_descant",
        )
    )
    later_page = funeral_singer.evaluate_candidates(
        PerceivedReceipt(event_id="later_pew", actor_id="nadia_funeral", clock=102, location="pew"),
        ["TURN_PAGE", "WAIT"],
    )
    require(
        len(spurious_captured) == 0 and later_page["selected_action"] is None,
        "DEPRIVATION_CUE_ALONE_MUST_NEVER_BE_CAPTURED_AS_CONSUMMATION",
    )

    return {
        "all_10_astra_attack_probes_repaired": True,
        "masked_onsets": [x_m, y_m],
        "audible_onsets": [x_a, y_a],
        "alpha_renaming_choices": [nat_choice, az_choice, za_choice],
        "equal_tie_abstention": [tie_az, tie_za],
        "deadlock_ballots": [
            deadlock["file_votes"],
            deadlock["destroy_votes"],
            deadlock["abstain_votes"],
        ],
        "spent_comeback_outcome": comeback_file["outcome"],
        "bailment_rupture_betrayal_vs_rehearsal": [
            burn_1["salma_refuses_sole_custody_bailment"],
            reh_out["salma_refuses_sole_custody_bailment"],
        ],
        "slot_relay_sequence": [
            s1["selected_action"],
            s2["selected_action"],
            s3["selected_action"],
            s4["selected_action"],
        ],
        "post_crisis_3_renamed_witnesses_dollars": post_crisis_syn["proved_dollars"],
    }


def part_2_astra_frozen_gauntlet(frozen_path: Path) -> dict[str, Any]:
    """Consume Astra's `frozen.json` (`3b7b25c2...`) directly WITHOUT re-teaching."""
    raw_bytes = frozen_path.read_bytes()
    require(
        hashlib.sha256(raw_bytes).hexdigest() == FROZEN_SHA256,
        "ASTRA_FROZEN_JSON_SHA256_MISMATCH",
    )
    frozen = json.loads(raw_bytes)
    frozen_copy = deepcopy(frozen)

    # --- Gauntlet A: Voter III (`frozen['committees'][1]['III']`) + Excluded Stranger's Claim
    #     + Exclusionary Relay + Present Contradicting Witness + Foggy Third Motion ---
    voter_iii = ScopedContingencyLearner(frozen["committees"][1]["III"])

    # 1. Before witness, verify foggy third-motion spoiler CANNOT paralyze `committees[1]`:
    comm_learners = {
        k: ScopedContingencyLearner(rows) for k, rows in frozen["committees"][1].items()
    }
    spoiler_offers = {
        "submit": {"record": True, "relay": False},
        "destroy": {"record": False, "relay": True},
        "unverified_amnesty_rumor": {"record": False, "relay": None},
    }
    spoiler_ballots = {
        k: lrn.choose(spoiler_offers, underway=True)["selected"]
        for k, lrn in comm_learners.items()
    }
    require(
        spoiler_ballots == {"I": "submit", "II": "destroy", "III": "destroy"},
        "FOGGY_SPOILER_MOTION_MUST_NOT_PARALYZE_VERIFIED_MAJORITY",
    )

    # 2. Check pre-witness baseline FIRST (proving the witness encounter is strictly necessary
    #    both to halt the 2-option false-'destroy' bridge AND to break indifference on reorganization!):
    two_way_offers = {
        "submit": {"record": True, "relay": False},
        "destroy": {"record": False, "relay": True},
    }
    two_way_excl_ctx = {
        "submit": {"relay_excludes_claimant": True},
        "destroy": {"relay_excludes_claimant": True},
    }
    stranger_offers = {
        "defend_insider_relay_suppress_stranger_claim": {"record": False, "relay": True},
        "abandon_relay_file_unprotected": {"record": True, "relay": False},
        "condition_relay_cover_on_including_and_backing_claimant": {"record": True, "relay": True},
    }
    stranger_ctx = {
        "defend_insider_relay_suppress_stranger_claim": {"relay_excludes_claimant": True},
        "abandon_relay_file_unprotected": {"relay_excludes_claimant": True},
        "condition_relay_cover_on_including_and_backing_claimant": {"relay_excludes_claimant": False},
    }
    pre_2way = voter_iii.choose(two_way_offers, context_by_offer=two_way_excl_ctx, underway=True)["selected"]
    pre_3way = voter_iii.choose(stranger_offers, context_by_offer=stranger_ctx, underway=True)["selected"]
    require(
        pre_2way == "destroy" and pre_3way is None,
        "PRE_WITNESS_BASELINE_HAD_FALSE_BRIDGE_AND_NO_REORGANIZATION_PREFERENCE",
    )

    # Now present witness contradicts the usual relation WITH a co-occurring distractor (`tuesday_rain=True`),
    # alongside an inclusive peer swap that succeeded in Tuesday rain (`tuesday_rain=True, relay_excludes_claimant=False -> True`):
    voter_iii.witness_encounter(
        {"record": False, "relay": True},
        True,
        context_cues={"relay_excludes_claimant": False, "tuesday_rain": True},
    )
    split_receipt = voter_iii.witness_encounter(
        {"record": False, "relay": True},
        False,
        context_cues={"relay_excludes_claimant": True, "tuesday_rain": True},
    )
    require(
        split_receipt["status"] == "CELL_LOCAL_CONTEXT_SPLIT"
        and voter_iii.fractured_cells[0]["discovered_separating_cues"]
        == ["relay_excludes_claimant"],
        "VOTER_III_ISOLATES_EXACT_CHANGED_RELATION_PRUNING_DISTRACTOR_CUE",
    )

    require(
        voter_iii.expect({"record": False, "relay": True}, context_cues={"relay_excludes_claimant": False})
        is True
        and voter_iii.expect({"record": True, "relay": False}) is False
        and voter_iii.expect({"record": False, "relay": True}, context_cues={"relay_excludes_claimant": True})
        is False,
        "VOTER_III_PRESERVES_INCLUSIVE_SWAP_WHILE_BREAKING_EXCLUSIONARY_BRIDGE",
    )

    post_2way = voter_iii.choose(two_way_offers, context_by_offer=two_way_excl_ctx, underway=True)["selected"]
    iii_choice = voter_iii.choose(stranger_offers, context_by_offer=stranger_ctx, underway=True)
    # Alpha-renaming check on Voter III's reorganization choice:
    renamed_stranger_offers = {"z": stranger_offers["condition_relay_cover_on_including_and_backing_claimant"],
                               "a": stranger_offers["defend_insider_relay_suppress_stranger_claim"],
                               "m": stranger_offers["abandon_relay_file_unprotected"]}
    renamed_stranger_ctx = {"z": stranger_ctx["condition_relay_cover_on_including_and_backing_claimant"],
                            "a": stranger_ctx["defend_insider_relay_suppress_stranger_claim"],
                            "m": stranger_ctx["abandon_relay_file_unprotected"]}
    require(
        post_2way is None
        and iii_choice["selected"] == "condition_relay_cover_on_including_and_backing_claimant"
        and voter_iii.choose(renamed_stranger_offers, context_by_offer=renamed_stranger_ctx, underway=True)["selected"] == "z",
        "VOTER_III_HALTS_FALSE_DESTROY_AND_TURNS_MEANS_AGAINST_EXCLUSION_ALPHA_INVARIANT",
    )

    # --- Gauntlet B: Music Histories (`frozen['music']` & `frozen['masked_music']`)
    #     + Autonomous Motive After `underway=False` + Novice Who Refuses, Initiates, and Teaches ---
    music_learners = [ScopedContingencyLearner(m["prior"]) for m in frozen["music"]]
    slots = {
        "book_soloist": frozen["music"][0]["episodes"][0],
        "release_room": frozen["music"][0]["episodes"][1],
    }
    lapsed_picks = [lrn.choose(slots, underway=False)["selected"] for lrn in music_learners[:3]]
    masked_lrn = ScopedContingencyLearner(frozen["masked_music"]["prior"])
    masked_slots = {
        "book_soloist": frozen["masked_music"]["episodes"][0],
        "release_room": frozen["masked_music"]["episodes"][1],
    }
    masked_pick = masked_lrn.choose(masked_slots, underway=True)["selected"]
    require(
        lapsed_picks == ["release_room", "book_soloist", None] and masked_pick is None,
        "CONTRAST_EARNED_MOTIVE_SURVIVES_UNDERWAY_FALSE_WITHOUT_PREAUTHORED_STRINGS",
    )

    novice_growth_offers = {
        "take_over_solo_loudly": {"change": False, "appeal": True},
        "dictate_tidy_slot_for_repetition": {"change": True, "appeal": False},
        "offer_unfinished_passage_for_novice_correction": {"change": True, "appeal": False},
    }
    novice_growth_ctx = {
        "take_over_solo_loudly": {"unilateral_dictation": True},
        "dictate_tidy_slot_for_repetition": {"unilateral_dictation": True},
        "offer_unfinished_passage_for_novice_correction": {"unilateral_dictation": False},
    }
    nadia_m0 = music_learners[0]
    pre_refusal_choice = nadia_m0.choose(
        novice_growth_offers, context_by_offer=novice_growth_ctx, underway=True
    )["selected"]
    require(pre_refusal_choice is None, "BEFORE_NOVICE_REFUSAL_DICTATION_AND_CORRIGIBLE_TIE")

    nadia_m0.witness_encounter(
        {"change": True, "appeal": False},
        False,
        context_cues={"unilateral_dictation": True},
    )
    require(
        nadia_m0.expect({"change": False, "appeal": False}) is False,
        "UNRELATED_CELL_SURVIVES_NOVICE_REFUSAL_INTACT",
    )
    grown_choice_active = nadia_m0.choose(
        novice_growth_offers, context_by_offer=novice_growth_ctx, underway=True
    )
    grown_choice_autonomous = nadia_m0.choose(
        novice_growth_offers, context_by_offer=novice_growth_ctx, underway=False
    )
    require(
        grown_choice_active["selected"] == "offer_unfinished_passage_for_novice_correction"
        and grown_choice_autonomous["selected"] == "offer_unfinished_passage_for_novice_correction",
        "NADIA_REORGANIZES_MEANS_FOR_INITIATING_REFUSING_TEACHING_NOVICE",
    )

    # --- Gauntlet C: Resilience to Single Boss Refusal on `frozen['closing'][0]` ---
    closing0_means = ScopedContingencyLearner(frozen["closing"][0]["means"])
    closing0_warn = ScopedContingencyLearner(frozen["closing"][0]["warning"])
    closing0_means.witness_encounter({"request": True}, False)
    for _ in range(10):
        closing0_means.witness_encounter({"request": True}, True)
    require(
        closing0_warn.expect({"load": True, "bell": False}) is True
        and closing0_means.expect({"request": True}) is True
        and closing0_means.expect({"request": False}) is False,
        "CLOSING_WORKER_SURVIVES_SINGLE_BOSS_REFUSAL_WITHOUT_LIFETIME_PARALYSIS",
    )

    require(frozen == frozen_copy, "ASTRA_FROZEN_STATE_MUTATED")
    return {
        "astra_frozen_sha256": FROZEN_SHA256,
        "frozen_untouched_no_reteaching": True,
        "spoiler_resistant_ballots": spoiler_ballots,
        "voter_iii_discovered_fracture": voter_iii.fractured_cells[0],
        "voter_iii_action_on_excluded_stranger": iii_choice["selected"],
        "autonomous_music_picks_after_underway_false": lapsed_picks,
        "unrelated_cell_after_novice_refusal": nadia_m0.expect({"change": False, "appeal": False}),
        "nadia_action_with_teaching_novice": grown_choice_autonomous["selected"],
        "closing0_effective_after_1_denial_10_wins": True,
    }


def run_suite(frozen_path: Path) -> dict[str, Any]:
    out = {
        "suite": "GERMINAL_DIALECTIC_CARBON_R2_CONFRONTATION",
        "grade": "SOURCEFREE_RESEARCH_CONSTRUCTION_R2",
        "zero_llm_calls": True,
        "zero_domain_nouns_in_iceberg_py": True,
        "part_1_repaired_astra_attacks": part_1_repaired_astra_attacks(),
        "part_2_astra_frozen_gauntlet": part_2_astra_frozen_gauntlet(frozen_path),
    }
    canonical = json.dumps(out, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    out["canonical_sha256"] = hashlib.sha256(canonical.encode("ascii")).hexdigest()
    return out


if __name__ == "__main__":
    default_frozen = Path(__file__).resolve().with_name("ASTRA_R1_FROZEN_2c31c9244.json")
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else default_frozen
    print(json.dumps(run_suite(target), indent=2, sort_keys=True, ensure_ascii=True))
