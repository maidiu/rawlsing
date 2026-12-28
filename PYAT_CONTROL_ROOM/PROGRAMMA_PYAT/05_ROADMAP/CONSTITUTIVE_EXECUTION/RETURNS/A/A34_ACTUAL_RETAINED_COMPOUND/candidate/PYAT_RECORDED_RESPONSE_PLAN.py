"""Recorded-response read-time plan and issuance helpers for SRC04 R13 Q103.

This module implements the exact historical Q006 Q103 recorded-response plan
against the retained R13 country release without editing the prepared release:

* each allowed recorded q103 raw code becomes a transformed RespondentEvent
  with typed_state SUBSTANTIVE_RESPONSE and raw_response_value equal to that
  code, using the principal-issued transform authority;
* q103 recorded members get ELIGIBLE_APPLICABLE routing only under the custom
  recorded-membership risk set; physical missing stays a separate tally;
* the existing C11 repository and I03 executor are used unchanged.

It never changes the prepared sidecar, projection, release identity, original
events or source bytes, and never issues authority by itself.
"""
from __future__ import annotations

from dataclasses import replace
from types import MappingProxyType
from typing import Any, Mapping

from rawlsing_next._pre553_query_predicate import _build_release_index
from rawlsing_next.pre553_empirical_query import _i03_index_attestation
from rawlsing_next.pre553_empirical_objects import (
    AuthorityRef, AuthoritySnapshot, EmpiricalPredicate, EmpiricalQuerySpec,
    ExactRef, RespondentEvent, RoutingEligibilityFact, authority_ref,
    canonical_json, canonicalize, exact_ref, make_empirical_predicate,
    semantic_hash,
)
from rawlsing_next.pre553_r5_codec import R5TypedValueCodec

CODEC = R5TypedValueCodec()


class RecordedPlanError(ValueError):
    pass


def _ref(kind: str, ns: str, material_value: Any) -> ExactRef:
    h = semantic_hash(material_value)
    return ExactRef(kind, f"urn:rawlsing:src04:r13:{ns}:sha256:{h}", h)


def _auth_new(*, authority_id: str, kind: str, operation: str,
              families: tuple[str, ...], scope: Mapping[str, Any],
              principal_decision_ref: ExactRef) -> AuthoritySnapshot:
    content = semantic_hash({
        "schema": "SRC04_R13_RECORDED_RESPONSE_AUTHORITY@1",
        "authority_id": authority_id,
        "authority_kind": kind,
        "operation": operation,
        "scope": dict(scope),
        "principal_decision_ref": principal_decision_ref.as_dict(),
    })
    replay_ref = ExactRef(
        "REPLAY_PROTOCOL", f"urn:rawlsing:src04:r13:{authority_id}:replay",
        semantic_hash({"authority_id": authority_id, "scope": dict(scope),
                       "principal_decision_ref": principal_decision_ref.as_dict()}),
    )
    return AuthoritySnapshot(
        typed_state="ALLOW", authority_snapshot_refs=(), dependency_refs=(principal_decision_ref,),
        producer_replay_locator_or_reference_root=replay_ref,
        authority_id=authority_id, authority_version="1.0.0",
        authority_content_hash=content, authority_kind=kind,
        decision_state="ALLOW", governed_operations=(operation,),
        governed_object_families=families, scope_envelope=dict(scope),
        effective_time_or_interval="2026-12-17_PRINCIPAL_DECISION_CURRENT",
        parent_authority_refs=(), negative_limit_refs=(), supersession_refs=(),
        interpretation_semantics_fingerprint=content, replay_protocol_ref=replay_ref,
    )


