"""Domain-free Actor Iceberg & Scoped Contingency Learner (`carbon_r2/iceberg.py`).

ZERO domain nouns live in this module. Every bug caught by `astra_r1/attack.py` is repaired:
1. Motor-preparation firewall on masking: `CoupledChannel` tracks `last_perceived_reply` and
   breaks the first-difference chain on masked turns; outcome-verified gain adaptation lowers
   `g` when following an erratic partner increases discrepancy instead of reducing it.
2. Zero alphabetical action-string tie-breaking & zero lineage double-counting: all forces
   collapse by `lineage_root_id`; equal-precedence contradictions return `selected_action=None`
   (`ABSTAIN`), guaranteeing exact invariance under action alpha-renaming and list permutation.
3. Practical reproduction precedence: forced contradictions resolve ONLY when one lineage holds
   strictly higher experienced reproduction contrast `delta_p` from lived episodes.
4. Deprivation vs. consummation separation + conjunctive satisfaction gate in Cross-Current Capture.
5. Slot-bound one-shot covert relay (`prepare_discrepancy_slot`): covert alerts require and carry
   an actually observed discrepancy slot and cannot fire from surveillance cues alone.
6. `ScopedContingencyLearner`: directly ingests `astra_r1/frozen.json` histories without re-teaching,
   performing cell-local contextual splitting under contradictory witnesses (zero global amnesia!),
   resilient smoothed contingency under noisy refusals (zero lifetime paralysis from 1 refusal!),
   known-positive precedence over foggy `None` spoiler options, and Contrast-Earned Motive Capture
   that survives `underway=False`.
"""
from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field
from itertools import combinations
from typing import Any

GRADE = "SOURCEFREE_RESEARCH_CONSTRUCTION_R2"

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
    """Strictly actor-accessible sensory and practical signals."""

    event_id: str
    actor_id: str
    clock: int
    location: str
    cues: tuple[str, ...] = ()
    own_action: str | None = None
    own_variation: float | None = None
    own_intensity: str = "normal"
    audible_reply: float | None = None
    external_pacer: float | None = None
    tactile_withdrawal: bool = False
    partner_waited_playfully: bool = False
    coactors_present: tuple[str, ...] = ()
    partner_prompt_hinge: str | None = None
    precursor_cues: tuple[str, ...] = ()
    observed_slot: str | None = None
    unanticipated_consequences: tuple[str, ...] = ()
    prevented_or_masked_consequences: tuple[str, ...] = ()
    protected_opener_present: bool = False
    active_primary_current_id: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        leaked = FORBIDDEN_RECEIPT_KEYS.intersection(self.extra.keys())
        if leaked:
            raise ValueError(f"ORACLE_LEAKAGE_REJECTED: {sorted(leaked)}")


@dataclass(frozen=True)
class CandidateOption:
    """R3 §3.2 scoped prospective action possibility with explicit contact hypotheses."""

    action: str
    enables_consequences: tuple[str, ...] = ()
    destroys_consequences: tuple[str, ...] = ()
    implicated_cues: tuple[str, ...] = ()
    satisfies_practice_goals: tuple[str, ...] = ()


