"""R95 R06 source-separated world selected-view binding (TEST_ONLY).

Binds independently typed source-indexed fields to the actual unchanged N10E
positioned-subject consumer through the accepted composition owner. It creates
no new evidence, geometry, pooling or temporal authority.
"""
from __future__ import annotations

import hashlib
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

from rawlsing_next.pre553_analytical_composition import compose_positioned_subject_possibility
from rawlsing_next.pre553_empirical_objects import ExactRef, canonicalize, semantic_hash


P41_COMMIT = "f27d1101048638bba395143a48efb7ef00bfcda4"
P41_PACKET = ("WORKER_RETURNS/PYAT-R41-P41-GENERIC-PROGRESSIVE-"
              "N10E-N10W-SERVING-R1")
_P41_PINNED = None


def _tree_sha256(root: Path) -> str:
    entries = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        rel = path.relative_to(root).as_posix()
        entries.append((rel, hashlib.sha256(path.read_bytes()).hexdigest()))
    return semantic_hash(entries)


def _pinned_p41_runtime() -> Path:
    """Current repository-owned source closure; historical pin is provenance only."""
    from rawlsing_next import sourcefree_world
    return Path(sourcefree_world.__file__).resolve().parent


def _validate_pinned_runtime(candidate: str) -> Path:
    if not isinstance(candidate, str) or not candidate:
        raise WorldBindingError("P41_RUNTIME_PIN_REQUIRED")
    candidate_path = Path(candidate).resolve()
    if not candidate_path.is_dir():
        raise WorldBindingError("UNTRUSTED_P41_RUNTIME")
    pinned = _pinned_p41_runtime()
    if _tree_sha256(candidate_path) != _tree_sha256(pinned):
        raise WorldBindingError("UNTRUSTED_P41_RUNTIME")
    return pinned


def _purge_p41_modules() -> None:
    for name in tuple(sys.modules):
        if (name in {"bootstrap", "p41_service", "fixture", "readthrough"}
                or name == "product" or name.startswith("product.")):
            del sys.modules[name]


@dataclass(frozen=True)
class R06TrustedExecutionContext:
    learned_consumer: Any
    original_ref: ExactRef
    step: Mapping[str, Any]
    empirical: Mapping[str, Any]
    structural_revision: bool
    p41_runtime: str
    coordinator: Any
    execution_request: Any
    original_view: Any

    def verify_original(self) -> Any:
        bound = self.coordinator.execute(self.execution_request)
        if bound.original_ref != self.original_ref:
            raise WorldBindingError("R05_COORDINATOR_ORIGINAL_MISMATCH")
        if self.original_view.original_ref != self.original_ref:
            raise WorldBindingError("R05_COORDINATOR_ORIGINAL_MISMATCH")
        if self.step.get("content_hash") != self.learned_consumer.consumer_result.result_hash:
            raise WorldBindingError("R05_ACTUAL_STEP_CONSUMER_MISMATCH")
        if not bound.view.compositions:
            raise WorldBindingError("R05_COORDINATOR_ORIGINAL_EMPTY")
        if (bound.view.compositions[0].consumer_result_or_null is None
                or bound.view.compositions[0].consumer_result_or_null.result_hash
                != self.learned_consumer.consumer_result.result_hash):
            raise WorldBindingError("R05_COORDINATOR_CONSUMER_MISMATCH")
        return bound


_TRUSTED_CONTEXTS: dict[str, R06TrustedExecutionContext] = {}


def configure_trusted_execution_context(
    *,
    p41_runtime: str,
    learned_consumer: Any,
    step: Mapping[str, Any],
    empirical: Mapping[str, Any],
    structural_revision: bool,
    coordinator: Any,
    execution_request: Any,
    original_ref: ExactRef,
    original_view: Any,
) -> str:
    pinned = _validate_pinned_runtime(p41_runtime)
    context = R06TrustedExecutionContext(
        learned_consumer=learned_consumer, original_ref=original_ref,
        step=dict(step), empirical=empirical,
        structural_revision=structural_revision, p41_runtime=str(pinned),
        coordinator=coordinator, execution_request=execution_request,
        original_view=original_view,
    )
    context.verify_original()
    handle = "r06ctx-" + hashlib.sha256(os.urandom(32)).hexdigest()
    _TRUSTED_CONTEXTS[handle] = context
    return handle


class WorldBindingError(ValueError):
    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code
        self.detail = detail


@dataclass(frozen=True)
class WorldFieldBinding:
    binding_id: str
    empirical_coordinate_ref: ExactRef
    exact_value: Any
    subject_fact_ref: ExactRef
    source_universe_ref: ExactRef
    release_ref: ExactRef
    unit: str
    role: str = "STRUCTURAL"
    clock_ref: str | None = None
    relation_ref: ExactRef | None = None

    def __post_init__(self) -> None:
        if not self.binding_id or not self.unit or not self.role:
            raise WorldBindingError("WORLD_FIELD_IDENTITY_INCOMPLETE")
        if self.role not in {"STRUCTURAL", "CONTEXT"}:
            raise WorldBindingError("WORLD_FIELD_ROLE_UNKNOWN")
        if not all(isinstance(ref, ExactRef) for ref in (
            self.empirical_coordinate_ref, self.subject_fact_ref,
            self.source_universe_ref, self.release_ref,
        )):
            raise WorldBindingError("WORLD_FIELD_EXACT_REF_REQUIRED")

    def material(self) -> dict[str, Any]:
        return {
            "binding_id": self.binding_id,
            "empirical_coordinate_ref": self.empirical_coordinate_ref.as_dict(),
            "exact_value": self.exact_value,
            "subject_fact_ref": self.subject_fact_ref.as_dict(),
            "source_universe_ref": self.source_universe_ref.as_dict(),
            "release_ref": self.release_ref.as_dict(),
            "unit": self.unit, "role": self.role,
            "clock_ref": self.clock_ref,
            "relation_ref": None if self.relation_ref is None else self.relation_ref.as_dict(),
        }


@dataclass(frozen=True)
class WorldSelectionRequest:
    fields: tuple[WorldFieldBinding, ...]
    repository: Any
    empirical_query: Any
    predicate: Any
    authority_registry: Any
    release_refs: tuple[ExactRef, ...]
    consumer_query: Any
    model_rule: Any
    condition_binding_witness: Any
    currentness: str = "CURRENT"
    relation_transport_ref: ExactRef | None = None
    relation_transport_authorized: bool = False
    ff_structural_authority_ref: ExactRef | None = None
    ff_structural_admission: Any | None = None
    temporal_pair_ref: ExactRef | None = None
    observed_temporal_pair_refs: tuple[ExactRef, ...] = ()
    as_of_ref: str | None = None


@dataclass(frozen=True)
class WorldSelectedView:
    state: str
    reason_code: str
    field_refs: tuple[ExactRef, ...]
    source_universe_ref: ExactRef
    release_ref: ExactRef
    consumer_result: Any | None
    consumer_values_read: Mapping[str, Any] | None
    view_hash: str
    z_unresolved: bool = True

    def material(self) -> dict[str, Any]:
        return {
            "state": self.state, "reason_code": self.reason_code,
            "field_refs": [ref.as_dict() for ref in self.field_refs],
            "source_universe_ref": self.source_universe_ref.as_dict(),
            "release_ref": self.release_ref.as_dict(),
            "consumer_result_hash": (
                None if self.consumer_result is None
                else self.consumer_result.result_hash
            ),
            "consumer_values_read": self.consumer_values_read,
            "view_hash": self.view_hash, "z_unresolved": self.z_unresolved,
        }


def _refusal(code: str, request: WorldSelectionRequest, field_refs: tuple[ExactRef, ...]) -> WorldSelectedView:
    material = {
        "state": "REFUSED", "reason_code": code,
        "fields": [ref.as_dict() for ref in field_refs],
        "source": request.consumer_query.source_universe_ref.as_dict(),
        "release": request.consumer_query.release_ref.as_dict(),
    }
    return WorldSelectedView(
        state="REFUSED", reason_code=code, field_refs=field_refs,
        source_universe_ref=request.consumer_query.source_universe_ref,
        release_ref=request.consumer_query.release_ref,
        consumer_result=None, consumer_values_read=None,
        view_hash=semantic_hash(material),
    )


def select_world_view(request: WorldSelectionRequest) -> WorldSelectedView:
    """Validate source-separated world fields and invoke the unchanged N10E consumer."""
    if request.currentness != "CURRENT":
        return _refusal("WORLD_CURRENTNESS_NOT_CURRENT", request, ())
    fields = tuple(request.fields)
    if len(fields) < 2:
        return _refusal("WORLD_REQUIRES_AT_LEAST_TWO_FIELDS", request, ())
    if len({field.binding_id for field in fields}) != len(fields):
        return _refusal("WORLD_DUPLICATE_FIELD_BINDING", request, ())
    field_refs = tuple(sorted((field.empirical_coordinate_ref for field in fields), key=lambda ref: ref.key))
    if any(field.source_universe_ref != request.consumer_query.source_universe_ref
           or field.release_ref != request.consumer_query.release_ref for field in fields):
        return _refusal("WORLD_FIELD_SOURCE_RELEASE_MISMATCH", request, field_refs)
    if any(field.release_ref not in request.release_refs for field in fields):
        return _refusal("WORLD_FIELD_RELEASE_NOT_ADMITTED", request, field_refs)
    units = {field.unit for field in fields}
    if len(units) > 1:
        return _refusal("CROSS_UNIT_LINKED_QUERY_UNAVAILABLE", request, field_refs)
    if any(field.role == "CONTEXT" for field in fields):
        return _refusal("CONTEXT_STRUCTURAL_AUTHORITY_HELD", request, field_refs)
    clocks = {field.clock_ref for field in fields if field.clock_ref is not None}
    if len(clocks) > 1:
        if (request.temporal_pair_ref is None or not request.observed_temporal_pair_refs
                or request.temporal_pair_ref not in request.observed_temporal_pair_refs):
            return _refusal("UNOBSERVED_TEMPORAL_PAIR", request, field_refs)
    query_bindings = tuple(request.consumer_query.conditioner_bindings)
    expected = {
        (field.empirical_coordinate_ref.key, field.subject_fact_ref.key)
        for field in fields
    }
    observed = {
        (binding.empirical_coordinate_ref.key, binding.subject_fact_ref.key)
        for binding in query_bindings
    }
    if expected != observed:
        return _refusal("WORLD_FIELD_CONSUMER_MISMATCH", request, field_refs)
    try:
        composition = compose_positioned_subject_possibility(
            repository=request.repository,
            empirical_query=request.empirical_query,
            predicate=request.predicate,
            authority_registry=request.authority_registry,
            release_refs=request.release_refs,
            consumer_query=request.consumer_query,
            model_rule=request.model_rule,
            condition_binding_witness=request.condition_binding_witness,
        )
    except Exception as exc:
        return _refusal("WORLD_NATIVE_CONSUMER_REFUSED:" + type(exc).__name__, request, field_refs)
    consumer = composition.consumer_result_or_null
    if consumer is None:
        return _refusal("WORLD_CONSUMER_RESULT_UNAVAILABLE:" + composition.analytical_state, request, field_refs)
    values = {
        "consumer_result_hash": consumer.result_hash,
        "consumer_values_read": consumer.material(),
        "analytical_state": composition.analytical_state,
        "conditioner_ids": request.consumer_query.conditioner_ids,
        "as_of_ref": request.as_of_ref,
    }
    material = {
        "state": composition.analytical_state,
        "fields": [field.material() for field in sorted(fields, key=lambda item: item.binding_id)],
        "consumer_query_ref": request.consumer_query.ref.as_dict(),
        "consumer_result_hash": consumer.result_hash,
        "consumer_values": consumer.material(),
        "source": request.consumer_query.source_universe_ref.as_dict(),
        "release": request.consumer_query.release_ref.as_dict(),
        "as_of_ref": request.as_of_ref,
    }
    return WorldSelectedView(
        state=composition.analytical_state, reason_code="WORLD_SELECTED_VIEW",
        field_refs=field_refs,
        source_universe_ref=request.consumer_query.source_universe_ref,
        release_ref=request.consumer_query.release_ref,
        consumer_result=consumer, consumer_values_read=values,
        view_hash=semantic_hash(material),
    )