def positive_projection_overlay(snapshot: AuthoritySnapshot, *,
                                principal_decision_ref: ExactRef) -> AuthoritySnapshot:
    """Mechanically overlay principal authorization on retained projection authority refs.

    The retained R13 projection authority snapshots are DEFER. The sealed
    universe/event/routing objects carry those historical authority_refs. This
    overlay keeps the exact authority_ref identity but makes the snapshot
    positive ONLY within this issued workload catalog, with the principal
    decision as dependency. The overlay is never persisted into the prepared
    release or the projection.
    """
    if type(snapshot) is not AuthoritySnapshot:
        raise RecordedPlanError("exact projection AuthoritySnapshot required")
    return AuthoritySnapshot(
        typed_state="ALLOW", authority_snapshot_refs=(), dependency_refs=(principal_decision_ref,),
        producer_replay_locator_or_reference_root=snapshot.producer_replay_locator_or_reference_root,
        authority_id=snapshot.authority_id, authority_version=snapshot.authority_version,
        authority_content_hash=snapshot.authority_content_hash, authority_kind=snapshot.authority_kind,
        decision_state="ALLOW", governed_operations=snapshot.governed_operations,
        governed_object_families=snapshot.governed_object_families,
        scope_envelope=dict(snapshot.scope_envelope),
        effective_time_or_interval=snapshot.effective_time_or_interval,
        parent_authority_refs=snapshot.parent_authority_refs,
        negative_limit_refs=snapshot.negative_limit_refs,
        supersession_refs=snapshot.supersession_refs,
        interpretation_semantics_fingerprint=snapshot.interpretation_semantics_fingerprint,
        replay_protocol_ref=snapshot.replay_protocol_ref,
    )


def _translate_scalar_topology(fields: Any) -> Any:
    if not isinstance(fields, Mapping) or fields.get("kind") != "SCALAR":
        return fields
    if set(fields) - {"kind", "index"}:
        raise RecordedPlanError("saved scalar topology has unsupported fields")
    if fields.get("index") not in (None, 0):
        raise RecordedPlanError("saved scalar topology is not singular zero")
    out = dict(fields)
    out["kind"] = "SCALAR_SINGULAR"
    return out