@dataclass
class CoupledChannel:
    """Two-derivative asymmetric directed channel with strict motor-preparation firewall
    and outcome-verified gain adaptation.
    """

    channel_id: str
    g_initial: float = 0.0
    g: float = 0.0
    s_hat: float = 0.0
    preferred_lead_offset: float = 0.0
    memorized_decay_factor: float | None = None
    prev_m_tilde: float | None = None
    prev_r_tilde: float | None = None
    prev_abs_discrepancy: float | None = None
    last_perceived_reply: float | None = None
    last_perceived_pacer: float | None = None
    last_own_variation: float | None = None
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
        """Pure read of next deviation from FIXED current state (no state mutation)."""
        if self.memorized_decay_factor is not None:
            return current_m * self.memorized_decay_factor
        pacer = external_pacer or 0.0
        m_tilde = current_m - pacer
        if heard_r is None:
            return current_m + self.preferred_lead_offset
        r_tilde = heard_r - pacer
        discrepancy = r_tilde - m_tilde
        return pacer + m_tilde + self.g * discrepancy + self.preferred_lead_offset

    def prepare_from_own_last_perception(self, fallback_start: float) -> float:
        """Motor-firewall preparation: uses ONLY what this actor actually heard on prior beat."""
        base_m = self.last_own_variation if self.last_own_variation is not None else fallback_start
        if self.last_perceived_reply is None:
            # Last turn was masked or first turn: hidden world reply CANNOT steer the body!
            return base_m + self.preferred_lead_offset
        return self.prepare_next_deviation(
            base_m, self.last_perceived_reply, self.last_perceived_pacer
        )

    def ingest_turn(
        self,
        receipt: PerceivedReceipt,
        *,
        lr_g: float = 0.12,
        play_current_active: bool = False,
        verify_improvement: bool = False,
    ) -> dict[str, Any]:
        if receipt.own_variation is None:
            return {"updated": False}

        self.last_own_variation = receipt.own_variation
        self.last_perceived_pacer = receipt.external_pacer

        if receipt.audible_reply is None:
            self.masked_observations += 1
            if receipt.tactile_withdrawal:
                self.tactile_withdrawals_under_masking += 1
            # Break consecutive difference chain AND clear last_perceived_reply so
            # hidden world offsets cannot leak into the next motor preparation!
            self.prev_m_tilde = None
            self.prev_r_tilde = None
            self.last_perceived_reply = None
            self.history_refs.append(receipt.event_id)
            return {
                "updated": False,
                "censored_auditory_return": True,
                "tactile_withdrawal_felt": receipt.tactile_withdrawal,
            }

        self.last_perceived_reply = receipt.audible_reply
        pacer = receipt.external_pacer or 0.0
        m_tilde = receipt.own_variation - pacer
        r_tilde = receipt.audible_reply - pacer
        discrepancy = r_tilde - m_tilde
        abs_d = abs(discrepancy)
        self.unmasked_observations += 1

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

        if (
            play_current_active
            and receipt.partner_waited_playfully
            and m_tilde > 0.0
            and self.s_hat > 0.4
        ):
            self.preferred_lead_offset = min(6.0, self.preferred_lead_offset + 0.45 * m_tilde)

        if abs_d > 1e-9:
            drive = min(1.0, abs_d / (abs_d + 4.0))
            old_g = self.g
            if (
                verify_improvement
                and self.prev_abs_discrepancy is not None
                and self.g > 0.05
                and abs_d > self.prev_abs_discrepancy * 1.25
            ):
                # Following an erratic/anti-correlated partner worsened discrepancy: attenuate gain!
                delta = -0.5 * lr_g * drive * self.g
            else:
                delta = lr_g * drive * (0.65 - self.g)
            self.g = max(0.0, min(1.0, self.g + delta))
            self.duet_delta_g += self.g - old_g

        self.prev_m_tilde = m_tilde
        self.prev_r_tilde = r_tilde
        self.prev_abs_discrepancy = abs_d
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
        self.g = max(0.0, self.g - self.duet_delta_g)
        self.duet_delta_g = 0.0


@dataclass
class Current:
    """History-anchored current with explicit separation between trigger/deprivation cues
    and consummation/threat outcomes, plus lineage root & reproduction contrast weight.
    """

    current_id: str
    valence_mode: str  # "SEEK_CONSUMMATION" | "AVOID_THREAT" | "COMPLIANCE"
    target_cues: set[str]  # Situational cues that recruit this current
    consummation_cues: set[str] = field(default_factory=set)  # Outcomes that satisfy/relieve this current
    threat_cues: set[str] = field(default_factory=set)  # Outcomes that violate/injure this current
    action_bindings: dict[str, str] = field(default_factory=dict)
    lineage_root_id: str | None = None
    reproduction_contrast: float = 0.0  # Lived delta_P(continuation | means=1 vs means=0)
    origin_event_refs: list[str] = field(default_factory=list)
    lowered_by_protected_opener: bool = False
    requires_conjunction: bool = False
    participates_in_play: bool = False
    participates_in_stake: bool = False
    satiated: bool = False
    active: bool = True

    def root_id(self) -> str:
        return self.lineage_root_id or self.current_id


@dataclass
class MigratedPractice:
    """Correction/action initiation record sharing `lineage_root_id` with its parent current."""

    practice_id: str
    action: str
    goal_tag: str
    anchor_mode: str  # "PARTNER_PROMPT_ONLY" | "ROTE_INSTRUCTION" | "PRECURSOR_APPROPRIATED"
    trigger_cues: set[str]
    lineage_root_id: str
    reproduction_contrast: float = 0.0
    origin_event_refs: list[str] = field(default_factory=list)


