"""PYAT C6: real C5->PRE-V3/SEAM first-input bridge (SOURCEFREE ONLY).

The existing physical/I03/S04/DHIKR/FF01/C4/C5 pipeline owns all empirical
facts and sampling. C6 never recomputes a distribution, creates a respondent,
or manufactures the independent authority to admit a person, partner, world,
or psychological cause. It prepares bounded, replayable, source-coherent
entrance packets for the two actual Sorok historical entrances:
compressed adult backfill and a developing child's future contexts.

It *also* exercises the existing world-conditioned consumer's typed negative
path. This is a positive sourcefree interface and a negative actor/world
authority test, NOT a finished Sorok human.
"""
from __future__ import annotations

from dataclasses import dataclass
from json import loads
from typing import Any, Mapping

from rawlsing_next.pre553_empirical_objects import (
    ExactRef, canonical_json, canonicalize, semantic_hash,
)
from rawlsing_next.pre553_s04_field_forge_v3_bridge import (
    V3SeamEnvelope, V3SeamExternalPin,
)
from rawlsing_next.pre553_ff_prev3_possibility_navigation import (
    V3ContextPath, V3ContextNavigationError,
    plan_v3_sourcefree_context_branches,
    replay_v3_sourcefree_context_path,
)
from rawlsing_next.pre553_world_conditioned_progressive_service import (
    WorldConditionedPrefix,
)

CONTRACT = "PYAT_C6_SOURCEFREE_CONTEXTUAL_SEAM_ENTRANCE@1"
PAIR_CONTRACT = "PYAT_C6_TWO_INDEPENDENT_PARENT_ENTRANCES@1"
GRADE = "EXACT_SOURCEFREE_EMPIRICAL_POSSIBILITY__NOT_AN_ACTOR_OR_RELATIONSHIP"
ENTRY_PARENT = "PARENT_COMPRESSED_BACKFILL_INPUT"
ENTRY_NADIA = "NADIA_CONTINUING_DEVELOPMENTAL_CONTEXT_INPUT"
HELD_WORLD_STATE = "PYAT_SOURCEFREE_CANDIDATE_NOT_N10E_N10W_ISSUED"
UNISSUED = (
    "SOURCE_ORIGINAL_ANALYSIS_AND_DISCLOSURE",
    "PARTNER_SELECTION_OR_CO_RESIDENCE",
    "PERSON_OR_PSYCHOLOGICAL_STRUCTURE",
    "V3_SEAM_ACTOR_STATE_TRANSITION",
    "WORLD_CAUSAL_RELATION_OR_N10W",
    "POPULATION_INFERENCE_OR_SCIENTIFIC_DETERMINICITY",
    "SEAM_PARENTAL_OR_DEVELOPMENTAL_AUTHORITY",
)


class C6SeamError(ValueError):
    """Reject false source, historical-person, or world authority."""


def _seal(payload: dict[str, Any], cls):
    return cls(canonical_json(payload), semantic_hash(payload))


@dataclass(frozen=True)
class C6ContextualEntrance:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        try:
            material = loads(self.payload_json)
            if (type(material) is not dict
                    or material.get("contract") != CONTRACT
                    or canonical_json(material) != self.payload_json
                    or semantic_hash(material) != self.content_hash
                    or material.get("grade") != GRADE
                    or material.get("not_issued") != list(UNISSUED)
                    or material.get("actor_state_transition") is not None):
                raise C6SeamError("C6 entrance must be exact and nonissuing")
        except (TypeError, ValueError) as exc:
            raise C6SeamError("invalid C6 entrance") from exc

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            CONTRACT,
            "urn:rawlsing:pyat:c6-entrance:sha256:" + self.content_hash,
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return loads(self.payload_json)


@dataclass(frozen=True)
class C6IndependentParents:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        try:
            m = loads(self.payload_json)
            if (type(m) is not dict or m.get("contract") != PAIR_CONTRACT
                    or canonical_json(m) != self.payload_json
                    or semantic_hash(m) != self.content_hash
                    or m.get("partner_selection_evidence") is not None
                    or m.get("inferred_parental_relationship") is not None
                    or m.get("actor_state_transition") is not None
                    or m.get("not_issued") != list(UNISSUED)):
                raise C6SeamError("pair cannot create partner-selection evidence")
        except (TypeError, ValueError) as exc:
            raise C6SeamError("invalid C6 independent parent packet") from exc

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            PAIR_CONTRACT,
            "urn:rawlsing:pyat:c6-two-parents:sha256:" + self.content_hash,
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return loads(self.payload_json)


