"""S04 -> existing FF01 observed-joint first consumer, no second I03 query.

S04 owns the pre-Field-Forge full knowledge object. This adapter does NOT
query respondents or create another empirical store/estimator. It verifies
the original selected I03 execution against S04 before consuming S04's
already-produced joint cells. The original I03 fact is required because an
untrusted client can otherwise rehash a counterfeit S04 payload; a digest
alone does not issue SOURCE/CURRENT or scientific authority.

The result is the EXISTING FF01ObservedJoint ABI, not a parallel FF engine.
A caller must carry its own original source/host/CURRENT grant as usual.
"""
from __future__ import annotations

from itertools import product
from typing import Any, Iterable

from rawlsing_next._pre553_query_common import QueryExecutionResult
from rawlsing_next.field_forge_generic_empirical_ingress import (
    ANTI_INFERENCES, BLOCKED_GRADE, FAMILY, FF01ObservedJoint, GRADE,
    FF01GenericIngressError, _domain, _permission_set,
)
from rawlsing_next.pre553_empirical_objects import (
    EmpiricalQuerySpec, ExactRef, canonical_json, canonicalize, exact_ref,
    semantic_hash,
)
from rawlsing_next.pre553_s04_observed_research import (
    S04ObservedKnowledge, receive_s04_i03_research,
)


class S04FF01SeamError(FF01GenericIngressError):
    """No valid exact S04-issued, I03-backed FF01 descriptive reception."""


def _same(material: dict[str, Any], key: str, value: Any) -> None:
    if canonical_json(material.get(key)) != canonical_json(value):
        raise S04FF01SeamError("S04/FF01 source identity mismatch: " + key)


