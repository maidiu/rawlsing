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

from rawlsing_next.pre553_physical_decoder import PhysicalMissingState, classify_physical_value


COMPILER_ID = "PYAT_R157_NATIVE_MAPPING_METADATA_COMPILER@1.0.0"
DERIVATION_SCHEMA = "PYAT_R157_SOURCE_CONFIGURATION_MAPPING_DERIVATION@1.0.0"
CONFIG_SCHEMA = "PYAT_R157_SOURCE_CONFIGURATION@1.0.0"
SUCCESSOR_NOTE_PREFIX = "MAPPING_METADATA_SUCCESSOR|"
MAX_DECLARED_RANGE_POINTS = 10_000

_RANGE_STATE = PhysicalMissingState.FORMAT_USER_MISSING_RANGE.value
_DISCRETE_STATE = PhysicalMissingState.FORMAT_USER_MISSING_VALUE.value
_OBSERVED_STATE = PhysicalMissingState.OBSERVED_STORAGE_VALUE.value
_SYSTEM_STATE = PhysicalMissingState.SYSTEM_MISSING.value
_EXTENDED_STATE = PhysicalMissingState.FORMAT_EXTENDED_MISSING.value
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
    "ELICITED_REFUSAL_NOT_USER_MISSING",
    "EXACT_EPISTEMIC_NOT_SURE_NOT_USER_MISSING",
    "NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD",
})
_SOURCE_ISSUE_REASONS = {
    "NATIVE_USER_MISSING_WITHOUT_NATIVE_LABEL": "UNLABELLED_DECLARED_MISSING",
    "NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD": "SEMANTIC_HOLD",
    "SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD": "SEMANTIC_HOLD",
    "SOURCE_SPECIFIC_SEMANTIC_LIMIT__HELD": "SEMANTIC_HOLD",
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
        def unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
            result: dict[str, Any] = {}
            for key, item in pairs:
                if key in result:
                    _fail("DUPLICATE_METADATA_JSON_KEY", f"{path}: {key}")
                result[key] = item
            return result

        def reject_constant(token: str) -> Any:
            _fail("NON_FINITE_METADATA_JSON", f"{path}: {token}")

        try:
            return json.loads(text, object_pairs_hook=unique_pairs,
                              parse_constant=reject_constant)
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
    text = (
        value.lower()
        .replace("\u00b4", "'")
        .replace("\u2019", "'")
        .replace("\u0060", "'")
        .replace("\u2018", "'")
    )
    return " ".join(text.split())


_DECLARED_MISSING_OFF_SCALE_SPECIAL_EXACT = frozenset({
    "none", "ninguno", "ninguna", "no studies", "respondent is studying",
    "i don't have a job", "see codebook", "can't choose", "cannot choose",
    "none of these", "no substance in answer", "don't remember", "can't remember",
    "no record", "insufficient info",
})

_SUBSTANTIVE_PARTIAL_QUALIFIER_RE = re.compile(
    r"(?:"
    r"don't know, no way to find out"
    r"|\b(?:don't|dont|do not|does not|doesn't)\s+know\s+(?:which|when|how\s+long)\b"
    r"|(?:,\s*)(?:don't\s+know|no\s+answer)\s+year\b"
    r"|\b(?:not\s+)?found,\s*(?:no\s+answer|iap|inap|dk|don't\s+know)\b"
    r"|\b1\s+or\s+more,\s*number\s+unknown\b"
    r"|\bnot\s+married,\s*missing\s+on\s+cohabitating\b"
    r"|\bnames\s+two\s+or\s+more\s+countries,\s*can't\s+choose\b"
    r"|\b(?:correct|wrong)\s*-\s*don't\s+know\b"
    r"|\brefused\s+phone\s+number\b"
    r"|\band\s+(?:don't|dont|do not|does not|doesn't)\s+know\s+if\b.*$"
    r"|\bnot\s+available\s+where\s+i\s+(?:live|shop)\b"
    r"|agnostic\s*\(\s*do\s+not\s+know\s+if\s+there\s+is\s+a\s+god\s*\)"
    r"|\b(?:don't|dont|do\s+not|does\s+not|doesn't)\s+know\s+(?:how\s+to\s+(?:get|pay|report)\b|how\s+(?:taxes|money)\s+will\s+be\s+used\b|much\s+about\s+their\s+political\s+views\b)"
    r"|\bcriminal\s+unknown\b"
    r"|\brefusal\s+to\s+pay\b"
    r")"
)

_REFUSAL_WORD_RE = re.compile(
    r"(?:\brefused\b|\brefusal\b|\brefusals\b|\brefuses\b|\brefusing\b|\brefuse\s+to\b"
    r"|\bdeclin(?:e|ed|es|ing)\s+to\s+(?:answer|respond)\b)"
)


def _response_state_from_label(label: str) -> str:
    text = _normalise_label_text(label)
    if text in ("uncodeable", "not imputable"):
        return "SOURCE_SPECIFIC_SPECIAL"
    probe = _SUBSTANTIVE_PARTIAL_QUALIFIER_RE.sub("", text).strip()
    if not probe:
        return "SUBSTANTIVE_RESPONSE"
    # Guard parborn partial parental knowledge where at least one parent's status is known (yes/no)
    if ("mother" in probe and "father" in probe
            and any(w in probe for w in (" yes", " no"))):
        return "SUBSTANTIVE_RESPONSE"
    has_compound_abbrev = any(tok in probe for tok in (
        "ns/nc", "ns / nc", "dnk/dna", "dnk / dna", "dk/na", "dk / na",
        "dk, na, iap", "dk,na,iap",
    ))
    has_dk = any(tok in probe for tok in (
        "don't know", "dont know", "do not know", "does not know", "doesn't know",
        "no sabe",
    )) or has_compound_abbrev
    has_refusal = bool(_REFUSAL_WORD_RE.search(probe)) or any(
        tok in probe for tok in ("rechaz", "se niega")
    )
    has_no_answer = any(tok in probe for tok in (
        "no answer", "no asnwer", "no response", "don't answer", "dont answer", "do not answer",
        "does not answer", "doesn't answer", "does not respond",
        "no contesta", "no responde",
    ))
    has_compound_dk_partner = any(tok in probe for tok in (
        "incl. missing", "no further answer", "don't understand", "dont understand", "do not understand",
    ))
    if (has_dk and (has_no_answer or has_refusal or has_compound_dk_partner)) or has_compound_abbrev:
        return "SOURCE_SPECIFIC_SPECIAL"
    if any(tok in probe for tok in (
        "person not known", "doesn't have these services", "does not have these services",
    )):
        return "SOURCE_SPECIFIC_SPECIAL"
    if has_dk:
        return "DK"
    if has_refusal:
        return "REFUSAL"
    if has_no_answer:
        return "MISSING"
    if ("not applicable" in probe or "inapplicable" in probe
            or "no applicable" in probe or "not aplicable" in probe or "not applicab\u00f1e" in probe
            or "no aplica" in probe or "no aplicable" in probe
            or re.search(r"\b(?:inap|iap)\b", probe)):
        return "INAPPLICABLE"
    if ("not asked" in probe or "not available in this year" in probe
            or "not available in this release" in probe or "not available in this wave" in probe
            or "skipped on web" in probe or "no preguntada" in probe or "no preguntado" in probe):
        return "NOT_ASKED"
    if ("missing" in probe or "mising" in probe or "misisng" in probe or "mssing" in probe
            or "unknown" in probe or "no data" in probe
            or "no documentado" in probe or "sin dato" in probe or "no disponible" in probe):
        return "MISSING"
    return "SUBSTANTIVE_RESPONSE"


def _uniformization_hold(row, var_name, operations):
    """Honor the documentary successor's explicit operation-specific holds.

    A candidate may preserve an unresolved value without granting use. This
    gate is shared by metadata and continuing received-OD compilation.
    """
    contract = row.get("uniform_contract")
    if contract in (None, ""):
        if row.get("uniformization_holds_json") not in (None, ""):
            _fail("UNIFORMIZATION_HOLD_WITHOUT_CONTRACT", var_name)
        return
    if contract != "GOLDDUST_ALIGNED_MINE_FIELD@1-candidate":
        _fail("UNIFORMIZATION_CONTRACT_UNSUPPORTED", var_name)
    holds = _json_value(row.get("uniformization_holds_json"), var_name, None)
    if not isinstance(holds, list):
        _fail("UNIFORMIZATION_HOLDS_REQUIRED", var_name)
    for hold in holds:
        if (not isinstance(hold, Mapping) or hold.get("operation") not in
                {"native_declaration_compile", "semantic_compile", "effective_projection"}
                or not isinstance(hold.get("reason"), str) or not hold["reason"]):
            _fail("UNIFORMIZATION_HOLD_INVALID", var_name)
    for hold in holds:
        if hold["operation"] in operations:
            _fail("UNIFORMIZATION_OPERATION_HELD", f"{var_name}: {hold['operation']}: {hold['reason']}")


def _typed_context(row, var_name):
    _uniformization_hold(row, var_name, {"native_declaration_compile"})
    value = _json_value(row.get("native_missing_declarations_json"), var_name, None)
    if not isinstance(value, Mapping) or value.get("kind") != "typed_declarations":
        return None
    if set(value) != {"kind", "source_format", "value_type", "declarations"}:
        _fail("TYPED_DECLARATION_SHAPE", var_name)
    if value["source_format"] not in ("SAV", "DTA") or value["value_type"] not in ("numeric", "string"):
        _fail("TYPED_DECLARATION_FORMAT_OR_TYPE", var_name)
    return value


def _typed_code(raw, path, ctx=None, *, label_key=False):
    if ctx is None:
        return _number(raw, path)
    if ctx["value_type"] == "string":
        if not isinstance(raw, str):
            _fail("TYPED_STRING_REQUIRED", path)
        return raw
    if ctx["source_format"] == "DTA" and isinstance(raw, str):
        # Stata label keys can be written '.a'; the selected reader emits 'a'.
        # This equivalence is only a dictionary lookup, never a physical key rewrite.
        if re.fullmatch(r"[a-z]", raw):
            return raw
        if label_key and re.fullmatch(r"\.[a-z]", raw):
            return raw[1:]
    if not label_key and isinstance(raw, str):
        _fail("TYPED_NUMERIC_STORAGE_REQUIRED", path)
    return _number(raw, path)


def _typed_sort(raw):
    return (1, raw) if isinstance(raw, str) else (0, raw)


def _typed_declarations(ctx, var_name):
    entries = ctx["declarations"]
    if not isinstance(entries, list):
        _fail("TYPED_DECLARATIONS_NOT_LIST", var_name)
    result = []
    for item in entries:
        item = _mapping(item, var_name)
        kind = item.get("kind")
        if ctx["source_format"] == "DTA":
            # Stata format has no SAV user-missing points/ranges.  An empty
            # list is admitted only against independently selected probe metadata.
            if ctx["value_type"] != "numeric" or kind != "extended":
                _fail("TYPED_DTA_DECLARATION_KIND", var_name)
        elif ctx["value_type"] != "string" or kind != "discrete":
            _fail("TYPED_SAV_DECLARATION_KIND", var_name)
        if kind == "extended":
            if set(item) != {"kind", "reader_token", "stata_token"}:
                _fail("TYPED_EXTENDED_SHAPE", var_name)
            token = item["reader_token"]
            if not isinstance(token, str) or not re.fullmatch(r"[a-z]", token) or item["stata_token"] != "."+token:
                _fail("TYPED_EXTENDED_TOKEN_CONFLICT", var_name)
            result.append(dict(item))
        else:
            if set(item) != {"kind", "value"} or not isinstance(item["value"], str):
                _fail("TYPED_STRING_DECLARATION_SHAPE", var_name)
            result.append(dict(item))
    if ctx["source_format"] == "SAV" and len(result) > 3:
        _fail("TYPED_SAV_STRING_ARITY", var_name)
    if len({canonical_sha256(x) for x in result}) != len(result):
        _fail("TYPED_DECLARATION_DUPLICATE", var_name)
    return tuple(result)


def _validate_typed_context(row, slot, identity):
    name = row["var_name"]
    ctx = _typed_context(row, name)
    if ctx is None:
        return None
    if ctx["source_format"] != identity.get("source_format"):
        _fail("TYPED_SOURCE_FORMAT_CONFLICT", name)
    is_string = str(slot.get("storage_type")).lower() in {"string", "str"}
    if is_string != (ctx["value_type"] == "string") or (not is_string and slot.get("storage_type") not in {"double", "float", "int8", "int16", "int32"}):
        _fail("TYPED_STORAGE_TYPE_CONFLICT", name)
    # In this bounded entrance the independently pinned parent owns observed
    # native declaration incidence. Do not accept candidate assertions of absence.
    if slot.get("missing_declarations") is None:
        _fail("TYPED_PHYSICAL_DECLARATION_EVIDENCE_REQUIRED", name)
    _validate_declarations_against_physical(slot, name, _typed_declarations(ctx, name), typed=True)
    return ctx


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
    ctx = _typed_context(row, var_name)
    if ctx is not None:
        if row.get("native_missing_kind") not in (None, "typed_declarations"):
            _fail("CODEBOOK_MISSING_KIND_CONFLICT", var_name)
        result = _typed_declarations(ctx, var_name)
        # If this redundant legacy column is supplied, it must carry the exact
        # reader tokens, not a possible-format vocabulary or numeric aliases.
        points = _json_value(row.get("native_missing_values_json"), var_name, None)
        expected = [d.get("reader_token", d.get("value")) for d in result]
        if points is not None and points != expected:
            _fail("TYPED_MISSING_VALUES_CONFLICT", var_name)
        return result
    if kind not in _RAW_TYPE_BY_KIND:
        _fail("CODEBOOK_MISSING_KIND_UNKNOWN", f"{var_name}: {kind!r}")
    native_kind = row.get("native_missing_kind")
    if native_kind is not None and native_kind != kind:
        _fail("CODEBOOK_MISSING_KIND_CONFLICT", var_name)
    raw_type = declaration.get("raw_type")
    if raw_type is not None:
        if isinstance(raw_type, bool) or not isinstance(raw_type, int):
            _fail("CODEBOOK_MISSING_RAW_TYPE_INVALID", var_name)
        valid_raw_types = (1, 2, 3) if kind == "discrete" else (_RAW_TYPE_BY_KIND[kind],)
        if raw_type not in valid_raw_types:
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
        # Positive SAV record type 2 counts disjoint points, not range endpoints.
        # Keep the previously supported implicit single-point declaration; a
        # multiple-point declaration must carry its exact positive record count.
        arity = 1 if raw_type is None else raw_type
        if len(declared_values) != arity:
            _fail("CODEBOOK_DISCRETE_ARITY_INVALID", var_name)
        if len(set(declared_values)) != arity:
            _fail("CODEBOOK_DISCRETE_DUPLICATE_POINT", var_name)
        return tuple({"kind": "discrete", "value": value} for value in declared_values)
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
        # Preserve the native ordered pair, including the shadowed point.
        # No generic overlap admission: explicit native order policy, raw
        # record count and independent ordered physical parent required.
        if (raw_type != -3 or declaration.get("overlap_policy") != "NATIVE_RANGE_FIRST_REDUNDANT_POINT"
                or set(declaration) != {"kind", "raw_type", "values", "overlap_policy"}):
            _fail("CODEBOOK_RANGE_AND_DISCRETE_OVERLAP", var_name)
    return (
        {"kind": "range", "lo": lo, "hi": hi},
        {"kind": "discrete", "value": discrete},
    )


def _codebook_labels(row: Mapping[str, Any], var_name: str) -> dict[float, str]:
    ctx = _typed_context(row, var_name)
    raw = _json_value(
        row.get("native_value_labels_json"),
        f"{var_name}.native_value_labels_json",
        default={},
    )
    labels = _mapping(raw, f"{var_name}.native_value_labels_json")
    result: dict[float, str] = {}
    for key, label in labels.items():
        value = _typed_code(key, f"{var_name}.native_value_labels_json key", ctx, label_key=True)
        if value in result:
            _fail("CODEBOOK_DUPLICATE_NUMERIC_LABEL", var_name)
        if not isinstance(label, str):
            _fail("CODEBOOK_LABEL_NOT_TEXT", var_name)
        result[value] = label
    return result


def _codebook_dispositions(row: Mapping[str, Any], var_name: str) -> dict[float, str]:
    ctx = _typed_context(row, var_name)
    raw = _json_value(
        row.get("special_state_dispositions_json"),
        f"{var_name}.special_state_dispositions_json",
        default={},
    )
    dispositions = _mapping(raw, f"{var_name}.special_state_dispositions_json")
    result: dict[float, str] = {}
    for key, disposition in dispositions.items():
        value = _typed_code(key, f"{var_name}.special_state_dispositions_json key", ctx, label_key=True)
        if value in result:
            _fail("CODEBOOK_DUPLICATE_DISPOSITION", var_name)
        if not isinstance(disposition, str) or disposition not in _SPECIAL_DISPOSITIONS:
            _fail("CODEBOOK_SPECIAL_DISPOSITION_UNKNOWN", f"{var_name}: {disposition!r}")
        if disposition in {"ELICITED_REFUSAL_NOT_USER_MISSING", "EXACT_EPISTEMIC_NOT_SURE_NOT_USER_MISSING"}:
            expected = "REFUSAL_NOT_NATIVE_USER_MISSING" if disposition == "ELICITED_REFUSAL_NOT_USER_MISSING" else "Not sure"
            legacy = _json_value(row.get("legacy_special_state_dispositions_json"), var_name, {})
            if row.get("uniform_contract") != "GOLDDUST_ALIGNED_MINE_FIELD@1-candidate" or not isinstance(legacy, Mapping) or legacy.get(key) != expected:
                _fail("EXPLICIT_NATIVE_DISPOSITION_PREDECESSOR_REQUIRED", f"{var_name}: {key}")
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
    ctx = _typed_context(row, var_name)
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
        code = _typed_code(issue.get("code"), f"{path}.code", ctx, label_key=True)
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


_EXPLICIT_ELICITED_UNCERTAINTY_SPECIAL_LABELS = frozenset({
    "can't choose", "cannot choose", "unclassifiable/can't choose",
    "hard to say", "can't remember", "don't remember", "nothing/can't say",
})

_EXPLICIT_NAMED_CATEGORY_SPECIAL_LABELS = frozenset({
    "do not understand", "do not understand question", "do not understand the question",
    "don't understand the question", "don not understand the question",
    "do not understand question/democracy",
    "do not understand question /do not understand what 'democracy' is",
    "don't understand/indifferent",
    "can't determine", "could not determine",
    "no further reply", "no further response",
})


def _explicit_literal_state(label, disposition):
    # Exact disposition + literal conjunction, not a generic substring rule.
    # These acquired alternatives are otherwise misclassified as substantive.
    if label is None:
        return None
    norm = _normalise_label_text(label)
    if disposition == "EXACT_EPISTEMIC_NOT_SURE_NOT_USER_MISSING" and norm == "not sure":
        return "DK"
    if disposition == "ELICITED_REFUSAL_NOT_USER_MISSING" and norm == "decline to answer":
        return "REFUSAL"
    if disposition == "ELICITED_UNCERTAINTY_NOT_USER_MISSING" and norm in _EXPLICIT_ELICITED_UNCERTAINTY_SPECIAL_LABELS:
        return "SOURCE_SPECIFIC_SPECIAL"
    if disposition == "NAMED_CATEGORY_NOT_USER_MISSING" and norm in _EXPLICIT_NAMED_CATEGORY_SPECIAL_LABELS:
        return "SOURCE_SPECIFIC_SPECIAL"
    return None


def _historical_1476_response_state_from_label(label: str) -> str:
    """Historical #1476 (d9a0b3779ff4) label precedence for frozen accepted_objects receipts."""
    text = label.lower().replace("\u00b4", "'").replace("\u2019", "'")
    text = " ".join(text.split())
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


def _historical_1476_semantic_state_from_exact_label(
    label: str | None, *, declared_missing: bool, disposition=None
) -> tuple[str, str]:
    """Preserve exact #1476 slot semantics on historical accepted_objects EffectiveOD receipts."""
    if label is not None:
        explicit = _explicit_literal_state(label, disposition) if not declared_missing else None
        if explicit is not None:
            return explicit, "EXACT_EXPLICIT_NATIVE_DISPOSITION"
        derived = _historical_1476_response_state_from_label(label)
        if derived == "SUBSTANTIVE_RESPONSE":
            return "INVALID_UNRESOLVED", "EXACT_LABEL_DOES_NOT_DECLARE_SPECIAL_STATE"
        return derived, "EXACT_NATIVE_LABEL"
    if declared_missing:
        return "MISSING", "DECLARED_USER_MISSING_WITHOUT_NATIVE_LABEL"
    return "INVALID_UNRESOLVED", "NO_NATIVE_LABEL"


def _semantic_state_from_exact_label(label: str | None, *, declared_missing: bool, disposition=None) -> tuple[str, str]:
    """Return (response_state, disposition) without a numeric-code convention.

    A recognized exact special label may be promoted.  A generic category
    label on an observed non-substantive value is not evidence that the parent
    state was correct, so it is withheld.  Declared user-missing values with
    no label retain the generic MISSING state because the native declaration
    itself is exact and no specific meaning is invented.
    """
    if label is not None:
        explicit = _explicit_literal_state(label, disposition) if not declared_missing else None
        if explicit is not None:
            return explicit, "EXACT_EXPLICIT_NATIVE_DISPOSITION"
        derived = _response_state_from_label(label)
        if derived == "SUBSTANTIVE_RESPONSE":
            norm_lbl = _normalise_label_text(label)
            if declared_missing and norm_lbl in _DECLARED_MISSING_OFF_SCALE_SPECIAL_EXACT:
                return "SOURCE_SPECIFIC_SPECIAL", "EXACT_DECLARED_MISSING_OFF_SCALE_SPECIAL"
            if declared_missing and "not available" in norm_lbl:
                return "NOT_ASKED", "EXACT_NATIVE_LABEL"
            return "INVALID_UNRESOLVED", "EXACT_LABEL_DOES_NOT_DECLARE_SPECIAL_STATE"
        return derived, "EXACT_NATIVE_LABEL"
    if declared_missing:
        return "MISSING", "DECLARED_USER_MISSING_WITHOUT_NATIVE_LABEL"
    return "INVALID_UNRESOLVED", "NO_NATIVE_LABEL"


def _declaration_for(raw: float, declarations: Sequence[Mapping[str, Any]]) -> Mapping[str, Any] | None:
    # Same physical classifier used by the actual decoder, not a second
    # implementation of missingness.
    return classify_physical_value(raw, tuple(declarations))[1]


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
    ctx = _typed_context(row, var_name)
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
        code = _typed_code(entry["code"], f"{var_name}.csv_only_labels_json.code", ctx, label_key=True)
        native_user_missing = entry["native_user_missing"]
        if not isinstance(native_user_missing, bool):
            _fail("CSV_ONLY_LABEL_FLAG_INVALID", var_name)
        inside = _declaration_for(code, declarations) is not None
        if native_user_missing and not inside:
            _fail("CSV_ONLY_LABEL_MISSING_WITHOUT_DECLARATION", f"{var_name}: {code}")
        if inside and not native_user_missing:
            _fail("CSV_ONLY_LABEL_CONTRADICTS_DECLARATION", f"{var_name}: {code}")


def _physical_labels(slot: Mapping[str, Any], var_name: str, ctx=None) -> dict[Any, str]:
    raw = slot.get("value_labels")
    if raw is None:
        return {}
    labels = _mapping(raw, f"{var_name}.physical.value_labels")
    result: dict[float, str] = {}
    for key, label in labels.items():
        value = _typed_code(key, f"{var_name}.physical.value_labels key", ctx, label_key=True)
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
    ctx=None,
) -> None:
    physical = _physical_labels(slot, var_name, ctx)
    if set(physical) != set(labels):
        _fail("CODEBOOK_PHYSICAL_LABEL_KEYS_CONFLICT", var_name)
    for raw, label in labels.items():
        if (physical[raw] != label if ctx is not None else physical[raw].strip() != label.strip()):
            _fail("CODEBOOK_PHYSICAL_LABEL_TEXT_CONFLICT", f"{var_name}: {raw}")