__all__ = [
    "WorldBindingError",
    "WorldFieldBinding",
    "WorldSelectionRequest",
    "WorldSelectedView",
    "select_world_view",
    "PortableWorldRuntimeQualificationReceipt",
    "qualify_gitless_world_portability_and_r08_adapter",
    "GeneralN9WorldMaterialView",
    "bind_general_n9_world_material_view",
]


# ---------------------------------------------------------------------------
# Actual joined N9/N10W/E04 adapter (J42/P41 runtime, TEST_ONLY).

@dataclass(frozen=True)
class JoinedWorldField:
    field_id: str
    expected_value: Any
    unit: str = "SYNTHETIC_INDIVIDUAL_RESPONDENT"
    role: str = "STRUCTURAL"
    clock_ref: str | None = None
    relation_ref: ExactRef | None = None

    def __post_init__(self) -> None:
        if not self.field_id or not self.unit or not self.role:
            raise WorldBindingError("JOINED_FIELD_IDENTITY_INCOMPLETE")
        if self.role not in {"STRUCTURAL", "CONTEXT"}:
            raise WorldBindingError("JOINED_FIELD_ROLE_UNKNOWN")


@dataclass(frozen=True)
class JoinedWorldSelectionRequest:
    joined_receipts: Mapping[str, Any]
    view_key: str
    fields: tuple[JoinedWorldField, ...]
    source_rows_hash: str
    currentness: str = "CURRENT"
    as_of_ref: str | None = None
    relation_transport_ref: ExactRef | None = None
    relation_transport_authorized: bool = False
    ff_structural_authority_ref: ExactRef | None = None
    ff_structural_admission: Any | None = None
    temporal_pair_ref: ExactRef | None = None
    observed_temporal_pair_refs: tuple[ExactRef, ...] = ()


@dataclass(frozen=True)
class JoinedWorldSelectedView:
    state: str
    reason_code: str
    view_key: str
    field_ids: tuple[str, ...]
    consumer_values_read: Mapping[str, Any] | None
    view_hash: str
    z_unresolved: bool = True

    def material(self) -> Mapping[str, Any]:
        return {
            "state": self.state, "reason_code": self.reason_code,
            "view_key": self.view_key, "field_ids": list(self.field_ids),
            "consumer_values_read": self.consumer_values_read,
            "view_hash": self.view_hash, "z_unresolved": self.z_unresolved,
        }


def _joined_refusal(code: str, request: JoinedWorldSelectionRequest,
                    field_ids: tuple[str, ...] = ()) -> JoinedWorldSelectedView:
    return JoinedWorldSelectedView(
        state="REFUSED", reason_code=code, view_key=request.view_key,
        field_ids=field_ids, consumer_values_read=None,
        view_hash=semantic_hash({"state": "REFUSED", "reason": code,
                                 "view_key": request.view_key,
                                 "field_ids": list(field_ids)}),
    )


def select_joined_world_view(request: JoinedWorldSelectionRequest) -> JoinedWorldSelectedView:
    """Select from the actual unchanged J42/P41 N9/N10W/E04 product.

    The caller supplies receipts produced by the pinned J42 build; this adapter
    validates identities and returns a world-view assertion. It does not
    reimplement or replace the native consumer.
    """
    if request.currentness != "CURRENT":
        return _joined_refusal("WORLD_CURRENTNESS_NOT_CURRENT", request)
    receipts = request.joined_receipts
    if not isinstance(receipts, Mapping):
        return _joined_refusal("JOINED_RECEIPTS_REQUIRED", request)
    p41 = (receipts.get("p41_joined_receipts") or {}).get(request.view_key)
    joined = (receipts.get("joined_consumer_receipts") or {}).get(request.view_key)
    if not isinstance(p41, Mapping) or not isinstance(joined, Mapping):
        return _joined_refusal("JOINED_VIEW_NOT_FOUND", request)
    if (p41.get("schema") != "PYAT_R41_P41_GENERIC_POSSIBILITY_RECEIPT@1"
            or p41.get("service") != "P41_GENERIC_POSSIBILITY_SERVICE@1"):
        return _joined_refusal("JOINED_CONSUMER_CONTRACT_MISMATCH", request)
    providers = p41.get("providers") or {}
    if (not str(providers.get("n9_world", "")).startswith("W41_")
            or not str(providers.get("n10e_empirical", "")).startswith("E41_")
            or not str(providers.get("n10w_progressive", "")).startswith("P41_")):
        return _joined_refusal("JOINED_PROVIDER_IDENTITY_MISMATCH", request)
    material = joined.get("material") or {}
    if (material.get("service_contract")
            != "J42_JOINED_E41_W41_P41_PREV3_CONSUMER@1"):
        return _joined_refusal("JOINED_E04_CONSUMER_CONTRACT_MISMATCH", request)
    bindings = p41.get("j42_bindings") or {}
    if (not request.source_rows_hash
            or bindings.get("e41_rows_hash") != request.source_rows_hash
            or material.get("e41_rows_hash") != request.source_rows_hash):
        return _joined_refusal("JOINED_SOURCE_ROWS_MISMATCH", request)
    clock = bindings.get("w41_clock") or {}
    if request.as_of_ref is not None and request.as_of_ref not in {
        clock.get("valid_at"), clock.get("published_asof"), clock.get("test_now")
    }:
        return _joined_refusal("JOINED_AS_OF_MISMATCH", request)
    fields = tuple(request.fields)
    field_ids = tuple(field.field_id for field in fields)
    if len(fields) < 2:
        return _joined_refusal("WORLD_REQUIRES_AT_LEAST_TWO_FIELDS", request, field_ids)
    if len(set(field_ids)) != len(fields):
        return _joined_refusal("WORLD_DUPLICATE_FIELD_BINDING", request, field_ids)
    rules = (p41.get("n9_world") or {}).get("rules") or {}
    for field in fields:
        if field.field_id not in rules:
            return _joined_refusal("JOINED_WORLD_FIELD_ABSENT", request, field_ids)
        if rules[field.field_id].get("value") != field.expected_value:
            return _joined_refusal("JOINED_WORLD_FIELD_VALUE_MISMATCH", request, field_ids)
        if field.field_id not in set(material.get("dependencies") or ()):
            return _joined_refusal("JOINED_FIELD_NOT_CONSUMED", request, field_ids)
    units = {field.unit for field in fields}
    if len(units) > 1:
        return _joined_refusal("CROSS_UNIT_LINKED_QUERY_UNAVAILABLE", request, field_ids)
    if any(field.role == "CONTEXT" for field in fields):
        return _joined_refusal("CONTEXT_STRUCTURAL_AUTHORITY_HELD", request, field_ids)
    clocks = {field.clock_ref for field in fields if field.clock_ref is not None}
    if len(clocks) > 1:
        if (request.temporal_pair_ref is None or not request.observed_temporal_pair_refs
                or request.temporal_pair_ref not in request.observed_temporal_pair_refs):
            return _joined_refusal("UNOBSERVED_TEMPORAL_PAIR", request, field_ids)
    n10e = p41.get("n10e_steps") or ()
    n10w = p41.get("n10w") or {}
    structural = p41.get("structural") or {}
    if (len(n10e) < 1
            or not all(step.get("state") == "EXACT_SUPPORTED" for step in n10e)
            or not n10w.get("positioned_consumptions")
            or not structural.get("routes")):
        return _joined_refusal("JOINED_CONSUMER_NOT_PRODUCTIVE", request, field_ids)
    values = {
        "schema": "R95_R06_JOINED_WORLD_VIEW@1",
        "view_key": request.view_key,
        "field_values": {field.field_id: field.expected_value for field in fields},
        "n9_clock": clock,
        "n9_currentness": (p41.get("n9_world") or {}).get("currentness"),
        "n9_routes": structural.get("routes"),
        "n10e_steps": n10e,
        "n10w": n10w,
        "joined_receipt_hash": joined.get("receipt_hash"),
        "p41_receipt_hash": p41.get("content_hash"),
        "consumer": p41.get("consumer"),
        "families": {"n9": providers.get("n9_world"),
                     "n10e": providers.get("n10e_empirical"),
                     "n10w": providers.get("n10w_progressive")},
        "z_unresolved": True,
    }
    return JoinedWorldSelectedView(
        state="SELECTED_VIEW_FROM_ACTUAL_JOINED_CONSUMER",
        reason_code="WORLD_SELECTED_VIEW",
        view_key=request.view_key, field_ids=field_ids,
        consumer_values_read=values,
        view_hash=semantic_hash(values),
    )


# ---------------------------------------------------------------------------
# R05 accepted-product -> actual P41 N9/N10W/E04 consumer (R06R3).

from typing import Callable


