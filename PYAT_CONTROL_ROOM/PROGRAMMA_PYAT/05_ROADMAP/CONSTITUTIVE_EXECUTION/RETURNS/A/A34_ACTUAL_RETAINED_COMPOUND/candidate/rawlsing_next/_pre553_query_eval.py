"""Exact denominator, target, measure and EmpiricalFact construction for PRE553 I03."""
from dataclasses import replace
import sys

from rawlsing_next.pre553_empirical_objects import URN_PREFIX
from rawlsing_next._pre553_query_common import *
from rawlsing_next._pre553_query_predicate import (
    _compile_derived_branch_memberships,
    _CountryRoutingLookup, UnresolvedConditionMember,
    _eval_predicate,
    _question_matches,
    _select_respondent_events,
    _validate_public_object_authorities,
)


class _UsedObjectAccumulator(list[CanonicalSemanticObject | C11InternalRecord | _EventRead]):
    """Append-compatible exact-ref deduplication for evaluation provenance."""

    def __init__(self) -> None:
        super().__init__()
        self._seen_keys: set[str] = set()

    def append(self, obj: CanonicalSemanticObject | C11InternalRecord | _EventRead) -> None:
        key = obj.ref.key
        if key in self._seen_keys:
            return
        self._seen_keys.add(key)
        super().append(obj)

    def extend(self, objects: Iterable[CanonicalSemanticObject | C11InternalRecord | _EventRead]) -> None:
        for obj in objects:
            self.append(obj)

    def extend_packed_constituents(self,kind,identities):
        # Only a previously proved canonical 32-byte ID can use this
        # path. Explicit/noncanonical refs retain the validating constructor.
        for packed in identities:
            if type(packed) is bytes and len(packed)==32:
                identity=_constituent_identity_unpack(kind,packed)
                key="|".join(identity)
                if key not in self._seen_keys:
                    self._seen_keys.add(key)
                    super().append(_ConstituentEvidenceRef(identity))
            else:
                self.append(_ConstituentEvidenceRef(_constituent_identity_unpack(kind,packed)))

    def canonical_objects(self):
        # Re-read actual references at the final proof boundary; do NOT
        # treat the earlier dedup keys as an attestation of unchanged data.
        # Preserve the incumbent last-wins final dictionary and key ordering.
        by_key={obj.ref.key:obj for obj in self}
        return tuple(by_key[key] for key in sorted(by_key))


class _UsedAuthorityAccumulator(list[AuthorityRef]):
    """Append-compatible exact-authority deduplication for evaluation closure."""

    def __init__(self) -> None:
        super().__init__()
        self._seen_keys: set[str] = set()

    def append(self, ref: AuthorityRef) -> None:
        if ref.key in self._seen_keys:
            return
        self._seen_keys.add(ref.key)
        super().append(ref)

    def extend(self, refs: Iterable[AuthorityRef]) -> None:
        for ref in refs:
            self.append(ref)


def _routing_fact_for(
    respondent: RespondentIdentity,
    index: _ReleaseIndex,
    *,
    target_ref: ExactRef,
    risk_set_ref: ExactRef,
    registry: AuthorityRegistry,
    used: list[CanonicalSemanticObject | C11InternalRecord | _EventRead],
    used_auth: list[AuthorityRef],
) -> RoutingEligibilityFact:
    if index.routing_lookup is not None:
        lookup=index.routing_lookup
        select=lookup.select if type(lookup) is _CountryRoutingLookup else lookup
        routing_rows=select(respondent=respondent.ref.key,target=target_ref.key,
                            risk_set=risk_set_ref.key)
    else:
        routing_rows = index.routing_by_respondent[respondent.ref.key]
    matches = [
        fact for fact in routing_rows
        if _question_matches(fact, target_ref)
        and _ref_field(fact, "risk_set_ref") == risk_set_ref
    ]
    if not matches:
        raise EmpiricalQueryResolutionError(
            "exact routing/risk-set membership fact is unavailable; absence is not zero membership"
        )
    states = {(fact.routing_state, fact.applicability_state) for fact in matches}
    member_sets = {_ref_field(fact, "member_set_replay_ref").key for fact in matches}
    if len(states) != 1 or len(member_sets) != 1:
        raise EmpiricalQueryResolutionError(
            "conflicting exact routing/risk-set facts for one respondent and target"
        )
    routing_authority_seen = False
    for fact in matches:
        used.append(fact)
        refs = _validate_public_object_authorities(fact, registry)
        used_auth.extend(refs)
        if any(registry.resolve_exact(ref).snapshot.authority_kind == "ROUTING_RISK_SET" for ref in refs):
            routing_authority_seen = True
    if not routing_authority_seen:
        raise Pre553AuthorityError("routing/risk-set fact lacks exact ROUTING_RISK_SET authority")
    return sorted(matches, key=lambda fact: fact.ref.key)[0]


def _risk_membership(
    routing_states: Sequence[str],
    *,
    profile: _ExecutionProfile,
) -> tuple[bool, bool]:
    """Return membership from routing states already resolved and authority-validated."""
    statuses = [str(state) for state in routing_states]
    for state in statuses:
        if state in UNRESOLVED_ROUTING_STATES:
            raise EmpiricalQueryResolutionError(
                "routing/risk-set state is unresolved; it may not be coerced to nonmembership"
            )
        if state not in ELIGIBLE_ROUTING_STATES | EXPLICIT_NONMEMBER_ROUTING_STATES:
            raise EmpiricalQueryResolutionError(f"unknown exact routing state {state!r}")

    if profile.risk_set_type == "COMMON_ELIGIBLE_RISK_SET":
        member = all(state in ELIGIBLE_ROUTING_STATES for state in statuses)
    elif len(statuses) != 1:
        if len(set(statuses)) != 1:
            raise EmpiricalQueryResolutionError(
                "multi-target non-common risk set has target-specific membership disagreement"
            )
        member = statuses[0] in ELIGIBLE_ROUTING_STATES
    else:
        member = statuses[0] in ELIGIBLE_ROUTING_STATES
    explicitly_inapplicable = bool(statuses) and all(state == "INAPPLICABLE" for state in statuses)
    return member, explicitly_inapplicable


def _event_cell_value(event: RespondentEvent | _EventRead) -> Any:
    if event.typed_state == "SUBSTANTIVE_RESPONSE":
        return canonicalize(_semantic_value(event))
    return canonicalize({"typed_response_state": event.typed_state})


def _semantic_order_key(event: RespondentEvent | _EventRead) -> tuple[int, Any, str]:
    fields = event.multiplicity_order_rank_fields
    if not isinstance(fields, Mapping):
        raise UnsupportedResponseTopology("ordered/repeated target requires exact multiplicity/order/rank fields")
    for name in ("semantic_ordinal", "semantic_order", "semantic_order_key", "ordinal", "order", "rank", "index", "multiplicity_index"):
        if name in fields:
            value = fields[name]
            if isinstance(value, bool) or not isinstance(value, (int, str)):
                raise UnsupportedResponseTopology(
                    f"{name} must be exact integer or string for deterministic semantic order"
                )
            return (0 if isinstance(value, int) else 1, value, event.ref.key)
    raise UnsupportedResponseTopology(
        "ordered/repeated target lacks an exact semantic order/rank/multiplicity key"
    )


def _carrier_topology_kind(event: RespondentEvent | _EventRead) -> str:
    fields = event.multiplicity_order_rank_fields
    if not isinstance(fields, Mapping):
        raise UnsupportedResponseTopology("response event lacks exact topology mapping")
    kind = fields.get("kind") or fields.get("topology_kind")
    if not isinstance(kind, str) or not kind.strip():
        raise UnsupportedResponseTopology("response event lacks explicit carrier topology kind")
    return kind.strip()


