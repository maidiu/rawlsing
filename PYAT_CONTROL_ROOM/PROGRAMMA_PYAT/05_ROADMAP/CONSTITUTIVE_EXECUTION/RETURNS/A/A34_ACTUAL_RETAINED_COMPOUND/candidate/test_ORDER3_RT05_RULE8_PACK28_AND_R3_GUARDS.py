"""Order 3 Verification Court: RT05/Golddust Rebase, 00A R2 Rule #8, Pack #28 R4, & R3 36-Panel Structural Guards."""
from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import zipfile

import pytest

from PYAT_CROSSWAVE_FIELD_HISTORY import (
    EXTERNAL_STRUCTURAL_ESTATE_36,
    PANEL36_STAPLE_INDICATORS,
    CrossWaveFieldHistoryError,
    Rule8ArticulationHoldError,
    ScalarHegemonyBanError,
    evaluate_e117_seven_dimensions,
    load_guarded_structural_panel_rows,
    resolve_harmonizer_axis_links,
)
from PYAT_OD_HARMONIZER_COMPILER import (
    PACK28_HEGEMONY_NODES,
    R4_LEDGER_DIMENSIONS,
    AxisEffectiveODSpec,
    HarmonizerMembership,
    Rule8SemanticViolationError,
    compile_qualified_axis,
    load_harmonizer_authority,
)
from PYAT_R13_COUNTRY_ADAPTER import held_preparation_identity
from rawlsing_next import _pre553_country_preparation as prep
from rawlsing_next.pre553_empirical_objects import ExactRef, semantic_hash


WORKSPACE = Path("/working_dir/c_dfa7dcc2e0f37213")
DL_ROOT = WORKSPACE / "downloads"
EXT_ROOT = WORKSPACE / "external_structural_estate"


def _qref(name: str) -> ExactRef:
    h = semantic_hash({"q": name})
    return ExactRef("QUESTION_NATIVE", f"urn:rawlsing:test:{name}:{h}", h)


def _dummy_spec(source_id: str, survey: str, field_name: str, memberships=(), *, is_nominal_menu=False, off_scale=()) -> AxisEffectiveODSpec:
    state_map = {"1": "SUBSTANTIVE_RESPONSE", "2": "SUBSTANTIVE_RESPONSE", "3": "SUBSTANTIVE_RESPONSE", "4": "SUBSTANTIVE_RESPONSE"}
    labels = {"1": "Opt1", "2": "Opt2", "3": "Opt3", "4": "Opt4"}
    for c in off_scale:
        state_map[str(c)] = "SUBSTANTIVE_RESPONSE"
        labels[str(c)] = f"OffScale_{c}"
    return AxisEffectiveODSpec(
        source_id=source_id,
        survey=survey,
        documentary_edition="R157",
        field_name=field_name,
        question_id=field_name,
        native_question_ref=_qref(f"{survey}:{field_name}"),
        question_text=f"{survey} {field_name}",
        response_state_by_code=state_map,
        label_by_code=labels,
        substantive_codes=tuple(sorted(state_map.keys())),
        special_codes=(),
        effective_od_field_sha256="a" * 64,
        authenticated_state_map_sha256="b" * 64,
        d_record_slot_pin_sha256="c" * 64,
        harmonizer_memberships=tuple(memberships),
        off_scale_substantive_codes=tuple(str(x) for x in off_scale),
        is_nominal_menu=is_nominal_menu,
    )


def test_order3_rt05_abi_and_r13_adapter_pin_guards():
    assert prep.MAX_COMPRESSED == 512 * 1024**2
    assert prep.LEGACY_MAX_COMPRESSED == 128 * 1024**2
    rt05_1476_abi = "2f8a1130d62bb0c0567952a17778b60d9fa6ee1e936166faef1cf232b66aaa05"
    pre_rt05_1476_abi = "855509410f9b20bdcc9d0b1f621086426e1671dc6fadb996649e485d0522ad85"
    a124_legacy_abi = "be0fcb10ff9585dd0cf202cee1d2cc3011d33f0ff1fc3319cb388a7a655c9a5d"

    p_large_rt05 = prep.CountryPreparationPin("a" * 64, 180 * 1024**2, "fk", "ri", rt05_1476_abi)
    assert prep._pin_abi_valid(p_large_rt05) is True
    assert prep._pin_abi_valid(replace(p_large_rt05, owner_abi=pre_rt05_1476_abi)) is False
    assert prep._pin_abi_valid(replace(p_large_rt05, owner_abi=a124_legacy_abi)) is False
    assert prep._pin_abi_valid(replace(p_large_rt05, artifact_bytes=40 * 1024**2, owner_abi=pre_rt05_1476_abi)) is True
    assert prep._pin_abi_valid(replace(p_large_rt05, artifact_bytes=40 * 1024**2, owner_abi=a124_legacy_abi)) is True