@dataclass(frozen=True)
class R05WorldField:
    field_id: str
    expected_value: Any
    unit: str
    role: str = "STRUCTURAL"
    clock_ref: str | None = None
    relation_ref: ExactRef | None = None
    temporal_expected_value: Any = None
    field_ref: ExactRef | None = None

    def __post_init__(self) -> None:
        if not self.field_id or not self.unit or not self.role:
            raise WorldBindingError("R05_FIELD_IDENTITY_INCOMPLETE")
        if self.role not in {"STRUCTURAL", "CONTEXT"}:
            raise WorldBindingError("R05_FIELD_ROLE_UNKNOWN")


@dataclass(frozen=True)
class R05ActualExecution:
    """Host-retained actual P41 execution inputs, not a caller receipt."""

    p41_runtime: str
    empirical: Mapping[str, Any]
    step: Mapping[str, Any]
    learned_consumer: Any
    structural_revision: bool = True
    coordinator_original_ref: ExactRef | None = None
    trusted_context: R06TrustedExecutionContext | None = None
    execution_handle: str | None = None


@dataclass(frozen=True)
class R05WorldConsumerRequest:
    learned_consumer: Any
    fields: tuple[R05WorldField, ...]
    consumer: Callable[[str], Mapping[str, Any]] | None
    source_universe_ref: ExactRef
    release_ref: ExactRef
    source_rows_hash: str
    temporal_pair_ref: ExactRef | None = None
    observed_temporal_pair_refs: tuple[ExactRef, ...] = ()
    currentness: str = "CURRENT"
    as_of_ref: str | None = None
    relation_transport_ref: ExactRef | None = None
    relation_transport_authorized: bool = False
    ff_structural_authority_ref: ExactRef | None = None
    ff_structural_admission: Any | None = None
    actual_execution: R05ActualExecution | None = None
    claimed_receipts: Mapping[str, Mapping[str, Any]] | None = None
    execution_handle: str | None = None


@dataclass(frozen=True)
class R05WorldSelectedView:
    state: str
    reason_code: str
    field_ids: tuple[str, ...]
    consumer_values_read: Mapping[str, Any] | None
    view_hash: str
    temporal_changed: bool = False
    z_unresolved: bool = True

    def material(self) -> Mapping[str, Any]:
        return {
            "state": self.state, "reason_code": self.reason_code,
            "field_ids": list(self.field_ids),
            "consumer_values_read": self.consumer_values_read,
            "view_hash": self.view_hash,
            "temporal_changed": self.temporal_changed,
            "z_unresolved": self.z_unresolved,
        }


def _r05_refusal(code: str, request: R05WorldConsumerRequest,
                 field_ids: tuple[str, ...] = ()) -> R05WorldSelectedView:
    return R05WorldSelectedView(
        state="REFUSED", reason_code=code, field_ids=field_ids,
        consumer_values_read=None,
        view_hash=semantic_hash({"state": "REFUSED", "reason": code,
                                 "fields": list(field_ids)}),
    )


def _actual_temporal_payload(receipt: Mapping[str, Any]) -> Mapping[str, Any]:
    """Actual consumer value projection; excludes clock/hash/provenance labels."""
    steps = []
    for step in receipt.get("n10e_steps") or ():
        steps.append({
            "target": step.get("target"),
            "conditioners": step.get("conditioners"),
            "state": step.get("state"),
            "denominator": step.get("denominator"),
            "cells": step.get("cells"),
        })
    n10w = receipt.get("n10w") or {}
    return {
        "routes": (receipt.get("structural") or {}).get("routes"),
        "n10e": steps,
        "n10w_consumptions": n10w.get("positioned_consumptions"),
        "n10w_state": n10w.get("progressive_chain_state"),
    }


def _validate_r05_receipt(receipt: Any, request: R05WorldConsumerRequest,
                          fields: tuple[R05WorldField, ...], learned: Any,
                          *, temporal: bool) -> tuple[Mapping[str, Any] | None, str | None]:
    if not isinstance(receipt, Mapping):
        return None, "R05_CONSUMER_RECEIPT_REQUIRED"
    expected_hash = receipt.get("content_hash")
    material = {key: value for key, value in receipt.items() if key != "content_hash"}
    if not expected_hash or semantic_hash(material) != expected_hash:
        return None, "R05_CONSUMER_RECEIPT_HASH_MISMATCH"
    if (receipt.get("schema") != "PYAT_R41_P41_GENERIC_POSSIBILITY_RECEIPT@1"
            or receipt.get("service") != "P41_GENERIC_POSSIBILITY_SERVICE@1"):
        return None, "R05_P41_CONSUMER_CONTRACT_MISMATCH"
    providers = receipt.get("providers") or {}
    if providers.get("n10w_progressive") not in {
        "E03_PROGRESSIVE_CHAIN@1", "P41_GENERIC_POSSIBILITY_SERVICE@1"
    }:
        return None, "R05_P41_N10W_PROVIDER_MISMATCH"
    n9 = receipt.get("n9_world") or {}
    binding = n9.get("r05_binding") or {}
    if not binding:
        return None, "R05_LEARNED_BINDING_ABSENT"
    if (binding.get("source_universe_ref") != request.source_universe_ref.as_dict()
            or binding.get("release_ref") != request.release_ref.as_dict()):
        return None, "R05_SOURCE_RELEASE_MISMATCH"
    if binding.get("source_rows_hash") != request.source_rows_hash:
        return None, "R05_SOURCE_ROWS_MISMATCH"
    if binding.get("learned_receipt_ref") != learned.learned_receipt_ref.as_dict():
        return None, "R05_LEARNED_RECEIPT_MISMATCH"
    if binding.get("m1_disposition_ref") != learned.m1_disposition_ref.as_dict():
        return None, "R05_M1_DISPOSITION_MISMATCH"
    if binding.get("m2_release_ref") != learned.m2_release_ref.as_dict():
        return None, "R05_M2_RELEASE_MISMATCH"
    consumer_hash = learned.consumer_result.result_hash
    if binding.get("consumer_result_hash") != consumer_hash:
        return None, "R05_CONSUMER_RESULT_MISMATCH"
    if (learned.evidence_ref is None
            or binding.get("evidence_ref") != learned.evidence_ref.as_dict()):
        return None, "R05_EVIDENCE_REF_MISMATCH"
    steps = receipt.get("n10e_steps") or ()
    if not steps or any(step.get("content_hash") != consumer_hash for step in steps):
        return None, "R05_N10E_STEP_BINDING_MISMATCH"
    if learned.producer_query_ref is None or learned.producer_predicate_ref is None:
        return None, "R05_LEARNED_PRODUCER_REFERENCE_ABSENT"
    geometry = getattr(learned.consumer_result, "exact_geometry", None) or {}
    for step in steps:
        if step.get("producer_query_ref") != learned.producer_query_ref.as_dict():
            return None, "R05_N10E_QUERY_BINDING_MISMATCH"
        if step.get("producer_query_ref") != geometry.get("producer_query_ref"):
            return None, "R05_N10E_QUERY_BINDING_MISMATCH"
        if step.get("producer_fact_ref") != geometry.get("source_fact_ref"):
            return None, "R05_N10E_FACT_BINDING_MISMATCH"
        if step.get("evidence_ref") != learned.evidence_ref.as_dict():
            return None, "R05_N10E_EVIDENCE_BINDING_MISMATCH"
    if not (receipt.get("n10w") or {}).get("positioned_consumptions"):
        return None, "R05_N10W_CONSUMPTION_ABSENT"
    if not (receipt.get("structural") or {}).get("routes"):
        return None, "R05_E04_STRUCTURAL_ROUTES_ABSENT"
    rules = n9.get("rules") or {}
    for field in fields:
        if field.field_id not in rules:
            return None, "R05_WORLD_FIELD_ABSENT"
        expected = field.temporal_expected_value if (
            temporal and field.temporal_expected_value is not None
        ) else field.expected_value
        if rules[field.field_id].get("value") != expected:
            return None, "R05_WORLD_FIELD_VALUE_MISMATCH"
    selection = n9.get("selection") or {}
    if request.as_of_ref is not None and request.as_of_ref not in {
        selection.get("valid_at"), selection.get("published_asof")
    }:
        return None, "R05_AS_OF_MISMATCH"
    return receipt, None


def _validate_ff_admission(request: R05WorldConsumerRequest,
                           fields: tuple[R05WorldField, ...]) -> str | None:
    if any(field.role == "CONTEXT" for field in fields):
        return "CONTEXT_STRUCTURAL_AUTHORITY_HELD"
    return None


