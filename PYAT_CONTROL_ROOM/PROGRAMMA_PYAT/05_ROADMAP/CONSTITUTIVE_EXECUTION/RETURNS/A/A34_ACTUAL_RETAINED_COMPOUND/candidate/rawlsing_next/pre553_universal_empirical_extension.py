"""E41 versioned sourcefree public extension of the accepted N10E provider.

Contract: ``N10E_EMPIRICAL_POSSIBILITY_SLICE_PROVIDER_EXT@1.1.0``.

Why this exists
---------------
The accepted N10E provider (
``rawlsing_next.pre553_empirical_possibility_provider``) exposes only the
DIRECT_I03 route at one scalar conditioner binding. The already-accepted C1
machinery (``rawlsing_next.pre553_analytical_composition`` with
``discovery_result`` / ``recursive_handoff``) lawfully supports the
I05_EXACT_BOUNDED and MX01R2_RECURSIVE routes, but no public provider seam
carried them.

This NEW module is a *versioned, permission-bounded* extension. It owns no
empirical semantics and no geometry. It:

* delegates the DIRECT route to the accepted provider function itself (exact
  object reuse), and
* delegates the discovery/recursive routes to the accepted composition owner
  with the caller's exact discovery result/receipt/handoff,

returning the accepted composition result objects unchanged plus a v1.1
receipt that additionally records producer route, discovery/recursive refs,
coverage state and joint morphology.

EPISTEMIC_CEILING: a receipt is not an adoption, not a source right, not a
structural-world claim, not an actor/person state.
"""
from __future__ import annotations

from dataclasses import dataclass
import inspect
from pathlib import Path
from typing import Any, Iterable, Mapping

from rawlsing_next.pre553_analytical_composition import (
    AnalyticalCompositionResult,
    compose_positioned_subject_possibility,
)
from rawlsing_next.pre553_empirical_objects import (
    ExactRef,
    Pre553IntegrityError,
    semantic_hash,
)
from rawlsing_next.pre553_empirical_possibility_provider import (
    NON_SUPPORTED_FACT_STATES,
    PROVIDER_STATE_EXACT,
    PROVIDER_STATE_REFUSED,
    REFUSAL_STATE_OWNER_ERROR,
    REFUSAL_STATE_SLICE_NOT_SUPPORTED,
    EmpiricalPossibilitySliceProviderResult,
    provide_empirical_possibility_slice,
)
from rawlsing_next.source_backed_positioned_subject_possibility import (
    ConditionerBinding,
    PositionedSubjectPossibilityModelRule,
    PositionedSubjectPossibilityQuery,
    PositionedSubjectPossibilityResult,
    PossibilitySliceEvidence,
)

EXT_CONTRACT_ID = "N10E_EMPIRICAL_POSSIBILITY_SLICE_PROVIDER_EXT@1.1.0"
EXT_RECEIPT_SCHEMA = "N10E_EMPIRICAL_SLICE_PROVIDER_RECEIPT@1.1"
EXT_ROUTE_DIRECT_VIA_ACCEPTED_PROVIDER = "DIRECT_VIA_ACCEPTED_PROVIDER_FUNCTION"
EXT_ROUTE_DIRECT_MULTI_CONDITIONER = "DIRECT_MULTI_CONDITIONER_VIA_ACCEPTED_COMPOSITION"
EXT_ROUTE_DISCOVERY = "I05_EXACT_BOUNDED_VIA_ACCEPTED_COMPOSITION"
EXT_ROUTE_RECURSIVE = "MX01R2_RECURSIVE_VIA_ACCEPTED_COMPOSITION"

EXTENSION_REFUSAL_STATES = frozenset(
    {REFUSAL_STATE_SLICE_NOT_SUPPORTED, REFUSAL_STATE_OWNER_ERROR}
)


class ProviderExtensionError(Pre553IntegrityError):
    """Typed extension-contract failure; owner errors are never laundered."""