def _unwrap_raw(value: Any) -> Any:
    if isinstance(value, Mapping) and "$raw_physical_value" in value:
        material_value = value["$raw_physical_value"]
        if not isinstance(material_value, Mapping) or "token" not in material_value:
            raise RecordedPlanError("invalid raw physical value wrapper")
        decoded = CODEC.decode(material_value["token"])
        if isinstance(decoded, float) and decoded.is_integer():
            return int(decoded)
        return decoded
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def build_plan_material(*, question_id: str, native_question_ref: ExactRef,
                        universe_ref: ExactRef, source_sha256: str,
                        release_ref: ExactRef, replay_ref: ExactRef,
                        allowed_raw_codes: tuple[str, ...],
                        interpretation: Mapping[str, tuple[str, str]],
                        principal_decision_ref: ExactRef,
                        historical_interpretation_sha256: str, country: int,
                        release_identity: Mapping[str, Any],
                        condition_raw_codes: tuple[str, ...] | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    if condition_raw_codes is not None:
        condition_raw_codes = tuple(str(x) for x in condition_raw_codes)
        if not condition_raw_codes or not set(condition_raw_codes) <= set(allowed_raw_codes):
            raise RecordedPlanError("condition subset must be nonempty allowed codes")
        workload_kind = "CONDITIONAL_RECORDED_RESPONSE_SUBSET_ONLY"
        op_suffix = "RECORDED-RESPONSE-CONDITIONAL-SUBSET-ONLY"
    else:
        workload_kind = "UNARY_RECORDED_RESPONSE"
        op_suffix = "RECORDED-RESPONSE-ONLY"
    op = f"SRC04-R13-C{country}-{question_id.upper()}-{op_suffix}"
    scope = {
        "operation": op,
        "question_id": question_id,
        "native_question_ref": native_question_ref.as_dict(),
        "source_universe_refs": [universe_ref.as_dict()],
        "source_sha256": source_sha256,
        "release": f"{release_ref.kind}|{release_ref.object_id}|{release_ref.content_hash}",
        "replay": replay_ref.key,
        "host": "USER_LOCAL_MAC",
        "verified_machine_hostname": "mainMac.lan",
        "purpose": "SRC04_R13_ORIGINAL_FORGE_EMPIRICAL_INVESTIGATION",
        "principal_decision_ref": principal_decision_ref.as_dict(),
        "historical_q103_interpretation_decision_sha256": historical_interpretation_sha256,
        "recorded_raw_codes": list(allowed_raw_codes),
        "condition_raw_codes": list(condition_raw_codes) if condition_raw_codes is not None else None,
        "interpretation": {k: list(v) for k, v in sorted(interpretation.items())},
        "denominator": {
            "asked_risk": "HELD_ROUTING_UNKNOWN",
            "unit": "distinct exact respondent occurrence with one allowed recorded raw code",
            "physical_missing": "separate coverage tally; excluded from recorded outcomes",
            "weights": "NONE",
            "population_inference": "NONE",
        },
        "negative_limits": [
            "UNKNOWN_ROUTING_IS_NOT_ELIGIBILITY",
            "NO_WEIGHTS_OR_POPULATION_INFERENCE",
            "NO_EXTERNAL_EXPORT",
            "NO_EXPANDED_SOURCE_ACCESS",
            "NO_Q612_ATTRIBUTION",
            "NO_Q217_ACCESS",
            "NO_CANONICAL_MAPPING_OR_DISCOVERY_ACTIVATION",
            "NO_EFFECT_OUTSIDE_PRINCIPAL_SCOPE",
        ],
    }
    release_ref_key = f"{release_ref.kind}|{release_ref.object_id}|{release_ref.content_hash}"
    source_auth = _auth_new(authority_id=f"SRC04-R13-C{country}-Q103-SOURCE",
        kind="SOURCE_SEMANTICS_TOPOLOGY", operation=op,
        families=("EmpiricalUniverse@1.0.0", "RespondentEvent@1.0.0", "RoutingEligibilityFact@1.0.0",
                  "EmpiricalPredicate@1.0.0", "EmpiricalQuerySpec@1.0.0", "EmpiricalFact@1.0.0"),
        scope=scope, principal_decision_ref=principal_decision_ref)
    routing_auth = _auth_new(authority_id=f"SRC04-R13-C{country}-Q103-ROUTING",
        kind="ROUTING_RISK_SET", operation=op,
        families=("RoutingEligibilityFact@1.0.0",),
        scope=scope, principal_decision_ref=principal_decision_ref)
    query_auth = _auth_new(authority_id=f"SRC04-R13-C{country}-Q103-QUERY",
        kind="PREDICATE_GRAMMAR", operation=op,
        families=("EmpiricalFact@1.0.0", "EmpiricalPredicate@1.0.0", "EmpiricalQuerySpec@1.0.0"),
        scope=scope, principal_decision_ref=principal_decision_ref)
    transform_ref = ExactRef("RECORDED_RESPONSE_TRANSFORM",
        f"urn:rawlsing:src04:r13:country-{country}:q103:recorded-transform",
        semantic_hash({"scope": scope, "release_identity": dict(release_identity)}))
    risk_set_ref = ExactRef("RISK_SET",
        f"urn:rawlsing:src04:r13:country-{country}:q103:recorded-membership",
        semantic_hash({"scope": scope, "policy": "RECORDED_MEMBERSHIP__PHYSICAL_MISSING_SEPARATE",
                       "release_identity": dict(release_identity)}))
    routing_rule_ref = ExactRef("ROUTING_RULE",
        f"urn:rawlsing:src04:r13:country-{country}:q103:recorded-membership-rule",
        semantic_hash({"scope": scope, "transform_ref": transform_ref.as_dict()}))
    response_state_semantics_ref = ExactRef("RECORDED_RESPONSE_STATE_SEMANTICS",
        f"urn:rawlsing:src04:r13:country-{country}:q103:raw-recorded-states",
        semantic_hash({"scope": scope, "transform_ref": transform_ref.as_dict()}))
    measure_basis_ref = ExactRef("MEASURE_BASIS", f"urn:rawlsing:src04:r13:country-{country}:q103:raw",
        semantic_hash({"scope": scope, "measure": "RAW"}))
    plan_body = {
        "schema": "SRC04_R13_RECORDED_RESPONSE_PLAN@1",
        "country": country,
        "question_id": question_id,
        "operation": op,
        "native_question_ref": native_question_ref.as_dict(),
        "universe_ref": universe_ref.as_dict(),
        "source_sha256": source_sha256,
        "release_ref": release_ref.as_dict(),
        "replay_ref": replay_ref.as_dict(),
        "allowed_raw_codes": list(allowed_raw_codes),
        "condition_raw_codes": list(condition_raw_codes) if condition_raw_codes is not None else None,
        "workload_kind": workload_kind,
        "interpretation": {k: list(v) for k, v in sorted(interpretation.items())},
        "principal_decision_ref": principal_decision_ref.as_dict(),
        "historical_interpretation_decision_sha256": historical_interpretation_sha256,
        "source_authority_ref": source_auth.authority_ref.as_dict(),
        "routing_authority_ref": routing_auth.authority_ref.as_dict(),
        "query_authority_ref": query_auth.authority_ref.as_dict(),
        "transform_ref": transform_ref.as_dict(),
        "risk_set_ref": risk_set_ref.as_dict(),
        "routing_rule_ref": routing_rule_ref.as_dict(),
        "response_state_semantics_ref": response_state_semantics_ref.as_dict(),
        "measure_basis_ref": measure_basis_ref.as_dict(),
        "policy": "RECORDED_MEMBERSHIP__UNKNOWN_ROUTING_NOT_ELIGIBILITY__PHYSICAL_MISSING_SEPARATE",
    }
    plan_sha = semantic_hash(plan_body)
    plan_ref = ExactRef("RECORDED_RESPONSE_PLAN",
        f"urn:rawlsing:src04:r13:country-{country}:q103:plan:sha256:{plan_sha}", plan_sha)
    plan = {**plan_body, "plan_ref": plan_ref.as_dict(), "plan_sha256": plan_sha}
    authorities = {
        "source": source_auth, "routing": routing_auth, "query": query_auth,
        "transform_ref": transform_ref, "risk_set_ref": risk_set_ref,
        "routing_rule_ref": routing_rule_ref,
        "response_state_semantics_ref": response_state_semantics_ref,
        "measure_basis_ref": measure_basis_ref, "plan_ref": plan_ref,
    }
    return plan, authorities


def _find_q103_events(seq: Any, question_ref: ExactRef) -> list[tuple[Any, ExactRef]]:
    """Return (event, original_ref) for q103 in one respondent's event sequence."""
    found: list[tuple[Any, ExactRef]] = []
    if hasattr(seq, "rows") and hasattr(seq, "lane"):
        # Compact country selector lane: inspect selectors cheaply, materialize only matches.
        rows = seq.rows
        lane = seq.lane
        for row in rows:
            try:
                sel = lane.selectors[row]
            except Exception:
                continue
            if getattr(sel, "native_question_ref", None) == question_ref:
                ev = lane.materialize(row)
                found.append((ev, ev.ref))
        return found
    for ev in seq:
        if getattr(ev, "native_question_ref", None) == question_ref:
            found.append((ev, ev.ref))
    return found


def build_q103_query_and_predicate(*, plan: Mapping[str, Any], authorities: Mapping[str, Any],
                                   universe_ref: ExactRef, question_ref: ExactRef,
                                   respondents: Mapping[str, Any],
                                   principal_decision_ref: ExactRef) -> tuple[EmpiricalPredicate, EmpiricalQuerySpec, dict[str, Any]]:
    source_auth = authorities["source"]
    query_auth = authorities["query"]
    risk_set_ref = authorities["risk_set_ref"]
    transform_ref = authorities["transform_ref"]
    _respondent_values = respondents.values() if hasattr(respondents, "values") else respondents
    member_refs = tuple(sorted((r.ref for r in _respondent_values), key=lambda r: r.key))
    membership_ref = ExactRef("BRANCH_MEMBERSHIP",
        f"urn:rawlsing:src04:r13:country-{plan['country']}:q103:all-respondents",
        semantic_hash({"respondents": [r.as_dict() for r in member_refs],
                       "plan_ref": plan["plan_ref"]}))
    branch_replay_ref = ExactRef("BRANCH_REPLAY",
        f"urn:rawlsing:src04:r13:country-{plan['country']}:q103:all-respondents-replay",
        semantic_hash({"membership": membership_ref.as_dict(), "plan_ref": plan["plan_ref"]}))
    condition_codes = plan.get("condition_raw_codes")
    if condition_codes is None:
        predicate_ast = {
            "op": "LEAF",
            "leaf_type": "DERIVED_BRANCH_COHORT",
            "branch_definition_id": "BRANCH-RECORDED-ALL",
            "resolved_predicate_hash_or_exact_membership_ref": membership_ref.as_dict(),
            "parent_ancestry_ref": ExactRef("BRANCH_PARENT", membership_ref.object_id,
                                            membership_ref.content_hash).as_dict(),
            "branch_algorithm_authority_ref": query_auth.authority_ref.as_dict(),
            "branch_membership_replay_ref": branch_replay_ref.as_dict(),
            "branch_source_scope_ref": universe_ref.as_dict(),
            "exact_member_respondent_refs": [r.as_dict() for r in member_refs],
        }
    else:
        values = [int(c) if str(c).isdigit() else str(c) for c in condition_codes]
        predicate_ast = {
            "op": "LEAF",
            "leaf_type": "SURVEY_RESPONSE_EVENT",
            "empirical_universe_ref": universe_ref.as_dict(),
            "question_semantic_ref": question_ref.as_dict(),
            "component_or_event_selector_ref": ExactRef(
                "EVENT_SELECTOR", f"urn:rawlsing:src04:r13:country-{plan['country']}:q103:any-occurrence",
                semantic_hash({"question": question_ref.as_dict(), "plan_ref": plan["plan_ref"]})).as_dict(),
            "response_value_or_state_ref": ExactRef(
                "VALUE_REF", f"urn:rawlsing:src04:r13:country-{plan['country']}:q103:condition-values",
                semantic_hash({"values": values, "plan_ref": plan["plan_ref"]})).as_dict(),
            "response_topology_authority_ref": source_auth.authority_ref.as_dict(),
            "response_semantic_authority_ref": source_auth.authority_ref.as_dict(),
            "operator": "IN",
            "exact_values": values,
        }
    predicate_replay = ExactRef("REPLAY_ROOT",
        f"urn:rawlsing:src04:r13:country-{plan['country']}:q103:predicate-replay",
        semantic_hash({"plan_ref": plan["plan_ref"], "grammar": query_auth.authority_ref.as_dict()}))
    predicate = make_empirical_predicate(
        predicate_ast=predicate_ast,
        typed_state="PREDICATE_RESOLVED_AUTHORIZED",
        authority_snapshot_refs=(query_auth.authority_ref,),
        dependency_refs=(principal_decision_ref, authorities["plan_ref"]),
        producer_replay_locator_or_reference_root=predicate_replay,
        grammar_authority_ref=query_auth.authority_ref,
        coordinate_question_value_refs=(),
        risk_set_refs=(risk_set_ref,),
        scope_refs=(universe_ref,),
        same_respondent_binding_semantics="EXACT_SCOPED_RESPONDENT",
        operator_semantics_refs=(
            ExactRef("OPERATOR_SEMANTICS", "BOOLEAN-AND-OR-NOT",
                     semantic_hash({"operator": "BOOLEAN-AND-OR-NOT"})),
        ),
    )
    allowed = tuple(str(x) for x in plan["allowed_raw_codes"])
    domain = tuple(int(code) if code.isdigit() else code for code in allowed)
    target_domain_replay = ExactRef("TARGET_DOMAIN",
        f"urn:rawlsing:src04:r13:country-{plan['country']}:q103:domain",
        semantic_hash({"domain": list(domain), "plan_ref": plan["plan_ref"]}))
    query_replay = ExactRef("REPLAY_ROOT",
        f"urn:rawlsing:src04:r13:country-{plan['country']}:q103:query-replay",
        semantic_hash({"plan_ref": plan["plan_ref"], "predicate_ref": predicate.ref.as_dict()}))
    included_states = sorted({"SUBSTANTIVE_RESPONSE", "DK", "REFUSAL", "SOURCE_SPECIFIC_SPECIAL"})
    grain = {
        "source_scope_mode": "SINGLE_UNIVERSE",
        "measure_kind": "RAW",
        "risk_set_type": "CUSTOM_GOVERNED_RISK_SET",
        "response_state_semantics_ref": authorities["response_state_semantics_ref"].as_dict(),
        "recorded_transform_ref": transform_ref.as_dict(),
        "uncertainty_method_or_typed_state": "UNCERTAINTY_UNQUANTIFIED",
        "query_operation": plan["operation"],
        "recorded_response_plan_ref": plan["plan_ref"],
        "recorded_response_plan_sha256": plan["plan_sha256"],
        "recorded_response_plan": dict(plan),
    }
    query = EmpiricalQuerySpec(
        typed_state="QUERY_AUTHORIZED_RESOLVABLE",
        authority_snapshot_refs=(query_auth.authority_ref,),
        dependency_refs=(predicate.ref, principal_decision_ref, authorities["plan_ref"]),
        producer_replay_locator_or_reference_root=query_replay,
        target_refs=(question_ref,),
        target_arity_and_topology={
            "arity": 1,
            "joint_order_semantics": "SEMANTIC_ORDERED",
            "components": [{
                "target_ref": question_ref.as_dict(),
                "topology": "SCALAR_SINGULAR",
                "domain": list(domain),
                "target_domain_replay_ref": target_domain_replay.as_dict(),
                "topology_authority_refs": [source_auth.authority_ref.as_dict()],
                "response_semantic_authority_refs": [source_auth.authority_ref.as_dict()],
                "included_states": included_states,
            }],
        },
        condition_predicate_ref=predicate.ref,
        risk_set_ref=risk_set_ref,
        empirical_universe_refs=(universe_ref,),
        scope_refs=(universe_ref,),
        measure_basis_ref=authorities["measure_basis_ref"],
        requested_output_grain=grain,
        query_authority_refs=(query_auth.authority_ref,),
    )
    return predicate, query, grain


def inject_recorded_index(repository, release, projection, plan: Mapping[str, Any], *,
                          authorities: Mapping[str, Any] | None = None,
                          catalog_authorities: tuple[AuthoritySnapshot, ...]) -> dict[str, Any]:
    """Install the read-time transformed I03 index into a fresh repository.

    Returns exact counts: recorded outcomes (no respondent values), physical
    missing (system-missing raw None vs absent event), and transformed event
    count. Never changes release/sidecar bytes.
    """
    if isinstance(plan, Mapping) and plan.get("schema") == "PYAT_UNIVERSAL_EFFECTIVE_OD_PLAN@1":
        from PYAT_OD_HARMONIZER_COMPILER import inject_universal_recorded_index
        return inject_universal_recorded_index(
            repository, release, projection, plan, catalog_authorities=catalog_authorities
        )
    if not isinstance(plan, Mapping) or plan.get("schema") != "SRC04_R13_RECORDED_RESPONSE_PLAN@1":
        raise RecordedPlanError("exact recorded response plan required")
    question_ref = exact_ref(plan["native_question_ref"], "native_question_ref")
    universe_ref = exact_ref(plan["universe_ref"], "universe_ref")
    allowed = tuple(str(x) for x in plan["allowed_raw_codes"])
    allowed_set = set(allowed)
    transform_ref = exact_ref(plan["transform_ref"], "transform_ref")
    risk_set_ref = exact_ref(plan["risk_set_ref"], "risk_set_ref")
    routing_rule_ref = exact_ref(plan["routing_rule_ref"], "routing_rule_ref")
    source_ref = authority_ref(plan["source_authority_ref"], "source_authority_ref")
    routing_ref = authority_ref(plan["routing_authority_ref"], "routing_authority_ref")
    plan_ref = exact_ref(plan["plan_ref"], "plan_ref")
    source_sha = plan["source_sha256"]
    base_index = _build_release_index(release, universe_ref)
    if base_index.universe.ref != universe_ref:
        raise RecordedPlanError("release index universe mismatch")
    events_by_respondent: dict[str, tuple[Any, ...]] = {}
    routing_by_respondent: dict[str, tuple[RoutingEligibilityFact, ...]] = {}
    system_missing = 0
    absent = 0
    recorded_n = 0
    for key, respondent in sorted(base_index.respondents.items()):
        seq = base_index.events_by_respondent.get(key, ())
        q103 = _find_q103_events(seq, question_ref)
        if len(q103) > 1:
            raise RecordedPlanError("duplicate q103 respondent occurrence")
        recorded_event = None
        raw = None
        if q103:
            orig_event, _ = q103[0]
            raw = _unwrap_raw(orig_event.raw_response_value)
            if raw is None:
                system_missing += 1
            else:
                if isinstance(raw, bool) or str(raw) not in allowed_set:
                    raise RecordedPlanError("UNKNOWN_Q103_RECORDED_RAW_CODE")
                fields = dict(orig_event.semantic_fields)
                fields.pop("typed_state", None)
                fields.pop("response_state", None)
                fields["multiplicity_order_rank_fields"] = _translate_scalar_topology(
                    fields.get("multiplicity_order_rank_fields"))
                fields["raw_response_value"] = raw
                fields["response_state"] = "SUBSTANTIVE_RESPONSE"
                fields["canonical_response_value_if_authorized"] = None
                fields["value_transform_authority_ref"] = transform_ref
                recorded_event = RespondentEvent(
                    typed_state="SUBSTANTIVE_RESPONSE",
                    authority_snapshot_refs=(source_ref,),
                    dependency_refs=(orig_event.ref,),
                    producer_replay_locator_or_reference_root=transform_ref,
                    **fields,
                )
                recorded_n += 1
        else:
            absent += 1
        events_by_respondent[key] = (recorded_event,) if recorded_event is not None else ()
        state = "ELIGIBLE_APPLICABLE" if recorded_event is not None else "NOT_ELIGIBLE"
        dependency = (recorded_event.ref,) if recorded_event is not None else ()
        replay_ref = ExactRef(
            "MEMBER_SET_REPLAY",
            f"recorded-src04-r13-c{plan['country']}-{plan['plan_sha256']}-{respondent.ref.content_hash}",
            semantic_hash({
                "plan_sha256": plan["plan_sha256"],
                "respondent": respondent.ref.as_dict(),
                "raw_code": raw,
                "state": state,
                "observation": "R13_RECORDED_RESPONSE_PLAN",
            }),
        )
        fact = RoutingEligibilityFact(
            typed_state=state, authority_snapshot_refs=(routing_ref,),
            dependency_refs=dependency, producer_replay_locator_or_reference_root=transform_ref,
            empirical_universe_ref=universe_ref, scoped_respondent_ref=respondent.ref,
            question_or_target_ref=question_ref, risk_set_ref=risk_set_ref,
            routing_rule_ref=routing_rule_ref, applicability_state=state, routing_state=state,
            parent_predicate_refs=(), member_set_replay_ref=replay_ref,
        )
        routing_by_respondent[key] = (fact,)
    new_index = replace(
        base_index,
        events_by_respondent=MappingProxyType(events_by_respondent),
        routing_by_respondent=MappingProxyType(routing_by_respondent),
        routing_lookup=None,
    )
    key = (release.release_ref, universe_ref)
    repository._i03_release_indices[key] = new_index
    repository._i03_index_attestations[key] = _i03_index_attestation(new_index)
    return {
        "plan_sha256": plan["plan_sha256"],
        "plan_ref": plan["plan_ref"],
        "release_ref": release.release_ref.as_dict(),
        "universe_ref": universe_ref.as_dict(),
        "question_ref": question_ref.as_dict(),
        "recorded_raw_codes": list(allowed),
        "transformed_event_n": recorded_n,
        "recorded_occurrence_n": recorded_n,
        "physical_missing_counts": {"system_missing": system_missing, "absent": absent},
        "routing_policy": "RECORDED_MEMBERSHIP__UNKNOWN_ROUTING_NOT_ELIGIBILITY",
        "denominator": "RECORDED_RESPONDENT_OCCURRENCES_WITH_ALLOWED_RAW_CODE",
        "weights": "NONE",
        "respondent_values_emitted": False,
    }


def plan_from_workload(workload) -> dict[str, Any] | None:
    """Return the recorded plan embedded in workload query grain, or None."""
    for req in getattr(workload, "requests", ()):
        try:
            q = workload.catalog.resolve_query_exact(req.query_ref)
        except Exception:
            continue
        grain = getattr(q, "requested_output_grain", None)
        if isinstance(grain, Mapping) and grain.get("recorded_response_plan") is not None:
            plan = dict(grain["recorded_response_plan"])
            if grain.get("recorded_response_plan_sha256") != plan.get("plan_sha256"):
                raise RecordedPlanError("workload recorded plan hash mismatch")
            return plan
    return None
