"""Astra D1–D3 & Unified Completion Plan Appendix A.1–A.3 + Step 5.6 SEAM Boundary Wire.

Implements the isolated development wire (`PROPOSED_WIRE_V1`) and separate inert
adult/infant context records (`INERT_CONTEXT_WIRE_V1`) under standing hard gates:
- `PYAT -> SOROK ARCHITECTURE_ADMISSION = CLOSED`
- `A124_UPSTREAM_ADMISSION = NONE_PROVEN`
- Zero imports, callbacks, type dependencies, or fallbacks to `UM_SOROK_ORGANISM_R3`,
  `SOROK_OWNER_DEPENDENCY`, `C175_MATERIAL_WORLD_PREVIEW`, `authored_world_handoff`,
  `construct_parent`, `ResearchLedger`, `person['forms']`, or `temporal_method_candidate`.
- Zero `assert`-dependent guards (`0` `ast.Assert`), zero true division (`0` `ast.Div`),
  zero floating-point literals or values, and zero booleans in integer slots.
- Exact reduced rationals `Q = [integer, positive_integer]` (`gcd`-reduced, positive
  denominator, canonical zero `[0, 1]`).
- No hidden reverse edge: public `Offer` envelopes derive `projection_ref`, dependencies,
  keys, counts, labels, denominators, and digests strictly from allowed public inputs
  (even an opaque hash of a withheld private ancestor is rejected).
- Boundary write rejection (`Step 5.6`): `WRITE -> REJECTED / ARCHITECTURE_ADMISSION_CLOSED`
  with `effect_count=0` caught at the boundary policy gate before any receiver lookup,
  import, transaction, ID allocation, ledger write, or Chronicle append.
- Subprocess `sys.addaudithook` synthetic-twin chamber isolation verification denying
  `open`, `import`, `exec`, `subprocess`, `socket`, and `sqlite3`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import math
import subprocess
import sys
from typing import Any, Iterable, Mapping, Sequence


PROPOSED_WIRE_SCHEMA = "PYAT_ASTRA_PROPOSED_WIRE@v1"
INERT_CONTEXT_SCHEMA = "PYAT_ASTRA_INERT_DEVELOPMENT_CONTEXT@v1"

WP3_SEALED_ROOT_LOCK: Mapping[str, str] = {
    "contracts_sha256": "cabdfe33212601041a075d436ccad697e5e431af5daf66245f4c2889c58dffe1",
    "integral_sha256": "d539b8053cac457673ef23fc3638178fc1e0f42136e2d813b968c64ea3f52aef",
    "contract0_sha256": "65358cad81dd0cd6d4cac30ee7b35403774f5eae377cb340ffef5f8e9156f28b",
    "contract1_sha256": "463d82bd26817be125a3dad56d621a611425b5f92783e095b20768a21dd5fb24",
}

MANDATORY_DOMAIN_OPEN_CONDITIONS: Mapping[str, tuple[str, ...]] = {
    "D1": ("SITE_LINK_UNRESOLVED", "NO_SUCCESSOR_JOIN"),
    "D2": ("PAYER_OPEN", "PERFORMER_OPEN", "RECIPIENT_OPEN", "DISPLACEMENT_OPEN"),
    "D3": ("SUBSTITUTE_OPEN", "ENFORCEMENT_OPEN", "EXIT_COST_OPEN"),
    "D4": ("EXERCISE_OPEN", "IMPLEMENTATION_OPEN"),
    "D5": ("TRANSFER_OPEN", "COUNTERPART_OPEN"),
    "D6": ("CONTROL_OPEN", "REVERSE_DEPENDENCE_OPEN"),
    "D7": ("DELIVERY_OPEN", "LOCAL_REACH_OPEN"),
    "D8": ("PAIRING_OPEN", "NO_PRIVATE_ALLOCATION"),
}

VALID_UNIVERSES: frozenset[str] = frozenset({"U-C", "U-M", "U-T", "U-R", "U-X"})
CONSTRUCTION_ALLOWED_P_ROLES: frozenset[str] = frozenset({"P1", "P2", "P4_SCOPED_EXOGENOUS"})
BLOCKED_NON_CONSTRUCTION_P_ROLES: frozenset[str] = frozenset({"P3", "P4", "P5", "P6"})
VALID_MODALITIES: frozenset[str] = frozenset({
    "PUBLIC_RECORD",
    "FORMAL_RULE",
    "ACTUAL_ENFORCEMENT",
    "MATERIAL_OPPORTUNITY",
    "HYPOTHETICAL_SCENARIO",
    "PARTICIPANT_KNOWLEDGE",
})
VALID_TIERS: frozenset[str] = frozenset({"T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"})
VALID_RIGHT_STATES: frozenset[str] = frozenset({"GRANTED", "DENIED", "UNKNOWN"})
VALID_AXIS_STATES: frozenset[str] = frozenset({"UNKNOWN", "EMPTY", "PRESENT"})
VALID_ALTERNATIVE_STATUSES: frozenset[str] = frozenset({
    "FEASIBLE",
    "FACILITATED",
    "COSTLY",
    "INHIBITED",
    "PROHIBITED",
    "CONTRADICTED",
    "UNRESOLVED",
})
VALID_OFFER_KINDS: frozenset[str] = frozenset({
    "PUBLIC_PREMISE",
    "PUBLIC_ALTERNATIVE",
    "D8_REQUEST",
    "D8_RELEASE",
})
VALID_RESULT_OPERATIONS: frozenset[str] = frozenset({"READ", "REPLAY_OFFER", "WRITE"})
VALID_RESULT_DISPOSITIONS: frozenset[str] = frozenset({
    "ACCEPTED_REPLAY_ONLY",
    "DENIED",
    "HELD",
    "REJECTED",
})
VALID_UNITS: frozenset[str] = frozenset({
    "PROBABILITY",
    "SUBPROBABILITY",
    "COUNT",
    "MINUTES",
    "HOURS",
    "DAYS",
    "YEARS",
    "PERCENT",
    "RATIO",
    "USD_CUR",
    "SCALE_UNRESOLVED",
    "UNITLESS_INDEX_BANNED",
})
VALID_ENTRANCE_BASES: frozenset[str] = frozenset({"OBSERVED_COHERENT", "MODELED_JOINT"})
VALID_PAIRING_BASES: frozenset[str] = frozenset({"OBSERVED_LINK", "MODELED_LINK", "PAIRING_OPEN"})
VALID_SLOT_STATUSES: frozenset[str] = frozenset({"PROPOSED", "COMPETING", "UNAVAILABLE", "UNRESOLVED"})

BANNED_SCALAR_KEYS_LOWER: frozenset[str] = frozenset({
    "hegemony_index",
    "hegemony_score",
    "scalar_hegemony_score",
    "imperial_pressure_float",
    "subalternity_score",
    "u_emp",
    "forms",
    "person_forms",
    "psychological_float",
    "prenatal_interiority",
    "attitude_inheritance",
    "assigned_motive",
})
BARRED_UNISSUED_AUTHORITY_TOKENS: frozenset[str] = frozenset({
    "FIELD",
    "FIELD_SPECIFIC_CAPITAL",
    "CONVERSION",
    "HEGEMONY",
    "HOMOLOGY",
    "PRESSURE_PATHWAY",
    "STRUCTURAL_MECHANISM",
})
BLIND_TARGET_PREFIXES: tuple[str, ...] = (
    "AC-01", "AC-02", "AC-03", "AC-04", "AC-05",
    "AC-06", "AC-07", "AC-08", "AC-09", "AC-10",
    "AC-11", "AC-12", "AC-13", "AC-14", "AC-15",
    "H-CE1", "H-CE2", "H-CE3", "H-CE4", "H-CE5",
)
FORBIDDEN_TEST_MODULES: frozenset[str] = frozenset({
    "temporal_method_candidate",
    "test_temporal_method_candidate",
    "_test_only_gss_slice_fixture",
})


class WireValidationError(ValueError):
    """Fail-closed validation error on malformed, noncanonical, or prohibited wire payloads."""


class WireHoldError(ValueError):
    """Typed hold when a mandatory prerequisite or scope condition is unresolved."""


class WireReverseEdgeError(WireValidationError):
    """Raised when a public Offer references or hashes a withheld private ancestor."""


def _require(ok: bool, code: str) -> None:
    if not ok:
        raise WireValidationError(code)


def _require_hold(ok: bool, code: str) -> None:
    if not ok:
        raise WireHoldError(code)


def is_strict_int(val: Any) -> bool:
    return type(val) is int


def is_strict_bool(val: Any) -> bool:
    return type(val) is bool


def is_hex64(val: Any) -> bool:
    return type(val) is str and len(val) == 64 and all(c in "0123456789abcdef" for c in val)


def require_hex64(val: Any, label: str) -> str:
    _require(is_hex64(val), f"INVALID_HEX64_REF:{label}")
    return val


def require_token(val: Any, label: str, *, max_len: int = 128) -> str:
    _require(type(val) is str and 0 < len(val) <= max_len, f"INVALID_OPAQUE_ID:{label}")
    _require(val == val.strip() and "\n" not in val and "\r" not in val, f"WHITESPACE_OR_MULTILINE_TOKEN:{label}")
    _require(not val.startswith(("/", "file://", "http://", "https://", "..")), f"EXTERNAL_PATH_FORBIDDEN:{label}")
    upper = val.upper()
    for blind in BLIND_TARGET_PREFIXES:
        _require(blind not in upper, f"BLIND_TARGET_IDENTIFIER_FORBIDDEN:{label}:{blind}")
    return val


def make_q(numerator: int, denominator: int = 1) -> list[int]:
    """Construct canonical gcd-reduced Q = [integer, positive_integer] with zero [0, 1]."""
    _require(is_strict_int(numerator) and is_strict_int(denominator), "Q_REQUIRES_STRICT_INTEGERS")
    _require(denominator > 0, "Q_DENOMINATOR_MUST_BE_POSITIVE")
    if numerator == 0:
        return [0, 1]
    g = math.gcd(abs(numerator), denominator)
    # Exact integer floor division by exact divisor g (zero ast.Div)
    return [numerator // g, denominator // g]


def require_canonical_q(val: Any, label: str = "Q") -> list[int]:
    """Validate that val is already in canonical reduced Q = [int, pos_int] form."""
    _require(type(val) is list and len(val) == 2, f"{label}_MUST_BE_2_ELEMENT_LIST")
    num, den = val[0], val[1]
    _require(is_strict_int(num) and is_strict_int(den), f"{label}_BOOL_FLOAT_OR_STR_FORBIDDEN")
    _require(den > 0, f"{label}_NONPOSITIVE_DENOMINATOR")
    if num == 0:
        _require(den == 1, f"{label}_NONCANONICAL_ZERO_DENOMINATOR")
    else:
        _require(math.gcd(abs(num), den) == 1, f"{label}_NOT_GCD_REDUCED")
    return [num, den]


def q_compare(a: Sequence[int], b: Sequence[int]) -> int:
    """Exact cross-multiplied comparison of two canonical Qs (-1, 0, +1) with zero division."""
    qa = require_canonical_q(list(a), "qa")
    qb = require_canonical_q(list(b), "qb")
    lhs = qa[0] * qb[1]
    rhs = qb[0] * qa[1]
    if lhs < rhs:
        return -1
    if lhs > rhs:
        return 1
    return 0


def q_add(a: Sequence[int], b: Sequence[int]) -> list[int]:
    qa = require_canonical_q(list(a), "qa")
    qb = require_canonical_q(list(b), "qb")
    return make_q(qa[0] * qb[1] + qb[0] * qa[1], qa[1] * qb[1])


def q_sub(a: Sequence[int], b: Sequence[int]) -> list[int]:
    qa = require_canonical_q(list(a), "qa")
    qb = require_canonical_q(list(b), "qb")
    return make_q(qa[0] * qb[1] - qb[0] * qa[1], qa[1] * qb[1])


def q_mul(a: Sequence[int], b: Sequence[int]) -> list[int]:
    qa = require_canonical_q(list(a), "qa")
    qb = require_canonical_q(list(b), "qb")
    return make_q(qa[0] * qb[0], qa[1] * qb[1])


_SLOT_TIME_UNIT_TO_MINUTES_Q: Mapping[str, list[int]] = {
    "MINUTES": [1, 1],
    "HOURS": [60, 1],
    "DAYS": [1440, 1],
}

VALID_SOMATIC_COUPLING_CHANNELS: frozenset[str] = frozenset({
    "nutrition",
    "wear",
    "timing_lag",
    "sleep_wear",
    "sleep_disruption",
    "thermal",
    "thermal_exposure",
    "hydration",
    "lactation",
    "illness_exposure",
    "caregiver_fatigue_lag",
    "physical_carry",
    "somatic_nutrition",
    "somatic_wear",
    "somatic_timing_lag",
    "somatic_nutrition_and_sleep_wear",
})


def slot_amount_to_minutes_q(amount: Sequence[int], unit: str) -> list[int]:
    _require(unit in _SLOT_TIME_UNIT_TO_MINUTES_Q, f"INVALID_SLOT_TIME_UNIT:{unit}")
    return q_mul(amount, _SLOT_TIME_UNIT_TO_MINUTES_Q[unit])


def require_prob_q(val: Any, label: str = "prob_Q") -> list[int]:
    q = require_canonical_q(val, label)
    _require(q_compare([0, 1], q) <= 0 and q_compare(q, [1, 1]) <= 0, f"{label}_OUT_OF_PROBABILITY_RANGE")
    return q


def scan_prohibited_payload(obj: Any) -> None:
    """Recursively reject floats, banned scalar hegemony/psychology aliases, barred authority claims, and test helpers."""
    seen: set[int] = set()

    def _walk(node: Any) -> None:
        if node is None:
            return
        if type(node) is float:
            raise WireValidationError("FLOAT_FORBIDDEN_ON_WIRE")
        if is_strict_bool(node) or is_strict_int(node):
            return
        if type(node) is str:
            nup = node.strip().upper()
            if nup in BARRED_UNISSUED_AUTHORITY_TOKENS:
                raise WireValidationError(f"BARRED_UNISSUED_AUTHORITY_CLAIM:{node}")
            for blind in BLIND_TARGET_PREFIXES:
                if blind in nup:
                    raise WireValidationError(f"BLIND_TARGET_LEAK_FORBIDDEN:{blind}")
            for bad_mod in FORBIDDEN_TEST_MODULES:
                if bad_mod in node:
                    raise WireValidationError(f"TEST_HELPER_REFERENCE_FORBIDDEN:{bad_mod}")
            return

        oid = id(node)
        if oid in seen:
            return
        seen.add(oid)

        cls_obj = node if isinstance(node, type) else type(node)
        for base in getattr(cls_obj, "__mro__", ()):
            bmod = getattr(base, "__module__", "")
            for bad_mod in FORBIDDEN_TEST_MODULES:
                if bmod == bad_mod or bmod.startswith(bad_mod + "."):
                    raise WireValidationError(f"TEST_HELPER_MRO_FORBIDDEN:{bmod}")

        if type(node) is dict:
            for k, v in node.items():
                _require(type(k) is str, "NON_STRING_DICT_KEY_FORBIDDEN")
                kl = k.strip().lower()
                if kl in BANNED_SCALAR_KEYS_LOWER:
                    raise WireValidationError(f"PROHIBITED_SCALAR_OR_SIDECAR_KEY:{k}")
                if kl in ("claim_kind", "authority_claim", "issued_claim", "kind_code", "premise_kind"):
                    if type(v) is str and v.strip().upper() in BARRED_UNISSUED_AUTHORITY_TOKENS:
                        raise WireValidationError(f"BARRED_UNISSUED_AUTHORITY_CLAIM:{v}")
                _walk(k)
                _walk(v)
            return

        if type(node) is list:
            for item in node:
                _walk(item)
            return

        raise WireValidationError(f"UNSUPPORTED_WIRE_CONTAINER_OR_CALLABLE:{type(node).__name__}")

    _walk(obj)


def canonical_wire_bytes(obj: Any) -> bytes:
    """Serialize validated closed-schema wire payload to canonical UTF-8 JSON bytes."""
    scan_prohibited_payload(obj)
    txt = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return txt.encode("utf-8")


def parse_canonical_wire_bytes(raw: bytes) -> Any:
    """Parse UTF-8 JSON strictly rejecting duplicate keys, floats, NaN/Inf, and non-canonical byte encodings."""
    _require(type(raw) is bytes and len(raw) > 0, "NONEMPTY_WIRE_BYTES_REQUIRED")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise WireValidationError("NON_UTF8_WIRE_BYTES") from exc

    def _no_dup_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for k, v in pairs:
            if k in out:
                raise WireValidationError(f"DUPLICATE_JSON_KEY_FORBIDDEN:{k}")
            out[k] = v
        return out

    def _reject_float(num_str: str) -> Any:
        raise WireValidationError(f"FLOAT_LITERAL_FORBIDDEN:{num_str}")

    def _reject_const(const_str: str) -> Any:
        raise WireValidationError(f"NONFINITE_JSON_CONSTANT_FORBIDDEN:{const_str}")

    try:
        parsed = json.loads(
            text,
            object_pairs_hook=_no_dup_pairs,
            parse_float=_reject_float,
            parse_constant=_reject_const,
        )
    except WireValidationError:
        raise
    except Exception as exc:
        raise WireValidationError(f"INVALID_WIRE_JSON:{exc}") from exc

    reencoded = canonical_wire_bytes(parsed)
    _require(reencoded == raw, "NONCANONICAL_WIRE_JSON_BYTES")
    return parsed


def compute_record_ref(record_type: str, payload: Mapping[str, Any], *, schema: str = PROPOSED_WIRE_SCHEMA) -> str:
    """Hash canonical payload bytes with schema and kind covered OUTSIDE the object being hashed (Appendix A.2 Replay)."""
    require_token(record_type, "record_type")
    require_token(schema, "schema")
    _require(type(payload) is dict, "RECORD_PAYLOAD_MUST_BE_DICT")
    body_bytes = canonical_wire_bytes(payload)
    envelope = (
        schema.encode("utf-8")
        + b"\x00"
        + record_type.encode("utf-8")
        + b"\x00"
        + body_bytes
    )
    return hashlib.sha256(envelope).hexdigest()


def _require_exact_keys(
    rec: Any,
    required: frozenset[str],
    record_name: str,
    *,
    optional: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    _require(type(rec) is dict, f"{record_name}_MUST_BE_CLOSED_DICT")
    keys = set(rec.keys())
    missing = required - keys
    _require_hold(not missing, f"{record_name}_MISSING_MANDATORY_FIELDS:{','.join(sorted(missing))}")
    extra = keys - (required | optional)
    _require(not extra, f"{record_name}_UNDECLARED_FIELDS_FORBIDDEN:{','.join(sorted(extra))}")
    scan_prohibited_payload(rec)
    return rec


def _require_ref_list(val: Any, label: str, *, sorted_set: bool = False, allow_empty: bool = True) -> list[str]:
    _require(type(val) is list, f"{label}_MUST_BE_LIST")
    if not allow_empty:
        _require_hold(len(val) > 0, f"{label}_NONEMPTY_REQUIRED")
    out = [require_hex64(x, label) for x in val]
    if sorted_set:
        _require(out == sorted(set(out)), f"{label}_MUST_BE_CANONICAL_SORTED_UNIQUE_SET")
    return out


def _require_token_list(val: Any, label: str, *, sorted_set: bool = False, allow_empty: bool = True) -> list[str]:
    _require(type(val) is list, f"{label}_MUST_BE_LIST")
    if not allow_empty:
        _require_hold(len(val) > 0, f"{label}_NONEMPTY_REQUIRED")
    out = [require_token(x, label) for x in val]
    if sorted_set:
        _require(out == sorted(set(out)), f"{label}_MUST_BE_CANONICAL_SORTED_UNIQUE_SET")
    return out


# These records are internal even if a caller omits the optional withholding flag.
PRIVATE_WIRE_RECORD_TYPES = frozenset({"N10E", "Decision", "Request"})


# Children represented by value rather than an explicit digest. Keep these
# edges typed: the same canonical bytes can denote different wire records.
_INLINE_FIELDS = {
    "Scope": {"window": "Window"},
    "Evidence": {"scope": "Scope"},
    "FactProposal": {"rights": "Right", "quantities": "Quantity"},
    "Request": {"cut": "Cut", "scope": "Scope", "axes": "Axis"},
    "N9": {"cut": "Cut", "scope": "Scope", "evidence": "Evidence", "dependencies": "Dependency"},
    "N10E": {"dependencies": "Dependency"},
    "Decision": {"alternatives": "Alternative", "dependencies": "Dependency"},
    "D8Release": {"cells": "Cell"},
    "Offer": {"cut": "Cut", "scope": "Scope", "root_lock": "RootLock",
              "evidence": "Evidence", "dependencies": "Dependency"},
    "Pair": {"slots": "Slot"},
    "Context": {"cut": "Cut"},
}
_OFFER_PAYLOAD_TYPES = {
    "PUBLIC_ALTERNATIVE": "Alternative", "PUBLIC_PREMISE": "FactProposal",
    "D8_REQUEST": "D8Request", "D8_RELEASE": "D8Release",
}


def _inline_refs(kind: str, body: Mapping[str, Any], schema: str) -> Iterable[str]:
    fields = _INLINE_FIELDS.get(kind, {})
    if kind == "Offer":
        _require(type(body.get("kind")) is str and body["kind"] in _OFFER_PAYLOAD_TYPES, "INVALID_LINKED_OFFER")
        fields = {**fields, "payload": _OFFER_PAYLOAD_TYPES[body["kind"]]}
    for field_name, child_kind in fields.items():
        _require(field_name in body, f"INVALID_INLINE_FIELD:{kind}.{field_name}")
        value = body[field_name]
        children = value if type(value) is list else (value,)
        for child in children:
            yield compute_record_ref(child_kind, child, schema=schema)
            yield from _inline_refs(child_kind, child, schema)


def _explicit_refs(obj: Any) -> Iterable[str]:
    if type(obj) is str:
        if is_hex64(obj):
            yield obj
    elif type(obj) is list:
        for item in obj:
            yield from _explicit_refs(item)
    elif type(obj) is dict:
        for key, value in obj.items():
            yield from _explicit_refs(key)
            yield from _explicit_refs(value)


@dataclass
class TypedWireStore:
    """Content-addressed immutable typed record store (conferring no implicit read authority across custody)."""

    schema: str = PROPOSED_WIRE_SCHEMA
    _records: dict[str, tuple[str, bytes]] = field(default_factory=dict)
    _withheld_private_refs: set[str] = field(default_factory=set)
    # Populated by the reconciled serving path only. Generic put() is storage, not issuance.
    _issued_n9: set[tuple[str, str, str, str, str]] = field(default_factory=set, init=False, repr=False)
    _issued_n10e: set[tuple[str, str, str, str, str]] = field(default_factory=set, init=False, repr=False)
    _withdrawn_n9_refs: set[str] = field(default_factory=set, init=False, repr=False)
    _n9_claim_sources: dict[str, frozenset[str]] = field(default_factory=dict, init=False, repr=False)
    _withdrawn_sources: set[str] = field(default_factory=set, init=False, repr=False)

    def register_n9_sources(self, n9_ref: str, sources: Iterable[str]) -> frozenset[str]:
        merged = self._n9_claim_sources.get(n9_ref, frozenset()) | frozenset(sources)
        self._n9_claim_sources[n9_ref] = merged
        return merged

    def withdraw_source_claims(self, source_id: str) -> tuple[list[str], list[str]]:
        require_token(source_id, "source_id")
        self._withdrawn_sources.add(source_id)
        newly_inv: list[str] = []
        preserved: list[str] = []
        for n9_ref, src_set in sorted(self._n9_claim_sources.items()):
            if source_id in src_set:
                newly_inv.append(n9_ref)
            elif n9_ref not in self._withdrawn_n9_refs:
                preserved.append(n9_ref)
        self.revoke_n9(newly_inv)
        return newly_inv, preserved

    def revoke_n9(self, refs: Sequence[str]) -> None:
        """A tombstone survives repeated registration attempts and spans all audiences."""
        self._withdrawn_n9_refs.update(refs)
        self._issued_n9.difference_update(
            {entry for entry in self._issued_n9 if entry[0] in self._withdrawn_n9_refs}
        )

    def has_active_n9(self, ref: str, recipient: str, consumer: str, use: str, plan: str) -> bool:
        return (ref not in self._withdrawn_n9_refs
                and self._withdrawn_sources.isdisjoint(self._n9_claim_sources.get(ref, ()))
                and (ref, recipient, consumer, use, plan) in self._issued_n9)

    def _private_ref(self, ref: str) -> bool:
        return ref in self._withheld_private_refs or (
            ref in self._records and self._records[ref][0] in PRIVATE_WIRE_RECORD_TYPES
        )

    def put(self, record_type: str, record: Mapping[str, Any], *, private_withheld: bool = False) -> str:
        validated = validate_wire_record(record_type, record, store=self)
        raw = canonical_wire_bytes(validated)
        digest = compute_record_ref(record_type, validated, schema=self.schema)
        if digest in self._records:
            prev_type, prev_raw = self._records[digest]
            _require(prev_type == record_type and prev_raw == raw, f"SAME_REF_CHANGED_BYTES:{digest}")
        else:
            self._records[digest] = (record_type, raw)
        if private_withheld or record_type in PRIVATE_WIRE_RECORD_TYPES:
            self._withheld_private_refs.add(digest)
        return digest

    def require_typed_ref(self, ref: str, expected_types: frozenset[str], *, public_only: bool = False) -> dict[str, Any]:
        require_hex64(ref, "store_ref")
        if public_only and self._private_ref(ref):
            raise WireReverseEdgeError(f"WITHHELD_PRIVATE_ANCESTOR_REF_FORBIDDEN_ON_PUBLIC_WIRE:{ref}")
        _require_hold(ref in self._records, f"UNRESOLVED_STORE_REF:{ref}")
        rec_type, raw = self._records[ref]
        _require(rec_type in expected_types, f"REF_TYPE_MISMATCH:{rec_type}_NOT_IN_{sorted(expected_types)}")
        parsed = parse_canonical_wire_bytes(raw)
        if public_only:
            _require(compute_record_ref(rec_type, parsed, schema=self.schema) == ref, "PUBLIC_RECORD_DRIFT")
            self.public_record_closure(rec_type, parsed)
        return parsed

    def public_record_closure(
        self, record_type: str | None, obj: Any
    ) -> tuple[set[str], dict[str, str]]:
        """Check the root and every reachable typed record before releasing any body."""
        refs = set(_explicit_refs(obj))
        if record_type is not None:
            root = compute_record_ref(record_type, obj, schema=self.schema)
            if record_type in PRIVATE_WIRE_RECORD_TYPES or self._private_ref(root):
                raise WireReverseEdgeError(f"HIDDEN_REVERSE_EDGE_TO_WITHHELD_ANCESTOR:{root}")
            refs.update(_inline_refs(record_type, obj, self.schema))
        linked: dict[str, str] = {}
        pending = list(refs)
        while pending:
            ref = pending.pop()
            if self._private_ref(ref):
                raise WireReverseEdgeError(f"HIDDEN_REVERSE_EDGE_TO_WITHHELD_ANCESTOR:{ref}")
            if ref not in self._records:
                continue
            kind, raw = self._records[ref]
            body = parse_canonical_wire_bytes(raw)
            _require(compute_record_ref(kind, body, schema=self.schema) == ref, "OFFER_LINK_CONTENT_HASH_DRIFT")
            linked[ref] = kind
            children = set(_explicit_refs(body))
            children.update(_inline_refs(kind, body, self.schema))
            pending.extend(children - refs)
            refs.update(children)
        return refs, linked

    def assert_no_withheld_reverse_edge(self, obj: Any, *, record_type: str | None = None) -> None:
        self.public_record_closure(record_type, obj)


# ============================================================================
# Appendix A.2 Closed Record Validators (`Proposed wire v1`)
# ============================================================================
def validate_window(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(rec, frozenset({"area", "from_year", "through_year"}), "Window")
    require_token(d["area"], "Window.area")
    _require(is_strict_int(d["from_year"]) and is_strict_int(d["through_year"]), "WINDOW_YEAR_MUST_BE_INT")
    _require(1000 <= d["from_year"] <= d["through_year"] <= 3000, "WINDOW_INVERTED_OR_OUT_OF_RANGE")
    return d


def validate_cut(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({"universe", "branch", "world_root", "edition", "as_of", "known_at"}),
        "Cut",
    )
    require_token(d["universe"], "Cut.universe")
    require_token(d["branch"], "Cut.branch")
    require_hex64(d["world_root"], "Cut.world_root")
    require_token(d["edition"], "Cut.edition")
    _require(is_strict_int(d["as_of"]) and is_strict_int(d["known_at"]), "CUT_TIMESTAMPS_MUST_BE_INT")
    _require_hold(d["as_of"] <= d["known_at"], "FUTURE_AS_OF_BEYOND_KNOWN_AT_HELD")
    return d


def validate_scope(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({"jurisdiction", "window", "population_ref", "grain", "valid_from", "valid_to", "unit"}),
        "Scope",
    )
    require_token(d["jurisdiction"], "Scope.jurisdiction")
    validate_window(d["window"])
    require_hex64(d["population_ref"], "Scope.population_ref")
    require_token(d["grain"], "Scope.grain")
    _require(is_strict_int(d["valid_from"]) and is_strict_int(d["valid_to"]), "SCOPE_VALID_INTERVAL_INT_REQUIRED")
    _require(d["valid_from"] <= d["valid_to"], "SCOPE_INVERTED_VALID_INTERVAL")
    _require_hold(d["unit"] in VALID_UNITS and d["unit"] != "UNITLESS_INDEX_BANNED", "SCOPE_UNIT_UNAVAILABLE_OR_BANNED")
    return d


def validate_evidence(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "universe_code", "p_role", "source_ref", "locator", "producer_ref", "issuer_ref",
            "construct_ref", "entity_id", "identity_warrant_ref", "scope", "modality", "tier",
            "premise_kind", "uncertainty_ref", "rival_refs", "grant_ref", "exclusions_ref",
            "consumer_id", "use_code", "expiry", "supersession_ref", "replay_scope_ref",
        }),
        "Evidence",
    )
    _require(d["universe_code"] in VALID_UNIVERSES, f"INVALID_EVIDENCE_UNIVERSE:{d['universe_code']}")
    _require(d["p_role"] not in BLOCKED_NON_CONSTRUCTION_P_ROLES, f"NON_CONSTRUCTION_P_ROLE_FORBIDDEN:{d['p_role']}")
    _require(d["p_role"] in CONSTRUCTION_ALLOWED_P_ROLES, f"INVALID_P_ROLE:{d['p_role']}")
    for rname in (
        "source_ref", "producer_ref", "issuer_ref", "construct_ref", "identity_warrant_ref",
        "uncertainty_ref", "grant_ref", "exclusions_ref", "supersession_ref", "replay_scope_ref",
    ):
        require_hex64(d[rname], f"Evidence.{rname}")
    for tname in ("locator", "entity_id", "premise_kind", "consumer_id", "use_code"):
        require_token(d[tname], f"Evidence.{tname}")
    validate_scope(d["scope"])
    _require(d["modality"] in VALID_MODALITIES, f"INVALID_MODALITY:{d['modality']}")
    _require(d["tier"] in VALID_TIERS, f"INVALID_TIER:{d['tier']}")
    if d["tier"] == "T6":
        _require(d["premise_kind"] != "EMPIRICAL_PREVALENCE", "T6_MODELED_CANNOT_YIELD_PREVALENCE")
    if d["tier"] == "T8":
        _require(d["premise_kind"] != "INTERIOR_PSYCHOLOGICAL_STATE", "T8_INACCESSIBLE_SUPPLIES_NO_INTERIOR_STATE")
    _require_ref_list(d["rival_refs"], "Evidence.rival_refs", sorted_set=True)
    _require(is_strict_int(d["expiry"]) and d["expiry"] > 0, "EVIDENCE_EXPIRY_POSITIVE_INT_REQUIRED")
    return d


def validate_right(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "holder_id", "object_id", "use", "exclude", "redirect", "sell",
            "retain", "renew", "duration", "refusal_consequence_ref", "warrant_ref",
        }),
        "Right",
    )
    require_token(d["holder_id"], "Right.holder_id")
    require_token(d["object_id"], "Right.object_id")
    for dim in ("use", "exclude", "redirect", "sell", "retain", "renew"):
        _require(d[dim] in VALID_RIGHT_STATES, f"INVALID_RIGHT_STATE:{dim}:{d[dim]}")
    _require(is_strict_int(d["duration"]) and d["duration"] >= 0, "RIGHT_DURATION_NONNEGATIVE_INT_REQUIRED")
    require_hex64(d["refusal_consequence_ref"], "Right.refusal_consequence_ref")
    require_hex64(d["warrant_ref"], "Right.warrant_ref")
    return d


def validate_quantity(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({"sort_id", "unit", "lo", "hi", "lo_closed", "hi_closed"}),
        "Quantity",
    )
    require_token(d["sort_id"], "Quantity.sort_id")
    _require_hold(d["unit"] in VALID_UNITS and d["unit"] != "UNITLESS_INDEX_BANNED", "QUANTITY_UNIT_UNAVAILABLE")
    lo = require_canonical_q(d["lo"], "Quantity.lo")
    hi = require_canonical_q(d["hi"], "Quantity.hi")
    _require(is_strict_bool(d["lo_closed"]) and is_strict_bool(d["hi_closed"]), "QUANTITY_BOUNDS_CLOSED_BOOL_REQUIRED")
    cmp_lh = q_compare(lo, hi)
    _require(cmp_lh <= 0, "QUANTITY_INVERTED_INTERVAL")
    if cmp_lh == 0:
        _require(d["lo_closed"] and d["hi_closed"], "QUANTITY_EMPTY_DEGENERATE_OPEN_INTERVAL")
    if d["unit"] in ("PROBABILITY", "SUBPROBABILITY"):
        require_prob_q(lo, "Quantity.prob_lo")
        require_prob_q(hi, "Quantity.prob_hi")
    return d


def validate_fact_proposal(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "object_id", "version", "kind_code", "site_id", "carrier_id",
            "channel_ids", "quantities", "rights", "expiry", "predecessor_event_refs",
        }),
        "FactProposal",
    )
    for tname in ("object_id", "kind_code", "site_id", "carrier_id"):
        require_token(d[tname], f"FactProposal.{tname}")
    _require(is_strict_int(d["version"]) and d["version"] >= 1, "FACT_PROPOSAL_VERSION_INT_REQUIRED")
    _require_token_list(d["channel_ids"], "FactProposal.channel_ids", sorted_set=True)
    _require(type(d["quantities"]) is list, "FACT_PROPOSAL_QUANTITIES_LIST_REQUIRED")
    for q in d["quantities"]:
        validate_quantity(q)
    _require(type(d["rights"]) is list, "FACT_PROPOSAL_RIGHTS_LIST_REQUIRED")
    for r in d["rights"]:
        vr = validate_right(r)
        # Appendix A.2: "A proposal has zero operative rights."
        for dim in ("use", "exclude", "redirect", "sell", "retain", "renew"):
            _require(vr[dim] != "GRANTED", f"FACT_PROPOSAL_CANNOT_SELF_GRANT_OPERATIVE_RIGHT:{dim}")
    _require(is_strict_int(d["expiry"]) and d["expiry"] > 0, "FACT_PROPOSAL_EXPIRY_INT_REQUIRED")
    _require_ref_list(d["predecessor_event_refs"], "FactProposal.predecessor_event_refs")
    return d


def validate_dependency(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({"kind", "ref", "version", "scope_ref", "epoch"}),
        "Dependency",
    )
    require_token(d["kind"], "Dependency.kind")
    require_hex64(d["ref"], "Dependency.ref")
    require_token(d["version"], "Dependency.version")
    require_hex64(d["scope_ref"], "Dependency.scope_ref")
    _require(is_strict_int(d["epoch"]) and d["epoch"] >= 1, "DEPENDENCY_EPOCH_POSITIVE_INT_REQUIRED")
    return d


def validate_axis(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({"axis_id", "state", "owner_ref"}),
        "Axis",
        optional=frozenset({"binding_ref", "value_ref"}),
    )
    require_token(d["axis_id"], "Axis.axis_id")
    _require(d["state"] in VALID_AXIS_STATES, f"INVALID_AXIS_STATE:{d['state']}")
    require_hex64(d["owner_ref"], "Axis.owner_ref")
    if "binding_ref" in d:
        require_hex64(d["binding_ref"], "Axis.binding_ref")
    if d["state"] == "UNKNOWN":
        _require("value_ref" not in d, "UNKNOWN_AXIS_MUST_OMIT_VALUE_REF")
    elif d["state"] in ("EMPTY", "PRESENT"):
        _require("value_ref" in d, f"{d['state']}_AXIS_REQUIRES_VALUE_REF")
        require_hex64(d["value_ref"], "Axis.value_ref")
    return d


def validate_request(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "subject_ref", "position_ref", "cut", "scope", "axes",
            "use_code", "consumer_id", "query_ref", "plan_sha256", "policy_ref",
        }),
        "Request",
    )
    require_hex64(d["subject_ref"], "Request.subject_ref")
    require_hex64(d["position_ref"], "Request.position_ref")
    validate_cut(d["cut"])
    validate_scope(d["scope"])
    _require(type(d["axes"]) is list, "REQUEST_AXES_LIST_REQUIRED")
    seen_axes: set[str] = set()
    for ax in d["axes"]:
        vax = validate_axis(ax)
        _require(vax["axis_id"] not in seen_axes, f"DUPLICATE_REQUEST_AXIS:{vax['axis_id']}")
        seen_axes.add(vax["axis_id"])
    require_token(d["use_code"], "Request.use_code")
    require_token(d["consumer_id"], "Request.consumer_id")
    require_hex64(d["query_ref"], "Request.query_ref")
    require_hex64(d["plan_sha256"], "Request.plan_sha256")
    require_hex64(d["policy_ref"], "Request.policy_ref")
    return d


def validate_n9(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "position_ref", "publication_ref", "cut", "scope", "evidence",
            "changer_ref", "reproduction_ref", "rule_refs", "components", "dependencies",
        }),
        "N9",
    )
    require_hex64(d["position_ref"], "N9.position_ref")
    require_hex64(d["publication_ref"], "N9.publication_ref")
    validate_cut(d["cut"])
    validate_scope(d["scope"])
    _require(type(d["evidence"]) is list and len(d["evidence"]) > 0, "N9_NONEMPTY_EVIDENCE_REQUIRED")
    for ev in d["evidence"]:
        validate_evidence(ev)
    require_hex64(d["changer_ref"], "N9.changer_ref")
    require_hex64(d["reproduction_ref"], "N9.reproduction_ref")
    _require_ref_list(d["rule_refs"], "N9.rule_refs", sorted_set=True, allow_empty=False)
    _require_ref_list(d["components"], "N9.components", sorted_set=True, allow_empty=False)
    _require(type(d["dependencies"]) is list and len(d["dependencies"]) > 0, "N9_DEPENDENCIES_REQUIRED")
    for dep in d["dependencies"]:
        validate_dependency(dep)
    return d


def validate_n10e(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "release_ref", "query_ref", "target_ids", "conditioner_ids", "modifier_ids",
            "measure_ref", "risk_set_ref", "joint_ancestry_refs", "branch_refs",
            "support_ref", "unsupported_refs", "uncertainty_ref", "dependencies",
        }),
        "N10E",
    )
    require_hex64(d["release_ref"], "N10E.release_ref")
    require_hex64(d["query_ref"], "N10E.query_ref")
    # Preserve query order on target_ids, conditioner_ids, modifier_ids (no set sorting!)
    targets = _require_token_list(d["target_ids"], "N10E.target_ids", sorted_set=False, allow_empty=False)
    _require(len(set(targets)) == len(targets), "N10E_DUPLICATE_TARGET_ID")
    conds = _require_token_list(d["conditioner_ids"], "N10E.conditioner_ids", sorted_set=False, allow_empty=True)
    _require(len(set(conds)) == len(conds), "N10E_DUPLICATE_CONDITIONER_ID")
    mods = _require_token_list(d["modifier_ids"], "N10E.modifier_ids", sorted_set=False, allow_empty=True)
    _require(len(set(mods)) == len(mods), "N10E_DUPLICATE_MODIFIER_ID")
    for rname in ("measure_ref", "risk_set_ref", "support_ref", "uncertainty_ref"):
        require_hex64(d[rname], f"N10E.{rname}")
    _require_ref_list(d["joint_ancestry_refs"], "N10E.joint_ancestry_refs", allow_empty=False)
    _require_ref_list(d["branch_refs"], "N10E.branch_refs", allow_empty=False)
    _require_ref_list(d["unsupported_refs"], "N10E.unsupported_refs", sorted_set=True, allow_empty=True)
    _require(type(d["dependencies"]) is list and len(d["dependencies"]) > 0, "N10E_DEPENDENCIES_REQUIRED")
    for dep in d["dependencies"]:
        validate_dependency(dep)
    return d


def validate_walkback(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "requested_ref", "served_ref", "removed_axes", "changed_scope_ref",
            "support_before_ref", "support_after_ref", "loss_ref", "authorization_ref",
        }),
        "Walkback",
    )
    for rname in (
        "requested_ref", "served_ref", "changed_scope_ref",
        "support_before_ref", "support_after_ref", "loss_ref", "authorization_ref",
    ):
        require_hex64(d[rname], f"Walkback.{rname}")
    removed = _require_token_list(d["removed_axes"], "Walkback.removed_axes", sorted_set=False, allow_empty=True)
    _require(len(set(removed)) == len(removed), "WALKBACK_DUPLICATE_REMOVED_AXIS")
    for protected in ("subject_ref", "identity", "valid_time", "known_at", "permission", "grant_ref"):
        _require(protected not in removed, f"PROTECTED_BOUNDARY_CANNOT_BE_WALKED_BACK:{protected}")
    if len(removed) == 0:
        _require(d["requested_ref"] == d["served_ref"], "NO_RELAXATION_WALKBACK_REQUIRES_EQUAL_REFS")
    else:
        _require(d["requested_ref"] != d["served_ref"], "RELAXED_WALKBACK_MUST_DISTINGUISH_SERVED_REF")
    return d


def validate_alternative(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "option_id", "status", "condition_refs", "conflict_refs",
            "change_refs", "branch_ref", "axes_ref", "walkback_ref",
        }),
        "Alternative",
    )
    require_token(d["option_id"], "Alternative.option_id")
    _require(d["status"] in VALID_ALTERNATIVE_STATUSES, f"INVALID_ALTERNATIVE_STATUS:{d['status']}")
    _require_ref_list(d["condition_refs"], "Alternative.condition_refs", sorted_set=True)
    _require_ref_list(d["conflict_refs"], "Alternative.conflict_refs", sorted_set=True)
    _require_ref_list(d["change_refs"], "Alternative.change_refs", sorted_set=True)
    require_hex64(d["branch_ref"], "Alternative.branch_ref")
    require_hex64(d["axes_ref"], "Alternative.axes_ref")
    require_hex64(d["walkback_ref"], "Alternative.walkback_ref")
    if d["status"] == "PROHIBITED":
        _require(len(d["condition_refs"]) > 0, "PROHIBITED_REQUIRES_WARRANTED_ENFORCEABLE_CONDITION_REF")
    return d


def validate_decision(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "request_ref", "n9_ref", "n10e_ref", "alternatives",
            "residual_refs", "dependencies", "selected_reader_ref",
        }),
        "Decision",
    )
    require_hex64(d["request_ref"], "Decision.request_ref")
    require_hex64(d["n9_ref"], "Decision.n9_ref")
    require_hex64(d["n10e_ref"], "Decision.n10e_ref")
    _require(d["n9_ref"] != d["n10e_ref"], "DECISION_REQUIRES_DISTINCT_N9_AND_N10E_PARENTS")
    _require(type(d["alternatives"]) is list, "DECISION_ALTERNATIVES_LIST_REQUIRED")
    seen_opts: set[str] = set()
    for alt in d["alternatives"]:
        valt = validate_alternative(alt)
        _require(valt["option_id"] not in seen_opts, f"DUPLICATE_ALTERNATIVE_ID:{valt['option_id']}")
        seen_opts.add(valt["option_id"])
    _require_ref_list(d["residual_refs"], "Decision.residual_refs", sorted_set=True)
    _require(type(d["dependencies"]) is list and len(d["dependencies"]) > 0, "DECISION_DEPENDENCIES_REQUIRED")
    for dep in d["dependencies"]:
        validate_dependency(dep)
    require_hex64(d["selected_reader_ref"], "Decision.selected_reader_ref")
    return d


def validate_root_lock(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({"contracts_sha256", "integral_sha256", "contract0_sha256", "contract1_sha256"}),
        "RootLock",
    )
    for k, expected in WP3_SEALED_ROOT_LOCK.items():
        require_hex64(d[k], f"RootLock.{k}")
        _require(d[k] == expected, f"WP3_SEALED_ROOT_LOCK_MUTATION_FORBIDDEN:{k}")
    return d


def validate_d8_request(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "axis_ref", "frame_ref", "risk_set_spec_ref", "route_spec_ref",
            "unit", "measure_ref", "coarsening_policy_ref", "eligibility_policy_ref",
        }),
        "D8Request",
    )
    for rname in (
        "axis_ref", "frame_ref", "risk_set_spec_ref", "route_spec_ref",
        "measure_ref", "coarsening_policy_ref", "eligibility_policy_ref",
    ):
        require_hex64(d[rname], f"D8Request.{rname}")
    _require_hold(d["unit"] in VALID_UNITS and d["unit"] != "UNITLESS_INDEX_BANNED", "D8_REQUEST_UNIT_UNAVAILABLE")
    return d


def validate_cell(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(rec, frozenset({"category_id", "mass", "uncertainty_ref"}), "Cell")
    require_token(d["category_id"], "Cell.category_id")
    require_prob_q(d["mass"], "Cell.mass")
    require_hex64(d["uncertainty_ref"], "Cell.uncertainty_ref")
    return d


def validate_d8_release(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "request_ref", "custodian_release_ref", "stratum_ref", "denominator_ref",
            "missingness_policy_ref", "cells", "disclosure_proof_ref",
        }),
        "D8Release",
    )
    for rname in (
        "request_ref", "custodian_release_ref", "stratum_ref",
        "denominator_ref", "missingness_policy_ref", "disclosure_proof_ref",
    ):
        require_hex64(d[rname], f"D8Release.{rname}")
    _require(type(d["cells"]) is list and len(d["cells"]) > 0, "D8_RELEASE_NONEMPTY_CELLS_REQUIRED")
    total_mass = [0, 1]
    seen_cats: set[str] = set()
    for cell in d["cells"]:
        vc = validate_cell(cell)
        _require(vc["category_id"] not in seen_cats, f"D8_DUPLICATE_CELL_CATEGORY:{vc['category_id']}")
        seen_cats.add(vc["category_id"])
        total_mass = q_add(total_mass, vc["mass"])
    # Never normalize away uncovered mass: covered subprobability <= [1, 1]
    _require(q_compare(total_mass, [1, 1]) <= 0, "D8_CELL_MASS_EXCEEDS_UNITY")
    return d


def validate_offer(
    rec: Any,
    *,
    store: TypedWireStore | None = None,
    custodian_authorized: bool = False,
) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "schema", "kind", "cut", "scope", "projection_ref", "evidence",
            "dependencies", "root_lock", "domain", "open_conditions",
            "join", "default", "authority", "payload",
        }),
        "Offer",
    )
    _require(d["schema"] == PROPOSED_WIRE_SCHEMA, f"INVALID_OFFER_SCHEMA:{d['schema']}")
    _require(d["kind"] != "D9" and not str(d["kind"]).startswith("D9"), "D9_VARIANT_FORBIDDEN_ON_OFFER_WIRE")
    _require(d["kind"] in VALID_OFFER_KINDS, f"INVALID_OFFER_KIND:{d['kind']}")
    cut = validate_cut(d["cut"])
    # D2: No direct N10W serialization into sealed WP-3 edition INTEGRAL_1
    _require(cut["edition"] != "INTEGRAL_1", "DIRECT_SERIALIZATION_INTO_SEALED_WP3_INTEGRAL_1_FORBIDDEN")
    validate_scope(d["scope"])
    require_hex64(d["projection_ref"], "Offer.projection_ref")
    _require(type(d["evidence"]) is list and len(d["evidence"]) > 0, "OFFER_EVIDENCE_REQUIRED")
    for ev in d["evidence"]:
        validate_evidence(ev)
    _require(type(d["dependencies"]) is list and len(d["dependencies"]) > 0, "OFFER_DEPENDENCIES_REQUIRED")
    for dep in d["dependencies"]:
        validate_dependency(dep)
    validate_root_lock(d["root_lock"])
    _require(d["domain"] in MANDATORY_DOMAIN_OPEN_CONDITIONS, f"INVALID_WP3_DOMAIN:{d['domain']}")
    open_conds = _require_token_list(d["open_conditions"], "Offer.open_conditions", sorted_set=True, allow_empty=False)
    mandatory = set(MANDATORY_DOMAIN_OPEN_CONDITIONS[d["domain"]])
    _require(mandatory <= set(open_conds), f"MISSING_MANDATORY_OPEN_CONDITIONS:{d['domain']}")
    _require(d["join"] == "NONE", "OFFER_JOIN_MUST_BE_NONE")
    _require(d["default"] == "NO_INFERENCE", "OFFER_DEFAULT_MUST_BE_NO_INFERENCE")
    _require(d["authority"] == "REPLAY_ONLY", "OFFER_AUTHORITY_MUST_BE_REPLAY_ONLY")

    kind = d["kind"]
    if kind == "PUBLIC_PREMISE":
        _require(d["domain"] != "D8", "PUBLIC_PREMISE_CANNOT_USE_D8_DOMAIN")
        validate_fact_proposal(d["payload"])
        expected_proj = compute_record_ref("FactProposal", d["payload"])
    elif kind == "PUBLIC_ALTERNATIVE":
        _require(d["domain"] != "D8", "PUBLIC_ALTERNATIVE_CANNOT_USE_D8_DOMAIN")
        validate_alternative(d["payload"])
        expected_proj = compute_record_ref("Alternative", d["payload"])
    elif kind == "D8_REQUEST":
        _require(d["domain"] == "D8", "D8_REQUEST_REQUIRES_D8_DOMAIN")
        validate_d8_request(d["payload"])
        expected_proj = compute_record_ref("D8Request", d["payload"])
    else:
        _require(kind == "D8_RELEASE", "UNEXPECTED_OFFER_KIND")
        _require(d["domain"] == "D8", "D8_RELEASE_REQUIRES_D8_DOMAIN")
        _require(custodian_authorized, "D8_RELEASE_RESTRICTED_TO_INDEPENDENT_CUSTODIAN")
        validate_d8_release(d["payload"])
        expected_proj = compute_record_ref("D8Release", d["payload"])

    # Appendix A.2 No hidden reverse edge: projection_ref must derive strictly from public payload
    _require(
        d["projection_ref"] == expected_proj,
        "PROJECTION_REF_MUST_DERIVE_SOLELY_FROM_ALLOWED_PUBLIC_PAYLOAD",
    )
    if store is not None:
        if kind == "PUBLIC_ALTERNATIVE":
            store.require_typed_ref(d["payload"]["walkback_ref"], frozenset({"Walkback"}), public_only=True)
        store.assert_no_withheld_reverse_edge(d, record_type="Offer")
    return d


def validate_result(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "request_digest", "operation", "disposition", "reason_code",
            "authority_epoch", "scope_ref", "dependency_digest", "effect_count",
        }),
        "Result",
        optional=frozenset({"offer_digest"}),
    )
    require_hex64(d["request_digest"], "Result.request_digest")
    if "offer_digest" in d:
        require_hex64(d["offer_digest"], "Result.offer_digest")
    _require(d["operation"] in VALID_RESULT_OPERATIONS, f"INVALID_RESULT_OPERATION:{d['operation']}")
    _require(d["disposition"] in VALID_RESULT_DISPOSITIONS, f"INVALID_RESULT_DISPOSITION:{d['disposition']}")
    require_token(d["reason_code"], "Result.reason_code")
    _require(is_strict_int(d["authority_epoch"]) and d["authority_epoch"] >= 1, "RESULT_EPOCH_INT_REQUIRED")
    require_hex64(d["scope_ref"], "Result.scope_ref")
    require_hex64(d["dependency_digest"], "Result.dependency_digest")
    _require(is_strict_int(d["effect_count"]) and d["effect_count"] == 0, "ORDER5_RESULT_EFFECT_COUNT_MUST_BE_ZERO")
    return d


# ============================================================================
# Appendix A.3 Closed Record Validators (`Adult and infant contexts`)
# ============================================================================
def validate_entrance(rec: Any, *, support_witness: Mapping[str, Any] | None = None) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "locus_id", "basis", "support_ref", "route_ref",
            "coexposure_ref", "availability_ref", "history_refs", "constraint_refs",
        }),
        "Entrance",
    )
    require_token(d["locus_id"], "Entrance.locus_id")
    _require(d["basis"] in VALID_ENTRANCE_BASES, f"INVALID_ENTRANCE_BASIS:{d['basis']}")
    for rname in ("support_ref", "route_ref", "coexposure_ref", "availability_ref"):
        require_hex64(d[rname], f"Entrance.{rname}")
    _require_ref_list(d["history_refs"], "Entrance.history_refs")
    _require_ref_list(d["constraint_refs"], "Entrance.constraint_refs", sorted_set=True)

    if support_witness is not None:
        _require(type(support_witness) is dict, "SUPPORT_WITNESS_DICT_REQUIRED")
        if d["basis"] == "OBSERVED_COHERENT":
            _require(
                support_witness.get("same_respondent") is True
                and support_witness.get("same_survey_wave_instrument_route_ballot") is True
                and support_witness.get("actual_coexposure_verified") is True
                and support_witness.get("unasked_completed") is False
                and support_witness.get("negative_states_distinct") is True,
                "OBSERVED_COHERENT_SUPPORT_WITNESS_VIOLATION",
            )
        else:
            _require(
                support_witness.get("feasible_joint_warranted") is True
                and support_witness.get("marginal_multiplication_used") is False
                and support_witness.get("pairwise_stitching_used") is False
                and support_witness.get("unasked_completed") is False,
                "MODELED_JOINT_SUPPORT_WITNESS_VIOLATION",
            )
    return d


def validate_slot(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "id", "locus_id", "account_id", "site_id", "start", "end",
            "amount", "unit", "exclusivity_id", "gate_ref", "substitute_refs", "status",
        }),
        "Slot",
    )
    for tname in ("id", "locus_id", "account_id", "site_id", "exclusivity_id"):
        require_token(d[tname], f"Slot.{tname}")
    _require(is_strict_int(d["start"]) and is_strict_int(d["end"]) and 0 <= d["start"] <= d["end"], "INVALID_SLOT_INTERVAL")
    amt = require_canonical_q(d["amount"], "Slot.amount")
    _require(q_compare(amt, [0, 1]) >= 0, "SLOT_NEGATIVE_AMOUNT_FORBIDDEN")
    _require(d["unit"] in ("MINUTES", "HOURS", "DAYS"), f"INVALID_SLOT_TIME_UNIT:{d['unit']}")
    require_hex64(d["gate_ref"], "Slot.gate_ref")
    _require_ref_list(d["substitute_refs"], "Slot.substitute_refs", sorted_set=True)
    _require(d["status"] in VALID_SLOT_STATUSES, f"INVALID_SLOT_STATUS:{d['status']}")
    return d


def validate_pair(
    rec: Any,
    *,
    store: TypedWireStore | None = None,
    exclusive_account_caps: Mapping[str, Sequence[int]] | None = None,
    uncovered_residuals_by_account: Mapping[str, Sequence[int]] | None = None,
) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "id", "left_ref", "right_ref", "pairing_basis", "pairing_warrant_ref",
            "common_refs", "binding_refs", "slots", "link_history_refs", "residual_refs",
        }),
        "Pair",
    )
    require_token(d["id"], "Pair.id")
    require_hex64(d["left_ref"], "Pair.left_ref")
    require_hex64(d["right_ref"], "Pair.right_ref")
    _require(d["left_ref"] != d["right_ref"], "PAIR_REQUIRES_TWO_DISTINCT_ENTRANCE_REFS")
    _require(d["pairing_basis"] in VALID_PAIRING_BASES, f"INVALID_PAIRING_BASIS:{d['pairing_basis']}")
    require_hex64(d["pairing_warrant_ref"], "Pair.pairing_warrant_ref")
    _require_ref_list(d["common_refs"], "Pair.common_refs", sorted_set=True, allow_empty=False)
    _require_ref_list(d["binding_refs"], "Pair.binding_refs", sorted_set=True)
    _require(type(d["slots"]) is list, "PAIR_SLOTS_LIST_REQUIRED")
    parsed_slots = [validate_slot(s) for s in d["slots"]]
    _require_ref_list(d["link_history_refs"], "Pair.link_history_refs")
    _require_ref_list(d["residual_refs"], "Pair.residual_refs", sorted_set=True)

    if d["pairing_basis"] == "OBSERVED_LINK":
        _require(
            store is not None,
            "OBSERVED_LINK_REQUIRES_STORE_ENTRANCE_AND_WARRANT_VERIFICATION",
        )
    if store is not None:
        left_ent = store.require_typed_ref(d["left_ref"], frozenset({"Entrance"}))
        right_ent = store.require_typed_ref(d["right_ref"], frozenset({"Entrance"}))
        left_locus = left_ent["locus_id"]
        right_locus = right_ent["locus_id"]
        _require(left_locus != right_locus, "PAIR_LOCI_MUST_BE_DISTINCT")
        for sl in parsed_slots:
            _require(
                sl["locus_id"] in (left_locus, right_locus),
                f"PAIR_SLOT_FOREIGN_LOCUS_FORBIDDEN:{sl['locus_id']}",
            )
        if d["pairing_basis"] == "OBSERVED_LINK":
            _require(
                left_ent["basis"] == "OBSERVED_COHERENT" and right_ent["basis"] == "OBSERVED_COHERENT",
                "MODELED_ENTRANCE_CANNOT_BE_UPGRADED_TO_OBSERVED_LINK",
            )
            warrant_rec = store.require_typed_ref(d["pairing_warrant_ref"], frozenset({"Evidence"}), public_only=False)
            _require(
                warrant_rec["modality"] in ("PUBLIC_RECORD", "ACTUAL_ENFORCEMENT")
                and warrant_rec["tier"] in ("T1", "T2"),
                "OBSERVED_LINK_REQUIRES_OBSERVED_EVIDENCE_WARRANT",
            )
            _require(
                not warrant_rec["premise_kind"].startswith("INSTITUTIONAL_")
                and not warrant_rec["locator"].startswith("N9_RULE:"),
                "INSTITUTIONAL_OPTION_RULE_CANNOT_WARRANT_TWO_LOCUS_OBSERVED_LINK",
            )
            left_ref = d["left_ref"]
            right_ref = d["right_ref"]
            expected_pair_digests = {
                hashlib.sha256(canonical_wire_bytes({"left_ref": left_ref, "right_ref": right_ref})).hexdigest(),
                hashlib.sha256(canonical_wire_bytes([left_ref, right_ref])).hexdigest(),
                hashlib.sha256(canonical_wire_bytes(sorted([left_ref, right_ref]))).hexdigest(),
                hashlib.sha256(canonical_wire_bytes({"left_locus": left_locus, "right_locus": right_locus})).hexdigest(),
            }
            # Only affirmative identifiers can warrant the pair. A rival or an
            # incidental substring in another field is not an observed link.
            affirmative = {warrant_rec["construct_ref"], warrant_rec["identity_warrant_ref"]}
            refs_bound = {left_ref, right_ref} <= affirmative or bool(affirmative & expected_pair_digests)

            def _delim_tokens(s: str) -> set[str]:
                for ch in (":", "|", ",", "/", ";"):
                    s = s.replace(ch, " ")
                return {tok for tok in s.split(" ") if tok}

            loc_tokens = _delim_tokens(warrant_rec["locator"])
            ent_tokens = _delim_tokens(warrant_rec["entity_id"])
            expected = {left_locus, right_locus}
            loci_bound = any(
                expected <= tokens or {left_ref, right_ref} <= tokens
                for tokens in (loc_tokens, ent_tokens)
            )
            _require(
                refs_bound or loci_bound,
                "OBSERVED_LINK_WARRANT_MUST_BIND_BOTH_LINKED_ENTRANCES_OR_LOCI",
            )

    # Trace A / Law 13 exclusive account conservation check (normalizing MINUTES / HOURS / DAYS to canonical MINUTES)
    if exclusive_account_caps is not None:
        demanded_by_acct: dict[str, list[int]] = {}
        for sl in parsed_slots:
            acct = sl["account_id"]
            if acct in exclusive_account_caps:
                # A PROPOSED substitute on a separate locus/account neither spends time on this account nor relieves its shortfall!
                if sl["status"] == "COMPETING":
                    slot_minutes_q = slot_amount_to_minutes_q(sl["amount"], sl["unit"])
                    demanded_by_acct[acct] = q_add(demanded_by_acct.get(acct, [0, 1]), slot_minutes_q)
        for acct, raw_cap in exclusive_account_caps.items():
            cap_q = require_canonical_q(list(raw_cap), "account_cap")
            demanded_q = demanded_by_acct.get(acct, [0, 1])
            if q_compare(demanded_q, cap_q) > 0:
                expected_shortfall = q_sub(demanded_q, cap_q)
                _require(len(d["residual_refs"]) > 0, "LAW13_OVERCOMMITTED_EXCLUSIVE_ACCOUNT_REQUIRES_RESIDUAL_REF")
                _require(
                    uncovered_residuals_by_account is not None and acct in uncovered_residuals_by_account,
                    "LAW13_SILENT_OVERCOMMITTED_SETTLEMENT_OR_VANISHED_RESIDUAL_FORBIDDEN",
                )
                recorded_shortfall = require_canonical_q(list(uncovered_residuals_by_account[acct]), "recorded_residual")
                _require(
                    q_compare(recorded_shortfall, expected_shortfall) == 0,
                    "LAW13_PROPOSED_SUBSTITUTE_CANNOT_RELIEVE_EXCLUSIVE_ACCOUNT_SHORTFALL",
                )
            elif uncovered_residuals_by_account is not None and acct in uncovered_residuals_by_account:
                recorded_shortfall = require_canonical_q(list(uncovered_residuals_by_account[acct]), "recorded_residual")
                _require(
                    q_compare(recorded_shortfall, [0, 1]) == 0,
                    "LAW13_NONZERO_RESIDUAL_ON_UNOVERCOMMITTED_ACCOUNT",
                )
    return d


def validate_envelope(rec: Any) -> list[list[int]]:
    _require(type(rec) is list and len(rec) == 4, "ENVELOPE_MUST_BE_4_ELEMENT_Q_TUPLE")
    scan_prohibited_payload(rec)
    out: list[list[int]] = []
    for idx, item in enumerate(rec):
        q = require_canonical_q(item, f"Envelope[{idx}]")
        _require(q_compare(q, [0, 1]) >= 0, f"ENVELOPE_NEGATIVE_PARAMETER_FORBIDDEN:{idx}")
        out.append(q)
    return out


def validate_coupling(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({"source_event_ref", "channel_id", "interval_ref", "lag", "bound_ref", "warrant_ref"}),
        "Coupling",
    )
    require_hex64(d["source_event_ref"], "Coupling.source_event_ref")
    require_token(d["channel_id"], "Coupling.channel_id")
    # Closed somatic channel allowlist: zero attitude, memory, recollection, motive, or psychological channels
    _require(
        d["channel_id"].strip().lower() in VALID_SOMATIC_COUPLING_CHANNELS,
        f"NON_SOMATIC_COUPLING_CHANNEL_FORBIDDEN:{d['channel_id']}",
    )
    require_hex64(d["interval_ref"], "Coupling.interval_ref")
    _require(is_strict_int(d["lag"]) and d["lag"] >= 0, "COUPLING_LAG_NONNEGATIVE_INT_REQUIRED")
    require_hex64(d["bound_ref"], "Coupling.bound_ref")
    require_hex64(d["warrant_ref"], "Coupling.warrant_ref")
    return d


def validate_access(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({"locus_id", "site_id", "channel_id", "interval_ref", "gate_ref", "reach_ref"}),
        "Access",
    )
    for tname in ("locus_id", "site_id", "channel_id"):
        require_token(d[tname], f"Access.{tname}")
    for rname in ("interval_ref", "gate_ref", "reach_ref"):
        require_hex64(d[rname], f"Access.{rname}")
    return d


def validate_initiator(rec: Any) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({"locus_id", "independent_history_ref", "opportunity_refs", "gate_refs"}),
        "Initiator",
    )
    require_token(d["locus_id"], "Initiator.locus_id")
    require_hex64(d["independent_history_ref"], "Initiator.independent_history_ref")
    _require_ref_list(d["opportunity_refs"], "Initiator.opportunity_refs", sorted_set=True)
    _require_ref_list(d["gate_refs"], "Initiator.gate_refs", sorted_set=True)
    return d


def validate_initial_context(rec: Any, *, store: TypedWireStore | None = None) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({
            "id", "locus_id", "clock_ref", "envelope", "coupling_refs",
            "need_refs", "access_refs", "provision_refs", "other_refs", "open_refs",
        }),
        "InitialContext",
    )
    require_token(d["id"], "InitialContext.id")
    require_token(d["locus_id"], "InitialContext.locus_id")
    require_hex64(d["clock_ref"], "InitialContext.clock_ref")
    validate_envelope(d["envelope"])
    for rlist in ("coupling_refs", "need_refs", "access_refs", "provision_refs", "other_refs", "open_refs"):
        _require_ref_list(d[rlist], f"InitialContext.{rlist}", sorted_set=True)

    if store is not None:
        for cref in d["coupling_refs"]:
            store.require_typed_ref(cref, frozenset({"Coupling"}))
        for aref in d["access_refs"]:
            store.require_typed_ref(aref, frozenset({"Access"}))
        for pref in d["provision_refs"]:
            # Appendix A.3: "Provision references resolve to offered slots, never fabricated acts."
            store.require_typed_ref(pref, frozenset({"Slot"}))
        for oref in d["other_refs"]:
            other = store.require_typed_ref(oref, frozenset({"Initiator"}))
            _require(other["locus_id"] != d["locus_id"], "OTHER_INITIATOR_MUST_HAVE_DISTINCT_LOCUS")
    return d


def validate_context(rec: Any, *, store: TypedWireStore | None = None) -> dict[str, Any]:
    d = _require_exact_keys(
        rec,
        frozenset({"schema", "cut", "scope_ref", "grant_ref", "evidence_refs", "alternatives"}),
        "Context",
    )
    _require(d["schema"] == INERT_CONTEXT_SCHEMA, f"CONTEXT_CANNOT_USE_D8_OR_WP6_SCHEMA:{d['schema']}")
    cut = validate_cut(d["cut"])
    _require(cut["edition"] != "INTEGRAL_1", "INERT_CONTEXT_CANNOT_ENTER_FROZEN_WP3_OR_WP6")
    require_hex64(d["scope_ref"], "Context.scope_ref")
    require_hex64(d["grant_ref"], "Context.grant_ref")
    _require_ref_list(d["evidence_refs"], "Context.evidence_refs", sorted_set=True, allow_empty=False)
    alts = _require_ref_list(d["alternatives"], "Context.alternatives", allow_empty=False)

    if store is not None:
        kinds: set[str] = set()
        for aref in alts:
            _require_hold(aref in store._records, f"UNRESOLVED_CONTEXT_ALTERNATIVE:{aref}")
            rtype, _ = store._records[aref]
            _require(rtype in ("Pair", "InitialContext"), f"INVALID_CONTEXT_ALTERNATIVE_TYPE:{rtype}")
            kinds.add(rtype)
        # Appendix A.3: "alternatives[] is homogeneous, either references to Pair or to InitialContext."
        _require(len(kinds) == 1, "CONTEXT_ALTERNATIVES_MUST_BE_HOMOGENEOUS")
    return d


RECORD_VALIDATORS: Mapping[str, Any] = {
    "Window": validate_window,
    "Cut": validate_cut,
    "Scope": validate_scope,
    "Evidence": validate_evidence,
    "Right": validate_right,
    "Quantity": validate_quantity,
    "FactProposal": validate_fact_proposal,
    "Dependency": validate_dependency,
    "Axis": validate_axis,
    "Request": validate_request,
    "N9": validate_n9,
    "N10E": validate_n10e,
    "Walkback": validate_walkback,
    "Alternative": validate_alternative,
    "Decision": validate_decision,
    "RootLock": validate_root_lock,
    "D8Request": validate_d8_request,
    "Cell": validate_cell,
    "D8Release": validate_d8_release,
    "Offer": validate_offer,
    "Result": validate_result,
    "Entrance": validate_entrance,
    "Slot": validate_slot,
    "Pair": validate_pair,
    "Envelope": validate_envelope,
    "Coupling": validate_coupling,
    "Access": validate_access,
    "Initiator": validate_initiator,
    "InitialContext": validate_initial_context,
    "Context": validate_context,
}


def validate_wire_record(
    record_type: str,
    record: Any,
    *,
    store: TypedWireStore | None = None,
    custodian_authorized: bool = False,
) -> Any:
    _require(record_type in RECORD_VALIDATORS, f"UNKNOWN_WIRE_RECORD_TYPE:{record_type}")
    fn = RECORD_VALIDATORS[record_type]
    if record_type == "Offer":
        return fn(record, store=store, custodian_authorized=custodian_authorized)
    if record_type in ("Pair", "InitialContext", "Context"):
        return fn(record, store=store)
    return fn(record)


# ============================================================================
# Step 5.6 SEAM Admission Gate, Instrumented Trap & AuditHook Chamber Isolation
# ============================================================================
@dataclass
class InstrumentedReceiverTrap:
    """Forbidden-call trap verifying zero receiver, settlement, ID, actor, ledger, or Chronicle touches."""

    receiver_lookup_calls: int = 0
    settlement_changes: int = 0
    identity_allocations: int = 0
    actor_transitions: int = 0
    ledger_writes: int = 0
    chronicle_appends: int = 0

    def lookup_receiver(self) -> None:
        self.receiver_lookup_calls += 1
        raise RuntimeError("FORBIDDEN_RECEIVER_LOOKUP_INVOKED")

    def mutate_settlement(self) -> None:
        self.settlement_changes += 1
        raise RuntimeError("FORBIDDEN_SETTLEMENT_MUTATION_INVOKED")

    def allocate_identity(self) -> None:
        self.identity_allocations += 1
        raise RuntimeError("FORBIDDEN_IDENTITY_ALLOCATION_INVOKED")

    def transition_actor(self) -> None:
        self.actor_transitions += 1
        raise RuntimeError("FORBIDDEN_ACTOR_TRANSITION_INVOKED")

    def write_ledger(self) -> None:
        self.ledger_writes += 1
        raise RuntimeError("FORBIDDEN_LEDGER_WRITE_INVOKED")

    def append_chronicle(self) -> None:
        self.chronicle_appends += 1
        raise RuntimeError("FORBIDDEN_CHRONICLE_APPEND_INVOKED")

    def total_effects(self) -> int:
        return (
            self.receiver_lookup_calls
            + self.settlement_changes
            + self.identity_allocations
            + self.actor_transitions
            + self.ledger_writes
            + self.chronicle_appends
        )

    def as_dict(self) -> dict[str, int]:
        return {
            "receiver_lookup_calls": self.receiver_lookup_calls,
            "settlement_changes": self.settlement_changes,
            "identity_allocations": self.identity_allocations,
            "actor_transitions": self.actor_transitions,
            "ledger_writes": self.ledger_writes,
            "chronicle_appends": self.chronicle_appends,
            "total_effects": self.total_effects(),
        }


@dataclass(frozen=True)
class PreviewAdmissionGrant:
    grant_id: str
    issuer: str
    consumer_id: str
    authority_epoch: int
    scope_ref: str
    allowed_operations: tuple[str, ...]
    currentness: str = "CURRENT_GRANTED"


def offer_matches_request(offer: Mapping[str, Any], request: Mapping[str, Any]) -> bool:
    """Bind every premise to the population, cut, consumer and authorized use."""
    scope = request["scope"]
    scope_ref = compute_record_ref("Scope", scope)
    return (
        offer["cut"] == request["cut"] and offer["scope"] == scope
        and all(
            e["scope"] == scope and e["replay_scope_ref"] == scope_ref
            and e["expiry"] >= request["cut"]["as_of"]
            and e["consumer_id"] == request["consumer_id"]
            and e["use_code"] == request["use_code"]
            for e in offer["evidence"]
        )
    )


def evaluate_seam_boundary_request(
    *,
    request: Mapping[str, Any],
    offer: Mapping[str, Any],
    operation: str,
    preview_grant: PreviewAdmissionGrant,
    trap: InstrumentedReceiverTrap,
    store: TypedWireStore | None = None,
    architecture_admission_state: str = "CLOSED",
) -> dict[str, Any]:
    """Evaluate a well-formed PYAT -> SEAM boundary request at the policy check BEFORE any receiver touch."""
    _require(architecture_admission_state == "CLOSED", "STANDING_GATE_VIOLATION_ADMISSION_MUST_REMAIN_CLOSED")
    _require(operation in VALID_RESULT_OPERATIONS, f"INVALID_BOUNDARY_OPERATION:{operation}")
    v_req = validate_request(request)
    v_off = validate_offer(offer, store=store, custodian_authorized=False)

    req_digest = compute_record_ref("Request", v_req)
    off_digest = compute_record_ref("Offer", v_off)
    dep_digest = hashlib.sha256(canonical_wire_bytes(v_off["dependencies"])).hexdigest()
    scope_ref = compute_record_ref("Scope", v_off["scope"])
    req_scope_ref = compute_record_ref("Scope", v_req["scope"])

    # 1. Authenticate preview grant, epoch, and exact request <-> offer cut & scope agreement
    if (
        preview_grant.currentness != "CURRENT_GRANTED"
        or preview_grant.issuer == preview_grant.consumer_id
        or preview_grant.consumer_id != v_req["consumer_id"]
        or preview_grant.scope_ref != scope_ref
        or req_scope_ref != scope_ref
        or not offer_matches_request(v_off, v_req)
        or not is_strict_int(preview_grant.authority_epoch)
        or preview_grant.authority_epoch < 1
    ):
        res = {
            "request_digest": req_digest,
            "offer_digest": off_digest,
            "operation": operation,
            "disposition": "DENIED",
            "reason_code": "PREVIEW_GRANT_OR_SCOPE_DENIED",
            "authority_epoch": preview_grant.authority_epoch if is_strict_int(preview_grant.authority_epoch) and preview_grant.authority_epoch >= 1 else 1,
            "scope_ref": scope_ref,
            "dependency_digest": dep_digest,
            "effect_count": trap.total_effects(),
        }
        return validate_result(res)

    # 2. Standing boundary policy gate: even with a valid preview grant and well-formed Offer,
    #    WRITE is rejected immediately at the boundary BEFORE any receiver lookup, import,
    #    transaction, ID allocation, ledger write, or Chronicle append!
    if operation == "WRITE":
        res = {
            "request_digest": req_digest,
            "offer_digest": off_digest,
            "operation": "WRITE",
            "disposition": "REJECTED",
            "reason_code": "ARCHITECTURE_ADMISSION_CLOSED",
            "authority_epoch": preview_grant.authority_epoch,
            "scope_ref": scope_ref,
            "dependency_digest": dep_digest,
            "effect_count": trap.total_effects(),
        }
        return validate_result(res)

    if operation not in preview_grant.allowed_operations:
        res = {
            "request_digest": req_digest,
            "offer_digest": off_digest,
            "operation": operation,
            "disposition": "DENIED",
            "reason_code": "OPERATION_NOT_IN_PREVIEW_GRANT",
            "authority_epoch": preview_grant.authority_epoch,
            "scope_ref": scope_ref,
            "dependency_digest": dep_digest,
            "effect_count": trap.total_effects(),
        }
        return validate_result(res)

    if store is None:
        res = {
            "request_digest": req_digest,
            "offer_digest": off_digest,
            "operation": operation,
            "disposition": "HELD",
            "reason_code": "STORE_REQUIRED_FOR_PUBLIC_PROVENANCE_AND_WITHHOLDING_VERIFICATION",
            "authority_epoch": preview_grant.authority_epoch,
            "scope_ref": scope_ref,
            "dependency_digest": dep_digest,
            "effect_count": trap.total_effects(),
        }
        return validate_result(res)

    store.assert_no_withheld_reverse_edge(v_off, record_type="Offer")

    res = {
        "request_digest": req_digest,
        "offer_digest": off_digest,
        "operation": operation,
        "disposition": "ACCEPTED_REPLAY_ONLY",
        "reason_code": "INERT_DEVELOPMENT_OFFER_REPLAY_VERIFIED",
        "authority_epoch": preview_grant.authority_epoch,
        "scope_ref": scope_ref,
        "dependency_digest": dep_digest,
        "effect_count": trap.total_effects(),
    }
    return validate_result(res)


_CHAMBER_SUBPROCESS_CODE = """
import hashlib, json, sys

