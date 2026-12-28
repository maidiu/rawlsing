from __future__ import annotations

import copy
import csv
import hashlib
import json
from pathlib import Path

import pytest

from rawlsing_next.pre553_physical_decoder import classify_physical_value
from rawlsing_next.pre553_r157_projection_adapter import (
    canonical_config_hash,
    load_source_config,
    validate_source_config,
)
from rawlsing_next.pre553_source_backed_c11_facade import physical_value_binding_key
from rawlsing_next.pre553_source_mapping_metadata import (
    SourceMappingMetadataError,
    compile_source_mapping_successor,
    serialize_source_config,
)
from rawlsing_next.tests.test_pyat940_s1b_support import make_config
from tools.compile_source_mapping_successor import main as compile_main


SOURCE_SHA = "a" * 64
CODEBOOK_SHA = "c" * 64
OTHER_CODEBOOK_SHA = "d" * 64
RANGE_DECLARATION = {"kind": "range", "lo": -5.0, "hi": -1.0}


def _label_json(labels: dict[float, str]) -> str:
    return json.dumps({str(raw): label for raw, label in labels.items()})


def _values_json(values: list[float]) -> str:
    return json.dumps(values)


def _row(
    *,
    labels: dict[float, str] | None = None,
    kind: str = "none",
    values: list[float] | None = None,
    dispositions: dict[float, str] | None = None,
    csv_only: list[dict[str, object]] | None = None,
    source_issues: list[dict[str, object]] | None = None,
    var_name: str = "q101",
) -> dict[str, str]:
    raw_type = {
        "none": 0,
        "discrete": 1,
        "inclusive_range": -2,
        "inclusive_range_plus_discrete": -3,
    }[kind]
    declaration_values = list(values or [])
    return {
        "source": "World Values Survey",
        "wave": "Wave 7",
        "var_name": var_name,
        "native_value_labels_json": _label_json(labels or {}),
        "native_missing_kind": kind,
        "native_missing_values_json": _values_json(declaration_values),
        "native_missing_declarations_json": json.dumps({
            "raw_type": raw_type,
            "kind": kind,
            "values": declaration_values,
        }),
        "special_state_dispositions_json": json.dumps({
            str(raw): disposition for raw, disposition in (dispositions or {}).items()
        }),
        "csv_only_labels_json": json.dumps(csv_only or []),
        "native_source_issues_json": json.dumps(source_issues or []),
    }


def _config(
    values: tuple[float | None, ...],
    labels: dict[float, str],
    *,
    response_states: dict[float, str] | None = None,
) -> dict[str, object]:
    document = make_config(
        source_format="SAV",
        active_source_sha256=SOURCE_SHA,
        row_count=len(values),
        original=True,
        values=values,
        response_state_overrides={
            str(raw): state for raw, state in (response_states or {}).items()
        },
    )
    document = copy.deepcopy(document)
    document["physical_slots"][0]["value_labels"] = {
        str(raw): label for raw, label in labels.items()
    }
    return document


def _compile(
    document: dict[str, object],
    rows: list[dict[str, str]],
    **overrides: object,
):
    options = {
        "codebook_sha256": CODEBOOK_SHA,
        "expected_source_id": "SRC09",
        "expected_source_sha256": SOURCE_SHA,
    }
    options.update(overrides)
    return compile_source_mapping_successor(document, rows, **options)


def _document_values(document: dict[str, object]) -> dict[float, dict[str, object]]:
    return {
        float(value["raw_value"]): value
        for value in document["response_slots"][0]["values"]
        if value["raw_value"] is not None
    }


def _by_raw(result) -> dict[float, dict[str, object]]:
    return _document_values(result.document)


def _expect_refusal(document, rows, code: str, **overrides: object) -> None:
    with pytest.raises(SourceMappingMetadataError, match=code):
        _compile(document, rows, **overrides)


def test_declared_native_user_missing_range_binds_exact_decoder_state_and_declaration():
    labels = {
        -5.0: "Missing; Unknown",
        -2.0: "No answer",
        -1.0: "Don't know",
        0.0: "No children",
        1.0: "One child",
        2.0: "Two children",
    }
    document = _config(
        (0.0, 1.0, 2.0, -5.0, -2.0, -1.0, None),
        labels,
        response_states={-5.0: "MISSING", -2.0: "MISSING", -1.0: "DK"},
    )
    row = _row(
        labels=labels,
        kind="inclusive_range",
        values=[-5.0, -1.0],
        dispositions={
            -5.0: "NATIVE_USER_MISSING",
            -2.0: "NATIVE_USER_MISSING",
            -1.0: "NATIVE_USER_MISSING",
        },
    )
    result = _compile(document, [row])
    validate_source_config(result.document)
    values = _by_raw(result)
    declarations = (RANGE_DECLARATION,)
    for raw in (-5.0, -4.0, -3.0, -2.0, -1.0):
        value = values[raw]
        state, declaration = classify_physical_value(raw, declarations)
        assert value["missing_state"] == state.value
        assert value["source_missing_declaration"] == declaration
        assert physical_value_binding_key(
            raw, value["missing_state"], value["source_missing_declaration"],
        ) == physical_value_binding_key(raw, state, declaration)
    assert values[-5.0]["response_state"] == "MISSING"
    assert values[-4.0]["response_state"] == "MISSING"
    assert values[-3.0]["response_state"] == "MISSING"
    assert values[-2.0]["response_state"] == "MISSING"
    assert values[-1.0]["response_state"] == "DK"
    assert values[0.0]["missing_state"] == "OBSERVED_STORAGE_VALUE"
    assert values[0.0]["source_missing_declaration"] is None
    assert values[0.0]["response_state"] == "SUBSTANTIVE_RESPONSE"
    assert values[1.0]["response_state"] == "SUBSTANTIVE_RESPONSE"
    assert any(value["raw_value"] is None and value["missing_state"] == "SYSTEM_MISSING"
               for value in result.document["response_slots"][0]["values"])
    assert result.document["physical_slots"][0]["missing_declarations"] == [
        RANGE_DECLARATION,
    ]