def _normalise_declaration_item(value: Any, path: str, *, typed=False) -> dict[str, Any]:
    item = _mapping(value, path)
    kind = item.get("kind")
    if kind == "range":
        return {
            "kind": "range",
            "lo": _number(item.get("lo"), f"{path}.lo"),
            "hi": _number(item.get("hi"), f"{path}.hi"),
        }
    if kind == "discrete":
        raw = item.get("value")
        return {"kind": "discrete", "value": raw if typed and isinstance(raw, str) else _number(raw, f"{path}.value")}
    if kind == "extended" and typed:
        # Reuse the same exact decoder-native representation as the new input.
        return _typed_declarations({"source_format":"DTA", "value_type":"numeric", "declarations":[item]},path)[0]
    _fail("PHYSICAL_MISSING_DECLARATION_KIND_UNSUPPORTED", f"{path}: {kind!r}")
    raise AssertionError("unreachable")


def _normalise_existing_declarations(value: Any, var_name: str, *, typed=False) -> tuple[dict[str, Any], ...]:
    if value is None:
        return ()
    if typed and not isinstance(value, list):
        _fail("TYPED_PARENT_DECLARATION_LIST_REQUIRED", var_name)
    if isinstance(value, list):
        result = tuple(_normalise_declaration_item(item, f"{var_name}.physical.missing_declarations", typed=typed) for item in value)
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
    *, typed=False,
) -> None:
    raw_existing = slot.get("missing_declarations")
    # Null/absent means the indexed parent has not supplied a declaration.
    # An explicit empty declaration is a statement of absence, not a wildcard.
    overlap = (len(declarations) == 2 and declarations[0]["kind"] == "range"
               and declarations[1]["kind"] == "discrete"
               and isinstance(declarations[1]["value"], (int,float))
               and declarations[0]["lo"] <= declarations[1]["value"] <= declarations[0]["hi"])
    if overlap:
        if not isinstance(raw_existing, list):
            _fail("OVERLAP_ORDERED_NATIVE_PARENT_REQUIRED", var_name)
        existing = _normalise_existing_declarations(raw_existing, var_name, typed=typed)
        if tuple(map(_canonical_declaration, existing)) != tuple(map(_canonical_declaration, declarations)):
            _fail("OVERLAP_NATIVE_ORDER_OR_DECLARATION_CONFLICT", var_name)
        return
    if raw_existing is None:
        return
    existing = _normalise_existing_declarations(raw_existing, var_name, typed=typed)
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
            raw = declaration["value"]
            values.add(raw if isinstance(raw, str) else float(raw))
        elif declaration["kind"] == "extended":
            values.add(declaration["reader_token"])
        else:
            _fail("DECLARED_BINDING_KIND_UNSUPPORTED", f"{var_name}: {declaration['kind']!r}")
    return sorted(values, key=_typed_sort)