def assemble_c6_contextual_entrance(
    *,
    envelope: V3SeamEnvelope,
    external_pin: V3SeamExternalPin,
    path: V3ContextPath,
    entrance: str,
    slot: str,
    min_disclosure_cell_n: int = 2,
) -> C6ContextualEntrance:
    """Actual C5 replay -> conditioned C6 research packet, one source only.

    The minimum applies to disclosure of a *whole* joint cell, not merely
    the condition denominator. An XOR fixture has four respondents but
    singleton complete cells; it yields a real contextual research packet
    with its sampled configuration withheld.
    """
    if entrance not in (ENTRY_PARENT, ENTRY_NADIA):
        raise C6SeamError("unissued historical entrance kind")
    if type(slot) is not str or not slot.strip() or len(slot) > 96:
        raise C6SeamError("bounded scenario slot required, not actor identity")
    if (type(min_disclosure_cell_n) is not int
            or not 2 <= min_disclosure_cell_n <= 1000):
        raise C6SeamError("private cell support minimum must be integer >=2")
    if type(envelope) is not V3SeamEnvelope or type(external_pin) is not V3SeamExternalPin:
        raise C6SeamError("independently pinned C4 source required")
    if type(path) is not V3ContextPath:
        raise C6SeamError("actual C5 path required")
    # A valid content hash is insufficient: an attacker could self-rehash
    # a fabricated path. Recompute using separately held upstream roots.
    replay_v3_sourcefree_context_path(
        path=path, envelope=envelope, external_pin=external_pin,
    )
    p = path.material()
    context = {item["axis"]: item["exact_state"] for item in p["final_context"]}
    current = plan_v3_sourcefree_context_branches(
        envelope=envelope, external_pin=external_pin,
        conditions=context,
        min_context_n=p["min_context_n"],
    )
    c = current.material()
    if (c["source_handoff_ref"] != envelope.ref.as_dict()
            or c["state"] != p["status"].replace(
                "SOURCE_COHERENT_EXPLORATORY_CASE_OFFER",
                "CONTEXT_ELIGIBLE_FOR_SOURCEFREE_CASE_OFFER"
            ).replace(
                "LOW_CONTEXT_SUPPORT__ABSTAIN",
                "LOW_COMPLETE_CASE_N__NO_CANDIDATE_OFFER"
            ).replace(
                "ZERO_OBSERVED_CONTEXT__NOT_IMPOSSIBILITY",
                "OBSERVED_ZERO_IN_COMPLETE_CASE__NOT_IMPOSSIBLE"
            ).replace(
                "PRODUCER_TYPED_HELD__NO_CASE_OFFER",
                "UPSTREAM_TYPED_HELD__NO_INFERRED_ZERO"
            )):
        raise C6SeamError("C5/C6 conditioned source grade changed")
    o = p["final_case_offer_payload"]
    if o["source_handoff_ref"] != envelope.ref.as_dict():
        raise C6SeamError("C5 selected case source changed")
    cell_n = o["selected_cell_support_raw"]
    admit_cell = (
        p["status"] == "SOURCE_COHERENT_EXPLORATORY_CASE_OFFER"
        and type(cell_n) is int and cell_n >= min_disclosure_cell_n
    )
    if p["status"] != "SOURCE_COHERENT_EXPLORATORY_CASE_OFFER" and o["selected_complete_joint_cell"]:
        raise C6SeamError("held context contains disclosed whole case")
    if admit_cell and not o["selected_complete_joint_cell"]:
        raise C6SeamError("admissible source cell missing source dimensions")

    # This is a guarded scenario feature packet; no personal state, hidden
    # respondent identity, raw low-N cells, or relationship probabilities.
    # C4/C5 remain in independent restricted sourcefree custody for audit.
    branches = []
    for axis in c["source_observed_axes"]:
        options = []
        for b in axis["branches"]:
            n = b["raw_complete_case_n"]
            options.append({
                "source_state": b["exact_state"],
                "source_status": b["status"],
                "qualified_raw_n": n if type(n) is int and n >= min_disclosure_cell_n else None,
                "below_disclosure_threshold": type(n) is int and n < min_disclosure_cell_n,
                "population_probability": None,
                "person_trait_or_motive": None,
            })
        branches.append({
            "source_axis": axis["axis"],
            "source_target_ref": axis["target_ref"],
            "options": options,
        })
    payload = {
        "contract": CONTRACT,
        "grade": GRADE,
        "entrance": entrance,
        "scenario_slot_not_actor_id": slot.strip(),
        "source_c4_handoff_ref": envelope.ref.as_dict(),
        "source_c5_path_ref": path.ref.as_dict(),
        "source_case_offer_ref": p["final_case_offer_ref"],
        "source_context_plan_ref": current.ref.as_dict(),
        "source_ff01_ref": p["source_ff01_ref"],
        "source_dhikr_ref": p["source_dhikr_ref"],
        "source_states_conditioning": p["final_context"],
        "conditioned_sample_status": p["status"],
        "conditioned_raw_n_if_disclosable": (
            p["final_raw_complete_case_n"]
            if type(p["final_raw_complete_case_n"]) is int
            and p["final_raw_complete_case_n"] >= min_disclosure_cell_n
            else None
        ),
        "whole_case_state": (
            "SOURCEFREE_CELL_PROPOSAL_ONLY__NO_PERSON"
            if admit_cell else
            "WHOLE_CELL_WITHHELD_OR_NO_SUPPORTED_CONTEXT"
        ),
        "hypothetical_joint_configuration": (
            o["selected_complete_joint_cell"] if admit_cell else []
        ),
        "original_selected_cell_n_if_disclosable": cell_n if admit_cell else None,
        "source_observed_future_branches": branches,
        "min_disclosure_cell_n": min_disclosure_cell_n,
        "no_additional_i03_queries": True,
        "no_independent_marginal_sampling": True,
        "no_partner_coupling_inference": True,
        "original_data_usable": False,
        "world_or_actor_issuer": None,
        "actor_state_transition": None,
        "not_issued": list(UNISSUED),
    }
    return _seal(payload, C6ContextualEntrance)


def replay_c6_contextual_entrance(
    *,
    receipt: C6ContextualEntrance,
    envelope: V3SeamEnvelope,
    external_pin: V3SeamExternalPin,
    path: V3ContextPath,
    expected_receipt_ref: ExactRef | None = None,
) -> C6ContextualEntrance:
    """Cold replay requires BOTH upstream roots AND an independent C6 ref.

    Upstream C4/C5 roots cannot authenticate caller-chosen scenario_slot,
    entrance kind, or disclosure minimum. Never take that authority from
    the candidate receipt: a self-rehashed field would replay as itself.
    The expected ref must have been retained separately at C6 issuance.
    """
    if type(receipt) is not C6ContextualEntrance:
        raise C6SeamError("exact typed C6 receipt required")
    if type(expected_receipt_ref) is not ExactRef:
        raise C6SeamError("independently held C6 receipt ref required for cold replay")
    if expected_receipt_ref != receipt.ref:
        raise C6SeamError("C6 cold source replay failed: independent receipt ref mismatch")
    m = receipt.material()
    rebuilt = assemble_c6_contextual_entrance(
        envelope=envelope, external_pin=external_pin, path=path,
        entrance=m["entrance"], slot=m["scenario_slot_not_actor_id"],
        min_disclosure_cell_n=m["min_disclosure_cell_n"],
    )
    if rebuilt.ref != receipt.ref:
        raise C6SeamError("C6 cold source replay failed")
    return rebuilt