def test_declared_native_user_missing_point_binds_no_answer_distinctly():
    labels = {-5.0: "Missing; Unknown", -2.0: "No answer", 0.0: "Zero", 1.0: "One"}
    document = _config(
        (0.0, 1.0, -2.0, None),
        labels,
        response_states={-2.0: "MISSING"},
    )
    row = _row(
        labels=labels,
        kind="discrete",
        values=[-5.0],
        dispositions={-5.0: "NATIVE_USER_MISSING"},
    )
    result = _compile(document, [row])
    validate_source_config(result.document)
    values = _by_raw(result)
    assert values[-5.0]["missing_state"] == "FORMAT_USER_MISSING_VALUE"
    assert values[-5.0]["source_missing_declaration"] == {"kind": "discrete", "value": -5.0}
    assert values[-2.0]["missing_state"] == "OBSERVED_STORAGE_VALUE"
    assert values[-2.0]["source_missing_declaration"] is None
    assert values[-2.0]["response_state"] == "MISSING"
    assert values[0.0]["missing_state"] == "OBSERVED_STORAGE_VALUE"
    assert values[0.0]["response_state"] == "SUBSTANTIVE_RESPONSE"


def test_declared_range_plus_discrete_keeps_both_exact_shapes():
    labels = {-5.0: "Missing; Unknown", -1.0: "Don't know", 9.0: "Other missing"}
    document = _config(
        (0.0, 9.0, -1.0, -5.0, None),
        labels,
        response_states={-5.0: "MISSING", -1.0: "DK", 9.0: "MISSING"},
    )
    row = _row(
        labels=labels,
        kind="inclusive_range_plus_discrete",
        values=[-5.0, -1.0, 9.0],
        dispositions={
            -5.0: "NATIVE_USER_MISSING",
            -1.0: "NATIVE_USER_MISSING",
            9.0: "NATIVE_USER_MISSING",
        },
    )
    result = _compile(document, [row])
    declare = _by_raw(result)
    assert declare[-3.0]["missing_state"] == "FORMAT_USER_MISSING_RANGE"
    assert declare[-3.0]["source_missing_declaration"] == RANGE_DECLARATION
    assert declare[9.0]["missing_state"] == "FORMAT_USER_MISSING_VALUE"
    assert declare[9.0]["source_missing_declaration"] == {"kind": "discrete", "value": 9.0}
    assert declare[0.0]["missing_state"] == "OBSERVED_STORAGE_VALUE"


def test_declared_label_text_is_validated_and_preserved_without_state_invention():
    labels = {0.0: "Zero answer", 1.0: "One answer"}
    document = _config((0.0, 1.0, None), labels)
    codebook_labels = {0.0: "Zero answer ", 1.0: "One answer"}
    row = _row(labels=codebook_labels, kind="none")
    result = _compile(document, [row])
    values = _by_raw(result)
    assert values[0.0]["missing_state"] == "OBSERVED_STORAGE_VALUE"
    assert values[0.0]["source_missing_declaration"] is None
    assert values[0.0]["response_state"] == "SUBSTANTIVE_RESPONSE"
    assert values[1.0]["response_state"] == "SUBSTANTIVE_RESPONSE"
    assert result.document["physical_slots"][0]["value_labels"] == document["physical_slots"][0]["value_labels"]
    assert result.derivation["slots"][0]["declared_values_added"] == []


def test_genuinely_unlabelled_raw_values_and_false_minus_999_inference_stay_unresolved():
    labels = {0.0: "No children", 1.0: "One child"}
    document = _config(
        (0.0, 1.0, 7.0, -999.0, None),
        labels,
        response_states={7.0: "INVALID_UNRESOLVED", -999.0: "INVALID_UNRESOLVED"},
    )
    row = _row(
        labels=labels,
        kind="none",
        csv_only=[{
            "var_name": "q101",
            "code": "-999",
            "csv_label": "Missing; Not available",
            "native_user_missing": False,
            "disposition": "CSV_ONLY_LABEL__NOT_NATIVE_USER_MISSING__HELD",
        }],
    )
    result = _compile(document, [row])
    values = _by_raw(result)
    assert values[7.0]["missing_state"] == "OBSERVED_STORAGE_VALUE"
    assert values[7.0]["source_missing_declaration"] is None
    assert values[7.0]["response_state"] == "INVALID_UNRESOLVED"
    assert values[-999.0]["missing_state"] == "OBSERVED_STORAGE_VALUE"
    assert values[-999.0]["source_missing_declaration"] is None
    assert values[-999.0]["response_state"] == "INVALID_UNRESOLVED"
    assert 7.0 not in result.derivation["slots"][0]["declared_values_added"]
    assert -999.0 not in result.derivation["slots"][0]["declared_values_added"]
    assert values[0.0]["response_state"] == "SUBSTANTIVE_RESPONSE"