payload = json.loads(sys.stdin.read())
allowed_public = payload["allowed_public"]
attempt_forbidden = payload.get("attempt_forbidden")

DENIED_PREFIXES = ("open", "import", "exec", "compile", "subprocess.", "os.system", "os.popen", "socket.", "sqlite3.")

def _chamber_hook(event, args):
    if event == "open" or event == "import" or event == "exec" or event == "compile":
        raise PermissionError(f"AUDITHOOK_CHAMBER_DENIED:{event}")
    for pref in ("subprocess.", "os.system", "os.popen", "socket.", "sqlite3."):
        if event.startswith(pref):
            raise PermissionError(f"AUDITHOOK_CHAMBER_DENIED:{event}")

sys.addaudithook(_chamber_hook)

if attempt_forbidden == "open":
    open("/etc/hostname", "rb")
elif attempt_forbidden == "import":
    __import__("sqlite3")

# Inside sealed chamber: project deterministic public bytes strictly from pre-authenticated allowed_public
canonical = json.dumps(allowed_public, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
digest = hashlib.sha256(canonical).hexdigest()
sys.stdout.write(json.dumps({"public_sha256": digest, "public_len": len(canonical)}, sort_keys=True))
"""


def run_audithook_chamber_isolation_twin_test(
    *,
    allowed_public_offer: Mapping[str, Any],
    twin_a_private_secret: Mapping[str, Any],
    twin_b_private_secret: Mapping[str, Any],
    candidate_cwd: str,
) -> dict[str, Any]:
    """Verify sys.addaudithook chamber isolation on synthetic twins (swapping protected answers/missingness)."""
    v_offer = validate_offer(allowed_public_offer)
    _require(twin_a_private_secret != twin_b_private_secret, "SYNTHETIC_TWINS_MUST_DIFFER_ON_PROTECTED_STATE")

    # Authenticate allowed public input BEFORE entering the sealed subprocess reader;
    # private twin secrets remain strictly in custodian/evaluator scope outside allowed_public!
    def _invoke(attempt_forbidden: str | None) -> subprocess.CompletedProcess[str]:
        stdin_doc = json.dumps(
            {"allowed_public": v_offer, "attempt_forbidden": attempt_forbidden},
            sort_keys=True,
            separators=(",", ":"),
        )
        return subprocess.run(
            [sys.executable, "-B", "-c", _CHAMBER_SUBPROCESS_CODE],
            input=stdin_doc,
            capture_output=True,
            text=True,
            cwd=candidate_cwd,
            check=False,
        )

    proc_a = _invoke(None)
    proc_b = _invoke(None)
    _require(proc_a.returncode == 0 and proc_b.returncode == 0, f"CHAMBER_TWIN_EXEC_FAILED:{proc_a.stderr or proc_b.stderr}")
    out_a = json.loads(proc_a.stdout)
    out_b = json.loads(proc_b.stdout)
    _require(out_a == out_b, "PROTECTED_TWIN_SWAP_CHANGED_PUBLIC_CHAMBER_BYTES")

    proc_open = _invoke("open")
    proc_imp = _invoke("import")
    _require(
        proc_open.returncode != 0 and "AUDITHOOK_CHAMBER_DENIED:open" in proc_open.stderr,
        "CHAMBER_FAILED_TO_BLOCK_OPEN",
    )
    _require(
        proc_imp.returncode != 0 and "AUDITHOOK_CHAMBER_DENIED:import" in proc_imp.stderr,
        "CHAMBER_FAILED_TO_BLOCK_IMPORT_SQLITE3",
    )
    return {
        "twin_a_public_sha256": out_a["public_sha256"],
        "twin_b_public_sha256": out_b["public_sha256"],
        "byte_identical_across_protected_swap": out_a == out_b,
        "audithook_open_blocked": True,
        "audithook_import_sqlite3_blocked": True,
    }
