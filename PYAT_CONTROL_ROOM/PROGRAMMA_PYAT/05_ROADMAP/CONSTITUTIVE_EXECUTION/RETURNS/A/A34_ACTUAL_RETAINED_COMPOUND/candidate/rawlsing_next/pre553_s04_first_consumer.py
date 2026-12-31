"""Single I03 execution -> reusable S04 -> optional existing FF01 first consumer.

The *new intended path* consumes S04 rather than independently calculating
FF01 from I03. The accepted direct FF01 compatibility function remains
untouched. No second native I03, respondent corpus, scientific rank or actor.
"""
from __future__ import annotations

from dataclasses import dataclass
from json import loads
from typing import Any, Iterable, Sequence

from rawlsing_next._pre553_query_common import QueryExecutionResult
from rawlsing_next.pre553_empirical_objects import (
    EmpiricalPredicate, EmpiricalQuerySpec, ExactRef, canonical_json,
    semantic_hash,
)
from rawlsing_next.pre553_empirical_query import execute_empirical_query
from rawlsing_next.pre553_s04_ff01_consumer import receive_ff01_from_s04
from rawlsing_next.pre553_s04_observed_research import (
    S04ObservedKnowledge, receive_s04_i03_research,
)
from rawlsing_next.pre553_s04_research_batch import (
    S04BatchReceipt, S04ContextRequest, run_s04_context_batch,
)
from rawlsing_next.field_forge_generic_empirical_ingress import FF01ObservedJoint

CONTRACT = "S04_SINGLE_I03_FIRST_CONSUMER@1.0.0"
GRADE = "EXACT_SOURCEFREE_OBSERVED_FIRST_CONSUMER__NO_NEW_SOURCE_RIGHTS"


class S04OnePassError(ValueError):
    """A research or consumer boundary is incomplete or falsely promoted."""


@dataclass(frozen=True)
class S04OnePassReceipt:
    payload_json: str
    digest: str

    def __post_init__(self) -> None:
        content = loads(self.payload_json)
        if (type(content) is not dict or content.get("contract") != CONTRACT
                or canonical_json(content) != self.payload_json
                or semantic_hash(content) != self.digest):
            raise S04OnePassError("one-pass S04 receipt is not exact hash-valid")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(CONTRACT, f"urn:rawlsing:s04:first-consumer:sha256:{self.digest}", self.digest)

    def material(self) -> dict[str, Any]:
        return loads(self.payload_json)


@dataclass(frozen=True)
class S04OnePassResult:
    execution: QueryExecutionResult
    knowledge: S04ObservedKnowledge
    ff01: FF01ObservedJoint | None
    batch: S04BatchReceipt | None
    receipt: S04OnePassReceipt


def receive_s04_first_consumer(
    *,
    query: EmpiricalQuerySpec,
    execution: QueryExecutionResult,
    conditioner_index: int | None = None,
    producer_permission_ceiling: tuple[str, ...] = ("FF01_DESCRIPTIVE_SOURCEFREE",),
    context_requests: Sequence[S04ContextRequest] = (),
) -> S04OnePassResult:
    """One *existing* original I03 aggregate, S04 then consumer.

    Unary native I03 is lawful S04/F1 even though there is no k>=2 FF01
    relation to issue. To create FF01, select an actual conditioner index.
    """
    if type(query) is not EmpiricalQuerySpec or type(execution) is not QueryExecutionResult:
        raise S04OnePassError("original exact native I03 query and result required")
    knowledge = receive_s04_i03_research(query=query, execution=execution)
    downstream = None
    if conditioner_index is not None:
        downstream = receive_ff01_from_s04(
            knowledge=knowledge, query=query, execution=execution,
            conditioner_index=conditioner_index,
            producer_permission_ceiling=producer_permission_ceiling,
        )
    batch = None
    if context_requests:
        batch, _ = run_s04_context_batch(
            knowledge=knowledge, requests=context_requests,
        )
    if downstream is not None and batch is not None:
        consumer_status = "S04_TO_FF01_WITH_CONTEXT_BATCH"
    elif downstream is not None:
        consumer_status = "S04_TO_FF01_FIRST_CONSUMER"
    elif batch is not None:
        consumer_status = "S04_CONTEXT_BATCH_ONLY"
    else:
        # S04 itself is a valid unary F1 product without mandatory FF01.
        consumer_status = "UPSTREAM_S04_ONLY"
    material = knowledge.material()
    payload = {
        "contract": CONTRACT,
        "grade": GRADE,
        "consumer_status": consumer_status,
        "producer_operation": "ONE_PREEXISTING_I03_RESULT__NO_ADDITIONAL_QUERY",
        "source_query_ref": query.ref.as_dict(),
        "source_fact_ref": execution.facts[0].ref.as_dict(),
        "source_release_ref": material["release_ref"],
        "source_risk_set_ref": material["risk_set_ref"],
        "s04_knowledge_ref": knowledge.ref.as_dict(),
        "s04_typed_state": material["state"],
        "ff01_consumer_ref": downstream.ref.as_dict() if downstream else None,
        "batch_research_ref": batch.ref.as_dict() if batch else None,
        "FF02_structural_authority": None,
        "population_rank_or_uncertainty": None,
        "N10E_actor_authority": None,
        "not_issued": [
            "SOURCEFREE_ORIGINAL_SOURCE_USE_NOT_REVALIDATED_HERE",
            "S05_LEARNED_PUBLICATION_INDEPENDENT",
            "SCIENTIFIC_DETERMINICITY_RANK_AND_ADAPTIVE_MINORITY_METHOD_HELD",
            "NO_REPEATED_I03_OR_C11_READ_IN_THIS_ADAPTER",
        ],
    }
    receipt = S04OnePassReceipt(canonical_json(payload), semantic_hash(payload))
    return S04OnePassResult(execution, knowledge, downstream, batch, receipt)