def test_held_source_literal_and_declaration_disagreement_withhold_semantic_state():
    labels = {
        -5.0: "Other missing; Multiple answers Mail (EVS)",
        -4.0: "Not asked",
        -3.0: "INAP; Father does not live in country",
        -2.0: "No answer",
        -1.0: "Don't -9:-2",
        0.0: "No",
        1.0: "Yes",
    }
    document = _config(
        (0.0, 1.0, -5.0, -4.0, -3.0, -2.0, -1.0, None),
        labels,
        response_states={
            -5.0: "MISSING", -4.0: "NOT_ASKED", -3.0: "INAPPLICABLE",
            -2.0: "MISSING", -1.0: "DK",
        },
    )
    row = _row(
        labels=labels,
        kind="inclusive_range",
        values=[-5.0, -1.0],
        dispositions={raw: "NATIVE_USER_MISSING"
                      for raw in (-5.0, -4.0, -3.0, -2.0, -1.0)},
        source_issues=[
            {
                "var_name": "q101", "code": "-1", "label": "Don't -9:-2",
                "reason": "SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD",
            },
            {
                "var_name": "q101", "code": "-3",
                "label": "INAP; Father does not live in country",
                "reason": "NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD",
            },
        ],
    )
    result = _compile(document, [row])
    validate_source_config(result.document)
    values = _by_raw(result)
    for raw in (-1.0, -3.0):
        value = values[raw]
        assert value["missing_state"] == "FORMAT_USER_MISSING_RANGE"
        assert value["source_missing_declaration"] == RANGE_DECLARATION
        assert value["response_state"] == "INVALID_UNRESOLVED"
        assert value["canonical_value"] is None
        assert value["transform_authority_ref"] is None
    assert values[-4.0]["response_state"] == "NOT_ASKED"
    assert values[-2.0]["response_state"] == "MISSING"
    assert values[-5.0]["response_state"] == "MISSING"
    holds = result.derivation["slots"][0]["semantic_state_holds"]
    assert {(item["raw_value"], item["source_issue_reason"]) for item in holds} == {
        (-1.0, "SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD"),
        (-3.0, "NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD"),
    }
    assert result.derivation["totals"]["semantic_states_withheld"] == 2
    assert result.derivation["totals"]["source_issues_consumed"] == 2


def test_exact_inap_label_supports_inapplicable_without_numeric_convention():
    labels = {-5.0: "Missing", -3.0: "INAP; No spouse", 0.0: "Zero"}
    document = _config(
        (0.0, -5.0, -3.0, None),
        labels,
        response_states={-5.0: "MISSING", -3.0: "MISSING"},
    )
    row = _row(
        labels=labels,
        kind="inclusive_range",
        values=[-5.0, -1.0],
        dispositions={-5.0: "NATIVE_USER_MISSING", -3.0: "NATIVE_USER_MISSING"},
    )
    result = _compile(document, [row])
    values = _by_raw(result)
    assert values[-3.0]["missing_state"] == "FORMAT_USER_MISSING_RANGE"
    assert values[-3.0]["response_state"] == "INAPPLICABLE"
    assert values[-5.0]["response_state"] == "MISSING"


def test_observed_native_label_special_holds_are_not_promoted_to_missing_states():
    labels = {-99.0: "Missing", -4.0: "Not asked", 0.0: "Low", 1.0: "High"}
    document = _config(
        (0.0, 1.0, -99.0, -4.0, None),
        labels,
        response_states={-99.0: "MISSING", -4.0: "NOT_ASKED"},
    )
    row = _row(
        labels=labels,
        kind="none",
        dispositions={
            -99.0: "NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD",
            -4.0: "NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD",
        },
        source_issues=[
            {
                "var_name": "q101", "code": "-99", "label": "Missing",
                "reason": "NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD",
            },
            {
                "var_name": "q101", "code": "-4", "label": "Not asked",
                "reason": "NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD",
            },
        ],
    )
    result = _compile(document, [row])
    validate_source_config(result.document)
    values = _by_raw(result)
    for raw in (-99.0, -4.0):
        value = values[raw]
        assert value["missing_state"] == "OBSERVED_STORAGE_VALUE"
        assert value["source_missing_declaration"] is None
        assert value["response_state"] == "INVALID_UNRESOLVED"
        assert value["canonical_value"] is None
        assert value["transform_authority_ref"] is None
    assert values[0.0]["response_state"] == "SUBSTANTIVE_RESPONSE"
    assert values[1.0]["response_state"] == "SUBSTANTIVE_RESPONSE"


def test_unlabelled_observed_numeric_convention_states_are_withheld_exactly():
    labels = {
        -5.0: "Missing",
        -2.0: "Obedience/Religious Faith",
        -1.0: "-1",
        0.0: "0",
        1.0: "1",
        2.0: "Determination, perseverance/Independence",
    }
    document = _config(
        (0.0, 1.0, 2.0, -5.0, -2.0, -1.0, None),
        labels,
        response_states={-5.0: "MISSING", -2.0: "MISSING", -1.0: "DK"},
    )
    row = _row(
        labels=labels,
        kind="discrete",
        values=[-5.0],
        dispositions={-5.0: "NATIVE_USER_MISSING"},
    )
    result = _compile(document, [row])
    validate_source_config(result.document)
    values = _by_raw(result)
    assert values[-5.0]["missing_state"] == "FORMAT_USER_MISSING_VALUE"
    assert values[-5.0]["response_state"] == "MISSING"
    for raw in (-2.0, -1.0):
        value = values[raw]
        assert value["missing_state"] == "OBSERVED_STORAGE_VALUE"
        assert value["source_missing_declaration"] is None
        assert value["response_state"] == "INVALID_UNRESOLVED"
        assert value["canonical_value"] is None
        assert value["transform_authority_ref"] is None
    holds = result.derivation["slots"][0]["semantic_state_holds"]
    assert {item["raw_value"] for item in holds} == {-2.0, -1.0}
    assert {item["source_issue_reason"] for item in holds} == {None}