def _topology_compatible(requested: str, carrier: str) -> bool:
    accepted = {
        "SCALAR_SINGULAR": {"SCALAR_SINGULAR"},
        "UNORDERED_MULTISELECT_SET": {"UNORDERED_MULTISELECT_SET"},
        "UNORDERED_MULTISELECT": {"UNORDERED_MULTISELECT", "MULTISELECT"},
        "MULTISELECT": {"MULTISELECT", "UNORDERED_MULTISELECT"},
        "ORDERED_SEQUENCE": {"ORDERED_SEQUENCE"},
        "REPEATED_EVENT": {"REPEATED_EVENT"},
        "REPEATED_MEASUREMENT": {"REPEATED_MEASUREMENT"},
        "RANKED_RESPONSE": {"RANKED_RESPONSE"},
        "ROUTED_RESPONSE": {"ROUTED_RESPONSE", "SCALAR_SINGULAR"},
        "COMPONENTIZED_RESPONSE": {"COMPONENTIZED_RESPONSE"},
    }
    return carrier in accepted.get(requested, set())


def _target_component_value(
    respondent: RespondentIdentity,
    index: _ReleaseIndex,
    component: _TargetComponent,
    registry: AuthorityRegistry,
    used: list[CanonicalSemanticObject | C11InternalRecord | _EventRead],
    used_auth: list[AuthorityRef],
) -> tuple[bool, Any]:
    events = list(_select_respondent_events(
        index, respondent.ref.key, component.target_ref,
        include_component=True, states=component.included_states,
    ))
    for event in events:
        carrier_topology = _carrier_topology_kind(event)
        if not _topology_compatible(component.topology, carrier_topology):
            raise UnsupportedResponseTopology(
                f"query target topology {component.topology!r} cannot collapse exact C11 carrier topology {carrier_topology!r}"
            )
        if not any(ref in event.authority_snapshot_refs for ref in component.topology_authority_refs):
            raise Pre553AuthorityError(
                "target topology authority bundle does not bind matched C11 response event"
            )
        if not any(ref in event.authority_snapshot_refs for ref in component.response_semantic_authority_refs):
            raise Pre553AuthorityError(
                "target response-semantic authority bundle does not bind matched C11 response event"
            )
        used.append(event)
        used_auth.extend(_validate_public_object_authorities(event, registry))

    # PF-025: an absent response is not an observed empty multiselect,
    # sequence or repeated answer. All target topologies must retain the
    # same unresolved semantics unless a source owner explicitly issues
    # evidence of an administered-empty selection.
    if not events:
        return False, None

    topology = component.topology
    if topology == "SCALAR_SINGULAR":
        if not events:
            return False, None
        if len(events) != 1:
            raise UnsupportedResponseTopology(
                "SCALAR_SINGULAR target resolved more than one exact respondent event"
            )
        return True, _event_cell_value(events[0])

    if topology == "ROUTED_RESPONSE":
        if not events:
            return False, None
        if len(events) != 1:
            raise UnsupportedResponseTopology(
                "ROUTED_RESPONSE target requires one exact response event after routing"
            )
        return True, _event_cell_value(events[0])

    if topology == "COMPONENTIZED_RESPONSE":
        if not events:
            return False, None
        if len(events) == 1:
            return True, _event_cell_value(events[0])
        ordered = sorted(events, key=lambda event: event.ref.key)
        return True, canonicalize([
            {
                "component_or_subitem_ref": _ref_field(event, "component_or_subitem_ref", allow_none=True),
                "value": _event_cell_value(event),
            }
            for event in ordered
        ])

    if topology == "UNORDERED_MULTISELECT_SET":
        return True, canonicalize(list(canonical_set(_event_cell_value(event) for event in events)))

    if topology in {"UNORDERED_MULTISELECT", "MULTISELECT"}:
        values = [_event_cell_value(event) for event in events]
        return True, canonicalize(sorted(values, key=canonical_json))

    if topology in {"ORDERED_SEQUENCE", "RANKED_RESPONSE"}:
        ordered = sorted(events, key=_semantic_order_key)
        return True, canonicalize([_event_cell_value(event) for event in ordered])

    if topology in {"REPEATED_EVENT", "REPEATED_MEASUREMENT"}:
        ordered = sorted(events, key=_semantic_order_key)
        return True, canonicalize([
            {
                "event_id": event.response_event_id_or_deterministic_index,
                "multiplicity_order_rank_fields": event.multiplicity_order_rank_fields,
                "value": _event_cell_value(event),
            }
            for event in ordered
        ])

    raise UnsupportedResponseTopology(f"unsupported target topology {topology!r}")


def _target_configuration(
    respondent: RespondentIdentity,
    index: _ReleaseIndex,
    *,
    plan: _TargetPlan,
    registry: AuthorityRegistry,
    used: list[CanonicalSemanticObject | C11InternalRecord | _EventRead],
    used_auth: list[AuthorityRef],
) -> tuple[bool, Any]:
    values: list[Any] = []
    for component in plan.components:
        resolved, value = _target_component_value(
            respondent, index, component, registry, used, used_auth
        )
        if not resolved:
            return False, None
        values.append(value)
    if plan.arity == 1:
        return True, canonicalize(values[0])
    return True, canonicalize(values)


def _weight_for(
    respondent: RespondentIdentity,
    index: _ReleaseIndex,
    *,
    profile: _ExecutionProfile,
    registry: AuthorityRegistry,
    used: list[CanonicalSemanticObject | C11InternalRecord | _EventRead],
    used_auth: list[AuthorityRef],
) -> Fraction:
    if profile.measure_kind == "RAW":
        return Fraction(1, 1)
    matches = [
        fact for fact in index.weights_by_respondent[respondent.ref.key]
        if fact.weight_basis_id == profile.weight_basis_id
    ]
    if len(matches) != 1:
        raise EmpiricalQueryResolutionError(
            "weighted query requires exactly one exact governed weight per denominator member"
        )
    fact = matches[0]
    used.append(fact)
    used_auth.extend(_validate_public_object_authorities(fact, registry))
    if fact.typed_state != "WEIGHT_VALID_AUTHORIZED":
        raise Pre553AuthorityError(
            f"weighted query cannot use exact weight state {fact.typed_state!r}"
        )
    for name in ("design_authority_ref", "estimand_authority_ref"):
        ref = _authority_field(fact, name)
        snapshot = registry.resolve_exact(ref).snapshot
        if snapshot.typed_state != "ALLOW" or snapshot.authority_kind != "WEIGHT_DESIGN_ESTIMAND":
            raise Pre553AuthorityError(f"{name} lacks exact positive WEIGHT_DESIGN_ESTIMAND authority")
        used_auth.append(ref)
    value = _fraction_from_exact(fact.exact_weight_value_representation, "exact_weight_value_representation")
    if value < 0:
        raise EmpiricalQueryExecutionError("negative governed respondent weights are unsupported")
    return value


@dataclass(frozen=True)
class _GroupCore:
    """Measure-independent exact I03 intermediate for one compatible group.

    This cache stores only routing/risk membership, condition truth, exact target
    cell resolution, and the used object/authority material for the core. It never
    stores weighted cells, weighted denominators, query-specific facts, or replay
    material. RAW/GOVERNED_WEIGHTED aggregation and every native EmpiricalFact are
    rebuilt per operation from these exact core inputs.
    """

    index: _ReleaseIndex
    registry: AuthorityRegistry
    fact_state: str
    detail: str
    risk_members: tuple[ExactRef, ...]
    denominator_members: tuple[ExactRef, ...]
    raw_denominator: int
    raw_resolved_target_support: int
    raw_cells: Mapping[str, int]
    cell_material: Mapping[str, Any]
    cell_by_respondent: Mapping[str, str]
    used_objects: tuple[Any, ...]
    used_authority_refs: tuple[AuthorityRef, ...]
    unresolved_condition_member_refs: tuple[ExactRef, ...]
    fingerprint: str