def _physical_binding_state(
    raw: float,
    declarations: Sequence[Mapping[str, Any]],
) -> tuple[str, Mapping[str, Any] | None]:
    state, declaration = classify_physical_value(raw, tuple(declarations))
    return state.value, declaration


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
    _uniformization_hold(row, var_name, {"semantic_compile", "effective_projection"})
    ctx = _typed_context(row, var_name)
    declarations = _codebook_declarations(row, var_name)
    labels = _codebook_labels(row, var_name)
    dispositions = _codebook_dispositions(row, var_name)
    issues = _codebook_source_issues(row, var_name, labels, declarations, dispositions)
    _validate_special_dispositions(var_name, declarations, dispositions)
    for raw, disposition in dispositions.items():
        if disposition == "NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD" and not _is_semantic_hold(issues.get(raw)):
            _fail("CODEBOOK_HELD_DISPOSITION_REQUIRES_EXACT_ISSUE", f"{var_name}: {raw}")
        if disposition == "ELICITED_REFUSAL_NOT_USER_MISSING" and _explicit_literal_state(labels.get(raw), disposition) != "REFUSAL":
            _fail("CODEBOOK_UNSUPPORTED_ELICITED_REFUSAL", f"{var_name}: {raw}")
        if disposition == "EXACT_EPISTEMIC_NOT_SURE_NOT_USER_MISSING" and _explicit_literal_state(labels.get(raw), disposition) != "DK":
            _fail("CODEBOOK_UNSUPPORTED_EXPLICIT_EPISTEMIC", f"{var_name}: {raw}")
        if disposition == "ELICITED_UNCERTAINTY_NOT_USER_MISSING" and (
            raw not in labels or (_response_state_from_label(labels[raw]) == "SUBSTANTIVE_RESPONSE"
                                  and _explicit_literal_state(labels[raw], disposition) is None)
        ) and not _is_semantic_hold(issues.get(raw)):
            _fail("CODEBOOK_UNSUPPORTED_ELICITED_UNCERTAINTY", f"{var_name}: {raw}")
    _validate_csv_only_labels(row, var_name, declarations)
    _validate_labels_against_physical(physical_slot, var_name, labels, ctx)
    _validate_declarations_against_physical(physical_slot, var_name, declarations, typed=ctx is not None)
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
        elif not declared_missing and _explicit_literal_state(labels.get(raw_number), dispositions.get(raw_number)) is not None:
            after_response_state = _explicit_literal_state(labels.get(raw_number), dispositions.get(raw_number))
            disposition = "EXACT_EXPLICIT_NATIVE_DISPOSITION"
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
                labels.get(raw_number), declared_missing=declared_missing, disposition=dispositions.get(raw_number),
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
            if ctx is not None and not initial and (item.get("canonical_value") is not None or item.get("transform_authority_ref") is not None or item.get("extra_authority_refs")):
                _fail("AFFECTED_SEPARATE_AUTHORITY_RECONCILIATION", var_name)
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
        if ctx is None and (isinstance(raw, bool) or not isinstance(raw, (int, float))):
            _fail("RESPONSE_RAW_VALUE_NOT_NUMERIC", var_name)
        raw_number = _typed_code(raw, f"{var_name}.response.raw_value", ctx)
        if ctx is not None and ctx["source_format"] == "DTA" and ctx["value_type"] == "numeric" and isinstance(raw, str) and _declaration_for(raw, declarations) is None:
            _fail("TYPED_EXTENDED_TOKEN_NOT_IN_SELECTED_INCIDENCE", var_name)
        key = _typed_raw_key(raw)
        if key in seen_raw or (ctx is not None and raw_number in existing_numeric):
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
        if ctx is not None and physical_changed and (item.get("canonical_value") is not None or item.get("transform_authority_ref") is not None or item.get("extra_authority_refs")):
            _fail("AFFECTED_SEPARATE_AUTHORITY_RECONCILIATION", var_name)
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
        _typed_sort(item["raw_value"]) if item.get("raw_value") is not None else (0, 0.0),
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
            for raw, reason in sorted(issues.items(), key=lambda item: _typed_sort(item[0]))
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
    typed_coord_weight = {s["slot"]["name"] for k in ("coordinate_slots", "weight_slots") for s in document[k]}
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
        ctx = _validate_typed_context(row, payload, identity)
        native_decl = _json_value(row.get("native_missing_declarations_json"),var_name,None)
        overlap_policy = isinstance(native_decl, Mapping) and native_decl.get("overlap_policy") is not None
        if overlap_policy:
            if (identity.get("source_format") != "SAV" or payload.get("storage_type") != "double"
                    or key[1] in typed_coord_weight):
                _fail("OVERLAP_SOURCE_OR_ROLE_HELD",var_name)
            if not all((expected_parent_canonical_sha256, expected_source_sha256, expected_codebook_sha256)):
                _fail("OVERLAP_INDEPENDENT_INPUT_PINS_REQUIRED",var_name)
            if codebook_ref.get("row_hash") != canonical_sha256(row):
                _fail("OVERLAP_PARENT_ROW_HASH_CONFLICT",var_name)
        if ctx is not None:
            if key[1] in typed_coord_weight:
                _fail("TYPED_COORDINATE_OR_WEIGHT_HELD", var_name)
            if not all((expected_parent_canonical_sha256, expected_source_sha256, expected_codebook_sha256)):
                _fail("TYPED_INDEPENDENT_INPUT_PINS_REQUIRED", var_name)
            if codebook_ref.get("row_hash") != canonical_sha256(row):
                _fail("TYPED_PARENT_ROW_HASH_CONFLICT", var_name)
            _validate_labels_against_physical(payload, var_name, _codebook_labels(row,var_name), ctx)
        declarations = _codebook_declarations(row, var_name)
        _validate_declarations_against_physical(payload, var_name, declarations, typed=ctx is not None)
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


# Addition to rawlsing_next/pre553_source_mapping_metadata.py.
# All functions use incumbent compiler helpers and schema; no new authority.

