"""Upstream S04 reception of I05's exact executed research frontier.

I05 is the existing computational discovery owner. This is NOT a second
discovery engine, a new adaptive search/branch selector or a statistical
significance policy. Selected source-backed role facts remain real I03 facts
even if I05's *particular validation* returns VALID_EMPTY.
"""
from __future__ import annotations

from dataclasses import dataclass
from json import loads
from typing import Any, Callable, Mapping

from rawlsing_next._pre553_query_common import QUERY_EXECUTION_CONTRACT_ID, QueryExecutionResult
from rawlsing_next.pre553_discovery_exact import (
    COVERAGE_CLAIM, ExactBoundedDiscoveryResult, I05_CONTRACT_ID, TERMINAL_COVERAGE_STATES,
    _derived_ref as _i05_derived_ref,
)
from rawlsing_next.pre553_empirical_objects import (
    DiscoveryAuthority, ExactRef, canonical_json, canonicalize, exact_ref, semantic_hash,
)
from rawlsing_next.pre553_s04_observed_research import (
    S04ObservedKnowledge, receive_s04_i03_research,
)

CONTRACT = "S04_SOURCE_EXACT_I05_ROLE_RECEPTION@1.0.0"


class S04I05ReceptionError(ValueError):
    """A selected I05 candidate role cannot be sourced to its real I03 fact."""