def execute_s04_first_consumer_once(
    *,
    repository: Any,
    query: EmpiricalQuerySpec,
    predicate: EmpiricalPredicate,
    authority_registry: Any,
    release_refs: Iterable[ExactRef],
    conditioner_index: int | None = None,
    producer_permission_ceiling: tuple[str, ...] = ("FF01_DESCRIPTIVE_SOURCEFREE",),
    context_requests: Sequence[S04ContextRequest] = (),
) -> S04OnePassResult:
    """Call THE EXISTING I03 owner exactly once, then replay no source."""
    if type(query) is not EmpiricalQuerySpec or type(predicate) is not EmpiricalPredicate:
        raise S04OnePassError("exact C11 query/predicate required")
    original = execute_empirical_query(
        repository=repository, query=query, predicate=predicate,
        authority_registry=authority_registry, release_refs=tuple(release_refs),
    )
    return receive_s04_first_consumer(
        query=query, execution=original, conditioner_index=conditioner_index,
        producer_permission_ceiling=producer_permission_ceiling,
        context_requests=context_requests,
    )


def derive_first_consumer_e0_incidence(
    *,
    query: EmpiricalQuerySpec,
    execution: QueryExecutionResult,
    declared_substantive_menu: Sequence[Any],
    scope_grain: str,
    country_or_partition_id: str | None = None,
    strata_label: str = "UNSTRATIFIED",
    occurrence_id: str = "OCCURRENCE_1",
    administration_status: str = "ADMINISTERED",
    inapplicable_excluded_n: int = 0,
    unasked_filtered_n: int = 0,
    multiple_mentions_cells: Sequence[Any] = (),
):
    """Canonical first-consumer entrance to T24 E0 typed incidence & F1 recomputation."""
    from rawlsing_next.pre553_s04_observed_research import derive_e0_f1_typed_incidence
    return derive_e0_f1_typed_incidence(
        query=query,
        execution=execution,
        declared_substantive_menu=declared_substantive_menu,
        scope_grain=scope_grain,
        country_or_partition_id=country_or_partition_id,
        strata_label=strata_label,
        occurrence_id=occurrence_id,
        administration_status=administration_status,
        inapplicable_excluded_n=inapplicable_excluded_n,
        unasked_filtered_n=unasked_filtered_n,
        multiple_mentions_cells=multiple_mentions_cells,
    )


__all__ = [
    "CONTRACT", "S04OnePassError", "S04OnePassReceipt", "S04OnePassResult",
    "receive_s04_first_consumer", "execute_s04_first_consumer_once",
    "derive_first_consumer_e0_incidence",
    "V551_DIRECT_ATOM_CONTRACT",
    "F03DirectionalAtomSeal",
    "V551DirectAtomPacket",
    "publish_v551_direct_signed_atoms",
]

# ===========================================================================
# Order 8 / T30: V551 Direct Signed Relation Atoms & Explicit Aux Conditional Socket
# ===========================================================================

import json as _jsonT30
from typing import Mapping as _MappingT30, Sequence as _SequenceT30

V551_DIRECT_ATOM_CONTRACT = "S04_T30_V551_DIRECT_SIGNED_ATOMS@1.0.0"
VALID_F03_DIRECTIONS = frozenset({"POSITIVE_ALIGNED", "NEGATIVE_OPPOSED", "NEUTRAL_UNSIGNED"})


