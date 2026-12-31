"""Bounded FIELD FORGE conditional-support count relation for GT2.

This module owns only the exact actor-independent relation commitment frozen as
EXACT_CONDITIONAL_SUPPORT_PROFILE_WITHIN_SCOPE@1.0.0.

It consumes an already-produced PRE553 I03 two-target joint EmpiricalFact.  It
does not execute empirical queries, reinterpret source-native states, calculate
ratios, infer order/metric/causal semantics, admit PRE-V3 structure, or create
actor facts.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from types import MappingProxyType
from typing import Any, Iterable, Mapping, Sequence

from rawlsing_next.pre553_empirical_objects import (
    AuthorityRef,
    EmpiricalFact,
    EmpiricalQuerySpec,
    ExactRef,
    canonical_json,
    canonicalize,
    exact_ref,
    semantic_hash,
)


RELATION_FAMILY = "EXACT_CONDITIONAL_SUPPORT_PROFILE_WITHIN_SCOPE@1.0.0"
SEMANTIC_OWNER = "FIELD_FORGE_ACTOR_INDEPENDENT_RELATION_OWNER"
CONDITIONER_ROLE = "CONDITIONER"
TARGET_ROLE = "TARGET"
CONDITIONER_SOURCE_NATIVE_VARIABLE = "Q86B"
TARGET_SOURCE_NATIVE_VARIABLE = "Q86A"
INFORMATION_LOSS = "NONE__REFERENCE_PRESERVING"
STATE_ORDER_SEMANTICS = "IDENTITY_ONLY__NO_ORDINAL_OR_METRIC_MEANING"
RELATION_SEMANTICS = "EXACT_CONDITIONAL_SUPPORT_COUNT_PROFILE_WITHIN_SCOPE"
FROZEN_TARGET_ORDER = "SEMANTIC_ORDERED"

NONPOSITIVE_PRODUCER_STATES = frozenset({
    "OBSERVED_ZERO",
    "ZERO_SUPPORT",
    "ZERO_OVERLAP",
    "LOW_SUPPORT",
    "NONCOMPARABLE",
    "NOT_APPLICABLE",
    "UNAVAILABLE",
    "UNCERTAINTY_UNQUANTIFIED",
    "UNRESOLVED",
    "VALID_EMPTY",
    "INTEGRITY_FAILURE",
})
ALLOWED_PRODUCER_STATES = frozenset({"SUPPORTED", *NONPOSITIVE_PRODUCER_STATES})


class FieldForgeConditionalSupportError(ValueError):
    """The frozen GT2 FIELD FORGE relation cannot be produced lawfully."""


class FieldForgePermissionWideningError(FieldForgeConditionalSupportError):
    """The relation attempted to exceed the producer permission ceiling."""


def _text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise FieldForgeConditionalSupportError(f"{name} must be non-empty")
    return value.strip()


def _permissions(values: Iterable[str], name: str) -> tuple[str, ...]:
    if isinstance(values, (str, bytes, bytearray)):
        raise FieldForgeConditionalSupportError(f"{name} must be an iterable of permission atoms")
    out = tuple(sorted({_text(v, name) for v in values}))
    if not out:
        raise FieldForgeConditionalSupportError(f"{name} may not be empty")
    return out


def _exact(value: ExactRef | Mapping[str, Any], name: str) -> ExactRef:
    try:
        return exact_ref(value, name)
    except Exception as exc:
        raise FieldForgeConditionalSupportError(str(exc)) from exc


def _exact_seq(values: Iterable[ExactRef | Mapping[str, Any]], name: str) -> tuple[ExactRef, ...]:
    refs = tuple(_exact(v, name) for v in values)
    return tuple(sorted(set(refs), key=lambda r: r.key))


def _authority_seq(values: Iterable[AuthorityRef]) -> tuple[AuthorityRef, ...]:
    refs = tuple(values)
    if not all(isinstance(ref, AuthorityRef) for ref in refs):
        raise FieldForgeConditionalSupportError("producer authority closure must use exact AuthorityRef")
    return tuple(sorted(set(refs), key=lambda r: r.key))


def _mapping(value: Any, name: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise FieldForgeConditionalSupportError(f"{name} must be a mapping")
    return value


def _sequence(value: Any, name: str, *, allow_empty: bool = False) -> Sequence[Any]:
    if isinstance(value, (str, bytes, bytearray)) or not isinstance(value, Sequence):
        raise FieldForgeConditionalSupportError(f"{name} must be a sequence")
    if not allow_empty and not value:
        raise FieldForgeConditionalSupportError(f"{name} may not be empty")
    return value


def _freeze(value: Any) -> Any:
    if isinstance(value, Mapping):
        return MappingProxyType({str(k): _freeze(v) for k, v in value.items()})
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return tuple(_freeze(v) for v in value)
    return value


def _auth_dict(ref: AuthorityRef) -> dict[str, str]:
    return ref.as_dict()


def _query_component_material(
    query: EmpiricalQuerySpec,
    *,
    conditioner_ref: ExactRef,
    target_ref: ExactRef,
) -> tuple[tuple[Any, ...], tuple[Any, ...], str]:
    spec = _mapping(query.target_arity_and_topology, "query.target_arity_and_topology")
    if spec.get("arity") != 2:
        raise FieldForgeConditionalSupportError("GT2 relation requires exact two-target query arity")
    if spec.get("joint_order_semantics") != FROZEN_TARGET_ORDER:
        raise FieldForgeConditionalSupportError(
            "GT2 Q86B->Q86A target order must be SEMANTIC_ORDERED")

    query_targets = tuple(_exact(v, "query.target_refs") for v in query.target_refs)
    if query_targets != (conditioner_ref, target_ref):
        raise FieldForgeConditionalSupportError(
            "query target role/order must be exactly [Q86B CONDITIONER, Q86A TARGET]")

    components = _sequence(spec.get("components"), "query target components")
    if len(components) != 2:
        raise FieldForgeConditionalSupportError("GT2 query requires exactly two target components")

    normalized = []
    domains = []
    for idx, (raw, expected_ref) in enumerate(zip(components, query_targets)):
        comp = _mapping(raw, f"target component {idx}")
        comp_ref = _exact(comp.get("target_ref"), f"target component {idx}.target_ref")
        if comp_ref != expected_ref:
            raise FieldForgeConditionalSupportError("target component ref/order mismatch")
        if comp.get("topology") != "SCALAR_SINGULAR":
            raise FieldForgeConditionalSupportError(
                "frozen Q86A/Q86B GT2 relation requires source-native SCALAR_SINGULAR targets")
        domain = tuple(canonicalize(v) for v in _sequence(
            comp.get("domain"), f"target component {idx}.domain"))
        if len({canonical_json(v) for v in domain}) != len(domain):
            raise FieldForgeConditionalSupportError("target domain contains duplicate exact states")
        replay_ref = _exact(
            comp.get("target_domain_replay_ref"), f"target component {idx}.target_domain_replay_ref")
        domains.append(domain)
        normalized.append({
            "target_ref": comp_ref.as_dict(),
            "topology": comp["topology"],
            "domain": list(domain),
            "target_domain_replay_ref": replay_ref.as_dict(),
        })

    cartesian_domain = tuple(canonicalize(list(v)) for v in product(*domains))
    explicit_joint = spec.get("joint_domain")
    if explicit_joint is None:
        full_domain = cartesian_domain
    else:
        full_domain = tuple(canonicalize(v) for v in _sequence(
            explicit_joint, "query target joint_domain", allow_empty=True))
        if len({canonical_json(v) for v in full_domain}) != len(full_domain):
            raise FieldForgeConditionalSupportError(
                "explicit joint domain contains duplicate exact cells")
        if {canonical_json(v) for v in full_domain} != {
            canonical_json(v) for v in cartesian_domain
        }:
            raise FieldForgeConditionalSupportError(
                "GT2 explicit joint domain must preserve the complete native Q86B x Q86A product")
    identity = semantic_hash({
        "components": normalized,
        "joint_order_semantics": FROZEN_TARGET_ORDER,
        "full_domain": list(full_domain),
    })
    return domains[0], domains[1], identity


def _validate_common_closure(
    *,
    joint_fact: EmpiricalFact,
    joint_query: EmpiricalQuerySpec,
) -> tuple[ExactRef, tuple[ExactRef, ...], tuple[AuthorityRef, ...], ExactRef, tuple[ExactRef, ...]]:
    if not isinstance(joint_fact, EmpiricalFact):
        raise FieldForgeConditionalSupportError(
            "input must be producer-owned EmpiricalFact@1.0.0")
    if not isinstance(joint_query, EmpiricalQuerySpec):
        raise FieldForgeConditionalSupportError(
            "joint_query must be exact EmpiricalQuerySpec@1.0.0")
    if semantic_hash(joint_fact.semantic_projection()) != joint_fact.content_hash:
        raise FieldForgeConditionalSupportError("producer EmpiricalFact semantic identity mismatch")
    if semantic_hash(joint_query.semantic_projection()) != joint_query.content_hash:
        raise FieldForgeConditionalSupportError("producer EmpiricalQuerySpec semantic identity mismatch")
    if joint_fact.typed_state not in ALLOWED_PRODUCER_STATES:
        raise FieldForgeConditionalSupportError(
            f"unsupported producer typed_state {joint_fact.typed_state!r}")

    fact_query_ref = _exact(joint_fact.empirical_query_spec_ref, "fact.empirical_query_spec_ref")
    if fact_query_ref != joint_query.ref:
        raise FieldForgeConditionalSupportError(
            "producer fact does not bind the supplied exact query identity")

    fact_risk = _exact(joint_fact.risk_set_ref, "fact.risk_set_ref")
    query_risk = _exact(joint_query.risk_set_ref, "query.risk_set_ref")
    if fact_risk != query_risk:
        raise FieldForgeConditionalSupportError("producer fact/query risk-set mismatch")

    fact_universes = _exact_seq(joint_fact.empirical_universe_refs, "fact.empirical_universe_refs")
    query_universes = _exact_seq(joint_query.empirical_universe_refs, "query.empirical_universe_refs")
    if fact_universes != query_universes or len(fact_universes) != 1:
        raise FieldForgeConditionalSupportError(
            "GT2 relation requires one exact identical SINGLE_UNIVERSE scope")

    grain = _mapping(joint_query.requested_output_grain, "query.requested_output_grain")
    if grain.get("source_scope_mode") != "SINGLE_UNIVERSE":
        raise FieldForgeConditionalSupportError("GT2 relation requires SINGLE_UNIVERSE")
    if grain.get("measure_kind") != "RAW":
        raise FieldForgeConditionalSupportError("GT2 relation is RAW/unweighted only")
    if getattr(joint_fact, "source_scope_mode", None) not in (None, "SINGLE_UNIVERSE"):
        raise FieldForgeConditionalSupportError("producer fact source scope is not SINGLE_UNIVERSE")
    if getattr(joint_fact, "measure_kind", None) not in (None, "RAW"):
        raise FieldForgeConditionalSupportError("producer fact is not RAW")
    if joint_fact.weighted_numerator_support_if_authorized is not None:
        raise FieldForgeConditionalSupportError("GT2 relation may not consume weighted numerator")
    if joint_fact.weighted_denominator_support_if_authorized is not None:
        raise FieldForgeConditionalSupportError("GT2 relation may not consume weighted denominator")

    authorities = _authority_seq(joint_fact.authority_snapshot_refs)
    query_authorities = _authority_seq(joint_query.authority_snapshot_refs)
    if not set(query_authorities).issubset(set(authorities)):
        raise FieldForgeConditionalSupportError(
            "producer fact authority closure does not preserve query authorities")

    replay_ref = _exact(joint_fact.replay_ref, "fact.replay_ref")
    if isinstance(joint_fact.producer_replay_locator_or_reference_root, ExactRef):
        if joint_fact.producer_replay_locator_or_reference_root != replay_ref:
            raise FieldForgeConditionalSupportError(
                "producer replay root differs from exact fact replay_ref")
    else:
        if _exact(joint_fact.producer_replay_locator_or_reference_root, "fact replay root") != replay_ref:
            raise FieldForgeConditionalSupportError(
                "producer replay root differs from exact fact replay_ref")

    dependencies = _exact_seq(joint_fact.dependency_refs, "fact.dependency_refs")
    if joint_query.ref not in dependencies or replay_ref not in dependencies:
        raise FieldForgeConditionalSupportError(
            "producer fact dependency closure omits query or replay identity")

    provenance = _exact_seq(
        joint_fact.source_empirical_provenance_refs, "fact.source_empirical_provenance_refs")
    if not provenance:
        raise FieldForgeConditionalSupportError("producer fact provenance closure is empty")
    if not set(provenance).issubset(set(dependencies)):
        raise FieldForgeConditionalSupportError(
            "producer provenance refs are not retained in fact dependency closure")

    return fact_risk, fact_universes, authorities, replay_ref, provenance


def _cell_profile(
    *,
    joint_fact: EmpiricalFact,
    conditioner_domain: tuple[Any, ...],
    target_domain: tuple[Any, ...],
    expected_domain_identity: str,
) -> tuple[Mapping[str, Any], ...]:
    topology = _mapping(joint_fact.target_topology, "fact.target_topology")
    if topology.get("arity") != 2:
        raise FieldForgeConditionalSupportError("positive GT2 fact target topology arity mismatch")
    if topology.get("joint_order_semantics") != FROZEN_TARGET_ORDER:
        raise FieldForgeConditionalSupportError("positive GT2 fact target role/order mismatch")
    if topology.get("target_domain_identity") != expected_domain_identity:
        raise FieldForgeConditionalSupportError("producer target-domain identity mismatch")
    if getattr(joint_fact, "target_domain_identity", expected_domain_identity) != expected_domain_identity:
        raise FieldForgeConditionalSupportError("producer target-domain identity closure mismatch")

    rows = _sequence(
        topology.get("complete_cell_semantic_projection"),
        "fact.target_topology.complete_cell_semantic_projection",
        allow_empty=True,
    )
    expected_cells = tuple((c, t) for c in conditioner_domain for t in target_domain)
    expected_keys = {canonical_json([c, t]) for c, t in expected_cells}
    seen: dict[str, Mapping[str, Any]] = {}

    for raw in rows:
        row = _mapping(raw, "joint cell")
        cell = _sequence(row.get("cell"), "joint cell identity")
        if len(cell) != 2:
            raise FieldForgeConditionalSupportError("joint cell must contain Q86B,Q86A states")
        key = canonical_json([canonicalize(cell[0]), canonicalize(cell[1])])
        if key not in expected_keys or key in seen:
            raise FieldForgeConditionalSupportError("joint cell domain is incomplete, duplicated, or tampered")
        count = row.get("raw_numerator_support")
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            raise FieldForgeConditionalSupportError("joint support count must be nonnegative exact integer")
        cell_state = row.get("cell_state")
        if count == 0 and cell_state not in {
            "OBSERVED_ZERO_IN_SUPPORTED_RISK_SET", "ZERO_SUPPORT"
        }:
            raise FieldForgeConditionalSupportError("zero joint count has inconsistent cell state")
        if count > 0 and cell_state != "OBSERVED_POSITIVE":
            raise FieldForgeConditionalSupportError("positive joint count has inconsistent cell state")
        seen[key] = row

    if set(seen) != expected_keys:
        raise FieldForgeConditionalSupportError(
            "producer joint fact does not preserve the complete native Q86B x Q86A domain")

    total = sum(int(seen[canonical_json([c, t])]["raw_numerator_support"])
                for c, t in expected_cells)
    if total != joint_fact.raw_numerator_support:
        raise FieldForgeConditionalSupportError(
            "joint cell counts do not equal producer raw numerator support")
    if getattr(joint_fact, "raw_resolved_target_support", total) != total:
        raise FieldForgeConditionalSupportError(
            "joint cell counts do not equal producer resolved target support")
    if total > joint_fact.raw_denominator_support:
        raise FieldForgeConditionalSupportError(
            "joint cell counts exceed producer risk-set denominator")

    profile = []
    for condition_state in conditioner_domain:
        target_counts = []
        denominator = 0
        for target_state in target_domain:
            row = seen[canonical_json([condition_state, target_state])]
            count = int(row["raw_numerator_support"])
            denominator += count
            target_counts.append({
                "target_state": canonicalize(target_state),
                "joint_support_count": count,
                "cell_state": row["cell_state"],
            })
        profile.append({
            "condition_state": canonicalize(condition_state),
            "condition_denominator_support": denominator,
            "target_counts": tuple(target_counts),
        })
    return tuple(_freeze(row) for row in profile)


@dataclass(frozen=True)
class ExactConditionalSupportProfile:
    """Immutable FIELD FORGE relation/result at the frozen GT2 relation grain."""

    typed_state: str
    producer_state_blocking: bool
    conditioner_ref: ExactRef
    target_ref: ExactRef
    conditioner_domain: tuple[Any, ...]
    target_domain: tuple[Any, ...]
    target_domain_identity: str
    risk_set_ref: ExactRef
    empirical_universe_refs: tuple[ExactRef, ...]
    producer_fact_ref: ExactRef
    producer_query_ref: ExactRef
    producer_authority_refs: tuple[AuthorityRef, ...]
    producer_provenance_refs: tuple[ExactRef, ...]
    producer_replay_ref: ExactRef
    producer_permission_ceiling: tuple[str, ...]
    relation_permission_ceiling: tuple[str, ...]
    conditional_count_profile: tuple[Mapping[str, Any], ...]
    content_hash: str
    object_id: str

    def __post_init__(self) -> None:
        if self.typed_state not in ALLOWED_PRODUCER_STATES:
            raise FieldForgeConditionalSupportError(
                f"invalid relation typed_state {self.typed_state!r}")
        if self.producer_state_blocking != (self.typed_state != "SUPPORTED"):
            raise FieldForgeConditionalSupportError(
                "producer_state_blocking must exactly reflect producer typed state")
        if not set(self.relation_permission_ceiling).issubset(
            set(self.producer_permission_ceiling)
        ):
            raise FieldForgePermissionWideningError(
                "stored relation permission exceeds producer permission ceiling")
        if self.producer_state_blocking and self.conditional_count_profile:
            raise FieldForgeConditionalSupportError(
                "blocked relation/result may not carry a positive count profile")
        digest = semantic_hash(self.semantic_projection())
        expected_id = f"urn:rawlsing:field-forge:conditional-support:sha256:{digest}"
        if self.content_hash != digest or self.object_id != expected_id:
            raise FieldForgeConditionalSupportError(
                "relation object_id/content_hash do not match deterministic semantic projection")

    @property
    def family(self) -> str:
        return RELATION_FAMILY

    @property
    def semantic_owner(self) -> str:
        return SEMANTIC_OWNER

    @property
    def ref(self) -> ExactRef:
        return ExactRef(RELATION_FAMILY, self.object_id, self.content_hash)

    def semantic_projection(self) -> dict[str, Any]:
        return {
            "relation_family": RELATION_FAMILY,
            "semantic_owner": SEMANTIC_OWNER,
            "relation_semantics": RELATION_SEMANTICS,
            "typed_state": self.typed_state,
            "producer_state_blocking": self.producer_state_blocking,
            "roles": {
                CONDITIONER_ROLE: {
                    "source_native_variable": CONDITIONER_SOURCE_NATIVE_VARIABLE,
                    "ref": self.conditioner_ref.as_dict(),
                },
                TARGET_ROLE: {
                    "source_native_variable": TARGET_SOURCE_NATIVE_VARIABLE,
                    "ref": self.target_ref.as_dict(),
                },
            },
            "participant_cardinality": 2,
            "participant_role_order": [CONDITIONER_ROLE, TARGET_ROLE],
            "state_order_semantics": STATE_ORDER_SEMANTICS,
            "conditioner_domain": canonicalize(self.conditioner_domain),
            "target_domain": canonicalize(self.target_domain),
            "target_domain_identity": self.target_domain_identity,
            "risk_set_ref": self.risk_set_ref.as_dict(),
            "empirical_universe_refs": [r.as_dict() for r in self.empirical_universe_refs],
            "producer_fact_ref": self.producer_fact_ref.as_dict(),
            "producer_query_ref": self.producer_query_ref.as_dict(),
            "producer_authority_refs": [_auth_dict(r) for r in self.producer_authority_refs],
            "producer_provenance_refs": [r.as_dict() for r in self.producer_provenance_refs],
            "producer_replay_ref": self.producer_replay_ref.as_dict(),
            "producer_permission_ceiling": list(self.producer_permission_ceiling),
            "relation_permission_ceiling": list(self.relation_permission_ceiling),
            "information_loss": INFORMATION_LOSS,
            "conditional_count_profile": canonicalize(self.conditional_count_profile),
            "anti_inferences": [
                "CONDITIONER != CAUSE",
                "TARGET != EFFECT",
                "CONDITIONAL_SUPPORT_PROFILE != CONDITIONAL_REDISTRIBUTION_MECHANISM",
                "CONDITIONAL_SUPPORT_PROFILE != PRESSURE_PATHWAY",
                "CONDITIONAL_SUPPORT_PROFILE != STRUCTURAL_MECHANISM",
                "POPULATION_FACT != ACTOR_FACT",
            ],
        }

    def as_dict(self) -> dict[str, Any]:
        return {
            **self.semantic_projection(),
            "object_id": self.object_id,
            "content_hash": self.content_hash,
        }


def produce_exact_conditional_support_profile(
    *,
    joint_fact: EmpiricalFact,
    joint_query: EmpiricalQuerySpec,
    conditioner_ref: ExactRef | Mapping[str, Any],
    target_ref: ExactRef | Mapping[str, Any],
    producer_permission_ceiling: Iterable[str],
    relation_permission_ceiling: Iterable[str] | None = None,
) -> ExactConditionalSupportProfile:
    """Produce the frozen Q86B-conditioned Q86A count profile.

    The function never computes a ratio.  A nonpositive producer fact yields an
    immutable typed blocking relation/result with an empty count profile rather
    than being promoted to a positive relation.
    """
    conditioner = _exact(conditioner_ref, "conditioner_ref")
    target = _exact(target_ref, "target_ref")
    producer_permissions = _permissions(
        producer_permission_ceiling, "producer_permission_ceiling")
    relation_permissions = (
        producer_permissions
        if relation_permission_ceiling is None
        else _permissions(relation_permission_ceiling, "relation_permission_ceiling")
    )
    if not set(relation_permissions).issubset(set(producer_permissions)):
        raise FieldForgePermissionWideningError(
            "FIELD FORGE relation permission may narrow but never widen producer permission")

    risk_ref, universes, authorities, replay_ref, provenance = _validate_common_closure(
        joint_fact=joint_fact, joint_query=joint_query)
    conditioner_domain, target_domain, domain_identity = _query_component_material(
        joint_query, conditioner_ref=conditioner, target_ref=target)

    producer_blocking = joint_fact.typed_state != "SUPPORTED"
    if producer_blocking:
        profile: tuple[Mapping[str, Any], ...] = ()
    else:
        if joint_fact.raw_denominator_support <= 0:
            raise FieldForgeConditionalSupportError(
                "SUPPORTED producer fact requires positive exact denominator")
        profile = _cell_profile(
            joint_fact=joint_fact,
            conditioner_domain=conditioner_domain,
            target_domain=target_domain,
            expected_domain_identity=domain_identity,
        )

    projection = {
        "relation_family": RELATION_FAMILY,
        "semantic_owner": SEMANTIC_OWNER,
        "relation_semantics": RELATION_SEMANTICS,
        "typed_state": joint_fact.typed_state,
        "producer_state_blocking": producer_blocking,
        "roles": {
            CONDITIONER_ROLE: {
                "source_native_variable": CONDITIONER_SOURCE_NATIVE_VARIABLE,
                "ref": conditioner.as_dict(),
            },
            TARGET_ROLE: {
                "source_native_variable": TARGET_SOURCE_NATIVE_VARIABLE,
                "ref": target.as_dict(),
            },
        },
        "participant_cardinality": 2,
        "participant_role_order": [CONDITIONER_ROLE, TARGET_ROLE],
        "state_order_semantics": STATE_ORDER_SEMANTICS,
        "conditioner_domain": canonicalize(conditioner_domain),
        "target_domain": canonicalize(target_domain),
        "target_domain_identity": domain_identity,
        "risk_set_ref": risk_ref.as_dict(),
        "empirical_universe_refs": [r.as_dict() for r in universes],
        "producer_fact_ref": joint_fact.ref.as_dict(),
        "producer_query_ref": joint_query.ref.as_dict(),
        "producer_authority_refs": [_auth_dict(r) for r in authorities],
        "producer_provenance_refs": [r.as_dict() for r in provenance],
        "producer_replay_ref": replay_ref.as_dict(),
        "producer_permission_ceiling": list(producer_permissions),
        "relation_permission_ceiling": list(relation_permissions),
        "information_loss": INFORMATION_LOSS,
        "conditional_count_profile": canonicalize(profile),
        "anti_inferences": [
            "CONDITIONER != CAUSE",
            "TARGET != EFFECT",
            "CONDITIONAL_SUPPORT_PROFILE != CONDITIONAL_REDISTRIBUTION_MECHANISM",
            "CONDITIONAL_SUPPORT_PROFILE != PRESSURE_PATHWAY",
            "CONDITIONAL_SUPPORT_PROFILE != STRUCTURAL_MECHANISM",
            "POPULATION_FACT != ACTOR_FACT",
        ],
    }
    digest = semantic_hash(projection)
    object_id = f"urn:rawlsing:field-forge:conditional-support:sha256:{digest}"
    return ExactConditionalSupportProfile(
        typed_state=joint_fact.typed_state,
        producer_state_blocking=producer_blocking,
        conditioner_ref=conditioner,
        target_ref=target,
        conditioner_domain=tuple(_freeze(v) for v in conditioner_domain),
        target_domain=tuple(_freeze(v) for v in target_domain),
        target_domain_identity=domain_identity,
        risk_set_ref=risk_ref,
        empirical_universe_refs=universes,
        producer_fact_ref=joint_fact.ref,
        producer_query_ref=joint_query.ref,
        producer_authority_refs=authorities,
        producer_provenance_refs=provenance,
        producer_replay_ref=replay_ref,
        producer_permission_ceiling=producer_permissions,
        relation_permission_ceiling=relation_permissions,
        conditional_count_profile=profile,
        content_hash=digest,
        object_id=object_id,
    )


def replay_exact_conditional_support_profile(
    *,
    expected_ref: ExactRef | Mapping[str, Any],
    **kwargs: Any,
) -> ExactConditionalSupportProfile:
    """Reconstruct and require exact deterministic relation identity."""
    expected = _exact(expected_ref, "expected_ref")
    result = produce_exact_conditional_support_profile(**kwargs)
    if result.ref != expected:
        raise FieldForgeConditionalSupportError(
            "deterministic relation replay mismatch: exact identity differs")
    return result


# ============================================================================
# Order 9 (R18) T36 — FFX A/B/C & GT12/GT34/GF1/SDTF/FIABC Demand-Scoped Parity
# ============================================================================

FFX_COMPARISON_FAMILIES: tuple[str, ...] = (
    "FFX_A_CONFIGURATIONS",
    "FFX_B_LOCAL_GEOMETRY",
    "FFX_C_REDISTRIBUTION",
)
SCOPED_HISTORICAL_IMPORTS: frozenset[str] = frozenset({
    "GT12",
    "GT34",
    "GF1",
    "SDTF",
    "FIABC",
})
FFIF012D_16_ABLATION_MASKS: tuple[str, ...] = tuple(f"{i:04b}" for i in range(16))


def _req_clean_token_t36(val: Any, label: str) -> str:
    if type(val) is not str or not val or val != val.strip():
        raise FieldForgeConditionalSupportError(f"{label} must be a non-empty unpadded str")
    return val


@dataclass(frozen=True)
class FFXHistoricalDispositionReceipt:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        from rawlsing_next.pre553_empirical_objects import canonical_json
        if type(self.payload_json) is not str or not self.payload_json:
            raise FieldForgeConditionalSupportError("payload_json must be non-empty str")
        if type(self.content_hash) is not str or len(self.content_hash) != 64:
            raise FieldForgeConditionalSupportError("content_hash must be 64-hex str")
        try:
            import json as _json
            parsed = _json.loads(self.payload_json)
        except Exception as exc:
            raise FieldForgeConditionalSupportError("payload_json must be valid canonical JSON") from exc
        if canonical_json(parsed) != self.payload_json or semantic_hash(parsed) != self.content_hash:
            raise FieldForgeConditionalSupportError("FFXHistoricalDispositionReceipt payload/hash integrity mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            "FFX_HISTORICAL_DISPOSITION_RECEIPT",
            f"urn:rawlsing:ffx:disposition:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> Mapping[str, Any]:
        import json as _json
        return _freeze(_json.loads(self.payload_json))


def scope_ffx_and_historical_imports(
    *,
    ffx_reader_comparisons: Mapping[str, Mapping[str, Any]],
    historical_candidates: Sequence[Mapping[str, Any]],
    select_ffif012d_ablations: bool = False,
    ffif012d_ablation_rows: Sequence[Mapping[str, Any]] = (),
    collapse_to_scalar: bool = False,
) -> FFXHistoricalDispositionReceipt:
    """Compare FFX A/B/C with current readers and scope GT12/GT34/GF1/SDTF/FIABC by unmet behavior (T36)."""
    from rawlsing_next.pre553_empirical_objects import canonical_json

    if type(collapse_to_scalar) is not bool or collapse_to_scalar:
        raise FieldForgeConditionalSupportError("T36 forbids scalar collapse of FFX configuration/geometry/redistribution")
    if type(select_ffif012d_ablations) is not bool:
        raise FieldForgeConditionalSupportError("select_ffif012d_ablations must be bool")
    if not isinstance(ffx_reader_comparisons, Mapping) or set(ffx_reader_comparisons.keys()) != set(FFX_COMPARISON_FAMILIES):
        raise FieldForgeConditionalSupportError(
            f"ffx_reader_comparisons must cover exact families {FFX_COMPARISON_FAMILIES}"
        )

    ffx_ledger: dict[str, dict[str, Any]] = {}
    for fam in FFX_COMPARISON_FAMILIES:
        entry = ffx_reader_comparisons[fam]
        if not isinstance(entry, Mapping):
            raise FieldForgeConditionalSupportError(f"FFX comparison entry {fam} must be a Mapping")
        owner_mod = _req_clean_token_t36(entry.get("current_reader_owner"), f"{fam}.current_reader_owner")
        parity_mode = _req_clean_token_t36(entry.get("parity_disposition"), f"{fam}.parity_disposition")
        if parity_mode not in {"COVERED_BY_CURRENT_READER", "BOUNDED_DELTA_ON_CURRENT_OWNER"}:
            raise FieldForgeConditionalSupportError(f"Unsupported FFX parity_disposition: {parity_mode}")
        if "scalar_score" in entry or "hegemony_score" in entry:
            raise FieldForgeConditionalSupportError(f"Scalar collapse field forbidden in {fam}")
        ffx_ledger[fam] = {
            "current_reader_owner": owner_mod,
            "parity_disposition": parity_mode,
            "preserved_semantics": _req_clean_token_t36(entry.get("preserved_semantics"), f"{fam}.preserved_semantics"),
        }

    if isinstance(historical_candidates, (str, bytes)) or not isinstance(historical_candidates, Sequence):
        raise FieldForgeConditionalSupportError("historical_candidates must be a Sequence of Mappings")
    seen_mods: set[str] = set()
    scoped_decisions: list[dict[str, Any]] = []
    for row in historical_candidates:
        if not isinstance(row, Mapping):
            raise FieldForgeConditionalSupportError("historical candidate entry must be a Mapping")
        mod_id = _req_clean_token_t36(row.get("historical_module"), "historical_module")
        if mod_id not in SCOPED_HISTORICAL_IMPORTS:
            raise FieldForgeConditionalSupportError(f"Unknown historical import candidate: {mod_id}")
        if mod_id in seen_mods:
            raise FieldForgeConditionalSupportError(f"Duplicate historical import candidate: {mod_id}")
        seen_mods.add(mod_id)
        unmet = row.get("has_unmet_behavior")
        changed_read = row.get("changes_first_read")
        requested_action = _req_clean_token_t36(row.get("requested_action"), f"{mod_id}.requested_action")
        if type(unmet) is not bool or type(changed_read) is not bool:
            raise FieldForgeConditionalSupportError(f"{mod_id} has_unmet_behavior and changes_first_read must be bool")
        if requested_action == "IMPORT_OR_BUILD":
            if not unmet:
                raise FieldForgeConditionalSupportError(
                    f"Named historical module {mod_id} alone creates no build requirement without unmet behavior"
                )
            if not changed_read:
                raise FieldForgeConditionalSupportError(
                    f"Historical path {mod_id} rejected: alternate path lacks a changed first read"
                )
            witness = _req_clean_token_t36(row.get("first_read_delta_witness"), f"{mod_id}.first_read_delta_witness")
            owner_target = _req_clean_token_t36(row.get("modern_owner"), f"{mod_id}.modern_owner")
            disposition = "SCOPED_DELTA_ADMITTED_ON_MODERN_OWNER"
        elif requested_action == "RETAIN_CURRENT_OWNER_NO_IMPORT":
            witness = "NONE_REQUIRED"
            owner_target = _req_clean_token_t36(row.get("modern_owner"), f"{mod_id}.modern_owner")
            disposition = "NO_BUILD_REQUIREMENT_EXISTING_READER_SUFFICIENT"
        else:
            raise FieldForgeConditionalSupportError(f"Invalid requested_action for {mod_id}: {requested_action}")
        owner_norm = owner_target.replace("\\", "/").lower()
        owner_base = owner_norm.rsplit("/", 1)[-1]
        if (
            "authored_world_handoff" in owner_norm
            or "relational_context" in owner_norm
            or owner_base.startswith("test_")
            or "_test_only_" in owner_norm
        ):
            raise FieldForgeConditionalSupportError(
                f"Closed-actor or test-only modern_owner forbidden for {mod_id}: {owner_target}"
            )
        scoped_decisions.append({
            "historical_module": mod_id,
            "has_unmet_behavior": unmet,
            "changes_first_read": changed_read,
            "disposition": disposition,
            "modern_owner": owner_target,
            "first_read_delta_witness": witness,
        })

    if seen_mods != set(SCOPED_HISTORICAL_IMPORTS):
        raise FieldForgeConditionalSupportError(
            f"All 5 historical candidates {sorted(SCOPED_HISTORICAL_IMPORTS)} must be explicitly dispositioned"
        )

    ablation_ledger: list[dict[str, Any]] = []
    if not select_ffif012d_ablations:
        if isinstance(ffif012d_ablation_rows, (str, bytes)) or not isinstance(ffif012d_ablation_rows, Sequence):
            raise FieldForgeConditionalSupportError("ffif012d_ablation_rows must be a Sequence")
        if len(ffif012d_ablation_rows) > 0:
            raise FieldForgeConditionalSupportError(
                "Non-empty ffif012d_ablation_rows forbidden when select_ffif012d_ablations is False"
            )
    if select_ffif012d_ablations:
        if isinstance(ffif012d_ablation_rows, (str, bytes)) or not isinstance(ffif012d_ablation_rows, Sequence):
            raise FieldForgeConditionalSupportError("ffif012d_ablation_rows must be a Sequence")
        by_mask: dict[str, dict[str, Any]] = {}
        for ab in ffif012d_ablation_rows:
            if not isinstance(ab, Mapping):
                raise FieldForgeConditionalSupportError("ablation row must be a Mapping")
            mask = _req_clean_token_t36(ab.get("ablation_mask"), "ablation_mask")
            if mask not in FFIF012D_16_ABLATION_MASKS or mask in by_mask:
                raise FieldForgeConditionalSupportError(f"Invalid or duplicate FFIF012D ablation_mask: {mask}")
            first_read_hash = _req_clean_token_t36(ab.get("first_read_digest"), f"ablation[{mask}].first_read_digest")
            retained_cells = ab.get("retained_cell_count")
            if type(retained_cells) is not int or retained_cells < 0:
                raise FieldForgeConditionalSupportError(f"ablation[{mask}].retained_cell_count must be non-negative int")
            by_mask[mask] = {
                "ablation_mask": mask,
                "retained_cell_count": retained_cells,
                "first_read_digest": first_read_hash,
            }
        if tuple(sorted(by_mask.keys())) != FFIF012D_16_ABLATION_MASKS:
            raise FieldForgeConditionalSupportError("When selected, all 16 FFIF012D 4-bit ablations (0000..1111) must be captured")
        ablation_ledger = [by_mask[m] for m in FFIF012D_16_ABLATION_MASKS]

    doc = {
        "contract": "FFX_HISTORICAL_BRIDGE_PARITY_DISPOSITION@1.0.0",
        "ffx_comparisons": ffx_ledger,
        "scoped_historical_candidates": sorted(scoped_decisions, key=lambda x: x["historical_module"]),
        "ffif012d_ablations_selected": select_ffif012d_ablations,
        "ffif012d_ablation_count": len(ablation_ledger),
        "ffif012d_ablations": ablation_ledger,
        "scalar_collapse_rejected": True,
    }
    return FFXHistoricalDispositionReceipt(canonical_json(doc), semantic_hash(doc))


__all__ = [
    "RELATION_FAMILY",
    "SEMANTIC_OWNER",
    "CONDITIONER_ROLE",
    "TARGET_ROLE",
    "CONDITIONER_SOURCE_NATIVE_VARIABLE",
    "TARGET_SOURCE_NATIVE_VARIABLE",
    "INFORMATION_LOSS",
    "STATE_ORDER_SEMANTICS",
    "ExactConditionalSupportProfile",
    "FieldForgeConditionalSupportError",
    "FieldForgePermissionWideningError",
    "produce_exact_conditional_support_profile",
    "replay_exact_conditional_support_profile",
    "FFX_COMPARISON_FAMILIES",
    "SCOPED_HISTORICAL_IMPORTS",
    "FFIF012D_16_ABLATION_MASKS",
    "FFXHistoricalDispositionReceipt",
    "scope_ffx_and_historical_imports",
]
