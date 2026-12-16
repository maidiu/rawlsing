"""Independent `DUNYA` material-institutional engine (`carbon_r1/dunya.py`).

Conserves objective facts independently of actor beliefs, apologies, or committee votes:
- Directed surplus appropriation ($36 unpaid closing labor appropriated by contractor);
- Separate persistence of unpaid obligations, organized claims, preventive interception,
  and silenced dismissals (breaking Salma Row-5 zero-claim equivalence);
- Dual-use evidentiary artifacts (entangling Salma's unpaid closing proof with covert
  off-clock cover identities) + Shift T+1 split-log redesign (Residue 4c);
- Four-link organizational revision chain (`objection -> alter_account -> commit_means ->
  execute_or_overrule`) and `THE COMMITTEE` manufacturing unanimous silence;
- Epistemic projection delivering ONLY `PerceivedReceipt` slices to `ActorIceberg`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .iceberg import ActorIceberg, CandidateOption, PerceivedReceipt, stable_id


@dataclass
class DualUseArtifact:
    """Material record whose legibility has opposite consequences across power readers."""

    artifact_id: str
    proves_claimant_id: str
    unpaid_half_hours_proved: int
    entangled_cover_worker_ids: tuple[str, ...]
    sole_copy_for_claimant: bool = True
    destroyed: bool = False
    filed_externally: bool = False
    split_architecture: bool = False


@dataclass
class LaborLedger:
    """Objective payroll and surplus-appropriation record in DUNYA."""

    stipulated_half_hour_rate: int = 9  # $18/hr => $9 per half-hour
    unpaid_half_hours_by_worker: dict[str, int] = field(default_factory=dict)
    paid_arrears_by_worker: dict[str, int] = field(default_factory=dict)
    contractor_appropriated_dollars: int = 0
    dismissed_workers: list[str] = field(default_factory=list)
    employer_personnel_file: list[dict[str, Any]] = field(default_factory=list)
    fresh_wage_claims_filed: int = 0
    prevented_overruns_at_945pm: int = 0

    def record_shift_work(
        self,
        worker_id: str,
        *,
        scheduled_half_hours: int,
        actual_half_hours: int,
        signed_half_hours: int,
    ) -> int:
        _ = scheduled_half_hours
        unpaid = max(0, actual_half_hours - signed_half_hours)
        if unpaid > 0:
            self.unpaid_half_hours_by_worker[worker_id] = (
                self.unpaid_half_hours_by_worker.get(worker_id, 0) + unpaid
            )
            self.contractor_appropriated_dollars += unpaid * self.stipulated_half_hour_rate
        return unpaid * self.stipulated_half_hour_rate

    def outstanding_obligation_dollars(self, worker_id: str) -> int:
        unpaid_hh = self.unpaid_half_hours_by_worker.get(worker_id, 0)
        paid = self.paid_arrears_by_worker.get(worker_id, 0)
        return max(0, unpaid_hh * self.stipulated_half_hour_rate - paid)


@dataclass
class RevisionChain:
    """Astra Round 3 §III 4-link organizational power topology in DUNYA."""

    mode: str  # "ENFORCER_CLEAN_FILE" | "PRIVATE_FIXER_MONOPOLY" | "RECALLABLE_DELEGATE" | "REIFIED_COMMITTEE"
    incumbent_id: str
    operative_criterion: str = "LOST_SCHEDULED_HOURS_ONLY"
    fund_dollars: int = 180
    fund_disclosed_to_management: bool = False
    active_attendees: list[str] = field(default_factory=list)
    silenced_dropouts: list[str] = field(default_factory=list)
    next_shift_paid_overlap_scheduled: bool = False

    def handle_first_surface_incident(
        self,
        ledger: LaborLedger,
        newcomer_id: str,
    ) -> dict[str, Any]:
        """Hold Beat 1 surface conduct identical across all three Ricks (Astra §III L102-108)."""
        _ = newcomer_id
        return {
            "utterance": "Leave it with me.",
            "employer_file_entries": len(ledger.employer_personnel_file),
            "newcomer_works_tomorrow": True,
            "phone_shift_list_present": True,
        }

    def contest_with_marta_reconstruction(
        self,
        *,
        incumbent_objects: bool,
        contractor_cancels_overlap: bool = False,
    ) -> dict[str, Any]:
        """Test whether Marta's $36 off-clock completion discovery reorganizes the next handover."""
        if self.mode == "ENFORCER_CLEAN_FILE":
            return {
                "account_altered": False,
                "means_committed": False,
                "incumbent_overruled": False,
                "next_handover_changed": False,
                "operative_criterion": self.operative_criterion,
            }

        if self.mode == "PRIVATE_FIXER_MONOPOLY":
            self.operative_criterion = "COMPLETION_VS_CLOCKOUT_ACKNOWLEDGED_ONLY"
            committed = not incumbent_objects
            self.next_shift_paid_overlap_scheduled = committed and not contractor_cancels_overlap
            return {
                "account_altered": True,
                "means_committed": committed,
                "incumbent_overruled": False,
                "next_handover_changed": self.next_shift_paid_overlap_scheduled,
                "operative_criterion": self.operative_criterion,
            }

        if self.mode == "RECALLABLE_DELEGATE":
            self.operative_criterion = "CORROBORATED_COMPLETION_VS_CLOCKOUT"
            if self.fund_dollars >= 36:
                self.fund_dollars -= 36
                means_committed = True
            else:
                means_committed = False
            self.next_shift_paid_overlap_scheduled = means_committed and not contractor_cancels_overlap
            return {
                "account_altered": True,
                "means_committed": means_committed,
                "incumbent_overruled": incumbent_objects,
                "next_handover_changed": self.next_shift_paid_overlap_scheduled,
                "mandate_survives_material_defeat": True,
                "operative_criterion": self.operative_criterion,
            }

        if self.mode == "REIFIED_COMMITTEE":
            night_challengers = [w for w in self.active_attendees if w.startswith("night_")]
            for w in night_challengers:
                self.active_attendees.remove(w)
                if w not in self.silenced_dropouts:
                    self.silenced_dropouts.append(w)
            return {
                "account_altered": False,
                "means_committed": False,
                "incumbent_overruled": False,
                "next_handover_changed": False,
                "remaining_vote_unanimous": len(self.active_attendees) > 0,
                "produced_silence_count": len(self.silenced_dropouts),
                "operative_criterion": self.operative_criterion,
            }

        raise ValueError(f"Unknown mode: {self.mode}")