def _execute_p41_world(
    request: R05WorldConsumerRequest,
    context: R06TrustedExecutionContext,
) -> dict[str, Mapping[str, Any]]:
    actual = request.actual_execution
    if actual is not None:
        actual_pinned = _validate_pinned_runtime(actual.p41_runtime)
        if str(actual_pinned) != context.p41_runtime:
            raise WorldBindingError("UNTRUSTED_P41_RUNTIME")
        if actual.coordinator_original_ref != context.original_ref:
            raise WorldBindingError("R05_COORDINATOR_ORIGINAL_MISMATCH")
        if actual.learned_consumer is not context.learned_consumer:
            requested = actual.learned_consumer
            learned = context.learned_consumer
            if (learned.learned_receipt_ref != requested.learned_receipt_ref
                    or learned.m1_disposition_ref != requested.m1_disposition_ref
                    or learned.m2_release_ref != requested.m2_release_ref
                    or learned.consumer_result.result_hash
                    != requested.consumer_result.result_hash
                    or getattr(learned, "evidence_ref", None)
                    != getattr(requested, "evidence_ref", None)):
                raise WorldBindingError("R05_LEARNED_ORIGINAL_MISMATCH")
        if dict(actual.step) != dict(context.step):
            raise WorldBindingError("R05_ACTUAL_STEP_ORIGINAL_MISMATCH")
    requested = request.learned_consumer
    learned = context.learned_consumer
    if (learned.learned_receipt_ref != requested.learned_receipt_ref
            or learned.m1_disposition_ref != requested.m1_disposition_ref
            or learned.m2_release_ref != requested.m2_release_ref
            or learned.consumer_result.result_hash
            != requested.consumer_result.result_hash
            or getattr(learned, "evidence_ref", None)
            != getattr(requested, "evidence_ref", None)):
        raise WorldBindingError("R05_LEARNED_ORIGINAL_MISMATCH")
    from rawlsing_next.sourcefree_world.p41_service import P41Service
    from rawlsing_next.sourcefree_world.world import SelectedWorldCatalog
    step = dict(context.step)
    if step.get("content_hash") != learned.consumer_result.result_hash:
        raise WorldBindingError("R05_ACTUAL_STEP_CONSUMER_MISMATCH")
    empirical = context.empirical
    source = empirical.get("source") or {}
    universe = source.get("universe")
    if universe is None or universe.ref != request.source_universe_ref:
        raise WorldBindingError("R05_ACTUAL_EMPIRICAL_SOURCE_MISMATCH")
    if source.get("release_ref") != request.release_ref:
        raise WorldBindingError("R05_ACTUAL_EMPIRICAL_RELEASE_MISMATCH")
    if empirical.get("rows_hash") != request.source_rows_hash:
        raise WorldBindingError("R05_ACTUAL_EMPIRICAL_ROWS_MISMATCH")
    catalog = SelectedWorldCatalog(
        empirical, structural_revision=context.structural_revision
    )
    snapshots = {
        "T0": catalog.select(mode="HISTORICAL", valid_at="2026-06-01",
                             published_asof="2026-04-15"),
    }
    if request.temporal_pair_ref is not None:
        snapshots["T1"] = catalog.select(
            mode="AS_OF", valid_at="2027-09-01", published_asof="2027-09-01"
        )

    step_conditions = tuple(
        tuple(item) for item in step.get("conditioners", (("X", 1),))
    )

    class R05Provider:
        def __init__(self):
            self.world = {"query_permits": {"Y": {}}}
            self.trace = []

        def _validate(self, target, ordered):
            if target != "Y" or tuple(tuple(c) for c in ordered) != step_conditions:
                raise ValueError("R06R3_R05_CONDITION_AUTHORITY")

        def progressive(self, target, ordered):
            self._validate(target, ordered)
            self.trace.append(dict(
                call="R05_LEARNED_CONSUMER_READ",
                consumer_result_hash=step["content_hash"],
            ))
            return [dict(step)]

    class R05StructuralService:
        def __init__(self, catalog):
            self.catalog = catalog
            self.value_reads = []

        def structural(self, snapshot, key, consumer):
            value = self.catalog.read(snapshot, key)
            self.value_reads.append(dict(
                consumer=consumer, key=key, state=value["state"],
                value=value.get("value"), snapshot_ref=snapshot.snapshot_hash,
            ))
            return value

        def possibilities(self, snapshot, *, target="Y",
                          conditions=step_conditions, consumer="GENERIC"):
            self.value_reads.append(dict(
                consumer=consumer, key="empirical", state="EXACT_SUPPORTED",
                value=step["cells"], snapshot_ref=snapshot.snapshot_hash,
            ))
            return dict(
                state="PRODUCTIVE_TEST_ONLY", steps=[dict(step)],
                dependencies=["empirical"], source_root="TEST_ONLY_E04_SOURCE_ROOT",
            )

        def _record(self, material):
            from copy import deepcopy
            material = deepcopy(material)
            material.update(
                service_contract="R06R3_R05_WORLD_SERVICE@1",
                grade="TEST_ONLY", operative_N9=False, operative_N10W=False,
                new_issuer=False, actor_executions=0, model_calls=0,
            )
            digest = semantic_hash(material)
            return dict(receipt_hash=digest, material=material)

    class R05P41Service(P41Service):
        def __init__(self, provider, structural):
            self.prepared = object()
            self.readthrough = structural
            self.provider = provider
            self.receipts = {}

        def _world_block(self, snapshot):
            block = super()._world_block(snapshot)
            block["r05_binding"] = {
                "source_universe_ref": request.source_universe_ref.as_dict(),
                "release_ref": request.release_ref.as_dict(),
                "source_rows_hash": request.source_rows_hash,
                "learned_receipt_ref": learned.learned_receipt_ref.as_dict(),
                "m1_disposition_ref": learned.m1_disposition_ref.as_dict(),
                "m2_release_ref": learned.m2_release_ref.as_dict(),
                "coordinator_original_ref": context.original_ref.as_dict(),
                "consumer_result_hash": learned.consumer_result.result_hash,
                "evidence_ref": (
                    None if learned.evidence_ref is None
                    else learned.evidence_ref.as_dict()
                ),
            }
            return block

    receipts = {}
    for label, snapshot in snapshots.items():
        provider = R05Provider()
        structural = R05StructuralService(catalog)
        service = R05P41Service(provider, structural)
        receipts[label] = service.progressive(
            target="Y", conditions=step_conditions, snapshot=snapshot
        )
    return receipts


def select_r05_world_view(request: R05WorldConsumerRequest) -> R05WorldSelectedView:
    """Invoke the actual P41/N9/N10W/E04 owner from admitted R05 inputs.

    The caller cannot supply the execution receipt. The host-retained
    `actual_execution` inputs are consumed by the actual pinned P41 service here.
    A caller callback or canned receipt is refused.
    """
    learned = request.learned_consumer
    if request.consumer is not None:
        return _r05_refusal("CALLER_CALLBACK_NOT_ACCEPTED", request)
    if getattr(learned, "state", None) != "LEARNED_CONSUMER_EXACT_SUPPORTED":
        return _r05_refusal("R05_LEARNED_CONSUMER_NOT_EXACT_SUPPORTED", request)
    if request.actual_execution is not None:
        try:
            _validate_pinned_runtime(request.actual_execution.p41_runtime)
        except WorldBindingError as exc:
            return _r05_refusal(exc.code, request)
    if not request.execution_handle:
        return _r05_refusal("TRUSTED_EXECUTION_HANDLE_REQUIRED", request)
    context = _TRUSTED_CONTEXTS.get(request.execution_handle)
    if context is None:
        return _r05_refusal("TRUSTED_EXECUTION_HANDLE_INVALID", request)
    if request.currentness != "CURRENT":
        return _r05_refusal("R05_CURRENTNESS_NOT_CURRENT", request)
    fields = tuple(request.fields)
    field_ids = tuple(field.field_id for field in fields)
    if len(fields) < 2:
        return _r05_refusal("R05_WORLD_REQUIRES_AT_LEAST_TWO_FIELDS", request, field_ids)
    if len(set(field_ids)) != len(fields):
        return _r05_refusal("R05_DUPLICATE_FIELD_BINDING", request, field_ids)
    units = {field.unit for field in fields}
    if len(units) > 1:
        return _r05_refusal("CROSS_UNIT_LINKED_QUERY_UNAVAILABLE", request, field_ids)
    ff_problem = _validate_ff_admission(request, fields)
    if ff_problem is not None:
        return _r05_refusal(ff_problem, request, field_ids)
    clocks = {field.clock_ref for field in fields if field.clock_ref is not None}
    if len(clocks) > 1:
        if (request.temporal_pair_ref is None or not request.observed_temporal_pair_refs
                or request.temporal_pair_ref not in request.observed_temporal_pair_refs):
            return _r05_refusal("UNOBSERVED_TEMPORAL_PAIR", request, field_ids)
    if request.temporal_pair_ref is not None:
        if request.temporal_pair_ref not in request.observed_temporal_pair_refs:
            return _r05_refusal("UNOBSERVED_TEMPORAL_PAIR", request, field_ids)
    try:
        receipts = _execute_p41_world(request, context)
    except WorldBindingError as exc:
        return _r05_refusal(exc.code, request, field_ids)
    except Exception as exc:
        return _r05_refusal("R05_ACTUAL_CONSUMER_REFUSED:" + type(exc).__name__, request, field_ids)
    if request.claimed_receipts is not None:
        for label, claimed in request.claimed_receipts.items():
            actual = receipts.get(label)
            if not isinstance(claimed, Mapping) or not isinstance(actual, Mapping):
                return _r05_refusal("R05_CLAIMED_RECEIPT_MISSING", request, field_ids)
            if claimed.get("content_hash") != actual.get("content_hash"):
                return _r05_refusal("R05_CLAIMED_RECEIPT_MISMATCH", request, field_ids)
    receipt_t0, problem = _validate_r05_receipt(
        receipts.get("T0"), request, fields, learned, temporal=False
    )
    if problem is not None:
        return _r05_refusal(problem, request, field_ids)
    temporal_changed = False
    receipt_t1 = None
    if request.temporal_pair_ref is not None:
        receipt_t1, problem = _validate_r05_receipt(
            receipts.get("T1"), request, fields, learned, temporal=True
        )
        if problem is not None:
            return _r05_refusal("R05_TEMPORAL_" + problem, request, field_ids)
        clock0 = (receipt_t0.get("n9_world") or {}).get("selection") or {}
        clock1 = (receipt_t1.get("n9_world") or {}).get("selection") or {}
        if (clock0.get("valid_at") == clock1.get("valid_at")
                or clock0.get("published_asof") == clock1.get("published_asof")):
            return _r05_refusal("R05_TEMPORAL_CLOCKS_NOT_DISTINCT", request, field_ids)
        if _actual_temporal_payload(receipt_t0) == _actual_temporal_payload(receipt_t1):
            return _r05_refusal("R05_TEMPORAL_PAIR_NOT_CONSUMED", request, field_ids)
        temporal_changed = True
    values = {
        "schema": "R95_R06R3_R05_WORLD_VIEW@1",
        "field_values": {field.field_id: field.expected_value for field in fields},
        "learned_receipt_ref": learned.learned_receipt_ref.as_dict(),
        "m1_disposition_ref": learned.m1_disposition_ref.as_dict(),
        "m2_release_ref": learned.m2_release_ref.as_dict(),
        "consumer_result_hash": learned.consumer_result.result_hash,
        "coordinator_original_ref": (
            receipt_t0.get("n9_world") or {}
        ).get("r05_binding", {}).get("coordinator_original_ref"),
        "source_universe_ref": request.source_universe_ref.as_dict(),
        "release_ref": request.release_ref.as_dict(),
        "source_rows_hash": request.source_rows_hash,
        "t0_receipt_hash": receipt_t0.get("content_hash"),
        "t0_routes": (receipt_t0.get("structural") or {}).get("routes"),
        "t0_clock": (receipt_t0.get("n9_world") or {}).get("selection"),
        "t0_n10e_steps": receipt_t0.get("n10e_steps"),
        "t0_n10w": receipt_t0.get("n10w"),
        "t1_receipt_hash": None if receipt_t1 is None else receipt_t1.get("content_hash"),
        "t1_routes": None if receipt_t1 is None else (receipt_t1.get("structural") or {}).get("routes"),
        "t1_clock": None if receipt_t1 is None else (receipt_t1.get("n9_world") or {}).get("selection"),
        "t1_n10e_steps": None if receipt_t1 is None else receipt_t1.get("n10e_steps"),
        "t1_n10w": None if receipt_t1 is None else receipt_t1.get("n10w"),
        "temporal_changed": temporal_changed,
        "z_unresolved": True,
    }
    return R05WorldSelectedView(
        state="R05_WORLD_SELECTED_VIEW", reason_code="ACTUAL_R05_TO_P41_VIEW",
        field_ids=field_ids, consumer_values_read=values,
        view_hash=semantic_hash(values), temporal_changed=temporal_changed,
    )