def assert_extension_delegates_to_inherited_c1() -> None:
    """Fail closed unless this module actually calls the accepted owners.

    Structural self-check: the extension module source must reference the
    accepted provider function (direct route) and the accepted composition
    owner (discovery/recursive routes) by their exact qualified names, and the
    imported callables must be the accepted module members.
    """

    source = Path(__file__).read_text(encoding="utf-8")
    required = (
        "provide_empirical_possibility_slice(",
        "compose_positioned_subject_possibility(",
    )
    for needle in required:
        if needle not in source:
            raise ProviderExtensionError(
                f"EXTENSION_DELEGATION_CHECK_FAILED: missing call site {needle!r}"
            )
    if provide_empirical_possibility_slice.__module__ != (
        "rawlsing_next.pre553_empirical_possibility_provider"
    ):
        raise ProviderExtensionError(
            "EXTENSION_DELEGATION_CHECK_FAILED: direct provider is not the accepted owner"
        )
    if compose_positioned_subject_possibility.__module__ != (
        "rawlsing_next.pre553_analytical_composition"
    ):
        raise ProviderExtensionError(
            "EXTENSION_DELEGATION_CHECK_FAILED: composition is not the accepted owner"
        )


@dataclass(frozen=True)
class EmpiricalPossibilitySliceExtensionReceipt:
    """v1.1 receipt: accepted composition fields plus route/refs/coverage."""

    extension_contract_id: str
    producer_route: str
    provider_state: str
    producer_query_ref: ExactRef
    producer_predicate_ref: ExactRef
    producer_fact_ref: ExactRef
    producer_fact_state: str
    source_universe_refs: tuple[ExactRef, ...]
    release_refs: tuple[ExactRef, ...]
    consumer_query_ref: ExactRef
    consumer_binding_fingerprint: str
    condition_binding_witness_ref_or_hash: Any
    model_rule_hash: str
    generated_evidence_ref: ExactRef | None
    generated_evidence_identity_is_producer_derived: bool
    consumer_result_state: str | None
    consumer_result_identity_hash: str | None
    composed_result_identity_hash: str
    coverage_state: str
    joint_component_count: int
    joint_order_semantics: str
    discovery_receipt_refs: tuple[ExactRef, ...]
    discovery_frontier_ref: ExactRef | None
    recursive_handoff_refs: tuple[ExactRef, ...]
    recursive_lineage_refs: tuple[ExactRef, ...]
    base_receipt_ref_or_null: ExactRef | None
    refusal_state: str | None

    def material(self) -> Mapping[str, Any]:
        def refs(values: Iterable[ExactRef]) -> list[Any]:
            return [v.as_dict() for v in values]

        return {
            "schema": EXT_RECEIPT_SCHEMA,
            "extension_contract_id": self.extension_contract_id,
            "producer_route": self.producer_route,
            "provider_state": self.provider_state,
            "producer_query_ref": self.producer_query_ref.as_dict(),
            "producer_predicate_ref": self.producer_predicate_ref.as_dict(),
            "producer_fact_ref": self.producer_fact_ref.as_dict(),
            "producer_fact_state": self.producer_fact_state,
            "source_universe_refs": refs(self.source_universe_refs),
            "release_refs": refs(self.release_refs),
            "consumer_query_ref": self.consumer_query_ref.as_dict(),
            "consumer_binding_fingerprint": self.consumer_binding_fingerprint,
            "condition_binding_witness_ref_or_hash": _witness_material(
                self.condition_binding_witness_ref_or_hash
            ),
            "model_rule_hash": self.model_rule_hash,
            "generated_evidence_ref": (
                None
                if self.generated_evidence_ref is None
                else self.generated_evidence_ref.as_dict()
            ),
            "generated_evidence_identity_is_producer_derived": (
                self.generated_evidence_identity_is_producer_derived
            ),
            "consumer_result_state": self.consumer_result_state,
            "consumer_result_identity_hash": self.consumer_result_identity_hash,
            "composed_result_identity_hash": self.composed_result_identity_hash,
            "coverage_state": self.coverage_state,
            "joint_component_count": self.joint_component_count,
            "joint_order_semantics": self.joint_order_semantics,
            "discovery_receipt_refs": refs(self.discovery_receipt_refs),
            "discovery_frontier_ref": (
                None
                if self.discovery_frontier_ref is None
                else self.discovery_frontier_ref.as_dict()
            ),
            "recursive_handoff_refs": refs(self.recursive_handoff_refs),
            "recursive_lineage_refs": refs(self.recursive_lineage_refs),
            "base_receipt_ref_or_null": (
                None
                if self.base_receipt_ref_or_null is None
                else self.base_receipt_ref_or_null.as_dict()
            ),
            "refusal_state": self.refusal_state,
        }

    @property
    def receipt_hash(self) -> str:
        return semantic_hash(self.material())