def _req_clean_str_t30(val: object, label: str) -> str:
    if type(val) is not str or not val or val != val.strip():
        raise S04OnePassError(f"{label} must be a non-empty unpadded str")
    return val


@dataclass(frozen=True)
class F03DirectionalAtomSeal:
    atom_id: str
    f03_six_coordinates: tuple[str, str, str, str, str, str]
    direction_polarity: str
    authority_ref: ExactRef

    def __post_init__(self) -> None:
        _req_clean_str_t30(self.atom_id, "atom_id")
        if (
            not isinstance(self.f03_six_coordinates, tuple)
            or len(self.f03_six_coordinates) != 6
        ):
            raise S04OnePassError("f03_six_coordinates must be an exact 6-tuple of strings")
        for idx, c in enumerate(self.f03_six_coordinates):
            _req_clean_str_t30(c, f"f03_six_coordinates[{idx}]")
        if self.direction_polarity not in VALID_F03_DIRECTIONS:
            raise S04OnePassError(f"direction_polarity must be in {sorted(VALID_F03_DIRECTIONS)}")
        if type(self.authority_ref) is not ExactRef:
            raise S04OnePassError("authority_ref must be an ExactRef")

    def as_dict(self) -> dict[str, Any]:
        return {
            "atom_id": self.atom_id,
            "f03_six_coordinates": list(self.f03_six_coordinates),
            "direction_polarity": self.direction_polarity,
            "authority_ref": self.authority_ref.as_dict(),
        }


