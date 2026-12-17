"""Exact C11 indexing and empirical predicate evaluation for PRE553 I03."""
from collections.abc import Iterator
from array import array
from bisect import bisect_left,bisect_right
from dataclasses import dataclass

from rawlsing_next._pre553_c11_execution_view import _CompactPublicObjects, _RespondentEvents
from rawlsing_next._pre553_verified_semantic_range import CertifiedRespondentEvents
from rawlsing_next._pre553_external_i02_certificate import _DiskSelectedRespondent
from rawlsing_next._pre553_query_common import *
from rawlsing_next.pre553_runtime_authority import Pre553RuntimeAuthoritySet

_SELECTOR_CONTRACT_VERSION = 1


class UnresolvedConditionMember(EmpiricalQueryResolutionError):
    """A real source cell has unknown interpretation in THIS condition.

    This is not authority denial, routing absence, an empty support set,
    or a negative Boolean match. Only this class may be transformed into
    a typed partial I03 result; other query failures remain refusals.
    """

def _question_matches(event: RespondentEvent | RoutingEligibilityFact, target: ExactRef) -> bool:
    if isinstance(event,(RoutingEligibilityFact,_RoutingRead)):
        return _ref_field(event, "question_or_target_ref") == target
    native = _ref_field(event, "native_question_ref")
    canonical = _ref_field(event, "canonical_question_ref_if_authorized", allow_none=True)
    return target == native or (canonical is not None and target == canonical)


def _select_respondent_events(
    index: _ReleaseIndex, respondent_key: str, target: ExactRef, *,
    native_only: bool = False, include_component: bool = False,
    states: frozenset[str] | None = None,
) -> Iterator[RespondentEvent | _EventRead]:
    """Internal selector contract v1, consumed by the existing I03 evaluator.

    Native fallback yields RespondentEvent; compact selection yields _EventRead.
    Both expose schema_id, exact ref, typed_state, native/canonical/component
    refs, authority_snapshot_refs, raw/canonical values, multiplicity/order/rank
    and response occurrence identity. Normalize refs with existing exact-ref
    helpers. Compact refs are detached exports; semantic values are frozen.
    Full native bodies and source/universe fields require the sealed index and
    exact resolver. Ordinary events_by_respondent sequence iteration is native.

    Preserve occurrence order and duplicates. native_only overrides component
    and canonical matching; states=None includes all states, an empty set none.
    Missing respondent keys raise KeyError. This handoff adds no authority:
    CarrierNeutralResearchExecutor.execute_i03 -> execute_empirical_query owns
    per-call source/authority checks, sealed-index validation and fact/replay
    semantics, including complete respondent universes and zero domains.
    """
    events = index.events_by_respondent[respondent_key]
    # S2-C's versioned saved-read session is explicitly recognized, rather
    # than accepting an arbitrary duck-typed selector as a native I03 issuer.
    from rawlsing_next.pre553_direct_estate_i03 import DirectSelectedRespondent
    if isinstance(events, (_RespondentEvents, CertifiedRespondentEvents,
                           _DiskSelectedRespondent, DirectSelectedRespondent)):
        yield from events.select(
            target, native_only=native_only, include_component=include_component, states=states,
        )
        return
    for event in events:
        if native_only:
            matches = _ref_field(event, "native_question_ref") == target
        else:
            matches = _question_matches(event, target) or (
                include_component and _ref_field(event, "component_or_subitem_ref", allow_none=True) == target
            )
        if matches and (states is None or event.typed_state in states):
            yield event


def _coordinate_matches(coordinate: EmpiricalCoordinateFact, ref: ExactRef) -> bool:
    native = _ref_field(coordinate, "native_coordinate_ref")
    canonical = _ref_field(coordinate, "canonical_coordinate_ref_if_authorized", allow_none=True)
    return ref == native or (canonical is not None and ref == canonical)