@pytest.mark.parametrize(
    ("label", "expected_state", "disposition"),
    [
        (None, "INVALID_UNRESOLVED",
         "UNSUPPORTED_OBSERVED_SUBSTANTIVE_NO_NATIVE_LABEL"),
        ("Don't know", "INVALID_UNRESOLVED",
         "UNSUPPORTED_OBSERVED_SUBSTANTIVE_SPECIAL_LABEL"),
        ("Missing", "INVALID_UNRESOLVED",
         "UNSUPPORTED_OBSERVED_SUBSTANTIVE_SPECIAL_LABEL"),
        ("Not asked", "INVALID_UNRESOLVED",
         "UNSUPPORTED_OBSERVED_SUBSTANTIVE_SPECIAL_LABEL"),
        ("A normal answer", "SUBSTANTIVE_RESPONSE", None),
    ],
)
def test_observed_substantive_parent_requires_exact_substantive_label(
    label: str | None, expected_state: str, disposition: str | None,
):
    labels = {0.0: "Zero"}
    if label is not None:
        labels[7.0] = label
    document = _config(
        (7.0, 0.0, None),
        labels,
        response_states={7.0: "SUBSTANTIVE_RESPONSE"},
    )
    row = _row(labels=labels, kind="none")
    result = _compile(document, [row])
    validate_source_config(result.document)
    values = _by_raw(result)
    value = values[7.0]
    assert value["missing_state"] == "OBSERVED_STORAGE_VALUE"
    assert value["response_state"] == expected_state
    if expected_state == "SUBSTANTIVE_RESPONSE":
        assert value["canonical_value"] == "7.0"
        assert value["transform_authority_ref"] is not None
        assert result.derivation["slots"][0]["semantic_state_holds"] == []
    else:
        assert value["canonical_value"] is None
        assert value["transform_authority_ref"] is None
        holds = result.derivation["slots"][0]["semantic_state_holds"]
        assert [(item["raw_value"], item["after_response_state"], item["disposition"])
                for item in holds] == [(7.0, "INVALID_UNRESOLVED", disposition)]
    assert values[0.0]["response_state"] == "SUBSTANTIVE_RESPONSE"


def test_held_declared_missing_precedes_substantive_parent_refusal():
    labels = {-5.0: "Missing", -1.0: "Don't -9:-2", 0.0: "Zero"}
    document = _config(
        (0.0, -1.0, None),
        labels,
        response_states={-1.0: "SUBSTANTIVE_RESPONSE"},
    )
    row = _row(
        labels=labels,
        kind="inclusive_range",
        values=[-5.0, -1.0],
        dispositions={-1.0: "NATIVE_USER_MISSING"},
        source_issues=[{
            "var_name": "q101", "code": "-1", "label": "Don't -9:-2",
            "reason": "SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD",
        }],
    )
    result = _compile(document, [row])
    validate_source_config(result.document)
    value = _by_raw(result)[-1.0]
    assert value["missing_state"] == "FORMAT_USER_MISSING_RANGE"
    assert value["source_missing_declaration"] == RANGE_DECLARATION
    assert value["response_state"] == "INVALID_UNRESOLVED"
    assert value["canonical_value"] is None
    assert value["transform_authority_ref"] is None
    holds = result.derivation["slots"][0]["semantic_state_holds"]
    assert any(
        item["raw_value"] == -1.0
        and item["source_issue_reason"]
        == "SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD"
        and item["after_response_state"] == "INVALID_UNRESOLVED"
        for item in holds
    )


