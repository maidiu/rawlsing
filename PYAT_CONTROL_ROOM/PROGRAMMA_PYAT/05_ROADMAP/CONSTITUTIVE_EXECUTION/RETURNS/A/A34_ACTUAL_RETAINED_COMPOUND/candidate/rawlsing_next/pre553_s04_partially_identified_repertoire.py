"""DHIKRYMULCH F6: sharp, source-bound NON-OBSERVED two-proposition overlap.

Consume two already-received S04/I03 RAW unary observations.  A positive
SOURCE_UNIVERSE_RELATION authority must explicitly bind BOTH observations
to the SAME *complete finite eligible frame* before sample fractions may
be treated as exact marginals of that common frame.  Without that bridge,
return the two separate source-local findings and a typed HOLD.

This does not match respondents, create a synthetic C11 joint, pool sources,
select a coupling, infer causality, or construct a PYAT/SOROK person.  The
Fréchet interval is a mathematical constraint on unobserved overlap under
the exact common-population premise, NOT a survey design-based confidence
interval or a generative draw law.  Other target populations and surveys
with estimated (rather than exact census) rates require different science.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from json import loads
from typing import Any, Mapping

from rawlsing_next.pre553_empirical_authority import (
    AuthorityRegistry, Pre553AuthorityError,
)
from rawlsing_next.pre553_empirical_objects import (
    AuthorityRef, ExactRef, authority_ref, canonical_json, canonicalize,
    exact_ref, semantic_hash,
)
from rawlsing_next.pre553_s04_observed_research import (
    S04ObservedKnowledge, _read,
)

CONTRACT = "S04_PARTIALLY_IDENTIFIED_UNOBSERVED_REPERTOIRE@1"
BRIDGE_OPERATION = "S04_UNOBSERVED_JOINT_COMMON_FINITE_FRAME"
BRIDGE_KIND = "SOURCE_UNIVERSE_RELATION"
GRADE = "EXACT_LOGICAL_FINITE_FRAME_BOUNDS__NO_RESPONDENT_JOINT__NO_POPULATION_SAMPLING"
UNISSUED = (
    "NO_RESPONDENT_COTRAVEL_OR_SYNTHETIC_CASES",
    "NO_INDEPENDENCE_OR_MAX_ENTROPY_COUPLING_SELECTED",
    "NO_ORIGINAL_SOURCE_AUTHORIZATION_FROM_THIS_CALCULATOR",
    "NO_SAMPLING_DESIGN_OR_TRANSPORT_VARIANCE_FROM_RAW_RATES",
    "NO_STRUCTURAL_POWER_CAUSALITY_OR_PERSON_CONSTRUCTION",
)


class PartialIdentificationError(ValueError):
    """Malformed, forged, or scientifically incompatible input."""


@dataclass(frozen=True)
class PartiallyIdentifiedRepertoire:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        material = loads(self.payload_json)
        if (not isinstance(material, dict)
                or material.get("contract") != CONTRACT
                or canonical_json(material) != self.payload_json
                or semantic_hash(material) != self.content_hash):
            raise PartialIdentificationError("PARTIAL_REPERTOIRE_SEAL_OR_CONTRACT_INVALID")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            CONTRACT, f"urn:rawlsing:s04:partial:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return loads(self.payload_json)


def _seal(payload: dict[str, Any]) -> PartiallyIdentifiedRepertoire:
    return PartiallyIdentifiedRepertoire(
        canonical_json(payload), semantic_hash(payload),
    )


def _fraction(value: Fraction) -> dict[str, int]:
    return {"numerator": value.numerator, "denominator": value.denominator}


def _exact_pair(value: Any, label: str) -> tuple[ExactRef, ExactRef]:
    # Exact left/right role identity, not a set: two distinct sources may
    # legitimately share a question, response grammar, or measure basis ref.
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise PartialIdentificationError(f"{label}_EXACT_TWO_ROLE_REFS_REQUIRED")
    return exact_ref(value[0]), exact_ref(value[1])


def _marginal(
    knowledge: S04ObservedKnowledge,
    *,
    positive_cell: Any,
    label: str,
) -> tuple[dict[str, Any], Fraction]:
    if type(knowledge) is not S04ObservedKnowledge:
        raise PartialIdentificationError(f"{label}_EXACT_S04_OBJECT_REQUIRED")
    m = _read(knowledge)  # Existing source meaning, replay, and hash checks.
    if (m.get("state") != "SUPPORTED_SAMPLE_DESCRIPTIVE"
            or m.get("measure_kind") != "RAW"
            or m.get("source_scope_mode") != "SINGLE_UNIVERSE"
            or m.get("target_arity") != 1
            or m.get("risk_set_type") not in (
                "WHOLE_QUESTION_RISK_SET", "COMMON_ELIGIBLE_RISK_SET",
                "ISSUED_SUBPOPULATION_RISK_SET",
            )):
        raise PartialIdentificationError(
            f"{label}_REQUIRES_POSITIVE_RAW_UNARY_SOURCE_OBSERVATION"
        )
    n = m.get("raw_eligible_condition_denominator")
    resolved = m.get("raw_fully_resolved_joint_n")
    if (type(n) is not int or n <= 0 or type(resolved) is not int
            or resolved != n):
        raise PartialIdentificationError(
            f"{label}_INCOMPLETE_OR_ZERO_ELIGIBLE_FRAME"
        )
    domains = m.get("target_domains")
    rows = m.get("complete_cells")
    if (not isinstance(domains, list) or len(domains) != 1
            or not isinstance(domains[0], list) or not domains[0]
            or not isinstance(rows, list)):
        raise PartialIdentificationError(f"{label}_EXACT_DOMAIN_REQUIRED")
    chosen = canonicalize(positive_cell)
    domain_keys = {canonical_json(canonicalize(v)) for v in domains[0]}
    if canonical_json(chosen) not in domain_keys:
        raise PartialIdentificationError(f"{label}_POSITIVE_CELL_NOT_IN_SOURCE_DOMAIN")
    counts = {}
    for row in rows:
        if (not isinstance(row, Mapping)
                or not isinstance(row.get("cell"), list)
                or len(row["cell"]) != 1
                or type(row.get("raw_count")) is not int
                or row["raw_count"] < 0):
            raise PartialIdentificationError(f"{label}_MALFORMED_UNARY_CELL")
        key = canonical_json(canonicalize(row["cell"][0]))
        if key in counts:
            raise PartialIdentificationError(f"{label}_DUPLICATED_SOURCE_CELL")
        counts[key] = row["raw_count"]
    if set(counts) != domain_keys or sum(counts.values()) != n:
        raise PartialIdentificationError(
            f"{label}_MARGINAL_LOST_FULL_SOURCE_DENOMINATOR"
        )
    selected = counts[canonical_json(chosen)]
    value = Fraction(selected, n)
    return {
        "s04_observation_ref": knowledge.ref.as_dict(),
        "source_universe_ref": exact_ref(m["universe_ref"]).as_dict(),
        "release_ref": exact_ref(m["release_ref"]).as_dict(),
        "risk_set_ref": exact_ref(m["risk_set_ref"]).as_dict(),
        "query_ref": exact_ref(m["query_ref"]).as_dict(),
        "fact_ref": exact_ref(m["fact_ref"]).as_dict(),
        "replay_ref": exact_ref(m["replay_ref"]).as_dict(),
        "predicate_ref": exact_ref(m["predicate_ref"]).as_dict(),
        "response_semantics_ref": exact_ref(m["response_semantics_ref"]).as_dict(),
        "measure_basis_ref": exact_ref(m["measure_basis_ref"]).as_dict(),
        "target_ref": exact_ref(m["target_refs"][0]).as_dict(),
        "event_cell": chosen,
        "event_raw_n": selected,
        "eligible_raw_n": n,
        "source_local_raw_fraction": _fraction(value),
        "source_local_grade": m["grade"],
    }, value


def _bridge(
    left: Mapping[str, Any], right: Mapping[str, Any],
    registry: AuthorityRegistry,
    authority: AuthorityRef,
) -> tuple[ExactRef, dict[str, Any]]:
    if not isinstance(registry, AuthorityRegistry):
        raise PartialIdentificationError("EXACT_AUTHORITY_REGISTRY_REQUIRED")
    if not isinstance(authority, AuthorityRef):
        raise PartialIdentificationError("EXACT_COMMON_FRAME_AUTHORITY_REF_REQUIRED")
    try:
        # Require an *already selected exact*, current-in-registry positive
        # source relation, for both universe scopes. Do not self-issue one.
        for source in (left, right):
            registry.require(
                authority,
                authority_kind=BRIDGE_KIND,
                operation=BRIDGE_OPERATION,
                object_family="EmpiricalFact@1.0.0",
                source_universe_ref=source["source_universe_ref"],
            )
        snapshot = registry.resolve_exact(authority).snapshot
    except Pre553AuthorityError as exc:
        raise PartialIdentificationError("COMMON_FRAME_AUTHORITY_NOT_POSITIVE") from exc
    scope = snapshot.scope_envelope
    if not isinstance(scope, Mapping):
        raise PartialIdentificationError("COMMON_FRAME_SCOPE_REQUIRED")
    required_sets = (
        ("source_universe_refs", "source_universe_ref"),
        ("release_refs", "release_ref"),
        ("s04_knowledge_refs", "s04_observation_ref"),
        ("risk_set_refs", "risk_set_ref"),
        ("target_refs", "target_ref"),
        ("response_semantics_refs", "response_semantics_ref"),
        ("measure_basis_refs", "measure_basis_ref"),
        ("predicate_refs", "predicate_ref"),
    )
    for key, field in required_sets:
        target = (exact_ref(left[field]), exact_ref(right[field]))
        if _exact_pair(scope.get(key), key) != target:
            raise PartialIdentificationError(f"COMMON_FRAME_{key.upper()}_MISMATCH")
    n = scope.get("finite_population_n")
    if (type(n) is not int or n <= 0
            or n != left["eligible_raw_n"]
            or n != right["eligible_raw_n"]):
        raise PartialIdentificationError("COMMON_FRAME_NOT_FULLY_ENUMERATED")
    if scope.get("frame_coverage") != "BOTH_COMPLETE_FINITE_FRAME_CENSUS":
        raise PartialIdentificationError("EXACT_COMMON_FRAME_CENSUS_NOT_ISSUED")
    if scope.get("joint_observation") != "NO_RESPONDENT_LINKAGE":
        raise PartialIdentificationError("UNOBSERVED_JOINT_CLAIM_NOT_SUPPORTED")
    if (not isinstance(scope.get("frame_period"), str)
            or not scope["frame_period"].strip()
            or scope["frame_period"].upper() in {"UNKNOWN", "LATEST"}):
        raise PartialIdentificationError("EXACT_COMMON_FRAME_PERIOD_REQUIRED")
    frame = exact_ref(scope.get("common_frame_ref"), "common_frame_ref")
    # Source assertions are still the external issuer's responsibility. The
    # calculator only verifies that its *exact two inputs* are in the scope.
    return frame, {
        "authority_ref": authority.as_dict(),
        "common_frame_ref": frame.as_dict(),
        "finite_population_n": n,
        "frame_period": scope["frame_period"],
        "frame_coverage": scope["frame_coverage"],
        "joint_observation": "NO_RESPONDENT_LINKAGE",
    }


def identify_unobserved_overlap(
    *,
    left: S04ObservedKnowledge,
    right: S04ObservedKnowledge,
    left_event_cell: Any,
    right_event_cell: Any,
    authority_registry: AuthorityRegistry | None = None,
    common_frame_authority_ref: AuthorityRef | None = None,
) -> PartiallyIdentifiedRepertoire:
    """Sharp 2x2 Fréchet logical range conditional on exact common frame.

    Missing/inadequate source bridge produces a *typed held product*, never
    a fake zero, a unique joint, or a normalized independent sampler.
    """
    l, p = _marginal(left, positive_cell=left_event_cell, label="LEFT")
    r, q = _marginal(right, positive_cell=right_event_cell, label="RIGHT")
    if (exact_ref(l["release_ref"]) == exact_ref(r["release_ref"])
            or exact_ref(l["source_universe_ref"])
            == exact_ref(r["source_universe_ref"])
            or left.ref == right.ref):
        raise PartialIdentificationError(
            "SAME_SOURCE_MUST_USE_ACTUAL_RESPONDENT_JOINT_INSTEAD"
        )
    base = {
        "contract": CONTRACT,
        "marginal_left": l, "marginal_right": r,
        "joint_observation_state": "NOT_OBSERVED_NO_LINKED_RESPONDENTS",
        "source_local_marginals_not_a_joint": True,
        "unissued": list(UNISSUED),
        "first_consumer_policy": (
            "NO_FF01_SUPPORTED_JOINT_NO_V3_SAMPLING_OR_CO_PARENT_PAIRING"
        ),
        "next_warranted_question": (
            "SEEK_QUALIFIED_COMMON_FRAME_AND_COADMINISTERED_JOINT"
        ),
        "bounds": None,
        "countercouplings": None,
        "common_frame": None,
    }
    if common_frame_authority_ref is None or authority_registry is None:
        return _seal({
            **base, "state": "HELD_POPULATION_BRIDGE_UNPROVEN",
            "hold_reason": "NO_EXACT_POSITIVE_COMMON_FRAME_AUTHORITY",
        })
    try:
        frame, bridge = _bridge(l, r, authority_registry, common_frame_authority_ref)
    except (PartialIdentificationError, KeyError, ValueError) as exc:
        return _seal({
            **base, "state": "HELD_POPULATION_BRIDGE_UNPROVEN",
            "hold_reason": (
                str(exc) if isinstance(exc, PartialIdentificationError)
                else "MALFORMED_OR_STALE_COMMON_FRAME_AUTHORITY"
            ),
        })
    lower = max(Fraction(0), p + q - 1)
    upper = min(p, q)
    if lower > upper:
        raise PartialIdentificationError("INCONSISTENT_MARGINAL_PREMISES")
    def coupling(joint: Fraction) -> dict[str, dict[str, int]]:
        return {
            "A_AND_B": _fraction(joint),
            "A_ONLY": _fraction(p - joint),
            "B_ONLY": _fraction(q - joint),
            "NEITHER": _fraction(1 - p - q + joint),
        }
    def interval(den: Fraction) -> dict[str, Any] | None:
        return (
            {"lower": _fraction(lower / den), "upper": _fraction(upper / den)}
            if den else None
        )
    return _seal({
        **base,
        "state": "SHARP_PARTIAL_IDENTIFICATION_CONDITIONAL_ON_COMMON_FINITE_FRAME",
        "grade": GRADE,
        "common_frame": bridge,
        "bounds": {
            "A_AND_B": {"lower": _fraction(lower), "upper": _fraction(upper)},
            "A_GIVEN_B": interval(q),
            "B_GIVEN_A": interval(p),
            "positive_overlap_logically_necessary": lower > 0,
            "zero_overlap_logically_possible": lower == 0,
            "point_identified_logically_not_observed": lower == upper,
        },
        "countercouplings": {
            "LOWER_EXTREME": coupling(lower),
            "UPPER_EXTREME": coupling(upper),
        },
        "relation_not_person_or_sampler": (
            "LOGICAL_FEASIBLE_SET_ONLY_NO_SELECTED_JOINT_DISTRIBUTION"
        ),
    })


def replay_unobserved_overlap(
    *,
    relation: PartiallyIdentifiedRepertoire,
    left: S04ObservedKnowledge,
    right: S04ObservedKnowledge,
    left_event_cell: Any,
    right_event_cell: Any,
    authority_registry: AuthorityRegistry | None = None,
    common_frame_authority_ref: AuthorityRef | None = None,
) -> PartiallyIdentifiedRepertoire:
    """Recompute from actual S04 sources and CURRENT exact common-frame issuer.

    A content-consistent hash is not evidence of authorization. A changed
    observation, withdrawn bridge, or self-rehashed forged bound must fail.
    """
    if type(relation) is not PartiallyIdentifiedRepertoire:
        raise PartialIdentificationError("EXACT_PARTIAL_RELATION_REQUIRED")
    fresh = identify_unobserved_overlap(
        left=left, right=right,
        left_event_cell=left_event_cell,
        right_event_cell=right_event_cell,
        authority_registry=authority_registry,
        common_frame_authority_ref=common_frame_authority_ref,
    )
    if fresh.ref != relation.ref:
        raise PartialIdentificationError("F6_SOURCE_AND_ISSUER_REPLAY_MISMATCH")
    return fresh


def ask_partial_repertoire_configuration(
    *,
    relation: PartiallyIdentifiedRepertoire,
    event_a: bool,
    event_b: bool,
    left: S04ObservedKnowledge | None = None,
    right: S04ObservedKnowledge | None = None,
    left_event_cell: Any = None,
    right_event_cell: Any = None,
    authority_registry: AuthorityRegistry | None = None,
    common_frame_authority_ref: AuthorityRef | None = None,
) -> dict[str, Any]:
    """Consumer-facing *possibility constraint*, NOT a sampler or case.

    The four exclusive configurations admit different marginal-compatible
    feasible intervals. Even a point-identified frequency does NOT certify
    one person or couple. This reader never selects a coupling, creates a
    survey row, or converts a sampled finite frame into universal impossibility.
    """
    if type(relation) is not PartiallyIdentifiedRepertoire:
        raise PartialIdentificationError("EXACT_PARTIAL_RELATION_REQUIRED")
    if type(event_a) is not bool or type(event_b) is not bool:
        raise PartialIdentificationError("EXACT_BINARY_EVENT_ROLES_REQUIRED")
    m = relation.material()
    if m["state"] == "SHARP_PARTIAL_IDENTIFICATION_CONDITIONAL_ON_COMMON_FINITE_FRAME":
        if (type(left) is not S04ObservedKnowledge
                or type(right) is not S04ObservedKnowledge
                or type(authority_registry) is not AuthorityRegistry
                or type(common_frame_authority_ref) is not AuthorityRef):
            raise PartialIdentificationError("F6_EXACT_SOURCE_AND_AUTHORITY_REPLAY_REQUIRED")
        replay_unobserved_overlap(
            relation=relation, left=left, right=right,
            left_event_cell=left_event_cell,
            right_event_cell=right_event_cell,
            authority_registry=authority_registry,
            common_frame_authority_ref=common_frame_authority_ref,
        )
    base = {
        "contract": "S04_PARTIAL_REPERTOIRE_CONFIGURATION_CONSTRAINT@1",
        "relation_ref": relation.ref.as_dict(),
        "event_a": event_a,
        "event_b": event_b,
        "not_an_observed_joint_or_person": True,
        "selected_coupling": None,
        "source_grade": "NO_ORIGINAL_SOURCE_OR_ACTOR_PERMISSION_INFERRED",
        "interval": None,
    }
    if m["state"] != "SHARP_PARTIAL_IDENTIFICATION_CONDITIONAL_ON_COMMON_FINITE_FRAME":
        return {
            **base, "state": "HELD_COMMON_POPULATION_UNPROVEN",
            "configuration_status": "UNASSESSABLE_NOT_IMPOSSIBLE",
        }
    low = m["countercouplings"]["LOWER_EXTREME"]
    high = m["countercouplings"]["UPPER_EXTREME"]
    name = (
        "A_AND_B" if event_a and event_b
        else "A_ONLY" if event_a else "B_ONLY" if event_b else "NEITHER"
    )
    def as_fraction(material: Mapping[str, Any]) -> Fraction:
        return Fraction(material["numerator"], material["denominator"])
    # A_ONLY and B_ONLY move in the *opposite* direction of overlap.
    v1, v2 = as_fraction(low[name]), as_fraction(high[name])
    lo, hi = min(v1, v2), max(v1, v2)
    return {
        **base,
        "state": "CONSTRAINT_CALCULATED_FOR_EXACT_FINITE_FRAME",
        "configuration_status": (
            "NO_OCCURRENCE_COMPATIBLE_WITH_THIS_EXACT_FRAME"
            if hi == 0 else
            "SOME_OCCURRENCE_LOGICALLY_REQUIRED_WITHIN_FRAME"
            if lo > 0 else
            "POSSIBLE_BUT_NOT_LOGICALLY_REQUIRED_WITHIN_FRAME"
        ),
        "interval": {"lower": _fraction(lo), "upper": _fraction(hi)},
        "requested_configuration": name,
    }


_EVENT_CELLS = ("A_AND_B", "A_ONLY", "B_ONLY", "NEITHER")


def _event_questions(questions):
    """A finite ordered batch of (event cell set, conditioning cell set)."""
    if type(questions) not in (tuple, list) or not questions:
        raise PartialIdentificationError("EXACT_EVENT_QUESTION_BATCH_REQUIRED")
    def cells(value):
        if (type(value) is not tuple or any(type(c) is not str or c not in _EVENT_CELLS for c in value)
                or len(set(value)) != len(value)):
            raise PartialIdentificationError("EXACT_DISTINCT_EVENT_CELLS_REQUIRED")
        return tuple(c for c in _EVENT_CELLS if c in value)
    out = []
    for question in questions:
        if type(question) is not tuple or len(question) != 2:
            raise PartialIdentificationError("EXACT_EVENT_AND_CONDITION_REQUIRED")
        out.append((cells(question[0]), cells(question[1])))
    return tuple(out)


def _event_constraint_answers(questions, couplings):
    """Project a *shared* feasible family, never add independent cell extrema.

    For a convex hull, a conditional ratio with positive denominator is a
    denominator-weighted average of ratios at positive-denominator vertices.
    Zero-denominator vertices do not define a conditional and are retained
    separately as feasible undefined cases. Both extrema are attained at
    supplied feasible vertices. Caller must establish their sufficiency.
    """
    vertices = tuple({c: Fraction(v[c]["numerator"], v[c]["denominator"])
                      for c in _EVENT_CELLS} for v in couplings)
    answers = []
    for event, given in questions:
        base = {"event_cells": list(event), "given_cells": list(given),
                "interval": None, "conditioning_mass_interval": None,
                "conditioning_state": "UNASSESSABLE", "identification": "HELD",
                "extremal_witnesses": None}
        if not vertices:
            answers.append(base)
            continue
        numerators = [sum((v[c] for c in event if c in given), Fraction(0)) for v in vertices]
        denominators = [sum((v[c] for c in given), Fraction(0)) for v in vertices]
        dmin, dmax = min(denominators), max(denominators)
        base["conditioning_mass_interval"] = {"lower": _fraction(dmin), "upper": _fraction(dmax)}
        if dmax == 0:
            answers.append({**base, "conditioning_state": "ALWAYS_ZERO__CONDITIONAL_UNDEFINED",
                            "identification": "UNDEFINED"})
            continue
        ratios = [(n/d, i) for i, (n,d) in enumerate(zip(numerators, denominators)) if d > 0]
        lo, low_i = min(ratios); hi, high_i = max(ratios)
        answers.append({**base, "conditioning_state": "ZERO_POSSIBLE__BOUND_WHERE_DEFINED" if dmin == 0 else "STRICTLY_POSITIVE",
            "identification": "POINT_IDENTIFIED_NOT_OBSERVED" if lo == hi else
                "UNINFORMATIVE_UNIT_INTERVAL" if lo == 0 and hi == 1 else "SHARP_NONPOINT_BOUND",
            "interval": {"lower": _fraction(lo), "upper": _fraction(hi)},
            "extremal_witnesses": {"lower": couplings[low_i], "upper": couplings[high_i]}})
    return answers


def ask_partial_repertoire_events(*, relation: PartiallyIdentifiedRepertoire,
                                  questions, **source):
    """Replay the existing finite-frame relation once, then answer a batch.

    Each event and conditioner is a union of the four existing disjoint
    configurations. No new I03, frame, respondent joint or coupling choice.
    Finite-frame endpoints are integer-compatible and attain the extrema.
    """
    plan = _event_questions(questions)
    fresh = replay_unobserved_overlap(relation=relation, **source)
    m = fresh.material()
    positive = m["state"] == "SHARP_PARTIAL_IDENTIFICATION_CONDITIONAL_ON_COMMON_FINITE_FRAME"
    couplings = tuple(m["countercouplings"].values()) if positive else ()
    return {"contract": "S04_PARTIAL_REPERTOIRE_EVENT_CONSTRAINTS@1",
            "relation_ref": fresh.ref.as_dict(), "state": m["state"],
            "grade": m.get("grade"), "hold_reason": m.get("hold_reason"),
            "answers": _event_constraint_answers(plan, couplings),
            "selected_coupling": None, "not_an_observed_joint_or_person": True}


# ============================================================================
# Order 9 (R18) T44 — complementary_binary_bounds & Independent Lattice Oracle
# ============================================================================

def _coerce_prob_interval_t44(val, name: str) -> tuple[Fraction, Fraction]:
    if isinstance(val, Fraction):
        lo, hi = val, val
    elif isinstance(val, tuple) and len(val) == 2 and all(isinstance(x, Fraction) for x in val):
        lo, hi = val
    else:
        raise PartialIdentificationError(f"{name} must be a Fraction or (Fraction, Fraction) interval")
    if lo < Fraction(0, 1) or hi > Fraction(1, 1) or lo > hi:
        raise PartialIdentificationError(f"{name} interval [{lo}, {hi}] outside [0, 1] or inverted")
    return lo, hi


def complementary_binary_bounds(
    p_a: Fraction | tuple[Fraction, Fraction],
    p_b: Fraction | tuple[Fraction, Fraction],
    *,
    covered_mass: Fraction = Fraction(1, 1),
    impossible_joint_upper_cap: Fraction | None = None,
    renormalize_uncovered_mass: bool = False,
) -> dict[str, Any]:
    """Sharp Fréchet & complementary binary bounds across 4 disjoint cells + Q018/Q020 conditionals (T44)."""
    if type(renormalize_uncovered_mass) is not bool or renormalize_uncovered_mass:
        raise PartialIdentificationError("T44 forbids uncovered-mass renormalization")
    if not isinstance(covered_mass, Fraction) or covered_mass <= Fraction(0, 1) or covered_mass > Fraction(1, 1):
        raise PartialIdentificationError("covered_mass must be a Fraction in (0, 1]")
    al, au = _coerce_prob_interval_t44(p_a, "p_a")
    bl, bu = _coerce_prob_interval_t44(p_b, "p_b")

    ab_lo = max(Fraction(0, 1), al + bl - Fraction(1, 1))
    ab_hi = min(au, bu)
    if impossible_joint_upper_cap is not None:
        if not isinstance(impossible_joint_upper_cap, Fraction):
            raise PartialIdentificationError("impossible_joint_upper_cap must be a Fraction")
        ab_hi = min(ab_hi, impossible_joint_upper_cap)
    if ab_lo > ab_hi:
        raise PartialIdentificationError(f"Impossible binary intersection: lower={ab_lo} > upper={ab_hi}")

    # Extreme vertices over the feasible convex polygon {(a, b, x): al<=a<=au, bl<=b<=bu, max(0,a+b-1)<=x<=min(a,b,cap)}
    cand_a = sorted({al, au})
    cand_b = sorted({bl, bu})
    vertices: list[dict[str, Fraction]] = []
    for a_v in cand_a:
        for b_v in cand_b:
            x_min = max(Fraction(0, 1), a_v + b_v - Fraction(1, 1))
            x_max = min(a_v, b_v)
            if impossible_joint_upper_cap is not None:
                x_max = min(x_max, impossible_joint_upper_cap)
            if x_min > x_max:
                continue
            for x_v in sorted({x_min, x_max}):
                vertices.append({
                    "A_AND_B": x_v,
                    "A_ONLY": a_v - x_v,
                    "B_ONLY": b_v - x_v,
                    "NEITHER": Fraction(1, 1) - a_v - b_v + x_v,
                })
    # Also include diagonal intersection vertices where a + b == 1 if inside [al, au] x [bl, bu]
    for a_v in cand_a:
        b_diag = Fraction(1, 1) - a_v
        if bl <= b_diag <= bu:
            x_max = min(a_v, b_diag)
            if impossible_joint_upper_cap is not None:
                x_max = min(x_max, impossible_joint_upper_cap)
            if Fraction(0, 1) <= x_max:
                for x_v in sorted({Fraction(0, 1), x_max}):
                    vertices.append({
                        "A_AND_B": x_v,
                        "A_ONLY": a_v - x_v,
                        "B_ONLY": b_diag - x_v,
                        "NEITHER": Fraction(1, 1) - a_v - b_diag + x_v,
                    })
    for b_v in cand_b:
        a_diag = Fraction(1, 1) - b_v
        if al <= a_diag <= au:
            x_max = min(a_diag, b_v)
            if impossible_joint_upper_cap is not None:
                x_max = min(x_max, impossible_joint_upper_cap)
            if Fraction(0, 1) <= x_max:
                for x_v in sorted({Fraction(0, 1), x_max}):
                    vertices.append({
                        "A_AND_B": x_v,
                        "A_ONLY": a_diag - x_v,
                        "B_ONLY": b_v - x_v,
                        "NEITHER": Fraction(1, 1) - a_diag - b_v + x_v,
                    })
    # Include a == b crease vertices of min(a, b), plus intersection (1/2, 1/2) with a + b == 1
    crease_vals = {al, au, bl, bu, Fraction(1, 2)}
    if impossible_joint_upper_cap is not None:
        crease_vals.add(impossible_joint_upper_cap)
        crease_vals.add((Fraction(1, 1) + impossible_joint_upper_cap) / Fraction(2, 1))
    for v_eq in sorted(crease_vals):
        if al <= v_eq <= au and bl <= v_eq <= bu:
            x_min = max(Fraction(0, 1), v_eq + v_eq - Fraction(1, 1))
            x_max = v_eq
            if impossible_joint_upper_cap is not None:
                x_max = min(x_max, impossible_joint_upper_cap)
            if x_min <= x_max:
                for x_v in sorted({x_min, x_max}):
                    vertices.append({
                        "A_AND_B": x_v,
                        "A_ONLY": v_eq - x_v,
                        "B_ONLY": v_eq - x_v,
                        "NEITHER": Fraction(1, 1) - v_eq - v_eq + x_v,
                    })

    if impossible_joint_upper_cap is not None:
        cap = impossible_joint_upper_cap
        # Include vertices where a = cap, b = cap, or a + b - 1 = cap
        for a_v in sorted({al, au, cap}):
            if not (al <= a_v <= au):
                continue
            for b_v in sorted({bl, bu, cap, Fraction(1, 1) + cap - a_v}):
                if not (bl <= b_v <= bu):
                    continue
                x_min = max(Fraction(0, 1), a_v + b_v - Fraction(1, 1))
                x_max = min(a_v, b_v, cap)
                if x_min <= x_max:
                    for x_v in sorted({x_min, x_max}):
                        vertices.append({
                            "A_AND_B": x_v,
                            "A_ONLY": a_v - x_v,
                            "B_ONLY": b_v - x_v,
                            "NEITHER": Fraction(1, 1) - a_v - b_v + x_v,
                        })

    if not vertices:
        raise PartialIdentificationError("No feasible 4-cell probability distribution exists")

    def _iv(lo_f: Fraction, hi_f: Fraction) -> dict[str, Any]:
        return {"lower": _fraction(lo_f), "upper": _fraction(hi_f)}

    uncovered = Fraction(1, 1) - covered_mass
    cell_bounds = {}
    for c in _EVENT_CELLS:
        vals = [v[c] for v in vertices]
        cell_bounds[c] = _iv(min(vals), max(vals))

    union_vals = [v["A_AND_B"] + v["A_ONLY"] + v["B_ONLY"] for v in vertices]
    disagree_vals = [v["A_ONLY"] + v["B_ONLY"] for v in vertices]

    def _cond_bounds(num_cells: tuple[str, ...], den_cells: tuple[str, ...]) -> dict[str, Any]:
        nums = [sum((v[c] for c in num_cells), Fraction(0, 1)) for v in vertices]
        dens = [sum((v[c] for c in den_cells), Fraction(0, 1)) for v in vertices]
        ratios = [Fraction(n, d) for n, d in zip(nums, dens) if d > Fraction(0, 1)]
        if not ratios:
            return {"defined": False, "may_be_undefined": True, "interval": None}
        return {
            "defined": True,
            "may_be_undefined": min(dens) == Fraction(0, 1),
            "interval": _iv(min(ratios), max(ratios)),
        }

    ab_min = min(v["A_AND_B"] for v in vertices)
    ab_max = max(v["A_AND_B"] for v in vertices)
    whole_ab = _iv(covered_mass * ab_min, covered_mass * ab_max + uncovered)

    return {
        "schema": "COMPLEMENTARY_BINARY_FRECHET_BOUNDS@1.0.0",
        "covered_mass": _fraction(covered_mass),
        "uncovered_mass": _fraction(uncovered),
        "uncovered_mass_renormalized": False,
        "covered_cells": cell_bounds,
        "covered_union_A_OR_B": _iv(min(union_vals), max(union_vals)),
        "covered_disagreement_A_XOR_B": _iv(min(disagree_vals), max(disagree_vals)),
        "covered_B_GIVEN_A": _cond_bounds(("A_AND_B",), ("A_AND_B", "A_ONLY")),
        "covered_A_GIVEN_B": _cond_bounds(("A_AND_B",), ("A_AND_B", "B_ONLY")),
        "covered_A_ONLY_GIVEN_DISAGREEMENT": _cond_bounds(("A_ONLY",), ("A_ONLY", "B_ONLY")),
        "whole_target_A_AND_B": whole_ab,
    }


def verify_complementary_binary_bounds_against_independent_table(
    p_a: Fraction | tuple[Fraction, Fraction],
    p_b: Fraction | tuple[Fraction, Fraction],
    *,
    grid_n: int = 10,
) -> dict[str, Any]:
    """Check complementary_binary_bounds against an independent 4-cell finite-lattice table (Q018/Q020 equivalents, T44)."""
    if type(grid_n) is not int or grid_n <= 0 or grid_n > 100:
        raise PartialIdentificationError("grid_n must be a positive int <= 100")
    al, au = _coerce_prob_interval_t44(p_a, "p_a")
    bl, bu = _coerce_prob_interval_t44(p_b, "p_b")
    analytic = complementary_binary_bounds(p_a, p_b)

    table: list[dict[str, Fraction]] = []
    for x in range(grid_n + 1):
        for y in range(grid_n - x + 1):
            a_share = Fraction(x + y, grid_n)
            if not (al <= a_share <= au):
                continue
            for z in range(grid_n - x - y + 1):
                b_share = Fraction(x + z, grid_n)
                if bl <= b_share <= bu:
                    table.append({
                        "A_AND_B": Fraction(x, grid_n),
                        "A_ONLY": Fraction(y, grid_n),
                        "B_ONLY": Fraction(z, grid_n),
                        "NEITHER": Fraction(grid_n - x - y - z, grid_n),
                    })
    if not table:
        raise PartialIdentificationError("Independent finite lattice has zero feasible points at grid_n")

    def _rat(d: Mapping[str, int]) -> Fraction:
        return Fraction(d["numerator"], d["denominator"])

    for c in _EVENT_CELLS:
        lo_t = min(r[c] for r in table)
        hi_t = max(r[c] for r in table)
        if (_rat(analytic["covered_cells"][c]["lower"]), _rat(analytic["covered_cells"][c]["upper"])) != (lo_t, hi_t):
            raise PartialIdentificationError(f"Lattice parity mismatch on cell {c}")

    u_lo = min(r["A_AND_B"] + r["A_ONLY"] + r["B_ONLY"] for r in table)
    u_hi = max(r["A_AND_B"] + r["A_ONLY"] + r["B_ONLY"] for r in table)
    if (_rat(analytic["covered_union_A_OR_B"]["lower"]), _rat(analytic["covered_union_A_OR_B"]["upper"])) != (u_lo, u_hi):
        raise PartialIdentificationError("Lattice parity mismatch on Q018/Q020 union A_OR_B")

    dis_ratios = [
        Fraction(r["A_ONLY"], r["A_ONLY"] + r["B_ONLY"])
        for r in table
        if (r["A_ONLY"] + r["B_ONLY"]) > Fraction(0, 1)
    ]
    if dis_ratios:
        c_iv = analytic["covered_A_ONLY_GIVEN_DISAGREEMENT"]["interval"]
        if (_rat(c_iv["lower"]), _rat(c_iv["upper"])) != (min(dis_ratios), max(dis_ratios)):
            raise PartialIdentificationError("Lattice parity mismatch on Q018/Q020 A_ONLY_GIVEN_DISAGREEMENT")

    return {
        "lattice_grid_n": grid_n,
        "feasible_table_size": len(table),
        "exact_parity_verified": True,
        "analytic_bounds": analytic,
    }


__all__ = [
    "CONTRACT", "BRIDGE_OPERATION", "BRIDGE_KIND", "GRADE",
    "PartialIdentificationError", "PartiallyIdentifiedRepertoire",
    "identify_unobserved_overlap", "replay_unobserved_overlap",
    "ask_partial_repertoire_configuration", "ask_partial_repertoire_events",
    "complementary_binary_bounds",
    "verify_complementary_binary_bounds_against_independent_table",
    "PROPOSAL_SAMPLEABILITY_CLASSIFICATIONS",
    "ProposalSampleabilitySupportEvidence",
    "evaluate_proposal_table_sampleability_bounds",
]

# ===========================================================================
# Order 11 (R22) T56 — Proposal Sampleability Table Support & Uncertainty Bounds
# ===========================================================================
from collections.abc import Mapping as _T56Mapping, Sequence as _T56Sequence
import json as _t56_json
import math as _t56_math
from types import MappingProxyType as _T56Proxy

PROPOSAL_SAMPLEABILITY_CLASSIFICATIONS: tuple[str, ...] = (
    "OBSERVED",
    "RARE_SUPPORTED",
    "BOUNDED_UNOBSERVED",
    "STRUCTURAL_CONTRADICTION",
    "DENIED",
    "UNRESOLVED",
)


def _t56_is_strict_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _t56_norm_token(v: Any, label: str) -> str:
    if type(v) is not str or not v.strip() or v != v.strip():
        raise PartialIdentificationError(f"{label} must be non-empty trimmed str")
    return v


def _t56_is_hex64(v: Any) -> bool:
    return type(v) is str and len(v) == 64 and all(c in "0123456789abcdef" for c in v)


def _t56_reduce_q(num: int, den: int, label: str) -> tuple[int, int]:
    if not _t56_is_strict_int(num) or not _t56_is_strict_int(den) or den <= 0:
        raise PartialIdentificationError(f"{label} requires strict int numerator and positive denominator")
    if num < 0 or num > den:
        raise PartialIdentificationError(f"{label} probability rational must lie in [0, 1]")
    g = _t56_math.gcd(num, den)
    return (num // g, den // g)


def _t56_reduce_pair(pair: Any, label: str) -> tuple[int, int]:
    if not isinstance(pair, (tuple, list)) or len(pair) != 2:
        raise PartialIdentificationError(f"{label} must be exact 2-element rational pair [num, den]")
    return _t56_reduce_q(pair[0], pair[1], label)


def _t56_no_float_deep(v: Any) -> None:
    if isinstance(v, float):
        raise PartialIdentificationError("float forbidden in T56 sampleability table")
    if isinstance(v, _T56Mapping):
        for k, sub in v.items():
            if type(k) is not str or not k.strip() or k != k.strip():
                raise PartialIdentificationError("mapping keys must be trimmed non-empty strings")
            _t56_no_float_deep(sub)
    elif isinstance(v, (list, tuple, set, frozenset)):
        for sub in v:
            _t56_no_float_deep(sub)


@dataclass(frozen=True)
class ProposalSampleabilitySupportEvidence:
    proposal_id: str
    context_ref: str
    classification: str
    observed_count: int | None
    denominator: int | None
    rare_threshold: int
    support_ratio_q: tuple[int, int] | None
    uncertainty_lower_q: tuple[int, int] | None
    uncertainty_upper_q: tuple[int, int] | None
    evidence_provenance_refs: tuple[str, ...]
    authority_digest: str | None
    reason_code: str
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        pid = _t56_norm_token(self.proposal_id, "proposal_id")
        if not _t56_is_hex64(self.context_ref):
            raise PartialIdentificationError("context_ref must be lowercase hex64")
        if self.classification not in PROPOSAL_SAMPLEABILITY_CLASSIFICATIONS:
            raise PartialIdentificationError(f"unknown T56 classification {self.classification!r}")
        if not _t56_is_strict_int(self.rare_threshold) or self.rare_threshold < 1:
            raise PartialIdentificationError("rare_threshold must be strict int >= 1")
        rc = _t56_norm_token(self.reason_code, "reason_code")
        if isinstance(self.evidence_provenance_refs, (str, bytes)) or not isinstance(self.evidence_provenance_refs, _T56Sequence):
            raise PartialIdentificationError("evidence_provenance_refs must be sequence of hex64")
        prov = tuple(self.evidence_provenance_refs)
        if any(not _t56_is_hex64(r) for r in prov) or len(set(prov)) != len(prov):
            raise PartialIdentificationError("evidence_provenance_refs must be unique lowercase hex64")
        object.__setattr__(self, "evidence_provenance_refs", prov)

        if self.authority_digest is not None and not _t56_is_hex64(self.authority_digest):
            raise PartialIdentificationError("authority_digest must be lowercase hex64 or None")

        sr = _t56_reduce_pair(self.support_ratio_q, "support_ratio_q") if self.support_ratio_q is not None else None
        lo = _t56_reduce_pair(self.uncertainty_lower_q, "uncertainty_lower_q") if self.uncertainty_lower_q is not None else None
        hi = _t56_reduce_pair(self.uncertainty_upper_q, "uncertainty_upper_q") if self.uncertainty_upper_q is not None else None
        object.__setattr__(self, "support_ratio_q", sr)
        object.__setattr__(self, "uncertainty_lower_q", lo)
        object.__setattr__(self, "uncertainty_upper_q", hi)

        if lo is not None and hi is not None and Fraction(lo[0], lo[1]) > Fraction(hi[0], hi[1]):
            raise PartialIdentificationError("uncertainty_lower_q exceeds uncertainty_upper_q")

        if self.classification in ("OBSERVED", "RARE_SUPPORTED", "BOUNDED_UNOBSERVED"):
            if not _t56_is_strict_int(self.observed_count) or not _t56_is_strict_int(self.denominator):
                raise PartialIdentificationError("supported/bounded classification requires int count and denominator")
            if self.denominator < 1 or self.observed_count < 0 or self.observed_count > self.denominator:
                raise PartialIdentificationError("invalid count/denominator bounds")
            if self.authority_digest is None or not prov:
                raise PartialIdentificationError("positive/bounded classification requires authority_digest and provenance")
            exp_sr = _t56_reduce_q(self.observed_count, self.denominator, "expected_support")
            if sr != exp_sr or lo is None or hi is None:
                raise PartialIdentificationError("support_ratio_q or uncertainty bounds missing/mismatched")
            if self.classification == "OBSERVED" and self.observed_count < self.rare_threshold:
                raise PartialIdentificationError("OBSERVED requires observed_count >= rare_threshold")
            if self.classification == "RARE_SUPPORTED" and not (0 < self.observed_count < self.rare_threshold):
                raise PartialIdentificationError("RARE_SUPPORTED requires 0 < observed_count < rare_threshold")
            if self.classification == "BOUNDED_UNOBSERVED":
                if self.observed_count != 0 or lo != (0, 1) or hi[0] <= 0:
                    raise PartialIdentificationError("BOUNDED_UNOBSERVED requires count==0, lower==0, positive upper bound")
        else:
            if sr is not None:
                raise PartialIdentificationError(f"{self.classification} cannot fabricate numeric support_ratio_q")

        expected_payload = {
            "schema": "S04_T56_PROPOSAL_SAMPLEABILITY_EVIDENCE@1.0.0",
            "proposal_id": pid,
            "context_ref": self.context_ref,
            "classification": self.classification,
            "observed_count": self.observed_count,
            "denominator": self.denominator,
            "rare_threshold": self.rare_threshold,
            "support_ratio_q": list(sr) if sr is not None else None,
            "uncertainty_lower_q": list(lo) if lo is not None else None,
            "uncertainty_upper_q": list(hi) if hi is not None else None,
            "evidence_provenance_refs": list(prov),
            "authority_digest": self.authority_digest,
            "reason_code": rc,
        }
        exp_json = _t56_json.dumps(expected_payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
        exp_hash = semantic_hash(expected_payload)
        if type(self.payload_json) is not str or self.payload_json != exp_json:
            raise PartialIdentificationError("ProposalSampleabilitySupportEvidence payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != exp_hash:
            raise PartialIdentificationError("ProposalSampleabilitySupportEvidence content_hash mismatch")


def evaluate_proposal_table_sampleability_bounds(
    *,
    proposal_id: str,
    context_ref: str,
    cell_counts: _T56Mapping[str, int] | None,
    target_cell_key: str,
    denominator: int | None,
    rare_threshold: int = 3,
    unobserved_upper_bound_q: tuple[int, int] | None = None,
    authority_granted: bool = True,
    authority_digest: str | None = None,
    search_timed_out: bool = False,
    evidence_provenance_refs: _T56Sequence[str] = (),
) -> ProposalSampleabilitySupportEvidence:
    """Evaluate finite-table proposal sampleability without turning zero count, timeout, or missing authority into impossibility."""
    pid = _t56_norm_token(proposal_id, "proposal_id")
    tkey = _t56_norm_token(target_cell_key, "target_cell_key")
    if not _t56_is_hex64(context_ref):
        raise PartialIdentificationError("context_ref must be lowercase hex64")
    if type(authority_granted) is not bool or type(search_timed_out) is not bool:
        raise PartialIdentificationError("authority_granted and search_timed_out must be strict bool")
    if not _t56_is_strict_int(rare_threshold) or rare_threshold < 1:
        raise PartialIdentificationError("rare_threshold must be strict int >= 1")
    if isinstance(evidence_provenance_refs, (str, bytes)) or not isinstance(evidence_provenance_refs, _T56Sequence):
        raise PartialIdentificationError("evidence_provenance_refs must be sequence")
    prov = tuple(sorted(set(evidence_provenance_refs)))
    if any(not _t56_is_hex64(r) for r in prov):
        raise PartialIdentificationError("evidence_provenance_refs must be lowercase hex64")

    def _emit(
        cls_name: str,
        obs_c: int | None,
        den_c: int | None,
        sr_q: tuple[int, int] | None,
        lo_q: tuple[int, int] | None,
        hi_q: tuple[int, int] | None,
        auth_d: str | None,
        reason: str,
    ) -> ProposalSampleabilitySupportEvidence:
        pay = {
            "schema": "S04_T56_PROPOSAL_SAMPLEABILITY_EVIDENCE@1.0.0",
            "proposal_id": pid,
            "context_ref": context_ref,
            "classification": cls_name,
            "observed_count": obs_c,
            "denominator": den_c,
            "rare_threshold": rare_threshold,
            "support_ratio_q": list(sr_q) if sr_q is not None else None,
            "uncertainty_lower_q": list(lo_q) if lo_q is not None else None,
            "uncertainty_upper_q": list(hi_q) if hi_q is not None else None,
            "evidence_provenance_refs": list(prov),
            "authority_digest": auth_d,
            "reason_code": reason,
        }
        return ProposalSampleabilitySupportEvidence(
            proposal_id=pid,
            context_ref=context_ref,
            classification=cls_name,
            observed_count=obs_c,
            denominator=den_c,
            rare_threshold=rare_threshold,
            support_ratio_q=sr_q,
            uncertainty_lower_q=lo_q,
            uncertainty_upper_q=hi_q,
            evidence_provenance_refs=prov,
            authority_digest=auth_d,
            reason_code=reason,
            payload_json=_t56_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False),
            content_hash=semantic_hash(pay),
        )

    if not authority_granted or authority_digest is None:
        if authority_digest is not None and not _t56_is_hex64(authority_digest):
            raise PartialIdentificationError("authority_digest must be lowercase hex64")
        return _emit("DENIED", None, None, None, None, None, None, "MISSING_OR_DENIED_SAMPLEABILITY_AUTHORITY")

    if not _t56_is_hex64(authority_digest):
        raise PartialIdentificationError("authority_digest must be lowercase hex64")

    if search_timed_out:
        return _emit("UNRESOLVED", None, None, None, None, None, authority_digest, "SEARCH_TIMEOUT_NOT_IMPOSSIBILITY")

    if cell_counts is None or denominator is None or denominator == 0 or not prov:
        if denominator is not None and (not _t56_is_strict_int(denominator) or denominator < 0):
            raise PartialIdentificationError("denominator must be non-negative strict int")
        return _emit("UNRESOLVED", None, None, None, None, None, authority_digest, "MISSING_FRAME_OR_ZERO_DENOMINATOR")

    if not isinstance(cell_counts, _T56Mapping):
        raise PartialIdentificationError("cell_counts must be Mapping")
    _t56_no_float_deep(cell_counts)
    if not _t56_is_strict_int(denominator) or denominator < 1:
        raise PartialIdentificationError("denominator must be strict int >= 1")

    copied_counts: dict[str, int] = {}
    total_obs = 0
    for ck, cv in cell_counts.items():
        k_clean = _t56_norm_token(ck, "cell_key")
        if not _t56_is_strict_int(cv) or cv < 0:
            raise PartialIdentificationError(f"cell count for {k_clean!r} must be non-negative strict int")
        copied_counts[k_clean] = cv
        total_obs += cv
    if total_obs > denominator:
        raise PartialIdentificationError("sum of cell_counts exceeds finite denominator")

    count = copied_counts.get(tkey, 0)
    unallocated = denominator - total_obs
    sr = _t56_reduce_q(count, denominator, "support_ratio")
    lo = _t56_reduce_q(count, denominator, "uncertainty_lower")
    default_hi_num = min(denominator, max(count + unallocated, count + 1 if count == 0 else count))
    if unobserved_upper_bound_q is not None:
        hi = _t56_reduce_pair(unobserved_upper_bound_q, "unobserved_upper_bound_q")
        if Fraction(hi[0], hi[1]) < Fraction(lo[0], lo[1]):
            raise PartialIdentificationError("unobserved_upper_bound_q below observed lower bound")
    else:
        hi = _t56_reduce_q(default_hi_num, denominator, "uncertainty_upper")

    if count >= rare_threshold:
        return _emit("OBSERVED", count, denominator, sr, lo, hi, authority_digest, "FINITE_TABLE_OBSERVED_ABOVE_RARE_FLOOR")
    if count > 0:
        return _emit("RARE_SUPPORTED", count, denominator, sr, lo, hi, authority_digest, "FINITE_TABLE_RARE_POSITIVE_SUPPORT")
    if hi[0] == 0:
        hi = _t56_reduce_q(1, denominator + 1, "laplace_finite_zero_upper_bound")
    return _emit("BOUNDED_UNOBSERVED", 0, denominator, (0, 1), (0, 1), hi, authority_digest, "FINITE_SAMPLE_ZERO_NOT_IMPOSSIBILITY")
