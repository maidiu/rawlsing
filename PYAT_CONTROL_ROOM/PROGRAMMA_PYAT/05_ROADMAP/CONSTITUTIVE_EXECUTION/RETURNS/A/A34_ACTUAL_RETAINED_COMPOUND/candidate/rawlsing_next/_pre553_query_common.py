"""Exact governed empirical query execution over sealed PRE553 C11 releases.

I03 is deliberately narrow.  It consumes the accepted I01 public semantic
objects and the accepted I02 sealed C11 repository.  It does not perform
search/discovery, source composition inference, structural admission, V553
work, generated-position mapping, or actor/V3/V2 behavior.

The executor is fail-closed: every source, predicate, risk set, target,
topology, measure, authority and replay input is exact and identity-bearing.
No latest/default/fuzzy/nearest lookup or marginal-product reconstruction is
implemented.
"""
from __future__ import annotations

from dataclasses import dataclass
from rawlsing_next.pre553_asked_eligible_raw_distribution import (
    POLICY as ASKED_ELIGIBLE_POLICY,
    PROFILE_FIELD as ASKED_ELIGIBLE_PROFILE_FIELD,
    AskedEligibleDistributionError, enforce_asked_eligible_query_shape,
)
from fractions import Fraction
from itertools import product
from types import MappingProxyType
from typing import Any, Iterable, Mapping, Sequence

from rawlsing_next.pre553_c11_integrity import (
    C11InternalRecord,
    RespondentIdentity,
    ReplayManifest,
)
from rawlsing_next._pre553_c11_execution_view import _EventRead, _RoutingRead
from rawlsing_next.pre553_c11_repository import C11LogicalRelease, C11Repository
from rawlsing_next.pre553_empirical_authority import (
    AuthorityRegistry,
    Pre553AuthorityError,
    validate_object_authority_closure,
)
from rawlsing_next.pre553_empirical_objects import (
    AuthorityRef,
    AuthoritySnapshot,
    CanonicalSemanticObject,
    DIAGNOSTIC_ONLY_KINDS,
    EmpiricalCoordinateFact,
    EmpiricalFact,
    EmpiricalPredicate,
    EmpiricalQuerySpec,
    EmpiricalUniverse,
    ExactRef,
    Pre553IntegrityError,
    Pre553SemanticCollapseError,
    RespondentEvent,
    RoutingEligibilityFact,
    SourceUniverseRelation,
    WeightMeasureFact,
    authority_ref,
    canonical_json,
    canonical_set,
    canonicalize,
    exact_ref,
    semantic_hash,
)

QUERY_EXECUTION_CONTRACT_ID = "PRE553_I03_EXACT_EMPIRICAL_QUERY@1.0.0"

SOURCE_SCOPE_MODES = frozenset({
    "SINGLE_UNIVERSE",
    "SOURCE_INDEXED_MULTI_UNIVERSE",
    "AUTHORIZED_COMPOSITE",
})
MEASURE_KINDS = frozenset({"RAW", "GOVERNED_WEIGHTED"})
RISK_SET_TYPES = frozenset({
    "WHOLE_QUESTION_RISK_SET",
    "COMMON_ELIGIBLE_RISK_SET",
    "ROUTED_APPLICABLE_RISK_SET",
    "ANCHOR_SELECTED_RISK_SET",
    "CANDIDATE_QUESTION_RISK_SET",
    "BRANCH_COHORT_RISK_SET",
    "CUSTOM_GOVERNED_RISK_SET",
})
TARGET_TOPOLOGIES = frozenset({
    "SCALAR_SINGULAR",
    "UNORDERED_MULTISELECT",
    "UNORDERED_MULTISELECT_SET",
    "MULTISELECT",
    "ORDERED_SEQUENCE",
    "REPEATED_EVENT",
    "REPEATED_MEASUREMENT",
    "RANKED_RESPONSE",
    "ROUTED_RESPONSE",
    "COMPONENTIZED_RESPONSE",
})
JOINT_ORDER_SEMANTICS = frozenset({"SEMANTIC_ORDERED", "CANONICAL_SET_ORDER"})
ELIGIBLE_ROUTING_STATES = frozenset({"ELIGIBLE_APPLICABLE"})
EXPLICIT_NONMEMBER_ROUTING_STATES = frozenset({"NOT_ASKED", "INAPPLICABLE", "NOT_ELIGIBLE"})
UNRESOLVED_ROUTING_STATES = frozenset({"ROUTING_UNKNOWN", "RULE_UNAVAILABLE"})