def verify_effective_od_local_binding(document, extraction, *, expected_extraction_sha256,
                                      expected_config_sha256, expected_source_sha256,
                                      parent_document, expected_parent_sha256,
                                      expected_input_sha256=None):
    """Validate one externally pinned full-source H1/H2 extraction at native input.

    This is a source-local construction guard, not a scientific grant, comparison
    compiler, or a proof of downstream numerical consumption. Shared bodies are
    read once. Raw evidence remains untouched. More expressive operation authority
    requires the existing issuer, never this function.
    """
    def need(ok, reason, field=''):
        if not ok:
            _fail('EFFECTIVE_OD_' + reason, str(field))

    need(canonical_sha256(extraction) == expected_extraction_sha256, 'EXTRACTION_PIN')
    need(canonical_sha256(document) == expected_config_sha256, 'CONFIG_PIN')
    need(canonical_sha256(parent_document) == expected_parent_sha256, 'PARENT_CONFIG_PIN')
    need(parent_document['binding']==document['binding'] and parent_document['identity']==document['identity'], 'PARENT_SOURCE_IDENTITY')
    need(isinstance(extraction.get('receipt'), Mapping) and 'unreceived_pool_sha256' not in extraction, 'UNRECEIVED_POOL_SCOPE')
    if 'active_records' in extraction['receipt']['body']:
        # The exact selected parent + received extraction are the independent
        # incidence and decision determinants. Reproduce the compiled document
        # rather than accepting a candidate-controlled role/hold inventory.
        plan=document['evidence'].get('received_od')
        need(isinstance(plan,Mapping),'CONTINUING_COMPILED_PLAN_REQUIRED')
        need(document['binding']['source_sha256']==expected_source_sha256,'SOURCE_PIN')
        input_pins=[x.get('sha256') for x in document['evidence']['pinned_inputs']
                    if x.get('kind')=='RECEIVED_OD_EFFECTIVE_READER']
        plan_pins=[x.get('sha256') for x in document['evidence']['pinned_inputs']
                   if x.get('kind')=='RECEIVED_OD_COMPILED_PLAN']
        expected_input=plan.get('input_sha256') if expected_input_sha256 is None else expected_input_sha256
        need(isinstance(expected_input,str) and plan.get('input_sha256')==expected_input
             and input_pins==[expected_input]
             and plan_pins==[canonical_sha256(plan)],'CONTINUING_COMPILED_INPUT_PIN')
        r=extraction['receipt']
        result=_compile_continuing_received_od(copy.deepcopy(dict(parent_document)),extraction,
            expected_receipt_id=r['id'],expected_receipt_artifact_sha256=r['source_sha'],
            expected_documentary_codebook_sha256=extraction['scientific_edition'],input_sha256=expected_input)
        # Python equality collapses distinct canonical numeric representations.
        # Compare the already checked candidate pin to the reconstructed identity.
        need(expected_config_sha256==canonical_sha256(result['document']),
             'CONTINUING_SELECTED_PARENT_EFFECT_MISMATCH')
        return {'scope':'H1_H2_CONTINUING_SOURCE_STATIC_GUARD_NOT_NATIVE_AUTHORITY',
                'fields':result['fields'],'field_rule_refs':result['field_rule_refs'],
                'group_refs':result['group_memberships'],'shared_objects':result['objects'],
                'native_authority':'NOT_GRANTED'}

    # The independently pinned S3 resource, rather than the candidate's own
    # asserted role inventory, defines the native incidence to conserve in this
    # bounded source-local contract. It is not authority for stronger use.
    for section in ('authority','universe','respondents','slot_owner_sets','source_relations','replay'):
        need(document[section]==parent_document[section], 'UNAUTHORIZED_AUTHORITY_OR_INCIDENCE_CHANGE',section)
    # Applicable limitations are part of the independently selected incidence.
    # A newly selected competent parent may change them; the working candidate
    # may not drop or invent them under a prospective config repin.
    need(document['residuals']==parent_document['residuals'], 'RESIDUAL_SCOPE_CHANGED_OR_OMITTED')
    need(document['supported_scope']==parent_document['supported_scope'], 'SUPPORTED_SCOPE_CHANGED_OR_OMITTED')
    parent_items={i['source_variable_code']:i for i in parent_document['items']}
    need(len(parent_items)==len(parent_document['items']), 'PARENT_ITEM_CENSUS')
    parent_questions={q['item_evidence']['source_variable_code']:q for q in parent_document['questions']}
    parent_physical={p['name']:p for p in parent_document['physical_slots']}
    parent_slots={(kind,s['slot']['name']):s for kind in ('response','coordinate') for s in parent_document[kind+'_slots']}
    parent_routing={r['question_id']:r for r in parent_document['routing']}
    need(len(parent_routing)==len(parent_document['routing']), 'PARENT_ROUTING_CENSUS')
    need(document['binding']['source_sha256'] == expected_source_sha256
         == document['identity']['expected_source_sha256'], 'SOURCE_PIN')
    need(extraction['operation'] == 'source-local preparation'
         and extraction['native_authority'] == 'NOT_GRANTED', 'OPERATION_SCOPE')
    successor = extraction['documentary_successor']
    need(successor['selection'] == 'NOT_SELECTED_BY_THIS_READER', 'SELECTION_SCOPE')
    receipt = extraction['receipt']
    need(receipt['source_version_sha'] == extraction['scientific_edition'], 'RECEIPT_EDITION')
    fields, pool = extraction['fields'], extraction['objects']
    physical = {p['name']: p for p in document['physical_slots']}
    questions = {q['item_evidence']['source_variable_code']: q for q in document['questions']}
    need(len(physical) == len(document['physical_slots']) == len(questions)
         == len(document['questions']) and set(physical) == set(questions) == set(fields), 'FIELD_CENSUS')
    items = {q['source_variable_code']: q for q in document['items']}
    need(len(items) == len(document['items']) and set(items) == set(fields), 'ITEM_CENSUS')
    key_index = {(ob['stage'], ob['key']): rid for rid, ob in pool.items()}
    need(len(key_index) == len(pool), 'DUPLICATE_OBJECT_KEY')
    pin_rows = document['evidence']['pinned_inputs']
    def pin(kind, expected):
        matches = [r['sha256'] for r in pin_rows if r['kind'] == kind]
        need(matches == [expected], 'DOCUMENTARY_PIN', kind)
    # Existing S3 pin identities are reused, not made into another registry.
    pin('GOLDENMOP_S1_R3_CODEBOOK', successor['codebook_sha256'])
    pin('GOLDENMOP_S1_R3_RECEIPT', successor['receipt_sha256'])
    pin('GOLDENMOP_S1_FIELD_WVS_SCIENTIFIC_RECEIVING', successor['review_sha256'])
    nrefs = ngroups = nquals = nheld = 0
    constraints = {}
    for field, x in fields.items():
        need(x['disposition'] == 'SOURCE_STATIC_RECEIVED_INHERITANCE', 'UNRECEIVED_FIELD', field)
        q = questions[field]; p = physical[field]
        need(items[field]['limits']==parent_items[field]['limits'], 'ITEM_LIMITS_CHANGED_OR_OMITTED',field)
        pq = parent_questions[field]; pp = parent_physical[field]
        # Preserve native identity and existing selected occurrence scope.
        for name in ('question_id','native_question_ref','empirical_universe_ref','instrument_question_version',
                     'component_subitem_ref_or_typed_absence','semantic_authority_ref','topology_authority_ref'):
            need(q[name]==pq[name], 'NATIVE_QUESTION_IDENTITY_CHANGED',field+':'+name)
        for name in ('ordinal','name','storage_type','storage_width','original_type'):
            need(p[name]==pp[name], 'NATIVE_SLOT_IDENTITY_CHANGED',field+':'+name)
        need(q['item_evidence']['source_native_documentary']['empirical_roles']==pq['item_evidence']['source_native_documentary']['empirical_roles'], 'NATIVE_ROLE_SCOPE_CHANGED',field)
        d = q['item_evidence']['source_native_documentary']; refs = d['inherited_OD_references']
        row = x['documentary_successor_row']
        need(d['source_sha256'] == expected_source_sha256 and d['var_name'] == field
             and d['codebook_sha256'] == successor['codebook_sha256']
             and d['section1_receipt_sha256'] == successor['receipt_sha256']
             and d['codebook_row_sha256'] == canonical_sha256(row), 'DOCUMENTARY_BINDING', field)
        need(d['effective_question_text'] == row['question_text']
             == q['item_evidence']['question_text'] == items[field]['question_text']
             and d['documentary_note'] == row['note'], 'DOCUMENTARY_TEXT_OR_NOTE', field)
        need(p['codebook_mapping']['status'] == 'EXACT' and p['codebook_mapping']['var_name'] == field,
             'PHYSICAL_IDENTITY', field)
        # Match the *actual* field, rule and member identities against the
        # receipt-relative upstream requirements, not the candidate list.
        def ref(binding, rid):
            ob = pool[rid]
            need(binding['id'] == rid and binding['object_sha256'] == ob['object_sha256']
                 and binding['source_version_sha'] == ob['source_version_sha'] == extraction['scientific_edition']
                 and binding['grade'] == ob['grade'] == 'INHERITED_SCOPED_REVIEW_REFERENCE_NOT_REBOUND',
                 'SCIENTIFIC_REF', field)
        for stage in ('O','D'):
            rid = x['field_records'][stage]; ref(refs[stage],rid)
            b = pool[rid]['body']
            key = 'O_LEDGER:rules:' + b['rule'] if stage=='O' else 'D_LEDGER:rules:' + b['D_rule']
            ref(refs[stage+'_rule'], key_index[stage,key]); nrefs += 2
        groupids = {rid for rid in x['object_ids'] if any(s in pool[rid]['key'] for s in (':groups:', ':rank_groups:'))}
        grouprefs = {r['id']: r for r in refs['groups']}
        need(len(grouprefs)==len(refs['groups']) and set(grouprefs)==groupids, 'GROUP_EDGE_ANTI_JOIN',field)
        for rid,r in grouprefs.items():
            ref(r,rid); ngroups+=1
        b = pool[x['field_records']['D']]['body']; oldrow=x['row']
        need(b['field']==field and b['native_labels_sha256']==canonical_sha256(json.loads(oldrow['native_value_labels_json']))
             and b['native_missing_declaration']==json.loads(oldrow['native_missing_declarations_json']),
             'D_NATIVE_DICTIONARY',field)
        # D records deliberately do not assert exhaustive observed domains.
        # Only the explicit, acquired special-state/hold meanings are enforced.
        labels = json.loads(oldrow['native_value_labels_json'])
        numeric = p['storage_type'] == 'double'
        norm = float if numeric else str
        source_labels = {norm(k):v for k,v in labels.items()}
        actual_labels = {norm(k):v for k,v in (p.get('value_labels') or {}).items()}
        need(set(source_labels)==set(actual_labels) and all(source_labels[k].strip()==actual_labels[k].strip() for k in source_labels), 'NATIVE_LABELS_CHANGED',field)
        # The incumbent compiler already owns physical missing declaration normalization.
        if numeric:
            declarations = _codebook_declarations(oldrow, field)
            _validate_declarations_against_physical(p, field, declarations)
            need(sorted(map(_canonical_declaration, _normalise_existing_declarations(p.get('missing_declarations'),field)))==sorted(map(_canonical_declaration,declarations)), 'PHYSICAL_DECLARATION_OMITTED',field)
        else:
            declarations = ()
        roles = {norm(k):v for k,v in b['state_roles'].items()}
        issues = {norm(i['code']):i['reason'] for i in json.loads(oldrow['native_source_issues_json'])}
        explicit_holds = {k for k,v in roles.items() if v=='NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD'}
        explicit_holds |= {k for k,v in issues.items() if _is_semantic_hold(v)}
        qual = x['documentary_qualification']
        nquals += qual is not None
        nheld += bool(qual and qual['S_literal_domain']!='EXACT_HISTORICAL_DOMAIN')
        constraints[field]=(norm, source_labels, roles, explicit_holds, declarations, qual)
    # No stronger authority is manufactured by this H1/H2-only entrance. The
    # existing separately issued route/role/weight mechanisms remain owners.
    need(not document['weight_slots'], 'WEIGHT_AUTHORITY_REQUIRED')
    for q in questions.values():
        need(q['canonical_question_ref_or_typed_absence'].get('typed_absence_state')=='NOT_AUTHORIZED',
             'CANONICAL_QUESTION_AUTHORITY_REQUIRED',q['question_id'])
    for r in document['routing']:
        need(r['typed_state']=='ROUTING_UNKNOWN', 'POSITIVE_ROUTING_AUTHORITY_REQUIRED',r['question_id'])
    routing={r['question_id']:r for r in document['routing']}
    need(len(routing)==len(document['routing']) and routing==parent_routing, 'ROUTING_SCOPE_CHANGED_OR_OMITTED')
    stats={'response_missing':0,'coordinate_missing':0,'explicit_response_holds':0,'explicit_coordinate_holds':0}
    qids={q['question_id']:f for f,q in questions.items()}
    seen_slots={}
    for kind in ('response','coordinate'):
        for s in document[kind+'_slots']:
            f=s['slot']['name']; need(f in constraints and s['slot']['ordinal']==physical[f]['ordinal'], 'SLOT_IDENTITY',f)
            need((kind,f) not in seen_slots,'DUPLICATE_SLOT',f); seen_slots[kind,f]=True
            need((kind,f) in parent_slots, 'UNISSUED_NATIVE_SLOT',f)
            ps=parent_slots[kind,f]
            need({k:v for k,v in s.items() if k!='values'}=={k:v for k,v in ps.items() if k!='values'},
                 'NATIVE_SLOT_AUTHORITY_OR_TOPOLOGY_CHANGED',f)
            # Missing raw rule keys are not inferable from a surviving slot.
            # Compare exact typed JSON keys from the independently pinned S3
            # resource. Check explicit scientific holds first (more precise refusal).
            def rawkey(v):return canonical_sha256([type(v['raw_value']).__name__,v['raw_value']])
            pv={rawkey(v):v for v in ps['values']}; cv={rawkey(v):v for v in s['values']}
            need(len(cv)==len(s['values']), 'DUPLICATE_TYPED_VALUE',f)
            if kind=='response':need(qids.get(s['question_id'])==f,'RESPONSE_QUESTION_BINDING',f)
            norm,labels,roles,holds,declarations,qual=constraints[f]
            values={norm(v['raw_value']):v for v in s['values'] if v['raw_value'] is not None}
            need(len(values)==sum(v['raw_value'] is not None for v in s['values']),'DUPLICATE_VALUE',f)
            # A missing explicit hold is dangerous for copy_observed_raw,
            # which would otherwise promote it as an ordinary coordinate.
            for key in holds:
                v=values.get(key)
                need(v is not None and (v[kind+'_state']==('INVALID_UNRESOLVED' if kind=='response' else 'NOT_LAWFULLY_CONDITIONABLE')
                         or (kind=='coordinate' and roles.get(key)=='NATIVE_USER_MISSING' and v['coordinate_state']=='MISSING'
                             and v['missing_state'].startswith('FORMAT_USER_MISSING_')))
                     and v.get('canonical_value') is None,'EXPLICIT_STATE_HOLD_OMITTED_OR_PROMOTED',f+':'+str(key))
                stats['explicit_'+kind+'_holds']+=1
            for key,role in roles.items():
                if role!='NATIVE_USER_MISSING':continue
                v=values.get(key)
                need(v is not None and v['missing_state'].startswith('FORMAT_USER_MISSING_'), 'MISSING_STATE_OMITTED_OR_PROMOTED',f+':'+str(key))
                if kind=='response':
                    if key not in holds:
                        expected,_=_historical_1476_semantic_state_from_exact_label(labels.get(key),declared_missing=True)
                        need(v['response_state']==expected,'RESPONSE_STATE_MEANING',f+':'+str(key))
                else:
                    need(v['coordinate_state'] in ('MISSING','NOT_LAWFULLY_CONDITIONABLE'), 'COORDINATE_MISSING_PROMOTED',f+':'+str(key))
                stats[kind+'_missing']+=1
            for key,v in values.items():
                if declarations or physical[f]['storage_type']=='double':
                    state, declaration=_physical_binding_state(key,declarations)
                    need(v['missing_state']==state and v.get('source_missing_declaration')==declaration,
                         'PHYSICAL_VALUE_BINDING',f+':'+str(key))
                need(v.get('canonical_value') is None and not v.get('extra_authority_refs') and v.get('transform_authority_ref') is None,
                     'TRANSFORM_AUTHORITY_REQUIRED',f)
                if kind=='response' and v['response_state']=='SUBSTANTIVE_RESPONSE':
                    need(key in labels and key not in holds and roles.get(key)!='NATIVE_USER_MISSING'
                         and v['missing_state']=='OBSERVED_STORAGE_VALUE', 'UNSUPPORTED_SUBSTANTIVE_VALUE',f+':'+str(key))
            need(set(pv)<=set(cv),'PREPARED_VALUE_BINDING_OMITTED',f)
            # No newly introduced value-level restrictions or promotions in
            # this exact parent-scoped H1/H2 entrance. The selected competent
            # successor, not a candidate's extra rule, establishes scope.
            need(set(cv)==set(pv),'UNADJUDICATED_NEW_VALUE_BINDING',f)
            # Preserve previous explicit source-local state and occurrence
            # decisions unless the applicable independently reviewed contract
            # changes (outside this exact source-static guard).
            for k,old in pv.items():
                if kind=='response':
                    need(cv[k]['occurrences']==old['occurrences'], 'RESPONSE_OCCURRENCE_TOPOLOGY_CHANGED',f)
                    need(cv[k]['response_state']==old['response_state'], 'PREPARED_RESPONSE_STATE_CHANGED_WITHOUT_ADJUDICATION',f)
                else:
                    need(cv[k]['coordinate_state']==old['coordinate_state'], 'PREPARED_COORDINATE_STATE_CHANGED_WITHOUT_ADJUDICATION',f)
            if kind=='coordinate':need(s.get('canonical_coordinate_ref') is None,'CANONICAL_COORDINATE_AUTHORITY_REQUIRED',f)
    # Independent S3 native incidence anti-join. Do not equate a
    # candidate-supplied role list with the required set.
    need(set(seen_slots)==set(parent_slots), 'NATIVE_SLOT_ANTI_JOIN')
    for field, q in questions.items():
        roles=q['item_evidence']['source_native_documentary']['empirical_roles']
        need((('response',field) in seen_slots)==('RESPONDENT_EVENT' in roles)
             and (('coordinate',field) in seen_slots)==('EMPIRICAL_COORDINATE' in roles), 'ROLE_SLOT_ANTI_JOIN',field)
    plan=document['evidence'].get('received_od')
    need(isinstance(plan,Mapping),'HISTORICAL_COMPILED_PLAN_REQUIRED')
    input_pins=[x.get('sha256') for x in document['evidence']['pinned_inputs']
                if x.get('kind')=='RECEIVED_OD_EFFECTIVE_READER']
    plan_pins=[x.get('sha256') for x in document['evidence']['pinned_inputs']
               if x.get('kind')=='RECEIVED_OD_COMPILED_PLAN']
    canonical_bytes=json.dumps(extraction,sort_keys=True,separators=(',',':'),
                               ensure_ascii=False,allow_nan=False).encode()
    expected_input=(hashlib.sha256(canonical_bytes).hexdigest()
                    if expected_input_sha256 is None else expected_input_sha256)
    need(isinstance(expected_input,str) and plan.get('input_sha256')==expected_input
         and input_pins==[expected_input]
         and plan_pins==[canonical_sha256(plan)],'HISTORICAL_COMPILED_INPUT_PIN')
    recompiled=compile_received_od(copy.deepcopy(dict(parent_document)),canonical_bytes,
        expected_parent_canonical_sha256=canonical_sha256(parent_document),
        expected_source_sha256=expected_source_sha256,
        expected_inheritance_sha256=hashlib.sha256(canonical_bytes).hexdigest(),
        expected_receipt_id=receipt['id'],
        expected_receipt_artifact_sha256=receipt['source_sha'],
        expected_documentary_codebook_sha256=successor['codebook_sha256'])
    recompiled_plan=recompiled['document']['evidence']['received_od']
    need(canonical_sha256({k:v for k,v in plan.items() if k!='input_sha256'})
         ==canonical_sha256({k:v for k,v in recompiled_plan.items() if k!='input_sha256'}),
         'HISTORICAL_SELECTED_PARENT_EFFECT_MISMATCH')
    return {'scope':'H1_H2_SOURCE_STATIC_GUARD_NOT_NATIVE_AUTHORITY', 'fields':len(fields),
            'field_rule_refs':nrefs,'group_refs':ngroups,'qualifications':nquals,'S_domain_holds':nheld,
            'shared_objects':len(pool),'actual_slot_state_checks':stats,
            'unrealized': ['GROUP_TOPOLOGY_AND_RAW_ANOMALY_CONSUMPTION','QUALIFIED_TEXT_AND_RULE_PAYLOAD_IN_SERVING_READER',
                           'D11_D12_RUNTIME','NATIVE_NUMERICAL_CONSUMER','FINITE_OPERATION_GRAMMAR']}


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