def _group_core_fingerprint(core: _GroupCore) -> str:
    return semantic_hash({
        "schema": "PRE553_I03_GROUP_CORE@1",
        "release": core.index.release.release_ref.key,
        "universe": core.index.universe.ref.key,
        "fact_state": core.fact_state,
        "detail": core.detail,
        "risk_members": [ref.key for ref in core.risk_members],
        "denominator_members": [ref.key for ref in core.denominator_members],
        "unresolved_condition_member_refs": [
            ref.key for ref in core.unresolved_condition_member_refs
        ],
        "raw_denominator": core.raw_denominator,
        "raw_resolved_target_support": core.raw_resolved_target_support,
        "raw_cells": sorted(core.raw_cells.items()),
        "cell_material": [
            (key, canonical_json(value)) for key, value in sorted(core.cell_material.items())
        ],
        "cell_by_respondent": sorted(core.cell_by_respondent.items()),
        "used_objects": [obj.ref.key for obj in core.used_objects],
        "used_authority_refs": [ref.key for ref in core.used_authority_refs],
    })


def _query_respondents(index: _ReleaseIndex) -> Iterable[RespondentIdentity]:
    """Choose authenticated-native physical traversal, or legacy canonical order.

    This changes only *which respondent is visited next*, not the meaning of
    source/risk/target/authority resolution, weighted arithmetic, or canonical
    result/replay ordering. The native opt-in is set after its full physical
    event-body/locator checks, using the saved RespondentIdentity insertion
    order. All non-direct indices retain existing canonical ref-key sorting.
    """
    if index.native_verified_physical_respondent_order:
        return index.respondents.values()
    return sorted(index.respondents.values(), key=lambda respondent: respondent.ref.key)


def _respondent_root(index: _ReleaseIndex) -> str:
    return semantic_hash([
        respondent.ref.as_dict()
        for respondent in sorted(index.respondents.values(), key=lambda item: item.ref.key)
    ])


def _predicate_identity(predicate: EmpiricalPredicate) -> tuple[str, str]:
    return predicate.ref.key, _authority(
        predicate.grammar_authority_ref, "predicate.grammar_authority_ref"
    ).key


def _target_plan_identity(plan: _TargetPlan) -> tuple[Any, ...]:
    components = tuple(
        (
            component.target_ref.key,
            component.topology,
            tuple(canonical_json(value) for value in component.domain),
            component.target_domain_replay_ref.key,
            tuple(ref.key for ref in component.topology_authority_refs),
            tuple(ref.key for ref in component.response_semantic_authority_refs),
            tuple(sorted(component.included_states)),
        )
        for component in plan.components
    )
    return (
        plan.domain_identity,
        plan.joint_order_semantics,
        components,
        tuple(canonical_json(value) for value in plan.full_domain),
    )


def _registry_fingerprint(registry: AuthorityRegistry) -> str:
    return semantic_hash([
        snapshot.authority_ref.as_dict()
        for snapshot in sorted(
            registry._by_key.values(), key=lambda item: item.authority_ref.key
        )
    ])


class _PredicateAuthorityRecorder:
    """Record all authority resolutions, including empty/false leaf matches."""
    __slots__=("registry","refs")
    def __init__(self,registry):
        self.registry=registry
        self.refs={}
    def resolve_exact(self,ref):
        resolution=self.registry.resolve_exact(ref)
        self.refs[resolution.ref.key]=resolution.ref
        return resolution


class _ConditionMemo:
    """Execution-local, lazy respondent membership and exact evidence reuse.

    Never evaluate ineligible respondents speculatively. Target routing/risk
    and measures remain independently evaluated on every target. UNKNOWN is
    preserved, and all evaluated Boolean child evidence is retained. Bound
    only derivative memory; when full, the exact evaluator continues.
    """
    __slots__=("index","registry","registry_map","predicate_identity","ast","entries","compiled",
               "budget","bytes","hits","misses","capacity_fallbacks")
    def __init__(self,index,registry,predicate,budget):
        self.index,self.registry=index,registry
        self.predicate_identity=_predicate_identity(predicate)
        self.ast=predicate.predicate_ast
        self.registry_map=registry._by_key
        self.entries={}
        self.compiled=_compile_derived_branch_memberships(self.ast)
        self.budget=budget
        self.bytes=0
        self.hits=self.misses=self.capacity_fallbacks=0

    def compatible(self,index,registry,predicate):
        # RuntimeObjectCatalog constructs an independently validated registry
        # per operation; equal exact refs alone are insufficient for this
        # memo. Require the same immutable snapshot objects at every key.
        return (index is self.index
                and _predicate_identity(predicate)==self.predicate_identity
                and len(registry._by_key)==len(self.registry_map)
                and all(registry._by_key.get(k) is v for k,v in self.registry_map.items()))

    def evaluate(self,respondent,registry,used,used_auth):
        key=respondent.ref.key
        entry=self.entries.get(key)
        if entry is not None:
            member,objects,authorities,checked=entry
            # Explicit leaf authorities may not appear in provenance for
            # empty matches. Revalidate them too, not only used authorities.
            for ref in checked:
                if registry.resolve_exact(ref).snapshot.typed_state!="ALLOW":
                    raise Pre553AuthorityError("condition memo authority is no longer positive")
            used.extend(objects)
            used_auth.extend(authorities)
            self.hits+=1
            if member is None:
                raise UnresolvedConditionMember("cached exact unresolved condition member")
            return member
        self.misses+=1
        own=_UsedObjectAccumulator()
        auth=_UsedAuthorityAccumulator()
        recorder=_PredicateAuthorityRecorder(registry)
        try:
            member=_eval_predicate(self.ast,
                respondent=respondent,index=self.index,registry=recorder,
                used=own,used_auth=auth,derived_branch_memberships=self.compiled)
        except UnresolvedConditionMember:
            member=None
        objects,authorities,checked=tuple(own),tuple(auth),tuple(recorder.refs.values())
        entry=(member,objects,authorities,checked)
        # Approximate retained incremental Python containers, conservatively
        # including dict overhead/key string; existing immutable objects shared.
        cost=128+sys.getsizeof(key)+sum(sys.getsizeof(x) for x in (entry,objects,authorities,checked))
        if self.budget(cost):
            self.entries[key]=entry
            self.bytes+=cost
        else:
            self.capacity_fallbacks+=1
        used.extend(objects)
        used_auth.extend(authorities)
        if member is None:
            raise UnresolvedConditionMember("exact unresolved condition member")
        return member


@dataclass(frozen=True,slots=True)
class _ConstituentEvidenceRef:
    """Private provenance-only view; never a public fact or selector."""
    identity: tuple[str,str,str]

    @property
    def ref(self):
        return ExactRef(*self.identity)


# Reuse the existing exact canonical public-ID spelling. A digest alone
# represents an identity ONLY after proving kind, full ID and hash agree.
# Foreign/noncanonical identity triples remain explicit; no suffix inference.
def _constituent_identity_pack(kind,identity):
    family=RoutingEligibilityFact.FAMILY if kind=="routing" else RespondentEvent.FAMILY
    if (type(identity) is tuple and len(identity)==3
            and all(type(v) is str for v in identity)
            and identity[0]==family
            # Public reference kinds carry the schema version; their object
            # IDs do not (CanonicalSemanticObject / _PackedClosureRefs).
            and identity[1]==f"{URN_PREFIX}:{family.split('@',1)[0]}:sha256:{identity[2]}"):
        try:
            digest=bytes.fromhex(identity[2])
        except ValueError:
            pass
        else:
            if len(digest)==32 and digest.hex()==identity[2]:
                return digest
    return identity


def _constituent_identity_unpack(kind,value):
    if type(value) is not bytes:
        return value
    family=RoutingEligibilityFact.FAMILY if kind=="routing" else RespondentEvent.FAMILY
    h=value.hex()
    return family,f"{URN_PREFIX}:{family.split('@',1)[0]}:sha256:{h}",h


def _constituent_extent(value):
    # Conservative incremental charge for exact primitive tuple material.
    # Shared planes/roster/authority sets are charged once on insertion.
    return sys.getsizeof(value)+(sum(_constituent_extent(v) for v in value)
                                 if type(value) is tuple else 0)


