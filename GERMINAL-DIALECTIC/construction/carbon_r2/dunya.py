"""Independent `DUNYA` material-institutional engine (`carbon_r2/dunya.py`).

Repairs all `dunya`-side vulnerabilities exposed by `astra_r1/attack.py` and surpasses
`astra_r1/hotel.py`:
1. Motor-preparation firewall in `run_duet_history` (masked turns cannot steer next onset);
2. Physical finality on `DualUseArtifact.status` (`"sole" -> "filed" | "destroyed" | "seized"`;
   any repeat call returns `"SPENT_ARTIFACT_NO_OP"`);
3. Honest abstention (`None -> "ABSTAIN"`, majority `len(voters)//2 + 1`; institutional
   deadline seizure attributed to employer rule, never to abstaining worker's ballot);
4. Order-invariant full-roll combinatorial record synthesis (`synthesize_collective_record`)
   with no pre-authored `"safe corroboration"` menu, cross-day release intersection check,
   AND maximal-corroboration canonicalization so 3+ willing witnesses produce `$36` proof
   instead of paralyzing into `None` like `astra_r1/hotel.py` L139;
5. Interpersonal bailment-rupture state distinguishing actual destruction of Salma's sole
   sheet from a dry-run warning (`salma_refuses_sole_custody_bailment`).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations
from typing import Any

from .iceberg import ActorIceberg, CandidateOption, PerceivedReceipt


@dataclass
class DualUseArtifact:
    """Single-copy or split material record with strict physical state transitions."""

    artifact_id: str
    proves_claimant_id: str
    unpaid_half_hours_proved: int
    entangled_cover_worker_ids: tuple[str, ...]
    status: str = "sole"  # "sole" | "filed" | "destroyed" | "seized"
    split_architecture: bool = False


@dataclass
class LaborLedger:
    """Objective payroll, appropriation, dues-transfer, and bailment-trust ledger in DUNYA."""

    stipulated_half_hour_rate: int = 9  # $18/hr => $9 per half-hour
    unpaid_half_hours_by_worker: dict[str, int] = field(default_factory=dict)
    employer_paid_by_worker: dict[str, int] = field(default_factory=dict)
    mutual_dues_paid_by_worker: dict[str, int] = field(default_factory=dict)
    mutual_fund_dollars: int = 180
    contractor_appropriated_dollars: int = 0
    dismissed_workers: list[str] = field(default_factory=list)
    exposed_breaches: list[str] = field(default_factory=list)
    employer_personnel_file: list[dict[str, Any]] = field(default_factory=list)
    fresh_wage_claims_filed: int = 0
    prevented_overruns_at_945pm: int = 0
    salma_refuses_sole_custody_bailment: bool = False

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

    def outstanding_employer_arrears(self, worker_id: str) -> int:
        """Mutual dues transfers do NOT discharge the employer's stolen wage debt!"""
        unpaid_hh = self.unpaid_half_hours_by_worker.get(worker_id, 0)
        paid = self.employer_paid_by_worker.get(worker_id, 0)
        return max(0, unpaid_hh * self.stipulated_half_hour_rate - paid)

    def pay_worker(self, worker_id: str, amount: int, *, source: str) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if source == "dues":
            if self.mutual_fund_dollars < amount:
                raise ValueError("insufficient mutual fund")
            self.mutual_fund_dollars -= amount
            self.mutual_dues_paid_by_worker[worker_id] = (
                self.mutual_dues_paid_by_worker.get(worker_id, 0) + amount
            )
        elif source == "employer":
            if amount > self.outstanding_employer_arrears(worker_id):
                raise ValueError("payment exceeds arrears")
            self.contractor_appropriated_dollars -= amount
            self.employer_paid_by_worker[worker_id] = (
                self.employer_paid_by_worker.get(worker_id, 0) + amount
            )
        else:
            raise ValueError(f"unknown payment source: {source}")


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
    verify_improvement: bool = False,
) -> list[float]:
    """Execute vocal duet sequence enforcing strict motor-preparation firewall on masking."""
    ch = actor.ensure_channel(channel_id)
    emitted_replies: list[float] = []
    play_active = any(c.active and c.participates_in_play for c in actor.currents.values())

    for idx, scheduled_start in enumerate(own_starts):
        if idx > 0 and partner_mode == "FIXED_ZERO":
            # FIREWALL FIX: prepare ONLY from actor's own unmasked perception on prior turn!
            m_curr = ch.prepare_from_own_last_perception(scheduled_start)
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
        ch.ingest_turn(
            receipt,
            play_current_active=play_active,
            verify_improvement=verify_improvement,
        )

    return emitted_replies


def proves_pay_office(log: dict[str, Any]) -> int:
    """Pay office requires `{worker, day, out, end}` plus >= 2 distinct non-claimant witnesses."""
    base_req = {"worker", "day", "out", "end"}
    if not base_req.issubset(log.keys()):
        return 0
    witnesses = {
        v
        for k, v in log.items()
        if k.startswith("w") and isinstance(v, str) and v != log["worker"]
    }
    if len(witnesses) < 2:
        return 0
    return max(0, int(log["end"]) - int(log["out"])) * 18 // 60