# ---------------------------------------------------------------------------
# R107 generic world + producer N10E -> progressive N10W integration.

@dataclass(frozen=True)
class ProgressivePrefixInput:
    prefix_id: str
    target_ref: ExactRef
    conditions: tuple[tuple[ExactRef, Any], ...]
    repository: Any
    release_ref: ExactRef
    query: Any
    predicate: Any
    authority_registry: Any
    consumer_query: Any
    model_rule: Any
    witness: Any
    evidence_reader: Any = None


@dataclass(frozen=True)
class _ProgressiveWorldContext:
    target_ref: ExactRef
    conditions: tuple[tuple[ExactRef, Any], ...]
    purpose: str
    prefixes: tuple[ProgressivePrefixInput, ...]
    extensions: tuple[Any, ...]
    catalog: Any
    snapshots: Mapping[str, Any]
    structural_revision: bool
    invalid_reason: str | None = None
    evidence_pins: tuple[Any, ...] = ()


_PROGRESSIVE_CONTEXTS: dict[str, _ProgressiveWorldContext] = {}


@dataclass(frozen=True)
class ProgressiveWorldRequest:
    execution_handle: str
    snapshot_key: str = "T1"
    purpose: str = "GENERIC_POSITIONED_SUBJECT"
    currentness: str | None = None
    as_of_ref: str | None = None


@dataclass(frozen=True)
class ProgressiveWorldView:
    state: str
    reason_code: str
    target_ref: ExactRef
    prefix_count: int
    world_snapshot_hash: str
    world_routes: Mapping[str, Any] | None
    n9_world: Mapping[str, Any] | None
    n10e_steps: tuple[Mapping[str, Any], ...]
    n10w: Mapping[str, Any] | None
    alternatives: tuple[Mapping[str, Any], ...]
    receipt_hash: str | None
    actor_state: str
    view_hash: str
    z_unresolved: bool = True

    def material(self) -> Mapping[str, Any]:
        return {
            "state": self.state,
            "reason_code": self.reason_code,
            "target_ref": self.target_ref.as_dict(),
            "prefix_count": self.prefix_count,
            "world_snapshot_hash": self.world_snapshot_hash,
            "world_routes": None if self.world_routes is None else canonicalize(self.world_routes),
            "n9_world": None if self.n9_world is None else canonicalize(self.n9_world),
            "n10e_steps": [canonicalize(step) for step in self.n10e_steps],
            "n10w": None if self.n10w is None else canonicalize(self.n10w),
            "alternatives": [canonicalize(item) for item in self.alternatives],
            "receipt_hash": self.receipt_hash,
            "actor_state": self.actor_state,
            "view_hash": self.view_hash,
            "z_unresolved": self.z_unresolved,
        }


def _progressive_refusal(code: str, target_ref: ExactRef, prefix_count: int = 0) -> ProgressiveWorldView:
    return ProgressiveWorldView(
        state="REFUSED", reason_code=code, target_ref=target_ref,
        prefix_count=prefix_count, world_snapshot_hash="",
        world_routes=None, n9_world=None, n10e_steps=(), n10w=None,
        alternatives=(), receipt_hash=None, actor_state="NOT_TOUCHED",
        view_hash=semantic_hash({"state": "REFUSED", "reason": code,
                                 "target": target_ref.as_dict()}),
    )


def _progressive_condition_material(conditions):
    return [
        [ref.as_dict(), canonicalize(value)]
        for ref, value in conditions
    ]


def _progressive_extension(prefix: ProgressivePrefixInput):
    from rawlsing_next.pre553_universal_empirical_extension import (
        provide_empirical_possibility_slice_ext,
    )
    return provide_empirical_possibility_slice_ext(
        repository=prefix.repository,
        empirical_query=prefix.query,
        predicate=prefix.predicate,
        authority_registry=prefix.authority_registry,
        release_refs=(prefix.release_ref,),
        consumer_query=prefix.consumer_query,
        model_rule=prefix.model_rule,
        condition_binding_witness=prefix.witness,
    )


def progressive_source_rows_identity(repository, release_ref: ExactRef) -> str:
    """Derive row identity from the actual admitted C11 release owner.

    Uses the public exact release and its canonical respondent/event/routing
    objects; never a caller-supplied fixture row hash.
    """
    release = repository.resolve_release_exact(release_ref)
    row_objects = []
    for obj in (*release.public_objects, *release.internal_records):
        if type(obj).__name__ in {
            "RespondentIdentity", "RespondentEvent", "RoutingEligibilityFact",
        }:
            row_objects.append(obj.ref.as_dict())
    return semantic_hash({
        "release_ref": release_ref.as_dict(),
        "row_objects": sorted(row_objects, key=lambda item: (
            item["kind"], item["object_id"], item["content_hash"]
        )),
    })


def _progressive_model_identity(model_rule) -> str:
    return semantic_hash({
        "rule_hash": model_rule.rule_hash,
        "material": canonicalize(model_rule.material()),
    })


def _progressive_prefix_identity(prefixes: tuple[ProgressivePrefixInput, ...]):
    first = prefixes[0]
    universe = first.consumer_query.source_universe_ref
    release = first.release_ref
    risk = canonicalize(first.query.risk_set_ref)
    model_identity = _progressive_model_identity(first.model_rule)
    for prefix in prefixes:
        if (prefix.consumer_query.source_universe_ref != universe
                or prefix.consumer_query.release_ref != release
                or prefix.release_ref != release
                or prefix.repository is not first.repository
                or canonicalize(prefix.query.risk_set_ref) != risk
                or _progressive_model_identity(prefix.model_rule) != model_identity
                or canonicalize(universe) not in [
                    canonicalize(ref) for ref in prefix.query.empirical_universe_refs
                ]):
            return None
    return universe, release, risk


def _progressive_world_identity(prefixes, world_empirical):
    identity = _progressive_prefix_identity(prefixes)
    if identity is None:
        return None
    universe, release, risk = identity
    source = world_empirical.get("source") or {}
    world_universe = getattr(source.get("universe"), "ref", None)
    if (world_universe != universe
            or world_empirical.get("release_ref") != release
            or source.get("release_ref") != release):
        return None
    world_risk = ((world_empirical.get("risk_refs") or {}).get("R")
                  or (source.get("risk_refs") or {}).get("R"))
    if world_risk is None or canonicalize(world_risk) != risk:
        return None
    if source.get("repo") is None or source.get("repo") is not prefixes[0].repository:
        return None
    expected_rows = progressive_source_rows_identity(
        prefixes[0].repository, prefixes[0].release_ref
    )
    if world_empirical.get("rows_hash") != expected_rows:
        return None
    return identity


def _progressive_evidence_pins(prefixes):
    """Pin the exact host admission, not just its equal-valued observation.

    Reuse R08 envelope/object verification without rerunning source queries or
    the possibility evaluator. The verifier reference stays process-local.
    """
    from rawlsing_next.pre553_universal_evidence_binding import (
        EvidenceConsumerReader, _objects_match_envelope,
    )
    pins = []
    for prefix in prefixes:
        reader = prefix.evidence_reader
        if reader is None:
            pins.append(None)
            continue
        try:
            if type(reader) is not EvidenceConsumerReader:
                raise ValueError("reader type")
            result = reader.result
            verifier = reader.verifier
            envelope = result.execution_envelope
            if (verifier is None or envelope is None
                    or not verifier.verify_envelope(envelope, result.envelope_signature)
                    or not _objects_match_envelope(result.evidence_object,
                        result.consumer_query_object, result.model_rule_object, envelope)):
                raise ValueError("signed binding")
            pins.append((reader, verifier, reader.request.key, result.result_identity_hash))
        except (ValueError, TypeError, KeyError, AttributeError) as exc:
            raise WorldBindingError("R08_CONFIGURED_ADMISSION_CHANGED") from exc
    return tuple(pins)


def _require_progressive_evidence_pins(prefixes, expected):
    actual = _progressive_evidence_pins(prefixes)
    if len(actual) != len(expected):
        raise WorldBindingError("R08_CONFIGURED_ADMISSION_CHANGED")
    for a, b in zip(actual, expected):
        if a is None and b is None:
            continue
        if (a is None or b is None or a[0] is not b[0]
                or a[1] is not b[1] or a[2:] != b[2:]):
            raise WorldBindingError("R08_CONFIGURED_ADMISSION_CHANGED")


def configure_progressive_world_context(
    *,
    target_ref: ExactRef,
    conditions: tuple[tuple[ExactRef, Any], ...],
    prefixes: tuple[ProgressivePrefixInput, ...],
    world_empirical: Mapping[str, Any],
    purpose: str = "GENERIC_POSITIONED_SUBJECT",
    structural_revision: bool = True,
    revoked_scope: str | None = None,
) -> str:
    if not prefixes or len(prefixes) != len(conditions):
        raise WorldBindingError("PROGRESSIVE_PREFIX_COUNT_MISMATCH")
    evidence_pins = _progressive_evidence_pins(prefixes)
    extensions = []
    for index, prefix in enumerate(prefixes):
        if prefix.target_ref != target_ref:
            raise WorldBindingError("PROGRESSIVE_TARGET_MISMATCH")
        if prefix.conditions != conditions[: index + 1]:
            raise WorldBindingError("PROGRESSIVE_PREFIX_ORDER_MISMATCH")
        if prefix.release_ref is None:
            raise WorldBindingError("PROGRESSIVE_RELEASE_REQUIRED")
        extension = _progressive_extension(prefix)
        if (extension.consumer_result_or_null is None
                or extension.composition_result is None):
            raise WorldBindingError("PROGRESSIVE_PRODUCER_NOT_EXACT")
        if extension.consumer_result_or_null.result_state != "EXACT_SUPPORTED":
            raise WorldBindingError("PROGRESSIVE_PRODUCER_NOT_EXACT_SUPPORTED")
        extensions.append(extension)
    _require_progressive_evidence_pins(prefixes, evidence_pins)
    identity_problem = _progressive_world_identity(prefixes, world_empirical)
    if identity_problem is None:
        handle = "r107ctx-" + hashlib.sha256(os.urandom(32)).hexdigest()
        _PROGRESSIVE_CONTEXTS[handle] = _ProgressiveWorldContext(
            target_ref=target_ref, conditions=conditions, purpose=purpose,
            prefixes=prefixes, extensions=tuple(extensions), catalog=None,
            snapshots={}, structural_revision=structural_revision,
            invalid_reason="PROGRESSIVE_WORLD_SOURCE_RELEASE_RISK_MISMATCH",
        )
        return handle
    from rawlsing_next.sourcefree_world.world import SelectedWorldCatalog
    catalog = SelectedWorldCatalog(world_empirical, structural_revision=structural_revision)
    if revoked_scope is not None:
        catalog.revoke(revoked_scope)
    snapshots = {
        "T0": catalog.select(mode="HISTORICAL", valid_at="2026-06-01",
                             published_asof="2026-04-15"),
        "T1": catalog.select(mode="AS_OF", valid_at="2027-09-01",
                             published_asof="2027-09-01"),
    }
    context = _ProgressiveWorldContext(
        target_ref=target_ref, conditions=conditions, purpose=purpose,
        prefixes=prefixes, extensions=tuple(extensions), catalog=catalog,
        snapshots=snapshots, structural_revision=structural_revision,
        evidence_pins=evidence_pins,
    )
    handle = "r107ctx-" + hashlib.sha256(os.urandom(32)).hexdigest()
    _PROGRESSIVE_CONTEXTS[handle] = context
    return handle