class _ConstituentOperationAuthorityReads:
    """Query-local exact reference material, never a cached authority verdict.

    The incumbent exact registry lookup is repeated on every use. For
    locally packaged snapshots the lookup can be performed at its own
    actual grain, without recreating AuthorityRef and AuthorityResolution
    objects for every respondent. Unusual registries and missing keys use
    the original resolver, including its runtime fallback semantics.
    """
    def __init__(self,registry):
        self.registry=registry
        self.registry_map=registry._by_key
        self.sets={}
        self.bytes=0
        self.local_reads=0
        self.fallback_reads=0

    def read(self,authorities,kind,registry):
        if (registry is not self.registry or type(registry) is not AuthorityRegistry
                or set(vars(registry))!={"_by_key"}
                or registry._by_key is not self.registry_map
                or type(self.registry_map) is not MappingProxyType):
            return None
        material=self.sets.get(authorities)
        if material is None:
            refs=tuple(AuthorityRef(*a) for a in authorities)
            material=tuple((ref.key,ref) for ref in refs)
            # Pure reference material, retained only within this I03 core.
            # Never cache a snapshot, state, or permission decision.
            size=256+sum(256+len(key)+sum(len(v) for v in a)
                         for (key,_),a in zip(material,authorities))
            if len(self.sets)<1024 and self.bytes+size<=1024*1024:
                self.sets[authorities]=material
                self.bytes+=size
        routing_authority=False
        refs=[]
        for key,ref in material:
            snapshot=registry._by_key.get(key)
            if snapshot is None:
                snapshot=registry.resolve_exact(ref).snapshot
                self.fallback_reads+=1
            else:
                self.local_reads+=1
            # Always inspect the actual currently returned state/kind.
            if snapshot.typed_state!="ALLOW":
                raise Pre553AuthorityError("constituent authority is no longer positive")
            routing_authority |= snapshot.authority_kind=="ROUTING_RISK_SET"
            refs.append(ref)
        if kind=="routing" and not routing_authority:
            raise Pre553AuthorityError("constituent lacks routing authority")
        if registry._by_key is not self.registry_map:
            raise Pre553AuthorityError("constituent authority registry changed during local lookup")
        return tuple(refs)


class _CountryConstituentMemo:
    """Bounded lazy exact constituent reuse, owned by one live country scope.

    Only I02-certified private selector reads can be retained. Cache neither
    whole answers nor permissions. Each query still applies its own risk
    intersection, condition, target order, measures and native proof. Missing
    values are unresolved, not negative; never evaluate later components
    speculatively after the incumbent short circuit.
    """
    def __init__(self,index,registry,budget):
        self.index=index
        self.registry_map=registry._by_key
        self.budget=budget
        self.bytes=0
        self.planes={}
        self.respondent_keys={}
        self.authority_sets={}
        self.retained_rows=0
        self.legacy_bytes=0
        self.compact_identities=0
        self.explicit_identities=0
        self.hits={"routing":0,"target":0}
        self.misses={"routing":0,"target":0}
        self.refusals=0
        self.operation_authority_local_reads=0
        self.operation_authority_fallback_reads=0

    def compatible(self,index,registry):
        return (index is self.index and len(registry._by_key)==len(self.registry_map)
                and all(registry._by_key.get(k) is v for k,v in self.registry_map.items()))

    def evaluate(self,kind,key,respondent,registry,used,used_auth,compute,*,operation_reads=None):
        # Plan identities are compiled once per core, not per respondent.
        # Exact respondent keys are part of every retained observation.
        respondent_key=respondent.ref.key
        plane_key=(kind,key)
        plane=self.planes.get(plane_key)
        entry=None if plane is None else plane.get(respondent_key)
        if entry is not None:
            value,identities,authorities=entry
            refs=None
            if operation_reads is not None:
                before=(operation_reads.local_reads,operation_reads.fallback_reads)
                refs=operation_reads.read(authorities,kind,registry)
                self.operation_authority_local_reads+=operation_reads.local_reads-before[0]
                self.operation_authority_fallback_reads+=operation_reads.fallback_reads-before[1]
            if refs is None:
                refs=tuple(AuthorityRef(*a) for a in authorities)
                # Unusual or changed registry: incumbent full resolution.
                routing_authority=False
                for ref in refs:
                    snapshot=registry.resolve_exact(ref).snapshot
                    if snapshot.typed_state!="ALLOW":
                        raise Pre553AuthorityError("constituent authority is no longer positive")
                    routing_authority |= snapshot.authority_kind=="ROUTING_RISK_SET"
                if kind=="routing" and not routing_authority:
                    raise Pre553AuthorityError("constituent lacks routing authority")
            # Preserve detached provenance views. No mutable wrapper is
            # shared with the constituent memo, nor across I03 operations.
            if type(used) is _UsedObjectAccumulator:
                used.extend_packed_constituents(kind,identities)
            else:
                used.extend(_ConstituentEvidenceRef(_constituent_identity_unpack(kind,i))
                            for i in identities)
            used_auth.extend(refs)
            self.hits[kind]+=1
            return value
        self.misses[kind]+=1
        own=_UsedObjectAccumulator()
        auth=_UsedAuthorityAccumulator()
        value=compute(own,auth)
        used.extend(own);used_auth.extend(auth)
        # Do not retain generic public objects, unusual target topologies
        # or arbitrary mutable values. Exact private selector fields are
        # backed by the sealed immutable country lanes. References export
        # detached objects; authority triples here are detached primitives.
        expected=_RoutingRead if kind=="routing" else _EventRead
        scalar=(type(value) is str if kind=="routing" else
                type(value) is tuple and len(value)==2
                and type(value[0]) is bool
                and type(value[1]) in (str,int,bool,float,type(None)))
        if not scalar or not all(type(o) is expected for o in own):
            self.refusals+=1
            return value
        identities=tuple(o._ref_identity for o in own)
        authorities=tuple((a.authority_id,a.authority_version,a.authority_content_hash) for a in auth)
        # Retain only detached scalar values and exact evidence identities,
        # not selected event/routing objects. Both consumers of used_objects
        # (native proof and grouped-core fingerprint) use exact refs only.
        legacy=(512+sys.getsizeof((kind,key,respondent_key))+sys.getsizeof(respondent_key)
              +sum(128+sum(sys.getsizeof(x) for x in row) for row in (*identities,*authorities))
              +sys.getsizeof(value)+(sys.getsizeof(value[1]) if kind=="target" else 0))
        packed=tuple(_constituent_identity_pack(kind,i) for i in identities)
        shared_respondent=self.respondent_keys.get(respondent_key)
        shared_authorities=self.authority_sets.get(authorities)
        # Charge dictionary entries, row tuple, complete scalar and all
        # explicit/digest evidence. The intern tables share detached immutable
        # primitive values, not mutable selector wrappers or permission.
        cost=256+_constituent_extent(value)+_constituent_extent(packed)
        if plane is None:
            cost+=512+_constituent_extent(plane_key)
        if shared_respondent is None:
            cost+=128+sys.getsizeof(respondent_key)
        if shared_authorities is None:
            cost+=128+_constituent_extent(authorities)
        # All inserts are contingent on one successful budget reservation.
        # Refused rows cannot leave orphaned intern tables or a partial row.
        if self.budget(cost):
            if plane is None:
                plane=self.planes[plane_key]={}
            if shared_respondent is None:
                shared_respondent=self.respondent_keys[respondent_key]=respondent_key
            if shared_authorities is None:
                shared_authorities=self.authority_sets[authorities]=authorities
            plane[shared_respondent]=(value,packed,shared_authorities)
            self.bytes+=cost
            self.legacy_bytes+=legacy
            self.retained_rows+=1
            self.compact_identities+=sum(type(i) is bytes for i in packed)
            self.explicit_identities+=sum(type(i) is not bytes for i in packed)
        else:self.refusals+=1
        return value


def _condition_for(predicate,respondent,index,registry,used,used_auth,compiled,memo=None):
    if memo is not None:
        return memo.evaluate(respondent,registry,used,used_auth)
    return _eval_predicate(predicate.predicate_ast,respondent=respondent,index=index,
                           registry=registry,used=used,used_auth=used_auth,
                           derived_branch_memberships=compiled)


