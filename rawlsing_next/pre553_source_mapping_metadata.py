"""Compile exact physical missing-state bindings from declared source metadata.

The compiler consumes an already validated R157 source configuration and a
native codebook row per configured response slot.  It never reads respondent
rows, never opens an original source, and never invents a label or a semantic
state for an undeclared observed value.  Declared native user-missing points,
ranges, and range-plus-discrete declarations are translated into the exact
declaration shape produced by the incumbent physical decoder.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import re
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence

from rawlsing_next.pre553_physical_decoder import PhysicalMissingState


COMPILER_ID = "PYAT_R157_NATIVE_MAPPING_METADATA_COMPILER@1.0.0"
DERIVATION_SCHEMA = "PYAT_R157_SOURCE_CONFIGURATION_MAPPING_DERIVATION@1.0.0"
CONFIG_SCHEMA = "PYAT_R157_SOURCE_CONFIGURATION@1.0.0"
SUCCESSOR_NOTE_PREFIX = "MAPPING_METADATA_SUCCESSOR|"
MAX_DECLARED_RANGE_POINTS = 10_000

_RANGE_STATE = PhysicalMissingState.FORMAT_USER_MISSING_RANGE.value
_DISCRETE_STATE = PhysicalMissingState.FORMAT_USER_MISSING_VALUE.value
_OBSERVED_STATE = PhysicalMissingState.OBSERVED_STORAGE_VALUE.value
_SYSTEM_STATE = PhysicalMissingState.SYSTEM_MISSING.value
_RESPONSE_STATES = frozenset({
    "SUBSTANTIVE_RESPONSE", "MISSING", "DK", "REFUSAL", "IAP",
    "INAPPLICABLE", "NOT_ASKED", "SOURCE_SPECIFIC_SPECIAL", "INVALID_UNRESOLVED",
})
_RAW_TYPE_BY_KIND = {
    "none": 0,
    "discrete": 1,
    "inclusive_range": -2,
    "inclusive_range_plus_discrete": -3,
}
_SPECIAL_DISPOSITIONS = frozenset({
    "NATIVE_USER_MISSING",
    "NAMED_CATEGORY_NOT_USER_MISSING",
    "ELICITED_UNCERTAINTY_NOT_USER_MISSING",
    "NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD",
})
_SOURCE_ISSUE_REASONS = {
    "NATIVE_USER_MISSING_WITHOUT_NATIVE_LABEL": "UNLABELLED_DECLARED_MISSING",
    "NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD": "SEMANTIC_HOLD",
    "SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD": "SEMANTIC_HOLD",
}
_SHA_PATTERN = re.compile(r"^[0-9a-f]{64}$")


class SourceMappingMetadataError(ValueError):
    """Typed refusal raised when declared metadata or parent identity disagrees."""


@dataclass(frozen=True)
class CompiledMappingSuccessor:
    document: dict[str, Any]
    derivation: Mapping[str, Any]

    @property
    def canonical_sha256(self) -> str:
        return canonical_sha256(self.document)

    @property
    def file_sha256(self) -> str:
        return hashlib.sha256(serialize_source_config(self.document)).hexdigest()


def canonical_sha256(value: Any) -> str:
    material = json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    )
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def serialize_source_config(document: Mapping[str, Any]) -> bytes:
    text = json.dumps(
        document, separators=(",", ":"), ensure_ascii=False, allow_nan=False,
    )
    return (text + "\n").encode("utf-8")


def _fail(code: str, detail: str = "") -> None:
    suffix = f": {detail}" if detail else ""
    raise SourceMappingMetadataError(f"{code}{suffix}")


def _sha(value: Any, path: str) -> str:
    if not isinstance(value, str) or not _SHA_PATTERN.match(value):
        _fail("INVALID_SHA256", path)
    return value


def _text(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value:
        _fail("INVALID_TEXT", path)
    return value


def _mapping(value: Any, path: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        _fail("INVALID_MAPPING", path)
    return value


def _json_value(value: Any, path: str, default: Any = None) -> Any:
    if value is None:
        return default
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return default
        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            _fail("INVALID_METADATA_JSON", f"{path}: {exc.msg}")
    return value


def _number(value: Any, path: str) -> float:
    if isinstance(value, bool):
        _fail("NON_NUMERIC_VALUE", path)
    if isinstance(value, (int, float)):
        number = float(value)
    elif isinstance(value, str) and value.strip():
        try:
            number = float(value)
        except ValueError:
            _fail("NON_NUMERIC_VALUE", path)
    else:
        _fail("NON_NUMERIC_VALUE", path)
    if not math.isfinite(number):
        _fail("NON_FINITE_VALUE", path)
    return number


def _typed_raw_key(value: Any) -> tuple[str, Any]:
    return (type(value).__name__, value)


def _normalise_label_text(value: str) -> str:
    text = value.lower().replace("\u00b4", "'").replace("\u2019", "'")
    return " ".join(text.split())


def _response_state_from_label(label: str) -> str:
    text = _normalise_label_text(label)
    if "don't know" in text or "dont know" in text or "do not know" in text:
        return "DK"
    if "no answer" in text or "no contesta" in text:
        return "MISSING"
    if "refus" in text:
        return "REFUSAL"
    if ("not applicable" in text or "inapplicable" in text
            or re.search(r"\binap\b", text)):
        return "INAPPLICABLE"
    if "not asked" in text or "not available" in text:
        return "NOT_ASKED"
    if "missing" in text or "unknown" in text or "no data" in text:
        return "MISSING"
    return "SUBSTANTIVE_RESPONSE"


def _codebook_declarations(row: Mapping[str, Any], var_name: str) -> tuple[dict[str, Any], ...]:
    raw = _json_value(
        row.get("native_missing_declarations_json"),
        f"{var_name}.native_missing_declarations_json",
        default=None,
    )
    if raw is None:
        _fail("CODEBOOK_MISSING_DECLARATIONS_ABSENT", var_name)
    declaration = _mapping(raw, f"{var_name}.native_missing_declarations_json")
    kind = declaration.get("kind")
    if kind not in _RAW_TYPE_BY_KIND:
        _fail("CODEBOOK_MISSING_KIND_UNKNOWN", f"{var_name}: {kind!r}")
    native_kind = row.get("native_missing_kind")
    if native_kind is not None and native_kind != kind:
        _fail("CODEBOOK_MISSING_KIND_CONFLICT", var_name)
    raw_type = declaration.get("raw_type")
    if raw_type is not None:
        if isinstance(raw_type, bool) or not isinstance(raw_type, int):
            _fail("CODEBOOK_MISSING_RAW_TYPE_INVALID", var_name)
        if raw_type != _RAW_TYPE_BY_KIND[kind]:
            _fail("CODEBOOK_MISSING_RAW_TYPE_CONFLICT", var_name)
    values = declaration.get("values")
    if not isinstance(values, list):
        _fail("CODEBOOK_MISSING_VALUES_INVALID", var_name)
    declared_values = [_number(value, f"{var_name}.native_missing_declarations_json.values") for value in values]
    native_values = _json_value(
        row.get("native_missing_values_json"),
        f"{var_name}.native_missing_values_json",
        default=None,
    )
    if native_values is not None:
        if not isinstance(native_values, list):
            _fail("CODEBOOK_NATIVE_MISSING_VALUES_INVALID", var_name)
        if [_number(value, f"{var_name}.native_missing_values_json") for value in native_values] != declared_values:
            _fail("CODEBOOK_MISSING_VALUES_CONFLICT", var_name)
    if kind == "none":
        if declared_values:
            _fail("CODEBOOK_MISSING_NONE_HAS_VALUES", var_name)
        return ()
    if kind == "discrete":
        if len(declared_values) != 1:
            _fail("CODEBOOK_DISCRETE_ARITY_INVALID", var_name)
        return ({"kind": "discrete", "value": declared_values[0]},)
    if kind == "inclusive_range":
        if len(declared_values) != 2:
            _fail("CODEBOOK_RANGE_ARITY_INVALID", var_name)
        lo, hi, = declared_values
        if lo > hi:
            _fail("CODEBOOK_RANGE_BOUNDS_REVERSED", var_name)
        return ({"kind": "range", "lo": lo, "hi": hi},)
    if len(declared_values) != 3:
        _fail("CODEBOOK_RANGE_PLUS_DISCRETE_ARITY_INVALID", var_name)
    lo, hi, discrete = declared_values
    if lo > hi:
        _fail("CODEBOOK_RANGE_BOUNDS_REVERSED", var_name)
    if lo <= discrete <= hi:
        _fail("CODEBOOK_RANGE_AND_DISCRETE_OVERLAP", var_name)
    return (
        {"kind": "range", "lo": lo, "hi": hi},
        {"kind": "discrete", "value": discrete},
    )


def _codebook_labels(row: Mapping[str, Any], var_name: str) -> dict[float, str]:
    raw = _json_value(
        row.get("native_value_labels_json"),
        f"{var_name}.native_value_labels_json",
        default={},
    )
    labels = _mapping(raw, f"{var_name}.native_value_labels_json")
    result: dict[float, str] = {}
    for key, label in labels.items():
        value = _number(key, f"{var_name}.native_value_labels_json key")
        if value in result:
            _fail("CODEBOOK_DUPLICATE_NUMERIC_LABEL", var_name)
        if not isinstance(label, str):
            _fail("CODEBOOK_LABEL_NOT_TEXT", var_name)
        result[value] = label
    return result


def _codebook_dispositions(row: Mapping[str, Any], var_name: str) -> dict[float, str]:
    raw = _json_value(
        row.get("special_state_dispositions_json"),
        f"{var_name}.special_state_dispositions_json",
        default={},
    )
    dispositions = _mapping(raw, f"{var_name}.special_state_dispositions_json")
    result: dict[float, str] = {}
    for key, disposition in dispositions.items():
        value = _number(key, f"{var_name}.special_state_dispositions_json key")
        if value in result:
            _fail("CODEBOOK_DUPLICATE_DISPOSITION", var_name)
        if not isinstance(disposition, str) or disposition not in _SPECIAL_DISPOSITIONS:
            _fail("CODEBOOK_SPECIAL_DISPOSITION_UNKNOWN", f"{var_name}: {disposition!r}")
        result[value] = disposition
    return result


def _codebook_source_issues(
    row: Mapping[str, Any],
    var_name: str,
    labels: Mapping[float, str],
    declarations: Sequence[Mapping[str, Any]],
    dispositions: Mapping[float, str],
) -> dict[float, str]:
    """Read the source builder's exact held/unlabelled issue declarations.

    The issue list is the source owner's statement that an exact label or
    declaration must not be promoted.  Unknown reasons are refused rather than
    silently ignored, so a future source defect cannot bypass this gate.
    """
    raw = _json_value(
        row.get("native_source_issues_json"),
        f"{var_name}.native_source_issues_json",
        default=[],
    )
    if raw is None:
        return {}
    if not isinstance(raw, list):
        _fail("CODEBOOK_SOURCE_ISSUES_NOT_LIST", var_name)
    result: dict[float, str] = {}
    for position, item in enumerate(raw):
        path = f"{var_name}.native_source_issues_json[{position}]"
        issue = _mapping(item, path)
        if issue.get("var_name") != var_name:
            _fail("CODEBOOK_SOURCE_ISSUE_VAR_CONFLICT", path)
        code = _number(issue.get("code"), f"{path}.code")
        reason = issue.get("reason")
        if reason not in _SOURCE_ISSUE_REASONS:
            _fail("CODEBOOK_SOURCE_ISSUE_REASON_UNKNOWN", f"{path}: {reason!r}")
        if code in result:
            _fail("CODEBOOK_SOURCE_ISSUE_DUPLICATE", f"{var_name}: {code}")
        label = issue.get("label")
        if label is not None and not isinstance(label, str):
            _fail("CODEBOOK_SOURCE_ISSUE_LABEL_INVALID", path)
        if _SOURCE_ISSUE_REASONS[reason] == "UNLABELLED_DECLARED_MISSING":
            if label is not None or code in labels:
                _fail("CODEBOOK_SOURCE_ISSUE_LABEL_PRESENT", f"{var_name}: {code}")
            if _declaration_for(code, declarations) is None:
                _fail("CODEBOOK_SOURCE_ISSUE_DECLARATION_CONFLICT", f"{var_name}: {code}")
            if code in dispositions and dispositions[code] != "NATIVE_USER_MISSING":
                _fail("CODEBOOK_SOURCE_ISSUE_DISPOSITION_CONFLICT", f"{var_name}: {code}")
        else:
            if label is None:
                _fail("CODEBOOK_SOURCE_ISSUE_LABEL_ABSENT", f"{var_name}: {code}")
            physical_label = labels.get(code)
            if physical_label is not None and physical_label != label:
                _fail("CODEBOOK_SOURCE_ISSUE_LABEL_CONFLICT", f"{var_name}: {code}")
        result[code] = reason
    return result


def _is_semantic_hold(reason: str | None) -> bool:
    return reason is not None and _SOURCE_ISSUE_REASONS.get(reason) == "SEMANTIC_HOLD"


def _semantic_state_from_exact_label(label: str | None, *, declared_missing: bool) -> tuple[str, str]:
    """Return (response_state, disposition) without a numeric-code convention.

    A recognized exact special label may be promoted.  A generic category
    label on an observed non-substantive value is not evidence that the parent
    state was correct, so it is withheld.  Declared user-missing values with
    no label retain the generic MISSING state because the native declaration
    itself is exact and no specific meaning is invented.
    """
    if label is not None:
        derived = _response_state_from_label(label)
        if derived == "SUBSTANTIVE_RESPONSE":
            return "INVALID_UNRESOLVED", "EXACT_LABEL_DOES_NOT_DECLARE_SPECIAL_STATE"
        return derived, "EXACT_NATIVE_LABEL"
    if declared_missing:
        return "MISSING", "DECLARED_USER_MISSING_WITHOUT_NATIVE_LABEL"
    return "INVALID_UNRESOLVED", "NO_NATIVE_LABEL"


def _declaration_for(raw: float, declarations: Sequence[Mapping[str, Any]]) -> Mapping[str, Any] | None:
    for declaration in declarations:
        if declaration["kind"] == "range" and declaration["lo"] <= raw <= declaration["hi"]:
            return declaration
        if declaration["kind"] == "discrete" and raw == declaration["value"]:
            return declaration
    return None


def _validate_special_dispositions(
    var_name: str,
    declarations: Sequence[Mapping[str, Any]],
    dispositions: Mapping[float, str],
) -> None:
    for raw, disposition in dispositions.items():
        inside = _declaration_for(raw, declarations) is not None
        if disposition == "NATIVE_USER_MISSING" and not inside:
            _fail("SPECIAL_DISPOSITION_MISSING_WITHOUT_DECLARATION", f"{var_name}: {raw}")
        if disposition != "NATIVE_USER_MISSING" and inside:
            _fail("SPECIAL_DISPOSITION_CONTRADICTS_DECLARATION", f"{var_name}: {raw}")


def _validate_csv_only_labels(
    row: Mapping[str, Any],
    var_name: str,
    declarations: Sequence[Mapping[str, Any]],
) -> None:
    raw = _json_value(
        row.get("csv_only_labels_json"),
        f"{var_name}.csv_only_labels_json",
        default=[],
    )
    if raw is None:
        return
    if not isinstance(raw, list):
        _fail("CSV_ONLY_LABELS_NOT_LIST", var_name)
    for item in raw:
        entry = _mapping(item, f"{var_name}.csv_only_labels_json")
        if entry.get("var_name") not in (None, var_name):
            _fail("CSV_ONLY_LABEL_VAR_CONFLICT", var_name)
        if "code" not in entry or "native_user_missing" not in entry:
            _fail("CSV_ONLY_LABEL_INCOMPLETE", var_name)
        code = _number(entry["code"], f"{var_name}.csv_only_labels_json.code")
        native_user_missing = entry["native_user_missing"]
        if not isinstance(native_user_missing, bool):
            _fail("CSV_ONLY_LABEL_FLAG_INVALID", var_name)
        inside = _declaration_for(code, declarations) is not None
        if native_user_missing and not inside:
            _fail("CSV_ONLY_LABEL_MISSING_WITHOUT_DECLARATION", f"{var_name}: {code}")
        if inside and not native_user_missing:
            _fail("CSV_ONLY_LABEL_CONTRADICTS_DECLARATION", f"{var_name}: {code}")


def _physical_labels(slot: Mapping[str, Any], var_name: str) -> dict[float, str]:
    raw = slot.get("value_labels")
    if raw is None:
        return {}
    labels = _mapping(raw, f"{var_name}.physical.value_labels")
    result: dict[float, str] = {}
    for key, label in labels.items():
        value = _number(key, f"{var_name}.physical.value_labels key")
        if value in result:
            _fail("PHYSICAL_DUPLICATE_NUMERIC_LABEL", var_name)
        if not isinstance(label, str):
            _fail("PHYSICAL_LABEL_NOT_TEXT", var_name)
        result[value] = label
    return result


def _validate_labels_against_physical(
    slot: Mapping[str, Any],
    var_name: str,
    labels: Mapping[float, str],
) -> None:
    physical = _physical_labels(slot, var_name)
    if set(physical) != set(labels):
        _fail("CODEBOOK_PHYSICAL_LABEL_KEYS_CONFLICT", var_name)
    for raw, label in labels.items():
        if physical[raw].strip() != label.strip():
            _fail("CODEBOOK_PHYSICAL_LABEL_TEXT_CONFLICT", f"{var_name}: {raw}")


def _normalise_declaration_item(value: Any, path: str) -> dict[str, Any]:
    item = _mapping(value, path)
    kind = item.get("kind")
    if kind == "range":
        return {
            "kind": "range",
            "lo": _number(item.get("lo"), f"{path}.lo"),
            "hi": _number(item.get("hi"), f"{path}.hi"),
        }
    if kind == "discrete":
        return {"kind": "discrete", "value": _number(item.get("value"), f"{path}.value")}
    _fail("PHYSICAL_MISSING_DECLARATION_KIND_UNSUPPORTED", f"{path}: {kind!r}")
    raise AssertionError("unreachable")


def _normalise_existing_declarations(value: Any, var_name: str) -> tuple[dict[str, Any], ...]:
    if value is None:
        return ()
    if isinstance(value, list):
        result = tuple(_normalise_declaration_item(item, f"{var_name}.physical.missing_declarations") for item in value)
        return result
    payload = _mapping(value, f"{var_name}.physical.missing_declarations")
    if "kind" in payload:
        return (_normalise_declaration_item(payload, f"{var_name}.physical.missing_declarations"),)
    if set(payload) - {"user_values", "ranges"}:
        _fail("PHYSICAL_MISSING_DECLARATION_SHAPE_UNSUPPORTED", var_name)
    result: list[dict[str, Any]] = []
    for item in payload.get("ranges") or ():
        if isinstance(item, Mapping):
            result.append(_normalise_declaration_item(
                {"kind": "range", "lo": item.get("lo"), "hi": item.get("hi")},
                f"{var_name}.physical.missing_declarations.ranges",
            ))
        elif isinstance(item, (list, tuple)) and len(item) == 2:
            result.append({"kind": "range", "lo": _number(item[0], var_name), "hi": _number(item[1], var_name)})
        else:
            _fail("PHYSICAL_MISSING_DECLARATION_RANGE_UNSUPPORTED", var_name)
    for item in payload.get("user_values") or ():
        result.append({"kind": "discrete", "value": _number(item, var_name)})
    return tuple(result)


def _validate_declarations_against_physical(
    slot: Mapping[str, Any],
    var_name: str,
    declarations: Sequence[Mapping[str, Any]],
) -> None:
    existing = _normalise_existing_declarations(slot.get("missing_declarations"), var_name)
    if not existing:
        return
    if sorted((_canonical_declaration(item) for item in existing)) != sorted(
        (_canonical_declaration(item) for item in declarations)
    ):
        _fail("CODEBOOK_PHYSICAL_MISSING_DECLARATION_CONFLICT", var_name)


def _canonical_declaration(declaration: Mapping[str, Any]) -> str:
    return json.dumps(dict(declaration), sort_keys=True, separators=(",", ":"), allow_nan=False)


def _range_values(declaration: Mapping[str, Any], var_name: str) -> list[float]:
    lo = float(declaration["lo"])
    hi = float(declaration["hi"])
    values = {lo, hi}
    integer_lo = math.ceil(lo)
    integer_hi = math.floor(hi)
    if integer_lo <= integer_hi:
        span = integer_hi - integer_lo + 1
        if span > MAX_DECLARED_RANGE_POINTS:
            _fail("DECLARED_RANGE_TOO_LARGE_FOR_EXACT_ENUMERATION", f"{var_name}: {lo}..{hi}")
        values.update(float(value) for value in range(integer_lo, integer_hi + 1))
    return sorted(values)


def _declared_binding_values(
    declarations: Sequence[Mapping[str, Any]],
    var_name: str,
) -> list[float]:
    values: set[float] = set()
    for declaration in declarations:
        if declaration["kind"] == "range":
            values.update(_range_values(declaration, var_name))
        elif declaration["kind"] == "discrete":
            values.add(float(declaration["value"]))
        else:
            _fail("DECLARED_BINDING_KIND_UNSUPPORTED", f"{var_name}: {declaration['kind']!r}")
    return sorted(values)


def _physical_binding_state(
    raw: float,
    declarations: Sequence[Mapping[str, Any]],
) -> tuple[str, Mapping[str, Any] | None]:
    declaration = _declaration_for(raw, declarations)
    if declaration is None:
        return _OBSERVED_STATE, None
    if declaration["kind"] == "range":
        return _RANGE_STATE, declaration
    return _DISCRETE_STATE, declaration


def _occurrence_template(values: Sequence[Mapping[str, Any]], var_name: str) -> list[Mapping[str, Any]]:
    for value in values:
        if value.get("raw_value") is None:
            continue
        occurrences = value.get("occurrences")
        if not isinstance(occurrences, list) or not occurrences:
            _fail("RESPONSE_OCCURRENCE_TEMPLATE_ABSENT", var_name)
        return copy.deepcopy(occurrences)
    _fail("RESPONSE_OCCURRENCE_TEMPLATE_ABSENT", var_name)
    raise AssertionError("unreachable")


def _compile_response_slot(
    section: Mapping[str, Any],
    physical_slot: Mapping[str, Any],
    row: Mapping[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    var_name = _text(row.get("var_name"), "codebook.var_name")
    declarations = _codebook_declarations(row, var_name)
    labels = _codebook_labels(row, var_name)
    dispositions = _codebook_dispositions(row, var_name)
    issues = _codebook_source_issues(row, var_name, labels, declarations, dispositions)
    _validate_special_dispositions(var_name, declarations, dispositions)
    _validate_csv_only_labels(row, var_name, declarations)
    _validate_labels_against_physical(physical_slot, var_name, labels)
    _validate_declarations_against_physical(physical_slot, var_name, declarations)
    values = section.get("values")
    if not isinstance(values, list) or not values:
        _fail("RESPONSE_VALUES_ABSENT", var_name)
    template = _occurrence_template(values, var_name)
    seen_raw: set[tuple[str, Any]] = set()
    existing_numeric: set[float] = set()
    output_values: list[dict[str, Any]] = []
    changed: list[dict[str, Any]] = []
    semantic_holds: list[dict[str, Any]] = []

    def apply_semantic_state(item: dict[str, Any], raw_number: float,
                             expected_state: str, *, initial: bool = False) -> None:
        """Withhold or exactly derive the response state before emission."""
        before_response_state = item.get("response_state")
        if not initial and before_response_state not in _RESPONSE_STATES:
            _fail("RESPONSE_STATE_UNKNOWN", var_name)
        issue_reason = issues.get(raw_number)
        held = _is_semantic_hold(issue_reason)
        declared_missing = expected_state != _OBSERVED_STATE
        if held:
            after_response_state = "INVALID_UNRESOLVED"
            disposition = "SOURCE_ISSUE_SEMANTIC_HOLD"
        elif (not initial and expected_state == _OBSERVED_STATE
              and before_response_state == "SUBSTANTIVE_RESPONSE"):
            # A prior substantive state is not by itself evidence for an
            # unlabelled or special-labelled observed value.  Preserve it
            # only when the exact label independently derives substantive.
            label = labels.get(raw_number)
            derived = (_response_state_from_label(label)
                       if label is not None else None)
            if derived == "SUBSTANTIVE_RESPONSE":
                after_response_state = before_response_state
                disposition = "EXACT_LABEL_SUPPORTS_OBSERVED_SUBSTANTIVE"
            else:
                after_response_state = "INVALID_UNRESOLVED"
                disposition = (
                    "UNSUPPORTED_OBSERVED_SUBSTANTIVE_NO_NATIVE_LABEL"
                    if label is None
                    else "UNSUPPORTED_OBSERVED_SUBSTANTIVE_SPECIAL_LABEL"
                )
        else:
            after_response_state, disposition = _semantic_state_from_exact_label(
                labels.get(raw_number), declared_missing=declared_missing,
            )
        if initial:
            item["response_state"] = after_response_state
            if held:
                semantic_holds.append({
                    "raw_value": raw_number,
                    "source_issue_reason": issue_reason,
                    "exact_label": labels.get(raw_number),
                    "before_response_state": None,
                    "after_response_state": after_response_state,
                    "disposition": disposition,
                })
        elif after_response_state != before_response_state:
            item["response_state"] = after_response_state
            semantic_holds.append({
                "raw_value": raw_number,
                "source_issue_reason": issue_reason,
                "exact_label": labels.get(raw_number),
                "before_response_state": before_response_state,
                "after_response_state": after_response_state,
                "disposition": disposition,
            })
        if after_response_state != "SUBSTANTIVE_RESPONSE":
            item["canonical_value"] = None
            item["transform_authority_ref"] = None
            item["extra_authority_refs"] = []

    for value in values:
        item = copy.deepcopy(dict(_mapping(value, f"{var_name}.response.values")))
        raw = item.get("raw_value")
        if raw is None:
            if item.get("missing_state") != _SYSTEM_STATE:
                _fail("SYSTEM_MISSING_BINDING_INVALID", var_name)
            if item.get("response_state") not in _RESPONSE_STATES:
                _fail("RESPONSE_STATE_UNKNOWN", var_name)
            output_values.append(item)
            continue
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            _fail("RESPONSE_RAW_VALUE_NOT_NUMERIC", var_name)
        raw_number = _number(raw, f"{var_name}.response.raw_value")
        key = _typed_raw_key(raw)
        if key in seen_raw:
            _fail("DUPLICATE_RESPONSE_RAW_VALUE", f"{var_name}: {raw!r}")
        seen_raw.add(key)
        existing_numeric.add(raw_number)
        before_state = item.get("missing_state")
        before_declaration = item.get("source_missing_declaration")
        before_response_state = item.get("response_state")
        expected_state, declaration = _physical_binding_state(raw_number, declarations)
        issue_reason = issues.get(raw_number)
        physical_changed = False
        if expected_state == _OBSERVED_STATE:
            if before_state != _OBSERVED_STATE or before_declaration is not None:
                physical_changed = True
                if before_response_state not in _RESPONSE_STATES:
                    _fail("RESPONSE_STATE_UNKNOWN", var_name)
                item["missing_state"] = _OBSERVED_STATE
                item["source_missing_declaration"] = None
        else:
            if (before_response_state == "SUBSTANTIVE_RESPONSE"
                    and not _is_semantic_hold(issue_reason)):
                _fail("SUBSTANTIVE_RESPONSE_CONTRADICTS_DECLARED_MISSING", f"{var_name}: {raw!r}")
            if before_response_state not in _RESPONSE_STATES:
                _fail("RESPONSE_STATE_UNKNOWN", var_name)
            if before_state != expected_state or before_declaration != declaration:
                physical_changed = True
                item["missing_state"] = expected_state
                item["source_missing_declaration"] = copy.deepcopy(dict(declaration))
        apply_semantic_state(item, raw_number, expected_state)
        if physical_changed:
            changed.append({
                "raw_value": raw,
                "before_missing_state": before_state,
                "before_declaration": before_declaration,
                "before_response_state": before_response_state,
                "after_missing_state": item["missing_state"],
                "after_declaration": item.get("source_missing_declaration"),
                "after_response_state": item["response_state"],
            })
        output_values.append(item)
    added: list[float] = []
    for raw_number in _declared_binding_values(declarations, var_name):
        if raw_number in existing_numeric:
            continue
        expected_state, declaration = _physical_binding_state(raw_number, declarations)
        if expected_state == _OBSERVED_STATE:
            continue
        disposition = dispositions.get(raw_number)
        if disposition is not None and disposition != "NATIVE_USER_MISSING":
            _fail("DECLARED_VALUE_DISPOSITION_CONFLICT", f"{var_name}: {raw_number}")
        item = {
            "raw_value": raw_number,
            "missing_state": expected_state,
            "source_missing_declaration": copy.deepcopy(dict(declaration)),
            "response_state": None,
            "occurrences": copy.deepcopy(template),
            "canonical_value": None,
            "transform_authority_ref": None,
            "extra_authority_refs": [],
        }
        apply_semantic_state(item, raw_number, expected_state, initial=True)
        output_values.append(item)
        added.append(raw_number)
    output_values.sort(key=lambda item: (
        1 if item.get("raw_value") is None else 0,
        float(item["raw_value"]) if item.get("raw_value") is not None else 0.0,
    ))
    output_section = copy.deepcopy(dict(section))
    output_section["values"] = output_values
    summary = {
        "slot": copy.deepcopy(dict(section["slot"])),
        "codebook_var_name": var_name,
        "codebook_row_sha256": canonical_sha256(row),
        "declarations": [copy.deepcopy(dict(item)) for item in declarations],
        "source_issues": [
            {"raw_value": raw, "reason": reason}
            for raw, reason in sorted(issues.items())
        ],
        "response_value_count_before": len(values),
        "response_value_count_after": len(output_values),
        "existing_values_changed": changed,
        "declared_values_added": added,
        "semantic_state_holds": semantic_holds,
    }
    return output_section, summary


def _parent_document(parent_config: Mapping[str, Any]) -> dict[str, Any]:
    document = copy.deepcopy(dict(_mapping(parent_config, "parent_config")))
    if document.get("schema") != CONFIG_SCHEMA:
        _fail("PARENT_CONFIG_SCHEMA_UNSUPPORTED")
    if document.get("config_purpose") != "SOURCE_PREPARATION":
        _fail("PARENT_CONFIG_PURPOSE_UNSUPPORTED")
    revision = document.get("config_revision")
    if isinstance(revision, bool) or not isinstance(revision, int) or revision < 1:
        _fail("PARENT_CONFIG_REVISION_INVALID")
    identity = _mapping(document.get("identity"), "parent_config.identity")
    binding = _mapping(document.get("binding"), "parent_config.binding")
    if binding.get("identity_class") != "ORIGINAL_SOURCE":
        _fail("PARENT_CONFIG_IDENTITY_CLASS_UNSUPPORTED")
    expected_source = _sha(identity.get("expected_source_sha256"), "parent_config.identity.expected_source_sha256")
    if binding.get("source_sha256") != expected_source:
        _fail("PARENT_CONFIG_SOURCE_SHA_CONFLICT")
    if not isinstance(document.get("physical_slots"), list):
        _fail("PARENT_CONFIG_PHYSICAL_SLOTS_INVALID")
    if not isinstance(document.get("response_slots"), list) or not document["response_slots"]:
        _fail("PARENT_CONFIG_RESPONSE_SLOTS_INVALID")
    notes = document.get("notes", [])
    if not isinstance(notes, list):
        _fail("PARENT_CONFIG_NOTES_INVALID")
    if any(isinstance(note, str) and note.startswith(SUCCESSOR_NOTE_PREFIX) for note in notes):
        _fail("PARENT_CONFIG_ALREADY_MAPPING_SUCCESSOR")
    return document


def _codebook_index(
    codebook_rows: Iterable[Mapping[str, Any]],
    expected_source: str | None,
    expected_wave: str | None,
) -> tuple[dict[str, Mapping[str, Any]], str | None, str | None]:
    index: dict[str, Mapping[str, Any]] = {}
    source_labels: set[str] = set()
    wave_labels: set[str] = set()
    for position, row in enumerate(codebook_rows):
        payload = _mapping(row, f"codebook_rows[{position}]")
        var_name = _text(payload.get("var_name"), f"codebook_rows[{position}].var_name")
        if var_name in index:
            _fail("CODEBOOK_DUPLICATE_VAR_NAME", var_name)
        index[var_name] = payload
        if payload.get("source") is not None:
            source_labels.add(_text(payload.get("source"), f"{var_name}.source"))
        if payload.get("wave") is not None:
            wave_labels.add(_text(payload.get("wave"), f"{var_name}.wave"))
    if len(source_labels) > 1:
        _fail("CODEBOOK_SOURCE_LABEL_INCONSISTENT")
    if len(wave_labels) > 1:
        _fail("CODEBOOK_WAVE_LABEL_INCONSISTENT")
    source_label = next(iter(source_labels)) if source_labels else None
    wave_label = next(iter(wave_labels)) if wave_labels else None
    if expected_source is not None and source_label != expected_source:
        _fail("CODEBOOK_SOURCE_LABEL_MISMATCH")
    if expected_wave is not None and wave_label != expected_wave:
        _fail("CODEBOOK_WAVE_LABEL_MISMATCH")
    return index, source_label, wave_label


def compile_source_mapping_successor(
    parent_config: Mapping[str, Any],
    codebook_rows: Iterable[Mapping[str, Any]],
    *,
    codebook_sha256: str,
    parent_file_sha256: str | None = None,
    expected_parent_file_sha256: str | None = None,
    expected_parent_canonical_sha256: str | None = None,
    expected_source_id: str | None = None,
    expected_source_sha256: str | None = None,
    expected_codebook_sha256: str | None = None,
    expected_codebook_source: str | None = None,
    expected_codebook_wave: str | None = None,
    parent_commit: str | None = None,
    compiler_id: str = COMPILER_ID,
) -> CompiledMappingSuccessor:
    document = _parent_document(parent_config)
    parent_canonical = canonical_sha256(document)
    if expected_parent_canonical_sha256 is not None:
        if _sha(expected_parent_canonical_sha256, "expected_parent_canonical_sha256") != parent_canonical:
            _fail("PARENT_CONFIG_CANONICAL_PIN_MISMATCH")
    if parent_file_sha256 is not None:
        _sha(parent_file_sha256, "parent_file_sha256")
    if expected_parent_file_sha256 is not None:
        if parent_file_sha256 is None:
            _fail("PARENT_FILE_SHA_REQUIRED")
        if _sha(expected_parent_file_sha256, "expected_parent_file_sha256") != parent_file_sha256:
            _fail("PARENT_CONFIG_FILE_PIN_MISMATCH")
    codebook_sha = _sha(codebook_sha256, "codebook_sha256")
    if (
        expected_codebook_sha256 is not None
        and _sha(expected_codebook_sha256, "expected_codebook_sha256") != codebook_sha
    ):
        _fail("CODEBOOK_SHA_PIN_MISMATCH")
    identity = _mapping(document["identity"], "parent_config.identity")
    source_id = _text(identity.get("source_id"), "parent_config.identity.source_id")
    source_sha = _sha(identity.get("expected_source_sha256"), "parent_config.identity.expected_source_sha256")
    if expected_source_id is not None and expected_source_id != source_id:
        _fail("SOURCE_ID_PIN_MISMATCH")
    if expected_source_sha256 is not None and _sha(expected_source_sha256, "expected_source_sha256") != source_sha:
        _fail("SOURCE_SHA_PIN_MISMATCH")
    index, source_label, wave_label = _codebook_index(
        codebook_rows, expected_codebook_source, expected_codebook_wave,
    )
    physical_by_key: dict[tuple[int, str], Mapping[str, Any]] = {}
    for slot in document["physical_slots"]:
        payload = _mapping(slot, "parent_config.physical_slots")
        key = (payload.get("ordinal"), payload.get("name"))
        if not isinstance(key[0], int) or isinstance(key[0], bool) or not isinstance(key[1], str):
            _fail("PHYSICAL_SLOT_KEY_INVALID")
        if key in physical_by_key:
            _fail("PHYSICAL_SLOT_DUPLICATE")
        physical_by_key[key] = payload
    physical_with_declarations = 0
    physical_populated = 0
    physical_unaccounted: list[dict[str, Any]] = []
    for key, payload in physical_by_key.items():
        codebook_ref = payload.get("codebook_mapping")
        if (not isinstance(codebook_ref, Mapping)
                or codebook_ref.get("status") != "EXACT"):
            physical_unaccounted.append({
                "ordinal": key[0], "name": key[1], "var_name": None,
                "reason": "NO_EXACT_CODEBOOK_ROW",
            })
            continue
        var_name = codebook_ref.get("var_name")
        if not isinstance(var_name, str) or not var_name:
            physical_unaccounted.append({
                "ordinal": key[0], "name": key[1], "var_name": None,
                "reason": "CODEBOOK_VAR_NAME_INVALID",
            })
            continue
        row = index.get(var_name)
        if row is None:
            physical_unaccounted.append({
                "ordinal": key[0], "name": key[1], "var_name": var_name,
                "reason": "CODEBOOK_ROW_ABSENT",
            })
            continue
        declarations = _codebook_declarations(row, var_name)
        _validate_declarations_against_physical(payload, var_name, declarations)
        if declarations:
            physical_with_declarations += 1
        if payload.get("missing_declarations") is None:
            payload["missing_declarations"] = [
                copy.deepcopy(dict(item)) for item in declarations
            ]
        if payload.get("missing_declarations") is not None:
            physical_populated += 1
    output_sections: list[dict[str, Any]] = []
    slot_summaries: list[dict[str, Any]] = []
    for section in document["response_slots"]:
        payload = _mapping(section, "parent_config.response_slots")
        slot = _mapping(payload.get("slot"), "parent_config.response_slots.slot")
        key = (slot.get("ordinal"), slot.get("name"))
        physical_slot = physical_by_key.get(key)
        if physical_slot is None:
            _fail("RESPONSE_SLOT_PHYSICAL_SLOT_ABSENT")
        codebook_ref = _mapping(physical_slot.get("codebook_mapping"), "physical_slot.codebook_mapping")
        if codebook_ref.get("status") != "EXACT":
            _fail("RESPONSE_SLOT_CODEBOOK_ROW_NOT_EXACT", str(key[1]))
        var_name = _text(codebook_ref.get("var_name"), "physical_slot.codebook_mapping.var_name")
        row = index.get(var_name)
        if row is None:
            _fail("RESPONSE_SLOT_CODEBOOK_ROW_ABSENT", var_name)
        output_section, summary = _compile_response_slot(payload, physical_slot, row)
        output_sections.append(output_section)
        slot_summaries.append(summary)
    compilation_material = {
        "compiler_id": compiler_id,
        "parent_config_canonical_sha256": parent_canonical,
        "parent_config_file_sha256": parent_file_sha256,
        "codebook_sha256": codebook_sha,
        "source_id": source_id,
        "source_sha256": source_sha,
        "slots": slot_summaries,
    }
    compilation_id = canonical_sha256(compilation_material)
    note = (
        f"{SUCCESSOR_NOTE_PREFIX}compiler={compiler_id}"
        f"|parent_canonical_sha256={parent_canonical}"
        f"|parent_file_sha256={parent_file_sha256 or 'UNPINNED'}"
        f"|codebook_sha256={codebook_sha}"
        f"|mapping_compilation_id={compilation_id}"
    )
    document["config_revision"] = int(document["config_revision"]) + 1
    document["response_slots"] = output_sections
    document.setdefault("notes", [])
    document["notes"].append(note)
    evidence = copy.deepcopy(dict(_mapping(document.get("evidence"), "parent_config.evidence")))
    pinned = list(evidence.get("pinned_inputs") or [])
    existing_pins = [
        item for item in pinned
        if isinstance(item, Mapping) and item.get("kind") == "NATIVE_CODEBOOK_MAPPING_METADATA"
    ]
    if existing_pins:
        if len(existing_pins) != 1 or existing_pins[0].get("sha256") != codebook_sha:
            _fail("PARENT_CODEBOOK_PIN_CONFLICT")
    else:
        pinned.append({"kind": "NATIVE_CODEBOOK_MAPPING_METADATA", "sha256": codebook_sha})
    evidence["pinned_inputs"] = pinned
    document["evidence"] = evidence
    successor_file = serialize_source_config(document)
    totals = {
        "response_slots_processed": len(output_sections),
        "existing_values_changed": sum(len(item["existing_values_changed"]) for item in slot_summaries),
        "declared_values_added": sum(len(item["declared_values_added"]) for item in slot_summaries),
        "slots_with_declared_missing": sum(1 for item in slot_summaries if item["declarations"]),
        "semantic_states_withheld": sum(len(item["semantic_state_holds"]) for item in slot_summaries),
        "source_issues_consumed": sum(len(item["source_issues"]) for item in slot_summaries),
        "physical_slots_total": len(document["physical_slots"]),
        "physical_slots_with_native_declarations": physical_with_declarations,
        "physical_slots_declarations_populated": physical_populated,
        "physical_slots_unaccounted": len(physical_unaccounted),
    }
    derivation = {
        "schema": DERIVATION_SCHEMA,
        "compiler_id": compiler_id,
        "mapping_compilation_id": compilation_id,
        "source": {
            "source_id": source_id,
            "source_sha256": source_sha,
            "family": identity.get("family"),
            "wave": identity.get("wave"),
            "source_format": identity.get("source_format"),
        },
        "parent": {
            "config_id": document.get("config_id"),
            "config_revision": int(document["config_revision"]) - 1,
            "file_sha256": parent_file_sha256,
            "canonical_sha256": parent_canonical,
            "commit": parent_commit,
        },
        "codebook": {
            "sha256": codebook_sha,
            "rows": len(index),
            "source_label": source_label,
            "wave_label": wave_label,
        },
        "successor": {
            "config_revision": document["config_revision"],
            "config_id": document.get("config_id"),
            "canonical_sha256": canonical_sha256(document),
            "file_sha256": hashlib.sha256(successor_file).hexdigest(),
        },
        "slots": slot_summaries,
        "physical_slots": {
            "total": len(document["physical_slots"]),
            "with_native_declarations": physical_with_declarations,
            "declarations_populated": physical_populated,
            "unaccounted": physical_unaccounted,
        },
        "totals": totals,
        "unresolved_policy": "OBSERVED_UNDECLARED_VALUES_REMAIN_UNBOUND_FOR_EXISTING_RAW_LANE",
    }
    return CompiledMappingSuccessor(document=document, derivation=derivation)


__all__ = [
    "COMPILER_ID",
    "CONFIG_SCHEMA",
    "CompiledMappingSuccessor",
    "DERIVATION_SCHEMA",
    "MAX_DECLARED_RANGE_POINTS",
    "SourceMappingMetadataError",
    "SUCCESSOR_NOTE_PREFIX",
    "canonical_sha256",
    "compile_source_mapping_successor",
    "serialize_source_config",
]


def reconcile_ownership_memberships(document: Mapping[str, Any], bridge_bytes: bytes,
                                    *, expected_bridge_sha256: str) -> dict[str, Any]:
    """Compare exact historical membership evidence to a source config; issue nothing.

    The historical bridge is input evidence, not a new authority snapshot.
    Non-emitting universe/identity memberships require separate proof; no
    response/coordinate/weight count is used as a substitute for that proof.
    """
    if hashlib.sha256(bridge_bytes).hexdigest() != _sha(expected_bridge_sha256, "bridge_sha256"):
        _fail("OWNERSHIP_BRIDGE_PIN_MISMATCH")
    bridge = json.loads(bridge_bytes)
    from rawlsing_next.pre553_r157_projection_adapter import validate_source_config
    validate_source_config(document)
    doc = document
    if doc["binding"]["identity_class"] != "ORIGINAL_SOURCE":
        _fail("OWNERSHIP_ORIGINAL_SOURCE_REQUIRED")
    slots = {x["name"]: x["ordinal"] for x in doc["physical_slots"]}
    if len(slots) != len(doc["physical_slots"]):
        _fail("OWNERSHIP_NONUNIQUE_PHYSICAL_NAMES")
    source = bridge["source"]
    if source["sha256"] != doc["binding"]["source_sha256"] or source["slot_count"] != len(slots):
        _fail("OWNERSHIP_BRIDGE_SOURCE_MISMATCH")
    expected: dict[str, set[str]] = {}
    rule_ids: set[str] = set()
    for rule in bridge["ownership_rules"]:
        rid = rule["rule_id"]
        members = rule["exact_members"]
        roles = rule["authorized_c11_roles"]
        if (rid in rule_ids or not members or len(members) != len(set(members))
                or len(members) != rule["exact_member_count"] or not roles
                or len(roles) != len(set(roles))):
            _fail("OWNERSHIP_RULE_NOT_EXACT", rid)
        rule_ids.add(rid)
        digest = hashlib.sha256(("\n".join(sorted(members)) + "\n").encode()).hexdigest()
        if digest != rule["sorted_var_code_set_sha256"] or not set(members) <= slots.keys():
            _fail("OWNERSHIP_RULE_MEMBERSHIP_MISMATCH", rid)
        for role in roles:
            expected.setdefault(role, set()).update(members)
    if set().union(*expected.values()) != set(slots):
        _fail("OWNERSHIP_BRIDGE_NOT_EXHAUSTIVE")
    sections = {"RespondentEvent@1.0.0": "response_slots",
                "EmpiricalCoordinateFact@1.0.0": "coordinate_slots",
                "WeightMeasureFact@1.0.0": "weight_slots"}
    differences = {}
    for role, section in sections.items():
        actual = set()
        for x in doc[section]:
            slot = x["slot"]
            if slots.get(slot["name"]) != slot["ordinal"]:
                _fail("OWNERSHIP_CONFIG_SLOT_MISMATCH", slot["name"])
            if slot["name"] in actual:
                _fail("OWNERSHIP_DUPLICATE_EMITTING_SLOT", slot["name"])
            actual.add(slot["name"])
        wanted = expected.get(role, set())
        differences[role] = {"missing": sorted(wanted - actual),
                             "surplus": sorted(actual - wanted),
                             "expected": len(wanted), "actual": len(actual)}
    return {"source_sha256": source["sha256"], "bridge_sha256": expected_bridge_sha256,
            "config_canonical_sha256": canonical_sha256(doc), "differences": differences,
            "emitting_memberships_match": all(not x["missing"] and not x["surplus"]
                                              for x in differences.values()),
            "other_memberships_require_separate_proof": {k: sorted(v) for k,v in expected.items()
                                                         if k not in sections},
            "authority_issued": False}


def compile_coordinate_physical_holds(section: Mapping[str, Any], cells: Iterable[Any]) -> dict[str, Any]:
    """Extend an already qualified coordinate rule using exact physical witnesses.

    Existing exact rules always win. An unbound non-observed cell is retained
    as INVALID_UNRESOLVED, never inferred as semantic missingness, routing,
    eligibility or a substantive value. This only supplies value bindings;
    callers must separately authorize the coordinate owner and source read.
    Row IDs and observed values are not accumulated in the output.
    """
    from rawlsing_next.pre553_physical_decoder import PhysicalCell
    from rawlsing_next.pre553_source_backed_c11_facade import physical_value_binding_key
    out = copy.deepcopy(dict(section))
    slot = out["slot"]
    if out.get("copy_observed_raw") is not True:
        _fail("COORDINATE_RAW_COPY_NOT_QUALIFIED", slot["name"])
    rules = {}
    for rule in out.get("values", []):
        key = physical_value_binding_key(rule["raw_value"], rule["missing_state"],
                                         rule.get("source_missing_declaration"))
        if key in rules:
            _fail("COORDINATE_DUPLICATE_VALUE_BINDING", slot["name"])
        rules[key] = rule
    added = {}
    for cell in cells:
        if (type(cell) is not PhysicalCell or cell.variable_name != slot["name"]
                or cell.variable_ordinal != slot["ordinal"]):
            _fail("COORDINATE_PHYSICAL_WITNESS_SLOT_MISMATCH", slot["name"])
        if cell.missing_state is PhysicalMissingState.OBSERVED_STORAGE_VALUE:
            continue
        key = physical_value_binding_key(cell.raw_value, cell.missing_state,
                                         cell.source_missing_declaration)
        if key not in rules and key not in added:
            rule = {"raw_value": copy.deepcopy(cell.raw_value),
                    "missing_state": cell.missing_state.value,
                    "source_missing_declaration": copy.deepcopy(cell.source_missing_declaration),
                    "coordinate_state": "INVALID_UNRESOLVED", "canonical_value": None,
                    "extra_authority_refs": []}
            # Closed JSON is the incumbent configuration ABI. Refuse a value
            # that would be lossy in that ABI; never stringify a native token.
            try:
                roundtrip = json.loads(json.dumps(rule, allow_nan=False))
            except (TypeError, ValueError):
                _fail("COORDINATE_PHYSICAL_HOLD_NOT_JSON_REPRESENTABLE", slot["name"])
            if physical_value_binding_key(roundtrip["raw_value"], roundtrip["missing_state"],
                                          roundtrip["source_missing_declaration"]) != key:
                _fail("COORDINATE_PHYSICAL_HOLD_ROUNDTRIP_MISMATCH", slot["name"])
            added[key] = rule
    out["values"] = list(rules.values()) + [added[k] for k in sorted(added)]
    return out

__all__ += ["reconcile_ownership_memberships", "compile_coordinate_physical_holds"]


def collect_carrier_coordinate_holds(document: Mapping[str, Any], carriers: Iterable[Any], *,
                                     selected_slots: Iterable[Mapping[str, Any]],
                                     expected_config_sha256: str,
                                     expected_receipts_sha256: str,
                                     partition_variable: str,
                                     require_current: Any,
                                     max_keys_per_slot: int = 10000) -> dict[str, Any]:
    """Source-wide physical binding evidence, not coordinate owner authority.

    Read each authenticated partition once. Intern non-observed physical keys
    at dictionary-code grain, preserving exact declarations and counts. No
    source name, wave, country code, slot count or variable name is assumed.
    The receipt-set pin is the canonical hash of sorted receipt dictionaries
    (paths are relocatable; the reader authenticates their contents).
    """
    from collections import Counter
    from dataclasses import asdict
    from rawlsing_next.pre553_country_numeric_carrier import CountryReader, CountryReceipt
    from rawlsing_next.pre553_r157_projection_adapter import validate_source_config
    from rawlsing_next.pre553_source_backed_c11_facade import physical_value_binding_key
    if canonical_sha256(document) != _sha(expected_config_sha256, "config"):
        _fail("COORDINATE_CONFIG_PIN_MISMATCH")
    validate_source_config(document)
    if document["binding"]["identity_class"] != "ORIGINAL_SOURCE":
        _fail("COORDINATE_ORIGINAL_SOURCE_REQUIRED")
    if not callable(require_current) or require_current() is not True:
        _fail("COORDINATE_SOURCE_CURRENTNESS_REQUIRED")
    def live():
        if require_current() is not True:
            _fail("COORDINATE_SOURCE_CURRENTNESS_REQUIRED")
        return True
    if type(max_keys_per_slot) is not int or max_keys_per_slot <= 0:
        _fail("COORDINATE_KEY_LIMIT_INVALID")
    physical = {x["ordinal"]: x["name"] for x in document["physical_slots"]}
    names = {}
    for slot in selected_slots:
        ordinal, name = slot["ordinal"], slot["name"]
        if type(ordinal) is not int or physical.get(ordinal) != name or name in names:
            _fail("COORDINATE_SELECTED_SLOT_MISMATCH")
        names[name] = ordinal
    if not names or partition_variable not in physical.values():
        _fail("COORDINATE_SELECTION_OR_PARTITION_INVALID")
    pairs = tuple(carriers)
    if not pairs or any(type(r) is not CountryReceipt for _, r in pairs):
        _fail("COORDINATE_EXACT_RECEIPTS_REQUIRED")
    receipts = sorted((asdict(r) for _, r in pairs), key=lambda r: r["country_key"])
    if canonical_sha256(receipts) != _sha(expected_receipts_sha256, "receipts"):
        _fail("COORDINATE_RECEIPT_SET_PIN_MISMATCH")
    source_sha = document["binding"]["source_sha256"]
    row_count = document["binding"]["row_count"]
    # Match the common execution dispatcher's original-reader identity guard.
    # The independently pinned receipt set must not mix decoder metadata.
    if len({r.metadata_digest for _, r in pairs}) != 1:
        _fail("COORDINATE_SOURCE_METADATA_DIGEST_MISMATCH")
    roster = bytearray(row_count + 1)
    keys = {name: {} for name in names}
    counts = dict.fromkeys(names, 0)
    partitions = set()
    covered = 0
    for path, receipt in pairs:
        if (receipt.source_sha256 != source_sha or receipt.source_rows != row_count
                or receipt.country_variable != partition_variable or receipt.country_key in partitions):
            _fail("COORDINATE_RECEIPT_SCOPE_MISMATCH")
        partitions.add(receipt.country_key)
        rows_read = 0
        with CountryReader(path, receipt, require_current=live) as reader:
            if reader.variables != physical:
                _fail("COORDINATE_PHYSICAL_INVENTORY_MISMATCH")
            for columns in reader.iter_columns(*names):
                rows = next(iter(columns.values())).row_ordinals
                for row in rows:
                    if not 1 <= row <= row_count or roster[row]:
                        _fail("COORDINATE_ROSTER_OVERLAP_OR_ESCAPE")
                    roster[row] = 1
                rows_read += len(rows)
                for name, column in columns.items():
                    if column.row_ordinals != rows or len(column.codes) != len(rows):
                        _fail("COORDINATE_COLUMN_CENSUS_MISMATCH", name)
                    # Codes are authenticated by CountryReader. One witness per
                    # used code suffices, without decoding repeated raw cells.
                    multiplicity = Counter(column.codes)
                    offsets = {code: offset for offset, code in enumerate(column.codes)}
                    for code, offset in offsets.items():
                        cell = column.cell_at(offset, names[name], name)
                        if cell.missing_state is PhysicalMissingState.OBSERVED_STORAGE_VALUE:
                            continue
                        counts[name] += multiplicity[code]
                        key = physical_value_binding_key(cell.raw_value, cell.missing_state,
                                                         cell.source_missing_declaration)
                        if key not in keys[name]:
                            if len(keys[name]) >= max_keys_per_slot:
                                _fail("COORDINATE_HOLD_KEY_LIMIT", name)
                            keys[name][key] = cell
        if rows_read != receipt.country_rows:
            _fail("COORDINATE_PARTITION_ROW_CENSUS")
        covered += rows_read
        if require_current() is not True:
            _fail("COORDINATE_SOURCE_CURRENTNESS_REQUIRED")
    if covered != row_count:
        _fail("COORDINATE_INCOMPLETE_SOURCE_ROSTER")
    # Use the existing exact hold compiler; these are physical keys only,
    # not qualified coordinate sections or owner permissions.
    bindings = {name: compile_coordinate_physical_holds(
        {"slot": {"ordinal": ordinal, "name": name}, "copy_observed_raw": True},
        keys[name].values())["values"] for name, ordinal in names.items()}
    return {"source_sha256": source_sha, "config_sha256": expected_config_sha256,
            "receipt_set_sha256": expected_receipts_sha256,
            "rows": covered, "partitions": len(partitions), "slots": len(names),
            "physical_inventory_sha256": canonical_sha256(sorted(physical.items())),
            "selected_slots": dict(names),
            "nonobserved_counts": counts, "bindings": bindings,
            "authority_issued": False}


__all__ += ["collect_carrier_coordinate_holds"]


def apply_carrier_coordinate_holds(document: Mapping[str, Any], report: Mapping[str, Any], *,
                                   expected_config_sha256: str, expected_report_sha256: str,
                                   expected_receipts_sha256: str) -> dict[str, Any]:
    """Consume physical evidence into existing qualified raw-copy rules only.

    Reusable across semantic successors of the same exact source and physical
    carrier inventory. Never creates an owner, changes an existing rule, or
    turns an unresolved physical state into a positive semantic fact.
    """
    from rawlsing_next.pre553_r157_projection_adapter import validate_source_config, _coordinate_value_rule
    from rawlsing_next.pre553_source_backed_c11_facade import physical_value_binding_key
    if canonical_sha256(document) != _sha(expected_config_sha256, "config"):
        _fail("COORDINATE_CONFIG_PIN_MISMATCH")
    if canonical_sha256(report) != _sha(expected_report_sha256, "report"):
        _fail("COORDINATE_REPORT_PIN_MISMATCH")
    validate_source_config(document)
    physical = {x["ordinal"]: x["name"] for x in document["physical_slots"]}
    binding = document["binding"]
    if (binding["identity_class"] != "ORIGINAL_SOURCE"
            or binding["source_sha256"] != report["source_sha256"]
            or binding["row_count"] != report["rows"]
            or canonical_sha256(sorted(physical.items())) != report["physical_inventory_sha256"]
            or report["receipt_set_sha256"] != _sha(expected_receipts_sha256, "receipts")
            or report.get("authority_issued") is not False):
        _fail("COORDINATE_REPORT_SOURCE_SCOPE_MISMATCH")
    selected = report["selected_slots"]
    if (set(selected) != set(report["bindings"]) or len(selected) != report["slots"]
            or any(type(i) is not int or physical.get(i) != n for n, i in selected.items())):
        _fail("COORDINATE_REPORT_SLOT_MISMATCH")
    out = copy.deepcopy(dict(document))
    consumed = set()
    added = 0
    for section in out["coordinate_slots"]:
        name, ordinal = section["slot"]["name"], section["slot"]["ordinal"]
        if section.get("copy_observed_raw") is not True or name not in selected:
            continue
        if selected[name] != ordinal:
            _fail("COORDINATE_REPORT_SLOT_MISMATCH", name)
        consumed.add(name)
        rules = section.get("values", [])
        keys = {_coordinate_value_rule(rule, "prior").physical_key for rule in rules}
        new = {}
        for rule in report["bindings"][name]:
            parsed = _coordinate_value_rule(rule, "physical_hold")
            if (rule["missing_state"] == PhysicalMissingState.OBSERVED_STORAGE_VALUE.value
                    or parsed.coordinate_state != "INVALID_UNRESOLVED"
                    or parsed.canonical_value is not None or parsed.extra_authority_refs):
                _fail("COORDINATE_REPORT_NOT_PHYSICAL_HOLD", name)
            key = physical_value_binding_key(rule["raw_value"], rule["missing_state"],
                                             rule.get("source_missing_declaration"))
            if key != parsed.physical_key:
                _fail("COORDINATE_REPORT_KEY_MISMATCH", name)
            if key not in keys:
                new[key] = copy.deepcopy(rule)
        if new:
            section["values"] = rules + [new[key] for key in sorted(new)]
        added += len(new)
    if added:
        out["config_revision"] += 1
        out.setdefault("notes", []).append("COORDINATE_PHYSICAL_HOLD_SUCCESSOR|report_sha256=" + expected_report_sha256)
        out["evidence"]["pinned_inputs"].append({"kind": "COORDINATE_PHYSICAL_HOLD_REPORT", "sha256": expected_report_sha256})
        validate_source_config(out)
    return {"document": out, "added_bindings": added, "consumed_slots": sorted(consumed),
            "unconsumed_slots": sorted(set(selected) - consumed), "authority_issued": False}


__all__ += ["apply_carrier_coordinate_holds"]