def _validate_uniform_answer_partition(row, answer, var_name):
    """Check the marked uniform successor's literal partition and preserved body.

    This is representation validation, never scientific issuance. Original
    record authentication is a separate selected-receipt dependency.
    """
    _uniformization_hold(row, var_name, set())
    marked = row.get("uniform_contract") == "GOLDDUST_ALIGNED_MINE_FIELD@1-candidate"
    projection = answer.get("uniform_answer_projection")
    if not marked and projection is None:
        return
    if not marked:
        _fail("RECEIVED_OD_CONTINUING_UNIFORM_ANSWER_WITHOUT_CONTRACT", var_name)
    if not isinstance(projection, Mapping) or not isinstance(projection.get("original_answer_sha256"), str):
        _fail("RECEIVED_OD_CONTINUING_UNIFORM_ANSWER_PREDECESSOR_REQUIRED", var_name)
    partitions = [answer.get(k) for k in ("effective_alternatives", "special_states", "unresolved_alternatives")]
    if not all(isinstance(v, Mapping) for v in partitions):
        _fail("RECEIVED_OD_CONTINUING_UNIFORM_ANSWER_DICTIONARIES_ABSENT", var_name)
    av, sv, uv = partitions
    raw_labels = _mapping(_json_value(row.get("native_value_labels_json"), var_name, None), var_name)
    if set(av)&set(sv) or set(av)&set(uv) or set(sv)&set(uv) or set(av)|set(sv)|set(uv) != set(raw_labels):
        _fail("RECEIVED_OD_CONTINUING_UNIFORM_ANSWER_CODE_CENSUS", var_name)
    # Match native dictionary identities first, then test normalized alias collisions.
    # No native declaration parsing here: a documentary hold remains discoverable.
    for k,v in av.items():
        if not isinstance(v, Mapping) or v.get("literal_native_label") != raw_labels[k]:
            _fail("RECEIVED_OD_CONTINUING_UNIFORM_ALTERNATIVE_LITERAL", var_name)
    for k,v in sv.items():
        if not isinstance(v, Mapping) or v.get("native") is not True or type(v.get("native_declared_missing")) is not bool or v.get("effective_label") != raw_labels[k]:
            _fail("RECEIVED_OD_CONTINUING_UNIFORM_SPECIAL_LITERAL", var_name)
    for k,v in uv.items():
        if not isinstance(v, Mapping) or v.get("literal_native_label") != raw_labels[k] or not isinstance(v.get("hold"), str) or not v["hold"]:
            _fail("RECEIVED_OD_CONTINUING_UNIFORM_UNRESOLVED_LITERAL", var_name)
    original = {k:v for k,v in answer.items() if k not in ("effective_alternatives", "special_states", "unresolved_alternatives", "uniform_answer_projection")}
    if canonical_sha256(original) != projection["original_answer_sha256"]:
        _fail("RECEIVED_OD_CONTINUING_UNIFORM_PREDECESSOR_BODY_CHANGED", var_name)


# Inserted into incumbent pre553_source_mapping_metadata.py; no standalone pipeline.
def _legacy_auxiliary_dependencies(pool, od, fields, response):
    """Conserve exact historical header/group edges; use already selected topology.

    This bounded legacy bridge is not a group constructor, receipt issuer, or
    authority for aggregation.  Every auxiliary object must be referenced by
    exactly its bound fields; the existing parent must already realize groups.
    """
    def need(ok, reason):
        if not ok:
            _fail('RECEIVED_OD_CONTINUING_LEGACY_AUX_'+reason)
    refs={}; groups={}; incid={}
    for slot,rid in od.items():
        obj=pool[rid]; key=obj['key']; st=obj['stage']
        if not key.startswith('legacy_aux:'):continue
        oldkey=key[len('legacy_aux:'):]
        isheader=oldkey==st+'_LEDGER:header'
        isgroup=st=='D' and oldkey.startswith(('D_LEDGER:groups:','D_LEDGER:rank_groups:'))
        need(isheader or isgroup,'KIND '+key)
        prov=obj.get('provenance',{})
        need(isinstance(prov,Mapping) and prov.get('predecessor_body_sha256')==obj['object_sha256']
             and isinstance(prov.get('predecessor_id'),str) and (':'+oldkey+':') in prov['predecessor_id']
             and prov.get('member_basis')=='EXACT_HISTORICAL_EFFECTIVE_OD_DEPENDENCY_LISTS_NOT_COHADMINISTRATION', 'PREDECESSOR '+key)
        for pin in ('predecessor_extraction_sha256','predecessor_archive_sha256'):
            _sha(prov.get(pin),'legacy_aux.'+pin)
        need(isinstance(prov.get('predecessor_receipt'),str) and bool(prov['predecessor_receipt']), 'PREDECESSOR_RECEIPT '+key)
        members=set(obj['bindings']);need(bool(members) and members<=set(fields),'MEMBERS '+key)
        refs[rid]=set();incid[rid]=members
        if isheader:
            need(members==set(fields),'HEADER_CENSUS '+key)
        else:
            body=obj['body'];ordered=body.get('members');prior=prov.get('predecessor_bindings')
            need(isinstance(ordered,list) and len(ordered)==len(members) and set(ordered)==members
                 and isinstance(prior,Mapping) and set(prior)==members and bool(body.get('source_scope')),'GROUP_CENSUS '+key)
            need(all(f in response and response[f]['values'] for f in ordered),'GROUP_RESPONSE_SLOT_MISSING '+key)
            for f in ordered:
                for val in response[f]['values']:
                    need(bool(val['occurrences']),'GROUP_OCCURRENCE_EMPTY '+f)
                    for occ in val['occurrences']:
                        m=occ['multiplicity_order_rank_fields']
                        if 'maximum_selected' in body:
                            need(m.get('kind')=='MULTISELECT_CHILD_COLUMN' and m.get('source_native_selection_group_maximum')==body['maximum_selected'] and m.get('source_native_selection_group_member_count')==len(ordered) and m.get('source_native_selection_group_member_index')==ordered.index(f),'SELECTION_TOPOLOGY '+f)
                        else:
                            need(len(ordered)==2 and m.get('kind')=='SOURCE_NATIVE_RANK_POSITION_SINGLE_COLUMN' and m.get('source_rank_position')==ordered.index(f)+1 and m.get('paired_source_column')==next(k for k in ordered if k!=f),'RANK_TOPOLOGY '+f)
            groups[rid]={'id':rid,'sha256':obj['object_sha256'],'members':ordered,'scope':body['source_scope'],'body':body}
    byfield={f:set() for f in fields}
    for f,x in fields.items():
        for st in ('O','D'):
            field_id=od.get(st+':field:'+f)
            need(field_id is not None and field_id in pool,'REQUIRED_FIELD '+f+':'+st)
            obj=pool[field_id];body=obj['body'];aux=body.get('auxiliary_rule_refs',[])
            need(isinstance(aux,list) and all(isinstance(k,str) and k.startswith('legacy_aux:') for k in aux) and len(aux)==len(set(aux)), 'REF_SHAPE '+f)
            if aux:
                prov=obj.get('provenance',{})
                need(isinstance(body.get('legacy_body'),Mapping) and body.get('legacy_body_sha256')==canonical_sha256(body['legacy_body'])==prov.get('predecessor_body_sha256'),'FIELD_PREDECESSOR '+f)
            for k in aux:
                rid=od.get(st+':'+k)
                need(rid in refs and f in incid[rid], 'MEMBER_REF '+f)
                p1=obj.get('provenance',{});p2=pool[rid].get('provenance',{})
                need(all(p1.get(k)==p2.get(k) for k in ('predecessor_archive_sha256','predecessor_extraction_sha256','predecessor_receipt')), 'LINEAGE '+f)
                refs[rid].add(f);byfield[f].add(rid)
    need(refs==incid,'REFERENCE_ANTI_JOIN')
    return byfield,groups