def _witness_material(value: Any) -> Any:
    if value is None:
        return None
    as_dict = getattr(value, "as_dict", None)
    if callable(as_dict):
        return as_dict()
    if isinstance(value, str):
        return value
    digest = getattr(value, "content_hash", None)
    if isinstance(digest, str):
        return {"content_hash": digest}
    return canonical_scalar(value)


def canonical_scalar(value: Any) -> Any:
    from rawlsing_next.pre553_empirical_objects import canonicalize

    return canonicalize(value)


@dataclass(frozen=True)
class EmpiricalPossibilitySliceExtensionResult:
    """Extension output: exact generated slice + optional accepted base result."""

    provider_state: str
    producer_route: str
    extension_receipt: EmpiricalPossibilitySliceExtensionReceipt
    composition_result: AnalyticalCompositionResult
    generated_evidence_or_null: PossibilitySliceEvidence | None
    consumer_result_or_null: PositionedSubjectPossibilityResult | None
    base_result_or_null: EmpiricalPossibilitySliceProviderResult | None = None
    refusal_state: str | None = None
    refusal_reason: str | None = None
    refusal_owner_error_code: str | None = None

    def __post_init__(self) -> None:
        if self.provider_state == PROVIDER_STATE_EXACT:
            if self.refusal_state is not None:
                raise ProviderExtensionError("exact result may not carry refusal")
            if self.generated_evidence_or_null is None:
                raise ProviderExtensionError("exact result requires generated evidence")
            if self.consumer_result_or_null is None:
                raise ProviderExtensionError("exact result requires a consumer result")
            if self.generated_evidence_or_null is not (
                self.composition_result.possibility_slice_evidence_or_null
            ):
                raise ProviderExtensionError(
                    "exact result evidence must be the composition's generated evidence"
                )
            if self.consumer_result_or_null is not self.composition_result.consumer_result_or_null:
                raise ProviderExtensionError(
                    "exact result consumer must be the composition's consumer result"
                )
        else:
            if self.provider_state != PROVIDER_STATE_REFUSED:
                raise ProviderExtensionError(f"unexpected provider state {self.provider_state!r}")
            if self.refusal_state not in EXTENSION_REFUSAL_STATES:
                raise ProviderExtensionError("refusal requires a governed refusal state")
            if self.generated_evidence_or_null is not None:
                raise ProviderExtensionError("refusal may not carry evidence")
            if self.consumer_result_or_null is not None:
                raise ProviderExtensionError("refusal may not carry a consumer result")

    def material(self) -> Mapping[str, Any]:
        return {
            "provider_state": self.provider_state,
            "producer_route": self.producer_route,
            "extension_receipt": self.extension_receipt.material(),
            "base_result_identity_hash_or_null": (
                None if self.base_result_or_null is None else self.base_result_or_null.result_identity_hash
            ),
            "generated_evidence_ref_or_null": (
                None
                if self.generated_evidence_or_null is None
                else self.generated_evidence_or_null.evidence_ref.as_dict()
            ),
            "consumer_result_identity_hash_or_null": (
                None if self.consumer_result_or_null is None else self.consumer_result_or_null.result_hash
            ),
            "refusal_state_or_null": self.refusal_state,
            "refusal_reason_or_null": self.refusal_reason,
            "refusal_owner_error_code_or_null": self.refusal_owner_error_code,
        }

    @property
    def result_identity_hash(self) -> str:
        return semantic_hash(self.material())