def _validate_and_register_sparse_cell(
    plan: _TargetPlan,
    cell: Any,
    key: str,
    raw_cells: dict[str, int],
    cell_material: dict[str, Any],
    weighted_cells: dict[str, Fraction] | None = None,
) -> None:
    from fractions import Fraction
    from rawlsing_next._pre553_query_common import MAX_SPARSE_OBSERVED_CELLS
    desc = plan.full_domain_descriptor or {}
    if plan.arity == 1:
        comp_keys = {canonical_json(v) for v in plan.components[0].domain}
        in_dom = key in comp_keys
    else:
        in_dom = (
            isinstance(cell, list)
            and len(cell) == plan.arity
            and all(
                canonical_json(cell[i]) in {canonical_json(v) for v in plan.components[i].domain}
                for i in range(plan.arity)
            )
        )
    if not in_dom:
        raise EmpiricalQueryExecutionError(
            "realized exact target cell is OUT_OF_SCOPE of query-declared sparse component domains"
        )
    excl_keys = {canonical_json(x) for x in desc.get("structural_impossibility_cells", ())}
    if key in excl_keys:
        raise EmpiricalQueryExecutionError(
            "realized exact target cell violates STRUCTURAL_IMPOSSIBILITY exclusion in sparse descriptor"
        )
    supp_keys = {canonical_json(x) for x in desc.get("suppressed_cells", ())}
    if key in supp_keys:
        raise EmpiricalQueryExecutionError(
            "realized exact target cell hits SUPPRESSED cell policy in sparse descriptor"
        )
    if key not in raw_cells:
        if len(raw_cells) >= MAX_SPARSE_OBSERVED_CELLS:
            raise EmpiricalQueryExecutionError("sparse observed support exceeded MAX_SPARSE_OBSERVED_CELLS ceiling")
        raw_cells[key] = 0
        cell_material[key] = cell
        if weighted_cells is not None:
            weighted_cells[key] = Fraction(0, 1)


def _plan_domain_nonempty(plan: _TargetPlan) -> bool:
    if plan.sparse_observed_support:
        desc = plan.full_domain_descriptor or {}
        return int(desc.get("total_declared_domain_cardinality", 0)) > 0
    return bool(plan.full_domain)


def _evaluate_index_group_core(
    index: _ReleaseIndex,
    *,
    query: EmpiricalQuerySpec,
    predicate: EmpiricalPredicate,
    plan: _TargetPlan,
    profile: _ExecutionProfile,
    registry: AuthorityRegistry,
    condition_memo: _ConditionMemo | None = None,
    constituent_memo: _CountryConstituentMemo | None = None,
) -> _GroupCore:
    """Compute the exact measure-independent I03 core for one release index."""
    try:
        from rawlsing_next.pre553_runtime_context import current_runtime_binding

        runtime_binding = current_runtime_binding()
    except ImportError:
        runtime_binding = None
    if runtime_binding is not None:
        raise EmpiricalQueryExecutionError(
            "grouped I03 core is not shared under an opt-in runtime successor binding"
        )
    if (
        index.runtime_authorities is not None
        or index.runtime_repository is not None
        or index.runtime_predicate_grammar_authority_ref is not None
    ):
        raise EmpiricalQueryExecutionError(
            "grouped I03 core requires an unmodified sealed release index"
        )

    risk_set_ref = _exact(query.risk_set_ref, "query.risk_set_ref")
    raw_cells = {canonical_json(cell): 0 for cell in plan.full_domain}
    cell_material = {canonical_json(cell): cell for cell in plan.full_domain}
    cell_by_respondent: dict[str, str] = {}
    used: list[Any] = _UsedObjectAccumulator()
    used_auth: list[AuthorityRef] = _UsedAuthorityAccumulator()
    risk_members: list[ExactRef] = []
    denominator_members: list[ExactRef] = []
    raw_resolved = 0
    unresolved_condition_members: list[ExactRef] = []
    inapplicable_count = 0
    component_positive = [False] * plan.arity
    derived_branch_memberships = (condition_memo.compiled if condition_memo is not None
                                  else _compile_derived_branch_memberships(predicate.predicate_ast))

    component_keys=_target_plan_identity(plan)[2] if constituent_memo is not None else ()
    operation_reads=(_ConstituentOperationAuthorityReads(registry) if constituent_memo is not None else None)
    route_keys=tuple((c.target_ref.key,risk_set_ref.key) for c in plan.components)
    used.extend([index.universe, index.release.replay_manifest])
    used_auth.extend(_validate_public_object_authorities(index.universe, registry))
    for respondent in _query_respondents(index):
        per_target_states: list[str] = []
        for i, component in enumerate(plan.components):
            if constituent_memo is None:
                state=str(_routing_fact_for(respondent,index,target_ref=component.target_ref,
                    risk_set_ref=risk_set_ref,registry=registry,used=used,used_auth=used_auth).routing_state)
            else:
                state=constituent_memo.evaluate("routing",route_keys[i],respondent,registry,used,used_auth,
                    lambda o,a:str(_routing_fact_for(respondent,index,target_ref=component.target_ref,
                        risk_set_ref=risk_set_ref,registry=registry,used=o,used_auth=a).routing_state),
                    operation_reads=operation_reads)
            per_target_states.append(state)
            if state in ELIGIBLE_ROUTING_STATES:
                component_positive[i] = True
        member, explicitly_inapplicable = _risk_membership(
            per_target_states,
            profile=profile,
        )
        if explicitly_inapplicable:
            inapplicable_count += 1
        if not member:
            continue
        risk_members.append(respondent.ref)
        try:
            condition = _condition_for(predicate,respondent,index,registry,
                used,used_auth,derived_branch_memberships,condition_memo)
        except UnresolvedConditionMember:
            # Unknown condition is neither false nor a denominator member.
            # Retain its eligible respondent and exact source evidence.
            unresolved_condition_members.append(respondent.ref)
            continue
        if not condition:
            continue
        denominator_members.append(respondent.ref)
        if not _plan_domain_nonempty(plan):
            continue
        if constituent_memo is None:
            resolved,cell=_target_configuration(respondent,index,plan=plan,registry=registry,
                                                used=used,used_auth=used_auth)
        else:
            values=[]
            resolved=True
            for i,component in enumerate(plan.components):
                resolved,value=constituent_memo.evaluate("target",component_keys[i],respondent,registry,
                    used,used_auth,lambda o,a:_target_component_value(respondent,index,component,registry,o,a),
                    operation_reads=operation_reads)
                if not resolved:break
                values.append(value)
            cell=canonicalize(values[0] if plan.arity==1 else values) if resolved else None
        if not resolved:
            continue
        key = canonical_json(cell)
        if plan.sparse_observed_support:
            _validate_and_register_sparse_cell(plan, cell, key, raw_cells, cell_material)
        elif key not in raw_cells:
            raise EmpiricalQueryExecutionError(
                "realized exact target cell is absent from the query-declared full target domain"
            )
        raw_resolved += 1
        raw_cells[key] += 1
        cell_by_respondent[respondent.ref.key] = key

    risk_refs = _canonical_refs(risk_members)
    denominator_refs = _canonical_refs(denominator_members)
    raw_denominator = len(denominator_refs)

    if unresolved_condition_members:
        # Positive/zero counts are only from proven condition-true members.
        # Unknown members may alter numerator, denominator or weights:
        # no complete scientific distribution can be admitted downstream.
        state = "UNRESOLVED"
        detail = (
            "source-typed condition membership unresolved for "
            f"{len(unresolved_condition_members)} eligible respondent(s); "
            "raw denominator/counts cover known-true members only"
        )
    elif not risk_refs:
        if profile.risk_set_type == "COMMON_ELIGIBLE_RISK_SET" and all(component_positive):
            state = "ZERO_OVERLAP"
            detail = "each target has eligible respondents but exact common risk-set overlap is zero"
        elif inapplicable_count > 0 and inapplicable_count == len(index.respondents):
            state = "NOT_APPLICABLE"
            detail = "exact routing/applicability law marks the target inapplicable for the scoped respondent domain"
        else:
            state = "ZERO_SUPPORT"
            detail = "exact risk set resolves to zero members"
    elif raw_denominator == 0:
        state = "ZERO_SUPPORT"
        detail = "exact risk set is nonempty but the condition-selected denominator has zero members"
    elif not _plan_domain_nonempty(plan):
        state = "VALID_EMPTY"
        detail = "query-declared exact target domain is empty"
    elif raw_resolved != raw_denominator:
        state = "UNRESOLVED"
        detail = "positive denominator exists but exact target configuration is unresolved for one or more denominator members"
    else:
        state = "SUPPORTED"
        detail = "exact governed target distribution resolved"

    core = _GroupCore(
        index=index,
        registry=registry,
        fact_state=state,
        detail=detail,
        risk_members=risk_refs,
        denominator_members=denominator_refs,
        raw_denominator=raw_denominator,
        raw_resolved_target_support=raw_resolved,
        raw_cells=MappingProxyType(dict(sorted(raw_cells.items()))),
        cell_material=MappingProxyType(dict(sorted(cell_material.items()))),
        cell_by_respondent=MappingProxyType(dict(sorted(cell_by_respondent.items()))),
        used_objects=used.canonical_objects(),
        used_authority_refs=_canonical_authorities(used_auth),
        unresolved_condition_member_refs=_canonical_refs(unresolved_condition_members),
        fingerprint="",
    )
    object.__setattr__(core, "fingerprint", _group_core_fingerprint(core))
    return core