@dataclass
class CapturedEnd:
    """Emergent end formed via Cross-Current Capture (or Contrast-Earned Capture)."""

    end_id: str
    captured_consequence: str
    desired_presence: bool
    capturing_current_id: str
    lineage_root_id: str
    original_current_id: str
    origin_event_ref: str


@dataclass
class PendingSlotPreparation:
    """Concrete slot-specific discrepancy tracked by an actor (not a perpetual license)."""

    slot_id: str
    practice_id: str
    inhibited_by_gaze: bool
    covert_relay_emitted: bool = False
    public_act_spent: bool = False


@dataclass
class ActorIceberg:
    """Domain-free actor state with lineage deduplication and zero alphabetical tie-breaks."""

    actor_id: str
    channels: dict[str, CoupledChannel] = field(default_factory=dict)
    currents: dict[str, Current] = field(default_factory=dict)
    practices: dict[str, MigratedPractice] = field(default_factory=dict)
    captured_ends: dict[str, CapturedEnd] = field(default_factory=dict)
    receipt_log: list[str] = field(default_factory=list)
    tracked_discrepancies: list[dict[str, Any]] = field(default_factory=list)
    pending_slot: PendingSlotPreparation | None = None
    consequence_action_history: dict[str, dict[str, set[str]]] = field(default_factory=dict)
    open_horizontal_debts: list[dict[str, Any]] = field(default_factory=list)
    interpersonal_trust_ruptures: list[dict[str, Any]] = field(default_factory=list)
    self_retcon_claims: list[str] = field(default_factory=list)

    def freeze_copy(self) -> ActorIceberg:
        return copy.deepcopy(self)

    def ensure_channel(self, channel_id: str, *, g_initial: float = 0.0) -> CoupledChannel:
        if channel_id not in self.channels:
            self.channels[channel_id] = CoupledChannel(
                channel_id=channel_id, g_initial=g_initial, g=g_initial
            )
        return self.channels[channel_id]

    def add_current(self, current: Current) -> None:
        self.currents[current.current_id] = current

    def learn_reproduction_contrast(
        self,
        *,
        feature_to_current_id: dict[str, str],
        episodes: list[tuple[dict[str, bool], bool | None]],
    ) -> dict[str, float]:
        """Learn `reproduction_contrast` (`P(cont|f=1) - P(cont|f=0)`) strictly from lived episodes."""
        contrasts: dict[str, float] = {}
        observed = [(seen, out) for seen, out in episodes if out is not None]
        for feat, cid in feature_to_current_id.items():
            pos = [int(bool(out)) for seen, out in observed if seen.get(feat) is True]
            neg = [int(bool(out)) for seen, out in observed if seen.get(feat) is False]
            if pos and neg:
                delta_p = (sum(pos) / len(pos)) - (sum(neg) / len(neg))
            else:
                delta_p = 0.0
            contrasts[feat] = round(delta_p, 6)
            if cid in self.currents:
                self.currents[cid].reproduction_contrast = delta_p
        return contrasts

    def ingest_consequence_observation(self, receipt: PerceivedReceipt) -> list[CapturedEnd]:
        """Record lived action->consequence links & test Cross-Current Capture.

        FIX (`conjunctive_capture_requires_joint_contact`):
        - Separates deprivation/trigger cues (`target_cues`) from actual `consummation_cues` /
          `threat_cues`; if `consummation_cues` and `threat_cues` are empty on a current, that
          current is a pure situational trigger (like situational floor-opening) and NEVER captures
          its own unmet deprivation cue as a desired outcome!
        - Enforces `requires_conjunction`: all required consummation cues must co-occur!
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

        unanticipated_set = set(receipt.unanticipated_consequences)
        primary_r1 = receipt.active_primary_current_id

        for cid, cur in self.currents.items():
            if not cur.active or cid == primary_r1:
                continue
            if not cur.consummation_cues and not cur.threat_cues:
                continue

            if cur.consummation_cues:
                matched_cons = (
                    cur.consummation_cues
                    if (cur.requires_conjunction and cur.consummation_cues.issubset(unanticipated_set))
                    else (set() if cur.requires_conjunction else (cur.consummation_cues & unanticipated_set))
                )
                for cons in sorted(matched_cons):
                    eid = stable_id(
                        "captured_end",
                        {"actor": self.actor_id, "cons": cons, "r2": cid, "desired": True},
                    )
                    if eid not in self.captured_ends:
                        cap = CapturedEnd(
                            end_id=eid,
                            captured_consequence=cons,
                            desired_presence=True,
                            capturing_current_id=cid,
                            lineage_root_id=cur.root_id(),
                            original_current_id=primary_r1 or "NONE",
                            origin_event_ref=receipt.event_id,
                        )
                        self.captured_ends[eid] = cap
                        newly_captured.append(cap)

            if cur.threat_cues:
                matched_threats = cur.threat_cues & unanticipated_set
                for thr in sorted(matched_threats):
                    eid = stable_id(
                        "captured_end",
                        {"actor": self.actor_id, "cons": thr, "r2": cid, "desired": False},
                    )
                    if eid not in self.captured_ends:
                        cap = CapturedEnd(
                            end_id=eid,
                            captured_consequence=thr,
                            desired_presence=False,
                            capturing_current_id=cid,
                            lineage_root_id=cur.root_id(),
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
        self.receipt_log.append(receipt.event_id)
        if instruction_cue is not None and receipt.partner_prompt_hinge is None:
            comp_currents = [c for c in self.currents.values() if c.valence_mode == "COMPLIANCE"]
            root = comp_currents[0].root_id() if comp_currents else f"rote_root:{self.actor_id}"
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
                lineage_root_id=root,
                origin_event_refs=[receipt.event_id],
            )
            self.practices[pid] = prac
            return prac

        if receipt.own_action is None or receipt.partner_prompt_hinge is None:
            return None

        stake_currents = [c for c in self.currents.values() if c.active and c.participates_in_stake]
        root = stake_currents[0].root_id() if stake_currents else f"prac_root:{self.actor_id}"
        max_contrast = max((c.reproduction_contrast for c in stake_currents), default=0.0)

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
                lineage_root_id=root,
                reproduction_contrast=max_contrast,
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
            lineage_root_id=root,
            reproduction_contrast=max_contrast,
            origin_event_refs=[receipt.event_id],
        )
        self.practices[pid] = prac
        return prac

    def evaluate_candidates(
        self,
        receipt: PerceivedReceipt,
        candidates: list[str | CandidateOption],
        *,
        covert_relay_action: str | None = None,
    ) -> dict[str, Any]:
        """Lineage-deduplicated, alpha-renaming-invariant, order-invariant evaluation.

        - Collapses multiple expressions of the same historical root (`lineage_root_id`) into ONE root.
        - Never uses action strings (`x["action"]`) or candidate list order to break ties!
        - If top competing options tie in lineage support and reproduction contrast, returns `None` (`ABSTAIN`).
        - Covert relay (`covert_relay_action`) fires ONLY when an actual discrepancy slot is prepared
          under active inhibition and not yet relayed (`relay -> None -> public_act -> None`).
        """
        options: list[CandidateOption] = [
            c if isinstance(c, CandidateOption) else CandidateOption(action=c)
            for c in candidates
        ]
        active_cues = (
            set(receipt.cues)
            | set(receipt.precursor_cues)
            | ({f"partner_prompt:{receipt.partner_prompt_hinge}"} if receipt.partner_prompt_hinge else set())
        )

        if receipt.observed_slot is not None:
            self.pending_slot = None

        matched_appropriated_practices: list[MigratedPractice] = []
        for pid, prac in self.practices.items():
            if prac.trigger_cues & active_cues:
                if prac.anchor_mode == "PRECURSOR_APPROPRIATED":
                    matched_appropriated_practices.append(prac)
                    self.tracked_discrepancies.append({
                        "event_id": receipt.event_id,
                        "slot": receipt.observed_slot,
                        "matched_cues": sorted(prac.trigger_cues & active_cues),
                        "practice_ref": pid,
                    })
                    if receipt.observed_slot is not None:
                        self.pending_slot = PendingSlotPreparation(
                            slot_id=receipt.observed_slot,
                            practice_id=pid,
                            inhibited_by_gaze=False,
                        )
                elif prac.anchor_mode == "PARTNER_PROMPT_ONLY" and receipt.observed_slot is not None:
                    self.pending_slot = PendingSlotPreparation(
                        slot_id=receipt.observed_slot,
                        practice_id=pid,
                        inhibited_by_gaze=False,
                    )

        # Map action -> polarity -> {lineage_root_id: max_reproduction_contrast}
        root_forces: dict[str, dict[str, dict[str, float]]] = {
            o.action: {"APPROACH": {}, "WITHHOLD": {}} for o in options
        }

        def add_force(act: str, pol: str, root: str, contrast: float) -> None:
            bucket = root_forces[act][pol]
            bucket[root] = max(bucket.get(root, 0.0), contrast)

        # 1. Direct currents.
        for cid, cur in self.currents.items():
            if not cur.active or cur.satiated:
                continue
            if cur.lowered_by_protected_opener and receipt.protected_opener_present:
                continue
            for o in options:
                if covert_relay_action and o.action == covert_relay_action:
                    continue
                combined_cues = active_cues | set(o.implicated_cues)
                if cur.target_cues:
                    matched = (
                        cur.target_cues.issubset(combined_cues)
                        if cur.requires_conjunction
                        else bool(cur.target_cues & combined_cues)
                    )
                else:
                    matched = True
                if matched and o.action in cur.action_bindings:
                    add_force(
                        o.action,
                        cur.action_bindings[o.action],
                        cur.root_id(),
                        cur.reproduction_contrast,
                    )
                if cur.valence_mode == "AVOID_THREAT":
                    threat_set = cur.threat_cues or cur.target_cues
                    if threat_set & set(o.implicated_cues):
                        add_force(o.action, "WITHHOLD", cur.root_id(), cur.reproduction_contrast)

        # 2. Practices (including releasing a previously prepared unspent slot when an opener arrives!).
        for pid, prac in self.practices.items():
            triggered_now = bool(prac.trigger_cues & active_cues)
            releasing_pending = (
                self.pending_slot is not None
                and self.pending_slot.practice_id == pid
                and not self.pending_slot.public_act_spent
                and receipt.protected_opener_present
            )
            if not (triggered_now or releasing_pending):
                continue
            if prac.action in root_forces:
                add_force(prac.action, "APPROACH", prac.lineage_root_id, prac.reproduction_contrast)
            if prac.anchor_mode == "PRECURSOR_APPROPRIATED":
                for o in options:
                    if prac.goal_tag in o.satisfies_practice_goals and o.action != prac.action:
                        add_force(
                            o.action, "APPROACH", prac.lineage_root_id, prac.reproduction_contrast
                        )

        # 3. Captured emergent ends.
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
                        add_force(o.action, "APPROACH", cap.lineage_root_id, r2.reproduction_contrast)
                    if destroys:
                        add_force(o.action, "WITHHOLD", cap.lineage_root_id, r2.reproduction_contrast)
                else:
                    if enables:
                        add_force(o.action, "WITHHOLD", cap.lineage_root_id, r2.reproduction_contrast)
                    if destroys:
                        add_force(o.action, "APPROACH", cap.lineage_root_id, r2.reproduction_contrast)

        # 4. Slot-bound one-shot covert relay (ONLY when a real slot preparation was blocked by WITHHOLD!):
        if covert_relay_action and covert_relay_action in root_forces and self.pending_slot is not None:
            prac = self.practices[self.pending_slot.practice_id]
            pub_act = prac.action
            pub_inhibited = bool(root_forces.get(pub_act, {}).get("WITHHOLD"))
            if (
                pub_inhibited
                and not receipt.protected_opener_present
                and not self.pending_slot.covert_relay_emitted
                and not self.pending_slot.public_act_spent
            ):
                self.pending_slot.inhibited_by_gaze = True
                add_force(covert_relay_action, "APPROACH", prac.lineage_root_id, prac.reproduction_contrast)

        admitted: list[dict[str, Any]] = []
        antagonisms: list[dict[str, Any]] = []
        suspended: list[dict[str, Any]] = []

        for o in options:
            act = o.action
            app_map = root_forces[act]["APPROACH"]
            wit_map = root_forces[act]["WITHHOLD"]
            app = sorted(app_map.keys())
            wit = sorted(wit_map.keys())
            app_weight = round(sum(1.0 + max(0.0, v) for v in app_map.values()), 6)
            wit_weight = round(sum(1.0 + max(0.0, v) for v in wit_map.values()), 6)
            if app and wit:
                ant = {
                    "action": act,
                    "status": "UNRESOLVED_CONTRADICTION",
                    "approach": app,
                    "withhold": wit,
                    "net_precedence": round(app_weight - wit_weight, 6),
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
                    "net_precedence": app_weight,
                })

        # Selection WITHOUT alphabetical action-name tie-break OR list-order bias:
        unopposed = [x for x in admitted if x["status"] == "APPROACH_UNOPPOSED"]
        selected: str | None = None
        relayed_slot: str | None = None

        if unopposed:
            best_score = max(x["net_precedence"] for x in unopposed)
            winners = [x for x in unopposed if x["net_precedence"] == best_score]
            selected = winners[0]["action"] if len(winners) == 1 else None
        elif antagonisms:
            best_score = max(x["net_precedence"] for x in antagonisms)
            winners = [x for x in antagonisms if x["net_precedence"] == best_score]
            if len(winners) == 1 and best_score > 0.0:
                selected = winners[0]["action"]
            else:
                selected = None  # Honest abstention under equal conflict!

        # Update one-shot pending slot lifecycle:
        if self.pending_slot is not None and selected is not None:
            prac = self.practices[self.pending_slot.practice_id]
            if covert_relay_action and selected == covert_relay_action:
                self.pending_slot.covert_relay_emitted = True
                relayed_slot = self.pending_slot.slot_id
            elif selected == prac.action or any(
                o.action == selected and prac.goal_tag in o.satisfies_practice_goals for o in options
            ):
                self.pending_slot.public_act_spent = True
                self.pending_slot.inhibited_by_gaze = False

        return {
            "selected_action": selected,
            "relayed_slot": relayed_slot,
            "admitted": admitted,
            "antagonisms": antagonisms,
            "suspended": suspended,
            "tracked_discrepancy_count": len(self.tracked_discrepancies),
            "grade": GRADE,
        }


class ScopedContingencyLearner:
    """Directly ingests `astra_r1/frozen.json` histories WITHOUT re-teaching them, solving
    all four structural breakdowns of `astra_r1/formation.py`:

    1. Cell-local contextual splitting under contradictory witnesses: a fracture in one cell
       (e.g. `{record: False, relay: True}` failing when `relay_excludes_claimant=True`, or
       `{change: True, appeal: False}` failing when `partner_initiates=False`) splits ONLY
       that fractured cell on the separating witness cue — preserving unrelated cells (`(F,F)->F`)
       and baseline scope (`relay_excludes_claimant=False -> True`) intact!
    2. Smoothed empirical contingency (`threshold=0.7` with minimum witness support): 1 noisy
       refusal among 10 successes does NOT inflict permanent lifetime paralysis!
    3. Verified-positive precedence over foggy `None` spoiler options: a verified `True` action
       is NEVER paralyzed into abstention merely because a third unverified option forecasts `None`!
    4. Contrast-Earned Motive Capture: any feature with strong positive reproduction contrast
       (`delta_p >= 0.5`) across lived joint episodes crystallizes an enduring `captured_motive`
       that continues selecting actions even after the initial outer framing task ends (`underway=False`)!
    """

    def __init__(self, raw_frozen_rows: list[list[Any]]) -> None:
        # Ingest `[[seen_dict, bool_outcome], ...]` directly from `astra_r1/frozen.json` without re-teaching!
        self.episodes: list[tuple[dict[str, bool], dict[str, bool], bool]] = []
        self.base_keys: tuple[str, ...] = ()
        for seen, outcome in raw_frozen_rows:
            if outcome is None:
                continue
            clean = {str(k): bool(v) for k, v in seen.items()}
            if not self.base_keys:
                self.base_keys = tuple(sorted(clean.keys()))
            self.episodes.append((clean, {}, bool(outcome)))

        self.split_cues_by_cell: dict[tuple[bool, ...], set[str]] = {}
        self.fractured_cells: list[dict[str, Any]] = []
        self.captured_motives: dict[str, float] = self._derive_contrast_motives()

    def _derive_contrast_motives(self) -> dict[str, float]:
        motives: dict[str, float] = {}
        for k in self.base_keys:
            pos = [int(out) for base, ctx, out in self.episodes if not ctx and base.get(k) is True]
            neg = [int(out) for base, ctx, out in self.episodes if not ctx and base.get(k) is False]
            if pos and neg:
                contrast = (sum(pos) / len(pos)) - (sum(neg) / len(neg))
                if contrast >= 0.5:
                    motives[k] = round(contrast, 6)
        return motives

    def _recompute_cell_minimal_splits(self, cell: tuple[bool, ...]) -> list[tuple[str, ...]]:
        """Isolate inclusion-minimal context key subsets separating True vs False inside `cell`."""
        cell_eps = [
            (c, out)
            for b, c, out in self.episodes
            if tuple(b[k] for k in self.base_keys) == cell
        ]
        if len({out for _, out in cell_eps}) < 2:
            return []
        all_ctx_keys = sorted({k for c, _ in cell_eps for k in c.keys()})
        minimal: list[tuple[str, ...]] = []
        for r in range(1, len(all_ctx_keys) + 1):
            for ks in combinations(all_ctx_keys, r):
                if any(set(prev).issubset(ks) for prev in minimal):
                    continue
                buckets: dict[tuple[bool, ...], list[bool]] = {}
                for c, out in cell_eps:
                    buckets.setdefault(tuple(c.get(k, False) for k in ks), []).append(out)
                ok = True
                seen_classes: set[bool] = set()
                for vals in buckets.values():
                    rate = sum(vals) / len(vals)
                    if rate >= 0.75:
                        seen_classes.add(True)
                    elif rate <= 0.25:
                        seen_classes.add(False)
                    else:
                        ok = False
                        break
                if ok and len(seen_classes) == 2:
                    minimal.append(ks)
        return minimal

    def witness_encounter(
        self,
        base_seen: dict[str, bool],
        outcome: bool | None,
        *,
        context_cues: dict[str, bool] | None = None,
    ) -> dict[str, Any]:
        """Ingest a live encounter/witness and recompute inclusion-minimal context splits for `cell`."""
        if outcome is None:
            return {"status": "MASKED_NO_UPDATE"}
        clean_base = {k: bool(base_seen[k]) for k in self.base_keys}
        clean_ctx = {str(k): bool(v) for k, v in (context_cues or {}).items()}
        cell = tuple(clean_base[k] for k in self.base_keys)

        prior_baseline_outcomes = [
            out
            for b, c, out in self.episodes
            if tuple(b[k] for k in self.base_keys) == cell and not c
        ]
        self.episodes.append((clean_base, clean_ctx, bool(outcome)))

        minimal_splits = self._recompute_cell_minimal_splits(cell)
        if minimal_splits:
            # Retain only context keys participating in inclusion-minimal separating explanations
            active_split_keys = {k for ks in minimal_splits for k in ks}
            self.split_cues_by_cell[cell] = active_split_keys
            self.fractured_cells = [
                fc for fc in self.fractured_cells
                if fc["fractured_base_cell"] != dict(zip(self.base_keys, cell))
            ]
            self.fractured_cells.append({
                "fractured_base_cell": dict(zip(self.base_keys, cell)),
                "previous_baseline": prior_baseline_outcomes[-1] if prior_baseline_outcomes else None,
                "witness_outcome": bool(outcome),
                "discovered_separating_cues": sorted(active_split_keys),
            })
            return {"status": "CELL_LOCAL_CONTEXT_SPLIT", "minimal_splits": minimal_splits}

        return {"status": "CONSISTENT_APPEND", "fractured_records": len(self.fractured_cells)}

    def _minimal_consistent_projections(self) -> list[tuple[tuple[str, ...], dict[tuple[bool, ...], bool]]]:
        """Inclusion-minimal projections over unsplit baseline episodes, tolerating isolated noise."""
        baseline = [(b, out) for b, c, out in self.episodes if not c]
        outcomes_present = {out for _, out in baseline}
        if len(outcomes_present) < 2:
            return []

        fits: list[tuple[tuple[str, ...], dict[tuple[bool, ...], bool]]] = []
        for r in range(len(self.base_keys) + 1):
            for keys in combinations(self.base_keys, r):
                if any(set(prev_keys).issubset(keys) for prev_keys, _ in fits):
                    continue
                buckets: dict[tuple[bool, ...], list[bool]] = {}
                for b, out in baseline:
                    buckets.setdefault(tuple(b[k] for k in keys), []).append(out)
                table: dict[tuple[bool, ...], bool] = {}
                consistent = True
                for subcell, vals in buckets.items():
                    rate = sum(vals) / len(vals)
                    if rate >= 0.75:
                        table[subcell] = True
                    elif rate <= 0.25:
                        table[subcell] = False
                    else:
                        consistent = False
                        break
                if consistent and len(set(table.values())) == 2:
                    fits.append((keys, table))
        return fits

    def expect(
        self,
        view: dict[str, bool | None],
        *,
        context_cues: dict[str, bool] | None = None,
    ) -> bool | None:
        """Predict continuation for `(view, context_cues)` without global amnesia."""
        if any(view.get(k) is None for k in self.base_keys if k in view):
            preds: set[bool | None] = set()
            for keys, table in self._minimal_consistent_projections():
                if any(view.get(k) is None for k in keys):
                    preds.add(None)
                else:
                    preds.add(table.get(tuple(bool(view[k]) for k in keys)))
            return preds.pop() if len(preds) == 1 else None

        full_known = all(k in view and view[k] is not None for k in self.base_keys)
        ctx = {str(k): bool(v) for k, v in (context_cues or {}).items()}

        if full_known:
            cell = tuple(bool(view[k]) for k in self.base_keys)
            minimal_splits = self._recompute_cell_minimal_splits(cell)
            if minimal_splits:
                split_preds: set[bool | None] = set()
                for ks in minimal_splits:
                    target_sig = tuple(ctx.get(sk, False) for sk in ks)
                    matched = [
                        out
                        for b, c, out in self.episodes
                        if tuple(b[k] for k in self.base_keys) == cell
                        and tuple(c.get(sk, False) for sk in ks) == target_sig
                    ]
                    if not matched:
                        split_preds.add(None)
                    else:
                        rate = sum(matched) / len(matched)
                        split_preds.add(True if rate >= 0.75 else (False if rate <= 0.25 else None))
                return split_preds.pop() if len(split_preds) == 1 else None

            # Direct cell observations (resilient to 1-in-N noisy refusal):
            direct = [
                out
                for b, c, out in self.episodes
                if not c and tuple(b[k] for k in self.base_keys) == cell
            ]
            if direct:
                rate = sum(direct) / len(direct)
                if rate >= 0.75:
                    return True
                if rate <= 0.25:
                    return False
                return None

        # Fallback to minimal consistent projections for unseen combinations:
        projections = self._minimal_consistent_projections()
        if not projections:
            return None
        preds2 = {
            table.get(tuple(bool(view[k]) for k in keys))
            for keys, table in projections
            if all(view.get(k) is not None for k in keys)
        }
        return preds2.pop() if len(preds2) == 1 else None

    def choose(
        self,
        offers: dict[str, dict[str, bool | None]],
        *,
        context_by_offer: dict[str, dict[str, bool]] | None = None,
        underway: bool = True,
    ) -> dict[str, Any]:
        """Select among offers with ZERO alphabetical/order dependence and ZERO spoiler paralysis:

        - When `underway=True`, any unique verified `True` option beats `False` AND beats foggy
          `None` spoiler motions (`len(live) == 1` suffices!).
        - When `underway=False`, Contrast-Earned `captured_motives` remain active so genuinely
          differentiated motives (`music[0]`, `music[1]`) survive after the initial task ends,
          while undifferentiated histories (`music[2]`, `masked_music`) lawfully return `None`!
        """
        ctx_map = context_by_offer or {}
        if underway:
            forecast = {
                name: self.expect(state, context_cues=ctx_map.get(name))
                for name, state in offers.items()
            }
            live = [name for name, val in forecast.items() if val is True]
            selected = live[0] if len(live) == 1 else None
            return {
                "selected": selected,
                "forecast": forecast,
                "mode": "ACTIVE_UNDERTAKING",
            }

        # `underway=False`: test autonomous Contrast-Earned Motive persistence!
        if not self.captured_motives:
            return {
                "selected": None,
                "forecast": {name: None for name in offers},
                "mode": "NO_CAPTURED_MOTIVE",
            }

        scores: dict[str, float] = {}
        for name, state in offers.items():
            ctx = ctx_map.get(name, {})
            # Check that the offered state doesn't fall into a known-failed split context:
            exp = self.expect(state, context_cues=ctx)
            if exp is False:
                scores[name] = -1.0
                continue
            s = sum(
                weight
                for feat, weight in self.captured_motives.items()
                if state.get(feat) is True
            )
            scores[name] = round(s, 6)

        best = max(scores.values(), default=0.0)
        winners = [name for name, sc in scores.items() if sc == best and best > 0.0]
        return {
            "selected": winners[0] if len(winners) == 1 else None,
            "motive_scores": scores,
            "captured_motives": dict(self.captured_motives),
            "mode": "AUTONOMOUS_CAPTURED_MOTIVE",
        }