@dataclass(frozen=True,slots=True)
class _CountryRoutingLookup:
    """Packed target/risk postings over existing sealed routing tuples.

    Complete tuples remain available for predicates and evidence. The
    existing evaluator independently checks selected facts and authorities.
    """
    dimensions: Mapping
    rows: Mapping
    postings: Mapping
    by_target: Mapping

    @classmethod
    def build(cls,rows):
        from rawlsing_next.pre553_source_backed_c11_facade import _PackedRoutingRows
        import json
        dimensions={}
        postings={}
        decoded={}
        for respondent,facts in rows.items():
            pairs=[]
            if type(facts) is _PackedRoutingRows:
                def keys():
                    for i in range(len(facts)):
                        raw=facts.dimension_bytes(i)
                        key=decoded.get(raw)
                        if key is None:
                            key=tuple(exact_ref(json.loads(v)).key for v in raw)
                            if len(decoded)<16384:
                                decoded[raw]=key
                        yield key
            else:
                def keys():
                    for fact in facts:
                        yield (_ref_field(fact,"question_or_target_ref").key,
                               _ref_field(fact,"risk_set_ref").key)
            for i,key in enumerate(keys()):
                code=dimensions.setdefault(key,len(dimensions))
                pairs.append((code,i))
            pairs.sort()
            tag="I" if len(facts)<2**32 and len(dimensions)<2**32 else "Q"
            codes=array(tag,(a for a,b in pairs))
            offsets=array(tag,(b for a,b in pairs))
            postings[respondent]=(memoryview(codes.tobytes()).cast(tag),
                                  memoryview(offsets.tobytes()).cast(tag))
        by_target={}
        for (target,_),code in dimensions.items():
            by_target.setdefault(target,[]).append(code)
        return cls(MappingProxyType(dimensions),rows,MappingProxyType(postings),
                   MappingProxyType({k:tuple(v) for k,v in by_target.items()}))

    def _positions(self,respondent,code):
        codes,offsets=self.postings[respondent]
        lo,hi=bisect_left(codes,code),bisect_right(codes,code)
        return (offsets[i] for i in range(lo,hi))

    def __call__(self,*,respondent,target,risk_set):
        # Existing complete-fact locator ABI retained.
        facts=self.rows[respondent]
        code=self.dimensions.get((target,risk_set))
        return () if code is None else tuple(facts[i] for i in self._positions(respondent,code))

    def _selected(self,respondent,positions):
        from rawlsing_next.pre553_source_backed_c11_facade import _PackedRoutingRows
        facts=self.rows[respondent]
        read=facts._selector if type(facts) is _PackedRoutingRows else facts.__getitem__
        return tuple(read(i) for i in positions)

    def select(self,*,respondent,target,risk_set):
        code=self.dimensions.get((target,risk_set))
        return () if code is None else self._selected(respondent,self._positions(respondent,code))

    def select_target(self,*,respondent,target):
        # Routing predicate semantics require every matching risk-set fact,
        # in original canonical order, not only the query's selected risk.
        positions=sorted(i for code in self.by_target.get(target,())
                         for i in self._positions(respondent,code))
        return self._selected(respondent,positions)