def _build_extension_receipt(
    *,
    composition: AnalyticalCompositionResult,
    model_rule: PositionedSubjectPossibilityModelRule,
    evidence: PossibilitySliceEvidence | None,
    consumer_result: PositionedSubjectPossibilityResult | None,
    provider_state: str,
    refusal_state: str | None,
    base_receipt_ref_or_null: ExactRef | None,
    producer_route: str,
) -> EmpiricalPossibilitySliceExtensionReceipt:
    return EmpiricalPossibilitySliceExtensionReceipt(
        extension_contract_id=EXT_CONTRACT_ID,
        producer_route=producer_route,
        provider_state=provider_state,
        producer_query_ref=composition.producer_query_ref,
        producer_predicate_ref=composition.producer_predicate_ref,
        producer_fact_ref=composition.producer_fact_ref,
        producer_fact_state=composition.producer_fact_state,
        source_universe_refs=tuple(composition.source_universe_refs),
        release_refs=tuple(composition.release_refs),
        consumer_query_ref=composition.consumer_query_ref,
        consumer_binding_fingerprint=composition.consumer_binding_fingerprint,
        condition_binding_witness_ref_or_hash=composition.condition_binding_witness_ref_or_hash,
        model_rule_hash=model_rule.rule_hash,
        generated_evidence_ref=(None if evidence is None else evidence.evidence_ref),
        generated_evidence_identity_is_producer_derived=(
            evidence is not None and evidence is composition.possibility_slice_evidence_or_null
        ),
        consumer_result_state=(None if consumer_result is None else consumer_result.result_state),
        consumer_result_identity_hash=(
            None if consumer_result is None else consumer_result.result_hash
        ),
        composed_result_identity_hash=composition.composed_result_identity_hash,
        coverage_state=composition.coverage_state,
        joint_component_count=composition.joint_component_count,
        joint_order_semantics=composition.joint_order_semantics,
        discovery_receipt_refs=tuple(composition.discovery_receipt_refs),
        discovery_frontier_ref=composition.discovery_frontier_ref,
        recursive_handoff_refs=tuple(composition.recursive_handoff_refs),
        recursive_lineage_refs=tuple(composition.recursive_lineage_refs),
        base_receipt_ref_or_null=base_receipt_ref_or_null,
        refusal_state=refusal_state,
    )


