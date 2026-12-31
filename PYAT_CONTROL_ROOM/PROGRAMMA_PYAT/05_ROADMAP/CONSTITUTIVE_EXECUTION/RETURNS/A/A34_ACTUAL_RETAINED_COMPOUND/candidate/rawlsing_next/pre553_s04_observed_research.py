"""S04 scientific-descriptive research layer BEFORE Field Forge.

Consumes exact I03-owned EmpiricalFact/QueryExecutionResult; never decodes
source, writes C11, invokes an alternative query engine, invents a ranking
estimator, asserts survey representativeness, or creates a Field Forge object.

Each supported product conserves one original full respondent-coherent joint
and lets many conditional research questions be asked from *that same* joint.
This is a sample-descriptive research projection, not scientific authority.
S04's method owner must still issue a valid estimand/rank/uncertainty/search
policy for comparative determinicity or population claims.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from json import loads
from math import prod
from typing import Any, Mapping, Sequence

from rawlsing_next.pre553_interpretation_qualification import (
    InterpretationQualificationError, refuse_positive_uninterpreted_support,
)
from rawlsing_next.pre553_asked_eligible_raw_distribution import (
    AskedEligibleDistributionError,
    POLICY as ASKED_ELIGIBLE_POLICY,
    PROFILE_FIELD as ASKED_ELIGIBLE_PROFILE_FIELD,
    summarize_asked_eligible_raw_fact,
)
from rawlsing_next._pre553_query_common import QueryExecutionResult
from rawlsing_next.pre553_empirical_objects import (
    EmpiricalFact, EmpiricalQuerySpec, ExactRef, authority_ref, canonical_json,
    canonicalize, exact_ref, semantic_hash,
)

CONTRACT = "S04_SOURCE_EXACT_OBSERVED_KNOWLEDGE@1.0.0"
ANSWER_CONTRACT = "S04_SOURCE_EXACT_CONDITIONED_ANSWER@1.0.0"
MAX_CELLS = 16384  # bounding the sourcefree artifact, not a universal capability limit
SAMPLE_GRADE = "RAW_FULLY_RESOLVED_SAME_RESPONDENT_SAMPLE_NOT_POPULATION"
UNISSUED = (
    "COMPARATIVE_DETERMINICITY_METRIC_NOT_ISSUED",
    "SAMPLING_DESIGN_AND_VARIANCE_NOT_ISSUED",
    "MULTIPLICITY_POSTSELECTION_AND_RANK_STABILITY_NOT_ISSUED",
    "DATA_ADAPTIVE_RECURSIVE_MINORITY_STOPPING_NOT_ISSUED",
    "MATERIAL_POWER_CAUSALITY_NOT_INFERRED_FROM_ATTITUDE_COTRAVEL",
    "INTERPERSONAL_RELATIONSHIP_OR_ACTOR_NOT_OBSERVED_BY_SAME_PERSON_SURVEY",
)


class S04KnowledgeError(ValueError):
    """Unqualified input, changed source identity or unsupported science claim."""


@dataclass(frozen=True)
class S04ObservedKnowledge:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        material = loads(self.payload_json)
        if (canonical_json(material) != self.payload_json
                or material.get("contract") != CONTRACT
                or semantic_hash(material) != self.content_hash):
            raise S04KnowledgeError("S04 knowledge object hash/contract mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(CONTRACT, f"urn:rawlsing:s04:observed:sha256:{self.content_hash}", self.content_hash)

    def material(self) -> dict[str, Any]:
        return loads(self.payload_json)


@dataclass(frozen=True)
class S04ResearchAnswer:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        material = loads(self.payload_json)
        if (canonical_json(material) != self.payload_json
                or material.get("contract") != ANSWER_CONTRACT
                or semantic_hash(material) != self.content_hash):
            raise S04KnowledgeError("S04 answer hash/contract mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(ANSWER_CONTRACT, f"urn:rawlsing:s04:answer:sha256:{self.content_hash}", self.content_hash)

    def material(self) -> dict[str, Any]:
        return loads(self.payload_json)


def _exact(value: Any, label: str) -> ExactRef:
    try:
        return exact_ref(value, label)
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise S04KnowledgeError(f"missing or invalid exact {label}") from exc


def _unique_refs(values: Any, label: str) -> tuple[ExactRef, ...]:
    if values is None or isinstance(values, (str, bytes)):
        raise S04KnowledgeError(f"missing exact {label} refs")
    refs = tuple(_exact(x, label) for x in values)
    if len(set(refs)) != len(refs):
        raise S04KnowledgeError(f"duplicate {label} exact identity")
    return refs


def _domains(query: EmpiricalQuerySpec, *, whole_patterns=False, sparse_mode=False) -> tuple[tuple[ExactRef, ...], tuple[tuple[Any, ...], ...]]:
    targets = _unique_refs(query.target_refs, "target")
    topo = query.target_arity_and_topology
    if not isinstance(topo, Mapping) or not targets or topo.get("arity") != len(targets):
        raise S04KnowledgeError("query has no exact scalar target topology")
    if topo.get("joint_order_semantics") not in ("SEMANTIC_ORDERED", "CANONICAL_SET_ORDER"):
        raise S04KnowledgeError("unsupported target role order")
    if topo.get("joint_order_semantics") == "CANONICAL_SET_ORDER" and targets != tuple(sorted(targets, key=lambda ref: ref.key)):
        raise S04KnowledgeError("canonical set target order not preserved")
    components = topo.get("components")
    if not isinstance(components, (list, tuple)) or len(components) != len(targets):
        raise S04KnowledgeError("target components do not cover selected refs")
    out: list[tuple[Any, ...]] = []
    for ref, raw in zip(targets, components):
        from rawlsing_next._pre553_query_common import TARGET_TOPOLOGIES
        if (not isinstance(raw, Mapping) or _exact(raw.get("target_ref"), "target component") != ref
                or raw.get("topology") not in TARGET_TOPOLOGIES
                or (not whole_patterns and raw["topology"] != "SCALAR_SINGULAR")):
            raise S04KnowledgeError("repeated/multiselect or changed component role is held")
        _exact(raw.get("target_domain_replay_ref"), "component domain replay")
        values = raw.get("domain")
        if not isinstance(values, (list, tuple)) or not values:
            raise S04KnowledgeError("nonempty source-declared target domain required")
        normalized = tuple(canonicalize(x) for x in values)
        if len({canonical_json(x) for x in normalized}) != len(normalized):
            raise S04KnowledgeError("duplicate source-domain state")
        out.append(normalized)
    if sparse_mode:
        from rawlsing_next._pre553_query_common import (
            MAX_SPARSE_COMPONENT_CARDINALITY,
            MAX_SPARSE_DESCRIPTOR_CARTESIAN_CELLS,
        )
        if any(len(x) > MAX_SPARSE_COMPONENT_CARDINALITY for x in out):
            raise S04KnowledgeError("sparse component domain exceeds bounded cardinality limit")
        if prod(len(x) for x in out) > MAX_SPARSE_DESCRIPTOR_CARTESIAN_CELLS:
            raise S04KnowledgeError("sparse joint descriptor exceeds bounded expansion ceiling")
    elif prod(len(x) for x in out) > MAX_CELLS:
        raise S04KnowledgeError("joint domain exceeds bounded sourcefree S04 transport limit")
    return targets, tuple(out)


def receive_s04_i03_research(
    *,
    query: EmpiricalQuerySpec,
    execution: QueryExecutionResult,
    whole_patterns: bool = False,
) -> S04ObservedKnowledge:
    """Promote no new authority; preserve actual I03 fact and its typed science.

    This is a pure projection over an ALREADY EXECUTED I03 result. A hash-valid
    sourcefree fixture proves internal consistency, not original survey custody.
    """
    if type(query) is not EmpiricalQuerySpec or type(execution) is not QueryExecutionResult:
        raise S04KnowledgeError("actual I03 query/result types required")
    if query.typed_state != "QUERY_AUTHORIZED_RESOLVABLE":
        raise S04KnowledgeError("query not in authorized resolvable state")
    if semantic_hash(query.semantic_projection()) != query.content_hash or query.ref != execution.query_ref:
        raise S04KnowledgeError("I03 query exact identity mismatch")
    if execution.source_scope_mode != "SINGLE_UNIVERSE" or len(execution.release_refs) != 1:
        raise S04KnowledgeError("no sample pooling across independent source releases")
    if len(execution.facts) != 1 or type(execution.facts[0]) is not EmpiricalFact:
        raise S04KnowledgeError("exact one I03-owned source-scoped empirical fact required")
    fact = execution.facts[0]
    if semantic_hash(fact.semantic_projection()) != fact.content_hash:
        raise S04KnowledgeError("I03 fact exact semantic identity mismatch")
    if _exact(fact.empirical_query_spec_ref, "fact query") != query.ref:
        raise S04KnowledgeError("fact belongs to a different query")
    for name, left, right in (
        ("condition predicate", fact.condition_predicate_ref, query.condition_predicate_ref),
        ("risk denominator", fact.risk_set_ref, query.risk_set_ref),
        ("measure basis", fact.measure_basis_ref, query.measure_basis_ref),
    ):
        if _exact(left, name) != _exact(right, name):
            raise S04KnowledgeError(f"{name} changed between query and fact")
    universes = _unique_refs(query.empirical_universe_refs, "universe")
    if len(universes) != 1 or universes != _unique_refs(fact.empirical_universe_refs, "fact universe"):
        raise S04KnowledgeError("fact changed its source universe")
    grain = query.requested_output_grain
    if (not isinstance(grain, Mapping) or grain.get("source_scope_mode") != "SINGLE_UNIVERSE"
            or grain.get("measure_kind") != "RAW" or fact.measure_kind != "RAW"
            or fact.source_scope_mode != "SINGLE_UNIVERSE"):
        raise S04KnowledgeError("only RAW unpooled sourcefree descriptive science admitted")
    if _exact(fact.response_state_semantics_ref, "response semantics") != _exact(
            grain.get("response_state_semantics_ref"), "query response semantics"):
        raise S04KnowledgeError("response state/routing meaning changed")
    if fact.uncertainty_method_or_typed_state != grain.get("uncertainty_method_or_typed_state"):
        raise S04KnowledgeError("uncertainty claim mismatched its I03 query")
    if fact.weighted_numerator_support_if_authorized is not None or fact.weighted_denominator_support_if_authorized is not None:
        raise S04KnowledgeError("weighted evidence cannot silently become RAW science")
    replay = _exact(fact.replay_ref, "fact replay")
    if replay != _exact(fact.producer_replay_locator_or_reference_root, "replay root"):
        raise S04KnowledgeError("I03 fact replay root mismatch")
    dependencies = set(_unique_refs(fact.dependency_refs, "fact dependencies"))
    provenance = set(_unique_refs(fact.source_empirical_provenance_refs, "source provenance"))
    release = _exact(execution.release_refs[0], "execution release")
    if (not provenance or not provenance.issubset(dependencies)
            or release not in provenance or not {query.ref, release, replay}.issubset(dependencies)):
        raise S04KnowledgeError("source/query/release/fact replay closure absent")
    issuers = {authority_ref(item) for item in query.query_authority_refs}
    authorities = set(fact.authority_snapshot_refs)
    if (not issuers or not authorities or not issuers.issubset(authorities)
            or not set(query.authority_snapshot_refs).issubset(authorities)):
        raise S04KnowledgeError("I03 operation issuer/authority closure absent")
    # Explicit analytical opt-in only. Preserve each complete I03 component
    # value (including order, repetitions and referent), never count its
    # members as exclusive outcomes. Existing FF01 callers remain scalar.
    if type(whole_patterns) is not bool:
        raise S04KnowledgeError("explicit topology mode required")
    is_sparse_query = bool(
        isinstance(query.target_arity_and_topology, Mapping)
        and query.target_arity_and_topology.get("sparse_observed_support") is True
    )
    targets, domains = _domains(query, whole_patterns=whole_patterns, sparse_mode=is_sparse_query)
    eligible = fact.raw_denominator_support
    resolved = fact.raw_numerator_support
    sparse_descriptor_out: dict[str, Any] | None = None
    if type(eligible) is not int or type(resolved) is not int or min(eligible, resolved) < 0 or resolved > eligible:
        raise S04KnowledgeError("negative or impossible eligible/resolved support")

    rows: list[dict[str, Any]] = []
    if fact.typed_state == "SUPPORTED":
        # Native I03 requires full resolution for the entire eligible risk.
        # A 3/4 partial case is UNRESOLVED, never SUPPORTED.
        if resolved <= 0 or resolved != eligible:
            raise S04KnowledgeError(
                "SUPPORTED full joint requires complete eligible/resolved source risk"
            )
        topology = fact.target_topology
        if (not isinstance(topology, Mapping) or topology.get("arity") != len(targets)
                or topology.get("joint_order_semantics") != query.target_arity_and_topology["joint_order_semantics"]):
            raise S04KnowledgeError("fact target roles/order differ from query")
        # Full cells cannot validate a substituted domain/replay identity.
        # Native _target_plan: F1 unary domains are SCALAR, not [state].
        # For k>=2 the source-selected full joint is positional arrays.
        if is_sparse_query:
            if topology.get("representation_mode") != "SPARSE_OBSERVED_SUPPORT@1":
                raise S04KnowledgeError("sparse query requires SPARSE_OBSERVED_SUPPORT@1 fact topology")
            comp_desc = [
                {
                    "role_index": idx_c,
                    "target_ref": ref.as_dict(),
                    "topology": component["topology"],
                    "domain": list(domain),
                    "cardinality": len(domain),
                    "target_domain_replay_ref": _exact(
                        component.get("target_domain_replay_ref"), "target domain replay"
                    ).as_dict(),
                }
                for idx_c, (ref, domain, component) in enumerate(
                    zip(targets, domains, query.target_arity_and_topology["components"])
                )
            ]
            excl_raw = query.target_arity_and_topology.get("structural_impossibility_cells", ())
            supp_raw = query.target_arity_and_topology.get("suppressed_cells", ())
            expected_desc = {
                "schema": "PRE553_SPARSE_FULL_DOMAIN_DESCRIPTOR@1.0.0",
                "representation_mode": "SPARSE_OBSERVED_SUPPORT@1",
                "arity": len(targets),
                "joint_order_semantics": query.target_arity_and_topology["joint_order_semantics"],
                "ordered_components": comp_desc,
                "total_declared_domain_cardinality": prod(len(d) for d in domains),
                "structural_impossibility_cells": [
                    canonicalize(list(v) if len(targets) > 1 else v) for v in excl_raw
                ],
                "suppressed_cells": [
                    canonicalize(list(v) if len(targets) > 1 else v) for v in supp_raw
                ],
            }
            expected_domain_identity = semantic_hash(expected_desc)
            if (topology.get("target_domain_identity") != expected_domain_identity
                    or fact.target_domain_identity != expected_domain_identity
                    or canonical_json(topology.get("full_domain_descriptor")) != canonical_json(expected_desc)):
                raise S04KnowledgeError("I03 sparse full-domain descriptor identity changed")
            sparse_descriptor_out = expected_desc
            raw_rows = topology.get("complete_cell_semantic_projection")
            if not isinstance(raw_rows, (list, tuple)):
                raise S04KnowledgeError("sparse positive joint missing cell material")
            dom_key_sets = [{canonical_json(v) for v in d} for d in domains]
            for sp_name, sp_cells in (
                ("structural_impossibility_cells", expected_desc["structural_impossibility_cells"]),
                ("suppressed_cells", expected_desc["suppressed_cells"]),
            ):
                sp_seen: set[str] = set()
                for sc in sp_cells:
                    sc_vec = [sc] if len(targets) == 1 else sc
                    if not isinstance(sc_vec, list) or len(sc_vec) != len(targets):
                        raise S04KnowledgeError(f"S04 sparse {sp_name} arity mismatch")
                    if not all(canonical_json(sc_vec[i]) in dom_key_sets[i] for i in range(len(targets))):
                        raise S04KnowledgeError(f"S04 sparse {sp_name} cell outside declared domain")
                    sck = canonical_json(sc_vec)
                    if sck in sp_seen:
                        raise S04KnowledgeError(f"S04 sparse duplicate cell in {sp_name}")
                    sp_seen.add(sck)
            excl_keys = {
                canonical_json([x] if len(targets) == 1 else x)
                for x in expected_desc["structural_impossibility_cells"]
            }
            supp_keys = {
                canonical_json([x] if len(targets) == 1 else x)
                for x in expected_desc["suppressed_cells"]
            }
            if excl_keys & supp_keys:
                raise S04KnowledgeError("S04 sparse structural_impossibility_cells and suppressed_cells overlap")
            seen: set[str] = set()
            for row in raw_rows:
                if not isinstance(row, Mapping):
                    raise S04KnowledgeError("malformed target cell")
                native_cell = row.get("cell")
                if len(targets) == 1:
                    if (comp_desc[0]["topology"] == "SCALAR_SINGULAR"
                            and isinstance(native_cell, (list, tuple))):
                        raise S04KnowledgeError("unary scalar source cell is not an array")
                    cell = canonicalize([native_cell])
                else:
                    if not isinstance(native_cell, (list, tuple)) or len(native_cell) != len(targets):
                        raise S04KnowledgeError("joint cell arity differs from query")
                    cell = canonicalize(list(native_cell))
                key = canonical_json(cell)
                n = row.get("raw_numerator_support")
                in_dom = all(canonical_json(cell[i]) in dom_key_sets[i] for i in range(len(targets)))
                if (not in_dom or key in excl_keys or key in supp_keys
                        or key in seen or type(n) is not int or n <= 0):
                    raise S04KnowledgeError("sparse observed support contains duplicate, nonpositive, excluded or out-of-domain cell")
                try:
                    refuse_positive_uninterpreted_support(cell=cell, raw_support=n, consumer="S04")
                except InterpretationQualificationError as exc:
                    raise S04KnowledgeError(str(exc)) from exc
                if row.get("cell_state") != "OBSERVED_POSITIVE":
                    raise S04KnowledgeError("sparse cell_state must be OBSERVED_POSITIVE")
                if row.get("weighted_numerator_support_if_authorized") is not None:
                    raise S04KnowledgeError("weighted individual cell smuggled into RAW joint")
                rows.append({"cell": cell, "raw_count": n, "cell_state": "OBSERVED_POSITIVE"})
                seen.add(key)
            if (sum(row["raw_count"] for row in rows) != resolved
                    or fact.raw_resolved_target_support != resolved):
                raise S04KnowledgeError("truncated or inconsistent sparse positive support")
        else:
            if len(targets) == 1:
                full = list(domains[0])
            else:
                selected = query.target_arity_and_topology.get("joint_domain")
                cartesian = [canonicalize(list(combo)) for combo in product(*domains)]
                if selected is None:
                    full = cartesian
                else:
                    if not isinstance(selected, (list, tuple)):
                        raise S04KnowledgeError("source joint domain malformed")
                    full = [canonicalize(x) for x in selected]
                    keys = [canonical_json(x) for x in full]
                    expected_keys = {canonical_json(x) for x in cartesian}
                    if len(keys) != len(expected_keys) or set(keys) != expected_keys:
                        raise S04KnowledgeError("source joint domain changed or incomplete")
            components = [
                {"target_ref": ref.as_dict(), "topology": component["topology"],
                 "domain": list(domain),
                 "target_domain_replay_ref": _exact(
                     component.get("target_domain_replay_ref"), "target domain replay"
                 ).as_dict()}
                for ref, domain, component in zip(
                    targets, domains, query.target_arity_and_topology["components"]
                )
            ]
            expected_domain_identity = semantic_hash({
                "components": components,
                "joint_order_semantics": query.target_arity_and_topology["joint_order_semantics"],
                "full_domain": full,
            })
            if (topology.get("target_domain_identity") != expected_domain_identity
                    or fact.target_domain_identity != expected_domain_identity):
                raise S04KnowledgeError("I03 source joint domain identity changed")
            raw_rows = topology.get("complete_cell_semantic_projection")
            if not isinstance(raw_rows, (list, tuple)):
                raise S04KnowledgeError("positive joint is missing full cell material")
            expected = (
                {canonical_json([v]) for v in domains[0]}
                if len(targets) == 1
                else {canonical_json(list(combo)) for combo in product(*domains)}
            )
            seen = set()
            for row in raw_rows:
                if not isinstance(row, Mapping):
                    raise S04KnowledgeError("malformed target cell")
                native_cell = row.get("cell")
                if len(targets) == 1:
                    if (components[0]["topology"] == "SCALAR_SINGULAR"
                            and isinstance(native_cell, (list, tuple))):
                        raise S04KnowledgeError("unary scalar source cell is not an array")
                    cell = canonicalize([native_cell])
                else:
                    if not isinstance(native_cell, (list, tuple)) or len(native_cell) != len(targets):
                        raise S04KnowledgeError("joint cell arity differs from query")
                    cell = canonicalize(list(native_cell))
                key = canonical_json(cell)
                n = row.get("raw_numerator_support")
                if (key not in expected or key in seen or type(n) is not int or n < 0):
                    raise S04KnowledgeError("duplicate, foreign, incomplete or negative cell")
                try:
                    refuse_positive_uninterpreted_support(
                        cell=cell, raw_support=n, consumer="S04",
                    )
                except InterpretationQualificationError as exc:
                    raise S04KnowledgeError(str(exc)) from exc
                if row.get("cell_state") != (
                    "OBSERVED_POSITIVE" if n else "OBSERVED_ZERO_IN_SUPPORTED_RISK_SET"
                ):
                    raise S04KnowledgeError("source-observed ZERO/positive status changed")
                if row.get("weighted_numerator_support_if_authorized") is not None:
                    raise S04KnowledgeError("weighted individual cell smuggled into RAW joint")
                rows.append({"cell": cell, "raw_count": n, "cell_state": row["cell_state"]})
                seen.add(key)
            if (seen != expected or sum(row["raw_count"] for row in rows) != resolved
                    or fact.raw_resolved_target_support != resolved):
                raise S04KnowledgeError(
                    "incomplete full joint or raw resolved target/denominator inconsistency"
                )
        risk_members = _unique_refs(fact.risk_set_member_refs, "risk respondents")
        denominator_members = _unique_refs(fact.denominator_member_refs, "eligible respondents")
        if (len(denominator_members) != eligible
                or not set(denominator_members).issubset(set(risk_members))
                or any(x.kind != "C11Internal:RespondentIdentity" for x in (*risk_members, *denominator_members))):
            raise S04KnowledgeError("wrong-kind, duplicated or out-of-risk respondent extent")
    elif fact.typed_state not in {
        "ZERO_SUPPORT", "OBSERVED_ZERO", "ZERO_OVERLAP", "LOW_SUPPORT",
        "NONCOMPARABLE", "NOT_APPLICABLE", "UNAVAILABLE", "UNRESOLVED",
        "VALID_EMPTY", "INTEGRITY_FAILURE", "UNSUPPORTED", "UNCERTAINTY_UNQUANTIFIED"
    }:
        raise S04KnowledgeError("unrecognized I03 nonpositive typed state")
    elif resolved > 0 and fact.typed_state not in {
        "LOW_SUPPORT", "UNCERTAINTY_UNQUANTIFIED", "UNRESOLVED"
    }:
        raise S04KnowledgeError("typed producer has unexplained positive count")

    if fact.typed_state != "SUPPORTED":
        # Preserve legitimate LOW_SUPPORT counts, but reject malformed
        # producer cell material instead of laundering it into HELD.
        # Canonical EmpiricalFact validates its top-level counts; it does
        # not validate every nested target_topology cell.
        negative_topology = fact.target_topology
        if not isinstance(negative_topology, Mapping):
            raise S04KnowledgeError("nonpositive I03 target topology malformed")
        negative_cells = negative_topology.get("complete_cell_semantic_projection")
        if negative_cells is not None:
            if not isinstance(negative_cells, (list, tuple)):
                raise S04KnowledgeError("nonpositive I03 cell payload malformed")
            retained_total = 0
            for row in negative_cells:
                if (not isinstance(row, Mapping)
                        or type(row.get("raw_numerator_support")) is not int
                        or row["raw_numerator_support"] < 0):
                    raise S04KnowledgeError("nonpositive I03 negative cell count malformed")
                retained_total += row["raw_numerator_support"]
            if retained_total != resolved:
                raise S04KnowledgeError(
                    "nonpositive I03 cell count contradicts held resolved total"
                )
        unknown_condition = negative_topology.get(
            "condition_membership_uncertainty"
        )
        if unknown_condition is not None:
            if (fact.typed_state != "UNRESOLVED"
                    or not isinstance(unknown_condition, Mapping)
                    or unknown_condition.get("state")
                    != "UNRESOLVED_CONDITION_MEMBERSHIP"):
                raise S04KnowledgeError("unissued condition uncertainty witness")
            unknown = _unique_refs(
                unknown_condition.get("member_refs", ()),
                "unknown condition respondents",
            )
            risk_members = _unique_refs(
                fact.risk_set_member_refs, "risk respondents"
            )
            denominator_members = _unique_refs(
                fact.denominator_member_refs, "known-true respondents"
            )
            if (not unknown
                    or len(denominator_members) != eligible
                    or unknown_condition.get("known_true_denominator") != eligible
                    or unknown_condition.get("eligible_risk_n") != len(risk_members)
                    or not set(unknown).isdisjoint(denominator_members)
                    or any(ref.kind != "C11Internal:RespondentIdentity"
                           for ref in (*unknown, *risk_members,
                                       *denominator_members))
                    or not set((*unknown, *denominator_members)).issubset(
                        risk_members
                    )):
                raise S04KnowledgeError(
                    "uncertain condition members violate original source-risk extent"
                )
        elif (resolved > 0 and fact.typed_state == "UNRESOLVED"
                and not 0 < resolved < eligible):
            raise S04KnowledgeError(
                "partially resolved UNRESOLVED joint requires positive incomplete risk"
            )

    publication = {
        "contract": CONTRACT,
        "state": "SUPPORTED_SAMPLE_DESCRIPTIVE" if fact.typed_state == "SUPPORTED" else "PRODUCER_TYPED_HELD",
        "producer_typed_state": fact.typed_state,
        "grade": SAMPLE_GRADE if fact.typed_state == "SUPPORTED" else "I03_NONPOSITIVE_OR_HELD_UNRESOLVED",
        "query_ref": query.ref.as_dict(),
        "fact_ref": fact.ref.as_dict(),
        "replay_ref": replay.as_dict(),
        "release_ref": release.as_dict(),
        "universe_ref": universes[0].as_dict(),
        "risk_set_ref": _exact(fact.risk_set_ref, "risk").as_dict(),
        "measure_basis_ref": _exact(fact.measure_basis_ref, "measure").as_dict(),
        "predicate_ref": _exact(query.condition_predicate_ref, "predicate").as_dict(),
        "response_semantics_ref": _exact(fact.response_state_semantics_ref, "responses").as_dict(),
        "target_refs": [x.as_dict() for x in targets],
        "target_domains": [list(x) for x in domains],
        "full_query_target_topology": canonicalize(query.target_arity_and_topology),
        "native_fact_target_domain_identity": getattr(
            fact, "target_domain_identity", None
        ),
        "joint_order_semantics": query.target_arity_and_topology["joint_order_semantics"],
        "target_arity": len(targets),
        "raw_eligible_condition_denominator": eligible,
        "raw_fully_resolved_joint_n": resolved,
        "risk_set_type": fact.risk_set_type,
        "source_scope_mode": fact.source_scope_mode,
        "measure_kind": fact.measure_kind,
        "producer_uncertainty_state": fact.uncertainty_method_or_typed_state,
        "complete_cells": sorted(rows, key=lambda row: canonical_json(row["cell"])),
        "authority_refs": [x.as_dict() for x in sorted(authorities, key=lambda ref: ref.key)],
        "source_provenance_refs": [x.as_dict() for x in sorted(provenance, key=lambda ref: ref.key)],
        "query_dependency_refs": [
            x.as_dict() for x in _unique_refs(query.dependency_refs, "query dependencies")
        ],
        "nonpositive_positive_count_retained_not_served": (
            resolved if fact.typed_state != "SUPPORTED" else None
        ),
        "not_issued": list(UNISSUED),
        "source_authenticity": "I03_HASH_AND_ISSUER_INTERNAL_CLOSURE__ORIGINAL_SOURCE_RIGHTS_UNVERIFIED",
        "per_cell_respondent_membership": "NOT_IN_AGGREGATE_EMPIRICAL_FACT",
        **({
            "representation_mode": "SPARSE_OBSERVED_SUPPORT@1",
            "sparse_full_domain_descriptor": sparse_descriptor_out,
        } if is_sparse_query and sparse_descriptor_out is not None else {}),
        **({
            "source_unknown_condition_member_refs": [
                ref.as_dict() for ref in unknown
            ],
            "source_known_true_denominator_n": eligible,
            "source_eligible_risk_n": len(risk_members),
        } if fact.typed_state != "SUPPORTED"
        and negative_topology.get("condition_membership_uncertainty") is not None
        else {}),
    }
    h = semantic_hash(publication)
    return S04ObservedKnowledge(canonical_json(publication), h)



OBSERVATION_SCOPE_CONTRACT = "S04_I03_OBSERVATION_AND_SILENCE@1.0.0"
OBSERVATION_COMPARISON_CONTRACT = "S04_I03_COHORT_COMPARISON@1.0.0"

@dataclass(frozen=True)
class S04ObservationScope:
    """Conservative observed-I03 scope; never an administration or survey-frame issuer."""
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        material = loads(self.payload_json)
        if (canonical_json(material) != self.payload_json
                or material.get("contract") != OBSERVATION_SCOPE_CONTRACT
                or semantic_hash(material) != self.content_hash):
            raise S04KnowledgeError("observation/silence scope identity invalid")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            OBSERVATION_SCOPE_CONTRACT,
            f"urn:rawlsing:s04:observation-scope:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return loads(self.payload_json)


@dataclass(frozen=True)
class S04ObservationComparison:
    """A provenance-checked cohort comparison, never a population estimate."""
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        material = loads(self.payload_json)
        if (canonical_json(material) != self.payload_json
                or material.get("contract") != OBSERVATION_COMPARISON_CONTRACT
                or semantic_hash(material) != self.content_hash):
            raise S04KnowledgeError("observation comparison identity invalid")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            OBSERVATION_COMPARISON_CONTRACT,
            f"urn:rawlsing:s04:observation-comparison:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return loads(self.payload_json)


def receive_s04_observation_scope(
    *,
    query: EmpiricalQuerySpec,
    execution: QueryExecutionResult,
    knowledge: S04ObservedKnowledge,
) -> S04ObservationScope:
    """Expose what ONE I03 fact proves about selection, and what it cannot.

    Reuses the already-validated S04 respondent-coherent fact; no C11 reread,
    invented routing negatives, sampling-frame estimate, or weighted inference.
    Exact member-set fingerprints are diagnostic equality witnesses only,
    never recipient-visible respondent identities or source authorization.
    """
    if (type(query) is not EmpiricalQuerySpec
            or type(execution) is not QueryExecutionResult
            or type(knowledge) is not S04ObservedKnowledge):
        raise S04KnowledgeError("actual I03 query, execution, and S04 result required")
    material = _read(knowledge)
    if (query.typed_state != "QUERY_AUTHORIZED_RESOLVABLE"
            or semantic_hash(query.semantic_projection()) != query.content_hash
            or query.ref != execution.query_ref
            or _exact(material.get("query_ref"), "S04 query") != query.ref
            or len(execution.facts) != 1
            or type(execution.facts[0]) is not EmpiricalFact):
        raise S04KnowledgeError("observation scope query/fact source mismatch")
    fact = execution.facts[0]
    if (semantic_hash(fact.semantic_projection()) != fact.content_hash
            or _exact(material.get("fact_ref"), "S04 fact") != fact.ref
            or _exact(fact.empirical_query_spec_ref, "I03 fact query") != query.ref
            or material.get("producer_typed_state") != fact.typed_state
            or _exact(material.get("release_ref"), "S04 release") !=
                _exact(execution.release_refs[0], "I03 release")
            or _exact(material.get("universe_ref"), "S04 universe") !=
                _exact(fact.empirical_universe_refs[0], "I03 universe")
            or _exact(material.get("risk_set_ref"), "S04 source risk") !=
                _exact(fact.risk_set_ref, "I03 source risk")
            or _exact(material.get("measure_basis_ref"), "S04 measure") !=
                _exact(fact.measure_basis_ref, "I03 measure")
            or _exact(material.get("response_semantics_ref"), "S04 response interpretation") !=
                _exact(fact.response_state_semantics_ref, "I03 response interpretation")
            or _exact(material.get("predicate_ref"), "S04 condition") !=
                _exact(query.condition_predicate_ref, "I03 condition")
            or material.get("risk_set_type") != fact.risk_set_type
            or material.get("source_scope_mode") != fact.source_scope_mode
            or material.get("measure_kind") != fact.measure_kind
            or material.get("raw_eligible_condition_denominator") != fact.raw_denominator_support
            or material.get("raw_fully_resolved_joint_n") != fact.raw_numerator_support):
        raise S04KnowledgeError("observation scope underlying I03 evidence drift")
    # Native typed-negative I03 may have no resolved membership preimage.
    # Preserve absence as unknown, never turn it into a certified empty cohort.
    risk_raw = getattr(fact, "risk_set_member_refs", None)
    denom_raw = getattr(fact, "denominator_member_refs", None)
    supported = material["state"] == "SUPPORTED_SAMPLE_DESCRIPTIVE"
    if (risk_raw is None) != (denom_raw is None) or (
        supported and risk_raw is None
    ):
        raise S04KnowledgeError("incomplete native member witness")
    risk = _unique_refs(risk_raw if risk_raw is not None else (), "source risk members")
    denom = _unique_refs(denom_raw if denom_raw is not None else (), "condition denominator members")
    if any(ref.kind != "C11Internal:RespondentIdentity" for ref in (*risk, *denom)):
        raise S04KnowledgeError("observation extent has nonrespondent identities")
    if not set(denom).issubset(risk):
        raise S04KnowledgeError("condition respondents fall outside original risk")
    if supported and (len(denom) != fact.raw_denominator_support
                      or fact.raw_denominator_support != fact.raw_numerator_support):
        raise S04KnowledgeError("supported sample membership/count drift")
    # For held facts the native member list is not necessarily complete.
    # A numeral in an unqualified/partially resolved report must never turn
    # into a certified cohort. No digest is issued from such evidence.
    cohort = (
        semantic_hash({
            "source_release_ref": material["release_ref"],
            "source_universe_ref": material["universe_ref"],
            "eligible_respondents": [
                ref.as_dict() for ref in sorted(denom, key=lambda x: x.key)
            ],
        })
        if supported else None
    )
    unknown_refs = material.get("source_unknown_condition_member_refs")
    if unknown_refs is not None and (
        not isinstance(unknown_refs, list)
        or risk_raw is None
        or material.get("source_eligible_risk_n") != len(risk)
        or len(unknown_refs) > len(risk)
    ):
        raise S04KnowledgeError("source condition-uncertainty witness drift")
    # The original I03 asked-eligible producer can already distinguish
    # source-typed substantive, DK, refusal, missing and special outcomes.
    # Reuse that *existing* scientific/descriptive owner on its explicitly
    # issued profile only. This never invents missingness on an ordinary I03
    # query, nor reclassifies response states as causal social silencing.
    source_asked_eligible = None
    # The asked-eligible summary owns unary distributions only. Native
    # joint facts may carry that profile, but their exact joint remains the
    # evidence; do not force it through a unary denominator contract.
    if len(query.target_refs) == 1 and query.requested_output_grain.get(
        ASKED_ELIGIBLE_PROFILE_FIELD
    ) == ASKED_ELIGIBLE_POLICY:
        try:
            source_asked_eligible = summarize_asked_eligible_raw_fact(
                query=query, fact=fact,
            )
        except (AskedEligibleDistributionError, KeyError, TypeError) as exc:
            raise S04KnowledgeError(
                "source-issued asked/eligible raw summary invalid"
            ) from exc

    scope = {
        "contract": OBSERVATION_SCOPE_CONTRACT,
        "state": (
            "OBSERVED_FULL_CASE_COHORT__DESCRIPTIVE_ONLY"
            if supported else "ORIGINAL_I03_NONPOSITIVE__COHORT_NOT_QUALIFIED"
        ),
        "grade": "I03_SOURCEFREE_RAW_SAMPLE_DIAGNOSTIC__NO_POPULATION_CLAIM",
        "knowledge_ref": knowledge.ref.as_dict(),
        "query_ref": query.ref.as_dict(),
        "fact_ref": fact.ref.as_dict(),
        "source_release_ref": material["release_ref"],
        "source_universe_ref": material["universe_ref"],
        "source_risk_set_ref": material["risk_set_ref"],
        "source_measure_basis_ref": material["measure_basis_ref"],
        "source_response_semantics_ref": material["response_semantics_ref"],
        "source_predicate_ref": material["predicate_ref"],
        "original_producer_state": fact.typed_state,
        "i03_risk_member_extent_n": len(risk) if risk_raw is not None else None,
        "i03_known_true_condition_n": fact.raw_denominator_support if denom_raw is not None else None,
        "i03_resolved_joint_n": fact.raw_numerator_support if denom_raw is not None else None,
        "unserved_resolved_n_if_held": (
            fact.raw_numerator_support if not supported and denom_raw is not None else None
        ),
        "condition_membership_unknown_n": (
            len(unknown_refs) if unknown_refs is not None else None
        ),
        "verified_eligible_member_set_sha256": cohort,
        "source_asked_eligible_raw_summary": source_asked_eligible,
        "observed_route_and_nonresponse_cause": None,
        "source_frame_population_n": None,
        "survey_design_weight_or_variance": None,
        "interview_mode_language_and_translation": None,
        "unobserved_off_frame_respondents_n": None,
        "silence_cannot_be_classified_as": [
            "NOT_ASKED", "REFUSAL", "INAPPLICABLE", "NONRESPONSE",
            "OFF_FRAME", "LACK_OF_MEASUREMENT",
        ],
        "needed_independent_issuers": [
            "SOURCE_INSTRUMENT_AND_ROUTING_ADMINISTRATION",
            "SAMPLING_FRAME_COVERAGE_NONRESPONSE",
            "WEIGHTS_DESIGN_AND_POPULATION_INFERENCE",
            "MODE_LANGUAGE_TRANSLATION_AND_MEASUREMENT",
        ],
        "no_new_i03_or_source_read": True,
        "not_a_structural_silencing_or_causal_claim": True,
    }
    return S04ObservationScope(canonical_json(scope), semantic_hash(scope))


def compare_s04_observation_scopes(
    left: S04ObservationScope,
    right: S04ObservationScope,
) -> S04ObservationComparison:
    """Compare sample membership, not inferred questionnaire administration.

    Even an identical actual I03 respondent set does not prove two instruments
    measure the same concept, nor does a difference establish why someone
    was silent. Source/measure discontinuity is never 'corrected' by pooling.
    """
    if type(left) is not S04ObservationScope or type(right) is not S04ObservationScope:
        raise S04KnowledgeError("two original S04 observation scopes required")
    a, b = left.material(), right.material()
    same_release = (a["source_release_ref"] == b["source_release_ref"]
                    and a["source_universe_ref"] == b["source_universe_ref"])
    same_basis = (a["source_measure_basis_ref"] == b["source_measure_basis_ref"]
                  and a["source_response_semantics_ref"] == b["source_response_semantics_ref"])
    da, db = a["verified_eligible_member_set_sha256"], b["verified_eligible_member_set_sha256"]
    if not same_release:
        state = "DISTINCT_SOURCE_UNIVERSES__NO_RESPONDENT_POOLING"
    elif not same_basis:
        state = "SOURCE_MEASURE_OR_RESPONSE_SEMANTICS_DIFFER__NO_COMMON_ESTIMAND"
    elif da is None or db is None:
        state = "UNRESOLVED_OR_HELD_COHORT__NO_MEMBERSHIP_COMPARISON"
    elif da != db:
        state = "DIFFERENT_ACTUAL_RESPONDENT_COHORTS__NO_NAIVE_RATE_COMPARISON"
    else:
        state = "SAME_ACTUAL_I03_COHORT__SAMPLE_DESCRIPTIVE_ONLY"
    payload = {
        "contract": OBSERVATION_COMPARISON_CONTRACT,
        "state": state,
        "left_scope_ref": left.ref.as_dict(),
        "right_scope_ref": right.ref.as_dict(),
        "left_query_ref": a["query_ref"],
        "right_query_ref": b["query_ref"],
        "source_release_same": same_release,
        "source_measure_and_response_semantics_same": same_basis,
        "identical_known_true_respondent_set": (
            da == db if da is not None and db is not None and same_release else None
        ),
        "population_or_survey_design_comparability": None,
        "administration_and_nonresponse_comparability": None,
        "scientific_estimator_or_causal_comparison": None,
        "no_cross_release_join_or_invented_respondent": True,
        "grade": "SOURCEFREE_COHORT_EQUALITY_DIAGNOSTIC_ONLY",
    }
    return S04ObservationComparison(canonical_json(payload), semantic_hash(payload))



def _read(knowledge: S04ObservedKnowledge) -> dict[str, Any]:
    if type(knowledge) is not S04ObservedKnowledge:
        raise S04KnowledgeError("actual S04 knowledge object required")
    m = knowledge.material()
    if knowledge.ref.content_hash != semantic_hash(m):
        raise S04KnowledgeError("S04 knowledge identity invalid")
    # A content hash alone does not attest source interpretation. The direct
    # F1/F2 conditioner and comparative candidate-table readers must perform
    # the same fail-closed positive-unknown check as I03->S04 reception and
    # the general joint workspace. Otherwise a self-rehashed S04 object can
    # bypass both and turn an unmapped code into an observed distribution.
    rows = m.get("complete_cells")
    if not isinstance(rows, list):
        raise S04KnowledgeError("S04 retained source cells malformed")
    if m.get("state") == "SUPPORTED_SAMPLE_DESCRIPTIVE":
        for row in rows:
            if (not isinstance(row, dict)
                    or not isinstance(row.get("cell"), list)
                    or type(row.get("raw_count")) is not int):
                raise S04KnowledgeError("S04 retained source cell malformed")
            try:
                refuse_positive_uninterpreted_support(
                    cell=row["cell"], raw_support=row["raw_count"],
                    consumer="S04-conditioned",
                )
            except InterpretationQualificationError as exc:
                raise S04KnowledgeError(str(exc)) from exc
    elif rows:
        raise S04KnowledgeError("held S04 must not publish complete observed cells")
    return m


def _request(m: dict[str, Any], target_index: int, conditions: Mapping[int, Any]) -> tuple[tuple[int, Any], ...]:
    if type(target_index) is not int or not 0 <= target_index < m["target_arity"]:
        raise S04KnowledgeError("unknown exact target dimension")
    if not isinstance(conditions, Mapping):
        raise S04KnowledgeError("conditioners require exact dimension/value mapping")
    output: list[tuple[int, Any]] = []
    for index, raw in conditions.items():
        if type(index) is not int or not (0 <= index < m["target_arity"]) or index == target_index:
            raise S04KnowledgeError("invalid conditioner or target leakage")
        value = canonicalize(raw)
        if canonical_json(value) not in {canonical_json(v) for v in m["target_domains"][index]}:
            raise S04KnowledgeError("condition value absent from source-declared domain")
        output.append((index, value))
    return tuple(sorted(output))


def _answer(material: dict[str, Any]) -> S04ResearchAnswer:
    h = semantic_hash(material)
    return S04ResearchAnswer(canonical_json(material), h)


def ask_s04_exact_condition(
    *,
    knowledge: S04ObservedKnowledge,
    target_index: int,
    conditions: Mapping[int, Any],
) -> S04ResearchAnswer:
    """F1/F2 and k-way exact conditional from a single FULL joint risk.

    The denominator is the count of fully-resolved selected respondents,
    NOT the unconditional risk-eligible respondent count.
    """
    m = _read(knowledge)
    select = _request(m, target_index, conditions)
    counts = {canonical_json(value): 0 for value in m["target_domains"][target_index]}
    if m["state"] == "SUPPORTED_SAMPLE_DESCRIPTIVE":
        for row in m["complete_cells"]:
            if all(row["cell"][i] == v for i, v in select):
                counts[canonical_json(row["cell"][target_index])] += row["raw_count"]
        n = sum(counts.values())
        state = "OBSERVED_FULL_CASE_SUPPORT" if n else "ZERO_WITHIN_RESOLVED_FULL_CASES"
        cells = [{
            "target_state": canonicalize(value),
            "raw_count": counts[canonical_json(value)],
            "raw_fraction_of_selected_full_cases": (
                {"$exact_fraction": [Fraction(counts[canonical_json(value)], n).numerator,
                                     Fraction(counts[canonical_json(value)], n).denominator]}
                if n else None
            ),
        } for value in m["target_domains"][target_index]]
    else:
        n, state, cells = None, "UPSTREAM_SCIENCE_OR_SOURCE_HELD", []
    return _answer({
        "contract": ANSWER_CONTRACT,
        "kind": "SOURCE_EXACT_DESCRIPTIVE_CONDITIONAL",
        "state": state,
        "knowledge_ref": knowledge.ref.as_dict(),
        "source_query_ref": m["query_ref"],
        "source_fact_ref": m["fact_ref"],
        "source_release_ref": m["release_ref"],
        "risk_set_ref": m["risk_set_ref"],
        "target_index": target_index,
        "target_ref": m["target_refs"][target_index],
        "conditions": [
            {"index": i, "conditioner_ref": m["target_refs"][i], "exact_value": v}
            for i, v in select
        ],
        "raw_eligible_source_risk_denominator": m["raw_eligible_condition_denominator"],
        "raw_full_joint_resolved_n": m["raw_fully_resolved_joint_n"],
        "raw_conditioned_full_case_n": n,
        "complete_target_cells": cells,
        "denominator_grade": SAMPLE_GRADE,
        "unissued": list(UNISSUED),
    })


def ask_s04_common_risk_predictor_evidence(
    *,
    knowledge: S04ObservedKnowledge,
    target_index: int,
    candidate_indices: Sequence[int],
    context: Mapping[int, Any],
) -> S04ResearchAnswer:
    """Comparable candidate evidence on a *single exact* respondent-coherent risk.

    No MI, NMI, Cramer V or other estimator is silently selected; scientific
    owner still determines valid comparative metric and uncertainty.
    """
    m = _read(knowledge)
    selected_context = _request(m, target_index, context)
    normalized_context = dict(selected_context)
    if isinstance(candidate_indices, (str, bytes)) or not isinstance(candidate_indices, Sequence):
        raise S04KnowledgeError("candidate predictors must be explicit sequence")
    indices = tuple(candidate_indices)
    if (not indices or any(type(i) is not int or i == target_index or not (0 <= i < m["target_arity"]) for i in indices)
            or len(indices) != len(set(indices))):
        raise S04KnowledgeError("invalid comparable predictor selection")
    if any(i in normalized_context for i in indices):
        raise S04KnowledgeError("candidate predictor cannot be preselected in common context")
    indices = tuple(sorted(indices))
    baseline = ask_s04_exact_condition(
        knowledge=knowledge, target_index=target_index, conditions=normalized_context,
    )
    common_n = baseline.material()["raw_conditioned_full_case_n"]
    tables = []
    if m["state"] == "SUPPORTED_SAMPLE_DESCRIPTIVE":
        for index in indices:
            parts = []
            for value in m["target_domains"][index]:
                req = ask_s04_exact_condition(
                    knowledge=knowledge, target_index=target_index,
                    conditions={**normalized_context, index: value},
                )
                detail = req.material()
                parts.append({
                    "predictor_value": value,
                    "conditioned_answer_ref": req.ref.as_dict(),
                    "raw_conditioned_full_case_n": detail["raw_conditioned_full_case_n"],
                    "target_cells": detail["complete_target_cells"],
                })
            if sum(x["raw_conditioned_full_case_n"] for x in parts) != common_n:
                raise S04KnowledgeError("candidate partition violates common-risk conservation")
            tables.append({
                "candidate_index": index,
                "candidate_ref": m["target_refs"][index],
                "states": parts,
            })
    return _answer({
        "contract": ANSWER_CONTRACT,
        "kind": "COMPARABLE_CONDITIONAL_TABLES_NOT_DETERMINICITY_RANK",
        "state": (
            "COUNTS_AVAILABLE__SCIENTIFIC_METHOD_HELD" if tables and common_n
            else "ZERO_WITHIN_COMPLETE_CASE_CONTEXT" if tables and common_n == 0
            else "SOURCE_OR_SCIENCE_HELD"
        ),
        "knowledge_ref": knowledge.ref.as_dict(),
        "source_release_ref": m["release_ref"],
        "risk_set_ref": m["risk_set_ref"],
        "target_index": target_index,
        "target_ref": m["target_refs"][target_index],
        "candidate_indices": list(indices),
        "common_context": [
            {"index": i, "value": v} for i, v in selected_context
        ],
        "baseline_answer_ref": baseline.ref.as_dict(),
        "common_full_case_n": common_n,
        "tables": tables,
        "ranking": None,
        "variance_or_population_estimate": None,
        "unissued": list(UNISSUED),
    })




# ===========================================================================
# Order 7 / T24, T26 & T27:
# - T24: E0 Typed Incidence & Independent ASKED_ELIGIBLE_RAW_DISTRIBUTION@1 Recomputation
# - T26: Sparse Cell-State Classification (Structural Impossibility / Sampling Zero / Suppressed / Unresolved / Out-of-Scope)
# - T27: Four Separate Competent Statistical Method Records Preserving Default Refusals
# ===========================================================================

E0_INCIDENCE_CONTRACT = "S04_T24_E0_TYPED_INCIDENCE_AND_F1@1.0.0"
STATISTICAL_METHOD_SCHEMA = "S04_T27_ISSUED_STATISTICAL_METHOD_RECORD@1.0.0"
ISSUABLE_FOUR_GATES = (
    "COMPARATIVE_DETERMINICITY_METRIC_NOT_ISSUED",
    "SAMPLING_DESIGN_AND_VARIANCE_NOT_ISSUED",
    "MULTIPLICITY_POSTSELECTION_AND_RANK_STABILITY_NOT_ISSUED",
    "DATA_ADAPTIVE_RECURSIVE_MINORITY_STOPPING_NOT_ISSUED",
)
PERMANENT_NONOBSERVABILITY_LAWS = (
    "MATERIAL_POWER_CAUSALITY_NOT_INFERRED_FROM_ATTITUDE_COTRAVEL",
    "INTERPERSONAL_RELATIONSHIP_OR_ACTOR_NOT_OBSERVED_BY_SAME_PERSON_SURVEY",
)
NON_SUBSTANTIVE_INCIDENCE_TAGS = frozenset({
    "MISSING",
    "DK",
    "REFUSAL",
    "SOURCE_SPECIFIC_SPECIAL",
    "INAPPLICABLE_SKIP",
    "MULTIPLE_MENTIONS",
    "NO_OPINION",
    "NONRESPONSE",
})


@dataclass(frozen=True)
class S04TypedIncidenceReceipt:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        doc = loads(self.payload_json)
        if (type(doc) is not dict
                or doc.get("contract") != E0_INCIDENCE_CONTRACT
                or canonical_json(doc) != self.payload_json
                or semantic_hash(doc) != self.content_hash):
            raise S04KnowledgeError("T24 E0 typed incidence receipt hash/contract mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(E0_INCIDENCE_CONTRACT, f"urn:rawlsing:s04:e0-incidence:sha256:{self.content_hash}", self.content_hash)

    def material(self) -> dict[str, Any]:
        return loads(self.payload_json)


def derive_e0_f1_typed_incidence(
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
) -> S04TypedIncidenceReceipt:
    """Retain E0 typed incidence and independently recompute ASKED_ELIGIBLE_RAW_DISTRIBUTION@1 (T24).

    Keeps raw counts, declared substantive menu, strata, and POOLED_WAVE vs COUNTRY_PARTITION labels distinct.
    Preserves actual zero substantive counts and refuses collapsing skip, refusal, multiple mentions,
    no opinion (DK), nonresponse (MISSING), or inapplicability into a substantive negative.
    """
    if scope_grain not in ("POOLED_WAVE", "COUNTRY_PARTITION"):
        raise S04KnowledgeError(f"T24 scope_grain must be POOLED_WAVE or COUNTRY_PARTITION, got {scope_grain!r}")
    if scope_grain == "COUNTRY_PARTITION" and (type(country_or_partition_id) is not str or not country_or_partition_id.strip()):
        raise S04KnowledgeError("T24 COUNTRY_PARTITION requires nonempty country_or_partition_id")
    if scope_grain == "POOLED_WAVE" and country_or_partition_id is not None:
        raise S04KnowledgeError("T24 POOLED_WAVE cannot be mislabeled with a single country_or_partition_id")
    if type(strata_label) is not str or not strata_label.strip():
        raise S04KnowledgeError("T24 strata_label must be nonempty str")
    if type(occurrence_id) is not str or not occurrence_id.strip():
        raise S04KnowledgeError("T24 occurrence_id must be nonempty str")
    if administration_status not in ("ADMINISTERED", "NOT_ADMINISTERED"):
        raise S04KnowledgeError("T24 invalid administration_status")
    if type(inapplicable_excluded_n) is not int or inapplicable_excluded_n < 0:
        raise S04KnowledgeError("T24 inapplicable_excluded_n must be non-negative int")
    if type(unasked_filtered_n) is not int or unasked_filtered_n < 0:
        raise S04KnowledgeError("T24 unasked_filtered_n must be non-negative int")
    if not isinstance(declared_substantive_menu, (list, tuple)):
        raise S04KnowledgeError("T24 declared_substantive_menu sequence required")

    menu_norm = [canonicalize(v) for v in declared_substantive_menu]
    if len({canonical_json(v) for v in menu_norm}) != len(menu_norm):
        raise S04KnowledgeError("T24 duplicate value in declared_substantive_menu")
    for mv in menu_norm:
        if isinstance(mv, Mapping) and "typed_response_state" in mv:
            raise S04KnowledgeError("T24 typed nonresponse state smuggled into substantive menu")
        if isinstance(mv, str) and mv.strip().upper() in NON_SUBSTANTIVE_INCIDENCE_TAGS:
            raise S04KnowledgeError(f"T24 non-substantive state {mv!r} smuggled as substantive menu outcome")

    knowledge = receive_s04_i03_research(
        query=query,
        execution=execution,
        whole_patterns=(query.target_arity_and_topology["components"][0]["topology"] != "SCALAR_SINGULAR"),
    )
    scope_obj = receive_s04_observation_scope(query=query, execution=execution, knowledge=knowledge)
    km = knowledge.material()
    if km["target_arity"] != 1:
        raise S04KnowledgeError("T24 F1 unary E0 incidence requires target_arity == 1")
    fact = execution.facts[0]
    if fact.typed_state in ("INTEGRITY_FAILURE", "AUTHORITY_FAILURE", "INVALID_REQUEST", "UNAVAILABLE"):
        raise S04KnowledgeError(f"T24 refuses failed/unavailable I03 fact state: {fact.typed_state}")

    asked_eligible_recomputed = None
    if query.requested_output_grain.get(ASKED_ELIGIBLE_PROFILE_FIELD) == ASKED_ELIGIBLE_POLICY:
        asked_eligible_recomputed = summarize_asked_eligible_raw_fact(query=query, fact=fact)

    mm_keys = {canonical_json(canonicalize(x)) for x in multiple_mentions_cells}
    menu_key_set = {canonical_json(v) for v in menu_norm}

    substantive_counts: dict[str, int] = {canonical_json(v): 0 for v in menu_norm}
    nonanswer_counts: dict[str, int] = {
        "DK": 0,
        "REFUSAL": 0,
        "MISSING": 0,
        "SOURCE_SPECIFIC_SPECIAL": 0,
        "MULTIPLE_MENTIONS": 0,
    }

    for row in km["complete_cells"]:
        val = row["cell"][0]
        cnt = int(row["raw_count"])
        vkey = canonical_json(val)
        if isinstance(val, Mapping) and set(val.keys()) == {"typed_response_state"}:
            st = str(val["typed_response_state"])
            if st not in nonanswer_counts:
                raise S04KnowledgeError(f"T24 unrecognized typed_response_state: {st!r}")
            nonanswer_counts[st] += cnt
        elif vkey in mm_keys:
            nonanswer_counts["MULTIPLE_MENTIONS"] += cnt
        elif vkey in menu_key_set:
            substantive_counts[vkey] += cnt
        else:
            raise S04KnowledgeError(f"T24 undeclared cell value {val!r} outside menu and nonresponse states")

    eligible_n = int(km["raw_eligible_condition_denominator"])
    resolved_n = int(km["raw_fully_resolved_joint_n"])
    unresolved_unknown_n = eligible_n - resolved_n + len(km.get("source_unknown_condition_member_refs", ()))
    asked_n = eligible_n - unasked_filtered_n
    if asked_n < resolved_n:
        raise S04KnowledgeError("T24 asked_n cannot be smaller than resolved_n")
    answered_substantive_n = sum(substantive_counts.values())
    typed_nonanswer_n = sum(nonanswer_counts.values())
    if administration_status == "NOT_ADMINISTERED" and (resolved_n > 0 or answered_substantive_n > 0 or typed_nonanswer_n > 0):
        raise S04KnowledgeError("T24 NOT_ADMINISTERED contradicts positive recorded responses")
    if km["state"] == "SUPPORTED_SAMPLE_DESCRIPTIVE" and (answered_substantive_n + typed_nonanswer_n) != resolved_n:
        raise S04KnowledgeError("T24 answered + typed_nonanswer does not conserve resolved_n")

    raw_total_frame_n = eligible_n + inapplicable_excluded_n + len(km.get("source_unknown_condition_member_refs", ()))
    substantive_cells_out = [
        {
            "menu_value": v,
            "raw_count": substantive_counts[canonical_json(v)],
            "is_observed_zero": substantive_counts[canonical_json(v)] == 0,
        }
        for v in menu_norm
    ]

    doc = {
        "contract": E0_INCIDENCE_CONTRACT,
        "knowledge_ref": knowledge.ref.as_dict(),
        "observation_scope_ref": scope_obj.ref.as_dict(),
        "target_ref": km["target_refs"][0],
        "occurrence_id": occurrence_id,
        "topology": query.target_arity_and_topology["components"][0]["topology"],
        "administration_status": administration_status,
        "scope_grain": scope_grain,
        "country_or_partition_id": country_or_partition_id,
        "strata_label": strata_label,
        "declared_substantive_menu": menu_norm,
        "substantive_cells": substantive_cells_out,
        "typed_nonanswer_cells": nonanswer_counts,
        "totals": {
            "raw_frame_total_n": raw_total_frame_n,
            "inapplicable_or_skip_excluded_n": inapplicable_excluded_n,
            "eligible_n": eligible_n,
            "unasked_filtered_n": unasked_filtered_n,
            "asked_n": asked_n,
            "resolved_recorded_n": resolved_n,
            "answered_substantive_n": answered_substantive_n,
            "typed_nonanswer_n": typed_nonanswer_n,
            "unknown_or_unresolved_n": unresolved_unknown_n,
        },
        "asked_eligible_raw_distribution_v1": asked_eligible_recomputed,
        "actual_substantive_zeros_retained": sum(1 for c in substantive_cells_out if c["is_observed_zero"]),
    }
    cjson = canonical_json(doc)
    return S04TypedIncidenceReceipt(cjson, semantic_hash(doc))


def classify_sparse_s04_cell_state(knowledge: S04ObservedKnowledge, cell: Sequence[Any]) -> str:
    """Classify any cell against a dense or SPARSE_OBSERVED_SUPPORT@1 S04 joint without inventing counts (T26).

    Keeps OBSERVED_POSITIVE, SAMPLING_ZERO, STRUCTURAL_IMPOSSIBILITY, SUPPRESSED,
    UNRESOLVED, and OUT_OF_SCOPE strictly distinct.
    """
    m = _read(knowledge)
    if m["state"] != "SUPPORTED_SAMPLE_DESCRIPTIVE":
        return "UNRESOLVED"
    norm = canonicalize(list(cell))
    if not isinstance(norm, list) or len(norm) != m["target_arity"]:
        return "OUT_OF_SCOPE"
    in_dom = all(
        canonical_json(norm[i]) in {canonical_json(v) for v in m["target_domains"][i]}
        for i in range(m["target_arity"])
    )
    if not in_dom:
        return "OUT_OF_SCOPE"
    key = canonical_json(norm)
    desc = m.get("sparse_full_domain_descriptor") or {}
    if key in {canonical_json(x) for x in desc.get("structural_impossibility_cells", ())}:
        return "STRUCTURAL_IMPOSSIBILITY"
    if key in {canonical_json(x) for x in desc.get("suppressed_cells", ())}:
        return "SUPPRESSED"
    pos_map = {canonical_json(r["cell"]): int(r["raw_count"]) for r in m["complete_cells"]}
    if pos_map.get(key, 0) > 0:
        return "OBSERVED_POSITIVE"
    return "SAMPLING_ZERO"


@dataclass(frozen=True)
class CommonRiskMIMethodRecord:
    method_id: str
    authority_ref: Any
    estimand_kind: str = "ASSOCIATION"  # ASSOCIATION, INCREMENTAL_INFORMATION, PREDICTIVE_GAIN
    metric_formula: str = "SHANNON_COMMON_RISK_MI_BITS"

    def __post_init__(self) -> None:
        if type(self.method_id) is not str or not self.method_id.strip():
            raise S04KnowledgeError("T27 CommonRiskMIMethodRecord requires nonempty str method_id")


@dataclass(frozen=True)
class SamplingDesignVarianceMethodRecord:
    method_id: str
    authority_ref: Any
    design_receipt_ref: ExactRef
    design_receipt_material: Mapping[str, Any]

    def __post_init__(self) -> None:
        if type(self.method_id) is not str or not self.method_id.strip():
            raise S04KnowledgeError("T27 SamplingDesignVarianceMethodRecord requires nonempty str method_id")


@dataclass(frozen=True)
class MultiplicityRankStabilityMethodRecord:
    method_id: str
    authority_ref: Any
    family_size_m: int
    alpha_rational: tuple[int, int] = (5, 100)
    min_split_rank_concordance: tuple[int, int] = (7, 10)

    def __post_init__(self) -> None:
        from fractions import Fraction as _Frac
        if type(self.method_id) is not str or not self.method_id.strip():
            raise S04KnowledgeError("T27 MultiplicityRankStabilityMethodRecord requires nonempty str method_id")
        if type(self.family_size_m) is not int or self.family_size_m < 1:
            raise S04KnowledgeError("T27 family_size_m must be positive int")
        for nm, pair, lo_open, hi in (
            ("alpha_rational", self.alpha_rational, True, _Frac(1, 1)),
            ("min_split_rank_concordance", self.min_split_rank_concordance, False, _Frac(1, 1)),
        ):
            if (not isinstance(pair, tuple) or len(pair) != 2
                    or type(pair[0]) is not int or type(pair[1]) is not int or pair[1] <= 0):
                raise S04KnowledgeError(f"T27 {nm} must be (int, positive int)")
            fv = _Frac(pair[0], pair[1])
            if (lo_open and not (_Frac(0, 1) < fv <= hi)) or (not lo_open and not (_Frac(-1, 1) <= fv <= hi)):
                raise S04KnowledgeError(f"T27 {nm} out of valid probability/concordance range: {fv}")


@dataclass(frozen=True)
class AdaptiveStoppingMethodRecord:
    method_id: str
    authority_ref: Any
    min_branch_support_n: int = 10
    min_information_gain_bits_milli: int = 10
    max_tree_depth: int = 4

    def __post_init__(self) -> None:
        if type(self.method_id) is not str or not self.method_id.strip():
            raise S04KnowledgeError("T27 AdaptiveStoppingMethodRecord requires nonempty str method_id")
        if type(self.min_branch_support_n) is not int or self.min_branch_support_n < 1:
            raise S04KnowledgeError("T27 min_branch_support_n must be positive int")
        if type(self.min_information_gain_bits_milli) is not int or self.min_information_gain_bits_milli < 0:
            raise S04KnowledgeError("T27 min_information_gain_bits_milli must be non-negative int")
        if type(self.max_tree_depth) is not int or self.max_tree_depth < 1:
            raise S04KnowledgeError("T27 max_tree_depth must be positive int")


__all__ = [
    "CONTRACT", "ANSWER_CONTRACT", "MAX_CELLS",
    "E0_INCIDENCE_CONTRACT", "S04TypedIncidenceReceipt", "derive_e0_f1_typed_incidence",
    "classify_sparse_s04_cell_state",
    "CommonRiskMIMethodRecord", "SamplingDesignVarianceMethodRecord",
    "MultiplicityRankStabilityMethodRecord", "AdaptiveStoppingMethodRecord",
    "S04KnowledgeError", "S04ObservedKnowledge", "S04ResearchAnswer",
    "receive_s04_i03_research", "ask_s04_exact_condition",
    "ask_s04_common_risk_predictor_evidence",
    "OBSERVATION_SCOPE_CONTRACT", "OBSERVATION_COMPARISON_CONTRACT",
    "S04ObservationScope", "S04ObservationComparison",
    "receive_s04_observation_scope", "compare_s04_observation_scopes",
]