def _build_release_index(release: C11LogicalRelease, universe_ref: ExactRef) -> _ReleaseIndex:
    public = release.public_objects
    packed=isinstance(public,_CompactPublicObjects) and public.routing is not None
    other=public.nonrouting if packed else release._public_non_events
    universes = [o for o in other if isinstance(o, EmpiricalUniverse) and o.ref == universe_ref]
    if len(universes) != 1:
        raise EmpiricalQueryResolutionError("exact universe must resolve once inside sealed C11 release")
    universe = universes[0]
    respondents: dict[str, RespondentIdentity] = {}
    for record in release.internal_records:
        if isinstance(record, RespondentIdentity) and record.empirical_universe_ref == universe_ref:
            key = record.ref.key
            if key in respondents and respondents[key] != record:
                raise EmpiricalQueryResolutionError("conflicting exact respondent identity")
            respondents[key] = record
    events: dict[str, list[RespondentEvent]] = {key: [] for key in respondents}
    coords: dict[str, list[EmpiricalCoordinateFact]] = {key: [] for key in respondents}
    routing: dict[str, list[RoutingEligibilityFact]] = {key: [] for key in respondents}
    weights: dict[str, list[WeightMeasureFact]] = {key: [] for key in respondents}
    relations: list[SourceUniverseRelation] = []
    for obj in other:
        if isinstance(obj, SourceUniverseRelation):
            if universe_ref.as_dict() in tuple(obj.source_universe_refs):
                relations.append(obj)
            continue
        if not isinstance(obj, (RespondentEvent, EmpiricalCoordinateFact,
                                RoutingEligibilityFact, WeightMeasureFact)):
            continue
        if _object_universe_ref(obj) != universe_ref:
            continue
        respondent_ref = _object_respondent_ref(obj)
        if respondent_ref.key not in respondents:
            raise EmpiricalQueryResolutionError(
                "public respondent-grain object references respondent absent from C11 RespondentIdentity")
        if isinstance(obj, RespondentEvent):
            events[respondent_ref.key].append(obj)
        elif isinstance(obj, EmpiricalCoordinateFact):
            coords[respondent_ref.key].append(obj)
        elif isinstance(obj, RoutingEligibilityFact):
            routing[respondent_ref.key].append(obj)
        else:
            weights[respondent_ref.key].append(obj)
    def freeze_rows(rows):
        return MappingProxyType({
            key: tuple(sorted(objects, key=lambda obj: obj.ref.key))
            for key, objects in rows.items()
        })

    routing_rows=(MappingProxyType(public.routing.scoped_rows(universe_ref,respondents))
                  if packed else freeze_rows(routing))
    lookup=None
    if isinstance(public,_CompactPublicObjects):
        from rawlsing_next.pre553_country_numeric_carrier import _CountryEventBodies
        if type(public.lane.bodies) is _CountryEventBodies:
            lookup=_CountryRoutingLookup.build(routing_rows)
    return _ReleaseIndex(
        release=release,
        universe=universe,
        respondents=MappingProxyType(respondents),
        events_by_respondent=(
            MappingProxyType({
                key: public.by_respondent.get((universe_ref, key), ()) for key in respondents
            })
            if isinstance(public, _CompactPublicObjects) else freeze_rows(events)
        ),
        coordinates_by_respondent=freeze_rows(coords),
        routing_by_respondent=routing_rows,
        routing_lookup=lookup,
        weights_by_respondent=freeze_rows(weights),
        source_relations=tuple(sorted(relations, key=lambda r: r.ref.key)),
    )


def _validate_public_object_authorities(
    obj: CanonicalSemanticObject | _EventRead,
    registry: AuthorityRegistry,
) -> tuple[AuthorityRef, ...]:
    runtime = None
    try:
        from rawlsing_next.pre553_runtime_context import current_runtime_authorities
        runtime = current_runtime_authorities()
    except ImportError:
        runtime = None

    resolved: list[AuthorityRef] = []
    for raw_ref in obj.authority_snapshot_refs:
        ref = _authority(raw_ref, f"{obj.schema_id}.authority_snapshot_ref")
        try:
            snapshot = registry.resolve_exact(ref).snapshot
        except Pre553AuthorityError:
            if runtime is None or not runtime.is_positive_runtime_predicate_authority(ref):
                raise
            resolved.append(ref)
            continue
        if snapshot.typed_state != "ALLOW":
            raise Pre553AuthorityError(
                f"{obj.schema_id} authority closure contains nonpositive exact snapshot")
        resolved.append(snapshot.authority_ref)
    if obj.schema_id != "AuthoritySnapshot" and not resolved:
        raise Pre553AuthorityError("public semantic object lacks authority closure")
    return tuple(resolved)


def _leaf_exact_values(
    node: Mapping[str, Any], *, exact_ref_field: str
) -> tuple[Any, ...]:
    _exact(node.get(exact_ref_field), exact_ref_field)
    values = node.get("exact_values")
    if values is None:
        if "exact_value" not in node:
            raise EmpiricalQueryResolutionError("predicate value leaf requires exact_value(s)")
        values = [node["exact_value"]]
    values = _require_sequence(values, "predicate exact_values")
    return tuple(canonicalize(v) for v in values)