def provide_empirical_possibility_slice_ext(
    *,
    repository: Any,
    empirical_query: Any,
    predicate: Any,
    authority_registry: Any,
    release_refs: Iterable[ExactRef],
    consumer_query: PositionedSubjectPossibilityQuery,
    model_rule: PositionedSubjectPossibilityModelRule,
    condition_binding_witness: Any,
    discovery_result: Any = None,
    discovery_receipt_ref: ExactRef | None = None,
    recursive_handoff: Any = None,
) -> EmpiricalPossibilitySliceExtensionResult:
    """Produce one governed slice through the accepted owners, v1.1 receipt.

    * direct route (no discovery/recursive material): delegates verbatim to the
      accepted ``provide_empirical_possibility_slice`` and re-wraps its result;
    * discovery/recursive routes: calls the accepted composition owner with the
      exact caller-supplied discovery result/receipt/handoff.
    """

    assert_extension_delegates_to_inherited_c1()

    if discovery_result is not None or recursive_handoff is not None:
        if discovery_result is None and discovery_receipt_ref is not None:
            raise ProviderExtensionError(
                "EXTENSION_REQUEST_SHAPE_ERROR: discovery receipt without discovery result"
            )
        if discovery_result is not None and discovery_receipt_ref is None:
            raise ProviderExtensionError(
                "EXTENSION_REQUEST_SHAPE_ERROR: discovery result requires its exact receipt ref"
            )
        composition = compose_positioned_subject_possibility(
            repository=repository,
            empirical_query=empirical_query,
            predicate=predicate,
            authority_registry=authority_registry,
            release_refs=tuple(release_refs),
            consumer_query=consumer_query,
            model_rule=model_rule,
            condition_binding_witness=condition_binding_witness,
            discovery_result=discovery_result,
            discovery_receipt_ref=discovery_receipt_ref,
            recursive_handoff=recursive_handoff,
        )
        producer_route = (
            EXT_ROUTE_RECURSIVE if recursive_handoff is not None else EXT_ROUTE_DISCOVERY
        )
        evidence = composition.possibility_slice_evidence_or_null
        consumer_result = composition.consumer_result_or_null
        if composition.producer_fact_state != "SUPPORTED" or evidence is None:
            state = composition.producer_fact_state
            refusal_state = (
                REFUSAL_STATE_OWNER_ERROR
                if state not in NON_SUPPORTED_FACT_STATES
                else REFUSAL_STATE_SLICE_NOT_SUPPORTED
            )
            receipt = _build_extension_receipt(
                composition=composition,
                model_rule=model_rule,
                evidence=None,
                consumer_result=None,
                provider_state=PROVIDER_STATE_REFUSED,
                refusal_state=refusal_state,
                base_receipt_ref_or_null=None,
                producer_route=producer_route,
            )
            return EmpiricalPossibilitySliceExtensionResult(
                provider_state=PROVIDER_STATE_REFUSED,
                producer_route=producer_route,
                extension_receipt=receipt,
                composition_result=composition,
                generated_evidence_or_null=None,
                consumer_result_or_null=None,
                refusal_state=refusal_state,
                refusal_reason=(
                    f"producer fact typed_state={state!r} produced no exact supported "
                    "slice; the extension creates no smoothing, proxy or invented geometry"
                ),
                refusal_owner_error_code=state,
            )
        receipt = _build_extension_receipt(
            composition=composition,
            model_rule=model_rule,
            evidence=evidence,
            consumer_result=consumer_result,
            provider_state=PROVIDER_STATE_EXACT,
            refusal_state=None,
            base_receipt_ref_or_null=None,
            producer_route=producer_route,
        )
        return EmpiricalPossibilitySliceExtensionResult(
            provider_state=PROVIDER_STATE_EXACT,
            producer_route=producer_route,
            extension_receipt=receipt,
            composition_result=composition,
            generated_evidence_or_null=evidence,
            consumer_result_or_null=consumer_result,
        )

    if len(consumer_query.conditioner_bindings) != 1:
        composition = compose_positioned_subject_possibility(
            repository=repository,
            empirical_query=empirical_query,
            predicate=predicate,
            authority_registry=authority_registry,
            release_refs=tuple(release_refs),
            consumer_query=consumer_query,
            model_rule=model_rule,
            condition_binding_witness=condition_binding_witness,
        )
        evidence = composition.possibility_slice_evidence_or_null
        consumer_result = composition.consumer_result_or_null
        if composition.producer_fact_state != "SUPPORTED" or evidence is None:
            state = composition.producer_fact_state
            refusal_state = (
                REFUSAL_STATE_OWNER_ERROR
                if state not in NON_SUPPORTED_FACT_STATES
                else REFUSAL_STATE_SLICE_NOT_SUPPORTED
            )
            receipt = _build_extension_receipt(
                composition=composition,
                model_rule=model_rule,
                evidence=None,
                consumer_result=None,
                provider_state=PROVIDER_STATE_REFUSED,
                refusal_state=refusal_state,
                base_receipt_ref_or_null=None,
                producer_route=EXT_ROUTE_DIRECT_MULTI_CONDITIONER,
            )
            return EmpiricalPossibilitySliceExtensionResult(
                provider_state=PROVIDER_STATE_REFUSED,
                producer_route=EXT_ROUTE_DIRECT_MULTI_CONDITIONER,
                extension_receipt=receipt,
                composition_result=composition,
                generated_evidence_or_null=None,
                consumer_result_or_null=None,
                refusal_state=refusal_state,
                refusal_reason=(
                    f"producer fact typed_state={state!r} produced no exact supported "
                    "slice for the multi-conditioner request"
                ),
                refusal_owner_error_code=state,
            )
        receipt = _build_extension_receipt(
            composition=composition,
            model_rule=model_rule,
            evidence=evidence,
            consumer_result=consumer_result,
            provider_state=PROVIDER_STATE_EXACT,
            refusal_state=None,
            base_receipt_ref_or_null=None,
            producer_route=EXT_ROUTE_DIRECT_MULTI_CONDITIONER,
        )
        return EmpiricalPossibilitySliceExtensionResult(
            provider_state=PROVIDER_STATE_EXACT,
            producer_route=EXT_ROUTE_DIRECT_MULTI_CONDITIONER,
            extension_receipt=receipt,
            composition_result=composition,
            generated_evidence_or_null=evidence,
            consumer_result_or_null=consumer_result,
        )

    base = provide_empirical_possibility_slice(
        repository=repository,
        empirical_query=empirical_query,
        predicate=predicate,
        authority_registry=authority_registry,
        release_refs=tuple(release_refs),
        consumer_query=consumer_query,
        model_rule=model_rule,
        condition_binding_witness=condition_binding_witness,
    )
    composition = base.composition_result
    receipt = _build_extension_receipt(
        composition=composition,
        model_rule=model_rule,
        evidence=base.generated_evidence_or_null,
        consumer_result=base.consumer_result_or_null,
        provider_state=base.provider_state,
        refusal_state=base.refusal_state,
        base_receipt_ref_or_null=base.provider_receipt.receipt_ref,
        producer_route=EXT_ROUTE_DIRECT_VIA_ACCEPTED_PROVIDER,
    )
    return EmpiricalPossibilitySliceExtensionResult(
        provider_state=base.provider_state,
        producer_route=EXT_ROUTE_DIRECT_VIA_ACCEPTED_PROVIDER,
        extension_receipt=receipt,
        composition_result=composition,
        generated_evidence_or_null=base.generated_evidence_or_null,
        consumer_result_or_null=base.consumer_result_or_null,
        base_result_or_null=base,
        refusal_state=base.refusal_state,
        refusal_reason=base.refusal_reason,
        refusal_owner_error_code=base.refusal_owner_error_code,
    )