def receive_ff01_from_s04(
    *,
    knowledge: S04ObservedKnowledge,
    query: EmpiricalQuerySpec,
    execution: QueryExecutionResult,
    conditioner_index: int,
    producer_permission_ceiling: Iterable[str],
    relation_permission_ceiling: Iterable[str] | None = None,
) -> FF01ObservedJoint:
    """Value-consuming edge: one original I03 execution, S04, then FF01.

    Do NOT accept a self-rehashed S04 object alone as authenticated source.
    Reconcile it with the retained original I03 query and fact WITHOUT running
    I03 again. FF01 cells below are read from S04, not from execution.facts.
    """
    if (type(knowledge) is not S04ObservedKnowledge
            or type(query) is not EmpiricalQuerySpec
            or type(execution) is not QueryExecutionResult):
        raise S04FF01SeamError("actual S04 knowledge and original I03 query/result required")
    authenticated = receive_s04_i03_research(query=query, execution=execution)
    if authenticated.ref != knowledge.ref:
        raise S04FF01SeamError("S04 knowledge not issued by retained exact I03 fact")
    material = knowledge.material()
    if (material.get("source_authenticity")
            != "I03_HASH_AND_ISSUER_INTERNAL_CLOSURE__ORIGINAL_SOURCE_RIGHTS_UNVERIFIED"):
        raise S04FF01SeamError("S04 source authority falsely promoted")
    if material.get("source_scope_mode") != "SINGLE_UNIVERSE" or material.get("measure_kind") != "RAW":
        raise S04FF01SeamError("S04 cannot promote pooled or weighted science")
    for key, value in (
        ("query_ref", query.ref.as_dict()),
        ("fact_ref", execution.facts[0].ref.as_dict()),
        ("release_ref", execution.release_refs[0].as_dict()),
        ("full_query_target_topology", canonicalize(query.target_arity_and_topology)),
        ("target_refs", [
            exact_ref(x, "selected I03 target").as_dict() for x in query.target_refs
        ]),
    ):
        _same(material, key, value)

    targets, domains, domain_identity = _domain(query)
    if len(targets) < 2:
        raise S04FF01SeamError("existing FF01 requires genuine multi-target joint")
    if type(conditioner_index) is not int or not 0 <= conditioner_index < len(targets):
        raise S04FF01SeamError("FF01 conditioner is not an exact source role")
    if material["target_arity"] != len(targets):
        raise S04FF01SeamError("target arity changed at S04/FF01 seam")
    _same(material, "target_domains", [list(d) for d in domains])
    producer_permissions = _permission_set(producer_permission_ceiling, "producer permissions")
    relation_permissions = _permission_set(
        producer_permissions if relation_permission_ceiling is None else relation_permission_ceiling,
        "relation permissions",
    )
    if not set(relation_permissions).issubset(set(producer_permissions)):
        raise S04FF01SeamError("consumer permissions widen producer permissions")
    supported = material["state"] == "SUPPORTED_SAMPLE_DESCRIPTIVE"
    if supported != (material["producer_typed_state"] == "SUPPORTED"):
        raise S04FF01SeamError("S04 negative state/positive source disagreement")
    if supported and material["native_fact_target_domain_identity"] != domain_identity:
        raise S04FF01SeamError("S04 selected joint domain identity differs from I03")
    eligible = material["raw_eligible_condition_denominator"]
    resolved = material["raw_fully_resolved_joint_n"]
    if any(type(x) is not int or x < 0 for x in (eligible, resolved)) or resolved > eligible:
        raise S04FF01SeamError("I03 risk/resolved count contradiction")
    if material["per_cell_respondent_membership"] != "NOT_IN_AGGREGATE_EMPIRICAL_FACT":
        raise S04FF01SeamError("S04 invented per-cell respondent provenance")
    m = {
        "family": FAMILY,
        "claim_grade": GRADE if supported else BLOCKED_GRADE,
        "producer_state": material["producer_typed_state"],
        "source_permission_grade": "CALLER_DECLARED__NOT_INDEPENDENTLY_ISSUED",
        "producer_permission_ceiling": list(producer_permissions),
        "relation_permission_ceiling": list(relation_permissions),
        "producer_query_ref": material["query_ref"],
        "producer_fact_ref": material["fact_ref"],
        "producer_replay_ref": material["replay_ref"],
        "release_ref": material["release_ref"],
        "universe_ref": material["universe_ref"],
        "risk_set_ref": material["risk_set_ref"],
        "measure_basis_ref": material["measure_basis_ref"],
        "condition_predicate_ref": material["predicate_ref"],
        "authority_snapshot_refs": material["authority_refs"],
        "source_provenance_refs": material["source_provenance_refs"],
        "target_refs": material["target_refs"],
        "target_domain_identity": domain_identity,
        "conditioner_index": conditioner_index,
        "conditioner_ref": targets[conditioner_index].as_dict(),
        "joint_order_semantics": material["joint_order_semantics"],
        "joint_arity": len(targets),
        "raw_eligible_condition_denominator": eligible,
        "raw_fully_resolved_joint_n": resolved,
        "held_observed_n_if_nonpositive": None if supported else resolved,
        "uncertainty_state": material["producer_uncertainty_state"],
        "zero_means": (
            "OBSERVED_ZERO_WITHIN_SUPPORTED_ASKED_RISK__NOT_IMPOSSIBLE"
            if supported else "NO_ZERO_INFERENCE_FROM_NONPOSITIVE_PRODUCER_STATE"
        ),
        "complete_cells": [],
        "conditioned_complete_case_support": [],
        "not_proven": [
            "PER_CELL_RESPONDENT_MEMBERSHIP_NOT_PRESENT_IN_AGGREGATE_FACT",
            "RECURSIVE_DISCOVERY_NOT_ISSUED_BY_THIS_CONSUMER",
            "POPULATION_WEIGHT_VARIANCE_NOT_ESTABLISHED",
            "FF02_OR_MATERIAL_POWER_NOT_ISSUED",
            "PREDICTOR_IMPORTANCE_ESTIMATOR_NOT_ISSUED",
            "N10E_V3_ACTOR_NOT_CONSUMED_HERE",
        ],
        "anti_inferences": list(ANTI_INFERENCES),
    }
    # Only a HELD S04 state with an authenticated unknown-member witness
    # gains this additional, restricted provenance. A supported receipt must
    # be byte-identical to the existing generic FF01 ABI: it has no such key,
    # not even a null-valued placeholder.
    if not supported and "source_unknown_condition_member_refs" in material:
        m["held_condition_membership_uncertainty"] = {
            # Caller-declared FF01 permissions do not release respondent IDs.
            # The S04 knowledge ref commits to the roster without exporting
            # either its members or a separately enumerable digest.
            "source_knowledge_ref": knowledge.ref.as_dict(),
            "roster_binding": "EXACT_S04_KNOWLEDGE_REF_ONLY__NO_EXPORTED_ROSTER_DIGEST",
            "unknown_member_n": len(material["source_unknown_condition_member_refs"]),
            "member_refs_exported": False,
            "known_true_denominator_n": material["source_known_true_denominator_n"],
            "eligible_risk_n": material["source_eligible_risk_n"],
            "state": "UNRESOLVED_CONDITION_MEMBERSHIP__NO_FULL_DISTRIBUTION",
        }
    if supported:
        if resolved <= 0:
            raise S04FF01SeamError("SUPPORTED source has no real joint")
        expected = {canonical_json(list(row)) for row in product(*domains)}
        found: dict[str, tuple[list[Any], int]] = {}
        for row in material["complete_cells"]:
            cell = canonicalize(row["cell"])
            key = canonical_json(cell)
            n = row["raw_count"]
            if (key not in expected or key in found or type(n) is not int or n < 0
                    or row["cell_state"] != (
                        "OBSERVED_POSITIVE" if n else "OBSERVED_ZERO_IN_SUPPORTED_RISK_SET"
                    )):
                raise S04FF01SeamError("altered S04 full joint cell/value/state")
            found[key] = (cell, n)
        if set(found) != expected or sum(n for _, n in found.values()) != resolved:
            raise S04FF01SeamError("S04 full joint no longer conserves original risk")
        m["respondent_extent_grade"] = (
            "INTERNALLY_CONSISTENT_I03_ENUMERATION__SOURCE_AUTHORITY_UNVERIFIED"
        )
        m["complete_cells"] = [
            {"cell": cell, "raw_support": n,
             "cell_state": "OBSERVED_POSITIVE" if n else "OBSERVED_ZERO_IN_SUPPORTED_RISK_SET"}
            for cell, n in (found[k] for k in sorted(found))
        ]
        for state in domains[conditioner_index]:
            selected = [
                {"remaining_state": [v for j, v in enumerate(cell) if j != conditioner_index],
                 "raw_support": n}
                for cell, n in found.values() if cell[conditioner_index] == state
            ]
            m["conditioned_complete_case_support"].append({
                "condition_value": state,
                "fully_resolved_condition_n": sum(x["raw_support"] for x in selected),
                "remaining_joint_cells": sorted(
                    selected, key=lambda x: canonical_json(x["remaining_state"])
                ),
            })
    elif material["complete_cells"] or (
        resolved > 0 and material["producer_typed_state"] not in (
            "LOW_SUPPORT", "UNCERTAINTY_UNQUANTIFIED", "UNRESOLVED"
        )
    ):
        raise S04FF01SeamError("held I03 evidence falsely promoted to observed joint")
    digest = semantic_hash(m)
    return FF01ObservedJoint(
        projection_json=canonical_json(m), content_hash=digest,
        object_id=f"urn:rawlsing:ff01:observed-joint:sha256:{digest}",
    )


