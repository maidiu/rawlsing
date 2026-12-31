"""DHIKR first comparative/contextual reader over the EXISTING I03->S04 joint.

This is a same-case, single-source, RAW-sample, on-demand S04 consumer.
It does not execute C11/I03, pool risks, issue mappings, estimate survey-design
variance, infer causality, or publish a population predictor hierarchy.

The reported conditional-entropy reduction IS an actual descriptive measure
of observed sample dependence, not a claim of psychological determinism.
The bounded recursive frontier explores source-observed contexts while
retaining minorities and contradictions. Bootstrap is an exploratory
IID-resampling sensitivity exercise, explicitly not design uncertainty.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
import json
from math import isfinite, log2, prod
from random import Random
from typing import Any, Mapping

from rawlsing_next.pre553_empirical_objects import (
    ExactRef, canonical_json, canonicalize, semantic_hash,
)
from rawlsing_next.pre553_s04_general_joint_algebra import (
    S04GeneralJointWorkspace, S04Projection,
)
from rawlsing_next.pre553_s04_observed_research import (
    receive_s04_i03_research,
)

CONTRACT = "S04_DHIKR_CONDITIONAL_SAMPLE_EXPLORATION@1"
GRADE = "RAW_SOURCE_COHERENT_SAMPLE_ASSOCIATION__PROVISIONAL_METHOD__NO_POPULATION_GRANT"


class DHIKRExplorationError(ValueError):
    """Reject stale source, malformed request, or fabricated comparison."""


@dataclass(frozen=True)
class DHIKRComparisonRequest:
    target_axis: int
    predictor_axes: tuple[int, ...]
    fixed_context: tuple[tuple[int, Any], ...] = ()
    min_branch_n: int = 2
    max_depth: int = 2
    max_nodes: int = 24
    max_interaction_order: int = 3
    bootstrap_replicates: int = 0
    bootstrap_case_cap: int = 4096
    include_group_evidence: bool = False
    max_group_projection_cells: int = 4096


@dataclass(frozen=True)
class DHIKRComparisonReceipt:
    payload_json: str
    content_hash: str

    def __post_init__(self):
        try:
            material = json.loads(self.payload_json)
            if (type(material) is not dict or material.get("contract") != CONTRACT
                    or canonical_json(material) != self.payload_json
                    or semantic_hash(material) != self.content_hash):
                raise DHIKRExplorationError("comparative receipt lacks exact identity")
        except (ValueError, TypeError) as exc:
            raise DHIKRExplorationError("invalid comparative receipt") from exc

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            CONTRACT,
            "urn:rawlsing:s04:dhikr-sample:sha256:" + self.content_hash,
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return json.loads(self.payload_json)


def _key(value: Any) -> str:
    return canonical_json(canonicalize(value))


def _estimates_to_semantic_material(value: Any) -> Any:
    """Serialize SAMPLE numeric estimates without weakening PRE553 identity.

    Entropy and bootstrap calculations use floating-point arithmetic inside
    this provisional scientific method. Binary floats may NEVER enter
    canonical source/receipt identity. The output decimal is an exact
    serialization of a rounded computational estimate, NOT an exact
    scientific, population, design-variance or causal claim.

    Whole-number estimates retain JSON integer interoperability (0 and 1).
    Nonintegral estimates use PRE553's native $exact_decimal representation.
    Nonfinite results fail closed instead of leaking NaN/Infinity.
    """
    if type(value) is float:
        if not isfinite(value):
            raise DHIKRExplorationError("nonfinite in-sample estimator refused")
        decimal_value = Decimal(str(value))
        if decimal_value == decimal_value.to_integral_value():
            return int(decimal_value)
        return decimal_value
    if isinstance(value, Mapping):
        return {key: _estimates_to_semantic_material(item)
                for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_estimates_to_semantic_material(item) for item in value]
    return value


def read_dhikr_sample_estimate(value: Any) -> Decimal | None:
    """Read a DHIKR estimate explicitly, without weakening source identities.

    Issued computational estimates are either JSON integral numbers or
    PRE553 canonical $exact_decimal material. This is deliberately NOT a
    general-purpose numeric parser: binary floats, booleans, uncanonical
    decimal strings and unrelated source-state objects fail closed.
    """
    if value is None:
        return None
    if type(value) is int:
        return Decimal(value)
    if (type(value) is dict and set(value) == {"$exact_decimal"}
            and type(value["$exact_decimal"]) is str):
        try:
            number = Decimal(value["$exact_decimal"])
        except ArithmeticError as exc:
            raise DHIKRExplorationError("invalid canonical estimate") from exc
        if (not number.is_finite()
                or canonicalize(number) != value):
            raise DHIKRExplorationError("noncanonical or nonfinite estimate")
        return number
    raise DHIKRExplorationError("DHIKR estimate requires issued decimal or integer")


def _seal_dhikr_result(result: dict[str, Any]) -> DHIKRComparisonReceipt:
    """One identity boundary shared by held and supported DHIKR returns."""
    # Source identity and caller conditions were already canonical at their
    # owning S04 ingress. Never launder a future noncanonical source float
    # through the provisional estimator's float-to-decimal output codec.
    for name, source in result.items():
        if name.startswith("source_") or name in (
            "fixed_context", "mapping_edition_dependencies",
            "original_source_authenticity", "source_current_check",
        ):
            canonicalize(source)
    result["sample_estimate_encoding"] = (
        "FINITE_BINARY_COMPUTATION_ROUNDED_TO_DECIMAL_SEMANTIC_MATERIAL__"
        "NOT_EXACT_SCIENTIFIC_ESTIMATION"
    )
    stable = _estimates_to_semantic_material(result)
    # Native canonical_json converts Decimal into $exact_decimal material.
    # Hash THE SAME packed value; no lossy JSON default=float workaround.
    return DHIKRComparisonReceipt(canonical_json(stable), semantic_hash(stable))


def _entropy(counts: Mapping[str, int]) -> float:
    n = sum(counts.values())
    if not n:
        return 0.0
    return -sum((v / n) * log2(v / n) for v in counts.values() if v)


def _association(
    cells: list[tuple[tuple[Any, ...], int]], target: int, axes: tuple[int, ...],
) -> dict[str, Any]:
    """Same-case sample H(Y), H(Y|X), I(Y;X), no smoothing or imputation."""
    target_counts: Counter[str] = Counter()
    group_target: dict[str, Counter[str]] = defaultdict(Counter)
    for row, n in cells:
        if n <= 0:
            continue
        y = _key(row[target])
        x = _key([row[i] for i in axes])
        target_counts[y] += n
        group_target[x][y] += n
    total = sum(target_counts.values())
    if not total:
        return {"raw_n": 0, "target_entropy_bits": None,
                "conditional_entropy_bits": None,
                "information_bits": None, "normalized_reduction": None}
    h = _entropy(target_counts)
    cond = sum(
        sum(counts.values()) / total * _entropy(counts)
        for counts in group_target.values()
    )
    info = max(0.0, h - cond)
    return {
        "raw_n": total,
        "target_entropy_bits": round(h, 12),
        "conditional_entropy_bits": round(cond, 12),
        "information_bits": round(info, 12),
        "normalized_reduction": round(info / h, 12) if h > 0 else None,
    }


def _source_minority(
    cells: list[tuple[tuple[Any, ...], int]],
    target: int, axis: int, *, cap: int = 64,
) -> list[dict[str, Any]]:
    """Exact contradictory configurations relative to their own group modal Y."""
    target_by_value: dict[str, Counter[str]] = defaultdict(Counter)
    original: dict[str, Any] = {}
    target_original: dict[str, Any] = {}
    for row, n in cells:
        if n <= 0:
            continue
        x, y = _key(row[axis]), _key(row[target])
        original[x] = canonicalize(row[axis])
        target_original[y] = canonicalize(row[target])
        target_by_value[x][y] += n
    minority: list[dict[str, Any]] = []
    for x in sorted(target_by_value):
        counts = target_by_value[x]
        maximum = max(counts.values())
        modal = {y for y, n in counts.items() if n == maximum}
        if len(modal) != 1:
            # A tie is a real contradictory context, not an absence of
            # contradiction. It does not license a fake single majority.
            minority.append({
                "predictor_axis": axis,
                "predictor_state": original[x],
                "raw_group_n": sum(counts.values()),
                "tied_modal_target_states": [
                    target_original[y] for y in sorted(modal)
                ],
                "qualification": "TIED_MODAL_TARGETS__NO_UNIQUE_NONMODAL_LABEL",
            })
            continue
        for y in sorted(counts):
            if y not in modal and counts[y]:
                minority.append({
                    "predictor_axis": axis,
                    "predictor_state": original[x],
                    "target_state": target_original[y],
                    "raw_contradictory_n": counts[y],
                    "raw_group_n": sum(counts.values()),
                    "modal_target_state": target_original[next(iter(modal))],
                    "qualification": "NONMODAL_WITHIN_OBSERVED_CONTEXT__NOT_PERSONAL_TRAIT",
                })
    minority.sort(key=lambda v: (
        -v.get("raw_contradictory_n", 0),
        _key(v["predictor_state"]), _key(v.get("target_state"))
    ))
    return minority[:cap]


def _candidate_groups(
    cells: list[tuple[tuple[Any, ...], int]], target: int,
    predictors: tuple[int, ...], max_order: int,
) -> list[tuple[float, float, tuple[int, ...]]]:
    """Exactly the bounded per-axis-normalized priority used in recursion.

    Zero-signal groups are not a discovery result. The groups are exploratory
    same-case sample associations, never a science-issued predictor ranking.
    """
    return _priority_groups(_group_associations(cells, target, predictors, max_order))


def _group_associations(cells, target, predictors, max_order):
    """One incumbent numerical producer; retain zero-signal groups too."""
    return [
        (group, _association(cells, target, group))
        for width in range(1, min(max_order, len(predictors)) + 1)
        for group in combinations(predictors, width)
    ]


def _priority_groups(associations):
    """Search priority is distinct from comparative raw information."""
    ordered = [
        (metrics["information_bits"] / len(group), metrics["information_bits"], group)
        for group, metrics in associations
        if metrics["information_bits"] is not None
        and metrics["information_bits"] > 1e-12
    ]
    ordered.sort(key=lambda row: (-row[0], -row[1], row[2]))
    return ordered


def _conditional_target_fibres(projection_material, min_branch_n):
    """Read P(target | observed group state, context) from one sealed projection.

    The projection already owns all joint counts. This is a denominator-aware
    presentation of those counts, not another query, association estimator,
    population model or source permission. Zero group support is undefined
    conditional probability, not a population impossibility.
    """
    groups = {}
    for cell in projection_material["complete_output_cells"]:
        states = cell["output_states"]
        key = _key(states[:-1])
        group = groups.setdefault(key, (states[:-1], []))
        group[1].append((states[-1], cell["raw_count"]))
    fibres = []
    for group_states, target_counts in groups.values():
        n = sum(count for _, count in target_counts)
        modal_n = max((count for _, count in target_counts), default=0)
        modal_count = sum(count == modal_n for _, count in target_counts) if n else 0
        target_rows = []
        for state, count in target_counts:
            fraction = Fraction(count, n) if n else None
            target_rows.append({
                "target_state": state,
                "raw_count": count,
                "conditional_raw_fraction": (
                    {"$exact_fraction": [fraction.numerator, fraction.denominator]}
                    if fraction is not None else None
                ),
                "sample_modal_disposition": (
                    "NO_OBSERVED_GROUP_SUPPORT" if not n
                    else "OBSERVED_ZERO_IN_GROUP" if not count
                    else ("UNIQUE_MODAL" if modal_count == 1 else "CO_MODAL")
                    if count == modal_n else "OBSERVED_NONMODAL_ALTERNATIVE"
                ),
            })
        fibres.append({
            "group_states": group_states,
            "raw_group_full_case_n": n,
            "conditional_state": (
                "OBSERVED_FULL_CASE_SUPPORT" if n
                else "ZERO_WITHIN_RESOLVED_FULL_CASES"
            ),
            "recursion_support": (
                "MEETS_MINIMUM_N_ONLY" if n >= min_branch_n
                else "BELOW_MINIMUM_N__NOT_A_GLOBAL_NEGATIVE"
            ),
            "target_rows": target_rows,
        })
    if sum(fibre["raw_group_full_case_n"] for fibre in fibres) != projection_material["raw_selected_full_case_n"]:
        raise DHIKRExplorationError("conditional fibres lost original projection support")
    return fibres


def _retain_group_evidence(workspace, request, groups, context, n, remaining_cells):
    """Complete bounded comparison inventory; exact projections are existing S04.

    A budget-limited projection is explicitly deferred, NOT a zero or a
    negative finding. Every evaluated group keeps its same-case information
    estimates, including zero information and degenerate target entropy.
    """
    ranked = sorted(groups, key=lambda item: (
        -(item[1]["information_bits"] or 0), len(item[0]), item[0]
    ))
    rows = []
    used = 0
    for group, metrics in ranked:
        axes = (*group, request.target_axis)
        size = prod(len(workspace._domains[axis]) for axis in axes)
        item = {
            "axes": list(group),
            **metrics,
            "projection_domain_cells": size,
            "projection_state": "DEFERRED_PROJECTION_CELL_BUDGET",
            "projection_ref": None,
            "projection_material": None,
            "conditional_target_fibres": None,
        }
        if metrics["raw_n"] != n:
            raise DHIKRExplorationError("group changed common-case denominator")
        if size <= remaining_cells - used:
            projection = workspace.query(S04Projection(axes, context))
            material = projection.material()
            if (material["raw_selected_full_case_n"] != n
                    or len(material["complete_output_cells"]) != size):
                raise DHIKRExplorationError("group projection lost source support or domain")
            item.update({
                "projection_state": "COMPLETE_OBSERVED_DOMAIN_WITH_ALTERNATIVES",
                "projection_ref": projection.ref.as_dict(),
                "projection_material": material,
                "conditional_target_fibres": _conditional_target_fibres(
                    material, request.min_branch_n),
            })
            used += size
        rows.append(item)
    return rows, used


def _bootstrap_stability(
    cells: list[tuple[tuple[Any, ...], int]],
    target: int, predictors: tuple[int, ...], *,
    repeats: int, case_cap: int, seed: int,
    max_interaction_order: int = 1,
) -> dict[str, Any]:
    """Bounded IID sample sensitivity for BOTH singles and recruited groups.

    Historical single-predictor output is preserved, but the new group
    fractions measure the same per-axis-normalized priority as the recursive
    search. This does NOT correct data-dependent selection or survey design.
    """
    n = sum(c for _, c in cells)
    if repeats == 0:
        return {"state": "NOT_REQUESTED__DESIGN_UNCERTAINTY_NOT_ESTABLISHED"}
    if n == 0:
        return {"state": "ZERO_OBSERVED_CONTEXT_SUPPORT__NO_IID_RESAMPLING",
                "raw_n": 0, "repetitions_completed": 0}
    if n > case_cap:
        return {"state": "HELD_RESOURCE_CAP", "raw_n": n,
                "max_case_n": case_cap, "repetitions_completed": 0}
    if (type(max_interaction_order) is not int
            or not 1 <= max_interaction_order <= 3):
        raise DHIKRExplorationError("bootstrap interaction order must be finite 1..3")
    groups = tuple(
        group
        for width in range(1, min(max_interaction_order, len(predictors)) + 1)
        for group in combinations(predictors, width)
    )
    # Every resample must score ALL candidate groups; avoid accidentally
    # multiplying the original bounded single-predictor budget by 92.
    # Single-predictor case bootstrap was already bounded by 4096 cases,
    # 200 replicates and 8 request axes. Do not withdraw that historical
    # capability merely because an optional interaction method was added.
    # Singleton group scores reuse the already-computed one-axis metrics.
    work = n * repeats * len(groups)
    if max_interaction_order > 1 and work > 2_000_000:
        return {"state": "HELD_GROUP_BOOTSTRAP_WORK_CAP",
                "raw_n": n, "estimated_case_group_evaluations": work,
                "max_case_group_evaluations": 2_000_000,
                "repetitions_completed": 0}
    observed = _candidate_groups(cells, target, predictors, max_interaction_order)
    observed_top = observed[0][2] if observed else None
    observed_by_group = {
        group: _association(cells, target, group)["information_bits"]
        for group in groups
    }
    rng = Random(seed)
    values = [row for row, _ in cells]
    weights = [count for _, count in cells]
    draws_by_predictor: dict[int, list[float]] = {a: [] for a in predictors}
    winner: Counter[int] = Counter()
    group_draws: dict[tuple[int, ...], list[float]] = {
        group: [] for group in groups
    }
    group_winners: Counter[tuple[int, ...]] = Counter()
    group_ties_or_no_signal = 0
    degenerate = 0
    for _ in range(repeats):
        indices = rng.choices(range(len(values)), weights=weights, k=n)
        counts = Counter(indices)
        sampled = [(values[i], count) for i, count in counts.items()]
        single_metrics = {
            axis: _association(sampled, target, (axis,))
            for axis in predictors
        }
        computed = {
            axis: single_metrics[axis]["normalized_reduction"]
            for axis in predictors
        }
        if any(value is None for value in computed.values()):
            degenerate += 1
            continue
        for axis, value in computed.items():
            draws_by_predictor[axis].append(value)
        best = max(computed.values())
        tied = [axis for axis, value in computed.items()
                if abs(value - best) <= 1e-10]
        if len(tied) == 1:
            winner[tied[0]] += 1
        # Interaction units use EXACTLY recursion's priority rule, not the
        # single-axis ranking previously mislabeled as recruitment stability.
        group_priority = {}
        for group in groups:
            bits = (
                single_metrics[group[0]]["information_bits"]
                if len(group) == 1
                else _association(sampled, target, group)["information_bits"]
            )
            score = (bits or 0.0) / len(group)
            group_draws[group].append(score)
            group_priority[group] = score
        top = max(group_priority.values(), default=0.0)
        group_ties = [
            group for group, score in group_priority.items()
            if abs(score - top) <= 1e-10
        ]
        if top <= 1e-12 or len(group_ties) != 1:
            group_ties_or_no_signal += 1
        else:
            group_winners[group_ties[0]] += 1

    def percentile(sorted_scores: list[float], fraction: float) -> float | None:
        if not sorted_scores:
            return None
        i = int((len(sorted_scores) - 1) * fraction)
        return round(sorted_scores[i], 10)

    retained = repeats - degenerate
    return {
        "state": "EXPLORATORY_IID_EMPIRICAL_BOOTSTRAP_NOT_DESIGN_UNCERTAINTY"
                 if retained else "HELD_DEGENERATE_BOOTSTRAP_TARGET",
        "repetitions_requested": repeats,
        "repetitions_with_target_variation": retained,
        "degenerate_target_repetitions": degenerate,
        "seed": seed,
        "max_interaction_order": max_interaction_order,
        "observed_priority_group": list(observed_top) if observed_top else None,
        "group_priority_rule": "IN_SAMPLE_INFORMATION_BITS_PER_GROUP_AXIS",
        "group_tie_or_zero_signal_repetitions": group_ties_or_no_signal,
        "groups": [
            {
                "axes": list(group),
                "observed_information_bits": observed_by_group[group],
                "observed_priority_bits_per_axis": (
                    round(observed_by_group[group] / len(group), 12)
                    if observed_by_group[group] is not None else None
                ),
                "empirical_priority_5_to_95_percentiles": [
                    percentile(sorted(group_draws[group]), 0.05),
                    percentile(sorted(group_draws[group]), 0.95),
                ],
                "unique_top_group_fraction": (
                    round(group_winners[group] / retained, 10)
                    if retained else None
                ),
            }
            for group in groups
        ],
        "predictors": [
            {
                "axis": axis,
                "empirical_5_to_95_percentiles": [
                    percentile(sorted(draws_by_predictor[axis]), 0.05),
                    percentile(sorted(draws_by_predictor[axis]), 0.95),
                ],
                "unique_top_rank_fraction": (
                    round(winner[axis] / retained, 10) if retained else None
                ),
            }
            for axis in predictors
        ],
        "limitation": "IID_CASE_RESAMPLING_ASSUMPTION_UNISSUED__"
                      "POST_SELECTION_BIAS_AND_COMPLEX_SURVEY_DESIGN_NOT_ESTIMATED",
    }


def _validate_request(request: DHIKRComparisonRequest, arity: int, domains):
    if type(request) is not DHIKRComparisonRequest:
        raise DHIKRExplorationError("exact typed DHIKR request required")
    t, axes = request.target_axis, request.predictor_axes
    if (type(t) is not int or not 0 <= t < arity
            or type(axes) is not tuple or not axes
            or len(axes) > 8
            or any(type(a) is not int or not 0 <= a < arity or a == t for a in axes)
            or len(axes) != len(set(axes))):
        raise DHIKRExplorationError("distinct bounded predictors cannot include target")
    if (type(request.fixed_context) is not tuple
            or any(type(p) is not tuple or len(p) != 2 or
                   type(p[0]) is not int or p[0] < 0 or p[0] >= arity
                   or p[0] == t for p in request.fixed_context)
            or len(set(a for a, _ in request.fixed_context)) != len(request.fixed_context)):
        raise DHIKRExplorationError("invalid fixed context or target leakage")
    for a, value in request.fixed_context:
        if _key(value) not in {_key(v) for v in domains[a]}:
            raise DHIKRExplorationError("fixed context outside exact S04 source domain")
    if (type(request.min_branch_n) is not int or request.min_branch_n < 2
            or type(request.max_depth) is not int or not 0 <= request.max_depth <= 5
            or type(request.max_nodes) is not int or not 1 <= request.max_nodes <= 64
            or type(request.max_interaction_order) is not int
            or not 1 <= request.max_interaction_order <= 3
            or type(request.bootstrap_replicates) is not int
            or not 0 <= request.bootstrap_replicates <= 200
            or type(request.bootstrap_case_cap) is not int
            or not 1 <= request.bootstrap_case_cap <= 4096
            or type(request.include_group_evidence) is not bool
            or type(request.max_group_projection_cells) is not int
            or not 0 <= request.max_group_projection_cells <= 65536):
        raise DHIKRExplorationError("resource bounds not finite/qualified")


def analyze_s04_dhikr(
    workspace: S04GeneralJointWorkspace, request: DHIKRComparisonRequest,
) -> DHIKRComparisonReceipt:
    """Consume ONLY the existing S04 workspace, with its CURRENT checks."""
    if type(workspace) is not S04GeneralJointWorkspace:
        raise DHIKRExplorationError("existing S04 joint workspace required")
    arity = len(workspace._domains)
    _validate_request(request, arity, workspace._domains)
    # Source-side query verifies exact currentness and reuses the retained
    # same-case positive full joint. No respondent reread or separate count.
    full = workspace.query(S04Projection(tuple(range(arity)), {})).material()
    state = full["state"]
    if state not in ("OBSERVED_FULL_CASE_SUPPORT", "UPSTREAM_SCIENCE_OR_SOURCE_HELD"):
        raise DHIKRExplorationError("unexpected source grade for full joint")
    cells = [
        (tuple(row["output_states"]), row["raw_count"])
        for row in full["complete_output_cells"] if row["raw_count"] > 0
    ]
    if sum(count for _, count in cells) != (
        full["raw_original_full_joint_resolved_n"] if state == "OBSERVED_FULL_CASE_SUPPORT"
        else 0
    ):
        raise DHIKRExplorationError("source sample count changed at DHIKR first consumer")
    seed = int(semantic_hash({
        "knowledge_ref": full["knowledge_ref"],
        "request": {
            "target_axis": request.target_axis,
            "predictor_axes": request.predictor_axes,
            "fixed_context": request.fixed_context,
            "bootstrap_replicates": request.bootstrap_replicates,
        }
    }), 16)
    result: dict[str, Any] = {
        "contract": CONTRACT, "grade": GRADE,
        "state": ("SOURCE_COHERENT_SAMPLE_COMPARISON"
                  if state == "OBSERVED_FULL_CASE_SUPPORT"
                  else "PRODUCER_TYPED_HELD"),
        "source_knowledge_ref": full["knowledge_ref"],
        "source_query_ref": full["source_query_ref"],
        "source_fact_ref": full["source_fact_ref"],
        "source_release_ref": full["source_release_ref"],
        "source_risk_set_ref": full["source_risk_set_ref"],
        "source_response_semantics_ref": full["source_response_semantics_ref"],
        "original_source_authenticity": full["original_source_authenticity"],
        "source_current_check": full["source_current_check"],
        "mapping_edition_dependencies": full["mapping_edition_dependencies"],
        "raw_original_full_joint_n": full["raw_original_full_joint_resolved_n"],
        "target_axis": request.target_axis,
        "predictor_axes": list(request.predictor_axes),
        "fixed_context": [{"axis": a, "value": canonicalize(v)}
                          for a, v in request.fixed_context],
        "max_depth": request.max_depth,
        "max_nodes": request.max_nodes,
        "max_interaction_order": request.max_interaction_order,
        "min_branch_n": request.min_branch_n,
        "nodes": [], "pending_or_budget_excluded": [],
        "source_interpretation": "UNISSUED_ORIGINAL_SOURCE_RIGHTS_AND_MAPPING_EDITION",
        "scientific_ceiling": [
            "IN_SAMPLE_CONDITIONAL_ENTROPY_REDUCTION_NOT_CAUSAL_DETERMINISM",
            "NO_COMPLEX_SURVEY_VARIANCE_OR_POPULATION_RANK_AUTHORITY",
            "EXPLORATORY_ADAPTIVE_CONTEXT_SELECTION_NOT_FAMILYWISE_VALIDATED",
            "BOOTSTRAP_GROUP_RANK_IS_SELECTED_SAMPLE_SENSITIVITY_NOT_POPULATION_INFERENCE",
            "NO_SOURCE_ISSUED_CONTEXT_DISCLOSURE_OR_MINORITY_THEORY",
            "NO_PER_CELL_PERSONAL_MEMBERSHIP_IN_AGGREGATE_S04",
            "NO_INDEPENDENT_ORIGINAL_SOURCE_CURRENTNESS",
            "NO_FF02_OR_PSYCHIC_ACTOR_FACT_EMITTED",
        ],
        "no_new_I03_or_source_reads": True,
        "no_cross_release_risk_pooling": True,
    }
    if request.include_group_evidence:
        # Native references make the contextual hierarchy readable without
        # guessing what an ordinal axis means. No new mapping is asserted.
        source = workspace._knowledge.material()
        result["group_evidence_policy"] = {
            "max_group_projection_cells": request.max_group_projection_cells,
            "rank_order": "DESCENDING_SAMPLE_INFORMATION_BITS__TIES_NOT_RESOLVED_SCIENTIFICALLY",
            "search_priority": "IN_SAMPLE_INFORMATION_BITS_PER_GROUP_AXIS",
            "group_order_bound": request.max_interaction_order,
            "minority_policy": "ALL_SOURCE_DOMAIN_CELLS_IN_RETAINED_PROJECTIONS__LEGACY_SUMMARY_NOT_EXHAUSTIVE",
            "conditional_fibre_policy": "EXACT_GROUP_LOCAL_DENOMINATORS__ZERO_GROUP_UNDEFINED__SAMPLE_MODAL_AND_NONMODAL_ONLY",
            "source_disclosure_authority": None,
        }
        result["group_projection_cells_used"] = 0
        result["source_predicate_ref"] = source["predicate_ref"]
        result["source_replay_ref"] = source["replay_ref"]
        result["source_universe_ref"] = full["source_universe_ref"]
        result["source_measure_basis_ref"] = full["source_measure_basis_ref"]
        result["source_axis_bindings"] = full["output_axes"]
        result["source_interpretation_version_ref"] = full["interpretation_version_ref"]

    if result["state"] != "SOURCE_COHERENT_SAMPLE_COMPARISON":
        result["bootstrap_rank_instability"] = {
            "state": "UPSTREAM_HELD__NO_SAMPLE_INFERENCE"}
        workspace.query(S04Projection((), {}))
        return _seal_dhikr_result(result)

    context = tuple((axis, _key(value)) for axis, value in request.fixed_context)
    def selected(context_keys):
        return [(row, count) for row, count in cells if all(
            _key(row[axis]) == value for axis, value in context_keys
        )]

    root_rows = selected(context)
    if not root_rows:
        # A zero in a selected, observed full-case context is neither an
        # impossible configuration nor a statistical comparison.
        result["state"] = "ZERO_OBSERVED_CONTEXT__NO_DHIKR_COMPARISON"
        result["bootstrap_rank_instability"] = {
            "state": "ZERO_OBSERVED_CONTEXT_SUPPORT__NO_IID_RESAMPLING"
        }
        workspace.query(S04Projection((), {}))
        return _seal_dhikr_result(result)
    root_n = sum(count for _, count in root_rows)
    if root_n < request.min_branch_n:
        # A node held below the request's minimum support must not carry an
        # independently non-HELD bootstrap rank in a sibling receipt field.
        result["bootstrap_rank_instability"] = {
            "state": "HELD_BELOW_MIN_BRANCH_N__NO_IID_RANKING",
            "raw_n": root_n,
            "required_min_branch_n": request.min_branch_n,
        }
    elif any(a not in dict(context) for a in request.predictor_axes):
        result["bootstrap_rank_instability"] = _bootstrap_stability(
            root_rows, request.target_axis,
            tuple(a for a in request.predictor_axes if a not in dict(context)),
            repeats=request.bootstrap_replicates,
            case_cap=request.bootstrap_case_cap,
            seed=seed,
            max_interaction_order=request.max_interaction_order,
        )
    else:
        result["bootstrap_rank_instability"] = {
            "state": "NO_UNCONDITIONED_PREDICTOR_LEFT"
        }

    queue = [(context, 0, None)]
    n_processed = 0
    while queue and n_processed < request.max_nodes:
        keys, depth, parent = queue.pop(0)
        data = selected(keys)
        n = sum(count for _, count in data)
        remaining = tuple(a for a in request.predictor_axes if a not in dict(keys))
        # The legacy diagnostic pair inventory is independent of the
        # recursion order limit. Compute each required group once per node,
        # then reuse that same numerical evidence for all three consumers:
        # singleton hierarchy, pair interactions and bounded group ranking.
        evaluated = _group_associations(
            data, request.target_axis, remaining,
            max(2, request.max_interaction_order),
        ) if n >= request.min_branch_n else []
        by_group = dict(evaluated)
        scores = []
        if n >= request.min_branch_n:
            for axis in remaining:
                scores.append({"axis": axis, **by_group[(axis,)]})
        scores.sort(key=lambda v: (
            -(v["information_bits"] or 0), v["axis"]
        ))
        interactions = []
        if n >= request.min_branch_n:
            for a, b in combinations(remaining, 2):
                ia = by_group[(a,)]["information_bits"]
                ib = by_group[(b,)]["information_bits"]
                iab = by_group[(a, b)]["information_bits"]
                interaction = round(iab - ia - ib, 12) if ia is not None and ib is not None and iab is not None else None
                interactions.append({
                    "axes": [a, b], "joint_information_bits": iab,
                    "sample_interaction_information_bits": interaction,
                    "interpretation": (
                        "SAMPLE_SYNERGY__NONCAUSAL" if interaction is not None and interaction > 1e-12
                        else "SAMPLE_REDUNDANCY__NONCAUSAL" if interaction is not None and interaction < -1e-12
                        else "ZERO_OR_UNRESOLVED_SAMPLE_INTERACTION__NONCAUSAL"
                    ),
                })
        group_associations = [(group, metrics) for group, metrics in evaluated
                              if len(group) <= request.max_interaction_order]
        frontier_groups = _priority_groups(group_associations)
        best = frontier_groups[0] if frontier_groups else None
        split_axis = best[2][0] if best is not None else None
        node_id = len(result["nodes"])
        detail = {
            "node": node_id, "parent": parent, "depth": depth,
            "context": [{"axis": a, "value": canonicalize(
                next(value for value in workspace._domains[a] if _key(value) == key)
            )} for a, key in keys],
            "raw_same_case_n": n,
            "raw_target_counts": [
                {"state": canonicalize(value), "n": sum(
                    count for row, count in data
                    if _key(row[request.target_axis]) == _key(value)
                )}
                for value in workspace._domains[request.target_axis]
            ] if n >= request.min_branch_n else [],
            "target_count_disposition": (
                "OBSERVED_SAMPLE_COUNTS__NOT_POPULATION"
                if n >= request.min_branch_n
                else "HELD_BELOW_MIN_BRANCH_N__NO_CONTEXT_TARGET_DISCLOSURE"
            ),
            "sample_association_scores": scores,
            "pairwise_conditional_interactions": interactions,
            "priority_group": list(best[2]) if best else [],
            "priority_normalized_by_group_size_bits": round(best[0], 12)
            if best else None,
            "minority_contradictions": _source_minority(
                data, request.target_axis, split_axis
            ) if split_axis is not None else [],
            "split_axis": split_axis,
            "terminal_reason": None,
        }
        if request.include_group_evidence:
            context_values = {a: next(v for v in workspace._domains[a] if _key(v) == key)
                              for a, key in keys}
            group_rows, used = _retain_group_evidence(
                workspace, request, group_associations, context_values, n,
                request.max_group_projection_cells - result["group_projection_cells_used"],
            )
            result["group_projection_cells_used"] += used
            for row in group_rows:
                row["recursion_disposition"] = (
                    "MAX_DEPTH_NOT_RECURSIVELY_EXPLORED" if depth >= request.max_depth
                    else "PRIORITY_GROUP_FIRST_AXIS_SELECTED" if best and row["axes"] == list(best[2])
                    else "EVALUATED_GROUP_NOT_SELECTED_FOR_RECURSION"
                )
            detail["comparative_group_evidence"] = group_rows
            detail["comparative_group_state"] = (
                "HELD_BELOW_MINIMUM_CONTEXT_SUPPORT" if n < request.min_branch_n
                else "NO_UNCONDITIONED_PREDICTORS" if not remaining
                else "ALL_GROUPS_WITHIN_DECLARED_ORDER_EVALUATED"
            )
            detail["group_projection_coverage"] = (
                "NOT_APPLICABLE" if not group_rows
                else "PARTIAL_EXPLICIT_CELL_BUDGET"
                if any(row["projection_material"] is None for row in group_rows)
                else "COMPLETE_FOR_EVALUATED_GROUPS"
            )
        result["nodes"].append(detail)
        n_processed += 1
        if n < request.min_branch_n:
            detail["terminal_reason"] = "BELOW_MINIMUM_OBSERVED_CONTEXT_N"
            continue
        if depth >= request.max_depth:
            detail["terminal_reason"] = "MAX_DEPTH"
            continue
        if split_axis is None:
            detail["terminal_reason"] = "NO_POSITIVE_IN_SAMPLE_SIGNAL_UP_TO_BOUNDED_INTERACTION_ORDER"
            continue
        observed = {
            _key(row[split_axis]) for row, count in data if count > 0
        }
        if not observed:
            detail["terminal_reason"] = "NO_OBSERVED_SPLIT_STATE"
            continue
        for key in sorted(observed):
            next_context = keys + ((split_axis, key),)
            if len(result["nodes"]) + len(queue) >= request.max_nodes:
                result["pending_or_budget_excluded"].append({
                    "parent": node_id, "axis": split_axis,
                    "value": canonicalize(next(
                        v for v in workspace._domains[split_axis] if _key(v) == key
                    )),
                    "reason": "MAX_NODES_BUDGET_NOT_SEARCHED",
                })
            else:
                queue.append((next_context, depth + 1, node_id))
        if len(queue) == 0:
            detail["terminal_reason"] = "NO_CHILD_WITHIN_BUDGET"

    for keys, depth, parent in queue:
        result["pending_or_budget_excluded"].append({
            "parent": parent, "depth": depth,
            "context_exact_keys": [{"axis": a, "source_state_key": v} for a, v in keys],
            "reason": "MAX_NODES_BUDGET_NOT_SEARCHED",
        })
    result["exploration_state"] = (
        "PARTIAL_BUDGET_BOUNDED" if result["pending_or_budget_excluded"]
        else "BOUNDED_FRONTIER_VISITED__NOT_EXHAUSTIVE_THEORY_SEARCH"
    )
    # CURRENT may have changed during the traversal; recheck without any I03.
    workspace.query(S04Projection((), {}))
    return _seal_dhikr_result(result)


def compare_dhikr_from_i03(
    *, query, execution, request: DHIKRComparisonRequest,
    current_guard=None, interpretation_current=None,
) -> DHIKRComparisonReceipt:
    """Canonical one-machine intake; independent I03 query/result needed."""
    knowledge = receive_s04_i03_research(query=query, execution=execution)
    workspace = S04GeneralJointWorkspace(
        knowledge=knowledge, expected_knowledge_ref=knowledge.ref,
        current_guard=current_guard, interpretation_current=interpretation_current,
    )
    return analyze_s04_dhikr(workspace, request)


__all__ = [
    "CONTRACT", "GRADE", "DHIKRExplorationError", "DHIKRComparisonRequest",
    "DHIKRComparisonReceipt", "analyze_s04_dhikr", "compare_dhikr_from_i03",
    "read_dhikr_sample_estimate",
    "QUALIFIED_STATISTICS_CONTRACT", "S04QualifiedStatisticalReceipt", "qualify_s04_statistical_evidence",
    "V549_V550_CLOUD_CONTRACT", "MAX_V550_PRIMARY_STARS", "V549ThreeAnchorCloudReceipt", "derive_v549_v550_signatures_and_clouds",
]


# ===========================================================================
# Order 7 / T27: Qualified Statistical Estimands & Selective Four-Refusal Gate Clearance
# ===========================================================================

QUALIFIED_STATISTICS_CONTRACT = "S04_T27_QUALIFIED_STATISTICAL_EVIDENCE@1.0.0"
VALID_ESTIMAND_KINDS = frozenset({"ASSOCIATION", "INCREMENTAL_INFORMATION", "PREDICTIVE_GAIN"})


@dataclass(frozen=True)
class S04QualifiedStatisticalReceipt:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        doc = json.loads(self.payload_json)
        if (type(doc) is not dict
                or doc.get("contract") != QUALIFIED_STATISTICS_CONTRACT
                or canonical_json(doc) != self.payload_json
                or semantic_hash(doc) != self.content_hash):
            raise DHIKRExplorationError("T27 qualified statistical receipt hash/contract mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            QUALIFIED_STATISTICS_CONTRACT,
            f"urn:rawlsing:s04:qualified-stats:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return json.loads(self.payload_json)


def _verify_method_authority(registry: Any, raw_ref: Any, expected_kinds: tuple[str, ...], label: str):
    from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
    from rawlsing_next.pre553_empirical_objects import authority_ref
    if type(registry) is not AuthorityRegistry:
        raise DHIKRExplorationError(f"T27 {label} requires exact AuthorityRegistry")
    aref = authority_ref(raw_ref, label)
    snap = registry.resolve_exact(aref).snapshot
    if snap.typed_state != "ALLOW" or snap.authority_kind not in expected_kinds:
        raise DHIKRExplorationError(f"T27 {label} authority not ALLOW in {expected_kinds}")
    return aref


def _cramers_v(cells: list[tuple[tuple[Any, ...], int]], target: int, axis: int) -> float:
    from math import sqrt
    row_tot: Counter[str] = Counter()
    col_tot: Counter[str] = Counter()
    joint: Counter[tuple[str, str]] = Counter()
    n = 0
    for row, cnt in cells:
        if cnt <= 0:
            continue
        x, y = _key(row[axis]), _key(row[target])
        row_tot[x] += cnt
        col_tot[y] += cnt
        joint[(x, y)] += cnt
        n += cnt
    r_k, c_k = len(row_tot), len(col_tot)
    if n <= 0 or r_k <= 1 or c_k <= 1:
        return 0.0
    chi2 = 0.0
    for rx, rcnt in row_tot.items():
        for cy, ccnt in col_tot.items():
            exp = (rcnt * ccnt) / n
            obs = joint.get((rx, cy), 0)
            chi2 += ((obs - exp) ** 2) / exp
    denom = n * min(r_k - 1, c_k - 1)
    return round(sqrt(max(0.0, chi2 / denom)), 12) if denom > 0 else 0.0


def _rank_order(scores: Mapping[int, float]) -> tuple[int, ...]:
    return tuple(k for k, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0])))


def _kendall_concordance(order_a: tuple[int, ...], order_b: tuple[int, ...]) -> Fraction:
    if len(order_a) <= 1:
        return Fraction(1, 1)
    pos_a = {k: idx for idx, k in enumerate(order_a)}
    pos_b = {k: idx for idx, k in enumerate(order_b)}
    keys = sorted(pos_a.keys())
    agree = 0
    total_pairs = 0
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            u, v = keys[i], keys[j]
            total_pairs += 1
            if (pos_a[u] < pos_a[v]) == (pos_b[u] < pos_b[v]):
                agree += 1
    return Fraction(agree, total_pairs)


def qualify_s04_statistical_evidence(
    *,
    workspace: S04GeneralJointWorkspace,
    target_axis: int,
    predictor_axes: tuple[int, ...],
    fixed_context: Mapping[int, Any] | None = None,
    authority_registry: Any | None = None,
    mi_method: Any | None = None,
    design_method: Any | None = None,
    multiplicity_method: Any | None = None,
    stopping_method: Any | None = None,
    heldout_workspace: S04GeneralJointWorkspace | None = None,
    min_common_support_n: int = 1,
    declared_hypothesis_family_size: int | None = None,
    require_disjoint_holdout: bool = False,
    attempt_whole_question_entropy_on_subset: bool = False,
    attempt_confidence_score_as_precision: bool = False,
    attempt_clear_gate_without_authority: str | None = None,
) -> S04QualifiedStatisticalReceipt:
    """Qualify statistical estimands and selectively clear ONLY authority-backed method gates (T27).

    - Preserves all 4 default *_NOT_ISSUED refusals whenever no valid method record is supplied.
    - Distinguishes ASSOCIATION, INCREMENTAL_INFORMATION, PREDICTIVE_GAIN, and refuses CAUSAL_CLAIM.
    - Computes common-risk MI strictly on the shared complete-case subset (constant -> 0 MI).
    - Never uses whole-question H(Y) on a subset, labels a log-ratio MI, infers design precision
      from a confidence score, or clears any unissued gate by code alone.
    """
    from rawlsing_next.pre553_s04_observed_research import (
        AdaptiveStoppingMethodRecord,
        CommonRiskMIMethodRecord,
        ISSUABLE_FOUR_GATES,
        MultiplicityRankStabilityMethodRecord,
        PERMANENT_NONOBSERVABILITY_LAWS,
        SamplingDesignVarianceMethodRecord,
    )

    if type(workspace) is not S04GeneralJointWorkspace:
        raise DHIKRExplorationError("T27 exact S04GeneralJointWorkspace required")
    for b_nm, b_val in (
        ("attempt_whole_question_entropy_on_subset", attempt_whole_question_entropy_on_subset),
        ("attempt_confidence_score_as_precision", attempt_confidence_score_as_precision),
        ("require_disjoint_holdout", require_disjoint_holdout),
    ):
        if type(b_val) is not bool:
            raise DHIKRExplorationError(f"T27 {b_nm} must be exact bool")
    if type(min_common_support_n) is not int or min_common_support_n < 1:
        raise DHIKRExplorationError("T27 min_common_support_n must be positive int")
    if declared_hypothesis_family_size is not None and (
        type(declared_hypothesis_family_size) is not int or declared_hypothesis_family_size < 1
    ):
        raise DHIKRExplorationError("T27 declared_hypothesis_family_size must be positive int")
    if attempt_whole_question_entropy_on_subset:
        raise DHIKRExplorationError("T27_ZAK02_WHOLE_QUESTION_ENTROPY_ON_SUBSET_REFUSED")
    if attempt_confidence_score_as_precision:
        raise DHIKRExplorationError("T27_CONFIDENCE_SCORE_AS_DESIGN_PRECISION_REFUSED")
    if attempt_clear_gate_without_authority is not None:
        raise DHIKRExplorationError(f"T27_UNISSUED_GATE_CODE_ONLY_CLEAR_REFUSED:{attempt_clear_gate_without_authority}")
    workspace._check_current()
    if heldout_workspace is not None:
        if type(heldout_workspace) is not S04GeneralJointWorkspace:
            raise DHIKRExplorationError("T27 heldout_workspace must be S04GeneralJointWorkspace")
        heldout_workspace._check_current()

    arity = len(workspace._domains)
    if type(target_axis) is not int or not (0 <= target_axis < arity):
        raise DHIKRExplorationError("T27 invalid target_axis")
    if (type(predictor_axes) is not tuple or not predictor_axes
            or len(set(predictor_axes)) != len(predictor_axes)
            or any(type(a) is not int or not (0 <= a < arity) or a == target_axis for a in predictor_axes)):
        raise DHIKRExplorationError("T27 invalid predictor_axes")

    ctx = dict(fixed_context or {})
    if set(ctx.keys()) & ({target_axis} | set(predictor_axes)):
        raise DHIKRExplorationError("T27 fixed_context overlaps target or predictor axes")

    # Select exact common-risk positive cells matching fixed_context
    selection = workspace._selection(ctx, (target_axis, *predictor_axes))
    sel_ids = workspace._rows_for(selection)
    selected_cells = [workspace._positive_cells[i] for i in sorted(sel_ids)]
    common_n = sum(cnt for _, cnt in selected_cells)

    still_unissued = list(ISSUABLE_FOUR_GATES) + list(PERMANENT_NONOBSERVABILITY_LAWS)
    issued_methods: dict[str, Any] = {}

    # 1. Common-Risk MI & Diagnostics Gate
    mi_diagnostics = None
    if mi_method is not None:
        if type(mi_method) is not CommonRiskMIMethodRecord:
            raise DHIKRExplorationError("T27 exact CommonRiskMIMethodRecord required")
        if mi_method.estimand_kind == "CAUSAL_CLAIM" or mi_method.estimand_kind not in VALID_ESTIMAND_KINDS:
            raise DHIKRExplorationError(f"T27_INVALID_OR_CAUSAL_ESTIMAND_REFUSED:{mi_method.estimand_kind!r}")
        if mi_method.metric_formula != "SHANNON_COMMON_RISK_MI_BITS":
            raise DHIKRExplorationError(f"T27_LOG_RATIO_OR_NON_MI_FORMULA_REFUSED:{mi_method.metric_formula!r}")
        if common_n <= 0 or common_n < min_common_support_n:
            raise DHIKRExplorationError(
                f"T27_SMALL_OR_ZERO_COMMON_RISK_SUPPORT_REFUSED:n={common_n},min={min_common_support_n}"
            )
        if declared_hypothesis_family_size is not None and declared_hypothesis_family_size > 1:
            if (type(multiplicity_method) is not MultiplicityRankStabilityMethodRecord
                    or multiplicity_method.family_size_m < declared_hypothesis_family_size):
                raise DHIKRExplorationError(
                    f"T27_UNCALIBRATED_MULTIPLICITY_FAMILY_REFUSED:declared={declared_hypothesis_family_size}"
                )
        if mi_method.estimand_kind == "PREDICTIVE_GAIN" or require_disjoint_holdout:
            if (heldout_workspace is None
                    or heldout_workspace._knowledge.ref == workspace._knowledge.ref):
                raise DHIKRExplorationError(
                    "T27_ADAPTIVE_REUSE_WITHOUT_DISJOINT_HOLDOUT_REFUSED"
                )
        aref = _verify_method_authority(authority_registry, mi_method.authority_ref, ("UNCERTAINTY_METHOD", "TARGET_USE_PERMISSION"), "mi_method")
        still_unissued.remove("COMPARATIVE_DETERMINICITY_METRIC_NOT_ISSUED")
        per_pred = {}
        raw_scores: dict[int, float] = {}
        for ax in predictor_axes:
            assoc = _association(selected_cells, target_axis, (ax,))
            cv = _cramers_v(selected_cells, target_axis, ax)
            # Exact 0 MI when target or predictor is constant on selected common risk
            if assoc["target_entropy_bits"] == 0.0:
                mi_bits = 0.0
                nmi_val = 0.0
            else:
                mi_bits = float(assoc["information_bits"] or 0.0)
                nmi_val = float(assoc["normalized_reduction"] or 0.0)
            raw_scores[ax] = mi_bits
            per_pred[str(ax)] = {
                "predictor_axis": ax,
                "common_risk_n": assoc["raw_n"],
                "target_entropy_bits_on_common_risk": assoc["target_entropy_bits"],
                "conditional_entropy_bits_on_common_risk": assoc["conditional_entropy_bits"],
                "common_risk_mi_bits": mi_bits,
                "normalized_entropy_reduction": nmi_val,
                "cramers_v": cv,
            }
        inc_gain = None
        if mi_method.estimand_kind == "INCREMENTAL_INFORMATION" and len(predictor_axes) >= 2:
            a1 = _association(selected_cells, target_axis, (predictor_axes[0],))
            a12 = _association(selected_cells, target_axis, predictor_axes[:2])
            inc_gain = round(max(0.0, float(a12["information_bits"] or 0.0) - float(a1["information_bits"] or 0.0)), 12)
        mi_diagnostics = {
            "method_id": mi_method.method_id,
            "estimand_kind": mi_method.estimand_kind,
            "authority_ref": aref.as_dict(),
            "predictors": per_pred,
            "ranked_axes": list(_rank_order(raw_scores)),
            "incremental_information_bits_first_two": inc_gain,
        }
        issued_methods["comparative_determinicity"] = mi_method.method_id

    # 2. Sampling Design & Variance Gate (bound to T07 R-03 two-leaf receipt)
    design_diagnostics = None
    if design_method is not None:
        if type(design_method) is not SamplingDesignVarianceMethodRecord:
            raise DHIKRExplorationError("T27 exact SamplingDesignVarianceMethodRecord required")
        aref = _verify_method_authority(authority_registry, design_method.authority_ref, ("WEIGHT_DESIGN_ESTIMAND",), "design_method")
        dm = design_method.design_receipt_material
        if (not isinstance(dm, Mapping)
                or dm.get("schema") != "PRE553_T07_EXTERNAL_SURVEY_DESIGN_SIDECAR@1.0.0"
                or dm.get("r03_two_leaf_gate") != "R03_TWO_LEAF_POPULATION_AND_VARIANCE_GRANTED"
                or dm.get("sampling_variance") is None
                or semantic_hash(dict(dm)) != design_method.design_receipt_ref.content_hash):
            raise DHIKRExplorationError("T27 design_method requires verified T07 R-03 variance receipt")
        if canonical_json(dm["release_ref"]) != canonical_json(workspace._material["release_ref"]):
            raise DHIKRExplorationError("T27 design_method release_ref mismatch")
        still_unissued.remove("SAMPLING_DESIGN_AND_VARIANCE_NOT_ISSUED")
        design_diagnostics = {
            "method_id": design_method.method_id,
            "authority_ref": aref.as_dict(),
            "design_receipt_ref": design_method.design_receipt_ref.as_dict(),
            "weighted_mean": dm["weighted_mean"],
            "sampling_variance": dm["sampling_variance"],
        }
        issued_methods["sampling_design_variance"] = design_method.method_id

    # 3. Multiplicity & Held-Out Rank Stability Gate
    multiplicity_diagnostics = None
    if multiplicity_method is not None:
        if type(multiplicity_method) is not MultiplicityRankStabilityMethodRecord:
            raise DHIKRExplorationError("T27 exact MultiplicityRankStabilityMethodRecord required")
        if mi_diagnostics is None:
            raise DHIKRExplorationError("T27 multiplicity/rank stability requires issued common-risk MI method")
        if type(multiplicity_method.family_size_m) is not int or multiplicity_method.family_size_m < len(predictor_axes):
            raise DHIKRExplorationError("T27 family_size_m must be >= len(predictor_axes)")
        aref = _verify_method_authority(authority_registry, multiplicity_method.authority_ref, ("UNCERTAINTY_METHOD", "TARGET_USE_PERMISSION"), "multiplicity_method")
        still_unissued.remove("MULTIPLICITY_POSTSELECTION_AND_RANK_STABILITY_NOT_ISSUED")
        alpha = Fraction(multiplicity_method.alpha_rational[0], multiplicity_method.alpha_rational[1])
        m_fam = multiplicity_method.family_size_m
        ranked_axes = tuple(mi_diagnostics["ranked_axes"])
        holm_thresholds = [
            {
                "rank": idx + 1,
                "predictor_axis": ax,
                "holm_adjusted_alpha": {"$exact_fraction": [(alpha / Fraction(m_fam - idx, 1)).numerator,
                                                            (alpha / Fraction(m_fam - idx, 1)).denominator]},
            }
            for idx, ax in enumerate(ranked_axes)
        ]
        concordance = None
        rank_stable = None
        if heldout_workspace is not None:
            if type(heldout_workspace) is not S04GeneralJointWorkspace:
                raise DHIKRExplorationError("T27 heldout_workspace must be S04GeneralJointWorkspace")
            ho_sel = heldout_workspace._rows_for(heldout_workspace._selection(ctx, (target_axis, *predictor_axes)))
            ho_cells = [heldout_workspace._positive_cells[i] for i in sorted(ho_sel)]
            ho_scores = {
                ax: float(_association(ho_cells, target_axis, (ax,))["information_bits"] or 0.0)
                for ax in predictor_axes
            }
            ho_order = _rank_order(ho_scores)
            tau = _kendall_concordance(ranked_axes, ho_order)
            min_tau = Fraction(multiplicity_method.min_split_rank_concordance[0], multiplicity_method.min_split_rank_concordance[1])
            concordance = {"$exact_fraction": [tau.numerator, tau.denominator]}
            rank_stable = tau >= min_tau
        multiplicity_diagnostics = {
            "method_id": multiplicity_method.method_id,
            "authority_ref": aref.as_dict(),
            "family_size_m": m_fam,
            "holm_stepdown_thresholds": holm_thresholds,
            "heldout_rank_concordance": concordance,
            "heldout_rank_stable": rank_stable,
        }
        issued_methods["multiplicity_rank_stability"] = multiplicity_method.method_id

    # 4. Data-Adaptive Recursive Minority Stopping Gate
    stopping_diagnostics = None
    if stopping_method is not None:
        if type(stopping_method) is not AdaptiveStoppingMethodRecord:
            raise DHIKRExplorationError("T27 exact AdaptiveStoppingMethodRecord required")
        if stopping_method.min_branch_support_n < 1 or stopping_method.max_tree_depth < 1:
            raise DHIKRExplorationError("T27 invalid stopping_method thresholds")
        aref = _verify_method_authority(authority_registry, stopping_method.authority_ref, ("DISCOVERY_FRONTIER", "UNCERTAINTY_METHOD"), "stopping_method")
        still_unissued.remove("DATA_ADAPTIVE_RECURSIVE_MINORITY_STOPPING_NOT_ISSUED")
        min_gain = stopping_method.min_information_gain_bits_milli / 1000.0
        branch_decisions = []
        for ax in predictor_axes:
            assoc = _association(selected_cells, target_axis, (ax,))
            gain = float(assoc["information_bits"] or 0.0)
            minorities = _source_minority(selected_cells, target_axis, ax, cap=32)
            if common_n < stopping_method.min_branch_support_n:
                stop_state = "STOP_UNDERPOWERED_SUPPORT"
            elif gain < min_gain:
                stop_state = "STOP_BELOW_CALIBRATED_GAIN"
            else:
                stop_state = "ELIGIBLE_FOR_RECURSIVE_SPLIT"
            branch_decisions.append({
                "predictor_axis": ax,
                "common_risk_n": common_n,
                "information_gain_bits": gain,
                "stopping_decision": stop_state,
                "retained_minority_configurations": len(minorities),
            })
        stopping_diagnostics = {
            "method_id": stopping_method.method_id,
            "authority_ref": aref.as_dict(),
            "min_branch_support_n": stopping_method.min_branch_support_n,
            "max_tree_depth": stopping_method.max_tree_depth,
            "branch_decisions": branch_decisions,
        }
        issued_methods["adaptive_stopping"] = stopping_method.method_id

    payload = {
        "contract": QUALIFIED_STATISTICS_CONTRACT,
        "knowledge_ref": workspace._knowledge.ref.as_dict(),
        "source_release_ref": workspace._material["release_ref"],
        "target_axis": target_axis,
        "predictor_axes": list(predictor_axes),
        "common_full_case_n": common_n,
        "state": (
            "QUALIFIED_STATISTICAL_METHODS_APPLIED"
            if issued_methods
            else "COUNTS_AVAILABLE__ALL_FOUR_SCIENTIFIC_METHODS_HELD"
        ),
        "issued_methods": issued_methods,
        "common_risk_mi_diagnostics": mi_diagnostics,
        "sampling_design_variance": design_diagnostics,
        "multiplicity_and_rank_stability": multiplicity_diagnostics,
        "adaptive_stopping": stopping_diagnostics,
        "causal_claim_promoted": False,
        "unissued": still_unissued,
    }
    stable = _estimates_to_semantic_material(payload)
    cjson = canonical_json(stable)
    return S04QualifiedStatisticalReceipt(cjson, semantic_hash(stable))


# ===========================================================================
# Order 8 / T29: V549/V549b Three-Anchor Clouds, V550 Signatures & k<=12 Stars
# ===========================================================================

import json
import math
from typing import Sequence
from rawlsing_next.pre553_empirical_objects import exact_ref
from rawlsing_next.pre553_s04_general_joint_algebra import derive_bidirectional_f2_conditionals

V549_V550_CLOUD_CONTRACT = "S04_T29_V549_V550_SIGNATURES_AND_CLOUDS@1.0.0"
MAX_V550_PRIMARY_STARS = 12


@dataclass(frozen=True)
class V549ThreeAnchorCloudReceipt:
    payload_json: str
    content_hash: str
    is_derived_cloud_summary: bool = True

    def __post_init__(self) -> None:
        doc = json.loads(self.payload_json)
        if (
            type(doc) is not dict
            or doc.get("contract") != V549_V550_CLOUD_CONTRACT
            or canonical_json(doc) != self.payload_json
            or semantic_hash(doc) != self.content_hash
        ):
            raise DHIKRExplorationError("V549/V550 cloud receipt identity mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            V549_V550_CLOUD_CONTRACT,
            f"urn:rawlsing:s04:v549-v550-cloud:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return json.loads(self.payload_json)


def _req_clean_str_t29(val: object, label: str) -> str:
    if type(val) is not str or not val or val != val.strip():
        raise DHIKRExplorationError(f"{label} must be a non-empty unpadded str")
    return val


def _entropy_exact_t29(counts: Mapping[str, int]) -> float:
    tot = sum(counts.values())
    if tot <= 0:
        return 0.0
    acc = 0.0
    for c in counts.values():
        if c > 0:
            p = c / tot
            acc -= p * math.log2(p)
    return acc


def derive_v549_v550_signatures_and_clouds(
    *,
    workspace: S04GeneralJointWorkspace,
    respondent_rows: Sequence[Mapping[str, Any]],
    anchor_axis: str,
    anchor_substantive_value: str,
    co_response_axes: Sequence[str],
    position_axes: Sequence[str],
    e0b_branch_node_ids: Sequence[str],
    source_stratum_kind: str,
    requested_evidence_scope: str,
    empirical_parent_ref: Any,
    primary_star_cap: int = 12,
    missing_tokens: Sequence[str] = ("MISSING", "REFUSED", "UNASKED", "DK"),
) -> V549ThreeAnchorCloudReceipt:
    """Compute separate V549/V549b 3-anchor cohorts, V550 paired clouds, E3/E4 position
    signatures, and k<=12 primary-star incremental conditional entropy gains while
    preserving lossless recovery of E0-E2 joint & reverse support from retained parents.
    """
    if type(workspace) is not S04GeneralJointWorkspace:
        raise DHIKRExplorationError("workspace must be a live S04GeneralJointWorkspace")
    workspace._check_current()

    if (
        isinstance(empirical_parent_ref, V549ThreeAnchorCloudReceipt)
        or getattr(empirical_parent_ref, "is_derived_cloud_summary", False)
        or (isinstance(empirical_parent_ref, Mapping) and empirical_parent_ref.get("is_derived_cloud_summary"))
    ):
        raise DHIKRExplorationError(
            "DERIVED_CLOUD_CANNOT_BE_EMPIRICAL_PARENT: derived V549/V550 cloud rejected as empirical parent"
        )
    try:
        parent_exact = exact_ref(empirical_parent_ref, "empirical_parent_ref")
    except (ValueError, TypeError) as exc:
        raise DHIKRExplorationError(f"invalid empirical_parent_ref: {exc}") from exc
    if parent_exact.kind == V549_V550_CLOUD_CONTRACT:
        raise DHIKRExplorationError(
            "DERIVED_CLOUD_CANNOT_BE_EMPIRICAL_PARENT: cloud ExactRef cannot act as E0-E2 empirical parent"
        )

    if type(primary_star_cap) is not int or not (1 <= primary_star_cap <= MAX_V550_PRIMARY_STARS):
        raise DHIKRExplorationError(
            f"primary_star_cap must be an exact int in 1..{MAX_V550_PRIMARY_STARS}"
        )

    s_kind = _req_clean_str_t29(source_stratum_kind, "source_stratum_kind")
    req_scope = _req_clean_str_t29(requested_evidence_scope, "requested_evidence_scope")
    if s_kind not in ("COUNTRY_SPECIFIC", "POOLED_CROSS_PARTITION"):
        raise DHIKRExplorationError("source_stratum_kind must be COUNTRY_SPECIFIC or POOLED_CROSS_PARTITION")
    if req_scope not in ("COUNTRY_SPECIFIC", "POOLED_CROSS_PARTITION"):
        raise DHIKRExplorationError("requested_evidence_scope must be COUNTRY_SPECIFIC or POOLED_CROSS_PARTITION")
    if s_kind == "POOLED_CROSS_PARTITION" and req_scope == "COUNTRY_SPECIFIC":
        raise DHIKRExplorationError(
            "POOLED_AS_COUNTRY_REFUSED: pooled cross-partition labels cannot be issued as country-specific evidence"
        )

    a_axis = _req_clean_str_t29(anchor_axis, "anchor_axis")
    a_val = _req_clean_str_t29(anchor_substantive_value, "anchor_substantive_value")
    if not isinstance(co_response_axes, (tuple, list)) or not co_response_axes:
        raise DHIKRExplorationError("co_response_axes must be a non-empty sequence")
    co_axes = tuple(_req_clean_str_t29(x, "co_response_axis") for x in co_response_axes)
    if not isinstance(position_axes, (tuple, list)) or not position_axes:
        raise DHIKRExplorationError("position_axes must be a non-empty sequence")
    pos_axes = tuple(_req_clean_str_t29(x, "position_axis") for x in position_axes)
    if len(set(co_axes)) != len(co_axes) or len(set(pos_axes)) != len(pos_axes):
        raise DHIKRExplorationError("duplicate axes in co_response_axes or position_axes")
    if a_axis in co_axes or a_axis in pos_axes or (set(co_axes) & set(pos_axes)):
        raise DHIKRExplorationError(
            "anchor_axis, co_response_axes, and position_axes must be pairwise disjoint"
        )

    miss_set = frozenset(_req_clean_str_t29(t, "missing_token") for t in missing_tokens)
    if a_val in miss_set:
        raise DHIKRExplorationError("anchor_substantive_value must be a substantive non-missing category")

    if not isinstance(respondent_rows, (tuple, list)) or not respondent_rows:
        raise DHIKRExplorationError("respondent_rows must be non-empty")

    seen_rids: set[str] = set()
    norm_rows: list[dict[str, str]] = []
    for idx, row in enumerate(respondent_rows):
        if not isinstance(row, Mapping):
            raise DHIKRExplorationError(f"respondent_rows[{idx}] must be a mapping")
        rid = _req_clean_str_t29(row.get("respondent_id"), f"respondent_rows[{idx}].respondent_id")
        if rid in seen_rids:
            raise DHIKRExplorationError(f"duplicate respondent_id {rid!r} in respondent_rows")
        seen_rids.add(rid)
        entry: dict[str, str] = {"respondent_id": rid}
        entry[a_axis] = _req_clean_str_t29(row.get(a_axis), f"row[{rid}].{a_axis}")
        for cx in co_axes:
            entry[cx] = _req_clean_str_t29(row.get(cx), f"row[{rid}].{cx}")
        for px in pos_axes:
            pval = _req_clean_str_t29(row.get(px), f"row[{rid}].{px}")
            if pval in miss_set:
                raise DHIKRExplorationError(f"blanked/missing position on row[{rid}].{px}")
            entry[px] = pval
        norm_rows.append(entry)

    branch_ids = tuple(_req_clean_str_t29(x, "e0b_branch_node_id") for x in e0b_branch_node_ids)
    if len(set(branch_ids)) != len(branch_ids) or not set(branch_ids).issubset(seen_rids):
        raise DHIKRExplorationError("e0b_branch_node_ids must be distinct respondent IDs within respondent_rows")
    branch_set = frozenset(branch_ids)

    # 1. Anchor Type A (ZAK02:T:0001): Binary answer-presence vs answer-absence cohort
    present_rows = [r for r in norm_rows if r[a_axis] not in miss_set]
    absent_rows = [r for r in norm_rows if r[a_axis] in miss_set]
    anchor_binary_presence = {
        "present_n": len(present_rows),
        "absent_n": len(absent_rows),
        "co_response_when_present": {
            cx: {
                v: sum(1 for r in present_rows if r[cx] == v)
                for v in sorted({r[cx] for r in norm_rows})
            }
            for cx in co_axes
        },
        "co_response_when_absent": {
            cx: {
                v: sum(1 for r in absent_rows if r[cx] == v)
                for v in sorted({r[cx] for r in norm_rows})
            }
            for cx in co_axes
        },
    }

    # 2. Anchor Type B (ZAK02:T:0011): Single-answer substantive response cohort (anchor_axis == a_val)
    single_ans_rows = [r for r in present_rows if r[a_axis] == a_val]
    anchor_single_answer = {
        "anchor_value": a_val,
        "cohort_n": len(single_ans_rows),
        "co_response_counts": {
            cx: {
                v: sum(1 for r in single_ans_rows if r[cx] == v)
                for v in sorted({r[cx] for r in single_ans_rows})
            }
            for cx in co_axes
        },
    }

    # 3. Anchor Type C (ZAK02:T:0012): Recursive V548 E0B branch-node cohort
    branch_rows = [r for r in norm_rows if r["respondent_id"] in branch_set]
    anchor_v548_branch = {
        "branch_cohort_n": len(branch_rows),
        "co_response_counts": {
            cx: {
                v: sum(1 for r in branch_rows if r[cx] == v)
                for v in sorted({r[cx] for r in branch_rows})
            }
            for cx in co_axes
        },
    }

    # 4. V550 Paired-response bilateral attitude cloud (ZAK02:T:0016 — within-respondent co-travel)
    paired_cloud: dict[str, dict[str, int]] = {}
    for cx in co_axes:
        pair_counts: dict[str, int] = {}
        for r in present_rows:
            if r[cx] not in miss_set:
                pk = f"{r[a_axis]}||{r[cx]}"
                pair_counts[pk] = pair_counts.get(pk, 0) + 1
        paired_cloud[cx] = dict(sorted(pair_counts.items()))

    # 5. E3 Position Signatures & k <= 12 Primary-Star Incremental Conditional Entropy Gain (ZAK02:T:0018, 0023)
    base_counts: dict[str, int] = {}
    for r in present_rows:
        base_counts[r[a_axis]] = base_counts.get(r[a_axis], 0) + 1
    base_h = _entropy_exact_t29(base_counts)
    n_pres = len(present_rows)

    pos_mi: list[tuple[str, float]] = []
    for px in pos_axes:
        buckets: dict[str, dict[str, int]] = {}
        for r in present_rows:
            b = buckets.setdefault(r[px], {})
            b[r[a_axis]] = b.get(r[a_axis], 0) + 1
        cond_h = sum((sum(b.values()) / n_pres) * _entropy_exact_t29(b) for b in buckets.values()) if n_pres else 0.0
        pos_mi.append((px, round(max(0.0, base_h - cond_h), 12)))
    pos_mi.sort(key=lambda kv: (-kv[1], kv[0]))

    primary_stars = [px for px, _ in pos_mi[:primary_star_cap]]
    secondary_incremental_gains: dict[str, float] = {}
    if len(primary_stars) >= 2 and n_pres > 0:
        lead_star = primary_stars[0]
        lead_buckets: dict[str, dict[str, int]] = {}
        for r in present_rows:
            b = lead_buckets.setdefault(r[lead_star], {})
            b[r[a_axis]] = b.get(r[a_axis], 0) + 1
        h_given_lead = sum((sum(b.values()) / n_pres) * _entropy_exact_t29(b) for b in lead_buckets.values())
        for sec_star in primary_stars[1:]:
            joint_buckets: dict[str, dict[str, int]] = {}
            for r in present_rows:
                jk = f"{r[lead_star]}&&{r[sec_star]}"
                b = joint_buckets.setdefault(jk, {})
                b[r[a_axis]] = b.get(r[a_axis], 0) + 1
            h_given_both = sum((sum(b.values()) / n_pres) * _entropy_exact_t29(b) for b in joint_buckets.values())
            secondary_incremental_gains[f"{sec_star}|given|{lead_star}"] = round(
                max(0.0, h_given_lead - h_given_both), 12
            )

    # 6. Retain direct E0-E2 lossless joint & reverse F2 recovery bindings
    ws_arity = len(workspace._domains)
    if ws_arity < 2:
        raise DHIKRExplorationError("workspace must have arity >= 2 for E1/E2 joint retention")
    retained_joint_proj = workspace.query(S04Projection(output_axes=(0, 1), conditions={}))
    retained_f2 = derive_bidirectional_f2_conditionals(
        workspace,
        left_axes=(0,),
        right_axes=(1,),
    )

    payload = {
        "contract": V549_V550_CLOUD_CONTRACT,
        "is_derived_cloud_summary": True,
        "eligible_as_empirical_parent": False,
        "source_stratum_kind": s_kind,
        "requested_evidence_scope": req_scope,
        "empirical_parent_ref": parent_exact.as_dict(),
        "workspace_knowledge_ref": workspace._knowledge.ref.as_dict(),
        "retained_e1_joint_digest": retained_joint_proj.content_hash,
        "retained_e2_bidirectional_f2_ref": retained_f2.ref.as_dict(),
        "three_anchors": {
            "V549b_binary_answer_presence": anchor_binary_presence,
            "V549b_single_answer_cohort": anchor_single_answer,
            "V548_branch_node_e0b_cohort": anchor_v548_branch,
        },
        "v550_paired_attitude_cloud": paired_cloud,
        "e3_position_signature_ranking": [{"axis": k, "mi_bits": f"{v:.12f}"} for k, v in pos_mi],
        "primary_star_cap": primary_star_cap,
        "primary_stars": primary_stars,
        "secondary_star_incremental_conditional_entropy_gains": {
            k: f"{v:.12f}" for k, v in sorted(secondary_incremental_gains.items())
        },
    }
    cjson = canonical_json(payload)
    return V549ThreeAnchorCloudReceipt(cjson, semantic_hash(payload))