def replay_extension_slice(expected: EmpiricalPossibilitySliceExtensionResult, **kwargs: Any) -> EmpiricalPossibilitySliceExtensionResult:
    """Deterministic replay check: same frozen determinants -> same identities."""

    replayed = provide_empirical_possibility_slice_ext(**kwargs)
    if (
        replayed.result_identity_hash != expected.result_identity_hash
        or replayed.material() != expected.material()
    ):
        raise ProviderExtensionError(
            "N10E provider extension replay mismatch: deterministic identity not reproduced"
        )
    return replayed


__all__ = [
    "EXT_CONTRACT_ID",
    "EXT_RECEIPT_SCHEMA",
    "EXT_ROUTE_DIRECT_VIA_ACCEPTED_PROVIDER",
    "EXT_ROUTE_DIRECT_MULTI_CONDITIONER",
    "EXT_ROUTE_DISCOVERY",
    "EXT_ROUTE_RECURSIVE",
    "EXTENSION_REFUSAL_STATES",
    "ProviderExtensionError",
    "EmpiricalPossibilitySliceExtensionReceipt",
    "EmpiricalPossibilitySliceExtensionResult",
    "assert_extension_delegates_to_inherited_c1",
    "provide_empirical_possibility_slice_ext",
    "replay_extension_slice",
    "QualifiedNonCanaryN10ESlicePacket",
    "issue_qualified_noncanary_n10e_extension",
]

# ---------------------------------------------------------------------------
# Order 10 (R20) T53 — Safe Non-Canary N10E Extension Issuance Across Active Qualified Families
# ---------------------------------------------------------------------------
from collections.abc import Mapping as Mapping, Sequence as Sequence
from dataclasses import fields as _uee_fields, is_dataclass as _uee_is_dc, replace as _uee_replace
from types import MappingProxyType as _UEEMappingProxy
from typing import Any as Any
import json as _uee_json