__all__ = ["S04FF01SeamError", "receive_ff01_from_s04", "receive_s04_generalized_ff01", "receive_v551j_at_ff01"]

def receive_s04_generalized_ff01(
    *,
    workspace: Any,
    original_root_pin: ExactRef,
    expected_knowledge_ref: ExactRef,
    target_names: tuple[str, ...] | None = None,
    conditioner_indices: tuple[int, ...] = (0,),
    reverse_f2_receipt: Any | None = None,
    abstained_slices: tuple[str, ...] = (),
    producer_permission_ceiling: Iterable[str] = ("FF01_DESCRIPTIVE_SOURCEFREE",),
    relation_permission_ceiling: Iterable[str] | None = None,
    from_pairwise_hop_approximation: bool = False,
    aggregate_marginals_only: bool = False,
    claim_causal_mechanism: bool = False,
) -> Any:
    """Consume k-target direct joints (dense or sparse) and reverse F2 conditionals
    from a live S04GeneralJointWorkspace into FF01GeneralizedDescriptiveIngress
    with zero new I03 executions.
    """
    import math as _mathFF01
    from rawlsing_next.field_forge_generic_empirical_ingress import (
        receive_generalized_ff01_descriptive_ingress,
    )
    from rawlsing_next.pre553_s04_general_joint_algebra import (
        S04GeneralJointWorkspace,
        S04Projection,
    )
    if type(workspace) is not S04GeneralJointWorkspace:
        raise S04FF01SeamError("workspace must be a live S04GeneralJointWorkspace")
    workspace._check_current()
    if type(expected_knowledge_ref) is not ExactRef or workspace._knowledge.ref != expected_knowledge_ref:
        raise S04FF01SeamError("workspace knowledge ref does not match independently pinned S04 root")

    arity = len(workspace._domains)
    if target_names is None:
        axes = tuple(f"axis_{i}" for i in range(arity))
    else:
        if not isinstance(target_names, tuple) or len(target_names) != arity:
            raise S04FF01SeamError(f"target_names must be an exact {arity}-tuple matching workspace arity")
        axes = target_names
    total_cart = _mathFF01.prod(len(d) for d in workspace._domains)
    proj_ans = workspace.query(
        S04Projection(output_axes=tuple(range(arity)), conditions={}),
        sparse_output=(total_cart > 16384),
    )
    proj_mat = proj_ans.material()
    sup: dict[str, int] = {}
    empty: list[str] = []
    for row in proj_mat["complete_output_cells"]:
        ck = canonical_json(row["output_states"])
        cnt = int(row["raw_count"])
        if cnt > 0:
            sup[ck] = cnt
        else:
            empty.append(ck)

    null_slices: list[str] = []
    mode = "DIRECT_K_TARGET_JOINT"
    ev_ref = workspace._knowledge.ref
    if reverse_f2_receipt is not None:
        from rawlsing_next.pre553_s04_general_joint_algebra import (
            BIDIRECTIONAL_F2_CONTRACT,
            S04BidirectionalF2Receipt,
        )
        if type(reverse_f2_receipt) is not S04BidirectionalF2Receipt:
            raise S04FF01SeamError("reverse_f2_receipt must be an exact verified S04BidirectionalF2Receipt")
        f2_mat = reverse_f2_receipt.material()
        if f2_mat.get("contract") != BIDIRECTIONAL_F2_CONTRACT:
            raise S04FF01SeamError("reverse_f2_receipt must be a verified T25 bidirectional F2 receipt")
        if f2_mat.get("knowledge_ref") != workspace._knowledge.ref.as_dict():
            raise S04FF01SeamError("reverse_f2_receipt does not belong to pinned S04 workspace")
        mode = "REVERSE_CONDITIONAL_F2"
        ev_ref = reverse_f2_receipt.ref
        for sinfo in f2_mat.get("reverse_right_given_left", ()):
            if isinstance(sinfo, dict) and sinfo.get("conditional_denominator_n") == 0:
                null_slices.append(canonical_json(sinfo.get("given_left_states")))

    return receive_generalized_ff01_descriptive_ingress(
        ingress_mode=mode,
        target_names=axes,
        conditioner_indices=conditioner_indices,
        supported_cells=sup,
        observed_empty_cells=tuple(empty),
        explicit_null_slices=tuple(null_slices),
        abstained_slices=abstained_slices,
        original_root_pin=original_root_pin,
        source_evidence_ref=ev_ref,
        producer_permission_ceiling=producer_permission_ceiling,
        relation_permission_ceiling=relation_permission_ceiling,
        from_pairwise_hop_approximation=from_pairwise_hop_approximation,
        aggregate_marginals_only=aggregate_marginals_only,
        claim_causal_mechanism=claim_causal_mechanism,
    )