def assemble_two_sourcefree_parent_entrances(
    *,
    first: C6ContextualEntrance,
    second: C6ContextualEntrance,
    first_source: tuple[V3SeamEnvelope, V3SeamExternalPin, V3ContextPath],
    second_source: tuple[V3SeamEnvelope, V3SeamExternalPin, V3ContextPath],
    partner_selection_claim: Any = None,
    first_expected_receipt_ref: ExactRef | None = None,
    second_expected_receipt_ref: ExactRef | None = None,
) -> C6IndependentParents:
    """Two on-demand hypotheses, NEVER a simulated survey partner relation.

    Respondent-level within-person co-travel does not measure pair selection.
    Independently supplied partner-selection evidence must be separately
    owned and integrated by SEAM; this interface cannot admit it.
    """
    if partner_selection_claim is not None:
        raise C6SeamError("PARTNER_SELECTION_NOT_ESTABLISHED_BY_WITHIN_PERSON_SURVEY")
    if type(first) is not C6ContextualEntrance or type(second) is not C6ContextualEntrance:
        raise C6SeamError("two independently issued C6 proposal packets required")
    a = first.material()
    b = second.material()
    if a["entrance"] != ENTRY_PARENT or b["entrance"] != ENTRY_PARENT:
        raise C6SeamError("parent pair input requires two adult backfill entrances")
    if a["scenario_slot_not_actor_id"] == b["scenario_slot_not_actor_id"]:
        raise C6SeamError("independent parent scenario slots must differ")
    if (type(first_source) is not tuple or type(second_source) is not tuple
            or len(first_source) != 3 or len(second_source) != 3):
        raise C6SeamError("both independent source triplets required")
    replay_c6_contextual_entrance(
        receipt=first, envelope=first_source[0], external_pin=first_source[1],
        path=first_source[2], expected_receipt_ref=first_expected_receipt_ref,
    )
    replay_c6_contextual_entrance(
        receipt=second, envelope=second_source[0], external_pin=second_source[1],
        path=second_source[2], expected_receipt_ref=second_expected_receipt_ref,
    )
    return _seal({
        "contract": PAIR_CONTRACT,
        "grade": GRADE,
        "first_parent_proposal_ref": first.ref.as_dict(),
        "second_parent_proposal_ref": second.ref.as_dict(),
        "first_source_ref": a["source_c4_handoff_ref"],
        "second_source_ref": b["source_c4_handoff_ref"],
        "first_scenario_slot": a["scenario_slot_not_actor_id"],
        "second_scenario_slot": b["scenario_slot_not_actor_id"],
        "partner_selection_evidence": None,
        "inferred_parental_relationship": None,
        "pairing_state": "TWO_INDEPENDENT_PERSON_HYPOTHESES__RELATIONSHIP_UNISSUED",
        "no_fabricated_cross_person_correlation": True,
        "actor_state_transition": None,
        "not_issued": list(UNISSUED),
    }, C6IndependentParents)


def replay_two_sourcefree_parent_entrances(
    *,
    receipt: C6IndependentParents,
    first: C6ContextualEntrance,
    second: C6ContextualEntrance,
    first_source: tuple[V3SeamEnvelope, V3SeamExternalPin, V3ContextPath],
    second_source: tuple[V3SeamEnvelope, V3SeamExternalPin, V3ContextPath],
    first_expected_receipt_ref: ExactRef | None = None,
    second_expected_receipt_ref: ExactRef | None = None,
) -> C6IndependentParents:
    """No self-rehashed couple record can impersonate source-pinned parents."""
    if type(receipt) is not C6IndependentParents:
        raise C6SeamError("typed independent-parent receipt required")
    rebuilt = assemble_two_sourcefree_parent_entrances(
        first=first, second=second,
        first_source=first_source, second_source=second_source,
        first_expected_receipt_ref=first_expected_receipt_ref,
        second_expected_receipt_ref=second_expected_receipt_ref,
    )
    if rebuilt.ref != receipt.ref:
        raise C6SeamError("independent-parent cold replay failed")
    return rebuilt


def as_nonissuing_world_conditioned_prefix(
    *,
    receipt: C6ContextualEntrance,
    envelope: V3SeamEnvelope,
    external_pin: V3SeamExternalPin,
    path: V3ContextPath,
    expected_receipt_ref: ExactRef | None = None,
) -> WorldConditionedPrefix:
    """Real existing R112 first consumer receives a typed NONPOSITIVE step.

    Never falsify an N10E EXACT_SUPPORTED slice to activate a world/actor
    relation. A later competent owner may independently issue that slice.
    """
    if type(receipt) is not C6ContextualEntrance:
        raise C6SeamError("typed C6 entrance required for world first consumer")
    # Even a nonpositive world-side result must not launder a self-rehashed
    # forged empirical reference into a downstream historical receipt.
    replay_c6_contextual_entrance(
        receipt=receipt, envelope=envelope, external_pin=external_pin, path=path,
        expected_receipt_ref=expected_receipt_ref,
    )
    m = receipt.material()
    return WorldConditionedPrefix(
        prefix_id="PYAT_C6_" + receipt.content_hash[:24],
        target="SOURCE_MEASUREMENT_NOT_A_PERSON",
        conditioners=tuple(
            ("source_axis_" + str(x["axis"]), canonicalize(x["exact_state"]))
            for x in m["source_states_conditioning"]
        ),
        step={
            "state": HELD_WORLD_STATE,
            "content_hash": receipt.content_hash,
            "evidence_ref": receipt.ref.as_dict(),
            "denominator": None,
            "cells": [],
            "source_c4_handoff_ref": m["source_c4_handoff_ref"],
            "not_issued": list(UNISSUED),
        },
    )