def test_all_physical_slots_receive_exact_codebook_declarations():
    labels = {0.0: "Zero", 1.0: "One"}
    document = _config((0.0, 1.0, None), labels)
    template = copy.deepcopy(document["physical_slots"][1])
    extras = (
        (3, "meta_range", "inclusive_range", [-9.0, -1.0]),
        (4, "meta_discrete", "discrete", [-99.0]),
        (5, "meta_none", "none", []),
    )
    for ordinal, name, _kind, _values in extras:
        slot = copy.deepcopy(template)
        slot.update({
            "ordinal": ordinal,
            "name": name,
            "label": f"Meta {name}",
            "value_labels": {},
            "missing_declarations": None,
            "codebook_mapping": {
                "var_name": name,
                "row_hash": "e" * 64,
                "status": "EXACT",
            },
            "disposition": "HELD_NONRESPONSE_FIXTURE",
        })
        document["physical_slots"].append(slot)
    document["identity"]["source_column_count"] = 5
    document["coverage"]["physical_slots_total"] = 5
    document["coverage"]["physical_slots_included"] = [1, 2, 3, 4, 5]
    document["coverage"]["physical_slots_excluded"] = []
    rows = [
        _row(labels=labels, kind="inclusive_range", values=[-5.0, -1.0]),
        _row(labels={}, kind="discrete", values=[-5.0], var_name="country"),
        _row(labels={}, kind="inclusive_range", values=[-9.0, -1.0],
             var_name="meta_range"),
        _row(labels={}, kind="discrete", values=[-99.0],
             var_name="meta_discrete"),
        _row(labels={}, kind="none", var_name="meta_none"),
    ]
    result = _compile(document, rows)
    validate_source_config(result.document)
    physical = {
        slot["name"]: slot for slot in result.document["physical_slots"]
    }
    assert physical["q101"]["missing_declarations"] == [RANGE_DECLARATION]
    assert physical["country"]["missing_declarations"] == [
        {"kind": "discrete", "value": -5.0},
    ]
    assert physical["meta_range"]["missing_declarations"] == [
        {"kind": "range", "lo": -9.0, "hi": -1.0},
    ]
    assert physical["meta_discrete"]["missing_declarations"] == [
        {"kind": "discrete", "value": -99.0},
    ]
    assert physical["meta_none"]["missing_declarations"] == []
    assert all(slot["missing_declarations"] is not None
               for slot in result.document["physical_slots"])
    assert result.derivation["physical_slots"] == {
        "total": 5,
        "with_native_declarations": 4,
        "declarations_populated": 5,
        "unaccounted": [],
    }
    assert result.derivation["totals"]["physical_slots_total"] == 5
    assert result.derivation["totals"]["physical_slots_with_native_declarations"] == 4
    assert result.derivation["totals"]["physical_slots_declarations_populated"] == 5
    assert result.derivation["totals"]["physical_slots_unaccounted"] == 0
    assert result.document["coordinate_slots"] == document["coordinate_slots"]
    assert result.document["weight_slots"] == document["weight_slots"]
    assert result.document["routing"] == document["routing"]


def test_source_issue_metadata_is_refused_when_contradictory_or_unknown():
    labels = {-5.0: "Missing", -1.0: "Don't know", 0.0: "Zero"}
    document = _config(
        (0.0, -5.0, -1.0, None),
        labels,
        response_states={-5.0: "MISSING", -1.0: "DK"},
    )
    base = _row(
        labels=labels,
        kind="inclusive_range",
        values=[-5.0, -1.0],
        dispositions={-5.0: "NATIVE_USER_MISSING", -1.0: "NATIVE_USER_MISSING"},
        source_issues=[{
            "var_name": "q101", "code": "-1", "label": "Don't know",
            "reason": "SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD",
        }],
    )

    bad = copy.deepcopy(base)
    bad["native_source_issues_json"] = json.dumps([{
        "var_name": "q101", "code": "-1", "label": "Don't know",
        "reason": "UNRECOGNIZED_FUTURE_ISSUE",
    }])
    _expect_refusal(document, [bad], "CODEBOOK_SOURCE_ISSUE_REASON_UNKNOWN")

    bad = copy.deepcopy(base)
    bad["native_source_issues_json"] = json.dumps([{
        "var_name": "q101", "code": "-1", "label": "Different",
        "reason": "SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD",
    }])
    _expect_refusal(document, [bad], "CODEBOOK_SOURCE_ISSUE_LABEL_CONFLICT")

    bad = copy.deepcopy(base)
    bad["native_source_issues_json"] = json.dumps([{
        "var_name": "other", "code": "-1", "label": "Don't know",
        "reason": "SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD",
    }])
    _expect_refusal(document, [bad], "CODEBOOK_SOURCE_ISSUE_VAR_CONFLICT")

    bad = copy.deepcopy(base)
    bad["native_source_issues_json"] = json.dumps([{
        "var_name": "q101", "code": "9", "label": None,
        "reason": "NATIVE_USER_MISSING_WITHOUT_NATIVE_LABEL",
    }])
    _expect_refusal(document, [bad], "CODEBOOK_SOURCE_ISSUE_DECLARATION_CONFLICT")

    bad = copy.deepcopy(base)
    bad["native_source_issues_json"] = json.dumps([
        {
            "var_name": "q101", "code": "-1", "label": "Don't know",
            "reason": "SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD",
        },
        {
            "var_name": "q101", "code": "-1", "label": "Don't know",
            "reason": "SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD",
        },
    ])
    _expect_refusal(document, [bad], "CODEBOOK_SOURCE_ISSUE_DUPLICATE")


def test_exact_native_minus_999_declaration_is_honored_without_numeric_heuristic():
    labels = {-999.0: "No data", 1.0: "One"}
    document = _config(
        (1.0, -999.0, None),
        labels,
        response_states={-999.0: "MISSING"},
    )
    row = _row(
        labels=labels,
        kind="discrete",
        values=[-999.0],
        dispositions={-999.0: "NATIVE_USER_MISSING"},
    )
    result = _compile(document, [row])
    value = _by_raw(result)[-999.0]
    assert value["missing_state"] == "FORMAT_USER_MISSING_VALUE"
    assert value["source_missing_declaration"] == {"kind": "discrete", "value": -999.0}