def _refuse_unresolved_value_leaf(event: Any, node: Mapping[str, Any]) -> None:
    """Refuse all non-substantive values at substantive equality predicates.

    Exact typed-state diagnostics retain their historical meaning, including
    an explicitly named INVALID_UNRESOLVED; a substantive EQ/IN matcher never
    treats MISSING/DK/REFUSAL/IAP/NOT_ASKED as a real negative or a positive
    source-native value. NOT of such an unanswerable leaf stays unknown.
    Repeated-event callers scan ALL events and may still return known TRUE.
    """
    state = str(event.typed_state)
    leaf_type = node.get("leaf_type")
    diagnostic = (
        leaf_type == "TYPED_RESPONSE_STATE"
        or (leaf_type == "SURVEY_RESPONSE_EVENT"
            and node.get("operator") == "STATE_EQ")
    )
    if state == "INVALID_UNRESOLVED":
        if ((leaf_type == "TYPED_RESPONSE_STATE"
             and node.get("typed_state") == "INVALID_UNRESOLVED")
            or (leaf_type == "SURVEY_RESPONSE_EVENT"
                and node.get("operator") == "STATE_EQ"
                and node.get("typed_state") == "INVALID_UNRESOLVED")):
            return
        raise UnresolvedConditionMember(
            "UNRESOLVED_CONDITION_MEMBER: condition may not coerce INVALID_UNRESOLVED to Boolean"
        )
    if (leaf_type == "SURVEY_RESPONSE_EVENT"
            and node.get("operator") in {"EQ", "IN"}
            and state != "SUBSTANTIVE_RESPONSE"):
        raise UnresolvedConditionMember(
            "UNRESOLVED_CONDITION_MEMBER: source-typed non-substantive response has no value truth"
        )
    # Public native-value dialect is always a substantive response value;
    # the separately authorized TYPED_RESPONSE_STATE/STATE_EQ grammars are
    # the only way to ask about diagnostic response classes.
    if (node.get("operation") is not None and leaf_type == "SURVEY_RESPONSE_EVENT"
            and state != "SUBSTANTIVE_RESPONSE"):
        raise UnresolvedConditionMember(
            "UNRESOLVED_CONDITION_MEMBER: governed native value lacks substantive response"
        )