__all__ = [
    "CONTRACT", "PAIR_CONTRACT", "GRADE", "ENTRY_PARENT", "ENTRY_NADIA",
    "HELD_WORLD_STATE", "UNISSUED", "C6SeamError", "C6ContextualEntrance",
    "C6IndependentParents", "assemble_c6_contextual_entrance",
    "replay_c6_contextual_entrance", "assemble_two_sourcefree_parent_entrances",
    "replay_two_sourcefree_parent_entrances", "as_nonissuing_world_conditioned_prefix",
    "CORRIDOR_STATUSES", "SURROUNDING_PUBLIC_MODALITIES",
    "ChronologicalEntranceStep", "ConditionalEntranceCorridorReceipt",
    "resolve_chronological_c6_entrance_corridor",
    "SurroundingOthersModalitySeparation", "qualify_d8_copresence_and_five_modalities",
]

# ===========================================================================
# Order 11 (R22) T57 & T58 — Chronological Entrance Corridor & D8 Copresence
# ===========================================================================
from collections.abc import Mapping as _C6Mapping, Sequence as _C6Sequence
import json as _c6_json
from types import MappingProxyType as _C6Proxy

CORRIDOR_STATUSES: tuple[str, ...] = ("SUPPORTED", "RARE_CORRIDOR", "UNRESOLVED_CORRIDOR")
SURROUNDING_PUBLIC_MODALITIES: tuple[str, ...] = ("repertoire", "performance", "expectation", "sanction")

_FORBIDDEN_CORRIDOR_TOKENS: tuple[str, ...] = (
    "parent type coeff",
    "heuristic coeff",
    "heuristic weight",
    "personal belief",
    "private belief",
    "psychological",
    "mental state",
    "propensity",
    "disposition",
    "attitude",
    "character trait",
    "personality trait",
    "future outcome",
    "adult holdout",
    "retroactive",
)


def _c6_is_strict_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _c6_is_hex64(v: Any) -> bool:
    return type(v) is str and len(v) == 64 and all(c in "0123456789abcdef" for c in v)


def _c6_norm_token(v: Any, label: str) -> str:
    if type(v) is not str or not v.strip() or v != v.strip():
        raise C6SeamError(f"{label} must be non-empty trimmed str")
    norm = v.casefold().replace("-", " ").replace("_", " ")
    for bad in _FORBIDDEN_CORRIDOR_TOKENS:
        if bad in norm:
            raise C6SeamError(f"forbidden heuristic/psychological/retroactive token {bad!r} in {label}")
    if norm in ("belief", "trait"):
        raise C6SeamError(f"forbidden psychological token {norm!r} in {label}")
    return v


def _c6_freeze_deep(v: Any) -> Any:
    if isinstance(v, float):
        raise C6SeamError("float forbidden in C6 entrance corridor / copresence spec")
    if isinstance(v, _C6Mapping):
        out = {}
        for k, sub in sorted(v.items(), key=lambda kv: str(kv[0])):
            kc = _c6_norm_token(k, "mapping_key")
            out[kc] = _c6_freeze_deep(sub)
        return _C6Proxy(out)
    if isinstance(v, (list, tuple)):
        return tuple(_c6_freeze_deep(x) for x in v)
    if isinstance(v, str):
        norm = v.casefold().replace("-", " ").replace("_", " ")
        for bad in _FORBIDDEN_CORRIDOR_TOKENS:
            if bad in norm:
                raise C6SeamError(f"forbidden heuristic/psychological/retroactive value {bad!r}")
        return v
    if isinstance(v, (int, bool)) or v is None:
        return v
    raise C6SeamError(f"unsupported C6 value type {type(v).__name__}")


def _c6_unfreeze(v: Any) -> Any:
    if isinstance(v, _C6Mapping):
        return {k: _c6_unfreeze(sub) for k, sub in sorted(v.items())}
    if isinstance(v, tuple):
        return [_c6_unfreeze(x) for x in v]
    return v


@dataclass(frozen=True)
class ChronologicalEntranceStep:
    stage_index: int
    stage_clock: int
    role_id: str
    conditioned_on_prior_roles: tuple[str, ...]
    selected_candidate_id: str | None
    corridor_status: str
    eligible_candidate_support: _C6Mapping[str, int]
    contact_verified_candidates: tuple[str, ...]
    stage_parent_hash: str
    world_snapshot_hash: str
    cumulative_history_hash: str

    def __post_init__(self) -> None:
        if not _c6_is_strict_int(self.stage_index) or self.stage_index < 0:
            raise C6SeamError("stage_index must be non-negative strict int")
        if not _c6_is_strict_int(self.stage_clock):
            raise C6SeamError("stage_clock must be strict int")
        _c6_norm_token(self.role_id, "role_id")
        if self.corridor_status not in CORRIDOR_STATUSES:
            raise C6SeamError(f"invalid corridor_status {self.corridor_status!r}")
        for hlbl, hv in (
            ("stage_parent_hash", self.stage_parent_hash),
            ("world_snapshot_hash", self.world_snapshot_hash),
            ("cumulative_history_hash", self.cumulative_history_hash),
        ):
            if not _c6_is_hex64(hv):
                raise C6SeamError(f"{hlbl} must be lowercase hex64")
        if not isinstance(self.eligible_candidate_support, _C6Mapping):
            raise C6SeamError("eligible_candidate_support must be Mapping")
        clean_sup: dict[str, int] = {}
        for ck, cv in sorted(self.eligible_candidate_support.items()):
            kc = _c6_norm_token(ck, "candidate_id")
            if not _c6_is_strict_int(cv) or cv < 0:
                raise C6SeamError("candidate support count must be non-negative strict int")
            clean_sup[kc] = cv
        object.__setattr__(self, "eligible_candidate_support", _C6Proxy(clean_sup))
        if isinstance(self.conditioned_on_prior_roles, (str, bytes)) or not isinstance(self.conditioned_on_prior_roles, _C6Sequence):
            raise C6SeamError("conditioned_on_prior_roles must be sequence of role tokens")
        if isinstance(self.contact_verified_candidates, (str, bytes)) or not isinstance(self.contact_verified_candidates, _C6Sequence):
            raise C6SeamError("contact_verified_candidates must be sequence of candidate tokens")
        prior_t = tuple(_c6_norm_token(r, "prior_role") for r in self.conditioned_on_prior_roles)
        contact_t = tuple(_c6_norm_token(c, "contact_cand") for c in self.contact_verified_candidates)
        object.__setattr__(self, "conditioned_on_prior_roles", prior_t)
        object.__setattr__(self, "contact_verified_candidates", contact_t)
        if self.selected_candidate_id is not None:
            sel = _c6_norm_token(self.selected_candidate_id, "selected_candidate_id")
            if self.corridor_status == "UNRESOLVED_CORRIDOR":
                raise C6SeamError("UNRESOLVED_CORRIDOR cannot select a candidate")
            if sel not in clean_sup or clean_sup[sel] <= 0 or sel not in contact_t:
                raise C6SeamError("selected_candidate_id must appear in eligible_candidate_support (>0) and contact_verified_candidates")
        else:
            if self.corridor_status != "UNRESOLVED_CORRIDOR":
                raise C6SeamError("supported/rare corridor must select a candidate")