def _progressive_step(extension, prefix: ProgressivePrefixInput,
                      target_ref: ExactRef, conditions, model_rule) -> Mapping[str, Any]:
    from rawlsing_next.source_backed_positioned_subject_possibility import (
        evaluate_positioned_subject_possibility,
    )
    signed_values = None
    if prefix.evidence_reader is not None:
        from rawlsing_next.pre553_evidence_world_consumer import read_prefix_evidence
        signed_values = read_prefix_evidence(prefix)
    composition = extension.composition_result
    consumer = extension.consumer_result_or_null
    evidence = composition.possibility_slice_evidence_or_null
    if consumer is None or evidence is None:
        raise WorldBindingError("PROGRESSIVE_EMPTY_SLICE")
    actual_consumer = evaluate_positioned_subject_possibility(
        query=prefix.consumer_query, rule=prefix.model_rule, evidence=(evidence,)
    )
    if actual_consumer.result_hash != consumer.result_hash:
        raise WorldBindingError("PROGRESSIVE_ACTUAL_CONSUMER_MISMATCH")
    if signed_values is not None and (
            signed_values["consumer_result_hash"] != actual_consumer.result_hash
            or prefix.evidence_reader.result.evidence_ref != evidence.evidence_ref
            or prefix.evidence_reader.result.producer_fact_ref != composition.producer_fact_ref):
        raise WorldBindingError("R08_ACTUAL_CONSUMER_ASSOCIATION_MISMATCH")
    cells = [
        {"cell": cell["cell"], "cell_state": cell["cell_state"],
         "raw_numerator_support": cell["raw_numerator_support"]}
        for cell in composition.complete_cell_geometry
    ]
    step = {
        "state": consumer.result_state,
        "route": extension.producer_route,
        "target": target_ref.object_id,
        "conditioners": [
            [ref.object_id, canonicalize(value)] for ref, value in conditions
        ],
        "denominator": composition.raw_denominator_support,
        "cells": cells,
        "uncertainty": composition.uncertainty_state,
        "evidence_ref": evidence.evidence_ref.as_dict(),
        "producer_query_ref": composition.producer_query_ref.as_dict(),
        "producer_fact_ref": composition.producer_fact_ref.as_dict(),
        "model_rule_hash": model_rule.rule_hash,
        "risk_set_ref": canonicalize(composition.risk_set_ref),
        "release_ref": composition.release_refs[0].as_dict(),
        "content_hash": actual_consumer.result_hash,
    }
    if signed_values is not None:
        step["request_key"] = prefix.evidence_reader.request.key
        step["producer_receipt_ref"] = prefix.evidence_reader.result.producer_receipt_ref.as_dict()
        step["denominator"] = signed_values["denominator"]
        step["cells"] = [dict(cell) for cell in signed_values["cells"]]
    return step


def _progressive_world_receipt(context: _ProgressiveWorldContext, request: ProgressiveWorldRequest):
    snapshot = context.snapshots.get(request.snapshot_key)
    if snapshot is None:
        raise WorldBindingError("PROGRESSIVE_WORLD_SNAPSHOT_UNKNOWN")
    snapshot_material = snapshot.material
    if request.currentness is not None and request.currentness != snapshot_material.get("mode"):
        raise WorldBindingError("PROGRESSIVE_CURRENTNESS_MISMATCH")
    if request.as_of_ref is not None and request.as_of_ref not in {
        snapshot_material.get("valid_at"), snapshot_material.get("published_asof")
    }:
        raise WorldBindingError("PROGRESSIVE_AS_OF_MISMATCH")
    from rawlsing_next.sourcefree_world.p41_service import P41Service
    steps = tuple(
        _progressive_step(extension, prefix, context.target_ref,
                          prefix.conditions, prefix.model_rule)
        for prefix, extension in zip(context.prefixes, context.extensions)
    )

    class ProgressiveProvider:
        def __init__(self):
            self.world = {"query_permits": {
                context.target_ref.object_id: {"target_ref": context.target_ref.as_dict()}
            }}
            self.trace = []

        def _validate(self, target, ordered):
            if target != context.target_ref.object_id:
                raise ValueError("PROGRESSIVE_TARGET_MISMATCH")
            expected = [
                [ref.object_id, canonicalize(value)]
                for ref, value in context.conditions
            ]
            if [list(item) for item in ordered] != expected:
                raise ValueError("PROGRESSIVE_CONDITION_ORDER_MISMATCH")

        def progressive(self, target, ordered):
            self._validate(target, ordered)
            self.trace.append({"call": "R107_PRODUCER_PREFIXES_CONSUMED",
                               "prefix_count": len(steps)})
            for step in steps:
                self.trace.append({
                    "call": "evaluate_positioned_subject_possibility",
                    "result_state": step["state"],
                    "same_evidence_object": True,
                    "consumer_result_hash": step["content_hash"],
                })
            return [dict(step) for step in steps]

    class StructuralService:
        def __init__(self):
            self.value_reads = []
            self._slots = {}

        def read_slot(self, snapshot, key):
            if key not in self._slots:
                self._slots[key] = context.catalog.read(snapshot, key)
            return self._slots[key]

        def structural(self, snapshot, key, consumer):
            value = self.read_slot(snapshot, key)
            self.value_reads.append({
                "consumer": consumer, "key": key, "state": value["state"],
                "value": value.get("value"), "snapshot_ref": snapshot.snapshot_hash,
            })
            return value

        def possibilities(self, snapshot, *, target="Y", conditions=(), consumer="GENERIC"):
            empirical = self.read_slot(snapshot, "empirical")
            state = empirical.get("state")
            self.value_reads.append({
                "consumer": consumer, "key": "empirical", "state": state,
                "value": steps[-1]["cells"], "snapshot_ref": snapshot.snapshot_hash,
            })
            if state != "SUPPORTED_TEST_ONLY":
                return {
                    "state": state, "steps": [], "dependencies": ["empirical"],
                    "source_root": "R107_SOURCE",
                }
            return {
                "state": "PRODUCTIVE_TEST_ONLY", "steps": [dict(steps[-1])],
                "dependencies": ["empirical"], "source_root": "R107_SOURCE",
            }

        def _record(self, material):
            material = dict(material)
            material.update(service_contract="R107_PROGRESSIVE_WORLD_SERVICE@1",
                            grade="SOURCEFREE_TEST_ONLY", operative_N9=False,
                            operative_N10W=False, new_issuer=False,
                            actor_executions=0, model_calls=0)
            digest = semantic_hash(material)
            return {"receipt_hash": digest, "material": material}

    class ProgressiveP41Service(P41Service):
        def _world_block(self, snapshot):
            block = super()._world_block(snapshot)
            # Preserve the selected historical snapshot, but present only the
            # values authorized at the current read frontier.
            for key, rule in block["rules"].items():
                slot = self.readthrough.read_slot(snapshot, key)
                if slot.get("state") != "SUPPORTED_TEST_ONLY":
                    block["rules"][key] = {**dict.fromkeys(rule),
                                           "state": slot.get("state")}
            block["empirical"] = canonicalize(self.readthrough.read_slot(snapshot, "empirical"))
            block["world_snapshot_hash"] = snapshot.snapshot_hash
            return block

    service = ProgressiveP41Service.__new__(ProgressiveP41Service)
    service.prepared = object()
    service.readthrough = StructuralService()
    service.provider = ProgressiveProvider()
    service.receipts = {}
    conditions_as_strings = tuple(
        (ref.object_id, canonicalize(value)) for ref, value in context.conditions
    )
    return service.progressive(
        target=context.target_ref.object_id,
        conditions=conditions_as_strings,
        snapshot=snapshot, world_part=True,
    )