def test_parent_is_immutable_and_successor_identity_is_deterministic():
    labels = {-5.0: "Missing; Unknown", 0.0: "Zero", 1.0: "One"}
    document = _config(
        (0.0, 1.0, -5.0, None),
        labels,
        response_states={-5.0: "MISSING"},
    )
    before = copy.deepcopy(document)
    before_canonical = canonical_config_hash(document)
    row = _row(
        labels=labels,
        kind="inclusive_range",
        values=[-5.0, -1.0],
        dispositions={-5.0: "NATIVE_USER_MISSING"},
    )
    first = _compile(document, [row])
    second = _compile(document, [row])
    assert document == before
    assert canonical_config_hash(document) == before_canonical
    assert serialize_source_config(first.document) == serialize_source_config(second.document)
    assert first.canonical_sha256 == second.canonical_sha256
    assert first.file_sha256 == second.file_sha256
    assert first.derivation["mapping_compilation_id"] == second.derivation["mapping_compilation_id"]
    assert first.document["config_revision"] == 2
    assert first.document["identity"] == document["identity"]
    assert first.document["binding"] == document["binding"]
    assert first.document["notes"][-1].startswith("MAPPING_METADATA_SUCCESSOR|")
    assert first.document["evidence"]["pinned_inputs"][-1] == {
        "kind": "NATIVE_CODEBOOK_MAPPING_METADATA",
        "sha256": CODEBOOK_SHA,
    }


def test_successor_serializes_to_closed_schema_and_reloads(tmp_path: Path):
    labels = {-5.0: "Missing; Unknown", 0.0: "Zero"}
    document = _config((0.0, -5.0, None), labels, response_states={-5.0: "MISSING"})
    row = _row(
        labels=labels,
        kind="inclusive_range",
        values=[-5.0, -1.0],
        dispositions={-5.0: "NATIVE_USER_MISSING"},
    )
    result = _compile(document, [row])
    target = tmp_path / "successor.json"
    target.write_bytes(serialize_source_config(result.document))
    loaded = load_source_config(target)
    assert loaded.document == result.document
    assert canonical_config_hash(loaded) == result.canonical_sha256


def test_contradictory_and_forged_metadata_are_refused():
    labels = {-5.0: "Missing; Unknown", 0.0: "Zero"}
    document = _config((0.0, -5.0, None), labels, response_states={-5.0: "MISSING"})
    row = _row(
        labels=labels,
        kind="inclusive_range",
        values=[-5.0, -1.0],
        dispositions={-5.0: "NATIVE_USER_MISSING"},
    )

    bad = copy.deepcopy(row)
    bad["native_missing_kind"] = "discrete"
    _expect_refusal(document, [bad], "CODEBOOK_MISSING_KIND_CONFLICT")

    bad = copy.deepcopy(row)
    bad["native_missing_values_json"] = json.dumps([-4.0, -1.0])
    _expect_refusal(document, [bad], "CODEBOOK_MISSING_VALUES_CONFLICT")

    bad = copy.deepcopy(row)
    bad["native_missing_declarations_json"] = json.dumps({
        "raw_type": 1, "kind": "inclusive_range", "values": [-5.0, -1.0],
    })
    _expect_refusal(document, [bad], "CODEBOOK_MISSING_RAW_TYPE_CONFLICT")

    bad = copy.deepcopy(row)
    bad["native_missing_declarations_json"] = json.dumps({
        "raw_type": -2, "kind": "inclusive_range", "values": [0.0, -1.0],
    })
    bad["native_missing_values_json"] = json.dumps([0.0, -1.0])
    _expect_refusal(document, [bad], "CODEBOOK_RANGE_BOUNDS_REVERSED")

    bad = copy.deepcopy(row)
    bad["special_state_dispositions_json"] = json.dumps({"0": "NATIVE_USER_MISSING"})
    _expect_refusal(document, [bad], "SPECIAL_DISPOSITION_MISSING_WITHOUT_DECLARATION")

    bad = copy.deepcopy(row)
    bad["special_state_dispositions_json"] = json.dumps({
        "-5": "NATIVE_USER_MISSING", "-4": "NAMED_CATEGORY_NOT_USER_MISSING",
    })
    _expect_refusal(document, [bad], "SPECIAL_DISPOSITION_CONTRADICTS_DECLARATION")

    bad = copy.deepcopy(row)
    bad["native_value_labels_json"] = json.dumps({"-5": "Different missing", "0": "Zero"})
    _expect_refusal(document, [bad], "CODEBOOK_PHYSICAL_LABEL_TEXT_CONFLICT")

    bad = copy.deepcopy(row)
    bad["var_name"] = "q101"
    _expect_refusal(document, [row, bad], "CODEBOOK_DUPLICATE_VAR_NAME")

    absent = copy.deepcopy(document)
    absent["physical_slots"][0]["codebook_mapping"]["var_name"] = "absent"
    _expect_refusal(absent, [row], "RESPONSE_SLOT_CODEBOOK_ROW_ABSENT")

    substantive = copy.deepcopy(document)
    for value in substantive["response_slots"][0]["values"]:
        if value["raw_value"] == -5.0:
            value["response_state"] = "SUBSTANTIVE_RESPONSE"
            value["canonical_value"] = "-5"
    _expect_refusal(substantive, [row], "SUBSTANTIVE_RESPONSE_CONTRADICTS_DECLARED_MISSING")

    physical_conflict = copy.deepcopy(document)
    physical_conflict["physical_slots"][0]["missing_declarations"] = [
        {"kind": "range", "lo": -9.0, "hi": -1.0},
    ]
    _expect_refusal(physical_conflict, [row], "CODEBOOK_PHYSICAL_MISSING_DECLARATION_CONFLICT")

    _expect_refusal(
        document, [row], "PARENT_CONFIG_CANONICAL_PIN_MISMATCH",
        expected_parent_canonical_sha256="f" * 64,
    )
    _expect_refusal(
        document, [row], "SOURCE_ID_PIN_MISMATCH", expected_source_id="SRC35",
    )
    _expect_refusal(
        document, [row], "SOURCE_SHA_PIN_MISMATCH", expected_source_sha256="b" * 64,
    )
    _expect_refusal(
        document, [row], "CODEBOOK_SHA_PIN_MISMATCH",
        expected_codebook_sha256=OTHER_CODEBOOK_SHA,
    )
    _expect_refusal(
        document, [row], "CODEBOOK_SOURCE_LABEL_MISMATCH",
        expected_codebook_source="Another source",
    )
    _expect_refusal(
        document, [row], "CODEBOOK_WAVE_LABEL_MISMATCH",
        expected_codebook_wave="Wave 8",
    )


