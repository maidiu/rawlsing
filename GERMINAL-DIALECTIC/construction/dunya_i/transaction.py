"""Single-authority atomic transaction, IndependentWorldAuthority bridge, and C117-J/C118-J conservation."""
from __future__ import annotations

from dataclasses import asdict
from typing import Any

from .manifest import ENGINE_AUTHORITY, setup_paths, sha256_json
from .situation import SituationAuditor, SituationBuilder, surface_bounds

setup_paths()
from germ import Result, View  # type: ignore
from material import axes  # type: ignore
from nucleus import Participant  # type: ignore
from um_sorok_organism.continuity_clock import next_discontinuity  # type: ignore
from um_sorok_organism.initiative import continue_life  # type: ignore
from um_sorok_organism.organism import apply_body, eligible  # type: ignore
from um_sorok_organism.storage import Conflict, ResearchLedger  # type: ignore
from um_sorok_organism.types import Attempt as NativeAttempt, GRADE, copy, digest, stable_id  # type: ignore
from um_sorok_organism.world import IndependentWorldAuthority, add_cue  # type: ignore


def serialize_participant(participant: Participant) -> dict[str, Any]:
    state = participant.germ.state()
    return {
        "log": copy(participant.log),
        "germ_state_sha256": digest(state),
        "center_exercises": {str(k): list(v["exercise"]) for k, v in sorted(state["centers"].items())},
        "active_places": {str(k): list(v) for k, v in sorted(participant.ruh.active.items())},
        "receipt_count": len(participant.germ.history),
    }


def load_participant(actor_record: dict[str, Any]) -> Participant:
    stored = actor_record.get("dunya_participant")
    if not isinstance(stored, dict) or "log" not in stored:
        raise ValueError(f"MISSING_PARTICIPANT_STATE:{actor_record.get('id')}")
    replayed = Participant.replay(stored["log"])
    actual_sha = digest(replayed.germ.state())
    if actual_sha != stored["germ_state_sha256"]:
        raise ValueError(f"PARTICIPANT_REPLAY_DIGEST_MISMATCH:{actor_record.get('id')}")
    return replayed


def remove_center_exercise(participant: Participant, receipt_ref: int):
    """Reversible C117-J causal surgery on Center.exercise preserving raw history."""
    hits = []
    for cid, center in participant.germ.centers.items():
        for idx, item in enumerate(center.exercise):
            if item == receipt_ref:
                hits.append((cid, idx))
    if len(hits) != 1:
        raise ValueError(f"EXPECTED_SINGLE_EXERCISE_REF:{receipt_ref}:got_{len(hits)}")
    cid, idx = hits[0]
    participant.germ.centers[cid].exercise.pop(idx)

    def restore():
        participant.germ.centers[cid].exercise.insert(idx, receipt_ref)

    return restore


def guard_foreign_runtime_mutation(world: dict[str, Any], caller_authority: str) -> None:
    """Enforce One Continuing Life = One Authoritative Writer."""
    owner = world.get("engine_authority")
    if owner != caller_authority:
        raise Conflict(f"ENGINE_AUTHORITY_CONFLICT:world={owner!r}:caller={caller_authority!r}")


def _somatic_changes_tuple(before_body: dict[str, float], after_body: dict[str, float]) -> tuple[tuple[str, int, int], ...]:
    """Map continuous somatic channels into exact integer per-mille Result.changes."""
    tracked = ("nutrition", "rest", "comfort", "pain")
    rows = []
    for channel in tracked:
        b = int(round(before_body[channel] * 1000))
        a = int(round(after_body[channel] * 1000))
        if a != b:
            rows.append((channel, b, a))
    return tuple(rows)


def _strain_triple(before_body: dict[str, float], after_body: dict[str, float], acute_aversive_load: int = 0) -> tuple[int, int, int]:
    """Reserve Result.strain peak > before for acute aversive/pain load; ordinary fatigue enters Result.changes."""
    s0 = int(round(before_body["pain"] * 100))
    s2 = int(round(after_body["pain"] * 100))
    s1 = max(s0, s2) + max(0, int(acute_aversive_load))
    return (s0, s1, s2)


