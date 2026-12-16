"""Actor-local Iceberg kernel (`carbon_r1/iceberg.py`).

ZERO domain nouns live in this module (no choir, hymn, hotel, funeral, Marta, Salma,
or Rick literals). The exact same domain-free engine runs vocal duets, funeral floor
interventions, novice teaching, and hotel labor committees.

Enforces a hard epistemic firewall: `ActorIceberg` never receives a `DUNYA` reference,
hidden partner policies, unseen witness records, or political/moral personality labels.
Honors R86 `psychodynamics.py` (`4de0a0c8`) non-unitary `APPROACH` vs `WITHHOLD`
(`UNRESOLVED_CONTRADICTION` and `SITUATED_ACQUIRED_INHIBITION`) while replacing R86's
four hardcoded bottlenecks (`joint_practice_genesis.py`, `unintended_goods.py`,
`relational_metabolism.py`, `institutional_reproduction.py`).
"""
from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field
from typing import Any

GRADE = "SOURCEFREE_RESEARCH_CONSTRUCTION"

FORBIDDEN_RECEIPT_KEYS = frozenset({
    "dunya",
    "world_state",
    "partner_secret_policy",
    "mother_hidden_slope",
    "true_phrase_carrier",
    "political_type",
    "emancipatory_flag",
    "authoritarian_score",
    "unseen_witness_ledger",
})