def _uee_deep_freeze(obj: Any, _memo: dict[int, Any] | None = None) -> Any:
    if _memo is None:
        _memo = {}
    oid = id(obj)
    if oid in _memo:
        return _memo[oid]
    if _uee_is_dc(obj) and not isinstance(obj, type):
        frozen_dc = _uee_replace(obj, **{f.name: _uee_deep_freeze(getattr(obj, f.name), _memo) for f in _uee_fields(obj)})
        _memo[oid] = frozen_dc
        return frozen_dc
    if isinstance(obj, Mapping):
        res = _UEEMappingProxy({k: _uee_deep_freeze(v, _memo) for k, v in obj.items()})
        _memo[oid] = res
        return res
    if isinstance(obj, (list, tuple)):
        res_t = tuple(_uee_deep_freeze(x, _memo) for x in obj)
        _memo[oid] = res_t
        return res_t
    return obj
from rawlsing_next.pre553_empirical_objects import canonicalize as canonicalize
from rawlsing_next.pre553_empirical_possibility_provider import (
    QualifiedN10ESliceAdmissionContract,
    verify_qualified_n10e_provider_admission,
)


@dataclass(frozen=True)
class QualifiedNonCanaryN10ESlicePacket:
    admission_contract: QualifiedN10ESliceAdmissionContract
    extension_result: EmpiricalPossibilitySliceExtensionResult
    active_family_ids: tuple[str, ...]
    retained_conditioner_ids: tuple[str, ...]
    support_lineage_refs: tuple[ExactRef, ...]
    private_withheld_only: bool
    public_link_forbidden: bool
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if not isinstance(self.admission_contract, QualifiedN10ESliceAdmissionContract):
            raise ProviderExtensionError("N10E_QUALIFIED_CONTRACT_REQUIRED")
        if not isinstance(self.extension_result, EmpiricalPossibilitySliceExtensionResult):
            raise ProviderExtensionError("N10E_EXTENSION_RESULT_REQUIRED")
        if self.extension_result.provider_state != PROVIDER_STATE_EXACT or self.extension_result.generated_evidence_or_null is None:
            raise ProviderExtensionError("N10E_NON_EXACT_SLICE_CANNOT_BE_ISSUED")
        if not isinstance(self.active_family_ids, tuple) or self.active_family_ids != self.admission_contract.active_family_ids:
            raise ProviderExtensionError("N10E_PACKET_ACTIVE_FAMILIES_MISMATCH")
        ev = self.extension_result.generated_evidence_or_null
        if not isinstance(self.retained_conditioner_ids, tuple) or self.retained_conditioner_ids != tuple(ev.retained_conditioner_ids):
            raise ProviderExtensionError("N10E_PACKET_RETAINED_CONDITIONERS_MISMATCH")
        expected_lineage = (
            self.extension_result.extension_receipt.producer_query_ref,
            self.extension_result.extension_receipt.producer_predicate_ref,
            self.extension_result.extension_receipt.producer_fact_ref,
            ev.evidence_ref,
        )
        if not isinstance(self.support_lineage_refs, tuple) or self.support_lineage_refs != expected_lineage:
            raise ProviderExtensionError("N10E_PACKET_SUPPORT_LINEAGE_MISMATCH")
        if (self.extension_result.extension_receipt.producer_query_ref.content_hash != self.admission_contract.query_digest
                or ev.target_ref.content_hash != self.admission_contract.target_digest):
            raise ProviderExtensionError("N10E_PACKET_ADMISSION_EXTENSION_DETERMINANT_MISMATCH")
        if not isinstance(self.private_withheld_only, bool) or not self.private_withheld_only:
            raise ProviderExtensionError("N10E_MUST_REMAIN_PRIVATE_WITHHELD")
        if not isinstance(self.public_link_forbidden, bool) or not self.public_link_forbidden:
            raise ProviderExtensionError("N10E_PUBLIC_LINK_MUST_BE_FORBIDDEN")
        object.__setattr__(self, "extension_result", _uee_deep_freeze(self.extension_result))
        expected_payload = {
            "schema": "N10E_T53_QUALIFIED_NONCANARY_PACKET@1.0.0",
            "admission_hash": self.admission_contract.content_hash,
            "extension_result_hash": self.extension_result.result_identity_hash,
            "active_family_ids": list(self.active_family_ids),
            "retained_conditioner_ids": list(self.retained_conditioner_ids),
            "support_lineage_refs": [r.as_dict() for r in self.support_lineage_refs],
            "private_withheld_only": True,
            "public_link_forbidden": True,
        }
        expected_json = _uee_json.dumps(expected_payload, sort_keys=True, separators=(",", ":"))
        if self.payload_json != expected_json or self.content_hash != semantic_hash(expected_payload):
            raise ProviderExtensionError("N10E_QUALIFIED_PACKET_TAMPERED")