def test_tool_emits_new_private_successor_without_touching_parent(tmp_path: Path):
    labels = {-5.0: "Missing; Unknown", 0.0: "Zero"}
    document = _config((0.0, -5.0, None), labels, response_states={-5.0: "MISSING"})
    row = _row(
        labels=labels,
        kind="inclusive_range",
        values=[-5.0, -1.0],
        dispositions={-5.0: "NATIVE_USER_MISSING"},
    )
    config_path = tmp_path / "parent.config.json"
    config_path.write_bytes(serialize_source_config(document))
    parent_bytes = config_path.read_bytes()
    codebook_path = tmp_path / "codebook.csv"
    with codebook_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(row))
        writer.writeheader()
        writer.writerow(row)
    codebook_sha = hashlib.sha256(codebook_path.read_bytes()).hexdigest()
    out_path = tmp_path / "successor.config.json"
    derivation_path = tmp_path / "successor.derivation.json"
    exit_code = compile_main([
        "--config", str(config_path),
        "--codebook", str(codebook_path),
        "--out", str(out_path),
        "--derivation-out", str(derivation_path),
        "--expected-config-file-sha256", hashlib.sha256(parent_bytes).hexdigest(),
        "--expected-config-canonical-sha256", canonical_config_hash(document),
        "--expected-source-id", "SRC09",
        "--expected-source-sha256", SOURCE_SHA,
        "--expected-codebook-sha256", codebook_sha,
        "--expected-codebook-source", "World Values Survey",
        "--expected-codebook-wave", "Wave 7",
    ])
    assert exit_code == 0
    assert config_path.read_bytes() == parent_bytes
    assert out_path.is_file() and derivation_path.is_file()
    successor = load_source_config(out_path)
    assert successor.document["config_revision"] == 2
    assert _document_values(successor.document)[-5.0]["missing_state"] == "FORMAT_USER_MISSING_RANGE"
    derivation = json.loads(derivation_path.read_text())
    assert derivation["parent"]["file_sha256"] == hashlib.sha256(parent_bytes).hexdigest()
    assert derivation["successor"]["file_sha256"] == hashlib.sha256(out_path.read_bytes()).hexdigest()