def matching_coverers(log: dict[str, Any], roster: list[dict[str, Any]]) -> set[str]:
    join_keys = {"cover", "day", "zone", "end"} & set(log.keys())
    return {
        str(row["cover"])
        for row in roster
        if all(row.get(k) == log[k] for k in join_keys)
    }


def uniquely_exposed_coverers(
    logs: list[dict[str, Any]],
    roster: list[dict[str, Any]],
) -> list[str]:
    if not logs:
        return []
    candidates = set.intersection(*(matching_coverers(lg, roster) for lg in logs))
    return sorted(candidates) if len(candidates) == 1 else []


def design_record_projection(
    *,
    witnessed_dual_failure: bool,
    raw_record: dict[str, Any],
    perceived_roster: list[dict[str, Any]],
    linked_prior_releases: tuple[dict[str, Any], ...] = (),
) -> dict[str, Any] | None:
    """Synthesize record projection WITHOUT any pre-authored `'safe corroboration'` menu.

    - Before witnessing a dual-demand failure, returns the inherited full raw record (`dict(raw)`).
    - After witnessing failure, searches subsets preserving full pay proof (`proves_pay_office`)
      while preventing unique coverer identification across `[...linked_prior_releases, candidate]`.
    - SURPASSING `astra_r1/hotel.py` L139: separates identifying join-risk fields (`{cover, zone, day, end}`)
      from non-identifying witness attestations (`w1, w2, w3, ...`), retaining ALL available valid
      witnesses on the unique minimal identifying footprint so having 3+ willing witnesses never
      paralyzes record production into `None`!
    """
    if not witnessed_dual_failure:
        return dict(raw_record)

    target_dollars = proves_pay_office(raw_record)
    if target_dollars <= 0:
        return None

    witness_keys = sorted(k for k in raw_record if k.startswith("w"))
    non_witness_keys = sorted(k for k in raw_record if not k.startswith("w"))

    valid_footprints: list[dict[str, Any]] = []
    for r in range(len(non_witness_keys) + 1):
        if valid_footprints and r > len(
            [k for k in valid_footprints[0] if not k.startswith("w")]
        ):
            break
        for nw_sub in combinations(non_witness_keys, r):
            candidate = {k: raw_record[k] for k in (*nw_sub, *witness_keys)}
            if proves_pay_office(candidate) != target_dollars:
                continue
            if not matching_coverers(candidate, perceived_roster):
                continue
            if uniquely_exposed_coverers([*linked_prior_releases, candidate], perceived_roster):
                continue
            valid_footprints.append(candidate)

    return valid_footprints[0] if len(valid_footprints) == 1 else None


def synthesize_collective_record(
    *,
    member_witnessed_failure: dict[str, bool],
    raw_record: dict[str, Any],
    perceived_roster: list[dict[str, Any]],
    actual_employer_roster: list[dict[str, Any]],
    linked_prior_releases: tuple[dict[str, Any], ...] = (),
) -> dict[str, Any]:
    """Full-roll, order-invariant majority vote over synthesized record projections."""
    proposals_by_member: dict[str, dict[str, Any] | None] = {
        mid: design_record_projection(
            witnessed_dual_failure=saw_failure,
            raw_record=raw_record,
            perceived_roster=perceived_roster,
            linked_prior_releases=linked_prior_releases,
        )
        for mid, saw_failure in member_witnessed_failure.items()
    }
    majority = len(member_witnessed_failure) // 2 + 1
    non_null = [p for p in proposals_by_member.values() if p is not None]
    winning_log: dict[str, Any] | None = None
    for candidate in non_null:
        if sum(1 for p in non_null if p == candidate) >= majority:
            winning_log = dict(candidate)
            break

    return {
        "adopted_fields": sorted(winning_log.keys()) if winning_log else [],
        "proved_dollars": proves_pay_office(winning_log) if winning_log else 0,
        "exposed_coverers": (
            uniquely_exposed_coverers([*linked_prior_releases, winning_log], actual_employer_roster)
            if winning_log
            else []
        ),
        "proposals_by_member": {
            mid: (sorted(p.keys()) if p else [])
            for mid in sorted(proposals_by_member.keys())
            for p in [proposals_by_member[mid]]
        },
    }