def receive_v551j_at_ff01(
    *,
    v551j_packet: Any,
    original_root_pin: ExactRef,
    conditioner_indices: tuple[int, ...] = (0,),
    producer_permission_ceiling: Iterable[str] = ("FF01_DESCRIPTIVE_SOURCEFREE",),
) -> Any:
    from rawlsing_next.field_forge_generic_empirical_ingress import (
        receive_generalized_ff01_descriptive_ingress,
    )
    from rawlsing_next.pre553_s04_i05_reception import V551JJointPacket
    if type(v551j_packet) is not V551JJointPacket:
        raise S04FF01SeamError("v551j_packet must be a V551JJointPacket")
    mat = v551j_packet.material()
    if mat.get("certification_grade") != "CERTIFIED_ALLOW" or not mat.get("positive_authority_granted"):
        raise S04FF01SeamError("REVIEW_ONLY V551J packet cannot be consumed as positive FF01 authority")
    targets = tuple(c["component_id"] for c in mat["ordered_components"])
    sup = {k: int(v) for k, v in mat["aggregate_cell_counts"].items() if int(v) > 0}
    empty = tuple(k for k, v in mat["aggregate_cell_counts"].items() if int(v) == 0)
    return receive_generalized_ff01_descriptive_ingress(
        ingress_mode="DIRECT_K_TARGET_JOINT",
        target_names=targets,
        conditioner_indices=conditioner_indices,
        supported_cells=sup,
        observed_empty_cells=empty,
        explicit_null_slices=(),
        abstained_slices=(),
        original_root_pin=original_root_pin,
        source_evidence_ref=v551j_packet.ref,
        producer_permission_ceiling=producer_permission_ceiling,
    )

