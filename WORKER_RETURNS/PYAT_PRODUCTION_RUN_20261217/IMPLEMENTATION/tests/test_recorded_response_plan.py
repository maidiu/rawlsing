"""Pure regression tests for SRC04 R13 recorded-response plan helpers.

No original source bytes, respondent values or private outputs are used.
"""
from __future__ import annotations

import importlib.util
import os
import pathlib
import sys
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[1]
R13 = pathlib.Path(os.environ.get(
    "PYAT_R13_WORKTREE",
    "/var/folders/78/60jhm3cd26vfr4mp4kvwk2840000gn/T/opencode/pyat_r13_wt"))
for p in (str(R13), str(ROOT / "operator")):
    if p not in sys.path:
        sys.path.insert(0, p)

spec = importlib.util.spec_from_file_location("recorded_response_q103", ROOT / "operator/recorded_response_q103.py")
rr = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = rr
spec.loader.exec_module(rr)

from rawlsing_next.pre553_empirical_objects import AuthorityRef, AuthoritySnapshot, ExactRef, semantic_hash


def _sha(seed: str) -> str:
    return semantic_hash({"fixture": seed})


def _ref(kind: str, seed: str) -> ExactRef:
    h = _sha(seed)
    return ExactRef(kind, f"urn:rawlsing:test:fixture:{seed}:sha256:{h}", h)


def _plan_kwargs():
    decision = _ref("PRINCIPAL_DECISION", "principal-decision")
    q = _ref("NATIVE_QUESTION", "q103")
    u = _ref("EmpiricalUniverse@1.0.0", "universe")
    release = _ref("C11LogicalRelease", "release")
    replay = _ref("C11Internal:ReplayManifest", "replay")
    allowed = ("1", "2", "3", "4", "97", "98", "99")
    interp = {
        "1": ("SUBSTANTIVE_RESPONSE", "Very Good"), "2": ("SUBSTANTIVE_RESPONSE", "Good"),
        "3": ("SUBSTANTIVE_RESPONSE", "Bad"), "4": ("SUBSTANTIVE_RESPONSE", "Very Bad"),
        "97": ("SOURCE_SPECIFIC_SPECIAL", "Not clear"), "98": ("DK", "Don't know"),
        "99": ("REFUSAL", "Decline"),
    }
    return dict(
        question_id="q103", native_question_ref=q, universe_ref=u,
        source_sha256="a" * 64, release_ref=release, replay_ref=replay,
        allowed_raw_codes=allowed, interpretation=interp,
        principal_decision_ref=decision,
        historical_interpretation_sha256="b" * 64, country=8,
        release_identity={"release": release.as_dict(), "replay": replay.as_dict()},
    )


def test_scalar_topology_translation_is_narrow():
    translated = rr._translate_scalar_topology({"kind": "SCALAR", "index": 0})
    assert translated == {"kind": "SCALAR_SINGULAR", "index": 0}
    for bad in ({"kind": "SCALAR", "index": 1}, {"kind": "SCALAR", "index": 0, "extra": 1},
                {"kind": "ORDERED_SEQUENCE", "index": 0}):
        if bad.get("kind") == "SCALAR":
            try:
                rr._translate_scalar_topology(bad)
                raise AssertionError("bad scalar topology accepted")
            except rr.RecordedPlanError:
                pass
        else:
            assert rr._translate_scalar_topology(bad) == bad


def test_raw_wrapper_decodes_exact_codes_only():
    def wrapped(v):
        return {"$raw_physical_value": {"schema": "x", "codec": "y", "token": rr.CODEC.encode(v)}}
    assert rr._unwrap_raw(wrapped(3.0)) == 3
    assert rr._unwrap_raw(wrapped(97)) == 97
    assert rr._unwrap_raw(wrapped(None)) is None
    assert rr._unwrap_raw(wrapped(98.0)) == 98