def _validate_group_core_authorities(
    core: _GroupCore, registry: AuthorityRegistry,
) -> None:
    """Revalidate every exact authority used by a shared core on each hit."""
    for ref in core.used_authority_refs:
        snapshot = registry.resolve_exact(ref).snapshot
        if snapshot.typed_state != "ALLOW":
            raise Pre553AuthorityError(
                "grouped core authority closure contains a nonpositive exact snapshot"
            )


def _materialize_grouped_evaluation(
    core: _GroupCore,
    *,
    plan: _TargetPlan,
    profile: _ExecutionProfile,
    registry: AuthorityRegistry,
) -> _Evaluation:
    """Apply this operation's measure/weight law to an exact shared core."""
    _validate_group_core_authorities(core, registry)
    if profile.measure_kind == "RAW":
        return _Evaluation(
            fact_state=core.fact_state,
            detail=core.detail,
            risk_members=core.risk_members,
            denominator_members=core.denominator_members,
            raw_denominator=core.raw_denominator,
            raw_resolved_target_support=core.raw_resolved_target_support,
            raw_cells=core.raw_cells,
            cell_material=core.cell_material,
            weighted_denominator=None,
            weighted_cells=None,
            used_objects=core.used_objects,
            used_authority_refs=core.used_authority_refs,
            unresolved_condition_member_refs=core.unresolved_condition_member_refs,
        )
    if profile.measure_kind != "GOVERNED_WEIGHTED":
        raise EmpiricalQueryExecutionError("unsupported measure kind in grouped materialization")
    used = _UsedObjectAccumulator()
    used.extend(core.used_objects)
    used_auth = _UsedAuthorityAccumulator()
    used_auth.extend(core.used_authority_refs)
    weighted_cells = (
        {k: Fraction(0, 1) for k in core.raw_cells}
        if plan.sparse_observed_support
        else {canonical_json(cell): Fraction(0, 1) for cell in plan.full_domain}
    )
    weighted_denominator = Fraction(0, 1)
    for member_ref in core.denominator_members:
        respondent = core.index.respondents[member_ref.key]
        weight = _weight_for(
            respondent,
            core.index,
            profile=profile,
            registry=registry,
            used=used,
            used_auth=used_auth,
        )
        weighted_denominator += weight
        cell_key = core.cell_by_respondent.get(member_ref.key)
        if cell_key is not None:
            weighted_cells[cell_key] += weight
    return _Evaluation(
        fact_state=core.fact_state,
        detail=core.detail,
        risk_members=core.risk_members,
        denominator_members=core.denominator_members,
        raw_denominator=core.raw_denominator,
        raw_resolved_target_support=core.raw_resolved_target_support,
        raw_cells=core.raw_cells,
        cell_material=core.cell_material,
        weighted_denominator=weighted_denominator,
        weighted_cells=MappingProxyType(dict(sorted(weighted_cells.items()))),
        used_objects=used.canonical_objects(),
        used_authority_refs=_canonical_authorities(used_auth),
        unresolved_condition_member_refs=core.unresolved_condition_member_refs,
    )