def progressive_world_view(request: ProgressiveWorldRequest) -> ProgressiveWorldView:
    context = _PROGRESSIVE_CONTEXTS.get(request.execution_handle)
    if context is None:
        return _progressive_refusal("PROGRESSIVE_EXECUTION_HANDLE_INVALID",
                                    ExactRef("R107_TARGET", "urn:test:r107:invalid", "0" * 64))
    if context.invalid_reason is not None:
        return _progressive_refusal(context.invalid_reason, context.target_ref,
                                    len(context.prefixes))
    if request.purpose != context.purpose:
        return _progressive_refusal("PROGRESSIVE_PURPOSE_MISMATCH", context.target_ref)
    from rawlsing_next.pre553_world_conditioned_progressive_service import (
        WorldConditionedPrefix, WorldConditionedProgressiveError,
        consume_world_conditioned_prefixes, selected_world_read_guard,
    )
    snapshot = context.snapshots.get(request.snapshot_key)
    if snapshot is None:
        return _progressive_refusal("PROGRESSIVE_WORLD_SNAPSHOT_UNKNOWN",
                                    context.target_ref, len(context.prefixes))
    try:
        authority_before = selected_world_read_guard(context.catalog, snapshot)
        _require_progressive_evidence_pins(context.prefixes, context.evidence_pins)

        def check_authority():
            if (context.snapshots.get(request.snapshot_key) is not snapshot
                    or selected_world_read_guard(context.catalog, snapshot) != authority_before):
                raise WorldBindingError("WORLD_AUTHORITY_CHANGED_DURING_PREFIX_READ")
            _require_progressive_evidence_pins(context.prefixes, context.evidence_pins)

        receipt = _progressive_world_receipt(context, request)
        check_authority()
        if receipt.get("content_hash") != semantic_hash(
                {key: value for key, value in receipt.items() if key != "content_hash"}):
            raise WorldBindingError("PROGRESSIVE_RECEIPT_CONTENT_CHANGED")
    except WorldBindingError as exc:
        return _progressive_refusal(exc.code, context.target_ref, len(context.prefixes))
    except Exception as exc:
        return _progressive_refusal("PROGRESSIVE_CONSUMER_REFUSED:" + type(exc).__name__,
                                    context.target_ref, len(context.prefixes))
    steps = receipt.get("n10e_steps") or ()
    structural = receipt.get("structural") or {}
    n10w = receipt.get("n10w") or {}
    if (len(steps) != len(context.prefixes)
            or not structural.get("routes")
            or not n10w.get("progressive_update_identity")
            or not n10w.get("positioned_consumptions")):
        return _progressive_refusal("PROGRESSIVE_RECEIPT_INCOMPLETE",
                                    context.target_ref, len(context.prefixes))
    alternatives = tuple(
        {"prefix": index + 1,
         "denominator": extension.composition_result.raw_denominator_support,
         "cells": tuple(canonicalize(cell) for cell in
                        extension.composition_result.complete_cell_geometry)}
        for index, extension in enumerate(context.extensions)
    )
    try:
        native_results = consume_world_conditioned_prefixes(
            snapshot=snapshot, catalog=context.catalog,
            prefixes=tuple(
                WorldConditionedPrefix(
                    prefix.prefix_id, context.target_ref.object_id,
                    tuple((ref.object_id, value) for ref, value in prefix.conditions),
                    step,
                )
                for prefix, step in zip(context.prefixes, steps)
            ),
        )
        check_authority()
    except (WorldBindingError, WorldConditionedProgressiveError) as exc:
        return _progressive_refusal(str(exc), context.target_ref, len(context.prefixes))
    except Exception as exc:
        return _progressive_refusal("PROGRESSIVE_CONSUMER_REFUSED:" + type(exc).__name__,
                                    context.target_ref, len(context.prefixes))
    native_productive = all(
        result.native_material.get("state") == "OPTIONS_AND_SOURCE_SUPPORT_PRODUCED"
        for result in native_results
    )
    n10w = dict(n10w)
    n10w["world_conditioned_prefixes"] = [
        result.material() for result in native_results
    ]
    n10w["world_conditioned_state"] = (
        "OPTIONS_AND_SOURCE_SUPPORT_PRODUCED" if native_productive
        else "TYPED_PARTIAL_OPTIONS_OR_SOURCE_SUPPORT"
    )
    routes = structural.get("routes") or {}
    empirical_state = ((receipt.get("n9_world") or {}).get("empirical") or {}).get("state")
    empirical_unavailable = empirical_state not in {None, "SUPPORTED_TEST_ONLY", "SUPPORTED"}
    unavailable = empirical_unavailable or any(
        str(value).startswith("UNAVAILABLE") or str(value).startswith("REVOKED")
        for value in routes.values()
    )
    unavailable = unavailable or not native_productive
    state = "PROGRESSIVE_WORLD_UNAVAILABLE" if unavailable else "PROGRESSIVE_WORLD_SELECTED_VIEW"
    material = {
        "state": state,
        "target_ref": context.target_ref.as_dict(),
        "conditions": _progressive_condition_material(context.conditions),
        "purpose": context.purpose,
        "snapshot_key": request.snapshot_key,
        "world_snapshot_hash": snapshot.snapshot_hash,
        "world_routes": structural.get("routes"),
        "n9_world": receipt.get("n9_world"),
        "n10e_steps": steps,
        "n10w": n10w,
        "alternatives": alternatives,
        "receipt_hash": receipt.get("content_hash"),
        "actor_state": "NOT_TOUCHED",
        "world_part": True,
    }
    return ProgressiveWorldView(
        state=state,
        reason_code=("WORLD_EMPIRICAL_REVOKED_OR_UNAVAILABLE"
                     if empirical_unavailable else
                     "WORLD_AUTHORITY_UNAVAILABLE_OR_REVOKED" if unavailable
                     else "ACTUAL_N9_N10E_N10W"),
        target_ref=context.target_ref,
        prefix_count=len(context.prefixes),
        world_snapshot_hash=snapshot.snapshot_hash,
        world_routes=structural.get("routes"),
        n9_world=receipt.get("n9_world"),
        n10e_steps=tuple(steps),
        n10w=n10w,
        alternatives=alternatives,
        receipt_hash=receipt.get("content_hash"),
        actor_state="NOT_TOUCHED",
        view_hash=semantic_hash(material),
    )

# ---------------------------------------------------------------------------
# Order 10 (R20) T51 & T52 — Git-Less World Portability Qualification & General N9 Material View
# ---------------------------------------------------------------------------
import json as _uwb_json
from types import MappingProxyType as _UWBMappingProxy
from rawlsing_next.m5_runtime_rsc_peer_prior import DualClockM5WorldPortabilityReceipt


import re as _uwb_re

_UWB_HEX64 = _uwb_re.compile(r"^[0-9a-f]{64}$")


def _uwb_check_no_float(obj: Any) -> None:
    if isinstance(obj, float):
        raise WorldBindingError("GENERAL_WORLD_FLOAT_FORBIDDEN", "float value forbidden in world material")
    if isinstance(obj, Mapping):
        for k, v in obj.items():
            if not isinstance(k, str) or not k.strip() or k != k.strip():
                raise WorldBindingError("GENERAL_WORLD_MATERIAL_KEY_INVALID", "key must be non-empty trimmed str")
            _uwb_check_no_float(v)
    elif isinstance(obj, (list, tuple)):
        for x in obj:
            _uwb_check_no_float(x)


def _uwb_freeze(obj: Any) -> Any:
    if isinstance(obj, Mapping):
        return _UWBMappingProxy({str(k): _uwb_freeze(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))})
    if isinstance(obj, (list, tuple)):
        return tuple(_uwb_freeze(x) for x in obj)
    return obj