def _apply_surface_marks(surface: dict[str, Any], words: tuple[str, ...]) -> None:
    seq = tuple(surface.get("marks", ())) + tuple(words)
    bounds = surface_bounds(surface)
    xs = tuple(axes(mark) for mark in seq)
    if not words or xs[0] != bounds[::2]:
        raise ValueError("INVALID_SURFACE_STARTING_POINT")
    for a, b in zip(xs, xs[1:]):
        if surface["medium"] == "graphite":
            if not (
                len(b) == 2
                and b[0] > a[0]
                and b[0] <= 99
                and b[1] >= 0
                and a[1] - b[1] == b[0] - a[0]
            ):
                raise ValueError("COUNTER_CONSERVATION_VIOLATED")
        elif not (len(b) == 1 and a[0] < b[0] <= bounds[1]):
            raise ValueError("PIN_OUTSIDE_CLOTH_BOUNDS")
    surface["marks"] = list(seq)
    surface["moving"] = list(words)


class _NullSemanticAdapter:
    grade = "DUNYA_I_ZERO_LLM_LOCAL_PARTICIPANT"

    def proposal(self, task: str, packet: dict[str, Any]) -> dict[str, Any]:
        return {}


class DunyaRuntime:
    """Authoritative single-transaction runtime hosting graduated Participant in native DUNYĀ."""

    def __init__(self, db_path: str, world_id: str = "w1"):
        self.db_path = str(db_path)
        self.world_id = world_id
        self.ledger = ResearchLedger(self.db_path)
        self.semantic: Any = _NullSemanticAdapter()
        self.world_authority = IndependentWorldAuthority(self._coactor_planner)

    def verify(self) -> dict[str, Any]:
        return self.ledger.verify_chain()

    def close(self) -> None:
        self.ledger.close()

    def _require_authority(self, world: dict[str, Any]) -> None:
        guard_foreign_runtime_mutation(world, ENGINE_AUTHORITY)

    def _coactor_planner(
        self,
        principal_request: NativeAttempt,
        world_copy: dict[str, Any],
        actors_copy: dict[str, Any],
    ) -> NativeAttempt:
        """Constitute coactor response solely through that Other's own Participant."""
        coactor_id = principal_request.target
        if type(coactor_id) is not str or coactor_id not in actors_copy:
            raise ValueError("INVALID_COACTOR_REQUEST")
        coactor = actors_copy[coactor_id]
        participant = load_participant(coactor)
        loc = world_copy["positions"][coactor_id]

        # Build sensory-qualified interpersonal encounter View for the coactor
        milieu = SituationBuilder.accessible_public_cues(
            world_copy,
            coactor,
            extra_physical_signs=(f"coactor_call:{principal_request.action.lower()}",),
        )
        v = View(
            x=(0, 1, 0, 2),
            y=(0, 2, 1, 3),
            milieu=milieu,
            place=f"{loc}:coaction",
            handles=("join", "rest"),
            sample=(),
        )
        p_attempt = participant.prepare(v)
        ok_join, _ = eligible(coactor["body"], "JOIN")
        if p_attempt.words and "join" in p_attempt.words and ok_join:
            return NativeAttempt(
                actor=coactor_id,
                action="JOIN",
                target=principal_request.actor,
                basis=[f"participant_ref:{len(participant.log)}"],
                intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
                practical_selection={"participant_issued": list(p_attempt.words)},
            )
        # Lawful independent nonparticipation (neutral WAIT with target=None)
        return NativeAttempt(
            actor=coactor_id,
            action="WAIT",
            target=None,
            basis=["independent_nonparticipation"],
            intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
        )

    def settle_matured_claims(self, world: dict[str, Any]) -> list[dict[str, Any]]:
        """Settle due piecework receivables atomically according to household terms."""
        hh = world["dunya_household"]
        terms_map = hh["terms"]
        settled = []
        for claim in hh["claims"]:
            if claim["paid"] or claim["due_clock"] > world["clock"]:
                continue
            who = claim["by"]
            gross = int(claim["gross"])
            remainder = gross
            allocations = {}
            for share in terms_map[who.upper()]["shares"]:
                amount = (
                    remainder
                    if share.get("remainder")
                    else (gross * int(share["numerator"])) // int(share["denominator"])
                )
                if share["account"] == "house":
                    hh["house_account_lbp"] += amount
                    allocations["house"] = allocations.get("house", 0) + amount
                else:
                    hh["purses_lbp"][who] += amount
                    allocations[who] = allocations.get(who, 0) + amount
                remainder -= amount
            if remainder != 0:
                raise ValueError("CLAIM_SPLIT_IMBALANCE")
            claim["paid"] = True
            claim["paid_at_clock"] = world["clock"]
            settled.append({"claim_id": claim["id"], "by": who, "gross": gross, "allocations": allocations})
        return settled

    def allocate_window(
        self,
        minutes_by_actor: dict[str, int] | None = None,
        machine_minutes: int | None = None,
        *,
        turn_nonce: str | None = None,
    ) -> dict[str, Any]:
        wv, world = self.ledger.world(self.world_id)
        self._require_authority(world)
        hh = world["dunya_household"]
        if turn_nonce and turn_nonce in world.get("dunya_turn_nonces", {}):
            return copy(world["dunya_turn_nonces"][turn_nonce])

        defaults = hh["default_window_minutes"]
        alloc = {aid: int(defaults[aid]) for aid in sorted(world["positions"])}
        if minutes_by_actor is not None:
            for aid, mins in minutes_by_actor.items():
                if aid not in alloc or int(mins) < 0:
                    raise ValueError(f"INVALID_WINDOW_ALLOCATION:{aid}:{mins}")
                alloc[aid] = int(mins)
        cap = int(hh["machine_max_minutes"])
        mach = cap if machine_minutes is None else min(int(machine_minutes), cap)
        if mach < 0:
            raise ValueError("NEGATIVE_MACHINE_CAPACITY")
        hh["free_minutes"] = alloc
        hh["machine_minutes"] = mach
        world["clock"] += 1
        out_payload = {
            "window_free_minutes": copy(alloc),
            "machine_minutes": mach,
            "world_only_not_actor_experience": True,
            "grade": GRADE,
        }
        if turn_nonce:
            world.setdefault("dunya_turn_nonces", {})[turn_nonce] = {"status": "WINDOW_ALLOCATED", "clock": world["clock"]}
        committed = self.ledger.commit(
            self.world_id, wv, world, {}, {}, "DUNYA_WINDOW_ALLOCATED", None, out_payload
        )
        res = {"receipt": committed["id"], "clock": world["clock"], **out_payload}
        return res

    def lay_surface(
        self,
        surface_id: str,
        medium: str,
        origin: int,
        length: int,
        *,
        site: str = "home",
        step_hint: int = 4,
    ) -> dict[str, Any]:
        wv, world = self.ledger.world(self.world_id)
        self._require_authority(world)
        surfaces = world.setdefault("dunya_surfaces", {})
        if surface_id in surfaces or int(length) < 1:
            raise ValueError(f"INVALID_OR_DUPLICATE_SURFACE:{surface_id}")
        row = {
            "id": surface_id,
            "site": site,
            "medium": medium,
            "origin": int(origin),
            "length": int(length),
            "marks": [],
            "moving": [],
            "moving_actor": None,
            "step_hint": int(step_hint),
            "quality_status": "UNINSPECTED",
        }
        surfaces[surface_id] = row
        world["clock"] += 1
        committed = self.ledger.commit(
            self.world_id,
            wv,
            world,
            {},
            {},
            "DUNYA_SURFACE_LAID",
            None,
            {"surface": copy(row), "world_only_not_actor_experience": True, "grade": GRADE},
        )
        return {"receipt": committed["id"], "surface": row}

    def execute_surface_turn(
        self,
        actor_id: str,
        surface_id: str,
        *,
        company_signs: tuple[str, ...] = (),
        private_initiation: bool = False,
        witness_moving: bool = True,
        cost_minutes: int | None = None,
        requires_machine: bool = False,
        pin_slip: int = 0,
        piece_contract: bool = False,
        proposal: dict[str, Any] | None = None,
        turn_nonce: str | None = None,
    ) -> dict[str, Any]:
        """Execute one atomic 8-determination Participant turn with two-layer settlement & 6-stage C117-J."""
        wv, world = self.ledger.world(self.world_id)
        self._require_authority(world)
        if turn_nonce and turn_nonce in world.get("dunya_turn_nonces", {}):
            cached = copy(world["dunya_turn_nonces"][turn_nonce])
            cached["idempotent_replay"] = True
            return cached

        actor_versions, actors = self.ledger.actors_with_versions()
        if actor_id not in actors:
            raise ValueError(f"UNKNOWN_ACTOR:{actor_id}")
        actor = actors[actor_id]
        participant = load_participant(actor)
        hh = world["dunya_household"]
        surface = world["dunya_surfaces"][surface_id]

        # Pre-settlement Center.exercise snapshot for C117-J stage 5 delta
        before_exercises = {k: list(c.exercise) for k, c in participant.germ.centers.items()}

        # Determinations 1–5: build actor-local View
        view = SituationBuilder.build_surface_view(
            world,
            actor,
            surface_id,
            company_signs=company_signs,
            private_initiation=private_initiation,
            witness_moving=witness_moving,
        )
        wp1 = SituationAuditor.audit_wp1(participant, view)
        available_centers = list(participant.germ.routes(view))

        # Determination 6: frozen Participant solicitation / _orient
        p_attempt = participant.prepare(view, proposal)
        wp2 = SituationAuditor.audit_wp2(participant, view, p_attempt)

        # Map domain movement to native world.Attempt & bodily gate
        native_action = "WORK" if requires_machine else ("PRACTICE" if p_attempt.words else "ORIENT")
        native_attempt = NativeAttempt(
            actor=actor_id,
            action=native_action,
            target=None,
            object_ref=None,
            basis=[f"center:{k}" for k in p_attempt.motion.via],
            intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
            practical_selection={
                "surface_id": surface_id,
                "attempted_words": list(p_attempt.words),
            },
            scene_hash=sha256_json(asdict(view)),
        )

        # Determination 7a: IndependentWorldAuthority resolution (never _resolve_untrusted_core bypass)
        world_trial = copy(world)
        actors_trial = copy(actors)
        resolved, partner, policy_receipt = self.world_authority.resolve(
            world_trial, actors_trial, native_attempt
        )
        # Carry world cues & clock advance (+1) from IndependentWorldAuthority into authoritative world
        world["clock"] = world_trial["clock"]
        world["cues"] = world_trial["cues"]
        world["public_history"] = world_trial["public_history"]

        # Determination 7b: Layer-1 physical/temporal/machine execution vs. Layer-2 commercial acceptance
        if cost_minutes is None:
            if surface["medium"] == "graphite" and p_attempt.words:
                x0, _, y0, _ = surface_bounds(surface)
                unit_mode = len(p_attempt.words) > 1 and axes(p_attempt.words[1])[0] - x0 == 1
                minutes = (8 + (x0 + y0) // 2) if unit_mode else (5 + len(p_attempt.words) - 1)
            else:
                minutes = len(p_attempt.words)
        else:
            minutes = int(cost_minutes)

        bodily_ok, bodily_reason = eligible(actor["body"], native_action)
        time_blocked = minutes > hh["free_minutes"][actor_id]
        machine_blocked = requires_machine and (
            actor_id not in hh["machine_access_actors"]
            or minutes > hh["machine_minutes"]
            or hh.get("cloth_stock_pieces", 1) < (1 if piece_contract else 0)
        )
        blocked = (not bodily_ok) or time_blocked or machine_blocked
        layer1_made = bool(p_attempt.words) and (not blocked) and bool(p_attempt.motion.effort)

        # Clear transient moving trace before new physical inscription
        surface["moving"] = []
        surface["moving_actor"] = None

        before_body = copy(actor["body"])
        if layer1_made:
            _apply_surface_marks(surface, p_attempt.words)
            surface["moving_actor"] = actor_id
            if pin_slip:
                marks = list(surface["marks"])
                if len(marks) >= 2:
                    marks[1] = str(int(marks[1]) + int(pin_slip))
                    surface["marks"] = marks
            hh["free_minutes"][actor_id] -= minutes
            if requires_machine:
                hh["machine_minutes"] -= minutes
            if piece_contract:
                hh["cloth_stock_pieces"] -= 1
            apply_body(actor, native_action, "PERFORMED")
        else:
            apply_body(actor, "WAIT", "BLOCKED")

        after_body = copy(actor["body"])
        strain = _strain_triple(before_body, after_body, acute_aversive_load=0)
        changes = _somatic_changes_tuple(before_body, after_body)

        # Layer 2: Independent commercial/purchaser inspection (never falsifies Layer-1 Result.made!)
        commercial_accepted: bool | None = None
        booked_claim: dict[str, Any] | None = None
        if piece_contract and layer1_made:
            gap = int(hh["piece_pin_gap"])
            expected_marks = tuple(range(0, int(surface["length"]) + 1, gap))
            actual_marks = tuple(int(m) for m in surface["marks"])
            commercial_accepted = actual_marks == expected_marks
            if commercial_accepted:
                surface["quality_status"] = "ACCEPTED_FOR_SALE"
                lag = int(hh["terms"][actor_id.upper()]["lag"])
                fee = int(hh["order_terms"]["fee"])
                booked_claim = {
                    "id": stable_id("claim", {"by": actor_id, "surface": surface_id, "clock": world["clock"]}),
                    "by": actor_id,
                    "surface_id": surface_id,
                    "created_clock": world["clock"],
                    "due_clock": world["clock"] + lag,
                    "gross": fee,
                    "paid": False,
                }
                hh["claims"].append(booked_claim)
                add_cue(
                    world,
                    "piecework_accepted",
                    ["work", "piecework_accepted"],
                    location=world["positions"][actor_id],
                    modality="visual",
                    source_actor=actor_id,
                    description="Finished hem inspected and accepted on receivable terms.",
                )
            else:
                surface["quality_status"] = "REJECTED_DEFECTIVE_HEM_NEEDS_REWORK"
                hh.setdefault("rework_queue", []).append(
                    {"surface_id": surface_id, "by": actor_id, "clock": world["clock"]}
                )
                add_cue(
                    world,
                    "piecework_rejected_rework_required",
                    ["work", "commercial_refusal"],
                    location=world["positions"][actor_id],
                    modality="visual",
                    source_actor=actor_id,
                    description="Slipped hem rejected on inspection; rework required.",
                )

        # Determination 8: Actor-local receipt & Participant historical incorporation
        p_result = Result(layer1_made, strain, (), changes)
        receipt = participant.settle(p_attempt, p_result)
        actor["dunya_participant"] = serialize_participant(participant)

        after_exercises = {k: list(c.exercise) for k, c in participant.germ.centers.items()}
        incorporated_delta = {
            str(k): [r for r in after_exercises[k] if r not in before_exercises.get(k, ())]
            for k in sorted(after_exercises)
            if after_exercises[k] != before_exercises.get(k, [])
        }
        prior_exercised_refs = {ref for refs in before_exercises.values() for ref in refs}
        causal_parent_exercises = sorted(
            ref for ref in p_attempt.motion.parents if ref in prior_exercised_refs
        )

        # Six-stage C117-J record
        c117_record = {
            "1_available_organization": available_centers,
            "2_recruited_in_preparation": {
                "via": list(p_attempt.motion.via),
                "blocked": list(p_attempt.motion.blocked),
                "parents": list(p_attempt.motion.parents),
            },
            "3_attempted_movement": {
                "target": list(p_attempt.motion.target),
                "contenders": [list(x) for x in p_attempt.motion.contenders],
                "rivals": [list(x) for x in p_attempt.motion.rivals],
            },
            "4_issued_activity": {
                "issued": list(receipt.issued),
                "layer1_physical_made": layer1_made,
                "layer2_commercial_accepted": commercial_accepted,
                "minutes_spent": minutes if layer1_made else 0,
            },
            "5_incorporated_exercise_delta": incorporated_delta,
            "6_subsequent_causal_use_of_prior_exercises": causal_parent_exercises,
        }

        # Three-dimension Operation-Level Epistemic Status Ledger
        if len(p_attempt.motion.contenders) > 1 and not proposal:
            psych_state = "unforced_rivalry_or_coexistence"
        elif layer1_made:
            psych_state = "settled_enactment"
        elif p_attempt.words and blocked:
            psych_state = "unfinished_undertaking"
        else:
            psych_state = "lawful_nonformation"

        if commercial_accepted is False:
            world_state = "commercial_or_social_refusal"
        elif layer1_made:
            world_state = "performed"
        elif not bodily_ok:
            world_state = f"bodily_ineligible:{bodily_reason}"
        elif time_blocked or machine_blocked:
            world_state = "materially_obstructed"
        else:
            world_state = "performed"

        epistemic_status = {
            "psychological_reality": psych_state,
            "worldly_status": world_state,
            "computational_status": (
                "semantic_constructed_and_admitted" if proposal is not None else "locally_computed"
            ),
        }

        matured = self.settle_matured_claims(world)

        payload = {
            "engine_authority": ENGINE_AUTHORITY,
            "actor_selection_grade": native_attempt.intention,
            "attempt": native_attempt.document(),
            "actual": {
                "actor": actor_id,
                "action": native_action,
                "target": None,
                "status": "PERFORMED" if layer1_made else ("BLOCKED" if blocked else resolved.status),
                "clock": world["clock"],
                "outcome": (
                    "PIECEWORK_REJECTED_REWORK_REQUIRED"
                    if commercial_accepted is False
                    else ("PIECEWORK_ACCEPTED_ON_CLAIM" if commercial_accepted is True else resolved.objective_description)
                ),
                "surface_id": surface_id,
            },
            "coactor_policy_receipt": policy_receipt,
            "c117_six_stage": c117_record,
            "epistemic_status": epistemic_status,
            "watchpoints": {"wp1": wp1, "wp2": wp2},
            "matured_claims": matured,
            "booked_claim": booked_claim,
            "model_service_grade": getattr(self.semantic, "grade", "DUNYA_I_ZERO_LLM_LOCAL_PARTICIPANT"),
            "sourcefree": True,
        }

        summary_out = {
            "clock": world["clock"],
            "actor": actor_id,
            "attempt": native_action,
            "selection_grade": native_attempt.intention,
            "coactor": partner.action if partner else None,
            "status": payload["actual"]["status"],
            "objective_outcome": payload["actual"]["outcome"],
            "public_tip": None,
            "participant_receipt_ref": receipt.ref,
            "issued": list(receipt.issued),
            "layer1_made": layer1_made,
            "commercial_accepted": commercial_accepted,
            "minutes_spent": minutes if layer1_made else 0,
            "c117_six_stage": c117_record,
            "epistemic_status": epistemic_status,
            "watchpoints": {"wp1": wp1, "wp2": wp2},
            "grade": GRADE,
        }
        if turn_nonce:
            world.setdefault("dunya_turn_nonces", {})[turn_nonce] = copy(summary_out)

        committed = self.ledger.commit(
            self.world_id,
            wv,
            world,
            {actor_id: actor},
            {actor_id: actor_versions[actor_id]},
            "ACTOR_LIFE_TRANSITION",
            actor_id,
            payload,
        )
        summary_out["receipt"] = committed["id"]
        if turn_nonce:
            # Update cached receipt id on next read without mutating committed digest
            summary_out["turn_nonce"] = turn_nonce
        return summary_out

    def step(self, actor_id: str) -> dict[str, Any]:
        """Autonomous NeighborEncounter-compatible actor beat driven strictly by Participant."""
        wv, world = self.ledger.world(self.world_id)
        self._require_authority(world)
        actor_versions, actors = self.ledger.actors_with_versions()
        if actor_id not in actors:
            raise ValueError(f"UNKNOWN_ACTOR:{actor_id}")
        actor = actors[actor_id]
        hh = world["dunya_household"]

        # Enacted recovery law (H196/H197): if fatigued below work threshold, enact REST recovery!
        work_ok, reason = eligible(actor["body"], "WORK")
        if not work_ok and reason == "FATIGUE":
            return self._step_enacted_rest(wv, world, actors, actor_versions, actor_id)

        # Otherwise find canonically ordered reachable active surfaces at actor's site
        loc = world["positions"][actor_id]
        site_surfaces = sorted(
            sid
            for sid, surf in world.get("dunya_surfaces", {}).items()
            if surf.get("site", loc) == loc and surf.get("active_in_room", True)
        )
        # Pick the surface matching the actor's open continuation or active household role without Python order bias
        participant = load_participant(actor)
        chosen_surface = None
        for sid in site_surfaces:
            surf = world["dunya_surfaces"][sid]
            if surf["medium"] == "linen" and actor_id not in hh["machine_access_actors"]:
                continue
            v_try = SituationBuilder.build_surface_view(
                world, actor, sid, private_initiation=not bool(surf.get("marks"))
            )
            att = participant.prepare(v_try)
            if att.words:
                chosen_surface = sid
                break

        if chosen_surface is not None:
            surf = world["dunya_surfaces"][chosen_surface]
            is_cloth = surf["medium"] == "linen"
            return self.execute_surface_turn(
                actor_id,
                chosen_surface,
                private_initiation=not bool(surf.get("marks")),
                cost_minutes=int(hh["order_terms"]["minutes"]) if is_cloth else None,
                requires_machine=is_cloth,
                piece_contract=is_cloth and not bool(surf.get("marks")),
            )

        return self._step_enacted_rest(wv, world, actors, actor_versions, actor_id)

    def _step_enacted_rest(
        self,
        wv: int,
        world: dict[str, Any],
        actors: dict[str, Any],
        actor_versions: dict[str, int],
        actor_id: str,
    ) -> dict[str, Any]:
        """Enacted REST beat restoring bodily rest/comfort and recording positive Result.changes."""
        actor = actors[actor_id]
        participant = load_participant(actor)
        loc = world["positions"][actor_id]
        milieu = SituationBuilder.accessible_public_cues(world, actor, extra_physical_signs=("quiet_mat",))
        v = View(
            x=(0, 1, 0, 2),
            y=(0, 2, 1, 3),
            milieu=milieu,
            place=f"{loc}:rest_mat",
            handles=("rest",),
            sample=(),
        )
        p_attempt = participant.prepare(v)
        native_attempt = NativeAttempt(
            actor=actor_id,
            action="REST",
            basis=["enacted_bodily_recovery"],
            intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
            scene_hash=sha256_json(asdict(v)),
        )
        world_trial = copy(world)
        actors_trial = copy(actors)
        resolved, partner, policy_receipt = self.world_authority.resolve(
            world_trial, actors_trial, native_attempt
        )
        world["clock"] = world_trial["clock"]
        world["cues"] = world_trial["cues"]
        world["public_history"] = world_trial["public_history"]

        before_body = copy(actor["body"])
        apply_body(actor, "REST", "PERFORMED")
        after_body = copy(actor["body"])
        changes = _somatic_changes_tuple(before_body, after_body)
        strain = _strain_triple(before_body, after_body)

        # Positive bodily delta settled into Participant (made=False when no handle word issued, changes conserved!)
        made = bool(p_attempt.words) and bool(p_attempt.motion.effort)
        receipt = participant.settle(p_attempt, Result(made, strain, (), changes))
        actor["dunya_participant"] = serialize_participant(participant)
        matured = self.settle_matured_claims(world)

        payload = {
            "engine_authority": ENGINE_AUTHORITY,
            "actor_selection_grade": native_attempt.intention,
            "attempt": native_attempt.document(),
            "actual": {
                "actor": actor_id,
                "action": "REST",
                "target": None,
                "status": "PERFORMED",
                "clock": world["clock"],
                "outcome": resolved.objective_description,
            },
            "coactor_policy_receipt": policy_receipt,
            "somatic_changes_per_mille": [list(row) for row in changes],
            "epistemic_status": {
                "psychological_reality": "settled_enactment",
                "worldly_status": "performed",
                "computational_status": "locally_computed",
            },
            "matured_claims": matured,
            "model_service_grade": getattr(self.semantic, "grade", "DUNYA_I_ZERO_LLM_LOCAL_PARTICIPANT"),
            "sourcefree": True,
        }
        committed = self.ledger.commit(
            self.world_id,
            wv,
            world,
            {actor_id: actor},
            {actor_id: actor_versions[actor_id]},
            "ACTOR_LIFE_TRANSITION",
            actor_id,
            payload,
        )
        return {
            "receipt": committed["id"],
            "clock": world["clock"],
            "actor": actor_id,
            "attempt": "REST",
            "selection_grade": native_attempt.intention,
            "coactor": partner.action if partner else None,
            "status": "PERFORMED",
            "objective_outcome": resolved.objective_description,
            "public_tip": None,
            "participant_receipt_ref": receipt.ref,
            "somatic_changes_per_mille": [list(row) for row in changes],
            "grade": GRADE,
        }

    def continue_without_user(self, beats: int = 1, *, interval_origin: int | None = None) -> dict[str, Any]:
        counts = None
        if interval_origin is not None:
            clock = self.ledger.world(self.world_id)[1]["clock"]
            if type(interval_origin) is not int or not 0 <= interval_origin <= clock:
                raise ValueError("INITIATIVE_INVALID_CONTINUING_ORIGIN")
            counts = self.ledger.actor_life_counts_after(self.world_id, interval_origin, clock)
        return continue_life(
            lambda: self.ledger.world(self.world_id)[1],
            self.ledger.actors,
            lambda aid: self.step(aid),
            beats,
            initial_counts=counts,
        )

    def advance_to_discontinuity(self, horizon: int = 30, processes: Any = None) -> dict[str, Any]:
        """Mode 2 / Mode 3 honest interval passage: matures claims, never auto-heals fatigue!"""
        if type(horizon) is not int or horizon < 1:
            raise ValueError("INVALID_HORIZON")
        wv, world = self.ledger.world(self.world_id)
        self._require_authority(world)
        actor_versions, actors = self.ledger.actors_with_versions()
        disc = next_discontinuity(world, actors, horizon)
        delta = (disc["at"] - world["clock"]) if disc is not None else horizon
        delta = max(1, min(horizon, int(delta)))

        # Mode 3 / Mode 2 law (H196/H197): elapsed time costs mild metabolic nutrition,
        # NEVER auto-heals fatigue ('rest' does not increase without enacted REST).
        body_boundaries = {}
        for aid, actor in sorted(actors.items()):
            b_before = copy(actor["body"])
            actor["body"]["nutrition"] = round(max(0.0, actor["body"]["nutrition"] - 0.004 * delta), 5)
            body_boundaries[aid] = {"before": b_before, "after": copy(actor["body"])}

        world["clock"] += delta
        matured = self.settle_matured_claims(world)

        period_record = {
            "id": stable_id("dunya_period", {"start": world["clock"] - delta, "end": world["clock"]}),
            "start_clock": world["clock"] - delta,
            "end_clock": world["clock"],
            "elapsed_ticks": delta,
            "matured_claims": matured,
            "body_boundaries": body_boundaries,
            "no_unwritten_microevents": True,
            "fatigue_auto_recovery_prohibited": True,
            "unsedimented_intervening_practice": bool(processes),
            "grade": GRADE,
        }
        world.setdefault("historical_periods", []).append(period_record)
        committed = self.ledger.commit(
            self.world_id,
            wv,
            world,
            actors,
            actor_versions,
            "COMPRESSED_ORDINARY_LIFE",
            None,
            {"period": period_record, "no_unwritten_microevents": True, "grade": GRADE},
        )
        return {
            "receipt": committed["id"],
            "clock": world["clock"],
            "elapsed": delta,
            "matured_claims": matured,
            "period": period_record,
            "grade": GRADE,
        }

    def continue_mixed_history(
        self,
        target_clock: int,
        *,
        cadence_origin: int,
        ordinary_span: int,
        detail_beats: int,
        max_segments: int = 24,
        period_processes: Any = None,
    ) -> dict[str, Any]:
        segments = []
        ind_beats = 0
        ord_intervals = 0
        while len(segments) < max_segments:
            current = self.ledger.world(self.world_id)[1]["clock"]
            if current >= target_clock:
                break
            offset = (current - cadence_origin) % (ordinary_span + detail_beats)
            if offset < ordinary_span:
                step_span = min(ordinary_span - offset, target_clock - current)
                out = self.advance_to_discontinuity(horizon=step_span, processes=period_processes)
                ord_intervals += 1
                segments.append(
                    {
                        "kind": "QUALIFIED_ORDINARY_INTERVAL",
                        "receipt": out["receipt"],
                        "through_clock": out["clock"],
                    }
                )
            else:
                res = self.continue_without_user(beats=1)
                ind_beats += res["beats_committed"]
                evt = self.ledger.latest_event()
                segments.append(
                    {
                        "kind": "INDEPENDENT_DETAIL",
                        "receipt": evt["id"],
                        "through_clock": evt["clock"],
                    }
                )
        final_clock = self.ledger.world(self.world_id)[1]["clock"]
        return {
            "status": "MODELED_HISTORY_CUT_REACHED" if final_clock >= target_clock else "HELD_SEGMENT_BUDGET",
            "actual_modeled_clock": final_clock,
            "segments": segments,
            "independent_actor_beats": ind_beats,
            "ordinary_intervals": ord_intervals,
            "hold_reason": None if final_clock >= target_clock else "MAX_SEGMENTS",
        }