def _evaluate_index_group(
    indices: Sequence[_ReleaseIndex],
    *,
    query: EmpiricalQuerySpec,
    predicate: EmpiricalPredicate,
    plan: _TargetPlan,
    profile: _ExecutionProfile,
    registry: AuthorityRegistry,
    group_scope: Any | None = None,
) -> _Evaluation:
    if group_scope is not None and len(indices) == 1:
        shared = group_scope.evaluate(
            index=indices[0],
            query=query,
            predicate=predicate,
            plan=plan,
            profile=profile,
            registry=registry,
        )
        if shared is not None:
            return shared

    risk_set_ref = _exact(query.risk_set_ref, "query.risk_set_ref")
    raw_cells = {canonical_json(cell): 0 for cell in plan.full_domain}
    cell_material = {canonical_json(cell): cell for cell in plan.full_domain}
    weighted_cells: dict[str, Fraction] | None = (
        {canonical_json(cell): Fraction(0, 1) for cell in plan.full_domain}
        if profile.measure_kind == "GOVERNED_WEIGHTED" else None
    )
    used: list[CanonicalSemanticObject | C11InternalRecord | _EventRead] = _UsedObjectAccumulator()
    used_auth: list[AuthorityRef] = _UsedAuthorityAccumulator()
    risk_members: list[ExactRef] = []
    denominator_members: list[ExactRef] = []
    raw_resolved = 0
    unresolved_condition_members: list[ExactRef] = []
    weighted_denominator = Fraction(0, 1) if weighted_cells is not None else None
    weighted_resolved = Fraction(0, 1) if weighted_cells is not None else None
    inapplicable_count = 0
    component_positive = [False] * plan.arity
    derived_branch_memberships = _compile_derived_branch_memberships(predicate.predicate_ast)

    try:
        from rawlsing_next.pre553_runtime_context import current_runtime_binding
        runtime_binding = current_runtime_binding()
    except ImportError:
        runtime_binding = None
    if runtime_binding is not None:
        # Keep authority and predicate bindings local to this evaluation.
        indices = tuple(
            replace(
                index,
                runtime_authorities=runtime_binding.authorities,
                runtime_repository=runtime_binding.repository,
                runtime_predicate_grammar_authority_ref=predicate.grammar_authority_ref,
            )
            for index in indices
        )

    for index in sorted(indices, key=lambda item: item.universe.ref.key):
        # Capacity exhaustion of the full target core need not discard the
        # smaller cross-target membership cache. No composite/runtime opt-in.
        condition_memo = (
            group_scope._condition_memo_for(index,registry,predicate)
            if group_scope is not None and len(indices)==1 and runtime_binding is None
               and hasattr(group_scope,"_condition_memo_for") else None
        )
        used.extend([index.universe, index.release.replay_manifest])
        used_auth.extend(_validate_public_object_authorities(index.universe, registry))
        exact_risk_set_contract = None
        if runtime_binding is not None:
            exact_risk_set_contract = (
                runtime_binding.authorities.resolve_exact_risk_set_successor(
                    query=query,
                    release_ref=index.release.release_ref,
                    source_universe_ref=index.universe.ref,
                    risk_set_ref=risk_set_ref,
                    target_refs=tuple(component.target_ref for component in plan.components),
                )
            )
        for respondent in _query_respondents(index):
            per_target_states: list[str] = []
            for i, component in enumerate(plan.components):
                fact = _routing_fact_for(
                    respondent,
                    index,
                    target_ref=component.target_ref,
                    risk_set_ref=risk_set_ref,
                    registry=registry,
                    used=used,
                    used_auth=used_auth,
                )
                per_target_states.append(str(fact.routing_state))
                if fact.routing_state in ELIGIBLE_ROUTING_STATES:
                    component_positive[i] = True
            member, explicitly_inapplicable = _risk_membership(
                per_target_states,
                profile=profile,
            )
            if exact_risk_set_contract is not None:
                exact_member = exact_risk_set_contract.is_member(
                    respondent_key=respondent.respondent_key,
                    target_refs=tuple(component.target_ref for component in plan.components),
                )
                if exact_member and not member:
                    raise Pre553AuthorityError(
                        "exact adopted risk-set member conflicts with C11 routing authority"
                    )
                member = exact_member
                if not member:
                    explicitly_inapplicable = False
            if explicitly_inapplicable:
                inapplicable_count += 1
            if not member:
                continue
            risk_members.append(respondent.ref)
            try:
                condition = _condition_for(predicate,respondent,index,registry,
                    used,used_auth,derived_branch_memberships,condition_memo)
            except UnresolvedConditionMember:
                unresolved_condition_members.append(respondent.ref)
                continue
            if not condition:
                continue
            denominator_members.append(respondent.ref)
            weight = _weight_for(
                respondent,
                index,
                profile=profile,
                registry=registry,
                used=used,
                used_auth=used_auth,
            )
            if weighted_denominator is not None:
                weighted_denominator += weight
            if not _plan_domain_nonempty(plan):
                continue
            resolved, cell = _target_configuration(
                respondent,
                index,
                plan=plan,
                registry=registry,
                used=used,
                used_auth=used_auth,
            )
            if not resolved:
                continue
            key = canonical_json(cell)
            if plan.sparse_observed_support:
                _validate_and_register_sparse_cell(plan, cell, key, raw_cells, cell_material, weighted_cells)
            elif key not in raw_cells:
                raise EmpiricalQueryExecutionError(
                    "realized exact target cell is absent from the query-declared full target domain"
                )
            raw_resolved += 1
            raw_cells[key] += 1
            if weighted_cells is not None and weighted_resolved is not None:
                weighted_resolved += weight
                weighted_cells[key] += weight

    risk_refs = _canonical_refs(risk_members)
    denominator_refs = _canonical_refs(denominator_members)
    raw_denominator = len(denominator_refs)

    if unresolved_condition_members:
        # Positive/zero counts are only from proven condition-true members.
        # Unknown members may alter numerator, denominator or weights:
        # no complete scientific distribution can be admitted downstream.
        state = "UNRESOLVED"
        detail = (
            "source-typed condition membership unresolved for "
            f"{len(unresolved_condition_members)} eligible respondent(s); "
            "raw denominator/counts cover known-true members only"
        )
    elif not risk_refs:
        if profile.risk_set_type == "COMMON_ELIGIBLE_RISK_SET" and all(component_positive):
            state = "ZERO_OVERLAP"
            detail = "each target has eligible respondents but exact common risk-set overlap is zero"
        elif inapplicable_count > 0 and inapplicable_count == sum(len(index.respondents) for index in indices):
            state = "NOT_APPLICABLE"
            detail = "exact routing/applicability law marks the target inapplicable for the scoped respondent domain"
        else:
            state = "ZERO_SUPPORT"
            detail = "exact risk set resolves to zero members"
    elif raw_denominator == 0:
        state = "ZERO_SUPPORT"
        detail = "exact risk set is nonempty but the condition-selected denominator has zero members"
    elif not _plan_domain_nonempty(plan):
        state = "VALID_EMPTY"
        detail = "query-declared exact target domain is empty"
    elif raw_resolved != raw_denominator:
        state = "UNRESOLVED"
        detail = "positive denominator exists but exact target configuration is unresolved for one or more denominator members"
    else:
        state = "SUPPORTED"
        detail = "exact governed target distribution resolved"

    return _Evaluation(
        fact_state=state,
        detail=detail,
        risk_members=risk_refs,
        denominator_members=denominator_refs,
        raw_denominator=raw_denominator,
        raw_resolved_target_support=raw_resolved,
        raw_cells=MappingProxyType(dict(sorted(raw_cells.items()))),
        cell_material=MappingProxyType(dict(sorted(cell_material.items()))),
        weighted_denominator=weighted_denominator,
        weighted_cells=(MappingProxyType(dict(sorted(weighted_cells.items())))
                        if weighted_cells is not None else None),
        used_objects=used.canonical_objects(),
        used_authority_refs=_canonical_authorities(used_auth),
        unresolved_condition_member_refs=_canonical_refs(unresolved_condition_members),
    )


def _fraction_material(value: Fraction | None) -> Any:
    if value is None:
        return None
    return {"$exact_fraction": [value.numerator, value.denominator]}


def _cell_projection(evaluation: _Evaluation) -> tuple[Mapping[str, Any], ...]:
    rows: list[Mapping[str, Any]] = []
    for key in sorted(evaluation.cell_material):
        raw = evaluation.raw_cells[key]
        if evaluation.raw_denominator > 0 and raw == 0:
            cell_state = "OBSERVED_ZERO_IN_SUPPORTED_RISK_SET"
        elif raw > 0:
            cell_state = "OBSERVED_POSITIVE"
        else:
            cell_state = "ZERO_SUPPORT"
        weighted = evaluation.weighted_cells[key] if evaluation.weighted_cells is not None else None
        rows.append(MappingProxyType({
            "cell": evaluation.cell_material[key],
            "cell_state": cell_state,
            "raw_numerator_support": raw,
            "weighted_numerator_support_if_authorized": _fraction_material(weighted),
        }))
    return tuple(rows)


def _make_execution_replay_ref(
    *,
    query: EmpiricalQuerySpec,
    predicate: EmpiricalPredicate,
    indices: Sequence[_ReleaseIndex],
    plan: _TargetPlan,
    profile: _ExecutionProfile,
    evaluation: _Evaluation,
) -> ExactRef:
    material = {
        "contract": QUERY_EXECUTION_CONTRACT_ID,
        "query_ref": query.ref.as_dict(),
        "predicate_ref": predicate.ref.as_dict(),
        "release_refs": [index.release.release_ref.as_dict() for index in sorted(indices, key=lambda x: x.release.release_ref.key)],
        "release_replay_refs": [index.release.replay_manifest.ref.as_dict() for index in sorted(indices, key=lambda x: x.release.release_ref.key)],
        "source_scope_mode": profile.source_scope_mode,
        "measure_kind": profile.measure_kind,
        "risk_set_type": profile.risk_set_type,
        "target_domain_identity": plan.domain_identity,
        "risk_member_refs": [ref.as_dict() for ref in evaluation.risk_members],
        "denominator_member_refs": [ref.as_dict() for ref in evaluation.denominator_members],
        "complete_cells": list(_cell_projection(evaluation)),
    }
    if evaluation.unresolved_condition_member_refs:
        material["unresolved_condition_member_refs"] = [
            ref.as_dict() for ref in evaluation.unresolved_condition_member_refs
        ]
    digest = semantic_hash(material)
    return ExactRef(
        "PRE553_I03_QUERY_REPLAY",
        f"urn:rawlsing:pre553:i03-query-replay:sha256:{digest}",
        digest,
    )