class EmpiricalQueryExecutionError(Pre553IntegrityError):
    """The exact query cannot be lawfully executed as supplied."""


class EmpiricalQueryResolutionError(EmpiricalQueryExecutionError):
    """One exact source/predicate/risk/target input cannot be resolved."""


class UnsupportedResponseTopology(EmpiricalQueryExecutionError):
    """The query asks I03 to collapse topology it cannot represent exactly."""


@dataclass(frozen=True)
class QueryExecutionResult:
    """Nonsemantic execution envelope; canonical truth lives in ``facts``."""

    query_ref: ExactRef
    facts: tuple[EmpiricalFact, ...]
    source_scope_mode: str
    release_refs: tuple[ExactRef, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.query_ref, ExactRef):
            raise EmpiricalQueryExecutionError("query_ref must be exact")
        if self.source_scope_mode not in SOURCE_SCOPE_MODES:
            raise EmpiricalQueryExecutionError("unknown source_scope_mode")
        if tuple(sorted(self.release_refs, key=lambda r: r.key)) != self.release_refs:
            raise EmpiricalQueryExecutionError("release_refs must be canonical exact-ref sorted")
        if tuple(sorted(self.facts, key=lambda f: f.ref.key)) != self.facts:
            raise EmpiricalQueryExecutionError("facts must be canonical exact-ref sorted")


@dataclass(frozen=True)
class _ExecutionProfile:
    source_scope_mode: str
    measure_kind: str
    risk_set_type: str
    response_state_semantics_ref: ExactRef
    weight_basis_id: str | None
    uncertainty_method_or_typed_state: Any


@dataclass(frozen=True)
class _TargetComponent:
    target_ref: ExactRef
    topology: str
    domain: tuple[Any, ...]
    target_domain_replay_ref: ExactRef
    topology_authority_refs: tuple[AuthorityRef, ...]
    response_semantic_authority_refs: tuple[AuthorityRef, ...]
    included_states: frozenset[str]


MAX_SPARSE_COMPONENT_CARDINALITY = 4096
MAX_SPARSE_OBSERVED_CELLS = 65536
MAX_SPARSE_DESCRIPTOR_CARTESIAN_CELLS = 10**12
SPARSE_REPRESENTATION_MODE = "SPARSE_OBSERVED_SUPPORT@1"


@dataclass(frozen=True)
class _TargetPlan:
    components: tuple[_TargetComponent, ...]
    joint_order_semantics: str
    full_domain: tuple[Any, ...]
    domain_identity: str
    sparse_observed_support: bool = False
    full_domain_descriptor: Mapping[str, Any] | None = None

    @property
    def arity(self) -> int:
        return len(self.components)


@dataclass(frozen=True)
class _ReleaseIndex:
    release: C11LogicalRelease
    universe: EmpiricalUniverse
    respondents: Mapping[str, RespondentIdentity]
    events_by_respondent: Mapping[str, Sequence[RespondentEvent]]
    coordinates_by_respondent: Mapping[str, tuple[EmpiricalCoordinateFact, ...]]
    routing_by_respondent: Mapping[str, Sequence[RoutingEligibilityFact]]
    weights_by_respondent: Mapping[str, tuple[WeightMeasureFact, ...]]
    source_relations: tuple[SourceUniverseRelation, ...]
    runtime_authorities: Any | None = None
    runtime_repository: C11Repository | None = None
    runtime_predicate_grammar_authority_ref: Any | None = None
    # Optional exact respondent-first routing locator. Default None preserves
    # every existing C11Direct/S2-C caller and all current semantics.
    routing_lookup: Any | None = None
    # Only the independently authenticated DirectEstateI03Session may opt in.
    # Its respondent mapping was inserted in saved physical row-group order.
    # Legacy C11 and other indexes retain canonical ref-key iteration.
    native_verified_physical_respondent_order: bool = False