def test_order3_pack28_r4_pack29_rule8_and_bridge_discriminator_holds(tmp_path: Path):
    with zipfile.ZipFile(DL_ROOT / "HARMONIZER_A_HEGEMONY_IMPERIAL_GRAVITY_R4.zip") as z28:
        d28 = tmp_path / "pack28_r4.json"
        l28 = tmp_path / "ledger_r4.json"
        d28.write_bytes(z28.read("PACK28_HEGEMONY_IMPERIAL_GRAVITY_R4_DELTA.json"))
        l28.write_bytes(z28.read("INSTRUMENT_SCOPE_AND_FRAME_LEDGER_R4.json"))
    with zipfile.ZipFile(DL_ROOT / "HARMONIZER_AMERICAS_PHASE1_PACK29_H3_H4_RULE8_CANDIDATE_R1.zip") as z29:
        d29 = tmp_path / "pack29_r1.json"
        d29.write_bytes(z29.read("PACK29_AMERICAS_PHASE1_H3_H4_R1_DELTA.json"))

    bundle = load_harmonizer_authority([d28, d29], ledger_path=l28, enforce_rule8=True, require_bridge_comparisons=True)
    assert len(bundle.memberships) >= 1270
    assert set(bundle.ledger_summary["constitutive_pack28_nodes"]) == set(PACK28_HEGEMONY_NODES)
    assert len(R4_LEDGER_DIMENSIONS) == 6

    # Gate 8B & superseded node & contextual force & Welzel composite negative checks
    bad_cases = [
        {"changes": [{"table": "nodes", "after": {"id": "sovereignty_autonomy_commitment", "kind": "issue"}}]},
        {"changes": [{"table": "memberships", "after": {"var_id": "GSS2016@sha:givinffor", "node_id": "imperial_bloc_alignment", "force": "direct", "reason": "bad"}}]},
        {"changes": [{"table": "memberships", "after": {"var_id": "WVS7@sha:SACSECVAL", "node_id": "cultural_metropole_gravity", "force": "direct", "reason": "bad"}}]},
        {"changes": [{"table": "memberships", "after": {"var_id": "WVS7@sha:Q1", "node_id": "cultural_metropole_gravity", "force": "contextual", "reason": "bad"}}]},
        {"changes": [{"table": "node_edges", "after": {"src": "pol_rights_norm", "dst": "imperial_bloc_alignment", "kind": "narrower_issue"}}]},
    ]
    for idx, payload in enumerate(bad_cases):
        bp = tmp_path / f"bad_{idx}.json"
        bp.write_text(json.dumps(payload), encoding="utf-8")
        with pytest.raises(Rule8SemanticViolationError):
            load_harmonizer_authority([bp], enforce_rule8=True)

    # Nominal menu guard & off-scale midpoint exclusion
    menu_spec = _dummy_spec("SRC22", "GSS2016", "gvinflu1")
    with pytest.raises(Rule8SemanticViolationError, match="NOMINAL_MENU_REQUIRES_EXPLICIT_CODE_SELECTION"):
        compile_qualified_axis(menu_spec)
    assert compile_qualified_axis(menu_spec, positive_codes=[1]).name == "gvinflu1"

    syr_spec = _dummy_spec("SRC36", "ArabBar9", "Q273C_SYR", off_scale=("97",))
    qual_syr = compile_qualified_axis(syr_spec)
    assert "97" in syr_spec.substantive_codes
    assert "97" not in qual_syr.reading.positive

    # Cross-wave possible_bridge hold vs discriminated release
    m_left = bundle.memberships_by_key["gss2016:givinffor"]
    m_right = bundle.memberships_by_key["arabbar1:q612"]
    s_left = _dummy_spec("SRC22", "GSS2016", "givinffor", [m for m in m_left if m.node_id in PACK28_HEGEMONY_NODES])
    s_right = _dummy_spec("SRC04", "ArabBar1", "q612", [m for m in m_right if m.node_id in PACK28_HEGEMONY_NODES])
    # Pair sharing imperial_bloc_alignment as possible_bridge must hold by default!
    m_r_imp = [HarmonizerMembership("ArabBar1@x:q6031", "ArabBar1", "x", "q6031", "imperial_bloc_alignment", "possible_bridge", "A", "bridge", "m1")]
    s_r_imp = _dummy_spec("SRC04", "ArabBar1", "q6031", m_r_imp)
    with pytest.raises(Rule8ArticulationHoldError):
        resolve_harmonizer_axis_links([s_left], [s_r_imp], harmonizer_bundle=bundle)
    released = resolve_harmonizer_axis_links(
        [s_left],
        [s_r_imp],
        harmonizer_bundle=bundle,
        allow_possible_bridge_with_discriminator=True,
    )
    assert len(released) == 1 and "RULE8_DISCRIMINATED_POSSIBLE_BRIDGE" in released[0].warrant


def test_order3_r3_36_panel_guards_and_e117_scalar_ban():
    assert len(EXTERNAL_STRUCTURAL_ESTATE_36) == 36
    assert len(PANEL36_STAPLE_INDICATORS) == 12

    p36 = load_guarded_structural_panel_rows(EXT_ROOT, 36)
    assert p36["blocked_blank_iso3_rows"] == 1786
    assert p36["matched_row_count"] == 101396 - 1786

    p33 = load_guarded_structural_panel_rows(EXT_ROOT, 33, iso3="LBN", max_returned_rows=5)
    assert p33["scale_status"] == "SCALE_UNRESOLVED__PRESERVE_UNIT_MULT_METADATA"
    assert p33["matched_row_count"] > 0

    with pytest.raises(CrossWaveFieldHistoryError, match="GSDB_NON_ADDITIVE_EPISODE_GUARD"):
        load_guarded_structural_panel_rows(EXT_ROOT, 24, attempt_additive_case_sum=True)

    rep = evaluate_e117_seven_dimensions({"prevalence": {"status": "OBSERVED", "n": 1342}})
    assert rep["resolved_count"] == 1 and rep["unresolved_count"] == 6
    assert rep["scalar_hegemony_score"] is None
    with pytest.raises(ScalarHegemonyBanError):
        evaluate_e117_seven_dimensions({}, requested_scalar_score=True)
    with pytest.raises(ScalarHegemonyBanError):
        evaluate_e117_seven_dimensions({}, requested_authority_claims=("HEGEMONY",))