def _uwb_unfreeze(obj: Any) -> Any:
    if isinstance(obj, Mapping):
        return {str(k): _uwb_unfreeze(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, (list, tuple)):
        return [_uwb_unfreeze(x) for x in obj]
    return obj


@dataclass(frozen=True)
class PortableWorldRuntimeQualificationReceipt:
    installed_p41_root: str
    p41_tree_sha256: str
    git_history_absent: bool
    p41_test_only_preserved: bool
    r08_replayed_prefix_count: int
    consumer_tracking_state: str
    m5_portability_receipt_hash: str
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if not isinstance(self.installed_p41_root, str) or not self.installed_p41_root.strip() or self.installed_p41_root != self.installed_p41_root.strip():
            raise WorldBindingError("PORTABILITY_RECEIPT_INVALID", "installed_p41_root must be non-empty trimmed str")
        if not isinstance(self.p41_tree_sha256, str) or not _UWB_HEX64.fullmatch(self.p41_tree_sha256):
            raise WorldBindingError("PORTABILITY_RECEIPT_INVALID", "p41_tree_sha256 must be lowercase hex64")
        if not isinstance(self.m5_portability_receipt_hash, str) or not _UWB_HEX64.fullmatch(self.m5_portability_receipt_hash):
            raise WorldBindingError("PORTABILITY_RECEIPT_INVALID", "m5_portability_receipt_hash must be lowercase hex64")
        if not isinstance(self.consumer_tracking_state, str) or not self.consumer_tracking_state.strip():
            raise WorldBindingError("PORTABILITY_RECEIPT_INVALID", "consumer_tracking_state required")
        if not isinstance(self.git_history_absent, bool) or not self.git_history_absent:
            raise WorldBindingError("PORTABILITY_GIT_DEPENDENCY_FORBIDDEN", "git_history_absent must be True")
        if not isinstance(self.p41_test_only_preserved, bool) or not self.p41_test_only_preserved:
            raise WorldBindingError("P41_TEST_ONLY_WIDENING_FORBIDDEN", "p41_test_only_preserved must be True")
        if isinstance(self.r08_replayed_prefix_count, bool) or not isinstance(self.r08_replayed_prefix_count, int) or self.r08_replayed_prefix_count < 0:
            raise WorldBindingError("PORTABILITY_RECEIPT_INVALID", "r08_replayed_prefix_count must be non-negative strict int")
        expected_payload = {
            "schema": "UWB_T51_PORTABLE_WORLD_QUALIFICATION@1.0.0",
            "installed_p41_root": self.installed_p41_root,
            "p41_tree_sha256": self.p41_tree_sha256,
            "git_history_absent": self.git_history_absent,
            "p41_test_only_preserved": self.p41_test_only_preserved,
            "r08_replayed_prefix_count": self.r08_replayed_prefix_count,
            "consumer_tracking_state": self.consumer_tracking_state,
            "m5_portability_receipt_hash": self.m5_portability_receipt_hash,
        }
        expected_json = _uwb_json.dumps(expected_payload, sort_keys=True, separators=(",", ":"))
        if not isinstance(self.payload_json, str) or self.payload_json != expected_json:
            raise WorldBindingError("PORTABILITY_RECEIPT_TAMPERED", "payload_json mismatch")
        expected_hash = semantic_hash(expected_payload)
        if not isinstance(self.content_hash, str) or self.content_hash != expected_hash:
            raise WorldBindingError("PORTABILITY_RECEIPT_TAMPERED", "content_hash mismatch")


def qualify_gitless_world_portability_and_r08_adapter(
    *,
    installed_p41_dir: str | Path,
    m5_dual_clock_receipt: DualClockM5WorldPortabilityReceipt,
    prefixes_with_r08_readers: Sequence[Any] = (),
    broaden_test_only_status: bool = False,
    authorized_fixture: bool = True,
) -> PortableWorldRuntimeQualificationReceipt:
    """Verify Git-less runtime tree identity, P41 TEST_ONLY boundary, R08 reader replay, and dual-clock consumer tracking."""
    if not isinstance(broaden_test_only_status, bool) or not isinstance(authorized_fixture, bool):
        raise WorldBindingError("PORTABILITY_FLAG_TYPE_INVALID", "boolean flags must be strict bool")
    if broaden_test_only_status:
        raise WorldBindingError("P41_TEST_ONLY_WIDENING_FORBIDDEN", "cannot broaden TEST_ONLY status of P41/R06/R08")
    if not authorized_fixture:
        raise WorldBindingError("UNAUTHORIZED_PORTABILITY_FIXTURE", "unauthorized fixture rejected")
    if not isinstance(m5_dual_clock_receipt, DualClockM5WorldPortabilityReceipt):
        raise WorldBindingError("M5_DUAL_CLOCK_RECEIPT_REQUIRED", "DualClockM5WorldPortabilityReceipt required")
    if m5_dual_clock_receipt.non_event_state == "INVALID":
        raise WorldBindingError("M5_NON_EVENT_REVOKED", "cannot qualify portable world against INVALID/revoked M5 receipt")

    raw_p = Path(installed_p41_dir)
    if raw_p.is_symlink():
        raise WorldBindingError("UNTRUSTED_P41_RUNTIME", "symlinked installed_p41_dir rejected")
    cand_dir = raw_p.resolve()
    if not cand_dir.is_dir():
        raise WorldBindingError("UNTRUSTED_P41_RUNTIME", "installed_p41_dir does not exist")
    for sub in cand_dir.rglob("*"):
        if sub.is_symlink():
            raise WorldBindingError("UNTRUSTED_P41_RUNTIME", f"symlink inside runtime dir forbidden: {sub.name}")
    if (cand_dir / ".git").exists() or (cand_dir.parent / ".git").exists():
        raise WorldBindingError("GIT_HISTORY_PRESENT_IN_GITLESS_INSTALL_CHECK", "install root must not rely on .git directory")

    # Delegate directly to _validate_pinned_runtime (refuses any modified runtime tree with UNTRUSTED_P41_RUNTIME!)
    pinned_dir = _validate_pinned_runtime(str(cand_dir))
    tree_hash = _tree_sha256(cand_dir)

    # Check P41 loader permissions remain strictly TEST_ONLY / REFUSED without broadening
    from rawlsing_next.sourcefree_world import p41_service as _p41_mod
    perms = dict(_p41_mod.CONSUMER_PERMISSIONS)
    if (
        perms.get("NONPARENT_OPTIONS") != "ADMITTED_TEST_ONLY"
        or perms.get("GENERIC_POSITIONED_SUBJECT") != "ADMITTED_TEST_ONLY"
        or not str(perms.get("SOROK_ACTOR", "")).startswith("REFUSED")
    ):
        raise WorldBindingError("P41_TEST_ONLY_BOUNDARY_COMPROMISED", "P41 CONSUMER_PERMISSIONS drifted")

    if isinstance(prefixes_with_r08_readers, (str, bytes)) or not isinstance(prefixes_with_r08_readers, Sequence):
        raise WorldBindingError("R08_PREFIX_SEQUENCE_REQUIRED", "prefixes_with_r08_readers must be sequence")
    from rawlsing_next.pre553_evidence_world_consumer import read_prefix_evidence
    replayed_count = 0
    for pfx in prefixes_with_r08_readers:
        read_prefix_evidence(pfx)
        replayed_count += 1

    payload_obj = {
        "schema": "UWB_T51_PORTABLE_WORLD_QUALIFICATION@1.0.0",
        "installed_p41_root": str(pinned_dir),
        "p41_tree_sha256": tree_hash,
        "git_history_absent": True,
        "p41_test_only_preserved": True,
        "r08_replayed_prefix_count": replayed_count,
        "consumer_tracking_state": m5_dual_clock_receipt.consumer_tracking_state,
        "m5_portability_receipt_hash": m5_dual_clock_receipt.content_hash,
    }
    pj = _uwb_json.dumps(payload_obj, sort_keys=True, separators=(",", ":"))
    return PortableWorldRuntimeQualificationReceipt(
        installed_p41_root=str(pinned_dir),
        p41_tree_sha256=tree_hash,
        git_history_absent=True,
        p41_test_only_preserved=True,
        r08_replayed_prefix_count=replayed_count,
        consumer_tracking_state=m5_dual_clock_receipt.consumer_tracking_state,
        m5_portability_receipt_hash=m5_dual_clock_receipt.content_hash,
        payload_json=pj,
        content_hash=semantic_hash(payload_obj),
    )


@dataclass(frozen=True)
class GeneralN9WorldMaterialView:
    world_root: str
    edition_id: str
    as_of_cut: int
    known_at_cut: int
    material_values: Mapping[str, Any]
    selected_release_ids: tuple[str, ...]
    selected_parent_digests: Mapping[str, str]
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if not isinstance(self.world_root, str) or not _UWB_HEX64.fullmatch(self.world_root):
            raise WorldBindingError("GENERAL_WORLD_VIEW_INVALID", "world_root must be lowercase hex64")
        if not isinstance(self.edition_id, str) or not self.edition_id.strip() or self.edition_id != self.edition_id.strip():
            raise WorldBindingError("GENERAL_WORLD_VIEW_INVALID", "edition_id must be non-empty trimmed str")
        if isinstance(self.as_of_cut, bool) or not isinstance(self.as_of_cut, int):
            raise WorldBindingError("GENERAL_WORLD_VIEW_INVALID", "as_of_cut must be strict int")
        if isinstance(self.known_at_cut, bool) or not isinstance(self.known_at_cut, int) or self.known_at_cut < self.as_of_cut:
            raise WorldBindingError("GENERAL_WORLD_VIEW_INVALID", "known_at_cut must be strict int >= as_of_cut")
        if not isinstance(self.material_values, Mapping) or not self.material_values:
            raise WorldBindingError("GENERAL_WORLD_VIEW_INVALID", "material_values must be non-empty mapping")
        _uwb_check_no_float(self.material_values)
        if not isinstance(self.selected_release_ids, tuple) or not self.selected_release_ids:
            raise WorldBindingError("GENERAL_WORLD_VIEW_INVALID", "selected_release_ids must be non-empty tuple")
        for r in self.selected_release_ids:
            if not isinstance(r, str) or not r.strip() or r != r.strip():
                raise WorldBindingError("GENERAL_WORLD_VIEW_INVALID", "release_id must be non-empty trimmed str")
        if self.selected_release_ids != tuple(sorted(set(self.selected_release_ids))):
            raise WorldBindingError("GENERAL_WORLD_VIEW_INVALID", "selected_release_ids must be sorted unique")
        if not isinstance(self.selected_parent_digests, Mapping) or not self.selected_parent_digests:
            raise WorldBindingError("GENERAL_WORLD_VIEW_INVALID", "selected_parent_digests must be non-empty mapping")
        for pk, pv in self.selected_parent_digests.items():
            if pk not in ("F5", "F6", "F7") or not isinstance(pv, str) or not _UWB_HEX64.fullmatch(pv):
                raise WorldBindingError("GENERAL_WORLD_VIEW_INVALID", f"invalid parent digest ({pk!r}, {pv!r})")
        frozen_mat = _uwb_freeze(self.material_values)
        frozen_parents = _uwb_freeze(self.selected_parent_digests)
        object.__setattr__(self, "material_values", frozen_mat)
        object.__setattr__(self, "selected_parent_digests", frozen_parents)
        expected_payload = {
            "schema": "UWB_T52_GENERAL_N9_WORLD_MATERIAL_VIEW@1.0.0",
            "world_root": self.world_root,
            "edition_id": self.edition_id,
            "as_of_cut": self.as_of_cut,
            "known_at_cut": self.known_at_cut,
            "material_values": _uwb_unfreeze(frozen_mat),
            "selected_release_ids": list(self.selected_release_ids),
            "selected_parent_digests": _uwb_unfreeze(frozen_parents),
        }
        expected_json = _uwb_json.dumps(expected_payload, sort_keys=True, separators=(",", ":"))
        if self.payload_json != expected_json or self.content_hash != semantic_hash(expected_payload):
            raise WorldBindingError("GENERAL_WORLD_VIEW_TAMPERED", "payload_json or content_hash mismatch")


def bind_general_n9_world_material_view(
    *,
    world_root: str,
    edition_id: str,
    as_of_cut: int,
    known_at_cut: int,
    material_values: Mapping[str, Any],
    selected_release_ids: Sequence[str],
    selected_parent_digests: Mapping[str, str],
) -> GeneralN9WorldMaterialView:
    """Bind source-separated material world values to an edition, cut, releases, and F5-F7 parent digests."""
    if not isinstance(material_values, Mapping) or not material_values:
        raise WorldBindingError("GENERAL_WORLD_MATERIAL_EMPTY", "material_values must be non-empty mapping")
    _uwb_check_no_float(material_values)
    if isinstance(selected_release_ids, (str, bytes)) or not isinstance(selected_release_ids, Sequence) or not selected_release_ids:
        raise WorldBindingError("GENERAL_WORLD_RELEASES_REQUIRED", "selected_release_ids must be non-empty sequence")
    rels = tuple(sorted({str(r).strip() for r in selected_release_ids if isinstance(r, str) and r.strip()}))
    if len(rels) != len(selected_release_ids):
        raise WorldBindingError("GENERAL_WORLD_RELEASES_INVALID", "duplicate or blank release_id")
    if not isinstance(selected_parent_digests, Mapping):
        raise WorldBindingError("GENERAL_WORLD_PARENTS_INVALID", "selected_parent_digests must be mapping")
    clean_parents = {}
    if not selected_parent_digests:
        raise WorldBindingError("GENERAL_WORLD_PARENTS_INVALID", "selected_parent_digests must be non-empty")
    for pk, pv in sorted(selected_parent_digests.items()):
        if pk not in ("F5", "F6", "F7") or not isinstance(pv, str) or not _UWB_HEX64.fullmatch(pv):
            raise WorldBindingError("GENERAL_WORLD_PARENTS_INVALID", f"invalid parent digest ({pk!r}, {pv!r})")
        clean_parents[pk] = pv
    frozen_mat = _uwb_freeze(dict(material_values))
    frozen_par = _uwb_freeze(clean_parents)
    payload_obj = {
        "schema": "UWB_T52_GENERAL_N9_WORLD_MATERIAL_VIEW@1.0.0",
        "world_root": world_root,
        "edition_id": edition_id.strip() if isinstance(edition_id, str) else "",
        "as_of_cut": as_of_cut,
        "known_at_cut": known_at_cut,
        "material_values": _uwb_unfreeze(frozen_mat),
        "selected_release_ids": list(rels),
        "selected_parent_digests": _uwb_unfreeze(frozen_par),
    }
    pj = _uwb_json.dumps(payload_obj, sort_keys=True, separators=(",", ":"))
    return GeneralN9WorldMaterialView(
        world_root=world_root,
        edition_id=payload_obj["edition_id"],
        as_of_cut=as_of_cut,
        known_at_cut=known_at_cut,
        material_values=frozen_mat,
        selected_release_ids=rels,
        selected_parent_digests=frozen_par,
        payload_json=pj,
        content_hash=semantic_hash(payload_obj),
    )