def _leaf_match(
    node: Mapping[str, Any],
    *,
    respondent: RespondentIdentity,
    index: _ReleaseIndex,
    registry: AuthorityRegistry,
    used: list[CanonicalSemanticObject | C11InternalRecord | _EventRead],
    used_auth: list[AuthorityRef],
    predicate_grammar_authority_ref: AuthorityRef | Mapping[str, Any] | None = None,
    runtime_authorities: Pre553RuntimeAuthoritySet | None = None,
    repository: C11Repository | None = None,
    derived_branch_memberships: Mapping[ExactRef, frozenset[ExactRef]] | None = None,
) -> bool:
    leaf_type = node.get("leaf_type")
    respondent_key = respondent.ref.key
    leaf_scope = node.get("empirical_universe_ref")
    if leaf_scope is not None and _exact(leaf_scope, "leaf.empirical_universe_ref") != index.universe.ref:
        return False
    if leaf_type == "EMPIRICAL_POSITION_COORDINATE":
        coordinate_ref = _exact(node.get("coordinate_semantic_ref"), "coordinate_semantic_ref")
        _exact(node.get("comparison_operator_ref"), "comparison_operator_ref")
        _exact(node.get("typed_state_policy_ref"), "typed_state_policy_ref")
        auth_ref = _authority(node.get("coordinate_authority_ref"), "coordinate_authority_ref")
        snapshot = registry.resolve_exact(auth_ref).snapshot
        if snapshot.typed_state != "ALLOW":
            raise Pre553AuthorityError("coordinate predicate authority is not positive")
        operator = node.get("operator")
        if operator not in {"EQ", "IN", "STATE_EQ"}:
            raise EmpiricalQueryResolutionError("coordinate predicate operator must be EQ/IN/STATE_EQ")
        values = _leaf_exact_values(node, exact_ref_field="value_or_value_set_ref") if operator != "STATE_EQ" else ()
        matches = [c for c in index.coordinates_by_respondent[respondent_key]
                   if _coordinate_matches(c, coordinate_ref)]
        effective_time = node.get("effective_or_reference_time")
        if effective_time is not None:
            matches = [c for c in matches if c.effective_or_reference_time == canonicalize(effective_time)]
        if not matches:
            return False
        if len({canonical_json(_semantic_value(c)) for c in matches}) > 1 and effective_time is None:
            raise EmpiricalQueryResolutionError(
                "coordinate predicate is temporally/value ambiguous without exact effective time")
        result = False
        for coordinate in matches:
            source_auth = _authority_field(coordinate, "source_semantic_authority_ref")
            if auth_ref != source_auth and auth_ref not in coordinate.authority_snapshot_refs:
                raise Pre553AuthorityError("predicate coordinate authority does not bind matched C11 fact")
            used.append(coordinate)
            used_auth.extend(_validate_public_object_authorities(coordinate, registry))
            if operator == "STATE_EQ":
                result = result or coordinate.typed_state == node.get("typed_state")
            else:
                if coordinate.typed_state != "OBSERVED_COORDINATE":
                    raise UnresolvedConditionMember("non-observed coordinate state leaves value membership unresolved")
                semantic = canonicalize(_semantic_value(coordinate))
                result = result or semantic in values
        return result

    if leaf_type == "SURVEY_RESPONSE_EVENT" and node.get("operation") is not None:
        runtime_authorities = runtime_authorities or index.runtime_authorities
        predicate_grammar_authority_ref = (
            predicate_grammar_authority_ref or index.runtime_predicate_grammar_authority_ref
        )
        repository = repository or index.runtime_repository
        if runtime_authorities is None or predicate_grammar_authority_ref is None or repository is None:
            try:
                from rawlsing_next.pre553_runtime_context import current_runtime_binding
                binding = current_runtime_binding()
            except ImportError:
                binding = None
            if binding is not None:
                runtime_authorities = runtime_authorities or binding.authorities
                predicate_grammar_authority_ref = (
                    predicate_grammar_authority_ref
                    or binding.predicate_grammar_authority_ref
                )
                repository = repository or binding.repository
        if runtime_authorities is None or predicate_grammar_authority_ref is None:
            raise Pre553AuthorityError(
                "governed public predicate dialect requires exact interpreter authority")
        if repository is None:
            raise Pre553AuthorityError(
                "predicate dialect release realization requires exact C11Repository")
        contract = runtime_authorities.resolve_predicate_dialect(
            predicate_grammar_authority_ref, node
        )
        question_ref, response_ref, native_value, scope_ref = contract.validate_leaf(node)
        runtime_authorities.require_realized_release(
            scope_ref,
            repository=repository,
            runtime_release_ref=index.release.release_ref,
        )
        result = False
        unresolved = False
        for event in _select_respondent_events(index, respondent_key, question_ref, native_only=True):
            used.append(event)
            used_auth.extend(_validate_public_object_authorities(event, registry))
            try:
                _refuse_unresolved_value_leaf(event, node)
            except UnresolvedConditionMember:
                unresolved = True
                continue
            if event.typed_state != "SUBSTANTIVE_RESPONSE":
                continue
            result = (
                runtime_authorities.match_exact_event_representation(
                    frozen_scope_ref=scope_ref,
                    runtime_release_ref=index.release.release_ref,
                    question_ref=question_ref,
                    response_value_ref=response_ref,
                    source_native_value=native_value,
                    event_raw_response_value=event.raw_response_value,
                ) or result
            )
        if result:
            return True
        if unresolved:
            raise UnresolvedConditionMember(
                "UNRESOLVED_CONDITION_MEMBER: no definite positive governed event"
            )
        return False

    if leaf_type == "SURVEY_RESPONSE_EVENT":
        question_ref = _exact(node.get("question_semantic_ref"), "question_semantic_ref")
        _exact(node.get("component_or_event_selector_ref"), "component_or_event_selector_ref")
        _exact(node.get("response_value_or_state_ref"), "response_value_or_state_ref")
        topo_auth = _authority(node.get("response_topology_authority_ref"),
                               "response_topology_authority_ref")
        response_auth = _authority(node.get("response_semantic_authority_ref"),
                                   "response_semantic_authority_ref")
        for ref in (topo_auth, response_auth):
            if registry.resolve_exact(ref).snapshot.typed_state != "ALLOW":
                raise Pre553AuthorityError("response predicate authority is not positive")
        operator = node.get("operator")
        if operator not in {"EQ", "IN", "STATE_EQ"}:
            raise EmpiricalQueryResolutionError("response predicate operator must be EQ/IN/STATE_EQ")
        values = _leaf_exact_values(node, exact_ref_field="response_value_or_state_ref") if operator != "STATE_EQ" else ()
        result = False
        unresolved = False
        for event in _select_respondent_events(index, respondent_key, question_ref):
            if response_auth not in event.authority_snapshot_refs or topo_auth not in event.authority_snapshot_refs:
                raise Pre553AuthorityError("predicate response/topology authority does not bind matched C11 event")
            used.append(event)
            used_auth.extend(_validate_public_object_authorities(event, registry))
            try:
                _refuse_unresolved_value_leaf(event, node)
            except UnresolvedConditionMember:
                unresolved = True
                continue
            if operator == "STATE_EQ":
                result = (event.typed_state == node.get("typed_state")) or result
            else:
                result = (canonicalize(_semantic_value(event)) in values) or result
        if result:
            return True
        if unresolved:
            raise UnresolvedConditionMember(
                "UNRESOLVED_CONDITION_MEMBER: no definite positive response event"
            )
        return False

    if leaf_type == "ROUTING_APPLICABILITY_STATE":
        question_ref = _exact(node.get("question_semantic_ref"), "question_semantic_ref")
        _exact(node.get("routing_or_applicability_state_ref"), "routing_or_applicability_state_ref")
        routing_auth = _authority(node.get("routing_authority_ref"), "routing_authority_ref")
        if registry.resolve_exact(routing_auth).snapshot.typed_state != "ALLOW":
            raise Pre553AuthorityError("routing predicate authority is not positive")
        desired = node.get("routing_state")
        if desired is None:
            raise EmpiricalQueryResolutionError("routing predicate requires exact routing_state")
        result = False
        routing=(index.routing_lookup.select_target(respondent=respondent_key,target=question_ref.key)
                 if type(index.routing_lookup) is _CountryRoutingLookup
                 else index.routing_by_respondent[respondent_key])
        for fact in routing:
            if not _question_matches(fact, question_ref):
                continue
            if routing_auth not in fact.authority_snapshot_refs:
                raise Pre553AuthorityError("routing predicate authority does not bind matched C11 fact")
            used.append(fact)
            used_auth.extend(_validate_public_object_authorities(fact, registry))
            result = result or fact.routing_state == desired or fact.applicability_state == desired
        return result

    if leaf_type == "TYPED_RESPONSE_STATE":
        question_ref = _exact(node.get("question_semantic_ref"), "question_semantic_ref")
        _exact(node.get("typed_state_ref"), "typed_state_ref")
        state_auth = _authority(node.get("state_semantic_authority_ref"),
                                "state_semantic_authority_ref")
        if registry.resolve_exact(state_auth).snapshot.typed_state != "ALLOW":
            raise Pre553AuthorityError("typed-response-state authority is not positive")
        desired = node.get("typed_state")
        if desired is None:
            raise EmpiricalQueryResolutionError("typed response predicate requires typed_state")
        result = False
        unresolved = False
        for event in _select_respondent_events(index, respondent_key, question_ref):
            if state_auth not in event.authority_snapshot_refs:
                raise Pre553AuthorityError("typed-state authority does not bind matched C11 event")
            used.append(event)
            used_auth.extend(_validate_public_object_authorities(event, registry))
            try:
                _refuse_unresolved_value_leaf(event, node)
            except UnresolvedConditionMember:
                unresolved = True
                continue
            result = (event.typed_state == desired) or result
        if result:
            return True
        if unresolved:
            raise UnresolvedConditionMember(
                "UNRESOLVED_CONDITION_MEMBER: typed-state question unresolved"
            )
        return False

    if leaf_type == "DERIVED_BRANCH_COHORT":
        branch_id = node.get("branch_definition_id")
        if not isinstance(branch_id, str) or not branch_id.strip():
            raise EmpiricalQueryResolutionError("branch_definition_id is required")
        membership_ref = _exact(node.get("resolved_predicate_hash_or_exact_membership_ref"),
                                "resolved_predicate_hash_or_exact_membership_ref")
        _exact(node.get("parent_ancestry_ref"), "parent_ancestry_ref")
        branch_auth = _authority(node.get("branch_algorithm_authority_ref"),
                                 "branch_algorithm_authority_ref")
        _exact(node.get("branch_membership_replay_ref"), "branch_membership_replay_ref")
        _exact(node.get("branch_source_scope_ref"), "branch_source_scope_ref")
        if registry.resolve_exact(branch_auth).snapshot.typed_state != "ALLOW":
            raise Pre553AuthorityError("branch predicate authority is not positive")
        if derived_branch_memberships is not None and membership_ref in derived_branch_memberships:
            member_refs = derived_branch_memberships[membership_ref]
        else:
            member_values = _require_sequence(node.get("exact_member_respondent_refs"),
                                              "exact_member_respondent_refs", allow_empty=True)
            member_refs = frozenset(
                _canonical_refs(_exact(v, "branch member ref") for v in member_values)
            )
        used_auth.append(branch_auth)
        return respondent.ref in member_refs

    raise Pre553SemanticCollapseError("unknown or forbidden empirical predicate leaf")


