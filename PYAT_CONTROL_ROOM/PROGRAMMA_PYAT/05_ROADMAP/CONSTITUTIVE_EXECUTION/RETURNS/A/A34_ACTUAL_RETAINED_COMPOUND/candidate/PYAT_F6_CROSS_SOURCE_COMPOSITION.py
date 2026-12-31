"""Production F6 engine: relations across heterogeneous sources & versioned N9 serving (§7, AC-14, PP26-22, GAP-030..033).

Composes existing production owners without pooling samples, fabricating respondent links,
selecting an arbitrary coupling, or collapsing identification bounds with sampling uncertainty:
- `rawlsing_next.pre553_source_relations` (`SourceRelationResolver`, `guard_sample_pooling`, `guard_estimand_composition`)
- `rawlsing_next.pre553_s04_partially_identified_repertoire` (`identify_unobserved_overlap`, `ask_partial_repertoire_events`)
- `rawlsing_next.pre553_s04_uncertain_repertoire` (`identify_uncertain_unobserved_overlap`, `ask_uncertain_repertoire_events`)
- `mastra.families` (`Basis`, `Event`, `Bound`, `Range`, `identify`, `Inconsistent`, `Held`, `match`)
- `UNIVERSAL_ALIGNMENT` (`U05` coordinate/frame mapping & unmapped coordinate holds)
- `UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION` (`U07` correspondence grading)
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from fractions import Fraction as F
from typing import Any, Callable, Mapping, Sequence

from mastra.families import Basis, Bound, Event, Held, Inconsistent, identify, match
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from rawlsing_next.pre553_empirical_objects import AuthorityRef, ExactRef, canonical_json, semantic_hash
from rawlsing_next.pre553_s04_observed_research import S04ObservedKnowledge
from rawlsing_next.pre553_s04_partially_identified_repertoire import (
    PartialIdentificationError,
    _marginal as _verify_s04_unary_marginal,
    ask_partial_repertoire_events,
    identify_unobserved_overlap,
)
from rawlsing_next.pre553_s04_uncertain_repertoire import (
    ask_uncertain_repertoire_events,
    identify_uncertain_unobserved_overlap,
)
from rawlsing_next.pre553_source_relations import SourceRelationError, guard_sample_pooling


VALID_CORRESPONDENCE_GRADES: frozenset[str] = frozenset({
    "EXACT",
    "NARROWER",
    "BROADER",
    "RELATED",
    "UNKNOWN",
    "REFUSED",
})


class F6CompositionError(ValueError):
    """Fail-closed error for forbidden F6 pooling, respondent fabrication, or contradictory constraints."""


class F6ContradictoryConstraintsError(F6CompositionError):
    """Raised when jointly observed constraints admit no common probability law (mastra.families.Inconsistent)."""


_BLIND_TARGET_PREFIXES: tuple[str, ...] = (
    "AC-01", "AC-02", "AC-03", "AC-04", "AC-05",
    "AC-06", "AC-07", "AC-08", "AC-09", "AC-10",
    "AC-11", "AC-12", "AC-13", "AC-14", "AC-15",
    "H-CE1", "H-CE2", "H-CE3", "H-CE4", "H-CE5",
)


def _require_f6_source_token(val: Any, error_code: str) -> str:
    if (
        type(val) is not str
        or not (0 < len(val) <= 128)
        or val != val.strip()
        or "\n" in val
        or "\r" in val
        or val.startswith(("/", "file://", "http://", "https://", ".."))
        or any(blind in val.upper() for blind in _BLIND_TARGET_PREFIXES)
    ):
        raise F6CompositionError(error_code)
    return val


def _frac_dict(val: F) -> dict[str, int]:
    return {"numerator": val.numerator, "denominator": val.denominator}


def _interval_dict(lo: F, hi: F) -> dict[str, dict[str, int]]:
    if lo > hi:
        raise F6CompositionError(f"IMPOSSIBLE_F6_INTERVAL:{lo}>{hi}")
    return {"lower": _frac_dict(lo), "upper": _frac_dict(hi)}


def _coerce_prob(value: F | int | tuple[int, int], label: str) -> F:
    if isinstance(value, bool):
        raise F6CompositionError(f"{label}_BOOL_NOT_RATIONAL_PROBABILITY")
    if isinstance(value, tuple) and len(value) == 2:
        if isinstance(value[0], bool) or isinstance(value[1], bool) or not isinstance(value[0], int) or not isinstance(value[1], int):
            raise F6CompositionError(f"{label}_EXACT_RATIONAL_PROBABILITY_REQUIRED")
        out = F(value[0], value[1])
    elif type(value) in (F, int):
        out = F(value)
    else:
        raise F6CompositionError(f"{label}_EXACT_RATIONAL_PROBABILITY_REQUIRED")
    if not (F(0) <= out <= F(1)):
        raise F6CompositionError(f"{label}_OUT_OF_PROBABILITY_BOUNDS:{out}")
    return out


@dataclass(frozen=True)
class F6IssuedSamplingInterval:
    """Design- and selection-calibrated parameter interval (distinct from Fréchet identification interval)."""
    lower: F
    upper: F
    error_probability_upper: F
    design_method: str
    authority_warrant: str

    def __post_init__(self) -> None:
        if any(isinstance(x, bool) or type(x) not in (F, int) for x in (self.lower, self.upper, self.error_probability_upper)):
            raise F6CompositionError("INVALID_ISSUED_SAMPLING_INTERVAL")
        if not (F(0) <= self.lower <= self.upper <= F(1)):
            raise F6CompositionError("INVALID_ISSUED_SAMPLING_INTERVAL")
        if not (F(0) <= self.error_probability_upper < F(1)):
            raise F6CompositionError("INVALID_SAMPLING_ERROR_ALPHA")
        if not self.design_method.strip() or not self.authority_warrant.strip():
            raise F6CompositionError("SAMPLING_INTERVAL_METHOD_AND_WARRANT_REQUIRED")


@dataclass(frozen=True)
class F6SourceContribution:
    """One independently qualified source contribution with preserved release, frame, risk, and exclusions."""
    source_id: str
    survey: str
    proposition_name: str
    release_ref: ExactRef
    source_universe_ref: ExactRef
    target_population: str
    territory_iso3: str
    period: str
    unit: str
    frame_description: str
    eligible_raw_n: int
    event_raw_n: int
    correspondence_grade: str = "EXACT"
    correspondence_owner: str = "HARMONIZER_AND_SOURCE_RELATION_ISSUER"
    correspondence_warrant: str = ""
    target_stratum_share: F = F(1, 1)
    exclusions: tuple[str, ...] = ()
    ancestry_fingerprint: str = ""
    temporal_mapped: bool = True
    context_mapped: bool = True
    weight_status: str = "UNWEIGHTED_SAMPLE_DESCRIPTIVE_OR_ISSUED_DESIGN_INTERVAL"
    sampling_interval: F6IssuedSamplingInterval | None = None
    s04_observation: S04ObservedKnowledge | None = None
    s04_positive_cell: Any = None
    is_active: Callable[[], bool] = field(default=lambda: True, compare=False)

    def __post_init__(self) -> None:
        if (
            type(self.survey) is not str
            or type(self.proposition_name) is not str
            or not self.survey.strip()
            or not self.proposition_name.strip()
        ):
            raise F6CompositionError("F6_SOURCE_IDENTITY_REQUIRED")
        _require_f6_source_token(self.source_id, "F6_SOURCE_IDENTITY_REQUIRED")
        if self.correspondence_grade not in VALID_CORRESPONDENCE_GRADES:
            raise F6CompositionError(f"INVALID_CORRESPONDENCE_GRADE:{self.correspondence_grade}")
        if type(self.eligible_raw_n) is not int or self.eligible_raw_n <= 0:
            raise F6CompositionError("F6_POSITIVE_ELIGIBLE_DENOMINATOR_REQUIRED")
        if (
            type(self.ancestry_fingerprint) is not str
            or self.ancestry_fingerprint != self.ancestry_fingerprint.strip()
            or "\n" in self.ancestry_fingerprint
            or "\r" in self.ancestry_fingerprint
        ):
            raise F6CompositionError("F6_INVALID_ANCESTRY_FINGERPRINT")
        if type(self.event_raw_n) is not int or not (0 <= self.event_raw_n <= self.eligible_raw_n):
            raise F6CompositionError("F6_EVENT_COUNT_OUT_OF_RANGE")
        if isinstance(self.target_stratum_share, bool) or not (F(0) < self.target_stratum_share <= F(1)):
            raise F6CompositionError("F6_INVALID_TARGET_STRATUM_SHARE")
        if self.s04_observation is not None:
            try:
                s04_info, _ = _verify_s04_unary_marginal(
                    self.s04_observation,
                    positive_cell=self.s04_positive_cell,
                    label=self.source_id,
                )
            except PartialIdentificationError as exc:
                raise F6CompositionError(f"S04_OBSERVATION_MISMATCH:{exc}") from exc
            if (
                s04_info["eligible_raw_n"] != self.eligible_raw_n
                or s04_info["event_raw_n"] != self.event_raw_n
                or ExactRef(**s04_info["release_ref"]) != self.release_ref
                or ExactRef(**s04_info["source_universe_ref"]) != self.source_universe_ref
            ):
                raise F6CompositionError(
                    f"S04_OBSERVATION_MISMATCH:{self.source_id}:"
                    f"declared=({self.event_raw_n}/{self.eligible_raw_n})!="
                    f"sealed=({s04_info['event_raw_n']}/{s04_info['eligible_raw_n']})"
                )
        else:
            if not self.correspondence_warrant or not self.correspondence_warrant.strip():
                raise F6CompositionError(f"F6_UNSEALED_CONTRIBUTION_REQUIRES_WARRANT:{self.source_id}")

    @property
    def evidence_seal_grade(self) -> str:
        return (
            "S04_CRYPTOGRAPHICALLY_SEALED"
            if self.s04_observation is not None
            else "UNSEALED_DECLARED_PREMISE__NOT_S04_OBSERVED"
        )

    @property
    def raw_marginal(self) -> F:
        return F(self.event_raw_n, self.eligible_raw_n)

    def summary_dict(self) -> dict[str, Any]:
        return {
            "source_id": self.source_id,
            "evidence_seal_grade": self.evidence_seal_grade,
            "survey": self.survey,
            # Carry the producer value through the composition hash. Empty means unspecified.
            "ancestry_fingerprint": self.ancestry_fingerprint,
            "proposition_name": self.proposition_name,
            "release_ref": self.release_ref.as_dict(),
            "source_universe_ref": self.source_universe_ref.as_dict(),
            "target_population": self.target_population,
            "territory_iso3": self.territory_iso3,
            "period": self.period,
            "unit": self.unit,
            "frame_description": self.frame_description,
            "eligible_raw_n": self.eligible_raw_n,
            "event_raw_n": self.event_raw_n,
            "raw_marginal": _frac_dict(self.raw_marginal),
            "correspondence_grade": self.correspondence_grade,
            "correspondence_owner": self.correspondence_owner,
            "correspondence_warrant": self.correspondence_warrant,
            "target_stratum_share": _frac_dict(self.target_stratum_share),
            "exclusions": list(self.exclusions),
            "weight_status": self.weight_status,
            "sampling_interval": (
                None if self.sampling_interval is None else {
                    "lower": _frac_dict(self.sampling_interval.lower),
                    "upper": _frac_dict(self.sampling_interval.upper),
                    "error_probability_upper": _frac_dict(self.sampling_interval.error_probability_upper),
                    "design_method": self.sampling_interval.design_method,
                    "authority_warrant": self.sampling_interval.authority_warrant,
                }
            ),
        }


@dataclass(frozen=True)
class F6AdditionalConstraint:
    """An independently observed joint or conditional probability constraint on the common target."""
    source_id: str
    event_axes: tuple[str, ...]
    event_cells: tuple[tuple[int, ...], ...]
    lower: F
    upper: F
    given_axes: tuple[str, ...] = ()
    given_cells: tuple[tuple[int, ...], ...] = ()
    warrant: str = ""

    def __post_init__(self) -> None:
        _require_f6_source_token(self.source_id, "ADDITIONAL_CONSTRAINT_SOURCE_AND_WARRANT_REQUIRED")
        if type(self.warrant) is not str or not self.warrant.strip():
            raise F6CompositionError("ADDITIONAL_CONSTRAINT_SOURCE_AND_WARRANT_REQUIRED")
        if not (F(0) <= self.lower <= self.upper <= F(1)):
            raise F6CompositionError("ADDITIONAL_CONSTRAINT_INVALID_PROBABILITY_RANGE")


@dataclass(frozen=True)
class _CompositionReceipt:
    core_hash: str
    ancestry: tuple[str, str]
    constraints: tuple[tuple[str, str], ...]
    premises: tuple[str, ...]


# Issued only after successful composition. This is a process-local producer
# boundary. A detached wire digest alone does not establish derivation.
_issued_compositions: dict[tuple[str, str], _CompositionReceipt] = {}


def _composition_core_hash(composition: Mapping[str, Any], ancestry: tuple[str, str]) -> str:
    # Optional N9 decorations on plain unconstrained records may add distinct
    # valid ancestry tags, never invalid, duplicate, or producer_ref-altering ones.
    decorations = {"composition_hash", "producer_ref", "additional_assumptions",
                   "sources", "source_contributions", "source_a", "source_b"}
    core = {k: v for k, v in composition.items() if k not in decorations}
    has_producer_ref = "producer_ref" in composition
    observed_ancestry: list[str] = []
    for key, original in zip(("left_source", "right_source"), ancestry):
        if not isinstance(core.get(key), Mapping):
            raise F6CompositionError("F6_NATIVE_SOURCE_REQUIRED")
        row = dict(core[key])
        _require_f6_source_token(row.get("source_id"), "F6_SOURCE_IDENTITY_REQUIRED")
        fp = row.get("ancestry_fingerprint", "")
        if type(fp) is not str or fp != fp.strip() or "\n" in fp or "\r" in fp:
            raise F6CompositionError("F6_INVALID_ANCESTRY_FINGERPRINT")
        if (has_producer_ref or original) and fp != original:
            raise F6CompositionError("F6_PRODUCER_ANCESTRY_MISMATCH")
        observed_ancestry.append(fp)
        row["ancestry_fingerprint"] = original
        core[key] = row
    if observed_ancestry[0] and observed_ancestry[0] == observed_ancestry[1]:
        raise F6CompositionError(f"DUPLICATE_SOURCE_ANCESTRY_NOT_INDEPENDENT:{observed_ancestry[0]}")
    return semantic_hash(core)


def _lookup_issued_composition(composition: Mapping[str, Any]) -> tuple[_CompositionReceipt, set[str]]:
    assumptions = composition.get("additional_assumptions", ())
    if not isinstance(assumptions, (list, tuple)):
        raise F6CompositionError("F6_INVALID_ADDITIONAL_ASSUMPTIONS")
    sources: set[str] = set()
    structured: list[tuple[str, str]] = []
    premises: list[str] = []
    legacy = False
    for entry in assumptions:
        if type(entry) is str:
            if not entry.strip().startswith("ADDITIONAL_CONSTRAINT"):
                premises.append(entry)
                continue
            # Earlier compositions used a three-field string with no escaping.
            parts = entry.split(":")
            if len(parts) != 3 or parts[0] != "ADDITIONAL_CONSTRAINT":
                raise F6CompositionError("F6_AMBIGUOUS_LEGACY_CONSTRAINT_SOURCE")
            _, source_id, warrant = parts
            legacy = True
        elif (isinstance(entry, Mapping) and set(entry) == {"kind", "source_id", "warrant"}
              and entry["kind"] == "ADDITIONAL_CONSTRAINT"):
            source_id, warrant = entry["source_id"], entry["warrant"]
        else:
            raise F6CompositionError("F6_INVALID_CONSTRAINT_RECORD")
        _require_f6_source_token(source_id, "F6_INVALID_CONSTRAINT_SOURCE_OR_WARRANT")
        if type(warrant) is not str or not warrant.strip():
            raise F6CompositionError("F6_INVALID_CONSTRAINT_SOURCE_OR_WARRANT")
        sources.add(source_id)
        if not isinstance(entry, str):
            structured.append((source_id, warrant))
    ref = composition.get("producer_ref")
    if "producer_ref" not in composition:
        # Plain records keep their existing wire bytes. Only a successful
        # unconstrained composition can populate this separate namespace.
        key = ("plain", _composition_core_hash(composition, ("", "")))
    elif type(ref) is str:
        key = ("derived", ref)
    else:
        raise F6CompositionError("F6_INVALID_PRODUCER_REFERENCE")
    issued = _issued_compositions.get(key)
    if issued is None or _composition_core_hash(composition, issued.ancestry) != issued.core_hash:
        raise F6CompositionError("F6_UNKNOWN_OR_MISMATCHED_PRODUCER_RECEIPT")
    # A legacy-only annotation may add a dependency, never erase one. A
    # structured submission must preserve the producer's actual declarations.
    if not (legacy and not structured and not premises):
        if tuple(structured) != issued.constraints or tuple(premises) != issued.premises:
            raise F6CompositionError("F6_ISSUED_ASSUMPTIONS_MISMATCH")
    sources.update(sid for sid, _ in issued.constraints)
    return issued, sources


def f6_constraint_source_ids(composition: Mapping[str, Any]) -> set[str]:
    """Recover exact additional source IDs. Never guess where a legacy field ends."""
    return _lookup_issued_composition(composition)[1]


def refuse_fictitious_pair_or_individual_assignment(request_kind: str) -> None:
    """AC-14 hard guard against fictitious respondent pairs and assigning national averages to individuals."""
    norm = request_kind.strip().upper()
    if norm in {
        "FICTITIOUS_RESPONDENT_PAIR",
        "SYNTHETIC_RESPONDENT_JOIN",
        "INDIVIDUAL_ASSIGNMENT_FROM_NATIONAL_AVERAGE",
        "POOL_INDEPENDENT_SURVEY_SAMPLES",
    }:
        raise F6CompositionError(f"AC14_FORBIDDEN_CROSS_SOURCE_INFERENCE:{norm}")


def compose_f6_heterogeneous_sources(
    left: F6SourceContribution,
    right: F6SourceContribution,
    *,
    target_construct: str,
    common_target_population: str,
    common_territory_iso3: str,
    common_period: str,
    common_unit: str,
    common_target_warrant: str | None,
    covered_subprobability: F = F(1, 1),
    stratum_overlap_state: str = "COMMON_COVERED_STRATUM_NO_RESPONDENT_LINKAGE",
    additional_domains: Mapping[str, Sequence[int]] | None = None,
    additional_constraints: Sequence[F6AdditionalConstraint] = (),
    attempt_sample_pooling: bool = False,
    attempt_fictitious_respondent_pair: bool = False,
    attempt_individual_average_assignment: bool = False,
    source_relation_resolver: Any | None = None,
    s04_authority_registry: AuthorityRegistry | None = None,
    s04_common_frame_authority: AuthorityRef | None = None,
    s04_left_interval_authority: AuthorityRef | None = None,
    s04_right_interval_authority: AuthorityRef | None = None,
    s04_common_population_authority: AuthorityRef | None = None,
) -> dict[str, Any]:
    """Compose two heterogeneous sources under F6 partial-identification laws (§7, AC-14)."""
    if attempt_sample_pooling:
        if source_relation_resolver is not None:
            try:
                guard_sample_pooling(
                    source_relation_resolver,
                    left.source_universe_ref,
                    right.source_universe_ref,
                )
            except SourceRelationError as exc:
                raise F6CompositionError(f"SAMPLE_POOLING_FORBIDDEN:{exc}") from exc
        raise F6CompositionError("SAMPLE_POOLING_FORBIDDEN:NO_SOURCE_POOLING")
    if attempt_fictitious_respondent_pair:
        refuse_fictitious_pair_or_individual_assignment("FICTITIOUS_RESPONDENT_PAIR")
    if attempt_individual_average_assignment:
        refuse_fictitious_pair_or_individual_assignment("INDIVIDUAL_ASSIGNMENT_FROM_NATIONAL_AVERAGE")

    if left.source_id == right.source_id:
        raise F6CompositionError("F6_DUPLICATE_SOURCE_ID")
    # Relabeling an already represented source does not supply independent content.
    if (left.release_ref.content_hash == right.release_ref.content_hash
            or left.source_universe_ref.content_hash == right.source_universe_ref.content_hash):
        raise F6CompositionError("SAME_SOURCE_UNIVERSE_MUST_USE_NATIVE_C11_RESPONDENT_JOINT")

    if (
        left.ancestry_fingerprint
        and right.ancestry_fingerprint
        and left.ancestry_fingerprint == right.ancestry_fingerprint
    ):
        raise F6CompositionError(
            f"DUPLICATE_SOURCE_ANCESTRY_NOT_INDEPENDENT:{left.ancestry_fingerprint}"
        )

    cov = _coerce_prob(covered_subprobability, "COVERED_SUBPROBABILITY")
    uncovered = F(1, 1) - cov

    base_bundle = {
        "schema": "PYAT_F6_HETEROGENEOUS_SOURCE_COMPOSITION@1",
        "target_construct": target_construct,
        "requested_common_target": {
            "population": common_target_population,
            "territory_iso3": common_territory_iso3,
            "period": common_period,
            "unit": common_unit,
        },
        "left_source": left.summary_dict(),
        "right_source": right.summary_dict(),
        "covered_subprobability": _frac_dict(cov),
        "uncovered_target_mass": _frac_dict(uncovered),
        "stratum_overlap_state": stratum_overlap_state,
        "exclusions_union": sorted(set(left.exclusions) | set(right.exclusions)),
        "sample_pooling_state": "NO_SOURCE_POOLING",
        "respondent_linkage": "NONE_FABRICATED",
        "individual_average_assignment": "FORBIDDEN",
        "selected_coupling": None,
    }

    if not left.temporal_mapped or not right.temporal_mapped:
        return {
            **base_bundle,
            "state": "HELD_UNMAPPED_COORDINATES",
            "synthesis_mode": "SIDE_BY_SIDE_SOURCE_SPECIFIC_CONTRAST",
            "hold_reasons": ["TEMPORAL_UNMAPPED"],
            "identification_bounds": None,
            "sampling_parameter_bounds": None,
        }
    if not left.context_mapped or not right.context_mapped:
        return {
            **base_bundle,
            "state": "HELD_UNMAPPED_COORDINATES",
            "synthesis_mode": "SIDE_BY_SIDE_SOURCE_SPECIFIC_CONTRAST",
            "hold_reasons": ["CONTEXT_UNMAPPED"],
            "identification_bounds": None,
            "sampling_parameter_bounds": None,
        }

    refusal_reasons: list[str] = []
    if not common_target_warrant or not common_target_warrant.strip():
        refusal_reasons.append("MISSING_COMMON_TARGET_WARRANT")
    for role_lbl, src in (("LEFT", left), ("RIGHT", right)):
        if src.correspondence_grade == "REFUSED":
            refusal_reasons.append(f"{role_lbl}_CORRESPONDENCE_REFUSED")
        elif src.correspondence_grade == "UNKNOWN":
            refusal_reasons.append(f"{role_lbl}_CORRESPONDENCE_UNKNOWN")
        elif src.correspondence_grade == "RELATED":
            refusal_reasons.append(f"{role_lbl}_CORRESPONDENCE_RELATED_ONLY_NO_COMMON_EVENT_IDENTIFICATION")
        if src.target_population != common_target_population:
            refusal_reasons.append(f"{role_lbl}_INCOMPATIBLE_POPULATION_FRAME:{src.target_population}!={common_target_population}")
        if src.territory_iso3.upper() != common_territory_iso3.upper():
            refusal_reasons.append(f"{role_lbl}_INCOMPATIBLE_TERRITORY:{src.territory_iso3}!={common_territory_iso3}")
        if src.period != common_period:
            refusal_reasons.append(f"{role_lbl}_INCOMPATIBLE_PERIOD:{src.period}!={common_period}")
        if src.unit != common_unit:
            refusal_reasons.append(f"{role_lbl}_INCOMPATIBLE_UNIT:{src.unit}!={common_unit}")
    if cov <= F(0):
        refusal_reasons.append("ZERO_COVERED_TARGET_SUBPROBABILITY")

    if refusal_reasons:
        return {
            **base_bundle,
            "state": "REFUSED_COMMON_TARGET_BOUNDS__SIDE_BY_SIDE_ONLY",
            "synthesis_mode": "SIDE_BY_SIDE_SOURCE_SPECIFIC_CONTRAST",
            "hold_reasons": refusal_reasons,
            "identification_bounds": None,
            "sampling_parameter_bounds": None,
        }

    ax_a = "A"
    ax_b = "B"
    domains: dict[str, Sequence[int]] = {ax_a: (0, 1), ax_b: (0, 1)}
    if additional_domains:
        for k, dom in additional_domains.items():
            if k in {ax_a, ax_b}:
                raise F6CompositionError(f"RESERVED_F6_AXIS_NAME:{k}")
            domains[k] = tuple(dom)

    basis = Basis(
        target=f"{common_territory_iso3}:{common_target_population}:{target_construct}",
        time=common_period,
        measure=common_unit,
        alignment="F6_NONPOOLED_WARRANTED_COMMON_STRATUM",
    )

    p = left.raw_marginal
    q = right.raw_marginal
    mastra_bounds: list[Bound] = []

    for axis_name, src, marg in ((ax_a, left, p), (ax_b, right, q)):
        if src.correspondence_grade == "EXACT":
            lo_m, hi_m = marg, marg
        elif src.correspondence_grade == "NARROWER":
            lo_m, hi_m = marg, F(1, 1)
        elif src.correspondence_grade == "BROADER":
            lo_m, hi_m = F(0, 1), marg
        else:
            raise F6CompositionError(f"UNHANDLED_GRADE:{src.correspondence_grade}")
        mastra_bounds.append(
            Bound(basis=basis, source=src.source_id, event=match(**{axis_name: 1}), lo=lo_m, hi=hi_m)
        )

    additional_constraints = tuple(additional_constraints)
    for ac in additional_constraints:
        ev = Event(ac.event_axes, frozenset(ac.event_cells))
        gv = Event(ac.given_axes, frozenset(ac.given_cells)) if ac.given_axes else match()
        mastra_bounds.append(
            Bound(basis=basis, source=ac.source_id, event=ev, lo=ac.lower, hi=ac.upper, given=gv)
        )

    try:
        r_ab = identify(domains, basis, mastra_bounds, match(A=1, B=1))
        r_a_only = identify(domains, basis, mastra_bounds, match(A=1, B=0))
        r_b_only = identify(domains, basis, mastra_bounds, match(A=0, B=1))
        r_neither = identify(domains, basis, mastra_bounds, match(A=0, B=0))
        r_b_given_a = identify(domains, basis, mastra_bounds, match(B=1), given=match(A=1))
        r_a_given_b = identify(domains, basis, mastra_bounds, match(A=1), given=match(B=1))
    except Inconsistent as exc:
        raise F6ContradictoryConstraintsError(f"F6_NO_COMMON_PROBABILITY_LAW:{exc}") from exc
    except Held as exc:
        return {
            **base_bundle,
            "state": "HELD_SOLVER_BUDGET_OR_UNKNOWN",
            "synthesis_mode": "NONPOOLED_PARTIAL_IDENTIFICATION_HELD",
            "hold_reasons": [str(exc)],
            "identification_bounds": None,
            "sampling_parameter_bounds": None,
        }

    if r_ab.lower is None or r_ab.upper is None:
        raise F6CompositionError("F6_JOINT_BOUNDS_REQUIRED")
    whole_target_ab_lo = cov * r_ab.lower
    whole_target_ab_hi = cov * r_ab.upper + uncovered

    if cov == F(1, 1):
        wt_b_given_a = r_b_given_a
        wt_a_given_b = r_a_given_b
    else:
        cov_axis = "_F6_COVERED_STRATUM"
        if cov_axis in domains:
            raise F6CompositionError(f"RESERVED_F6_AXIS_NAME:{cov_axis}")
        wt_domains: dict[str, Sequence[int]] = {cov_axis: (0, 1), **domains}
        wt_bounds: list[Bound] = [
            Bound(basis=basis, source="F6_COVERED_STRATUM_MASS", event=match(**{cov_axis: 1}), lo=cov, hi=cov)
        ]
        for b in mastra_bounds:
            if not b.given.axes:
                cond_ev = match(**{cov_axis: 1})
            else:
                cond_ev = Event(
                    (cov_axis, *b.given.axes),
                    frozenset((1, *cell) for cell in b.given.cells),
                )
            wt_bounds.append(
                Bound(basis=basis, source=b.source, event=b.event, lo=b.lo, hi=b.hi, given=cond_ev)
            )
        wt_b_given_a = identify(wt_domains, basis, wt_bounds, match(B=1), given=match(A=1))
        wt_a_given_b = identify(wt_domains, basis, wt_bounds, match(A=1), given=match(B=1))

    id_bounds = {
        "covered_stratum_A_AND_B": _interval_dict(r_ab.lower, r_ab.upper),
        "covered_stratum_A_ONLY": _interval_dict(r_a_only.lower, r_a_only.upper),
        "covered_stratum_B_ONLY": _interval_dict(r_b_only.lower, r_b_only.upper),
        "covered_stratum_NEITHER": _interval_dict(r_neither.lower, r_neither.upper),
        "covered_stratum_B_GIVEN_A": (
            None if r_b_given_a.lower is None else _interval_dict(r_b_given_a.lower, r_b_given_a.upper)
        ),
        "covered_stratum_A_GIVEN_B": (
            None if r_a_given_b.lower is None else _interval_dict(r_a_given_b.lower, r_a_given_b.upper)
        ),
        "whole_target_A_AND_B_including_uncovered_mass": _interval_dict(whole_target_ab_lo, whole_target_ab_hi),
        "whole_target_B_GIVEN_A_including_uncovered_mass": (
            None if wt_b_given_a.lower is None else _interval_dict(wt_b_given_a.lower, wt_b_given_a.upper)
        ),
        "whole_target_A_GIVEN_B_including_uncovered_mass": (
            None if wt_a_given_b.lower is None else _interval_dict(wt_a_given_b.lower, wt_a_given_b.upper)
        ),
        "point_identified": (r_ab.lower == r_ab.upper and uncovered == F(0)),
        "b_given_a_may_be_undefined": r_b_given_a.may_be_undefined,
        "a_given_b_may_be_undefined": r_a_given_b.may_be_undefined,
        "whole_target_b_given_a_may_be_undefined": wt_b_given_a.may_be_undefined,
        "whole_target_a_given_b_may_be_undefined": wt_a_given_b.may_be_undefined,
    }

    sampling_bounds: dict[str, Any] | None = None
    if left.sampling_interval is not None and right.sampling_interval is not None:
        al, au, alpha = (
            left.sampling_interval.lower,
            left.sampling_interval.upper,
            left.sampling_interval.error_probability_upper,
        )
        bl, bu, beta = (
            right.sampling_interval.lower,
            right.sampling_interval.upper,
            right.sampling_interval.error_probability_upper,
        )
        s_lo = max(F(0), al + bl - F(1))
        s_hi = min(au, bu)
        sim_cov = max(F(0), F(1) - alpha - beta)
        sampling_bounds = {
            "A_AND_B_parameter_interval": _interval_dict(s_lo, s_hi),
            "simultaneous_coverage_lower_bound": _frac_dict(sim_cov),
            "coverage_rule": "BOOLE_UNION_BOUND_SEPARATE_FROM_IDENTIFICATION_POLYTOPE",
        }

    any_s04_auth_arg = any(
        x is not None
        for x in (
            s04_authority_registry,
            s04_common_frame_authority,
            s04_left_interval_authority,
            s04_right_interval_authority,
            s04_common_population_authority,
        )
    )
    if any_s04_auth_arg and (left.s04_observation is None or right.s04_observation is None or s04_authority_registry is None):
        raise F6CompositionError("PARTIAL_OR_UNSEALED_S04_AUTHORITY_BINDING_FORBIDDEN")
    any_unc_auth = any(
        x is not None for x in (s04_left_interval_authority, s04_right_interval_authority, s04_common_population_authority)
    )
    if any_unc_auth and not all(
        x is not None for x in (s04_left_interval_authority, s04_right_interval_authority, s04_common_population_authority)
    ):
        raise F6CompositionError("INCOMPLETE_S04_UNCERTAIN_INTERVAL_AUTHORITY_BINDING")

    s04_verification: dict[str, Any] = {"s04_partial_ref": None, "s04_uncertain_ref": None}
    if (
        left.s04_observation is not None
        and right.s04_observation is not None
        and s04_authority_registry is not None
        and s04_common_frame_authority is not None
    ):
        part_rep = identify_unobserved_overlap(
            left=left.s04_observation,
            right=right.s04_observation,
            left_event_cell=left.s04_positive_cell,
            right_event_cell=right.s04_positive_cell,
            authority_registry=s04_authority_registry,
            common_frame_authority_ref=s04_common_frame_authority,
        )
        ev_ans = ask_partial_repertoire_events(
            relation=part_rep,
            questions=((("A_AND_B",), ("A_AND_B", "A_ONLY")),),
            left=left.s04_observation,
            right=right.s04_observation,
            left_event_cell=left.s04_positive_cell,
            right_event_cell=right.s04_positive_cell,
            authority_registry=s04_authority_registry,
            common_frame_authority_ref=s04_common_frame_authority,
        )
        s04_verification["s04_partial_ref"] = part_rep.ref.as_dict()
        s04_verification["s04_partial_b_given_a"] = ev_ans["answers"][0]["interval"]

    if (
        left.s04_observation is not None
        and right.s04_observation is not None
        and s04_authority_registry is not None
        and s04_left_interval_authority is not None
        and s04_right_interval_authority is not None
        and s04_common_population_authority is not None
    ):
        unc_rep = identify_uncertain_unobserved_overlap(
            left=left.s04_observation,
            right=right.s04_observation,
            left_event_cell=left.s04_positive_cell,
            right_event_cell=right.s04_positive_cell,
            registry=s04_authority_registry,
            left_interval_authority=s04_left_interval_authority,
            right_interval_authority=s04_right_interval_authority,
            common_population_authority=s04_common_population_authority,
        )
        ev_unc = ask_uncertain_repertoire_events(
            relation=unc_rep,
            questions=((("A_AND_B",), ("A_AND_B", "A_ONLY")),),
            left=left.s04_observation,
            right=right.s04_observation,
            left_event_cell=left.s04_positive_cell,
            right_event_cell=right.s04_positive_cell,
            registry=s04_authority_registry,
            left_interval_authority=s04_left_interval_authority,
            right_interval_authority=s04_right_interval_authority,
            common_population_authority=s04_common_population_authority,
        )
        s04_verification["s04_uncertain_ref"] = unc_rep.ref.as_dict()
        s04_verification["s04_uncertain_b_given_a"] = ev_unc["answers"][0]["interval"]

    synthesis_mode = (
        "NONPOOLED_SHARP_PARTIAL_IDENTIFICATION"
        if left.correspondence_grade == "EXACT" and right.correspondence_grade == "EXACT"
        else "NONPOOLED_DIRECTIONAL_CONTAINMENT_BOUNDS"
    )
    seal_grade = (
        "S04_CRYPTOGRAPHICALLY_SEALED"
        if (left.s04_observation is not None and right.s04_observation is not None)
        else "UNSEALED_DECLARED_PREMISE__NOT_S04_OBSERVED"
    )
    payload = {
        **base_bundle,
        "state": "PERMITTED_NONPOOLED_PARTIAL_IDENTIFICATION",
        "evidence_seal_grade": seal_grade,
        "synthesis_mode": synthesis_mode,
        "common_target_warrant": common_target_warrant.strip(),
        "additional_assumptions": [
            "NO_INDIVIDUAL_RESPONDENT_MATCHING",
            "COMMON_TARGET_STRATUM_CORRESPONDENCE_WARRANTED_BY_OWNER",
            *(
                ["UNCOVERED_TARGET_MASS_BOUNDED_WORST_CASE_0_TO_1"]
                if uncovered > 0 else []
            ),
            *({"kind": "ADDITIONAL_CONSTRAINT", "source_id": c.source_id, "warrant": c.warrant}
              for c in additional_constraints),
        ],
        "hold_reasons": [],
        "identification_bounds": id_bounds,
        "sampling_parameter_bounds": sampling_bounds,
        "s04_reader_verification": s04_verification,
    }
    ancestry = (left.ancestry_fingerprint, right.ancestry_fingerprint)
    receipt = _CompositionReceipt(
        _composition_core_hash(payload, ancestry), ancestry,
        tuple((c.source_id, c.warrant) for c in additional_constraints),
        tuple(x for x in payload["additional_assumptions"] if isinstance(x, str)),
    )
    if additional_constraints or any(ancestry):
        producer_ref = semantic_hash({
            "result": payload,
            "domains": {k: list(v) for k, v in domains.items()},
            "constraints": [{
                "source_id": c.source_id, "warrant": c.warrant,
                "event_axes": list(c.event_axes), "event_cells": [list(row) for row in c.event_cells],
                "given_axes": list(c.given_axes), "given_cells": [list(row) for row in c.given_cells],
                "lower": _frac_dict(c.lower), "upper": _frac_dict(c.upper),
            } for c in additional_constraints],
        })
        _issued_compositions[("derived", producer_ref)] = receipt
        payload["producer_ref"] = producer_ref
    else:
        _issued_compositions[("plain", receipt.core_hash)] = receipt
    return {**payload, "composition_hash": semantic_hash(payload)}


def f6_source_interval(
    source: Any, target: Mapping[str, Any], label: str,
) -> tuple[F, F]:
    """Check target and count consistency before using any contributor."""
    if not isinstance(source, Mapping):
        raise F6CompositionError(f"F6_SOURCE_MAPPING_REQUIRED:{label}")
    _require_f6_source_token(source.get("source_id"), f"F6_INVALID_SOURCE_ID:{label}")
    for src_key, target_key in (("territory_iso3", "territory_iso3"), ("period", "period"),
                                ("unit", "unit"), ("target_population", "population")):
        if not target.get(target_key) or source.get(src_key) != target[target_key]:
            raise F6CompositionError(f"F6_SOURCE_SCOPE_MISMATCH:{label}:{src_key}")
    eligible, events = source.get("eligible_raw_n"), source.get("event_raw_n")
    if type(eligible) is not int or eligible <= 0 or type(events) is not int or not 0 <= events <= eligible:
        raise F6CompositionError(f"F6_INVALID_SOURCE_COUNTS:{label}")
    mass = F(events, eligible)
    raw = source.get("raw_marginal")
    if (not isinstance(raw, Mapping) or type(raw.get("numerator")) is not int
            or type(raw.get("denominator")) is not int or raw["denominator"] <= 0):
        raise F6CompositionError(f"F6_INVALID_RATIONAL_DICT:{label}.raw_marginal")
    if F(raw["numerator"], raw["denominator"]) != mass:
        raise F6CompositionError(f"F6_SOURCE_MARGINAL_DRIFT:{label}")
    grade = source.get("correspondence_grade")
    if grade not in ("EXACT", "BROADER", "NARROWER"):
        raise F6CompositionError(f"F6_SOURCE_GRADE:{label}")
    return (F(0) if grade == "BROADER" else mass, F(1) if grade == "NARROWER" else mass)


def validated_f6_contributors(
    composition: Mapping[str, Any], target: Mapping[str, Any],
) -> tuple[tuple[str, ExactRef], ...]:
    """Return native and supplementary dependencies, counting exact aliases once."""
    native = (composition["left_source"], composition["right_source"])
    for alias, source in zip(("source_a", "source_b"), native):
        if alias in composition:
            row = composition[alias]
            if not isinstance(row, Mapping) or canonical_json(row) != canonical_json(source):
                raise F6CompositionError(f"F6_CONFLICTING_NATIVE_ALIAS:{alias}")

    sources = list(native)
    for key in ("sources", "source_contributions"):
        rows = composition.get(key, ())
        if not isinstance(rows, (list, tuple)):
            raise F6CompositionError(f"F6_SOURCE_LIST_REQUIRED:{key}")
        for index, row in enumerate(rows):
            f6_source_interval(row, target, f"{key}[{index}]")
            sources.append(row)

    # Use the same validated ExactRef for equality, withdrawal keys and
    # publication. Raw input spelling is not an independent release identity.
    identities: list[tuple[str, ExactRef]] = []
    ids: set[str] = set()
    releases: set[str] = set()
    universes: set[str] = set()
    ancestry: set[str] = set()
    for source in sources:
        sid = source["source_id"]
        if sid in ids:
            raise F6CompositionError("F6_DUPLICATE_SOURCE_ID")
        ids.add(sid)
        for key, seen in (("release_ref", releases), ("source_universe_ref", universes)):
            try:
                ref = ExactRef(**source.get(key, {}))
            except (TypeError, ValueError) as exc:
                raise F6CompositionError(f"F6_INVALID_SOURCE_REF:{key}") from exc
            if ref.content_hash in seen:
                raise F6CompositionError(f"F6_DUPLICATE_SOURCE_REF:{key}")
            seen.add(ref.content_hash)
            if key == "release_ref":
                identities.append((sid, ref))
        fp = source.get("ancestry_fingerprint", "")
        if type(fp) is not str or fp != fp.strip() or "\n" in fp or "\r" in fp:
            raise F6CompositionError("F6_INVALID_ANCESTRY_FINGERPRINT")
        if fp:
            if fp in ancestry:
                raise F6CompositionError("F6_DUPLICATE_SOURCE_ANCESTRY")
            ancestry.add(fp)
    return tuple(identities)


@dataclass(frozen=True)
class _CatalogEdition:
    field_id: str
    snapshot: str
    dependencies: tuple[str, ...]
    summaries: str
    release_keys: tuple[tuple[str, str], ...]
    activity: tuple[tuple[str, str, Callable[[], bool]], ...]


class F6VersionedN9FieldCatalog:
    """Versioned N9 receiver for source-indexed composed F6 fields (§7.5, GAP-033)."""

    def __init__(
        self, *, upstream_withdrawals: set[str] | None = None,
        withdraw_shared: Callable[[str], Any] | None = None,
    ) -> None:
        self._upstream_withdrawals = upstream_withdrawals
        self._withdraw_shared = withdraw_shared
        self._editions: list[_CatalogEdition] = []
        self._withdrawn_sources: set[str] = set()
        self._invalidated_fields: set[str] = set()
        self._inactive_releases: set[tuple[str, str]] = set()

    def _refresh_invalidation_latches(self) -> None:
        # Services sharing a wire store may withdraw a source between catalog calls.
        if self._upstream_withdrawals is not None:
            self._withdrawn_sources.update(self._upstream_withdrawals)
        # A later edition can report retirement of a release used by an earlier
        # field. Finish observing the whole catalog before deciding any field.
        for ed in self._editions:
            for sid, rel_hash, active in ed.activity:
                key = (sid, rel_hash)
                if key not in self._inactive_releases and not active():
                    self._inactive_releases.add(key)

        latest_by_field: dict[str, _CatalogEdition] = {}
        for ed in self._editions:
            latest_by_field[ed.field_id] = ed
        for fid, latest in latest_by_field.items():
            if self._unavailable_sources(latest):
                self._invalidated_fields.add(fid)

    def _unavailable_sources(self, edition: _CatalogEdition) -> set[str]:
        unavailable = self._withdrawn_sources.intersection(edition.dependencies)
        unavailable.update(sid for sid, rel in edition.release_keys if (sid, rel) in self._inactive_releases)
        return unavailable

    def publish_composed_field(
        self,
        *,
        field_id: str,
        left: F6SourceContribution,
        right: F6SourceContribution,
        composed_bundle: Mapping[str, Any],
        clock_as_of: str,
        allow_unsealed_premises: bool = False,
    ) -> dict[str, Any]:
        composed_bundle = json.loads(canonical_json(dict(composed_bundle)))
        if type(field_id) is not str or not field_id or field_id != field_id.strip():
            raise F6CompositionError("N9_FIELD_ID_REQUIRED")
        if composed_bundle.get("state") != "PERMITTED_NONPOOLED_PARTIAL_IDENTIFICATION":
            raise F6CompositionError("ONLY_PERMITTED_F6_COMPOSITIONS_MAY_PUBLISH_AS_COMPOSED_N9_FIELD")
        if type(clock_as_of) is not str or not clock_as_of or clock_as_of != clock_as_of.strip():
            raise F6CompositionError("N9_CLOCK_AS_OF_REQUIRED")
        if not allow_unsealed_premises:
            if (
                left.s04_observation is None
                or right.s04_observation is None
                or composed_bundle.get("evidence_seal_grade") != "S04_CRYPTOGRAPHICALLY_SEALED"
            ):
                raise F6CompositionError("PRODUCTION_N9_REQUIRES_S04_SEALED_OBSERVATIONS")

        recomputed_hash = semantic_hash({k: v for k, v in composed_bundle.items() if k != "composition_hash"})
        if (
            composed_bundle.get("composition_hash") != recomputed_hash
            or canonical_json(composed_bundle.get("left_source")) != canonical_json(left.summary_dict())
            or canonical_json(composed_bundle.get("right_source")) != canonical_json(right.summary_dict())
        ):
            raise F6CompositionError("COMPOSED_BUNDLE_HASH_OR_SOURCE_MISMATCH")

        issued, constraint_sources = _lookup_issued_composition(composed_bundle)
        if issued.ancestry != (left.ancestry_fingerprint, right.ancestry_fingerprint):
            raise F6CompositionError("F6_PRODUCER_ANCESTRY_MISMATCH")
        sources = validated_f6_contributors(composed_bundle, composed_bundle["requested_common_target"])
        release_keys = tuple((sid, ref.content_hash) for sid, ref in sources)
        auxiliary = (constraint_sources | {sid for sid, _ in release_keys}) - {left.source_id, right.source_id}
        self._refresh_invalidation_latches()
        if auxiliary & self._withdrawn_sources:
            raise F6CompositionError("WITHDRAWN_ADDITIONAL_SOURCE_CANNOT_PUBLISH_TO_N9")
        if field_id in self._invalidated_fields:
            raise F6CompositionError(f"CANNOT_SILENTLY_REPLACE_WITHDRAWN_SOURCE_ON_INVALIDATED_N9_FIELD:{field_id}")
        for src in (left, right):
            rel_key = (src.source_id, src.release_ref.content_hash)
            is_live = src.is_active()
            if not is_live:
                self._inactive_releases.add(rel_key)
            if src.source_id in self._withdrawn_sources or rel_key in self._inactive_releases or not is_live:
                raise F6CompositionError(f"WITHDRAWN_OR_INACTIVE_SOURCE_CANNOT_PUBLISH_TO_N9:{src.source_id}")

        for key in release_keys[2:]:
            if key in self._inactive_releases:
                raise F6CompositionError(f"WITHDRAWN_OR_INACTIVE_SOURCE_CANNOT_PUBLISH_TO_N9:{key[0]}")

        version = len(self._editions) + 1
        record = {
            "schema": "PYAT_N9_VERSIONED_F6_COMPOSED_FIELD@1",
            "field_id": field_id,
            "version": version,
            "clock_as_of": clock_as_of,
            "source_dependencies": [left.source_id, right.source_id, *sorted(auxiliary)],
            "release_dependencies": [ref.as_dict() for _, ref in sources],
            "covered_subprobability": composed_bundle["covered_subprobability"],
            "uncovered_target_mass": composed_bundle["uncovered_target_mass"],
            "warrant": composed_bundle["common_target_warrant"],
            "identification_bounds": composed_bundle["identification_bounds"],
            "sampling_parameter_bounds": composed_bundle["sampling_parameter_bounds"],
            "composition_hash": composed_bundle["composition_hash"],
        }
        record["n9_edition_hash"] = semantic_hash(record)
        edition = _CatalogEdition(
            field_id, canonical_json(record), tuple(record["source_dependencies"]),
            canonical_json({left.source_id: composed_bundle["left_source"],
                            right.source_id: composed_bundle["right_source"]}),
            release_keys,
            (
                (left.source_id, left.release_ref.content_hash, left.is_active),
                (right.source_id, right.release_ref.content_hash, right.is_active),
            ),
        )
        self._editions.append(edition)
        return json.loads(edition.snapshot)

    def withdraw_source(self, source_id: str, *, reason: str) -> dict[str, Any]:
        if type(reason) is not str or not reason.strip():
            raise F6CompositionError("WITHDRAWAL_SOURCE_AND_REASON_REQUIRED")
        _require_f6_source_token(source_id, "WITHDRAWAL_SOURCE_AND_REASON_REQUIRED")
        # An attached catalog and all services on its wire store share
        # withdrawal authority. A standalone catalog has no upstream effects.
        if self._withdraw_shared is not None:
            self._withdraw_shared(source_id)
        self._withdrawn_sources.add(source_id)
        self._refresh_invalidation_latches()
        return {
            "withdrawn_source_id": source_id,
            "reason": reason,
            "active_withdrawn_set": sorted(self._withdrawn_sources),
            "fabricated_replacement": None,
        }

    def read_for_n9_consumer(
        self,
        field_id: str,
        *,
        joint_decision_threshold: F = F(1, 4),
    ) -> dict[str, Any]:
        matching = [e for e in self._editions if e.field_id == field_id]
        if not matching:
            raise F6CompositionError(f"N9_F6_FIELD_NOT_FOUND:{field_id}")
        self._refresh_invalidation_latches()
        edition = matching[-1]
        latest = json.loads(edition.snapshot)
        if semantic_hash({k: v for k, v in latest.items() if k != "n9_edition_hash"}) != latest["n9_edition_hash"]:
            raise F6CompositionError("N9_EDITION_HASH_MISMATCH")
        deps = edition.dependencies
        unavailable = self._unavailable_sources(edition)
        inactive = [sid for sid in deps if sid in unavailable]
        surviving = [sid for sid in deps if sid not in inactive]

        if inactive:
            summaries = json.loads(edition.summaries)
            preserved = {sid: summaries[sid] for sid in surviving if sid in summaries}
            return {
                "field_id": field_id,
                "version": latest["version"],
                "state": "INVALIDATED_COMPOSED_JOINT__SURVIVING_SOURCE_PRESERVED",
                "invalidated_by_withdrawn_sources": inactive,
                "surviving_sources": preserved,
                "fabricated_replacement": None,
                "composed_joint_bounds": None,
                "consumer_decision": "LOSS_OF_CROSS_SOURCE_SUPPORT__CANNOT_EVALUATE_JOINT_THRESHOLD",
            }

        ab = latest["identification_bounds"]["whole_target_A_AND_B_including_uncovered_mass"]
        lo = F(ab["lower"]["numerator"], ab["lower"]["denominator"])
        hi = F(ab["upper"]["numerator"], ab["upper"]["denominator"])
        thresh = _coerce_prob(joint_decision_threshold, "JOINT_DECISION_THRESHOLD")
        if lo >= thresh:
            decision = "ROBUST_YES_ABOVE_THRESHOLD"
        elif hi < thresh:
            decision = "ROBUST_NO_BELOW_THRESHOLD"
        else:
            decision = "DISCRIMINATING_JOINT_EVIDENCE_NEEDED"

        return {
            "field_id": field_id,
            "version": latest["version"],
            "n9_edition_hash": latest["n9_edition_hash"],
            "state": "ACTIVE_VERSIONED_F6_COMPOSED_FIELD",
            "clock_as_of": latest["clock_as_of"],
            "covered_subprobability": latest["covered_subprobability"],
            "uncovered_target_mass": latest["uncovered_target_mass"],
            "composed_joint_bounds": ab,
            "b_given_a_bounds": latest["identification_bounds"].get(
                "whole_target_B_GIVEN_A_including_uncovered_mass",
                latest["identification_bounds"]["covered_stratum_B_GIVEN_A"],
            ),
            "covered_stratum_b_given_a_bounds": latest["identification_bounds"]["covered_stratum_B_GIVEN_A"],
            "sampling_parameter_bounds": latest["sampling_parameter_bounds"],
            "consumer_threshold": _frac_dict(thresh),
            "consumer_decision": decision,
            "fabricated_replacement": None,
        }


# ============================================================================
# Order 9 (R18) T44 & T45 — Qualified Independent F6 Composition & Custody
# ============================================================================

from types import MappingProxyType as _F6MappingProxyType
from rawlsing_next.pre553_s04_partially_identified_repertoire import (
    complementary_binary_bounds,
    verify_complementary_binary_bounds_against_independent_table,
)
from rawlsing_next.pre553_source_relations import (
    F6TransportAndQSMDecisionReceipt,
    SourceRelationError as _F6SourceRelationError,
    guard_f6_qsm_estimand_and_transport,
)


@dataclass(frozen=True)
class F6QualifiedIndependentCompositionReceipt:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.payload_json) is not str or not self.payload_json:
            raise F6CompositionError("F6_RECEIPT_PAYLOAD_REQUIRED")
        if type(self.content_hash) is not str or len(self.content_hash) != 64:
            raise F6CompositionError("F6_RECEIPT_HASH_REQUIRED")
        parsed = json.loads(self.payload_json)
        if canonical_json(parsed) != self.payload_json or semantic_hash(parsed) != self.content_hash:
            raise F6CompositionError("F6_QUALIFIED_RECEIPT_HASH_MISMATCH")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            "F6_QUALIFIED_COMPOSITION_RECEIPT",
            f"urn:pyat:f6:qualified-composition:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> Mapping[str, Any]:
        return _F6MappingProxyType(json.loads(self.payload_json))


def compose_qualified_independent_f6_inputs(
    left: F6SourceContribution,
    right: F6SourceContribution,
    *,
    target_construct: str,
    common_target_population: str,
    common_territory_iso3: str,
    common_period: str,
    common_unit: str,
    common_target_warrant: str | None,
    qsm_decision: Mapping[str, Any],
    estimand_decision: Mapping[str, Any],
    transport_decision: Mapping[str, Any],
    requested_inference_scope: str,
    covered_subprobability: F = F(1, 1),
    additional_constraints: Sequence[F6AdditionalConstraint] = (),
    i07_use_authority_ref: AuthorityRef | None = None,
    renormalize_uncovered_mass: bool = False,
    attempt_sample_pooling: bool = False,
    attempt_fictitious_respondent_pair: bool = False,
) -> F6QualifiedIndependentCompositionReceipt:
    """Bind distinct releases, universes, nonblank ancestry, QSM/estimand/transport & carry uncertainty separately (T44)."""
    if type(left) is not F6SourceContribution or type(right) is not F6SourceContribution:
        raise F6CompositionError("F6_REQUIRES_EXACT_SOURCE_CONTRIBUTIONS")
    if type(renormalize_uncovered_mass) is not bool or renormalize_uncovered_mass:
        raise F6CompositionError("F6_UNCOVERED_MASS_RENORMALIZATION_FORBIDDEN")

    # Require nonblank distinct ancestry fingerprints so relabeled duplicate content cannot pass
    left_anc = (left.ancestry_fingerprint or "").strip()
    right_anc = (right.ancestry_fingerprint or "").strip()
    if not left_anc or not right_anc:
        raise F6CompositionError("F6_NONBLANK_ANCESTRY_REQUIRED_ON_BOTH_SOURCES")
    if left_anc == right_anc:
        raise F6CompositionError(f"DUPLICATE_SOURCE_ANCESTRY_NOT_INDEPENDENT:{left_anc}")
    if left.raw_marginal == right.raw_marginal and left.proposition_name == right.proposition_name and left.survey == right.survey:
        raise F6CompositionError("F6_DUPLICATE_CONTENT_UNDER_NEW_LABELS_FORBIDDEN")

    try:
        transport_guard: F6TransportAndQSMDecisionReceipt = guard_f6_qsm_estimand_and_transport(
            left_universe_ref=left.source_universe_ref,
            right_universe_ref=right.source_universe_ref,
            qsm_decision=qsm_decision,
            estimand_decision=estimand_decision,
            transport_decision=transport_decision,
            requested_inference_scope=requested_inference_scope,
            i07_use_authority_ref=i07_use_authority_ref,
        )
    except _F6SourceRelationError as exc:
        raise F6CompositionError(f"F6_QSM_ESTIMAND_OR_TRANSPORT_REFUSED:{exc}") from exc

    composed = compose_f6_heterogeneous_sources(
        left,
        right,
        target_construct=target_construct,
        common_target_population=common_target_population,
        common_territory_iso3=common_territory_iso3,
        common_period=common_period,
        common_unit=common_unit,
        common_target_warrant=common_target_warrant,
        covered_subprobability=covered_subprobability,
        additional_constraints=additional_constraints,
        attempt_sample_pooling=attempt_sample_pooling,
        attempt_fictitious_respondent_pair=attempt_fictitious_respondent_pair,
    )

    comp_binary: dict[str, Any] | None = None
    if composed["state"] == "PERMITTED_NONPOOLED_PARTIAL_IDENTIFICATION":
        l_iv = f6_source_interval(composed["left_source"], composed["requested_common_target"], "LEFT")
        r_iv = f6_source_interval(composed["right_source"], composed["requested_common_target"], "RIGHT")
        comp_binary = complementary_binary_bounds(
            l_iv,
            r_iv,
            covered_mass=_coerce_prob(covered_subprobability, "COVERED_SUBPROBABILITY"),
            renormalize_uncovered_mass=False,
        )

    doc = {
        "schema": "PYAT_F6_QUALIFIED_INDEPENDENT_COMPOSITION@1.0.0",
        "state": composed["state"],
        "common_territory_iso3": common_territory_iso3.strip().upper(),
        "left_ancestry_fingerprint": left_anc,
        "right_ancestry_fingerprint": right_anc,
        "transport_and_qsm_guard_ref": transport_guard.ref.as_dict(),
        "certified_transport_scope": transport_guard.material()["certified_transport_scope"],
        "uncovered_target_mass": composed["uncovered_target_mass"],
        "uncovered_mass_renormalized": False,
        "source_disagreement_bounds": None if comp_binary is None else comp_binary["covered_disagreement_A_XOR_B"],
        "frechet_bounds": composed["identification_bounds"],
        "complementary_binary_bounds": comp_binary,
        "sampling_uncertainty_separated": composed["sampling_parameter_bounds"],
        "i07_use_authority_separated": {
            "carried_separately_from_bounds": True,
            "i07_use_authority_ref": (
                None if i07_use_authority_ref is None else i07_use_authority_ref.as_dict()
            ),
        },
        "composition": composed,
    }
    return F6QualifiedIndependentCompositionReceipt(canonical_json(doc), semantic_hash(doc))


@dataclass(frozen=True)
class F6ContentAddressedCustodyReceipt:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.payload_json) is not str or not self.payload_json:
            raise F6CompositionError("F6_CUSTODY_PAYLOAD_REQUIRED")
        if type(self.content_hash) is not str or len(self.content_hash) != 64:
            raise F6CompositionError("F6_CUSTODY_HASH_REQUIRED")
        parsed = json.loads(self.payload_json)
        if canonical_json(parsed) != self.payload_json or semantic_hash(parsed) != self.content_hash:
            raise F6CompositionError("F6_CUSTODY_HASH_INTEGRITY_MISMATCH")

    def material(self) -> Mapping[str, Any]:
        return _F6MappingProxyType(json.loads(self.payload_json))


def _f6_custody_lineage_digest(comp_mat: Mapping[str, Any]) -> str:
    raw_c = comp_mat["composition"]
    return semantic_hash({
        "left_source_id": raw_c["left_source"]["source_id"],
        "right_source_id": raw_c["right_source"]["source_id"],
        "left_release_hash": raw_c["left_source"]["release_ref"]["content_hash"],
        "right_release_hash": raw_c["right_source"]["release_ref"]["content_hash"],
        "left_universe_hash": raw_c["left_source"]["source_universe_ref"]["content_hash"],
        "right_universe_hash": raw_c["right_source"]["source_universe_ref"]["content_hash"],
        "left_ancestry": comp_mat["left_ancestry_fingerprint"],
        "right_ancestry": comp_mat["right_ancestry_fingerprint"],
        "frechet_bounds": comp_mat["frechet_bounds"],
    })


def mint_f6_reuse_custody_receipt(
    *,
    qualified_composition: F6QualifiedIndependentCompositionReceipt,
    trusted_issuer_id: str,
    authority_epoch: int,
    cut_id: str,
    parent_grant_refs: Sequence[str],
    withdrawn_source_ids: Sequence[str] = (),
) -> F6ContentAddressedCustodyReceipt:
    """Mint a content-addressed F6 reuse-without-regeneration custody receipt bound to issuer, epoch, parents & cut (T45)."""
    if type(qualified_composition) is not F6QualifiedIndependentCompositionReceipt:
        raise F6CompositionError("F6_CUSTODY_REQUIRES_QUALIFIED_COMPOSITION_RECEIPT")
    mat = qualified_composition.material()
    if mat["state"] != "PERMITTED_NONPOOLED_PARTIAL_IDENTIFICATION":
        raise F6CompositionError(f"F6_CUSTODY_REQUIRES_POSITIVE_PARTIAL_ID_STATE:{mat['state']}")
    issuer = _require_f6_source_token(trusted_issuer_id, "trusted_issuer_id")
    if type(authority_epoch) is not int or authority_epoch <= 0:
        raise F6CompositionError("F6_CUSTODY_POSITIVE_INT_EPOCH_REQUIRED")
    cut_tok = _require_f6_source_token(cut_id, "cut_id")
    if isinstance(parent_grant_refs, (str, bytes)) or not isinstance(parent_grant_refs, Sequence) or len(parent_grant_refs) < 2:
        raise F6CompositionError("F6_CUSTODY_REQUIRES_AT_LEAST_TWO_PARENT_GRANT_REFS")
    grants = sorted({_require_f6_source_token(g, "parent_grant_ref") for g in parent_grant_refs})
    if len(grants) < 2:
        raise F6CompositionError("F6_CUSTODY_REQUIRES_TWO_DISTINCT_PARENT_GRANTS")

    raw_c = mat["composition"]
    issued_rcpt, _ = _lookup_issued_composition(raw_c)
    left_sid = raw_c["left_source"]["source_id"]
    right_sid = raw_c["right_source"]["source_id"]
    withdrawn = {str(x).strip() for x in withdrawn_source_ids if str(x).strip()}
    if left_sid in withdrawn or right_sid in withdrawn:
        raise F6CompositionError("F6_CUSTODY_CANNOT_MINT_WITH_WITHDRAWN_PARENT_SOURCE")

    lineage_hash = _f6_custody_lineage_digest(mat)
    doc = {
        "schema": "PYAT_F6_REUSE_WITHOUT_REGENERATION_CUSTODY_RECEIPT@1.0.0",
        "qualified_composition_hash": qualified_composition.content_hash,
        "composition_core_hash": issued_rcpt.core_hash,
        "producer_ref": raw_c.get("producer_ref"),
        "issued_constraints": [list(pair) for pair in issued_rcpt.constraints],
        "issued_premises": list(issued_rcpt.premises),
        "lineage_digest": lineage_hash,
        "trusted_issuer_id": issuer,
        "authority_epoch": authority_epoch,
        "cut_id": cut_tok,
        "common_territory_iso3": mat["common_territory_iso3"],
        "parent_source_ids": [left_sid, right_sid],
        "parent_release_hashes": [
            raw_c["left_source"]["release_ref"]["content_hash"],
            raw_c["right_source"]["release_ref"]["content_hash"],
        ],
        "parent_ancestry_fingerprints": [
            mat["left_ancestry_fingerprint"],
            mat["right_ancestry_fingerprint"],
        ],
        "parent_grant_refs": grants,
        "numeric_frechet_bounds": mat["frechet_bounds"],
        "uncovered_target_mass": mat["uncovered_target_mass"],
    }
    return F6ContentAddressedCustodyReceipt(canonical_json(doc), semantic_hash(doc))


def verify_f6_reuse_custody_receipt(
    *,
    receipt_payload_json: str,
    expected_receipt_hash: str,
    composition_body_json: str | None,
    trusted_issuers: Sequence[str],
    minimum_active_epoch: int,
    expected_cut_id: str,
    active_grant_refs: Sequence[str],
    withdrawn_source_ids: Sequence[str],
) -> dict[str, Any]:
    """Verify F6 reuse-without-regeneration custody receipt against CAS body, epoch, grants, ancestry & withdrawals (T45)."""
    if composition_body_json is None or type(composition_body_json) is not str or not composition_body_json.strip():
        raise F6CompositionError("F6_CUSTODY_MISSING_CAS_COMPOSITION_BODY")
    receipt = F6ContentAddressedCustodyReceipt(receipt_payload_json, expected_receipt_hash)
    rmat = receipt.material()

    comp_parsed = json.loads(composition_body_json)
    if canonical_json(comp_parsed) != composition_body_json:
        raise F6CompositionError("F6_CUSTODY_NONCANONICAL_COMPOSITION_BODY")
    comp_hash = semantic_hash(comp_parsed)
    if comp_hash != rmat["qualified_composition_hash"]:
        raise F6CompositionError("F6_CUSTODY_SELF_REHASHED_OR_MISMATCHED_COMPOSITION_BODY")

    recomputed_lineage = _f6_custody_lineage_digest(comp_parsed)
    if recomputed_lineage != rmat["lineage_digest"]:
        raise F6CompositionError("F6_CUSTODY_ALTERED_ANCESTRY_OR_LINEAGE_MISMATCH")
    if [comp_parsed["left_ancestry_fingerprint"], comp_parsed["right_ancestry_fingerprint"]] != list(rmat["parent_ancestry_fingerprints"]):
        raise F6CompositionError("F6_CUSTODY_ALTERED_PARENT_ANCESTRY")

    allowed_issuers = {str(x).strip() for x in trusted_issuers if str(x).strip()}
    if rmat["trusted_issuer_id"] not in allowed_issuers:
        raise F6CompositionError(f"F6_CUSTODY_UNTRUSTED_ISSUER:{rmat['trusted_issuer_id']}")
    if type(minimum_active_epoch) is not int or rmat["authority_epoch"] < minimum_active_epoch:
        raise F6CompositionError("F6_CUSTODY_STALE_EPOCH_OR_GRANT")
    if rmat["cut_id"] != expected_cut_id:
        raise F6CompositionError("F6_CUSTODY_CUT_MISMATCH")

    active_grants = {str(x).strip() for x in active_grant_refs if str(x).strip()}
    if not set(rmat["parent_grant_refs"]).issubset(active_grants):
        raise F6CompositionError("F6_CUSTODY_STALE_OR_REVOKED_GRANT_REF")

    withdrawn = {str(x).strip() for x in withdrawn_source_ids if str(x).strip()}
    hit_withdrawn = sorted(set(rmat["parent_source_ids"]) & withdrawn)
    if hit_withdrawn:
        raise F6CompositionError(f"F6_CUSTODY_PARENT_SOURCE_WITHDRAWN:{','.join(hit_withdrawn)}")

    anc_tuple = (str(rmat["parent_ancestry_fingerprints"][0]), str(rmat["parent_ancestry_fingerprints"][1]))
    raw_comp_inner = comp_parsed["composition"]
    recomputed_core = _composition_core_hash(raw_comp_inner, anc_tuple)
    if recomputed_core != rmat["composition_core_hash"]:
        raise F6CompositionError("F6_CUSTODY_CORE_HASH_MISMATCH")
    if raw_comp_inner.get("producer_ref") != rmat["producer_ref"]:
        raise F6CompositionError("F6_CUSTODY_PRODUCER_REF_MISMATCH")

    # Cross-process reuse-without-regeneration: re-admit verified _CompositionReceipt into process-local boundary
    readmitted_rcpt = _CompositionReceipt(
        core_hash=recomputed_core,
        ancestry=anc_tuple,
        constraints=tuple((str(p[0]), str(p[1])) for p in rmat["issued_constraints"]),
        premises=tuple(str(pr) for pr in rmat["issued_premises"]),
    )
    if rmat["producer_ref"] is not None:
        _issued_compositions[("derived", str(rmat["producer_ref"]))] = readmitted_rcpt
    else:
        _issued_compositions[("plain", recomputed_core)] = readmitted_rcpt

    return {
        "receipt_hash": receipt.content_hash,
        "qualified_composition_hash": comp_hash,
        "lineage_digest": recomputed_lineage,
        "common_territory_iso3": rmat["common_territory_iso3"],
        "parent_source_ids": list(rmat["parent_source_ids"]),
        "numeric_frechet_bounds": rmat["numeric_frechet_bounds"],
        "uncovered_target_mass": rmat["uncovered_target_mass"],
        "composition_bundle": {
            "common_territory_iso3": comp_parsed["common_territory_iso3"],
            "composition": comp_parsed["composition"],
        },
    }