def stable_id(prefix: str, payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return f"{prefix}_{hashlib.sha256(raw.encode('ascii')).hexdigest()[:16]}"


@dataclass(frozen=True)
class PerceivedReceipt:
    """Strictly actor-accessible sensory and practical signals from one beat/episode."""

    event_id: str
    actor_id: str
    clock: int
    location: str
    cues: tuple[str, ...] = ()
    own_action: str | None = None
    own_variation: float | None = None
    own_intensity: str = "normal"  # "soft" | "normal" | "loud"
    audible_reply: float | None = None  # None when acoustically masked or absent
    external_pacer: float | None = None  # Audible external pacer (e.g. common reference beat)
    tactile_withdrawal: bool = False  # Non-auditory withdrawal felt even under acoustic masking
    partner_waited_playfully: bool = False  # Accessible playful yield when actor stretched turn
    coactors_present: tuple[str, ...] = ()
    partner_prompt_hinge: str | None = None  # Phase-1 co-execution hinge initiated by Other
    precursor_cues: tuple[str, ...] = ()  # Task-internal precursor cues observed before outcome
    unanticipated_consequences: tuple[str, ...] = ()  # Perceived novel differences
    prevented_or_masked_consequences: tuple[str, ...] = ()  # Experienced blockage/loss of prior outcome
    protected_opener_present: bool = False  # Coactor absorbing initial sanction threshold
    active_primary_current_id: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        leaked = FORBIDDEN_RECEIPT_KEYS.intersection(self.extra.keys())
        if leaked:
            raise ValueError(f"ORACLE_LEAKAGE_REJECTED: {sorted(leaked)}")


@dataclass(frozen=True)
class CandidateOption:
    """R3 §3.2 scoped prospective action possibility with explicit contact hypotheses.

    Carries prospective affordance contacts without deciding what the actor chooses.
    """

    action: str
    enables_consequences: tuple[str, ...] = ()
    destroys_consequences: tuple[str, ...] = ()
    implicated_cues: tuple[str, ...] = ()
    satisfies_practice_goals: tuple[str, ...] = ()


@dataclass
class CoupledChannel:
    """Two-derivative asymmetric directed sensorimotor/turn-taking channel.

    Separates:
    - `s_hat` (outward solicitation / floor-command): d(r_tilde) / d(m_tilde)
    - `g` (inward accommodation / discrepancy correction): d(m_{t+1}) / d(r_tilde - m_tilde)
    - `preferred_lead_offset`: shift in actor's own preferred onset (e.g. stretched lead-in)
    - `memorized_decay_factor`: optional pure autoregressive motor habit (for rival control)

    IDENTIFIABILITY INVARIANT: `g` updates ONLY when nonzero unmasked discrepancy
    `d_t = r_tilde - m_tilde` is experienced. Under exact mirroring (`r_t == m_t`),
    `d_t == 0` identically on every turn, so `delta_g == 0` strictly.
    """

    channel_id: str
    g_initial: float = 0.0
    g: float = 0.0
    s_hat: float = 0.0
    preferred_lead_offset: float = 0.0
    memorized_decay_factor: float | None = None
    prev_m_tilde: float | None = None
    prev_r_tilde: float | None = None
    prev_discrepancy: float | None = None
    unmasked_observations: int = 0
    masked_observations: int = 0
    tactile_withdrawals_under_masking: int = 0
    duet_delta_g: float = 0.0
    duet_delta_s: float = 0.0
    sum_dm_dr: float = 0.0
    sum_dm_sq: float = 0.0
    history_refs: list[str] = field(default_factory=list)

    def prepare_next_deviation(
        self,
        current_m: float,
        heard_r: float | None,
        external_pacer: float | None = None,
    ) -> float:
        if self.memorized_decay_factor is not None:
            return current_m * self.memorized_decay_factor
        pacer = external_pacer or 0.0
        m_tilde = current_m - pacer
        if heard_r is None:
            return current_m + self.preferred_lead_offset
        r_tilde = heard_r - pacer
        discrepancy = r_tilde - m_tilde
        return pacer + m_tilde + self.g * discrepancy + self.preferred_lead_offset

    def ingest_turn(
        self,
        receipt: PerceivedReceipt,
        *,
        lr_g: float = 0.12,
        play_current_active: bool = False,
    ) -> dict[str, Any]:
        if receipt.own_variation is None:
            return {"updated": False}

        # Selective endogenous censorship: loud entry masks vocal reply (`audible_reply is None`)
        # while non-auditory tactile withdrawal remains perceptible.
        if receipt.audible_reply is None:
            self.masked_observations += 1
            if receipt.tactile_withdrawal:
                self.tactile_withdrawals_under_masking += 1
            self.history_refs.append(receipt.event_id)
            return {
                "updated": False,
                "censored_auditory_return": True,
                "tactile_withdrawal_felt": receipt.tactile_withdrawal,
            }

        pacer = receipt.external_pacer or 0.0
        m_tilde = receipt.own_variation - pacer
        r_tilde = receipt.audible_reply - pacer
        discrepancy = r_tilde - m_tilde
        self.unmasked_observations += 1

        # 1. Outward solicitation / floor-command update (`s_hat = d r_tilde / d m_tilde`)
        # via O(1) sufficient statistics (`sum_dm_dr`, `sum_dm_sq`), free of recency-step noise.
        # Requires actual own variation independent of external pacer (`dm != 0`).
        if self.prev_m_tilde is not None and self.prev_r_tilde is not None:
            dm = m_tilde - self.prev_m_tilde
            dr = r_tilde - self.prev_r_tilde
            if abs(dm) > 1e-9:
                self.sum_dm_dr += dm * dr
                self.sum_dm_sq += dm * dm
                old_s = self.s_hat
                raw_s = self.sum_dm_dr / (self.sum_dm_sq + 1.0)
                self.s_hat = max(-1.0, min(1.5, raw_s))
                self.duet_delta_s += self.s_hat - old_s

        # 2. Leading elongation when own stretch visibly delays partner (`s_hat > 0.4`)
        # and contacts an active play current (`partner_waited_playfully`).
        if (
            play_current_active
            and receipt.partner_waited_playfully
            and m_tilde > 0.0
            and self.s_hat > 0.4
        ):
            self.preferred_lead_offset = min(6.0, self.preferred_lead_offset + 0.45 * m_tilde)

        # 3. Inward discrepancy-correction update (`g`).
        # Strictly gated by nonzero experienced discrepancy (`abs(discrepancy) > 0`).
        # Note: discrepancy `r_tilde - m_tilde = (s - 1)*m_tilde + xi` ALREADY vanishes
        # identically when `s == 1` and `xi == 0`; we do NOT multiply by `(1 - s_hat)`,
        # which would falsely block Konvalinka (2010) mutual adaptation when `s > 0` and `xi != 0`.
        if abs(discrepancy) > 1e-9:
            drive = min(1.0, abs(discrepancy) / (abs(discrepancy) + 4.0))
            old_g = self.g
            delta = lr_g * drive * (0.65 - self.g)
            if delta > 0.0:
                self.g = min(1.0, self.g + delta)
                self.duet_delta_g += self.g - old_g

        self.prev_m_tilde = m_tilde
        self.prev_r_tilde = r_tilde
        self.prev_discrepancy = discrepancy
        self.history_refs.append(receipt.event_id)
        return {
            "updated": True,
            "m_tilde": round(m_tilde, 5),
            "r_tilde": round(r_tilde, 5),
            "discrepancy": round(discrepancy, 5),
            "s_hat": round(self.s_hat, 5),
            "g": round(self.g, 5),
            "preferred_lead_offset": round(self.preferred_lead_offset, 5),
        }

    def sever_acquired_duet_gain(self) -> None:
        """Diagnostic ablation: remove only duet-acquired `delta_g`, keeping motor/hearing."""
        self.g = max(0.0, self.g - self.duet_delta_g)
        self.duet_delta_g = 0.0


@dataclass
class Current:
    """History-anchored organismic or relational current (non-scalar, non-unitary)."""

    current_id: str
    valence_mode: str  # "SEEK_CONSUMMATION" | "AVOID_THREAT" | "COMPLIANCE"
    target_cues: set[str]
    action_bindings: dict[str, str] = field(default_factory=dict)  # action -> "APPROACH" | "WITHHOLD"
    origin_event_refs: list[str] = field(default_factory=list)
    lowered_by_protected_opener: bool = False
    requires_conjunction: bool = False  # If True, ALL target_cues must be co-present
    participates_in_play: bool = False
    participates_in_stake: bool = False
    satiated: bool = False
    active: bool = True


@dataclass
class MigratedPractice:
    """Records how initiation of a correction/practice is anchored (Phase 1 vs Phase 2 vs Rote)."""

    practice_id: str
    action: str
    goal_tag: str
    anchor_mode: str  # "PARTNER_PROMPT_ONLY" | "ROTE_INSTRUCTION" | "PRECURSOR_APPROPRIATED"
    trigger_cues: set[str]
    serving_current_ids: list[str]
    origin_event_refs: list[str]


@dataclass
class CapturedEnd:
    """Emergent end formed via Leontiev (Ch. V, PDF p. 36) Cross-Current Capture."""

    end_id: str
    captured_consequence: str
    desired_presence: bool  # True if consequence consummates/relieves R2; False if it threatens R2
    capturing_current_id: str
    original_current_id: str
    origin_event_ref: str


@dataclass
class ActorIceberg:
    """Domain-free historically becoming actor state. Zero demographic or political labels."""

    actor_id: str
    channels: dict[str, CoupledChannel] = field(default_factory=dict)
    currents: dict[str, Current] = field(default_factory=dict)
    practices: dict[str, MigratedPractice] = field(default_factory=dict)
    captured_ends: dict[str, CapturedEnd] = field(default_factory=dict)
    receipt_log: list[str] = field(default_factory=list)
    tracked_discrepancies: list[dict[str, Any]] = field(default_factory=list)
    # Lived empirical action->consequence memory: consequence -> {"enabled_by": set, "destroyed_by": set}
    consequence_action_history: dict[str, dict[str, set[str]]] = field(default_factory=dict)
    open_horizontal_debts: list[dict[str, Any]] = field(default_factory=list)
    self_retcon_claims: list[str] = field(default_factory=list)

    def freeze_copy(self) -> ActorIceberg:
        """Deep-copy frozen state so diagnostic probes never write back to lived biography."""
        return copy.deepcopy(self)

    def ensure_channel(self, channel_id: str, *, g_initial: float = 0.0) -> CoupledChannel:
        if channel_id not in self.channels:
            self.channels[channel_id] = CoupledChannel(
                channel_id=channel_id, g_initial=g_initial, g=g_initial
            )
        return self.channels[channel_id]

    def add_current(self, current: Current) -> None:
        self.currents[current.current_id] = current

    def ingest_consequence_observation(self, receipt: PerceivedReceipt) -> list[CapturedEnd]:
        """Record lived action->consequence links & test Leontiev p. 36 Cross-Current Capture.

        Zero hardcoded action mappings: the actor learns strictly from lived episodes
        which own actions preceded vs. masked/prevented a perceived consequence.
        """
        self.receipt_log.append(receipt.event_id)
        newly_captured: list[CapturedEnd] = []

        if receipt.own_action:
            for cons in receipt.unanticipated_consequences:
                slot = self.consequence_action_history.setdefault(
                    cons, {"enabled_by": set(), "destroyed_by": set()}
                )
                slot["enabled_by"].add(receipt.own_action)
            for lost in receipt.prevented_or_masked_consequences:
                slot = self.consequence_action_history.setdefault(
                    lost, {"enabled_by": set(), "destroyed_by": set()}
                )
                slot["destroyed_by"].add(receipt.own_action)

        primary_r1 = receipt.active_primary_current_id
        for cons in receipt.unanticipated_consequences:
            for cid, cur in self.currents.items():
                if not cur.active or cid == primary_r1:
                    continue
                if cons not in cur.target_cues:
                    continue
                # SEEK_CONSUMMATION pursues the consequence; AVOID_THREAT seeks to prevent it,
                # unless the consequence is marked in `extra["relieves_threat_cues"]`.
                relieves = cons in receipt.extra.get("relieves_threat_cues", ())
                desired = (cur.valence_mode == "SEEK_CONSUMMATION") or relieves
                eid = stable_id(
                    "captured_end",
                    {"actor": self.actor_id, "cons": cons, "r2": cid, "desired": desired},
                )
                if eid not in self.captured_ends:
                    cap = CapturedEnd(
                        end_id=eid,
                        captured_consequence=cons,
                        desired_presence=desired,
                        capturing_current_id=cid,
                        original_current_id=primary_r1 or "NONE",
                        origin_event_ref=receipt.event_id,
                    )
                    self.captured_ends[eid] = cap
                    newly_captured.append(cap)
        return newly_captured

    def ingest_coexecution_or_instruction(
        self,
        receipt: PerceivedReceipt,
        *,
        correction_action: str,
        goal_tag: str,
        instruction_cue: str | None = None,
    ) -> MigratedPractice | None:
        """Three-phase handover of who initiates a correction (`p -> B`).

        - Phase 0 (partner acted without learner participation): forms nothing.
        - Rote instruction (`instruction_cue` supplied without co-executed precursor):
          binds action strictly to `instruction_cue` and compliance current.
        - Phase 1 (co-executed partner's prompt hinge without recurring own precursor + stake):
          binds action to `partner_prompt:<hinge>` (requires partner to initiate!).
        - Phase 2 (co-executed hinge + accessible task precursor `p` + own active stake current):
          migrates initiation upstream onto precursor `p`.
        """
        self.receipt_log.append(receipt.event_id)
        if instruction_cue is not None and receipt.partner_prompt_hinge is None:
            pid = stable_id(
                "practice_rote",
                {"actor": self.actor_id, "act": correction_action, "cue": instruction_cue},
            )
            prac = MigratedPractice(
                practice_id=pid,
                action=correction_action,
                goal_tag=goal_tag,
                anchor_mode="ROTE_INSTRUCTION",
                trigger_cues={instruction_cue},
                serving_current_ids=[
                    cid for cid, c in self.currents.items() if c.valence_mode == "COMPLIANCE"
                ],
                origin_event_refs=[receipt.event_id],
            )
            self.practices[pid] = prac
            return prac

        if receipt.own_action is None or receipt.partner_prompt_hinge is None:
            return None

        stake_currents = [
            cid for cid, c in self.currents.items() if c.active and c.participates_in_stake
        ]
        if receipt.precursor_cues and stake_currents:
            pid = stable_id(
                "practice_migrated",
                {
                    "actor": self.actor_id,
                    "act": correction_action,
                    "precursors": sorted(receipt.precursor_cues),
                },
            )
            prac = MigratedPractice(
                practice_id=pid,
                action=correction_action,
                goal_tag=goal_tag,
                anchor_mode="PRECURSOR_APPROPRIATED",
                trigger_cues=set(receipt.precursor_cues),
                serving_current_ids=stake_currents,
                origin_event_refs=[receipt.event_id],
            )
            self.practices[pid] = prac
            return prac

        pid = stable_id(
            "practice_prompt_keyed",
            {"actor": self.actor_id, "act": correction_action, "prompt": receipt.partner_prompt_hinge},
        )
        prac = MigratedPractice(
            practice_id=pid,
            action=correction_action,
            goal_tag=goal_tag,
            anchor_mode="PARTNER_PROMPT_ONLY",
            trigger_cues={f"partner_prompt:{receipt.partner_prompt_hinge}"},
            serving_current_ids=stake_currents,
            origin_event_refs=[receipt.event_id],
        )
        self.practices[pid] = prac
        return prac

    def evaluate_candidates(
        self,
        receipt: PerceivedReceipt,
        candidates: list[str | CandidateOption],
    ) -> dict[str, Any]:
        """Non-unitary psychodynamic composition (R86 `psychodynamics.py` compatible)."""
        options: list[CandidateOption] = [
            c if isinstance(c, CandidateOption) else CandidateOption(action=c)
            for c in candidates
        ]
        option_by_action = {o.action: o for o in options}
        active_cues = (
            set(receipt.cues)
            | set(receipt.precursor_cues)
            | ({f"partner_prompt:{receipt.partner_prompt_hinge}"} if receipt.partner_prompt_hinge else set())
        )

        # Precursor-appropriated practices notice and track live discrepancies internally
        # even when outward public speech is inhibited by sanction risk!
        active_practice_goals: dict[str, list[str]] = {}
        for pid, prac in self.practices.items():
            if prac.trigger_cues & active_cues:
                if prac.anchor_mode == "PRECURSOR_APPROPRIATED":
                    self.tracked_discrepancies.append({
                        "event_id": receipt.event_id,
                        "matched_cues": sorted(prac.trigger_cues & active_cues),
                        "practice_ref": pid,
                    })
                    active_practice_goals.setdefault(prac.goal_tag, []).append(pid)

        forces: dict[str, dict[str, list[str]]] = {
            o.action: {"APPROACH": [], "WITHHOLD": []} for o in options
        }

        # 1. Direct currents (unsatiated, cue-matched, honoring conjunctions & opener threshold).
        for cid, cur in self.currents.items():
            if not cur.active or cur.satiated:
                continue
            if cur.lowered_by_protected_opener and receipt.protected_opener_present:
                continue
            for o in options:
                combined_cues = active_cues | set(o.implicated_cues)
                if cur.target_cues:
                    matched = (
                        cur.target_cues.issubset(combined_cues)
                        if cur.requires_conjunction
                        else bool(cur.target_cues & combined_cues)
                    )
                    if not matched:
                        continue
                pol = cur.action_bindings.get(o.action)
                if pol in ("APPROACH", "WITHHOLD"):
                    forces[o.action][pol].append(f"current:{cid}")
                elif cur.valence_mode == "AVOID_THREAT" and (cur.target_cues & set(o.implicated_cues)):
                    # Option itself implicates a threat cue guarded by an active AVOID_THREAT current.
                    forces[o.action]["WITHHOLD"].append(f"threat_guard:{cid}")

        # 2. Practices (direct action + relational goal satisfaction for alternative means).
        for pid, prac in self.practices.items():
            if not (prac.trigger_cues & active_cues):
                continue
            if prac.action in forces:
                forces[prac.action]["APPROACH"].append(f"practice:{pid}")
            if prac.anchor_mode == "PRECURSOR_APPROPRIATED":
                for o in options:
                    if prac.goal_tag in o.satisfies_practice_goals and o.action != prac.action:
                        forces[o.action]["APPROACH"].append(f"appropriated_goal:{pid}")

        # 3. Captured emergent ends (lived action-consequence memory + R3 §3.2 option contacts).
        for eid, cap in self.captured_ends.items():
            r2 = self.currents.get(cap.capturing_current_id)
            if r2 is None or not r2.active:
                continue
            lived = self.consequence_action_history.get(
                cap.captured_consequence, {"enabled_by": set(), "destroyed_by": set()}
            )
            for o in options:
                enables = (o.action in lived["enabled_by"]) or (
                    cap.captured_consequence in o.enables_consequences
                )
                destroys = (o.action in lived["destroyed_by"]) or (
                    cap.captured_consequence in o.destroys_consequences
                )
                if cap.desired_presence:
                    if enables:
                        forces[o.action]["APPROACH"].append(f"captured_end:{eid}")
                    if destroys:
                        forces[o.action]["WITHHOLD"].append(f"captured_end_reversal:{eid}")
                else:
                    if enables:
                        forces[o.action]["WITHHOLD"].append(f"captured_threat:{eid}")
                    if destroys:
                        forces[o.action]["APPROACH"].append(f"captured_threat_relief:{eid}")

        admitted: list[dict[str, Any]] = []
        antagonisms: list[dict[str, Any]] = []
        suspended: list[dict[str, Any]] = []

        for o in options:
            act = o.action
            app = sorted(set(forces[act]["APPROACH"]))
            wit = sorted(set(forces[act]["WITHHOLD"]))
            if app and wit:
                ant = {
                    "action": act,
                    "status": "UNRESOLVED_CONTRADICTION",
                    "approach": app,
                    "withhold": wit,
                }
                antagonisms.append(ant)
                admitted.append(ant)
            elif wit:
                suspended.append({
                    "action": act,
                    "status": "SITUATED_ACQUIRED_INHIBITION",
                    "withhold": wit,
                    "still_bodily_possible": True,
                })
            elif app:
                admitted.append({
                    "action": act,
                    "status": "APPROACH_UNOPPOSED",
                    "approach": app,
                })

        unopposed = [x for x in admitted if x["status"] == "APPROACH_UNOPPOSED"]
        if unopposed:
            unopposed.sort(key=lambda x: (-len(x["approach"]), x["action"]))
            selected: str | None = unopposed[0]["action"]
        elif antagonisms:
            antagonisms_sorted = sorted(
                antagonisms,
                key=lambda x: (-(len(x["approach"]) - len(x["withhold"])), x["action"]),
            )
            top = antagonisms_sorted[0]
            selected = top["action"] if len(top["approach"]) > len(top["withhold"]) else None
        else:
            selected = "NO_ACTION"

        return {
            "selected_action": selected,
            "admitted": admitted,
            "antagonisms": antagonisms,
            "suspended": suspended,
            "tracked_discrepancy_count": len(self.tracked_discrepancies),
            "active_practice_goals": sorted(active_practice_goals.keys()),
            "option_contacts_used": sorted(option_by_action.keys()),
            "grade": GRADE,
        }
