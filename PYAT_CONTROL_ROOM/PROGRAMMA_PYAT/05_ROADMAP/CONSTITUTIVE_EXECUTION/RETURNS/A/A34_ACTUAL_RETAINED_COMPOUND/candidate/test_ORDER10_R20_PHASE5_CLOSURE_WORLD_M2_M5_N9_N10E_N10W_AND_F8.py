"""Order 10 (R20) Court — 100% Phase V Closure: M2–M5 World Portability, General N9, Safe Non-Canary N10E, N10W Join & F8 Privacy (T49–T55).

Zero `assert` statements (`0` `ast.Assert` nodes) so `PYTHONHASHSEED=89 python3 -B -O`
executes 100% of checks without optimization stripping.
"""
from __future__ import annotations

import ast
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any, Callable, Mapping

import pytest


def _must(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def _must_raise(
    exc_types: type[BaseException] | tuple[type[BaseException], ...],
    fn: Callable[[], Any],
    msg: str,
    substr: str | None = None,
) -> BaseException:
    try:
        fn()
    except exc_types as exc:
        if substr is not None and substr not in str(exc):
            raise AssertionError(f"{msg}: expected {substr!r} in {str(exc)!r}") from exc
        return exc
    except BaseException as exc:
        raise AssertionError(f"{msg}: expected {exc_types}, got {type(exc).__name__}: {exc}") from exc
    raise AssertionError(f"{msg}: expected {exc_types}, but call succeeded")


def _repo_root() -> Path:
    return Path(os.environ.get("C3_CANDIDATE_ROOT", str(Path(__file__).resolve().parent))).resolve()


def _sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _h_json(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


ORDER10_RECONFIGURED_16 = (
    "PYAT_N9_N10W_WORLD_SERVICE.py",
    "PYAT_SEAM_PROPOSED_WIRE_V1.py",
    "UNIVERSAL_STRUCTURAL_EXPLANATION.py",
    "rawlsing_next/m2_v555_atomic_route.py",
    "rawlsing_next/m3_v556_higher_order_structural.py",
    "rawlsing_next/m4_v557_v558_publication_repository.py",
    "rawlsing_next/m5_runtime_rsc_peer_prior.py",
    "rawlsing_next/objective_non_event_currentness_contract.py",
    "rawlsing_next/pre553_empirical_possibility_provider.py",
    "rawlsing_next/pre553_evidence_world_consumer.py",
    "rawlsing_next/pre553_service_f8_source_scope_binding.py",
    "rawlsing_next/pre553_service_source_applicability.py",
    "rawlsing_next/pre553_universal_empirical_extension.py",
    "rawlsing_next/pre553_universal_world_binding.py",
    "rawlsing_next/prev3_objective_position_v557_v558_publication.py",
    "rawlsing_next/source_backed_positioned_subject_possibility.py",
)


# ---------------------------------------------------------------------------
# Shared Phase V Helpers (M1 -> M2 -> M3 -> M4 -> M5 & Order-5 World Fixtures)
# ---------------------------------------------------------------------------
def _make_eligible_m1(seed_tag: str = "chan_alpha"):
    from rawlsing_next.m1_temporal_v554_admission_dedup import (
        M1_CONTRACT_ID,
        M1DecisionState,
        M1Evaluation,
        semantic_hash,
    )
    from rawlsing_next.m2_v555_atomic_route import TARGET_USE

    f1_mat = {"target_use": TARGET_USE, "seed_tag": seed_tag}
    f1_h = semantic_hash(f1_mat)
    f1_id = f"urn:rawlsing:v554:f1:sha256:{f1_h}"
    f1 = {"family": "F1", "state": "ELIGIBLE", "f1_id": f1_id, "material": f1_mat}

    f2_mat = {"lineage": seed_tag}
    f2_h = semantic_hash(f2_mat)
    f2_id = f"urn:rawlsing:v554:f2:sha256:{f2_h}"
    f2 = {"family": "F2", "disposition": "ELIGIBLE", "f2_id": f2_id, "material": f2_mat}

    b1_mat = {
        "f1_id_or_null": f1_id,
        "allowed_v555_structural_use": True,
        "decision_state": "ELIGIBLE",
        "sorted_f2_ids": [f2_id],
    }
    b1_h = semantic_hash(b1_mat)
    b1_id = f"urn:rawlsing:v554:b1:sha256:{b1_h}"
    b1 = {
        "family": "B1",
        "b1_id": b1_id,
        "allowed_v555_structural_use": True,
        "material": b1_mat,
    }
    return M1Evaluation(
        contract_id=M1_CONTRACT_ID,
        decision_state=M1DecisionState.ELIGIBLE,
        reason="eligible test fixture",
        governed_use_id=TARGET_USE,
        required_basis_kind="TEMPORAL",
        support_count=1,
        canonical_basis_semantic_id=f1_id,
        f1=f1,
        f2=(f2,),
        b1=b1,
        direct_v557_handoff=None,
        rejected_or_reference_only_basis_refs=(),
    )


def _make_m2_request(m1, mediator_id: str = "med_gate_A", receiver_id: str = "recv_pos_1"):
    from rawlsing_next.m1_temporal_v554_admission_dedup import semantic_hash
    from rawlsing_next.m2_v555_atomic_route import (
        CHANNEL_STRUCTURAL_ROLE_ID,
        RECEIVING_CONSTRAINT_KIND,
        ROUTE_AUTHORITY_ID,
        ROUTE_AUTHORITY_VERSION,
        ROUTE_RULE_ID,
        ROUTE_RULE_VERSION,
        ROUTE_SHAPE_ID,
        ROUTE_SHAPE_VERSION,
    )

    f1_id = m1.f1["f1_id"]
    f1_hash = semantic_hash(m1.f1)
    src_ref = {"kind": "STRUCTURAL_POS", "object_id": "src_pos_0", "content_hash": _h_json({"p": "src_0"})}
    chan_ref = {"kind": "STRUCTURAL_CHANNEL", "object_id": mediator_id, "content_hash": _h_json({"m": mediator_id})}
    recv_ref = {"kind": "STRUCTURAL_POS", "object_id": receiver_id, "content_hash": _h_json({"r": receiver_id})}
    c_auth = {"kind": "CLOSURE_AUTH", "object_id": "ca_1", "content_hash": _h_json({"ca": 1})}
    c_mat = {
        "f1_id": f1_id,
        "f1_content_hash": f1_hash,
        "source_structural_position_ref": src_ref,
        "structural_channel_ref": chan_ref,
        "receiving_structural_position_ref": recv_ref,
        "closure_authority_ref": c_auth,
    }
    closure = {**c_mat, "closure_content_hash": semantic_hash(c_mat)}
    return {
        "route_authority_ref": {"id": ROUTE_AUTHORITY_ID, "version": ROUTE_AUTHORITY_VERSION, "content_hash": _h_json({"ra": 1})},
        "route_rule_ref": {"id": ROUTE_RULE_ID, "version": ROUTE_RULE_VERSION, "content_hash": _h_json({"rr": 1})},
        "route_shape_ref": {"id": ROUTE_SHAPE_ID, "version": ROUTE_SHAPE_VERSION, "content_hash": _h_json({"rs": 1})},
        "f1_reference_closure": closure,
        "channel_structural_role_id": CHANNEL_STRUCTURAL_ROLE_ID,
        "receiving_constraint_kind": RECEIVING_CONSTRAINT_KIND,
        "producer_allowed_uses": ("CONTEXT",),
        "v556_higher_order_semantics_required": True,
        "v557_publication_authority": None,
    }


def _make_m4_repo_with_two_rules(include_external_stub: bool = False):
    from rawlsing_next.m4_v557_v558_publication_repository import (
        AuthorityRef,
        RepositoryEntry,
        V557DecisionState,
        V557PublicationEntry,
        build_role_authenticated_v558_repository_bundle,
        build_v557_publication_bundle,
        exact_resolution_key,
        govern_v557,
        make_external_resolution_binding,
        make_external_stub,
        make_index_manifest,
        make_producer_locator,
        make_structural_object,
        semantic_hash,
    )

    auth = AuthorityRef("V557_GOV_AUTH", "1.0.0", _h_json({"gov": "v557"}))
    obj_wage = make_structural_object(
        producer_family="V554",
        semantic_class="V554_TEMPORAL_AGGREGATE_DESCRIPTOR",
        object_id="urn:rule:wage_earner_relief",
        schema_id="RULE_SCHEMA",
        schema_version="1.0.0",
        typed_state="ELIGIBLE",
        producer_allowed_uses=("CONTEXT",),
        payload={"benefit_mode": "WAGE_RELIEF", "tier_rank": 1},
        source_stage="STAGE_M4_TEST",
    )
    obj_self = make_structural_object(
        producer_family="V554",
        semantic_class="V554_TEMPORAL_AGGREGATE_DESCRIPTOR",
        object_id="urn:rule:self_employed_buffer",
        schema_id="RULE_SCHEMA",
        schema_version="1.0.0",
        typed_state="ELIGIBLE",
        producer_allowed_uses=("CONTEXT",),
        payload={"benefit_mode": "SELF_BUFFER", "tier_rank": 2},
        source_stage="STAGE_M4_TEST",
    )
    obj_univ = make_structural_object(
        producer_family="V554",
        semantic_class="V554_TEMPORAL_AGGREGATE_DESCRIPTOR",
        object_id="urn:rule:universal_baseline",
        schema_id="RULE_SCHEMA",
        schema_version="1.0.0",
        typed_state="ELIGIBLE",
        producer_allowed_uses=("CONTEXT",),
        payload={"benefit_mode": "UNIVERSAL_FLOOR", "tier_rank": 0},
        source_stage="STAGE_M4_TEST",
    )
    objs = [obj_wage, obj_self, obj_univ]
    ext_bindings = []
    ext_body = {"benefit_mode": "EXTERNAL_ARCHIVE_RULE", "tier_rank": 9}
    if include_external_stub:
        ext_stub = make_external_stub(
            producer_family="V554",
            semantic_class="V554_TEMPORAL_AGGREGATE_DESCRIPTOR",
            object_id="urn:rule:external_stub",
            content_hash=semantic_hash(ext_body),
            schema_id="RULE_SCHEMA",
            schema_version="1.0.0",
            typed_state="ELIGIBLE",
            producer_allowed_uses=("CONTEXT",),
            source_stage="STAGE_M4_EXT",
        )
        objs.append(ext_stub)
        ext_bindings.append(make_external_resolution_binding(ext_stub, resolver_authority=AuthorityRef("EXT_RES", "1.0.0", _h_json({"ext": 1}))))

    pub_entries = []
    repo_entries = []
    for idx, o in enumerate(objs, 1):
        gov = govern_v557(o, decision_state=V557DecisionState.ALLOW_CONTEXT_ONLY, v557_allowed_uses=("CONTEXT",), authority_ref=auth)
        pub_entries.append(V557PublicationEntry(o, gov))
        loc = make_producer_locator(
            o,
            gov,
            logical_collection_kind="V554_STRUCTURAL_COLLECTION",
            authoritative_build_id=f"BUILD_{idx}",
            authoritative_build_hash=_h_json({"b": idx}),
            producer_contract_id="M1_CONTRACT",
            producer_contract_version="1.0.0",
            producer_contract_hash=_h_json({"pc": 1}),
        )
        repo_entries.append(RepositoryEntry(o, gov, loc))

    pub = build_v557_publication_bundle(pub_entries)
    idx_man = make_index_manifest(repo_entries)
    repo = build_role_authenticated_v558_repository_bundle(
        pub,
        repo_entries,
        reference_edges=(),
        external_bindings=tuple(ext_bindings),
        index_manifest=idx_man,
    )
    keys = {e.obj.object_id: exact_resolution_key(e.locator) for e in repo_entries}
    return repo, keys, ext_body


# ===========================================================================
# 1. Anti-Duplication, Static Locks, Order-5 AST Purity & UNIVERSAL_* Vocab
# ===========================================================================
def test_o10_01_anti_duplication_locks_ast_purity_and_universal_vocab() -> None:
    root = _repo_root()
    expected_locks = {
        "PYAT_OPERATOR_COLD_FF01_WELD.py": "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b",
        "authored_world_handoff.py": "43213f931df3a79fdc2cf7fdbe42063489fbc2af1ef91fd7bb595413198497e3",
        "relational_context.py": "be3f8fef14cdebc725b566292c1100bf24f636fc2d652d2456287e9127050587",
        "rawlsing_next/pre553_source_mapping_metadata.py": "e82b43b5d246d6876955cae157aa395368a764c4851af9b066967ec79b9097c1",
    }
    for rel, exp in expected_locks.items():
        _must(_sha256_file(root / rel) == exp, f"Lock drift on {rel}")

    from rawlsing_next import _pre553_country_preparation
    _must(
        _pre553_country_preparation._abi() == "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432",
        "_abi() drifted",
    )

    # Order-5 AST purity (0 Assert, 0 Div, 0 float literals, 0 coupled imports)
    coupled = {
        "_test_only_gss_slice_fixture",
        "authored_world_handoff",
        "c175_material_world_preview",
        "construct_parent",
        "researchledger",
        "sorok_owner_dependency",
        "temporal_method_candidate",
        "um_sorok_organism",
        "um_sorok_organism_r3",
    }
    for o5 in (
        "PYAT_C1_CONVERGENCE_GATE.py",
        "PYAT_F6_CROSS_SOURCE_COMPOSITION.py",
        "PYAT_F7_HISTORICAL_CHANGE.py",
        "PYAT_N9_N10W_WORLD_SERVICE.py",
        "PYAT_SEAM_PROPOSED_WIRE_V1.py",
    ):
        tree = ast.parse((root / o5).read_text(encoding="utf-8"), filename=o5)
        for node in ast.walk(tree):
            _must(not isinstance(node, ast.Assert), f"ast.Assert in {o5}")
            _must(not isinstance(node, ast.Div), f"ast.Div in {o5}")
            _must(not (isinstance(node, ast.Constant) and type(node.value) is float), f"float literal in {o5}")
            if isinstance(node, ast.Import):
                for al in node.names:
                    _must(al.name.split(".")[0] not in coupled, f"coupled import {al.name} in {o5}")
            if isinstance(node, ast.ImportFrom) and node.module:
                _must(node.module.split(".")[0] not in coupled, f"coupled import {node.module} in {o5}")

    # All 16 reconfigured Order-10 owners + this court have 0 ast.Assert
    for rel in (*ORDER10_RECONFIGURED_16, Path(__file__).name):
        t = ast.parse((root / rel).read_text(encoding="utf-8"), filename=rel)
        _must(not any(isinstance(n, ast.Assert) for n in ast.walk(t)), f"ast.Assert in {rel}")

    # All 6 UNIVERSAL_* modules (including UNIVERSAL_STRUCTURAL_EXPLANATION.py!) have 0 forbidden domain tokens
    forbidden_vocab = (
        "survey", "respondent", "questionnaire", "barometer",
        "world values", "arab", "i03", "s04", "country", "wave",
    )
    for u_rel in (
        "UNIVERSAL_ALIGNMENT.py",
        "UNIVERSAL_CONCEPT_FORMATION.py",
        "UNIVERSAL_INQUIRY_ENGINE.py",
        "UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION.py",
        "UNIVERSAL_STRUCTURAL_EXPLANATION.py",
        "UNIVERSAL_TRAJECTORY_STRUCTURE.py",
    ):
        low = (root / u_rel).read_text(encoding="utf-8").lower()
        for tok in forbidden_vocab:
            _must(tok not in low, f"Forbidden token {tok!r} in {u_rel}")

    # Demand-driven T03 disposition check on Order-10 canonical owners
    from PYAT_PRODUCTION_OPERATOR import (
        LOCKED_26_NONADOPTIONS,
        HistoricalFunctionDemandSpec,
        evaluate_historical_function_disposition,
    )
    h_pin = "f27d1101048638bba395143a48efb7ef00bfcda4f27d1101048638bba395143a"
    nonadop_rows = tuple(
        {"group": "Nonadoption", "key": k, "prior": "NOT_ADOPTED"}
        for k in sorted(LOCKED_26_NONADOPTIONS)
    )
    disp = evaluate_historical_function_disposition(
        demands=(
            HistoricalFunctionDemandSpec(
                demand_id="T52_GENERAL_N9_WORLD_ASSEMBLER",
                old_executable_or_symbol="TREISAR_R10K_WORLD_ASSEMBLER",
                historical_pin_sha256=h_pin,
                modern_owner_module="PYAT_N9_N10W_WORLD_SERVICE",
                modern_owner_callable="DataDrivenN9WorldAssembler",
                disposition="ADAPT_IN_PLACE_WITH_BUGFIX",
                matched_positive_example={"world": "general_n9", "reopen": True},
                discriminating_counterexample={"world": "forged_tuple", "blocked": True},
            ),
        ),
        plan_coverage_rows=nonadop_rows,
        candidate_root=root,
    )
    _must(isinstance(disp, dict), "T03 disposition check returned dict")


# ===========================================================================
# 2 & 3. T49 — M2 Seven-Field V555 Topology & M3 V556 Prerequisites + U04 Rivals
# ===========================================================================
def test_o10_02_t49_m2_seven_field_v555_topology_and_mediator_sensitivity() -> None:
    from rawlsing_next.m2_v555_atomic_route import (
        M2SevenFieldRouteError,
        V555SevenFieldTopologyRoute,
        bind_v555_seven_field_atomic_route,
    )

    m1 = _make_eligible_m1("m2_t49")
    seven_base = {
        "topology": "DIRECTED_TRIAD_CORRIDOR",
        "mediation": "INSTITUTIONAL_GATE",
        "timed_opportunity": {"window_start": 2010, "window_end": 2014},
        "burden": (3, 10),
        "buffering": (1, 5),
        "amplification": (6, 5),
        "deflection": (1, 10),
    }
    r_a = bind_v555_seven_field_atomic_route(
        m1,
        _make_m2_request(m1, mediator_id="mediator_gate_ALPHA"),
        seven_field_spec=seven_base,
        aggregate_total_q=(100, 1),
    )
    r_b = bind_v555_seven_field_atomic_route(
        m1,
        _make_m2_request(m1, mediator_id="mediator_gate_BETA"),
        seven_field_spec=seven_base,
        aggregate_total_q=(100, 1),
    )
    # Totals held fixed, mediator changed -> predicted difference in applicability dereferenceable downstream!
    _must(r_a.aggregate_total_q == r_b.aggregate_total_q == (100, 1), "totals must remain fixed")
    _must(r_a.route_applicability_signature != r_b.route_applicability_signature, "mediator swap must change applicability")
    deref_a = r_a.dereference_for_downstream_reader()
    deref_b = r_b.dereference_for_downstream_reader()
    _must(deref_a["route_applicability_signature"] != deref_b["route_applicability_signature"], "dereferenced applicability must differ")

    # Immutability & __post_init__ anti-tamper checks
    _must_raise((TypeError, AttributeError), lambda: r_a.seven_fields.__setitem__("topology", "HACK"), "seven_fields must be frozen")
    _must_raise(
        M2SevenFieldRouteError,
        lambda: replace(r_a, route_applicability_signature="0" * 64),
        "tampered route_applicability_signature must fail",
    )

    # Adverse cases: noncomparable topology, inferred participants, repeated causal counting, bool/float, personal attribute
    _must_raise(
        M2SevenFieldRouteError,
        lambda: bind_v555_seven_field_atomic_route(m1, _make_m2_request(m1), seven_field_spec=seven_base, topology_comparable=False),
        "noncomparable topology",
    )
    _must_raise(
        M2SevenFieldRouteError,
        lambda: bind_v555_seven_field_atomic_route(m1, _make_m2_request(m1), seven_field_spec=seven_base, inferred_participants_present=True),
        "inferred participants",
    )
    _must_raise(
        M2SevenFieldRouteError,
        lambda: bind_v555_seven_field_atomic_route(
            m1,
            _make_m2_request(m1, mediator_id="mediator_gate_ALPHA"),
            seven_field_spec=seven_base,
            prior_causal_channel_ids=("mediator_gate_ALPHA",),
        ),
        "repeated causal counting",
    )
    _must_raise(
        M2SevenFieldRouteError,
        lambda: bind_v555_seven_field_atomic_route(
            m1,
            _make_m2_request(m1),
            seven_field_spec={**seven_base, "topology": "psychometric_trait_channel"},
        ),
        "personal attribute projection",
    )
    _must_raise(
        M2SevenFieldRouteError,
        lambda: bind_v555_seven_field_atomic_route(
            m1,
            _make_m2_request(m1),
            seven_field_spec={**seven_base, "burden": (True, 2)},
        ),
        "bool in burden rational",
    )


def test_o10_03_t49_m3_v556_role_order_prerequisites_and_u04_rival_accounts() -> None:
    from UNIVERSAL_STRUCTURAL_EXPLANATION import ActionScenario, Equation, StructuralAccount
    from rawlsing_next.m2_v555_atomic_route import SEMANTIC_FAMILY as V555_FAM, bind_v555_seven_field_atomic_route
    from rawlsing_next.m3_v556_higher_order_structural import (
        M3_CONTRACT_ID,
        M3PrerequisitePreservationError,
        RESULT_CONTRACT_BINDING_REF_KIND,
        RESULT_JURISDICTION,
        RESULT_SCHEMA_REF_KIND,
        preserve_v556_prerequisites_and_rivals,
        semantic_hash,
    )

    seven_spec = {
        "topology": "TRIADIC_MOTIF",
        "mediation": "GATE_RELAY",
        "timed_opportunity": {"window_start": 10, "window_end": 20},
        "burden": (1, 4),
        "buffering": (1, 2),
        "amplification": (1, 1),
        "deflection": (0, 1),
    }
    m1_left = _make_eligible_m1("route_left")
    m1_right = _make_eligible_m1("route_right")
    r_left = bind_v555_seven_field_atomic_route(m1_left, _make_m2_request(m1_left, "med_L"), seven_field_spec=seven_spec)
    r_right = bind_v555_seven_field_atomic_route(m1_right, _make_m2_request(m1_right, "med_R"), seven_field_spec=seven_spec)

    schema_obj = {
        "schema_id": "V556_MOTIF_RESULT_SCHEMA",
        "schema_version": "1.0.0",
        "semantic_class": "OBJECTIVE_STRUCTURAL_RESULT",
        "root": {
            "type": "object",
            "semantic_role": "OBJECTIVE_STRUCTURAL_RELATION",
            "fields": {
                "motif_status": {
                    "type": "string",
                    "semantic_role": "OBJECTIVE_STATUS",
                    "allowed_values_or_unbounded_marker": ("ACTIVE_MOTIF",),
                }
            },
            "required": ("motif_status",),
            "additional_fields": False,
        },
    }
    schema_ref = {
        "kind": RESULT_SCHEMA_REF_KIND,
        "object_id": "V556_MOTIF_RESULT_SCHEMA@1.0.0",
        "content_hash": semantic_hash(schema_obj),
    }
    owner_ref = {"kind": "SEMANTIC_OWNER", "object_id": "owner_v556", "content_hash": _h_json({"o": 1})}
    owner_cur = {"kind": "OWNER_SELECTION", "object_id": "sel_v556", "content_hash": _h_json({"s": 1})}
    rc_mat = {
        "contract_id": M3_CONTRACT_ID,
        "binding_id": "RC_BIND_01",
        "binding_version": "1.0.0",
        "authorization_state": "AUTHORIZED_CURRENT",
        "bound_rule_id": "RULE_V556_ORDERED",
        "bound_rule_version": "1.0.0",
        "result_schema_ref": schema_ref,
        "result_semantic_owner_ref": owner_ref,
        "result_semantic_owner_current_selection_ref": owner_cur,
        "semantic_jurisdiction": RESULT_JURISDICTION,
        "actor_indexing_mode": "NO_ACTOR_INDEX",
        "person_state_semantics": "FORBIDDEN",
        "result_schema": schema_obj,
    }
    rc_hash = semantic_hash(rc_mat)
    rc_binding = {k: v for k, v in rc_mat.items() if k != "contract_id"}
    rc_binding["binding_content_hash"] = rc_hash
    rc_ref = {"kind": RESULT_CONTRACT_BINDING_REF_KIND, "object_id": "RC_BIND_01@1.0.0", "content_hash": rc_hash}

    rule_body = {
        "contract_id": M3_CONTRACT_ID,
        "rule_id": "RULE_V556_ORDERED",
        "rule_version": "1.0.0",
        "semantic_family": "V556_ATTRACTOR_PREREQUISITE",
        "participant_roles": ["INITIATING_CHANNEL", "BUFFERING_CHANNEL"],
        "participant_order_policy": "ORDERED",
        "minimum_cardinality": 2,
        "maximum_cardinality_or_unbounded_marker": 2,
        "multiplicity_policy": "EXACT_ROLE_OCCURRENCE",
        "same_route_reuse_policy": "FORBIDDEN",
        "source_composition_policy": "NONE_BY_DEFAULT",
        "allowed_typed_outcome_states": ["DENIED", "SUPPORTED", "VALID_EMPTY"],
        "producer_allowed_uses": ["CONTEXT"],
        "result_contract_binding_ref": rc_ref,
    }
    rule_hash = semantic_hash(rule_body)
    rule_auth = {
        **{k: v for k, v in rule_body.items() if k != "contract_id"},
        "authority_id": "V556_RULE_AUTH",
        "authority_version": "1.0.0",
        "authority_content_hash": _h_json({"auth": "v556"}),
        "rule_content_hash": rule_hash,
    }
    active_rule_key = ("V556_RULE_AUTH", "1.0.0", rule_auth["authority_content_hash"], "RULE_V556_ORDERED", "1.0.0", rule_hash)
    src_u = {"kind": "SOURCE_UNIVERSE", "object_id": "su_same", "content_hash": _h_json({"su": 1})}

    ref_L = {"kind": V555_FAM, "object_id": r_left.route_id, "content_hash": semantic_hash(r_left.m2_evaluation.route)}
    ref_R = {"kind": V555_FAM, "object_id": r_right.route_id, "content_hash": semantic_hash(r_right.m2_evaluation.route)}

    acc_1 = StructuralAccount(
        "coupled-gate-account",
        (("gate_a", ("open", "closed")), ("gate_b", ("open", "closed")), ("flow", ("active", "blocked"))),
        (
            Equation(
                "flow",
                ("gate_a", "gate_b"),
                ((("open", "open"), "active"), (("open", "closed"), "active"), (("closed", "open"), "active"), (("closed", "closed"), "blocked")),
            ),
        ),
        "structural rival 1",
    )
    acc_2 = StructuralAccount(
        "single-gate-account",
        (("gate_a", ("open", "closed")), ("gate_b", ("open", "closed")), ("flow", ("active", "blocked"))),
        (Equation("flow", ("gate_a",), ((("open",), "active"), (("closed",), "blocked"))),),
        "structural rival 2",
    )
    scenarios = (ActionScenario("close_b", (("gate_b", "closed"),), ("flow",)),)
    hist_prereqs = ({"kind": "OBJECTIVE_PREREQUISITE", "object_id": "prereq_corridor_01", "content_hash": _h_json({"hp": 1})},)

    def _build_req(first_ref, second_ref):
        return {
            "higher_order_semantics_required": True,
            "rule_authority": rule_auth,
            "participant_bindings": (
                {"v555_route_identity_ref": first_ref, "role": "INITIATING_CHANNEL", "ordinal_or_null": 1, "multiplicity_index": 0, "source_universe_ref": src_u},
                {"v555_route_identity_ref": second_ref, "role": "BUFFERING_CHANNEL", "ordinal_or_null": 2, "multiplicity_index": 0, "source_universe_ref": src_u},
            ),
            "source_composition_authority": None,
            "result_contract_binding": rc_binding,
            "governed_result": {"state": "SUPPORTED", "semantic_payload": {"motif_status": "ACTIVE_MOTIF"}},
            "intended_use": "CONTEXT",
        }

    pkt_lr = preserve_v556_prerequisites_and_rivals(
        (r_left, r_right),
        _build_req(ref_L, ref_R),
        active_rule_keys=(active_rule_key,),
        active_source_composition_keys=(),
        active_result_contract_refs=(rc_ref,),
        motif_tag="ASYMMETRIC_RELAY_MOTIF",
        history_prerequisite_refs=hist_prereqs,
        rival_accounts=(acc_1, acc_2),
        rival_observations={"flow": "active"},
        rival_scenarios=scenarios,
    )
    pkt_rl = preserve_v556_prerequisites_and_rivals(
        (r_left, r_right),
        _build_req(ref_R, ref_L),
        active_rule_keys=(active_rule_key,),
        active_source_composition_keys=(),
        active_result_contract_refs=(rc_ref,),
        motif_tag="ASYMMETRIC_RELAY_MOTIF",
        history_prerequisite_refs=hist_prereqs,
        rival_accounts=(acc_1, acc_2),
        rival_observations={"flow": "active"},
        rival_scenarios=scenarios,
    )
    # Swapping participant order while holding routes & totals fixed changes applicability & downstream dereference!
    _must(pkt_lr.applicability_digest != pkt_rl.applicability_digest, "participant order swap must change applicability")
    _must(pkt_lr.undefeated_rival_account_ids == (acc_1.id, acc_2.id), "both undefeated rivals preserved")
    _must(pkt_lr.dereference_at_downstream_reader()["cardinality"] == 2, "cardinality preserved")

    # Reject personal-attribute projection & repeated causal route counting
    _must_raise(
        M3PrerequisitePreservationError,
        lambda: preserve_v556_prerequisites_and_rivals(
            (r_left, r_right),
            _build_req(ref_L, ref_L),
            active_rule_keys=(active_rule_key,),
            active_source_composition_keys=(),
            active_result_contract_refs=(rc_ref,),
            motif_tag="ASYMMETRIC_RELAY_MOTIF",
            history_prerequisite_refs=hist_prereqs,
            rival_accounts=(acc_1, acc_2),
            rival_observations={"flow": "active"},
            rival_scenarios=scenarios,
        ),
        "same-route repeated counting rejected",
    )
    _must_raise(
        M3PrerequisitePreservationError,
        lambda: preserve_v556_prerequisites_and_rivals(
            (r_left, r_right),
            _build_req(ref_L, ref_R),
            active_rule_keys=(active_rule_key,),
            active_source_composition_keys=(),
            active_result_contract_refs=(rc_ref,),
            motif_tag="ASYMMETRIC_RELAY_MOTIF",
            history_prerequisite_refs=({"kind": "SUBJECTIVE_DISPOSITION", "object_id": "trait_1", "content_hash": _h_json({"t": 1})},),
            rival_accounts=(acc_1, acc_2),
            rival_observations={"flow": "active"},
            rival_scenarios=scenarios,
        ),
        "projection of structural prerequisite into personal attribute rejected",
    )


# ===========================================================================
# 4 & 5. T50 — M4 CAN-001 / CAN-006 Phase A & B Applicability & Distinct Refusals
# ===========================================================================
def test_o10_04_t50_m4_can006_phase_a_b_opposed_vs_equivalent_positions_and_valid_empty() -> None:
    from rawlsing_next.m4_v557_v558_publication_repository import (
        ContextQueryItem,
        evaluate_m4_can006_applicability,
        make_context_query,
        make_predicate_ownership_contract,
        resolve_v558,
    )
    from rawlsing_next.prev3_objective_position_v557_v558_publication import (
        SOURCE_DOMAIN_USE,
        bind_qualified_position_for_m4_can006,
    )

    repo, keys, _ = _make_m4_repo_with_two_rules()
    k_wage = keys["urn:rule:wage_earner_relief"]
    k_self = keys["urn:rule:self_employed_buffer"]
    k_univ = keys["urn:rule:universal_baseline"]

    c_wage = make_predicate_ownership_contract(
        predicate_id="PRED_WAGE",
        target_resolution_key=k_wage,
        requires_position_binding=True,
        allowed_domains=(SOURCE_DOMAIN_USE,),
        valid_location_ids=("LOC_BEN_01",),
        required_coordinates={"employment_relation": "WAGE_DEPENDENT"},
    )
    c_self = make_predicate_ownership_contract(
        predicate_id="PRED_SELF",
        target_resolution_key=k_self,
        requires_position_binding=True,
        allowed_domains=(SOURCE_DOMAIN_USE,),
        valid_location_ids=("LOC_BEN_01",),
        required_coordinates={"employment_relation": "SELF_EMPLOYED"},
    )
    c_univ = make_predicate_ownership_contract(
        predicate_id="PRED_NONE",
        target_resolution_key=k_univ,
        requires_position_binding=False,
        allowed_domains=(SOURCE_DOMAIN_USE,),
        valid_location_ids=("LOC_BEN_01",),
    )

    pos_wage_1 = bind_qualified_position_for_m4_can006(
        binding_id="POS_WAGE_A",
        coordinates={"employment_relation": "WAGE_DEPENDENT"},
        requested_source_domain_use=SOURCE_DOMAIN_USE,
        location_id="LOC_BEN_01",
    )
    pos_wage_equiv = bind_qualified_position_for_m4_can006(
        binding_id="POS_WAGE_B_EQUIV",
        coordinates={"employment_relation": "WAGE_DEPENDENT"},
        requested_source_domain_use=SOURCE_DOMAIN_USE,
        location_id="LOC_BEN_01",
    )
    pos_self_opposed = bind_qualified_position_for_m4_can006(
        binding_id="POS_SELF_OPPOSED",
        coordinates={"employment_relation": "SELF_EMPLOYED"},
        requested_source_domain_use=SOURCE_DOMAIN_USE,
        location_id="LOC_BEN_01",
    )

    q_all = make_context_query([
        ContextQueryItem(k_wage, ("CONTEXT",)),
        ContextQueryItem(k_self, ("CONTEXT",)),
        ContextQueryItem(k_univ, ("CONTEXT",)),
    ])

    # Identity-only resolve_v558 remains untouched and selects all 3
    id_only = resolve_v558(repo, q_all)
    _must(len(id_only.resolved_entries) == 3, "identity-only resolve_v558 preserved")

    res_w1 = evaluate_m4_can006_applicability(
        repo,
        q_all,
        predicate_contracts=(c_wage, c_self, c_univ),
        qualified_position_binding=pos_wage_1.as_can006_mapping(),
    )
    res_w2 = evaluate_m4_can006_applicability(
        repo,
        q_all,
        predicate_contracts=(c_wage, c_self, c_univ),
        qualified_position_binding=pos_wage_equiv.as_can006_mapping(),
    )
    res_self = evaluate_m4_can006_applicability(
        repo,
        q_all,
        predicate_contracts=(c_wage, c_self, c_univ),
        qualified_position_binding=pos_self_opposed.as_can006_mapping(),
    )

    # Opposed positions change applicable rule & semantic payload; equivalent positions & predicate-less rule keep same semantic effect!
    _must(res_w1.applicable_rule_ids == ("urn:rule:wage_earner_relief", "urn:rule:universal_baseline"), "wage rules selected")
    _must(res_self.applicable_rule_ids == ("urn:rule:self_employed_buffer", "urn:rule:universal_baseline"), "opposed self rules selected")
    _must(res_w1.semantic_effect_digest != res_self.semantic_effect_digest, "opposed positions must change semantic effect")
    _must(res_w1.semantic_effect_digest == res_w2.semantic_effect_digest, "equivalent positions keep identical semantic effect")
    _must("urn:rule:self_employed_buffer" in res_w1.excluded_rule_reasons, "closure & exclusion reasons retained")

    # Lawful valid-empty
    q_empty = make_context_query([])
    res_empty = evaluate_m4_can006_applicability(repo, q_empty)
    _must(res_empty.phase_b_state == "APPLICABILITY_COMPLETE_VALID_EMPTY" and res_empty.applicable_rule_ids == (), "valid-empty")


def test_o10_05_t50_m4_can006_distinct_adverse_failures() -> None:
    from rawlsing_next.m4_v557_v558_publication_repository import (
        ContextQueryItem,
        M4ApplicabilityContractError,
        evaluate_m4_can006_applicability,
        make_context_query,
        make_predicate_ownership_contract,
    )
    from rawlsing_next.prev3_objective_position_v557_v558_publication import (
        SOURCE_DOMAIN_USE,
        bind_qualified_position_for_m4_can006,
    )

    repo, keys, _ = _make_m4_repo_with_two_rules(include_external_stub=True)
    k_wage = keys["urn:rule:wage_earner_relief"]
    k_ext = keys["urn:rule:external_stub"]

    c_wage = make_predicate_ownership_contract(
        predicate_id="PRED_WAGE",
        target_resolution_key=k_wage,
        requires_position_binding=True,
        allowed_domains=(SOURCE_DOMAIN_USE,),
        valid_location_ids=("LOC_BEN_01",),
        required_coordinates={"employment_relation": "WAGE_DEPENDENT"},
    )
    q_wage = make_context_query([ContextQueryItem(k_wage, ("CONTEXT",))])

    # 1. Unbound request
    e_unbound = _must_raise(
        M4ApplicabilityContractError,
        lambda: evaluate_m4_can006_applicability(repo, q_wage, predicate_contracts=(c_wage,), qualified_position_binding=None),
        "unbound request",
    )
    # 2. Wrong domain
    pos_ok = bind_qualified_position_for_m4_can006(
        binding_id="P1",
        coordinates={"employment_relation": "WAGE_DEPENDENT"},
        requested_source_domain_use=SOURCE_DOMAIN_USE,
        location_id="LOC_BEN_01",
    )
    e_dom = _must_raise(
        M4ApplicabilityContractError,
        lambda: evaluate_m4_can006_applicability(
            repo,
            q_wage,
            predicate_contracts=(c_wage,),
            qualified_position_binding=pos_ok.as_can006_mapping(),
            requested_domain="WRONG_DOMAIN_TOKEN",
        ),
        "wrong domain",
    )
    # 3. Stale location
    pos_stale = bind_qualified_position_for_m4_can006(
        binding_id="P_STALE",
        coordinates={"employment_relation": "WAGE_DEPENDENT"},
        requested_source_domain_use=SOURCE_DOMAIN_USE,
        location_id="LOC_BEN_01",
        is_location_current=False,
    )
    e_stale = _must_raise(
        M4ApplicabilityContractError,
        lambda: evaluate_m4_can006_applicability(
            repo,
            q_wage,
            predicate_contracts=(c_wage,),
            qualified_position_binding=pos_stale.as_can006_mapping(),
        ),
        "stale location",
    )
    # 4. Absent external immutable body
    q_ext = make_context_query([ContextQueryItem(k_ext, ("CONTEXT",))])
    e_absent = _must_raise(
        M4ApplicabilityContractError,
        lambda: evaluate_m4_can006_applicability(repo, q_ext, external_store={}),
        "absent body",
    )
    # 5. Unauthorized use
    q_unauth = make_context_query([ContextQueryItem(k_wage, ("ACTIVE_CAUSAL",))])
    e_unauth = _must_raise(
        M4ApplicabilityContractError,
        lambda: evaluate_m4_can006_applicability(repo, q_unauth),
        "unauthorized use",
    )
    codes = {e_unbound.code, e_dom.code, e_stale.code, e_absent.code, e_unauth.code}
    _must(len(codes) == 5, f"All 5 M4 adverse failures must have distinct error codes, got {codes}")


# ===========================================================================
# 6 & 7. T51 — M5 Dual-Clock Non-Event Revalidation & Git-Less World Portability
# ===========================================================================
def test_o10_06_t51_m5_dual_clock_revalidation_and_non_event_interval_tracking() -> None:
    from rawlsing_next.m4_v557_v558_publication_repository import (
        AuthorityRef,
        ContextQueryItem,
        ExactRef,
        make_context_query,
        resolve_v558,
    )
    from rawlsing_next.m5_runtime_rsc_peer_prior import (
        M5RuntimeIntegrityError,
        make_v3_peer_prior_requirement_declaration,
        revalidate_m5_rsc_and_peer_prior_at_dual_clocks,
    )
    from rawlsing_next.objective_non_event_currentness_contract import (
        NonEventCurrentnessError,
        make_non_event_availability_interval,
    )

    repo, keys, _ = _make_m4_repo_with_two_rules()
    k_univ = keys["urn:rule:universal_baseline"]
    q = make_context_query([ContextQueryItem(k_univ, ("CONTEXT",))])
    res = resolve_v558(repo, q)

    issuer = AuthorityRef("D05_TRUSTED_AUTHORITY", "1.0.0", _h_json({"iss": "d05"}))
    basis = ExactRef("D05_BASIS", "basis_01", _h_json({"b": "d05"}))
    wroot = ExactRef("WORLD_ROOT", "wr_01", _h_json({"wr": 1}))
    peer_decl = make_v3_peer_prior_requirement_declaration(
        transition_owner_authority_ref=AuthorityRef("V3_TRANS_OWNER", "1.0.0", _h_json({"vo": 1})),
        transition_class="OBJECTIVE_OPPORTUNITY_GATE",
        structural_peer_requirement="REQUIRED",
        empirical_peer_requirement="NOT_USED",
        structural_peer_operation_ref=ExactRef("PEER_OP", "op_01", _h_json({"op": 1})),
        empirical_read_permission_id=None,
        effective_time_rule_ref=ExactRef("EFF_TIME_RULE", "etr_01", _h_json({"etr": 1})),
        causal_parent_rule_ref=ExactRef("CAUSAL_PARENT_RULE", "cpr_01", _h_json({"cpr": 1})),
    )

    iv_cur = make_non_event_availability_interval(
        interval_id="IV_2010_2015",
        non_event_kind="NO_STATUTORY_REPEAL",
        valid_from_clock=2010,
        valid_to_clock=2015,
        published_at_clock=2010,
        issuer_authority_ref=issuer,
        evidence_basis_ref=basis,
    )
    r_cur = revalidate_m5_rsc_and_peer_prior_at_dual_clocks(
        repo,
        q,
        res,
        interval=iv_cur,
        valid_clock=2012,
        knowledge_clock=2013,
        trusted_issuer_ids=("D05_TRUSTED_AUTHORITY",),
        peer_requirement=peer_decl,
        requested_use="CONTEXT",
        required_resolution_keys=(k_univ,),
        world_or_release_root_ref=wroot,
    )
    _must(r_cur.non_event_state == "CURRENT" and r_cur.consumer_tracking_state == "CONSUMER_SERVED_CURRENT_DUAL_CLOCK", "current served")
    _must(r_cur.rsc is not None and r_cur.peer_use_receipt is not None, "RSC and peer use receipt materialized")

    # Change availability interval -> track STALE and REVOKED consumer states
    r_stale = revalidate_m5_rsc_and_peer_prior_at_dual_clocks(
        repo,
        q,
        res,
        interval=iv_cur,
        valid_clock=2018,
        knowledge_clock=2018,
        trusted_issuer_ids=("D05_TRUSTED_AUTHORITY",),
        peer_requirement=peer_decl,
        requested_use="CONTEXT",
        required_resolution_keys=(k_univ,),
        world_or_release_root_ref=wroot,
    )
    _must(r_stale.non_event_state == "STALE" and r_stale.consumer_tracking_state == "CONSUMER_HELD_STALE_INTERVAL", "stale tracked")

    iv_rev = make_non_event_availability_interval(
        interval_id="IV_REV",
        non_event_kind="NO_STATUTORY_REPEAL",
        valid_from_clock=2010,
        valid_to_clock=2015,
        published_at_clock=2010,
        revoked_at_clock_or_null=2012,
        issuer_authority_ref=issuer,
        evidence_basis_ref=basis,
    )
    r_rev = revalidate_m5_rsc_and_peer_prior_at_dual_clocks(
        repo,
        q,
        res,
        interval=iv_rev,
        valid_clock=2011,
        knowledge_clock=2013,
        trusted_issuer_ids=("D05_TRUSTED_AUTHORITY",),
        peer_requirement=peer_decl,
        requested_use="CONTEXT",
        required_resolution_keys=(k_univ,),
        world_or_release_root_ref=wroot,
    )
    _must(r_rev.non_event_state == "INVALID" and r_rev.consumer_tracking_state == "CONSUMER_BLOCKED_NON_EVENT_REVOKED", "revoked tracked")

    # Adverse: fabricated non-event, revoked dependency, tampered RSC (preserving exact M5RuntimeIntegrityError code!)
    _must_raise(
        NonEventCurrentnessError,
        lambda: make_non_event_availability_interval(
            interval_id="IV_FAB",
            non_event_kind="FAKE",
            valid_from_clock=2010,
            valid_to_clock=2015,
            published_at_clock=2010,
            issuer_authority_ref=AuthorityRef("FABRICATED_SELF_ISSUED", "1.0.0", _h_json({"f": 1})),
            evidence_basis_ref=basis,
        ),
        "fabricated non-event refused",
    )
    e_rev_dep = _must_raise(
        M5RuntimeIntegrityError,
        lambda: revalidate_m5_rsc_and_peer_prior_at_dual_clocks(
            repo,
            q,
            res,
            interval=iv_cur,
            valid_clock=2012,
            knowledge_clock=2013,
            trusted_issuer_ids=("D05_TRUSTED_AUTHORITY",),
            peer_requirement=peer_decl,
            requested_use="CONTEXT",
            required_resolution_keys=(k_univ,),
            world_or_release_root_ref=wroot,
            revoked_dependency_object_ids=("urn:rule:universal_baseline",),
        ),
        "revoked dependency refused",
    )
    _must(e_rev_dep.code == "M5_RSC_PROVENANCE_AUTHORITY_VIOLATION", "original M5 provenance code preserved")

    bad_rsc = replace(r_cur.rsc, machine_signature_value="0" * 64)
    e_sig = _must_raise(
        M5RuntimeIntegrityError,
        lambda: revalidate_m5_rsc_and_peer_prior_at_dual_clocks(
            repo,
            q,
            res,
            interval=iv_cur,
            valid_clock=2012,
            knowledge_clock=2013,
            trusted_issuer_ids=("D05_TRUSTED_AUTHORITY",),
            peer_requirement=peer_decl,
            requested_use="CONTEXT",
            required_resolution_keys=(k_univ,),
            world_or_release_root_ref=wroot,
            existing_rsc_to_revalidate=bad_rsc,
        ),
        "tampered RSC machine signature",
    )
    _must(e_sig.code == "M5_RSC_SIGNATURE_MISMATCH", "original M5_RSC_SIGNATURE_MISMATCH preserved")


def test_o10_07_t51_gitless_world_portability_p41_test_only_and_r08_replay(tmp_path: Path) -> None:
    from rawlsing_next.m4_v557_v558_publication_repository import (
        AuthorityRef,
        ContextQueryItem,
        ExactRef,
        make_context_query,
        resolve_v558,
    )
    from rawlsing_next.m5_runtime_rsc_peer_prior import (
        make_v3_peer_prior_requirement_declaration,
        revalidate_m5_rsc_and_peer_prior_at_dual_clocks,
    )
    from rawlsing_next.objective_non_event_currentness_contract import make_non_event_availability_interval
    from rawlsing_next.pre553_universal_world_binding import (
        WorldBindingError,
        _pinned_p41_runtime,
        qualify_gitless_world_portability_and_r08_adapter,
    )

    repo, keys, _ = _make_m4_repo_with_two_rules()
    k_univ = keys["urn:rule:universal_baseline"]
    q = make_context_query([ContextQueryItem(k_univ, ("CONTEXT",))])
    res = resolve_v558(repo, q)
    iv = make_non_event_availability_interval(
        interval_id="IV_PORT",
        non_event_kind="NO_REPEAL",
        valid_from_clock=2010,
        valid_to_clock=2020,
        published_at_clock=2010,
        issuer_authority_ref=AuthorityRef("D05_TRUSTED", "1.0.0", _h_json({"i": 1})),
        evidence_basis_ref=ExactRef("BASIS", "b1", _h_json({"b": 1})),
    )
    peer_decl = make_v3_peer_prior_requirement_declaration(
        transition_owner_authority_ref=AuthorityRef("V3_OWNER", "1.0.0", _h_json({"v": 1})),
        transition_class="GATE",
        structural_peer_requirement="REQUIRED",
        empirical_peer_requirement="NOT_USED",
        structural_peer_operation_ref=ExactRef("OP", "op1", _h_json({"o": 1})),
        empirical_read_permission_id=None,
        effective_time_rule_ref=ExactRef("EFF_TIME_RULE", "etr_02", _h_json({"etr": 2})),
        causal_parent_rule_ref=ExactRef("CAUSAL_PARENT_RULE", "cpr_02", _h_json({"cpr": 2})),
    )
    m5_rec = revalidate_m5_rsc_and_peer_prior_at_dual_clocks(
        repo,
        q,
        res,
        interval=iv,
        valid_clock=2014,
        knowledge_clock=2015,
        trusted_issuer_ids=("D05_TRUSTED",),
        peer_requirement=peer_decl,
        requested_use="CONTEXT",
        required_resolution_keys=(k_univ,),
        world_or_release_root_ref=ExactRef("WR", "wr1", _h_json({"w": 1})),
    )

    # Install P41 runtime into a clean directory without .git history
    src_p41 = _pinned_p41_runtime()
    gitless_install = tmp_path / "gitless_pkg" / "sourcefree_world"
    shutil.copytree(
        src_p41,
        gitless_install,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"),
    )
    _must(not (gitless_install / ".git").exists() and not (gitless_install.parent / ".git").exists(), "no .git")

    qual = qualify_gitless_world_portability_and_r08_adapter(
        installed_p41_dir=gitless_install,
        m5_dual_clock_receipt=m5_rec,
    )
    _must(qual.git_history_absent is True and qual.p41_test_only_preserved is True, "gitless portability verified")

    # Refuse modified runtime tree, broadening TEST_ONLY status, unauthorized fixture, and symlinked dir
    tampered_install = tmp_path / "tampered_pkg" / "sourcefree_world"
    shutil.copytree(gitless_install, tampered_install)
    (tampered_install / "p41_service.py").write_text((tampered_install / "p41_service.py").read_text() + "\n# tampered\n")
    e_mod = _must_raise(
        WorldBindingError,
        lambda: qualify_gitless_world_portability_and_r08_adapter(installed_p41_dir=tampered_install, m5_dual_clock_receipt=m5_rec),
        "modified runtime tree refused",
    )
    _must(e_mod.code == "UNTRUSTED_P41_RUNTIME", "UNTRUSTED_P41_RUNTIME code preserved")
    _must_raise(
        WorldBindingError,
        lambda: qualify_gitless_world_portability_and_r08_adapter(
            installed_p41_dir=gitless_install, m5_dual_clock_receipt=m5_rec, broaden_test_only_status=True
        ),
        "broadening TEST_ONLY refused",
    )
    _must_raise(
        WorldBindingError,
        lambda: qualify_gitless_world_portability_and_r08_adapter(
            installed_p41_dir=gitless_install, m5_dual_clock_receipt=m5_rec, authorized_fixture=False
        ),
        "unauthorized fixture refused",
    )
    sym_dir = tmp_path / "sym_p41"
    sym_dir.symlink_to(gitless_install)
    _must_raise(
        WorldBindingError,
        lambda: qualify_gitless_world_portability_and_r08_adapter(installed_p41_dir=sym_dir, m5_dual_clock_receipt=m5_rec),
        "symlinked install dir refused",
    )


# ===========================================================================
# 8–13. T52, T53, T54, T55 — General N9, Non-Canary N10E, N10W Join & F8 Privacy
# ===========================================================================
def _setup_world_service_env(tmp_path: Path):
    import PYAT_N9_N10W_WORLD_SERVICE as ws
    from PYAT_SEAM_PROPOSED_WIRE_V1 import TypedWireStore

    arch_dir = Path(os.environ.get("PYAT_WORKSPACE_ROOT", "/working_dir/c_dfa7dcc2e0f37213")) / "external_structural_estate" 

    wire_store = TypedWireStore()
    world_root = _h_json({"general_world": "NON_CANARY_BHR_2006_2010"})
    plan_sha = _h_json({"plan": "ORDER10_R20_PHASE5"})
    rel_src03 = _h_json({"wave": "SRC03_AFROBAR_R9_CERTIFIED"})

    g0b = ws.G0bAuthorityRegistry(trusted_issuers=frozenset({"HQ_ORDER10_ISSUER"}), current_epoch=1)
    g0b.add_record(
        ws.G0bAuthorityRecord(
            grant_id="GRANT_ORDER10_WORLD_AND_N10E",
            issuer_id="HQ_ORDER10_ISSUER",
            recipient_id="RECIPIENT_ORDER10",
            consumer_id="CONSUMER_N10W_SERVICE",
            allowed_operations=("SERVE_WORLD_AND_POSSIBILITY",),
            allowed_data_refs=(world_root, rel_src03),
            valid_from=2005,
            valid_to=2012,
            plan_sha256=plan_sha,
            authority_epoch=1,
            decision="ALLOW",
        )
    )
    ed_digest = _h_json({"edition": "ED_V1"})
    ed2_digest = _h_json({"edition": "ED_V2"})
    n9_svc = ws.N9WorldService(
        external_archive_root=arch_dir,
        wire_store=wire_store,
        g0b_registry=g0b,
        registered_editions={
            (world_root, "ED_V1"): ed_digest,
            (world_root, "ED_V2"): ed2_digest,
        },
    )
    pos_in = ws.build_bhr_household_earner_position_input(jurisdiction_iso3="BHR", release_hash=rel_src03)
    pos_fact = n9_svc.register_issued_position(pos_in)
    rules = (
        ws.N9WorldRuleSpec(
            rule_id="RULE_CLINIC_ACCESS_2006",
            domain="D3",
            jurisdiction="BHR",
            effective_from=2005,
            effective_to=2012,
            known_from=2005,
            modality="MATERIAL_OPPORTUNITY",
            effect_kind="FACILITATE_OPTION",
            target_option_id="OPT_PUBLIC_CLINIC_RELIEF",
        ),
        ws.N9WorldRuleSpec(
            rule_id="RULE_CREDIT_BUFFER_2006",
            domain="D3",
            jurisdiction="BHR",
            effective_from=2005,
            effective_to=2012,
            known_from=2005,
            modality="FORMAL_RULE",
            effect_kind="COST_SHIFT",
            target_option_id="OPT_FORMAL_CREDIT_BUFFER",
        ),
    )
    rights = {
        "public_clinic": {
            "holder_id": "STRATUM_HOUSEHOLD_EARNER",
            "object_id": "public_clinic",
            "use": "GRANTED",
            "exclude": "DENIED",
            "redirect": "DENIED",
            "sell": "DENIED",
            "retain": "GRANTED",
            "renew": "GRANTED",
            "duration": 365,
            "refusal_consequence_ref": _h_json({"conseq": "clinic"}),
            "warrant_ref": _h_json({"rw": "clinic"}),
        }
    }
    dec_store = ws.VersionedPYATDecisionStore(tmp_path / "decision_store")
    return {
        "ws": ws,
        "arch_dir": arch_dir,
        "wire_store": wire_store,
        "g0b": g0b,
        "n9_svc": n9_svc,
        "dec_store": dec_store,
        "world_root": world_root,
        "plan_sha": plan_sha,
        "rel_src03": rel_src03,
        "pos_in": pos_in,
        "pos_fact": pos_fact,
        "rules": rules,
        "rights": rights,
        "ed_digest": ed_digest,
        "ed2_digest": ed2_digest,
    }


def test_o10_08_t52_general_n9_world_assembler_cold_reopen_and_produce_world_cli(tmp_path: Path) -> None:
    ctx = _setup_world_service_env(tmp_path)
    ws = ctx["ws"]

    asm = ws.DataDrivenN9WorldAssembler(ctx["n9_svc"], ctx["dec_store"])
    man_v1 = ws.GeneralWorldAssemblyManifest(
        world_id="WORLD_GEN_01",
        world_root=ctx["world_root"],
        edition_id="ED_V1",
        edition_epoch=1,
        jurisdiction_iso3="BHR",
        as_of=2006,
        known_at=2008,
        recipient_id="RECIPIENT_ORDER10",
        consumer_id="CONSUMER_N10W_SERVICE",
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        plan_sha256=ctx["plan_sha"],
        selected_release_windows={"REL_SRC03_W9": (2005, 2012)},
        material_inputs={"clinic_tariff_cap": 15, "corridor_mode": "OPEN_STATUTORY"},
        selected_parent_digests={"F5": _h_json({"f5": 1}), "F6": _h_json({"f6": 1}), "F7": _h_json({"f7": 1})},
        constituent_source_ids=("SRC_PANEL_A", "SRC_COORD_B"),
    )
    out = asm.assemble_and_serve_general_world(
        man_v1,
        position_candidate=ctx["pos_fact"],
        position_input_for_replay=ctx["pos_in"],
        rules=ctx["rules"],
        rights_by_object=ctx["rights"],
    )
    n9_ref = out["n9_ref"]
    _must(out["actor_side_effects"] == 0, "zero direct actor side effects")

    # Cold reopen via produce-world OS subprocess CLI and read one material value!
    ed_json_p = tmp_path / "editions.json"
    ed_json_p.write_text(
        json.dumps([
            {"world_root": ctx["world_root"], "edition_id": "ED_V1", "edition_digest": ctx["ed_digest"]},
            {"world_root": ctx["world_root"], "edition_id": "ED_V2", "edition_digest": ctx["ed2_digest"]},
        ]),
        encoding="utf-8",
    )
    proc = subprocess.run(
        [
            sys.executable,
            "-B",
            str(_repo_root() / "PYAT_N9_N10W_WORLD_SERVICE.py"),
            "produce-world",
            "--store-dir",
            str(ctx["dec_store"].store_dir),
            "--n9-ref",
            n9_ref,
            "--read-key",
            "clinic_tariff_cap",
            "--editions-json",
            str(ed_json_p),
            "--archive-root",
            str(ctx["arch_dir"]),
        ],
        cwd=str(_repo_root()),
        capture_output=True,
        text=True,
    )
    _must(proc.returncode == 0, f"produce-world CLI failed: {proc.stderr}")
    cli_data = json.loads(proc.stdout)
    _must(cli_data["material_value"] == 15 and cli_data["actor_side_effects"] == 0, "produce-world CLI read exact material value")

    # Drop selected release at cut 2009: CURRENT_LIVE fails closed, while HISTORICAL_AS_OF at 2007 (< 2009) succeeds separately!
    asm.drop_selected_release("REL_SRC03_W9", dropped_at_cut=2009)
    _must_raise(
        ws.N9N10WHoldError,
        lambda: asm.cold_reopen_and_read_world_material(n9_ref, "clinic_tariff_cap", mode="CURRENT_LIVE"),
        "dropped release blocks CURRENT_LIVE",
        "CURRENT_WORLD_BLOCKED_BY_DROPPED_RELEASE",
    )
    hist_ok = asm.cold_reopen_and_read_world_material(
        n9_ref, "clinic_tariff_cap", mode="HISTORICAL_AS_OF", historical_query_time=2007
    )
    _must(hist_ok["material_value"] == 15, "permitted historical outcome preserved before drop cut")

    # Advance edition to epoch 2 -> rollback to epoch 1 blocked
    asm.highest_edition_epoch_by_root[ctx["world_root"]] = 2
    asm._save_edition_epochs()
    _must_raise(
        ws.N9N10WHoldError,
        lambda: asm.cold_reopen_and_read_world_material(n9_ref, "clinic_tariff_cap", mode="CURRENT_LIVE"),
        "rollback/superseded edition blocked",
        "WORLD_EDITION_ROLLED_BACK_OR_SUPERSEDED",
    )

    # Forged N9 tuple on disk -> blocked
    w_file = ctx["dec_store"].store_dir / "general_n9_worlds" / f"{n9_ref}.json"
    orig_bytes = w_file.read_bytes()
    forged_obj = json.loads(orig_bytes.decode("utf-8"))
    forged_obj["material_inputs"]["clinic_tariff_cap"] = 999
    w_file.write_text(json.dumps(forged_obj), encoding="utf-8")
    _must_raise(
        ws.N9N10WValidationError,
        lambda: asm.cold_reopen_and_read_world_material(n9_ref, "clinic_tariff_cap", mode="HISTORICAL_AS_OF", historical_query_time=2007),
        "forged N9 tuple blocked",
        "FORGED_N9_WORLD_TUPLE_ENVELOPE_HASH_MISMATCH",
    )
    w_file.write_bytes(orig_bytes)

    # Withdrawn source across reconstructed service blocks BOTH live use AND public Offer projection!
    asm.withdraw_world_constituent_source("SRC_PANEL_A")
    peer_svc = ws.N9WorldService(
        external_archive_root=ctx["arch_dir"],
        wire_store=ctx["wire_store"],
        g0b_registry=ctx["g0b"],
        registered_editions=ctx["n9_svc"].registered_editions,
    )
    peer_asm = ws.DataDrivenN9WorldAssembler(peer_svc, ctx["dec_store"])
    _must_raise(
        ws.N9N10WHoldError,
        lambda: peer_asm.cold_reopen_and_read_world_material(n9_ref, "clinic_tariff_cap", mode="HISTORICAL_AS_OF", historical_query_time=2007),
        "withdrawn source blocks reconstructed service",
    )
    _must_raise(
        ws.N9N10WHoldError,
        lambda: ws.export_public_seam_offer_from_n9_and_alternative(
            wire_store=ctx["wire_store"],
            n9_bundle=out["served_bundle"],
            public_alternative_option_id="OPT_PUBLIC_CLINIC_RELIEF",
            public_alternative_status="FACILITATED",
            domain="D3",
        ),
        "withdrawn source blocks public Offer projection",
    )


def test_o10_09_t53_noncanary_n10e_eight_field_admission_and_src04_control_preservation(tmp_path: Path) -> None:
    from PYAT_SEAM_PROPOSED_WIRE_V1 import WireReverseEdgeError
    from rawlsing_next.pre553_universal_empirical_extension import issue_qualified_noncanary_n10e_extension
    from rawlsing_next.tests import test_universal_world_binding as uwb_fx

    ctx = _setup_world_service_env(tmp_path)
    ws = ctx["ws"]

    # 1. Verify the 4 SRC04 positive controls remain preserved in _ADMITTED_SRC04_QUERY_SPECS
    _must(len(ws._ADMITTED_SRC04_QUERY_SPECS) == 4, "all 4 SRC04 positive controls retained")

    # 2. Issue an independently accepted second-wave (SRC03) non-canary N10E slice via QualifiedN10EAdmissionRecord
    q_hash = _h_json({"wave": "SRC03", "q": "Q55_LIVELIHOOD_GIVEN_URBAN_YOUTH"})
    pred_hash = _h_json({"cond": "URBAN_1_AND_YOUTH_1"})
    prod_bytes = b"SRC03_COLD_SLICE_PRODUCT_V1"
    prod_digest = hashlib.sha256(prod_bytes).hexdigest()
    rs_spec = {"wave": "SRC03", "country": "GHA", "eligible_n": 120}
    rs_digest = _h_json(rs_spec)

    adm = ws.QualifiedN10EAdmissionRecord(
        admission_id="ADM_SRC03_001",
        wave_id="SRC03",
        query_hash=q_hash,
        risk_set_digest=rs_digest,
        release_hash=ctx["rel_src03"],
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        grant_id="GRANT_ORDER10_WORLD_AND_N10E",
        target_ids=("q55_livelihood",),
        conditioner_ids=("urban_stratum", "youth_cohort"),
        modifier_ids=("MEASURE_RAW", "SUBGROUP_COEXPOSED"),
        condition_predicate_hash=pred_hash,
        consumer_id="CONSUMER_N10W_SERVICE",
        recipient_id="RECIPIENT_ORDER10",
        product_digest=prod_digest,
        active_family_ids=("F1", "F2", "F4", "F8", "S04"),
        ballot_id="SRC03_AFROBAR_R9_CORE",
        branch_id="BRANCH_URBAN_YOUTH",
    )

    base_kwargs = dict(
        admission_record=adm,
        slice_cells={"1": 45, "2": 55, "3": 20},
        slice_denominator=120,
        negative_partition={"DK_98": 4, "REFUSAL_99": 2},
        minority_branches={"MINORITY_CELL_3": {"count": 20, "denominator": 120, "mass_q": [1, 6]}},
        product_bytes_or_digest=prod_bytes,
        risk_set_spec=rs_spec,
        wire_store=ctx["wire_store"],
        g0b_registry=ctx["g0b"],
        plan_sha256=ctx["plan_sha"],
        recipient_id="RECIPIENT_ORDER10",
        consumer_id="CONSUMER_N10W_SERVICE",
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        query_hash=q_hash,
        release_hash=ctx["rel_src03"],
        expected_target_ids=("q55_livelihood",),
        expected_conditioner_ids=("urban_stratum", "youth_cohort"),
        expected_modifier_ids=("MEASURE_RAW", "SUBGROUP_COEXPOSED"),
        expected_condition_predicate_hash=pred_hash,
        expected_ballot_id="SRC03_AFROBAR_R9_CORE",
        expected_branch_id="BRANCH_URBAN_YOUTH",
        query_time=2006,
    )
    n10e_bundle = ws.serve_qualified_noncanary_n10e_slice(**base_kwargs)
    _must(n10e_bundle.denominator_count == 120 and tuple(n10e_bundle.n10e_record["conditioner_ids"]) == ("urban_stratum", "youth_cohort"), "exact conditioning preserved")

    # 3. Release-level certificate alone is insufficient!
    _must_raise(
        ws.N9N10WHoldError,
        lambda: ws.serve_qualified_noncanary_n10e_slice(**{**base_kwargs, "admission_record": {"release_only_cert": ctx["rel_src03"]}}),
        "release certificate alone insufficient",
        "RELEASE_CERTIFICATE_ALONE_INSUFFICIENT",
    )

    # 4. Reject 1 changed field at a time across all 8 determinants!
    wrong_h = _h_json({"wrong": 1})
    one_field_mutations = [
        ("query_hash", {**base_kwargs, "query_hash": wrong_h}),
        ("risk_set_spec", {**base_kwargs, "risk_set_spec": {"wave": "SRC03", "eligible_n": 999}}),
        ("release_hash", {**base_kwargs, "admission_record": replace(adm, release_hash=wrong_h)}),
        ("use_code", {**base_kwargs, "admission_record": replace(adm, use_code="OTHER_USE")}),
        ("grant_id", {**base_kwargs, "admission_record": replace(adm, grant_id="OTHER_GRANT")}),
        ("target_ids", {**base_kwargs, "expected_target_ids": ("q99_wrong_target",)}),
        ("consumer_id", {**base_kwargs, "admission_record": replace(adm, consumer_id="OTHER_CONSUMER")}),
        ("product_digest", {**base_kwargs, "product_bytes_or_digest": b"TAMPERED_PRODUCT_BYTES"}),
    ]
    for field_label, bad_kw in one_field_mutations:
        _must_raise(
            (ws.N9N10WHoldError, ws.N9N10WDeniedError),
            lambda kw=bad_kw: ws.serve_qualified_noncanary_n10e_slice(**kw),
            f"1-field perturbation on {field_label} must fail closed",
        )

    # 5. Private N10E must NEVER become or be linked by a public Offer record!
    _must(ctx["wire_store"]._private_ref(n10e_bundle.n10e_ref), "N10E ref must be private_withheld")
    _must_raise(
        WireReverseEdgeError,
        lambda: ctx["wire_store"].require_typed_ref(n10e_bundle.n10e_ref, frozenset({"N10E"}), public_only=True),
        "private N10E blocked from public wire",
    )

    # 6. Also exercise issue_qualified_noncanary_n10e_extension on actual C1 provider/extension pipeline!
    case = uwb_fx._build_case()
    disp = case["learned"].m1_disposition
    objs = {
        o.ref: o
        for o in (
            case["m01_result"].object_graph.empirical_facts
            + case["m01_result"].object_graph.executed_queries
            + case["m01_result"].object_graph.executed_predicates
        )
    }
    emp_q = objs[disp.empirical_query_spec_refs[0]]
    pred = objs[disp.empirical_predicate_refs[1]]
    cond_b = case["consumer_query"].conditioner_bindings[0]
    wit = uwb_fx.fx.build_witness_for_binding(
        witness_object_id="urn:test:o10:t53",
        consumer_query=case["consumer_query"],
        producer_query=emp_q,
        producer_predicate=pred,
        bindings=[cond_b],
        coordinate_value_pairs=[(case["m01"]["qrefs"]["X"], 1)],
        pairing_authority=cond_b.comparability_authority_ref,
        source_universe_ref=case["consumer_query"].source_universe_ref,
        release_ref=case["consumer_query"].release_ref,
    )
    from rawlsing_next.pre553_empirical_objects import canonicalize, semantic_hash
    from rawlsing_next.pre553_empirical_possibility_provider import make_qualified_n10e_slice_admission_contract

    ext_adm = make_qualified_n10e_slice_admission_contract(
        admission_id="EXT_ADM_01",
        query_digest=emp_q.ref.content_hash,
        risk_set_digest=semantic_hash(canonicalize(emp_q.risk_set_ref)),
        release_digest=case["release"].content_hash,
        authorized_use="POSITIONED_POSSIBILITY_SLICE",
        grant_digest=_h_json({"grant": "ext_01"}),
        target_digest=case["consumer_query"].target_ref.content_hash,
        consumer_id="CONSUMER_EXT_01",
        product_digest=_h_json({"prod": "ext_01"}),
        active_family_ids=("F1", "F8", "M1"),
    )
    ext_pkt = issue_qualified_noncanary_n10e_extension(
        admission_contract=ext_adm,
        authorized_use="POSITIONED_POSSIBILITY_SLICE",
        grant_digest=_h_json({"grant": "ext_01"}),
        consumer_id="CONSUMER_EXT_01",
        product_digest=_h_json({"prod": "ext_01"}),
        repository=case["repository"],
        empirical_query=emp_q,
        predicate=pred,
        authority_registry=case["registry"],
        release_refs=(case["release"],),
        consumer_query=case["consumer_query"],
        model_rule=case["model_rule"],
        condition_binding_witness=wit,
    )
    _must(ext_pkt.private_withheld_only is True and len(ext_pkt.support_lineage_refs) == 4, "extension lineage preserved")


def _build_n9_and_n10e_for_join(ctx, *, option_clinic_status: str = "FACILITATED", good_count: int = 80, bad_count: int = 20, prefix_conds=("urban_stratum", "youth_cohort")):
    ws = ctx["ws"]
    asm = ws.DataDrivenN9WorldAssembler(ctx["n9_svc"], ctx["dec_store"])
    eff_k = "FACILITATE_OPTION" if option_clinic_status == "FACILITATED" else "PROHIBIT_OPTION"
    mod_k = "MATERIAL_OPPORTUNITY" if option_clinic_status == "FACILITATED" else "ACTUAL_ENFORCEMENT"
    rules = (
        replace(ctx["rules"][0], effect_kind=eff_k, modality=mod_k),
        ctx["rules"][1],
    )
    ed_id = "ED_V1" if option_clinic_status == "FACILITATED" else "ED_V2"
    ed_ep = 1 if ed_id == "ED_V1" else 2
    man = ws.GeneralWorldAssemblyManifest(
        world_id=f"W_{option_clinic_status}",
        world_root=ctx["world_root"],
        edition_id=ed_id,
        edition_epoch=ed_ep,
        jurisdiction_iso3="BHR",
        as_of=2006,
        known_at=2008,
        recipient_id="RECIPIENT_ORDER10",
        consumer_id="CONSUMER_N10W_SERVICE",
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        plan_sha256=ctx["plan_sha"],
        selected_release_windows={"REL_SRC03": (2005, 2012)},
        material_inputs={"clinic_mode": option_clinic_status},
        selected_parent_digests={"F5": _h_json({"f5": ed_id})},
        constituent_source_ids=("SRC_WORLD_1",),
    )
    w_out = asm.assemble_and_serve_general_world(
        man,
        position_candidate=ctx["pos_fact"],
        position_input_for_replay=ctx["pos_in"],
        rules=rules,
        rights_by_object=ctx["rights"],
    )

    q_hash = _h_json({"q": list(prefix_conds), "g": good_count, "b": bad_count})
    pred_h = _h_json({"p": list(prefix_conds)})
    p_bytes = f"PROD_{good_count}_{bad_count}_{len(prefix_conds)}".encode("utf-8")
    rs_spec = {"n": good_count + bad_count, "conds": list(prefix_conds)}
    adm = ws.QualifiedN10EAdmissionRecord(
        admission_id=f"ADM_{good_count}_{len(prefix_conds)}",
        wave_id="SRC03",
        query_hash=q_hash,
        risk_set_digest=_h_json(rs_spec),
        release_hash=ctx["rel_src03"],
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        grant_id="GRANT_ORDER10_WORLD_AND_N10E",
        target_ids=("q103",),
        conditioner_ids=tuple(prefix_conds),
        modifier_ids=("MEASURE_RAW",),
        condition_predicate_hash=pred_h,
        consumer_id="CONSUMER_N10W_SERVICE",
        recipient_id="RECIPIENT_ORDER10",
        product_digest=hashlib.sha256(p_bytes).hexdigest(),
        active_family_ids=("F4", "F8"),
        ballot_id="SRC03_CORE",
        branch_id="BRANCH_MAIN",
    )
    denom = good_count + bad_count
    min_branches = {
        "MAJORITY_GOOD_NATION_GOOD_FAMILY": {"count": good_count, "denominator": denom, "mass_q": [good_count, denom]},
        "CONTRADICTORY_GOOD_NATION_BAD_FAMILY": {"count": bad_count, "denominator": denom, "mass_q": [bad_count, denom]},
    }
    n10e = ws.serve_qualified_noncanary_n10e_slice(
        admission_record=adm,
        slice_cells={"1": good_count, "4": bad_count},
        slice_denominator=denom,
        negative_partition={"DK_98": 0},
        minority_branches=min_branches,
        product_bytes_or_digest=p_bytes,
        risk_set_spec=rs_spec,
        wire_store=ctx["wire_store"],
        g0b_registry=ctx["g0b"],
        plan_sha256=ctx["plan_sha"],
        recipient_id="RECIPIENT_ORDER10",
        consumer_id="CONSUMER_N10W_SERVICE",
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        query_hash=q_hash,
        release_hash=ctx["rel_src03"],
        expected_target_ids=("q103",),
        expected_conditioner_ids=tuple(prefix_conds),
        expected_modifier_ids=("MEASURE_RAW",),
        expected_condition_predicate_hash=pred_h,
        expected_ballot_id="SRC03_CORE",
        expected_branch_id="BRANCH_MAIN",
        query_time=2006,
    )
    return w_out["served_bundle"], n10e


def test_o10_10_t54_dual_parent_n10w_join_parent_variation_and_serve_n10w_cli(tmp_path: Path) -> None:
    ctx = _setup_world_service_env(tmp_path)
    ws = ctx["ws"]

    n9_fac, n10e_p2 = _build_n9_and_n10e_for_join(ctx, option_clinic_status="FACILITATED", good_count=80, bad_count=20, prefix_conds=("urban_stratum", "youth_cohort"))
    _, n10e_p1 = _build_n9_and_n10e_for_join(ctx, option_clinic_status="FACILITATED", good_count=40, bad_count=60, prefix_conds=("urban_stratum",))
    n9_proh, _ = _build_n9_and_n10e_for_join(ctx, option_clinic_status="PROHIBITED", good_count=80, bad_count=20, prefix_conds=("urban_stratum", "youth_cohort"))

    ax_reg = ws.LazyAxisOwnerRegistry(
        {
            'bearer': ws.AxisOwnerStateSpec('bearer', "PRESENT", "HOUSEHOLD_PRIMARY_EARNER")
        }
    )
    subj = _h_json({"subject": "LOCUS_BHR_01"})
    roster = _h_json({"roster": "ROSTER_01"})
    pol = _h_json({"policy": "N10W_POL_01"})
    nonces: set[str] = set()

    # Join 1 (baseline N9=FACILITATED, N10E=prefix_2)
    j1 = ws.join_and_persist_n10w_service_decision(
        decision_store=ctx["dec_store"],
        wire_store=ctx["wire_store"],
        n9_service=ctx["n9_svc"],
        g0b_registry=ctx["g0b"],
        version_label="VER_JOIN_1",
        n9_bundle=n9_fac,
        n10e_bundle=n10e_p2,
        subject_ref=subj,
        expected_roster_ref=roster,
        actual_roster_ref=roster,
        requested_axes=('bearer',),
        axis_owner_registry=ax_reg,
        recipient_id="RECIPIENT_ORDER10",
        consumer_id="CONSUMER_N10W_SERVICE",
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        plan_sha256=ctx["plan_sha"],
        policy_ref=pol,
        authority_epoch=1,
        n10e_query_time=2006,
        request_nonce="NONCE_01",
        consumed_request_nonces=nonces,
    )
    # Vary N9 parent ONLY (PROHIBITED clinic) holding N10E fixed -> predicted change in option statuses & selected option!
    j2 = ws.join_and_persist_n10w_service_decision(
        decision_store=ctx["dec_store"],
        wire_store=ctx["wire_store"],
        n9_service=ctx["n9_svc"],
        g0b_registry=ctx["g0b"],
        version_label="VER_JOIN_2",
        n9_bundle=n9_proh,
        n10e_bundle=n10e_p2,
        subject_ref=subj,
        expected_roster_ref=roster,
        actual_roster_ref=roster,
        requested_axes=('bearer',),
        axis_owner_registry=ax_reg,
        recipient_id="RECIPIENT_ORDER10",
        consumer_id="CONSUMER_N10W_SERVICE",
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        plan_sha256=ctx["plan_sha"],
        policy_ref=pol,
        authority_epoch=1,
        n10e_query_time=2006,
        request_nonce="NONCE_02",
        consumed_request_nonces=nonces,
    )
    # Vary N10E parent ONLY across prefix (prefix_1 vs prefix_2) holding N9=FACILITATED fixed -> distinct n10e_ref & risk support!
    j3 = ws.join_and_persist_n10w_service_decision(
        decision_store=ctx["dec_store"],
        wire_store=ctx["wire_store"],
        n9_service=ctx["n9_svc"],
        g0b_registry=ctx["g0b"],
        version_label="VER_JOIN_3",
        n9_bundle=n9_fac,
        n10e_bundle=n10e_p1,
        subject_ref=subj,
        expected_roster_ref=roster,
        actual_roster_ref=roster,
        requested_axes=('bearer',),
        axis_owner_registry=ax_reg,
        recipient_id="RECIPIENT_ORDER10",
        consumer_id="CONSUMER_N10W_SERVICE",
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        plan_sha256=ctx["plan_sha"],
        policy_ref=pol,
        authority_epoch=1,
        n10e_query_time=2006,
        request_nonce="NONCE_03",
        consumed_request_nonces=nonces,
    )
    _must(
        j1["persisted_envelope"]["reader_outcome"]["option_statuses"]["OPT_PUBLIC_CLINIC_RELIEF"] == "FACILITATED"
        and j2["persisted_envelope"]["reader_outcome"]["option_statuses"]["OPT_PUBLIC_CLINIC_RELIEF"] == "PROHIBITED",
        "varying N9 parent changed N10W decision option status",
    )
    _must(j1["decision_ref"] != j3["decision_ref"] and j1["persisted_envelope"]["n10e_ref"] != j3["persisted_envelope"]["n10e_ref"], "varying N10E prefix changed N10W decision")

    # Cold-reopen via serve-n10w OS subprocess CLI beside cold-reopen!
    proc = subprocess.run(
        [
            sys.executable,
            "-B",
            str(_repo_root() / "PYAT_N9_N10W_WORLD_SERVICE.py"),
            "serve-n10w",
            "--store-dir",
            str(ctx["dec_store"].store_dir),
            "--decision-ref",
            j1["decision_ref"],
            "--expected-plan-sha256",
            ctx["plan_sha"],
        ],
        cwd=str(_repo_root()),
        capture_output=True,
        text=True,
    )
    _must(proc.returncode == 0, f"serve-n10w CLI failed: {proc.stderr}")
    s10w_out = json.loads(proc.stdout)
    _must(s10w_out["read_source"] == "COLD_DISK" and s10w_out["envelope_key_count"] == 17, "serve-n10w CLI reopened 17-key envelope")

    # Also exercise JointN9N10WApplicabilityAlignmentReceipt & evaluate_n10w_dual_parent_f8_scope_join
    from rawlsing_next.pre553_empirical_objects import AuthorityRef as PAuthRef, ExactRef as PExactRef
    from rawlsing_next.pre553_service_f8_source_scope_binding import (
        MODE_SINGLE_SOURCE_VALIDATION,
        ServiceApplicabilityF8ScopeBindingRequest,
        evaluate_n10w_dual_parent_f8_scope_join,
    )
    from rawlsing_next.pre553_service_source_applicability import (
        ApplicabilityAuthorityRecord,
        CandidateClassBinding,
        ServiceApplicabilityRequest,
        resolve_service_source_applicability,
        verify_joint_n9_n10e_applicability_alignment,
    )
    from rawlsing_next.source_backed_positioned_subject_possibility import (
        ConditionerBinding,
        PossibilitySliceEvidence,
        PositionedSubjectPossibilityModelRule,
        PositionedSubjectPossibilityQuery,
    )

    su_ref = PExactRef("SOURCE_UNIVERSE", "urn:su:src03", _h_json({"su": "src03"}))
    rel_ref = PExactRef("RELEASE", "urn:rel:src03", ctx["rel_src03"])
    tgt_ref = PExactRef("TARGET", "urn:tgt:q103", _h_json({"t": "q103"}))
    cc_auth = PExactRef("CAND_CLASS_AUTH", "urn:cca:1", _h_json({"cca": 1}))
    pop_ref = PExactRef("POP", "urn:pop:bhr", _h_json({"pop": "bhr"}))
    geo_ref = PExactRef("GEO", "urn:geo:bhr", _h_json({"geo": "bhr"}))
    time_ref = PExactRef("TIME", "urn:time:2006", _h_json({"time": 2006}))
    perm_ref = PExactRef("PERM", "urn:perm:f8", _h_json({"perm": "f8"}))
    app_req = ServiceApplicabilityRequest.build(
        service_id="N10W_POSSIBILITY_SERVICE",
        service_authority_ref=PAuthRef("SRV_AUTH", "1.0.0", _h_json({"sa": 1})),
        target_use_ref=tgt_ref,
        population_scope_ref=pop_ref,
        geography_scope_ref=geo_ref,
        effective_time_or_interval_ref=time_ref,
        candidate_class_ref=cc_auth,
        release_identity_ref=rel_ref,
        target_use_permission_refs=(perm_ref,),
        candidate_source_universe_refs=(su_ref,),
    )
    cc_bind = CandidateClassBinding(
        candidate_class_ref=cc_auth,
        candidate_source_universe_refs=(su_ref,),
        binding_authority_ref=PAuthRef("CC_BIND_AUTH", "1.0.0", _h_json({"cba": 1})),
        declared_population_scope_ref=pop_ref,
        declared_geography_scope_ref=geo_ref,
    )
    app_rec = resolve_service_source_applicability(
        app_req,
        cc_bind,
        (
            ApplicabilityAuthorityRecord(
                source_universe_ref=su_ref,
                decision="ADMITTED",
                admission_authority_ref=PAuthRef("ADM_AUTH", "1.0.0", _h_json({"aa": 1})),
            ),
        ),
    )
    align_rec = verify_joint_n9_n10e_applicability_alignment(
        app_rec,
        queried_source_universe_ref=su_ref,
        n9_release_digest=ctx["rel_src03"],
        n10e_release_digest=ctx["rel_src03"],
        n9_as_of=2006,
        n10e_query_time=2006,
        n9_known_at=2008,
        n9_purpose_use_code="SERVE_WORLD_AND_POSSIBILITY",
        n10e_purpose_use_code="SERVE_WORLD_AND_POSSIBILITY",
        n9_recipient_id="RECIPIENT_ORDER10",
        n10e_recipient_id="RECIPIENT_ORDER10",
    )
    f8_q = PositionedSubjectPossibilityQuery(
        query_id="urn:q:f8:01",
        subject_ref=PExactRef("SUBJECT", "urn:subj:1", subj),
        target_ref=tgt_ref,
        source_universe_ref=su_ref,
        release_ref=rel_ref,
        conditioner_bindings=(
            ConditionerBinding(
                binding_id="cb_urban",
                subject_fact_ref=PExactRef("FACT", "urn:sf:1", _h_json({"sf": 1})),
                empirical_coordinate_ref=PExactRef("COORD", "urn:ec:1", _h_json({"ec": 1})),
                comparability_authority_ref=PAuthRef("COMP_AUTH", "1.0.0", _h_json({"ca": 1})),
                source_universe_ref=su_ref,
                release_ref=rel_ref,
                effective_time_or_interval="2006",
            ),
        ),
        requested_projection={"kind": "CELL_MASS_VECTOR"},
    )
    f8_rule = PositionedSubjectPossibilityModelRule(
        model_authority_ref=PAuthRef("MOD_AUTH", "1.0.0", _h_json({"ma": 1})),
        walkback_authority_ref=PAuthRef("WB_AUTH", "1.0.0", _h_json({"wa": 1})),
        source_universe_refs=(su_ref,),
        walkback_steps=(),
        positive_proxy_authority_refs=(),
    )
    f8_ev = PossibilitySliceEvidence(
        evidence_ref=PExactRef("EVID", "urn:ev:1", _h_json({"ev": 1})),
        source_universe_ref=su_ref,
        release_ref=rel_ref,
        target_ref=tgt_ref,
        retained_conditioner_ids=("cb_urban",),
        evidence_state="SUPPORTED",
        geometry={"cells": {"1": 80, "4": 20}, "denominator": 100},
        raw_support=100,
        uncertainty_state="EXACT_COUNT",
    )
    b_req = ServiceApplicabilityF8ScopeBindingRequest(
        binding_request_id="urn:breq:01",
        service_request_set_identity=app_rec.service_request_set_identity,
        candidate_class_ref=cc_auth,
        service_id="N10W_POSSIBILITY_SERVICE",
        target_use_ref=tgt_ref,
        release_identity_ref=rel_ref,
        bound_target_use_permission_refs=(perm_ref,),
        binding_mode=MODE_SINGLE_SOURCE_VALIDATION,
        requested_source_universe_ref=su_ref,
    )
    _, f8_eval_res, gate_rec = evaluate_n10w_dual_parent_f8_scope_join(
        binding_request=b_req,
        applicability_receipt=app_rec,
        alignment_receipt=align_rec,
        query=f8_q,
        rule=f8_rule,
        evidence=(f8_ev,),
        currentness_result=None,
    )
    _must(f8_eval_res.result_state == "EXACT_SUPPORTED" and len(gate_rec.content_hash) == 64, "dual-parent F8 scope join gate passed")


def test_o10_11_t54_n10w_half_joins_replays_standins_and_zero_partial_writes(tmp_path: Path) -> None:
    ctx = _setup_world_service_env(tmp_path)
    ws = ctx["ws"]
    n9_fac, n10e_p2 = _build_n9_and_n10e_for_join(ctx)

    ax_reg = ws.LazyAxisOwnerRegistry(
        {
            'bearer': ws.AxisOwnerStateSpec('bearer', "PRESENT", "HOUSEHOLD_PRIMARY_EARNER")
        }
    )
    subj = _h_json({"subject": "LOCUS_BHR_02"})
    roster = _h_json({"roster": "ROSTER_02"})
    pol = _h_json({"policy": "N10W_POL_02"})
    nonces: set[str] = {"ALREADY_USED_NONCE"}

    def _snapshot_store(root_d: Path) -> dict[str, bytes]:
        return {
            str(p.relative_to(root_d)): p.read_bytes()
            for p in sorted(root_d.rglob("*"))
            if p.is_file() and p.name != ".decision-store.lock"
        }

    base_kw = dict(
        decision_store=ctx["dec_store"],
        wire_store=ctx["wire_store"],
        n9_service=ctx["n9_svc"],
        g0b_registry=ctx["g0b"],
        version_label="VER_FAIL_TEST",
        n9_bundle=n9_fac,
        n10e_bundle=n10e_p2,
        subject_ref=subj,
        expected_roster_ref=roster,
        actual_roster_ref=roster,
        requested_axes=('bearer',),
        axis_owner_registry=ax_reg,
        recipient_id="RECIPIENT_ORDER10",
        consumer_id="CONSUMER_N10W_SERVICE",
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        plan_sha256=ctx["plan_sha"],
        policy_ref=pol,
        authority_epoch=1,
        n10e_query_time=2006,
        request_nonce="FRESH_NONCE_1",
        consumed_request_nonces=nonces,
    )

    before_snap = _snapshot_store(ctx["dec_store"].store_dir)

    # 1. Half-joins
    _must_raise(ws.N9N10WHoldError, lambda: ws.join_and_persist_n10w_service_decision(**{**base_kw, "n9_bundle": None}), "missing N9")
    _must_raise(ws.N9N10WHoldError, lambda: ws.join_and_persist_n10w_service_decision(**{**base_kw, "n10e_bundle": None}), "missing N10E")
    # 2. Replayed receipt / nonce
    _must_raise(ws.N9N10WHoldError, lambda: ws.join_and_persist_n10w_service_decision(**{**base_kw, "request_nonce": "ALREADY_USED_NONCE"}), "replayed nonce")
    # 3. Wrong time
    _must_raise(ws.N9N10WHoldError, lambda: ws.join_and_persist_n10w_service_decision(**{**base_kw, "n10e_query_time": 2025}), "wrong time")
    # 4. Actor-supplied stand-in
    _must_raise(ws.N9N10WDeniedError, lambda: ws.join_and_persist_n10w_service_decision(**{**base_kw, "actor_standin_payload": {"persona": "fake"}}), "actor stand-in")
    # 5. Unissued N10E stand-in (removed from _issued_n10e)
    unissued_n10e = replace(n10e_p2, recipient_id="UNISSUED_RECIPIENT")
    _must_raise(ws.N9N10WHoldError, lambda: ws.join_and_persist_n10w_service_decision(**{**base_kw, "n10e_bundle": unissued_n10e}), "unissued stand-in")

    # Verify ZERO partial writes across all failed joins!
    after_snap = _snapshot_store(ctx["dec_store"].store_dir)
    _must(before_snap == after_snap, "failed N10W joins must leave zero partial writes on disk")


def test_o10_12_t55_f8_sparse_walkback_losses_all_four_offers_and_two_evidence_loci(tmp_path: Path) -> None:
    from PYAT_SEAM_PROPOSED_WIRE_V1 import verify_two_locus_observed_link_evidence_loci
    from rawlsing_next.pre553_empirical_objects import AuthorityRef as PAuthRef, ExactRef as PExactRef
    from rawlsing_next.source_backed_positioned_subject_possibility import (
        ConditionerBinding,
        PossibilitySliceEvidence,
        PositionedSubjectPossibilityModelRule,
        PositionedSubjectPossibilityQuery,
        SpecificityWalkbackStep,
        evaluate_f8_walkback_losses_and_disagreement,
    )

    # 1. Sparse 3-conditioner F8 request walking back 2 steps -> inspect exact lost conditioners, alternatives, uncertainty & disagreement!
    su = PExactRef("SU", "urn:su:1", _h_json({"su": 1}))
    rel = PExactRef("REL", "urn:rel:1", _h_json({"rel": 1}))
    tgt = PExactRef("TGT", "urn:tgt:1", _h_json({"tgt": 1}))
    c_auth = PAuthRef("CA", "1.0.0", _h_json({"ca": 1}))
    cbs = tuple(
        ConditionerBinding(
            binding_id=cid,
            subject_fact_ref=PExactRef("SF", f"urn:sf:{cid}", _h_json({"sf": cid})),
            empirical_coordinate_ref=PExactRef("EC", f"urn:ec:{cid}", _h_json({"ec": cid})),
            comparability_authority_ref=c_auth,
            source_universe_ref=su,
            release_ref=rel,
            effective_time_or_interval="2006",
        )
        for cid in ("c_region", "c_occupation", "c_cohort")
    )
    q_sparse = PositionedSubjectPossibilityQuery(
        query_id="urn:q:sparse3",
        subject_ref=PExactRef("SUBJ", "urn:subj:sp", _h_json({"s": "sp"})),
        target_ref=tgt,
        source_universe_ref=su,
        release_ref=rel,
        conditioner_bindings=cbs,
        requested_projection={"kind": "CELL_MASS_VECTOR"},
    )
    p_auth = PAuthRef("PA", "1.0.0", _h_json({"pa": 1}))
    rule = PositionedSubjectPossibilityModelRule(
        model_authority_ref=PAuthRef("MA", "1.0.0", _h_json({"ma": 1})),
        walkback_authority_ref=PAuthRef("WA", "1.0.0", _h_json({"wa": 1})),
        source_universe_refs=(su,),
        walkback_steps=(
            SpecificityWalkbackStep("STEP_DROP_COHORT", ("c_region", "c_occupation"), p_auth, su, rel, "governed drop cohort"),
            SpecificityWalkbackStep("STEP_DROP_OCCUPATION", ("c_region",), p_auth, su, rel, "governed drop occupation"),
        ),
        positive_proxy_authority_refs=(p_auth,),
    )
    ev_step2 = PossibilitySliceEvidence(
        evidence_ref=PExactRef("EV", "urn:ev:region_only", _h_json({"ev": "r"})),
        source_universe_ref=su,
        release_ref=rel,
        target_ref=tgt,
        retained_conditioner_ids=("c_region",),
        evidence_state="SUPPORTED",
        geometry={"cells": {"opt_A": 30, "opt_B": 15}, "denominator": 60},
        raw_support=45,
        uncertainty_state="PROXY_COARSENED_INTERVAL",
    )
    ledger = evaluate_f8_walkback_losses_and_disagreement(
        query=q_sparse,
        rule=rule,
        evidence=(ev_step2,),
        disagreement_branches=(
            {"branch_id": "BR_MAJ", "stance": "opt_A", "support_n": 30},
            {"branch_id": "BR_MIN", "stance": "opt_B", "support_n": 15},
        ),
    )
    _must(ledger.result_state == "EXACT_UNRESOLVED_PROXY_AVAILABLE", "proxy selected after 2 walkback steps")
    _must(len(ledger.walkback_step_losses) == 2, "both walkback steps recorded")
    _must(tuple(ledger.walkback_step_losses[0]["incremental_lost_conditioner_ids"]) == ("c_cohort",), "step 1 lost c_cohort")
    _must(tuple(ledger.walkback_step_losses[1]["incremental_lost_conditioner_ids"]) == ("c_occupation",), "step 2 lost c_occupation")
    _must(tuple(ledger.walkback_step_losses[1]["cumulative_lost_conditioner_ids"]) == ("c_cohort", "c_occupation"), "cumulative lost conditioners exact")
    _must(ledger.uncovered_mass_q == (1, 4), "uncovered mass 1 - 45/60 = 1/4 preserved without normalization")
    _must(len(ledger.disagreement_branches) == 2, "disagreement branches preserved")

    # 2. All 4 Offer types + 17-key envelope reopen + public option/status linkage!
    ctx = _setup_world_service_env(tmp_path)
    ws = ctx["ws"]
    n9_fac, n10e_p2 = _build_n9_and_n10e_for_join(ctx)

    # 2a. PUBLIC_ALTERNATIVE
    off_alt_ref, off_alt = ws.export_public_seam_offer_from_n9_and_alternative(
        wire_store=ctx["wire_store"],
        n9_bundle=n9_fac,
        public_alternative_option_id="OPT_PUBLIC_CLINIC_RELIEF",
        public_alternative_status="FACILITATED",
        domain="D3",
    )
    # 2b. PUBLIC_PREMISE
    fp_payload = {
        "object_id": "OBJ_TARIFF_SCHEDULE",
        "version": 1,
        "kind_code": "STATUTORY_NOTICE",
        "site_id": "SITE_CLINIC_BHR",
        "carrier_id": "GAZETTE_2006",
        "channel_ids": ["PUBLIC_POSTING"],
        "quantities": [{"sort_id": "FEE_CAP", "unit": "COUNT", "lo": [15, 1], "hi": [15, 1], "lo_closed": True, "hi_closed": True}],
        "rights": [],
        "expiry": 2012,
        "predecessor_event_refs": [],
    }
    off_prem_ref, _ = ws.export_public_seam_offer_any_kind(
        wire_store=ctx["wire_store"],
        n9_bundle=n9_fac,
        offer_kind="PUBLIC_PREMISE",
        domain="D3",
        public_payload=fp_payload,
    )
    # 2c. D8_REQUEST
    d8_req_payload = {
        "axis_ref": _h_json({"d8": "ax"}),
        "frame_ref": _h_json({"d8": "fr"}),
        "risk_set_spec_ref": _h_json({"d8": "rs"}),
        "route_spec_ref": _h_json({"d8": "rt"}),
        "unit": "PROBABILITY",
        "measure_ref": _h_json({"d8": "ms"}),
        "coarsening_policy_ref": _h_json({"d8": "cp"}),
        "eligibility_policy_ref": _h_json({"d8": "ep"}),
    }
    off_d8req_ref, _ = ws.export_public_seam_offer_any_kind(
        wire_store=ctx["wire_store"],
        n9_bundle=n9_fac,
        offer_kind="D8_REQUEST",
        domain="D8",
        public_payload=d8_req_payload,
    )
    # 2d. D8_RELEASE (requires custodian_authorized=True; fails when False!)
    d8_rel_payload = {
        "request_ref": _h_json({"d8": "req_1"}),
        "custodian_release_ref": _h_json({"d8": "cust_1"}),
        "stratum_ref": _h_json({"d8": "st_1"}),
        "denominator_ref": _h_json({"d8": "den_1"}),
        "missingness_policy_ref": _h_json({"d8": "mp_1"}),
        "cells": [
            {"category_id": "CAT_A", "mass": [2, 5], "uncertainty_ref": _h_json({"u": "a"})},
            {"category_id": "CAT_B", "mass": [1, 2], "uncertainty_ref": _h_json({"u": "b"})},
        ],
        "disclosure_proof_ref": _h_json({"d8": "dp_1"}),
    }
    _must_raise(
        Exception,
        lambda: ws.export_public_seam_offer_any_kind(
            wire_store=ctx["wire_store"],
            n9_bundle=n9_fac,
            offer_kind="D8_RELEASE",
            domain="D8",
            public_payload=d8_rel_payload,
            custodian_authorized=False,
        ),
        "unauthorized D8_RELEASE export must fail",
    )
    off_d8rel_ref, _ = ws.export_public_seam_offer_any_kind(
        wire_store=ctx["wire_store"],
        n9_bundle=n9_fac,
        offer_kind="D8_RELEASE",
        domain="D8",
        public_payload=d8_rel_payload,
        custodian_authorized=True,
    )
    _must(len({off_alt_ref, off_prem_ref, off_d8req_ref, off_d8rel_ref}) == 4, "all 4 offer kinds exported cleanly")

    # Persist N10W decision with PUBLIC_ALTERNATIVE offer & reopen the 17-key envelope!
    ax_reg = ws.LazyAxisOwnerRegistry(
        {
            'bearer': ws.AxisOwnerStateSpec('bearer', "PRESENT", "HOUSEHOLD_PRIMARY_EARNER")
        }
    )
    joined = ws.join_and_persist_n10w_service_decision(
        decision_store=ctx["dec_store"],
        wire_store=ctx["wire_store"],
        n9_service=ctx["n9_svc"],
        g0b_registry=ctx["g0b"],
        version_label="VER_T55_OFFER",
        n9_bundle=n9_fac,
        n10e_bundle=n10e_p2,
        subject_ref=_h_json({"subj": "T55"}),
        expected_roster_ref=_h_json({"rost": "T55"}),
        actual_roster_ref=_h_json({"rost": "T55"}),
        requested_axes=('bearer',),
        axis_owner_registry=ax_reg,
        recipient_id="RECIPIENT_ORDER10",
        consumer_id="CONSUMER_N10W_SERVICE",
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        plan_sha256=ctx["plan_sha"],
        policy_ref=_h_json({"pol": "T55"}),
        authority_epoch=1,
        n10e_query_time=2006,
        request_nonce="NONCE_T55_1",
        public_offer=off_alt,
    )
    reopened = ws.reopen_and_audit_17_key_decision_envelope(
        ctx["dec_store"], joined["decision_ref"], expected_plan_sha256=ctx["plan_sha"], prefer_warm_cache=False
    )
    _must(reopened["envelope_key_count"] == 17 and reopened["offer_ref"] == off_alt_ref, "17-key envelope & offer_ref verified")

    # 3. Test BOTH two-locus OBSERVED_LINK evidence loci (ref-binding vs token-binding)!
    st = ctx["wire_store"]
    ent_l = st.put("Entrance", {
        "locus_id": "LOCUS_EARNER_A",
        "basis": "OBSERVED_COHERENT",
        "support_ref": _h_json({"sup": "a"}),
        "route_ref": _h_json({"rt": "a"}),
        "coexposure_ref": _h_json({"cx": "a"}),
        "availability_ref": _h_json({"av": "a"}),
        "history_refs": [],
        "constraint_refs": [],
    })
    ent_r = st.put("Entrance", {
        "locus_id": "LOCUS_CAREGIVER_B",
        "basis": "OBSERVED_COHERENT",
        "support_ref": _h_json({"sup": "b"}),
        "route_ref": _h_json({"rt": "b"}),
        "coexposure_ref": _h_json({"cx": "b"}),
        "availability_ref": _h_json({"av": "b"}),
        "history_refs": [],
        "constraint_refs": [],
    })
    base_ev = dict(n9_fac.n9_record["evidence"][0])
    # Locus 1: construct_ref binds {"left_ref": ent_l, "right_ref": ent_r}
    ev_ref_locus = st.put("Evidence", {
        **base_ev,
        "modality": "PUBLIC_RECORD",
        "tier": "T1",
        "premise_kind": "HOUSEHOLD_ROSTER_OBSERVATION",
        "locator": "ROSTER_EXTRACT_01",
        "entity_id": "HH_01",
        "construct_ref": hashlib.sha256(json.dumps({"left_ref": ent_l, "right_ref": ent_r}, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest(),
    })
    # Locus 2: locator tokens bind LOCUS_EARNER_A|LOCUS_CAREGIVER_B
    ev_tok_locus = st.put("Evidence", {
        **base_ev,
        "modality": "ACTUAL_ENFORCEMENT",
        "tier": "T2",
        "premise_kind": "CO_RESIDENCE_RECORD",
        "locator": "LINK:LOCUS_EARNER_A|LOCUS_CAREGIVER_B",
        "entity_id": "HH_02",
        "construct_ref": _h_json({"unrelated_construct": 1}),
    })
    slot_a = {
        "id": "SLOT_1",
        "locus_id": "LOCUS_EARNER_A",
        "account_id": "ACCT_TIME",
        "site_id": "SITE_WORK",
        "start": 480,
        "end": 960,
        "amount": [8, 1],
        "unit": "HOURS",
        "exclusivity_id": "EXCL_1",
        "status": "PROPOSED",
        "gate_ref": _h_json({"gt": 1}),
        "substitute_refs": [],
    }
    res_l1 = verify_two_locus_observed_link_evidence_loci(st, {
        "id": "PAIR_HH_01",
        "left_ref": ent_l,
        "right_ref": ent_r,
        "pairing_basis": "OBSERVED_LINK",
        "pairing_warrant_ref": ev_ref_locus,
        "common_refs": [_h_json({"hh": 1})],
        "binding_refs": [],
        "slots": [slot_a],
        "link_history_refs": [],
        "residual_refs": [],
    })
    res_l2 = verify_two_locus_observed_link_evidence_loci(st, {
        "id": "PAIR_HH_02",
        "left_ref": ent_l,
        "right_ref": ent_r,
        "pairing_basis": "OBSERVED_LINK",
        "pairing_warrant_ref": ev_tok_locus,
        "common_refs": [_h_json({"hh": 2})],
        "binding_refs": [],
        "slots": [slot_a],
        "link_history_refs": [],
        "residual_refs": [],
    })
    _must(res_l1["ref_evidence_locus_bound"] is True and res_l1["token_evidence_locus_bound"] is False, "ref evidence locus verified")
    _must(res_l2["token_evidence_locus_bound"] is True and res_l2["ref_evidence_locus_bound"] is False, "token evidence locus verified")


def test_o10_13_t55_privacy_withholding_g0b_nonexpansion_and_live_vs_replay_denials(tmp_path: Path) -> None:
    from PYAT_SEAM_PROPOSED_WIRE_V1 import WireHoldError, WireReverseEdgeError, verify_no_inline_or_transitive_private_leakage

    ctx = _setup_world_service_env(tmp_path)
    ws = ctx["ws"]
    n9_fac, n10e_p2 = _build_n9_and_n10e_for_join(ctx)

    _, off_alt = ws.export_public_seam_offer_from_n9_and_alternative(
        wire_store=ctx["wire_store"],
        n9_bundle=n9_fac,
        public_alternative_option_id="OPT_PUBLIC_CLINIC_RELIEF",
        public_alternative_status="FACILITATED",
        domain="D3",
    )

    # 1. Withhold BOTH inline AND transitively private records!
    inline_priv_offer = {
        **off_alt,
        "dependencies": [*off_alt["dependencies"], {"kind": "LEAK", "ref": n10e_p2.n10e_ref, "version": "1.0", "scope_ref": _h_json({"s": 1}), "epoch": 1}],
    }
    _must_raise(
        WireReverseEdgeError,
        lambda: verify_no_inline_or_transitive_private_leakage(ctx["wire_store"], inline_priv_offer),
        "inline private ref withheld",
    )

    # 2-hop transitive private leak: Offer -> public Alternative -> Walkback whose loss_ref points to a private_withheld ref!
    secret_priv_ref = ctx["wire_store"].put(
        "Quantity",
        {"sort_id": "PRIVATE_STRATUM", "unit": "COUNT", "lo": [1, 1], "hi": [2, 1], "lo_closed": True, "hi_closed": True},
        private_withheld=True,
    )
    poisoned_wb_ref = ctx["wire_store"].put(
        "Walkback",
        {
            "requested_ref": _h_json({"req": 1}),
            "served_ref": _h_json({"req": 1}),
            "removed_axes": [],
            "changed_scope_ref": _h_json({"sc": 1}),
            "support_before_ref": _h_json({"sb": 1}),
            "support_after_ref": _h_json({"sa": 1}),
            "loss_ref": secret_priv_ref,
            "authorization_ref": _h_json({"au": 1}),
        },
        private_withheld=False,
    )
    poisoned_alt = {**off_alt["payload"], "walkback_ref": poisoned_wb_ref}
    from PYAT_SEAM_PROPOSED_WIRE_V1 import compute_record_ref
    transitive_priv_offer = {
        **off_alt,
        "payload": poisoned_alt,
        "projection_ref": compute_record_ref("Alternative", poisoned_alt),
    }
    _must_raise(
        WireReverseEdgeError,
        lambda: verify_no_inline_or_transitive_private_leakage(ctx["wire_store"], transitive_priv_offer),
        "2-hop transitive private ref withheld",
    )

    # 2. Option/status mismatch between Decision (FACILITATED) and Offer (claiming PROHIBITED) rejected!
    mismatched_alt = {**off_alt["payload"], "status": "PROHIBITED"}
    mismatched_offer = {
        **off_alt,
        "payload": mismatched_alt,
        "projection_ref": compute_record_ref("Alternative", mismatched_alt),
    }
    ax_reg = ws.LazyAxisOwnerRegistry(
        {
            'bearer': ws.AxisOwnerStateSpec('bearer', "PRESENT", "HOUSEHOLD_PRIMARY_EARNER")
        }
    )
    _must_raise(
        ws.N9N10WHoldError,
        lambda: ws.join_and_persist_n10w_service_decision(
            decision_store=ctx["dec_store"],
            wire_store=ctx["wire_store"],
            n9_service=ctx["n9_svc"],
            g0b_registry=ctx["g0b"],
            version_label="VER_MISMATCH_OPT",
            n9_bundle=n9_fac,
            n10e_bundle=n10e_p2,
            subject_ref=_h_json({"s": "mm"}),
            expected_roster_ref=_h_json({"r": "mm"}),
            actual_roster_ref=_h_json({"r": "mm"}),
            requested_axes=('bearer',),
            axis_owner_registry=ax_reg,
            recipient_id="RECIPIENT_ORDER10",
            consumer_id="CONSUMER_N10W_SERVICE",
            use_code="SERVE_WORLD_AND_POSSIBILITY",
            plan_sha256=ctx["plan_sha"],
            policy_ref=_h_json({"p": "mm"}),
            authority_epoch=1,
            n10e_query_time=2006,
            request_nonce="NONCE_MM",
            public_offer=mismatched_offer,
        ),
        "option/status mismatch rejected",
        "OFFER_ALTERNATIVE_NOT_SUPPORTED_BY_DECISION",
    )

    # 3. Persist a valid decision and test denials on BOTH live (WARM_CACHE) and replay (COLD_DISK) paths!
    good_join = ws.join_and_persist_n10w_service_decision(
        decision_store=ctx["dec_store"],
        wire_store=ctx["wire_store"],
        n9_service=ctx["n9_svc"],
        g0b_registry=ctx["g0b"],
        version_label="VER_LIVE_REPLAY",
        n9_bundle=n9_fac,
        n10e_bundle=n10e_p2,
        subject_ref=_h_json({"s": "lr"}),
        expected_roster_ref=_h_json({"r": "lr"}),
        actual_roster_ref=_h_json({"r": "lr"}),
        requested_axes=('bearer',),
        axis_owner_registry=ax_reg,
        recipient_id="RECIPIENT_ORDER10",
        consumer_id="CONSUMER_N10W_SERVICE",
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        plan_sha256=ctx["plan_sha"],
        policy_ref=_h_json({"p": "lr"}),
        authority_epoch=1,
        n10e_query_time=2006,
        request_nonce="NONCE_LR",
        public_offer=off_alt,
    )
    dref = good_join["decision_ref"]

    # 3a. Non-expanding G0b trust check: widening an existing grant fails closed!
    widened_g0b = ws.G0bAuthorityRegistry(trusted_issuers=frozenset({"HQ_ORDER10_ISSUER"}), current_epoch=2)
    old_rec = ctx["g0b"].records[0]
    widened_g0b.add_record(old_rec)
    widened_g0b.add_record(replace(old_rec, authority_epoch=2, valid_to=2099))
    _must_raise(
        ws.N9N10WDeniedError,
        lambda: ws.verify_g0b_nonexpanding_trust_extension(ctx["g0b"], widened_g0b),
        "expanding existing G0b grant validity window must fail",
        "G0B_NONEXPANDING_TRUST_VIOLATION",
    )

    # 3b. Expired use denied on both live (warm) and cold paths!
    for warm_flag in (True, False):
        _must_raise(
            ws.N9N10WDeniedError,
            lambda wf=warm_flag: ws.reopen_and_audit_17_key_decision_envelope(
                ctx["dec_store"], dref, prefer_warm_cache=wf, query_time_override=2099
            ),
            f"expired use denied (warm={warm_flag})",
        )

    # 3c. Stale registry (dropping revocation) denied on both live (warm) and cold paths!
    stale_reg = ws.G0bAuthorityRegistry.from_json_dict(ctx["g0b"].to_json_dict())
    ctx["g0b"].revoke_data_ref(ctx["world_root"])
    ctx["dec_store"].save_g0b_registry(ctx["g0b"])
    for warm_flag in (True, False):
        _must_raise(
            ws.N9N10WDeniedError,
            lambda wf=warm_flag: ws.reopen_and_audit_17_key_decision_envelope(
                ctx["dec_store"], dref, g0b_registry=stale_reg, prefer_warm_cache=wf
            ),
            f"stale registry denied (warm={warm_flag})",
            "STALE_READER_REGISTRY",
        )

    # 3d. Altered CAS parent body denied on both warm and cold paths!
    ctx2 = _setup_world_service_env(tmp_path / "cas_tamper_env")
    n9_2, n10e_2 = _build_n9_and_n10e_for_join(ctx2)
    j_cas = ws.join_and_persist_n10w_service_decision(
        decision_store=ctx2["dec_store"],
        wire_store=ctx2["wire_store"],
        n9_service=ctx2["n9_svc"],
        g0b_registry=ctx2["g0b"],
        version_label="VER_CAS_TAMPER",
        n9_bundle=n9_2,
        n10e_bundle=n10e_2,
        subject_ref=_h_json({"s": "ct"}),
        expected_roster_ref=_h_json({"r": "ct"}),
        actual_roster_ref=_h_json({"r": "ct"}),
        requested_axes=('bearer',),
        axis_owner_registry=ax_reg,
        recipient_id="RECIPIENT_ORDER10",
        consumer_id="CONSUMER_N10W_SERVICE",
        use_code="SERVE_WORLD_AND_POSSIBILITY",
        plan_sha256=ctx2["plan_sha"],
        policy_ref=_h_json({"p": "ct"}),
        authority_epoch=1,
        n10e_query_time=2006,
        request_nonce="NONCE_CT",
    )
    dref2 = j_cas["decision_ref"]
    n9_cas_p = ctx2["dec_store"].cas_dir / f"N9__{n9_2.n9_ref}.json"
    orig_n9_bytes = n9_cas_p.read_bytes()
    tampered_n9 = json.loads(orig_n9_bytes.decode("utf-8"))
    tampered_n9["changer_ref"] = _h_json({"changed_parent": True})
    n9_cas_p.write_bytes(ws.canonical_wire_bytes(tampered_n9))
    for warm_flag in (True, False):
        _must_raise(
            ws.N9N10WValidationError,
            lambda wf=warm_flag: ws.reopen_and_audit_17_key_decision_envelope(
                ctx2["dec_store"], dref2, prefer_warm_cache=wf
            ),
            f"changed N9 parent in CAS denied (warm={warm_flag})",
            "CAS_N9_CONTENT_HASH_DRIFT",
        )
    n9_cas_p.write_bytes(orig_n9_bytes)

    # 3e. Unresolved / unauthorized CAS reference denied
    (ctx2["dec_store"].cas_dir / f"Walkback__{j_cas['persisted_envelope']['walkback_ref']}.json").unlink()
    for warm_flag in (True, False):
        _must_raise(
            ws.N9N10WHoldError,
            lambda wf=warm_flag: ws.reopen_and_audit_17_key_decision_envelope(
                ctx2["dec_store"], dref2, prefer_warm_cache=wf
            ),
            f"missing Walkback CAS body denied (warm={warm_flag})",
            "CAS_WALKBACK_BODY_MISSING",
        )


# ===========================================================================
# 14. Live sys.setprofile Call-Graph Proof & Plan R10 Pins Verification
# ===========================================================================
def test_o10_14_live_call_graph_trace_and_plan_r10_pins_parity(tmp_path: Path) -> None:
    called_funcs: set[tuple[str, str]] = set()
    cand_str = str(_repo_root())

    def _profiler(frame, event, arg):
        if event == "call":
            fn = frame.f_code.co_filename
            if fn.startswith(cand_str):
                rel = os.path.relpath(fn, cand_str).replace("\\\\", "/")
                called_funcs.add((rel, frame.f_code.co_name))

    sys.setprofile(_profiler)
    try:
        test_o10_02_t49_m2_seven_field_v555_topology_and_mediator_sensitivity()
        test_o10_03_t49_m3_v556_role_order_prerequisites_and_u04_rival_accounts()
        test_o10_04_t50_m4_can006_phase_a_b_opposed_vs_equivalent_positions_and_valid_empty()
        test_o10_06_t51_m5_dual_clock_revalidation_and_non_event_interval_tracking()
        test_o10_07_t51_gitless_world_portability_p41_test_only_and_r08_replay(tmp_path / "cg_t51")
        test_o10_08_t52_general_n9_world_assembler_cold_reopen_and_produce_world_cli(tmp_path / "cg_t52")
        test_o10_09_t53_noncanary_n10e_eight_field_admission_and_src04_control_preservation(tmp_path / "cg_t53")
        test_o10_10_t54_dual_parent_n10w_join_parent_variation_and_serve_n10w_cli(tmp_path / "cg_t54")
        test_o10_12_t55_f8_sparse_walkback_losses_all_four_offers_and_two_evidence_loci(tmp_path / "cg_t55")
    finally:
        sys.setprofile(None)

    expected_live_calls = (
        ("UNIVERSAL_STRUCTURAL_EXPLANATION.py", "evaluate_structural_motif_and_rival_accounts"),
        ("UNIVERSAL_STRUCTURAL_EXPLANATION.py", "begin_rival_prediction"),
        ("rawlsing_next/m2_v555_atomic_route.py", "bind_v555_seven_field_atomic_route"),
        ("rawlsing_next/m2_v555_atomic_route.py", "evaluate_m2_v555_atomic_route"),
        ("rawlsing_next/m3_v556_higher_order_structural.py", "preserve_v556_prerequisites_and_rivals"),
        ("rawlsing_next/m3_v556_higher_order_structural.py", "evaluate_m3_v556_higher_order_structural"),
        ("rawlsing_next/m4_v557_v558_publication_repository.py", "make_predicate_ownership_contract"),
        ("rawlsing_next/m4_v557_v558_publication_repository.py", "evaluate_m4_can006_applicability"),
        ("rawlsing_next/m4_v557_v558_publication_repository.py", "resolve_v558"),
        ("rawlsing_next/prev3_objective_position_v557_v558_publication.py", "bind_qualified_position_for_m4_can006"),
        ("rawlsing_next/objective_non_event_currentness_contract.py", "evaluate_dual_clock_non_event_currentness"),
        ("rawlsing_next/m5_runtime_rsc_peer_prior.py", "revalidate_m5_rsc_and_peer_prior_at_dual_clocks"),
        ("rawlsing_next/m5_runtime_rsc_peer_prior.py", "materialize_resolved_structural_context"),
        ("rawlsing_next/pre553_universal_world_binding.py", "qualify_gitless_world_portability_and_r08_adapter"),
        ("rawlsing_next/pre553_universal_world_binding.py", "bind_general_n9_world_material_view"),
        ("rawlsing_next/pre553_evidence_world_consumer.py", "read_general_world_material_value"),
        ("rawlsing_next/pre553_empirical_possibility_provider.py", "verify_qualified_n10e_provider_admission"),
        ("rawlsing_next/pre553_universal_empirical_extension.py", "issue_qualified_noncanary_n10e_extension"),
        ("rawlsing_next/pre553_service_source_applicability.py", "verify_joint_n9_n10e_applicability_alignment"),
        ("rawlsing_next/pre553_service_f8_source_scope_binding.py", "evaluate_n10w_dual_parent_f8_scope_join"),
        ("rawlsing_next/source_backed_positioned_subject_possibility.py", "evaluate_f8_walkback_losses_and_disagreement"),
        ("PYAT_SEAM_PROPOSED_WIRE_V1.py", "verify_no_inline_or_transitive_private_leakage"),
        ("PYAT_SEAM_PROPOSED_WIRE_V1.py", "verify_two_locus_observed_link_evidence_loci"),
        ("PYAT_N9_N10W_WORLD_SERVICE.py", "assemble_and_serve_general_world"),
        ("PYAT_N9_N10W_WORLD_SERVICE.py", "cold_reopen_and_read_world_material"),
        ("PYAT_N9_N10W_WORLD_SERVICE.py", "serve_qualified_noncanary_n10e_slice"),
        ("PYAT_N9_N10W_WORLD_SERVICE.py", "join_and_persist_n10w_service_decision"),
        ("PYAT_N9_N10W_WORLD_SERVICE.py", "export_public_seam_offer_any_kind"),
        ("PYAT_N9_N10W_WORLD_SERVICE.py", "reopen_and_audit_17_key_decision_envelope"),
    )
    missing = [pair for pair in expected_live_calls if pair not in called_funcs]
    _must(not missing, f"Missing live call-graph edges (Rule 4 violation): {missing}")

    # Zero forbidden organism or test-only modules loaded
    for m_name in list(sys.modules):
        _must(not m_name.startswith("um_sorok_organism"), f"forbidden {m_name} loaded")
        _must(m_name != "temporal_method_candidate", "forbidden temporal_method_candidate loaded")
        _must(m_name != "authored_world_handoff", "closed-actor authored_world_handoff loaded")

    # If Plan R10 bundle is mounted via C3_PLAN_BUNDLE_DIR, cross-check r10_order10_r20_pins!
    plan_dir_env = os.environ.get("C3_PLAN_BUNDLE_DIR")
    if plan_dir_env and (Path(plan_dir_env) / "plan.json").is_file():
        pdoc = json.loads((Path(plan_dir_env) / "plan.json").read_text(encoding="utf-8"))
        r10p = pdoc.get("metadata", {}).get("r10_order10_r20_pins")
        if r10p is not None:
            _must(r10p["order10_r20_executed_tasks_7"] == ["T49", "T50", "T51", "T52", "T53", "T54", "T55"], "r10 7 tasks")
            _must(len(r10p["cumulative_completed_tasks_52_of_75"]) == 52, "r10 52 cumulative tasks")
            _must(len(r10p["certified_clean_waves_15"]) == 15 and "SRC03" in r10p["certified_clean_waves_15"], "r10 15 clean waves with SRC03")
            _must(r10p["order10_r20_reconfigured_owner_modules_16"] == list(ORDER10_RECONFIGURED_16), "r10 16 modules")
            exp_m = os.environ.get("C3_EXPECTED_CANDIDATE_MERKLE")
            if exp_m:
                _must(r10p["order10_r20_candidate_merkle_sha256"] == exp_m, "r10 merkle sync")