def _compile_derived_branch_memberships(
    node: Mapping[str, Any],
) -> dict[ExactRef, frozenset[ExactRef]]:
    """Compile exact derived-cohort membership once for one verified predicate AST.

    The predicate's semantic identity is verified before evaluation.  This cache is
    execution-local and nonauthoritative: it only avoids reparsing/re-sorting the
    same immutable exact member refs for every respondent.
    """
    compiled: dict[ExactRef, frozenset[ExactRef]] = {}

    def walk(raw: Mapping[str, Any]) -> None:
        op = raw.get("op")
        if op == "LEAF":
            if raw.get("leaf_type") != "DERIVED_BRANCH_COHORT":
                return
            membership_ref = _exact(
                raw.get("resolved_predicate_hash_or_exact_membership_ref"),
                "resolved_predicate_hash_or_exact_membership_ref",
            )
            member_values = _require_sequence(
                raw.get("exact_member_respondent_refs"),
                "exact_member_respondent_refs",
                allow_empty=True,
            )
            member_refs = frozenset(
                _canonical_refs(_exact(v, "branch member ref") for v in member_values)
            )
            prior = compiled.get(membership_ref)
            if prior is not None and prior != member_refs:
                raise EmpiricalQueryResolutionError(
                    "one exact derived-branch membership ref resolves to conflicting member sets"
                )
            compiled[membership_ref] = member_refs
            return
        children = raw.get("children")
        if children is None:
            return
        for child in _require_sequence(children, f"{op} children", allow_empty=False):
            walk(_require_mapping(child, f"{op} child"))

    walk(node)
    return compiled