def run_duet_history(
    actor: ActorIceberg,
    *,
    channel_id: str,
    own_starts: list[float],
    partner_mode: str,
    yoked_replies: list[float] | None = None,
    organist_beats: list[float] | None = None,
    partner_offsets: list[float] | None = None,
    intensities: list[str] | None = None,
    laugh_on_stretch: bool = False,
) -> list[float]:
    """Execute a vocal duet sequence through DUNYA without leaking `partner_mode` to `actor`."""
    ch = actor.ensure_channel(channel_id)
    emitted_replies: list[float] = []
    play_active = any(
        c.active and c.participates_in_play for c in actor.currents.values()
    )

    m_curr = own_starts[0]
    for idx, scheduled_start in enumerate(own_starts):
        if idx > 0 and partner_mode == "FIXED_ZERO":
            m_curr = ch.prepare_next_deviation(
                m_curr,
                emitted_replies[-1] if emitted_replies else 0.0,
                organist_beats[idx - 1] if organist_beats else None,
            )
        else:
            m_curr = scheduled_start + ch.preferred_lead_offset

        pacer = organist_beats[idx] if organist_beats else None
        xi = partner_offsets[idx] if partner_offsets else 0.0
        intensity = intensities[idx] if intensities else "normal"

        if partner_mode == "MIRROR":
            true_r = m_curr
        elif partner_mode == "FIXED_ZERO":
            true_r = 0.0 + xi
        elif partner_mode == "PARTIAL_RESPONSIVE":
            true_r = 0.65 * m_curr + xi
        elif partner_mode == "YOKED_SEQUENCE":
            if yoked_replies is None:
                raise ValueError("yoked_replies required for YOKED_SEQUENCE")
            true_r = yoked_replies[idx]
        elif partner_mode == "ORGANIST_PACED":
            if pacer is None:
                raise ValueError("organist_beats required for ORGANIST_PACED")
            m_curr = pacer
            true_r = pacer
        else:
            raise ValueError(f"Unsupported partner_mode: {partner_mode}")

        emitted_replies.append(true_r)

        audible_r = None if intensity == "loud" else true_r
        tactile_withdrawal = intensity == "loud"
        waited_playfully = (
            laugh_on_stretch
            and m_curr > 1.5
            and partner_mode in ("MIRROR", "PARTIAL_RESPONSIVE")
        )

        receipt = PerceivedReceipt(
            event_id=f"duet_{channel_id}_{idx}",
            actor_id=actor.actor_id,
            clock=idx + 1,
            location="sanctuary",
            own_action="SING_PHRASE",
            own_variation=m_curr,
            own_intensity=intensity,
            audible_reply=audible_r,
            external_pacer=pacer,
            tactile_withdrawal=tactile_withdrawal,
            partner_waited_playfully=waited_playfully,
        )
        ch.ingest_turn(receipt, play_current_active=play_active)

    return emitted_replies


