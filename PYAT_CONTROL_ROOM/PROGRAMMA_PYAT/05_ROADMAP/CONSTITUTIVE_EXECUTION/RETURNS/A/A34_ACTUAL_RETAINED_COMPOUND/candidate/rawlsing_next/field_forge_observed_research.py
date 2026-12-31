"""S04->FF01 exact observed-sample descriptive research over one I03 joint.

Operates ONLY on an independently received FF01ObservedJoint, without another
respondent executor, source parser, surrogate model or ranking estimator.
Counts are conditioned COMPLETE-CASE samples, not representative probabilities.
A reproducible research request may change axes/conditions without resampling.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from json import loads
from typing import Any, Mapping, Sequence

from rawlsing_next.field_forge_generic_empirical_ingress import (
    FF01ObservedJoint, FAMILY as FF01_FAMILY,
)
from rawlsing_next.pre553_empirical_objects import (
    ExactRef, canonical_json, canonicalize, semantic_hash,
)

CONTRACT = "S04_FF01_EXACT_DESCRIPTIVE_QUERY@1.0.0"
STATE_SUPPORTED = "OBSERVED_COMPLETE_CASE_SUPPORT"
STATE_ZERO = "ZERO_OBSERVED_COMPLETE_CASE_SUPPORT"
STATE_BLOCKED = "UPSTREAM_TYPED_NONPOSITIVE"
ESTIMAND = "RAW_WITHIN_FULLY_RESOLVED_JOINT__NOT_SURVEY_DESIGN"
UNISSUED_SCIENCE = (
    "POPULATION_CONFIDENCE_UNISSUED",
    "COMPARATIVE_DETERMINICITY_ESTIMAND_UNISSUED",
    "POST_SELECTION_RANK_STABILITY_UNISSUED",
    "ADAPTIVE_RECURSIVE_MINORITY_DISCOVERY_UNISSUED",
    "STRUCTURAL_CAUSATION_UNISSUED",
    "ACTOR_AND_PERSON_GENERATION_UNISSUED",
)


class ObservedResearchError(ValueError):
    """Unsupported or contradicted source-exact research request."""


@dataclass(frozen=True)
class ExactDescriptiveResearchAnswer:
    """Content-addressed immutable read receipt; no own empirical authority."""

    canonical_payload: str
    content_hash: str

    def __post_init__(self) -> None:
        obj = loads(self.canonical_payload)
        if canonical_json(obj) != self.canonical_payload:
            raise ObservedResearchError("noncanonical research answer")
        if obj.get("contract") != CONTRACT or semantic_hash(obj) != self.content_hash:
            raise ObservedResearchError("research answer identity mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(CONTRACT, f"urn:rawlsing:s04:ff01-descriptive:sha256:{self.content_hash}", self.content_hash)

    def material(self) -> dict[str, Any]:
        return loads(self.canonical_payload)


def _selected_indices(conditions: Mapping[int, Any], arity: int, target_index: int) -> tuple[tuple[int, Any], ...]:
    if not isinstance(conditions, Mapping):
        raise ObservedResearchError("conditions must bind explicit target indices")
    selected: list[tuple[int, Any]] = []
    for raw_idx, value in conditions.items():
        if type(raw_idx) is not int or not (0 <= raw_idx < arity) or raw_idx == target_index:
            raise ObservedResearchError("invalid conditioner index or target leakage")
        selected.append((raw_idx, canonicalize(value)))
    return tuple(sorted(selected))


def _source_joint(received: FF01ObservedJoint) -> dict[str, Any]:
    if type(received) is not FF01ObservedJoint:
        raise ObservedResearchError("actual FF01 receipt required")
    material = received.semantic_projection()
    if material["family"] != FF01_FAMILY:
        raise ObservedResearchError("wrong FF01 evidence family")
    if received.ref.content_hash != semantic_hash(material):
        raise ObservedResearchError("mutated or substituted FF01 receipt")
    if material["joint_arity"] != len(material["target_refs"]):
        raise ObservedResearchError("FF01 joint arity mismatch")
    return material


def ask_exact_descriptive_support(
    *,
    received: FF01ObservedJoint,
    target_index: int,
    conditions: Mapping[int, Any],
) -> ExactDescriptiveResearchAnswer:
    """Return all target-state counts conditioned on explicit observed states.

    The only denominator here is sum of fully resolved joint cells *within*
    the conditioning selection.  The I03 original risk/eligible denominator is
    preserved separately.  Missing/repeating/routing cannot be backfilled;
    when I03 has no positive joint the result stays blocked, not zero.
    """
    m = _source_joint(received)
    arity = m["joint_arity"]
    if type(target_index) is not int or not 0 <= target_index < arity:
        raise ObservedResearchError("target_index must be an actual joint dimension")
    selected = _selected_indices(conditions, arity, target_index)
    if len(selected) != len(set(i for i, _ in selected)):
        raise ObservedResearchError("duplicate conditioning axis")
    counts: dict[str, int] = {}
    target_states: dict[str, Any] = {}
    if m["producer_state"] == "SUPPORTED":
        if not m["complete_cells"]:
            raise ObservedResearchError("supported FF01 without complete joint cells")
        for index, requested in selected:
            observed_domain = {canonical_json(row["cell"][index]) for row in m["complete_cells"]}
            if canonical_json(requested) not in observed_domain:
                raise ObservedResearchError("condition value not in source-declared exact domain")
        for row in m["complete_cells"]:
            state = row["cell"][target_index]
            target_key = canonical_json(state)
            # A state can occur in many compatible joint cells. Its exact
            # canonical representation identifies the public target state.
            target_states[target_key] = state
            counts.setdefault(target_key, 0)
            if all(row["cell"][index] == value for index, value in selected):
                counts[target_key] += row["raw_support"]
        denominator = sum(counts.values())
        state = STATE_SUPPORTED if denominator > 0 else STATE_ZERO
        # With positive original joint support, absent context support is a
        # zero *within this resolved complete-case population*, not a source
        # routing proof that the context never occurs in the full population.
        cells = []
        for key in sorted(counts):
            n = counts[key]
            cells.append({
                "target_state": target_states[key],
                "raw_count": n,
                "observed_cell_state": "POSITIVE" if n else "OBSERVED_ZERO_WITHIN_COMPLETE_CASE",
                "fraction_of_condition_complete_case": (
                    {"$exact_fraction": [
                        Fraction(n, denominator).numerator,
                        Fraction(n, denominator).denominator,
                    ]} if denominator > 0 else None
                ),
            })
    else:
        denominator = None
        state = STATE_BLOCKED
        cells = []

    answer = {
        "contract": CONTRACT,
        "scope": "SOURCEFREE_OR_ISSUED_AS_PRODUCER__NO_NEW_SOURCE_RIGHT",
        "kind": "DESCRIPTIVE_OBSERVED_SUPPORT_NOT_DETERMINICITY",
        "state": state,
        "upstream_typed_state": m["producer_state"],
        "source_ff01_ref": received.ref.as_dict(),
        "source_query_ref": m["producer_query_ref"],
        "source_fact_ref": m["producer_fact_ref"],
        "source_release_ref": m["release_ref"],
        "source_universe_ref": m["universe_ref"],
        "source_risk_set_ref": m["risk_set_ref"],
        "source_measure_basis_ref": m["measure_basis_ref"],
        "target_index": target_index,
        "target_ref": m["target_refs"][target_index],
        "conditions": [
            {"index": index, "target_ref": m["target_refs"][index], "exact_state": value}
            for index, value in selected
        ],
        "joint_arity": arity,
        "risk_eligible_denominator": m["raw_eligible_condition_denominator"],
        "all_fully_resolved_joint_n": m["raw_fully_resolved_joint_n"],
        "condition_fully_resolved_n": denominator,
        "denominator_grade": ESTIMAND,
        "complete_case_cells": cells,
        "limits": list(UNISSUED_SCIENCE),
    }
    digest = semantic_hash(answer)
    return ExactDescriptiveResearchAnswer(canonical_json(answer), digest)


def ask_observed_minor_cell_candidates(
    *,
    received: FF01ObservedJoint,
    selected_condition_index: int,
    max_observed_support: int,
) -> ExactDescriptiveResearchAnswer:
    """Enumerate observed small-cell *candidates*, not discover social minorities.

    The caller declares a positive integer ceiling. This makes selection
    auditable but is not an inferred minority boundary or significance rule.
    It does not recurse or infer interactions. Zero is not a discovered cohort.
    """
    m = _source_joint(received)
    if type(max_observed_support) is not int or max_observed_support < 1:
        raise ObservedResearchError("positive caller-declared ceiling required")
    if type(selected_condition_index) is not int or not 0 <= selected_condition_index < m["joint_arity"]:
        raise ObservedResearchError("condition axis not in joint")
    supported = m["producer_state"] == "SUPPORTED"
    condition_totals: dict[str, int] = {}
    if supported:
        for row in m["complete_cells"]:
            ckey = canonical_json(row["cell"][selected_condition_index])
            condition_totals[ckey] = condition_totals.get(ckey, 0) + row["raw_support"]
    cells = [
        {
            "observed_joint_cell": row["cell"],
            "condition_value": row["cell"][selected_condition_index],
            "raw_support": row["raw_support"],
            "fully_resolved_condition_n": condition_totals[canonical_json(
                row["cell"][selected_condition_index])],
        }
        for row in m["complete_cells"]
        if supported and 0 < row["raw_support"] <= max_observed_support
    ]
    answer = {
        "contract": CONTRACT,
        "kind": "EXACT_SMALL_CELL_CANDIDATE_SELECTION_NOT_MINORITY_DISCOVERY",
        "state": STATE_SUPPORTED if supported else STATE_BLOCKED,
        "upstream_typed_state": m["producer_state"],
        "source_ff01_ref": received.ref.as_dict(),
        "source_query_ref": m["producer_query_ref"],
        "source_fact_ref": m["producer_fact_ref"],
        "source_release_ref": m["release_ref"],
        "source_universe_ref": m["universe_ref"],
        "source_risk_set_ref": m["risk_set_ref"],
        "selected_condition_index": selected_condition_index,
        "max_observed_support": max_observed_support,
        "all_fully_resolved_joint_n": m["raw_fully_resolved_joint_n"],
        "candidate_cells": sorted(cells, key=lambda row: canonical_json(row["observed_joint_cell"])),
        "selection_grade": "CALLER_DECLARED_SMALL_COUNT_INSPECTION_NO_SIGNIFICANCE",
        "limits": list(UNISSUED_SCIENCE),
    }
    return ExactDescriptiveResearchAnswer(canonical_json(answer), semantic_hash(answer))


def ask_unissued_comparative_ranking(
    *,
    received: FF01ObservedJoint,
    candidate_indices: Sequence[int],
    target_index: int,
) -> ExactDescriptiveResearchAnswer:
    """Preserve a concrete ranking research request WITHOUT manufacturing scores.

    The caller gets an immutable, source-anchored typed SCIENCE_OWNER_HOLD
    suitable for handing to the existing EE07/EE08 scientific owner.
    """
    m = _source_joint(received)
    if type(target_index) is not int or not 0 <= target_index < m["joint_arity"]:
        raise ObservedResearchError("target index outside exact joint")
    if isinstance(candidate_indices, (str, bytes)) or not isinstance(candidate_indices, Sequence):
        raise ObservedResearchError("candidate indices must be an exact sequence")
    items = tuple(candidate_indices)
    if not items or any(type(i) is not int or i == target_index or not 0 <= i < m["joint_arity"] for i in items):
        raise ObservedResearchError("invalid comparative candidate set")
    if len(items) != len(set(items)):
        raise ObservedResearchError("duplicate comparative candidate axis")
    items = tuple(sorted(items))
    answer = {
        "contract": CONTRACT,
        "kind": "COMPARATIVE_PREDICTOR_RESEARCH_REQUEST",
        "state": "SCIENTIFIC_METHOD_OWNER_HOLD",
        "source_ff01_ref": received.ref.as_dict(),
        "source_release_ref": m["release_ref"],
        "source_risk_set_ref": m["risk_set_ref"],
        "target_index": target_index,
        "target_ref": m["target_refs"][target_index],
        "candidate_indices": list(items),
        "candidate_refs": [m["target_refs"][i] for i in items],
        "comparable_population_assertion": "NOT_SCIENTIFICALLY_ADJUDICATED",
        "ranked_results": None,
        "required_issuance": [
            "TARGET_AND_SCOPE_ESTIMAND",
            "PREDICTOR_METRIC_AND_COMPARABLE_RISK",
            "SAMPLING_WEIGHT_VARIANCE_AND_DESIGN",
            "MULTIPLICITY_POSTSELECTION_AND_STABILITY",
            "RECURSIVE_CANDIDATE_AND_STOPPING_AUTHORITY",
        ],
        "limits": list(UNISSUED_SCIENCE),
    }
    return ExactDescriptiveResearchAnswer(canonical_json(answer), semantic_hash(answer))



def assemble_comparable_predictor_tables(
    *,
    received: FF01ObservedJoint,
    target_index: int,
    candidate_indices: Sequence[int],
    outer_context: Mapping[int, Any],
) -> ExactDescriptiveResearchAnswer:
    """Materialize *comparable RAW conditional evidence*, not a determinicity rank.

    All candidate tables use the same FULLY RESOLVED k-way I03 joint and same
    outer conditioning predicate. This avoids comparing percentages with
    silently different asked/eligible subsets while preserving that such a
    sample is not automatically representative of its population.
    """
    m = _source_joint(received)
    arity = m["joint_arity"]
    if type(target_index) is not int or not (0 <= target_index < arity):
        raise ObservedResearchError("target must be exact joint dimension")
    if isinstance(candidate_indices, (str, bytes)) or not isinstance(candidate_indices, Sequence):
        raise ObservedResearchError("candidate indices must be exact sequence")
    candidates = tuple(candidate_indices)
    if not candidates or any(
        type(i) is not int or i == target_index or not (0 <= i < arity) for i in candidates
    ) or len(candidates) != len(set(candidates)):
        raise ObservedResearchError("invalid or repeated candidate predictor index")
    candidates = tuple(sorted(candidates))
    if not isinstance(outer_context, Mapping):
        raise ObservedResearchError("outer_context must map exact dimension indices")
    context = _selected_indices(outer_context, arity, target_index)
    if any(i in candidates for i, _ in context):
        raise ObservedResearchError("outer_context cannot preselect a candidate predictor")
    normalized_context = dict(context)

    baseline = ask_exact_descriptive_support(
        received=received, target_index=target_index,
        conditions=normalized_context,
    )
    base = baseline.material()
    tables = []
    if m["producer_state"] == "SUPPORTED":
        for idx in candidates:
            state_map: dict[str, Any] = {}
            for cell in m["complete_cells"]:
                state = cell["cell"][idx]
                state_map[canonical_json(state)] = state
            parts = []
            for state_key, state in sorted(state_map.items()):
                answer = ask_exact_descriptive_support(
                    received=received,
                    target_index=target_index,
                    conditions={**normalized_context, idx: state},
                )
                payload = answer.material()
                parts.append({
                    "predictor_state": state,
                    "question_conditioned_research_ref": answer.ref.as_dict(),
                    "raw_fully_resolved_condition_n": payload["condition_fully_resolved_n"],
                    "response_cells": payload["complete_case_cells"],
                })
            if sum(x["raw_fully_resolved_condition_n"] for x in parts) != base["condition_fully_resolved_n"]:
                raise ObservedResearchError("predictor partition does not conserve common-context support")
            tables.append({
                "candidate_index": idx,
                "candidate_ref": m["target_refs"][idx],
                "predictor_states": parts,
                "partition_sum_equals_common_context": True,
            })

    answer = {
        "contract": CONTRACT,
        "kind": "COMPARABLE_RAW_PREDICTOR_EVIDENCE_NO_ESTIMATOR",
        "state": (
            "SCIENTIFIC_METHOD_OWNER_HOLD__COUNTS_AVAILABLE"
            if m["producer_state"] == "SUPPORTED"
            else STATE_BLOCKED
        ),
        "source_ff01_ref": received.ref.as_dict(),
        "source_release_ref": m["release_ref"],
        "source_universe_ref": m["universe_ref"],
        "source_risk_set_ref": m["risk_set_ref"],
        "target_index": target_index,
        "target_ref": m["target_refs"][target_index],
        "outer_context": [
            {"index": i, "ref": m["target_refs"][i], "state": value}
            for i, value in context
        ],
        "common_context_answer_ref": baseline.ref.as_dict(),
        "common_complete_case_n": base["condition_fully_resolved_n"],
        "source_eligible_n_not_necessarily_full_cases": m["raw_eligible_condition_denominator"],
        "predictor_tables": tables,
        "ranked_results": None,
        "scientific_selection_status": "ESTIMAND_VARIANCE_AND_POSTSELECTION_OWNER_HELD",
        "denominator_grade": ESTIMAND,
        "limits": list(UNISSUED_SCIENCE),
    }
    return ExactDescriptiveResearchAnswer(canonical_json(answer), semantic_hash(answer))


# ============================================================================
# Order 9 (R18) T39 — Qualify FF02 Material, Institutional & Causal Claims
# ============================================================================

import json
from fractions import Fraction
from typing import Mapping, Sequence
from types import MappingProxyType as _FF02MappingProxyType

FF02_QUALIFIED_RELATION_CONTRACT = "FF02_QUALIFIED_MATERIAL_AND_CAUSAL_RELATION@1.0.0"


def _req_clean_ff02_str(val: Any, name: str) -> str:
    if type(val) is not str or not val or val != val.strip():
        raise ObservedResearchError(f"{name} must be a non-empty unpadded str")
    return val


@dataclass(frozen=True)
class FF02QualifiedRelationPacket:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.payload_json) is not str or not self.payload_json:
            raise ObservedResearchError("payload_json must be non-empty str")
        if type(self.content_hash) is not str or len(self.content_hash) != 64:
            raise ObservedResearchError("content_hash must be 64-hex str")
        parsed = json.loads(self.payload_json)
        if canonical_json(parsed) != self.payload_json or semantic_hash(parsed) != self.content_hash:
            raise ObservedResearchError("FF02QualifiedRelationPacket payload/hash integrity mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            "FF02_QUALIFIED_RELATION",
            f"urn:rawlsing:ff02:relation:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> Mapping[str, Any]:
        return _FF02MappingProxyType(json.loads(self.payload_json))


def qualify_ff02_material_and_causal_claim(
    *,
    relation_id: str,
    author_id: str,
    observed_distribution: Mapping[str, int],
    route_effects: Mapping[str, str],
    sanction_power: Mapping[str, str],
    uncertainty_interval: Mapping[str, str],
    material_evidence: Mapping[str, Any] | None = None,
    institutional_evidence: Mapping[str, Any] | None = None,
    modeled_mechanism_evidence: Mapping[str, Any] | None = None,
    competent_causal_decision: Mapping[str, Any] | None = None,
    requested_use_mode: str = "AUTO_QUALIFY_MAX_WARRANTED",
    diagnosed_ambiguities: Sequence[str] = (),
) -> FF02QualifiedRelationPacket:
    """Qualify FF02 descriptive, structural, and strong-causal tiers; preserve ambiguity & descriptive fallback (T39)."""
    rel_id = _req_clean_ff02_str(relation_id, "relation_id")
    auth_actor = _req_clean_ff02_str(author_id, "author_id")
    req_mode = _req_clean_ff02_str(requested_use_mode, "requested_use_mode")
    if req_mode not in {"AUTO_QUALIFY_MAX_WARRANTED", "STRONG_CAUSAL", "STRUCTURAL_MECHANISM", "DESCRIPTIVE_ONLY"}:
        raise ObservedResearchError(f"Unsupported requested_use_mode: {req_mode}")

    if not isinstance(observed_distribution, Mapping) or not observed_distribution:
        raise ObservedResearchError("observed_distribution must be a non-empty Mapping")
    total_obs = 0
    clean_dist: dict[str, int] = {}
    for k, v in sorted(observed_distribution.items()):
        ck = _req_clean_ff02_str(k, "observed_distribution.key")
        if type(v) is not int or v < 0:
            raise ObservedResearchError(f"observed_distribution[{ck!r}] must be non-negative int")
        clean_dist[ck] = v
        total_obs += v
    if total_obs <= 0:
        raise ObservedResearchError("observed_distribution total count must be positive")

    descriptive_shares = {
        k: f"{Fraction(v, total_obs).numerator}/{Fraction(v, total_obs).denominator}"
        for k, v in sorted(clean_dist.items())
    }
    descriptive_digest = semantic_hash({"counts": clean_dist, "shares": descriptive_shares})

    for map_lbl, map_val in (
        ("route_effects", route_effects),
        ("sanction_power", sanction_power),
        ("uncertainty_interval", uncertainty_interval),
    ):
        if not isinstance(map_val, Mapping) or not map_val:
            raise ObservedResearchError(f"{map_lbl} must be a non-empty Mapping")

    if isinstance(diagnosed_ambiguities, (str, bytes)) or not isinstance(diagnosed_ambiguities, Sequence):
        raise ObservedResearchError("diagnosed_ambiguities must be a Sequence of strings, not str/bytes")
    ambiguities = tuple(_req_clean_ff02_str(a, "diagnosed_ambiguity") for a in diagnosed_ambiguities)

    has_mat = material_evidence is not None
    has_inst = institutional_evidence is not None
    has_mech = modeled_mechanism_evidence is not None

    inst_prov_ref: str | None = None
    if has_inst:
        if not isinstance(institutional_evidence, Mapping):
            raise ObservedResearchError("institutional_evidence must be a Mapping")
        raw_ip = institutional_evidence.get("institutional_provenance_ref")
        if type(raw_ip) is not str or not raw_ip.strip():
            raise ObservedResearchError("Missing institutional_provenance_ref on FF02 institutional_evidence")
        inst_prov_ref = raw_ip.strip()

    if has_mat and (not isinstance(material_evidence, Mapping) or not str(material_evidence.get("material_source_ref") or "").strip()):
        raise ObservedResearchError("material_evidence requires non-empty material_source_ref")

    if has_mech:
        if not isinstance(modeled_mechanism_evidence, Mapping):
            raise ObservedResearchError("modeled_mechanism_evidence must be a Mapping")
        assoc_flag = modeled_mechanism_evidence.get("association_only", False)
        if type(assoc_flag) is not bool or assoc_flag:
            raise ObservedResearchError("Statistical association_only (or non-bool flag) cannot supply FF02 mechanism evidence")

    structural_supported = bool(has_mat and has_inst and has_mech)

    strong_causal_granted = False
    competent_issuer_id: str | None = None
    if competent_causal_decision is not None:
        if not isinstance(competent_causal_decision, Mapping):
            raise ObservedResearchError("competent_causal_decision must be a Mapping")
        issuer_id = _req_clean_ff02_str(competent_causal_decision.get("issuer_id"), "competent_causal_decision.issuer_id")
        issuer_role = _req_clean_ff02_str(competent_causal_decision.get("issuer_role"), "competent_causal_decision.issuer_role")
        if issuer_id.casefold() == auth_actor.casefold() or issuer_role.upper() in {"AUTHOR", "RESEARCH_AUTHOR", "PROPOSER_AUTHOR", "SELF_AUTHOR"}:
            raise ObservedResearchError("Author imitation of a competent causal issuer is forbidden (T39)")
        if issuer_role != "COMPETENT_EXTERNAL_CAUSAL_AUTHORITY":
            raise ObservedResearchError(f"Unqualified causal issuer_role: {issuer_role}")
        based_assoc = competent_causal_decision.get("based_on_association_only", False)
        if type(based_assoc) is not bool or based_assoc:
            raise ObservedResearchError("Causal elevation from mere association (or non-bool flag) is forbidden (T39)")
        approved_sc = competent_causal_decision.get("approved_strong_causal", False)
        if type(approved_sc) is not bool:
            raise ObservedResearchError("approved_strong_causal must be strictly bool")
        if approved_sc:
            if not structural_supported:
                raise ObservedResearchError("Strong causal claim requires material, institutional, and mechanism evidence")
            strong_causal_granted = True
            competent_issuer_id = issuer_id

    if req_mode == "STRONG_CAUSAL" and not strong_causal_granted:
        raise ObservedResearchError("STRONG_CAUSAL requested without complete mechanism/institutional evidence and competent decision")
    if req_mode == "STRUCTURAL_MECHANISM" and not structural_supported:
        raise ObservedResearchError("STRUCTURAL_MECHANISM requested after mechanism/material/institutional evidence was removed")

    if req_mode == "DESCRIPTIVE_ONLY" or not structural_supported:
        admitted_tier = "DESCRIPTIVE_SUPPORT_ONLY"
    elif strong_causal_granted:
        admitted_tier = "STRONG_CAUSAL_ADMITTED"
    else:
        admitted_tier = "STRUCTURAL_MECHANISM_WITHOUT_STRONG_CAUSAL"

    doc = {
        "contract": FF02_QUALIFIED_RELATION_CONTRACT,
        "relation_id": rel_id,
        "author_id": auth_actor,
        "descriptive_support_retained": True,
        "descriptive_support_digest": descriptive_digest,
        "observed_distribution": clean_dist,
        "descriptive_shares": descriptive_shares,
        "structural_claim_standing": structural_supported and req_mode != "DESCRIPTIVE_ONLY",
        "strong_causal_use_admitted": strong_causal_granted and req_mode != "DESCRIPTIVE_ONLY",
        "admitted_claim_tier": admitted_tier,
        "competent_causal_issuer_id": competent_issuer_id,
        "institutional_provenance_ref": inst_prov_ref,
        "has_material_evidence": has_mat,
        "has_institutional_evidence": has_inst,
        "has_mechanism_evidence": has_mech,
        "route_effects": dict(route_effects),
        "sanction_power": dict(sanction_power),
        "uncertainty_interval": dict(uncertainty_interval),
        "diagnosed_ambiguities": list(ambiguities),
    }
    return FF02QualifiedRelationPacket(canonical_json(doc), semantic_hash(doc))


__all__ = [
    "CONTRACT", "STATE_SUPPORTED", "STATE_ZERO", "STATE_BLOCKED",
    "ObservedResearchError", "ExactDescriptiveResearchAnswer",
    "ask_exact_descriptive_support", "ask_observed_minor_cell_candidates",
    "ask_unissued_comparative_ranking", "assemble_comparable_predictor_tables",
    "V552_PRESSURE_CONTRACT", "REQUIRED_5_DENOMINATOR_KEYS", "V552StructuralPressurePacket", "publish_v552_structural_pressure",
    "FF02_QUALIFIED_RELATION_CONTRACT",
    "FF02QualifiedRelationPacket",
    "qualify_ff02_material_and_causal_claim",
]

# ===========================================================================
# Order 8 / T30: V552 Five-Denominator Structural Pressure & Independent Recomputer
# ===========================================================================

V552_PRESSURE_CONTRACT = "S06_T30_V552_STRUCTURAL_PRESSURE@1.0.0"
REQUIRED_5_DENOMINATOR_KEYS = (
    "raw_universe_n",
    "eligible_frame_n",
    "asked_n",
    "answered_complete_case_n",
    "conditioned_stratum_n",
)


@dataclass(frozen=True)
class V552StructuralPressurePacket:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        obj = loads(self.payload_json)
        if (
            type(obj) is not dict
            or obj.get("contract") != V552_PRESSURE_CONTRACT
            or canonical_json(obj) != self.payload_json
            or semantic_hash(obj) != self.content_hash
        ):
            raise ObservedResearchError("V552StructuralPressurePacket identity mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            V552_PRESSURE_CONTRACT,
            f"urn:rawlsing:s06:v552-pressure:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return loads(self.payload_json)


def publish_v552_structural_pressure(
    *,
    v551_packet: Any,
    denominator_vector: Mapping[str, int],
    scope_binding: Mapping[str, Any],
) -> V552StructuralPressurePacket:
    """Compute signed/neutral V552 structural-pressure observations across all 5
    required denominator columns and verify exact zero-overcount distribution parity
    via an independent recomputer.
    """
    from rawlsing_next.pre553_s04_first_consumer import V551DirectAtomPacket
    if type(v551_packet) is not V551DirectAtomPacket:
        raise ObservedResearchError("v551_packet must be an exact verified V551DirectAtomPacket")
    v551_mat = v551_packet.material()
    if v551_mat.get("contract") != "S04_T30_V551_DIRECT_SIGNED_ATOMS@1.0.0":
        raise ObservedResearchError("v551_packet must carry S04_T30_V551_DIRECT_SIGNED_ATOMS@1.0.0 contract")

    if not isinstance(denominator_vector, Mapping) or set(denominator_vector.keys()) != set(REQUIRED_5_DENOMINATOR_KEYS):
        raise ObservedResearchError(
            f"denominator_vector must supply all 5 distinct denominator columns {REQUIRED_5_DENOMINATOR_KEYS} (single-denominator collapse refused)"
        )
    denoms: dict[str, int] = {}
    for k in REQUIRED_5_DENOMINATOR_KEYS:
        val = denominator_vector[k]
        if type(val) is not int or val <= 0:
            raise ObservedResearchError(f"denominator_vector[{k!r}] must be a positive exact int")
        denoms[k] = val
    if not (
        denoms["conditioned_stratum_n"]
        <= denoms["answered_complete_case_n"]
        <= denoms["asked_n"]
        <= denoms["eligible_frame_n"]
        <= denoms["raw_universe_n"]
    ):
        raise ObservedResearchError("denominator_vector violates monotone survey nesting order")

    if not isinstance(scope_binding, Mapping):
        raise ObservedResearchError("scope_binding must be a mapping")
    clean_scope: dict[str, str] = {}
    for sk in ("source_id", "edition_sha256", "partition_id", "authority_epoch", "risk_set_id"):
        sv = scope_binding.get(sk)
        if type(sv) is not str or not sv or sv != sv.strip():
            raise ObservedResearchError(f"scope_binding[{sk!r}] must be a non-empty unpadded str")
        clean_scope[sk] = sv
    if len(clean_scope["edition_sha256"]) != 64 or any(c not in "0123456789abcdef" for c in clean_scope["edition_sha256"]):
        raise ObservedResearchError("scope_binding['edition_sha256'] must be 64 lowercase hex chars")

    cells: dict[str, int] = v551_mat["cell_support_counts"]
    seals = {s["atom_id"]: s["direction_polarity"] for s in v551_mat["directional_seals"]}
    sum_cells = sum(cells.values())
    if sum_cells > denoms["conditioned_stratum_n"]:
        raise ObservedResearchError(
            f"overcount debt detected: atom cell sum {sum_cells} exceeds conditioned_stratum_n {denoms['conditioned_stratum_n']}"
        )

    # Primary signed & per-atom pressure vector
    cond_n = denoms["conditioned_stratum_n"]
    elig_n = denoms["eligible_frame_n"]
    atom_pressures: dict[str, dict[str, str]] = {}
    net_signed_num = 0
    for aid, cnt in sorted(cells.items()):
        pol = seals[aid]
        sign = 1 if pol == "POSITIVE_ALIGNED" else (-1 if pol == "NEGATIVE_OPPOSED" else 0)
        net_signed_num += sign * cnt
        p_cond = Fraction(cnt, cond_n)
        p_elig = Fraction(cnt, elig_n)
        atom_pressures[aid] = {
            "polarity": pol,
            "count": str(cnt),
            "conditioned_share": f"{p_cond.numerator}/{p_cond.denominator}",
            "eligible_coverage_share": f"{p_elig.numerator}/{p_elig.denominator}",
        }

    net_signed_pressure = Fraction(net_signed_num, cond_n)
    coverage_ratio = Fraction(cond_n, elig_n)

    # Independent distribution-contract recomputer & overcount debt audit (ZAK02:T:0015)
    recomp_pos = sum(cnt for aid, cnt in cells.items() if seals[aid] == "POSITIVE_ALIGNED")
    recomp_neg = sum(cnt for aid, cnt in cells.items() if seals[aid] == "NEGATIVE_OPPOSED")
    recomp_neu = sum(cnt for aid, cnt in cells.items() if seals[aid] == "NEUTRAL_UNSIGNED")
    if recomp_pos + recomp_neg + recomp_neu != sum_cells:
        raise ObservedResearchError("independent recomputer partition mismatch")
    recomp_net = Fraction(recomp_pos - recomp_neg, cond_n)
    overcount_debt = Fraction(max(0, sum_cells - cond_n), cond_n)
    if recomp_net != net_signed_pressure or overcount_debt != Fraction(0, 1):
        raise ObservedResearchError("independent pressure recomputation failed zero-debt parity")

    payload = {
        "contract": V552_PRESSURE_CONTRACT,
        "producer_contract": "PRODUCER_LEG_1_V552_ORDINARY_PRESSURE",
        "v551_parent_ref": v551_packet.ref.as_dict(),
        "scope_binding": clean_scope,
        "denominator_vector": denoms,
        "atom_pressures": atom_pressures,
        "net_signed_pressure": f"{net_signed_pressure.numerator}/{net_signed_pressure.denominator}",
        "eligible_coverage_ratio": f"{coverage_ratio.numerator}/{coverage_ratio.denominator}",
        "aux_conditional_socket_carried": v551_mat["aux_conditional_socket"] is not None,
        "independent_recomputer_audit": {
            "recomputed_net_signed_pressure": f"{recomp_net.numerator}/{recomp_net.denominator}",
            "overcount_debt": "0/1",
            "parity_verified": True,
        },
        "causal_elevation_granted": False,
    }
    return V552StructuralPressurePacket(canonical_json(payload), semantic_hash(payload))