def test_plan_material_is_stable_and_conditioned_plan_is_distinct():
    a, auths = rr.build_plan_material(**_plan_kwargs())
    b, _ = rr.build_plan_material(**_plan_kwargs())
    assert a == b
    assert a["schema"] == "SRC04_R13_RECORDED_RESPONSE_PLAN@1"
    assert a["workload_kind"] == "UNARY_RECORDED_RESPONSE"
    assert a["allowed_raw_codes"] == ["1", "2", "3", "4", "97", "98", "99"]
    assert a["condition_raw_codes"] is None
    assert a["policy"] == "RECORDED_MEMBERSHIP__UNKNOWN_ROUTING_NOT_ELIGIBILITY__PHYSICAL_MISSING_SEPARATE"
    assert "UNKNOWN_ROUTING_IS_NOT_ELIGIBILITY" in a["policy"] or "UNKNOWN_ROUTING" in str(a)
    assert set(auths) >= {"source", "routing", "query", "plan_ref"}
    assert auths["plan_ref"].content_hash == a["plan_sha256"]

    kw = _plan_kwargs()
    kw["condition_raw_codes"] = ("1", "2")
    c, _ = rr.build_plan_material(**kw)
    assert c["workload_kind"] == "CONDITIONAL_RECORDED_RESPONSE_SUBSET_ONLY"
    assert c["condition_raw_codes"] == ["1", "2"]
    assert c["plan_sha256"] != a["plan_sha256"]
    assert "CONDITIONAL-SUBSET" in c["operation"]


def test_condition_subset_must_be_nonempty_and_allowed():
    kw = _plan_kwargs()
    kw["condition_raw_codes"] = ("1", "999")
    try:
        rr.build_plan_material(**kw)
        raise AssertionError("unknown code accepted")
    except rr.RecordedPlanError:
        pass
    kw["condition_raw_codes"] = ()
    try:
        rr.build_plan_material(**kw)
        raise AssertionError("empty subset accepted")
    except rr.RecordedPlanError:
        pass


def _defer_snapshot():
    return AuthoritySnapshot(
        typed_state="DEFER", authority_snapshot_refs=(), dependency_refs=(),
        producer_replay_locator_or_reference_root=_ref("REPLAY_PROTOCOL", "defer-replay"),
        authority_id="FIXTURE-DEFER", authority_version="1.0.0",
        authority_content_hash=_sha("defer-content"), authority_kind="SOURCE_SEMANTICS_TOPOLOGY",
        decision_state="DEFER", governed_operations=("FIXTURE-OP",),
        governed_object_families=("RespondentEvent@1.0.0",),
        scope_envelope={"source_universe_refs": [_ref("EmpiricalUniverse@1.0.0", "u").as_dict()]},
        effective_time_or_interval="FIXTURE", parent_authority_refs=(),
        negative_limit_refs=(), supersession_refs=(),
        interpretation_semantics_fingerprint=_sha("defer-fingerprint"),
        replay_protocol_ref=_ref("REPLAY_PROTOCOL", "defer-replay"),
    )


def test_positive_projection_overlay_preserves_ref_and_requires_decision():
    principal = _ref("PRINCIPAL_DECISION", "p")
    snapshot = _defer_snapshot()
    overlay = rr.positive_projection_overlay(snapshot, principal_decision_ref=principal)
    assert overlay.typed_state == "ALLOW" and overlay.decision_state == "ALLOW"
    assert overlay.authority_ref == snapshot.authority_ref
    assert principal in overlay.dependency_refs
    assert overlay.content_hash != snapshot.content_hash


def test_query_and_predicate_build_for_unary_and_conditioned_plan():
    kw = _plan_kwargs()
    plan, auths = rr.build_plan_material(**kw)
    respondents = {
        "r1": SimpleNamespace(ref=_ref("RespondentIdentity", "r1")),
        "r2": SimpleNamespace(ref=_ref("RespondentIdentity", "r2")),
    }
    pred, query, grain = rr.build_q103_query_and_predicate(
        plan=plan, authorities=auths, universe_ref=kw["universe_ref"],
        question_ref=kw["native_question_ref"], respondents=respondents,
        principal_decision_ref=kw["principal_decision_ref"])
    assert pred.typed_state == "PREDICATE_RESOLVED_AUTHORIZED"
    from rawlsing_next.pre553_empirical_objects import exact_ref
    assert exact_ref(query.condition_predicate_ref) == pred.ref
    assert grain["recorded_response_plan"]["plan_sha256"] == plan["plan_sha256"]
    assert grain["query_operation"] == plan["operation"]
    assert query.requested_output_grain["risk_set_type"] == "CUSTOM_GOVERNED_RISK_SET"

    kw2 = _plan_kwargs()
    kw2["condition_raw_codes"] = ("1", "2")
    plan2, auths2 = rr.build_plan_material(**kw2)
    pred2, query2, grain2 = rr.build_q103_query_and_predicate(
        plan=plan2, authorities=auths2, universe_ref=kw2["universe_ref"],
        question_ref=kw2["native_question_ref"], respondents=respondents,
        principal_decision_ref=kw2["principal_decision_ref"])
    assert pred2.ref != pred.ref
    assert grain2["recorded_response_plan"]["condition_raw_codes"] == ["1", "2"]