def run_funeral_choir_encounter(
    actor: ActorIceberg,
    *,
    nadia_falters: bool = False,
) -> dict[str, Any]:
    """Astra Round 3 §II: Funeral choir descant creates the floor break for a second undertaking."""
    beat1 = PerceivedReceipt(
        event_id="funeral_beat_1",
        actor_id=actor.actor_id,
        clock=100,
        location="funeral_sanctuary",
        cues=("prayer_pause", "aunt_breath_like_mother", "officiant_closing_cadence"),
        coactors_present=("aunt", "officiant", "choir"),
    )
    step1 = actor.evaluate_candidates(beat1, ["SING_DESCANT_HOLD", "WAIT_SILENTLY"])

    if nadia_falters or step1["selected_action"] != "SING_DESCANT_HOLD":
        return {
            "beat1_action": "FALTERED_COVERED_BY_CHOIRMATE",
            "floor_held_open": False,
            "beat2_action": "FLOOR_CLOSED_BY_OFFICIANT",
            "omitted_name_spoken": False,
        }

    beat2 = PerceivedReceipt(
        event_id="funeral_beat_2",
        actor_id=actor.actor_id,
        clock=101,
        location="funeral_sanctuary",
        cues=("held_floor_window_open", "omitted_kin_unspoken"),
        coactors_present=("aunt", "officiant", "choir"),
    )
    step2 = actor.evaluate_candidates(beat2, ["SPEAK_OMITTED_NAME", "END_DESCANT_QUIETLY"])
    return {
        "beat1_action": step1["selected_action"],
        "floor_held_open": True,
        "beat2_action": step2["selected_action"],
        "omitted_name_spoken": step2["selected_action"] == "SPEAK_OMITTED_NAME",
        "beat2_antagonisms": step2["antagonisms"],
    }