@dataclass(frozen=True)
class S04I05RoleKnowledge:
    canonical_payload: str
    digest: str

    def __post_init__(self) -> None:
        value = loads(self.canonical_payload)
        if (canonical_json(value) != self.canonical_payload
                or value.get("contract") != CONTRACT
                or semantic_hash(value) != self.digest):
            raise S04I05ReceptionError("role knowledge identity mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(CONTRACT, f"urn:rawlsing:s04:i05-role:sha256:{self.digest}", self.digest)

    def material(self) -> dict[str, Any]:
        return loads(self.canonical_payload)


def _ref(value: Any, label: str) -> ExactRef:
    try:
        return exact_ref(value, label)
    except (AttributeError, KeyError, ValueError, TypeError) as exc:
        raise S04I05ReceptionError(f"invalid exact {label} ref") from exc


def receive_s04_i05_role(
    *,
    discovery: ExactBoundedDiscoveryResult,
    candidate_receipt_ref: ExactRef,
    query_role: str,
) -> tuple[S04ObservedKnowledge, S04I05RoleKnowledge]:
    """Read an authentic I05-executed role as S04 observed knowledge.

    The query envelope is *reconstructed* from I05's owner-retained original
    fact/query/receipt. No new I03 execution or source-authority issuance occurs.
    """
    if type(discovery) is not ExactBoundedDiscoveryResult:
        raise S04I05ReceptionError("exact I05 original frontier required")
    if type(candidate_receipt_ref) is not ExactRef or not isinstance(query_role, str) or not query_role.strip():
        raise S04I05ReceptionError("exact I05 candidate and nonempty role required")
    candidates = [r for r in discovery.receipts if r.ref == candidate_receipt_ref]
    if len(candidates) != 1:
        raise S04I05ReceptionError("candidate receipt not uniquely present in I05 frontier")
    receipt = candidates[0]
    if (semantic_hash(receipt.semantic_projection()) != receipt.content_hash
            or _ref(receipt.evaluated_frontier_ref, "frontier") != discovery.evaluated_frontier_ref
            or _ref(receipt.discovery_authority_ref, "authority") != discovery.discovery_authority_ref):
        raise S04I05ReceptionError("receipt lost hash/frontier/authority closure")
    if receipt.coverage_state not in TERMINAL_COVERAGE_STATES:
        raise S04I05ReceptionError("I05 candidate has nonterminal frontier coverage")
    identity = receipt.candidate_identity
    if not isinstance(identity, Mapping) or not isinstance(identity.get("query_roles"), (tuple, list)):
        raise S04I05ReceptionError("candidate lacks executed role identities")
    roles = [x for x in identity["query_roles"] if isinstance(x, Mapping) and x.get("role") == query_role]
    if len(roles) != 1:
        raise S04I05ReceptionError("candidate has no unique selected query role")
    role = roles[0]
    query_ref = _ref(role.get("query_ref"), "query")
    predicate_ref = _ref(role.get("predicate_ref"), "predicate")
    queries = [q for q in discovery.executed_queries if q.ref == query_ref]
    predicates = [p for p in discovery.executed_predicates if p.ref == predicate_ref]
    if len(queries) != 1 or len(predicates) != 1:
        raise S04I05ReceptionError("selected role original query/predicate not retained")
    query, predicate = queries[0], predicates[0]
    if (_ref(query.condition_predicate_ref, "query predicate") != predicate.ref
            or semantic_hash(query.semantic_projection()) != query.content_hash
            or semantic_hash(predicate.semantic_projection()) != predicate.content_hash):
        raise S04I05ReceptionError("selected role query/predicate altered")
    support = receipt.support_uncertainty_state
    if not isinstance(support, Mapping) or not isinstance(support.get("query_role_fact_refs"), Mapping):
        raise S04I05ReceptionError("candidate has no source-owned role→fact closure")
    original_fact_refs = support["query_role_fact_refs"].get(query_role)
    if not isinstance(original_fact_refs, (list, tuple)) or len(original_fact_refs) != 1:
        raise S04I05ReceptionError("selected role has no single original source fact")
    fact_ref = _ref(original_fact_refs[0], "I05 owned fact")
    # Canonical I05 receipt fields may deserialize as frozen MappingProxyType
    # dictionaries rather than hashable ExactRef instances. Normalize every
    # source reference through the *existing* exact-ref contract before set
    # membership. Never hash the raw serialized mappings or compare by object id.
    receipt_fact_refs = tuple(
        _ref(value, "candidate empirical fact") for value in receipt.empirical_fact_refs
    )
    frontier_fact_refs = tuple(
        _ref(value, "frontier empirical fact") for value in discovery.empirical_fact_refs
    )
    if (len(set(receipt_fact_refs)) != len(receipt_fact_refs)
            or len(set(frontier_fact_refs)) != len(frontier_fact_refs)):
        raise S04I05ReceptionError("duplicate exact empirical fact identity in I05 custody")
    if fact_ref not in receipt_fact_refs or fact_ref not in frontier_fact_refs:
        raise S04I05ReceptionError("source fact not part of exact validated I05 frontier")
    selected = [f for f in discovery.empirical_facts if f.ref == fact_ref]
    if len(selected) != 1 or _ref(selected[0].empirical_query_spec_ref, "fact query") != query.ref:
        raise S04I05ReceptionError("I05 fact/query original closure lost")
    if _ref(selected[0].condition_predicate_ref, "fact predicate") != predicate.ref:
        raise S04I05ReceptionError("I05 fact condition predicate changed")
    releases = tuple(_ref(x, "source release") for x in receipt.source_release_refs)
    if len(releases) != 1 or releases[0] not in {
            _ref(x, "fact provenance") for x in selected[0].source_empirical_provenance_refs}:
        raise S04I05ReceptionError("I05 original source/release authority absent")
    execution = QueryExecutionResult(
        query_ref=query.ref,
        facts=(selected[0],),
        source_scope_mode="SINGLE_UNIVERSE",
        release_refs=releases,
    )
    observed = receive_s04_i03_research(query=query, execution=execution)
    source = observed.material()
    if _ref(source["fact_ref"], "S04 fact") != fact_ref:
        raise S04I05ReceptionError("S04 fact changed during I05 reception")
    material = {
        "contract": CONTRACT,
        "claim_grade": "REAL_I05_ROLE_FACT_TO_S04__SOURCEFREE_OWNER_RECONCILIATION_HELD",
        "candidate_receipt_ref": receipt.ref.as_dict(),
        "candidate_validation_state": receipt.typed_state,
        "candidate_coverage_state": receipt.coverage_state,
        "candidate_identity": canonicalize(identity),
        "query_role": query_role,
        "query_ref": query.ref.as_dict(),
        "predicate_ref": predicate.ref.as_dict(),
        "fact_ref": fact_ref.as_dict(),
        "source_release_ref": releases[0].as_dict(),
        "discovery_authority_ref": discovery.discovery_authority_ref.as_dict(),
        "discovery_frontier_ref": discovery.evaluated_frontier_ref.as_dict(),
        "discovery_replay_ref": discovery.replay_ref.as_dict(),
        "s04_observed_ref": observed.ref.as_dict(),
        "not_proven": [
            "NO_NEW_I03_EXECUTION__ENVELOPE_RECONSTRUCTED_FROM_I05_OWNER_FACT",
            "VALID_EMPTY_CANDIDATE_IS_NOT_MISSING_EMPIRICAL_JOINT",
            "NO_DATA_ADAPTIVE_RECURSIVE_SEARCH_OR_SCIENTIFIC_STOPPING_ISSUANCE",
            "NO_FIELD_FORGE_OR_ACTOR_AUTHORITY_GRANTED",
        ],
    }
    h = semantic_hash(material)
    return observed, S04I05RoleKnowledge(canonical_json(material), h)


def _require_pinned_frontier(discovery, expected_replay_ref):
    """Recheck the incumbent I05 replay law, not just a supplied ref field.

    The scheduler must not accept an omitted or substituted candidate as a
    sealed unit. This is a byte/identity check against an external pin, not
    independent issuance or a fresh scientific evaluation.
    """
    receipts = discovery.receipts
    if (type(discovery.candidate_count) is not int
            or discovery.candidate_count != len(receipts)
            or discovery.covered_candidate_count != len(receipts)
            or len({r.ref for r in receipts}) != len(receipts)):
        raise S04I05ReceptionError("incomplete or duplicate I05 frontier receipts")
    cited = set()
    candidate_ids = set()
    candidate_hashes = set()
    candidate_identities = []
    cited_queries = set()
    cited_predicates = set()
    for receipt in receipts:
        if (semantic_hash(receipt.semantic_projection()) != receipt.content_hash
                or _ref(receipt.discovery_authority_ref, "authority") != discovery.discovery_authority_ref
                or _ref(receipt.evaluated_frontier_ref, "frontier") != discovery.evaluated_frontier_ref
                or receipt.coverage_state not in TERMINAL_COVERAGE_STATES):
            raise S04I05ReceptionError("nonterminal or altered I05 frontier receipt")
        candidate_id = receipt.candidate_identity.get("candidate_id")
        if not isinstance(candidate_id, str) or not candidate_id or candidate_id in candidate_ids:
            raise S04I05ReceptionError("duplicate or absent I05 candidate identity")
        candidate_ids.add(candidate_id)
        identity = receipt.candidate_identity
        candidate_hash = identity.get("candidate_hash")
        if (not isinstance(candidate_hash, str) or candidate_hash in candidate_hashes
                or candidate_id != f"urn:rawlsing:pre553:i05:candidate:sha256:{candidate_hash}"):
            raise S04I05ReceptionError("invalid or duplicate I05 frontier candidate hash")
        # Reconstruct the native candidate preimage in native role order.
        # The receipt is pinned, but the enclosing grammar field is not
        # independently included in the final replay preimage.
        roles = identity["query_roles"]
        material = {
            "contract": I05_CONTRACT_ID,
            "family": identity["family"],
            "rule_id": identity["rule_id"],
            "winning_predicate_ref": _ref(receipt.winning_predicate_ref, "winner").as_dict(),
            "query_roles": roles,
            "validation": identity["validation"],
            "ancestry_refs": [
                ref.as_dict() for ref in sorted(
                    {_ref(value, "ancestry") for value in receipt.branch_or_parent_ancestry_refs},
                    key=lambda ref: ref.key)
            ],
        }
        if semantic_hash(material) != candidate_hash:
            raise S04I05ReceptionError("I05 frontier candidate preimage changed")
        candidate_hashes.add(candidate_hash)
        candidate_identities.append({"candidate_id": candidate_id, "candidate_hash": candidate_hash})
        for role in roles:
            cited_queries.add(_ref(role["query_ref"], "frontier role query"))
            cited_predicates.add(_ref(role["predicate_ref"], "frontier role predicate"))
        cited.update(_ref(ref, "frontier role fact") for ref in receipt.empirical_fact_refs)
    # Native _compile_frontier orders by candidate_hash, not receipt ref.
    # Reconstruct the original frontier using precisely that ordering and
    # the incumbent I05 reference namespace. No new authority is issued.
    actual_frontier = _i05_derived_ref("PRE553_I05_EVALUATED_FRONTIER", "frontier", {
        "contract": I05_CONTRACT_ID,
        "discovery_authority_ref": discovery.discovery_authority_ref.as_dict(),
        "candidate_grammar_ref": discovery.candidate_grammar_ref.as_dict(),
        "query_execution_contract": QUERY_EXECUTION_CONTRACT_ID,
        "candidate_identities": sorted(candidate_identities, key=lambda item: item["candidate_hash"]),
        "coverage_claim": COVERAGE_CLAIM,
    })
    if (discovery.contract_id != I05_CONTRACT_ID or discovery.coverage_claim != COVERAGE_CLAIM
            or actual_frontier != discovery.evaluated_frontier_ref):
        raise S04I05ReceptionError("I05 frontier grammar or candidate identity changed")
    for objects, expected in ((discovery.executed_queries, cited_queries),
                              (discovery.executed_predicates, cited_predicates)):
        if len(objects) != len(expected) or {obj.ref for obj in objects} != expected:
            raise S04I05ReceptionError("I05 exact frontier role object census changed")
        if any(semantic_hash(obj.semantic_projection()) != obj.content_hash for obj in objects):
            raise S04I05ReceptionError("I05 exact frontier role preimage changed")
    if cited != set(discovery.empirical_fact_refs):
        raise S04I05ReceptionError("I05 frontier fact closure changed")
    if tuple(fact.ref for fact in discovery.empirical_facts) != discovery.empirical_fact_refs:
        raise S04I05ReceptionError("I05 exact frontier fact preimage census changed")
    for fact in discovery.empirical_facts:
        if semantic_hash(fact.semantic_projection()) != fact.content_hash:
            raise S04I05ReceptionError("altered I05 frontier fact preimage")
    empty = not receipts or all(r.typed_state == "VALID_EMPTY" for r in receipts)
    if type(discovery.valid_empty) is not bool or discovery.valid_empty != empty:
        raise S04I05ReceptionError("I05 frontier empty claim contradicts candidate fates")
    # Same native I05 final replay preimage as execute_exact_bounded_discovery.
    digest = semantic_hash({
        "contract": I05_CONTRACT_ID,
        "frontier_ref": discovery.evaluated_frontier_ref.as_dict(),
        "receipt_refs": [r.ref.as_dict() for r in receipts],
        "fact_refs": [r.as_dict() for r in discovery.empirical_fact_refs],
        "valid_empty": empty,
    })
    actual = ExactRef("PRE553_I05_FRONTIER_REPLAY",
                      f"urn:rawlsing:pre553:i05:frontier-replay:sha256:{digest}", digest)
    if actual != expected_replay_ref or actual != discovery.replay_ref:
        raise S04I05ReceptionError("I05 complete frontier replay identity mismatch")


def _require_handoff_material(handoff, label):
    """Recheck incumbent handoff side material at S04's receiving boundary."""
    from rawlsing_next.pre553_recursive_handoff import RecursiveBranchHandoff
    if type(handoff) is not RecursiveBranchHandoff:
        raise S04I05ReceptionError(f"recursive {label} handoff not present")
    try:
        # The existing owner's constructor verifies scope/grammar/coverage
        # side hashes. Re-run that law because mappings can be changed after
        # construction, and bind the outer receipt to the sealed side data.
        handoff.__post_init__()
        binding = handoff.branch_replay_binding
        # Internal record identity is cached. Recompute its semantic material
        # before accepting an externally pinned branch ref.
        digest = semantic_hash(binding.semantic_projection())
        if binding.ref != ExactRef(
                "C11Internal:DiscoveryBranchReplayBinding",
                f"urn:rawlsing:pre553:c11:DiscoveryBranchReplayBinding:sha256:{digest}",
                digest):
            raise S04I05ReceptionError("cached handoff binding identity changed")
        deterministic = handoff.deterministic_parameters
        if (_ref(deterministic["receipt_ref"], "handoff receipt") != handoff.receipt_ref
                or _ref(deterministic["winning_predicate_ref"], "handoff winner")
                    != handoff.winning_predicate.ref
                or _ref(deterministic["immediate_parent_branch_ref"], "handoff ancestor")
                    != handoff.immediate_parent_branch_ref
                or semantic_hash(handoff.winning_predicate.semantic_projection())
                    != handoff.winning_predicate.content_hash):
            raise S04I05ReceptionError("handoff outer fields disagree with sealed material")
    except (ValueError, TypeError, KeyError, AttributeError) as exc:
        raise S04I05ReceptionError(f"recursive {label} handoff material mismatch") from exc


def receive_s04_i05_adaptive_outcome(
    *,
    unit,
    discovery: ExactBoundedDiscoveryResult,
    expected_replay_ref: ExactRef,
    candidate_receipt_ref: ExactRef | None,
    query_role: str | None,
    current_guard: Callable[[], Any],
    proposal_units=(),
    parent_handoff=None,
    next_handoff=None,
    parent_handoffs=(),
    discovery_authority: DiscoveryAuthority | None = None,
):
    """Bridge a real sealed I05 frontier into the existing adaptive scheduler.

    This is not a scheduler or an issuer. The caller must obtain the
    expected native replay identity independently and supply already-issued
    units. A selected validation receipt can be VALID_EMPTY while its role
    fact is supported; preserve both states. Child requests must bind the
    actual parent's role receipt AND complete frontier replay identity.
    The existing adaptive scheduler verifies its own rule, generation,
    determinant and frontier bounds; subsequent native execution must still
    validate its separately issued discovery authority. A zero-candidate
    frontier returns (None, None, outcome); an explicit receipt-only read
    (query_role=None) retains a native fate but cannot propose new work.
    Neither issues an S04 fact. Plural branch ancestry requires the exact
    original discovery authority preimage and all matching handoffs.
    """
    from rawlsing_next.pre553_discovery_adaptive import (
        AdaptiveExplorationUnit, AdaptiveUnitOutcome,
    )
    from rawlsing_next.pre553_recursive_handoff import (
        RecursiveBranchHandoff, RECURSIVE_BRANCH_FAMILIES,
    )

    if not callable(current_guard):
        raise S04I05ReceptionError("bound current guard required")

    def check():
        result = current_guard()
        if result is not None and result is not True:
            raise S04I05ReceptionError("source CURRENT denied")

    check()
    if (type(unit) is not AdaptiveExplorationUnit
            or type(discovery) is not ExactBoundedDiscoveryResult
            or type(expected_replay_ref) is not ExactRef
            or expected_replay_ref != discovery.replay_ref
            or discovery.discovery_authority_ref not in unit.determinant_refs):
        raise S04I05ReceptionError("unit/native discovery authority or replay identity mismatch")
    _require_pinned_frontier(discovery, expected_replay_ref)
    proposals = tuple(proposal_units)
    supplied_parents = tuple(parent_handoffs)
    if parent_handoff is not None:
        if supplied_parents:
            raise S04I05ReceptionError("use one parent_handoff or plural parent_handoffs")
        supplied_parents = (parent_handoff,)
    declared_parents = {ref for ref in unit.determinant_refs
                        if ref.kind == "C11Internal:DiscoveryBranchReplayBinding"}
    if not discovery.receipts:
        # A genuinely empty declared grammar is a complete scheduler unit,
        # but has no role, empirical fact, or positive recruitment evidence.
        if (candidate_receipt_ref is not None or query_role is not None
                or proposals or supplied_parents or declared_parents
                or next_handoff is not None):
            raise S04I05ReceptionError("zero-candidate frontier cannot supply selected role, ancestry or proposal")
        outcome = AdaptiveUnitOutcome(
            unit_ref=unit.unit_ref, sealed_result_ref=expected_replay_ref,
            proposal_basis_ref=expected_replay_ref,
            unit_result_state="I05_COMPLETE_DECLARED_FRONTIER__ZERO_CANDIDATES",
        )
        check()
        return None, None, outcome
    # Receipt-only closure is explicit, not an exception-to-positive
    # fallback. It preserves native fates whose shape/measure is outside
    # S04's RAW scalar contract, without manufacturing a descriptive fact.
    selected = [r for r in discovery.receipts if r.ref == candidate_receipt_ref]
    if len(selected) != 1:
        raise S04I05ReceptionError("candidate receipt not uniquely present in I05 frontier")
    receipt = selected[0]
    if query_role is None:
        if proposals or next_handoff is not None:
            raise S04I05ReceptionError("native receipt-only closure cannot recruit a child")
        observed = role = None
    else:
        observed, role = receive_s04_i05_role(
            discovery=discovery, candidate_receipt_ref=candidate_receipt_ref,
            query_role=query_role,
        )
    releases = tuple(_ref(ref, "release") for ref in receipt.source_release_refs)
    # A resumed recursively issued native operation must actually consume
    # its persisted parent, not merely carry an unconnected hash in the unit.
    ancestral = tuple(_ref(ref, "branch ancestry") for ref in receipt.branch_or_parent_ancestry_refs)
    ancestry_parents = {ref for ref in ancestral
                        if ref.kind == "C11Internal:DiscoveryBranchReplayBinding"}
    for parent in supplied_parents:
        _require_handoff_material(parent, "parent")
        if (parent.winning_predicate.ref not in unit.determinant_refs
                or parent.source_release_refs != releases):
            raise S04I05ReceptionError("recursive unit lost exact issued parent handoff")
    supplied_refs = {parent.ref for parent in supplied_parents}
    if (len(supplied_refs) != len(supplied_parents)
            or supplied_refs != declared_parents or supplied_refs != ancestry_parents):
        raise S04I05ReceptionError("recursive unit lost exact issued parent handoff census")
    if len(supplied_parents) > 1 or discovery_authority is not None:
        # The candidate commits ancestry refs, not the binding of each parent
        # ref to the actual grammar atom. Require the issued grammar preimage
        # for plural ancestry without minting it.
        if (type(discovery_authority) is not DiscoveryAuthority
                or discovery_authority.ref != discovery.discovery_authority_ref
                or semantic_hash(discovery_authority.semantic_projection()) != discovery_authority.content_hash
                or _ref(discovery_authority.candidate_grammar_ref, "issued grammar") != discovery.candidate_grammar_ref
                or semantic_hash(discovery_authority.candidate_universe_definition)
                    != discovery.candidate_grammar_ref.content_hash):
            raise S04I05ReceptionError("multi-parent reception requires exact issued grammar preimage")
        atoms = discovery_authority.candidate_universe_definition["atoms"]
        for parent in supplied_parents:
            bindings = [atom for atom in atoms if parent.ref in {
                _ref(ref, "atom ancestry") for ref in atom.get("ancestry_refs", ())}]
            if (not bindings or any(atom["kind"] != "BRANCH"
                    or _ref(atom["predicate_ref"], "parent atom predicate")
                        != parent.winning_predicate.ref for atom in bindings)):
                raise S04I05ReceptionError("parent handoff not bound to issued branch atom")
    if proposals and observed.material()["state"] != "SUPPORTED_SAMPLE_DESCRIPTIVE":
        raise S04I05ReceptionError("held role cannot supply positive proposal evidence")
    family = receipt.candidate_identity["family"]
    if next_handoff is not None or (proposals and family in RECURSIVE_BRANCH_FAMILIES):
        _require_handoff_material(next_handoff, "winning")
        baseline_refs = [_ref(item["predicate_ref"], "baseline role")
                         for item in receipt.candidate_identity["query_roles"]
                         if item["role"] == "BASELINE"]
        if (family not in RECURSIVE_BRANCH_FAMILIES
                or type(next_handoff) is not RecursiveBranchHandoff
                or receipt.typed_state != "DISCOVERED_RESULT_SUPPORTED"
                or next_handoff.receipt_ref != receipt.ref
                or baseline_refs != [next_handoff.immediate_parent_branch_ref]
                or canonical_json(next_handoff.deterministic_parameters["candidate_identity"])
                    != canonical_json(receipt.candidate_identity)
                or next_handoff.discovery_authority_ref != discovery.discovery_authority_ref
                or next_handoff.evaluated_frontier_ref != discovery.evaluated_frontier_ref
                or next_handoff.source_release_refs != releases
                or next_handoff.branch_replay_binding.candidate_universe_ref_or_typed_absence != discovery.candidate_grammar_ref
                or next_handoff.winning_predicate.ref != _ref(receipt.winning_predicate_ref, "winner")
                or next_handoff.winning_predicate.ref != _ref(role.material()["predicate_ref"], "selected role predicate")):
            raise S04I05ReceptionError("recursive proposal requires native winning handoff and condition role")
    for child in proposals:
        if (type(child) is not AdaptiveExplorationUnit
                or child.parent_unit_ref != unit.unit_ref
                or child.generation != unit.generation + 1
                or expected_replay_ref not in child.determinant_refs
                or role.ref not in child.determinant_refs
                or (next_handoff is not None and (
                    next_handoff.ref not in child.determinant_refs
                    or next_handoff.winning_predicate.ref not in child.determinant_refs))):
            raise S04I05ReceptionError("child proposal must bind exact parent evidence")
    outcome = AdaptiveUnitOutcome(
        unit_ref=unit.unit_ref,
        sealed_result_ref=expected_replay_ref,
        proposal_basis_ref=role.ref if role is not None else receipt.ref,
        # Never report a selected candidate's VALID_EMPTY as emptiness of
        # the complete sealed frontier. No projection in receipt-only mode.
        unit_result_state=("I05_COMPLETE_FRONTIER__SELECTED_" + receipt.typed_state
                           + ("__NATIVE_RECEIPT_ONLY" if role is None else "")),
        proposal_units=proposals,
    )
    check()
    return observed, role, outcome


__all__ = [
    "CONTRACT", "S04I05ReceptionError", "S04I05RoleKnowledge",
    "receive_s04_i05_role", "receive_s04_i05_adaptive_outcome",
    "I05_RECONCILIATION_CONTRACT", "reconcile_i05_frontier_and_recursive_roles",
    "V551J_PACKET_CONTRACT", "V551J_SIDECAR_CONTRACT", "V551JComponentCertification",
    "V551JReviewOnlySidecar", "V551JJointPacket", "issue_v551j_joint_packet", "diff_v551j_packets",
]

# ===========================================================================
# Order 7 / T21: Finite I05 Frontier Coverage & Recursive Role Reconciliation
# ===========================================================================

I05_RECONCILIATION_CONTRACT = "S04_T21_I05_FRONTIER_AND_RECURSIVE_ROLE_RECONCILIATION@1.0.0"
EMPTY_ELIGIBLE_DISCOVERY_STATES = frozenset({
    "DISCOVERED_RESULT_VALID_EMPTY",
    "DISCOVERED_RESULT_ZERO_SUPPORT",
    "DISCOVERED_RESULT_OBSERVED_ZERO",
    "DISCOVERED_RESULT_ZERO_OVERLAP",
})


def reconcile_i05_frontier_and_recursive_roles(
    *,
    discovery: ExactBoundedDiscoveryResult,
    discovery_authority: DiscoveryAuthority,
    expected_candidate_ids: tuple[str, ...] | None = None,
    recursive_handoffs: tuple[Any, ...] = (),
    parent_handoffs_by_candidate: Mapping[str, tuple[Any, ...]] | None = None,
    require_complete_coverage: bool = True,
) -> dict[str, Any]:
    """Reconcile an authorized finite I05 frontier into disjoint supported / eligible_empty / rejected / untested sets (T21).

    Carries full query-role identity into S04 and recursive consumers.
    Refuses unknown role, alien receipt, stale/wrong-release parent, and truncated
    coverage disguised as complete. Never turns an untested candidate into a measured null.
    """
    from rawlsing_next.pre553_recursive_handoff import RecursiveBranchHandoff

    if type(require_complete_coverage) is not bool:
        raise S04I05ReceptionError("T21 require_complete_coverage must be exact bool")
    if type(discovery) is not ExactBoundedDiscoveryResult:
        raise S04I05ReceptionError("T21 exact ExactBoundedDiscoveryResult required")
    if type(discovery_authority) is not DiscoveryAuthority:
        raise S04I05ReceptionError("T21 exact DiscoveryAuthority required")
    if (discovery.discovery_authority_ref != discovery_authority.ref
            or semantic_hash(discovery_authority.semantic_projection()) != discovery_authority.content_hash
            or _ref(discovery_authority.candidate_grammar_ref, "grammar") != discovery.candidate_grammar_ref):
        raise S04I05ReceptionError("T21 discovery result and DiscoveryAuthority mismatch")

    receipt_by_cid: dict[str, Any] = {}
    for rec in discovery.receipts:
        if (semantic_hash(rec.semantic_projection()) != rec.content_hash
                or _ref(rec.evaluated_frontier_ref, "frontier") != discovery.evaluated_frontier_ref
                or _ref(rec.discovery_authority_ref, "authority") != discovery.discovery_authority_ref):
            raise S04I05ReceptionError("T21 alien or hash-drifted candidate receipt in frontier")
        raw_cid = rec.candidate_identity.get("candidate_id") if isinstance(rec.candidate_identity, Mapping) else None
        if type(raw_cid) is not str or not raw_cid.strip():
            raise S04I05ReceptionError(f"T21 candidate_id must be nonempty str, got {raw_cid!r}")
        cid = raw_cid.strip()
        if cid in receipt_by_cid:
            raise S04I05ReceptionError(f"T21 duplicate candidate_id: {cid!r}")
        receipt_by_cid[cid] = rec

    declared_cids = (
        tuple(expected_candidate_ids)
        if expected_candidate_ids is not None
        else tuple(sorted(receipt_by_cid.keys()))
    )
    if len(set(declared_cids)) != len(declared_cids):
        raise S04I05ReceptionError("T21 duplicate expected_candidate_ids")
    foreign = set(receipt_by_cid.keys()) - set(declared_cids)
    if foreign:
        raise S04I05ReceptionError(f"T21 alien candidate receipts outside declared frontier: {sorted(foreign)}")

    supported: list[str] = []
    eligible_empty: list[str] = []
    rejected: list[str] = []
    untested: list[str] = []
    role_receptions: dict[str, dict[str, Any]] = {}

    for cid in declared_cids:
        rec = receipt_by_cid.get(cid)
        if rec is None or rec.coverage_state not in TERMINAL_COVERAGE_STATES:
            untested.append(cid)
            continue
        q_roles = rec.candidate_identity.get("query_roles")
        if not isinstance(q_roles, (list, tuple)) or not q_roles:
            raise S04I05ReceptionError(f"T21 candidate {cid} missing query_roles")

        if not isinstance(rec.support_uncertainty_state, Mapping):
            raise S04I05ReceptionError(f"T21 candidate {cid} missing support_uncertainty_state mapping")
        sup_unc = rec.support_uncertainty_state
        fact_states = tuple(sup_unc.get("fact_states", ()))
        raw_denoms = tuple(sup_unc.get("raw_denominators", ()))
        if (not fact_states
                or len(fact_states) != len(raw_denoms)
                or any(type(st) is not str for st in fact_states)
                or any(type(d) is not int or d < 0 for d in raw_denoms)):
            raise S04I05ReceptionError(f"T21 candidate {cid} malformed fact_states/raw_denominators")
        for st_i, d_i in zip(fact_states, raw_denoms):
            if st_i == "ZERO_SUPPORT" and d_i != 0:
                raise S04I05ReceptionError(
                    f"T21_CONTRADICTORY_ZERO_SUPPORT_POSITIVE_DENOMINATOR:{cid}:denom={d_i}"
                )
            if st_i == "SUPPORTED" and d_i <= 0:
                raise S04I05ReceptionError(
                    f"T21_CONTRADICTORY_SUPPORTED_NONPOSITIVE_DENOMINATOR:{cid}:denom={d_i}"
                )
        is_eligible_empty = (
            rec.typed_state in ("VALID_EMPTY", *EMPTY_ELIGIBLE_DISCOVERY_STATES)
            and any(st_i == "ZERO_SUPPORT" and d_i == 0 for st_i, d_i in zip(fact_states, raw_denoms))
        )
        if rec.typed_state == "DISCOVERED_RESULT_SUPPORTED":
            if any(st_i != "SUPPORTED" or d_i <= 0 for st_i, d_i in zip(fact_states, raw_denoms)):
                raise S04I05ReceptionError(f"T21 supported candidate {cid} carries non-supported role fact")
            supported.append(cid)
        elif is_eligible_empty:
            eligible_empty.append(cid)
        else:
            rejected.append(cid)

        per_role: dict[str, Any] = {}
        for qr_item in q_roles:
            role_name = qr_item.get("role") if isinstance(qr_item, Mapping) else None
            if type(role_name) is not str or not role_name.strip():
                raise S04I05ReceptionError(f"T21 malformed role entry on {cid}")
            if rec.typed_state in ("DISCOVERED_RESULT_SUPPORTED", "VALID_EMPTY", *EMPTY_ELIGIBLE_DISCOVERY_STATES):
                try:
                    obs, role_k = receive_s04_i05_role(
                        discovery=discovery,
                        candidate_receipt_ref=rec.ref,
                        query_role=role_name,
                    )
                    per_role[role_name] = {
                        "observed_ref": obs.ref.as_dict(),
                        "role_knowledge_ref": role_k.ref.as_dict(),
                        "predicate_ref": role_k.material()["predicate_ref"],
                        "query_role": role_k.material()["query_role"],
                    }
                except S04I05ReceptionError:
                    if rec.typed_state == "DISCOVERED_RESULT_SUPPORTED":
                        raise
        role_receptions[cid] = per_role

    full_evaluated = (discovery.covered_candidate_count == discovery.candidate_count == len(discovery.receipts))
    if require_complete_coverage and (untested or not full_evaluated):
        raise S04I05ReceptionError(
            f"T21_TRUNCATED_FRONTIER_COVERAGE_REFUSED:untested={untested},full={full_evaluated}"
        )

    # Verify disjointness & full partition conservation
    buckets = (set(supported), set(eligible_empty), set(rejected), set(untested))
    if sum(len(b) for b in buckets) != len(declared_cids) or set().union(*buckets) != set(declared_cids):
        raise S04I05ReceptionError("T21 frontier partition failed disjointness/conservation")

    # Verify recursive handoffs & parent records
    verified_handoffs: list[dict[str, Any]] = []
    for ho in recursive_handoffs:
        if type(ho) is not RecursiveBranchHandoff:
            raise S04I05ReceptionError("T21 exact RecursiveBranchHandoff required")
        matched_recs = [r for r in discovery.receipts if r.ref == ho.receipt_ref]
        if len(matched_recs) != 1:
            raise S04I05ReceptionError("T21 alien recursive handoff receipt_ref not in frontier")
        mrec = matched_recs[0]
        mcid = str(mrec.candidate_identity["candidate_id"])
        if (ho.discovery_authority_ref != discovery.discovery_authority_ref
                or ho.evaluated_frontier_ref != discovery.evaluated_frontier_ref
                or ho.source_release_refs != tuple(_ref(r, "rel") for r in mrec.source_release_refs)):
            raise S04I05ReceptionError(f"T21 stale or mismatched recursive handoff closure on {mcid}")
        cond_roles = [
            qr for qr in mrec.candidate_identity["query_roles"]
            if _ref(qr["predicate_ref"], "role pred") == ho.winning_predicate.ref
        ]
        if len(cond_roles) != 1:
            raise S04I05ReceptionError(f"T21 recursive handoff lost winning query_role binding on {mcid}")
        verified_handoffs.append({
            "candidate_id": mcid,
            "handoff_ref": ho.ref.as_dict(),
            "winning_query_role": cond_roles[0]["role"],
            "winning_predicate_ref": ho.winning_predicate.ref.as_dict(),
            "immediate_parent_branch_ref": ho.immediate_parent_branch_ref.as_dict(),
        })

    if parent_handoffs_by_candidate is not None and not isinstance(parent_handoffs_by_candidate, Mapping):
        raise S04I05ReceptionError("T21 parent_handoffs_by_candidate must be Mapping or None")
    parent_map = dict(parent_handoffs_by_candidate or {})
    for cid in parent_map:
        if cid not in receipt_by_cid:
            raise S04I05ReceptionError(f"T21 parent handoff mapped to unknown candidate {cid}")
    anc_by_cid: dict[str, set[ExactRef]] = {
        cid: {
            _ref(a, "anc")
            for a in rec.branch_or_parent_ancestry_refs
            if _ref(a, "anc").kind == "C11Internal:DiscoveryBranchReplayBinding"
        }
        for cid, rec in receipt_by_cid.items()
    }
    atoms = discovery_authority.candidate_universe_definition.get("atoms", ())
    for cid in sorted(set(parent_map.keys()) | {k for k, v in anc_by_cid.items() if v}):
        rec = receipt_by_cid[cid]
        anc_bindings = anc_by_cid[cid]
        if cid not in parent_map:
            raise S04I05ReceptionError(f"T21_MISSING_PARENT_ANCESTRY_HANDOFFS:{cid}")
        parents = parent_map[cid]
        if not isinstance(parents, (tuple, list)):
            raise S04I05ReceptionError(f"T21 parent handoffs for {cid} must be tuple or list")
        rec_rels = tuple(_ref(r, "rel") for r in rec.source_release_refs)
        sup_refs = set()
        for p_ho in parents:
            if type(p_ho) is not RecursiveBranchHandoff:
                raise S04I05ReceptionError("T21 parent must be RecursiveBranchHandoff")
            if p_ho.source_release_refs != rec_rels:
                raise S04I05ReceptionError(f"T21_STALE_PARENT_RELEASE_MISMATCH:{cid}")
            atom_hits = [
                at for at in atoms
                if p_ho.ref in {_ref(x, "at_anc") for x in at.get("ancestry_refs", ())}
                and at.get("kind") == "BRANCH"
                and _ref(at["predicate_ref"], "at_pred") == p_ho.winning_predicate.ref
            ]
            if not atom_hits:
                raise S04I05ReceptionError(f"T21_STALE_OR_UNBOUND_PARENT_HANDOFF:{cid}")
            sup_refs.add(p_ho.ref)
        if sup_refs != anc_bindings:
            raise S04I05ReceptionError(f"T21_PARENT_ANCESTRY_CENSUS_MISMATCH:{cid}")

    payload = {
        "contract": I05_RECONCILIATION_CONTRACT,
        "discovery_authority_ref": discovery.discovery_authority_ref.as_dict(),
        "evaluated_frontier_ref": discovery.evaluated_frontier_ref.as_dict(),
        "coverage_state": (
            "COMPLETE_AUTHORIZED_FRONTIER"
            if not untested and full_evaluated
            else "PARTIAL_FRONTIER__UNTESTED_RETAINED_PENDING"
        ),
        "total_declared_candidates": len(declared_cids),
        "supported": tuple(supported),
        "eligible_empty": tuple(eligible_empty),
        "rejected": tuple(rejected),
        "untested_pending": tuple(untested),
        "untested_counted_as_measured_null": False,
        "role_receptions": role_receptions,
        "verified_recursive_handoffs": tuple(verified_handoffs),
    }
    return {**payload, "content_hash": semantic_hash(payload)}



# ===========================================================================
# Order 8 / T31: V551J Certified Joint Packet, Review-Only Sidecar & V551J-D Diff
# ===========================================================================

import json
from typing import Sequence
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry, Pre553AuthorityError
from rawlsing_next.pre553_empirical_objects import AuthorityRef

V551J_PACKET_CONTRACT = "S04_T31_V551J_JOINT_PACKET@1.0.0"
V551J_SIDECAR_CONTRACT = "S04_T31_V551J_REVIEW_ONLY_SIDECAR@1.0.0"
V551J_REQUIRED_5_RISK_COLUMNS = (
    "raw_universe_n",
    "eligible_frame_n",
    "co_asked_n",
    "co_answered_joint_n",
    "outside_conditioned_n",
)


def _req_clean_str_t31(val: object, label: str) -> str:
    if type(val) is not str or not val or val != val.strip():
        raise S04I05ReceptionError(f"{label} must be a non-empty unpadded str")
    return val


@dataclass(frozen=True)
class V551JComponentCertification:
    component_id: str
    role_index: int
    authority_snapshot_ref: AuthorityRef
    component_denominator_n: int

    def __post_init__(self) -> None:
        _req_clean_str_t31(self.component_id, "component_id")
        if type(self.role_index) is not int or self.role_index < 0:
            raise S04I05ReceptionError("role_index must be a non-negative exact int")
        if type(self.authority_snapshot_ref) is not AuthorityRef:
            raise S04I05ReceptionError("authority_snapshot_ref must be an AuthorityRef")
        if type(self.component_denominator_n) is not int or self.component_denominator_n <= 0:
            raise S04I05ReceptionError("component_denominator_n must be a positive exact int")

    def as_dict(self) -> dict[str, Any]:
        return {
            "component_id": self.component_id,
            "role_index": self.role_index,
            "authority_snapshot_ref": self.authority_snapshot_ref.as_dict(),
            "component_denominator_n": self.component_denominator_n,
        }


@dataclass(frozen=True)
class V551JReviewOnlySidecar:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        doc = json.loads(self.payload_json)
        if (
            type(doc) is not dict
            or doc.get("contract") != V551J_SIDECAR_CONTRACT
            or doc.get("positive_authority_granted") is not False
            or canonical_json(doc) != self.payload_json
            or semantic_hash(doc) != self.content_hash
        ):
            raise S04I05ReceptionError("V551JReviewOnlySidecar identity mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            V551J_SIDECAR_CONTRACT,
            f"urn:rawlsing:s04:v551j-sidecar:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return json.loads(self.payload_json)


@dataclass(frozen=True)
class V551JJointPacket:
    payload_json: str
    content_hash: str
    review_only_sidecar: V551JReviewOnlySidecar

    def __post_init__(self) -> None:
        doc = json.loads(self.payload_json)
        if (
            type(doc) is not dict
            or doc.get("contract") != V551J_PACKET_CONTRACT
            or canonical_json(doc) != self.payload_json
            or semantic_hash(doc) != self.content_hash
            or type(self.review_only_sidecar) is not V551JReviewOnlySidecar
            or doc.get("review_only_sidecar_ref") != self.review_only_sidecar.ref.as_dict()
        ):
            raise S04I05ReceptionError("V551JJointPacket identity mismatch")

    @property
    def ref(self) -> ExactRef:
        return ExactRef(
            V551J_PACKET_CONTRACT,
            f"urn:rawlsing:s04:v551j-packet:sha256:{self.content_hash}",
            self.content_hash,
        )

    def material(self) -> dict[str, Any]:
        return json.loads(self.payload_json)


def issue_v551j_joint_packet(
    *,
    ordered_components: Sequence[V551JComponentCertification],
    outside_family_conditioners: Sequence[str],
    five_risk_columns: Mapping[str, int],
    e0_parent_ref: ExactRef,
    e2_parent_ref: ExactRef,
    respondent_joint_membership: Mapping[str, Sequence[str]],
    scope_binding: Mapping[str, Any],
    authority_registry: AuthorityRegistry,
    certification_grade: str = "CERTIFIED_ALLOW",
    review_notes: Sequence[str] = (),
) -> V551JJointPacket:
    """Issue an ordered V551J joint packet binding component certifications, 5 risk
    denominators, E0/E2 parent refs, exact respondent-to-cell links, and a non-issuing
    REVIEW-ONLY evidence-preservation sidecar.
    """
    if certification_grade not in ("CERTIFIED_ALLOW", "REVIEW_ONLY"):
        raise S04I05ReceptionError("certification_grade must be CERTIFIED_ALLOW or REVIEW_ONLY")
    from rawlsing_next.pre553_s04_dhikr_comparative import V549_V550_CLOUD_CONTRACT
    if type(e0_parent_ref) is not ExactRef or type(e2_parent_ref) is not ExactRef:
        raise S04I05ReceptionError("e0_parent_ref and e2_parent_ref must be ExactRef objects")
    if e0_parent_ref == e2_parent_ref:
        raise S04I05ReceptionError("e0_parent_ref and e2_parent_ref must be distinct empirical parent refs")
    for p_lbl, p_ref in (("e0_parent_ref", e0_parent_ref), ("e2_parent_ref", e2_parent_ref)):
        if p_ref.kind in (V549_V550_CLOUD_CONTRACT, V551J_SIDECAR_CONTRACT):
            raise S04I05ReceptionError(f"{p_lbl} cannot reference derived cloud or review-only sidecar {p_ref.kind!r}")
    if type(authority_registry) is not AuthorityRegistry:
        raise S04I05ReceptionError("authority_registry must be an AuthorityRegistry")

    if not isinstance(ordered_components, (tuple, list)) or len(ordered_components) < 2:
        raise S04I05ReceptionError("ordered_components must contain >= 2 V551JComponentCertification items")
    comp_ids: list[str] = []
    for idx, comp in enumerate(ordered_components):
        if type(comp) is not V551JComponentCertification:
            raise S04I05ReceptionError("ordered_components items must be V551JComponentCertification")
        if comp.role_index != idx:
            raise S04I05ReceptionError(
                f"ordered component role_index mismatch at pos {idx}: got {comp.role_index}"
            )
        if comp.component_id in comp_ids:
            raise S04I05ReceptionError(f"duplicate component_id {comp.component_id!r}")
        comp_ids.append(comp.component_id)
        if certification_grade == "CERTIFIED_ALLOW":
            try:
                snap = authority_registry.resolve_exact(comp.authority_snapshot_ref).snapshot
            except Pre553AuthorityError as exc:
                raise S04I05ReceptionError(
                    f"component {comp.component_id!r} authority missing in registry: {exc}"
                ) from exc
            if getattr(snap, "decision_state", None) != "ALLOW":
                raise S04I05ReceptionError(
                    f"component {comp.component_id!r} lacks active ALLOW authority in registry"
                )

    if not isinstance(outside_family_conditioners, (tuple, list)):
        raise S04I05ReceptionError("outside_family_conditioners must be a sequence")
    out_conds = tuple(_req_clean_str_t31(c, "outside_conditioner") for c in outside_family_conditioners)
    if len(set(out_conds)) != len(out_conds) or (set(out_conds) & set(comp_ids)):
        raise S04I05ReceptionError(
            "outside_family_conditioners must be distinct and strictly outside ordered_components"
        )

    if not isinstance(five_risk_columns, Mapping) or set(five_risk_columns.keys()) != set(V551J_REQUIRED_5_RISK_COLUMNS):
        raise S04I05ReceptionError(f"five_risk_columns must supply exact keys {V551J_REQUIRED_5_RISK_COLUMNS}")
    risk_cols: dict[str, int] = {}
    for k in V551J_REQUIRED_5_RISK_COLUMNS:
        v = five_risk_columns[k]
        if type(v) is not int or v < 0:
            raise S04I05ReceptionError(f"five_risk_columns[{k!r}] must be a non-negative exact int")
        risk_cols[k] = v
    if not (
        risk_cols["outside_conditioned_n"]
        <= risk_cols["co_answered_joint_n"]
        <= risk_cols["co_asked_n"]
        <= risk_cols["eligible_frame_n"]
        <= risk_cols["raw_universe_n"]
    ):
        raise S04I05ReceptionError("five_risk_columns violates monotone risk-set nesting")
    for comp in ordered_components:
        if not (risk_cols["outside_conditioned_n"] <= comp.component_denominator_n <= risk_cols["raw_universe_n"]):
            raise S04I05ReceptionError(
                f"component {comp.component_id!r} denominator {comp.component_denominator_n} violates "
                f"[outside_conditioned_n={risk_cols['outside_conditioned_n']}, raw_universe_n={risk_cols['raw_universe_n']}]"
            )

    if not isinstance(scope_binding, Mapping):
        raise S04I05ReceptionError("scope_binding must be a mapping")
    clean_scope: dict[str, str] = {}
    for sk in ("source_id", "edition_sha256", "partition_id", "authority_epoch", "risk_set_id"):
        sv = _req_clean_str_t31(scope_binding.get(sk), f"scope_binding[{sk!r}]")
        clean_scope[sk] = sv
    if len(clean_scope["edition_sha256"]) != 64 or any(c not in "0123456789abcdef" for c in clean_scope["edition_sha256"]):
        raise S04I05ReceptionError("scope_binding['edition_sha256'] must be 64 lowercase hex chars")

    if not isinstance(respondent_joint_membership, Mapping):
        raise S04I05ReceptionError("respondent_joint_membership must map respondent_id -> ordered cell tuple")
    arity = len(ordered_components)
    agg_counts: dict[str, int] = {}
    normalized_links: dict[str, list[str]] = {}
    for raw_rid, raw_cell in sorted(respondent_joint_membership.items()):
        rid = _req_clean_str_t31(raw_rid, "respondent_id")
        if not isinstance(raw_cell, (tuple, list)) or len(raw_cell) != arity:
            raise S04I05ReceptionError(f"respondent {rid!r} cell arity must equal {arity}")
        cell_vals = [_req_clean_str_t31(v, f"cell[{rid}]") for v in raw_cell]
        cell_key = canonical_json(cell_vals)
        agg_counts[cell_key] = agg_counts.get(cell_key, 0) + 1
        normalized_links[rid] = cell_vals

    if len(normalized_links) != risk_cols["outside_conditioned_n"]:
        raise S04I05ReceptionError(
            f"respondent_joint_membership size {len(normalized_links)} != outside_conditioned_n {risk_cols['outside_conditioned_n']}"
        )

    membership_link_digest = semantic_hash(normalized_links)
    aggregate_cell_digest = semantic_hash(agg_counts)

    if not isinstance(review_notes, (tuple, list)):
        raise S04I05ReceptionError("review_notes must be a tuple or list of clean strings")
    notes = [_req_clean_str_t31(n, "review_note") for n in review_notes]
    sidecar_doc = {
        "contract": V551J_SIDECAR_CONTRACT,
        "grade": "REVIEW_ONLY_NONCERTIFIED_EVIDENCE",
        "positive_authority_granted": False,
        "scope_binding": clean_scope,
        "ordered_component_ids": comp_ids,
        "aggregate_cell_counts": dict(sorted(agg_counts.items())),
        "membership_link_digest": membership_link_digest,
        "review_notes": notes,
    }
    sidecar = V551JReviewOnlySidecar(canonical_json(sidecar_doc), semantic_hash(sidecar_doc))

    state_token = (
        "VALID_EMPTY"
        if risk_cols["outside_conditioned_n"] == 0
        else ("CERTIFIED_SUPPORTED" if certification_grade == "CERTIFIED_ALLOW" else "REVIEW_ONLY_HELD")
    )

    packet_doc = {
        "contract": V551J_PACKET_CONTRACT,
        "producer_contract": "PRODUCER_LEG_2_V551J_JOINT_PACKET",
        "certification_grade": certification_grade,
        "positive_authority_granted": certification_grade == "CERTIFIED_ALLOW",
        "typed_state": state_token,
        "scope_binding": clean_scope,
        "ordered_components": [c.as_dict() for c in ordered_components],
        "outside_family_conditioners": list(out_conds),
        "five_risk_columns": risk_cols,
        "e0_parent_ref": e0_parent_ref.as_dict(),
        "e2_parent_ref": e2_parent_ref.as_dict(),
        "aggregate_cell_counts": dict(sorted(agg_counts.items())),
        "aggregate_cell_digest": aggregate_cell_digest,
        "respondent_count": len(normalized_links),
        "membership_link_digest": membership_link_digest,
        "review_only_sidecar_ref": sidecar.ref.as_dict(),
    }
    return V551JJointPacket(canonical_json(packet_doc), semantic_hash(packet_doc), sidecar)


def diff_v551j_packets(left: V551JJointPacket, right: V551JJointPacket) -> dict[str, Any]:
    """V551J-D cross-run semantic packet difference audit (ZAK02:T:0022).

    Detects respondent-link swaps even when cell-count aggregates are 100% identical.
    """
    if type(left) is not V551JJointPacket or type(right) is not V551JJointPacket:
        raise S04I05ReceptionError("diff_v551j_packets requires two V551JJointPacket instances")
    lm = left.material()
    rm = right.material()
    agg_eq = lm["aggregate_cell_digest"] == rm["aggregate_cell_digest"]
    links_eq = lm["membership_link_digest"] == rm["membership_link_digest"]
    comps_eq = lm["ordered_components"] == rm["ordered_components"]
    risk_eq = lm["five_risk_columns"] == rm["five_risk_columns"]
    return {
        "packets_identical": left.content_hash == right.content_hash,
        "aggregates_equal": agg_eq,
        "respondent_links_equal": links_eq,
        "ordered_components_equal": comps_eq,
        "five_risk_columns_equal": risk_eq,
        "detectable_difference": not (agg_eq and links_eq and comps_eq and risk_eq),
    }