@dataclass(frozen=True)
class _Evaluation:
    fact_state: str
    detail: str
    risk_members: tuple[ExactRef, ...]
    denominator_members: tuple[ExactRef, ...]
    raw_denominator: int
    raw_resolved_target_support: int
    raw_cells: Mapping[str, int]
    cell_material: Mapping[str, Any]
    weighted_denominator: Fraction | None
    weighted_cells: Mapping[str, Fraction] | None
    used_objects: tuple[CanonicalSemanticObject | C11InternalRecord | _EventRead, ...]
    used_authority_refs: tuple[AuthorityRef, ...]
    # Extra negative evidence only. Empty for every historical complete
    # query, preserving existing canonical fact/replay identities.
    unresolved_condition_member_refs: tuple[ExactRef, ...] = ()


def _require_mapping(value: Any, name: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise EmpiricalQueryExecutionError(f"{name} must be an exact mapping")
    return value


def _require_sequence(value: Any, name: str, *, allow_empty: bool = False) -> Sequence[Any]:
    if isinstance(value, (str, bytes, bytearray)) or not isinstance(value, Sequence):
        raise EmpiricalQueryExecutionError(f"{name} must be a sequence")
    if not allow_empty and not value:
        raise EmpiricalQueryExecutionError(f"{name} may not be empty")
    return value


def _exact(value: Any, name: str) -> ExactRef:
    try:
        return exact_ref(value, name)
    except Pre553IntegrityError as exc:
        raise EmpiricalQueryResolutionError(str(exc)) from exc


def _authority(value: Any, name: str) -> AuthorityRef:
    try:
        return authority_ref(value, name)
    except Pre553IntegrityError as exc:
        raise EmpiricalQueryResolutionError(str(exc)) from exc


def _ref_field(obj: CanonicalSemanticObject | _EventRead, name: str, *, allow_none: bool = False) -> ExactRef | None:
    value = getattr(obj, name)
    if value is None and allow_none:
        return None
    return _exact(value, f"{obj.schema_id}.{name}")


def _authority_field(
    obj: CanonicalSemanticObject, name: str, *, allow_none: bool = False
) -> AuthorityRef | None:
    value = getattr(obj, name)
    if value is None and allow_none:
        return None
    return _authority(value, f"{obj.schema_id}.{name}")


def _canonical_refs(values: Iterable[ExactRef]) -> tuple[ExactRef, ...]:
    return tuple(sorted(set(values), key=lambda r: r.key))


def _canonical_authorities(values: Iterable[AuthorityRef]) -> tuple[AuthorityRef, ...]:
    return tuple(sorted(set(values), key=lambda r: r.key))


def _object_universe_ref(obj: CanonicalSemanticObject) -> ExactRef:
    return _ref_field(obj, "empirical_universe_ref")  # type: ignore[return-value]


def _object_respondent_ref(obj: CanonicalSemanticObject) -> ExactRef:
    return _ref_field(obj, "scoped_respondent_ref")  # type: ignore[return-value]


def _semantic_value(obj: RespondentEvent | _EventRead | EmpiricalCoordinateFact) -> Any:
    if isinstance(obj, (RespondentEvent, _EventRead)):
        canonical = obj.canonical_response_value_if_authorized
        return canonical if canonical is not None else obj.raw_response_value
    canonical = obj.canonical_coordinate_value_if_authorized
    return canonical if canonical is not None else obj.raw_coordinate_value


def _fraction_from_exact(value: Any, name: str) -> Fraction:
    if isinstance(value, bool):
        raise EmpiricalQueryExecutionError(f"{name} cannot be boolean")
    if isinstance(value, int):
        return Fraction(value, 1)
    if isinstance(value, Fraction):
        return value
    if isinstance(value, str):
        text = value.strip()
        if not text:
            raise EmpiricalQueryExecutionError(f"{name} is empty")
        try:
            return Fraction(text)
        except (ValueError, ZeroDivisionError) as exc:
            raise EmpiricalQueryExecutionError(f"{name} is not exact rational/decimal text") from exc
    if isinstance(value, Mapping):
        if set(value) == {"$exact_fraction"}:
            pair = _require_sequence(value["$exact_fraction"], name)
            if len(pair) != 2 or not all(isinstance(x, int) and not isinstance(x, bool) for x in pair):
                raise EmpiricalQueryExecutionError(f"{name} invalid exact fraction")
            return Fraction(pair[0], pair[1])
        if set(value) == {"$exact_decimal"} and isinstance(value["$exact_decimal"], str):
            try:
                return Fraction(value["$exact_decimal"])
            except ValueError as exc:
                raise EmpiricalQueryExecutionError(f"{name} invalid exact decimal") from exc
    raise EmpiricalQueryExecutionError(f"{name} is not an accepted exact numeric representation")


def _profile(query: EmpiricalQuerySpec) -> _ExecutionProfile:
    grain = _require_mapping(query.requested_output_grain, "requested_output_grain")
    mode = grain.get("source_scope_mode")
    measure = grain.get("measure_kind")
    risk = grain.get("risk_set_type")
    if mode not in SOURCE_SCOPE_MODES:
        raise EmpiricalQueryExecutionError("requested_output_grain.source_scope_mode is invalid")
    if measure not in MEASURE_KINDS:
        raise EmpiricalQueryExecutionError("requested_output_grain.measure_kind is invalid")
    if risk not in RISK_SET_TYPES:
        raise EmpiricalQueryExecutionError("requested_output_grain.risk_set_type is invalid")
    # The issuer may select the reusable asked-eligible response policy,
    # but no label can create routing or omit the typed nonanswer domain.
    asked = grain.get(ASKED_ELIGIBLE_PROFILE_FIELD)
    if asked is not None and asked != ASKED_ELIGIBLE_POLICY:
        raise EmpiricalQueryExecutionError("unknown descriptive denominator policy")
    if asked == ASKED_ELIGIBLE_POLICY and measure != "RAW":
        raise EmpiricalQueryExecutionError("ASKED_ELIGIBLE_REQUIRES_RAW_MEASURE")
    diagnostic = grain.get("diagnostic_kind")
    if diagnostic in DIAGNOSTIC_ONLY_KINDS:
        raise Pre553SemanticCollapseError("diagnostic score cannot define I03 EmpiricalFact execution")
    state_ref = _exact(grain.get("response_state_semantics_ref"), "response_state_semantics_ref")
    weight_basis = grain.get("weight_basis_id")
    if measure == "GOVERNED_WEIGHTED":
        if not isinstance(weight_basis, str) or not weight_basis.strip():
            raise EmpiricalQueryExecutionError("weighted query requires exact weight_basis_id")
        weight_basis = weight_basis.strip()
    elif weight_basis is not None:
        raise EmpiricalQueryExecutionError("RAW query may not carry a weight_basis_id")
    uncertainty = grain.get("uncertainty_method_or_typed_state", "UNCERTAINTY_UNQUANTIFIED")
    return _ExecutionProfile(mode, measure, risk, state_ref, weight_basis, canonicalize(uncertainty))


def _parse_target_plan(query: EmpiricalQuerySpec, registry: AuthorityRegistry) -> _TargetPlan:
    spec = _require_mapping(query.target_arity_and_topology, "target_arity_and_topology")
    target_refs = tuple(_exact(v, "target_refs") for v in query.target_refs)
    arity = spec.get("arity")
    if not isinstance(arity, int) or isinstance(arity, bool) or arity < 1 or arity != len(target_refs):
        raise EmpiricalQueryExecutionError("target arity must exactly equal target_refs length")
    order_semantics = spec.get("joint_order_semantics")
    if order_semantics not in JOINT_ORDER_SEMANTICS:
        raise EmpiricalQueryExecutionError("joint_order_semantics is invalid")
    components_raw = _require_sequence(spec.get("components"), "target components")
    if len(components_raw) != arity:
        raise EmpiricalQueryExecutionError("target components length must equal declared arity")

    components: list[_TargetComponent] = []
    asked = query.requested_output_grain.get(ASKED_ELIGIBLE_PROFILE_FIELD)
    if asked is not None and asked != ASKED_ELIGIBLE_POLICY:
        raise EmpiricalQueryExecutionError("unknown descriptive denominator policy")
    for idx, (raw, target_ref) in enumerate(zip(components_raw, target_refs)):
        item = _require_mapping(raw, f"target component {idx}")
        item_ref = _exact(item.get("target_ref"), f"target component {idx}.target_ref")
        if item_ref != target_ref:
            raise EmpiricalQueryResolutionError("target component exact ref disagrees with EmpiricalQuerySpec")
        topology = item.get("topology")
        if topology not in TARGET_TOPOLOGIES:
            raise UnsupportedResponseTopology(f"unsupported target topology {topology!r}")
        domain = tuple(canonicalize(v) for v in _require_sequence(
            item.get("domain", ()), f"target component {idx}.domain", allow_empty=True))
        replay_ref = _exact(item.get("target_domain_replay_ref"), "target_domain_replay_ref")
        topo_raw = item.get("topology_authority_refs")
        if topo_raw is None:
            topo_raw = [item.get("topology_authority_ref")]
        response_raw = item.get("response_semantic_authority_refs")
        if response_raw is None:
            response_raw = [item.get("response_semantic_authority_ref")]
        topo_auths = _canonical_authorities(
            _authority(v, "topology_authority_refs")
            for v in _require_sequence(topo_raw, "topology_authority_refs")
        )
        response_auths = _canonical_authorities(
            _authority(v, "response_semantic_authority_refs")
            for v in _require_sequence(response_raw, "response_semantic_authority_refs")
        )
        for ref in (*topo_auths, *response_auths):
            resolution = registry.resolve_exact(ref)
            if resolution.snapshot.typed_state != "ALLOW":
                raise Pre553AuthorityError("target topology/semantic authority is not positive")
        included_states_raw = _require_sequence(item.get("included_states"), "included_states")
        included_states = frozenset(str(x) for x in included_states_raw)
        if not included_states:
            raise EmpiricalQueryExecutionError("included_states cannot be empty")
        if asked == ASKED_ELIGIBLE_POLICY:
            try:
                enforce_asked_eligible_query_shape(
                    measure=query.requested_output_grain.get("measure_kind"),
                    topology=topology,
                    included_states=included_states,
                    domain=domain,
                )
            except AskedEligibleDistributionError as exc:
                raise EmpiricalQueryExecutionError(str(exc)) from exc
        components.append(_TargetComponent(
            target_ref=item_ref,
            topology=topology,
            domain=domain,
            target_domain_replay_ref=replay_ref,
            topology_authority_refs=topo_auths,
            response_semantic_authority_refs=response_auths,
            included_states=included_states,
        ))

    if order_semantics == "CANONICAL_SET_ORDER":
        canonical_targets = tuple(sorted(target_refs, key=lambda r: r.key))
        if target_refs != canonical_targets:
            raise EmpiricalQueryExecutionError(
                "CANONICAL_SET_ORDER target_refs must already be exact-ref sorted")

    sparse_flag = spec.get("sparse_observed_support", False)
    if type(sparse_flag) is not bool:
        raise EmpiricalQueryExecutionError("sparse_observed_support must be exact bool")
    if sparse_flag:
        from math import prod as _prod
        for idx_c, comp in enumerate(components):
            d_keys = [canonical_json(v) for v in comp.domain]
            if len(d_keys) != len(set(d_keys)):
                raise EmpiricalQueryExecutionError(f"target component {idx_c} domain contains duplicate exact states")
            if len(comp.domain) > MAX_SPARSE_COMPONENT_CARDINALITY:
                raise EmpiricalQueryExecutionError("sparse target component exceeds bounded cardinality limit")
        total_cart = 0 if any(not c.domain for c in components) else _prod(len(c.domain) for c in components)
        if total_cart > MAX_SPARSE_DESCRIPTOR_CARTESIAN_CELLS:
            raise EmpiricalQueryExecutionError("sparse joint descriptor exceeds bounded expansion ceiling")
        comp_key_sets = [{canonical_json(v) for v in c.domain} for c in components]

        def _validate_sparse_special_cells(raw_seq: Any, field_name: str) -> tuple[Any, ...]:
            normed: list[Any] = []
            seen_keys: set[str] = set()
            for v in _require_sequence(raw_seq, field_name, allow_empty=True):
                if arity > 1:
                    if not isinstance(v, (list, tuple)) or len(v) != arity:
                        raise EmpiricalQueryExecutionError(f"{field_name} cell arity mismatch")
                    c_val = canonicalize(list(v))
                    if not all(canonical_json(c_val[i]) in comp_key_sets[i] for i in range(arity)):
                        raise EmpiricalQueryExecutionError(f"{field_name} cell outside component domain")
                else:
                    raw_u = v[0] if (isinstance(v, (list, tuple)) and len(v) == 1 and components[0].topology == "SCALAR_SINGULAR") else v
                    if components[0].topology == "SCALAR_SINGULAR" and isinstance(raw_u, (list, tuple)):
                        raise EmpiricalQueryExecutionError(f"{field_name} unary scalar cell cannot be array")
                    c_val = canonicalize(raw_u)
                    if canonical_json(c_val) not in comp_key_sets[0]:
                        raise EmpiricalQueryExecutionError(f"{field_name} cell outside component domain")
                ck = canonical_json(c_val)
                if ck in seen_keys:
                    raise EmpiricalQueryExecutionError(f"duplicate cell in {field_name}")
                seen_keys.add(ck)
                normed.append(c_val)
            return tuple(normed)

        excl_cells = _validate_sparse_special_cells(
            spec.get("structural_impossibility_cells", ()), "structural_impossibility_cells"
        )
        supp_cells = _validate_sparse_special_cells(
            spec.get("suppressed_cells", ()), "suppressed_cells"
        )
        if {canonical_json(x) for x in excl_cells} & {canonical_json(x) for x in supp_cells}:
            raise EmpiricalQueryExecutionError(
                "structural_impossibility_cells and suppressed_cells must be disjoint"
            )
        comp_desc = [
            {
                "role_index": idx_c,
                "target_ref": c.target_ref.as_dict(),
                "topology": c.topology,
                "domain": list(c.domain),
                "cardinality": len(c.domain),
                "target_domain_replay_ref": c.target_domain_replay_ref.as_dict(),
            }
            for idx_c, c in enumerate(components)
        ]
        descriptor = {
            "schema": "PRE553_SPARSE_FULL_DOMAIN_DESCRIPTOR@1.0.0",
            "representation_mode": SPARSE_REPRESENTATION_MODE,
            "arity": arity,
            "joint_order_semantics": order_semantics,
            "ordered_components": comp_desc,
            "total_declared_domain_cardinality": total_cart,
            "structural_impossibility_cells": [canonicalize(x) for x in excl_cells],
            "suppressed_cells": [canonicalize(x) for x in supp_cells],
        }
        return _TargetPlan(
            components=tuple(components),
            joint_order_semantics=order_semantics,
            full_domain=(),
            domain_identity=semantic_hash(descriptor),
            sparse_observed_support=True,
            full_domain_descriptor=descriptor,
        )

    if any(not component.domain for component in components):
        full_domain: tuple[Any, ...] = ()
    elif arity == 1:
        full_domain = tuple(components[0].domain)
    else:
        explicit_joint = spec.get("joint_domain")
        if explicit_joint is not None:
            full_domain = tuple(canonicalize(v) for v in _require_sequence(
                explicit_joint, "joint_domain", allow_empty=True))
        else:
            full_domain = tuple(canonicalize(list(values)) for values in product(
                *(component.domain for component in components)))
    # Exact duplicate domain cells are a contract defect; silently collapsing them
    # would alter declared topology.
    domain_keys = [canonical_json(v) for v in full_domain]
    if len(domain_keys) != len(set(domain_keys)):
        raise EmpiricalQueryExecutionError("target domain contains duplicate exact cells")
    return _TargetPlan(
        components=tuple(components),
        joint_order_semantics=order_semantics,
        full_domain=full_domain,
        domain_identity=semantic_hash({
            "components": [
                {
                    "target_ref": c.target_ref.as_dict(),
                    "topology": c.topology,
                    "domain": list(c.domain),
                    "target_domain_replay_ref": c.target_domain_replay_ref.as_dict(),
                }
                for c in components
            ],
            "joint_order_semantics": order_semantics,
            "full_domain": list(full_domain),
        }),
    )


__all__ = [name for name in globals() if not name.startswith("__")]