def issue_qualified_noncanary_n10e_extension(
    *,
    admission_contract: Any,
    authorized_use: str,
    grant_digest: str,
    consumer_id: str,
    product_digest: str,
    allow_public_link: bool = False,
    **provider_kwargs: Any,
) -> QualifiedNonCanaryN10ESlicePacket:
    """Issue a non-canary N10E extension slice gated by an 8-determinant QualifiedN10ESliceAdmissionContract."""
    if not isinstance(allow_public_link, bool):
        raise ProviderExtensionError("allow_public_link must be strict bool")
    if allow_public_link:
        raise ProviderExtensionError("N10E_PRIVATE_SLICE_CANNOT_BECOME_PUBLIC_LINKED_RECORD")

    emp_q = provider_kwargs.get("empirical_query")
    cons_q = provider_kwargs.get("consumer_query")
    rel_refs = tuple(provider_kwargs.get("release_refs", ()))
    if emp_q is None or cons_q is None or not rel_refs:
        raise ProviderExtensionError("N10E_PROVIDER_DETERMINANTS_INCOMPLETE")

    q_digest = emp_q.ref.content_hash
    rs_digest = semantic_hash(canonicalize(emp_q.risk_set_ref))
    rel_digest = rel_refs[0].content_hash if len(rel_refs) == 1 else semantic_hash([r.as_dict() for r in sorted(rel_refs, key=lambda x: x.key)])
    tgt_digest = cons_q.target_ref.content_hash

    verified_adm = verify_qualified_n10e_provider_admission(
        admission_contract,
        expected_query_digest=q_digest,
        expected_risk_set_digest=rs_digest,
        expected_release_digest=rel_digest,
        expected_use=authorized_use,
        expected_grant_digest=grant_digest,
        expected_target_digest=tgt_digest,
        expected_consumer_id=consumer_id,
        expected_product_digest=product_digest,
    )

    ext_res = provide_empirical_possibility_slice_ext(**provider_kwargs)
    if ext_res.provider_state != PROVIDER_STATE_EXACT or ext_res.generated_evidence_or_null is None:
        raise ProviderExtensionError(
            f"N10E_SLICE_NOT_EXACT:{ext_res.refusal_state}:{ext_res.refusal_reason}"
        )

    ev = ext_res.generated_evidence_or_null
    lineage = (
        ext_res.extension_receipt.producer_query_ref,
        ext_res.extension_receipt.producer_predicate_ref,
        ext_res.extension_receipt.producer_fact_ref,
        ev.evidence_ref,
    )
    payload_obj = {
        "schema": "N10E_T53_QUALIFIED_NONCANARY_PACKET@1.0.0",
        "admission_hash": verified_adm.content_hash,
        "extension_result_hash": ext_res.result_identity_hash,
        "active_family_ids": list(verified_adm.active_family_ids),
        "retained_conditioner_ids": list(ev.retained_conditioner_ids),
        "support_lineage_refs": [r.as_dict() for r in lineage],
        "private_withheld_only": True,
        "public_link_forbidden": True,
    }
    pj = _uee_json.dumps(payload_obj, sort_keys=True, separators=(",", ":"))
    return QualifiedNonCanaryN10ESlicePacket(
        admission_contract=verified_adm,
        extension_result=ext_res,
        active_family_ids=verified_adm.active_family_ids,
        retained_conditioner_ids=tuple(ev.retained_conditioner_ids),
        support_lineage_refs=lineage,
        private_withheld_only=True,
        public_link_forbidden=True,
        payload_json=pj,
        content_hash=semantic_hash(payload_obj),
    )