def _build_fact(
    indices: Sequence[_ReleaseIndex],
    *,
    query: EmpiricalQuerySpec,
    predicate: EmpiricalPredicate,
    plan: _TargetPlan,
    profile: _ExecutionProfile,
    evaluation: _Evaluation,
    registry: AuthorityRegistry,
    extra_authority_refs: Iterable[AuthorityRef] = (),
) -> EmpiricalFact:
    replay_ref = _make_execution_replay_ref(
        query=query,
        predicate=predicate,
        indices=indices,
        plan=plan,
        profile=profile,
        evaluation=evaluation,
    )
    query_auth = _validate_public_object_authorities(query, registry)
    predicate_auth = _validate_public_object_authorities(predicate, registry)
    grammar_auth = _authority(predicate.grammar_authority_ref, "predicate.grammar_authority_ref")
    try:
        grammar_snapshot = registry.resolve_exact(grammar_auth).snapshot
    except Pre553AuthorityError:
        try:
            from rawlsing_next.pre553_runtime_context import current_runtime_authorities
            runtime = current_runtime_authorities()
        except ImportError:
            runtime = None
        if runtime is None or not runtime.is_positive_runtime_predicate_authority(grammar_auth):
            raise
        runtime.validate_predicate(predicate)
    else:
        if grammar_snapshot.typed_state != "ALLOW":
            raise Pre553AuthorityError("predicate grammar authority is not positive")
    semantic_query_auths = _canonical_authorities(
        _authority(value, "query.query_authority_refs") for value in query.query_authority_refs
    )
    for ref in semantic_query_auths:
        if registry.resolve_exact(ref).snapshot.typed_state != "ALLOW":
            raise Pre553AuthorityError("exact query authority is not positive")

    all_auth = _canonical_authorities(
        (*query_auth, *predicate_auth, grammar_auth, *semantic_query_auths,
         *evaluation.used_authority_refs, *extra_authority_refs,
         *(ref for component in plan.components for ref in component.topology_authority_refs),
         *(ref for component in plan.components for ref in component.response_semantic_authority_refs))
    )
    provenance = _canonical_refs([
        *(index.release.release_ref for index in indices),
        *(index.release.replay_manifest.ref for index in indices),
        *(index.universe.ref for index in indices),
        *(obj.ref for obj in evaluation.used_objects),
    ])
    dependency_refs = _canonical_refs([query.ref, predicate.ref, replay_ref, *provenance])
    measure_ref = _exact(query.measure_basis_ref, "query.measure_basis_ref")
    risk_ref = _exact(query.risk_set_ref, "query.risk_set_ref")
    condition_ref = _exact(query.condition_predicate_ref, "query.condition_predicate_ref")
    universe_refs = _canonical_refs(index.universe.ref for index in indices)
    weighted_resolved = None
    if evaluation.weighted_cells is not None:
        weighted_resolved = sum(evaluation.weighted_cells.values(), Fraction(0, 1))

    return EmpiricalFact(
        typed_state=evaluation.fact_state,
        authority_snapshot_refs=all_auth,
        dependency_refs=dependency_refs,
        producer_replay_locator_or_reference_root=replay_ref,
        empirical_query_spec_ref=query.ref,
        empirical_universe_refs=universe_refs,
        target_topology={
            "arity": plan.arity,
            "joint_order_semantics": plan.joint_order_semantics,
            "target_domain_identity": plan.domain_identity,
            "complete_cell_semantic_projection": list(_cell_projection(evaluation)),
            **({
                "representation_mode": "SPARSE_OBSERVED_SUPPORT@1",
                "full_domain_descriptor": dict(plan.full_domain_descriptor),
            } if plan.sparse_observed_support and plan.full_domain_descriptor is not None else {}),
            **({
                "condition_membership_uncertainty": {
                    "state": "UNRESOLVED_CONDITION_MEMBERSHIP",
                    "member_refs": [
                        ref.as_dict() for ref in evaluation.unresolved_condition_member_refs
                    ],
                    "known_true_denominator": evaluation.raw_denominator,
                    "eligible_risk_n": len(evaluation.risk_members),
                }
            } if evaluation.unresolved_condition_member_refs else {}),
        },
        condition_predicate_ref=condition_ref,
        risk_set_ref=risk_ref,
        raw_numerator_support=evaluation.raw_resolved_target_support,
        raw_denominator_support=evaluation.raw_denominator,
        weighted_numerator_support_if_authorized=_fraction_material(weighted_resolved),
        weighted_denominator_support_if_authorized=_fraction_material(evaluation.weighted_denominator),
        measure_basis_ref=measure_ref,
        response_state_semantics_ref=profile.response_state_semantics_ref,
        uncertainty_method_or_typed_state=profile.uncertainty_method_or_typed_state,
        source_empirical_provenance_refs=provenance,
        replay_ref=replay_ref,
        query_execution_contract_id=QUERY_EXECUTION_CONTRACT_ID,
        execution_detail=evaluation.detail,
        source_scope_mode=profile.source_scope_mode,
        measure_kind=profile.measure_kind,
        risk_set_type=profile.risk_set_type,
        risk_set_member_refs=evaluation.risk_members,
        denominator_member_refs=evaluation.denominator_members,
        target_domain_identity=plan.domain_identity,
        raw_resolved_target_support=evaluation.raw_resolved_target_support,
    )


def _build_negative_fact(
    *,
    query: EmpiricalQuerySpec,
    predicate: EmpiricalPredicate,
    profile: _ExecutionProfile,
    p01_state: str,
    p02_failure_state: str,
    detail: str,
    universe_refs: Iterable[ExactRef],
    release_refs: Iterable[ExactRef],
) -> EmpiricalFact:
    """Build a deterministic typed nonpositive fact from still-trustworthy exact inputs.

    Identity/hash tampering is never converted into a semantic negative; callers must
    invoke this helper only after query/predicate public identities and exact core refs
    have been verified.
    """
    universes = _canonical_refs(universe_refs)
    releases = _canonical_refs(release_refs)
    condition_ref = _exact(query.condition_predicate_ref, "query.condition_predicate_ref")
    risk_ref = _exact(query.risk_set_ref, "query.risk_set_ref")
    measure_ref = _exact(query.measure_basis_ref, "query.measure_basis_ref")
    replay_material = {
        "contract": QUERY_EXECUTION_CONTRACT_ID,
        "query_ref": query.ref.as_dict(),
        "predicate_ref": predicate.ref.as_dict(),
        "source_scope_mode": profile.source_scope_mode,
        "universe_refs": [ref.as_dict() for ref in universes],
        "release_refs": [ref.as_dict() for ref in releases],
        "p01_state": p01_state,
        "p02_failure_state": p02_failure_state,
        "detail": detail,
    }
    digest = semantic_hash(replay_material)
    replay_ref = ExactRef(
        "PRE553_I03_QUERY_REPLAY",
        f"urn:rawlsing:pre553:i03-query-replay:sha256:{digest}",
        digest,
    )
    provenance = _canonical_refs([*universes, *releases])
    authority_refs = _canonical_authorities([
        *query.authority_snapshot_refs, *predicate.authority_snapshot_refs
    ])
    return EmpiricalFact(
        typed_state=p01_state,
        authority_snapshot_refs=authority_refs,
        dependency_refs=_canonical_refs([query.ref, predicate.ref, replay_ref, *provenance]),
        producer_replay_locator_or_reference_root=replay_ref,
        empirical_query_spec_ref=query.ref,
        empirical_universe_refs=universes,
        target_topology={
            "requested_target_arity_and_topology": query.target_arity_and_topology,
            "p02_failure_state": p02_failure_state,
        },
        condition_predicate_ref=condition_ref,
        risk_set_ref=risk_ref,
        raw_numerator_support=0,
        raw_denominator_support=0,
        weighted_numerator_support_if_authorized=None,
        weighted_denominator_support_if_authorized=None,
        measure_basis_ref=measure_ref,
        response_state_semantics_ref=profile.response_state_semantics_ref,
        uncertainty_method_or_typed_state=profile.uncertainty_method_or_typed_state,
        source_empirical_provenance_refs=provenance,
        replay_ref=replay_ref,
        query_execution_contract_id=QUERY_EXECUTION_CONTRACT_ID,
        execution_detail=detail,
        source_scope_mode=profile.source_scope_mode,
        measure_kind=profile.measure_kind,
        risk_set_type=profile.risk_set_type,
        p02_failure_state=p02_failure_state,
    )


__all__ = [
    "_GroupCore", "_evaluate_index_group", "_evaluate_index_group_core",
    "_materialize_grouped_evaluation", "_validate_group_core_authorities",
    "_group_core_fingerprint", "_respondent_root",
    "_predicate_identity", "_target_plan_identity", "_registry_fingerprint",
    "_build_fact", "_build_negative_fact",
]