@dataclass(frozen=True)
class V551DirectAtomPacket:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        doc = _jsonT30.loads(self.payload_json)
        if (
            type(doc) is not dict
            or doc.get("contract") != V551_DIRECT_ATOM_CONTRACT
            or canonical_json(doc) != self.payload_json
            or semantic_hash(doc) != self.content_hash
        ):
            raise S04OnePassError("V551DirectAtomPacket identity mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            V551_DIRECT_ATOM_CONTRACT,
            f"urn:rawlsing:s04:v551-atoms:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return _jsonT30.loads(self.payload_json)


def publish_v551_direct_signed_atoms(
    *,
    e0_incidence_receipt: Any,
    f03_directional_seals: _SequenceT30[F03DirectionalAtomSeal],
    cell_support_counts: _MappingT30[str, int],
    excluded_audit_reasons: _MappingT30[str, str],
    demand_conditional_socket: bool = False,
    aux_conditional_f2_receipt: Any | None = None,
    consumer_socket_demand_ref: ExactRef | None = None,
    claim_causal_elevation: bool = False,
) -> V551DirectAtomPacket:
    """Publish F03-authorized V551 signed relation atoms and an explicit opt-in auxiliary
    conditional socket ONLY when demanded by an explicit consumer ref.
    """
    if type(demand_conditional_socket) is not bool or type(claim_causal_elevation) is not bool:
        raise S04OnePassError("demand_conditional_socket and claim_causal_elevation must be exact bools")
    if claim_causal_elevation:
        raise S04OnePassError("V551 empirical relation atoms cannot be elevated to causal claims")
    if getattr(e0_incidence_receipt, "is_derived_cloud_summary", False):
        raise S04OnePassError("G3A:CROSS:003: derived V550 attitude cloud cannot mint V551 atoms")
    from rawlsing_next.pre553_s04_observed_research import (
        E0_INCIDENCE_CONTRACT,
        S04TypedIncidenceReceipt,
    )
    if type(e0_incidence_receipt) is not S04TypedIncidenceReceipt:
        raise S04OnePassError("e0_incidence_receipt must be an exact verified S04TypedIncidenceReceipt")
    e0_mat = e0_incidence_receipt.material()
    if e0_mat.get("contract") != E0_INCIDENCE_CONTRACT:
        raise S04OnePassError(f"e0_incidence_receipt must carry {E0_INCIDENCE_CONTRACT} contract")

    if not isinstance(f03_directional_seals, (tuple, list)) or not f03_directional_seals:
        raise S04OnePassError("f03_directional_seals must be non-empty")
    seals_by_id: dict[str, F03DirectionalAtomSeal] = {}
    seen_six_keys: set[tuple[str, ...]] = set()
    for s in f03_directional_seals:
        if type(s) is not F03DirectionalAtomSeal:
            raise S04OnePassError("all seals must be F03DirectionalAtomSeal instances")
        if s.atom_id in seals_by_id:
            raise S04OnePassError(f"duplicate atom_id {s.atom_id!r} in f03_directional_seals")
        if s.f03_six_coordinates in seen_six_keys:
            raise S04OnePassError(f"duplicate f03_six_coordinates {s.f03_six_coordinates!r} across distinct F03 seals")
        seen_six_keys.add(s.f03_six_coordinates)
        seals_by_id[s.atom_id] = s

    if not isinstance(cell_support_counts, _MappingT30) or not cell_support_counts:
        raise S04OnePassError("cell_support_counts tensor must be non-empty")
    clean_cells: dict[str, int] = {}
    for k, v in cell_support_counts.items():
        ck = _req_clean_str_t30(k, "cell_key")
        if ck not in seals_by_id:
            raise S04OnePassError(f"missing F03 directional seal for atom {ck!r}")
        if type(v) is not int or v < 0:
            raise S04OnePassError(f"cell_support_counts[{ck!r}] must be a non-negative exact int")
        clean_cells[ck] = v
    if set(seals_by_id) != set(clean_cells):
        raise S04OnePassError("F03 directional seal set must match cell_support_counts keys 1-to-1")
    if e0_mat.get("administration_status") == "NOT_ADMINISTERED" and any(v > 0 for v in clean_cells.values()):
        raise S04OnePassError("NOT_ADMINISTERED E0 incidence receipt cannot mint positive V551 atom support")

    if not isinstance(excluded_audit_reasons, _MappingT30):
        raise S04OnePassError("excluded_audit_reasons must be a mapping")
    clean_excl = {
        _req_clean_str_t30(k, "excluded_id"): _req_clean_str_t30(v, "excluded_reason")
        for k, v in sorted(excluded_audit_reasons.items())
    }

    if not demand_conditional_socket:
        if aux_conditional_f2_receipt is not None or consumer_socket_demand_ref is not None:
            raise S04OnePassError("undemanded auxiliary conditional socket payload must not be attached")
        socket_block = None
    else:
        if aux_conditional_f2_receipt is None or type(consumer_socket_demand_ref) is not ExactRef:
            raise S04OnePassError(
                "demanded auxiliary conditional socket requires verified F2 receipt and consumer_socket_demand_ref"
            )
        from rawlsing_next.pre553_s04_general_joint_algebra import (
            BIDIRECTIONAL_F2_CONTRACT,
            S04BidirectionalF2Receipt,
        )
        if type(aux_conditional_f2_receipt) is not S04BidirectionalF2Receipt:
            raise S04OnePassError("aux_conditional_f2_receipt must be an exact verified S04BidirectionalF2Receipt")
        f2_mat = aux_conditional_f2_receipt.material()
        if f2_mat.get("contract") != BIDIRECTIONAL_F2_CONTRACT:
            raise S04OnePassError("aux_conditional_f2_receipt must be a verified T25 bidirectional F2 receipt")
        e0_dist = e0_mat.get("asked_eligible_raw_distribution_v1")
        if (
            isinstance(e0_dist, _MappingT30)
            and e0_dist.get("risk_set_ref") is not None
            and f2_mat.get("source_risk_set_ref") is not None
            and canonical_json(e0_dist["risk_set_ref"]) != canonical_json(f2_mat["source_risk_set_ref"])
        ):
            raise S04OnePassError(
                "aux_conditional_f2_receipt source_risk_set_ref does not match e0_incidence_receipt risk_set_ref"
            )
        socket_block = {
            "demanded": True,
            "aux_socket_credit": True,
            "consumer_socket_demand_ref": consumer_socket_demand_ref.as_dict(),
            "f2_conditional_ref": aux_conditional_f2_receipt.ref.as_dict(),
            "forward_conditioning_slices": f2_mat.get("forward_left_given_right"),
        }

    payload = {
        "contract": V551_DIRECT_ATOM_CONTRACT,
        "e0_incidence_ref": e0_incidence_receipt.ref.as_dict(),
        "denominators_from_e0": {
            "raw_n": e0_mat.get("totals", e0_mat).get("raw_frame_total_n", e0_mat.get("raw_total_n", 0)),
            "eligible_n": e0_mat.get("totals", e0_mat)["eligible_n"],
            "asked_n": e0_mat.get("totals", e0_mat)["asked_n"],
            "answered_n": e0_mat.get("totals", e0_mat)["answered_substantive_n"],
        },
        "directional_seals": [seals_by_id[k].as_dict() for k in sorted(seals_by_id)],
        "cell_support_counts": dict(sorted(clean_cells.items())),
        "excluded_audit_reasons": clean_excl,
        "demand_conditional_socket": demand_conditional_socket,
        "aux_socket_credit": bool(demand_conditional_socket),
        "aux_conditional_socket": socket_block,
        "causal_elevation_granted": False,
    }
    return V551DirectAtomPacket(canonical_json(payload), semantic_hash(payload))