def _eval_predicate(
    node: Mapping[str, Any],
    *,
    respondent: RespondentIdentity,
    index: _ReleaseIndex,
    registry: AuthorityRegistry,
    used: list[CanonicalSemanticObject | C11InternalRecord | _EventRead],
    used_auth: list[AuthorityRef],
    derived_branch_memberships: Mapping[ExactRef, frozenset[ExactRef]] | None = None,
) -> bool:
    op = node.get("op")
    if op == "LEAF":
        return _leaf_match(
            node, respondent=respondent, index=index, registry=registry,
            used=used, used_auth=used_auth,
            derived_branch_memberships=derived_branch_memberships,
        )
    if op == "NOT":
        children = _require_sequence(node.get("children"), "NOT children")
        if len(children) != 1:
            raise EmpiricalQueryResolutionError("NOT requires exactly one child")
        return not _eval_predicate(
            _require_mapping(children[0], "NOT child"),
            respondent=respondent, index=index, registry=registry,
            used=used, used_auth=used_auth,
            derived_branch_memberships=derived_branch_memberships,
        )
    if op in {"AND", "OR"}:
        children = _require_sequence(node.get("children"), f"{op} children")
        known_values: list[bool] = []
        unresolved_members: list[EmpiricalQueryResolutionError] = []
        # Evaluate EVERY child so exact authority/used-source receipts remain
        # complete. UNKNOWN is not False and cannot be negated into True.
        # But AND(False, UNKNOWN) and OR(True, UNKNOWN) are already
        # determinately False and True, respectively: do not suppress an
        # unaffected question merely because another branch has no mapping.
        # Never swallow any other source/authority/integrity exception.
        for child in children:
            try:
                known_values.append(_eval_predicate(
                    _require_mapping(child, f"{op} child"),
                    respondent=respondent, index=index, registry=registry,
                    used=used, used_auth=used_auth,
                    derived_branch_memberships=derived_branch_memberships,
                ))
            except UnresolvedConditionMember as exc:
                unresolved_members.append(exc)
        if op == "AND" and False in known_values:
            return False
        if op == "OR" and True in known_values:
            return True
        if unresolved_members:
            raise UnresolvedConditionMember(
                "UNRESOLVED_CONDITION_MEMBER: no conclusive "
                f"{op} membership with source-typed unresolved values"
            ) from unresolved_members[0]
        return all(known_values) if op == "AND" else any(known_values)
    raise EmpiricalQueryResolutionError("predicate op must be AND/OR/NOT/LEAF")


__all__ = ["_build_release_index", "_eval_predicate", "_question_matches", "_validate_public_object_authorities", "UnresolvedConditionMember"]