def _compile_continuing_received_od(doc, a, *, expected_receipt_id,
                                    expected_receipt_artifact_sha256,
                                    expected_documentary_codebook_sha256,
                                    input_sha256):
    """Consume the existing EffectiveOD active_records form at exact O/D scope.

    Full physical census; only recorded native numeric response/missing and
    explicit source-issue holds are compiled. The independently selected
    source configuration remains owner of topology, routes, roles and weights.
    Uncompiled D meanings remain exact dependencies, never inferred grants.
    This is not a new receipt type or authority issuer.
    """
    def need(ok, reason):
        if not ok:
            _fail('RECEIVED_OD_CONTINUING_'+reason)
    receipt=a['receipt']; rb=receipt['body']; pool=a['objects']; fields=a['fields']
    edition=a['scientific_edition']; active=rb.get('active_records')
    need(a['operation']=='source-local preparation' and a['native_authority']=='NOT_GRANTED','SCOPE')
    need(receipt['id']==expected_receipt_id and receipt['source_sha']==expected_receipt_artifact_sha256
         ==rb.get('review_artifact_sha256') and receipt['source_version_sha']==edition
         and receipt['survey']==a['survey'] and receipt['stage']=='RECEIPT'
         and receipt['grade']=='REVIEW_RECEIPT_REFERENCE_NOT_OPERATIONAL_AUTHORITY'
         and receipt['native_workload'] is None and rb.get('native_workload') is None
         and rb.get('phase')=='OD' and canonical_sha256(rb)==receipt['object_sha256']
         and rb.get('reviewer') and rb.get('receiving_owner'), 'RECEIPT_SCOPE')
    need(all(rb.get('operation_progress',{}).get(st,{}).get('state')=='ACCEPT_SCOPED'
             for st in ('O','D')), 'COMPONENTS_NOT_RECEIVED')
    # The continuing reader has no documentary-succession bridge. Its exact
    # edition is the documentary row authority selected by this caller.
    need(edition==expected_documentary_codebook_sha256 and a.get('documentary_successor') is None,
         'DOCUMENTARY_EDITION')
    need(isinstance(active,dict), 'ACTIVE_RECORDS')
    od={k:v for k,v in active.items() if k.split(':',1)[0] in ('O','D')}
    need(len(od)==len(set(od.values())) and set(od.values())==set(pool),'ACTIVE_OBJECT_CENSUS')
    physical={s['name']:s for s in doc['physical_slots']}
    need(len(physical)==len(doc['physical_slots']) and set(physical)==set(fields),'PHYSICAL_FIELD_CENSUS')
    qids={q['question_id']:q for q in doc['questions']}
    response={s['slot']['name']:s for s in doc['response_slots']}
    coords={s['slot']['name']:s for s in doc['coordinate_slots']}
    need(len(response)==len(doc['response_slots']) and len(coords)==len(doc['coordinate_slots']),'SLOT_DUPLICATE')
    need(set(response)|set(coords)<=set(fields),'FOREIGN_EMITTING_SLOT')
    used=set(); plans={}; changed=[]; response_changes=[]; nrefs=0
    for slot,rid in od.items():
        obj=pool[rid]; st=slot.split(':',1)[0]
        need(obj['id']==rid and obj['stage']==st and slot==st+':'+obj['key']
             and obj['survey']==a['survey'] and obj['source_version_sha']==edition
             and obj['grade']=='AUTHOR_CANDIDATE_SOURCE_STATIC' and obj['native_workload'] is None
             and obj['kind']=='ODCRISJ_'+st and canonical_sha256(obj['body'])==obj['object_sha256'],
             'OBJECT_IDENTITY '+rid)
        for f,b in obj['bindings'].items():
            need(f in fields and b['row_sha256']==canonical_sha256(fields[f]['row'])
                 and b['var_id']==a['survey']+'@'+edition+':'+f,'MEMBER_ROW '+rid+':'+f)
    auxiliary,groups=_legacy_auxiliary_dependencies(pool,od,fields,response)
    for f,x in fields.items():
        row=x['row']; pp=physical[f]; rowsha=canonical_sha256(row)
        need(x['disposition']=='SOURCE_STATIC_RECEIVED_INHERITANCE' and row['var_name']==f,
             'UNRECEIVED_FIELD '+f)
        need(pp['codebook_mapping']['status']=='EXACT' and pp['codebook_mapping']['var_name']==f
             and pp['codebook_mapping']['row_hash']==rowsha,'FIELD_BINDING '+f)
        refs=x['field_records']; deps=set(); dbody=None
        for st in ('O','D'):
            rid=od.get(st+':field:'+f);need(rid is not None and refs.get(st)==rid,'REQUIRED_FIELD '+f+':'+st)
            obj=pool[rid];body=obj['body']
            need(body.get('field')==f and set(obj['bindings'])=={f} and body.get('source_row_sha256')==rowsha
                 and body.get('observation_scope') and body.get('limits') is not None,'FIELD_BODY '+f+':'+st)
            ruleid=od.get(st+':'+body['rule_ref']);need(ruleid is not None and f in pool[ruleid]['bindings'],'RULE_MEMBER '+f+':'+st)
            deps.update((rid,ruleid));nrefs+=2
            if st=='D':dbody=body
        deps.update(auxiliary[f])
        need(set(refs)=={'O','D'} and set(x['object_ids'])==deps,'DEPENDENCY_ANTI_JOIN '+f);used.update(deps)
        labels0=json.loads(row['native_value_labels_json']); native_missing=json.loads(row['native_missing_declarations_json'])
        need(dbody['native_label_sha256']==canonical_sha256(labels0) and dbody['native_missing_sha256']==canonical_sha256(native_missing)
             and set(dbody['literal_codes'])==set(labels0),'NATIVE_DICTIONARY '+f)
        answer=dbody['answer_space'];need(isinstance(answer,Mapping),'ANSWER_SPACE '+f)
        # Only exact dictionary dispositions and the existing structured
        # alternative/special-state dictionaries can cause a typed rule change.
        special={}; conflicts=[]; held_labels=[]; qref=None
        _uniformization_hold(row, f, {'semantic_compile', 'effective_projection'} if f in response or f in coords else set())
        ctx=_validate_typed_context(row,pp,doc['identity'])
        nd=_json_value(row.get('native_missing_declarations_json'),f,None)
        if isinstance(nd,Mapping) and nd.get('overlap_policy') is not None:
            need(doc['identity'].get('source_format')=='SAV' and pp['storage_type']=='double'
                 and f not in coords and f not in {s['slot']['name'] for s in doc['weight_slots']}, 'OVERLAP_SOURCE_OR_ROLE_HELD '+f)
        _validate_uniform_answer_partition(row, answer, f)
        if ctx is not None:
            need(f not in coords and f not in {s['slot']['name'] for s in doc['weight_slots']}, 'TYPED_COORDINATE_OR_WEIGHT_HELD '+f)
        if pp['storage_type']=='double' or ctx is not None:
            labels=_codebook_labels(row,f); declarations=_codebook_declarations(row,f)
            _validate_labels_against_physical(pp,f,labels,ctx)
            _validate_declarations_against_physical(pp,f,declarations,typed=ctx is not None)
            if pp.get('missing_declarations') is None:
                pp['missing_declarations']=[dict(v) for v in declarations]
            need(sorted(map(_canonical_declaration,_normalise_existing_declarations(pp.get('missing_declarations'),f,typed=ctx is not None)))==sorted(map(_canonical_declaration,declarations)), 'PHYSICAL_DECLARATION '+f)
            issues=(_codebook_source_issues(row,f,labels,declarations,_codebook_dispositions(row,f))
                    if f in response or f in coords else {})
            if f in response:
                section=response[f];qref=qids[section['question_id']]['native_question_ref']
                # Reuse the incumbent native missing-state compiler; no new
                # label parser or normalization authority. Explicit D scope
                # cannot be silently bypassed by a prior substantive rule.
                out,_=_compile_response_slot(section,pp,row)
                alternatives=answer.get('effective_alternatives'); specials=answer.get('special_states')
                need(isinstance(alternatives,Mapping) and isinstance(specials,Mapping),'UNSUPPORTED_ANSWER_SPACE '+f)
                try:
                    av={_typed_code(k,f,ctx,label_key=True):v for k,v in alternatives.items()}
                    sv={_typed_code(k,f,ctx,label_key=True):v for k,v in specials.items()}
                except (ValueError,TypeError):
                    _fail('RECEIVED_OD_CONTINUING_NONNUMERIC_ANSWER_SPACE',f)
                need(len(av)==len(alternatives) and len(sv)==len(specials) and not set(av)&set(sv),'DUPLICATE_ANSWER_CODE '+f)
                if row.get('uniform_contract') == 'GOLDDUST_ALIGNED_MINE_FIELD@1-candidate':
                    unresolved=answer['unresolved_alternatives']
                    uv={_typed_code(k,f,ctx,label_key=True):v for k,v in unresolved.items()}
                    need(len(uv)==len(unresolved) and not (set(uv)&(set(av)|set(sv)))
                         and set(av)|set(sv)|set(uv)==set(labels), 'UNIFORM_ANSWER_CODE_CENSUS '+f)
                # Positive alternative must be an exact literal native label.
                # Uncompiled/documentary specials remain evidence, not a grant.
                need(all(isinstance(v,Mapping) and ('literal_native_label' not in v or (k in labels and v['literal_native_label']==labels[k] and _declaration_for(k,declarations) is None and not (ctx and ctx['source_format']=='DTA' and ctx['value_type']=='numeric' and isinstance(k,str)))) for k,v in av.items()), 'ALTERNATIVE_NATIVE_MEANING '+f)
                need(all(isinstance(v,Mapping) for v in sv.values()),'SPECIAL_STATE_SHAPE '+f)
                # An explicitly supplied empty partition is valid; omission is not.
                # A native literal excluded from both partitions remains held.
                prior={_typed_raw_key(v['raw_value']):v for v in section['values'] if v['raw_value'] is not None}
                for v in out['values']:
                    if v['raw_value'] is None:continue
                    raw=_typed_code(v['raw_value'],f,ctx); old=prior.get(_typed_raw_key(v['raw_value']))
                    state=v['response_state']; declaration=_declaration_for(raw,declarations)
                    alt=av.get(raw); label=labels.get(raw)
                    if _is_semantic_hold(issues.get(raw)):
                        state='INVALID_UNRESOLVED'
                    elif (isinstance(alt,Mapping) and label is not None and alt.get('literal_native_label')==label
                          and declaration is None and v['missing_state']==_OBSERVED_STATE
                          and _response_state_from_label(label)=='SUBSTANTIVE_RESPONSE'
                          and _explicit_literal_state(label,_codebook_dispositions(row,f).get(raw)) is None):
                        # An independently received, exact positive successor may
                        # lift a previous source-local hold. No stronger role or
                        # transform is inferred, and raw identity is unchanged.
                        state='SUBSTANTIVE_RESPONSE'
                    elif state=='SUBSTANTIVE_RESPONSE':
                        state='INVALID_UNRESOLVED'
                    elif raw in sv:
                        entry=sv[raw]
                        # A supplemental/reference label is not a literal
                        # release declaration. Keep it as evidence, not a
                        # positive executable state substitution.
                        if (isinstance(entry,Mapping) and entry.get('native') is True
                                and entry.get('native_declared_missing')==(declaration is not None)
                                and entry.get('effective_label')==labels.get(raw)):
                            state,_=_semantic_state_from_exact_label(labels.get(raw),declared_missing=declaration is not None,disposition=_codebook_dispositions(row,f).get(raw))
                        elif declaration is not None and raw not in labels:
                            state='MISSING'
                        else:state='INVALID_UNRESOLVED'
                    elif state not in ('MISSING','INVALID_UNRESOLVED') or (state=='MISSING' and label is not None):
                        state='INVALID_UNRESOLVED'
                    if old is not None and (state!=old['response_state'] or v['response_state']!=old['response_state']):
                        need(old.get('canonical_value') is None and old.get('transform_authority_ref') is None and not old.get('extra_authority_refs'),
                             'AFFECTED_SEPARATE_AUTHORITY_RECONCILIATION '+f)
                        response_changes.append([f,str(raw),old['response_state'],state])
                    v['response_state']=state
                    if state!='SUBSTANTIVE_RESPONSE':
                        v['canonical_value']=None;v['transform_authority_ref']=None;v['extra_authority_refs']=[]
                    if declaration is not None:
                        mapping={'state':state,'physical_state':v['missing_state'],'declaration':declaration,'reason':'EXACT_RECEIVED_NATIVE_STATE'}
                        if ctx is not None:
                            mapping['raw_value']=v['raw_value']
                        special[str(raw)]=mapping
                    if state=='INVALID_UNRESOLVED':held_labels.append(str(raw))
                section['values']=out['values']
            if f in coords:
                sec=coords[f]
                for raw,reason in issues.items():
                    if not _is_semantic_hold(reason) or _declaration_for(raw,declarations) is not None:continue
                    hits=[v for v in sec['values'] if v['raw_value']==raw and v['missing_state']==_OBSERVED_STATE]
                    need(len(hits)<=1,'DUPLICATE_CONFLICT_KEY '+f)
                    if hits:
                        v=hits[0];need(v.get('canonical_value') is None and not v.get('extra_authority_refs'),'AFFECTED_SEPARATE_AUTHORITY_RECONCILIATION '+f)
                        if v['coordinate_state']!='NOT_LAWFULLY_CONDITIONABLE':changed.append([f,str(raw),v['coordinate_state'],'NOT_LAWFULLY_CONDITIONABLE'])
                        v['coordinate_state']='NOT_LAWFULLY_CONDITIONABLE'
                    else:
                        sec['values'].append({'raw_value':raw,'missing_state':_OBSERVED_STATE,'source_missing_declaration':None,'coordinate_state':'NOT_LAWFULLY_CONDITIONABLE','canonical_value':None,'extra_authority_refs':[]})
                        changed.append([f,str(raw),'ABSENT','NOT_LAWFULLY_CONDITIONABLE'])
                    conflicts.append(str(raw))
        else:
            # Exact string/opaque native identities survive; this finite
            # compiler does not fabricate a numeric rule for them.
            need((pp.get('value_labels') or {})==labels0,'NATIVE_LABELS '+f)
            need(f not in response,'UNSUPPORTED_NONNUMERIC_RESPONSE '+f)
        plans[f]={'native_question_ref':qref,'documentary_row_sha256':rowsha,
                  'objects':sorted(deps),'group_ids':sorted(auxiliary[f]&set(groups)),'conflicts':conflicts,
                  'domain':x['domain_disposition'],'qualification':None,
                  'source_local_disposition':x['disposition'],'recorded_missing_states':special,
                  'held_label_interpretations':held_labels,
                  'operation_limits':{'source_local':'RECORDED_STATES_ONLY',
                    'uncompiled_semantics':'EXACT_DEPENDENCIES_PRESERVED_DEPENDENT_USE_HELD',
                    'verified_eligibility':'REQUIRES_SEPARATE_APPLICABLE_AUTHORITY',
                    'weighted_or_structural':'REQUIRES_SEPARATE_APPLICABLE_AUTHORITY'}}
    # Full receipt roster can contain archived rules with no operative dependency.
    archived=a.get('reference_only_unconsumed_rule_ids', [])
    need(isinstance(archived,list) and all(isinstance(rid,str) for rid in archived)
         and len(archived)==len(set(archived)) and archived==sorted(archived), 'REFERENCE_ONLY_RULE_CENSUS')
    need(set(archived)==set(pool)-used,'UNCONSUMED_ACTIVE_OBJECT')
    need(all(pool[rid]['key'].startswith('rule:') and pool[rid]['body'].get('field') is None
             and bool(pool[rid]['bindings']) for rid in archived),'REFERENCE_ONLY_RULE_SCOPE')
    evidence=doc['evidence']; prior_plan=evidence.get('received_od')
    if prior_plan is not None:
        # A new exact selected receipt may succeed the former compiled plan.
        # Preserve old plan and reader identities as historical pinned evidence;
        # do not treat their former authority as the new receipt's authority.
        need(prior_plan['receipt_id']!=receipt['id'],'ALREADY_COMPILED')
        for pin in evidence['pinned_inputs']:
            if pin['kind'] in ('RECEIVED_OD_EFFECTIVE_READER','RECEIVED_OD_COMPILED_PLAN'):
                pin['kind']='PREVIOUS_'+pin['kind']
        evidence.pop('received_od_slice',None)
    plan={'scope':'SOURCE_STATIC_CANDIDATE_NO_NEW_AUTHORITY','receipt_representation':'active_records',
          'input_sha256':input_sha256,'source_sha256':doc['binding']['source_sha256'],
          'scientific_edition':edition,'documentary':None,'receipt_id':receipt['id'],
          'receipt_artifact_sha256':receipt['source_sha'],'fields':plans,'groups':groups,
          'incidence':{k:sorted(s['slot']['name'] for s in doc[k+'_slots']) for k in ('response','coordinate','weight')},
          'slot_rule_hashes':{k:{s['slot']['name']:canonical_sha256(s) for s in doc[k+'_slots']} for k in ('response','coordinate','weight')},
          'object_hashes':{rid:ob['object_sha256'] for rid,ob in pool.items()}}
    if archived:plan['reference_only_unconsumed_rule_ids']=archived
    evidence['received_od']=plan
    evidence['pinned_inputs'].extend([{'kind':'RECEIVED_OD_EFFECTIVE_READER','sha256':input_sha256},
                                      {'kind':'RECEIVED_OD_COMPILED_PLAN','sha256':canonical_sha256(plan)}])
    doc['config_revision']+=1
    return {'document':doc,'coordinate_changes':changed,'response_changes':response_changes,
            'fields':len(plans),'objects':len(pool),'group_memberships':sum(len(p['group_ids']) for p in plans.values()),'field_rule_refs':nrefs,
            'native_authority':'NOT_GRANTED'}


