"""Experimental one-prepared-session native cold I03 work, NOT an I03 engine.

The default accepted CarrierNeutralResearchExecutor.execute_i03 opens and
tears down DirectEstateI03Session for EACH query. That means rebuilding an
O(events) verified SQLite postings index per invocation. This additive,
sourcefree-only adapter shares ONE already-verified native cold session across
1..100 DISTINCT, original-catalog-issued I03 operations. Every operation is
still evaluated by the unchanged original execute_empirical_query kernel.

It does NOT persist or weaken the index, skip source/current/hash checks,
group risk sets across queries, construct a second C11, infer scientific
rankings, issue source rights, or claim the 100k/high-width resource court.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

from rawlsing_next._pre553_query_common import QueryExecutionResult
from rawlsing_next.pre553_carrier_execution import (
    CarrierNeutralResearchExecutor, CarrierExecutionBindingError,
)
from rawlsing_next.pre553_direct_estate_i03 import DirectEstateI03Session
from rawlsing_next.pre553_empirical_objects import ExactRef, exact_ref
from rawlsing_next.pre553_empirical_query import execute_empirical_query
from rawlsing_next.pre553_source_direct_parquet_estate import VerifiedDirectEstate

MAX_DISTINCT = 100
GRADE = "SOURCEFREE_SINGLE_PREPARED_I03_SESSION__NO_GROUPED_OR_SOURCE_GRANT"


class ColdI03BatchError(ValueError):
    """Batch does not conserve existing owner query, source or session law."""


@dataclass(frozen=True)
class ColdI03Operation:
    query_ref: ExactRef
    predicate_ref: ExactRef


@dataclass(frozen=True)
class ColdI03BatchResult:
    results: tuple[QueryExecutionResult, ...]
    source_release_ref: ExactRef
    query_refs: tuple[ExactRef, ...]
    prepared_session_count: int
    claim_grade: str


def execute_distinct_native_cold_i03(
    *, executor: CarrierNeutralResearchExecutor,
    operations: Sequence[ColdI03Operation],
) -> ColdI03BatchResult:
    """Execute distinct catalog-selected genuine I03 operations in ONE session.

    All preflight issuer/predicate/query binding runs BEFORE opening the
    expensive cold index. CURRENT is checked both before and after every
    I03 execution; existing native per-respondent/material read guards remain.
    On any exception no partial batch result is returned and context closes.
    """
    if type(executor) is not CarrierNeutralResearchExecutor:
        raise ColdI03BatchError("exact existing carrier executor required")
    if type(executor.repository) is not VerifiedDirectEstate:
        raise ColdI03BatchError("only independently pinned native cold estate supported")
    if isinstance(operations, (str, bytes)) or not isinstance(operations, (list, tuple)):
        raise ColdI03BatchError("finite ordered original operation list required")
    if not 1 <= len(operations) <= MAX_DISTINCT:
        raise ColdI03BatchError("1..100 original selected distinct queries required")
    if len(executor.release_refs) != 1:
        raise ColdI03BatchError("native saved source must be a single exact release")

    source = executor.repository
    source._live()
    selected = []
    seen: set[str] = set()
    for item in operations:
        if (type(item) is not ColdI03Operation
                or type(item.query_ref) is not ExactRef
                or type(item.predicate_ref) is not ExactRef):
            raise ColdI03BatchError("exact typed query/predicate references required")
        query = executor.runtime_catalog.resolve_query_exact(item.query_ref)
        predicate = executor.runtime_catalog.resolve_predicate_exact(item.predicate_ref)
        if exact_ref(query.condition_predicate_ref, "I03 query condition") != predicate.ref:
            raise ColdI03BatchError("original query/predicate binding differs")
        if query.ref.key in seen:
            raise ColdI03BatchError("duplicate query cannot impersonate distinct operations")
        seen.add(query.ref.key)
        selected.append((query, predicate))
    source._live()

    results: list[QueryExecutionResult] = []
    # Unlike CarrierNeutralResearchExecutor.execute_i03, create the SAME
    # original physical scoped index exactly once for the complete batch.
    with DirectEstateI03Session(source) as native_session:
        for query, predicate in selected:
            source._live()
            actual = execute_empirical_query(
                repository=native_session,
                query=query,
                predicate=predicate,
                authority_registry=executor.runtime_catalog.authority_registry,
                release_refs=executor.release_refs,
            )
            source._live()
            if (type(actual) is not QueryExecutionResult
                    or actual.query_ref != query.ref
                    or actual.release_refs != executor.release_refs
                    or actual.source_scope_mode != "SINGLE_UNIVERSE"):
                raise ColdI03BatchError("original I03 changed query/source/operation scope")
            results.append(actual)
    source._live()
    return ColdI03BatchResult(
        results=tuple(results),
        source_release_ref=executor.release_refs[0],
        query_refs=tuple(q.ref for q, _ in selected),
        prepared_session_count=1,
        claim_grade=GRADE,
    )


__all__ = [
    "MAX_DISTINCT", "GRADE", "ColdI03BatchError", "ColdI03Operation",
    "ColdI03BatchResult", "execute_distinct_native_cold_i03",
]


# ===========================================================================
# Order 12 (R24) T17 — Single-Host 1/10/100 Distinct Operations & Cold Control Parity
# ===========================================================================
from collections.abc import Mapping as _T17BMapping, Sequence as _T17BSequence
import hashlib as _t17b_hl
import json as _t17b_json

SIX_GIB_RSS_CAP_BYTES: int = 6 * (1024 ** 3)
REQUIRED_DISTINCT_TIERS: tuple[int, int, int] = (1, 10, 100)


@dataclass(frozen=True)
class SingleHostOperatingCostSample:
    tier_operation_count: int
    distinct_query_keys: tuple[str, ...]
    batch_answers_digest: str
    independent_cold_control_digest: str
    cache_state: str
    physical_read_count: int
    elapsed_ns: int
    cpu_ns: int
    synchronized_tree_rss_bytes: int

    def __post_init__(self) -> None:
        if type(self.tier_operation_count) is not int or self.tier_operation_count not in REQUIRED_DISTINCT_TIERS:
            raise ColdI03BatchError(f"T17 tier_operation_count must be in (1, 10, 100), got {self.tier_operation_count!r}")
        if isinstance(self.distinct_query_keys, (str, bytes)) or not isinstance(self.distinct_query_keys, _T17BSequence):
            raise ColdI03BatchError("T17 distinct_query_keys must be non-str Sequence")
        qks = tuple(self.distinct_query_keys)
        if any(type(k) is not str or not k.strip() or k != k.strip() for k in qks):
            raise ColdI03BatchError("T17 distinct_query_keys must be trimmed non-empty strings")
        if len(qks) != self.tier_operation_count or len(set(qks)) != self.tier_operation_count:
            raise ColdI03BatchError("T17 repeated identical query cannot impersonate distinct operations")
        object.__setattr__(self, "distinct_query_keys", qks)
        for h_lbl, h_val in (
            ("batch_answers_digest", self.batch_answers_digest),
            ("independent_cold_control_digest", self.independent_cold_control_digest),
        ):
            if type(h_val) is not str or len(h_val) != 64 or any(c not in "0123456789abcdef" for c in h_val):
                raise ColdI03BatchError(f"T17 {h_lbl} must be lowercase hex64")
        if self.batch_answers_digest != self.independent_cold_control_digest:
            raise ColdI03BatchError("T17 batch answer diverged from independent cold control")
        if self.cache_state not in ("COLD_UNWARMED", "WARM_REOPEN"):
            raise ColdI03BatchError(f"T17 invalid cache_state {self.cache_state!r}")
        for iname, ival, min_v in (
            ("physical_read_count", self.physical_read_count, 1),
            ("elapsed_ns", self.elapsed_ns, 1),
            ("cpu_ns", self.cpu_ns, 0),
            ("synchronized_tree_rss_bytes", self.synchronized_tree_rss_bytes, 1),
        ):
            if type(ival) is not int or ival < min_v:
                raise ColdI03BatchError(f"T17 {iname} must be strict int >= {min_v}")


def verify_distinct_cold_vs_independent_control_parity(
    *,
    tier_samples: _T17BSequence[SingleHostOperatingCostSample],
    cold_cache_prewarmed: bool = False,
    child_processes_included_in_rss: bool = True,
) -> dict[str, Any]:
    """T17: Verify 1/10/100 distinct-operation samples match independent cold controls with unprewarmed cold cache and synchronized child RSS."""
    for b_lbl, b_val in (
        ("cold_cache_prewarmed", cold_cache_prewarmed),
        ("child_processes_included_in_rss", child_processes_included_in_rss),
    ):
        if type(b_val) is not bool:
            raise ColdI03BatchError(f"T17 {b_lbl} must be strict bool")
    if cold_cache_prewarmed:
        raise ColdI03BatchError("T17_PREWARMED_COLD_RUN_FORBIDDEN")
    if not child_processes_included_in_rss:
        raise ColdI03BatchError("T17_OMITTED_CHILD_PROCESS_RSS_FORBIDDEN")
    if isinstance(tier_samples, (str, bytes)) or not isinstance(tier_samples, _T17BSequence):
        raise ColdI03BatchError("T17 tier_samples must be Sequence")
    tup = tuple(tier_samples)
    if any(type(s) is not SingleHostOperatingCostSample for s in tup):
        raise ColdI03BatchError("T17 tier_samples must contain SingleHostOperatingCostSample items")
    by_tier = {s.tier_operation_count: s for s in tup}
    if tuple(sorted(by_tier.keys())) != REQUIRED_DISTINCT_TIERS or len(tup) != 3:
        raise ColdI03BatchError("T17 requires exact 1, 10, and 100 distinct-operation samples")
    for t_k, smp in by_tier.items():
        if smp.cache_state != "COLD_UNWARMED":
            raise ColdI03BatchError(f"T17 tier {t_k} cold benchmark cannot use WARM_REOPEN cache_state")

    keys = [key for smp in tup for key in smp.distinct_query_keys]
    if len(keys) != len(set(keys)):
        raise ColdI03BatchError("T17 distinct operation reused across cold tiers")
    if any(s.physical_read_count < s.tier_operation_count for s in tup):
        raise ColdI03BatchError("T17 missing physical reads for the distinct cold operations")
    peak_rss = max(s.synchronized_tree_rss_bytes for s in tup)
    within_6gib = peak_rss <= SIX_GIB_RSS_CAP_BYTES
    summary = {
        "tiers_verified": [1, 10, 100],
        "peak_synchronized_tree_rss_bytes": peak_rss,
        "within_6gib_rss_cap": within_6gib,
        "all_independent_cold_controls_matched": True,
        "observations_by_tier": {
            str(t): {
                "query_keys": list(by_tier[t].distinct_query_keys),
                "batch_answers": by_tier[t].batch_answers_digest,
                "independent_answers": by_tier[t].independent_cold_control_digest,
                "cache_state": by_tier[t].cache_state,
                "cpu_ns": by_tier[t].cpu_ns,
                "tree_rss_bytes": by_tier[t].synchronized_tree_rss_bytes,
            } for t in REQUIRED_DISTINCT_TIERS
        },
        "physical_reads_by_tier": {str(t): by_tier[t].physical_read_count for t in REQUIRED_DISTINCT_TIERS},
        "elapsed_ns_by_tier": {str(t): by_tier[t].elapsed_ns for t in REQUIRED_DISTINCT_TIERS},
    }
    summary["parity_digest"] = _t17b_hl.sha256(
        _t17b_json.dumps(summary, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    ).hexdigest()
    return summary

__all__ = list(__all__) + [
    "SIX_GIB_RSS_CAP_BYTES",
    "REQUIRED_DISTINCT_TIERS",
    "SingleHostOperatingCostSample",
    "verify_distinct_cold_vs_independent_control_parity",
]