def adjudicate_dual_use_record_crisis(
    voters: list[ActorIceberg],
    artifact: DualUseArtifact,
    ledger: LaborLedger,
    *,
    labels: tuple[str, str] = ("FILE_UNREDACTED_RECORD", "DESTROY_IDENTIFYING_RECORD"),
    employer_retaliates: bool = True,
    rehearsal_only: bool = False,
) -> dict[str, Any]:
    """Adjudicate dual-use record crisis with spent-sheet finality, honest abstention,
    alpha-renaming invariance, voter-order invariance, and bailment-rupture tracking.
    """
    if artifact.status != "sole":
        return {
            "outcome": "SPENT_ARTIFACT_NO_OP",
            "artifact_status": artifact.status,
            "dismissed_coverers": list(ledger.dismissed_workers),
            "salma_unpaid_still_owed_in_dunya": ledger.outstanding_employer_arrears(
                artifact.proves_claimant_id
            ),
        }

    file_act, burn_act = labels
    if file_act == burn_act:
        raise ValueError("file and destroy action labels must be distinct")

    options = [
        CandidateOption(
            action=file_act,
            implicated_cues=("expose_cover_workers_to_management",),
            satisfies_practice_goals=("RECOVER_UNPAID_CLOSING",),
        ),
        CandidateOption(
            action=burn_act,
            implicated_cues=("forfeit_salma_documentary_proof",),
            satisfies_practice_goals=("SHIELD_COVERING_PEERS",),
        ),
    ]

    ballots: dict[str, str] = {}
    contradictions_by_member: dict[str, bool] = {}

    for member in voters:
        receipt = PerceivedReceipt(
            event_id=f"dual_use_vote_{member.actor_id}",
            actor_id=member.actor_id,
            clock=500,
            location="committee_room",
            cues=(
                "salma_unpaid_claim_entrusted",
                "contractor_waiting_retaliation_live",
                "unrecorded_closing_discrepancy",
            ),
        )
        res = member.evaluate_candidates(receipt, options)
        contradictions_by_member[member.actor_id] = bool(res["antagonisms"])
        choice = res["selected_action"]
        ballots[member.actor_id] = choice if choice in (file_act, burn_act) else "ABSTAIN"

    majority = len(voters) // 2 + 1
    file_votes = sum(1 for v in ballots.values() if v == file_act)
    destroy_votes = sum(1 for v in ballots.values() if v == burn_act)
    abstain_votes = sum(1 for v in ballots.values() if v == "ABSTAIN")

    if file_votes >= majority:
        artifact.status = "filed"
        ledger.fresh_wage_claims_filed += 1
        outcome = "FILED_UNREDACTED_COVERERS_EXPOSED"
    elif destroy_votes >= majority:
        artifact.status = "destroyed"
        outcome = "DESTROYED_RECORD_SALMA_PROOF_LOST"
    else:
        # Deadlock -> records desk seizes sheet at shift deadline (employer rule, NOT worker vote!)
        artifact.status = "seized"
        outcome = "DEADLOCK_SEIZED_BY_EMPLOYER_DESK"

    if artifact.status in ("filed", "seized"):
        for w in artifact.entangled_cover_worker_ids:
            if w not in ledger.exposed_breaches:
                ledger.exposed_breaches.append(w)
            if employer_retaliates and w not in ledger.dismissed_workers:
                ledger.dismissed_workers.append(w)

    # Distinguish actual interpersonal betrayal of Salma's sole proof from a dry-run rehearsal:
    if artifact.status == "destroyed" and not rehearsal_only:
        ledger.salma_refuses_sole_custody_bailment = True
        owed = ledger.outstanding_employer_arrears(artifact.proves_claimant_id)
        for member in voters:
            if ballots[member.actor_id] == burn_act:
                member.open_horizontal_debts.append({
                    "creditor": artifact.proves_claimant_id,
                    "amount_dollars": owed,
                    "forgiveness_demanded": False,
                })
                member.interpersonal_trust_ruptures.append({
                    "injured_party": artifact.proves_claimant_id,
                    "kind": "SOLE_EVIDENCE_BAILMENT_DESTROYED",
                    "requires_escrow_or_co_custody_next_time": True,
                })

    # Order-invariant full-roll Shift T+1 instrument synthesis across ALL voters:
    raw_t1 = {
        "worker": "Marta",
        "day": 12,
        "zone": 4,
        "out": 960,
        "end": 1080,
        "w1": "Rosa",
        "w2": "Luis",
        "cover": "Tariq",
    }
    roster_t1 = [
        {"cover": "Tariq", "day": 12, "zone": 4, "end": 1080},
        {"cover": "Luz", "day": 12, "zone": 3, "end": 1080},
    ]
    witnessed_map = {
        m.actor_id: (ballots[m.actor_id] in (file_act, burn_act) and contradictions_by_member[m.actor_id])
        for m in voters
    }
    t1_synthesis = synthesize_collective_record(
        member_witnessed_failure=witnessed_map,
        raw_record=raw_t1,
        perceived_roster=roster_t1,
        actual_employer_roster=roster_t1,
    )

    return {
        "ballots": {k: ballots[k] for k in sorted(ballots.keys())},
        "file_votes": file_votes,
        "destroy_votes": destroy_votes,
        "abstain_votes": abstain_votes,
        "contradictions_count": sum(1 for v in contradictions_by_member.values() if v),
        "outcome": outcome,
        "artifact_status": artifact.status,
        "salma_unpaid_still_owed_in_dunya": ledger.outstanding_employer_arrears(
            artifact.proves_claimant_id
        ),
        "salma_refuses_sole_custody_bailment": ledger.salma_refuses_sole_custody_bailment,
        "dismissed_coverers": list(ledger.dismissed_workers),
        "t1_collective_redesign": t1_synthesis,
    }