@pytest.mark.parametrize("routing_state,weighted,survey", [
    ("ELIGIBLE_APPLICABLE", True, "GENERATED_WEIGHTED_WAVE"),
    ("ROUTING_UNKNOWN", False, "GENERATED_UNWEIGHTED_WAVE"),
])
def test_continuing_od_preserves_selected_source_geometry(routing_state, weighted, survey):
    """Different source identities, governed roles and routing, no native survey bytes."""
    from rawlsing_next.pre553_source_mapping_metadata import (
        canonical_sha256 as h, compile_received_od, verify_received_od_projection,
        verify_effective_od_local_binding,
    )
    from rawlsing_next.pre553_r157_projection_adapter import _weight_slots
    from rawlsing_next.tests.test_pyat940_s1b_support import (
        make_config, _physical_slot, ref, authority_ref, _authority_snapshot,
    )
    doc = make_config(source_format="SAV" if weighted else "DTA",
        active_source_sha256=SOURCE_SHA, row_count=2, original=True,
        values=(1.0,), routing_state=routing_state)
    doc["physical_slots"][0]["value_labels"] = {"1.0": "one"}
    if weighted:
        doc["physical_slots"].append(_physical_slot(3, "design_weight", disposition="SUPPORTED_WEIGHT"))
        doc["identity"].update(source_column_count=3, codebook_rows=3)
        doc["coverage"].update(physical_slots_total=3, physical_slots_included=[1,2,3])
        auth = authority_ref("TEST_WEIGHT")
        doc["authority"]["snapshots"].append(_authority_snapshot(
            "TEST_WEIGHT", ("WeightMeasureFact@1.0.0",),
            fixture_id="GENERATED_WEIGHTED_WAVE", fixture_only=False))
        doc["authority"]["required_refs"].append(auth)
        doc["weight_slots"] = [{
            "slot":{"ordinal":3,"name":"design_weight"},
            "weight_basis_id":"TEST_DESIGN_WEIGHT",
            "weight_source_ref":ref("WEIGHT_SOURCE","test-weight"),
            "design_authority_ref":auth,"estimand_authority_ref":auth,
            "effective_scope_ref":ref("WEIGHT_SCOPE","test-scope"),
            "values":[{"raw_value":2.0,"exact_value":2.0}],
        }]
    edition = "e"*64 if weighted else "f"*64
    review = "b"*64
    fields, pool, active = {}, {}, {}
    for physical in doc["physical_slots"]:
        name=physical["name"]
        labels=physical["value_labels"]
        row=_row(var_name=name, labels={float(k):v for k,v in labels.items()})
        row_hash=h(row)
        physical["codebook_mapping"]["row_hash"]=row_hash
        binds={name:{"row_sha256":row_hash,"var_id":survey+"@"+edition+":"+name}}
        refs, deps={}, []
        for stage in ("O","D"):
            rule_key="rule:"+name
            field_key="field:"+name
            field_body={"field":name,"source_row_sha256":row_hash,
                        "observation_scope":"TEST_ONLY","limits":["TEST_ONLY"],
                        "rule_ref":rule_key}
            if stage=="D":
                field_body.update(native_label_sha256=h(json.loads(row["native_value_labels_json"])),
                    native_missing_sha256=h(json.loads(row["native_missing_declarations_json"])),
                    literal_codes=list(json.loads(row["native_value_labels_json"])),
                    answer_space={"effective_alternatives":{
                        k:{"literal_native_label":v} for k,v in labels.items()},
                        "special_states":{}})
            for key,body in ((field_key,field_body),(rule_key,{"test_only":True})):
                rid=survey+":"+stage+":"+key
                pool[rid]={"id":rid,"stage":stage,"key":key,"survey":survey,
                    "source_version_sha":edition,"grade":"AUTHOR_CANDIDATE_SOURCE_STATIC",
                    "native_workload":None,"kind":"ODCRISJ_"+stage,
                    "body":body,"object_sha256":h(body),"bindings":binds}
                active[stage+":"+key]=rid
                deps.append(rid)
                if key==field_key: refs[stage]=rid
        fields[name]={"row":row,"field_records":refs,"object_ids":deps,
                      "disposition":"SOURCE_STATIC_RECEIVED_INHERITANCE",
                      "domain_disposition":"TEST_ONLY"}
    body={"active_records":active,"review_artifact_sha256":review,"phase":"OD",
          "native_workload":None,"reviewer":"TEST_REVIEWER","receiving_owner":"TEST_OWNER",
          "operation_progress":{s:{"state":"ACCEPT_SCOPED"} for s in ("O","D")}}
    receipt={"id":survey+":test-receipt","source_sha":review,
             "source_version_sha":edition,"survey":survey,"stage":"RECEIPT",
             "grade":"REVIEW_RECEIPT_REFERENCE_NOT_OPERATIONAL_AUTHORITY",
             "native_workload":None,"body":body,"object_sha256":h(body)}
    extraction={"receipt":receipt,"objects":pool,"fields":fields,"survey":survey,
                "scientific_edition":edition,"documentary_successor":None,
                "operation":"source-local preparation","native_authority":"NOT_GRANTED"}
    raw=json.dumps(extraction,sort_keys=True).encode()
    result=compile_received_od(doc,raw,expected_parent_canonical_sha256=h(doc),
        expected_source_sha256=SOURCE_SHA,expected_inheritance_sha256=hashlib.sha256(raw).hexdigest(),
        expected_receipt_id=receipt["id"],expected_receipt_artifact_sha256=review,
        expected_documentary_codebook_sha256=edition)
    candidate=result["document"]
    verify_received_od_projection(candidate)
    verify_effective_od_local_binding(candidate,extraction,
        expected_extraction_sha256=h(extraction),expected_config_sha256=h(candidate),
        expected_source_sha256=SOURCE_SHA,parent_document=doc,expected_parent_sha256=h(doc))
    for section in ("routing","weight_slots","questions","coordinate_slots","authority","respondents","universe"):
        assert candidate[section]==doc[section],section
    assert len(_weight_slots(candidate))==int(weighted)
    assert candidate["evidence"]["received_od"]["receipt_representation"]=="active_records"
    # A new local hash cannot promote a weight or route change over the independently selected parent.
    changed=copy.deepcopy(candidate)
    changed["routing"][0]["typed_state"]="NOT_ASKED"
    with pytest.raises(SourceMappingMetadataError,match="CONTINUING_SELECTED_PARENT_EFFECT_MISMATCH"):
        verify_effective_od_local_binding(changed,extraction,
            expected_extraction_sha256=h(extraction),expected_config_sha256=h(changed),
            expected_source_sha256=SOURCE_SHA,parent_document=doc,expected_parent_sha256=h(doc))
    if weighted:
        changed=copy.deepcopy(candidate)
        changed["weight_slots"][0]["values"][0]["exact_value"]=3.0
        with pytest.raises(SourceMappingMetadataError,match="CONTINUING_SLOT_RULE_CHANGED"):
            verify_received_od_projection(changed)


def test_rt04_gss2010_issp_unavailability_and_ownstock_partial_dk_guards():
    from rawlsing_next.pre553_source_mapping_metadata import (
        _response_state_from_label,
        _semantic_state_from_exact_label,
    )
    # Substantive respondent reports of local market/service unavailability or known non-ownership
    assert _response_state_from_label("not available") == "SUBSTANTIVE_RESPONSE"
    assert _response_state_from_label("recycling not available where i live") == "SUBSTANTIVE_RESPONSE"
    assert _response_state_from_label("no, i do not own and do not know if my company has stock") == "SUBSTANTIVE_RESPONSE"
    # True respondent epistemic DK on ownstock:5 and survey-admin NOT_ASKED remain special
    assert _response_state_from_label("i do not know if i own stock in my company") == "DK"
    assert _semantic_state_from_exact_label("i do not know if i own stock in my company", declared_missing=False)[0] == "DK"
    assert _response_state_from_label("not available in this year") == "NOT_ASKED"
    assert _response_state_from_label("not available in this release") == "NOT_ASKED"
    assert _semantic_state_from_exact_label("not available", declared_missing=True)[0] == "NOT_ASKED"
