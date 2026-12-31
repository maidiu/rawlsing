"""Deterministic non-semantic PRE553 batch orchestration.

Wave-03 R16 schedules already-authorized semantic work. It never creates query
or discovery authority, defines discovery candidates, certifies sources,
admits structural facts, mutates V553+, infers source relations, or upgrades
cache/materialization presence into semantic authority.

Only exact identities enter the manifest. Retry and resume are operational
events over an immutable semantic unit identity.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from types import MappingProxyType
import re
from typing import Any, Callable, Iterable, Mapping

from rawlsing_next.pre553_c11_repository import C11Repository
from rawlsing_next.pre553_saved_c11_admission import SavedC11Admission
from rawlsing_next.pre553_prepared_saved_i03 import PreparedSavedC11Admission
from rawlsing_next.pre553_empirical_objects import ExactRef, semantic_hash


SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
JOB_KINDS = frozenset({"QUERY", "DISCOVERY"})
UNIT_STATES = frozenset({"COMPLETED", "FAILED", "DEFERRED"})
BATCH_STATES = frozenset({"READY", "IN_PROGRESS", "COMPLETED", "FAILED", "DEFERRED"})
FORBIDDEN_SELECTOR_TOKENS = frozenset({"latest", "default", "fuzzy", "nearest", "*"})


class BatchIntegrityError(ValueError):
    """Operational batch identity/receipt integrity is invalid."""


class BatchExecutionError(RuntimeError):
    """Non-semantic execution orchestration failed."""


class BatchDeferred(RuntimeError):
    """An executor explicitly deferred one exact unit without completing it."""

    def __init__(self, code: str, detail: str = "") -> None:
        code = _text(code, "deferred code")
        detail = str(detail)
        super().__init__(detail or code)
        self.code = code
        self.detail = detail


def _text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise BatchIntegrityError(f"{name} must be a non-empty string")
    return value.strip()


def _sha(value: Any, name: str) -> str:
    value = _text(value, name)
    if not SHA256_RE.fullmatch(value):
        raise BatchIntegrityError(f"{name} must be a lowercase sha256")
    return value


def _reject_selector_ref(ref: ExactRef, name: str) -> None:
    raw = ref.object_id.strip().lower()
    if raw in FORBIDDEN_SELECTOR_TOKENS:
        raise BatchIntegrityError(f"{name} may not use latest/default/fuzzy/nearest selection")
    for token in ("latest:", "default:", "fuzzy:", "nearest:"):
        if raw.startswith(token):
            raise BatchIntegrityError(f"{name} may not use mutable/fuzzy selector syntax")


def _exact_ref(value: ExactRef, name: str) -> ExactRef:
    if not isinstance(value, ExactRef):
        raise BatchIntegrityError(f"{name} must be an exact ExactRef")
    _reject_selector_ref(value, name)
    return value


def _canonical_refs(values: Iterable[ExactRef], name: str) -> tuple[ExactRef, ...]:
    by_key: dict[str, ExactRef] = {}
    for value in values:
        ref = _exact_ref(value, name)
        by_key[ref.key] = ref
    return tuple(by_key[key] for key in sorted(by_key))


def _unit_projection(
    *,
    job_kind: str,
    job_ref: ExactRef,
    release_refs: tuple[ExactRef, ...],
    semantic_input_refs: tuple[ExactRef, ...],
) -> dict[str, Any]:
    return {
        "job_kind": job_kind,
        "job_ref": job_ref.as_dict(),
        "release_refs": [ref.as_dict() for ref in release_refs],
        "semantic_input_refs": [ref.as_dict() for ref in semantic_input_refs],
    }


@dataclass(frozen=True, slots=True)
class BatchUnitSpec:
    """One exact already-authorized semantic job, represented opaquely to R16."""

    job_kind: str
    job_ref: ExactRef
    release_refs: tuple[ExactRef, ...]
    semantic_input_refs: tuple[ExactRef, ...] = ()
    unit_hash: str = field(init=False)
    unit_ref: ExactRef = field(init=False)

    def __post_init__(self) -> None:
        kind = _text(self.job_kind, "job_kind").upper()
        if kind not in JOB_KINDS:
            raise BatchIntegrityError(f"unsupported job_kind {kind!r}")
        job_ref = _exact_ref(self.job_ref, "job_ref")
        releases = _canonical_refs(self.release_refs, "release_refs")
        if not releases:
            raise BatchIntegrityError("each batch unit requires one or more exact C11 release refs")
        for ref in releases:
            if ref.kind != "C11LogicalRelease":
                raise BatchIntegrityError("release_refs must be exact C11LogicalRelease refs")
        inputs = _canonical_refs(self.semantic_input_refs, "semantic_input_refs")
        projection = _unit_projection(
            job_kind=kind,
            job_ref=job_ref,
            release_refs=releases,
            semantic_input_refs=inputs,
        )
        digest = semantic_hash(projection)
        object.__setattr__(self, "job_kind", kind)
        object.__setattr__(self, "job_ref", job_ref)
        object.__setattr__(self, "release_refs", releases)
        object.__setattr__(self, "semantic_input_refs", inputs)
        object.__setattr__(self, "unit_hash", digest)
        object.__setattr__(
            self,
            "unit_ref",
            ExactRef(
                "PRE553BatchUnit@1.0.0",
                f"urn:rawlsing:pre553:batch-unit:sha256:{digest}",
                digest,
            ),
        )

    def semantic_projection(self) -> dict[str, Any]:
        return _unit_projection(
            job_kind=self.job_kind,
            job_ref=self.job_ref,
            release_refs=self.release_refs,
            semantic_input_refs=self.semantic_input_refs,
        )


@dataclass(frozen=True, slots=True)
class BatchManifest:
    """Immutable, storage-order-independent manifest of exact work units."""

    units: tuple[BatchUnitSpec, ...]
    manifest_version: str = "1.0.0"
    manifest_hash: str = field(init=False)
    manifest_ref: ExactRef = field(init=False)

    def __post_init__(self) -> None:
        version = _text(self.manifest_version, "manifest_version")
        if isinstance(self.units, (str, bytes, bytearray)):
            raise BatchIntegrityError("units must be BatchUnitSpec values")
        by_hash: dict[str, BatchUnitSpec] = {}
        for unit in self.units:
            if not isinstance(unit, BatchUnitSpec):
                raise BatchIntegrityError("manifest units must be BatchUnitSpec")
            prior = by_hash.get(unit.unit_hash)
            if prior is not None and prior.semantic_projection() != unit.semantic_projection():
                raise BatchIntegrityError("unit hash collision with conflicting semantic projection")
            by_hash[unit.unit_hash] = unit
        if not by_hash:
            raise BatchIntegrityError("batch manifest must contain at least one unit")
        canonical_units = tuple(by_hash[key] for key in sorted(by_hash))
        projection = {
            "manifest_version": version,
            "units": [
                {
                    "unit_ref": unit.unit_ref.as_dict(),
                    "semantic_projection": unit.semantic_projection(),
                }
                for unit in canonical_units
            ],
        }
        digest = semantic_hash(projection)
        object.__setattr__(self, "manifest_version", version)
        object.__setattr__(self, "units", canonical_units)
        object.__setattr__(self, "manifest_hash", digest)
        object.__setattr__(
            self,
            "manifest_ref",
            ExactRef(
                "PRE553BatchManifest@1.0.0",
                f"urn:rawlsing:pre553:batch-manifest:sha256:{digest}",
                digest,
            ),
        )

    def semantic_projection(self) -> dict[str, Any]:
        return {
            "manifest_version": self.manifest_version,
            "units": [
                {
                    "unit_ref": unit.unit_ref.as_dict(),
                    "semantic_projection": unit.semantic_projection(),
                }
                for unit in self.units
            ],
        }


@dataclass(frozen=True, slots=True)
class ExecutionOutcome:
    """Completed executor output. Typed semantic negatives remain normal result refs."""

    result_refs: tuple[ExactRef, ...] = ()
    provenance_refs: tuple[ExactRef, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "result_refs", _canonical_refs(self.result_refs, "result_refs"))
        object.__setattr__(
            self, "provenance_refs", _canonical_refs(self.provenance_refs, "provenance_refs")
        )


@dataclass(frozen=True, slots=True)
class ExecutorBinding:
    """Operational binding of one job kind to an exact executor identity."""

    executor_ref: ExactRef
    execute: Callable[[BatchUnitSpec], ExecutionOutcome] = field(repr=False, compare=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "executor_ref", _exact_ref(self.executor_ref, "executor_ref"))
        if not callable(self.execute):
            raise BatchIntegrityError("ExecutorBinding.execute must be callable")


@dataclass(frozen=True, slots=True)
class UnitExecutionReceipt:
    """Immutable operational receipt for one exact attempt."""

    manifest_hash: str
    unit_ref: ExactRef
    attempt_index: int
    state: str
    execution_performed: bool
    executor_ref: ExactRef | None = None
    result_refs: tuple[ExactRef, ...] = ()
    provenance_refs: tuple[ExactRef, ...] = ()
    failure_code: str | None = None
    detail_hash: str | None = None
    receipt_hash: str = field(init=False)
    receipt_ref: ExactRef = field(init=False)

    def __post_init__(self) -> None:
        manifest_hash = _sha(self.manifest_hash, "manifest_hash")
        unit_ref = _exact_ref(self.unit_ref, "unit_ref")
        if unit_ref.kind != "PRE553BatchUnit@1.0.0":
            raise BatchIntegrityError("receipt unit_ref must be PRE553BatchUnit@1.0.0")
        if (
            not isinstance(self.attempt_index, int)
            or isinstance(self.attempt_index, bool)
            or self.attempt_index < 1
        ):
            raise BatchIntegrityError("attempt_index must be a positive integer")
        state = _text(self.state, "state").upper()
        if state not in UNIT_STATES:
            raise BatchIntegrityError(f"unknown unit execution state {state!r}")
        executor_ref = (
            None if self.executor_ref is None else _exact_ref(self.executor_ref, "executor_ref")
        )
        results = _canonical_refs(self.result_refs, "result_refs")
        provenance = _canonical_refs(self.provenance_refs, "provenance_refs")
        failure_code = None if self.failure_code is None else _text(self.failure_code, "failure_code")
        detail_hash = None if self.detail_hash is None else _sha(self.detail_hash, "detail_hash")

        if state == "COMPLETED":
            if not self.execution_performed:
                raise BatchIntegrityError("COMPLETED requires actual execution evidence")
            if executor_ref is None:
                raise BatchIntegrityError("COMPLETED requires exact executor_ref")
            if not provenance:
                raise BatchIntegrityError("COMPLETED requires exact provenance closure")
            if failure_code is not None or detail_hash is not None:
                raise BatchIntegrityError("COMPLETED may not carry failure fields")
        elif state == "FAILED":
            if not self.execution_performed:
                raise BatchIntegrityError("FAILED requires an attempted executor invocation")
            if executor_ref is None or failure_code is None or detail_hash is None:
                raise BatchIntegrityError("FAILED requires executor_ref/failure_code/detail_hash")
            if results:
                raise BatchIntegrityError("FAILED may not publish result_refs")
        else:
            if failure_code is None or detail_hash is None:
                raise BatchIntegrityError("DEFERRED requires explicit reason code/detail hash")
            if self.execution_performed and executor_ref is None:
                raise BatchIntegrityError("executed DEFERRED receipt requires exact executor_ref")
            if results:
                raise BatchIntegrityError("DEFERRED may not publish result_refs")

        projection = {
            "manifest_hash": manifest_hash,
            "unit_ref": unit_ref.as_dict(),
            "attempt_index": self.attempt_index,
            "state": state,
            "execution_performed": bool(self.execution_performed),
            "executor_ref": None if executor_ref is None else executor_ref.as_dict(),
            "result_refs": [ref.as_dict() for ref in results],
            "provenance_refs": [ref.as_dict() for ref in provenance],
            "failure_code": failure_code,
            "detail_hash": detail_hash,
        }
        digest = semantic_hash(projection)
        object.__setattr__(self, "manifest_hash", manifest_hash)
        object.__setattr__(self, "unit_ref", unit_ref)
        object.__setattr__(self, "state", state)
        object.__setattr__(self, "executor_ref", executor_ref)
        object.__setattr__(self, "result_refs", results)
        object.__setattr__(self, "provenance_refs", provenance)
        object.__setattr__(self, "failure_code", failure_code)
        object.__setattr__(self, "detail_hash", detail_hash)
        object.__setattr__(self, "receipt_hash", digest)
        object.__setattr__(
            self,
            "receipt_ref",
            ExactRef(
                "PRE553BatchExecutionReceipt@1.0.0",
                f"urn:rawlsing:pre553:batch-receipt:sha256:{digest}",
                digest,
            ),
        )

    def projection(self) -> dict[str, Any]:
        return {
            "manifest_hash": self.manifest_hash,
            "unit_ref": self.unit_ref.as_dict(),
            "attempt_index": self.attempt_index,
            "state": self.state,
            "execution_performed": self.execution_performed,
            "executor_ref": None if self.executor_ref is None else self.executor_ref.as_dict(),
            "result_refs": [ref.as_dict() for ref in self.result_refs],
            "provenance_refs": [ref.as_dict() for ref in self.provenance_refs],
            "failure_code": self.failure_code,
            "detail_hash": self.detail_hash,
        }


@dataclass(frozen=True, slots=True)
class BatchSummary:
    manifest_ref: ExactRef
    batch_state: str
    coverage_state: str
    full_coverage: bool
    total_units: int
    completed_units: int
    failed_units: int
    deferred_units: int
    pending_units: int
    actual_execution_receipts: int
    receipt_set_hash: str
    populated_data_execution_claim: bool = False

    def __post_init__(self) -> None:
        if self.batch_state not in BATCH_STATES:
            raise BatchIntegrityError("invalid batch_state")
        if self.coverage_state not in {
            "FULL_MANIFEST_COVERAGE",
            "INCOMPLETE_MANIFEST_COVERAGE",
        }:
            raise BatchIntegrityError("invalid coverage_state")
        if self.populated_data_execution_claim:
            raise BatchIntegrityError(
                "R16 cannot claim populated-data execution; receipts are exact execution evidence only"
            )


def _detail_hash(detail: Any) -> str:
    return semantic_hash({"detail": str(detail)})


class BatchExecutionRunner:
    """Deterministic sequential scheduler over an immutable batch manifest.

    The runner never accepts source/query/discovery selectors or cache hits as
    authority. Only exact C11 release resolution and immutable execution
    receipts can remove a unit from the pending set.
    """

    def __init__(
        self,
        *,
        manifest: BatchManifest,
        repository: C11Repository | SavedC11Admission,
        prior_receipts: Iterable[UnitExecutionReceipt] = (),
        saved_mode: bool = False,
    ) -> None:
        if not isinstance(manifest, BatchManifest):
            raise BatchIntegrityError("manifest must be immutable BatchManifest")
        if (
            not isinstance(repository, C11Repository)
            and not (
                saved_mode is True
                and type(repository) in (SavedC11Admission, PreparedSavedC11Admission)
            )
        ):
            raise BatchIntegrityError(
                "repository must be accepted I02 C11Repository or exact SavedC11Admission or exact PreparedSavedC11Admission"
            )
        self.manifest = manifest
        self.repository = repository
        self._units_by_key = MappingProxyType({unit.unit_ref.key: unit for unit in manifest.units})
        self._receipts: dict[str, dict[int, UnitExecutionReceipt]] = {
            unit.unit_ref.key: {} for unit in manifest.units
        }

        for unit in manifest.units:
            for release_ref in unit.release_refs:
                try:
                    repository.resolve_release_exact(release_ref)
                except KeyError as exc:
                    raise BatchIntegrityError(
                        "exact C11 release unavailable; no latest/default/fuzzy/nearest fallback"
                    ) from exc

        for receipt in prior_receipts:
            self.record_receipt(receipt)

    @property
    def schedule(self) -> tuple[BatchUnitSpec, ...]:
        """Immutable deterministic scheduling order."""
        return self.manifest.units

    @property
    def receipts(self) -> tuple[UnitExecutionReceipt, ...]:
        items = [
            receipt
            for unit_attempts in self._receipts.values()
            for receipt in unit_attempts.values()
        ]
        return tuple(
            sorted(items, key=lambda receipt: (receipt.unit_ref.key, receipt.attempt_index, receipt.receipt_hash))
        )

    def _history(self, unit: BatchUnitSpec) -> tuple[UnitExecutionReceipt, ...]:
        return tuple(
            self._receipts[unit.unit_ref.key][index]
            for index in sorted(self._receipts[unit.unit_ref.key])
        )

    def _latest(self, unit: BatchUnitSpec) -> UnitExecutionReceipt | None:
        history = self._history(unit)
        return history[-1] if history else None

    def next_attempt_index(self, unit: BatchUnitSpec) -> int:
        if unit.unit_ref.key not in self._units_by_key:
            raise BatchIntegrityError("unit does not belong to this manifest")
        history = self._history(unit)
        if history and history[-1].state == "COMPLETED":
            raise BatchIntegrityError("completed unit is not retryable")
        return len(history) + 1

    def pending_units(self) -> tuple[BatchUnitSpec, ...]:
        """Units lacking a completed receipt, in deterministic scheduling order."""
        return tuple(
            unit
            for unit in self.schedule
            if self._latest(unit) is None or self._latest(unit).state != "COMPLETED"
        )

    def record_receipt(self, receipt: UnitExecutionReceipt) -> None:
        if not isinstance(receipt, UnitExecutionReceipt):
            raise BatchIntegrityError("prior receipt must be UnitExecutionReceipt")
        if receipt.manifest_hash != self.manifest.manifest_hash:
            raise BatchIntegrityError("receipt manifest hash mismatch")
        unit = self._units_by_key.get(receipt.unit_ref.key)
        if unit is None or receipt.unit_ref != unit.unit_ref:
            raise BatchIntegrityError("receipt unit identity is not in manifest")

        history_map = self._receipts[unit.unit_ref.key]
        expected_attempt = len(history_map) + 1
        if receipt.attempt_index != expected_attempt:
            raise BatchIntegrityError("receipt attempts must be contiguous and deterministic")
        prior = self._history(unit)
        if prior and prior[-1].state == "COMPLETED":
            raise BatchIntegrityError("receipt cannot retry an already completed unit")

        required_provenance = {
            ref.key
            for ref in (unit.job_ref, *unit.release_refs, *unit.semantic_input_refs)
        }
        if receipt.state == "COMPLETED":
            actual = {ref.key for ref in receipt.provenance_refs}
            missing = sorted(required_provenance - actual)
            if missing:
                raise BatchIntegrityError(
                    "completed receipt lacks exact job/release/input provenance closure"
                )

        history_map[receipt.attempt_index] = receipt

    def _make_receipt(
        self,
        *,
        unit: BatchUnitSpec,
        attempt_index: int,
        state: str,
        execution_performed: bool,
        executor_ref: ExactRef | None,
        result_refs: Iterable[ExactRef] = (),
        extra_provenance_refs: Iterable[ExactRef] = (),
        failure_code: str | None = None,
        detail: str = "",
    ) -> UnitExecutionReceipt:
        provenance = _canonical_refs(
            (
                unit.job_ref,
                *unit.release_refs,
                *unit.semantic_input_refs,
                *tuple(extra_provenance_refs),
                *((executor_ref,) if executor_ref is not None else ()),
            ),
            "provenance_refs",
        )
        return UnitExecutionReceipt(
            manifest_hash=self.manifest.manifest_hash,
            unit_ref=unit.unit_ref,
            attempt_index=attempt_index,
            state=state,
            execution_performed=execution_performed,
            executor_ref=executor_ref,
            result_refs=tuple(result_refs),
            provenance_refs=provenance,
            failure_code=failure_code,
            detail_hash=(
                None
                if state == "COMPLETED"
                else _detail_hash(detail or failure_code or state)
            ),
        )

    def run(
        self,
        *,
        executors: Mapping[str, ExecutorBinding],
        max_units: int | None = None,
        after_attempt: Callable[[UnitExecutionReceipt], None] | None = None,
    ) -> tuple[UnitExecutionReceipt, ...]:
        """Run pending exact units in deterministic order.

        `max_units` is an operational throttle only. Stopping early leaves
        explicit pending coverage and can never become FULL_MANIFEST_COVERAGE.
        """
        if after_attempt is not None and not callable(after_attempt):
            raise BatchIntegrityError("after_attempt must be callable")
        if not isinstance(executors, Mapping):
            raise BatchIntegrityError("executors must be a mapping by exact job kind")
        bindings: dict[str, ExecutorBinding] = {}
        for raw_kind, binding in executors.items():
            kind = _text(raw_kind, "executor job kind").upper()
            if kind not in JOB_KINDS or not isinstance(binding, ExecutorBinding):
                raise BatchIntegrityError(
                    "executors must map QUERY/DISCOVERY to ExecutorBinding"
                )
            bindings[kind] = binding
        if max_units is not None:
            if (
                not isinstance(max_units, int)
                or isinstance(max_units, bool)
                or max_units < 0
            ):
                raise BatchIntegrityError("max_units must be a nonnegative integer or None")

        created: list[UnitExecutionReceipt] = []
        candidates = self.pending_units()
        if max_units is not None:
            candidates = candidates[:max_units]

        for unit in candidates:
            attempt = self.next_attempt_index(unit)
            binding = bindings.get(unit.job_kind)
            if binding is None:
                receipt = self._make_receipt(
                    unit=unit,
                    attempt_index=attempt,
                    state="DEFERRED",
                    execution_performed=False,
                    executor_ref=None,
                    failure_code="EXECUTOR_UNAVAILABLE",
                    detail=f"no executor binding for {unit.job_kind}",
                )
                self.record_receipt(receipt)
                created.append(receipt)
                if after_attempt is not None:
                    after_attempt(receipt)
                continue

            try:
                outcome = binding.execute(unit)
                if not isinstance(outcome, ExecutionOutcome):
                    raise BatchExecutionError("executor must return ExecutionOutcome")
                receipt = self._make_receipt(
                    unit=unit,
                    attempt_index=attempt,
                    state="COMPLETED",
                    execution_performed=True,
                    executor_ref=binding.executor_ref,
                    result_refs=outcome.result_refs,
                    extra_provenance_refs=outcome.provenance_refs,
                )
            except BatchDeferred as exc:
                receipt = self._make_receipt(
                    unit=unit,
                    attempt_index=attempt,
                    state="DEFERRED",
                    execution_performed=True,
                    executor_ref=binding.executor_ref,
                    failure_code=exc.code,
                    detail=exc.detail or str(exc),
                )
            except Exception as exc:
                receipt = self._make_receipt(
                    unit=unit,
                    attempt_index=attempt,
                    state="FAILED",
                    execution_performed=True,
                    executor_ref=binding.executor_ref,
                    failure_code=f"EXECUTOR_EXCEPTION:{type(exc).__name__}",
                    detail=str(exc),
                )
            self.record_receipt(receipt)
            created.append(receipt)
            # The observer sees an already-recorded attempt. Its failure is a
            # custody failure, not a failed native operation. Never catch it
            # inside the executor exception conversion or retry this unit.
            if after_attempt is not None:
                after_attempt(receipt)

        return tuple(created)

    def summary(self) -> BatchSummary:
        latest = {unit.unit_ref.key: self._latest(unit) for unit in self.schedule}
        completed = sum(
            1 for receipt in latest.values() if receipt and receipt.state == "COMPLETED"
        )
        failed = sum(
            1 for receipt in latest.values() if receipt and receipt.state == "FAILED"
        )
        deferred = sum(
            1 for receipt in latest.values() if receipt and receipt.state == "DEFERRED"
        )
        pending = sum(1 for receipt in latest.values() if receipt is None)
        total = len(self.schedule)
        full = completed == total

        if full:
            batch_state = "COMPLETED"
        elif failed:
            batch_state = "FAILED"
        elif deferred:
            batch_state = "DEFERRED"
        elif completed:
            batch_state = "IN_PROGRESS"
        else:
            batch_state = "READY"

        receipt_set_hash = semantic_hash(
            {"receipts": [receipt.projection() for receipt in self.receipts]}
        )
        return BatchSummary(
            manifest_ref=self.manifest.manifest_ref,
            batch_state=batch_state,
            coverage_state=(
                "FULL_MANIFEST_COVERAGE"
                if full
                else "INCOMPLETE_MANIFEST_COVERAGE"
            ),
            full_coverage=full,
            total_units=total,
            completed_units=completed,
            failed_units=failed,
            deferred_units=deferred,
            pending_units=pending,
            actual_execution_receipts=sum(
                1 for receipt in self.receipts if receipt.execution_performed
            ),
            receipt_set_hash=receipt_set_hash,
            populated_data_execution_claim=False,
        )


__all__ = [
    "JOB_KINDS",
    "UNIT_STATES",
    "BATCH_STATES",
    "BatchIntegrityError",
    "BatchExecutionError",
    "BatchDeferred",
    "BatchUnitSpec",
    "BatchManifest",
    "ExecutionOutcome",
    "ExecutorBinding",
    "UnitExecutionReceipt",
    "BatchSummary",
    "BatchExecutionRunner",
    "BATCH_FATE_SCHEMA",
    "CANONICAL_UNIT_FATES",
    "IssuedUnitAttemptRecord",
    "execute_checkpointed_batch_with_fate_accounting",
    "reconcile_batch_unit_fates",
]

# ===========================================================================
# Order 7 / T22: Disjoint 5-Bucket Batch Unit Fate Accounting & Checkpointed Resume
# ===========================================================================

BATCH_FATE_SCHEMA = "PRE553_T22_BATCH_UNIT_FATE_ACCOUNTING@1.0.0"
CANONICAL_UNIT_FATES = frozenset({"COMPLETED", "REFUSED", "HELD", "EXCLUDED", "PENDING"})


@dataclass(frozen=True)
class IssuedUnitAttemptRecord:
    unit_hash: str
    attempt_number: int
    attempt_kind: str  # "NEW_WORK" or "RETRY"
    fate: str          # "COMPLETED", "REFUSED", "HELD", "EXCLUDED", or "TRANSIENT_INTERRUPT"
    consumer_root: str | None = None
    detail: str = ""

    def __post_init__(self) -> None:
        _sha(self.unit_hash, "unit_hash")
        if type(self.attempt_number) is not int or self.attempt_number < 1:
            raise BatchIntegrityError("T22 attempt_number must be positive int")
        if self.attempt_kind not in ("NEW_WORK", "RETRY"):
            raise BatchIntegrityError(f"T22 invalid attempt_kind: {self.attempt_kind!r}")
        if self.fate not in (*CANONICAL_UNIT_FATES - {"PENDING"}, "TRANSIENT_INTERRUPT"):
            raise BatchIntegrityError(f"T22 invalid attempt fate: {self.fate!r}")
        if type(self.detail) is not str:
            raise BatchIntegrityError("T22 detail must be exact str")
        if self.fate == "COMPLETED":
            _sha(self.consumer_root, "consumer_root")
        elif self.consumer_root is not None:
            raise BatchIntegrityError(f"T22 non-COMPLETED fate {self.fate!r} cannot carry consumer_root")

    def as_dict(self) -> dict[str, Any]:
        return {
            "unit_hash": self.unit_hash,
            "attempt_number": self.attempt_number,
            "attempt_kind": self.attempt_kind,
            "fate": self.fate,
            "consumer_root": self.consumer_root,
            "detail": self.detail,
        }


def execute_checkpointed_batch_with_fate_accounting(
    *,
    manifest: BatchManifest,
    expected_release_refs: tuple[ExactRef, ...],
    unit_evaluator: Callable[[BatchUnitSpec, int], tuple[str, str | None, str]],
    prior_checkpoint: Mapping[str, Any] | None = None,
    max_units_budget: int | None = None,
    claim_complete: bool = False,
) -> dict[str, Any]:
    """Execute/resume a BatchManifest in deterministic checkpoint order with 5 disjoint unit fates (T22).

    Distinguishes RETRY (after TRANSIENT_INTERRUPT) from NEW_WORK, deduplicates
    terminal histories so interrupted+resumed runs equal uninterrupted runs,
    and rejects missing/repeated-terminal/foreign IDs, changed budgets disguised
    as complete, and resume against another release.
    """
    if type(claim_complete) is not bool:
        raise BatchIntegrityError("T22 claim_complete must be exact bool")
    if type(manifest) is not BatchManifest:
        raise BatchIntegrityError("T22 exact BatchManifest required")
    rel_tuple = _canonical_refs(expected_release_refs, "expected_release_refs")
    if not rel_tuple:
        raise BatchIntegrityError("T22 nonempty expected_release_refs required")
    rel_dicts = [r.as_dict() for r in rel_tuple]

    manifest_by_hash = {u.unit_hash: u for u in manifest.units}
    ordered_hashes = tuple(u.unit_hash for u in manifest.units)  # canonical sorted order from BatchManifest
    for u in manifest.units:
        if u.release_refs != rel_tuple:
            raise BatchIntegrityError("T22 manifest unit release_refs mismatch expected_release_refs")

    if max_units_budget is not None and (type(max_units_budget) is not int or max_units_budget < 0):
        raise BatchIntegrityError("T22 max_units_budget must be non-negative int")

    attempts: list[IssuedUnitAttemptRecord] = []
    terminal_by_unit: dict[str, IssuedUnitAttemptRecord] = {}
    attempt_counts: dict[str, int] = {h: 0 for h in ordered_hashes}

    if prior_checkpoint is not None:
        if not isinstance(prior_checkpoint, Mapping) or prior_checkpoint.get("schema") != BATCH_FATE_SCHEMA:
            raise BatchIntegrityError("T22 malformed prior_checkpoint")
        prior_core = {k: v for k, v in prior_checkpoint.items() if k != "checkpoint_hash"}
        if semantic_hash(prior_core) != prior_checkpoint.get("checkpoint_hash"):
            raise BatchIntegrityError("T22_PRIOR_CHECKPOINT_HASH_MISMATCH")
        if semantic_hash(prior_checkpoint.get("deduplicated_terminal_history")) != prior_checkpoint.get("deduplicated_terminal_history_hash"):
            raise BatchIntegrityError("T22_PRIOR_TERMINAL_HISTORY_HASH_MISMATCH")
        if prior_checkpoint.get("manifest_hash") != manifest.manifest_hash:
            raise BatchIntegrityError("T22_CHECKPOINT_MANIFEST_MISMATCH")
        if prior_checkpoint.get("release_refs") != rel_dicts:
            raise BatchIntegrityError("T22_CROSS_RELEASE_RESUME_REFUSED")
        for raw_att in prior_checkpoint.get("attempts", ()):
            uh = raw_att.get("unit_hash")
            if uh not in manifest_by_hash:
                raise BatchIntegrityError(f"T22_FOREIGN_UNIT_ID_IN_CHECKPOINT:{uh!r}")
            rec = IssuedUnitAttemptRecord(
                unit_hash=uh,
                attempt_number=raw_att["attempt_number"],
                attempt_kind=raw_att["attempt_kind"],
                fate=raw_att["fate"],
                consumer_root=raw_att.get("consumer_root"),
                detail=raw_att.get("detail", ""),
            )
            if uh in terminal_by_unit:
                raise BatchIntegrityError(f"T22_REPEATED_TERMINAL_UNIT_IN_CHECKPOINT:{uh}")
            attempt_counts[uh] += 1
            if rec.attempt_number != attempt_counts[uh]:
                raise BatchIntegrityError(f"T22_NONSEQUENTIAL_ATTEMPT_NUMBER:{uh}")
            attempts.append(rec)
            if rec.fate != "TRANSIENT_INTERRUPT":
                terminal_by_unit[uh] = rec

    executed_this_pass = 0
    for uh in ordered_hashes:
        if uh in terminal_by_unit:
            continue
        if max_units_budget is not None and executed_this_pass >= max_units_budget:
            break
        prev_n = attempt_counts[uh]
        att_num = prev_n + 1
        att_kind = "NEW_WORK" if prev_n == 0 else "RETRY"
        fate, c_root, detail = unit_evaluator(manifest_by_hash[uh], att_num)
        rec = IssuedUnitAttemptRecord(
            unit_hash=uh,
            attempt_number=att_num,
            attempt_kind=att_kind,
            fate=fate,
            consumer_root=c_root,
            detail=detail,
        )
        attempt_counts[uh] = att_num
        attempts.append(rec)
        executed_this_pass += 1
        if rec.fate != "TRANSIENT_INTERRUPT":
            terminal_by_unit[uh] = rec

    return reconcile_batch_unit_fates(
        manifest=manifest,
        expected_release_refs=rel_tuple,
        attempts=tuple(attempts),
        claim_complete=claim_complete,
    )


def reconcile_batch_unit_fates(
    *,
    manifest: BatchManifest,
    expected_release_refs: tuple[ExactRef, ...],
    attempts: tuple[IssuedUnitAttemptRecord, ...],
    declared_unit_hashes: tuple[str, ...] | None = None,
    claim_complete: bool = False,
) -> dict[str, Any]:
    """Reconcile every issued manifest unit into disjoint completed/refused/held/excluded/pending sets (T22)."""
    if type(claim_complete) is not bool:
        raise BatchIntegrityError("T22 claim_complete must be exact bool")
    if type(manifest) is not BatchManifest:
        raise BatchIntegrityError("T22 exact BatchManifest required")
    rel_tuple = _canonical_refs(expected_release_refs, "expected_release_refs")
    if not rel_tuple:
        raise BatchIntegrityError("T22 nonempty expected_release_refs required")
    for u in manifest.units:
        if u.release_refs != rel_tuple:
            raise BatchIntegrityError("T22 manifest unit release_refs mismatch expected_release_refs")
    manifest_hashes = tuple(u.unit_hash for u in manifest.units)
    manifest_set = set(manifest_hashes)

    if declared_unit_hashes is not None:
        if len(declared_unit_hashes) != len(set(declared_unit_hashes)):
            raise BatchIntegrityError("T22_REPEATED_DECLARED_UNIT_ID")
        if set(declared_unit_hashes) - manifest_set:
            raise BatchIntegrityError("T22_FOREIGN_DECLARED_UNIT_ID")
        if manifest_set - set(declared_unit_hashes):
            raise BatchIntegrityError("T22_MISSING_ISSUED_UNIT_ID")

    terminal_by_unit: dict[str, IssuedUnitAttemptRecord] = {}
    per_unit_attempts: dict[str, int] = {h: 0 for h in manifest_hashes}
    retry_count = 0
    new_work_count = 0

    for rec in attempts:
        if type(rec) is not IssuedUnitAttemptRecord:
            raise BatchIntegrityError("T22 exact IssuedUnitAttemptRecord required")
        if rec.unit_hash not in manifest_set:
            raise BatchIntegrityError(f"T22_FOREIGN_ATTEMPT_UNIT_ID:{rec.unit_hash}")
        if rec.unit_hash in terminal_by_unit:
            raise BatchIntegrityError(f"T22_DUPLICATE_POST_TERMINAL_ATTEMPT:{rec.unit_hash}")
        per_unit_attempts[rec.unit_hash] += 1
        expected_kind = "NEW_WORK" if per_unit_attempts[rec.unit_hash] == 1 else "RETRY"
        if rec.attempt_number != per_unit_attempts[rec.unit_hash] or rec.attempt_kind != expected_kind:
            raise BatchIntegrityError(f"T22_ATTEMPT_KIND_OR_ORDER_DRIFT:{rec.unit_hash}")
        if rec.attempt_kind == "RETRY":
            retry_count += 1
        else:
            new_work_count += 1
        if rec.fate != "TRANSIENT_INTERRUPT":
            terminal_by_unit[rec.unit_hash] = rec

    buckets: dict[str, list[str]] = {
        "COMPLETED": [],
        "REFUSED": [],
        "HELD": [],
        "EXCLUDED": [],
        "PENDING": [],
    }
    dedup_terminal_history: list[dict[str, Any]] = []
    consumer_roots: dict[str, str] = {}

    for uh in manifest_hashes:
        t_rec = terminal_by_unit.get(uh)
        if t_rec is None:
            buckets["PENDING"].append(uh)
        else:
            buckets[t_rec.fate].append(uh)
            if t_rec.consumer_root is not None:
                consumer_roots[uh] = t_rec.consumer_root
            dedup_terminal_history.append({
                "unit_hash": uh,
                "terminal_fate": t_rec.fate,
                "consumer_root": t_rec.consumer_root,
                "detail": t_rec.detail,
            })

    if claim_complete and buckets["PENDING"]:
        raise BatchIntegrityError(
            f"T22_TRUNCATED_BUDGET_DISGUISED_AS_COMPLETE:pending={len(buckets['PENDING'])}"
        )

    b_sets = [set(v) for v in buckets.values()]
    if sum(len(s) for s in b_sets) != len(manifest_hashes) or set().union(*b_sets) != manifest_set:
        raise BatchIntegrityError("T22 disjoint 5-bucket conservation failed")

    doc = {
        "schema": BATCH_FATE_SCHEMA,
        "manifest_hash": manifest.manifest_hash,
        "manifest_ref": manifest.manifest_ref.as_dict(),
        "release_refs": [r.as_dict() for r in rel_tuple],
        "total_issued": len(manifest_hashes),
        "completed": tuple(buckets["COMPLETED"]),
        "refused": tuple(buckets["REFUSED"]),
        "held": tuple(buckets["HELD"]),
        "excluded": tuple(buckets["EXCLUDED"]),
        "pending": tuple(buckets["PENDING"]),
        "is_complete": len(buckets["PENDING"]) == 0,
        "new_work_attempts": new_work_count,
        "retry_attempts": retry_count,
        "consumer_roots": consumer_roots,
        "attempts": [a.as_dict() for a in attempts],
        "deduplicated_terminal_history": dedup_terminal_history,
        "deduplicated_terminal_history_hash": semantic_hash(dedup_terminal_history),
    }
    return {**doc, "checkpoint_hash": semantic_hash(doc)}