@dataclass(frozen=True)
class ConditionalEntranceCorridorReceipt:
    corridor_id: str
    focal_context_hash: str
    initial_parent_hash: str
    world_root_hash: str
    steps: tuple[ChronologicalEntranceStep, ...]
    producer_twin_only: bool
    actor_calls_invoked: int
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        cid = _c6_norm_token(self.corridor_id, "corridor_id")
        for lbl, hv in (
            ("focal_context_hash", self.focal_context_hash),
            ("initial_parent_hash", self.initial_parent_hash),
            ("world_root_hash", self.world_root_hash),
        ):
            if not _c6_is_hex64(hv):
                raise C6SeamError(f"{lbl} must be lowercase hex64")
        if self.producer_twin_only is not True or not _c6_is_strict_int(self.actor_calls_invoked) or self.actor_calls_invoked != 0:
            raise C6SeamError("ConditionalEntranceCorridorReceipt must remain strictly producer-twin with 0 actor calls")
        if isinstance(self.steps, (str, bytes)) or not isinstance(self.steps, _C6Sequence) or not self.steps:
            raise C6SeamError("steps must be non-empty sequence of ChronologicalEntranceStep")
        st_tuple = tuple(self.steps)
        if any(type(s) is not ChronologicalEntranceStep for s in st_tuple):
            raise C6SeamError("all steps must be exact ChronologicalEntranceStep")
        object.__setattr__(self, "steps", st_tuple)
        prev_clock = None
        for idx, s in enumerate(st_tuple):
            if s.stage_index != idx:
                raise C6SeamError("step stage_index must be contiguous 0..N-1")
            if prev_clock is not None and s.stage_clock < prev_clock:
                raise C6SeamError("reverse chronology forbidden in entrance corridor")
            prev_clock = s.stage_clock
        if st_tuple[0].stage_parent_hash != self.initial_parent_hash:
            raise C6SeamError("initial_parent_hash must match step 0 stage_parent_hash")

        step_dicts = [
            {
                "stage_index": s.stage_index,
                "stage_clock": s.stage_clock,
                "role_id": s.role_id,
                "conditioned_on_prior_roles": list(s.conditioned_on_prior_roles),
                "selected_candidate_id": s.selected_candidate_id,
                "corridor_status": s.corridor_status,
                "eligible_candidate_support": dict(s.eligible_candidate_support),
                "contact_verified_candidates": list(s.contact_verified_candidates),
                "stage_parent_hash": s.stage_parent_hash,
                "world_snapshot_hash": s.world_snapshot_hash,
                "cumulative_history_hash": s.cumulative_history_hash,
            }
            for s in st_tuple
        ]
        pay = {
            "schema": "C6_T57_CONDITIONAL_ENTRANCE_CORRIDOR@1.0.0",
            "corridor_id": cid,
            "focal_context_hash": self.focal_context_hash,
            "initial_parent_hash": self.initial_parent_hash,
            "world_root_hash": self.world_root_hash,
            "steps": step_dicts,
            "producer_twin_only": True,
            "actor_calls_invoked": 0,
        }
        ej = _c6_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
        eh = semantic_hash(pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise C6SeamError("ConditionalEntranceCorridorReceipt payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise C6SeamError("ConditionalEntranceCorridorReceipt content_hash mismatch")


def resolve_chronological_c6_entrance_corridor(
    *,
    focal_context: _C6Mapping[str, Any],
    dyadic_role_constraints: _C6Sequence[_C6Mapping[str, Any]],
    rare_threshold: int = 3,
) -> ConditionalEntranceCorridorReceipt:
    """Resolve an ordered, role-aware chronological entrance corridor with forward-only conditioning on a producer-side twin."""
    if not isinstance(focal_context, _C6Mapping):
        raise C6SeamError("focal_context must be Mapping")
    if not _c6_is_strict_int(rare_threshold) or rare_threshold < 1:
        raise C6SeamError("rare_threshold must be strict int >= 1")
    frozen_ctx = _c6_freeze_deep(focal_context)
    corridor_id = _c6_norm_token(frozen_ctx.get("corridor_id"), "focal_context.corridor_id")
    world_root = frozen_ctx.get("world_root_hash")
    if not _c6_is_hex64(world_root):
        raise C6SeamError("focal_context.world_root_hash must be lowercase hex64")
    focal_clock = frozen_ctx.get("focal_birth_or_anchor_clock")
    if not _c6_is_strict_int(focal_clock):
        raise C6SeamError("focal_context.focal_birth_or_anchor_clock must be strict int")
    ctx_plain = _c6_unfreeze(frozen_ctx)
    focal_hash = semantic_hash(ctx_plain)

    if isinstance(dyadic_role_constraints, (str, bytes)) or not isinstance(dyadic_role_constraints, _C6Sequence) or not dyadic_role_constraints:
        raise C6SeamError("dyadic_role_constraints must be non-empty sequence")

    steps: list[ChronologicalEntranceStep] = []
    prior_roles: list[str] = []
    prior_selected: dict[str, str] = {}
    running_history_hash = semantic_hash({"focal_context_hash": focal_hash, "world_root_hash": world_root})
    prev_clock: int | None = None
    seen_roles: set[str] = set()

    for idx, raw_stage in enumerate(dyadic_role_constraints):
        if not isinstance(raw_stage, _C6Mapping):
            raise C6SeamError("each dyadic_role_constraint must be Mapping")
        st_frozen = _c6_freeze_deep(raw_stage)
        role_id = _c6_norm_token(st_frozen.get("role_id"), f"stage[{idx}].role_id")
        if role_id in seen_roles:
            raise C6SeamError(f"duplicate role_id {role_id!r} in corridor")
        stage_clock = st_frozen.get("stage_clock")
        if not _c6_is_strict_int(stage_clock):
            raise C6SeamError(f"stage[{idx}].stage_clock must be strict int")
        if prev_clock is not None and stage_clock < prev_clock:
            raise C6SeamError("retroactive or out-of-order stage_clock forbidden")
        if "retroactive_override_role" in st_frozen or "uses_future_outcome_clock" in st_frozen:
            raise C6SeamError("retroactive parent override or future outcome conditioning forbidden")
        ev_clock = st_frozen.get("evidence_observed_at_clock", stage_clock)
        if not _c6_is_strict_int(ev_clock) or ev_clock > stage_clock:
            raise C6SeamError("future evidence clock > stage_clock forbidden in forward-only corridor")

        req_priors = st_frozen.get("required_prior_roles", ())
        if isinstance(req_priors, (str, bytes)) or not isinstance(req_priors, _C6Sequence):
            raise C6SeamError("required_prior_roles must be sequence")
        req_prior_tuple = tuple(_c6_norm_token(r, "required_prior_role") for r in req_priors)
        if any(r not in seen_roles for r in req_prior_tuple):
            raise C6SeamError("stage references future or unseen prior role")

        cands_raw = st_frozen.get("candidates")
        if isinstance(cands_raw, (str, bytes)) or not isinstance(cands_raw, _C6Sequence) or not cands_raw:
            raise C6SeamError("stage.candidates must be non-empty sequence")

        eligible_support: dict[str, int] = {}
        contact_ok: list[str] = []
        seen_cids: set[str] = set()
        for craw in cands_raw:
            if not isinstance(craw, _C6Mapping):
                raise C6SeamError("candidate entry must be Mapping")
            cid = _c6_norm_token(craw.get("candidate_id"), "candidate_id")
            if cid in seen_cids:
                raise C6SeamError(f"duplicate candidate_id {cid!r}")
            seen_cids.add(cid)
            contact_feasible = craw.get("contact_feasible")
            if type(contact_feasible) is not bool:
                raise C6SeamError("candidate.contact_feasible must be strict bool")
            joint_n = craw.get("joint_support_n")
            if not _c6_is_strict_int(joint_n) or joint_n < 0:
                raise C6SeamError("candidate.joint_support_n must be non-negative strict int")
            cond_match = craw.get("required_prior_selections", _C6Proxy({}))
            if not isinstance(cond_match, _C6Mapping):
                raise C6SeamError("required_prior_selections must be Mapping")
            matches_priors = True
            for pr_k, pr_v in cond_match.items():
                if pr_k not in seen_roles:
                    raise C6SeamError(f"candidate conditions on future/unseen role {pr_k!r}")
                if prior_selected.get(pr_k) != pr_v:
                    matches_priors = False
            if contact_feasible and matches_priors:
                contact_ok.append(cid)
                if joint_n > 0:
                    eligible_support[cid] = joint_n

        if not eligible_support:
            selected_cid = None
            status = "UNRESOLVED_CORRIDOR"
        else:
            best_cid, best_n = sorted(eligible_support.items(), key=lambda kv: (-kv[1], kv[0]))[0]
            selected_cid = best_cid
            status = "SUPPORTED" if best_n >= rare_threshold else "RARE_CORRIDOR"

        world_snap_hash = semantic_hash({"world_root_hash": world_root, "stage_clock": stage_clock})
        stage_parent_hash = semantic_hash({
            "role_id": role_id,
            "stage_clock": stage_clock,
            "prior_history_hash": running_history_hash,
            "selected_candidate_id": selected_cid,
            "eligible_candidate_support": eligible_support,
        })
        running_history_hash = semantic_hash({
            "prev_history_hash": running_history_hash,
            "stage_index": idx,
            "stage_parent_hash": stage_parent_hash,
            "world_snapshot_hash": world_snap_hash,
        })
        steps.append(
            ChronologicalEntranceStep(
                stage_index=idx,
                stage_clock=stage_clock,
                role_id=role_id,
                conditioned_on_prior_roles=tuple(prior_roles),
                selected_candidate_id=selected_cid,
                corridor_status=status,
                eligible_candidate_support=eligible_support,
                contact_verified_candidates=tuple(sorted(contact_ok)),
                stage_parent_hash=stage_parent_hash,
                world_snapshot_hash=world_snap_hash,
                cumulative_history_hash=running_history_hash,
            )
        )
        seen_roles.add(role_id)
        prior_roles.append(role_id)
        if selected_cid is not None:
            prior_selected[role_id] = selected_cid
        prev_clock = stage_clock

    step_dicts = [
        {
            "stage_index": s.stage_index,
            "stage_clock": s.stage_clock,
            "role_id": s.role_id,
            "conditioned_on_prior_roles": list(s.conditioned_on_prior_roles),
            "selected_candidate_id": s.selected_candidate_id,
            "corridor_status": s.corridor_status,
            "eligible_candidate_support": dict(s.eligible_candidate_support),
            "contact_verified_candidates": list(s.contact_verified_candidates),
            "stage_parent_hash": s.stage_parent_hash,
            "world_snapshot_hash": s.world_snapshot_hash,
            "cumulative_history_hash": s.cumulative_history_hash,
        }
        for s in steps
    ]
    pay = {
        "schema": "C6_T57_CONDITIONAL_ENTRANCE_CORRIDOR@1.0.0",
        "corridor_id": corridor_id,
        "focal_context_hash": focal_hash,
        "initial_parent_hash": steps[0].stage_parent_hash,
        "world_root_hash": world_root,
        "steps": step_dicts,
        "producer_twin_only": True,
        "actor_calls_invoked": 0,
    }
    return ConditionalEntranceCorridorReceipt(
        corridor_id=corridor_id,
        focal_context_hash=focal_hash,
        initial_parent_hash=steps[0].stage_parent_hash,
        world_root_hash=world_root,
        steps=tuple(steps),
        producer_twin_only=True,
        actor_calls_invoked=0,
        payload_json=_c6_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False),
        content_hash=semantic_hash(pay),
    )


@dataclass(frozen=True)
class SurroundingOthersModalitySeparation:
    place_id: str
    time_cut: int
    position_id: str
    copresence_basis: str
    copresence_evidence_ref: str
    d1_translation_ref: str
    d2_translation_ref: str
    n9_world_ref: str
    public_modalities: _C6Mapping[str, _C6Mapping[str, Any]]
    private_belief_withheld: bool
    explicit_unknown_modalities: tuple[str, ...]
    min_cell_n: int
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.place_id) is not str or not self.place_id.strip() or self.place_id != self.place_id.strip():
            raise C6SeamError("place_id must be non-empty trimmed str")
        if type(self.position_id) is not str or not self.position_id.strip() or self.position_id != self.position_id.strip():
            raise C6SeamError("position_id must be non-empty trimmed str")
        if not _c6_is_strict_int(self.time_cut) or not _c6_is_strict_int(self.min_cell_n) or self.min_cell_n < 2:
            raise C6SeamError("time_cut must be strict int and min_cell_n >= 2")
        if type(self.copresence_basis) is not str or not self.copresence_basis.strip() or self.copresence_basis != self.copresence_basis.strip():
            raise C6SeamError("copresence_basis must be non-empty trimmed str")
        norm_basis = self.copresence_basis.casefold().replace("-", "_").replace(" ", "_")
        if norm_basis in ("survey_prevalence_only", "prevalence_only", "unjustified"):
            raise C6SeamError("survey prevalence alone cannot establish D8 copresence")
        for lbl, hv in (
            ("copresence_evidence_ref", self.copresence_evidence_ref),
            ("d1_translation_ref", self.d1_translation_ref),
            ("d2_translation_ref", self.d2_translation_ref),
            ("n9_world_ref", self.n9_world_ref),
        ):
            if not _c6_is_hex64(hv):
                raise C6SeamError(f"{lbl} must be lowercase hex64")
        if self.private_belief_withheld is not True:
            raise C6SeamError("private_belief must always remain withheld from D8 surrounding-others emission")
        if not isinstance(self.public_modalities, _C6Mapping):
            raise C6SeamError("public_modalities must be Mapping")
        if "private_belief" in self.public_modalities:
            raise C6SeamError("private_belief leaked into public_modalities")
        frozen_mods = {}
        for mk, mv in sorted(self.public_modalities.items()):
            if mk not in SURROUNDING_PUBLIC_MODALITIES or not isinstance(mv, _C6Mapping):
                raise C6SeamError(f"invalid public modality {mk!r}")
            cell_n = mv.get("cell_n")
            st = mv.get("status")
            if st == "SUPPORTED":
                if not _c6_is_strict_int(cell_n) or cell_n < self.min_cell_n:
                    raise C6SeamError(f"small-cell attribution forbidden on {mk!r}: cell_n={cell_n} < {self.min_cell_n}")
            elif st != "UNKNOWN":
                raise C6SeamError(f"modality status must be SUPPORTED or UNKNOWN, got {st!r}")
            if any(bad_k in mv for bad_k in ("respondent_id", "person_id", "mental_state", "private_belief")):
                raise C6SeamError(f"private identity or mental-state field forbidden in {mk!r}")
            frozen_mods[mk] = _c6_freeze_deep(mv)
        object.__setattr__(self, "public_modalities", _C6Proxy(frozen_mods))
        if isinstance(self.explicit_unknown_modalities, (str, bytes)) or not isinstance(self.explicit_unknown_modalities, _C6Sequence):
            raise C6SeamError("explicit_unknown_modalities must be sequence")
        unk = tuple(sorted(set(self.explicit_unknown_modalities)))
        if any(u not in SURROUNDING_PUBLIC_MODALITIES for u in unk):
            raise C6SeamError("explicit_unknown_modalities must belong to SURROUNDING_PUBLIC_MODALITIES")
        object.__setattr__(self, "explicit_unknown_modalities", unk)

        pay = {
            "schema": "C6_T58_SURROUNDING_OTHERS_MODALITY_SEPARATION@1.0.0",
            "place_id": self.place_id,
            "time_cut": self.time_cut,
            "position_id": self.position_id,
            "copresence_basis": self.copresence_basis,
            "copresence_evidence_ref": self.copresence_evidence_ref,
            "d1_translation_ref": self.d1_translation_ref,
            "d2_translation_ref": self.d2_translation_ref,
            "n9_world_ref": self.n9_world_ref,
            "public_modalities": _c6_unfreeze(frozen_mods),
            "private_belief_withheld": True,
            "explicit_unknown_modalities": list(unk),
            "min_cell_n": self.min_cell_n,
        }
        ej = _c6_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
        eh = semantic_hash(pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise C6SeamError("SurroundingOthersModalitySeparation payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise C6SeamError("SurroundingOthersModalitySeparation content_hash mismatch")


def qualify_d8_copresence_and_five_modalities(
    *,
    place_id: str,
    time_cut: int,
    position_id: str,
    copresence_basis: str,
    copresence_justified_independently: bool,
    copresence_evidence_ref: str,
    d1_translation_ref: str,
    d2_translation_ref: str,
    n9_world_ref: str,
    raw_modalities: _C6Mapping[str, _C6Mapping[str, Any]],
    allowed_modalities_for_use: _C6Sequence[str] = SURROUNDING_PUBLIC_MODALITIES,
    min_cell_n: int = 5,
    reject_small_cell: bool = False,
) -> SurroundingOthersModalitySeparation:
    """Qualify D8 copresence beyond prevalence, separate 5 modalities, withhold private_belief, and minimize fields."""
    if type(copresence_justified_independently) is not bool or type(reject_small_cell) is not bool:
        raise C6SeamError("copresence_justified_independently and reject_small_cell must be strict bool")
    if type(copresence_basis) is not str or not copresence_basis.strip() or copresence_basis != copresence_basis.strip():
        raise C6SeamError("copresence_basis must be non-empty trimmed str")
    norm_basis = copresence_basis.casefold().replace("-", "_").replace(" ", "_")
    if not copresence_justified_independently or norm_basis in ("survey_prevalence_only", "prevalence_only", "unjustified"):
        raise C6SeamError("D8 copresence requires separate institutional/spatial justification beyond survey prevalence")
    if not _c6_is_strict_int(min_cell_n) or min_cell_n < 2:
        raise C6SeamError("min_cell_n must be strict int >= 2")
    if not isinstance(raw_modalities, _C6Mapping) or not raw_modalities:
        raise C6SeamError("raw_modalities must be non-empty Mapping")
    if isinstance(allowed_modalities_for_use, (str, bytes)) or not isinstance(allowed_modalities_for_use, _C6Sequence):
        raise C6SeamError("allowed_modalities_for_use must be sequence")
    allowed_set = set(allowed_modalities_for_use)
    if not allowed_set or not (allowed_set <= set(SURROUNDING_PUBLIC_MODALITIES)):
        raise C6SeamError("allowed_modalities_for_use must be non-empty subset of SURROUNDING_PUBLIC_MODALITIES")

    allowed_raw_keys = set(SURROUNDING_PUBLIC_MODALITIES) | {"private_belief"}
    extra_keys = set(raw_modalities.keys()) - allowed_raw_keys
    if extra_keys:
        raise C6SeamError(f"undeclared modality keys {sorted(extra_keys)}")
    if "private_belief" in raw_modalities:
        pb = raw_modalities["private_belief"]
        if isinstance(pb, _C6Mapping) and pb.get("emit_to_d8") is True:
            raise C6SeamError("private_belief emission to D8 is strictly forbidden")

    public_out: dict[str, dict[str, Any]] = {}
    unknowns: list[str] = []
    for mod_name in SURROUNDING_PUBLIC_MODALITIES:
        if mod_name not in allowed_set:
            continue
        spec = raw_modalities.get(mod_name)
        if spec is None:
            unknowns.append(mod_name)
            public_out[mod_name] = {"status": "UNKNOWN", "reason": "NOT_OBSERVED_AT_PLACE_TIME"}
            continue
        if not isinstance(spec, _C6Mapping):
            raise C6SeamError(f"modality {mod_name!r} must be Mapping")
        if any(bad in spec for bad in ("respondent_id", "person_id", "mental_state", "private_belief")):
            raise C6SeamError(f"private identity or mental-state inference forbidden in {mod_name!r}")
        st = spec.get("status", "SUPPORTED")
        if st == "UNKNOWN":
            unknowns.append(mod_name)
            public_out[mod_name] = {"status": "UNKNOWN", "reason": str(spec.get("reason", "EXPLICIT_UNKNOWN"))}
            continue
        if st != "SUPPORTED":
            raise C6SeamError(f"unsupported modality status {st!r}")
        cn = spec.get("cell_n")
        if not _c6_is_strict_int(cn) or cn < 0:
            raise C6SeamError(f"{mod_name}.cell_n must be non-negative strict int")
        if cn < min_cell_n:
            if reject_small_cell:
                raise C6SeamError(f"SMALL_CELL_ATTRIBUTION_REFUSED:{mod_name}:{cn}<{min_cell_n}")
            unknowns.append(mod_name)
            public_out[mod_name] = {"status": "UNKNOWN", "reason": "SUPPRESSED_BELOW_MIN_CELL_N"}
            continue
        mass_q = spec.get("mass_q")
        if (
            not isinstance(mass_q, (list, tuple))
            or len(mass_q) != 2
            or not _c6_is_strict_int(mass_q[0])
            or not _c6_is_strict_int(mass_q[1])
            or mass_q[1] <= 0
            or mass_q[0] < 0
            or mass_q[0] > mass_q[1]
        ):
            raise C6SeamError(f"{mod_name}.mass_q must be exact rational [num, den] in [0, 1]")
        cat_id = _c6_norm_token(spec.get("category_id", f"{mod_name.upper()}_CAT"), f"{mod_name}.category_id")
        public_out[mod_name] = {
            "status": "SUPPORTED",
            "category_id": cat_id,
            "cell_n": cn,
            "mass_q": [mass_q[0], mass_q[1]],
        }

    unk_sorted = tuple(sorted(set(unknowns)))
    pay = {
        "schema": "C6_T58_SURROUNDING_OTHERS_MODALITY_SEPARATION@1.0.0",
        "place_id": place_id,
        "time_cut": time_cut,
        "position_id": position_id,
        "copresence_basis": copresence_basis,
        "copresence_evidence_ref": copresence_evidence_ref,
        "d1_translation_ref": d1_translation_ref,
        "d2_translation_ref": d2_translation_ref,
        "n9_world_ref": n9_world_ref,
        "public_modalities": public_out,
        "private_belief_withheld": True,
        "explicit_unknown_modalities": list(unk_sorted),
        "min_cell_n": min_cell_n,
    }
    return SurroundingOthersModalitySeparation(
        place_id=place_id,
        time_cut=time_cut,
        position_id=position_id,
        copresence_basis=copresence_basis,
        copresence_evidence_ref=copresence_evidence_ref,
        d1_translation_ref=d1_translation_ref,
        d2_translation_ref=d2_translation_ref,
        n9_world_ref=n9_world_ref,
        public_modalities=public_out,
        private_belief_withheld=True,
        explicit_unknown_modalities=unk_sorted,
        min_cell_n=min_cell_n,
        payload_json=_c6_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False),
        content_hash=semantic_hash(pay),
    )