def compile_received_od(parent_config: Mapping[str, Any], inheritance_bytes: bytes, *,
                        expected_parent_canonical_sha256: str,
                        expected_source_sha256: str,
                        expected_inheritance_sha256: str,
                        expected_receipt_id: str,
                        expected_receipt_artifact_sha256: str,
                        expected_documentary_codebook_sha256: str) -> dict[str, Any]:
    """Compile selected H1/H2 determinations into the existing source configuration.

    The external pins are selected by the caller's competent owner, not read from
    the payload. This is a source-static candidate transformation, not a grant of
    native permissions, local administration, measurement correspondence or roles.
    Supports the historical reviewed O/D form and the existing continuing
    independently received active_records form at the finite recorded-state scope.
    """
    doc = copy.deepcopy(dict(parent_config))
    def need(ok, why):
        if not ok:
            _fail('RECEIVED_OD_'+why)
    def h(x):
        # Same canonical body serialization as the incumbent MINE reader.
        return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(',', ':'),
                                        ensure_ascii=False, allow_nan=False).encode()).hexdigest()
    need(canonical_sha256(doc)==_sha(expected_parent_canonical_sha256,'parent'), 'PARENT_PIN')
    need(doc['identity']['expected_source_sha256']==_sha(expected_source_sha256,'source')
         and doc['binding']['source_sha256']==expected_source_sha256, 'SOURCE_PIN')
    need(hashlib.sha256(inheritance_bytes).hexdigest()==_sha(expected_inheritance_sha256,'inheritance'), 'INPUT_PIN')
    a=_json_value(inheritance_bytes.decode("utf-8"), "received_od")
    need(a['operation']=='source-local preparation' and a['native_authority']=='NOT_GRANTED','SCOPE')
    receipt=a.get('receipt')
    need(isinstance(receipt, Mapping) and 'unreceived_pool_sha256' not in a, 'UNRECEIVED_POOL_SCOPE')
    rb=receipt['body']; pool=a['objects']; fields=a['fields']
    if 'active_records' in rb:
        return _compile_continuing_received_od(doc,a,
            expected_receipt_id=expected_receipt_id,
            expected_receipt_artifact_sha256=expected_receipt_artifact_sha256,
            expected_documentary_codebook_sha256=expected_documentary_codebook_sha256,
            input_sha256=expected_inheritance_sha256)
    need(receipt['id']==expected_receipt_id and receipt['source_sha']==_sha(expected_receipt_artifact_sha256,'receipt')
         and receipt['source_version_sha']==a['scientific_edition'] and rb['phase']=='OD'
         and rb['status']=='ACCEPT_SCOPED_SOURCE_STATIC' and receipt['native_workload'] is None
         and h(rb)==receipt['object_sha256'],
         'RECEIPT_SCOPE')
    need(set(rb.get('accepted_objects',{}))=={'O','D'}, 'UNSUPPORTED_RECEIPT_REPRESENTATION')
    required=[rid for ids in rb['accepted_objects'].values() for rid in ids]
    need(len(required)==len(set(required)) and set(required)==set(pool),'RECEIPT_OBJECT_CENSUS')
    successor=a['documentary_successor']
    need(successor and successor['codebook_sha256']==_sha(expected_documentary_codebook_sha256,'codebook')
         and successor['selection']=='NOT_SELECTED_BY_THIS_READER', 'DOCUMENTARY_SCOPE')
    # Full source-local compile; selected serving slices may use only a subset.
    physical={s['name']:s for s in doc['physical_slots']}
    need(len(physical)==len(doc['physical_slots']) and set(physical)==set(fields),'PHYSICAL_FIELD_CENSUS')
    questions={q['item_evidence']['source_native_documentary']['var_name']:q for q in doc['questions']}
    need(len(questions)==len(doc['questions']) and set(questions)==set(fields),'QUESTION_FIELD_CENSUS')
    response={s['slot']['name']:s for s in doc['response_slots']}
    coords={s['slot']['name']:s for s in doc['coordinate_slots']}
    need(len(response)==len(doc['response_slots']) and len(coords)==len(doc['coordinate_slots']),'SLOT_DUPLICATE')
    need(set(response)|set(coords)<=set(fields),'FOREIGN_EMITTING_SLOT')
    # Required group membership is derived from received D rules and group objects,
    # not from the consumer's possibly truncated reference list.
    groups={}; rules={}; headers={}; plans={}; used=set(); changed=[]; response_changes=[]
    for rid,obj in pool.items():
        need(obj['id']==rid and obj['source_version_sha']==a['scientific_edition']
             and obj['survey']==a['survey'] and obj['grade']==receipt['grade']
             and obj['native_workload'] is None and h(obj['body'])==obj['object_sha256'], 'OBJECT_IDENTITY '+rid)
        if obj['stage']=='D' and any(t in obj['key'] for t in (':groups:',':rank_groups:')):
            b=obj['body']; name=obj['key'].split(':')[-1]
            need(name not in groups and set(b['members'])==set(obj['bindings']),'GROUP_MEMBERS '+name)
            groups[name]={'id':rid,'sha256':obj['object_sha256'],'members':b['members'],
                          'scope':b['source_scope'], 'body':b}
        if obj['key'] in ('O_LEDGER:header','D_LEDGER:header'):
            need(obj['stage'] not in headers,'DUPLICATE_HEADER');headers[obj['stage']]=rid
        if ':rules:' in obj['key']:
            key=(obj['stage'],obj['key'].split(':')[-1]);need(key not in rules,'DUPLICATE_RULE');rules[key]=rid
    for f,x in fields.items():
        q=questions[f]; evidence=q['item_evidence']['source_native_documentary']; refs=evidence['inherited_OD_references']
        need(evidence['source_sha256']==expected_source_sha256 and evidence['codebook_sha256']==expected_documentary_codebook_sha256
             and evidence['codebook_row_sha256']==h(x['documentary_successor_row'])
             and refs['original_OD_source_row_sha256']==h(x['row'])
             and x['row']['var_name']==f and x['documentary_successor_row']['var_name']==f, 'FIELD_BINDING '+f)
        need(x['disposition']=='SOURCE_STATIC_RECEIVED_INHERITANCE','UNRECEIVED_FIELD '+f)
        pair=x['field_records']; o=pool[pair['O']]; d=pool[pair['D']]; ob=o['body']; db=d['body']
        need(ob['field_id']==f and db['field']==f and o['object_sha256']==db['O_record_sha256'],'O_D_PAIR '+f)
        orid=rules[('O',db['O_rule_id'])]; drid=rules[('D',db['D_rule'])]; dr=pool[drid]['body']
        need(pool[orid]['object_sha256']==db['O_rule_sha256'] and h(ob['answer_semantic_contract'])==db['O_contract_sha256'], 'O_CONTRACT '+f)
        group_ids=[groups[g]['id'] for g in dr['group_refs']]
        need(set(group_ids)=={g['id'] for g in groups.values() if f in g['members']},'GROUP_ANTI_JOIN '+f)
        need(set(group_ids)=={r['id'] for r in refs['groups']},'CONFIG_GROUP_ANTI_JOIN '+f)
        for tag,rid in [('O',pair['O']),('D',pair['D']),('O_rule',orid),('D_rule',drid)]+[('group',rid) for rid in group_ids]:
            ref=next(r for r in refs['groups'] if r['id']==rid) if tag=='group' else refs[tag]
            obj=pool[rid];need(ref['id']==rid and ref['object_sha256']==obj['object_sha256'] and ref['source_version_sha']==a['scientific_edition']
                             and f in obj['bindings'] and rid in x['object_ids'],'REQUIRED_OBJECT '+f+':'+tag)
        need(set(headers)=={'O','D'} and set(x['object_ids'])=={pair['O'],pair['D'],orid,drid,*group_ids,*headers.values()},'DEPENDENCY_ANTI_JOIN '+f);used.update(x['object_ids'])
        need(db['native_labels_sha256']==h(json.loads(x['row']['native_value_labels_json'])) and db['native_missing_declaration']==json.loads(x['row']['native_missing_declarations_json']),'NATIVE_DICTIONARY '+f)
        qual=x['documentary_qualification']
        if qual is not None:need(qual['native_ref']==q['native_question_ref'] and qual['documentary_row_pin']==h(x['documentary_successor_row']),'QUALIFICATION_BINDING '+f)
        conflicts=[k for k,v in db['state_roles'].items() if v=='NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD']
        labels=json.loads(x['row']['native_value_labels_json']); special={}; held_labels=[]
        if f in response:
            sec=response[f]
            issues=_codebook_source_issues(x['row'],f,{float(k):v for k,v in labels.items()},physical[f]['missing_declarations'] or (),{float(k):v for k,v in json.loads(x['row']['special_state_dispositions_json']).items()})
            for raw,role in db['state_roles'].items():
                if role!='NATIVE_USER_MISSING':continue
                declaration=_declaration_for(float(raw),physical[f]['missing_declarations'] or ())
                need(declaration is not None,'NATIVE_MISSING_DECLARATION '+f+':'+raw)
                physical_state='FORMAT_USER_MISSING_RANGE' if declaration['kind']=='range' else 'FORMAT_USER_MISSING_VALUE'
                held=_is_semantic_hold(issues.get(float(raw)))
                state,reason=('INVALID_UNRESOLVED','SOURCE_ISSUE_SEMANTIC_HOLD') if held else _historical_1476_semantic_state_from_exact_label(labels.get(raw),declared_missing=True)
                hits=[v for v in sec['values'] if v['raw_value']==float(raw) and v['missing_state']==physical_state and v.get('source_missing_declaration')==declaration]
                need(len(hits)==1,'MISSING_RESPONSE_KEY '+f+':'+raw)
                if state=='INVALID_UNRESOLVED':held_labels.append(raw)
                v=hits[0]
                if v['response_state']!=state:
                    response_changes.append([f,raw,v['response_state'],state]);v['response_state']=state;v['canonical_value']=None;v['transform_authority_ref']=None
                need(v.get('canonical_value') is None and v.get('transform_authority_ref') is None,'MISSING_RESPONSE_CANONICAL_PROMOTION '+f+':'+raw)
                special[raw]={'state':state,'physical_state':physical_state,'declaration':declaration,'reason':reason}

        # Realization is deliberately limited to incumbent typed coordinate hold,
        # and existing occurrence topology. Never infer executable meaning from prose.
        for raw in conflicts:
            need(f in coords and f not in response,'UNSUPPORTED_CONFLICT_OWNER '+f)
            value=float(raw); sec=coords[f]; hits=[v for v in sec['values'] if v['raw_value']==value and v['missing_state']=='OBSERVED_STORAGE_VALUE']
            need(len(hits)<=1,'DUPLICATE_CONFLICT_KEY '+f)
            if hits:
                v=hits[0];need(v.get('source_missing_declaration') is None,'CONFLICT_PHYSICAL_DECLARATION '+f)
                if v['coordinate_state']!='NOT_LAWFULLY_CONDITIONABLE' or v.get('canonical_value') is not None:
                    changed.append([f,raw,v['coordinate_state'],'NOT_LAWFULLY_CONDITIONABLE']);v['coordinate_state']='NOT_LAWFULLY_CONDITIONABLE';v['canonical_value']=None
            else:
                # The native declaration is separately checked above. Never infer a
                # different physical key or missing-state classification.
                need(_declaration_for(value,physical[f]['missing_declarations'] or ()) is None,'CONFLICT_KEY_UNESTABLISHED '+f)
                sec['values'].append({'raw_value':value,'missing_state':'OBSERVED_STORAGE_VALUE','source_missing_declaration':None,'coordinate_state':'NOT_LAWFULLY_CONDITIONABLE','canonical_value':None,'extra_authority_refs':[]})
                changed.append([f,raw,'ABSENT','NOT_LAWFULLY_CONDITIONABLE'])
        for g in dr['group_refs']:
            group=groups[g]['body'];need(f in response,'GROUP_RESPONSE_SLOT_MISSING '+f)
            for val in response[f]['values']:
                for occ in val['occurrences']:
                    m=occ['multiplicity_order_rank_fields']
                    if 'maximum_selected' in group:
                        # Existing exact topology references are not minted anew. Refuse
                        # stale preimages rather than silently repin a different meaning.
                        need(m.get('kind')=='MULTISELECT_CHILD_COLUMN' and m.get('source_native_selection_group_maximum')==group['maximum_selected'] and m.get('source_native_selection_group_member_count')==len(group['members']) and m.get('source_native_selection_group_member_index')==group['members'].index(f),'SELECTION_TOPOLOGY '+f)
                    else:
                        need(m.get('kind')=='SOURCE_NATIVE_RANK_POSITION_SINGLE_COLUMN' and len(group['members'])==2 and m.get('source_rank_position')==group['members'].index(f)+1 and m.get('paired_source_column')==next(k for k in group['members'] if k!=f),'RANK_TOPOLOGY '+f)
        plans[f]={'native_question_ref':q['native_question_ref'],'documentary_row_sha256':h(x['documentary_successor_row']),
                  'objects':x['object_ids'],'group_ids':group_ids,'conflicts':conflicts,
                  'domain':x['domain_disposition'],'qualification':qual,'source_local_disposition':x['disposition'],
                  'recorded_missing_states':special,'held_label_interpretations':held_labels,
                  'operation_limits':{'source_local':'RECORDED_STATES_ONLY','verified_eligibility':'HELD_UNLESS_SEPARATELY_RECEIVED','weighted_or_structural':'REQUIRES_SEPARATE_APPLICABLE_AUTHORITY','uncompiled_semantics':'PRESERVED_WITH_DEPENDENT_USE_HELD'}}
    need(used==set(pool),'UNCONSUMED_RECEIPT_OBJECT')
    plan={'scope':'SOURCE_STATIC_CANDIDATE_NO_NEW_AUTHORITY','input_sha256':expected_inheritance_sha256,
          'source_sha256':expected_source_sha256,'scientific_edition':a['scientific_edition'],
          'documentary':successor,'receipt_id':receipt['id'],'receipt_artifact_sha256':receipt['source_sha'],
          'incidence':{k: sorted(s['slot']['name'] for s in doc[k+'_slots']) for k in ('response','coordinate','weight')},
          'fields':plans,'groups':{g['id']:g for g in groups.values()},'object_hashes':{k:v['object_sha256'] for k,v in pool.items()}}
    evidence=doc['evidence'];need('received_od' not in evidence,'ALREADY_COMPILED')
    evidence['received_od']=plan
    evidence['pinned_inputs'].extend([{'kind':'RECEIVED_OD_EFFECTIVE_READER','sha256':expected_inheritance_sha256},
                                      {'kind':'RECEIVED_OD_COMPILED_PLAN','sha256':canonical_sha256(plan)}])
    doc['config_revision']+=1
    return {'document':doc,'coordinate_changes':changed,'response_changes':response_changes,'fields':len(plans),'objects':len(pool),'group_memberships':sum(len(p['group_ids']) for p in plans.values()),'native_authority':'NOT_GRANTED'}