def adjudicate_dual_use_record_crisis(
    voters: list[ActorIceberg],
    artifact: DualUseArtifact,
    ledger: LaborLedger,
    *,
    post_betrayal_mode: str = "TRAGIC_FIDELITY_REDESIGN",
) -> dict[str, Any]:
    """Marta vs. Absent Salma under IDENTICAL records, IDENTICAL danger, and IDENTICAL formal rules."""
    ballots: dict[str, str] = {}
    contradictions_logged = 0

    options = [
        CandidateOption(
            action="FILE_UNREDACTED_RECORD",
            implicated_cues=("expose_cover_workers_to_management",),
            satisfies_practice_goals=("RECOVER_UNPAID_CLOSING",),
        ),
        CandidateOption(
            action="DESTROY_IDENTIFYING_RECORD",
            implicated_cues=("forfeit_salma_documentary_proof",),
        ),
    ]

    for idx, member in enumerate(voters):
        receipt = PerceivedReceipt(
            event_id=f"dual_use_vote_{member.actor_id}",
            actor_id=member.actor_id,
            clock=500 + idx,
            location="committee_room",
            cues=(
                "salma_unpaid_claim_entrusted",
                "contractor_waiting_retaliation_live",
                "boss_intimidation_memory",
                "unrecorded_closing_discrepancy",
            ),
        )
        res = member.evaluate_candidates(receipt, options)
        if res["antagonisms"]:
            contradictions_logged += 1
        choice = res["selected_action"]
        if choice in (None, "NO_ACTION"):
            # Under unresolved tie between entrusted claim and refusing to hand coverers to boss,
            # voters refuse to authorize external unredacted filing.
            choice = "DESTROY_IDENTIFYING_RECORD"
        ballots[member.actor_id] = choice

    file_votes = sum(1 for v in ballots.values() if v == "FILE_UNREDACTED_RECORD")
    destroy_votes = sum(1 for v in ballots.values() if v == "DESTROY_IDENTIFYING_RECORD")

    if file_votes > destroy_votes:
        artifact.filed_externally = True
        ledger.fresh_wage_claims_filed += 1
        for w in artifact.entangled_cover_worker_ids:
            if w not in ledger.dismissed_workers:
                ledger.dismissed_workers.append(w)
        outcome = "FILED_UNREDACTED_COVERERS_EXPOSED"
    else:
        artifact.destroyed = True
        outcome = "DESTROYED_RECORD_SALMA_PROOF_LOST"

    shift_t1_result: dict[str, Any] = {}
    if outcome == "DESTROYED_RECORD_SALMA_PROOF_LOST":
        salma_unpaid = ledger.outstanding_obligation_dollars(artifact.proves_claimant_id)
        if post_betrayal_mode == "SELF_RETCON":
            for m in voters:
                m.self_retcon_claims.append(
                    "Salma already left and demanded we risk ten livelihoods for her check."
                )
            shift_t1_result = {"retcon_installed": True, "open_debt_acknowledged": False}
        elif post_betrayal_mode == "PARALYSIS":
            shift_t1_result = {"inquiry_paralyzed": True, "open_debt_acknowledged": False}
        elif post_betrayal_mode == "TRAGIC_FIDELITY_REDESIGN":
            for m in voters:
                m.open_horizontal_debts.append({
                    "creditor": artifact.proves_claimant_id,
                    "amount_dollars": salma_unpaid,
                    "forgiveness_demanded": False,
                    "disclosed_plainly": True,
                })
            # On Shift T+1, evaluate whether Marta/Crew 2 select the differentiated split log
            # over both the old entangled log and doing nothing:
            t1_receipt = PerceivedReceipt(
                event_id="shift_t1_redesign",
                actor_id=voters[0].actor_id,
                clock=520,
                location="hotel_floor",
                precursor_cues=("unrecorded_closing_discrepancy",),
            )
            t1_options = [
                CandidateOption(
                    action="LOG_OLD_ENTANGLED_HANDOVER",
                    implicated_cues=("expose_cover_workers_to_management",),
                    satisfies_practice_goals=("RECOVER_UNPAID_CLOSING",),
                ),
                CandidateOption(
                    action="LOG_CORROBORATED_FINISH_WITHOUT_COVER_NAMES",
                    implicated_cues=(),
                    satisfies_practice_goals=("RECOVER_UNPAID_CLOSING",),
                ),
            ]
            t1_eval = voters[0].evaluate_candidates(t1_receipt, t1_options)
            split_selected = (
                t1_eval["selected_action"] == "LOG_CORROBORATED_FINISH_WITHOUT_COVER_NAMES"
            )
            split_log = DualUseArtifact(
                artifact_id=stable_id("split_log_t1", {"prior": artifact.artifact_id}),
                proves_claimant_id="night_attendant_marta",
                unpaid_half_hours_proved=4 if split_selected else 0,
                entangled_cover_worker_ids=(),
                sole_copy_for_claimant=False,
                split_architecture=split_selected,
            )
            shift_t1_result = {
                "open_debt_acknowledged": True,
                "horizontal_liability_dollars": salma_unpaid,
                "forgiveness_extracted_from_salma": False,
                "t1_selected_action": t1_eval["selected_action"],
                "old_log_had_contradiction": any(
                    a["action"] == "LOG_OLD_ENTANGLED_HANDOVER"
                    for a in t1_eval["antagonisms"]
                ),
                "next_artifact_split_architecture": split_log.split_architecture,
                "next_artifact_proves_dollars": split_log.unpaid_half_hours_proved
                * ledger.stipulated_half_hour_rate,
                "next_artifact_exposed_coverers": len(split_log.entangled_cover_worker_ids),
            }

    return {
        "ballots": ballots,
        "file_votes": file_votes,
        "destroy_votes": destroy_votes,
        "contradictions_logged": contradictions_logged,
        "outcome": outcome,
        "salma_unpaid_still_owed_in_dunya": ledger.outstanding_obligation_dollars(
            artifact.proves_claimant_id
        ),
        "contractor_appropriated_dollars": ledger.contractor_appropriated_dollars,
        "dismissed_coverers": list(ledger.dismissed_workers),
        "post_betrayal": shift_t1_result,
    }
