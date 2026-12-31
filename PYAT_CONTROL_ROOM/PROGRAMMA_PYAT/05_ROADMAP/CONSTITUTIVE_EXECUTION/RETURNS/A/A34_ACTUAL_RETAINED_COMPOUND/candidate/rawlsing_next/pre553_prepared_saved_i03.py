"""Prepared cold saved-I03/I05 session over one admitted S2-C estate.

Versioned TEST_ONLY reader surface.  It reuses the existing
``DirectEstateI03Session`` posting index and the existing native I03/I05
evaluators across many operations.  It does not create a second evaluator,
store, C11 repository, authority system or scientific issuer.

The prepared session is additive: ``SavedC11Admission.execute_i03`` and
``execute_i05`` keep their one-operation behavior.  This module is a candidate
for owner-qualified receiving, not a production grant.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, Iterator

from rawlsing_next.pre553_direct_estate_i03 import DirectEstateI03Session
from rawlsing_next.pre553_discovery_exact import execute_exact_bounded_discovery
from rawlsing_next.pre553_empirical_objects import ExactRef, exact_ref
from rawlsing_next.pre553_empirical_query import execute_empirical_query
from rawlsing_next.pre553_saved_c11_admission import (
    SavedC11Admission, SavedC11AdmissionError,
)

PREPARED_SAVED_I03_SCHEMA = "PYAT_PREP_SAVED_I03@1.0.0"


class PreparedSavedI03Error(SavedC11AdmissionError):
    """The prepared session is closed, retargeted or outside exact scope."""


@dataclass(frozen=True)
class PreparedSessionReceipt:
    schema: str
    manifest_sha256: str
    release_ref: ExactRef
    estate_path: str
    operations: int

    def as_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "manifest_sha256": self.manifest_sha256,
            "release_ref": self.release_ref.as_dict(),
            "estate_path": self.estate_path,
            "operations": self.operations,
        }


class PreparedI03Session:
    """One exact saved posting index reused by many I03/I05 operations."""

    __slots__ = ("_admission", "_session", "_operations", "_closed")

    def __init__(
        self, admission: SavedC11Admission, session: DirectEstateI03Session,
    ) -> None:
        if type(admission) is not PreparedSavedC11Admission:
            raise PreparedSavedI03Error("exact prepared saved admission required")
        if type(session) is not DirectEstateI03Session:
            raise PreparedSavedI03Error("exact DirectEstateI03Session required")
        # The receipt must name the SAME private estate the native session reads.
        # Comparing release labels or two independently valid roots is insufficient.
        if session.estate is not admission._estate:
            raise PreparedSavedI03Error("prepared admission/session estate mismatch")
        session._require_live()  # actually entered and externally CURRENT
        admission.check_current()
        self._admission = admission
        self._session = session
        self._operations = 0
        self._closed = False

    def __setattr__(self, name: str, value: Any) -> None:
        if name in {"_admission", "_session"} and hasattr(self, name):
            raise PreparedSavedI03Error("prepared admission/session binding is immutable")
        object.__setattr__(self, name, value)

    def _require_same_estate(self) -> None:
        # A caller can still mutate the underlying DirectEstateI03Session.estate
        # outside this wrapper. Recheck before EVERY operation and receipt.
        if self._session.estate is not self._admission._estate:
            raise PreparedSavedI03Error("prepared admission/session estate mismatch")

    def _require_open(self) -> None:
        if self._closed:
            raise PreparedSavedI03Error("prepared saved I03 session is closed")
        self._require_same_estate()
        self._session._require_live()
        self._admission.check_current()

    def _copy_query(self, query_ref: ExactRef | Any):
        catalog = self._admission._runtime_catalog
        query = catalog.resolve_query_exact(query_ref)
        self._admission._require_query_scope(query)
        return query

    def _copy_predicate(self, predicate_ref: ExactRef | Any):
        catalog = self._admission._runtime_catalog
        predicate = catalog.resolve_predicate_exact(predicate_ref)
        self._admission._require_predicate_scope(predicate)
        return predicate

    def execute_i03(self, *, query_ref: Any, predicate_ref: Any) -> Any:
        """Execute one exact I03 operation on the shared prepared index."""

        self._require_open()
        query = self._copy_query(query_ref)
        predicate = self._copy_predicate(predicate_ref)
        condition = exact_ref(
            query.condition_predicate_ref, "query.condition_predicate_ref",
        )
        if condition != predicate.ref:
            raise PreparedSavedI03Error(
                "prepared I03 predicate is not the exact query condition"
            )
        result = execute_empirical_query(
            repository=self._session,
            query=query,
            predicate=predicate,
            authority_registry=self._admission._runtime_catalog.authority_registry,
            release_refs=(self._admission._release_ref,),
        )
        self._require_same_estate()
        self._admission.check_current()
        self._operations += 1
        return result

    def execute_i05(self, *, discovery_authority_ref: Any) -> Any:
        """Execute one exact I05 discovery on the shared prepared index."""

        self._require_open()
        catalog = self._admission._runtime_catalog
        authority = catalog.resolve_discovery_authority_exact(
            discovery_authority_ref
        )
        self._admission._require_discovery_scope(authority)
        result = execute_exact_bounded_discovery(
            repository=self._session,
            discovery_authority=authority,
            authority_registry=catalog.authority_registry,
            release_refs=(self._admission._release_ref,),
            predicate_catalog=catalog.predicates,
            query_template_catalog=catalog.queries,
            group_scope=None,
        )
        self._require_same_estate()
        self._admission.check_current()
        self._operations += 1
        return result

    def receipt(self) -> PreparedSessionReceipt:
        # The public receipt must not attest estate A while native session B
        # is attached, even if no query has yet been executed.
        self._require_same_estate()
        self._admission.check_current()
        return PreparedSessionReceipt(
            schema=PREPARED_SAVED_I03_SCHEMA,
            manifest_sha256=self._admission.manifest_sha256,
            release_ref=self._admission.release_ref,
            estate_path=self._admission.estate_path,
            operations=self._operations,
        )

    def close(self) -> None:
        if not self._closed:
            self._session.__exit__(None, None, None)
            self._closed = True

    def __enter__(self) -> "PreparedI03Session":
        self._require_open()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()


class PreparedSavedC11Admission(SavedC11Admission):
    """A SavedC11Admission that can expose one prepared exact session.

    The inherited admission construction, pins, catalog snapshot and current
    checks are unchanged.  Only the explicit prepared context is added.
    """

    __slots__ = ()

    @classmethod
    def from_verified_admission(
        cls, admitted: SavedC11Admission,
    ) -> "PreparedSavedC11Admission":
        """Upgrade ONE already authenticated saved estate to prepared reading.

        Reuse the original independently pinned private estate and exact frozen
        catalog, not a new caller-supplied root, an inferred release, or an
        extra whole-estate hash pass. The existing _initialize path rechecks
        release/catalog/current and snapshots its catalog. This is only an
        execution-local reuse capability, not a source/science permission.
        """
        if type(admitted) is not SavedC11Admission:
            raise PreparedSavedI03Error(
                "EXACT_EXISTING_SAVED_ADMISSION_REQUIRED"
            )
        admitted.check_current()
        return cls._from_verified_estate(
            admitted._estate,
            admitted.release_ref,
            admitted._runtime_catalog,
        )

    @contextmanager
    def prepared_i03(self) -> Iterator[PreparedI03Session]:
        self.check_current()
        session = DirectEstateI03Session(self._estate)
        session.__enter__()
        prepared = None
        try:
            # CURRENT can revoke between opening the postings index and
            # binding the wrapper. Always release the opened native session.
            prepared = PreparedI03Session(self, session)
            yield prepared
        finally:
            if prepared is None:
                session.__exit__(None, None, None)
            else:
                prepared.close()


__all__ = [
    "PREPARED_SAVED_I03_SCHEMA",
    "PreparedI03Session",
    "PreparedSavedC11Admission",
    "PreparedSavedI03Error",
    "PreparedSessionReceipt",
    "SCOPED_SESSION_REUSE_SCHEMA",
    "AuthorizedScopeSessionKey",
    "ScopedSavedOperationRequest",
    "execute_scoped_prepared_saved_batches",
]

# ===========================================================================
# Order 7 / T15: Scoped Prepared-Session Reuse Across Authorized Operations
# ===========================================================================

SCOPED_SESSION_REUSE_SCHEMA = "PYAT_T15_SCOPED_PREPARED_SESSION_REUSE@1.0.0"
VALID_ACCESS_MODES = frozenset({"RESPONDENT_MAJOR", "QUESTION_MAJOR", "VERSIONED_DERIVED"})


@dataclass(frozen=True)
class AuthorizedScopeSessionKey:
    """Exact 12-axis scope key governing prepared-session sharing (T15)."""
    edition_sha256: str
    scope_id: str
    permission_digest: str
    release_ref: ExactRef
    selector_digest: str
    authority_epoch: int
    registry_digest: str
    semantics_ref: ExactRef
    schema_version: str
    compiler_digest: str
    transport_id: str
    access_mode: str = "RESPONDENT_MAJOR"

    def __post_init__(self) -> None:
        for nm, val in (
            ("edition_sha256", self.edition_sha256),
            ("scope_id", self.scope_id),
            ("permission_digest", self.permission_digest),
            ("selector_digest", self.selector_digest),
            ("registry_digest", self.registry_digest),
            ("schema_version", self.schema_version),
            ("compiler_digest", self.compiler_digest),
            ("transport_id", self.transport_id),
        ):
            if type(val) is not str or not val.strip() or val != val.strip():
                raise PreparedSavedI03Error(f"T15 {nm} must be unpadded nonempty str")
        for h_nm, h_val in (("edition_sha256", self.edition_sha256), ("permission_digest", self.permission_digest)):
            if len(h_val) != 64 or any(c not in "0123456789abcdefABCDEF" for c in h_val):
                raise PreparedSavedI03Error(f"T15 {h_nm} must be 64-char hex digest")
        if type(self.release_ref) is not ExactRef or type(self.semantics_ref) is not ExactRef:
            raise PreparedSavedI03Error("T15 release_ref and semantics_ref must be ExactRef")
        if type(self.authority_epoch) is not int or self.authority_epoch < 0:
            raise PreparedSavedI03Error("T15 authority_epoch must be non-negative int")
        if self.access_mode not in VALID_ACCESS_MODES:
            raise PreparedSavedI03Error(f"T15 invalid access_mode: {self.access_mode!r}")

    def compatibility_tuple(self) -> tuple[Any, ...]:
        return (
            self.edition_sha256,
            self.scope_id,
            self.permission_digest,
            self.release_ref.key,
            self.selector_digest,
            self.authority_epoch,
            self.registry_digest,
            self.semantics_ref.key,
            self.schema_version,
            self.compiler_digest,
            self.transport_id,
            self.access_mode,
        )


@dataclass(frozen=True)
class ScopedSavedOperationRequest:
    operation_id: str
    scope_key: AuthorizedScopeSessionKey
    job_kind: str  # "QUERY" or "DISCOVERY"
    query_ref: ExactRef | None = None
    predicate_ref: ExactRef | None = None
    discovery_authority_ref: ExactRef | None = None


def execute_scoped_prepared_saved_batches(
    *,
    requests: tuple[ScopedSavedOperationRequest, ...],
    admission_factories_by_group: dict[tuple[Any, ...], Any],
    production_mode: bool = True,
    allow_test_only: bool = False,
    strict_single_group: bool = False,
    verify_against_single_query_reference: bool = False,
) -> dict[str, Any]:
    """Batch operations by exact 12-axis scope key, sharing 1 prepared session per group (T15).

    Refuses allow_test_only=True in production_mode. When strict_single_group=True,
    any changed selector, epoch, registry, semantics, schema, compiler, transport, or
    access_mode refuses immediately instead of opening a second group session.
    """
    for f_nm, f_val in (
        ("production_mode", production_mode),
        ("allow_test_only", allow_test_only),
        ("strict_single_group", strict_single_group),
        ("verify_against_single_query_reference", verify_against_single_query_reference),
    ):
        if type(f_val) is not bool:
            raise PreparedSavedI03Error(f"T15 {f_nm} must be exact bool")
    if production_mode and allow_test_only:
        raise PreparedSavedI03Error("T15_PRODUCTION_REFUSES_ALLOW_TEST_ONLY")
    if not isinstance(requests, (tuple, list)) or not requests:
        raise PreparedSavedI03Error("T15 nonempty requests required")

    seen_op_ids: set[str] = set()
    ordered_groups: list[tuple[Any, ...]] = []
    grouped: dict[tuple[Any, ...], list[ScopedSavedOperationRequest]] = {}
    for req in requests:
        if type(req) is not ScopedSavedOperationRequest or type(req.scope_key) is not AuthorizedScopeSessionKey:
            raise PreparedSavedI03Error("T15 exact ScopedSavedOperationRequest required")
        if type(req.operation_id) is not str or not req.operation_id.strip() or req.operation_id in seen_op_ids:
            raise PreparedSavedI03Error(f"T15 duplicate or empty operation_id: {req.operation_id!r}")
        seen_op_ids.add(req.operation_id)
        gk = req.scope_key.compatibility_tuple()
        if gk not in grouped:
            ordered_groups.append(gk)
            grouped[gk] = []
        grouped[gk].append(req)

    if strict_single_group and len(ordered_groups) > 1:
        raise PreparedSavedI03Error("T15_SCOPE_DRIFT_REFUSED_UNDER_STRICT_SINGLE_GROUP")

    admissions_opened = 0
    reference_admissions_opened = 0
    prepared_sessions_built = 0
    actual_reads = 0
    results_by_op: dict[str, Any] = {}
    session_receipts: list[dict[str, Any]] = []
    reference_parity_checked = 0

    for gk in ordered_groups:
        if gk not in admission_factories_by_group:
            raise PreparedSavedI03Error("T15_MISSING_ADMISSION_FACTORY_FOR_SCOPE_GROUP")
        factory = admission_factories_by_group[gk]
        if not callable(factory):
            raise PreparedSavedI03Error("T15 admission factory must be callable")
        base_adm = factory()
        admissions_opened += 1
        if base_adm.release_ref != grouped[gk][0].scope_key.release_ref:
            raise PreparedSavedI03Error("T15_RELEASE_REF_MISMATCH_ON_ADMISSION")
        prep_adm = PreparedSavedC11Admission.from_verified_admission(base_adm)
        with prep_adm.prepared_i03() as sess:
            prepared_sessions_built += 1
            for req in grouped[gk]:
                if req.job_kind == "QUERY":
                    if req.query_ref is None or req.predicate_ref is None:
                        raise PreparedSavedI03Error("T15 QUERY requires query_ref and predicate_ref")
                    res = sess.execute_i03(query_ref=req.query_ref, predicate_ref=req.predicate_ref)
                    actual_reads += 1
                    if verify_against_single_query_reference:
                        ref_adm = factory()
                        reference_admissions_opened += 1
                        single_res = ref_adm.execute_i03(query_ref=req.query_ref, predicate_ref=req.predicate_ref)
                        if [f.ref for f in res.facts] != [f.ref for f in single_res.facts]:
                            raise PreparedSavedI03Error(f"T15_SHARED_VS_SINGLE_PARITY_DRIFT:{req.operation_id}")
                        reference_parity_checked += 1
                elif req.job_kind == "DISCOVERY":
                    if req.discovery_authority_ref is None:
                        raise PreparedSavedI03Error("T15 DISCOVERY requires discovery_authority_ref")
                    res = sess.execute_i05(discovery_authority_ref=req.discovery_authority_ref)
                    actual_reads += 1
                    if verify_against_single_query_reference:
                        ref_adm = factory()
                        reference_admissions_opened += 1
                        single_res = ref_adm.execute_i05(discovery_authority_ref=req.discovery_authority_ref)
                        if res.evaluated_frontier_ref != single_res.evaluated_frontier_ref:
                            raise PreparedSavedI03Error(f"T15_SHARED_VS_SINGLE_I05_DRIFT:{req.operation_id}")
                        reference_parity_checked += 1
                else:
                    raise PreparedSavedI03Error(f"T15 unsupported job_kind: {req.job_kind!r}")
                results_by_op[req.operation_id] = res
            session_receipts.append({
                "access_mode": grouped[gk][0].scope_key.access_mode,
                "receipt": sess.receipt().as_dict(),
            })

    return {
        "schema": SCOPED_SESSION_REUSE_SCHEMA,
        "group_count": len(ordered_groups),
        "admissions_opened": admissions_opened,
        "reference_admissions_opened": reference_admissions_opened,
        "total_physical_admissions_opened": admissions_opened + reference_admissions_opened,
        "prepared_sessions_built": prepared_sessions_built,
        "actual_operation_reads": actual_reads,
        "reference_parity_checked": reference_parity_checked,
        "results_by_operation": results_by_op,
        "session_receipts": tuple(session_receipts),
    }

