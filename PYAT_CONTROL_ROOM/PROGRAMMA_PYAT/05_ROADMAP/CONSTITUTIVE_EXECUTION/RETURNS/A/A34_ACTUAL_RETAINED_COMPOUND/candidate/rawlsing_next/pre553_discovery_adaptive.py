"""PRE553 adaptive exploratory discovery scheduling and deterministic replay.

This is the inherited second discovery mode, separate from exact-bounded I05.
Adaptive exploration schedules only sealed evaluation units. Results may add or
prioritize later units only after the current unit closes. Partial/unvisited
territory remains unknown and can never become a negative empirical claim.
Search ranking has zero semantic-truth authority; learned facts still require
the normal exact empirical validation/authority path. This module has no
actor/V3 effect and does not import or mutate exact I05 internals.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable, Mapping, Sequence

from rawlsing_next.pre553_empirical_authority import (
    AuthorityRegistry,
    Pre553AuthorityError,
    validate_object_authority_closure,
)
from rawlsing_next.pre553_empirical_objects import (
    DiscoveryAuthority,
    ExactRef,
    Pre553IntegrityError,
    ReplayReceipt,
    canonical_json,
    canonicalize,
    exact_ref,
    semantic_hash,
)

ADAPTIVE_DISCOVERY_CONTRACT_ID = "PRE553_ADAPTIVE_EXPLORATORY_DISCOVERY@1.0.0"
ADAPTIVE_SEARCH_SCHEMA = "PRE553_ADAPTIVE_SEARCH_UNIVERSE@1.0.0"
ADAPTIVE_SEARCH_POLICY_SCHEMA = "PRE553_ADAPTIVE_SEARCH_POLICY@1.0.0"
ADAPTIVE_COVERAGE_CLAIM = "EXACT_RESULTS__NONEXHAUSTIVE_FRONTIER_COVERAGE"
SEALED_UNIT_COVERAGE = "COMPLETE_SEALED_EVALUATION_UNIT"
TIE_ORDER_RULE = "HEURISTIC_RANK_DESC_THEN_UNIT_REF"
RANKING_RULE = "DECLARED_HEURISTIC_RANK_DESC_THEN_UNIT_REF"
PRUNING_KIND = "ADAPTIVE_PARTIAL_SEARCH_BETWEEN_SEALED_UNITS"

SEARCH_COMPLETENESS_STATES = frozenset({
    "PARTIAL_BUDGET_EXHAUSTED",
    "PARTIAL_INTERRUPTED",
    "EXPLORATORY_POLICY_FRONTIER_EXHAUSTED",
})
PARTIAL_SEARCH_STATES = frozenset({"PARTIAL_BUDGET_EXHAUSTED", "PARTIAL_INTERRUPTED"})

ADAPTIVE_SEARCH_COMPLETENESS_CONTRACT: Mapping[str, Any] = {
    "schema": "PRE553_ADAPTIVE_SEARCH_COMPLETENESS@1.0.0",
    "authoritative_exact_mode": "UNCHANGED_PRE553_I05_EXACT_BOUNDED_DISCOVERY@1.0.0",
    "adaptive_mode": ADAPTIVE_DISCOVERY_CONTRACT_ID,
    "unit_rule": "one unit is fully sealed before any result-driven frontier change",
    "partial_negative_rule": "FORBIDDEN",
    "unvisited_state": "EXPLICIT_UNKNOWN_UNVISITED",
    "ranking_authority": "SEARCH_ORDER_ONLY__NEVER_EMPIRICAL_OR_STRUCTURAL_TRUTH",
    "terminal_exhaustion_meaning": (
        "all units reachable under the frozen exploratory policy were visited; "
        "this is not authoritative global empirical absence"
    ),
    "promotion_rule": "EXACT_EMPIRICAL_VALIDATION_AND_AUTHORITY_REQUIRED_OUTSIDE_THIS_SERVICE",
    "actor_v3_effect": False,
}


class AdaptiveDiscoveryError(Pre553IntegrityError):
    pass


class AdaptiveSearchIdentityError(AdaptiveDiscoveryError):
    pass


class PartialSearchNegativeError(AdaptiveDiscoveryError):
    pass


def _text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AdaptiveDiscoveryError(f"{name} must be a non-empty string")
    return value.strip()


def _mapping(value: Any, name: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise AdaptiveDiscoveryError(f"{name} must be an exact mapping")
    return value


def _sequence(value: Any, name: str, *, allow_empty: bool = False) -> Sequence[Any]:
    if isinstance(value, (str, bytes, bytearray)) or not isinstance(value, Sequence):
        raise AdaptiveDiscoveryError(f"{name} must be a sequence")
    if not allow_empty and not value:
        raise AdaptiveDiscoveryError(f"{name} may not be empty")
    return value


def _derived_ref(kind: str, namespace: str, material: Any) -> ExactRef:
    digest = semantic_hash(material)
    return ExactRef(kind, f"urn:rawlsing:pre553:adaptive:{namespace}:sha256:{digest}", digest)


def _canonical_refs(values: Iterable[ExactRef]) -> tuple[ExactRef, ...]:
    return tuple(sorted(set(values), key=lambda ref: ref.key))


def _optional_ref(value: Any, name: str) -> ExactRef | None:
    return None if value is None else exact_ref(value, name)


@dataclass(frozen=True)
class AdaptiveExplorationUnit:
    """Opaque sealed evaluation request; heuristic_rank affects search order only."""
    unit_ref: ExactRef
    proposal_rule_ref: ExactRef
    generation: int
    heuristic_rank: int
    determinant_refs: tuple[ExactRef, ...]
    parent_unit_ref: ExactRef | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "unit_ref", exact_ref(self.unit_ref, "unit_ref"))
        object.__setattr__(self, "proposal_rule_ref", exact_ref(self.proposal_rule_ref, "proposal_rule_ref"))
        if not isinstance(self.generation, int) or isinstance(self.generation, bool) or self.generation < 0:
            raise AdaptiveDiscoveryError("generation must be a nonnegative exact integer")
        if not isinstance(self.heuristic_rank, int) or isinstance(self.heuristic_rank, bool):
            raise AdaptiveDiscoveryError("heuristic_rank must be an exact integer")
        refs = _canonical_refs(exact_ref(ref, "determinant_ref") for ref in self.determinant_refs)
        if not refs:
            raise AdaptiveDiscoveryError("exploration unit requires determinant_refs")
        object.__setattr__(self, "determinant_refs", refs)
        parent = _optional_ref(self.parent_unit_ref, "parent_unit_ref")
        object.__setattr__(self, "parent_unit_ref", parent)
        if self.generation == 0 and parent is not None:
            raise AdaptiveDiscoveryError("generation-0 root unit cannot have parent_unit_ref")
        if self.generation > 0 and parent is None:
            raise AdaptiveDiscoveryError("non-root exploration unit requires exact parent_unit_ref")

    def as_dict(self) -> dict[str, Any]:
        return canonicalize({
            "unit_ref": self.unit_ref,
            "proposal_rule_ref": self.proposal_rule_ref,
            "generation": self.generation,
            "heuristic_rank": self.heuristic_rank,
            "determinant_refs": self.determinant_refs,
            "parent_unit_ref": self.parent_unit_ref,
        })

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "AdaptiveExplorationUnit":
        value = _mapping(value, "AdaptiveExplorationUnit")
        return cls(
            unit_ref=exact_ref(value.get("unit_ref"), "unit_ref"),
            proposal_rule_ref=exact_ref(value.get("proposal_rule_ref"), "proposal_rule_ref"),
            generation=value.get("generation"),
            heuristic_rank=value.get("heuristic_rank"),
            determinant_refs=tuple(
                exact_ref(ref, "determinant_ref")
                for ref in _sequence(value.get("determinant_refs", ()), "determinant_refs")
            ),
            parent_unit_ref=_optional_ref(value.get("parent_unit_ref"), "parent_unit_ref"),
        )


@dataclass(frozen=True)
class AdaptiveUnitOutcome:
    """One complete sealed result plus proposals for later exploration only."""
    unit_ref: ExactRef
    sealed_result_ref: ExactRef
    proposal_basis_ref: ExactRef
    unit_result_state: str
    proposal_units: tuple[AdaptiveExplorationUnit, ...] = ()
    sealed_unit_coverage: str = SEALED_UNIT_COVERAGE
    global_negative_claim: bool = False
    semantic_truth_effect: bool = False
    actor_v3_effect: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "unit_ref", exact_ref(self.unit_ref, "unit_ref"))
        object.__setattr__(self, "sealed_result_ref", exact_ref(self.sealed_result_ref, "sealed_result_ref"))
        object.__setattr__(self, "proposal_basis_ref", exact_ref(self.proposal_basis_ref, "proposal_basis_ref"))
        object.__setattr__(self, "unit_result_state", _text(self.unit_result_state, "unit_result_state"))
        if self.sealed_unit_coverage != SEALED_UNIT_COVERAGE:
            raise AdaptiveDiscoveryError("adaptive scheduling may consume only complete sealed evaluation units")
        proposals = tuple(sorted(self.proposal_units, key=lambda unit: unit.unit_ref.key))
        if len({unit.unit_ref.key for unit in proposals}) != len(proposals):
            raise AdaptiveDiscoveryError("outcome contains duplicate proposal unit refs")
        object.__setattr__(self, "proposal_units", proposals)
        if self.global_negative_claim:
            raise PartialSearchNegativeError("adaptive outcome may not claim global empirical absence")
        if self.semantic_truth_effect:
            raise AdaptiveDiscoveryError("adaptive heuristic outcome cannot itself create semantic truth")
        if self.actor_v3_effect:
            raise AdaptiveDiscoveryError("adaptive discovery has zero actor/V3 effect")

    def semantic_material(self) -> Mapping[str, Any]:
        return canonicalize({
            "unit_ref": self.unit_ref,
            "sealed_result_ref": self.sealed_result_ref,
            "proposal_basis_ref": self.proposal_basis_ref,
            "unit_result_state": self.unit_result_state,
            "proposal_units": [unit.as_dict() for unit in self.proposal_units],
            "sealed_unit_coverage": self.sealed_unit_coverage,
            "global_negative_claim": False,
            "semantic_truth_effect": False,
            "actor_v3_effect": False,
        })

    @property
    def ref(self) -> ExactRef:
        return _derived_ref("PRE553_ADAPTIVE_UNIT_OUTCOME", "unit-outcome", self.semantic_material())

    def as_dict(self) -> dict[str, Any]:
        return dict(self.semantic_material())

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "AdaptiveUnitOutcome":
        value = _mapping(value, "AdaptiveUnitOutcome")
        return cls(
            unit_ref=exact_ref(value.get("unit_ref"), "unit_ref"),
            sealed_result_ref=exact_ref(value.get("sealed_result_ref"), "sealed_result_ref"),
            proposal_basis_ref=exact_ref(value.get("proposal_basis_ref"), "proposal_basis_ref"),
            unit_result_state=value.get("unit_result_state"),
            proposal_units=tuple(
                AdaptiveExplorationUnit.from_dict(item)
                for item in _sequence(value.get("proposal_units", ()), "proposal_units", allow_empty=True)
            ),
            sealed_unit_coverage=value.get("sealed_unit_coverage", SEALED_UNIT_COVERAGE),
            global_negative_claim=bool(value.get("global_negative_claim", False)),
            semantic_truth_effect=bool(value.get("semantic_truth_effect", False)),
            actor_v3_effect=bool(value.get("actor_v3_effect", False)),
        )


@dataclass(frozen=True)
class AdaptiveVisit:
    ordinal: int
    unit: AdaptiveExplorationUnit
    outcome: AdaptiveUnitOutcome

    def __post_init__(self) -> None:
        if not isinstance(self.ordinal, int) or isinstance(self.ordinal, bool) or self.ordinal < 0:
            raise AdaptiveDiscoveryError("visit ordinal must be a nonnegative exact integer")
        if self.outcome.unit_ref != self.unit.unit_ref:
            raise AdaptiveDiscoveryError("unit outcome does not belong to visited unit")

    def as_dict(self) -> dict[str, Any]:
        return canonicalize({"ordinal": self.ordinal, "unit": self.unit.as_dict(), "outcome": self.outcome.as_dict()})

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "AdaptiveVisit":
        value = _mapping(value, "AdaptiveVisit")
        return cls(
            ordinal=value.get("ordinal"),
            unit=AdaptiveExplorationUnit.from_dict(_mapping(value.get("unit"), "visit.unit")),
            outcome=AdaptiveUnitOutcome.from_dict(_mapping(value.get("outcome"), "visit.outcome")),
        )


@dataclass(frozen=True)
class AdaptiveSearchCheckpoint:
    discovery_authority_ref: ExactRef
    search_policy_ref: ExactRef
    determinant_state_ref: ExactRef
    root_unit_refs: tuple[ExactRef, ...]
    known_units: tuple[AdaptiveExplorationUnit, ...]
    visits: tuple[AdaptiveVisit, ...]
    completeness_state: str
    stop_reason: str
    global_negative_claim: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "discovery_authority_ref", exact_ref(self.discovery_authority_ref, "discovery_authority_ref"))
        object.__setattr__(self, "search_policy_ref", exact_ref(self.search_policy_ref, "search_policy_ref"))
        object.__setattr__(self, "determinant_state_ref", exact_ref(self.determinant_state_ref, "determinant_state_ref"))
        roots = _canonical_refs(exact_ref(ref, "root_unit_ref") for ref in self.root_unit_refs)
        if not roots:
            raise AdaptiveDiscoveryError("adaptive checkpoint requires one or more root units")
        object.__setattr__(self, "root_unit_refs", roots)
        units = tuple(sorted(self.known_units, key=lambda unit: unit.unit_ref.key))
        if len({unit.unit_ref.key for unit in units}) != len(units):
            raise AdaptiveDiscoveryError("checkpoint known units contain duplicate refs")
        object.__setattr__(self, "known_units", units)
        known = {unit.unit_ref.key: unit for unit in units}
        if any(root.key not in known for root in roots):
            raise AdaptiveDiscoveryError("checkpoint root ref is absent from known units")
        visits = tuple(self.visits)
        if [visit.ordinal for visit in visits] != list(range(len(visits))):
            raise AdaptiveDiscoveryError("checkpoint visit ordinals must be contiguous from zero")
        visited_keys = [visit.unit.unit_ref.key for visit in visits]
        if len(set(visited_keys)) != len(visited_keys):
            raise AdaptiveDiscoveryError("checkpoint may not visit one unit twice")
        if any(key not in known for key in visited_keys):
            raise AdaptiveDiscoveryError("checkpoint visit refers to unknown unit")
        object.__setattr__(self, "visits", visits)
        if self.completeness_state not in SEARCH_COMPLETENESS_STATES:
            raise AdaptiveDiscoveryError("unknown adaptive search completeness state")
        object.__setattr__(self, "stop_reason", _text(self.stop_reason, "stop_reason"))
        if self.global_negative_claim:
            raise PartialSearchNegativeError("adaptive checkpoint can never authorize a global negative")
        if self.completeness_state == "EXPLORATORY_POLICY_FRONTIER_EXHAUSTED" and self.unvisited_unit_refs:
            raise AdaptiveDiscoveryError("exhausted exploratory frontier cannot retain unvisited units")
        if self.completeness_state in PARTIAL_SEARCH_STATES and not self.unvisited_unit_refs:
            raise AdaptiveDiscoveryError("partial search state requires explicit unvisited territory")

    @property
    def visited_unit_refs(self) -> tuple[ExactRef, ...]:
        return tuple(visit.unit.unit_ref for visit in self.visits)

    @property
    def unvisited_unit_refs(self) -> tuple[ExactRef, ...]:
        visited = {ref.key for ref in self.visited_unit_refs}
        return tuple(unit.unit_ref for unit in self.known_units if unit.unit_ref.key not in visited)

    def semantic_material(self) -> Mapping[str, Any]:
        return canonicalize({
            "contract": ADAPTIVE_DISCOVERY_CONTRACT_ID,
            "discovery_authority_ref": self.discovery_authority_ref,
            "search_policy_ref": self.search_policy_ref,
            "determinant_state_ref": self.determinant_state_ref,
            "root_unit_refs": self.root_unit_refs,
            "known_units": [unit.as_dict() for unit in self.known_units],
            "visits": [visit.as_dict() for visit in self.visits],
            "visited_unit_refs": self.visited_unit_refs,
            "unvisited_unit_refs": self.unvisited_unit_refs,
            "completeness_state": self.completeness_state,
            "stop_reason": self.stop_reason,
            "global_negative_claim": False,
        })

    @property
    def ref(self) -> ExactRef:
        return _derived_ref("PRE553_ADAPTIVE_SEARCH_CHECKPOINT", "checkpoint", self.semantic_material())

    def as_dict(self) -> dict[str, Any]:
        return dict(self.semantic_material())

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "AdaptiveSearchCheckpoint":
        value = _mapping(value, "AdaptiveSearchCheckpoint")
        return cls(
            discovery_authority_ref=exact_ref(value.get("discovery_authority_ref"), "discovery_authority_ref"),
            search_policy_ref=exact_ref(value.get("search_policy_ref"), "search_policy_ref"),
            determinant_state_ref=exact_ref(value.get("determinant_state_ref"), "determinant_state_ref"),
            root_unit_refs=tuple(exact_ref(ref, "root_unit_ref") for ref in _sequence(value.get("root_unit_refs", ()), "root_unit_refs")),
            known_units=tuple(AdaptiveExplorationUnit.from_dict(item) for item in _sequence(value.get("known_units", ()), "known_units")),
            visits=tuple(AdaptiveVisit.from_dict(item) for item in _sequence(value.get("visits", ()), "visits", allow_empty=True)),
            completeness_state=value.get("completeness_state"),
            stop_reason=value.get("stop_reason"),
            global_negative_claim=bool(value.get("global_negative_claim", False)),
        )


@dataclass(frozen=True)
class AdaptiveSearchResult:
    discovery_authority_ref: ExactRef
    search_policy_ref: ExactRef
    determinant_state_ref: ExactRef
    checkpoint: AdaptiveSearchCheckpoint
    start_checkpoint_ref: ExactRef | None
    run_budget: int
    visited_this_run: tuple[ExactRef, ...]
    global_negative_claim: bool = False
    semantic_truth_effect: bool = False
    actor_v3_effect: bool = False

    def __post_init__(self) -> None:
        for name in ("discovery_authority_ref", "search_policy_ref", "determinant_state_ref"):
            object.__setattr__(self, name, exact_ref(getattr(self, name), name))
        object.__setattr__(self, "start_checkpoint_ref", _optional_ref(self.start_checkpoint_ref, "start_checkpoint_ref"))
        if not isinstance(self.run_budget, int) or isinstance(self.run_budget, bool) or self.run_budget < 0:
            raise AdaptiveDiscoveryError("run_budget must be a nonnegative exact integer")
        object.__setattr__(self, "visited_this_run", tuple(exact_ref(ref, "visited_this_run") for ref in self.visited_this_run))
        if self.discovery_authority_ref != self.checkpoint.discovery_authority_ref:
            raise AdaptiveSearchIdentityError("result/checkpoint discovery authority mismatch")
        if self.search_policy_ref != self.checkpoint.search_policy_ref:
            raise AdaptiveSearchIdentityError("result/checkpoint search policy mismatch")
        if self.determinant_state_ref != self.checkpoint.determinant_state_ref:
            raise AdaptiveSearchIdentityError("result/checkpoint determinant state mismatch")
        if self.global_negative_claim:
            raise PartialSearchNegativeError("adaptive result cannot claim global empirical absence")
        if self.semantic_truth_effect:
            raise AdaptiveDiscoveryError("adaptive search result cannot create semantic truth")
        if self.actor_v3_effect:
            raise AdaptiveDiscoveryError("adaptive search result has zero actor/V3 effect")

    @property
    def completeness_state(self) -> str:
        return self.checkpoint.completeness_state

    @property
    def stop_reason(self) -> str:
        return self.checkpoint.stop_reason

    @property
    def visited_unit_refs(self) -> tuple[ExactRef, ...]:
        return self.checkpoint.visited_unit_refs

    @property
    def unvisited_unit_refs(self) -> tuple[ExactRef, ...]:
        return self.checkpoint.unvisited_unit_refs

    @property
    def result_ref(self) -> ExactRef:
        return _derived_ref("PRE553_ADAPTIVE_SEARCH_RESULT", "result", {
            "contract": ADAPTIVE_DISCOVERY_CONTRACT_ID,
            "checkpoint_ref": self.checkpoint.ref,
            "semantic_completeness_claim": False,
            "global_negative_claim": False,
            "ranking_is_empirical_fact": False,
            "promotion_requires_exact_validation": True,
            "actor_v3_effect": False,
        })

    @property
    def replay_ref(self) -> ExactRef:
        return _derived_ref("PRE553_ADAPTIVE_SEARCH_REPLAY", "run-replay", {
            "contract": ADAPTIVE_DISCOVERY_CONTRACT_ID,
            "result_ref": self.result_ref,
            "start_checkpoint_ref": self.start_checkpoint_ref,
            "run_budget": self.run_budget,
            "visited_this_run": self.visited_this_run,
            "completion_state": self.completeness_state,
        })


@dataclass(frozen=True)
class _AdaptiveAuthorityContract:
    definition: Mapping[str, Any]
    policy: Mapping[str, Any]
    policy_ref: ExactRef
    replay_protocol_ref: ExactRef
    allowed_proposal_rule_refs: tuple[ExactRef, ...]
    maximum_generation: int
    maximum_frontier_size: int


def _verify_adaptive_authority(authority: DiscoveryAuthority, registry: AuthorityRegistry) -> _AdaptiveAuthorityContract:
    if not isinstance(registry, AuthorityRegistry):
        raise AdaptiveDiscoveryError("authority_registry must be exact immutable AuthorityRegistry")
    if not isinstance(authority, DiscoveryAuthority):
        raise AdaptiveDiscoveryError("expected DiscoveryAuthority@1.0.0")
    if semantic_hash(authority.semantic_projection()) != authority.content_hash:
        raise AdaptiveDiscoveryError("DiscoveryAuthority semantic identity mismatch")
    if authority.typed_state != "ADAPTIVE_EXPLORATORY_AUTHORIZED":
        raise AdaptiveDiscoveryError("adaptive service accepts ADAPTIVE_EXPLORATORY_AUTHORIZED only")
    if authority.semantic_fields.get("mode") != "ADAPTIVE_EXPLORATORY":
        raise AdaptiveDiscoveryError("adaptive authority must explicitly declare ADAPTIVE_EXPLORATORY mode")
    if authority.coverage_claim != ADAPTIVE_COVERAGE_CLAIM:
        raise PartialSearchNegativeError("adaptive authority must disclose nonexhaustive frontier coverage")
    validate_object_authority_closure(authority, registry)

    definition = _mapping(authority.candidate_universe_definition, "candidate_universe_definition")
    if definition.get("schema") != ADAPTIVE_SEARCH_SCHEMA:
        raise AdaptiveDiscoveryError("adaptive candidate-universe schema mismatch")
    grammar_ref = exact_ref(authority.candidate_grammar_ref, "candidate_grammar_ref")
    if grammar_ref.content_hash != semantic_hash(definition):
        raise AdaptiveDiscoveryError("candidate_grammar_ref must hash the frozen adaptive search universe")

    policy = _mapping(authority.semantic_fields.get("adaptive_search_policy"), "adaptive_search_policy")
    if policy.get("schema") != ADAPTIVE_SEARCH_POLICY_SCHEMA:
        raise AdaptiveDiscoveryError("adaptive search policy schema mismatch")
    if policy.get("ranking_rule") != RANKING_RULE:
        raise AdaptiveDiscoveryError("unsupported adaptive ranking rule")
    if policy.get("result_driven_changes_only_between_sealed_units") is not True:
        raise AdaptiveDiscoveryError("adaptive policy must forbid within-unit frontier mutation")
    if policy.get("partial_search_negative_forbidden") is not True:
        raise PartialSearchNegativeError("adaptive policy must forbid partial-search negative inference")
    if policy.get("promotion_requires_exact_validation") is not True:
        raise AdaptiveDiscoveryError("adaptive policy cannot promote learned facts directly")
    policy_ref = _derived_ref("PRE553_ADAPTIVE_SEARCH_POLICY", "policy", policy)

    if authority.algorithm_identity_if_semantically_required != ADAPTIVE_DISCOVERY_CONTRACT_ID:
        raise AdaptiveSearchIdentityError("adaptive authority does not pin this algorithm identity")
    if authority.tie_order_rules != TIE_ORDER_RULE:
        raise AdaptiveSearchIdentityError("adaptive authority tie-order rule mismatch")
    pruning = _mapping(authority.pruning_contract, "pruning_contract")
    if pruning.get("kind") != PRUNING_KIND:
        raise AdaptiveDiscoveryError("adaptive authority pruning/search contract mismatch")
    if pruning.get("unvisited_state") != "UNKNOWN_UNVISITED":
        raise PartialSearchNegativeError("unvisited adaptive territory must remain UNKNOWN_UNVISITED")
    rng = authority.rng_policy_if_any
    if rng not in (None, "NONE", {"kind": "NONE"}):
        raise AdaptiveSearchIdentityError("minimum adaptive service is deterministic and does not authorize RNG")

    operation = _text(definition.get("discovery_operation"), "discovery_operation")
    replay_operation = _text(definition.get("replay_operation"), "replay_operation")
    positive_frontier = False
    positive_replay = False
    for ref in authority.authority_snapshot_refs:
        snapshot = registry.resolve_exact(ref).snapshot
        if snapshot.authority_kind == "DISCOVERY_FRONTIER":
            registry.require(ref, authority_kind="DISCOVERY_FRONTIER", operation=operation, object_family="DiscoveryAuthority@1.0.0")
            positive_frontier = True
        if snapshot.authority_kind == "REPLAY_PROTOCOL":
            registry.require(ref, authority_kind="REPLAY_PROTOCOL", operation=replay_operation, object_family="DiscoveryAuthority@1.0.0")
            positive_replay = True
    if not positive_frontier:
        raise Pre553AuthorityError("adaptive search requires exact DISCOVERY_FRONTIER authority")
    if not positive_replay:
        raise Pre553AuthorityError("adaptive search requires exact REPLAY_PROTOCOL authority")

    allowed = _canonical_refs(
        exact_ref(ref, "allowed_proposal_rule_ref")
        for ref in _sequence(definition.get("allowed_proposal_rule_refs", ()), "allowed_proposal_rule_refs")
    )
    maximum_generation = definition.get("maximum_generation")
    maximum_frontier_size = definition.get("maximum_frontier_size")
    for value, name in ((maximum_generation, "maximum_generation"), (maximum_frontier_size, "maximum_frontier_size")):
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise AdaptiveDiscoveryError(f"{name} must be a nonnegative exact integer")
    if maximum_frontier_size < 1:
        raise AdaptiveDiscoveryError("maximum_frontier_size must be positive")

    replay_protocol_ref = _derived_ref("PRE553_ADAPTIVE_REPLAY_PROTOCOL", "replay-protocol", {
        "contract": ADAPTIVE_DISCOVERY_CONTRACT_ID,
        "policy_ref": policy_ref,
        "tie_order": TIE_ORDER_RULE,
        "partial_negative": "FORBIDDEN",
        "checkpoint_serialization": "CANONICAL_JSON_SEMANTIC_MATERIAL",
    })
    return _AdaptiveAuthorityContract(
        definition=canonicalize(definition),
        policy=canonicalize(policy),
        policy_ref=policy_ref,
        replay_protocol_ref=replay_protocol_ref,
        allowed_proposal_rule_refs=allowed,
        maximum_generation=maximum_generation,
        maximum_frontier_size=maximum_frontier_size,
    )


def _unit_key(unit: AdaptiveExplorationUnit) -> tuple[int, str]:
    return (-unit.heuristic_rank, unit.unit_ref.key)


def _validate_unit(
    unit: AdaptiveExplorationUnit,
    *,
    contract: _AdaptiveAuthorityContract,
    determinant_state_ref: ExactRef,
    expected_parent: AdaptiveExplorationUnit | None,
    sealed_parent_result_ref: ExactRef | None,
) -> None:
    if unit.proposal_rule_ref not in contract.allowed_proposal_rule_refs:
        raise Pre553AuthorityError("exploration unit proposal rule exceeds adaptive authority")
    if determinant_state_ref not in unit.determinant_refs:
        raise AdaptiveSearchIdentityError("exploration unit omits frozen determinant state ref")
    if unit.generation > contract.maximum_generation:
        raise Pre553AuthorityError("exploration unit exceeds governed maximum generation")
    if expected_parent is None:
        if unit.generation != 0 or unit.parent_unit_ref is not None:
            raise AdaptiveDiscoveryError("initial adaptive units must be generation-0 roots")
    else:
        if unit.parent_unit_ref != expected_parent.unit_ref:
            raise AdaptiveDiscoveryError("result-driven proposal has wrong exact parent unit")
        if unit.generation != expected_parent.generation + 1:
            raise AdaptiveDiscoveryError("result-driven proposal generation is not parent+1")
        if sealed_parent_result_ref is None or sealed_parent_result_ref not in unit.determinant_refs:
            raise AdaptiveSearchIdentityError("result-driven proposal must bind exact sealed parent result")


def _merge_unit(known: dict[str, AdaptiveExplorationUnit], unit: AdaptiveExplorationUnit) -> None:
    existing = known.get(unit.unit_ref.key)
    if existing is not None and canonical_json(existing.as_dict()) != canonical_json(unit.as_dict()):
        raise AdaptiveSearchIdentityError("same unit ref was proposed with conflicting scheduling material")
    known[unit.unit_ref.key] = unit


def execute_adaptive_exploration(
    *,
    discovery_authority: DiscoveryAuthority,
    authority_registry: AuthorityRegistry,
    determinant_state_ref: ExactRef,
    initial_units: Iterable[AdaptiveExplorationUnit],
    evaluate_unit: Callable[[AdaptiveExplorationUnit, tuple[AdaptiveVisit, ...]], AdaptiveUnitOutcome],
    budget: int,
    resume_from: AdaptiveSearchCheckpoint | None = None,
    interrupt_after: int | None = None,
) -> AdaptiveSearchResult:
    """Run/restart bounded adaptive exploration over complete sealed units."""
    contract = _verify_adaptive_authority(discovery_authority, authority_registry)
    determinant = exact_ref(determinant_state_ref, "determinant_state_ref")
    if not isinstance(budget, int) or isinstance(budget, bool) or budget < 0:
        raise AdaptiveDiscoveryError("budget must be a nonnegative exact integer")
    if interrupt_after is not None:
        if not isinstance(interrupt_after, int) or isinstance(interrupt_after, bool) or interrupt_after < 1:
            raise AdaptiveDiscoveryError("interrupt_after must be a positive exact integer")
        if interrupt_after > budget:
            raise AdaptiveDiscoveryError("interrupt_after cannot exceed run budget")
    if not callable(evaluate_unit):
        raise AdaptiveDiscoveryError("evaluate_unit must be callable")

    roots = tuple(sorted(initial_units, key=lambda unit: unit.unit_ref.key))
    if not roots:
        raise AdaptiveDiscoveryError("adaptive exploration requires one or more initial root units")
    if len({unit.unit_ref.key for unit in roots}) != len(roots):
        raise AdaptiveDiscoveryError("duplicate initial root unit refs")
    for root in roots:
        _validate_unit(root, contract=contract, determinant_state_ref=determinant, expected_parent=None, sealed_parent_result_ref=None)
    root_refs = tuple(unit.unit_ref for unit in roots)

    if resume_from is None:
        known = {unit.unit_ref.key: unit for unit in roots}
        visits: list[AdaptiveVisit] = []
        start_checkpoint_ref = None
    else:
        if not isinstance(resume_from, AdaptiveSearchCheckpoint):
            raise AdaptiveDiscoveryError("resume_from must be AdaptiveSearchCheckpoint")
        if resume_from.discovery_authority_ref != discovery_authority.ref:
            raise AdaptiveSearchIdentityError("resume authority changed")
        if resume_from.search_policy_ref != contract.policy_ref:
            raise AdaptiveSearchIdentityError("resume search policy/version changed")
        if resume_from.determinant_state_ref != determinant:
            raise AdaptiveSearchIdentityError("resume determinant state changed")
        if resume_from.root_unit_refs != _canonical_refs(root_refs):
            raise AdaptiveSearchIdentityError("resume root-unit universe changed")
        known = {unit.unit_ref.key: unit for unit in resume_from.known_units}
        for root in roots:
            existing = known.get(root.unit_ref.key)
            if existing is None or canonical_json(existing.as_dict()) != canonical_json(root.as_dict()):
                raise AdaptiveSearchIdentityError("resume root-unit scheduling material changed")
        visits = list(resume_from.visits)
        start_checkpoint_ref = resume_from.ref

    if len(known) > contract.maximum_frontier_size:
        raise Pre553AuthorityError("adaptive checkpoint already exceeds maximum frontier size")

    visited_keys = {visit.unit.unit_ref.key for visit in visits}
    visited_this_run: list[ExactRef] = []
    interrupted = False
    for _ in range(budget):
        available = sorted((unit for key, unit in known.items() if key not in visited_keys), key=_unit_key)
        if not available:
            break
        unit = available[0]
        outcome = evaluate_unit(unit, tuple(visits))
        if not isinstance(outcome, AdaptiveUnitOutcome):
            raise AdaptiveDiscoveryError("evaluate_unit must return AdaptiveUnitOutcome")
        if outcome.unit_ref != unit.unit_ref:
            raise AdaptiveDiscoveryError("evaluate_unit returned outcome for another unit")
        for proposal in outcome.proposal_units:
            _validate_unit(
                proposal,
                contract=contract,
                determinant_state_ref=determinant,
                expected_parent=unit,
                sealed_parent_result_ref=outcome.sealed_result_ref,
            )
            _merge_unit(known, proposal)
            if len(known) > contract.maximum_frontier_size:
                raise Pre553AuthorityError("result-driven proposals exceed governed maximum frontier size")
        visit = AdaptiveVisit(len(visits), unit, outcome)
        visits.append(visit)
        visited_keys.add(unit.unit_ref.key)
        visited_this_run.append(unit.unit_ref)
        remaining = any(key not in visited_keys for key in known)
        if interrupt_after is not None and len(visited_this_run) >= interrupt_after and remaining:
            interrupted = True
            break

    remaining_units = tuple(sorted((unit for key, unit in known.items() if key not in visited_keys), key=_unit_key))
    if remaining_units:
        if interrupted:
            completeness_state = "PARTIAL_INTERRUPTED"
            stop_reason = "INTERRUPTED_AFTER_COMPLETE_SEALED_UNIT"
        else:
            completeness_state = "PARTIAL_BUDGET_EXHAUSTED"
            stop_reason = "RUN_BUDGET_EXHAUSTED_WITH_EXPLICIT_UNVISITED_FRONTIER"
    else:
        completeness_state = "EXPLORATORY_POLICY_FRONTIER_EXHAUSTED"
        stop_reason = "ALL_UNITS_REACHABLE_UNDER_FROZEN_EXPLORATORY_POLICY_VISITED"

    checkpoint = AdaptiveSearchCheckpoint(
        discovery_authority_ref=discovery_authority.ref,
        search_policy_ref=contract.policy_ref,
        determinant_state_ref=determinant,
        root_unit_refs=root_refs,
        known_units=tuple(known.values()),
        visits=tuple(visits),
        completeness_state=completeness_state,
        stop_reason=stop_reason,
        global_negative_claim=False,
    )
    return AdaptiveSearchResult(
        discovery_authority_ref=discovery_authority.ref,
        search_policy_ref=contract.policy_ref,
        determinant_state_ref=determinant,
        checkpoint=checkpoint,
        start_checkpoint_ref=start_checkpoint_ref,
        run_budget=budget,
        visited_this_run=tuple(visited_this_run),
        global_negative_claim=False,
        semantic_truth_effect=False,
        actor_v3_effect=False,
    )


def verify_adaptive_replay(
    expected: AdaptiveSearchResult,
    *,
    discovery_authority: DiscoveryAuthority,
    authority_registry: AuthorityRegistry,
    determinant_state_ref: ExactRef,
    initial_units: Iterable[AdaptiveExplorationUnit],
    evaluate_unit: Callable[[AdaptiveExplorationUnit, tuple[AdaptiveVisit, ...]], AdaptiveUnitOutcome],
    budget: int,
    resume_from: AdaptiveSearchCheckpoint | None = None,
    interrupt_after: int | None = None,
) -> ReplayReceipt:
    """Re-execute one adaptive run and return a typed deterministic replay receipt."""
    if not isinstance(expected, AdaptiveSearchResult):
        raise AdaptiveDiscoveryError("expected must be AdaptiveSearchResult")
    root_units = tuple(initial_units)
    actual = execute_adaptive_exploration(
        discovery_authority=discovery_authority,
        authority_registry=authority_registry,
        determinant_state_ref=determinant_state_ref,
        initial_units=root_units,
        evaluate_unit=evaluate_unit,
        budget=budget,
        resume_from=resume_from,
        interrupt_after=interrupt_after,
    )
    same = (
        expected.result_ref == actual.result_ref
        and expected.checkpoint.ref == actual.checkpoint.ref
        and expected.replay_ref == actual.replay_ref
        and expected.visited_this_run == actual.visited_this_run
    )
    replay_state = "REPLAY_VERIFIED" if same else "NONDETERMINISTIC_REPLAY"
    contract = _verify_adaptive_authority(discovery_authority, authority_registry)
    roots = _canonical_refs(unit.unit_ref for unit in root_units)
    inputs = [discovery_authority.ref, exact_ref(determinant_state_ref, "determinant_state_ref"), contract.policy_ref, *roots]
    if resume_from is not None:
        inputs.append(resume_from.ref)
    return ReplayReceipt(
        typed_state=replay_state,
        authority_snapshot_refs=discovery_authority.authority_snapshot_refs,
        dependency_refs=_canonical_refs([expected.result_ref, actual.result_ref, discovery_authority.ref, contract.policy_ref]),
        producer_replay_locator_or_reference_root=actual.replay_ref,
        replayed_object_ref=expected.result_ref,
        input_content_identity_refs=_canonical_refs(inputs),
        authority_snapshot_refs_replayed=discovery_authority.authority_snapshot_refs,
        producer_or_algorithm_identity=ADAPTIVE_DISCOVERY_CONTRACT_ID,
        canonical_semantic_projection_hash=actual.result_ref.content_hash,
        deterministic_order_or_tie_rule_refs=(contract.policy_ref,),
        replay_protocol_ref=contract.replay_protocol_ref,
        replay_state=replay_state,
        exact_i05_mutation=False,
        semantic_truth_effect=False,
        actor_v3_effect=False,
    )


__all__ = [
    "ADAPTIVE_DISCOVERY_CONTRACT_ID",
    "ADAPTIVE_SEARCH_SCHEMA",
    "ADAPTIVE_SEARCH_POLICY_SCHEMA",
    "ADAPTIVE_COVERAGE_CLAIM",
    "ADAPTIVE_SEARCH_COMPLETENESS_CONTRACT",
    "SEARCH_COMPLETENESS_STATES",
    "AdaptiveDiscoveryError",
    "AdaptiveSearchIdentityError",
    "PartialSearchNegativeError",
    "AdaptiveExplorationUnit",
    "AdaptiveUnitOutcome",
    "AdaptiveVisit",
    "AdaptiveSearchCheckpoint",
    "AdaptiveSearchResult",
    "execute_adaptive_exploration",
    "verify_adaptive_replay",
    "V548_MINORITY_CONTRACT",
    "DEVIATION_MODES",
    "RecursiveMinorityBranchNode",
    "RecursiveMinorityTreeReceipt",
    "recover_v547_v548_recursive_minority_branches",
]

# ===========================================================================
# Order 8 / T28: V547 Paired Search & V548 Non-Greedy Recursive Minority Recovery
# ===========================================================================

from fractions import Fraction as _FractionT28
import json as _jsonT28
import math as _mathT28
from rawlsing_next.pre553_recursive_handoff import (
    E0BMemoizedBranchMaskTable,
    RecursiveHandoffError,
    bind_e0b_recursive_branch_masks,
)

V548_MINORITY_CONTRACT = "S04_T28_V547_V548_RECURSIVE_MINORITY_TREE@1.0.0"
DEVIATION_MODES = frozenset({"CONFORMS", "DEVIATES", "MINORITY_CONVERGES"})


def _req_clean_str_t28(val: object, label: str) -> str:
    if type(val) is not str or not val or val != val.strip():
        raise AdaptiveDiscoveryError(f"{label} must be a non-empty unpadded str")
    return val


def _req_pos_int_t28(val: object, label: str, *, allow_zero: bool = False) -> int:
    if type(val) is not int or (val < 0 if allow_zero else val <= 0):
        raise AdaptiveDiscoveryError(f"{label} must be an exact {'non-negative' if allow_zero else 'positive'} int")
    return val


def _validate_respondent_rows_t28(
    rows: Sequence[Mapping[str, Any]],
    required_axes: Sequence[str],
    label: str,
) -> tuple[dict[str, str], ...]:
    if not isinstance(rows, (tuple, list)) or not rows:
        raise AdaptiveDiscoveryError(f"{label} must be a non-empty sequence of respondent mappings")
    seen_ids: set[str] = set()
    normalized: list[dict[str, str]] = []
    for idx, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise AdaptiveDiscoveryError(f"{label}[{idx}] must be a mapping")
        rid = _req_clean_str_t28(row.get("respondent_id"), f"{label}[{idx}].respondent_id")
        if rid in seen_ids:
            raise AdaptiveDiscoveryError(f"{label} contains duplicate respondent_id {rid!r}")
        seen_ids.add(rid)
        entry: dict[str, str] = {"respondent_id": rid}
        for ax in required_axes:
            v = row.get(ax)
            if type(v) is not str or not v or v != v.strip():
                raise AdaptiveDiscoveryError(f"{label}[{rid}].{ax} must be a non-empty unpadded str category")
            entry[ax] = v
        normalized.append(entry)
    return tuple(normalized)


def _shannon_entropy_t28(counts: Mapping[str, int]) -> float:
    total = sum(counts.values())
    if total <= 0:
        return 0.0
    ent = 0.0
    for c in counts.values():
        if c > 0:
            p = c / total
            ent -= p * _mathT28.log2(p)
    return ent


@dataclass(frozen=True)
class RecursiveMinorityBranchNode:
    node_id: str
    parent_node_id: str
    split_axis: str
    split_category: str
    depth: int
    discovery_support_n: int
    discovery_dominant_target: str | None
    discovery_dominant_share: str | None
    deviation_mode: str
    branch_status: str
    heldout_support_n: int
    heldout_dominant_target: str | None
    heldout_verified: bool
    e0b_respondent_ids: tuple[str, ...]

    def as_dict(self) -> dict[str, Any]:
        return {
            "node_id": self.node_id,
            "parent_node_id": self.parent_node_id,
            "split_axis": self.split_axis,
            "split_category": self.split_category,
            "depth": self.depth,
            "discovery_support_n": self.discovery_support_n,
            "discovery_dominant_target": self.discovery_dominant_target,
            "discovery_dominant_share": self.discovery_dominant_share,
            "deviation_mode": self.deviation_mode,
            "branch_status": self.branch_status,
            "heldout_support_n": self.heldout_support_n,
            "heldout_dominant_target": self.heldout_dominant_target,
            "heldout_verified": self.heldout_verified,
            "e0b_respondent_ids": list(self.e0b_respondent_ids),
        }


@dataclass(frozen=True)
class RecursiveMinorityTreeReceipt:
    payload_json: str
    content_hash: str
    adaptive_result: AdaptiveSearchResult
    e0b_mask_table: E0BMemoizedBranchMaskTable
    nodes: tuple[RecursiveMinorityBranchNode, ...]

    def __post_init__(self) -> None:
        try:
            doc = _jsonT28.loads(self.payload_json)
        except Exception as exc:
            raise AdaptiveDiscoveryError("RecursiveMinorityTreeReceipt invalid payload_json") from exc
        if (
            type(doc) is not dict
            or doc.get("contract") != V548_MINORITY_CONTRACT
            or canonical_json(doc) != self.payload_json
            or semantic_hash(doc) != self.content_hash
            or type(self.e0b_mask_table) is not E0BMemoizedBranchMaskTable
            or doc.get("e0b_mask_table_ref") != self.e0b_mask_table.ref.as_dict()
        ):
            raise AdaptiveDiscoveryError("RecursiveMinorityTreeReceipt identity or E0B table mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            V548_MINORITY_CONTRACT,
            f"urn:rawlsing:s04:v548-minority-tree:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return _jsonT28.loads(self.payload_json)


def recover_v547_v548_recursive_minority_branches(
    *,
    discovery_rows: Sequence[Mapping[str, Any]],
    heldout_rows: Sequence[Mapping[str, Any]],
    target_axis: str,
    candidate_split_axes: Sequence[str],
    cohort_epoch: str,
    discovery_authority: DiscoveryAuthority,
    authority_registry: AuthorityRegistry,
    determinant_state_ref: ExactRef,
    min_branch_support_n: int = 3,
    max_depth: int = 2,
    exploration_budget: int = 64,
    parent_mask_override: Mapping[str, Sequence[str]] | None = None,
    claim_budget_stop_is_negative_finding: bool = False,
) -> RecursiveMinorityTreeReceipt:
    """Execute V547 paired search + V548 non-greedy multi-category minority recursion.

    Traverses `execute_adaptive_exploration` directly so budget exhaustion,
    deterministic checkpointing, and authority validation share the canonical
    adaptive discovery owner. Never truncates 3+ category predictors to binary
    top-2 modal splits, holds underpowered splits explicitly, and verifies
    recovered minority deviations on a disjoint held-out cohort.
    """
    if type(claim_budget_stop_is_negative_finding) is not bool:
        raise AdaptiveDiscoveryError("claim_budget_stop_is_negative_finding must be an exact bool")
    if claim_budget_stop_is_negative_finding:
        raise PartialSearchNegativeError("a budget stop can never be reported as a negative finding")
    if parent_mask_override is not None:
        if not isinstance(parent_mask_override, Mapping):
            raise AdaptiveDiscoveryError("parent_mask_override must be a mapping when provided")
        for ok_k, ok_v in parent_mask_override.items():
            _req_clean_str_t28(ok_k, "parent_mask_override.key")
            if not isinstance(ok_v, (tuple, list)):
                raise AdaptiveDiscoveryError("parent_mask_override values must be respondent ID sequences")

    t_axis = _req_clean_str_t28(target_axis, "target_axis")
    epoch = _req_clean_str_t28(cohort_epoch, "cohort_epoch")
    min_n = _req_pos_int_t28(min_branch_support_n, "min_branch_support_n")
    depth_cap = _req_pos_int_t28(max_depth, "max_depth")
    budget_n = _req_pos_int_t28(exploration_budget, "exploration_budget")

    if not isinstance(candidate_split_axes, (tuple, list)) or not candidate_split_axes:
        raise AdaptiveDiscoveryError("candidate_split_axes must be a non-empty sequence of axis names")
    split_axes = tuple(_req_clean_str_t28(a, "split_axis") for a in candidate_split_axes)
    if len(set(split_axes)) != len(split_axes) or t_axis in split_axes:
        raise AdaptiveDiscoveryError("candidate_split_axes must be distinct and exclude target_axis")

    all_axes = (t_axis, *split_axes)
    d_rows = _validate_respondent_rows_t28(discovery_rows, all_axes, "discovery_rows")
    h_rows = _validate_respondent_rows_t28(heldout_rows, all_axes, "heldout_rows")

    d_ids = {r["respondent_id"] for r in d_rows}
    h_ids = {r["respondent_id"] for r in h_rows}
    if not d_ids.isdisjoint(h_ids):
        raise AdaptiveDiscoveryError(
            "heldout_rows must be strictly disjoint from discovery_rows respondent IDs"
        )

    # Root dominant response on discovery & heldout
    root_t_counts: dict[str, int] = {}
    for r in d_rows:
        root_t_counts[r[t_axis]] = root_t_counts.get(r[t_axis], 0) + 1
    root_dom_target = sorted(root_t_counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]

    # V547 paired determinicity mutual information ranking across full multi-category domains
    v547_paired_mi: dict[str, float] = {}
    root_hy = _shannon_entropy_t28(root_t_counts)
    n_total = len(d_rows)
    for ax in split_axes:
        by_cat: dict[str, dict[str, int]] = {}
        for r in d_rows:
            cat = r[ax]
            bucket = by_cat.setdefault(cat, {})
            bucket[r[t_axis]] = bucket.get(r[t_axis], 0) + 1
        cond_hy = sum((sum(b.values()) / n_total) * _shannon_entropy_t28(b) for b in by_cat.values())
        v547_paired_mi[ax] = round(max(0.0, root_hy - cond_hy), 12)

    ordered_axes = tuple(sorted(split_axes, key=lambda a: (-v547_paired_mi[a], a)))

    # Enumerate non-greedy multi-category candidate branch units (all categories, including rare 3rd+ categories!)
    if type(discovery_authority) is not DiscoveryAuthority:
        raise AdaptiveDiscoveryError("discovery_authority must be a DiscoveryAuthority")
    univ_def = discovery_authority.candidate_universe_definition
    rule_refs_raw = univ_def.get("allowed_proposal_rule_refs", ()) if isinstance(univ_def, Mapping) else ()
    if not rule_refs_raw:
        raise AdaptiveDiscoveryError("discovery_authority missing allowed_proposal_rule_refs")
    root_rule_ref = exact_ref(rule_refs_raw[0], "root_proposal_rule_ref")
    child_rule_ref = exact_ref(rule_refs_raw[min(1, len(rule_refs_raw) - 1)], "child_proposal_rule_ref")

    unit_meta: dict[str, dict[str, Any]] = {}
    nid_by_uref: dict[ExactRef, str] = {}
    branch_specs_for_e0b: list[dict[str, Any]] = []
    rank_counter = [10000]

    def _enqueue_children(
        parent_id: str,
        parent_uref: ExactRef | None,
        parent_d_subset: tuple[dict[str, str], ...],
        parent_h_subset: tuple[dict[str, str], ...],
        parent_dom: str,
        used_axes: tuple[str, ...],
        depth: int,
        parent_sealed_ref: ExactRef | None = None,
    ) -> list[AdaptiveExplorationUnit]:
        if depth > depth_cap:
            return []
        spawned: list[AdaptiveExplorationUnit] = []
        for ax in ordered_axes:
            if ax in used_axes:
                continue
            cats = sorted({r[ax] for r in parent_d_subset})
            for cat in cats:
                nid = f"{parent_id}/{ax}={cat}"
                c_d = tuple(r for r in parent_d_subset if r[ax] == cat)
                c_h = tuple(r for r in parent_h_subset if r[ax] == cat)
                override_ids = (
                    tuple(parent_mask_override[nid])
                    if (parent_mask_override is not None and nid in parent_mask_override)
                    else tuple(r["respondent_id"] for r in c_d)
                )
                branch_specs_for_e0b.append({
                    "node_id": nid,
                    "parent_node_id": parent_id,
                    "cohort_epoch": epoch,
                    "respondent_ids": override_ids,
                })
                uhash = semantic_hash({"nid": nid, "epoch": epoch})
                u_ref = ExactRef(
                    "SEALED_EXPLORATION_UNIT",
                    f"urn:rawlsing:v548:unit:{uhash}",
                    uhash,
                )
                rank_counter[0] -= 1
                det_tuple = (
                    (determinant_state_ref,)
                    if parent_sealed_ref is None
                    else (determinant_state_ref, parent_sealed_ref)
                )
                u = AdaptiveExplorationUnit(
                    unit_ref=u_ref,
                    proposal_rule_ref=root_rule_ref if parent_uref is None else child_rule_ref,
                    generation=depth - 1,
                    heuristic_rank=rank_counter[0],
                    determinant_refs=det_tuple,
                    parent_unit_ref=parent_uref,
                )
                nid_by_uref[u_ref] = nid
                unit_meta[nid] = {
                    "unit_ref": u_ref,
                    "parent_id": parent_id,
                    "axis": ax,
                    "cat": cat,
                    "depth": depth,
                    "d_rows": c_d,
                    "h_rows": c_h,
                    "parent_dom": parent_dom,
                    "used_axes": (*used_axes, ax),
                }
                spawned.append(u)
        return spawned

    initial_units = _enqueue_children("ROOT", None, d_rows, h_rows, root_dom_target, (), 1)

    evaluated_nodes: dict[str, RecursiveMinorityBranchNode] = {}

    def _eval_unit(unit: AdaptiveExplorationUnit, _history: Any) -> AdaptiveUnitOutcome:
        nid = nid_by_uref[unit.unit_ref]
        meta = unit_meta[nid]
        c_d = meta["d_rows"]
        c_h = meta["h_rows"]
        n_d = len(c_d)
        e0b_ids = tuple(sorted(r["respondent_id"] for r in c_d))
        if n_d < min_n:
            node = RecursiveMinorityBranchNode(
                node_id=nid,
                parent_node_id=meta["parent_id"],
                split_axis=meta["axis"],
                split_category=meta["cat"],
                depth=meta["depth"],
                discovery_support_n=n_d,
                discovery_dominant_target=None,
                discovery_dominant_share=None,
                deviation_mode="UNDERPOWERED_HELD",
                branch_status="UNDERPOWERED_HELD",
                heldout_support_n=len(c_h),
                heldout_dominant_target=None,
                heldout_verified=False,
                e0b_respondent_ids=e0b_ids,
            )
            evaluated_nodes[nid] = node
            nh = semantic_hash(node.as_dict())
            return AdaptiveUnitOutcome(
                unit_ref=unit.unit_ref,
                sealed_result_ref=ExactRef("SEALED_EXACT_DISCOVERY_RESULT", f"urn:rawlsing:v548:held:{nh}", nh),
                proposal_basis_ref=ExactRef("ADAPTIVE_PROPOSAL_BASIS", f"urn:rawlsing:v548:basis:{nh}", nh),
                unit_result_state="SEALED_EXACT_UNIT_COMPLETE",
                proposal_units=(),
            )

        t_counts: dict[str, int] = {}
        for r in c_d:
            t_counts[r[t_axis]] = t_counts.get(r[t_axis], 0) + 1
        dom_t, dom_c = sorted(t_counts.items(), key=lambda kv: (-kv[1], kv[0]))[0]
        share = _FractionT28(dom_c, n_d)

        if dom_t == root_dom_target and dom_t == meta["parent_dom"]:
            dev_mode = "CONFORMS"
        elif dom_t == root_dom_target and dom_t != meta["parent_dom"]:
            dev_mode = "MINORITY_CONVERGES"
        else:
            dev_mode = "DEVIATES"

        h_dom: str | None = None
        h_verified = False
        if len(c_h) >= 1:
            h_counts: dict[str, int] = {}
            for r in c_h:
                h_counts[r[t_axis]] = h_counts.get(r[t_axis], 0) + 1
            h_dom = sorted(h_counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            h_verified = (h_dom == dom_t)

        node = RecursiveMinorityBranchNode(
            node_id=nid,
            parent_node_id=meta["parent_id"],
            split_axis=meta["axis"],
            split_category=meta["cat"],
            depth=meta["depth"],
            discovery_support_n=n_d,
            discovery_dominant_target=dom_t,
            discovery_dominant_share=f"{share.numerator}/{share.denominator}",
            deviation_mode=dev_mode,
            branch_status="SUPPORTED_MINORITY_BRANCH" if dev_mode != "CONFORMS" else "SUPPORTED_CONFORMING_BRANCH",
            heldout_support_n=len(c_h),
            heldout_dominant_target=h_dom,
            heldout_verified=h_verified,
            e0b_respondent_ids=e0b_ids,
        )
        evaluated_nodes[nid] = node
        nh = semantic_hash(node.as_dict())
        sealed_res_ref = ExactRef("SEALED_EXACT_DISCOVERY_RESULT", f"urn:rawlsing:v548:sup:{nh}", nh)
        children: tuple[AdaptiveExplorationUnit, ...] = ()
        if meta["depth"] < depth_cap:
            children = tuple(
                _enqueue_children(
                    nid,
                    unit.unit_ref,
                    c_d,
                    c_h,
                    dom_t,
                    meta["used_axes"],
                    meta["depth"] + 1,
                    parent_sealed_ref=sealed_res_ref,
                )
            )
        return AdaptiveUnitOutcome(
            unit_ref=unit.unit_ref,
            sealed_result_ref=sealed_res_ref,
            proposal_basis_ref=ExactRef("ADAPTIVE_PROPOSAL_BASIS", f"urn:rawlsing:v548:basis:{nh}", nh),
            unit_result_state="SEALED_EXACT_UNIT_COMPLETE",
            proposal_units=children,
        )

    adaptive_res = execute_adaptive_exploration(
        discovery_authority=discovery_authority,
        authority_registry=authority_registry,
        determinant_state_ref=determinant_state_ref,
        initial_units=tuple(initial_units),
        evaluate_unit=_eval_unit,
        budget=budget_n,
    )

    if parent_mask_override is not None:
        unknown_overrides = sorted(set(parent_mask_override.keys()) - set(unit_meta.keys()))
        if unknown_overrides:
            raise AdaptiveDiscoveryError(
                f"parent_mask_override references unknown or unvisited branch node(s): {unknown_overrides}"
            )
    try:
        e0b_table = bind_e0b_recursive_branch_masks(
            root_universe_ids=tuple(r["respondent_id"] for r in d_rows),
            branch_specs=branch_specs_for_e0b,
            cohort_epoch=epoch,
        )
    except RecursiveHandoffError as exc:
        raise AdaptiveDiscoveryError(str(exc)) from exc

    # Any queued unvisited units from a budget stop remain explicitly UNEXAMINED_BUDGET_STOP
    unexamined_ids = tuple(
        u_id for u_id in sorted(unit_meta) if u_id not in evaluated_nodes
    )
    ordered_nodes = tuple(evaluated_nodes[k] for k in sorted(evaluated_nodes))

    payload = {
        "contract": V548_MINORITY_CONTRACT,
        "cohort_epoch": epoch,
        "target_axis": t_axis,
        "root_dominant_target": root_dom_target,
        "v547_paired_mi_by_axis": {k: f"{v:.12f}" for k, v in sorted(v547_paired_mi.items())},
        "adaptive_completeness_state": adaptive_res.completeness_state,
        "adaptive_stop_reason": adaptive_res.stop_reason,
        "budget_stop_reported_as_negative_finding": False,
        "adaptive_result_ref": adaptive_res.result_ref.as_dict(),
        "e0b_mask_table_ref": e0b_table.ref.as_dict(),
        "nodes": [n.as_dict() for n in ordered_nodes],
        "unexamined_budget_stopped_unit_ids": list(unexamined_ids),
    }
    cjson = canonical_json(payload)
    return RecursiveMinorityTreeReceipt(
        payload_json=cjson,
        content_hash=semantic_hash(payload),
        adaptive_result=adaptive_res,
        e0b_mask_table=e0b_table,
        nodes=ordered_nodes,
    )


# ============================================================================
# Order 9 (R18) T69 — Hidden Minority, Unobservable Silence, Confirmed Null & Held-Out Reference
# ============================================================================

import json
from fractions import Fraction
from typing import Mapping, Sequence
from types import MappingProxyType as _T69MappingProxyType


@dataclass(frozen=True)
class ObservabilityHeldoutDiscoveryReceipt:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.payload_json) is not str or not self.payload_json:
            raise AdaptiveDiscoveryError("payload_json must be non-empty str")
        if type(self.content_hash) is not str or len(self.content_hash) != 64:
            raise AdaptiveDiscoveryError("content_hash must be 64-hex str")
        parsed = json.loads(self.payload_json)
        if canonical_json(parsed) != self.payload_json or semantic_hash(parsed) != self.content_hash:
            raise AdaptiveDiscoveryError("ObservabilityHeldoutDiscoveryReceipt payload/hash mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            "T69_OBSERVABILITY_HELDOUT_RECEIPT",
            f"urn:rawlsing:t69:observability-heldout:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> Mapping[str, Any]:
        return _T69MappingProxyType(json.loads(self.payload_json))


def evaluate_observability_and_heldout_discovery(
    *,
    discovery_rows: Sequence[Mapping[str, Any]],
    heldout_reference_rows: Sequence[Mapping[str, Any]],
    subgroup_frame_specs: Sequence[Mapping[str, Any]],
    target_axis: str,
    positive_target_value: str,
    use_validation_cohort_for_hypothesis_selection: bool = False,
    treat_unavailable_as_absence: bool = False,
    self_certify_generated_hypothesis: bool = False,
    generator_id: str = "ADAPTIVE_HYPOTHESIS_GENERATOR",
    external_certifier_id: str | None = None,
) -> ObservabilityHeldoutDiscoveryReceipt:
    """Evaluate hidden minority, unobservable subgroup & confirmed null against disjoint held-out reference (T69)."""
    if type(use_validation_cohort_for_hypothesis_selection) is not bool or use_validation_cohort_for_hypothesis_selection:
        raise AdaptiveDiscoveryError("T69 forbids using validation cohort to select the hypothesis")
    if type(treat_unavailable_as_absence) is not bool or treat_unavailable_as_absence:
        raise AdaptiveDiscoveryError("T69 forbids treating unavailable/unobservable subgroup observations as absence")
    if type(self_certify_generated_hypothesis) is not bool or self_certify_generated_hypothesis:
        raise AdaptiveDiscoveryError("T69 forbids allowing a generated hypothesis to certify itself")
    gen_clean = _req_clean_str_t28(generator_id, "generator_id")
    if external_certifier_id is not None:
        cert_clean = _req_clean_str_t28(external_certifier_id, "external_certifier_id")
        if cert_clean == gen_clean:
            raise AdaptiveDiscoveryError("Generated hypothesis proposer cannot certify itself as external_certifier_id")
    else:
        cert_clean = None

    t_ax = _req_clean_str_t28(target_axis, "target_axis")
    pos_val = _req_clean_str_t28(positive_target_value, "positive_target_value")

    d_rows = _validate_respondent_rows_t28(discovery_rows, (t_ax, "subgroup_id"), "discovery_rows")
    h_rows = _validate_respondent_rows_t28(heldout_reference_rows, (t_ax, "subgroup_id"), "heldout_reference_rows")
    d_ids = {r["respondent_id"] for r in d_rows}
    h_ids = {r["respondent_id"] for r in h_rows}
    if d_ids & h_ids:
        raise AdaptiveDiscoveryError("Discovery and held-out reference cohorts must be strictly disjoint")

    if isinstance(subgroup_frame_specs, (str, bytes)) or not isinstance(subgroup_frame_specs, Sequence) or not subgroup_frame_specs:
        raise AdaptiveDiscoveryError("subgroup_frame_specs must be a non-empty Sequence")

    subgroup_outcomes: dict[str, dict[str, Any]] = {}
    selected_minority_hypotheses: list[str] = []

    for spec in subgroup_frame_specs:
        if not isinstance(spec, Mapping):
            raise AdaptiveDiscoveryError("subgroup_frame_spec must be a Mapping")
        sg_id = _req_clean_str_t28(spec.get("subgroup_id"), "subgroup_id")
        in_frame = spec.get("in_sampling_frame")
        inst_ok = spec.get("instrument_reaches")
        route_ok = spec.get("route_open")
        unc_tag = _req_clean_str_t28(spec.get("uncertainty_band"), f"{sg_id}.uncertainty_band")
        if type(in_frame) is not bool or type(inst_ok) is not bool or type(route_ok) is not bool:
            raise AdaptiveDiscoveryError(f"{sg_id} frame/instrument/route flags must be bool")

        d_sub = [r for r in d_rows if r[t_ax] is not None and r["subgroup_id"] == sg_id]
        h_sub = [r for r in h_rows if r[t_ax] is not None and r["subgroup_id"] == sg_id]

        if not (in_frame and inst_ok and route_ok):
            subgroup_outcomes[sg_id] = {
                "classification": "UNOBSERVABLE_SUBGROUP_SILENCE",
                "treated_as_absence": False,
                "discovery_n": 0,
                "discovery_positive_n": None,
                "heldout_reference_n": len(h_sub),
                "heldout_reference_positive_n": sum(1 for r in h_sub if r[t_ax] == pos_val) if h_sub else None,
                "uncertainty_band": unc_tag,
            }
            continue

        d_pos = sum(1 for r in d_sub if r[t_ax] == pos_val)
        h_pos = sum(1 for r in h_sub if r[t_ax] == pos_val)
        if len(d_sub) == 0:
            cls = "UNREACHED_EMPTY_SAMPLE_NOT_ABSENCE"
        elif d_pos == 0:
            cls = "CONFIRMED_NULL_OBSERVED_ZERO"
        else:
            cls = "HIDDEN_MINORITY_RECOVERED"
            # Hypothesis selection runs strictly on discovery_rows (NEVER on heldout_reference_rows!)
            selected_minority_hypotheses.append(sg_id)

        subgroup_outcomes[sg_id] = {
            "classification": cls,
            "treated_as_absence": False,
            "discovery_n": len(d_sub),
            "discovery_positive_n": d_pos,
            "discovery_share": None if not d_sub else f"{Fraction(d_pos, len(d_sub)).numerator}/{Fraction(d_pos, len(d_sub)).denominator}",
            "heldout_reference_n": len(h_sub),
            "heldout_reference_positive_n": h_pos,
            "heldout_reference_share": None if not h_sub else f"{Fraction(h_pos, len(h_sub)).numerator}/{Fraction(h_pos, len(h_sub)).denominator}",
            "uncertainty_band": unc_tag,
        }

    doc = {
        "contract": "S04_T69_OBSERVABILITY_AND_HELDOUT_COMPARISON@1.0.0",
        "target_axis": t_ax,
        "positive_target_value": pos_val,
        "hypothesis_selected_strictly_on_discovery_cohort": True,
        "validation_cohort_used_for_selection": False,
        "selected_hidden_minority_subgroups": sorted(selected_minority_hypotheses),
        "external_certifier_id": cert_clean,
        "hypothesis_certified": cert_clean is not None,
        "subgroup_outcomes": subgroup_outcomes,
    }
    return ObservabilityHeldoutDiscoveryReceipt(canonical_json(doc), semantic_hash(doc))