def verify_received_od_projection(doc: Mapping[str, Any]) -> None:
    """Use exact derived obligations at the actual projection entrance.

    Source config/profile is still externally pinned by incumbent loader. This is
    not a substitute for that external authority. Source-local slices retain the
    full shared plan, but only selected emitting slots are tested here.
    """
    evidence=doc['evidence']; p=evidence.get('received_od')
    attached=any('inherited_OD_references' in q.get('item_evidence',{}).get('source_native_documentary',{}) for q in doc['questions'])
    pins=[x for x in evidence['pinned_inputs'] if x.get('kind')=='RECEIVED_OD_EFFECTIVE_READER']
    plan_pins=[x for x in evidence['pinned_inputs'] if x.get('kind')=='RECEIVED_OD_COMPILED_PLAN']
    if p is None:
        if attached or pins or plan_pins or any(x.get('kind')=='GOLDENMOP_S1_R3_RECEIPT' for x in evidence['pinned_inputs']):_fail('RECEIVED_OD_UNCOMPILED_APPLICABLE_SOURCE')
        return
    def need(ok,why):
        if not ok:_fail('RECEIVED_OD_PROJECTION_'+why)
    need(p['scope']=='SOURCE_STATIC_CANDIDATE_NO_NEW_AUTHORITY' and p['source_sha256']==doc['binding']['source_sha256']==doc['identity']['expected_source_sha256'] and len(pins)==1 and pins[0]['sha256']==p['input_sha256'],'SOURCE_OR_PIN')
    need(len(plan_pins)==1 and plan_pins[0]['sha256']==canonical_sha256(p),'PLAN_PIN')
    fields=p['fields'];groups=p['groups']; physical={x['name']:x['ordinal'] for x in doc['physical_slots']}
    need(set(physical)==set(fields),'FIELD_CENSUS')
    selected=evidence.get('received_od_slice')
    expected=p['incidence']
    if selected is not None:
        need(selected.get('plan_sha256')==plan_pins[0]['sha256'],'SLICE_PLAN_PIN')
        need(set(selected)=={'plan_sha256','response','coordinate','weight'},'SLICE_SHAPE')
        for k in ('response','coordinate','weight'):
            need(set(selected[k])<=set(expected[k]),'SLICE_OUTSIDE_RECEIVED_INCIDENCE '+k)
        expected=selected
    for k in ('response','coordinate','weight'):
        actual=[s['slot']['name'] for s in doc[k+'_slots']]
        need(len(actual)==len(set(actual)) and set(actual)==set(expected[k]),'EMITTING_INCIDENCE '+k)
    if p.get('receipt_representation')=='active_records':
        used={rid for f in fields.values() for rid in f['objects']}
        archived=p.get('reference_only_unconsumed_rule_ids',[])
        need(isinstance(archived,list) and all(isinstance(rid,str) for rid in archived)
             and archived==sorted(set(archived)) and not (used & set(archived))
             and used|set(archived)==set(p['object_hashes']),'REFERENCE_ONLY_RULE_PARTITION')
        need(all(gid in p['object_hashes'] and g.get('id')==gid and g.get('sha256')==p['object_hashes'][gid]==canonical_sha256(g['body']) and g['members']==g['body']['members'] and set(g['members'])<=set(fields) for gid,g in groups.items()),'CONTINUING_GROUP_BODY')
        need(all(set(f['group_ids'])=={gid for gid,g in groups.items() if name in g['members']} and set(f['group_ids'])<=set(f['objects']) for name,f in fields.items()),'CONTINUING_GROUP_INCIDENCE')
        for k in ('response','coordinate','weight'):
            for section in doc[k+'_slots']:
                need(canonical_sha256(section)==p['slot_rule_hashes'][k].get(section['slot']['name']),
                     'CONTINUING_SLOT_RULE_CHANGED '+section['slot']['name'])
    qids={q['question_id']:q for q in doc['questions']}
    need(len(qids)==len(doc['questions']),'DUPLICATE_QUESTION')
    for s in doc['response_slots']:
        f=s['slot']['name']; x=fields[f]; q=qids[s['question_id']]
        need(s['slot']['ordinal']==physical[f] and q['native_question_ref']==x['native_question_ref'],'RESPONSE_ID '+f)
        for raw,mapping in x['recorded_missing_states'].items():
            target=mapping['raw_value'] if 'raw_value' in mapping else float(raw)
            hits=[v for v in s['values'] if (v['raw_value']==target if 'raw_value' not in mapping else _typed_raw_key(v['raw_value'])==_typed_raw_key(target)) and v['missing_state']==mapping['physical_state'] and v.get('source_missing_declaration')==mapping['declaration']]
            need(len(hits)==1 and hits[0]['response_state']==mapping['state'] and hits[0].get('canonical_value') is None and hits[0].get('transform_authority_ref') is None,'MISSING_RESPONSE_STATE '+f+':'+raw)
        for gid in x['group_ids']:
            group=groups[gid]['body'];need(f in group['members'],'GROUP_MEMBER '+f)
            for val in s['values']:
                for occ in val['occurrences']:
                    m=occ['multiplicity_order_rank_fields']
                    if 'maximum_selected' in group:
                        need(m.get('kind')=='MULTISELECT_CHILD_COLUMN' and m.get('source_native_selection_group_maximum')==group['maximum_selected'] and m.get('source_native_selection_group_member_count')==len(group['members']) and m.get('source_native_selection_group_member_index')==group['members'].index(f),'SELECTION_TOPOLOGY '+f)
                    else:
                        need(m.get('kind')=='SOURCE_NATIVE_RANK_POSITION_SINGLE_COLUMN' and m.get('source_rank_position')==group['members'].index(f)+1 and m.get('paired_source_column')==next(k for k in group['members'] if k!=f),'RANK_TOPOLOGY '+f)
    for s in doc['coordinate_slots']:
        f=s['slot']['name'];need(s['slot']['ordinal']==physical[f],'COORDINATE_ID '+f)
        for raw in fields[f]['conflicts']:
            hits=[v for v in s['values'] if v['raw_value']==float(raw) and v['missing_state']=='OBSERVED_STORAGE_VALUE' and v.get('source_missing_declaration') is None]
            need(len(hits)==1 and hits[0]['coordinate_state']=='NOT_LAWFULLY_CONDITIONABLE' and hits[0].get('canonical_value') is None,'COORDINATE_HOLD '+f+':'+raw)
    # No additional role, weight, route or native permission is issued here.



def preview_native_declaration_evidence(row, evidence, *, expected_row_sha256,
                                        expected_evidence_sha256, expected_source_sha256,
                                        corrected_tokens=None):
    """Read-only declaration/label court; not a receipt or configuration entrance.

    The caller verifies archive and independent-review pins and the exact edition
    and dependency inventory. The prospective row is local only, and its hash
    and narrow column changes are returned for existing successor receiving.
    No operative compiler hold is disabled, no semantic fields are modified.
    """
    name = row['var_name']
    if canonical_sha256(row) != expected_row_sha256 or canonical_sha256(evidence) != expected_evidence_sha256:
        _fail('NATIVE_EVIDENCE_EXACT_PIN_CONFLICT', name)
    if evidence['source']['sha256'] != expected_source_sha256 or evidence['field'] != name or evidence['physical']['name'] != name or evidence['documentary']['row_sha256'] != expected_row_sha256:
        _fail('NATIVE_EVIDENCE_FIELD_OR_SOURCE_CONFLICT', name)
    physical = evidence['physical']; source = evidence['source']; incidence = evidence['incidence']
    if not incidence['reconciles_to_rows'] or incidence['state_count_sum'] != source['row_count'] or incidence['row_count'] != source['row_count']:
        _fail('NATIVE_EVIDENCE_INCIDENCE_CONFLICT', name)
    conflicts = physical['missing_declaration_conflicts']
    overlap = False
    if conflicts:
        import struct
        legacy = _json_value(row.get('legacy_native_missing_declarations_json'),name,None)
        declared = _json_value(row.get('native_missing_declarations_json'),name,None)
        ds = physical['missing_declarations']
        # Require the actual raw -3 record and exact evidence of first-match
        # classification. Other conflict kinds and partial inventories refuse.
        if (source.get('format')!='SAV' or physical.get('storage_type')!='double'
                or not isinstance(legacy,Mapping) or legacy.get('record_count')!=-3
                or not isinstance(declared,Mapping) or declared.get('kind')!='inclusive_range_plus_discrete'
                or declared.get('raw_type')!=-3 or not isinstance(ds,list) or len(ds)!=2
                or ds[0].get('kind')!='range' or ds[1].get('kind')!='discrete'):
            _fail('NATIVE_EVIDENCE_DECLARATION_CONFLICT', name)
        vals=[ds[0].get('lo'),ds[0].get('hi'),ds[1].get('value')]
        if not all(type(v) in (int,float) and math.isfinite(v) for v in vals):
            _fail('NATIVE_EVIDENCE_DECLARATION_CONFLICT', name)
        if (not vals[0] <= vals[2] <= vals[1] or declared.get('values')!=vals
                or legacy.get('numeric_declarations')!=vals
                or conflicts!=['DISCRETE_INSIDE_RANGE_DECLARATION:'+str(float(vals[2]))]
                or incidence.get('conflicts')!=conflicts):
            _fail('NATIVE_EVIDENCE_DECLARATION_CONFLICT', name)
        hx=legacy.get('raw_hex')
        if not isinstance(hx,list) or len(hx)!=3 or not any(
                hx==[struct.pack(end+'d',v).hex() for v in vals] for end in ('<','>')):
            _fail('NATIVE_OVERLAP_RAW_RECORD_CONFLICT',name)
        inv=incidence.get('distinct_observed_values',{})
        entries=inv.get('numeric_inventory')
        from rawlsing_next.pre553_source_backed_c11_facade import physical_value_binding_key
        if (inv.get('high_cardinality') or not isinstance(entries,list) or inv.get('exact')!=len(entries)
                or len({x.get('binding_key') for x in entries})!=len(entries)):
            _fail('NATIVE_OVERLAP_EXACT_INCIDENCE_REQUIRED',name)
        counts={}; shadow=0
        for x in entries:
            raw=x.get('typed_value');n=x.get('count')
            if type(raw) is not float or x.get('python_type')!='float' or type(n) is not int or n<=0:
                _fail('NATIVE_OVERLAP_EXACT_INCIDENCE_REQUIRED',name)
            state,chosen=classify_physical_value(raw,tuple(ds))
            if state.value!=x.get('physical_state') or physical_value_binding_key(raw,state,chosen)!=x.get('binding_key'):
                _fail('NATIVE_OVERLAP_BINDING_CONFLICT',name)
            counts[state.value]=counts.get(state.value,0)+n
            if raw==vals[2]:shadow+=n
        if counts!=incidence.get('state_counts') or sum(counts.values())!=source['row_count'] or shadow<=0:
            _fail('NATIVE_OVERLAP_INCIDENCE_CONFLICT',name)
        overlap=True
    holds = _json_value(row['uniformization_holds_json'], name, None)
    if holds != evidence['documentary']['holds']:
        _fail('NATIVE_EVIDENCE_HOLD_CONFLICT', name)
    if row.get('native_ordinal') not in (None,'') and int(row['native_ordinal']) != physical['ordinal']:
        _fail('NATIVE_EVIDENCE_ORDINAL_CONFLICT', name)
    is_string = physical['storage_type'] == 'string'
    if (row['storage_type'] != 'numeric') != is_string:
        _fail('NATIVE_EVIDENCE_STORAGE_GRAIN_CONFLICT', name)
    fmt = source['format']; native_holds = [h for h in holds if h['operation']=='native_declaration_compile']
    q=copy.deepcopy(row)
    if fmt=='DTA':
        if (not isinstance(corrected_tokens, Mapping) or corrected_tokens.get('field')!=name or corrected_tokens.get('ordinal')!=physical['ordinal']
            or corrected_tokens.get('raw_extended_missing')!=0 or corrected_tokens.get('raw_system_missing')!=incidence['state_counts'].get('SYSTEM_MISSING',0)
            or corrected_tokens.get('reader_count_equals_raw_system_plus_extended') is not True):
            _fail('CORRECTED_DTA_TOKEN_EVIDENCE_REQUIRED', name)
        if physical['missing_declarations']:
            _fail('DTA_NONEMPTY_DECLARATION_REQUIRES_SEPARATE_COURT', name)
    if overlap:
        if native_holds!=[{'operation':'native_declaration_compile','reason':'NATIVE_RANGE_OVERLAP_OR_ORDER_HELD'}]:
            _fail('NATIVE_OVERLAP_PRIOR_HOLD_CONFLICT',name)
        q['native_missing_declarations_json']=json.dumps(dict(declared,overlap_policy='NATIVE_RANGE_FIRST_REDUNDANT_POINT'),sort_keys=True,separators=(',',':'),ensure_ascii=False)
        q['uniformization_holds_json']=json.dumps([h for h in holds if h['operation']!='native_declaration_compile'],sort_keys=True,separators=(',',':'),ensure_ascii=False)
    elif native_holds:
        if len(native_holds)!=1 or native_holds[0]['reason'] not in {'DTA_STORAGE_DECLARATION_PARITY_HELD','STRING_DECLARATION_PARITY_HELD'}:
            _fail('NATIVE_EVIDENCE_UNSUPPORTED_PRIOR_HOLD', name)
        if fmt!='DTA' and not (fmt=='SAV' and is_string):
            _fail('NATIVE_EVIDENCE_TYPED_FORMAT_CONFLICT', name)
        raw={'kind':'typed_declarations','source_format':fmt,'value_type':'string' if is_string else 'numeric','declarations':physical['missing_declarations']}
        q['native_missing_declarations_json']=json.dumps(raw,sort_keys=True,separators=(',',':'),ensure_ascii=False)
        q['native_missing_kind']='typed_declarations'
        q['native_missing_values_json']=json.dumps([d.get('reader_token',d.get('value')) for d in raw['declarations']],separators=(',',':'),ensure_ascii=False)
        q['uniformization_holds_json']=json.dumps([h for h in holds if h['operation']!='native_declaration_compile'],sort_keys=True,separators=(',',':'),ensure_ascii=False)
    ctx=_validate_typed_context(q,physical,{'source_format':fmt});decl=_codebook_declarations(q,name)
    _validate_declarations_against_physical(physical,name,decl,typed=ctx is not None)
    labels=_codebook_labels(q,name)
    _validate_labels_against_physical(physical,name,labels,ctx)
    changed={k:{'before':row.get(k),'after':v} for k,v in q.items() if row.get(k)!=v}
    if set(changed)-{'native_missing_declarations_json','native_missing_kind','native_missing_values_json','uniformization_holds_json'}:
        _fail('NATIVE_EVIDENCE_UNEXPECTED_CHANGE',name)
    return {'proposed_row_sha256':canonical_sha256(q),'changed_columns':changed,
            'declarations':list(decl),'label_count':len(labels),'retained_other_holds':[h for h in holds if h['operation']!='native_declaration_compile'],
            'scope':'DECLARATION_AND_LABEL_PARITY_ONLY__NOT_RECEIVED_OR_CONFIGURABLE'}
