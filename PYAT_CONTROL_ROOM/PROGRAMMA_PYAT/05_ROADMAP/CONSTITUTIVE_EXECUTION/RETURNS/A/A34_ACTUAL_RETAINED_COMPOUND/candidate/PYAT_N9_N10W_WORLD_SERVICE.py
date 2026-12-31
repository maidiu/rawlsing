"""Carbon Order 5 (`C2` Steps 5.0–5.6): `N9`, `N10E`, `N10W` World Service, Cold Reader & Counterfactuals.

Implements `C2` of `PYAT_CEI_Astra_Unified_Completion_Plan_2026-12-27.md` on the isolated
converged `[C]+[R]+[H]` candidate (`RT07` + `Pack #30 / R13 / REGISTRAR R5`) under standing hard gates:
- `PYAT -> SOROK ARCHITECTURE_ADMISSION = CLOSED`
- `A124_UPSTREAM_ADMISSION = NONE_PROVEN`
- `THREE_RESPONDENTS = OBSERVED_RAW_SAMPLE_MODALITY__NOT_PERSONAL_TRAIT`
- `temporal_method_candidate.py = TEST_ONLY_ZERO_PRODUCTION_AUTHORITY`

Composes existing owners without introducing a second world compiler, generic joint,
scheduler, position classifier, or person constructor:
- Step 5.0 (`G0b` authority & import-origin pinning): pins actual runtime `__file__` digests inside
  the isolated candidate tree and enforces `G0b` issuer, recipient, consumer, operation, data,
  valid interval, `plan_sha256`, and `authority_epoch` before any source read or warm-cache hit
  (historical `DENY` in a prior epoch does not permanently veto an active-epoch `ALLOW`).
- Step 5.1 (`N9` world service): validates issued objective positions through
  `prev3_objective_position_materializer` (`materialize_objective_position` / `replay_objective_position`)
  and `prev3_objective_position_v557_v558_publication`, guards single world edition, jurisdiction,
  as-of/known-at cut, relation changer, reproduction conditions, `F5/R3` 36-panel structural rows
  (`load_guarded_structural_panel_rows` + `evaluate_e117_seven_dimensions`), `F6` covered & uncovered
  mass (`compose_f6_heterogeneous_sources` + `F6VersionedN9FieldCatalog` with permanent source-withdrawal
  latching), and `F7` (`adjudicate_n8e_measured_change` + `reconstruct_n8s_structural_change` +
  `N9AsOfTemporalCatalog` resolved per `(iso3, relation_domain)`).
- Step 5.2 (`N10E` conditional slice): serves real admitted conditional slices from `SRC04` Country 8
  (`BHR`, `435` rows, `q101 × q103`, `q103 | q101 in {1,2}`, `q103 | q101 in {98,99}`, `q103` unary)
  via `ColdSavedProduct` + `recruit_scientific_study` -> `Study.learn` -> `serve_qualified_intelligence`,
  with independent read-only SQLite risk-set reconciliation and strict target-order, modifier,
  conditioning-set identity (even when counts match), branch, ballot, and live-release checks.
- Step 5.3 (`N10W` conjunction + `F8` walkback + `C189` lazy axes): requires BOTH `N9` AND `N10E`,
  validates `HQ205`/`HQ210` `F8` specificity walkback (`evaluate_bound_positioned_subject_possibility`),
  lazily fetches only requested optional axes (`burden_time`, `bearer`, `stock`, `relation_tenure`,
  `lineage`, `route_cuts` distinguishing unrequested vs `UNKNOWN` vs `EMPTY` vs `PRESENT`), and
  preserves `FEASIBLE | FACILITATED | COSTLY | INHIBITED | PROHIBITED | CONTRADICTED | UNRESOLVED`
  (warranted enforceable `PROHIBITED` vs missing-evidence `UNRESOLVED`).
- Step 5.4 & 5.5 (Versioned PYAT `Decision` reader, cold subprocess reopen, `D05` non-event currentness,
  dated `t2 > t1` update preserving `t1`, use-time invalidation, and 5-step minimum counterfactuals).
- Step 5.6 (SEAM Appendix A.2 `Offer` projection with zero withheld-private-ancestor reverse edges and
  boundary policy rejection `WRITE -> REJECTED / ARCHITECTURE_ADMISSION_CLOSED`, `effect_count=0`).

AST & numeric discipline:
- Zero `assert` statements (`0` `ast.Assert`), zero `/` true division (`0` `ast.Div`), zero `float`
  literals or payloads, and zero `SOROK_OWNER_DEPENDENCY` / `UM_SOROK_ORGANISM_R3` / `C175` imports.
"""
from __future__ import annotations

import argparse
import fcntl
import stat
from contextlib import contextmanager
from contextvars import ContextVar
from types import MappingProxyType
from PYAT_SEAM_PROPOSED_WIRE_V1 import _decode_strict_json
from functools import wraps
import tempfile
import ast
from collections import Counter
from fractions import Fraction
from dataclasses import dataclass, field
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from typing import Any, Callable, Mapping, Sequence

from mastra import recipient as mastra_recipient
from NATIVE_RETAINED_MASTRA_ADAPTER import (
    QualifiedAxis,
    RecruitedScientificStudy,
    ServedQualifiedIntelligence,
    recruit_scientific_study,
    serve_qualified_intelligence,
)
from PYAT_CROSSWAVE_FIELD_HISTORY import (
    E117_SEVEN_DIMENSIONS,
    evaluate_e117_seven_dimensions,
    load_guarded_structural_panel_rows,
)
from PYAT_F6_CROSS_SOURCE_COMPOSITION import (
    F6CompositionError,
    f6_constraint_source_ids,
    f6_source_interval,
    validated_f6_contributors,
    F6IssuedSamplingInterval,
    F6SourceContribution,
    F6VersionedN9FieldCatalog,
    compose_f6_heterogeneous_sources,
)
from PYAT_F7_HISTORICAL_CHANGE import (
    N8ESourceComparabilityDecision,
    N8EWaveMeasurementSlice,
    N8SDatedInstitutionalEvent,
    N9AsOfTemporalCatalog,
    adjudicate_n8e_measured_change,
    reconstruct_n8s_structural_change,
    verify_no_test_helper_authority,
)
from PYAT_OD_HARMONIZER_COMPILER import (
    compile_axis_spec_from_od,
    compile_qualified_axis,
    load_harmonizer_memberships,
    parse_code_scalar,
)
from PYAT_SEAM_PROPOSED_WIRE_V1 import (
    InstrumentedReceiverTrap,
    MANDATORY_DOMAIN_OPEN_CONDITIONS,
    PROPOSED_WIRE_SCHEMA,
    PRIVATE_WIRE_RECORD_TYPES,
    PreviewAdmissionGrant,
    TypedWireStore,
    VALID_ALTERNATIVE_STATUSES,
    WP3_SEALED_ROOT_LOCK,
    WireHoldError,
    WireValidationError,
    canonical_wire_bytes,
    compute_record_ref,
    evaluate_seam_boundary_request,
    is_hex64,
    is_strict_bool,
    is_strict_int,
    make_q,
    offer_matches_request,
    parse_canonical_wire_bytes,
    q_add,
    q_compare,
    q_sub,
    require_canonical_q,
    require_hex64,
    require_prob_q,
    require_token,
    scan_prohibited_payload,
    validate_alternative,
    validate_axis,
    validate_cut,
    validate_d8_request,
    validate_decision,
    validate_dependency,
    validate_evidence,
    validate_fact_proposal,
    validate_n10e,
    validate_n9,
    validate_offer,
    validate_quantity,
    validate_request,
    validate_right,
    validate_scope,
    validate_walkback,
    validate_wire_record,
)
from PYAT_WAVE_R157_ADAPTER import (
    BoundWaveEstate,
    load_packet,
    make_pinned_result_use_resolver,
    open_country_product,
)
from rawlsing_next.m4_v557_v558_publication_repository import (
    AuthorityRef as M4AuthorityRef,
    ExactRef as M4ExactRef,
)
from rawlsing_next.objective_non_event_currentness_contract import (
    CONTRACT_REF as D05_NON_EVENT_CONTRACT_REF,
    RECEIPT_SCHEMA as D05_NON_EVENT_RECEIPT_SCHEMA,
    ObjectiveNonEventCurrentnessReceipt,
    seal_receipt as seal_non_event_currentness_receipt,
)
from rawlsing_next.pre553_country_numeric_carrier import _read_dictionary, _unpack
from rawlsing_next.pre553_durable_empirical_closure import (
    ReleaseIdentity,
    _read_verified_manifest,
)
from rawlsing_next.pre553_empirical_objects import (
    AuthorityRef,
    ExactRef,
    exact_ref,
    semantic_hash,
)
from rawlsing_next.pre553_r157_projection_adapter import (
    SourceConfig,
    canonical_config_hash,
)
from rawlsing_next.pre553_saved_durable_delivery import (
    ColdSavedProduct,
    SavedDeliveryError,
)
from rawlsing_next.pre553_service_f8_source_scope_binding import (
    MODE_SINGLE_SOURCE_VALIDATION,
    ServiceApplicabilityF8ScopeBindingRequest,
    bind_service_applicability_to_f8_scope,
    evaluate_bound_positioned_subject_possibility,
)
from rawlsing_next.pre553_service_source_applicability import (
    ApplicabilityAuthorityRecord,
    CandidateClassBinding,
    ServiceApplicabilityRequest,
    resolve_service_source_applicability,
)
from rawlsing_next.prev3_objective_position_materializer import (
    NonpositivePositionResult,
    ObjectivePositionFact,
    ObjectivePositionInput,
    PositionResultState,
    materialize_objective_position,
    replay_objective_position,
)
from rawlsing_next.prev3_objective_position_v557_v558_publication import (
    ObjectivePositionPublicationCarrier,
    PROVING_FACT_HASH,
    publish_objective_position_fact,
    validate_objective_position_publication_carrier,
)
from rawlsing_next.source_backed_positioned_subject_possibility import (
    ConditionerBinding,
    PossibilitySliceEvidence,
    PositionedSubjectPossibilityModelRule,
    PositionedSubjectPossibilityQuery,
    SpecificityWalkbackStep,
)


ORDER5_SERVICE_SCHEMA = "PYAT_ORDER5_N9_N10W_WORLD_SERVICE@v1"

FORBIDDEN_ORDER5_AST_IMPORTS: frozenset[str] = frozenset({
    "UM_SOROK_ORGANISM_R3",
    "SOROK_OWNER_DEPENDENCY",
    "C175_MATERIAL_WORLD_PREVIEW",
    "authored_world_handoff",
    "temporal_method_candidate",
    "_test_only_gss_slice_fixture",
})

FORBIDDEN_LOADED_MODULES: frozenset[str] = frozenset({
    "UM_SOROK_ORGANISM_R3",
    "C175_MATERIAL_WORLD_PREVIEW",
    "authored_world_handoff",
    "temporal_method_candidate",
    "_test_only_gss_slice_fixture",
})

OPTIONAL_C189_LAZY_AXES: tuple[str, ...] = (
    "burden_time",
    "bearer",
    "stock",
    "relation_tenure",
    "lineage",
    "route_cuts",
)

PROTECTED_NON_WALKABLE_AXES: frozenset[str] = frozenset({
    "subject_ref",
    "identity",
    "position_ref",
    "jurisdiction",
    "valid_time",
    "valid_from",
    "valid_to",
    "as_of",
    "known_at",
    "permission",
    "grant_ref",
    "use_code",
})

ADMISSIBLE_PRACTICAL_STATUSES: frozenset[str] = frozenset({
    "FEASIBLE",
    "FACILITATED",
    "COSTLY",
})

# SRC04 Country 8 (Bahrain, BHR, 435 rows) pinned query digests in persisted closure
SRC04_C8_CLOSURE_ROOT = "c235235467f989646ab1db84aa63fb97dd3f4d3293ce69ecef9f329307f8caf1"
SRC04_C8_RELEASE_HASH = "df477ae6b54f51db8a27ea71c9417ff80565041f94945ed4c9ef249a584d1d71"
SRC04_C8_PLAN_SHA256 = "391717c1e248c5c82db47f57a94ce3f3952fae72b3369b9afb6ccfbb9173fc92"
SRC04_C8_Q_4WAY_BASIS = "2e3c4d9e40ed07974358e7650257205faac97e859a1abc3d550f7d59b7d14f25"
SRC04_C8_Q_ECON_JOINT = "5c48b788b6defc16e62020ffc68c6f3c6a4b9b28dc806efb38be7b24e95d72b3"
SRC04_C8_Q_Q101_UNARY = "992b9d9942a91244637e784d79f7a4ab515f3d64e2d019528b1111a5dff7e060"
SRC04_C8_Q_Q103_GIVEN_DK_REF = "a11269458a09c9404771edb39564b6e9295ddf01b6c4fc5afb4426d4f38433a5"
SRC04_C8_Q_Q103_UNARY = "aace08752387dd74cf33e17cd0894d778c926eb919a29f7417cbf40d1e8a6165"
SRC04_C8_Q_Q103_GIVEN_GOOD = "fc4f6104853331a16dd68b8e27ad6447ea0206805050d7a28b34b34121294c6b"


class N9N10WDeniedError(PermissionError):
    """Use-authority refusal (`DENIED`) raised before any source read or cache return."""

    def __init__(self, reason_code: str) -> None:
        super().__init__(reason_code)
        self.disposition = "DENIED"
        self.reason_code = reason_code


class N9N10WHoldError(WireHoldError):
    """Unresolved prerequisite hold (`HELD`) raised when a required parent, scope, or warrant is absent."""

    def __init__(self, reason_code: str) -> None:
        super().__init__(reason_code)
        self.disposition = "HELD"
        self.reason_code = reason_code


class N9N10WValidationError(WireValidationError):
    """Disallowed operation or invalid payload (`REJECTED`)."""

    def __init__(self, reason_code: str) -> None:
        super().__init__(reason_code)
        self.disposition = "REJECTED"
        self.reason_code = reason_code


def _require_valid(ok: bool, code: str) -> None:
    if not ok:
        raise N9N10WValidationError(code)


def _require_held(ok: bool, code: str) -> None:
    if not ok:
        raise N9N10WHoldError(code)


def _require_allowed(ok: bool, code: str) -> None:
    if not ok:
        raise N9N10WDeniedError(code)


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _sha256_json(obj: Any) -> str:
    return _sha256_bytes(canonical_wire_bytes(obj))


_DECIMAL_RE = re.compile(r"^([+-]?)(\d+)(?:\.(\d+))?$")


def parse_decimal_to_q(raw_text: str) -> list[int]:
    """Parse an ASCII integer or decimal string into exact gcd-reduced Q = [int, pos_int] with zero floats."""
    _require_valid(type(raw_text) is str, "DECIMAL_STRING_REQUIRED")
    s = raw_text.strip()
    m = _DECIMAL_RE.fullmatch(s)
    _require_valid(m is not None, f"NON_DECIMAL_NUMERIC_TOKEN:{raw_text!r}")
    sign_tok, whole_tok, frac_tok = m.group(1), m.group(2), m.group(3) or ""
    sign = -1 if sign_tok == "-" else 1
    digits = whole_tok + frac_tok
    numerator = sign * int(digits)
    denominator = 10 ** len(frac_tok)
    return make_q(numerator, denominator)


# ============================================================================
# Step 5.0: Runtime Import Pinning & G0b Authority Gate
# ============================================================================
def pin_runtime_import_origins(expected_candidate_root: str | Path) -> dict[str, Any]:
    """Verify all Order 5 runtime owners resolve inside expected_candidate_root with zero forbidden couplings."""
    cand = Path(expected_candidate_root).resolve()
    # Always forbid UM_SOROK_ORGANISM_R3 in any process; outside multi-file pytest collection,
    # forbid all coupled legacy/test modules (C175, authored_world_handoff, SOROK_OWNER_DEPENDENCY, temporal_method_candidate).
    _require_valid("UM_SOROK_ORGANISM_R3" not in sys.modules, "FORBIDDEN_SOROK_KERNEL_LOADED")
    if "pytest" not in sys.modules:
        bad_loaded = sorted(set(sys.modules.keys()) & FORBIDDEN_ORDER5_AST_IMPORTS)
        _require_valid(not bad_loaded, f"FORBIDDEN_COUPLED_MODULES_LOADED:{','.join(bad_loaded)}")
    for o5_name in ("PYAT_C1_CONVERGENCE_GATE.py", "PYAT_SEAM_PROPOSED_WIRE_V1.py", "PYAT_N9_N10W_WORLD_SERVICE.py"):
        o5_tree = ast.parse(cand.joinpath(o5_name).read_text(encoding="utf-8"), filename=o5_name)
        for node in ast.walk(o5_tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    _require_valid(alias.name.split(".")[0] not in FORBIDDEN_ORDER5_AST_IMPORTS, f"FORBIDDEN_AST_IMPORT:{o5_name}:{alias.name}")
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                _require_valid(node.module.split(".")[0] not in FORBIDDEN_ORDER5_AST_IMPORTS, f"FORBIDDEN_AST_FROM_IMPORT:{o5_name}:{node.module}")

    watched_modules = (
        "rawlsing_next.pre553_source_mapping_metadata",
        "rawlsing_next._pre553_country_preparation",
        "rawlsing_next.prev3_objective_position_materializer",
        "rawlsing_next.prev3_objective_position_v557_v558_publication",
        "rawlsing_next.objective_non_event_currentness_contract",
        "rawlsing_next.pre553_service_source_applicability",
        "rawlsing_next.pre553_service_f8_source_scope_binding",
        "rawlsing_next.source_backed_positioned_subject_possibility",
        "NATIVE_RETAINED_MASTRA_ADAPTER",
        "PYAT_CROSSWAVE_FIELD_HISTORY",
        "PYAT_F6_CROSS_SOURCE_COMPOSITION",
        "PYAT_F7_HISTORICAL_CHANGE",
        "PYAT_OD_HARMONIZER_COMPILER",
        "PYAT_WAVE_R157_ADAPTER",
        "PYAT_SEAM_PROPOSED_WIRE_V1",
        __name__,
    )
    pins: dict[str, dict[str, str]] = {}
    for mod_name in watched_modules:
        mod = sys.modules.get(mod_name)
        _require_valid(mod is not None and getattr(mod, "__file__", None) is not None, f"MISSING_RUNTIME_MODULE:{mod_name}")
        mpath = Path(str(mod.__file__)).resolve()
        _require_valid(
            mpath == cand or cand in mpath.parents,
            f"SHADOW_IMPORT_OUTSIDE_CANDIDATE_TREE:{mod_name}:{mpath}",
        )
        rel = str(mpath.relative_to(cand))
        pins[mod_name] = {
            "rel_path": rel,
            "sha256": _sha256_bytes(mpath.read_bytes()),
        }
    return {
        "candidate_root": str(cand),
        "forbidden_modules_absent": True,
        "module_pins": pins,
        "pin_bundle_sha256": _sha256_json(pins),
    }


@dataclass(frozen=True)
class G0bAuthorityRecord:
    grant_id: str
    issuer_id: str
    recipient_id: str
    consumer_id: str
    allowed_operations: tuple[str, ...]
    allowed_data_refs: tuple[str, ...]
    valid_from: int
    valid_to: int
    plan_sha256: str
    authority_epoch: int
    decision: str  # "ALLOW" | "DENY"
    scope_code: str = "PYAT_ORDER5_ISOLATED_DEVELOPMENT"

    def __post_init__(self) -> None:
        for name in ("grant_id", "issuer_id", "recipient_id", "consumer_id", "scope_code"):
            require_token(getattr(self, name), f"G0b.{name}")
        _require_valid(self.decision in ("ALLOW", "DENY"), f"INVALID_G0B_DECISION:{self.decision}")
        _require_valid(
            type(self.allowed_operations) is tuple and len(self.allowed_operations) > 0,
            "G0B_OPERATIONS_TUPLE_REQUIRED",
        )
        for op in self.allowed_operations:
            require_token(op, "G0b.operation")
        _require_valid(
            type(self.allowed_data_refs) is tuple and len(self.allowed_data_refs) > 0,
            "G0B_DATA_REFS_TUPLE_REQUIRED",
        )
        for dref in self.allowed_data_refs:
            require_hex64(dref, "G0b.data_ref")
        _require_valid(
            is_strict_int(self.valid_from) and is_strict_int(self.valid_to) and self.valid_from <= self.valid_to,
            "G0B_INVALID_VALID_INTERVAL",
        )
        require_hex64(self.plan_sha256, "G0b.plan_sha256")
        _require_valid(
            is_strict_int(self.authority_epoch) and self.authority_epoch >= 1,
            "G0B_EPOCH_POSITIVE_INT_REQUIRED",
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "grant_id": self.grant_id,
            "issuer_id": self.issuer_id,
            "recipient_id": self.recipient_id,
            "consumer_id": self.consumer_id,
            "allowed_operations": list(self.allowed_operations),
            "allowed_data_refs": list(self.allowed_data_refs),
            "valid_from": self.valid_from,
            "valid_to": self.valid_to,
            "plan_sha256": self.plan_sha256,
            "authority_epoch": self.authority_epoch,
            "decision": self.decision,
            "scope_code": self.scope_code,
        }

    @property
    def grant_ref(self) -> str:
        return _sha256_json(self.as_dict())


@dataclass
class G0bAuthorityRegistry:
    """Epoch-indexed G0b authority ledger enforcing revocation and non-permanent historical denials."""

    trusted_issuers: frozenset[str]
    current_epoch: int = 1
    records: list[G0bAuthorityRecord] = field(default_factory=list)
    revoked_data_refs: set[str] = field(default_factory=set)

    def __post_init__(self) -> None:
        _require_valid(len(self.trusted_issuers) > 0, "G0B_TRUSTED_ISSUERS_NONEMPTY_REQUIRED")
        _require_valid(is_strict_int(self.current_epoch) and self.current_epoch >= 1, "G0B_CURRENT_EPOCH_INT_REQUIRED")

    def extends(self, old: G0bAuthorityRegistry) -> bool:
        """Preserve records and revocations. A later snapshot cannot introduce trusted issuers."""
        return (
            self.current_epoch >= old.current_epoch
            and self.trusted_issuers <= old.trusted_issuers
            and old.revoked_data_refs <= self.revoked_data_refs
            and set(old.records) <= set(self.records)
        )

    def add_record(self, rec: G0bAuthorityRecord) -> str:
        verify_no_test_helper_authority(rec)
        _require_valid(type(rec) is G0bAuthorityRecord, "G0B_RECORD_TYPE_REQUIRED")
        self.records.append(rec)
        return rec.grant_ref

    def revoke_data_ref(self, data_ref: str) -> None:
        require_hex64(data_ref, "revoke_data_ref")
        self.revoked_data_refs.add(data_ref)

    def advance_epoch(self, new_epoch: int) -> None:
        _require_valid(is_strict_int(new_epoch) and new_epoch > self.current_epoch, "EPOCH_MUST_MONOTONICALLY_INCREASE")
        self.current_epoch = new_epoch

    def to_json_dict(self) -> dict[str, Any]:
        return {
            "schema": "PYAT_G0B_AUTHORITY_REGISTRY@v1",
            "trusted_issuers": sorted(self.trusted_issuers),
            "current_epoch": self.current_epoch,
            "revoked_data_refs": sorted(self.revoked_data_refs),
            "records": [r.as_dict() for r in self.records],
        }

    @classmethod
    def from_json_dict(cls, doc: Mapping[str, Any]) -> G0bAuthorityRegistry:
        _require_valid(doc.get("schema") == "PYAT_G0B_AUTHORITY_REGISTRY@v1", "INVALID_G0B_REGISTRY_SCHEMA")
        reg = cls(
            trusted_issuers=frozenset(str(x) for x in doc["trusted_issuers"]),
            current_epoch=doc["current_epoch"],
            revoked_data_refs=set(str(x) for x in doc["revoked_data_refs"]),
        )
        for rdoc in doc["records"]:
            reg.add_record(
                G0bAuthorityRecord(
                    grant_id=rdoc["grant_id"],
                    issuer_id=rdoc["issuer_id"],
                    recipient_id=rdoc["recipient_id"],
                    consumer_id=rdoc["consumer_id"],
                    allowed_operations=tuple(rdoc["allowed_operations"]),
                    allowed_data_refs=tuple(rdoc["allowed_data_refs"]),
                    valid_from=rdoc["valid_from"],
                    valid_to=rdoc["valid_to"],
                    plan_sha256=rdoc["plan_sha256"],
                    authority_epoch=rdoc["authority_epoch"],
                    decision=rdoc["decision"],
                    scope_code=rdoc.get("scope_code", "PYAT_ORDER5_ISOLATED_DEVELOPMENT"),
                )
            )
        return reg

    def validate_use(
        self,
        *,
        recipient_id: str,
        consumer_id: str,
        operation: str,
        data_ref: str,
        query_time: int,
        expected_plan_sha256: str,
        requested_epoch: int | None = None,
    ) -> dict[str, Any]:
        """Validate G0b before any source read or cache return."""
        require_token(recipient_id, "recipient_id")
        require_token(consumer_id, "consumer_id")
        require_token(operation, "operation")
        require_hex64(data_ref, "data_ref")
        require_hex64(expected_plan_sha256, "expected_plan_sha256")
        _require_valid(is_strict_int(query_time), "QUERY_TIME_INT_REQUIRED")

        epoch = self.current_epoch if requested_epoch is None else requested_epoch
        _require_allowed(is_strict_int(epoch) and epoch == self.current_epoch, "G0B_STALE_OR_MISMATCHED_AUTHORITY_EPOCH")
        _require_allowed(data_ref not in self.revoked_data_refs, "G0B_REVOKED_RELEASE_OR_DATA_REF")

        matching_target = [
            r for r in self.records
            if r.recipient_id == recipient_id
            and r.consumer_id == consumer_id
            and operation in r.allowed_operations
            and data_ref in r.allowed_data_refs
        ]
        _require_allowed(len(matching_target) > 0, "G0B_NO_MATCHING_AUTHORITY_RECORD")

        # Check forged / self-issued tokens on current epoch first
        current_epoch_recs = [r for r in matching_target if r.authority_epoch == epoch]
        _require_allowed(len(current_epoch_recs) > 0, "G0B_NO_ACTIVE_EPOCH_RECORD")

        for r in current_epoch_recs:
            _require_allowed(
                r.issuer_id in self.trusted_issuers
                and r.issuer_id != r.consumer_id
                and r.issuer_id != r.recipient_id,
                "G0B_FORGED_OR_SELF_ISSUED_TOKEN",
            )

        # Active-epoch DENY immediately blocks before any source read or cached return
        active_denies = [r for r in current_epoch_recs if r.decision == "DENY"]
        _require_allowed(len(active_denies) == 0, "G0B_CURRENT_EPOCH_DENIED")

        # Historical DENYs in different prior epochs do NOT veto active-epoch ALLOW
        historical_denial_epochs = sorted({
            r.authority_epoch for r in matching_target
            if r.authority_epoch != epoch and r.decision == "DENY"
        })

        plan_matched = [r for r in current_epoch_recs if r.decision == "ALLOW" and r.plan_sha256 == expected_plan_sha256]
        _require_allowed(len(plan_matched) > 0, "G0B_PLAN_DIGEST_MISMATCH")

        interval_matched = [r for r in plan_matched if r.valid_from <= query_time <= r.valid_to]
        _require_allowed(len(interval_matched) > 0, "G0B_OUTSIDE_VALID_INTERVAL")

        chosen = interval_matched[0]
        return {
            "disposition": "ALLOWED",
            "grant_id": chosen.grant_id,
            "grant_ref": chosen.grant_ref,
            "issuer_id": chosen.issuer_id,
            "authority_epoch": epoch,
            "plan_sha256": chosen.plan_sha256,
            "superseded_historical_denial_epochs": historical_denial_epochs,
        }


# ============================================================================
# Step 5.1: N9 World Service (`prev3_objective_position` + F5/36 Panels + F6 + F7)
# ============================================================================
@dataclass(frozen=True)
class N9WorldRuleSpec:
    rule_id: str
    domain: str
    jurisdiction: str
    effective_from: int
    effective_to: int
    known_from: int
    modality: str  # "FORMAL_RULE" | "ACTUAL_ENFORCEMENT" | "MATERIAL_OPPORTUNITY" | "PUBLIC_RECORD"
    effect_kind: str  # "PROHIBIT_OPTION" | "INHIBIT_OPTION" | "FACILITATE_OPTION" | "COST_SHIFT"
    target_option_id: str
    requires_actual_enforcement: bool = False


def _compute_n9_rule_ref(r: N9WorldRuleSpec) -> str:
    """Hash every operative & gating field of N9WorldRuleSpec (including requires_actual_enforcement)."""
    _require_valid(isinstance(r, N9WorldRuleSpec), "N9_RULE_SPEC_TYPE_REQUIRED")
    require_token(r.rule_id, "N9WorldRuleSpec.rule_id")
    require_token(r.domain, "N9WorldRuleSpec.domain")
    require_token(r.jurisdiction, "N9WorldRuleSpec.jurisdiction")
    _require_valid(
        is_strict_int(r.effective_from) and is_strict_int(r.effective_to) and is_strict_int(r.known_from),
        "N9_RULE_TIMESTAMPS_INT_REQUIRED",
    )
    _require_valid(is_strict_bool(r.requires_actual_enforcement), "N9_RULE_ENFORCEMENT_FLAG_BOOL_REQUIRED")
    return _sha256_json({
        "rule_id": r.rule_id,
        "domain": r.domain,
        "jurisdiction": r.jurisdiction,
        "effective_from": r.effective_from,
        "effective_to": r.effective_to,
        "known_from": r.known_from,
        "modality": r.modality,
        "effect": r.effect_kind,
        "target": r.target_option_id,
        "requires_actual_enforcement": r.requires_actual_enforcement,
    })


def _validate_n9_rules_at_cut(
    rules: Sequence[N9WorldRuleSpec],
    *,
    iso3: str,
    as_of: int,
    known_at: int,
) -> list[str]:
    """Validate jurisdiction, effective/known_from/expiry cut, and domain/effect/target-matched enforcement witness."""
    if not rules:
        raise N9N10WHoldError("N9_RULES_NONEMPTY_REQUIRED")
    actual_enforcement_keys: set[tuple[str, str, str]] = set()
    for r in rules:
        _require_valid(isinstance(r, N9WorldRuleSpec), "N9_RULE_SPEC_TYPE_REQUIRED")
        _require_held(r.jurisdiction == iso3, f"N9_RULE_WRONG_JURISDICTION:{r.jurisdiction}!={iso3}")
        _require_held(r.effective_from <= as_of, f"N9_FUTURE_ONLY_RULE_EFFECTIVE_AFTER_AS_OF:{r.rule_id}")
        _require_held(r.known_from <= known_at, f"N9_FUTURE_ONLY_RULE_KNOWN_AFTER_KNOWN_AT:{r.rule_id}")
        _require_held(r.effective_to >= as_of, f"N9_EXPIRED_RULE_AT_AS_OF:{r.rule_id}")
        if r.modality == "ACTUAL_ENFORCEMENT":
            actual_enforcement_keys.add((r.domain, r.effect_kind, r.target_option_id))
    for r in rules:
        if r.requires_actual_enforcement or (
            r.modality == "FORMAL_RULE"
            and r.effect_kind in ("PROHIBIT_OPTION", "INHIBIT_OPTION", "FACILITATE_OPTION")
        ):
            _require_held(
                (r.domain, r.effect_kind, r.target_option_id) in actual_enforcement_keys,
                f"N9_PROXY_ENFORCEMENT_WITHOUT_ACTUAL_ENFORCEMENT:{r.rule_id}",
            )
    return sorted({_compute_n9_rule_ref(r) for r in rules})


def _extract_f6_composition_sources(raw_comp: Mapping[str, Any]) -> set[str]:
    """Extract all contributing source IDs from native (left_source/right_source) and extended F6 composition keys."""
    extracted: set[str] = set()
    for skey in ("left_source", "right_source", "source_a", "source_b"):
        srec = raw_comp.get(skey)
        if isinstance(srec, Mapping) and type(srec.get("source_id")) is str and srec["source_id"].strip():
            extracted.add(require_token(srec["source_id"].strip(), f"F6.{skey}.source_id"))
    for slist_key in ("sources", "source_contributions"):
        slist = raw_comp.get(slist_key)
        if isinstance(slist, (list, tuple)):
            for item in slist:
                if isinstance(item, Mapping) and type(item.get("source_id")) is str and item["source_id"].strip():
                    extracted.add(require_token(item["source_id"].strip(), f"F6.{slist_key}.source_id"))
    try:
        constraint_ids = f6_constraint_source_ids(raw_comp)
    except F6CompositionError as exc:
        raise N9N10WHoldError(f"N9_F6_INVALID_CONSTRAINT_PROVENANCE:{exc}") from exc
    for source_id in constraint_ids:
        extracted.add(require_token(source_id, "F6.additional_constraint.source_id"))
    return extracted


def _validate_f6_fraction_dict(val: Any, label: str) -> list[int]:
    _require_held(
        isinstance(val, Mapping)
        and is_strict_int(val.get("numerator"))
        and is_strict_int(val.get("denominator"))
        and val["denominator"] > 0,
        f"N9_F6_INVALID_RATIONAL_DICT:{label}",
    )
    return make_q(val["numerator"], val["denominator"])


def _validate_f6_prob_interval_dict(val: Any, label: str) -> tuple[list[int], list[int]]:
    _require_held(
        isinstance(val, Mapping) and "lower" in val and "upper" in val,
        f"N9_F6_INVALID_INTERVAL_MAPPING:{label}",
    )
    lo_q = _validate_f6_fraction_dict(val["lower"], f"{label}.lower")
    hi_q = _validate_f6_fraction_dict(val["upper"], f"{label}.upper")
    _require_held(
        q_compare([0, 1], lo_q) <= 0 and q_compare(lo_q, hi_q) <= 0 and q_compare(hi_q, [1, 1]) <= 0,
        f"N9_F6_INVERTED_OR_OUT_OF_PROB_RANGE_BOUND:{label}",
    )
    return lo_q, hi_q


def _f6_source_interval(source: Any, target: Mapping[str, Any], label: str) -> tuple[Fraction, Fraction]:
    try:
        return f6_source_interval(source, target, label)
    except F6CompositionError as exc:
        raise N9N10WHoldError(f"N9_{exc}") from exc


def _check_f6_joint_support(bounds: Mapping[str, Any], left: tuple[Fraction, Fraction],
                            right: tuple[Fraction, Fraction], coverage: Fraction) -> None:
    # Additional constraints may narrow the implied intervals, never widen them.
    def complement(interval: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
        return (1 - interval[1], 1 - interval[0])

    for name, a, b in (
        ("A_AND_B", left, right), ("A_ONLY", left, complement(right)),
        ("B_ONLY", complement(left), right), ("NEITHER", complement(left), complement(right)),
    ):
        key = "covered_stratum_" + name
        lo, hi = (Fraction(*q) for q in _validate_f6_prob_interval_dict(bounds.get(key), key))
        _require_held(
            max(0, a[0] + b[0] - 1) <= lo <= hi <= min(a[1], b[1]),
            f"N9_F6_JOINT_OUTSIDE_MARGINAL_SUPPORT:{name}",
        )
        if name == "A_AND_B":
            whole = "whole_target_A_AND_B_including_uncovered_mass"
            endpoints = tuple(Fraction(*q) for q in _validate_f6_prob_interval_dict(bounds.get(whole), whole))
            _require_held(
                endpoints == (coverage * lo, coverage * hi + 1 - coverage),
                "N9_F6_WHOLE_TARGET_MASS_DRIFT",
            )


def _check_f6_source_identities(comp: Mapping[str, Any], target: Mapping[str, Any]) -> None:
    # Retain the wire payload checks in addition to the common F6 checks.
    for alias, key in (("source_a", "left_source"), ("source_b", "right_source")):
        if alias in comp:
            _require_held(
                isinstance(comp[alias], Mapping)
                and canonical_wire_bytes(dict(comp[alias])) == canonical_wire_bytes(dict(comp[key])),
                f"N9_F6_CONFLICTING_NATIVE_ALIAS:{alias}",
            )
    try:
        validated_f6_contributors(comp, target)
    except F6CompositionError as exc:
        raise N9N10WHoldError(f"N9_{exc}") from exc


def _validate_f6_bundle_for_n9(
    f6_bundle: Mapping[str, Any],
    *,
    expected_iso3: str,
    caller_f6_source_ids: Sequence[str],
) -> tuple[dict[str, Any], set[str]]:
    """Enforce F6 state, inner target/source scope, source provenance, mass conservation, and probability bounds."""
    _require_held(isinstance(f6_bundle, Mapping), "N9_F6_BUNDLE_MAPPING_REQUIRED")
    _require_held(f6_bundle.get("common_territory_iso3") == expected_iso3, "N9_F6_JURISDICTION_MISMATCH")
    raw_comp = f6_bundle.get("composition")
    _require_held(isinstance(raw_comp, Mapping), "N9_F6_COMPOSITION_MAPPING_REQUIRED")

    _require_held(
        raw_comp.get("state") == "PERMITTED_NONPOOLED_PARTIAL_IDENTIFICATION",
        f"N9_F6_NONPOSITIVE_OR_HELD_COMPOSITION_STATE:{raw_comp.get('state')}",
    )
    _require_held(not raw_comp.get("hold_reasons"), "N9_F6_COMPOSITION_CARRIES_HOLD_REASONS")
    _require_held(
        raw_comp.get("sample_pooling_state") == "NO_SOURCE_POOLING"
        and raw_comp.get("respondent_linkage") == "NONE_FABRICATED"
        and raw_comp.get("individual_average_assignment") == "FORBIDDEN",
        "N9_F6_POOLING_OR_FABRICATED_LINKAGE_FORBIDDEN",
    )

    req_target = raw_comp.get("requested_common_target")
    _require_held(
        isinstance(req_target, Mapping) and req_target.get("territory_iso3") == expected_iso3,
        "N9_F6_REQUESTED_COMMON_TARGET_TERRITORY_MISMATCH",
    )

    left, right = raw_comp.get("left_source"), raw_comp.get("right_source")
    left_interval = _f6_source_interval(left, req_target, "left_source")
    right_interval = _f6_source_interval(right, req_target, "right_source")
    _check_f6_source_identities(raw_comp, req_target)

    extracted_sources = _extract_f6_composition_sources(raw_comp)
    _require_held(len(extracted_sources) >= 2, "N9_F6_REQUIRES_TWO_IDENTIFIED_SOURCES")
    if caller_f6_source_ids:
        caller_set = {require_token(s, "f6_source_id") for s in caller_f6_source_ids}
        _require_held(
            extracted_sources.issubset(caller_set),
            "N9_F6_CALLER_SOURCE_HINT_OMITS_NATIVE_SOURCE",
        )

    cov_q = _validate_f6_fraction_dict(raw_comp.get("covered_subprobability"), "covered_subprobability")
    unc_q = _validate_f6_fraction_dict(raw_comp.get("uncovered_target_mass"), "uncovered_target_mass")
    _require_held(
        q_compare(cov_q, [0, 1]) > 0 and q_compare(unc_q, [0, 1]) >= 0,
        "N9_F6_MASS_OUT_OF_RANGE",
    )
    _require_held(
        q_compare(q_add(cov_q, unc_q), [1, 1]) == 0,
        "N9_F6_COVERED_PLUS_UNCOVERED_MASS_NOT_CONSERVED",
    )
    if q_compare(cov_q, [1, 1]) < 0:
        _require_held(
            q_compare(unc_q, [0, 1]) > 0,
            "N9_F6_PARTIAL_COVERAGE_REQUIRES_POSITIVE_UNCOVERED_MASS",
        )

    id_bounds = raw_comp.get("identification_bounds")
    _require_held(
        isinstance(id_bounds, Mapping) and len(id_bounds) > 0,
        "N9_F6_IDENTIFICATION_BOUNDS_REQUIRED",
    )
    _check_f6_joint_support(id_bounds, left_interval, right_interval, Fraction(*cov_q))
    checked_interval_count = 0
    for bkey, bval in id_bounds.items():
        if bval is None or is_strict_bool(bval):
            continue
        lo_q, hi_q = _validate_f6_prob_interval_dict(bval, f"identification_bounds.{bkey}")
        checked_interval_count += 1
        if bkey == "whole_target_A_AND_B_including_uncovered_mass":
            _require_held(
                q_compare(q_sub(hi_q, lo_q), unc_q) >= 0,
                "N9_F6_WHOLE_TARGET_WIDTH_NARROWER_THAN_UNCOVERED_MASS",
            )
    _require_held(checked_interval_count > 0, "N9_F6_NONEMPTY_INTERVAL_BOUNDS_REQUIRED")

    samp_bounds = raw_comp.get("sampling_parameter_bounds")
    if samp_bounds is not None:
        _require_held(isinstance(samp_bounds, Mapping), "N9_F6_SAMPLING_BOUNDS_MAPPING_REQUIRED")
        if "A_AND_B_parameter_interval" in samp_bounds:
            _validate_f6_prob_interval_dict(samp_bounds["A_AND_B_parameter_interval"], "sampling_parameter_bounds.A_AND_B")
        if "simultaneous_coverage_lower_bound" in samp_bounds:
            cov_lb = _validate_f6_fraction_dict(
                samp_bounds["simultaneous_coverage_lower_bound"],
                "simultaneous_coverage_lower_bound",
            )
            _require_held(
                q_compare([0, 1], cov_lb) <= 0 and q_compare(cov_lb, [1, 1]) <= 0,
                "N9_F6_SAMPLING_COVERAGE_OUT_OF_RANGE",
            )

    _require_held(
        raw_comp.get("schema") == "PYAT_F6_HETEROGENEOUS_SOURCE_COMPOSITION@1"
        and raw_comp.get("composition_hash") == semantic_hash(
            {k: v for k, v in raw_comp.items() if k != "composition_hash"}
        ),
        "N9_F6_COMPOSITION_HASH_OR_SCHEMA_MISMATCH",
    )
    clean_comp = dict(raw_comp)
    scan_prohibited_payload(clean_comp)
    return clean_comp, extracted_sources


def _collect_all_hex64_refs(obj: Any) -> set[str]:
    """Recursively collect every 64-hex reference string inside a canonical wire object."""
    refs: set[str] = set()

    def _walk(node: Any) -> None:
        if type(node) is str:
            if is_hex64(node):
                refs.add(node)
            return
        if type(node) is list:
            for item in node:
                _walk(item)
            return
        if type(node) is dict:
            for k, v in node.items():
                if is_hex64(k):
                    refs.add(k)
                _walk(v)

    _walk(obj)
    return refs


@dataclass(frozen=True)
class N9ServedBundle:
    n9_ref: str
    n9_record: dict[str, Any]
    position_fact: ObjectivePositionFact
    j04_publication_carrier: ObjectivePositionPublicationCarrier | None
    e117_report: dict[str, Any]
    panel_slices: Mapping[int, dict[str, Any]]
    f6_composition: Mapping[str, Any] | None
    f6_catalog_entry: Mapping[str, Any] | None
    f7_n8e_receipt: Mapping[str, Any] | None
    f7_n8s_receipt: Mapping[str, Any] | None
    f7_as_of_resolution: Mapping[str, Any]
    active_rules: tuple[N9WorldRuleSpec, ...]
    rights_by_object: Mapping[str, dict[str, Any]]
    recipient_id: str = ""
    plan_sha256: str = ""


def build_j04_proving_objective_position_input() -> ObjectivePositionInput:
    """Return the exact J04-adopted proving ObjectivePositionInput (`PREV3POS:c823a816...`)."""
    def _r(kind: str, oid: str, h: str) -> ExactRef:
        return ExactRef(kind, oid, h)

    def _a(aid: str, ver: str, h: str) -> AuthorityRef:
        return AuthorityRef(aid, ver, h)

    materializer = _r(
        "PREV3_OBJECTIVE_POSITION_MATERIALIZER_IMPLEMENTATION",
        "urn:rawlsing:prev3:objective-position-materializer:sha256:8bba7e866879d856d5b741e3df7410a0861cdb1f01cd37fd3298bc9eb8089503",
        "8bba7e866879d856d5b741e3df7410a0861cdb1f01cd37fd3298bc9eb8089503",
    )
    admission = _r(
        "FFP014_CURRENT_ADMISSION_RECEIPT",
        "urn:rawlsing:field-forge:ffp014:admission:sha256:1a01cf216a4c70ffe9e9663ea8dd77381b2aecf8bea2d59c5853c234955ca244",
        "1a01cf216a4c70ffe9e9663ea8dd77381b2aecf8bea2d59c5853c234955ca244",
    )
    role_receipt = _r(
        "FIELD_FORGE_CLAIM_BOUNDED_POSITION_ROLE_RECEIPT",
        "urn:rawlsing:field-forge:ffp029:pra:001",
        "63ff1fbc1ad6d819c259be7f850b73976f8d44ebf87fe99ee873f6d70d18fa24",
    )
    negative = _r(
        "PREV3_OBJECTIVE_POSITION_NEGATIVE_CEILING",
        "urn:rawlsing:prev3:objective-position:ffp014-q73a-ben0002:negative-ceiling:r1",
        "a560f910ea0b92201b553c3f17e5515851e50755d7d4347815f3e8a6efabec32",
    )
    valid_time = _r(
        "PREV3_OBJECTIVE_POSITION_VALID_TIME_BASIS",
        "urn:rawlsing:prev3:objective-position:ffp014-q73a-ben0002:r5-observation-grain",
        "753cc2b5ccbf0a93f61f117cb35cd9c4ee1a4924e22bc7af0bb80c9a615e8e70",
    )
    currentness = _r(
        "PREV3_OBJECTIVE_POSITION_CURRENTNESS_RECEIPT",
        "urn:rawlsing:prev3:objective-position:ffp014-q73a-ben0002:current-project-representation-of-r5-observation",
        "1dd635621a2033424d54c09d4c4f973481b52ec265091f7e624df78874a5ad4e",
    )
    firewall = _r(
        "FIELD_FORGE_TARGET_OUTCOME_FIREWALL",
        "urn:rawlsing:field-forge:ffp029:target-result-inspection-zero",
        "826df342ccad4b4f0c2c02b92f9b95ed596353270e38c3589b2eaf4702b21a54",
    )
    applicability = _r(
        "FFP014_Q73A_APPLICABILITY_RECEIPT",
        "urn:rawlsing:field-forge:ffp014:r5:q73a:ben0002:exposed-proved",
        "a781f4e66b1d24a28e16472886fab866525ed50018efbb73bbe929c73a87dedc",
    )
    e03 = _r(
        "E03_GOVERNED_QUALIFICATION_RECEIPT",
        "urn:rawlsing:prev3:e03:qualification:run:34774291726",
        "9ffb0ada5b22ac5b4339aa2797635602072097b14735135693df5e7f091e36c7",
    )
    f03_hq = _r(
        "F03_HQ_AUTHORIZATION",
        "urn:rawlsing:prev3:hq:f03:authority:3781860269c20006d82f9bec40df3a24b90861a0",
        "8412242b2843fd22db310ea7f896ddaf66f72ff25bb971cad9b291b047dc00c0",
    )
    resp_bind = _r(
        "FFP014_Q73A_RESPONSE_BINDING",
        "urn:rawlsing:field-forge:ffp014:q73a-response:sha256:ad62093fbc98eb7453a72015cc0fccdee9578379e46d8a9f35d64d99d5efa39d",
        "ad62093fbc98eb7453a72015cc0fccdee9578379e46d8a9f35d64d99d5efa39d",
    )
    exp_exec = _r(
        "FFP014_Q73A_EXPOSURE_EXECUTION",
        "urn:rawlsing:field-forge:ffp014:q73a-exposure:sha256:2ff4e74a3fc04a49da95925b02dad7865384f896849b4309c06f92464a85a3bf",
        "2ff4e74a3fc04a49da95925b02dad7865384f896849b4309c06f92464a85a3bf",
    )
    source_universe = _r(
        "SOURCE_UNIVERSE",
        "urn:rawlsing:source:afrobarometer:r5:sha256:c9200ba325bbff6132a7813883eb344202abb16be4f79475cb455243d3c7b651",
        "c9200ba325bbff6132a7813883eb344202abb16be4f79475cb455243d3c7b651",
    )
    source_release = _r(
        "FFP014_R5_CURRENT_RESPONDENT_CARRIER",
        "urn:rawlsing:field-forge:ffp014:r5-current-respondent-carrier:sha256:6c2277e8832c8f070d1213f8f68adf54f115e4978f59702d150ab69fffd4a6d5",
        "6c2277e8832c8f070d1213f8f68adf54f115e4978f59702d150ab69fffd4a6d5",
    )
    source_claim = _r(
        "FFP014_Q73A_SOURCE_CLAIM",
        "urn:rawlsing:field-forge:ffp014:r5:q73a:ben0002:native-state-1",
        "f42065f6c174dff98f7a163d704c8ae12b029bb331a1f11debf4937c728a963f",
    )
    return ObjectivePositionInput(
        materializer_implementation_ref=materializer,
        position_producer_authority_ref=_a(
            "urn:rawlsing:prev3:authority:objective-position-producer:ffp014-q73a-ben0002:r1",
            "F03@1.0.0",
            "8817ac59bfb76e48cd018a73128bffcf3a94b0e2ad19fd1889a4a54f77d9cca6",
        ),
        position_semantic_authority_ref=_a(
            "urn:rawlsing:field-forge:ffp029:pra:001",
            "FFP029_SECOND_CANARY_PRA_DOCKET_GRAIN@1",
            "63ff1fbc1ad6d819c259be7f850b73976f8d44ebf87fe99ee873f6d70d18fa24",
        ),
        entity_or_actor_ref=_r(
            "FFP014_R5_RESPONDENT",
            "urn:rawlsing:field-forge:ffp014:r5:respondent:sha256:cd60ba8e8879643f15535d9eb704f8bd73fd7a2e058dbe7172b7cb9e7526e729",
            "cd60ba8e8879643f15535d9eb704f8bd73fd7a2e058dbe7172b7cb9e7526e729",
        ),
        objective_position_role_identity_ref=_r(
            "PREV3_OBJECTIVE_POSITION_ROLE_IDENTITY",
            "urn:rawlsing:field-forge:ffp029:pra:001:q73a-active-position",
            "63ff1fbc1ad6d819c259be7f850b73976f8d44ebf87fe99ee873f6d70d18fa24",
        ),
        source_universe_ref=source_universe,
        source_release_ref=source_release,
        source_claim_ref=source_claim,
        source_claim_authority_ref=_a(
            "urn:rawlsing:field-forge:ffp014:r5-q73a-current-admission",
            "FFP014_CURRENT_RESPONDENT_EXECUTION_BINDING_ADMISSION_RECEIPT@1",
            "1a01cf216a4c70ffe9e9663ea8dd77381b2aecf8bea2d59c5853c234955ca244",
        ),
        supporting_evidence_refs=(admission, resp_bind, exp_exec, role_receipt),
        position_role_receipt_ref=role_receipt,
        position_role_not_applicable_authority_ref=None,
        target_outcome_firewall_ref=firewall,
        applicability_authority_ref=_a(
            "urn:rawlsing:field-forge:ffp014:r5-q73a-applicability",
            "FFP014_CURRENT_RESPONDENT_EXECUTION_BINDING_ADMISSION_RECEIPT@1",
            "1a01cf216a4c70ffe9e9663ea8dd77381b2aecf8bea2d59c5853c234955ca244",
        ),
        applicability_receipt_ref=applicability,
        permission_authority_ref=_a(
            "urn:rawlsing:prev3:authority:objective-position-permission:ffp014-q73a-ben0002:r1",
            "F03@1.0.0",
            "e02ef5e77bb95a02d5fd02c7f5e300463bd98153f6bf97424c21d8a10546c662",
        ),
        allowed_uses=("SECOND_CANARY_CONTRAST_AND_CONDITIONING_POSITION_OPERAND__NATIVE_0_VS_1",),
        negative_ceiling_ref=negative,
        valid_time_authority_ref=_a(
            "urn:rawlsing:prev3:authority:objective-position-valid-time:ffp014-q73a-ben0002:r1",
            "F03@1.0.0",
            "5860749ebf23a2fe1a8adc81f05d6df601830447c3bffcf73bbd8c9e484b7b0d",
        ),
        valid_time_basis_ref=valid_time,
        currentness_authority_ref=_a(
            "urn:rawlsing:prev3:authority:objective-position-currentness:ffp014-q73a-ben0002:r1",
            "F03@1.0.0",
            "55328a2f52673028774118863807287100391118eedd18404f4f4a64338431ac",
        ),
        currentness_receipt_ref=currentness,
        provenance_refs=(admission, role_receipt, e03, f03_hq),
        dependency_refs=(
            materializer,
            source_universe,
            source_release,
            source_claim,
            role_receipt,
            negative,
            valid_time,
            currentness,
        ),
        replay_authority_ref=_a(
            "urn:rawlsing:prev3:authority:objective-position-replay:d03-r1",
            "PREV3_OBJECTIVE_POSITION_MATERIALIZER_CONTRACT@1.0.0",
            "734c969406b38f6d5670c7079c9b06ca41caa7b6a7608b46da2e6baf4971500c",
        ),
        predecessor_position_fact_ref=None,
    )


def build_bhr_household_earner_position_input(
    *,
    jurisdiction_iso3: str = "BHR",
    release_hash: str = SRC04_C8_RELEASE_HASH,
) -> ObjectivePositionInput:
    """Build an issued PRE-V3 ObjectivePositionInput for a BHR 2006–2009 household wage-earner stratum."""
    require_token(jurisdiction_iso3, "jurisdiction_iso3")
    require_hex64(release_hash, "release_hash")

    def _mk_ref(kind: str, tag: str) -> ExactRef:
        h = _sha256_json({"kind": kind, "tag": tag, "iso3": jurisdiction_iso3, "release": release_hash})
        return ExactRef(kind, f"urn:rawlsing:order5:{jurisdiction_iso3.lower()}:{tag}:{h[:16]}", h)

    def _mk_auth(tag: str) -> AuthorityRef:
        h = _sha256_json({"authority": tag, "iso3": jurisdiction_iso3, "release": release_hash})
        return AuthorityRef(f"urn:rawlsing:order5:authority:{jurisdiction_iso3.lower()}:{tag}", "ORDER5@1.0.0", h)

    mat_ref = _mk_ref("PREV3_OBJECTIVE_POSITION_MATERIALIZER_IMPLEMENTATION", "materializer-d03")
    ent_ref = _mk_ref("OBJECTIVE_STRATUM_LOCUS", "household-wage-dependent-locus")
    role_id_ref = _mk_ref("PREV3_OBJECTIVE_POSITION_ROLE_IDENTITY", "salaried-household-earner-role")
    univ_ref = _mk_ref("SOURCE_UNIVERSE", "bhr-2006-household-frame")
    rel_ref = ExactRef("C11LogicalRelease", "SRC04_ARAB_BAROMETER_I_PREPARATION", release_hash)
    claim_ref = _mk_ref("OBJECTIVE_POSITION_SOURCE_CLAIM", "bhr-salaried-household-claim")
    role_rec_ref = _mk_ref("CLAIM_BOUNDED_POSITION_ROLE_RECEIPT", "bhr-role-receipt")
    firewall_ref = _mk_ref("TARGET_OUTCOME_FIREWALL", "zero-blind-target-inspection")
    app_rec_ref = _mk_ref("OBJECTIVE_POSITION_APPLICABILITY_RECEIPT", "bhr-2006-2009-applicable")
    neg_ref = _mk_ref("PREV3_OBJECTIVE_POSITION_NEGATIVE_CEILING", "no-individual-trait-or-appropriation-claim")
    vtime_ref = _mk_ref("PREV3_OBJECTIVE_POSITION_VALID_TIME_BASIS", "window-2006-2009")
    cur_ref = _mk_ref("PREV3_OBJECTIVE_POSITION_CURRENTNESS_RECEIPT", "current-at-2006-2009-cut")
    adm_ref = _mk_ref("EXTERNAL_POSITION_ADMISSION_RECEIPT", "hq-order5-bhr-position-admission")

    return ObjectivePositionInput(
        materializer_implementation_ref=mat_ref,
        position_producer_authority_ref=_mk_auth("position-producer"),
        position_semantic_authority_ref=_mk_auth("position-semantic"),
        entity_or_actor_ref=ent_ref,
        objective_position_role_identity_ref=role_id_ref,
        source_universe_ref=univ_ref,
        source_release_ref=rel_ref,
        source_claim_ref=claim_ref,
        source_claim_authority_ref=_mk_auth("source-claim"),
        supporting_evidence_refs=(adm_ref, claim_ref, role_rec_ref),
        position_role_receipt_ref=role_rec_ref,
        position_role_not_applicable_authority_ref=None,
        target_outcome_firewall_ref=firewall_ref,
        applicability_authority_ref=_mk_auth("applicability"),
        applicability_receipt_ref=app_rec_ref,
        permission_authority_ref=_mk_auth("permission"),
        allowed_uses=("N9_WORLD_CONDITIONING_CONTEXT_ONLY",),
        negative_ceiling_ref=neg_ref,
        valid_time_authority_ref=_mk_auth("valid-time"),
        valid_time_basis_ref=vtime_ref,
        currentness_authority_ref=_mk_auth("currentness"),
        currentness_receipt_ref=cur_ref,
        provenance_refs=(adm_ref, role_rec_ref),
        dependency_refs=(
            adm_ref,
            app_rec_ref,
            claim_ref,
            cur_ref,
            firewall_ref,
            neg_ref,
            rel_ref,
            role_rec_ref,
            univ_ref,
            vtime_ref,
        ),
        replay_authority_ref=_mk_auth("replay"),
    )


_PROCESS_PANEL_SLICE_CACHE: dict[tuple[str, int, str, int], dict[str, Any]] = {}


class N9WorldService:
    """Step 5.1 Guarded N9 World Service integrating ObjectivePosition, F5 (36 panels), F6, and F7."""

    def __init__(
        self,
        *,
        external_archive_root: str | Path,
        wire_store: TypedWireStore,
        g0b_registry: G0bAuthorityRegistry,
        registered_editions: Mapping[tuple[str, str], str],
    ) -> None:
        self.external_archive_root = Path(external_archive_root).resolve()
        self.wire_store = wire_store
        self.g0b_registry = g0b_registry
        # Map (world_root, edition_id) -> edition_digest (or list of ambiguous candidates to test hold)
        self.registered_editions = dict(registered_editions)
        self.issued_position_hashes: set[str] = set()
        self.f6_catalog = F6VersionedN9FieldCatalog(
            upstream_withdrawals=wire_store._withdrawn_sources,
            withdraw_shared=wire_store.withdraw_source_claims,
        )
        self.f7_catalog = N9AsOfTemporalCatalog(
            c11_observed_evidence_pin=SRC04_C8_RELEASE_HASH,
            baseline_alternatives=(
                "OPT_FORMAL_CREDIT_BUFFER",
                "OPT_HOUSEHOLD_RESERVE_ABSORPTION",
                "OPT_PUBLIC_CLINIC_RELIEF",
            ),
        )
        self.claim_sources: dict[str, frozenset[str]] = self.wire_store._n9_claim_sources
        self.latched_withdrawn_sources: set[str] = self.wire_store._withdrawn_sources
        self.latched_invalidated_n9_refs: set[str] = self.wire_store._withdrawn_n9_refs
        self._panel_slice_cache = _PROCESS_PANEL_SLICE_CACHE

    def register_issued_position(self, pos_input: ObjectivePositionInput) -> ObjectivePositionFact:
        verify_no_test_helper_authority(pos_input)
        fact = materialize_objective_position(pos_input, require_target_outcome_firewall=True)
        self.issued_position_hashes.add(fact.fact_ref.content_hash)
        return fact

    def withdraw_source(self, source_id: str) -> dict[str, Any]:
        """Permanently latch withdrawal of source_id, invalidating dependent N9 refs while preserving unrelated ones."""
        require_token(source_id, "source_id")
        newly_invalidated, preserved_unrelated = self.wire_store.withdraw_source_claims(source_id)
        return {
            "withdrawn_source_id": source_id,
            "invalidated_n9_refs": newly_invalidated,
            "preserved_unrelated_n9_refs": preserved_unrelated,
        }

    def assert_n9_active(self, n9_ref: str) -> None:
        require_hex64(n9_ref, "n9_ref")
        _require_held(
            n9_ref not in self.latched_invalidated_n9_refs
            and n9_ref not in self.wire_store._withdrawn_n9_refs,
            f"N9_CLAIM_LATCHED_INVALIDATED_BY_SOURCE_WITHDRAWAL:{n9_ref}",
        )
        withdrawn_srcs = sorted(self.claim_sources.get(n9_ref, frozenset()) & self.latched_withdrawn_sources)
        if withdrawn_srcs:
            self.latched_invalidated_n9_refs.add(n9_ref)
            self.wire_store.revoke_n9((n9_ref,))
            raise N9N10WHoldError(f"N9_CLAIM_SOURCE_WITHDRAWN:{','.join(withdrawn_srcs)}")

    def serve_n9(
        self,
        *,
        recipient_id: str,
        consumer_id: str,
        use_code: str,
        plan_sha256: str,
        position_candidate: ObjectivePositionFact | NonpositivePositionResult | Any,
        position_input_for_replay: ObjectivePositionInput,
        position_jurisdiction_iso3: str,
        cut: Mapping[str, Any],
        scope: Mapping[str, Any],
        relation_domain: str,
        relation_changer: Mapping[str, Any],
        reproduction_conditions: Mapping[str, Any],
        rules: Sequence[N9WorldRuleSpec],
        rights_by_object: Mapping[str, Mapping[str, Any]],
        structural_panel_ids: Sequence[int] = (20, 34, 36),
        structural_year: int = 2006,
        f6_bundle: Mapping[str, Any] | None = None,
        f6_source_ids: Sequence[str] = (),
        f7_n8e_slices: tuple[N8EWaveMeasurementSlice, N8EWaveMeasurementSlice, N8ESourceComparabilityDecision, int | str] | None = None,
        f7_n8s_events: Sequence[N8SDatedInstitutionalEvent] = (),
        edition_candidates_override: Sequence[str] | None = None,
    ) -> N9ServedBundle:
        """Execute Step 5.1 N9 world service with full authority, position, cut, panel, F6, and F7 guards."""
        verify_no_test_helper_authority(
            position_candidate,
            position_input_for_replay,
            relation_changer,
            reproduction_conditions,
            rules,
            f7_n8s_events,
        )
        scan_prohibited_payload(relation_changer)
        scan_prohibited_payload(reproduction_conditions)

        v_cut = validate_cut(dict(cut))
        v_scope = validate_scope(dict(scope))
        iso3 = v_scope["jurisdiction"]
        require_token(relation_domain, "relation_domain")

        # 1. Step 5.0 G0b check BEFORE any source/panel read
        n9_data_ref = v_cut["world_root"]
        g0b_auth = self.g0b_registry.validate_use(
            recipient_id=recipient_id,
            consumer_id=consumer_id,
            operation=use_code,
            data_ref=n9_data_ref,
            query_time=v_cut["as_of"],
            expected_plan_sha256=plan_sha256,
        )

        # 2. Ambiguous or unregistered edition check -> typed HELD
        if edition_candidates_override is not None:
            _require_held(len(edition_candidates_override) == 1, "N9_AMBIGUOUS_WORLD_EDITION")
        key_ed = (v_cut["world_root"], v_cut["edition"])
        _require_held(key_ed in self.registered_editions, f"N9_UNREGISTERED_WORLD_EDITION:{v_cut['edition']}")

        # 3. Position validation via prev3_objective_position_materializer & publication
        _require_held(
            isinstance(position_candidate, ObjectivePositionFact)
            and position_candidate.state is PositionResultState.POSITION_FACT_AUTHORIZED,
            "N9_UNISSUED_OR_NONPOSITIVE_POSITION_ASSERTION",
        )
        _require_held(
            position_candidate.fact_ref.content_hash in self.issued_position_hashes,
            "N9_POSITION_NOT_IN_ISSUED_AUTHORITY_SET",
        )
        replayed_pos = replay_objective_position(
            position_input_for_replay,
            position_candidate.fact_ref,
            require_target_outcome_firewall=True,
        )
        _require_held(replayed_pos.fact_ref == position_candidate.fact_ref, "N9_POSITION_REPLAY_MISMATCH")

        # Jurisdiction check
        _require_held(
            position_jurisdiction_iso3 == iso3,
            f"N9_WRONG_JURISDICTION:{position_jurisdiction_iso3}!={iso3}",
        )

        j04_carrier: ObjectivePositionPublicationCarrier | None = None
        if position_candidate.fact_ref.content_hash == PROVING_FACT_HASH:
            j04_carrier = publish_objective_position_fact(position_candidate)
            validate_objective_position_publication_carrier(j04_carrier)
            publication_ref = j04_carrier.publication.content_hash
        else:
            pub_doc = {
                "schema": "PYAT_ORDER5_GUARDED_POSITION_PUBLICATION@v1",
                "fact_hash": position_candidate.fact_ref.content_hash,
                "jurisdiction": iso3,
                "world_root": v_cut["world_root"],
                "edition": v_cut["edition"],
            }
            publication_ref = _sha256_json(pub_doc)

        # 4. Optional F6 heterogeneous source composition validation (C3-06, C3-07, C3-18, B05..B07) + Withdrawn source check
        f6_comp_out: Mapping[str, Any] | None = None
        f6_cat_entry: Mapping[str, Any] | None = None
        extracted_f6_sources: set[str] = set()
        if f6_bundle is not None:
            f6_comp_out, extracted_f6_sources = _validate_f6_bundle_for_n9(
                f6_bundle,
                expected_iso3=iso3,
                caller_f6_source_ids=f6_source_ids,
            )
            f6_cat_entry = f6_bundle.get("catalog_entry")

        caller_src_tokens = {require_token(s, "f6_source_id") for s in f6_source_ids}
        active_sources = caller_src_tokens | extracted_f6_sources | {f"PANEL_{pid}" for pid in structural_panel_ids}
        withdrawn_hit = sorted(active_sources & self.latched_withdrawn_sources)
        _require_held(not withdrawn_hit, f"N9_SOURCE_WITHDRAWN:{','.join(withdrawn_hit)}")

        # 5. Temporal cut & domain/effect-matched proxy enforcement checks on rules (C3-05, B01)
        rule_refs = _validate_n9_rules_at_cut(
            rules,
            iso3=iso3,
            as_of=v_cut["as_of"],
            known_at=v_cut["known_at"],
        )

        # 6. F5 / R3 guarded structural panels across external_structural_estate (C3-04: zero fabricated [0,1] on unmeasured panels)
        _require_held(structural_year <= v_cut["as_of"], "N9_FUTURE_STRUCTURAL_PANEL_YEAR_HELD")
        panel_slices: dict[int, dict[str, Any]] = {}
        panel36_quantities: dict[str, list[int]] = {}
        knomad_unresolved_count = 0
        for pid in structural_panel_ids:
            cache_key = (str(self.external_archive_root), pid, iso3, structural_year)
            if cache_key not in self._panel_slice_cache:
                self._panel_slice_cache[cache_key] = load_guarded_structural_panel_rows(
                    self.external_archive_root,
                    pid,
                    iso3=iso3,
                    year=structural_year,
                    max_returned_rows=25,
                )
            pslice = self._panel_slice_cache[cache_key]
            panel_slices[pid] = pslice
            if pslice["scale_status"] == "SCALE_UNRESOLVED__PRESERVE_UNIT_MULT_METADATA":
                knomad_unresolved_count += pslice["matched_row_count"]
            if pid == 36:
                for row in pslice["rows"]:
                    ind = str(row.get("indicator_id") or "").strip()
                    val_str = str(row.get("value") or "").strip()
                    if ind and val_str:
                        panel36_quantities[ind] = parse_decimal_to_q(val_str)

        has_p36_food = 36 in panel_slices and "TM.VAL.FOOD.ZS.UN" in panel36_quantities
        has_reach = (
            (36 in panel_slices and "BM.TRF.PWKR.CD.DT" in panel36_quantities)
            or (34 in panel_slices and panel_slices[34].get("matched_row_count", 0) > 0)
            or (35 in panel_slices and panel_slices[35].get("matched_row_count", 0) > 0)
        )
        has_p36_income = 36 in panel_slices and "BM.GSR.FCTY.CD" in panel36_quantities
        has_p20_geo = 20 in panel_slices and panel_slices[20].get("matched_row_count", 0) > 0
        has_p36_reserves = 36 in panel_slices and "FI.RES.TOTL.MO" in panel36_quantities

        reach_payload: dict[str, Any] | None = None
        if has_reach:
            reach_payload = {
                "status": "OBSERVED_OR_BOUNDED",
                "knomad_scale_unresolved_rows": knomad_unresolved_count,
            }
            if "BM.TRF.PWKR.CD.DT" in panel36_quantities:
                reach_payload["remittances_paid_usd_q"] = panel36_quantities["BM.TRF.PWKR.CD.DT"]

        e117_input: dict[str, Mapping[str, Any] | None] = {
            "prevalence": (
                {
                    "status": "OBSERVED_OR_BOUNDED",
                    "panel36_matched_rows": panel_slices[36].get("matched_row_count", 0),
                    "food_import_share_pct_q": panel36_quantities["TM.VAL.FOOD.ZS.UN"],
                }
                if has_p36_food else None
            ),
            "reach": reach_payload,
            "high_position_alignment": (
                {
                    "status": "OBSERVED_OR_BOUNDED",
                    "primary_income_payments_usd_q": panel36_quantities["BM.GSR.FCTY.CD"],
                }
                if has_p36_income else None
            ),
            "political_institutional_alignment": {
                "status": "OBSERVED_OR_BOUNDED",
                "active_rule_ids": [r.rule_id for r in rules],
            },
            "geography_and_centrality": (
                {
                    "status": "OBSERVED_OR_BOUNDED",
                    "iso3": iso3,
                    "panel20_rows": panel_slices[20].get("matched_row_count", 0),
                }
                if has_p20_geo else None
            ),
            "persistence_and_expansion": (
                {
                    "status": "OBSERVED_OR_BOUNDED",
                    "reserves_months_imports_q": panel36_quantities["FI.RES.TOTL.MO"],
                }
                if has_p36_reserves else None
            ),
            "countercomplexes": None,
        }
        e117_report = evaluate_e117_seven_dimensions(e117_input)

        # 7. F7 N8E / N8S historical change & N9AsOfTemporalCatalog resolved by (iso3, relation_domain) (C3-08)
        f7_n8e_out: Mapping[str, Any] | None = None
        if f7_n8e_slices is not None:
            earlier_sl, later_sl, comp_dec, focus_code = f7_n8e_slices
            f7_n8e_out = adjudicate_n8e_measured_change(
                earlier_sl,
                later_sl,
                decision=comp_dec,
                focus_code=focus_code,
            )

        f7_n8s_out: Mapping[str, Any] | None = None
        if f7_n8s_events:
            for ev in f7_n8s_events:
                _require_held(ev.territory_iso3 == iso3, f"N9_F7_EVENT_WRONG_JURISDICTION:{ev.territory_iso3}!={iso3}")
                _require_held(ev.effective_time <= str(v_cut["as_of"]), f"N9_FUTURE_ONLY_F7_EVENT_AT_AS_OF:{ev.event_id}")
                _require_held(ev.known_at_time <= str(v_cut["known_at"]), f"N9_FUTURE_ONLY_F7_EVENT_AT_KNOWN_AT:{ev.event_id}")
                if ev.event_id not in {e.event_id for e in self.f7_catalog._events}:
                    self.f7_catalog.admit_event(ev)
            f7_n8s_out = reconstruct_n8s_structural_change(
                tuple(f7_n8s_events),
                claim_uses_n8e=f7_n8e_out is not None,
                paired_n8e_receipt=f7_n8e_out,
            )

        raw_as_of = self.f7_catalog.query_as_of(
            world_time=str(v_cut["as_of"]),
            known_at_cut=str(v_cut["known_at"]),
            territory_iso3=iso3,
        )
        domain_map = {"D1": "control", "D2": "burden", "D3": "availability", "D4": "recognition"}
        n8s_dom = domain_map.get(relation_domain, relation_domain)
        f7_as_of_res = {
            **raw_as_of,
            "queried_iso3": iso3,
            "queried_relation_domain": n8s_dom,
            "domain_controller": raw_as_of["active_controllers_by_territory_and_domain"].get(f"{iso3}:{n8s_dom}"),
        }

        # 9. Assemble canonical Appendix A.2 Evidence, Dependencies, and N9 wire record
        scope_ref = compute_record_ref("Scope", v_scope)
        validated_rights: dict[str, dict[str, Any]] = {}
        for obj_key, raw_right in sorted(rights_by_object.items()):
            validated_rights[obj_key] = validate_right(dict(raw_right))

        evidence_list: list[dict[str, Any]] = []
        for idx, r in enumerate(rules):
            ev_rec = validate_evidence({
                "universe_code": "U-X",
                "p_role": "P1",
                "source_ref": _sha256_json({"panel_estate": str(self.external_archive_root.name), "iso3": iso3}),
                "locator": f"N9_RULE:{r.rule_id}:{idx}",
                "producer_ref": _sha256_json({"producer": "PYAT_N9_WORLD_SERVICE", "rule_id": r.rule_id}),
                "issuer_ref": _sha256_json({"issuer": g0b_auth["issuer_id"]}),
                "construct_ref": _sha256_json({"domain": r.domain, "target_option": r.target_option_id}),
                "entity_id": f"{iso3}_{r.domain}",
                "identity_warrant_ref": _sha256_json({"iso3": iso3, "position": position_candidate.fact_ref.content_hash}),
                "scope": v_scope,
                "modality": r.modality,
                "tier": "T1" if r.modality in ("PUBLIC_RECORD", "ACTUAL_ENFORCEMENT") else "T2",
                "premise_kind": f"INSTITUTIONAL_{r.effect_kind}",
                "uncertainty_ref": _sha256_json({"uncertainty": "BOUNDED_DOCUMENTARY_RECORD", "rule_id": r.rule_id}),
                "rival_refs": sorted([_sha256_json({"rival": "UNENFORCED_FORMAL_RULE_HYPOTHESIS", "rule": r.rule_id})]),
                "grant_ref": g0b_auth["grant_ref"],
                "exclusions_ref": position_input_for_replay.negative_ceiling_ref.content_hash,
                "consumer_id": consumer_id,
                "use_code": use_code,
                "expiry": r.effective_to,
                "supersession_ref": _sha256_json({"supersession": "ACTIVE_AT_CUT", "as_of": v_cut["as_of"]}),
                "replay_scope_ref": scope_ref,
            })
            evidence_list.append(ev_rec)

        changer_ref = _sha256_json(dict(relation_changer))
        repro_ref = _sha256_json(dict(reproduction_conditions))
        f6_comp_digest: str | None = None
        if f6_comp_out is not None:
            f6_comp_digest = _sha256_json({
                "f6_composition": f6_comp_out,
                "f6_source_ids": sorted(active_sources),
            })
        comp_refs = sorted({
            _sha256_json({"e117_dimensions": e117_report["dimensions"], "resolved": e117_report["resolved_count"], "unresolved": e117_report["unresolved_count"]}),
            _sha256_json({"f7_as_of": f7_as_of_res}),
            _sha256_json({"rights": validated_rights}),
            *([f6_comp_digest] if f6_comp_digest is not None else []),
        })
        deps = [
            validate_dependency({
                "kind": "OBJECTIVE_POSITION_FACT",
                "ref": position_candidate.fact_ref.content_hash,
                "version": "1.0.0",
                "scope_ref": scope_ref,
                "epoch": g0b_auth["authority_epoch"],
            }),
            validate_dependency({
                "kind": "STRUCTURAL_PANEL_SLICE",
                "ref": _sha256_json({"panels": sorted(structural_panel_ids), "iso3": iso3, "year": structural_year}),
                "version": "R3_36PANELS",
                "scope_ref": scope_ref,
                "epoch": g0b_auth["authority_epoch"],
            }),
            *(
                [
                    validate_dependency({
                        "kind": "F6_HETEROGENEOUS_COMPOSITION",
                        "ref": f6_comp_digest,
                        "version": "F6@1.0.0",
                        "scope_ref": scope_ref,
                        "epoch": g0b_auth["authority_epoch"],
                    })
                ]
                if f6_comp_digest is not None else []
            ),
        ]
        n9_record = validate_n9({
            "position_ref": position_candidate.fact_ref.content_hash,
            "publication_ref": publication_ref,
            "cut": v_cut,
            "scope": v_scope,
            "evidence": evidence_list,
            "changer_ref": changer_ref,
            "reproduction_ref": repro_ref,
            "rule_refs": rule_refs,
            "components": comp_refs,
            "dependencies": deps,
        })
        n9_ref = self.wire_store.put("N9", n9_record)
        self.wire_store.register_n9_sources(n9_ref, active_sources)
        self.assert_n9_active(n9_ref)
        self.wire_store._issued_n9.add((n9_ref, recipient_id, consumer_id, use_code, plan_sha256))

        return N9ServedBundle(
            n9_ref=n9_ref,
            n9_record=n9_record,
            position_fact=position_candidate,
            j04_publication_carrier=j04_carrier,
            e117_report=e117_report,
            panel_slices=panel_slices,
            f6_composition=f6_comp_out,
            f6_catalog_entry=f6_cat_entry,
            f7_n8e_receipt=f7_n8e_out,
            f7_n8s_receipt=f7_n8s_out,
            f7_as_of_resolution=f7_as_of_res,
            active_rules=tuple(rules),
            rights_by_object=validated_rights,
            recipient_id=recipient_id,
            plan_sha256=plan_sha256,
        )


# ============================================================================
# Step 5.2: N10E Real Admitted Conditional Slice (`SRC04` Country 8 `BHR`)
# ============================================================================
@dataclass
class SRC04Country8RetainedRuntime:
    workspace_root: Path
    closure_dir: Path
    carrier_sqlite_path: Path
    root_identity: str
    release_ref: ExactRef
    plan_sha256: str
    cold_product: ColdSavedProduct
    recruited_study: RecruitedScientificStudy
    learned_finding: Any
    served_intelligence: ServedQualifiedIntelligence
    revocation_box: dict[str, bool]
    effective_od: Mapping[str, Any]
    _s04_slice_cache: dict[str, tuple[dict[str, int], int]] = field(default_factory=dict)
    _oracle_cache: dict[str, Any] | None = None


@dataclass(frozen=True)
class N10EServedBundle:
    n10e_ref: str
    n10e_record: dict[str, Any]
    jurisdiction_iso3: str
    country_code: int
    ballot_id: str
    branch_id: str
    condition_predicate_hash: str
    denominator_count: int
    cell_counts: Mapping[str, int]
    cell_masses_q: Mapping[str, list[int]]
    negative_state_counts: Mapping[str, int]
    minority_branches: Mapping[str, Mapping[str, Any]]
    oracle_reconciled: bool
    recipient_id: str = ""
    plan_sha256: str = ""


def open_src04_bhr_retained_runtime(
    workspace_root: str | Path = "/working_dir/c_dfa7dcc2e0f37213",
    *,
    scratch_dir: str | Path | None = None,
) -> SRC04Country8RetainedRuntime:
    """Cold-open real SRC04 Country 8 (`BHR`, 435 rows) retained closure and recruit MASTRA Study."""
    ws = Path(workspace_root).resolve()
    r3 = ws.joinpath("round3_build")
    out_dir = Path(scratch_dir).resolve() if scratch_dir is not None else r3.joinpath("pytest_order5_src04_scratch")
    out_dir.mkdir(parents=True, exist_ok=True)

    cfg_path = r3.joinpath("waves/SRC04/SRC04.r157_round3.config.json")
    od_path = r3.joinpath("waves/SRC04/SRC04.received_od_post_dec15_r2.json")
    parent_path = r3.joinpath("waves/SRC04/SRC04.parent_round3.json")
    idx_path = r3.joinpath("waves/SRC04/physical-receipt-index-r1.json")
    cdir = r3.joinpath("waves/SRC04/carriers_ro")

    cfg_raw = cfg_path.read_bytes()
    cfg_obj = SourceConfig(json.loads(cfg_raw), path=cfg_path)
    prof_doc = {
        "schema": "GOLDDUST_BOUND_SOURCE_INPUTS@1",
        "source_id": "SRC04",
        "partition_variable": "country",
        "carrier_directory": str(cdir.resolve()),
        "receipt_index_path": str(idx_path.resolve()),
        "receipt_index_sha256": _sha256_bytes(idx_path.read_bytes()),
        "qualified_config_path": str(cfg_path.resolve()),
        "qualified_config_file_sha256": _sha256_bytes(cfg_raw),
        "qualified_config_canonical_sha256": canonical_config_hash(cfg_obj),
        "effective_od_path": str(od_path.resolve()),
        "effective_od_file_sha256": _sha256_bytes(od_path.read_bytes()),
        "effective_od_parent_path": str(parent_path.resolve()),
        "effective_od_parent_file_sha256": _sha256_bytes(parent_path.read_bytes()),
    }
    prof_path = out_dir.joinpath("SRC04.order5.bound_profile.json")
    prof_bytes = (json.dumps(prof_doc, sort_keys=True, indent=2) + "\n").encode("utf-8")
    prof_path.write_bytes(prof_bytes)
    prof_sha = _sha256_bytes(prof_bytes)

    estate04 = BoundWaveEstate(prof_path, prof_sha, disk_reserve_bytes=1 * (1024 ** 3))
    _, carrier_path, phys_rec, projection = estate04.project_partition(8)

    iss_dir = r3.joinpath("saved_multiwave_run/src04_issuance")
    pkt_p = iss_dir.joinpath("issued_packet.json")
    dec_p = iss_dir.joinpath("issued_decision.json")
    ru_p = iss_dir.joinpath("result_use_grant.json")
    pkt_doc = json.loads(pkt_p.read_text(encoding="utf-8"))
    rel_id = ReleaseIdentity.from_dict(pkt_doc["release_identity"])

    wl, res, _ = load_packet(
        pkt_p,
        _sha256_bytes(pkt_p.read_bytes()),
        dec_p,
        _sha256_bytes(dec_p.read_bytes()),
        projection=projection,
        physical_receipt=phys_rec,
        release_identity=rel_id,
        host="USER_LOCAL_MAC",
        purpose="PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION",
    )
    cl_dir = next(r3.joinpath("saved_multiwave_run/src04_products/closures").glob("closure-*"))
    _, _, _, _, root_id, _, _, _ = _read_verified_manifest(cl_dir, expected_root=None, allow_unpinned=True)
    rev_box = {"revoked": False}
    ru_doc = json.loads(ru_p.read_text(encoding="utf-8"))
    ru_fn = make_pinned_result_use_resolver(
        ru_p,
        _sha256_bytes(ru_p.read_bytes()),
        is_revoked=lambda: rev_box["revoked"],
    )
    cold = open_country_product(
        cl_dir,
        expected_root=root_id,
        expected_release_ref=rel_id.release_ref,
        country_receipt=phys_rec,
        workload=wl,
        resolver=res,
        host="USER_LOCAL_MAC",
        purpose="PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION",
        allow_partial=False,
        original_delivery_current=ru_fn,
        recipe_binding=ru_doc["recipe_binding"],
    )

    # Compile real QualifiedAxis readings for SRC04 Country 8 (BHR) q101 x q103 comparison
    od_doc = estate04.load_effective_od()
    specs04 = tuple(
        compile_axis_spec_from_od(
            source_id="SRC04",
            od_document=od_doc,
            projection=projection,
            field_name=fn,
        )
        for fn in ("q101", "q103")
    )
    quals04: tuple[QualifiedAxis, ...] = tuple(compile_qualified_axis(s) for s in specs04)

    basis_ref = ExactRef(
        "EmpiricalQuerySpec@1.0.0",
        f"urn:rawlsing:pre553:EmpiricalQuerySpec:sha256:{SRC04_C8_Q_ECON_JOINT}",
        SRC04_C8_Q_ECON_JOINT,
    )
    recruited = recruit_scientific_study(
        cold,
        basis_ref,
        quals04,
        positions=(),
    )
    learned_panel = recruited.study.learn(("q101", "q103"), budget=1)
    q_inq = recruited.study._question(("q101", "q103"), (learned_panel.receipt.ref,), Fraction(1, 10))
    finding = recruited.study.investigate(q_inq, require_observed=True)
    served = serve_qualified_intelligence(
        recruited,
        finding,
        method="ORDER5_C2_Q103_GIVEN_Q101_LEARNED_READER",
        operation=lambda st, fnd: {
            "finding_kind": type(fnd).__name__,
            "receipt_hash": exact_ref(fnd.receipt.ref).content_hash,
            "projected_joint_present": st.project(("q101", "q103")) is not None,
        },
    )

    return SRC04Country8RetainedRuntime(
        workspace_root=ws,
        closure_dir=cl_dir,
        carrier_sqlite_path=carrier_path,
        root_identity=root_id,
        release_ref=rel_id.release_ref,
        plan_sha256=SRC04_C8_PLAN_SHA256,
        cold_product=cold,
        recruited_study=recruited,
        learned_finding=finding,
        served_intelligence=served,
        revocation_box=rev_box,
        effective_od=od_doc,
    )


def reconcile_src04_risk_set_independently(sqlite_path: str | Path) -> dict[str, Any]:
    """Independently decode SRC04 Country 8 (`BHR`) read-only SQLite lanes without returning private rows."""
    p = Path(sqlite_path).resolve()
    _require_valid((p.stat().st_mode & 0o222) == 0, f"CARRIER_MUST_BE_READONLY_0444:{p}")
    con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    try:
        ord_by_lower = {name.lower(): ordinal for ordinal, name in con.execute("SELECT ordinal, name FROM vars")}
        vars_want = ("q101", "q102", "q103", "q2133")
        ordinals = {vn: ord_by_lower[vn] for vn in vars_want}
        total_rows = 0
        c_q101: Counter[Any] = Counter()
        c_q103: Counter[Any] = Counter()
        c_joint: Counter[tuple[Any, Any]] = Counter()
        c_good: Counter[Any] = Counter()
        c_bad: Counter[Any] = Counter()
        c_dk_ref: Counter[Any] = Counter()
        c_q2133_in_strain: Counter[Any] = Counter()

        for block_id, n_rows, _ in con.execute("SELECT id, n, rows FROM blocks ORDER BY id"):
            cols: dict[str, list[Any]] = {}
            for vn, oid in ordinals.items():
                w, db, cb = con.execute(
                    "SELECT width, dict, codes FROM lanes WHERE block=? AND ordinal=?",
                    (block_id, oid),
                ).fetchone()
                td = _read_dictionary(db, typed=True)
                ids = tuple(range(n_rows)) if w == 0 else _unpack(cb, w, n_rows)
                cols[vn] = [
                    None if td.decoded(i)[0] is None else parse_code_scalar(td.decoded(i)[0])
                    for i in ids
                ]
            for i in range(n_rows):
                total_rows += 1
                v101 = cols["q101"][i]
                v103 = cols["q103"][i]
                v2133 = cols["q2133"][i]
                c_q101[v101] += 1
                c_q103[v103] += 1
                c_joint[(v101, v103)] += 1
                if v101 in (1, 2) and v103 is not None:
                    c_good[v103] += 1
                elif v101 in (3, 4) and v103 is not None:
                    c_bad[v103] += 1
                    if v103 in (3, 4):
                        c_q2133_in_strain[str(v2133)] += 1
                elif v101 in (98, 99) and v103 is not None:
                    c_dk_ref[v103] += 1
    finally:
        con.close()

    return {
        "country_code": 8,
        "jurisdiction_iso3": "BHR",
        "total_partition_rows": total_rows,
        "q101_counts": {str(k): v for k, v in sorted(c_q101.items(), key=lambda kv: str(kv[0]))},
        "q103_counts": {str(k): v for k, v in sorted(c_q103.items(), key=lambda kv: str(kv[0]))},
        "joint_recorded_counts": {
            f"{k[0]}|{k[1]}": v
            for k, v in sorted(c_joint.items(), key=lambda kv: str(kv[0]))
            if k[0] is not None and k[1] is not None
        },
        "joint_physical_missing_rows": sum(v for (k1, k2), v in c_joint.items() if k1 is None or k2 is None),
        "q103_given_q101_good": {str(k): v for k, v in sorted(c_good.items(), key=lambda kv: str(kv[0]))},
        "q103_given_q101_bad": {str(k): v for k, v in sorted(c_bad.items(), key=lambda kv: str(kv[0]))},
        "q103_given_q101_dk_or_ref": {str(k): v for k, v in sorted(c_dk_ref.items(), key=lambda kv: str(kv[0]))},
        "q2133_within_joint_strain": dict(sorted(c_q2133_in_strain.items())),
    }


def _extract_cold_s04_cells(cold_product: ColdSavedProduct, query_hash: str) -> tuple[dict[str, int], int, Any]:
    qref = ExactRef(
        "EmpiricalQuerySpec@1.0.0",
        f"urn:rawlsing:pre553:EmpiricalQuerySpec:sha256:{query_hash}",
        query_hash,
    )
    read = cold_product.read_s04(qref)
    fact = read.first_consumer.execution.facts[0]
    cells: dict[str, int] = {}
    for row in fact.target_topology["complete_cell_semantic_projection"]:
        n = int(row["raw_numerator_support"])
        if n > 0:
            cv = row["cell"]
            if isinstance(cv, Mapping) and "components" in cv:
                key = "|".join(str(x) for x in cv["components"])
            elif isinstance(cv, (list, tuple)):
                key = "|".join(str(x) for x in cv)
            else:
                key = str(cv)
            cells[key] = n
    return cells, int(fact.raw_denominator_support), qref


_ADMITTED_SRC04_QUERY_SPECS: Mapping[str, Mapping[str, Any]] = {
    SRC04_C8_Q_Q103_UNARY: {
        "recipe_id": "F1_Q103_UNARY",
        "target_ids": ["q103"],
        "conditioner_ids": [],
        "modifier_ids": ["MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "RISK_PER_TARGET_RECORDED"],
        "condition_predicate_hash": "4bb44f586675ac97c0ef146a20436e382083a169c62f70ae44bf2b8961a55ffa",
        "branch_id": "BRANCH_Q103_RECORDED_ALL",
        "ballot_id": "SRC04_AB1_BHR_FORM_A",
    },
    SRC04_C8_Q_ECON_JOINT: {
        "recipe_id": "F2_ECON_JOINT",
        "target_ids": ["q101", "q103"],
        "conditioner_ids": [],
        "modifier_ids": ["MEASURE_RAW", "ORDER_SEMANTIC_ORDERED", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97"],
        "condition_predicate_hash": "4bb44f586675ac97c0ef146a20436e382083a169c62f70ae44bf2b8961a55ffa",
        "branch_id": "BRANCH_Q101_X_Q103_SAME_RESPONDENT_JOINT",
        "ballot_id": "SRC04_AB1_BHR_FORM_A",
    },
    SRC04_C8_Q_Q103_GIVEN_GOOD: {
        "recipe_id": "F4_Q103_GIVEN_Q101_GOOD",
        "target_ids": ["q103"],
        "conditioner_ids": ["q101_in_1_2"],
        "modifier_ids": ["MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"],
        "condition_predicate_hash": "822c982868a7eac53a5659656d6a9fe1bd59b4e31afd16a988a01aeb245ef337",
        "branch_id": "BRANCH_Q101_GOOD_1_2",
        "ballot_id": "SRC04_AB1_BHR_FORM_A",
    },
    SRC04_C8_Q_Q103_GIVEN_DK_REF: {
        "recipe_id": "F4_Q103_GIVEN_Q101_DK_OR_REF",
        "target_ids": ["q103"],
        "conditioner_ids": ["q101_in_98_99"],
        "modifier_ids": ["MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"],
        "condition_predicate_hash": "d99908e7cdb81f383d6fd8ebc9324ae2df8150890342e95d5d8822906c8d9071",
        "branch_id": "BRANCH_Q101_DK_OR_REF_98_99",
        "ballot_id": "SRC04_AB1_BHR_FORM_A",
    },
}


def serve_n10e_conditional_slice(
    runtime: SRC04Country8RetainedRuntime,
    *,
    wire_store: TypedWireStore,
    g0b_registry: G0bAuthorityRegistry,
    recipient_id: str,
    consumer_id: str,
    use_code: str,
    query_hash: str,
    expected_target_ids: Sequence[str],
    expected_conditioner_ids: Sequence[str],
    expected_modifier_ids: Sequence[str],
    expected_condition_predicate_hash: str | None = None,
    expected_branch_id: str | None = None,
    expected_ballot_id: str = "SRC04_AB1_BHR_FORM_A",
    query_time: int = 2006,
) -> N10EServedBundle:
    """Execute Step 5.2 real admitted N10E conditional slice with strict identity & independent risk-set checks."""
    require_hex64(query_hash, "query_hash")

    # 1. Step 5.0 G0b check on SRC04 release_ref BEFORE touching ColdSavedProduct
    rel_hash = runtime.release_ref.content_hash
    g0b_auth = g0b_registry.validate_use(
        recipient_id=recipient_id,
        consumer_id=consumer_id,
        operation=use_code,
        data_ref=rel_hash,
        query_time=query_time,
        expected_plan_sha256=runtime.plan_sha256,
    )
    if runtime.revocation_box.get("revoked"):
        raise N9N10WDeniedError("N10E_LOCAL_RESULT_SERVE_REVOKED")

    _require_held(query_hash in _ADMITTED_SRC04_QUERY_SPECS, f"N10E_QUERY_NOT_ADMITTED:{query_hash}")
    spec_meta = _ADMITTED_SRC04_QUERY_SPECS[query_hash]

    # 2. Strict ordered target_ids, modifier_ids, conditioner_ids, branch, and ballot checks
    _require_valid(
        list(expected_target_ids) == spec_meta["target_ids"],
        f"N10E_TARGET_ORDER_OR_IDENTITY_MISMATCH:{list(expected_target_ids)}!={spec_meta['target_ids']}",
    )
    _require_valid(
        list(expected_modifier_ids) == spec_meta["modifier_ids"],
        f"N10E_MODIFIER_IDENTITY_MISMATCH:{list(expected_modifier_ids)}!={spec_meta['modifier_ids']}",
    )
    # Even if an unchanged count occurs under a wrong conditioning set, fail identity closed!
    _require_valid(
        list(expected_conditioner_ids) == spec_meta["conditioner_ids"],
        f"N10E_CONDITIONING_SET_IDENTITY_MISMATCH:{list(expected_conditioner_ids)}!={spec_meta['conditioner_ids']}",
    )
    if expected_condition_predicate_hash is not None:
        _require_valid(
            expected_condition_predicate_hash == spec_meta["condition_predicate_hash"],
            "N10E_CONDITION_PREDICATE_HASH_MISMATCH",
        )
    if expected_branch_id is not None:
        _require_held(
            expected_branch_id == spec_meta["branch_id"],
            f"N10E_MISSING_OR_MISMATCHED_BRANCH:{expected_branch_id}",
        )
    _require_held(
        expected_ballot_id == spec_meta["ballot_id"],
        f"N10E_BALLOT_MISMATCH:{expected_ballot_id}!={spec_meta['ballot_id']}",
    )

    # 3. Re-verify live ColdSavedProduct result-use custody on EVERY serve, then read/reuse verified S04 cells
    try:
        runtime.cold_product._live()
        def _cached_s04(qh: str) -> tuple[dict[str, int], int]:
            if qh not in runtime._s04_slice_cache:
                c_map, d_cnt, _ = _extract_cold_s04_cells(runtime.cold_product, qh)
                runtime._s04_slice_cache[qh] = (c_map, d_cnt)
            c_out, d_out = runtime._s04_slice_cache[qh]
            return dict(c_out), d_out

        cells, denom = _cached_s04(query_hash)
        joint_cells, joint_denom = _cached_s04(SRC04_C8_Q_ECON_JOINT)
        good_cells, good_denom = _cached_s04(SRC04_C8_Q_Q103_GIVEN_GOOD)
        dk_cells, dk_denom = _cached_s04(SRC04_C8_Q_Q103_GIVEN_DK_REF)
        unary_q103_cells, unary_q103_denom = _cached_s04(SRC04_C8_Q_Q103_UNARY)
    except SavedDeliveryError as exc:
        raise N9N10WDeniedError(f"N10E_SAVED_DELIVERY_REFUSED:{exc}") from exc

    # 4. Independent SQLite risk-set & negative-state reconciliation (zero private row movement)
    if runtime._oracle_cache is None:
        runtime._oracle_cache = reconcile_src04_risk_set_independently(runtime.carrier_sqlite_path)
    oracle = runtime._oracle_cache
    _require_valid(oracle["joint_recorded_counts"] == joint_cells and sum(joint_cells.values()) == joint_denom, "N10E_ORACLE_JOINT_MISMATCH")
    _require_valid(oracle["q103_given_q101_good"] == good_cells and sum(good_cells.values()) == good_denom, "N10E_ORACLE_GOOD_BRANCH_MISMATCH")
    _require_valid(oracle["q103_given_q101_dk_or_ref"] == dk_cells and sum(dk_cells.values()) == dk_denom, "N10E_ORACLE_DK_REF_BRANCH_MISMATCH")

    obs_97_q101 = int(oracle["q101_counts"].get("97", 0))
    obs_97_q103 = int(oracle["q103_counts"].get("97", 0))
    _require_valid(
        int(unary_q103_cells.get("97", 0)) == obs_97_q103,
        "N10E_SPECIAL_CODE_97_ORACLE_MISMATCH",
    )
    slice_97_count = int(cells.get("97", 0)) + sum(
        int(v) for k, v in cells.items() if "|" in k and "97" in k.split("|")
    )
    obs_97_total = obs_97_q101 + obs_97_q103
    if slice_97_count > 0:
        _require_valid(obs_97_total >= slice_97_count, "N10E_SLICE_97_EXCEEDS_ORACLE_97")

    # Preserve full negative-state partition distinctly (real zero/special 97, DK 98, refusal 99, physical missing None, unasked 0)
    negative_partition = {
        "REAL_ZERO_CODE_97_NOT_CLEAR": obs_97_total,
        "UNASKED_IN_BALLOT": 0,
        "INELIGIBLE_ROUTING": 0,
        "DK_CODE_98_Q101": int(oracle["q101_counts"].get("98", 0)),
        "DK_CODE_98_Q103": int(oracle["q103_counts"].get("98", 0)),
        "REFUSAL_CODE_99_Q101": int(oracle["q101_counts"].get("99", 0)),
        "REFUSAL_CODE_99_Q103": int(oracle["q103_counts"].get("99", 0)),
        "PHYSICAL_MISSING_Q101": int(oracle["q101_counts"].get("None", 0)),
        "PHYSICAL_MISSING_Q103": int(oracle["q103_counts"].get("None", 0)),
        "JOINT_PHYSICAL_MISSING_EXCLUDED_FROM_RECORDED_RISK_SET": int(oracle["joint_physical_missing_rows"]),
    }

    cell_masses_q = {k: make_q(v, denom) for k, v in sorted(cells.items())}

    # Preserve minority & contradictory branches from the same legitimate joint
    good_nat_bad_fam = int(joint_cells.get("1|3", 0)) + int(joint_cells.get("1|4", 0)) + int(joint_cells.get("2|3", 0)) + int(joint_cells.get("2|4", 0))
    bad_nat_good_fam = int(joint_cells.get("3|1", 0)) + int(joint_cells.get("3|2", 0)) + int(joint_cells.get("4|1", 0)) + int(joint_cells.get("4|2", 0))
    bad_nat_bad_fam = int(joint_cells.get("3|3", 0)) + int(joint_cells.get("3|4", 0)) + int(joint_cells.get("4|3", 0)) + int(joint_cells.get("4|4", 0))
    minority_branches = {
        "MAJORITY_GOOD_NATION_GOOD_FAMILY": {
            "count": int(good_cells.get("1", 0)) + int(good_cells.get("2", 0)),
            "denominator": good_denom,
            "mass_q": make_q(int(good_cells.get("1", 0)) + int(good_cells.get("2", 0)), good_denom),
        },
        "CONTRADICTORY_GOOD_NATION_BAD_FAMILY": {
            "count": good_nat_bad_fam,
            "denominator": good_denom,
            "mass_q": make_q(good_nat_bad_fam, good_denom),
        },
        "DIVERGENT_BAD_NATION_GOOD_FAMILY": {
            "count": bad_nat_good_fam,
            "denominator": sum(oracle["q103_given_q101_bad"].values()),
            "mass_q": make_q(bad_nat_good_fam, sum(oracle["q103_given_q101_bad"].values())),
        },
        "CONCORDANT_BAD_NATION_BAD_FAMILY": {
            "count": bad_nat_bad_fam,
            "denominator": sum(oracle["q103_given_q101_bad"].values()),
            "mass_q": make_q(bad_nat_bad_fam, sum(oracle["q103_given_q101_bad"].values())),
            "q2133_clinic_access_breakdown": oracle["q2133_within_joint_strain"],
        },
        "MINORITY_Q101_DK_OR_REF_BRANCH": {
            "count": dk_denom,
            "denominator": unary_q103_denom,
            "q103_cells": dk_cells,
            "mass_q": make_q(dk_denom, unary_q103_denom),
        },
    }

    scope_ref = _sha256_json({"jurisdiction": "BHR", "source_id": "SRC04", "country": 8, "ballot": expected_ballot_id})
    measure_ref = "2de0f868480de8c11c51ca0fc3ce2468670bc006e3030c8f3d638252ecc4bce9"
    risk_set_ref = "85c07e0883f48c4188a1d7ed6bee9aed88afe0bdb58a998ff39e892fc5cb4788"
    support_ref = _sha256_json({"denom": denom, "cells": cells, "negative_partition": negative_partition})
    uncertainty_ref = _sha256_json({"method": "EXACT_FINITE_SAMPLE_RAW_SUPPORT", "denom": denom})
    unsupported_refs = (
        sorted([_sha256_json({"unsupported_code": "97", "meaning": "not clear", "observed_count": 0})])
        if obs_97_total == 0
        else []
    )
    branch_refs = [
        _sha256_json({"branch_id": spec_meta["branch_id"], "cells": cells}),
        _sha256_json({"minority_branches": minority_branches}),
    ]
    deps = [
        validate_dependency({
            "kind": "C11_LOGICAL_RELEASE",
            "ref": rel_hash,
            "version": "SRC04_R157_ROUND3",
            "scope_ref": scope_ref,
            "epoch": g0b_auth["authority_epoch"],
        }),
        validate_dependency({
            "kind": "RECORDED_RESPONSE_PLAN",
            "ref": runtime.plan_sha256,
            "version": "PYAT_UNIVERSAL_EFFECTIVE_OD_PLAN@1",
            "scope_ref": scope_ref,
            "epoch": g0b_auth["authority_epoch"],
        }),
    ]

    n10e_record = validate_n10e({
        "release_ref": rel_hash,
        "query_ref": query_hash,
        "target_ids": list(spec_meta["target_ids"]),
        "conditioner_ids": list(spec_meta["conditioner_ids"]),
        "modifier_ids": list(spec_meta["modifier_ids"]),
        "measure_ref": measure_ref,
        "risk_set_ref": risk_set_ref,
        "joint_ancestry_refs": [SRC04_C8_Q_4WAY_BASIS, SRC04_C8_Q_ECON_JOINT],
        "branch_refs": branch_refs,
        "support_ref": support_ref,
        "unsupported_refs": unsupported_refs,
        "uncertainty_ref": uncertainty_ref,
        "dependencies": deps,
    })
    n10e_ref = wire_store.put("N10E", n10e_record, private_withheld=True)
    wire_store._issued_n10e.add((n10e_ref, recipient_id, consumer_id, use_code, runtime.plan_sha256))

    return N10EServedBundle(
        n10e_ref=n10e_ref,
        n10e_record=n10e_record,
        jurisdiction_iso3="BHR",
        country_code=8,
        ballot_id=spec_meta["ballot_id"],
        branch_id=spec_meta["branch_id"],
        condition_predicate_hash=spec_meta["condition_predicate_hash"],
        denominator_count=denom,
        cell_counts=cells,
        cell_masses_q=cell_masses_q,
        negative_state_counts=negative_partition,
        minority_branches=minority_branches,
        oracle_reconciled=True,
        recipient_id=recipient_id,
        plan_sha256=runtime.plan_sha256,
    )


# ============================================================================
# Step 5.3: C189-Compatible Lazy Axis Owners, F8 Walkback & N10W Conjunction
# ============================================================================
@dataclass(frozen=True)
class AxisOwnerStateSpec:
    axis_id: str
    state: str  # "UNKNOWN" | "EMPTY" | "PRESENT"
    payload: Any = None
    ambiguous: bool = False


class LazyAxisOwnerRegistry:
    """Instrumented owner registry proving unrequested optional axes trigger zero owner reads."""

    def __init__(self, specs: Mapping[str, AxisOwnerStateSpec]) -> None:
        self._specs: dict[str, AxisOwnerStateSpec] = {}
        self.read_counts: dict[str, int] = {}
        self.mandatory_check_count: int = 0
        for ax_id, sp in specs.items():
            require_token(ax_id, "axis_id")
            _require_valid(ax_id in OPTIONAL_C189_LAZY_AXES, f"UNRECOGNIZED_C189_AXIS:{ax_id}")
            scan_prohibited_payload(sp.payload)
            self._specs[ax_id] = sp
            self.read_counts[ax_id] = 0

    def run_mandatory_checks(self, *, subject_ref: str, position_ref: str, grant_ref: str) -> str:
        require_hex64(subject_ref, "subject_ref")
        require_hex64(position_ref, "position_ref")
        require_hex64(grant_ref, "grant_ref")
        self.mandatory_check_count += 1
        return _sha256_json({"mandatory_identity_safety_rights": [subject_ref, position_ref, grant_ref]})

    def resolve_requested_axes(
        self,
        requested_axis_ids: Sequence[str],
    ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        """Fetch ONLY requested axes in exact requested order; reject duplicates or ambiguous bindings."""
        seen: set[str] = set()
        axes_wire: list[dict[str, Any]] = []
        resolved_values: dict[str, Any] = {}

        for ax_id in requested_axis_ids:
            require_token(ax_id, "requested_axis_id")
            _require_valid(ax_id not in seen, f"DUPLICATE_REQUESTED_AXIS:{ax_id}")
            seen.add(ax_id)
            _require_held(ax_id in self._specs, f"MISSING_AXIS_OWNER:{ax_id}")
            self.read_counts[ax_id] = self.read_counts.get(ax_id, 0) + 1
            sp = self._specs[ax_id]
            _require_held(not sp.ambiguous, f"AMBIGUOUS_REQUIRED_AXIS_BINDING:{ax_id}")

            owner_ref = _sha256_json({"axis_owner": ax_id})
            if sp.state == "UNKNOWN":
                ax_rec = validate_axis({
                    "axis_id": ax_id,
                    "state": "UNKNOWN",
                    "owner_ref": owner_ref,
                })
                resolved_values[ax_id] = {"state": "UNKNOWN", "value": None}
            elif sp.state == "EMPTY":
                empty_ref = _sha256_json({"axis_id": ax_id, "empty_set_witness": []})
                ax_rec = validate_axis({
                    "axis_id": ax_id,
                    "state": "EMPTY",
                    "owner_ref": owner_ref,
                    "value_ref": empty_ref,
                })
                resolved_values[ax_id] = {"state": "EMPTY", "value": []}
            else:
                _require_valid(sp.state == "PRESENT" and sp.payload is not None, f"PRESENT_AXIS_REQUIRES_VALUE:{ax_id}")
                val_ref = _sha256_json({"axis_id": ax_id, "value": sp.payload})
                bind_ref = _sha256_json({"axis_id": ax_id, "owner_ref": owner_ref, "value_ref": val_ref})
                ax_rec = validate_axis({
                    "axis_id": ax_id,
                    "state": "PRESENT",
                    "owner_ref": owner_ref,
                    "binding_ref": bind_ref,
                    "value_ref": val_ref,
                })
                resolved_values[ax_id] = {"state": "PRESENT", "value": sp.payload}
            axes_wire.append(ax_rec)

        return axes_wire, resolved_values


def evaluate_f8_walkback_for_n10w(
    *,
    wire_store: TypedWireStore,
    subject_ref: str,
    n10e: N10EServedBundle,
    requested_conditioners: Sequence[str],
    exact_slice_supported: bool = True,
    requested_walkback_to_conditioners: Sequence[str] | None = None,
    walkback_authorized: bool = False,
) -> tuple[str, dict[str, Any], dict[str, Any]]:
    """Run HQ205 + HQ210 F8 applicability & walkback binder and emit Appendix A.2 Walkback record."""
    if requested_walkback_to_conditioners is not None:
        _require_held(
            set(requested_walkback_to_conditioners).issubset(set(requested_conditioners)),
            "F8_WALKBACK_CANNOT_INTRODUCE_UNREQUESTED_CONDITIONER",
        )
        dropped = [c for c in requested_conditioners if c not in set(requested_walkback_to_conditioners)]
        for prot in dropped:
            if prot in PROTECTED_NON_WALKABLE_AXES:
                raise N9N10WHoldError(f"F8_PROTECTED_BOUNDARY_WALKBACK_FORBIDDEN:{prot}")
        if dropped and not walkback_authorized:
            raise N9N10WHoldError("F8_LESSER_GRAIN_WALKBACK_AUTHORIZATION_MISSING")

    def _er(kind: str, tag: str) -> ExactRef:
        h = _sha256_json({"kind": kind, "tag": tag, "n10e": n10e.n10e_ref})
        return ExactRef(kind, f"urn:rawlsing:order5:f8:{tag}:{h[:16]}", h)

    def _ar(tag: str) -> AuthorityRef:
        h = _sha256_json({"auth": tag, "n10e": n10e.n10e_ref})
        return AuthorityRef(f"urn:rawlsing:order5:f8:auth:{tag}", "1.0.0", h)

    src_univ_ref = _er("SOURCE_UNIVERSE", "SRC04_BHR_C8")
    rel_ref = ExactRef("C11LogicalRelease", "SRC04_ARAB_BAROMETER_I_PREPARATION", n10e.n10e_record["release_ref"])
    target_use_ref = _er("TARGET_USE", "ORDER5_N10W_EMPIRICAL_POSSIBILITY")
    pop_ref = _er("POPULATION_SCOPE", "BHR_ADULT_HOUSEHOLD_FRAME")
    geo_ref = _er("GEOGRAPHY_SCOPE", "BHR")
    time_ref = _er("EFFECTIVE_TIME", "2006_2009")
    cand_class_ref = _er("CANDIDATE_CLASS", "SRC04_ARABBAR1_BHR")
    perm_ref = _er("TARGET_USE_PERMISSION", "G0B_ORDER5_LOCAL_SERVE")

    app_req = ServiceApplicabilityRequest(
        service_id="ORDER5_N10W_F8_SCOPE",
        service_authority_ref=_ar("hq205-service"),
        target_use_ref=target_use_ref,
        population_scope_ref=pop_ref,
        geography_scope_ref=geo_ref,
        effective_time_or_interval_ref=time_ref,
        candidate_class_ref=cand_class_ref,
        release_identity_ref=rel_ref,
        target_use_permission_refs=(perm_ref,),
        candidate_source_universe_refs=(src_univ_ref,),
    )
    cand_bind = CandidateClassBinding(
        candidate_class_ref=cand_class_ref,
        candidate_source_universe_refs=(src_univ_ref,),
        binding_authority_ref=_ar("hq205-class-bind"),
        declared_population_scope_ref=pop_ref,
        declared_geography_scope_ref=geo_ref,
    )
    auth_rec = ApplicabilityAuthorityRecord(
        source_universe_ref=src_univ_ref,
        decision="ADMITTED",
        admission_authority_ref=_ar("hq205-admit"),
        basis_refs=(perm_ref,),
        negative_limit_refs=(),
        reason_code=None,
    )
    receipt = resolve_service_source_applicability(app_req, cand_bind, (auth_rec,))

    cond_list = list(requested_conditioners) if requested_conditioners else ["baseline_bhr_frame"]
    c_bindings = tuple(
        ConditionerBinding(
            binding_id=cid,
            subject_fact_ref=_er("SUBJECT_FACT", f"sf-{cid}"),
            empirical_coordinate_ref=_er("EMPIRICAL_COORD", f"ec-{cid}"),
            comparability_authority_ref=_ar(f"comp-{cid}"),
            source_universe_ref=src_univ_ref,
            release_ref=rel_ref,
            effective_time_or_interval={"from": 2006, "to": 2009},
        )
        for cid in cond_list
    )

    proxy_auth = _ar("proxy-walkback-auth")
    wb_steps: tuple[SpecificityWalkbackStep, ...] = ()
    pos_proxy_auths: tuple[AuthorityRef, ...] = ()
    if requested_walkback_to_conditioners is not None and len(requested_walkback_to_conditioners) < len(cond_list):
        wb_steps = (
            SpecificityWalkbackStep(
                step_id="STEP_GOVERNED_COARSEN_1",
                retained_conditioner_ids=tuple(requested_walkback_to_conditioners),
                proxy_authority_ref=proxy_auth,
                source_universe_ref=src_univ_ref,
                release_ref=rel_ref,
                rationale="Authorized same-release coarsening after underpowered fine cell",
            ),
        )
        pos_proxy_auths = (proxy_auth,)

    f8_rule = PositionedSubjectPossibilityModelRule(
        model_authority_ref=_ar("f8-model"),
        walkback_authority_ref=_ar("f8-walkback"),
        source_universe_refs=(src_univ_ref,),
        walkback_steps=wb_steps,
        positive_proxy_authority_refs=pos_proxy_auths,
    )
    bind_req = ServiceApplicabilityF8ScopeBindingRequest(
        binding_request_id="ORDER5_F8_BIND_REQ_1",
        service_request_set_identity=receipt.service_request_set_identity,
        candidate_class_ref=cand_class_ref,
        service_id="ORDER5_N10W_F8_SCOPE",
        target_use_ref=target_use_ref,
        release_identity_ref=rel_ref,
        bound_target_use_permission_refs=(perm_ref,),
        binding_mode=MODE_SINGLE_SOURCE_VALIDATION,
        requested_source_universe_ref=src_univ_ref,
        requested_currentness_claim="CURRENT",
    )
    f8_binding = bind_service_applicability_to_f8_scope(
        request=bind_req,
        receipt=receipt,
        rule=f8_rule,
        currentness_result="CURRENT",
    )

    target_ref = _er("TARGET_QUESTION", "_".join(n10e.n10e_record["target_ids"]))
    f8_query = PositionedSubjectPossibilityQuery(
        query_id=f"F8Q_{n10e.n10e_record['query_ref'][:16]}",
        subject_ref=ExactRef("SUBJECT_LOCUS", f"urn:rawlsing:subject:{subject_ref[:16]}", subject_ref),
        target_ref=target_ref,
        source_universe_ref=src_univ_ref,
        release_ref=rel_ref,
        conditioner_bindings=c_bindings,
        requested_projection={"cells_q": n10e.cell_masses_q},
    )

    ev_slices: list[PossibilitySliceEvidence] = []
    if exact_slice_supported:
        ev_slices.append(
            PossibilitySliceEvidence(
                evidence_ref=_er("F8_SLICE", "exact"),
                source_universe_ref=src_univ_ref,
                release_ref=rel_ref,
                target_ref=target_ref,
                retained_conditioner_ids=tuple(cond_list),
                evidence_state="SUPPORTED",
                geometry={"cell_masses_q": n10e.cell_masses_q},
                raw_support=n10e.denominator_count,
                uncertainty_state="EXACT_FINITE_SAMPLE_SUPPORT",
                provenance_refs=(perm_ref,),
                authority_refs=(_ar("slice-exact"),),
            )
        )
    else:
        ev_slices.append(
            PossibilitySliceEvidence(
                evidence_ref=_er("F8_SLICE", "exact-underpowered"),
                source_universe_ref=src_univ_ref,
                release_ref=rel_ref,
                target_ref=target_ref,
                retained_conditioner_ids=tuple(cond_list),
                evidence_state="UNDERPOWERED",
                geometry=None,
                raw_support=2,
                uncertainty_state="UNDERPOWERED_FINE_STRATUM",
                provenance_refs=(perm_ref,),
                authority_refs=(_ar("slice-exact-underpowered"),),
            )
        )
        if wb_steps:
            ev_slices.append(
                PossibilitySliceEvidence(
                    evidence_ref=_er("F8_SLICE", "coarsened-proxy"),
                    source_universe_ref=src_univ_ref,
                    release_ref=rel_ref,
                    target_ref=target_ref,
                    retained_conditioner_ids=tuple(requested_walkback_to_conditioners or ()),
                    evidence_state="SUPPORTED",
                    geometry={"cell_masses_q": n10e.cell_masses_q},
                    raw_support=n10e.denominator_count,
                    uncertainty_state="BOUNDED_SAME_RELEASE_PROXY",
                    provenance_refs=(perm_ref,),
                    authority_refs=(proxy_auth,),
                )
            )

    f8_res = evaluate_bound_positioned_subject_possibility(
        binding=f8_binding,
        request=bind_req,
        receipt=receipt,
        query=f8_query,
        rule=f8_rule,
        evidence=tuple(ev_slices),
    )

    if not exact_slice_supported and f8_res.result_state != "EXACT_UNRESOLVED_PROXY_AVAILABLE":
        raise N9N10WHoldError(f"F8_EXACT_UNSUPPORTED_AND_NO_GOVERNED_WALKBACK:{f8_res.result_state}")

    req_spec_ref = _sha256_json({"requested_conditioners": cond_list, "query_ref": n10e.n10e_record["query_ref"]})
    if f8_res.result_state == "EXACT_SUPPORTED":
        served_spec_ref = req_spec_ref
        removed_axes: list[str] = []
        sup_before_ref = _sha256_json({"raw_support": n10e.denominator_count})
        sup_after_ref = sup_before_ref
        loss_q = [0, 1]
        auth_hex = f8_rule.model_authority_ref.authority_content_hash
    else:
        assert_proxy = f8_res.proxy
        _require_held(assert_proxy is not None, "F8_PROXY_MISSING")
        sloss = assert_proxy.specificity_loss
        removed_axes = [c for c in cond_list if c in set(sloss.dropped_conditioner_ids)]
        served_conds = [c for c in cond_list if c not in set(removed_axes)]
        served_spec_ref = _sha256_json({"served_conditioners": served_conds, "query_ref": n10e.n10e_record["query_ref"]})
        sup_before_ref = _sha256_json({"raw_support": 2, "state": "UNDERPOWERED"})
        sup_after_ref = _sha256_json({"raw_support": assert_proxy.raw_support, "state": "PROXY_SUPPORTED"})
        loss_q = make_q(int(sloss.loss_fraction.numerator), int(sloss.loss_fraction.denominator))
        auth_hex = assert_proxy.proxy_authority_ref.authority_content_hash

    loss_ref = _sha256_json({"removed_axes": removed_axes, "loss_fraction_q": loss_q, "f8_state": f8_res.result_state})
    wb_rec = validate_walkback({
        "requested_ref": req_spec_ref,
        "served_ref": served_spec_ref,
        "removed_axes": removed_axes,
        "changed_scope_ref": _sha256_json({"jurisdiction": n10e.jurisdiction_iso3, "removed": removed_axes}),
        "support_before_ref": sup_before_ref,
        "support_after_ref": sup_after_ref,
        "loss_ref": loss_ref,
        "authorization_ref": auth_hex,
    })
    wb_ref = wire_store.put("Walkback", wb_rec)
    return wb_ref, wb_rec, {"f8_result_state": f8_res.result_state, "loss_fraction_q": loss_q, "removed_axes": removed_axes}


@dataclass(frozen=True)
class N10WEvaluationBundle:
    decision_ref: str
    decision_record: dict[str, Any]
    request_ref: str
    request_record: dict[str, Any]
    n9_ref: str
    n10e_ref: str
    walkback_ref: str
    walkback_summary: Mapping[str, Any]
    resolved_axes: Mapping[str, Any]
    axis_read_counts: Mapping[str, int]
    selected_option_id: str | None
    admissible_option_ids: tuple[str, ...]
    option_statuses: Mapping[str, str]
    surviving_branches: tuple[str, ...]
    next_discriminating_query: str


def evaluate_n10w_world_conditioned_decision(
    *,
    wire_store: TypedWireStore,
    n9_service: N9WorldService,
    n9_bundle: N9ServedBundle | None,
    n10e_bundle: N10EServedBundle | None,
    subject_ref: str,
    expected_roster_ref: str | None,
    actual_roster_ref: str | None,
    requested_axes: Sequence[str],
    axis_owner_registry: LazyAxisOwnerRegistry,
    consumer_id: str,
    use_code: str,
    plan_sha256: str,
    policy_ref: str,
    authority_epoch: int,
    exact_slice_supported: bool = True,
    requested_walkback_to_conditioners: Sequence[str] | None = None,
    walkback_authorized: bool = False,
) -> N10WEvaluationBundle:
    """Step 5.3: Require BOTH N9 AND N10E, check scope/root/roster/time/rights, lazy axes, F8 walkback, and emit Decision."""
    # 1. Both parents required
    _require_held(n9_bundle is not None, "N10W_MISSING_N9_PARENT")
    _require_held(n10e_bundle is not None, "N10W_MISSING_N10E_PARENT")
    n9_service.assert_n9_active(n9_bundle.n9_ref)

    require_hex64(subject_ref, "subject_ref")
    require_hex64(plan_sha256, "plan_sha256")
    require_hex64(policy_ref, "policy_ref")

    # 2. Roster, actor, jurisdiction, valid-time, and expiry matching
    if expected_roster_ref is not None or actual_roster_ref is not None:
        _require_held(
            expected_roster_ref is not None and expected_roster_ref == actual_roster_ref,
            "N10W_ROSTER_MISMATCH",
        )

    # 2b. Complete cryptographic & structural parent integrity verification on BOTH N9 and N10E (C3-02, B01..B03, B06 + neighbor guards)
    _require_held(n10e_bundle.oracle_reconciled is True, "N10W_UNRECONCILED_N10E_PARENT")
    n9_rec = validate_n9(dict(n9_bundle.n9_record))
    _require_valid(
        compute_record_ref("N9", n9_rec) == n9_bundle.n9_ref,
        "N10W_N9_PARENT_RECORD_HASH_MISMATCH",
    )
    stored_n9 = wire_store.require_typed_ref(n9_bundle.n9_ref, frozenset({"N9"}))
    _require_valid(stored_n9 == n9_rec, "N10W_N9_STORE_RECORD_DRIFT")
    _require_held(
        wire_store is n9_service.wire_store
        and wire_store.has_active_n9(n9_bundle.n9_ref, n9_bundle.recipient_id, consumer_id, use_code, plan_sha256),
        "N10W_N9_PARENT_NOT_ISSUED_FOR_USE",
    )
    _require_held(
        (n9_rec["cut"]["world_root"], n9_rec["cut"]["edition"]) in n9_service.registered_editions,
        "N10W_N9_UNREGISTERED_WORLD_EDITION",
    )
    _require_held(
        isinstance(n9_bundle.position_fact, ObjectivePositionFact)
        and n9_bundle.position_fact.state is PositionResultState.POSITION_FACT_AUTHORIZED
        and n9_bundle.position_fact.fact_ref.content_hash == n9_rec["position_ref"]
        and n9_rec["position_ref"] in n9_service.issued_position_hashes,
        "N10W_N9_POSITION_FACT_MISMATCH",
    )
    # The frozen dataclass can contain mutable material. Re-run the producer's
    # structural and material hash checks on the supplied body at consumption.
    fact = n9_bundle.position_fact
    try:
        ObjectivePositionFact(fact.state, fact.fact_ref, fact.canonical_material)
    except (TypeError, ValueError) as exc:
        raise N9N10WHoldError("N10W_N9_POSITION_BODY_DRIFT") from exc
    expected_n9_rule_refs = _validate_n9_rules_at_cut(
        n9_bundle.active_rules,
        iso3=n9_rec["scope"]["jurisdiction"],
        as_of=n9_rec["cut"]["as_of"],
        known_at=n9_rec["cut"]["known_at"],
    )
    _require_valid(
        expected_n9_rule_refs == n9_rec["rule_refs"],
        "N10W_N9_ACTIVE_RULES_MISMATCH_WITH_IMMUTABLE_RECORD",
    )
    validated_bundle_rights = {
        k: validate_right(dict(v)) for k, v in sorted(n9_bundle.rights_by_object.items())
    }
    _require_valid(
        _sha256_json({"rights": validated_bundle_rights}) in n9_rec["components"],
        "N10W_N9_RIGHTS_MISMATCH_WITH_IMMUTABLE_RECORD",
    )
    _require_valid(
        isinstance(n9_bundle.e117_report, Mapping)
        and n9_bundle.e117_report.get("schema") == "PYAT_E117_SEVEN_DIMENSIONS_REPORT@1"
        and set(n9_bundle.e117_report) == {"schema", "scalar_hegemony_score", "dimensions", "resolved_count", "unresolved_count"}
        and n9_bundle.e117_report["scalar_hegemony_score"] is None
        and isinstance(n9_bundle.e117_report.get("dimensions"), Mapping)
        and set(n9_bundle.e117_report["dimensions"]) == set(E117_SEVEN_DIMENSIONS)
        and is_strict_int(n9_bundle.e117_report.get("resolved_count"))
        and is_strict_int(n9_bundle.e117_report.get("unresolved_count")),
        "N10W_N9_E117_REPORT_MALFORMED",
    )
    e117_dims = n9_bundle.e117_report["dimensions"]
    actual_e117_unres = sum(
        1 for v in e117_dims.values() if isinstance(v, Mapping) and v.get("status") == "UNRESOLVED"
    )
    actual_e117_res = len(e117_dims) - actual_e117_unres
    _require_valid(
        n9_bundle.e117_report["resolved_count"] == actual_e117_res
        and n9_bundle.e117_report["unresolved_count"] == actual_e117_unres,
        "N10W_N9_E117_COUNTS_INCONSISTENT_WITH_DIMENSIONS",
    )
    expected_e117_comp = _sha256_json({
        "e117_dimensions": e117_dims,
        "resolved": n9_bundle.e117_report["resolved_count"],
        "unresolved": n9_bundle.e117_report["unresolved_count"],
    })
    _require_valid(
        expected_e117_comp in n9_rec["components"],
        "N10W_N9_E117_REPORT_MISMATCH_WITH_IMMUTABLE_RECORD",
    )
    _require_valid(
        isinstance(n9_bundle.f7_as_of_resolution, Mapping)
        and _sha256_json({"f7_as_of": dict(n9_bundle.f7_as_of_resolution)}) in n9_rec["components"],
        "N10W_N9_F7_AS_OF_MISMATCH_WITH_IMMUTABLE_RECORD",
    )
    f6_dep_refs = [d["ref"] for d in n9_rec["dependencies"] if d["kind"] == "F6_HETEROGENEOUS_COMPOSITION"]
    if n9_bundle.f6_composition is None:
        _require_valid(
            len(f6_dep_refs) == 0 and len(n9_rec["components"]) == 3,
            "N10W_N9_UNEXPECTED_OMITTED_F6_COMPOSITION",
        )
    else:
        _require_valid(isinstance(n9_bundle.f6_composition, Mapping), "N10W_N9_F6_MAPPING_REQUIRED")
        iso3 = n9_rec["scope"]["jurisdiction"]
        _, f6_inline_sources = _validate_f6_bundle_for_n9(
            {"common_territory_iso3": iso3, "composition": n9_bundle.f6_composition},
            expected_iso3=iso3,
            caller_f6_source_ids=sorted(n9_service.claim_sources.get(n9_bundle.n9_ref, ())),
        )
        withdrawn_f6 = sorted(f6_inline_sources & n9_service.latched_withdrawn_sources)
        _require_held(not withdrawn_f6, f"N10W_N9_F6_SOURCE_WITHDRAWN:{','.join(withdrawn_f6)}")
        bound_f6_sources = sorted(n9_service.claim_sources.get(n9_bundle.n9_ref, frozenset()) | f6_inline_sources)
        expected_f6_dig = _sha256_json({
            "f6_composition": dict(n9_bundle.f6_composition),
            "f6_source_ids": bound_f6_sources,
        })
        _require_valid(
            f6_dep_refs == [expected_f6_dig]
            and expected_f6_dig in n9_rec["components"]
            and len(n9_rec["components"]) == 4,
            "N10W_N9_F6_COMPOSITION_MISMATCH_WITH_IMMUTABLE_RECORD",
        )

    n10e_rec = validate_n10e(dict(n10e_bundle.n10e_record))
    _require_valid(
        compute_record_ref("N10E", n10e_rec) == n10e_bundle.n10e_ref,
        "N10W_N10E_PARENT_RECORD_HASH_MISMATCH",
    )
    stored_n10e = wire_store.require_typed_ref(n10e_bundle.n10e_ref, frozenset({"N10E"}))
    _require_valid(stored_n10e == n10e_rec, "N10W_N10E_STORE_RECORD_DRIFT")

    noncanary_specs = getattr(wire_store, "_admitted_noncanary_n10e_specs", {})
    noncanary_key = (n10e_bundle.n10e_ref, n10e_rec["query_ref"])
    is_noncanary_qualified = noncanary_key in noncanary_specs
    _require_held(
        n10e_rec["query_ref"] in _ADMITTED_SRC04_QUERY_SPECS or is_noncanary_qualified,
        f"N10W_N10E_UNADMITTED_QUERY_REF:{n10e_rec['query_ref']}",
    )
    _require_held(
        (n10e_bundle.n10e_ref, n10e_bundle.recipient_id, consumer_id, use_code, plan_sha256)
        in wire_store._issued_n10e,
        "N10W_N10E_PARENT_NOT_ISSUED_FOR_USE",
    )
    qspec = noncanary_specs[noncanary_key] if is_noncanary_qualified else _ADMITTED_SRC04_QUERY_SPECS[n10e_rec["query_ref"]]
    if is_noncanary_qualified:
        _require_held(n10e_bundle.n10e_ref in wire_store._withheld_private_refs,
                      "N10W_N10E_PRIVATE_WITHHOLDING_REQUIRED")
        _require_held(is_strict_int(n10e_bundle.country_code) and n10e_bundle.country_code == qspec["country_code"]
                      and n10e_bundle.jurisdiction_iso3 == qspec["jurisdiction_iso3"], "N10W_N10E_COUNTRY_MISMATCH")
        _require_held(n9_rec["cut"]["as_of"] == qspec["query_time"] and authority_epoch == qspec["authority_epoch"],
                      "N10W_ADMISSION_CUT_OR_EPOCH_MISMATCH")
    _require_held(n10e_rec["target_ids"] == qspec["target_ids"], "N10W_N10E_ADMITTED_TARGET_IDS_MISMATCH")
    _require_held(n10e_rec["conditioner_ids"] == qspec["conditioner_ids"], "N10W_N10E_ADMITTED_CONDITIONER_IDS_MISMATCH")
    _require_held(n10e_rec["modifier_ids"] == qspec["modifier_ids"], "N10W_N10E_ADMITTED_MODIFIER_IDS_MISMATCH")
    _require_held(n10e_bundle.branch_id == qspec["branch_id"], "N10W_N10E_ADMITTED_BRANCH_MISMATCH")
    _require_held(n10e_bundle.ballot_id == qspec["ballot_id"], "N10W_N10E_ADMITTED_BALLOT_MISMATCH")
    _require_valid(
        n10e_bundle.condition_predicate_hash == qspec["condition_predicate_hash"],
        "N10W_N10E_CONDITION_PREDICATE_MISMATCH",
    )

    expected_branch_ref = _sha256_json({"branch_id": n10e_bundle.branch_id, "cells": dict(n10e_bundle.cell_counts)})
    expected_min_branch_ref = _sha256_json({"minority_branches": dict(n10e_bundle.minority_branches)})
    _require_held(
        len(n10e_rec["branch_refs"]) == 2
        and n10e_rec["branch_refs"][0] == expected_branch_ref
        and n10e_rec["branch_refs"][1] == expected_min_branch_ref,
        "N10W_N10E_BRANCH_INTEGRITY_MISMATCH",
    )
    expected_n10e_scope_ref = (
        qspec["scope_ref"]
        if is_noncanary_qualified
        else _sha256_json({
            "jurisdiction": n10e_bundle.jurisdiction_iso3,
            "source_id": "SRC04",
            "country": n10e_bundle.country_code,
            "ballot": n10e_bundle.ballot_id,
        })
    )
    _require_held(
        all(d["scope_ref"] == expected_n10e_scope_ref for d in n10e_rec["dependencies"]),
        "N10W_N10E_BALLOT_OR_SCOPE_INTEGRITY_MISMATCH",
    )
    _require_valid(
        is_strict_int(n10e_bundle.denominator_count) and n10e_bundle.denominator_count > 0,
        "N10W_N10E_DENOMINATOR_POSITIVE_INT_REQUIRED",
    )
    expected_cell_masses_q = {
        k: make_q(int(v), n10e_bundle.denominator_count) for k, v in sorted(n10e_bundle.cell_counts.items())
    }
    _require_valid(
        dict(n10e_bundle.cell_masses_q) == expected_cell_masses_q,
        "N10W_N10E_CELL_MASSES_MISMATCH_WITH_COUNTS_AND_DENOMINATOR",
    )
    expected_support_ref = _sha256_json({
        "denom": n10e_bundle.denominator_count,
        "cells": dict(n10e_bundle.cell_counts),
        "negative_partition": dict(n10e_bundle.negative_state_counts),
    })
    _require_valid(
        n10e_rec["support_ref"] == expected_support_ref,
        "N10W_N10E_SUPPORT_INTEGRITY_MISMATCH",
    )
    expected_uncertainty_ref = (
        qspec["uncertainty_ref"]
        if is_noncanary_qualified
        else _sha256_json({
            "method": "EXACT_FINITE_SAMPLE_RAW_SUPPORT",
            "denom": n10e_bundle.denominator_count,
        })
    )
    _require_valid(
        n10e_rec["uncertainty_ref"] == expected_uncertainty_ref,
        "N10W_N10E_UNCERTAINTY_REF_INTEGRITY_MISMATCH",
    )

    cut = n9_rec["cut"]
    scope = n9_rec["scope"]

    _require_held(
        scope["jurisdiction"] == n10e_bundle.jurisdiction_iso3,
        f"N10W_INCOMPATIBLE_POPULATION_OR_JURISDICTION:{scope['jurisdiction']}!={n10e_bundle.jurisdiction_iso3}",
    )
    _require_held(
        scope["valid_from"] <= cut["as_of"] <= scope["valid_to"],
        "N10W_AS_OF_OUTSIDE_SCOPE_VALID_INTERVAL",
    )
    for ev in n9_rec["evidence"]:
        _require_held(ev["expiry"] >= cut["as_of"], "N10W_STALE_EXPIRED_N9_FACT")
        _require_allowed(ev["use_code"] == use_code, "N10W_EVIDENCE_USE_CODE_MISMATCH")
        _require_allowed(ev["consumer_id"] == consumer_id, "N10W_EVIDENCE_CONSUMER_MISMATCH")

    # 2c. Live G0b authority re-verification across BOTH parents, plan, consumer, grant_ref, and epoch (C3-01)
    _require_allowed(
        is_strict_int(authority_epoch) and authority_epoch == n9_service.g0b_registry.current_epoch,
        "G0B_STALE_OR_MISMATCHED_AUTHORITY_EPOCH",
    )
    for dep in (*n9_rec["dependencies"], *n10e_rec["dependencies"]):
        _require_allowed(dep["epoch"] == authority_epoch, "N10W_PARENT_EPOCH_STALE")
        if dep["kind"] == "RECORDED_RESPONSE_PLAN":
            _require_allowed(dep["ref"] == plan_sha256, "N10W_N10E_PLAN_DIGEST_MISMATCH")
        if dep["kind"] == "C11_LOGICAL_RELEASE":
            _require_valid(dep["ref"] == n10e_rec["release_ref"], "N10W_N10E_RELEASE_DEPENDENCY_MISMATCH")

    if n9_bundle.plan_sha256:
        _require_allowed(n9_bundle.plan_sha256 == plan_sha256, "N10W_N9_PLAN_DIGEST_MISMATCH")
    if n10e_bundle.plan_sha256:
        _require_allowed(n10e_bundle.plan_sha256 == plan_sha256, "N10W_N10E_BUNDLE_PLAN_MISMATCH")
    if n9_bundle.recipient_id and n10e_bundle.recipient_id:
        _require_allowed(n9_bundle.recipient_id == n10e_bundle.recipient_id, "N10W_PARENT_RECIPIENT_MISMATCH")
    live_recipient = n9_bundle.recipient_id or n10e_bundle.recipient_id
    _require_allowed(bool(live_recipient), "N10W_MISSING_PARENT_RECIPIENT_IDENTITY")

    for ev in n9_rec["evidence"]:
        _require_allowed(
            any(
                rec.grant_ref == ev["grant_ref"] and rec.recipient_id == live_recipient
                for rec in n9_service.g0b_registry.records
            ),
            "N10W_RECIPIENT_MISMATCH_WITH_RECORDED_EVIDENCE_GRANT",
        )

    for parent_data_ref in (cut["world_root"], n10e_rec["release_ref"]):
        n9_service.g0b_registry.validate_use(
            recipient_id=live_recipient,
            consumer_id=consumer_id,
            operation=use_code,
            data_ref=parent_data_ref,
            query_time=cut["as_of"],
            expected_plan_sha256=plan_sha256,
            requested_epoch=authority_epoch,
        )

    # 3. Mandatory checks + lazy optional C189 axis reads
    grant_ref = n9_rec["evidence"][0]["grant_ref"]
    axis_owner_registry.run_mandatory_checks(
        subject_ref=subject_ref,
        position_ref=n9_rec["position_ref"],
        grant_ref=grant_ref,
    )
    axes_wire, resolved_axes = axis_owner_registry.resolve_requested_axes(requested_axes)
    axes_ref = _sha256_json(axes_wire)

    request_record = validate_request({
        "subject_ref": subject_ref,
        "position_ref": n9_rec["position_ref"],
        "cut": cut,
        "scope": scope,
        "axes": axes_wire,
        "use_code": use_code,
        "consumer_id": consumer_id,
        "query_ref": n10e_rec["query_ref"],
        "plan_sha256": plan_sha256,
        "policy_ref": policy_ref,
    })
    request_ref = wire_store.put("Request", request_record, private_withheld=True)

    # 4. F8 applicability & walkback loss
    req_conds = list(n10e_rec["conditioner_ids"]) if n10e_rec["conditioner_ids"] else ["bhr_country8_frame"]
    wb_ref, _, wb_summary = evaluate_f8_walkback_for_n10w(
        wire_store=wire_store,
        subject_ref=subject_ref,
        n10e=n10e_bundle,
        requested_conditioners=req_conds,
        exact_slice_supported=exact_slice_supported,
        requested_walkback_to_conditioners=requested_walkback_to_conditioners,
        walkback_authorized=walkback_authorized,
    )

    # 5. Derive multi-option statuses jointly from N9 (rules, rights, lazy axes) AND N10E (empirical support/branches)
    prohibited_by_rule = {
        r.target_option_id for r in n9_bundle.active_rules
        if r.effect_kind == "PROHIBIT_OPTION" and r.modality == "ACTUAL_ENFORCEMENT"
    }
    inhibited_by_rule = {
        r.target_option_id for r in n9_bundle.active_rules
        if r.effect_kind == "INHIBIT_OPTION" and r.modality != "FORMAL_RULE"
    }
    facilitated_by_rule = {
        r.target_option_id for r in n9_bundle.active_rules
        if r.effect_kind == "FACILITATE_OPTION" and r.modality != "FORMAL_RULE"
    }

    rights = n9_bundle.rights_by_object
    credit_right_use = rights.get("credit_line", {}).get("use", "UNKNOWN")
    clinic_right_use = rights.get("public_clinic", {}).get("use", "UNKNOWN")
    reserve_right_use = rights.get("household_reserve", {}).get("use", "UNKNOWN")

    # Lazy axis effects when requested & PRESENT/EMPTY/UNKNOWN
    burden_q = [2, 1]
    if "burden_time" in resolved_axes and resolved_axes["burden_time"]["state"] == "PRESENT":
        burden_q = require_canonical_q(list(resolved_axes["burden_time"]["value"]), "burden_time")
    stock_state = resolved_axes.get("stock", {}).get("state", "UNREQUESTED")
    stock_q = (
        require_canonical_q(list(resolved_axes["stock"]["value"]), "stock")
        if stock_state == "PRESENT" else [1, 1]
    )
    cuts_state = resolved_axes.get("route_cuts", {}).get("state", "UNREQUESTED")
    tenure_val = resolved_axes.get("relation_tenure", {}).get("value")
    bearer_val = resolved_axes.get("bearer", {}).get("value")
    lineage_val = resolved_axes.get("lineage", {}).get("value")

    # Empirical N10E signals
    is_dk_branch = n10e_bundle.branch_id == "BRANCH_Q101_DK_OR_REF_98_99"
    denom = n10e_bundle.denominator_count
    # Good family share in current slice
    good_fam_n = (
        int(n10e_bundle.cell_counts.get("1", 0))
        + int(n10e_bundle.cell_counts.get("2", 0))
        + sum(v for k, v in n10e_bundle.cell_counts.items() if "|" in k and k.split("|")[1] in ("1", "2"))
    )
    good_fam_share_q = make_q(good_fam_n, denom)

    # Option 1: FORMAL_CREDIT_BUFFER_CHANNEL (C3-17 uniform rule-effect precedence)
    if "OPT_FORMAL_CREDIT_BUFFER" in prohibited_by_rule or credit_right_use == "DENIED":
        opt_credit_status = "PROHIBITED"
    elif credit_right_use == "UNKNOWN" or cuts_state == "UNKNOWN":
        # Missing evidence / unknown right NEVER becomes PROHIBITED
        opt_credit_status = "UNRESOLVED"
    elif "OPT_FORMAL_CREDIT_BUFFER" in inhibited_by_rule or cuts_state == "PRESENT":
        opt_credit_status = "INHIBITED"
    elif "OPT_FORMAL_CREDIT_BUFFER" in facilitated_by_rule and q_compare(good_fam_share_q, [1, 2]) >= 0:
        opt_credit_status = "FACILITATED"
    else:
        opt_credit_status = "COSTLY"

    # Option 2: HOUSEHOLD_RESERVE_SELF_ABSORPTION
    if "OPT_HOUSEHOLD_RESERVE_ABSORPTION" in prohibited_by_rule or reserve_right_use == "DENIED":
        opt_reserve_status = "PROHIBITED"
    elif reserve_right_use == "UNKNOWN" or stock_state == "UNKNOWN":
        opt_reserve_status = "UNRESOLVED"
    elif stock_state == "EMPTY":
        opt_reserve_status = "CONTRADICTED"
    elif "OPT_HOUSEHOLD_RESERVE_ABSORPTION" in inhibited_by_rule or is_dk_branch or denom < 25:
        # Explicit inhibition rule or thin N10E minority slice yields INHIBITED
        opt_reserve_status = "INHIBITED"
    elif q_compare(burden_q, [4, 1]) >= 0 or tenure_val == "PRECARIOUS_SHORT_TERM" or bearer_val == "SINGLE_UNRELIEVED_EARNER":
        opt_reserve_status = "COSTLY"
    elif q_compare(stock_q, [1, 1]) >= 0 and q_compare(good_fam_share_q, [3, 5]) >= 0:
        opt_reserve_status = "FEASIBLE"
    else:
        opt_reserve_status = "COSTLY"

    # Option 3: PUBLIC_CLINIC_AND_SUBSIDY_RELIEF
    if "OPT_PUBLIC_CLINIC_RELIEF" in prohibited_by_rule or clinic_right_use == "DENIED":
        opt_clinic_status = "PROHIBITED"
    elif clinic_right_use == "UNKNOWN":
        opt_clinic_status = "UNRESOLVED"
    elif "OPT_PUBLIC_CLINIC_RELIEF" in inhibited_by_rule or lineage_val == "RETRENCHED_SUBSIDY_LINEAGE":
        opt_clinic_status = "INHIBITED"
    elif "OPT_PUBLIC_CLINIC_RELIEF" in facilitated_by_rule:
        opt_clinic_status = "FACILITATED"
    else:
        opt_clinic_status = "FEASIBLE"

    option_map = [
        ("OPT_FORMAL_CREDIT_BUFFER", opt_credit_status),
        ("OPT_HOUSEHOLD_RESERVE_ABSORPTION", opt_reserve_status),
        ("OPT_PUBLIC_CLINIC_RELIEF", opt_clinic_status),
    ]

    cond_base_ref = n9_rec["rule_refs"][0]
    conflict_ref = _sha256_json({"minority_contradictions": n10e_bundle.minority_branches})
    change_ref = n9_rec["changer_ref"]
    primary_branch_ref = n10e_rec["branch_refs"][0]

    alternatives_wire: list[dict[str, Any]] = []
    option_statuses: dict[str, str] = {}
    for opt_id, st in option_map:
        _require_valid(st in VALID_ALTERNATIVE_STATUSES, f"INVALID_OPTION_STATUS:{st}")
        option_statuses[opt_id] = st
        alt_rec = validate_alternative({
            "option_id": opt_id,
            "status": st,
            "condition_refs": sorted({cond_base_ref, _sha256_json({"opt": opt_id, "axes": resolved_axes})}),
            "conflict_refs": [conflict_ref],
            "change_refs": [change_ref],
            "branch_ref": primary_branch_ref,
            "axes_ref": axes_ref,
            "walkback_ref": wb_ref,
        })
        alternatives_wire.append(alt_rec)

    # Priority preference among admissible options without scalar scoring
    admissible_ids = tuple(
        opt_id for opt_id, st in option_map if st in ADMISSIBLE_PRACTICAL_STATUSES
    )
    selected_option_id: str | None = None
    for preferred_status in ("FACILITATED", "FEASIBLE", "COSTLY"):
        matches = [opt_id for opt_id, st in option_map if st == preferred_status]
        if matches:
            selected_option_id = matches[0]
            break

    surviving_branches = (
        n10e_bundle.branch_id,
        "CONTRADICTORY_GOOD_NATION_BAD_FAMILY",
        "DIVERGENT_BAD_NATION_GOOD_FAMILY",
        "MINORITY_Q101_DK_OR_REF_BRANCH",
    )

    # Step 5.4: Make the next discriminating query depend on the actual N9 + N10E result!
    if is_dk_branch:
        next_query = "DISCRIMINATE_Q101_DK_REFUSAL_VIA_Q2133_CLINIC_EXPOSURE_AND_HOUSEHOLD_STOCK"
    elif opt_credit_status == "PROHIBITED" and selected_option_id == "OPT_HOUSEHOLD_RESERVE_ABSORPTION":
        next_query = "DISCRIMINATE_RESERVE_DEPLETION_HORIZON_VIA_Q102_3_5YR_EXPECTATION_X_BURDEN_TIME"
    elif opt_credit_status == "UNRESOLVED":
        next_query = "ACQUIRE_ACTUAL_ENFORCEMENT_EVIDENCE_FOR_FORMAL_CREDIT_CHANNEL"
    elif selected_option_id is None:
        next_query = "INSPECT_EMERGENCY_NON_CREDIT_TRANSFER_OR_SUBSIDY_ELIGIBILITY_UNDER_FULL_PROHIBITION"
    else:
        next_query = "CROSS_CLASSIFY_Q101_X_Q103_AGAINST_Q2133_NEARBY_CLINIC_ACCESS_DIFFICULTY"

    scope_ref = compute_record_ref("Scope", scope)
    reader_summary = {
        "selected_option_id": selected_option_id,
        "admissible_option_ids": list(admissible_ids),
        "option_statuses": option_statuses,
        "surviving_branches": list(surviving_branches),
        "next_discriminating_query": next_query,
    }
    selected_reader_ref = _sha256_json(reader_summary)
    residual_refs = sorted([
        _sha256_json({"negative_states": n10e_bundle.negative_state_counts}),
        _sha256_json({"e117_unresolved_countercomplexes": n9_bundle.e117_report["unresolved_count"]}),
    ])
    decision_deps = [
        validate_dependency({
            "kind": "N9_WORLD_PREMISE",
            "ref": n9_bundle.n9_ref,
            "version": "v1",
            "scope_ref": scope_ref,
            "epoch": authority_epoch,
        }),
        validate_dependency({
            "kind": "N10E_EMPIRICAL_SLICE",
            "ref": n10e_bundle.n10e_ref,
            "version": "v1",
            "scope_ref": scope_ref,
            "epoch": authority_epoch,
        }),
    ]
    decision_record = validate_decision({
        "request_ref": request_ref,
        "n9_ref": n9_bundle.n9_ref,
        "n10e_ref": n10e_bundle.n10e_ref,
        "alternatives": alternatives_wire,
        "residual_refs": residual_refs,
        "dependencies": decision_deps,
        "selected_reader_ref": selected_reader_ref,
    })
    # Decision and its full ancestry remain private to PYAT (`private_withheld=True`)
    decision_ref = wire_store.put("Decision", decision_record, private_withheld=True)

    return N10WEvaluationBundle(
        decision_ref=decision_ref,
        decision_record=decision_record,
        request_ref=request_ref,
        request_record=request_record,
        n9_ref=n9_bundle.n9_ref,
        n10e_ref=n10e_bundle.n10e_ref,
        walkback_ref=wb_ref,
        walkback_summary=wb_summary,
        resolved_axes=resolved_axes,
        axis_read_counts=dict(axis_owner_registry.read_counts),
        selected_option_id=selected_option_id,
        admissible_option_ids=admissible_ids,
        option_statuses=option_statuses,
        surviving_branches=surviving_branches,
        next_discriminating_query=next_query,
    )


# ============================================================================
# Step 5.4 & 5.5: Persistent Versioned Decision Store, Cold Subprocess Reopen & Counterfactuals
# ============================================================================
def verify_operative_reader_difference(before: Mapping[str, Any], after: Mapping[str, Any]) -> dict[str, Any]:
    """Require an actual operative change (selected option, available set, statuses, branches, or next query)."""
    changed_fields: list[str] = []
    for key in (
        "selected_option_id",
        "admissible_option_ids",
        "option_statuses",
        "surviving_branches",
        "next_discriminating_query",
    ):
        if before.get(key) != after.get(key):
            changed_fields.append(key)
    _require_valid(
        len(changed_fields) > 0,
        "COSMETIC_DIGEST_OR_NARRATION_CHANGE_WITHOUT_OPERATIVE_READER_DIFFERENCE",
    )
    return {
        "operative_difference_verified": True,
        "changed_operative_fields": changed_fields,
    }


def verify_operative_reader_equivalence(left: Mapping[str, Any], right: Mapping[str, Any]) -> bool:
    for key in (
        "selected_option_id",
        "admissible_option_ids",
        "option_statuses",
        "surviving_branches",
        "next_discriminating_query",
    ):
        _require_valid(left.get(key) == right.get(key), f"EXPECTED_EQUIVALENT_READER_FIELD_DRIFTED:{key}")
    return True


_STORE_MAX_BYTES = 8 * 1024 * 1024
_store_writes = ContextVar("pyat_store_writes", default=None)


def _read_store_bytes(path: Path) -> bytes:
    """Reject aliases and unbounded or non-regular inputs before parsing."""
    path = _check_no_symlink_chain(path)
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(fd)
            _require_held(stat.S_ISREG(info.st_mode) and info.st_size <= _STORE_MAX_BYTES,
                          "STORE_FILE_TYPE_OR_SIZE_INVALID")
            raw = stream.read(_STORE_MAX_BYTES + 1)
            _require_held(len(raw) == info.st_size, "STORE_FILE_CHANGED_DURING_READ")
            return raw
    except OSError as exc:
        raise N9N10WHoldError("STORE_FILE_UNAVAILABLE:" + path.name) from exc


def _atomic_write(path: Path, raw: bytes) -> None:
    path = _check_no_symlink_chain(path)
    _require_valid(len(raw) <= _STORE_MAX_BYTES, "STORE_FILE_SIZE_LIMIT")
    active = _store_writes.get()
    if active is not None:
        root, undo = active
        _require_valid(root in path.parents, "STORE_PUBLISH_OUTSIDE_ROOT")
        if path not in undo:
            undo[path] = _read_store_bytes(path) if path.exists() else None
    _replace_store_bytes(path, raw)


def _replace_store_bytes(path: Path, raw: bytes) -> None:
    """Publish complete bytes, even if another reader or process opens this file."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".pending-")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


@contextmanager
def _store_transaction(store):
    """One writer per store. Restore prior bytes if any later publication fails."""
    root = _check_no_symlink_chain(store.store_dir)
    active = _store_writes.get()
    if active is not None:
        _require_valid(active[0] == root, "CROSS_STORE_TRANSACTION")
        yield
        return
    lock_path = _check_no_symlink_chain(root, ".decision-store.lock")
    with os.fdopen(os.open(lock_path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600), "a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        undo = {}
        token = _store_writes.set((root, undo))
        try:
            yield
        except BaseException:
            for path, old in reversed(tuple(undo.items())):
                if old is None:
                    path.unlink(missing_ok=True)
                elif not path.is_file() or _read_store_bytes(path) != old:
                    _replace_store_bytes(path, old)
            if undo:
                store._warm_cache.clear()
            raise
        finally:
            _store_writes.reset(token)


def _store_lock(method: Callable) -> Callable:
    @wraps(method)
    def locked(self, *args, **kwargs):
        with _store_transaction(getattr(self, "decision_store", self)):
            return method(self, *args, **kwargs)
    return locked


def _offer_closure(offer: dict[str, Any], request: Mapping[str, Any],
                   decision: Mapping[str, Any], store: TypedWireStore) -> tuple[set[str], dict[str, str]]:
    """Include typed inline records and every resolvable link, including the public Walkback."""
    _require_held(
        offer_matches_request(offer, request),
        "OFFER_REQUEST_SCOPE_OR_CUT_MISMATCH",
    )
    if offer["kind"] == "PUBLIC_ALTERNATIVE":
        payload = offer["payload"]
        _require_held(
            any(alt["option_id"] == payload["option_id"] and alt["status"] == payload["status"]
                for alt in decision["alternatives"]),
            "OFFER_ALTERNATIVE_NOT_SUPPORTED_BY_DECISION",
        )
    # Use exactly the same typed traversal as live public reads. Keep every
    # inline digest in the invalidation set, even without a standalone CAS file.
    refs, linked = store.public_record_closure("Offer", offer)
    return refs, linked


class VersionedPYATDecisionStore:
    """Disk-backed CAS + dependency-tracked warm/cold cache for PYAT Order 5 Decisions and public Offers."""

    def __init__(self, store_dir: str | Path) -> None:
        self.store_dir = _check_no_symlink_chain(Path(store_dir))
        self.cas_dir = _check_no_symlink_chain(self.store_dir, "cas")
        self.decisions_dir = _check_no_symlink_chain(self.store_dir, "decisions")
        self.unrelated_dir = _check_no_symlink_chain(self.store_dir, "unrelated")
        self.issuances_dir = _check_no_symlink_chain(self.store_dir, "issuances")
        for target in (self.cas_dir, self.decisions_dir, self.unrelated_dir, self.issuances_dir):
            _require_held(not target.exists() or target.is_dir(), "STORE_DIRECTORY_REQUIRED")
        for target in (self.cas_dir, self.decisions_dir, self.unrelated_dir, self.issuances_dir):
            target.mkdir(parents=True, exist_ok=True)
        self._warm_cache: dict[str, bytes] = {}
        self._invalidated_refs: set[str] = self._load_invalidated_set()

    def _invalidated_path(self) -> Path:
        return _check_no_symlink_chain(self.store_dir, "invalidated_refs.json")

    def _dep_graph_path(self) -> Path:
        return _check_no_symlink_chain(self.store_dir, "dependency_graph.json")

    def _g0b_path(self) -> Path:
        return _check_no_symlink_chain(self.store_dir, "g0b_registry.json")

    def _load_invalidated_set(self) -> set[str]:
        p = self._invalidated_path()
        if not p.is_file():
            return set()
        data = _safe_parse_store_json(p, "INVALIDATED_REFS")
        _require_valid(type(data) is list and all(is_hex64(k) for k in data)
                       and len(set(data)) == len(data), "INVALIDATED_REFS_SCHEMA")
        return set(data)

    def _save_invalidated_set(self) -> None:
        _atomic_write(self._invalidated_path(), canonical_wire_bytes(sorted(self._invalidated_refs)))

    def _load_dep_graph(self) -> dict[str, list[str]]:
        p = self._dep_graph_path()
        if not p.is_file():
            return {}
        data = _safe_parse_store_json(p, "DEPENDENCY_GRAPH")
        _require_valid(type(data) is dict and all(
            is_hex64(k) and type(v) is list and all(is_hex64(r) for r in v)
            for k, v in data.items()), "DEPENDENCY_GRAPH_SCHEMA")
        return data

    def _save_dep_graph(self, graph: Mapping[str, Sequence[str]]) -> None:
        clean = {k: sorted(set(v)) for k, v in sorted(graph.items())}
        _atomic_write(self._dep_graph_path(), canonical_wire_bytes(clean))

    @_store_lock
    def save_g0b_registry(self, registry: G0bAuthorityRegistry) -> None:
        self._publish_registry(registry)

    def _publish_registry(self, registry: G0bAuthorityRegistry) -> None:
        if self._g0b_path().is_file():
            old = self.load_g0b_registry()
            _require_allowed(
                registry.extends(old),
                "STALE_AUTHORITY_REGISTRY_WOULD_DROP_REVOCATION_OR_RECORD",
            )
        _atomic_write(self._g0b_path(), canonical_wire_bytes(registry.to_json_dict()))

    def load_g0b_registry(self) -> G0bAuthorityRegistry:
        doc = _safe_parse_store_json(self._g0b_path(), "G0B_REGISTRY")
        _require_valid(type(doc) is dict and all(type(doc.get(k)) is list for k in
            ("records", "trusted_issuers", "revoked_data_refs")), "G0B_REGISTRY_SCHEMA")
        try:
            registry = G0bAuthorityRegistry.from_json_dict(doc)
            _require_valid(registry.to_json_dict() == doc and
                           all(is_hex64(v) for v in registry.revoked_data_refs), "G0B_REGISTRY_PARITY")
            return registry
        except (KeyError, TypeError, AttributeError) as exc:
            raise N9N10WValidationError("G0B_INVALID_RECORD") from exc

    @staticmethod
    def _n9_constituent_refs(n9_obj: Mapping[str, Any]) -> set[str]:
        return _collect_all_hex64_refs(n9_obj) | {
            compute_record_ref("Cut", n9_obj["cut"]),
            compute_record_ref("Scope", n9_obj["scope"]),
            *(compute_record_ref("Evidence", ev) for ev in n9_obj["evidence"]),
            *(compute_record_ref("Dependency", dep) for dep in n9_obj["dependencies"]),
        }

    @staticmethod
    def _n10e_constituent_refs(n10e_obj: Mapping[str, Any]) -> set[str]:
        return _collect_all_hex64_refs(n10e_obj) | {
            *(compute_record_ref("Dependency", dep) for dep in n10e_obj["dependencies"]),
        }

    @staticmethod
    def _req_constituent_refs(req_obj: Mapping[str, Any]) -> set[str]:
        return _collect_all_hex64_refs(req_obj) | {
            compute_record_ref("Cut", req_obj["cut"]),
            compute_record_ref("Scope", req_obj["scope"]),
            *(compute_record_ref("Axis", ax) for ax in req_obj["axes"]),
        }

    @staticmethod
    def _dec_constituent_refs(dec_obj: Mapping[str, Any]) -> set[str]:
        return _collect_all_hex64_refs(dec_obj) | {
            *(compute_record_ref("Alternative", alt) for alt in dec_obj["alternatives"]),
            *(compute_record_ref("Dependency", dep) for dep in dec_obj["dependencies"]),
        }

    @_store_lock
    def persist_evaluation(
        self,
        *,
        version_label: str,
        bundle: N10WEvaluationBundle,
        wire_store: TypedWireStore,
        g0b_registry: G0bAuthorityRegistry,
        recipient_id: str,
        data_refs_to_recheck: Sequence[str],
        public_offer: Mapping[str, Any] | None = None,
        custodian_authorized: bool = False,
        request_nonce: str | None = None,
    ) -> dict[str, Any]:
        _store_token(version_label, "version_label")
        if request_nonce is not None:
            require_token(request_nonce, "request_nonce")
            used_path = _check_no_symlink_chain(self.store_dir, "consumed_join_receipts.json")
            used = _safe_parse_store_json(used_path, "JOIN_RECEIPTS") if used_path.exists() else {}
            _require_valid(type(used) is dict and all(is_hex64(k) and is_hex64(v)
                                                     for k, v in used.items()), "JOIN_RECEIPTS_SCHEMA")
            nonce_ref = _sha256_json({"nonce": request_nonce})
            _require_held(nonce_ref not in used, "N10W_REPLAYED_JOIN_RECEIPT_NONCE_BLOCKED")
            used[nonce_ref] = bundle.decision_ref
        require_token(recipient_id, "recipient_id")
        self._invalidated_refs = self._load_invalidated_set()

        # C3-21: Immutable version_label binding (never silently rebind an existing version_label to a different decision_ref)
        version_path = _check_no_symlink_chain(self.decisions_dir, f"by_version__{version_label}.json")
        if version_path.is_file():
            existing_ver = parse_canonical_wire_bytes(_read_store_bytes(version_path))
            _require_valid(
                existing_ver.get("decision_ref") == bundle.decision_ref,
                f"IMMUTABLE_VERSION_LABEL_REBIND_FORBIDDEN:{version_label}",
            )

        dec_obj = validate_decision(dict(bundle.decision_record))
        _require_valid(
            compute_record_ref("Decision", dec_obj) == bundle.decision_ref,
            "PERSIST_DECISION_CONTENT_HASH_MISMATCH",
        )
        _require_valid(
            (bundle.n9_ref, bundle.n10e_ref, bundle.request_ref)
            == (dec_obj["n9_ref"], dec_obj["n10e_ref"], dec_obj["request_ref"]),
            "PERSIST_DECISION_PARENT_REF_MISMATCH",
        )
        _require_valid(
            wire_store.require_typed_ref(bundle.decision_ref, frozenset({"Decision"})) == dec_obj,
            "PERSIST_DECISION_STORE_DRIFT",
        )
        n9_obj = wire_store.require_typed_ref(bundle.n9_ref, frozenset({"N9"}))
        n10e_obj = wire_store.require_typed_ref(bundle.n10e_ref, frozenset({"N10E"}))
        req_obj = wire_store.require_typed_ref(bundle.request_ref, frozenset({"Request"}))

        _require_valid(
            req_obj == bundle.request_record and req_obj["scope"] == n9_obj["scope"]
            and req_obj["cut"] == n9_obj["cut"] and req_obj["query_ref"] == n10e_obj["query_ref"],
            "PERSIST_REQUEST_PARENT_DRIFT",
        )
        _require_held(
            wire_store.has_active_n9(
                bundle.n9_ref, recipient_id, req_obj["consumer_id"], req_obj["use_code"], req_obj["plan_sha256"]
            ),
            "PERSIST_UNISSUED_N9_PARENT",
        )
        _require_held(
            (bundle.n10e_ref, recipient_id, req_obj["consumer_id"], req_obj["use_code"], req_obj["plan_sha256"])
            in wire_store._issued_n10e,
            "PERSIST_UNISSUED_N10E_PARENT",
        )
        required_wb_refs = sorted({bundle.walkback_ref, *(a["walkback_ref"] for a in dec_obj["alternatives"])})
        _require_valid(
            len(required_wb_refs) > 0 and all(a["walkback_ref"] == bundle.walkback_ref for a in dec_obj["alternatives"]),
            "PERSIST_DECISION_WALKBACK_REF_MISMATCH",
        )
        wb_objs: dict[str, dict[str, Any]] = {
            wb_ref: wire_store.require_typed_ref(wb_ref, frozenset({"Walkback"}))
            for wb_ref in required_wb_refs
        }

        # C3-09: Derive complete mandatory parent data_refs from N9 and N10E and reject partial declarations
        mandatory_data_refs = {n9_obj["cut"]["world_root"], n10e_obj["release_ref"]}
        declared_data_refs = {require_hex64(x, "data_ref_to_recheck") for x in data_refs_to_recheck}
        _require_valid(
            mandatory_data_refs.issubset(declared_data_refs),
            "INCOMPLETE_DATA_REFS_TO_RECHECK_MISSING_MANDATORY_PARENT",
        )
        complete_data_refs = sorted(declared_data_refs | mandatory_data_refs)

        v_off: dict[str, Any] | None = None
        offer_ref: str | None = None
        _require_valid(is_strict_bool(custodian_authorized), "CUSTODIAN_AUTHORIZED_BOOL_REQUIRED")
        if public_offer is not None:
            v_off = validate_offer(dict(public_offer), store=wire_store, custodian_authorized=custodian_authorized)
            offer_ref = compute_record_ref("Offer", v_off)

        n9_constituents = self._n9_constituent_refs(n9_obj)
        n10e_constituents = self._n10e_constituent_refs(n10e_obj)
        req_constituents = self._req_constituent_refs(req_obj)
        dec_constituents = self._dec_constituent_refs(dec_obj)
        wb_constituents_by_ref = {wb_ref: _collect_all_hex64_refs(wbo) for wb_ref, wbo in wb_objs.items()}
        off_constituents, linked = (
            _offer_closure(v_off, req_obj, dec_obj, wire_store) if v_off is not None else (set(), {})
        )

        full_closure = (
            {bundle.decision_ref, bundle.n9_ref, bundle.n10e_ref, bundle.request_ref, *wb_objs.keys(), *complete_data_refs}
            | n9_constituents
            | n10e_constituents
            | req_constituents
            | dec_constituents
            | set().union(*wb_constituents_by_ref.values())
            | (off_constituents | {offer_ref} if offer_ref is not None else set())
        )
        # B11: Refuse persisting or warming any evaluation whose constituent or parent ref was already invalidated!
        pre_invalidated = sorted(full_closure & self._invalidated_refs)
        if pre_invalidated:
            raise N9N10WHoldError(f"CANNOT_PERSIST_DECISION_WITH_INVALIDATED_DEPENDENCY:{pre_invalidated[0]}")

        reader_outcome = {
            "selected_option_id": bundle.selected_option_id,
            "admissible_option_ids": list(bundle.admissible_option_ids),
            "option_statuses": dict(bundle.option_statuses),
            "surviving_branches": list(bundle.surviving_branches),
            "next_discriminating_query": bundle.next_discriminating_query,
        }
        _require_valid(
            _sha256_json(reader_outcome) == dec_obj["selected_reader_ref"],
            "PERSIST_READER_OUTCOME_MISMATCH_WITH_SELECTED_READER_REF",
        )

        envelope = {
            "schema": "PYAT_PERSISTED_DECISION_ENVELOPE@v1",
            "version_label": version_label,
            "decision_ref": bundle.decision_ref,
            "request_ref": bundle.request_ref,
            "n9_ref": bundle.n9_ref,
            "n10e_ref": bundle.n10e_ref,
            "walkback_ref": bundle.walkback_ref,
            "offer_ref": offer_ref,
            "recipient_id": recipient_id,
            "consumer_id": req_obj["consumer_id"],
            "use_code": req_obj["use_code"],
            "plan_sha256": req_obj["plan_sha256"],
            "as_of": req_obj["cut"]["as_of"],
            "known_at": req_obj["cut"]["known_at"],
            "authority_epoch": dec_obj["dependencies"][0]["epoch"],
            "data_refs_to_recheck": complete_data_refs,
            "reader_outcome": reader_outcome,
        }
        raw_env = canonical_wire_bytes(envelope)
        decision_path = _check_no_symlink_chain(self.decisions_dir, f"{bundle.decision_ref}.json")
        binding_path = _check_no_symlink_chain(self.issuances_dir, f"{bundle.decision_ref}.json")
        bind = {"envelope_sha256": _sha256_bytes(raw_env), "offer_links": linked}
        guard = wire_store._world_read_guards.get(bundle.n9_ref)
        if guard is not None:
            bind["world_hash"] = guard()
        binding = canonical_wire_bytes(bind)
        # A decision has one immutable issuance. Repeating it is idempotent,
        # but neither a version alias nor a second writer may weaken its obligations.
        if any(p.exists() for p in (decision_path, version_path, binding_path)):
            _require_valid(
                all(p.is_file() and _read_store_bytes(p) == raw_env for p in (version_path, decision_path))
                and binding_path.is_file() and _read_store_bytes(binding_path) == binding,
                "IMMUTABLE_ISSUANCE_REBIND_FORBIDDEN",
            )
        for dref in complete_data_refs:
            g0b_registry.validate_use(
                recipient_id=recipient_id, consumer_id=req_obj["consumer_id"], operation=req_obj["use_code"],
                data_ref=dref, query_time=req_obj["cut"]["as_of"],
                expected_plan_sha256=req_obj["plan_sha256"], requested_epoch=envelope["authority_epoch"],
            )
        # Verify the source bytes before publishing any side effects.
        # Only verified decision bodies and reachable public links belong to this save.
        # The decision itself is private. Do not export unrelated private or public records.
        required_refs = {
            bundle.decision_ref, bundle.n9_ref, bundle.n10e_ref, bundle.request_ref,
            *wb_objs, *linked,
        }
        _require_held(required_refs <= wire_store._records.keys(), "PERSIST_CAS_CLOSURE_INCOMPLETE")
        records = {ref: wire_store._records[ref] for ref in sorted(required_refs)}
        if v_off is not None:
            records[offer_ref] = ("Offer", canonical_wire_bytes(v_off))
        pending = []
        for ref_hex, (rtype, raw_bytes) in records.items():
            path = _check_no_symlink_chain(self.cas_dir, f"{rtype}__{ref_hex}.json")
            _require_valid(
                compute_record_ref(rtype, parse_canonical_wire_bytes(raw_bytes)) == ref_hex,
                "PERSIST_CAS_SOURCE_HASH_DRIFT",
            )
            if path.exists():
                _require_valid(_read_store_bytes(path) == raw_bytes, "PERSIST_EXISTING_CAS_DRIFT")
            else:
                pending.append((path, raw_bytes))
        self._publish_registry(g0b_registry)
        for path, raw_bytes in pending:
            _atomic_write(path, raw_bytes)

        # C3-12 & B08: Register complete directed upstream -> parent -> decision -> offer closure in dependency_graph.json
        graph = self._load_dep_graph()
        for n9_up in sorted(n9_constituents - {bundle.n9_ref}):
            graph.setdefault(n9_up, []).append(bundle.n9_ref)
        for n10e_up in sorted(n10e_constituents - {bundle.n10e_ref}):
            graph.setdefault(n10e_up, []).append(bundle.n10e_ref)
        for req_up in sorted(req_constituents - {bundle.request_ref}):
            graph.setdefault(req_up, []).append(bundle.request_ref)
        for wb_ref, wb_ups in sorted(wb_constituents_by_ref.items()):
            for wb_up in sorted(wb_ups - {wb_ref}):
                graph.setdefault(wb_up, []).append(wb_ref)
        direct_decision_ups = (
            {bundle.n9_ref, bundle.n10e_ref, bundle.request_ref, *wb_objs.keys(), *complete_data_refs}
            | dec_constituents
        ) - {bundle.decision_ref}
        for dec_up in sorted(direct_decision_ups):
            graph.setdefault(dec_up, []).append(bundle.decision_ref)
        if offer_ref is not None:
            graph.setdefault(bundle.decision_ref, []).append(offer_ref)
            for off_up in sorted(off_constituents - {offer_ref}):
                graph.setdefault(off_up, []).append(offer_ref)
        self._save_dep_graph(graph)
        if request_nonce is not None:
            _atomic_write(used_path, canonical_wire_bytes(used))
        _atomic_write(binding_path, binding)
        _atomic_write(version_path, raw_env)
        _atomic_write(decision_path, raw_env)

        # C3-11: Store immutable canonical bytes in _warm_cache and return fresh deserialized dict
        self._warm_cache[bundle.decision_ref] = raw_env
        return parse_canonical_wire_bytes(raw_env)

    def write_unrelated_record(self, record_id: str, payload: Mapping[str, Any]) -> str:
        _store_token(record_id, "record_id")
        scan_prohibited_payload(payload)
        raw = canonical_wire_bytes(dict(payload))
        _check_no_symlink_chain(self.unrelated_dir, f"{record_id}.json").write_bytes(raw)
        return _sha256_bytes(raw)

    @_store_lock
    def invalidate_dependency_and_descendants(self, root_ref: str) -> dict[str, Any]:
        """Invalidate all and ONLY transitive descendants of root_ref across warm and persisted caches."""
        require_hex64(root_ref, "root_ref")
        graph = self._load_dep_graph()
        visited: set[str] = set()
        queue = [root_ref]
        while queue:
            cur = queue.pop(0)
            if cur in visited:
                continue
            visited.add(cur)
            for child in graph.get(cur, ()):
                if child not in visited:
                    queue.append(child)

        self._invalidated_refs = self._load_invalidated_set() | visited
        self._save_invalidated_set()
        for inv in visited:
            self._warm_cache.pop(inv, None)

        all_persisted = [
            p.stem for p in self.decisions_dir.glob("*.json")
            if not p.name.startswith("by_version__")
        ]
        unaffected = sorted(d for d in all_persisted if d not in self._invalidated_refs)
        return {
            "root_invalidated": root_ref,
            "transitive_invalidated_refs": sorted(visited),
            "unaffected_persisted_decisions": unaffected,
        }

    @_store_lock
    def read_decision(
        self,
        decision_ref: str,
        *,
        g0b_registry: G0bAuthorityRegistry | None = None,
        expected_plan_sha256: str | None = None,
        prefer_warm_cache: bool = True,
        custodian_authorized: bool = False,
    ) -> dict[str, Any]:
        """Re-validate G0b, plan_sha256, epoch, and transitive dependency validity on BOTH warm and cold reads."""
        require_hex64(decision_ref, "decision_ref")
        self._invalidated_refs = self._load_invalidated_set()
        _require_held(
            decision_ref not in self._invalidated_refs,
            f"DECISION_TRANSITIVELY_INVALIDATED:{decision_ref}",
        )

        saved_registry = self.load_g0b_registry()
        reg = saved_registry if g0b_registry is None else g0b_registry
        _require_allowed(
            reg.extends(saved_registry),
            "STALE_READER_REGISTRY_WOULD_DROP_REVOCATION_OR_RECORD",
        )
        _require_valid(is_strict_bool(prefer_warm_cache) and is_strict_bool(custodian_authorized),
                       "STRICT_BOOL_FLAGS_REQUIRED")
        if prefer_warm_cache and decision_ref in self._warm_cache:
            env = parse_canonical_wire_bytes(self._warm_cache[decision_ref])
            source = "WARM_CACHE"
        else:
            p = _check_no_symlink_chain(self.decisions_dir, f"{decision_ref}.json")
            _require_held(p.is_file(), f"PERSISTED_DECISION_NOT_FOUND:{decision_ref}")
            env = parse_canonical_wire_bytes(_read_store_bytes(p))
            source = "COLD_DISK"

        # Verify immutable CAS decision & parent bodies + closed 17-key envelope equality BEFORE returning (C3-09..12, B08..B11)
        _expected_env_keys = frozenset({
            "schema", "version_label", "decision_ref", "request_ref", "n9_ref", "n10e_ref",
            "walkback_ref", "offer_ref", "recipient_id", "consumer_id", "use_code",
            "plan_sha256", "as_of", "known_at", "authority_epoch", "data_refs_to_recheck",
            "reader_outcome",
        })
        _require_valid(
            type(env) is dict
            and env.get("schema") == "PYAT_PERSISTED_DECISION_ENVELOPE@v1"
            and set(env.keys()) == _expected_env_keys,
            "ENVELOPE_SCHEMA_OR_REQUIRED_KEYS_TAMPERED",
        )
        require_token(env["version_label"], "Envelope.version_label")
        require_token(env["recipient_id"], "Envelope.recipient_id")
        _store_token(env["version_label"], "version_label")
        _require_valid(all(is_strict_int(env[k]) for k in ("authority_epoch", "as_of", "known_at")),
                       "DECISION_ENVELOPE_CLOCK_TYPE")
        ver_idx_p = _check_no_symlink_chain(self.decisions_dir, f"by_version__{env['version_label']}.json")
        _require_valid(
            ver_idx_p.is_file()
            and _read_store_bytes(ver_idx_p) == canonical_wire_bytes(env),
            "ENVELOPE_VERSION_LABEL_UNBOUND_OR_TAMPERED",
        )

        binding_path = _check_no_symlink_chain(self.issuances_dir, f"{decision_ref}.json")
        _require_held(binding_path.is_file(), "ISSUANCE_MISSING_REPLAY_FROM_VERIFIED_PARENTS")
        binding = parse_canonical_wire_bytes(_read_store_bytes(binding_path))
        _require_valid(
            type(binding) is dict and set(binding) in ({"envelope_sha256", "offer_links"},
                                                        {"envelope_sha256", "offer_links", "world_hash"})
            and binding["envelope_sha256"] == _sha256_bytes(canonical_wire_bytes(env))
            and type(binding["offer_links"]) is dict,
            "PERSISTED_ISSUANCE_MISMATCH",
        )
        if "world_hash" in binding or _check_no_symlink_chain(
                self.store_dir, "general_n9_worlds", env["n9_ref"] + ".json").exists():
            require_hex64(binding.get("world_hash"), "world_hash")
            _check_general_world(self, env["n9_ref"], expected_hash=binding["world_hash"])
        cas_dec_p = _check_no_symlink_chain(self.cas_dir, f"Decision__{decision_ref}.json")
        _require_held(cas_dec_p.is_file(), "CAS_DECISION_BODY_MISSING")
        dec_obj = validate_decision(parse_canonical_wire_bytes(_read_store_bytes(cas_dec_p)))
        recomputed_ref = compute_record_ref("Decision", dec_obj)
        _require_valid(recomputed_ref == decision_ref, "CAS_DECISION_CONTENT_HASH_DRIFT")

        _require_valid(env["decision_ref"] == decision_ref, "ENVELOPE_DECISION_REF_TAMPERED")
        _require_valid(env["request_ref"] == dec_obj["request_ref"], "ENVELOPE_REQUEST_REF_TAMPERED")
        _require_valid(env["n9_ref"] == dec_obj["n9_ref"], "ENVELOPE_N9_REF_TAMPERED")
        _require_valid(env["n10e_ref"] == dec_obj["n10e_ref"], "ENVELOPE_N10E_REF_TAMPERED")
        _require_valid(
            _sha256_json(env["reader_outcome"]) == dec_obj["selected_reader_ref"],
            "ENVELOPE_READER_OUTCOME_TAMPERED_MISMATCH_WITH_SELECTED_READER_REF",
        )
        alt_status_map = {a["option_id"]: a["status"] for a in dec_obj["alternatives"]}
        _require_valid(
            env["reader_outcome"].get("option_statuses") == alt_status_map,
            "ENVELOPE_OPTION_STATUSES_MISMATCH_WITH_IMMUTABLE_ALTERNATIVES",
        )

        cas_n9_p = _check_no_symlink_chain(self.cas_dir, f"N9__{dec_obj['n9_ref']}.json")
        cas_n10e_p = _check_no_symlink_chain(self.cas_dir, f"N10E__{dec_obj['n10e_ref']}.json")
        cas_req_p = _check_no_symlink_chain(self.cas_dir, f"Request__{dec_obj['request_ref']}.json")
        _require_held(cas_n9_p.is_file() and cas_n10e_p.is_file() and cas_req_p.is_file(), "CAS_PARENT_BODY_MISSING")
        n9_obj = validate_n9(parse_canonical_wire_bytes(_read_store_bytes(cas_n9_p)))
        n10e_obj = validate_n10e(parse_canonical_wire_bytes(_read_store_bytes(cas_n10e_p)))
        req_obj = validate_request(parse_canonical_wire_bytes(_read_store_bytes(cas_req_p)))
        _require_valid(compute_record_ref("N9", n9_obj) == dec_obj["n9_ref"], "CAS_N9_CONTENT_HASH_DRIFT")
        _require_valid(compute_record_ref("N10E", n10e_obj) == dec_obj["n10e_ref"], "CAS_N10E_CONTENT_HASH_DRIFT")
        _require_valid(compute_record_ref("Request", req_obj) == dec_obj["request_ref"], "CAS_REQUEST_CONTENT_HASH_DRIFT")

        # B10: Unconditionally validate every Walkback required by immutable CAS Decision.alternatives!
        required_wb_refs = sorted({a["walkback_ref"] for a in dec_obj["alternatives"]})
        _require_valid(len(required_wb_refs) > 0, "DECISION_ALTERNATIVES_MISSING_WALKBACK_REF")
        wb_objs: dict[str, dict[str, Any]] = {}
        for req_wb_ref in required_wb_refs:
            cas_wb_p = _check_no_symlink_chain(self.cas_dir, f"Walkback__{req_wb_ref}.json")
            _require_held(cas_wb_p.is_file(), "CAS_WALKBACK_BODY_MISSING")
            wb_obj = validate_walkback(parse_canonical_wire_bytes(_read_store_bytes(cas_wb_p)))
            _require_valid(compute_record_ref("Walkback", wb_obj) == req_wb_ref, "CAS_WALKBACK_CONTENT_HASH_DRIFT")
            wb_objs[req_wb_ref] = wb_obj
        _require_valid(
            is_hex64(env["walkback_ref"])
            and all(a["walkback_ref"] == env["walkback_ref"] for a in dec_obj["alternatives"]),
            "ENVELOPE_WALKBACK_REF_MISSING_OR_TAMPERED",
        )

        off_constituents: set[str] = set()
        verified_links: dict[str, str] = {}
        if env["offer_ref"] is not None:
            off_ref = require_hex64(env["offer_ref"], "Envelope.offer_ref")
            cas_off_p = _check_no_symlink_chain(self.cas_dir, f"Offer__{off_ref}.json")
            _require_held(cas_off_p.is_file(), "CAS_OFFER_BODY_MISSING")
            public_store = TypedWireStore()
            # An omitted link must not make a private ancestor appear public.
            public_store._withheld_private_refs.update(
                {decision_ref, dec_obj["request_ref"], dec_obj["n10e_ref"]}
            )
            for digest, kind in binding["offer_links"].items():
                require_hex64(digest, "Offer.link")
                _require_valid(type(kind) is str and kind.isidentifier(), "CAS_OFFER_LINK_KIND")
                _require_held(kind not in PRIVATE_WIRE_RECORD_TYPES, "CAS_OFFER_PRIVATE_RECORD_LINK")
                path = _check_no_symlink_chain(self.cas_dir, f"{kind}__{digest}.json")
                _require_held(path.is_file(), "CAS_OFFER_LINK_MISSING")
                raw = _read_store_bytes(path)
                body = parse_canonical_wire_bytes(raw)
                _require_valid(compute_record_ref(kind, body) == digest, "CAS_OFFER_LINK_DRIFT")
                public_store._records[digest] = (kind, raw)
            # Resolve the complete public graph before validating any individual link.
            # The order of the persisted digest map conveys no dependency order.
            try:
                for kind, raw in public_store._records.values():
                    validate_wire_record(kind, parse_canonical_wire_bytes(raw), store=public_store)
                _require_valid(is_strict_bool(custodian_authorized), "CUSTODIAN_AUTHORIZED_BOOL_REQUIRED")
                off_obj = validate_offer(parse_canonical_wire_bytes(_read_store_bytes(cas_off_p)), store=public_store, custodian_authorized=custodian_authorized)
            except (WireValidationError, WireHoldError) as exc:
                raise N9N10WHoldError(f"CAS_PUBLIC_OFFER_INVALID:{exc}") from exc
            off_constituents, verified_links = _offer_closure(off_obj, req_obj, dec_obj, public_store)
            _require_valid(compute_record_ref("Offer", off_obj) == off_ref, "CAS_OFFER_CONTENT_HASH_DRIFT")
            # A sibling decision can share this CAS. Reject a private digest even
            # when it was stripped out of the supplied public link map.
            _require_held(
                not any(_check_no_symlink_chain(self.cas_dir, f"{kind}__{ref}.json").is_file()
                        for ref in off_constituents for kind in PRIVATE_WIRE_RECORD_TYPES),
                "CAS_OFFER_PRIVATE_ANCESTOR",
            )
            off_constituents.add(off_ref)
        _require_valid(verified_links == binding["offer_links"], "CAS_OFFER_LINK_SET_DRIFT")

        # B09: Enforce exact Envelope <-> CAS Request / N9 / N10E / Decision / Evidence grant metadata consistency!
        _require_valid(
            env["consumer_id"] == req_obj["consumer_id"]
            and all(ev["consumer_id"] == req_obj["consumer_id"] for ev in n9_obj["evidence"]),
            "ENVELOPE_CONSUMER_ID_MISMATCH_WITH_IMMUTABLE_REQUEST",
        )
        _require_valid(
            env["use_code"] == req_obj["use_code"]
            and all(ev["use_code"] == req_obj["use_code"] for ev in n9_obj["evidence"]),
            "ENVELOPE_USE_CODE_MISMATCH_WITH_IMMUTABLE_REQUEST",
        )
        _require_valid(
            env["as_of"] == req_obj["cut"]["as_of"] and env["as_of"] == n9_obj["cut"]["as_of"],
            "ENVELOPE_AS_OF_MISMATCH_WITH_IMMUTABLE_REQUEST_CUT",
        )
        _require_valid(
            env["known_at"] == req_obj["cut"]["known_at"] and env["known_at"] == n9_obj["cut"]["known_at"],
            "ENVELOPE_KNOWN_AT_MISMATCH_WITH_IMMUTABLE_REQUEST_CUT",
        )
        expected_epoch = dec_obj["dependencies"][0]["epoch"]
        _require_valid(
            env["authority_epoch"] == expected_epoch
            and all(
                d["epoch"] == expected_epoch
                for d in (*dec_obj["dependencies"], *n9_obj["dependencies"], *n10e_obj["dependencies"])
            ),
            "ENVELOPE_AUTHORITY_EPOCH_MISMATCH_WITH_IMMUTABLE_DEPENDENCIES",
        )
        _require_allowed(
            all(
                any(rec.grant_ref == ev["grant_ref"] and rec.recipient_id == env["recipient_id"] for rec in reg.records)
                for ev in n9_obj["evidence"]
            ),
            "ENVELOPE_RECIPIENT_ID_MISMATCH_WITH_RECORDED_EVIDENCE_GRANT",
        )
        _require_valid(
            type(env["data_refs_to_recheck"]) is list
            and all(is_hex64(x) for x in env["data_refs_to_recheck"])
            and {n9_obj["cut"]["world_root"], n10e_obj["release_ref"]}.issubset(set(env["data_refs_to_recheck"])),
            "ENVELOPE_DATA_REFS_TO_RECHECK_TAMPERED",
        )

        plan_to_check = expected_plan_sha256 if expected_plan_sha256 is not None else req_obj["plan_sha256"]
        _require_allowed(
            plan_to_check == env["plan_sha256"] and plan_to_check == req_obj["plan_sha256"],
            "PERSISTED_DECISION_PLAN_DIGEST_MISMATCH",
        )

        mandatory_recheck_refs = sorted(
            set(env["data_refs_to_recheck"]) | {n9_obj["cut"]["world_root"], n10e_obj["release_ref"]}
        )

        # B08 & B11: Verify complete constituent & parent ref closure against invalidated_refs!
        full_read_closure = (
            {decision_ref, dec_obj["n9_ref"], dec_obj["n10e_ref"], dec_obj["request_ref"], *wb_objs.keys(), *mandatory_recheck_refs}
            | self._n9_constituent_refs(n9_obj)
            | self._n10e_constituent_refs(n10e_obj)
            | self._req_constituent_refs(req_obj)
            | self._dec_constituent_refs(dec_obj)
            | set().union(*(_collect_all_hex64_refs(wbo) for wbo in wb_objs.values()))
            | off_constituents
        )
        hit_invalidated = sorted(full_read_closure & self._invalidated_refs)
        if hit_invalidated:
            raise N9N10WHoldError(f"ANCESTOR_DEPENDENCY_INVALIDATED:{hit_invalidated[0]}")
        for dref in mandatory_recheck_refs:
            reg.validate_use(
                recipient_id=env["recipient_id"],
                consumer_id=req_obj["consumer_id"],
                operation=req_obj["use_code"],
                data_ref=dref,
                query_time=req_obj["cut"]["as_of"],
                expected_plan_sha256=plan_to_check,
                requested_epoch=env["authority_epoch"],
            )

        return {
            "read_source": source,
            "decision_ref": decision_ref,
            "decision_canonical_sha256": _sha256_bytes(canonical_wire_bytes(dec_obj)),
            "envelope": env,
        }



    @_store_lock
    def persist_f6_custody_receipt(
        self,
        *,
        custody_receipt: Any,
        qualified_composition: Any,
        trusted_issuers: Sequence[str],
        current_epoch: int,
        expected_cut_id: str,
        active_grant_refs: Sequence[str],
    ) -> dict[str, Any]:
        """Persist F6 reuse-without-regeneration custody receipt & CAS body with shared-store withdrawal guards (T45)."""
        from PYAT_F6_CROSS_SOURCE_COMPOSITION import (
            F6CompositionError,
            F6ContentAddressedCustodyReceipt,
            F6QualifiedIndependentCompositionReceipt,
            verify_f6_reuse_custody_receipt,
        )

        _require_valid(
            type(custody_receipt) is F6ContentAddressedCustodyReceipt
            and type(qualified_composition) is F6QualifiedIndependentCompositionReceipt,
            "F6_PERSIST_TYPED_RECEIPTS_REQUIRED",
        )
        self._invalidated_refs = self._load_invalidated_set()
        f6_dir = _check_no_symlink_chain(self.store_dir, "f6_custody")
        _require_valid(not f6_dir.is_symlink(), "F6_SYMLINK_FORBIDDEN:f6_custody")
        f6_dir.mkdir(parents=True, exist_ok=True)
        withdrawn_path = f6_dir.joinpath("withdrawn_sources.json")
        _require_valid(not withdrawn_path.is_symlink(), "F6_SYMLINK_FORBIDDEN:withdrawn_sources")
        if withdrawn_path.is_file():
            try:
                raw_w = json.loads(withdrawn_path.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError, OSError):
                _require_held(False, "F6_CORRUPT_WITHDRAWN_SOURCES_JSON")
            _require_held(isinstance(raw_w, list), "F6_CORRUPT_WITHDRAWN_SOURCES_TYPE")
            withdrawn = sorted(set(raw_w))
        else:
            withdrawn = []

        try:
            verified = verify_f6_reuse_custody_receipt(
                receipt_payload_json=custody_receipt.payload_json,
                expected_receipt_hash=custody_receipt.content_hash,
                composition_body_json=qualified_composition.payload_json,
                trusted_issuers=trusted_issuers,
                minimum_active_epoch=current_epoch,
                expected_cut_id=expected_cut_id,
                active_grant_refs=active_grant_refs,
                withdrawn_source_ids=withdrawn,
            )
        except F6CompositionError as exc:
            _require_held(False, f"F6_PERSIST_VERIFICATION_BLOCKED:{exc}")

        _require_held(
            custody_receipt.content_hash not in self._invalidated_refs
            and qualified_composition.content_hash not in self._invalidated_refs,
            "F6_PERSIST_RECEIPT_ALREADY_INVALIDATED",
        )

        # Validate immediately for N9 world reader before committing to store
        n9_checked, n9_sources = _validate_f6_bundle_for_n9(
            verified["composition_bundle"],
            expected_iso3=verified["common_territory_iso3"],
            caller_f6_source_ids=verified["parent_source_ids"],
        )

        _atomic_write(
            f6_dir.joinpath(f"receipt__{custody_receipt.content_hash}.json"),
            custody_receipt.payload_json.encode("utf-8"),
        )
        _atomic_write(
            _check_no_symlink_chain(self.cas_dir, f"f6_comp__{qualified_composition.content_hash}.json"),
            qualified_composition.payload_json.encode("utf-8"),
        )
        meta_doc = {
            "receipt_hash": custody_receipt.content_hash,
            "qualified_composition_hash": qualified_composition.content_hash,
            "lineage_digest": verified["lineage_digest"],
            "parent_source_ids": sorted(n9_sources),
            "active_grant_refs": sorted({str(x).strip() for x in active_grant_refs if str(x).strip()}),
            "common_territory_iso3": verified["common_territory_iso3"],
            "n9_validated_joint_bounds": n9_checked["identification_bounds"]["whole_target_A_AND_B_including_uncovered_mass"],
        }
        _atomic_write(
            f6_dir.joinpath(f"meta__{custody_receipt.content_hash}.json"),
            canonical_wire_bytes(meta_doc),
        )
        return meta_doc

    @_store_lock
    def revoke_f6_parent_source(self, source_id: str) -> dict[str, Any]:
        """Revoke an F6 parent source across all services sharing this VersionedPYATDecisionStore (T45)."""
        sid = require_token(source_id, "f6_source_id")
        self._invalidated_refs = self._load_invalidated_set()
        f6_dir = _check_no_symlink_chain(self.store_dir, "f6_custody")
        _require_valid(not f6_dir.is_symlink(), "F6_SYMLINK_FORBIDDEN:f6_custody")
        f6_dir.mkdir(parents=True, exist_ok=True)
        withdrawn_path = f6_dir.joinpath("withdrawn_sources.json")
        _require_valid(not withdrawn_path.is_symlink(), "F6_SYMLINK_FORBIDDEN:withdrawn_sources")
        if withdrawn_path.is_file():
            try:
                raw_cur = json.loads(withdrawn_path.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError, OSError):
                _require_held(False, "F6_CORRUPT_WITHDRAWN_SOURCES_JSON")
            _require_held(isinstance(raw_cur, list), "F6_CORRUPT_WITHDRAWN_SOURCES_TYPE")
            current = set(raw_cur)
        else:
            current = set()
        current.add(sid)
        _atomic_write(withdrawn_path, canonical_wire_bytes(sorted(current)))

        invalidated_receipts: list[str] = []
        for mp in sorted(f6_dir.glob("meta__*.json")):
            _require_valid(not mp.is_symlink(), f"F6_SYMLINK_FORBIDDEN:{mp.name}")
            try:
                mdoc = json.loads(mp.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError, OSError):
                _require_held(False, f"F6_CORRUPT_META_JSON:{mp.name}")
            _require_held(isinstance(mdoc, dict), f"F6_CORRUPT_META_TYPE:{mp.name}")
            if sid in mdoc.get("parent_source_ids", []):
                r_hash = mdoc["receipt_hash"]
                c_hash = mdoc["qualified_composition_hash"]
                self._invalidated_refs.add(r_hash)
                self._invalidated_refs.add(c_hash)
                invalidated_receipts.append(r_hash)
        self._save_invalidated_set()
        return {
            "revoked_source_id": sid,
            "withdrawn_sources": sorted(current),
            "invalidated_f6_receipt_hashes": sorted(set(invalidated_receipts)),
        }

    @_store_lock
    def reopen_f6_custody_for_n9_reader(
        self,
        *,
        receipt_hash: str,
        trusted_issuers: Sequence[str],
        minimum_active_epoch: int,
        expected_cut_id: str,
        active_grant_refs: Sequence[str] | None = None,
    ) -> dict[str, Any]:
        """Reopen content-addressed F6 custody receipt without regeneration and project to N9 world reader (T45)."""
        from PYAT_F6_CROSS_SOURCE_COMPOSITION import (
            F6CompositionError,
            verify_f6_reuse_custody_receipt,
        )

        r_hex = require_hex64(receipt_hash, "receipt_hash")
        self._invalidated_refs = self._load_invalidated_set()
        _require_held(r_hex not in self._invalidated_refs, f"F6_REOPEN_BLOCKED_INVALIDATED_RECEIPT:{r_hex}")

        f6_dir = _check_no_symlink_chain(self.store_dir, "f6_custody")
        _require_valid(not f6_dir.is_symlink(), "F6_SYMLINK_FORBIDDEN:f6_custody")
        r_path = f6_dir.joinpath(f"receipt__{r_hex}.json")
        m_path = f6_dir.joinpath(f"meta__{r_hex}.json")
        _require_valid(not r_path.is_symlink(), "F6_SYMLINK_FORBIDDEN:receipt")
        _require_valid(not m_path.is_symlink(), "F6_SYMLINK_FORBIDDEN:meta")
        _require_held(r_path.is_file() and m_path.is_file(), f"F6_REOPEN_MISSING_RECEIPT:{r_hex}")

        try:
            receipt_json = r_path.read_text(encoding="utf-8")
            r_doc = json.loads(receipt_json)
        except (UnicodeDecodeError, json.JSONDecodeError, OSError):
            _require_held(False, f"F6_REOPEN_CORRUPT_RECEIPT_JSON:{r_hex}")
        _require_held(isinstance(r_doc, dict), f"F6_REOPEN_CORRUPT_RECEIPT_TYPE:{r_hex}")
        try:
            comp_hex = require_hex64(r_doc.get("qualified_composition_hash", ""), "qualified_composition_hash")
        except Exception:
            _require_held(False, f"F6_REOPEN_CORRUPT_COMPOSITION_HASH:{r_hex}")
        _require_held(comp_hex not in self._invalidated_refs, f"F6_REOPEN_BLOCKED_INVALIDATED_COMPOSITION:{comp_hex}")

        c_path = _check_no_symlink_chain(self.cas_dir, f"f6_comp__{comp_hex}.json")
        _require_valid(not c_path.is_symlink(), "F6_SYMLINK_FORBIDDEN:f6_comp")
        if c_path.is_file():
            try:
                comp_json = c_path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                _require_held(False, f"F6_REOPEN_CORRUPT_COMPOSITION_JSON:{comp_hex}")
        else:
            comp_json = None

        withdrawn_path = f6_dir.joinpath("withdrawn_sources.json")
        _require_valid(not withdrawn_path.is_symlink(), "F6_SYMLINK_FORBIDDEN:withdrawn_sources")
        if withdrawn_path.is_file():
            try:
                raw_w = json.loads(withdrawn_path.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError, OSError):
                _require_held(False, "F6_REOPEN_CORRUPT_WITHDRAWN_SOURCES_JSON")
            _require_held(isinstance(raw_w, list), "F6_REOPEN_CORRUPT_WITHDRAWN_SOURCES_TYPE")
            withdrawn = sorted(set(raw_w))
        else:
            withdrawn = []
        try:
            m_doc = json.loads(m_path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError, OSError):
            _require_held(False, f"F6_REOPEN_CORRUPT_META_JSON:{r_hex}")
        _require_held(isinstance(m_doc, dict), f"F6_REOPEN_CORRUPT_META_TYPE:{r_hex}")
        grants_to_check = list(active_grant_refs) if active_grant_refs is not None else list(m_doc.get("active_grant_refs", []))

        try:
            verified = verify_f6_reuse_custody_receipt(
                receipt_payload_json=receipt_json,
                expected_receipt_hash=r_hex,
                composition_body_json=comp_json,
                trusted_issuers=trusted_issuers,
                minimum_active_epoch=minimum_active_epoch,
                expected_cut_id=expected_cut_id,
                active_grant_refs=grants_to_check,
                withdrawn_source_ids=withdrawn,
            )
        except F6CompositionError as exc:
            _require_held(False, f"F6_REOPEN_VERIFICATION_BLOCKED:{exc}")

        n9_checked, n9_sources = _validate_f6_bundle_for_n9(
            verified["composition_bundle"],
            expected_iso3=verified["common_territory_iso3"],
            caller_f6_source_ids=verified["parent_source_ids"],
        )
        return {
            "mode": "REUSE_WITHOUT_REGENERATION_VERIFIED",
            "receipt_hash": r_hex,
            "qualified_composition_hash": comp_hex,
            "lineage_digest": verified["lineage_digest"],
            "common_territory_iso3": verified["common_territory_iso3"],
            "parent_source_ids": sorted(n9_sources),
            "numeric_frechet_bounds": verified["numeric_frechet_bounds"],
            "n9_world_reader_whole_target_ab_bounds": n9_checked["identification_bounds"]["whole_target_A_AND_B_including_uncovered_mass"],
            "uncovered_target_mass": verified["uncovered_target_mass"],
        }

def cold_reopen_decision_in_subprocess(
    *,
    store_dir: str | Path,
    decision_ref: str,
    expected_plan_sha256: str | None = None,
) -> dict[str, Any]:
    """Step 5.5: Reopen a persisted PYAT decision in a brand-new `python3 -B [-O]` OS process."""
    py_flags = ["-B"] + (["-O"] if sys.flags.optimize else [])
    cmd = [
        sys.executable,
        *py_flags,
        str(Path(__file__).resolve()),
        "cold-reopen",
        "--store-dir",
        str(Path(store_dir).resolve()),
        "--decision-ref",
        decision_ref,
    ]
    if expected_plan_sha256 is not None:
        cmd.extend(["--expected-plan-sha256", expected_plan_sha256])

    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(
        cmd,
        cwd=str(Path(__file__).resolve().parent),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return {
            "returncode": proc.returncode,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
        }
    out = json.loads(proc.stdout)
    out["returncode"] = 0
    return out


def mint_d05_non_event_currentness_receipt(
    *,
    decision_ref: str,
    world_root_hex: str,
    as_of_year: int,
    check_time_year: int,
    state: str = "CURRENT",
) -> ObjectiveNonEventCurrentnessReceipt:
    """Seal an explicit D05 ObjectiveNonEventCurrentnessReceipt (`seal_receipt`) for Step 5.5."""
    require_hex64(decision_ref, "decision_ref")
    require_hex64(world_root_hex, "world_root_hex")
    _require_valid(as_of_year <= check_time_year, "NON_EVENT_CHECK_TIME_BEFORE_AS_OF")

    def _m4r(kind: str, tag: str) -> M4ExactRef:
        h = _sha256_json({"kind": kind, "tag": tag, "decision": decision_ref, "t": [as_of_year, check_time_year]})
        return M4ExactRef(kind, f"urn:rawlsing:order5:d05:{tag}:{h[:16]}", h)

    auth_h = _sha256_json({"d05_authority": "ORDER5_NON_EVENT_CURRENTNESS", "world_root": world_root_hex})
    draft = ObjectiveNonEventCurrentnessReceipt(
        receipt_id="DRAFT",
        receipt_hash="0" * 64,
        schema=D05_NON_EVENT_RECEIPT_SCHEMA,
        compatibility_contract_ref=D05_NON_EVENT_CONTRACT_REF,
        state=state,
        authority_ref=M4AuthorityRef(
            "urn:rawlsing:order5:authority:d05-non-event-currentness",
            "1.0.0",
            auth_h,
        ),
        structural_currentness_basis_ref=_m4r("STRUCTURAL_CURRENTNESS_BASIS", "no-intervening-changer"),
        decision_effective_time_ref=_m4r("DECISION_EFFECTIVE_TIME", f"year-{as_of_year}"),
        non_event_resolution_receipt_ref=_m4r("NON_EVENT_RESOLUTION", f"verified-{as_of_year}-to-{check_time_year}"),
        selection_record_ref=_m4r("WORLD_SELECTION_RECORD", "selected-bhr-cut"),
        producer_object_ref=M4ExactRef("PYAT_ORDER5_DECISION", f"DECISION:{decision_ref}", decision_ref),
        world_or_release_root_ref=M4ExactRef("WORLD_ROOT", f"WORLD:{world_root_hex}", world_root_hex),
    )
    return seal_non_event_currentness_receipt(draft)


# ============================================================================
# Step 5.6: Public SEAM Offer Projection (Zero Hidden Reverse Edge)
# ============================================================================
def export_public_seam_offer_from_n9_and_alternative(
    *,
    wire_store: TypedWireStore,
    n9_bundle: N9ServedBundle,
    public_alternative_option_id: str,
    public_alternative_status: str,
    domain: str = "D3",
    authority_epoch: int = 1,
) -> tuple[str, dict[str, Any]]:
    """Project a public Appendix A.2 `Offer` strictly from public inputs (zero private Decision/respondent digests)."""
    _require_valid(domain in MANDATORY_DOMAIN_OPEN_CONDITIONS and domain != "D8", f"INVALID_PUBLIC_OFFER_DOMAIN:{domain}")
    n9_rec = validate_n9(dict(n9_bundle.n9_record))
    _require_valid(
        compute_record_ref("N9", n9_rec) == n9_bundle.n9_ref
        and wire_store.require_typed_ref(n9_bundle.n9_ref, frozenset({"N9"})) == n9_rec,
        "PUBLIC_OFFER_N9_RECORD_DRIFT",
    )
    _require_held(
        bool(n9_rec["evidence"]) and all(
            wire_store.has_active_n9(
                n9_bundle.n9_ref, n9_bundle.recipient_id, ev["consumer_id"], ev["use_code"], n9_bundle.plan_sha256
            )
            for ev in n9_rec["evidence"]
        ),
        "PUBLIC_OFFER_REQUIRES_ACTIVE_N9_ISSUANCE",
    )
    cut = dict(n9_rec["cut"])
    # D2: Never serialize into sealed WP-3 INTEGRAL_1
    _require_valid(cut["edition"] != "INTEGRAL_1", "CANNOT_SERIALIZE_OFFER_INTO_INTEGRAL_1")
    scope = dict(n9_rec["scope"])
    scope_ref = compute_record_ref("Scope", scope)

    pub_wb = validate_walkback({
        "requested_ref": _sha256_json({"public_axis_set": ["jurisdiction_bhr"], "domain": domain}),
        "served_ref": _sha256_json({"public_axis_set": ["jurisdiction_bhr"], "domain": domain}),
        "removed_axes": [],
        "changed_scope_ref": scope_ref,
        "support_before_ref": _sha256_json({"public_panel_support": "PANEL_36_BHR_2006"}),
        "support_after_ref": _sha256_json({"public_panel_support": "PANEL_36_BHR_2006"}),
        "loss_ref": _sha256_json({"loss_q": [0, 1]}),
        "authorization_ref": _sha256_json({"public_projection_policy": "ORDER5_PROPOSED_WIRE_V1"}),
    })
    pub_wb_ref = wire_store.put("Walkback", pub_wb, private_withheld=False)

    pub_alt = validate_alternative({
        "option_id": public_alternative_option_id,
        "status": public_alternative_status,
        "condition_refs": list(n9_rec["rule_refs"]),
        "conflict_refs": [_sha256_json({"public_open_conditions": list(MANDATORY_DOMAIN_OPEN_CONDITIONS[domain])})],
        "change_refs": [n9_rec["changer_ref"]],
        "branch_ref": _sha256_json({"public_branch": f"{scope['jurisdiction']}_{domain}_PUBLIC"}),
        "axes_ref": _sha256_json({"public_axes": ["jurisdiction", "domain"]}),
        "walkback_ref": pub_wb_ref,
    })
    proj_ref = compute_record_ref("Alternative", pub_alt)

    offer = validate_offer(
        {
            "schema": PROPOSED_WIRE_SCHEMA,
            "kind": "PUBLIC_ALTERNATIVE",
            "cut": cut,
            "scope": scope,
            "projection_ref": proj_ref,
            "evidence": list(n9_rec["evidence"]),
            "dependencies": list(n9_rec["dependencies"]),
            "root_lock": dict(WP3_SEALED_ROOT_LOCK),
            "domain": domain,
            "open_conditions": sorted(MANDATORY_DOMAIN_OPEN_CONDITIONS[domain]),
            "join": "NONE",
            "default": "NO_INFERENCE",
            "authority": "REPLAY_ONLY",
            "payload": pub_alt,
        },
        store=wire_store,
        custodian_authorized=False,
    )
    offer_ref = wire_store.put("Offer", offer, private_withheld=False)
    return offer_ref, offer



def run_minimum_counterfactual_sequence(
    *,
    runtime: SRC04Country8RetainedRuntime,
    external_archive_root: str | Path,
    store_dir: str | Path,
) -> dict[str, Any]:
    """Execute Unified Plan §5.C2 Minimum Counterfactual Sequence (CF-1..CF-5) end-to-end."""
    wire_store = TypedWireStore()
    world_root = _sha256_json({"order5_world": "BHR_2006_2009_HOUSEHOLD_METABOLIC_CUT"})
    g0b = G0bAuthorityRegistry(trusted_issuers=frozenset({"HQ_ORDER5_INDEPENDENT_ISSUER"}), current_epoch=1)
    g0b.add_record(
        G0bAuthorityRecord(
            grant_id="GRANT_ORDER5_CF_BASE",
            issuer_id="HQ_ORDER5_INDEPENDENT_ISSUER",
            recipient_id="CARBON_ORDER5_RUNNER",
            consumer_id="PYAT_N10W_DECISION_READER",
            allowed_operations=("ORDER5_N9_N10W_EVAL",),
            allowed_data_refs=(world_root, runtime.release_ref.content_hash),
            valid_from=2005,
            valid_to=2012,
            plan_sha256=runtime.plan_sha256,
            authority_epoch=1,
            decision="ALLOW",
        )
    )

    n9_svc = N9WorldService(
        external_archive_root=external_archive_root,
        wire_store=wire_store,
        g0b_registry=g0b,
        registered_editions={(world_root, "ORDER5_DEV_EDITION_R1"): "ED_BHR_2006_R1"},
    )
    pos_in = build_bhr_household_earner_position_input(jurisdiction_iso3="BHR")
    pos_fact = n9_svc.register_issued_position(pos_in)

    cut = {
        "universe": "ORDER5_DEV_UNIVERSE",
        "branch": "BHR_2006_BASELINE",
        "world_root": world_root,
        "edition": "ORDER5_DEV_EDITION_R1",
        "as_of": 2006,
        "known_at": 2007,
    }
    scope = {
        "jurisdiction": "BHR",
        "window": {"area": "BHR", "from_year": 2006, "through_year": 2009},
        "population_ref": _sha256_json({"population": "SRC04_C8_BHR_ADULT_FRAME"}),
        "grain": "HOUSEHOLD_STRATUM",
        "valid_from": 2006,
        "valid_to": 2009,
        "unit": "PROBABILITY",
    }

    def _mk_right(obj_id: str, use_state: str) -> dict[str, Any]:
        return {
            "holder_id": "BHR_HOUSEHOLD_EARNER_STRATUM",
            "object_id": obj_id,
            "use": use_state,
            "exclude": "UNKNOWN",
            "redirect": "DENIED",
            "sell": "DENIED",
            "retain": "GRANTED" if use_state == "GRANTED" else "UNKNOWN",
            "renew": use_state,
            "duration": 365,
            "refusal_consequence_ref": _sha256_json({"consequence": f"NO_{obj_id.upper()}_DRAW"}),
            "warrant_ref": _sha256_json({"warrant": f"BHR_2006_{obj_id.upper()}_WARRANT"}),
        }

    base_rights = {
        "credit_line": _mk_right("credit_line", "GRANTED"),
        "household_reserve": _mk_right("household_reserve", "GRANTED"),
        "public_clinic": _mk_right("public_clinic", "GRANTED"),
    }
    base_rules = (
        N9WorldRuleSpec(
            rule_id="RULE_BHR_2006_CREDIT_FACILITATED",
            domain="D3",
            jurisdiction="BHR",
            effective_from=2006,
            effective_to=2009,
            known_from=2006,
            modality="MATERIAL_OPPORTUNITY",
            effect_kind="FACILITATE_OPTION",
            target_option_id="OPT_FORMAL_CREDIT_BUFFER",
        ),
    )
    prohib_rules = (
        N9WorldRuleSpec(
            rule_id="RULE_BHR_2006_CREDIT_CAP_FORMAL",
            domain="D3",
            jurisdiction="BHR",
            effective_from=2006,
            effective_to=2009,
            known_from=2006,
            modality="FORMAL_RULE",
            effect_kind="PROHIBIT_OPTION",
            target_option_id="OPT_FORMAL_CREDIT_BUFFER",
            requires_actual_enforcement=True,
        ),
        N9WorldRuleSpec(
            rule_id="RULE_BHR_2006_CREDIT_CAP_ENFORCED",
            domain="D3",
            jurisdiction="BHR",
            effective_from=2006,
            effective_to=2009,
            known_from=2006,
            modality="ACTUAL_ENFORCEMENT",
            effect_kind="PROHIBIT_OPTION",
            target_option_id="OPT_FORMAL_CREDIT_BUFFER",
        ),
    )

    def _mk_axes() -> LazyAxisOwnerRegistry:
        return LazyAxisOwnerRegistry({
            "burden_time": AxisOwnerStateSpec("burden_time", "PRESENT", [2, 1]),
            "bearer": AxisOwnerStateSpec("bearer", "PRESENT", "DUAL_HOUSEHOLD_EARNERS"),
            "stock": AxisOwnerStateSpec("stock", "PRESENT", [3, 2]),
            "relation_tenure": AxisOwnerStateSpec("relation_tenure", "PRESENT", "CONTINUING_SALARIED"),
            "lineage": AxisOwnerStateSpec("lineage", "PRESENT", "STABLE_SUBSIDY_LINEAGE"),
            "route_cuts": AxisOwnerStateSpec("route_cuts", "EMPTY"),
        })

    subject_ref = _sha256_json({"subject": "BHR_STRATUM_LOCUS_1"})
    policy_ref = _sha256_json({"policy": "ORDER5_CF_POLICY_V1"})

    # Baseline: N9 facilitated credit + N10E q103 | q101 in {1, 2} (n=274)
    n9_base = n9_svc.serve_n9(
        recipient_id="CARBON_ORDER5_RUNNER",
        consumer_id="PYAT_N10W_DECISION_READER",
        use_code="ORDER5_N9_N10W_EVAL",
        plan_sha256=runtime.plan_sha256,
        position_candidate=pos_fact,
        position_input_for_replay=pos_in,
        position_jurisdiction_iso3="BHR",
        cut=cut,
        scope=scope,
        relation_domain="D3",
        relation_changer={"changer": "REMITTANCE_AND_CREDIT_BUFFER_2006"},
        reproduction_conditions={"food_import_exposure": "PANEL36_BHR_2006"},
        rules=base_rules,
        rights_by_object=base_rights,
    )
    n10e_good = serve_n10e_conditional_slice(
        runtime,
        wire_store=wire_store,
        g0b_registry=g0b,
        recipient_id="CARBON_ORDER5_RUNNER",
        consumer_id="PYAT_N10W_DECISION_READER",
        use_code="ORDER5_N9_N10W_EVAL",
        query_hash=SRC04_C8_Q_Q103_GIVEN_GOOD,
        expected_target_ids=("q103",),
        expected_conditioner_ids=("q101_in_1_2",),
        expected_modifier_ids=("MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"),
    )
    dec_base = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=n9_svc,
        n9_bundle=n9_base,
        n10e_bundle=n10e_good,
        subject_ref=subject_ref,
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=("burden_time", "stock"),
        axis_owner_registry=_mk_axes(),
        consumer_id="PYAT_N10W_DECISION_READER",
        use_code="ORDER5_N9_N10W_EVAL",
        plan_sha256=runtime.plan_sha256,
        policy_ref=policy_ref,
        authority_epoch=1,
    )

    # CF-1: Fixed N10E, change ONE N9 rule (FACILITATED -> enforced PROHIBITED on credit)
    n9_cf1 = n9_svc.serve_n9(
        recipient_id="CARBON_ORDER5_RUNNER",
        consumer_id="PYAT_N10W_DECISION_READER",
        use_code="ORDER5_N9_N10W_EVAL",
        plan_sha256=runtime.plan_sha256,
        position_candidate=pos_fact,
        position_input_for_replay=pos_in,
        position_jurisdiction_iso3="BHR",
        cut=cut,
        scope=scope,
        relation_domain="D3",
        relation_changer={"changer": "CREDIT_CAP_ENFORCEMENT_2006"},
        reproduction_conditions={"food_import_exposure": "PANEL36_BHR_2006"},
        rules=prohib_rules,
        rights_by_object=base_rights,
    )
    dec_cf1 = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=n9_svc,
        n9_bundle=n9_cf1,
        n10e_bundle=n10e_good,
        subject_ref=subject_ref,
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=("burden_time", "stock"),
        axis_owner_registry=_mk_axes(),
        consumer_id="PYAT_N10W_DECISION_READER",
        use_code="ORDER5_N9_N10W_EVAL",
        plan_sha256=runtime.plan_sha256,
        policy_ref=policy_ref,
        authority_epoch=1,
    )
    cf1_diff = verify_operative_reader_difference(
        {"selected_option_id": dec_base.selected_option_id, "option_statuses": dec_base.option_statuses},
        {"selected_option_id": dec_cf1.selected_option_id, "option_statuses": dec_cf1.option_statuses},
    )

    # CF-2: Restore N9 rule to n9_base, vary ONLY admitted N10E slice to q103 | q101 in {98, 99} (n=8)
    n10e_dk = serve_n10e_conditional_slice(
        runtime,
        wire_store=wire_store,
        g0b_registry=g0b,
        recipient_id="CARBON_ORDER5_RUNNER",
        consumer_id="PYAT_N10W_DECISION_READER",
        use_code="ORDER5_N9_N10W_EVAL",
        query_hash=SRC04_C8_Q_Q103_GIVEN_DK_REF,
        expected_target_ids=("q103",),
        expected_conditioner_ids=("q101_in_98_99",),
        expected_modifier_ids=("MEASURE_RAW", "STATES_SUBSTANTIVE_DK_REFUSAL_SPECIAL97", "SUBGROUP_COEXPOSED"),
    )
    dec_cf2 = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=n9_svc,
        n9_bundle=n9_base,
        n10e_bundle=n10e_dk,
        subject_ref=subject_ref,
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=("burden_time", "stock"),
        axis_owner_registry=_mk_axes(),
        consumer_id="PYAT_N10W_DECISION_READER",
        use_code="ORDER5_N9_N10W_EVAL",
        plan_sha256=runtime.plan_sha256,
        policy_ref=policy_ref,
        authority_epoch=1,
    )
    cf2_diff = verify_operative_reader_difference(
        {
            "option_statuses": dec_base.option_statuses,
            "surviving_branches": dec_base.surviving_branches,
            "next_discriminating_query": dec_base.next_discriminating_query,
        },
        {
            "option_statuses": dec_cf2.option_statuses,
            "surviving_branches": dec_cf2.surviving_branches,
            "next_discriminating_query": dec_cf2.next_discriminating_query,
        },
    )

    # CF-3: Vary ONLY substantive world Right entitlement (credit_line.use = DENIED) while G0b remains ALLOW
    denied_entitlement_rights = dict(base_rights)
    denied_entitlement_rights["credit_line"] = _mk_right("credit_line", "DENIED")
    n9_cf3 = n9_svc.serve_n9(
        recipient_id="CARBON_ORDER5_RUNNER",
        consumer_id="PYAT_N10W_DECISION_READER",
        use_code="ORDER5_N9_N10W_EVAL",
        plan_sha256=runtime.plan_sha256,
        position_candidate=pos_fact,
        position_input_for_replay=pos_in,
        position_jurisdiction_iso3="BHR",
        cut=cut,
        scope=scope,
        relation_domain="D3",
        relation_changer={"changer": "REMITTANCE_AND_CREDIT_BUFFER_2006"},
        reproduction_conditions={"food_import_exposure": "PANEL36_BHR_2006"},
        rules=base_rules,
        rights_by_object=denied_entitlement_rights,
    )
    dec_cf3 = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=n9_svc,
        n9_bundle=n9_cf3,
        n10e_bundle=n10e_good,
        subject_ref=subject_ref,
        expected_roster_ref=None,
        actual_roster_ref=None,
        requested_axes=("burden_time", "stock"),
        axis_owner_registry=_mk_axes(),
        consumer_id="PYAT_N10W_DECISION_READER",
        use_code="ORDER5_N9_N10W_EVAL",
        plan_sha256=runtime.plan_sha256,
        policy_ref=policy_ref,
        authority_epoch=1,
    )
    cf3_diff = verify_operative_reader_difference(
        {"selected_option_id": dec_base.selected_option_id, "admissible_option_ids": dec_base.admissible_option_ids},
        {"selected_option_id": dec_cf3.selected_option_id, "admissible_option_ids": dec_cf3.admissible_option_ids},
    )

    # Persist dec_base and dec_cf1 (with independent offer) to test CF-4 & CF-5
    pstore = VersionedPYATDecisionStore(store_dir)
    _, pub_offer_base = export_public_seam_offer_from_n9_and_alternative(
        wire_store=wire_store,
        n9_bundle=n9_base,
        public_alternative_option_id=dec_base.selected_option_id or "OPT_FORMAL_CREDIT_BUFFER",
        public_alternative_status=dec_base.option_statuses[dec_base.selected_option_id or "OPT_FORMAL_CREDIT_BUFFER"],
    )
    pstore.persist_evaluation(
        version_label="CF_BASE_V1",
        bundle=dec_base,
        wire_store=wire_store,
        g0b_registry=g0b,
        recipient_id="CARBON_ORDER5_RUNNER",
        data_refs_to_recheck=(world_root, runtime.release_ref.content_hash),
        public_offer=pub_offer_base,
    )
    pstore.persist_evaluation(
        version_label="CF1_PROHIB_V1",
        bundle=dec_cf1,
        wire_store=wire_store,
        g0b_registry=g0b,
        recipient_id="CARBON_ORDER5_RUNNER",
        data_refs_to_recheck=(world_root, runtime.release_ref.content_hash),
    )

    # CF-5a: Mutate a stale unrelated record -> zero drift on eligible bytes
    before_read = pstore.read_decision(dec_base.decision_ref, g0b_registry=g0b)
    pstore.write_unrelated_record("STALE_UNRELATED_SIDE_RECORD", {"epoch": 1, "note": "v1"})
    pstore.write_unrelated_record("STALE_UNRELATED_SIDE_RECORD", {"epoch": 1, "note": "mutated_v2"})
    after_unrelated_read = pstore.read_decision(dec_base.decision_ref, g0b_registry=g0b)
    _require_valid(
        before_read["decision_canonical_sha256"] == after_unrelated_read["decision_canonical_sha256"],
        "STALE_UNRELATED_MUTATION_CHANGED_ELIGIBLE_DECISION_BYTES",
    )

    # CF-5b: Dependency invalidation on n9_cf1 invalidates dec_cf1 while leaving dec_base untouched!
    inv_report = pstore.invalidate_dependency_and_descendants(n9_cf1.n9_ref)
    _require_valid(
        dec_cf1.decision_ref in inv_report["transitive_invalidated_refs"]
        and dec_base.decision_ref in inv_report["unaffected_persisted_decisions"],
        "DEPENDENCY_INVALIDATION_DID_NOT_ISOLATE_AFFECTED_DESCENDANTS",
    )
    cf1_blocked = False
    try:
        pstore.read_decision(dec_cf1.decision_ref, g0b_registry=g0b)
    except N9N10WHoldError:
        cf1_blocked = True
    _require_valid(cf1_blocked, "INVALIDATED_DESCENDANT_WAS_REUSED")
    still_valid_base = pstore.read_decision(dec_base.decision_ref, g0b_registry=g0b)

    # CF-4: Vary ONLY G0b use grant (active-epoch DENY) while world Right stays GRANTED -> stops service!
    g0b_denied = G0bAuthorityRegistry.from_json_dict(g0b.to_json_dict())
    g0b_denied.add_record(
        G0bAuthorityRecord(
            grant_id="GRANT_ORDER5_CF4_DENY",
            issuer_id="HQ_ORDER5_INDEPENDENT_ISSUER",
            recipient_id="CARBON_ORDER5_RUNNER",
            consumer_id="PYAT_N10W_DECISION_READER",
            allowed_operations=("ORDER5_N9_N10W_EVAL",),
            allowed_data_refs=(world_root, runtime.release_ref.content_hash),
            valid_from=2005,
            valid_to=2012,
            plan_sha256=runtime.plan_sha256,
            authority_epoch=1,
            decision="DENY",
        )
    )
    cf4_stopped_reason = ""
    try:
        pstore.read_decision(dec_base.decision_ref, g0b_registry=g0b_denied)
    except N9N10WDeniedError as exc:
        cf4_stopped_reason = exc.reason_code
    _require_valid(bool(cf4_stopped_reason), "CF4_USE_GRANT_DENIAL_DID_NOT_STOP_SERVICE")

    return {
        "baseline_selected_option": dec_base.selected_option_id,
        "cf1_fixed_n10e_changed_n9_rule": {
            "selected_option_after": dec_cf1.selected_option_id,
            "statuses_after": dec_cf1.option_statuses,
            "diff": cf1_diff,
        },
        "cf2_restored_n9_changed_n10e_slice": {
            "next_query_before": dec_base.next_discriminating_query,
            "next_query_after": dec_cf2.next_discriminating_query,
            "statuses_after": dec_cf2.option_statuses,
            "diff": cf2_diff,
        },
        "cf3_substantive_world_entitlement_varied": {
            "admissible_before": list(dec_base.admissible_option_ids),
            "admissible_after": list(dec_cf3.admissible_option_ids),
            "diff": cf3_diff,
        },
        "cf4_use_grant_varied_service_stopped": {
            "stopped": True,
            "reason_code": cf4_stopped_reason,
        },
        "cf5_unrelated_invariance_and_selective_descendant_invalidation": {
            "eligible_sha256_unchanged_after_unrelated_mutation": (
                before_read["decision_canonical_sha256"] == still_valid_base["decision_canonical_sha256"]
            ),
            "invalidation_report": inv_report,
        },
    }


# ============================================================================
# CLI Entrypoint for Step 5.5 Subprocess Cold Reopen
# ============================================================================


def cold_reopen_f6_custody_in_subprocess(
    *,
    store_dir: str | Path,
    receipt_hash: str,
    trusted_issuer: str,
    minimum_active_epoch: int,
    expected_cut_id: str,
) -> dict[str, Any]:
    """Reopen a persisted F6 custody receipt in a fresh OS subprocess and return lineage & numeric bounds (T45)."""
    raw_store = Path(store_dir)
    _require_valid(not raw_store.is_symlink(), "F6_SYMLINK_FORBIDDEN:store_dir")
    _require_valid(not raw_store.joinpath("f6_custody").is_symlink(), "F6_SYMLINK_FORBIDDEN:f6_custody")
    py_flags = ["-B"] + (["-O"] if sys.flags.optimize else [])
    cmd = [
        sys.executable,
        *py_flags,
        str(Path(__file__).resolve()),
        "cold-reopen-f6",
        "--store-dir",
        str(Path(store_dir).resolve()),
        "--receipt-hash",
        receipt_hash,
        "--trusted-issuer",
        trusted_issuer,
        "--minimum-epoch",
        str(minimum_active_epoch),
        "--expected-cut-id",
        expected_cut_id,
    ]
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(
        cmd,
        cwd=str(Path(__file__).resolve().parent),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return {
            "returncode": proc.returncode,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
        }
    out = json.loads(proc.stdout)
    out["returncode"] = 0
    return out


def _cli_main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PYAT Order 5/9 N9/N10W World Service Cold Reopen CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_reopen = sub.add_parser("cold-reopen")
    p_reopen.add_argument("--store-dir", required=True)
    p_reopen.add_argument("--decision-ref", required=True)
    p_reopen.add_argument("--expected-plan-sha256", default=None)

    p_f6 = sub.add_parser("cold-reopen-f6")
    p_f6.add_argument("--store-dir", required=True)
    p_f6.add_argument("--receipt-hash", required=True)
    p_f6.add_argument("--trusted-issuer", required=True)
    p_f6.add_argument("--minimum-epoch", type=int, required=True)
    p_f6.add_argument("--expected-cut-id", required=True)

    p_pw = sub.add_parser("produce-world")
    p_pw.add_argument("--store-dir", required=True)
    p_pw.add_argument("--n9-ref", required=True)
    p_pw.add_argument("--read-key", required=True)
    p_pw.add_argument("--mode", default="CURRENT_LIVE")
    p_pw.add_argument("--historical-query-time", type=int, default=None)
    p_pw.add_argument("--editions-json", required=True)
    p_pw.add_argument("--archive-root", required=True)

    p_sn10w = sub.add_parser("serve-n10w")
    p_sn10w.add_argument("--store-dir", required=True)
    p_sn10w.add_argument("--decision-ref", required=True)
    p_sn10w.add_argument("--expected-plan-sha256", default=None)
    p_sn10w.add_argument("--custodian-authorized", action="store_true")

    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.cmd == "cold-reopen":
        store = VersionedPYATDecisionStore(args.store_dir)
        try:
            res = store.read_decision(
                args.decision_ref,
                expected_plan_sha256=args.expected_plan_sha256,
                prefer_warm_cache=False,
            )
        except (N9N10WDeniedError, N9N10WHoldError, N9N10WValidationError) as exc:
            sys.stderr.write(f"{exc.disposition}:{exc.reason_code}\n")
            return 2
        sys.stdout.write(json.dumps(res, sort_keys=True) + "\n")
        return 0
    if args.cmd == "cold-reopen-f6":
        store = VersionedPYATDecisionStore(args.store_dir)
        try:
            res_f6 = store.reopen_f6_custody_for_n9_reader(
                receipt_hash=args.receipt_hash,
                trusted_issuers=(args.trusted_issuer,),
                minimum_active_epoch=args.minimum_epoch,
                expected_cut_id=args.expected_cut_id,
            )
        except (N9N10WDeniedError, N9N10WHoldError, N9N10WValidationError) as exc:
            sys.stderr.write(f"{exc.disposition}:{exc.reason_code}\n")
            return 2
        sys.stdout.write(json.dumps(res_f6, sort_keys=True) + "\n")
        return 0
    if args.cmd == "produce-world":
        try:
            target = _check_no_symlink_chain(Path(args.store_dir))
            _require_held(target.is_dir() and all(_check_no_symlink_chain(target, name).is_dir()
                for name in ("cas", "decisions", "issuances", "unrelated")), "EXISTING_STORE_REQUIRED")
            store = VersionedPYATDecisionStore(target)
            reg = store.load_g0b_registry()
            ed_raw = _safe_parse_store_json(Path(args.editions_json), "CLI_EDITIONS")
            _require_valid(type(ed_raw) is list and bool(ed_raw), "CLI_EDITION_LIST_REQUIRED")
            reg_eds = {}
            for row in ed_raw:
                _require_valid(type(row) is dict and set(row) == {"world_root", "edition_id", "edition_digest"},
                               "CLI_EDITION_FIELDS")
                key = (require_hex64(row["world_root"], "world_root"), require_token(row["edition_id"], "edition_id"))
                _require_valid(key not in reg_eds, "CLI_EDITION_DUPLICATE")
                reg_eds[key] = require_hex64(row["edition_digest"], "edition_digest")
            svc = N9WorldService(
                external_archive_root=args.archive_root,
                wire_store=TypedWireStore(),
                g0b_registry=reg,
                registered_editions=reg_eds,
            )
            asm = DataDrivenN9WorldAssembler(svc, store)
            out_pw = asm.cold_reopen_and_read_world_material(
                args.n9_ref,
                args.read_key,
                mode=args.mode,
                historical_query_time=args.historical_query_time,
            )
        except (N9N10WDeniedError, N9N10WHoldError, N9N10WValidationError) as exc:
            sys.stderr.write(f"{exc.disposition}:{exc.reason_code}\n")
            return 2
        sys.stdout.write(json.dumps(out_pw, sort_keys=True) + "\n")
        return 0
    if args.cmd == "serve-n10w":
        try:
            target = _check_no_symlink_chain(Path(args.store_dir))
            _require_held(target.is_dir() and all(_check_no_symlink_chain(target, name).is_dir()
                for name in ("cas", "decisions", "issuances", "unrelated")), "EXISTING_STORE_REQUIRED")
            store = VersionedPYATDecisionStore(target)
            out_s10w = reopen_and_audit_17_key_decision_envelope(
                store,
                args.decision_ref,
                expected_plan_sha256=args.expected_plan_sha256,
                prefer_warm_cache=False,
                custodian_authorized=bool(args.custodian_authorized),
            )
        except (N9N10WDeniedError, N9N10WHoldError, N9N10WValidationError) as exc:
            sys.stderr.write(f"{exc.disposition}:{exc.reason_code}\n")
            return 2
        sys.stdout.write(json.dumps(out_s10w, sort_keys=True) + "\n")
        return 0
    return 1


# __main__ moved to end of module after Order-10 T52-T55 definitions

# ============================================================================
# Order 10 (R20) T52–T55 — General N9 World Assembler, Safe Non-Canary N10E,
# Dual-Parent N10W Join (`serve-n10w` & `produce-world` CLIs), and 17-Key F8 Privacy Audit
# ============================================================================
ENVELOPE_17_REQUIRED_KEYS: frozenset[str] = frozenset({
    "schema",
    "version_label",
    "decision_ref",
    "request_ref",
    "n9_ref",
    "n10e_ref",
    "walkback_ref",
    "offer_ref",
    "recipient_id",
    "consumer_id",
    "use_code",
    "plan_sha256",
    "as_of",
    "known_at",
    "authority_epoch",
    "data_refs_to_recheck",
    "reader_outcome",
})


def _store_token(value: str, role: str) -> str:
    require_token(value, role)
    _require_valid(value not in (".", "..") and not any(c in value for c in ("/", "\\", "\0")),
                   "STORE_FILENAME_COMPONENT_REQUIRED")
    return value


def _check_no_symlink_chain(root_dir: Path, *subparts: str) -> Path:
    root = Path(root_dir).absolute()
    _require_held(".." not in root.parts, "PATH_TRAVERSAL_OUTSIDE_STORE_FORBIDDEN")
    for part in subparts:
        _require_held(type(part) is str and part not in ("", ".", "..") and
                      not any(c in part for c in ("/", "\\", "\0")), "INVALID_STORE_PATH_COMPONENT")
    path = root.joinpath(*subparts)
    for node in (*reversed(path.parents), path):
        if node.is_symlink():
            raise N9N10WHoldError(f"SYMLINK_STORE_PATH_FORBIDDEN:{node.name}")
    return path


def _safe_parse_store_json(path: Path, err_code: str) -> Any:
    if path.is_symlink():
        raise N9N10WHoldError(f"SYMLINK_JSON_FORBIDDEN:{path.name}")
    if not path.is_file():
        raise N9N10WHoldError(f"{err_code}_MISSING:{path.name}")
    try:
        return _decode_strict_json(_read_store_bytes(path))
    except (ValueError, RecursionError) as exc:
        raise N9N10WHoldError(f"{err_code}_CORRUPT_JSON") from exc


def verify_g0b_nonexpanding_trust_extension(
    older: G0bAuthorityRegistry,
    newer: G0bAuthorityRegistry,
) -> dict[str, Any]:
    """Verify append-only G0b extension AND prove existing grant records never expand operations, data_refs, or validity windows."""
    _require_valid(type(older) is G0bAuthorityRegistry and type(newer) is G0bAuthorityRegistry, "G0B_REGISTRY_INSTANCE_REQUIRED")
    _require_allowed(newer.extends(older), "STALE_OR_MUTATED_G0B_REGISTRY_DROPPED_RECORD_OR_REVOCATION")
    old_by_id = {rec.grant_id: rec for rec in older.records}
    for rec in newer.records:
        if rec.grant_id not in old_by_id and rec.decision == "ALLOW":
            parents = [p for p in older.records if p.decision == "ALLOW" and
                       (rec.issuer_id, rec.recipient_id, rec.consumer_id, rec.plan_sha256) ==
                       (p.issuer_id, p.recipient_id, p.consumer_id, p.plan_sha256)]
            if parents:
                _require_allowed(any(rec.scope_code == p.scope_code and rec.valid_from >= p.valid_from
                    and rec.valid_to <= p.valid_to and set(rec.allowed_operations) <= set(p.allowed_operations)
                    and set(rec.allowed_data_refs) <= set(p.allowed_data_refs) for p in parents),
                    "G0B_DERIVED_SCOPE_WIDENED")
        if rec.grant_id in old_by_id:
            prev = old_by_id[rec.grant_id]
            _require_allowed(
                rec.as_dict() == prev.as_dict(),
                f"G0B_NONEXPANDING_TRUST_VIOLATION_EXISTING_GRANT_WIDENED:{rec.grant_id}",
            )
    return {
        "append_only_verified": True,
        "nonexpanding_grants_verified": True,
        "older_epoch": older.current_epoch,
        "newer_epoch": newer.current_epoch,
        "revoked_count": len(newer.revoked_data_refs),
    }


@dataclass(frozen=True)
class GeneralWorldAssemblyManifest:
    world_id: str
    world_root: str
    edition_id: str
    edition_epoch: int
    jurisdiction_iso3: str
    as_of: int
    known_at: int
    recipient_id: str
    consumer_id: str
    use_code: str
    plan_sha256: str
    selected_release_windows: Mapping[str, tuple[int, int]]
    material_inputs: Mapping[str, Any]
    selected_parent_digests: Mapping[str, str]
    constituent_source_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        for tname in ("world_id", "edition_id", "jurisdiction_iso3", "recipient_id", "consumer_id", "use_code"):
            require_token(getattr(self, tname), f"WorldManifest.{tname}")
        require_hex64(self.world_root, "WorldManifest.world_root")
        require_hex64(self.plan_sha256, "WorldManifest.plan_sha256")
        _require_valid(is_strict_int(self.edition_epoch) and self.edition_epoch >= 1, "WORLD_MANIFEST_EDITION_EPOCH_INT_REQUIRED")
        _require_valid(is_strict_int(self.as_of) and is_strict_int(self.known_at), "WORLD_MANIFEST_CUT_INTS_REQUIRED")
        _require_held(self.as_of <= self.known_at, "WORLD_MANIFEST_AS_OF_EXCEEDS_KNOWN_AT")
        _require_valid(isinstance(self.material_inputs, Mapping) and len(self.material_inputs) > 0, "WORLD_MANIFEST_MATERIAL_REQUIRED")
        from rawlsing_next.pre553_universal_world_binding import _uwb_freeze, _uwb_unfreeze
        material = _uwb_unfreeze(self.material_inputs)
        scan_prohibited_payload(material)
        object.__setattr__(self, "material_inputs", _uwb_freeze(material))
        _require_valid(isinstance(self.selected_release_windows, Mapping) and len(self.selected_release_windows) > 0, "WORLD_MANIFEST_RELEASES_REQUIRED")
        for rid, win in self.selected_release_windows.items():
            require_token(rid, "WorldManifest.release_id")
            _require_valid(
                isinstance(win, tuple) and len(win) == 2 and is_strict_int(win[0]) and is_strict_int(win[1]) and win[0] <= win[1],
                f"WORLD_MANIFEST_RELEASE_WINDOW_INVALID:{rid}",
            )
        _require_valid(isinstance(self.selected_parent_digests, Mapping) and set(self.selected_parent_digests.keys()).issubset({"F5", "F6", "F7"}) and len(self.selected_parent_digests) > 0, "WORLD_MANIFEST_PARENTS_INVALID")
        for pk, pv in self.selected_parent_digests.items():
            require_hex64(pv, f"WorldManifest.parent.{pk}")
        _require_valid(isinstance(self.constituent_source_ids, tuple) and len(self.constituent_source_ids) > 0, "WORLD_MANIFEST_SOURCES_TUPLE_REQUIRED")
        for sid in self.constituent_source_ids:
            require_token(sid, "WorldManifest.source_id")
        _require_valid(len(set(self.constituent_source_ids)) == len(self.constituent_source_ids),
                       "DUPLICATE_WORLD_CONSTITUENT")
        for name in ("selected_parent_digests", "selected_release_windows"):
            object.__setattr__(self, name, MappingProxyType(dict(getattr(self, name))))


def _world_controls(store, kind):
    rules = {
        "world_edition_epochs": (dict, lambda k, v: is_hex64(k) and is_strict_int(v) and v > 0),
        "world_latest_cuts": (dict, lambda k, v: is_hex64(k) and type(v) is list and len(v) == 2
                              and all(is_strict_int(t) for t in v) and v[0] <= v[1]),
        "dropped_world_releases": (dict, lambda k, v: bool(require_token(k, "release_id")) and is_strict_int(v)),
        "withdrawn_world_sources": (list, lambda k, v: bool(require_token(v, "source_id"))),
    }
    typ, valid = rules[kind]
    path = _check_no_symlink_chain(store.store_dir, kind + ".json")
    if not path.exists():
        return typ()
    data = _safe_parse_store_json(path, kind.upper())
    _require_valid(type(data) is typ and all(valid(k, v) for k, v in
                   (data.items() if typ is dict else enumerate(data))), "INVALID_WORLD_CONTROL:" + kind)
    if typ is list:
        _require_valid(len(set(data)) == len(data), "DUPLICATE_WITHDRAWAL")
    return data


def _world_binding(manifest, view_hash, edition_digest):
    """Bind the issuer, release windows and withdrawal roster inside the N9 reference."""
    return {
        "world_view_hash": view_hash, "edition_epoch": manifest.edition_epoch,
        "edition_digest": edition_digest, "world_id": manifest.world_id,
        "jurisdiction": manifest.jurisdiction_iso3, "plan": manifest.plan_sha256,
        "recipient": manifest.recipient_id, "consumer": manifest.consumer_id,
        "purpose": manifest.use_code, "sources": list(manifest.constituent_source_ids),
        "windows": {k: list(v) for k, v in manifest.selected_release_windows.items()},
    }


def _check_general_world(store, ref, *, historical_time=None, expected_hash=None, check_current_edition=False):
    """One disk check for direct material, live joins, projections and decision replays."""
    require_hex64(ref, "n9_ref")
    path = _check_no_symlink_chain(store.store_dir, "general_n9_worlds", ref + ".json")
    rec = _safe_parse_store_json(path, "PERSISTED_GENERAL_N9_WORLD")
    fields = set(GeneralWorldAssemblyManifest.__dataclass_fields__)
    _require_valid(type(rec) is dict and rec.get("schema") == "PYAT_T52_PERSISTED_GENERAL_N9_WORLD@v1"
                   and set(rec) == fields | {"n9_ref", "n9_record", "schema", "edition_digest", "world_view_hash",
                                              "envelope_hash"}, "PERSISTED_WORLD_SCHEMA_INVALID")
    _require_valid(_sha256_json({k: v for k, v in rec.items() if k != "envelope_hash"}) == rec["envelope_hash"]
                   and expected_hash in (None, rec["envelope_hash"]), "FORGED_N9_WORLD_TUPLE_ENVELOPE_HASH_MISMATCH")
    _require_valid(type(rec["selected_release_windows"]) is dict
                   and all(type(v) is list for v in rec["selected_release_windows"].values())
                   and type(rec["constituent_source_ids"]) is list, "INVALID_WORLD_ROSTER")
    kwargs = {k: rec[k] for k in fields}
    kwargs["selected_release_windows"] = {k: tuple(v) for k, v in rec["selected_release_windows"].items()}
    kwargs["constituent_source_ids"] = tuple(rec["constituent_source_ids"])
    manifest = GeneralWorldAssemblyManifest(**kwargs)
    n9 = validate_n9(rec["n9_record"])
    _require_valid(rec["n9_ref"] == ref == compute_record_ref("N9", n9), "FORGED_N9_RECORD_HASH_MISMATCH")
    _require_valid(n9["changer_ref"] == _sha256_json(_world_binding(manifest, rec["world_view_hash"],
                   rec["edition_digest"])), "WORLD_MANIFEST_BINDING_MISMATCH")
    cut = n9["cut"]
    _require_valid(cut["edition"] == manifest.edition_id and cut["world_root"] == manifest.world_root
                   and cut["as_of"] == manifest.as_of and cut["known_at"] == manifest.known_at
                   and n9["scope"]["jurisdiction"] == manifest.jurisdiction_iso3, "WORLD_CUT_MISMATCH")
    root = manifest.world_root
    epochs = _world_controls(store, "world_edition_epochs")
    cuts = _world_controls(store, "world_latest_cuts")
    _require_held(root in epochs and root in cuts, "WORLD_VERSION_INDEX_INCOMPLETE")
    if check_current_edition:
        _require_held(manifest.edition_epoch == epochs[root] and cuts[root] == [manifest.as_of, manifest.known_at],
                      "WORLD_EDITION_ROLLED_BACK_OR_SUPERSEDED")
    withdrawn = _world_controls(store, "withdrawn_world_sources")
    _require_held(set(withdrawn).isdisjoint(manifest.constituent_source_ids), "GENERAL_N9_CONSTITUENT_SOURCE_WITHDRAWN")
    dropped = _world_controls(store, "dropped_world_releases")
    for release, (lo, hi) in manifest.selected_release_windows.items():
        if historical_time is not None:
            _require_valid(is_strict_int(historical_time), "QUERY_TIME_STRICT_INT_REQUIRED")
            _require_held(lo <= historical_time <= hi and manifest.as_of <= historical_time,
                          "HISTORICAL_CUT_OUTSIDE_RELEASE")
        if release in dropped:
            _require_held(historical_time is not None, "CURRENT_WORLD_BLOCKED_BY_DROPPED_RELEASE:" + release)
            _require_held(historical_time < dropped[release], "HISTORICAL_CUT_AT_OR_AFTER_RELEASE_DROP:" + release)
    from rawlsing_next.pre553_universal_world_binding import bind_general_n9_world_material_view
    view = bind_general_n9_world_material_view(
        world_root=manifest.world_root, edition_id=manifest.edition_id, as_of_cut=manifest.as_of,
        known_at_cut=manifest.known_at, material_values=manifest.material_inputs,
        selected_release_ids=sorted(manifest.selected_release_windows),
        selected_parent_digests=manifest.selected_parent_digests)
    _require_valid(view.content_hash == rec["world_view_hash"], "PERSISTED_WORLD_MATERIAL_VIEW_HASH_DRIFT")
    return rec, view


class DataDrivenN9WorldAssembler:
    """T52 Data-driven general N9 world assembler reusing N9 issuance/withdrawal guards with zero actor side effects."""

    def __init__(self, n9_service: N9WorldService, decision_store: VersionedPYATDecisionStore) -> None:
        _require_valid(isinstance(n9_service, N9WorldService), "N9_SERVICE_INSTANCE_REQUIRED")
        _require_valid(isinstance(decision_store, VersionedPYATDecisionStore), "DECISION_STORE_INSTANCE_REQUIRED")
        self.n9_service = n9_service
        self.decision_store = decision_store
        self.highest_edition_epoch_by_root: dict[str, int] = self._load_edition_epochs()

    def _worlds_dir(self) -> Path:
        d = _check_no_symlink_chain(self.decision_store.store_dir, "general_n9_worlds")
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _load_edition_epochs(self) -> dict[str, int]:
        return _world_controls(self.decision_store, "world_edition_epochs")

    @_store_lock
    def _save_edition_epochs(self) -> None:
        latest = self._load_edition_epochs()
        for root, epoch in self.highest_edition_epoch_by_root.items():
            _require_valid(is_hex64(root) and is_strict_int(epoch) and epoch > 0, "INVALID_WORLD_EDITION_EPOCH")
            _require_held(epoch >= latest.get(root, 0), "WORLD_EDITION_ROLLED_BACK_OR_SUPERSEDED")
            latest[root] = epoch
        _atomic_write(_check_no_symlink_chain(self.decision_store.store_dir, "world_edition_epochs.json"),
                      canonical_wire_bytes(latest))
        self.highest_edition_epoch_by_root = latest

    def _load_dropped_releases(self) -> dict[str, int]:
        return _world_controls(self.decision_store, "dropped_world_releases")

    @_store_lock
    def drop_selected_release(self, release_id: str, *, dropped_at_cut: int) -> dict[str, Any]:
        require_token(release_id, "release_id")
        _require_valid(is_strict_int(dropped_at_cut), "DROPPED_AT_CUT_INT_REQUIRED")
        dropped = self._load_dropped_releases()
        prev = dropped.get(release_id)
        eff = dropped_at_cut if prev is None else min(prev, dropped_at_cut)
        dropped[release_id] = eff
        _atomic_write(_check_no_symlink_chain(self.decision_store.store_dir, "dropped_world_releases.json"), canonical_wire_bytes(dropped))
        return {"release_id": release_id, "dropped_at_cut": eff}

    @_store_lock
    def withdraw_world_constituent_source(self, source_id: str) -> dict[str, Any]:
        require_token(source_id, "source_id")
        cur = set(_world_controls(self.decision_store, "withdrawn_world_sources"))
        cur.add(source_id)
        path = _check_no_symlink_chain(self.decision_store.store_dir, "withdrawn_world_sources.json")
        _atomic_write(path, canonical_wire_bytes(sorted(cur)))
        return self.n9_service.withdraw_source(source_id)

    def _sync_persisted_withdrawals(self) -> None:
        for sid in _world_controls(self.decision_store, "withdrawn_world_sources"):
            self.n9_service.withdraw_source(sid)

    def _require_live(self, ref: str):
        rec, _ = _check_general_world(self.decision_store, ref)
        key = (rec["world_root"], rec["edition_id"])
        _require_held(self.n9_service.registered_editions.get(key) == rec["edition_digest"],
                      "REMOVED_OR_CHANGED_REGISTERED_EDITION")
        active = self.n9_service.g0b_registry
        verify_g0b_nonexpanding_trust_extension(self.decision_store.load_g0b_registry(), active)
        active.validate_use(recipient_id=rec["recipient_id"], consumer_id=rec["consumer_id"],
                            operation=rec["use_code"], data_ref=rec["world_root"],
                            query_time=rec["as_of"], expected_plan_sha256=rec["plan_sha256"])
        return rec["envelope_hash"]

    @_store_lock
    def assemble_and_serve_general_world(
        self,
        manifest: GeneralWorldAssemblyManifest,
        *,
        position_candidate: ObjectivePositionFact,
        position_input_for_replay: ObjectivePositionInput,
        rules: Sequence[N9WorldRuleSpec],
        rights_by_object: Mapping[str, Mapping[str, Any]],
        relation_domain: str = "D3",
        structural_panel_ids: Sequence[int] = (20, 34, 36),
        structural_year: int = 2006,
        f6_bundle: Mapping[str, Any] | None = None,
        f7_n8e_slices: tuple[N8EWaveMeasurementSlice, N8EWaveMeasurementSlice, N8ESourceComparabilityDecision, int | str] | None = None,
        f7_n8s_events: Sequence[N8SDatedInstitutionalEvent] = (),
        trap: InstrumentedReceiverTrap | None = None,
    ) -> dict[str, Any]:
        """Assemble, serve, and persist an authorized non-canary general N9 world with zero direct actor side effects."""
        _require_valid(type(manifest) is GeneralWorldAssemblyManifest, "WORLD_MANIFEST_INSTANCE_REQUIRED")
        active_trap = trap if trap is not None else InstrumentedReceiverTrap()
        self._sync_persisted_withdrawals()

        # Edition registration & anti-rollback check
        ed_key = (manifest.world_root, manifest.edition_id)
        _require_held(ed_key in self.n9_service.registered_editions, f"GENERAL_N9_REMOVED_OR_UNREGISTERED_EDITION:{manifest.edition_id}")
        self.highest_edition_epoch_by_root = self._load_edition_epochs()
        cuts = _world_controls(self.decision_store, "world_latest_cuts")
        _require_held(set(cuts) == set(self.highest_edition_epoch_by_root), "WORLD_VERSION_INDEX_INCOMPLETE")
        if manifest.world_root in cuts:
            prev_as_of, prev_known = cuts[manifest.world_root]
            _require_held(manifest.as_of >= prev_as_of and manifest.known_at >= prev_known,
                          "GENERAL_N9_CUT_ROLLBACK_BLOCKED")
        highest_ep = self.highest_edition_epoch_by_root.get(manifest.world_root, 0)
        _require_held(manifest.edition_epoch >= highest_ep, f"GENERAL_N9_EDITION_ROLLBACK_BLOCKED:{manifest.edition_epoch}<{highest_ep}")

        # Constituent source withdrawal check before serving
        hit_withdrawn = sorted(set(manifest.constituent_source_ids) & self.n9_service.latched_withdrawn_sources)
        _require_held(not hit_withdrawn, f"GENERAL_N9_CONSTITUENT_SOURCE_WITHDRAWN:{','.join(hit_withdrawn)}")

        # Selected release drop check at current assembly cut
        dropped = self._load_dropped_releases()
        for rid, (r_from, r_to) in sorted(manifest.selected_release_windows.items()):
            _require_held(r_from <= manifest.as_of <= r_to, f"GENERAL_N9_RELEASE_OUTSIDE_VALID_CUT:{rid}")
            if rid in dropped and dropped[rid] <= manifest.known_at:
                raise N9N10WHoldError(f"GENERAL_N9_SELECTED_RELEASE_DROPPED:{rid}")

        from rawlsing_next.pre553_universal_world_binding import bind_general_n9_world_material_view
        world_view = bind_general_n9_world_material_view(
            world_root=manifest.world_root,
            edition_id=manifest.edition_id,
            as_of_cut=manifest.as_of,
            known_at_cut=manifest.known_at,
            material_values=manifest.material_inputs,
            selected_release_ids=sorted(manifest.selected_release_windows.keys()),
            selected_parent_digests=manifest.selected_parent_digests,
        )

        cut_dict = {
            "universe": "U-C",
            "branch": f"WORLD_{manifest.world_id}",
            "world_root": manifest.world_root,
            "edition": manifest.edition_id,
            "as_of": manifest.as_of,
            "known_at": manifest.known_at,
        }
        scope_dict = {
            "jurisdiction": manifest.jurisdiction_iso3,
            "window": {
                "area": manifest.jurisdiction_iso3,
                "from_year": manifest.as_of,
                "through_year": manifest.known_at,
            },
            "population_ref": _sha256_json({"world_population": manifest.world_id, "iso3": manifest.jurisdiction_iso3}),
            "grain": "POSITIONED_STRATUM_WORLD",
            "valid_from": manifest.as_of,
            "valid_to": manifest.known_at,
            "unit": "COUNT",
        }
        served = self.n9_service.serve_n9(
            recipient_id=manifest.recipient_id,
            consumer_id=manifest.consumer_id,
            use_code=manifest.use_code,
            plan_sha256=manifest.plan_sha256,
            position_candidate=position_candidate,
            position_input_for_replay=position_input_for_replay,
            position_jurisdiction_iso3=manifest.jurisdiction_iso3,
            cut=cut_dict,
            scope=scope_dict,
            relation_domain=relation_domain,
            relation_changer=_world_binding(manifest, world_view.content_hash,
                                             self.n9_service.registered_editions[ed_key]),
            reproduction_conditions={"material_keys": sorted(manifest.material_inputs.keys())},
            rules=rules,
            rights_by_object=rights_by_object,
            structural_panel_ids=structural_panel_ids,
            structural_year=structural_year,
            f6_bundle=f6_bundle,
            f6_source_ids=manifest.constituent_source_ids,
            f7_n8e_slices=f7_n8e_slices,
            f7_n8s_events=f7_n8s_events,
        )
        self.n9_service.wire_store.register_n9_sources(served.n9_ref, manifest.constituent_source_ids)
        _require_valid(active_trap.total_effects() == 0, "GENERAL_N9_DIRECT_ACTOR_SIDE_EFFECT_DETECTED")

        self.highest_edition_epoch_by_root[manifest.world_root] = manifest.edition_epoch
        cuts[manifest.world_root] = [manifest.as_of, manifest.known_at]
        self._save_edition_epochs()
        _atomic_write(_check_no_symlink_chain(self.decision_store.store_dir, "world_latest_cuts.json"),
                      canonical_wire_bytes(cuts))
        self.decision_store.save_g0b_registry(self.n9_service.g0b_registry)

        from rawlsing_next.pre553_universal_world_binding import _uwb_unfreeze
        persisted_world = {
            "schema": "PYAT_T52_PERSISTED_GENERAL_N9_WORLD@v1",
            "n9_ref": served.n9_ref,
            "n9_record": dict(served.n9_record),
            "world_id": manifest.world_id,
            "world_root": manifest.world_root,
            "edition_id": manifest.edition_id,
            "edition_digest": self.n9_service.registered_editions[ed_key],
            "edition_epoch": manifest.edition_epoch,
            "jurisdiction_iso3": manifest.jurisdiction_iso3,
            "as_of": manifest.as_of,
            "known_at": manifest.known_at,
            "recipient_id": manifest.recipient_id,
            "consumer_id": manifest.consumer_id,
            "use_code": manifest.use_code,
            "plan_sha256": manifest.plan_sha256,
            "selected_release_windows": {k: [v[0], v[1]] for k, v in sorted(manifest.selected_release_windows.items())},
            "material_inputs": _uwb_unfreeze(manifest.material_inputs),
            "selected_parent_digests": dict(manifest.selected_parent_digests),
            "constituent_source_ids": list(manifest.constituent_source_ids),
            "world_view_hash": world_view.content_hash,
        }
        persisted_world["envelope_hash"] = _sha256_json(persisted_world)
        w_path = _check_no_symlink_chain(self._worlds_dir(), f"{served.n9_ref}.json")
        raw = canonical_wire_bytes(persisted_world)
        _require_valid(not w_path.exists() or _read_store_bytes(w_path) == raw, "WORLD_REBIND_FORBIDDEN")
        _atomic_write(w_path, raw)
        self.n9_service.wire_store._world_read_guards[served.n9_ref] = lambda: self._require_live(served.n9_ref)
        return {
            "n9_ref": served.n9_ref,
            "served_bundle": served,
            "world_view": world_view,
            "envelope_hash": persisted_world["envelope_hash"],
            "actor_side_effects": active_trap.total_effects(),
        }

    @_store_lock
    def cold_reopen_and_read_world_material(
        self,
        n9_ref: str,
        material_key: str,
        *,
        mode: str = "CURRENT_LIVE",
        historical_query_time: int | None = None,
    ) -> dict[str, Any]:
        """Cold-reopen a general N9 world across reconstructed services and read one material value."""
        require_hex64(n9_ref, "n9_ref")
        require_token(material_key, "material_key")
        _require_valid(mode in ("CURRENT_LIVE", "HISTORICAL_AS_OF"), f"INVALID_WORLD_REOPEN_MODE:{mode}")
        self._sync_persisted_withdrawals()

        if mode == "HISTORICAL_AS_OF":
            _require_valid(is_strict_int(historical_query_time), "HISTORICAL_QUERY_TIME_REQUIRED")
        else:
            _require_valid(historical_query_time is None, "CURRENT_QUERY_TIME_OVERRIDE_FORBIDDEN")
        rec, w_view = _check_general_world(self.decision_store, n9_ref, historical_time=historical_query_time,
                                           check_current_edition=mode == "CURRENT_LIVE")
        srcs = tuple(rec["constituent_source_ids"])
        self.n9_service.wire_store.register_n9_sources(n9_ref, srcs)
        self.n9_service.assert_n9_active(n9_ref)

        # 2. Edition registration & anti-rollback check
        ed_key = (rec["world_root"], rec["edition_id"])
        _require_held(
            ed_key in self.n9_service.registered_editions
            and self.n9_service.registered_editions[ed_key] == rec["edition_digest"],
            f"REMOVED_OR_CHANGED_REGISTERED_EDITION:{rec['edition_id']}",
        )
        self.highest_edition_epoch_by_root = self._load_edition_epochs()
        # 3. G0b grant revalidation on saved/active registry
        reg = self.decision_store.load_g0b_registry()
        verify_g0b_nonexpanding_trust_extension(reg, self.n9_service.g0b_registry)
        q_time = int(rec["as_of"]) if historical_query_time is None else historical_query_time
        _require_valid(is_strict_int(q_time), "QUERY_TIME_STRICT_INT_REQUIRED")
        self.n9_service.g0b_registry.validate_use(
            recipient_id=rec["recipient_id"],
            consumer_id=rec["consumer_id"],
            operation=rec["use_code"],
            data_ref=rec["world_root"],
            query_time=q_time,
            expected_plan_sha256=rec["plan_sha256"],
        )

        # 4. Separate CURRENT_LIVE vs permitted HISTORICAL_AS_OF when a selected release was dropped after historical cut!
        from rawlsing_next.pre553_evidence_world_consumer import read_general_world_material_value
        read_rec = read_general_world_material_value(w_view, material_key)
        return {
            "n9_ref": n9_ref,
            "mode": mode,
            "edition_id": rec["edition_id"],
            "material_key": material_key,
            "material_value": rec["material_inputs"][material_key],
            "read_receipt_hash": read_rec.content_hash,
            "actor_side_effects": read_rec.actor_side_effects,
        }


# ----------------------------------------------------------------------------
# T53: Non-Canary Qualified N10E Issuance on PYAT_N9_N10W_WORLD_SERVICE
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class QualifiedN10EAdmissionRecord:
    admission_id: str
    wave_id: str
    query_hash: str
    risk_set_digest: str
    release_hash: str
    use_code: str
    grant_id: str
    target_ids: tuple[str, ...]
    conditioner_ids: tuple[str, ...]
    modifier_ids: tuple[str, ...]
    condition_predicate_hash: str
    consumer_id: str
    recipient_id: str
    product_digest: str
    active_family_ids: tuple[str, ...]
    ballot_id: str
    branch_id: str
    jurisdiction_iso3: str = "BHR"
    country_code: int = 8

    def __post_init__(self) -> None:
        _require_valid(type(self.jurisdiction_iso3) is str and len(self.jurisdiction_iso3) == 3
                       and self.jurisdiction_iso3.isascii() and self.jurisdiction_iso3.isalpha()
                       and self.jurisdiction_iso3.isupper(), "N10E_INVALID_JURISDICTION")
        _require_valid(is_strict_int(self.country_code) and self.country_code > 0, "N10E_COUNTRY_INT_REQUIRED")
        for tname in ("admission_id", "wave_id", "use_code", "grant_id", "consumer_id", "recipient_id", "ballot_id", "branch_id"):
            require_token(getattr(self, tname), f"QualifiedN10E.{tname}")
        for hname in ("query_hash", "risk_set_digest", "release_hash", "condition_predicate_hash", "product_digest"):
            require_hex64(getattr(self, hname), f"QualifiedN10E.{hname}")
        for sname in ("target_ids", "conditioner_ids", "modifier_ids", "active_family_ids"):
            val = getattr(self, sname)
            _require_valid(type(val) is tuple and (len(val) > 0 or sname == "conditioner_ids"), f"QualifiedN10E.{sname}_TUPLE_REQUIRED")
            for item in val:
                require_token(item, f"QualifiedN10E.{sname}")

    def target_spec_digest(self) -> str:
        return _sha256_json({
            "target_ids": list(self.target_ids),
            "conditioner_ids": list(self.conditioner_ids),
            "modifier_ids": list(self.modifier_ids),
            "condition_predicate_hash": self.condition_predicate_hash,
            "ballot_id": self.ballot_id,
            "branch_id": self.branch_id,
        })


def serve_qualified_noncanary_n10e_slice(
    *,
    admission_record: Any,
    slice_cells: Mapping[str, int],
    slice_denominator: int,
    negative_partition: Mapping[str, int],
    minority_branches: Mapping[str, Mapping[str, Any]],
    product_bytes_or_digest: bytes | str,
    risk_set_spec: Mapping[str, Any],
    wire_store: TypedWireStore,
    g0b_registry: G0bAuthorityRegistry,
    plan_sha256: str,
    recipient_id: str,
    consumer_id: str,
    use_code: str,
    query_hash: str,
    release_hash: str,
    expected_target_ids: Sequence[str],
    expected_conditioner_ids: Sequence[str],
    expected_modifier_ids: Sequence[str],
    expected_condition_predicate_hash: str,
    expected_ballot_id: str,
    expected_branch_id: str,
    query_time: int,
    authority_epoch: int = 1,
    revoked: bool = False,
) -> N10EServedBundle:
    """T53: Issue an admitted non-canary second-wave N10E private slice verifying all 8 admission fields & G0b grant."""
    _require_valid(is_strict_bool(revoked), "REVOKED_BOOL_REQUIRED")
    if revoked:
        raise N9N10WDeniedError("N10E_NONCANARY_SERVE_REVOKED")
    _require_held(
        type(admission_record) is QualifiedN10EAdmissionRecord,
        "N10E_RELEASE_CERTIFICATE_ALONE_INSUFFICIENT_QUALIFIED_ADMISSION_REQUIRED",
    )
    require_hex64(query_hash, "query_hash")
    require_hex64(release_hash, "release_hash")
    require_hex64(plan_sha256, "plan_sha256")
    require_hex64(expected_condition_predicate_hash, "expected_condition_predicate_hash")
    _require_valid(is_strict_int(query_time) and is_strict_int(authority_epoch) and authority_epoch >= 1, "N10E_CLOCK_EPOCH_INT_REQUIRED")
    _require_valid(
        not isinstance(expected_target_ids, (str, bytes))
        and not isinstance(expected_conditioner_ids, (str, bytes))
        and not isinstance(expected_modifier_ids, (str, bytes)),
        "N10E_ID_SEQUENCES_REQUIRED",
    )

    # 1. Live G0b grant validation BEFORE reading slice product
    g0b_rec = g0b_registry.validate_use(
        recipient_id=recipient_id,
        consumer_id=consumer_id,
        operation=use_code,
        data_ref=release_hash,
        query_time=query_time,
        expected_plan_sha256=plan_sha256,
        requested_epoch=authority_epoch,
    )
    _require_allowed(g0b_rec["grant_id"] == admission_record.grant_id, f"N10E_GRANT_ID_MISMATCH:{g0b_rec['grant_id']}!={admission_record.grant_id}")

    # 2. Verify all 8 determinants one field at a time via pre553_empirical_possibility_provider
    actual_prod_digest = (
        _sha256_bytes(product_bytes_or_digest)
        if isinstance(product_bytes_or_digest, bytes)
        else require_hex64(product_bytes_or_digest, "product_digest")
    )
    actual_risk_digest = _sha256_json(dict(risk_set_spec))
    actual_target_digest = _sha256_json({
        "target_ids": list(expected_target_ids),
        "conditioner_ids": list(expected_conditioner_ids),
        "modifier_ids": list(expected_modifier_ids),
        "condition_predicate_hash": expected_condition_predicate_hash,
        "ballot_id": expected_ballot_id,
        "branch_id": expected_branch_id,
    })
    _require_held(recipient_id == admission_record.recipient_id, f"N10E_RECIPIENT_MISMATCH:{recipient_id}!={admission_record.recipient_id}")

    from rawlsing_next.pre553_empirical_possibility_provider import (
        EmpiricalPossibilityProviderError,
        make_qualified_n10e_slice_admission_contract,
        verify_qualified_n10e_provider_admission,
    )
    try:
        provider_contract = make_qualified_n10e_slice_admission_contract(
            admission_id=admission_record.admission_id,
            query_digest=admission_record.query_hash,
            risk_set_digest=admission_record.risk_set_digest,
            release_digest=admission_record.release_hash,
            authorized_use=admission_record.use_code,
            grant_digest=g0b_rec["grant_ref"] if admission_record.grant_id == g0b_rec["grant_id"] else _sha256_json({"forged_grant": admission_record.grant_id}),
            target_digest=admission_record.target_spec_digest(),
            consumer_id=admission_record.consumer_id,
            product_digest=admission_record.product_digest,
            active_family_ids=admission_record.active_family_ids,
        )
        verify_qualified_n10e_provider_admission(
            provider_contract,
            expected_query_digest=query_hash,
            expected_risk_set_digest=actual_risk_digest,
            expected_release_digest=release_hash,
            expected_use=use_code,
            expected_grant_digest=g0b_rec["grant_ref"],
            expected_target_digest=actual_target_digest,
            expected_consumer_id=consumer_id,
            expected_product_digest=actual_prod_digest,
        )
    except EmpiricalPossibilityProviderError as exc:
        raise N9N10WHoldError(str(exc)) from exc

    # 3. Validate exact cell counts, denominator, and negative-state conservation
    _require_valid(is_strict_int(slice_denominator) and slice_denominator > 0, "N10E_POSITIVE_DENOMINATOR_REQUIRED")
    _require_valid(isinstance(slice_cells, Mapping) and len(slice_cells) > 0, "N10E_NONEMPTY_SLICE_CELLS_REQUIRED")
    clean_cells: dict[str, int] = {}
    for ck, cv in sorted(slice_cells.items()):
        require_token(ck, "N10E.cell_key")
        _require_valid(is_strict_int(cv) and cv >= 0, f"N10E_CELL_COUNT_INT_REQUIRED:{ck}")
        clean_cells[ck] = cv
    _require_valid(sum(clean_cells.values()) == slice_denominator, "N10E_CELL_SUM_DENOMINATOR_MISMATCH")

    clean_neg: dict[str, int] = {}
    for nk, nv in sorted(negative_partition.items()):
        require_token(nk, "N10E.neg_key")
        _require_valid(is_strict_int(nv) and nv >= 0, f"N10E_NEG_COUNT_INT_REQUIRED:{nk}")
        clean_neg[nk] = nv

    cell_masses_q = {k: make_q(v, slice_denominator) for k, v in sorted(clean_cells.items())}
    scope_ref = _sha256_json({"wave_id": admission_record.wave_id, "release_hash": release_hash,
        "ballot_id": expected_ballot_id, "country_code": admission_record.country_code,
        "jurisdiction": admission_record.jurisdiction_iso3, "cut": query_time,
        "families": sorted(admission_record.active_family_ids)})

    measure_ref = _sha256_json({"modifiers": list(expected_modifier_ids), "wave_id": admission_record.wave_id})
    support_ref = _sha256_json({"denom": slice_denominator, "cells": clean_cells, "negative_partition": clean_neg})
    uncertainty_ref = _sha256_json({"exact_count_denominator": slice_denominator, "product_digest": actual_prod_digest})
    joint_ancestry_refs = [
        _sha256_json({"wave_id": admission_record.wave_id, "target_ids": list(expected_target_ids), "conditioner_ids": list(expected_conditioner_ids)}),
    ]
    branch_refs = [
        _sha256_json({"branch_id": expected_branch_id, "cells": clean_cells}),
        _sha256_json({"minority_branches": dict(minority_branches)}),
    ]
    unsupported_refs = sorted([_sha256_json({"negative_partition": clean_neg})]) if clean_neg else []

    n10e_rec = validate_n10e({
        "release_ref": release_hash,
        "query_ref": query_hash,
        "target_ids": list(expected_target_ids),
        "conditioner_ids": list(expected_conditioner_ids),
        "modifier_ids": list(expected_modifier_ids),
        "measure_ref": measure_ref,
        "risk_set_ref": actual_risk_digest,
        "joint_ancestry_refs": joint_ancestry_refs,
        "branch_refs": branch_refs,
        "support_ref": support_ref,
        "unsupported_refs": unsupported_refs,
        "uncertainty_ref": uncertainty_ref,
        "dependencies": [
            validate_dependency({
                "kind": "QUALIFIED_NONCANARY_N10E_ADMISSION",
                "ref": provider_contract.content_hash,
                "version": "1.0.0",
                "scope_ref": scope_ref,
                "epoch": authority_epoch,
            }),
            validate_dependency({
                "kind": "G0B_N10E_GRANT",
                "ref": g0b_rec["grant_ref"],
                "version": "1.0.0",
                "scope_ref": scope_ref,
                "epoch": authority_epoch,
            }),
        ],
    })
    # Private N10E is ALWAYS stored as private_withheld=True and can never become a public linked record!
    n10e_ref = wire_store.put("N10E", n10e_rec, private_withheld=True)
    wire_store._issued_n10e.add((n10e_ref, recipient_id, consumer_id, use_code, plan_sha256))
    noncanary_map = getattr(wire_store, "_admitted_noncanary_n10e_specs", None)
    if noncanary_map is None:
        noncanary_map = {}
        setattr(wire_store, "_admitted_noncanary_n10e_specs", noncanary_map)
    noncanary_map[(n10e_ref, query_hash)] = MappingProxyType({
        "country_code": admission_record.country_code,
        "jurisdiction_iso3": admission_record.jurisdiction_iso3,
        "query_time": query_time,
        "authority_epoch": authority_epoch,
        "target_ids": list(expected_target_ids),
        "conditioner_ids": list(expected_conditioner_ids),
        "modifier_ids": list(expected_modifier_ids),
        "branch_id": expected_branch_id,
        "ballot_id": expected_ballot_id,
        "condition_predicate_hash": expected_condition_predicate_hash,
        "scope_ref": scope_ref,
        "uncertainty_ref": uncertainty_ref,
    })

    return N10EServedBundle(
        n10e_ref=n10e_ref,
        n10e_record=n10e_rec,
        jurisdiction_iso3=admission_record.jurisdiction_iso3,
        country_code=admission_record.country_code,
        ballot_id=expected_ballot_id,
        branch_id=expected_branch_id,
        condition_predicate_hash=expected_condition_predicate_hash,
        denominator_count=slice_denominator,
        cell_counts=clean_cells,
        cell_masses_q=cell_masses_q,
        negative_state_counts=clean_neg,
        minority_branches=dict(minority_branches),
        oracle_reconciled=True,
        recipient_id=recipient_id,
        plan_sha256=plan_sha256,
    )


# ----------------------------------------------------------------------------
# T54: Atomic Dual-Parent N10W Join + Persistence (Zero Partial Writes)
# ----------------------------------------------------------------------------
def join_and_persist_n10w_service_decision(
    *,
    decision_store: VersionedPYATDecisionStore,
    wire_store: TypedWireStore,
    n9_service: N9WorldService,
    g0b_registry: G0bAuthorityRegistry,
    version_label: str,
    n9_bundle: N9ServedBundle | None,
    n10e_bundle: N10EServedBundle | None,
    subject_ref: str,
    expected_roster_ref: str | None,
    actual_roster_ref: str | None,
    requested_axes: Sequence[str],
    axis_owner_registry: LazyAxisOwnerRegistry,
    recipient_id: str,
    consumer_id: str,
    use_code: str,
    plan_sha256: str,
    policy_ref: str,
    authority_epoch: int,
    n10e_query_time: int,
    request_nonce: str,
    consumed_request_nonces: set[str] | None = None,
    actor_standin_payload: Any = None,
    exact_slice_supported: bool = True,
    requested_walkback_to_conditioners: Sequence[str] | None = None,
    walkback_authorized: bool = False,
    public_offer: Mapping[str, Any] | None = None,
    custodian_authorized: bool = False,
) -> dict[str, Any]:
    """T54: Join issued N9 + computed N10E, verify both bodies before committing, block replays/stand-ins, zero partial writes."""
    _require_valid(isinstance(decision_store, VersionedPYATDecisionStore), "DECISION_STORE_REQUIRED")
    _check_no_symlink_chain(decision_store.store_dir, "cas")
    _check_no_symlink_chain(decision_store.store_dir, "decisions")
    _check_no_symlink_chain(decision_store.store_dir, "issuances")
    _require_valid(is_strict_bool(custodian_authorized), "CUSTODIAN_AUTHORIZED_BOOL_REQUIRED")
    _require_valid(is_strict_int(n10e_query_time) and is_strict_int(authority_epoch) and authority_epoch >= 1, "N10W_JOIN_TIME_INT_REQUIRED")
    require_token(request_nonce, "request_nonce")
    require_token(recipient_id, "recipient_id")

    # 1. Reject actor-supplied stand-ins or replayed one-shot request nonces BEFORE any evaluation or write
    if actor_standin_payload is not None:
        raise N9N10WDeniedError("N10W_ACTOR_SUPPLIED_STANDIN_FORBIDDEN")
    if consumed_request_nonces is not None:
        if request_nonce in consumed_request_nonces:
            raise N9N10WHoldError(f"N10W_REPLAYED_JOIN_RECEIPT_NONCE_BLOCKED:{request_nonce}")

    # 2. Both parents required (no half-joins!)
    _require_held(n9_bundle is not None, "N10W_HALF_JOIN_MISSING_N9_PARENT")
    _require_held(n10e_bundle is not None, "N10W_HALF_JOIN_MISSING_N10E_PARENT")
    _require_held(type(n9_bundle) is N9ServedBundle, "N10W_ACTOR_STANDIN_N9_TYPE_INVALID")
    _require_held(type(n10e_bundle) is N10EServedBundle, "N10W_ACTOR_STANDIN_N10E_TYPE_INVALID")

    # 3. Read and verify BOTH actual immutable parent bodies from wire_store + joint compatibility (release, cut, purpose, recipient)
    n9_body = wire_store.require_typed_ref(n9_bundle.n9_ref, frozenset({"N9"}))
    n10e_body = wire_store.require_typed_ref(n10e_bundle.n10e_ref, frozenset({"N10E"}))
    _require_valid(n9_body == dict(n9_bundle.n9_record), "N10W_N9_BODY_MISMATCH")
    _require_valid(n10e_body == dict(n10e_bundle.n10e_record), "N10W_N10E_BODY_MISMATCH")

    _require_held(
        n9_bundle.recipient_id == recipient_id and n10e_bundle.recipient_id == recipient_id,
        "N10W_JOINT_RECIPIENT_MISMATCH",
    )
    _require_held(
        n9_bundle.plan_sha256 == plan_sha256 and n10e_bundle.plan_sha256 == plan_sha256,
        "N10W_JOINT_PLAN_DIGEST_MISMATCH",
    )
    _require_held(
        bool(n9_body.get("evidence"))
        and all(ev.get("consumer_id") == consumer_id and ev.get("use_code") == use_code for ev in n9_body["evidence"])
        and wire_store.has_active_n9(n9_bundle.n9_ref, recipient_id, consumer_id, use_code, plan_sha256),
        "N10W_N9_PARENT_NOT_ISSUED_FOR_RECIPIENT_CONSUMER_AND_PURPOSE",
    )
    _require_held(
        (n10e_bundle.n10e_ref, recipient_id, consumer_id, use_code, plan_sha256) in wire_store._issued_n10e,
        "N10W_N10E_PARENT_NOT_ISSUED_FOR_RECIPIENT_CONSUMER_AND_PURPOSE",
    )
    n9_cut = n9_body["cut"]
    n9_scope = n9_body["scope"]
    _require_held(
        n9_scope["valid_from"] <= n10e_query_time <= n9_scope["valid_to"]
        and n10e_query_time == n9_cut["as_of"] and n10e_query_time <= n9_cut["known_at"],
        f"N10W_WRONG_PARENT_TIME_WINDOW:{n10e_query_time}",
    )

    # Revalidate live G0b grants on BOTH world_root and N10E release_ref BEFORE evaluating or writing
    g0b_registry.validate_use(
        recipient_id=recipient_id,
        consumer_id=consumer_id,
        operation=use_code,
        data_ref=n9_cut["world_root"],
        query_time=n9_cut["as_of"],
        expected_plan_sha256=plan_sha256,
        requested_epoch=authority_epoch,
    )
    g0b_registry.validate_use(
        recipient_id=recipient_id,
        consumer_id=consumer_id,
        operation=use_code,
        data_ref=n10e_body["release_ref"],
        query_time=n10e_query_time,
        expected_plan_sha256=plan_sha256,
        requested_epoch=authority_epoch,
    )

    # Evaluate N10W decision
    eval_bundle = evaluate_n10w_world_conditioned_decision(
        wire_store=wire_store,
        n9_service=n9_service,
        n9_bundle=n9_bundle,
        n10e_bundle=n10e_bundle,
        subject_ref=subject_ref,
        expected_roster_ref=expected_roster_ref,
        actual_roster_ref=actual_roster_ref,
        requested_axes=requested_axes,
        axis_owner_registry=axis_owner_registry,
        consumer_id=consumer_id,
        use_code=use_code,
        plan_sha256=plan_sha256,
        policy_ref=policy_ref,
        authority_epoch=authority_epoch,
        exact_slice_supported=exact_slice_supported,
        requested_walkback_to_conditioners=requested_walkback_to_conditioners,
        walkback_authorized=walkback_authorized,
    )

    # Persist atomically
    env = decision_store.persist_evaluation(
        version_label=version_label,
        request_nonce=request_nonce,
        bundle=eval_bundle,
        wire_store=wire_store,
        g0b_registry=g0b_registry,
        recipient_id=recipient_id,
        data_refs_to_recheck=(n9_cut["world_root"], n10e_body["release_ref"]),
        public_offer=public_offer,
        custodian_authorized=custodian_authorized,
    )
    if consumed_request_nonces is not None:
        consumed_request_nonces.add(request_nonce)
    return {
        "decision_ref": eval_bundle.decision_ref,
        "evaluation_bundle": eval_bundle,
        "persisted_envelope": env,
    }


# ----------------------------------------------------------------------------
# T55: Export All 4 Public Offer Kinds + Reopen & Audit 17-Key Envelope
# ----------------------------------------------------------------------------
def export_public_seam_offer_any_kind(
    *,
    wire_store: TypedWireStore,
    n9_bundle: N9ServedBundle,
    offer_kind: str,
    domain: str,
    public_payload: Mapping[str, Any],
    custodian_authorized: bool = False,
) -> tuple[str, dict[str, Any]]:
    """T55: Export any of the 4 Offer kinds strictly from authorized public inputs with zero inline/transitive private leakage."""
    from PYAT_SEAM_PROPOSED_WIRE_V1 import VALID_OFFER_KINDS, validate_wire_record
    _require_valid(is_strict_bool(custodian_authorized), "CUSTODIAN_AUTHORIZED_BOOL_REQUIRED")
    _require_valid(offer_kind in VALID_OFFER_KINDS, f"INVALID_OFFER_KIND:{offer_kind}")
    n9_rec = validate_n9(dict(n9_bundle.n9_record))
    _require_valid(
        compute_record_ref("N9", n9_rec) == n9_bundle.n9_ref
        and wire_store.require_typed_ref(n9_bundle.n9_ref, frozenset({"N9"})) == n9_rec,
        "PUBLIC_OFFER_N9_RECORD_DRIFT",
    )
    _require_held(
        bool(n9_rec["evidence"]) and all(
            wire_store.has_active_n9(
                n9_bundle.n9_ref, n9_bundle.recipient_id, ev["consumer_id"], ev["use_code"], n9_bundle.plan_sha256
            )
            for ev in n9_rec["evidence"]
        ),
        "PUBLIC_OFFER_REQUIRES_ACTIVE_N9_ISSUANCE",
    )
    cut = dict(n9_rec["cut"])
    _require_valid(cut["edition"] != "INTEGRAL_1", "CANNOT_SERIALIZE_OFFER_INTO_INTEGRAL_1")
    scope = dict(n9_rec["scope"])

    payload_type_map = {
        "PUBLIC_PREMISE": "FactProposal",
        "PUBLIC_ALTERNATIVE": "Alternative",
        "D8_REQUEST": "D8Request",
        "D8_RELEASE": "D8Release",
    }
    rec_type = payload_type_map[offer_kind]
    validated_payload = validate_wire_record(rec_type, dict(public_payload), store=wire_store, custodian_authorized=custodian_authorized)
    proj_ref = compute_record_ref(rec_type, validated_payload)

    offer_cand = {
        "schema": PROPOSED_WIRE_SCHEMA,
        "kind": offer_kind,
        "cut": cut,
        "scope": scope,
        "projection_ref": proj_ref,
        "evidence": list(n9_rec["evidence"]),
        "dependencies": list(n9_rec["dependencies"]),
        "root_lock": dict(WP3_SEALED_ROOT_LOCK),
        "domain": domain,
        "open_conditions": sorted(MANDATORY_DOMAIN_OPEN_CONDITIONS[domain]),
        "join": "NONE",
        "default": "NO_INFERENCE",
        "authority": "REPLAY_ONLY",
        "payload": validated_payload,
    }
    from PYAT_SEAM_PROPOSED_WIRE_V1 import verify_no_inline_or_transitive_private_leakage
    verify_no_inline_or_transitive_private_leakage(
        wire_store,
        offer_cand,
        custodian_authorized=custodian_authorized,
    )
    validated_offer = validate_offer(offer_cand, store=wire_store, custodian_authorized=custodian_authorized)
    offer_ref = wire_store.put("Offer", validated_offer, private_withheld=False, custodian_authorized=custodian_authorized)
    return offer_ref, validated_offer


def reopen_and_audit_17_key_decision_envelope(
    decision_store: VersionedPYATDecisionStore,
    decision_ref: str,
    *,
    g0b_registry: G0bAuthorityRegistry | None = None,
    expected_plan_sha256: str | None = None,
    prefer_warm_cache: bool = False,
    custodian_authorized: bool = False,
    query_time_override: int | None = None,
) -> dict[str, Any]:
    """T55: Reopen & audit the exact 17-key decision envelope on warm or cold paths, verifying CAS, G0b, option linkage & privacy."""
    _require_valid(isinstance(decision_store, VersionedPYATDecisionStore), "DECISION_STORE_REQUIRED")
    _require_valid(is_strict_bool(prefer_warm_cache) and is_strict_bool(custodian_authorized), "STRICT_BOOL_FLAGS_REQUIRED")
    _check_no_symlink_chain(decision_store.store_dir, "cas")
    _check_no_symlink_chain(decision_store.store_dir, "decisions")
    _check_no_symlink_chain(decision_store.store_dir, "issuances")
    if prefer_warm_cache and decision_ref in decision_store._warm_cache:
        p_warm = _check_no_symlink_chain(decision_store.decisions_dir, f"{decision_ref}.json")
        _require_held(p_warm.is_file(), f"PERSISTED_DECISION_NOT_FOUND:{decision_ref}")
        current = _read_store_bytes(p_warm)
        _require_valid(current == decision_store._warm_cache[decision_ref], "WARM_ENVELOPE_DISK_DRIFT")

    res = decision_store.read_decision(
        decision_ref,
        g0b_registry=g0b_registry,
        expected_plan_sha256=expected_plan_sha256,
        prefer_warm_cache=prefer_warm_cache,
        custodian_authorized=custodian_authorized,
    )
    env = res["envelope"]
    _require_valid(set(env.keys()) == ENVELOPE_17_REQUIRED_KEYS and len(env) == 17, "ENVELOPE_NOT_EXACT_17_KEYS")

    if query_time_override is not None:
        _require_valid(is_strict_int(query_time_override), "QUERY_TIME_OVERRIDE_INT_REQUIRED")
        active_reg = decision_store.load_g0b_registry() if g0b_registry is None else g0b_registry
        for dref in env["data_refs_to_recheck"]:
            active_reg.validate_use(
                recipient_id=env["recipient_id"],
                consumer_id=env["consumer_id"],
                operation=env["use_code"],
                data_ref=dref,
                query_time=query_time_override,
                expected_plan_sha256=env["plan_sha256"],
                requested_epoch=env["authority_epoch"],
            )
    return {
        "read_source": res["read_source"],
        "envelope_key_count": len(env),
        "envelope": env,
        "decision_ref": decision_ref,
        "offer_ref": env["offer_ref"],
    }


# ============================================================================
# Order 11 (R22) T59 — Precomputed BoundaryIntegralOffer Compiler, 11 PSR1
# Demands Synthetic Consumer & 365,000+ Tick <= 50us (50,000ns) Benchmark
# Strict Order-5 AST Purity: 0 ast.Assert, 0 ast.Div, 0 float literals, 0 coupled imports
# ============================================================================
_T59_TICK_VIOLATIONS_CV: ContextVar[list[str] | None] = ContextVar("pyat_t59_tick_violations", default=None)
_T59_AUDIT_HOOK_READY: list[bool] = []


def _t59_global_audit_hook(event: str, args: Any) -> None:
    bucket = _T59_TICK_VIOLATIONS_CV.get()
    if bucket is not None and event in ("open", "sqlite3.connect", "subprocess.Popen"):
        bucket.append(event)


def _ensure_t59_tick_audit_hook() -> None:
    if not _T59_AUDIT_HOOK_READY:
        sys.addaudithook(_t59_global_audit_hook)
        _T59_AUDIT_HOOK_READY.append(True)


PSR1_ELEVEN_DEMAND_IDS: tuple[str, ...] = (
    "PSR1:SEAM:01",
    "PSR1:SEAM:02",
    "PSR1:SEAM:03",
    "PSR1:SEAM:04",
    "PSR1:SEAM:05",
    "PSR1:SEAM:06",
    "PSR1:SEAM:07",
    "PSR1:SEAM:08",
    "PSR1:SEAM:09",
    "PSR1:SEAM:10",
    "PSR1:SEAM:11",
)


def compile_boundary_integral_offer_table(
    *,
    decision_store: VersionedPYATDecisionStore,
    wire_store: TypedWireStore,
    g0b_registry: G0bAuthorityRegistry,
    n9_bundle: N9ServedBundle,
    table_version_label: str,
    expiry_cut: int,
    extra_position_keys: Sequence[str] = ("POS_WAGE_TIER1", "POS_SELF_TIER2"),
    custodian_authorized: bool = False,
) -> dict[str, Any]:
    """T59: Compile and atomically persist a versioned BoundaryIntegralOffer lookup table covering all 11 PSR1 demands."""
    from PYAT_SEAM_PROPOSED_WIRE_V1 import (
        CONTRACT0_SCHEMA_PIN,
        CONTRACT1_SCHEMA_PIN,
        validate_boundary_integral_offer_table_doc,
        verify_no_inline_or_transitive_private_leakage,
    )

    _require_valid(isinstance(decision_store, VersionedPYATDecisionStore), "DECISION_STORE_REQUIRED")
    _require_valid(isinstance(wire_store, TypedWireStore), "WIRE_STORE_REQUIRED")
    _require_valid(isinstance(g0b_registry, G0bAuthorityRegistry), "G0B_REGISTRY_REQUIRED")
    _require_valid(isinstance(n9_bundle, N9ServedBundle), "N9_BUNDLE_REQUIRED")
    _require_valid(is_strict_bool(custodian_authorized), "CUSTODIAN_BOOL_REQUIRED")
    _require_valid(is_strict_int(expiry_cut), "EXPIRY_CUT_INT_REQUIRED")
    _store_token(table_version_label, "table_version_label")

    n9_rec = validate_n9(dict(n9_bundle.n9_record))
    _require_valid(
        compute_record_ref("N9", n9_rec) == n9_bundle.n9_ref
        and wire_store.require_typed_ref(n9_bundle.n9_ref, frozenset({"N9"}), public_only=True) == n9_rec,
        "BOUNDARY_COMPILE_N9_DRIFT",
    )
    inv_refs = decision_store._load_invalidated_set()
    n9_constituents = set(decision_store._n9_constituent_refs(n9_rec)) | {n9_bundle.n9_ref}
    _require_held(inv_refs.isdisjoint(n9_constituents), f"BOUNDARY_COMPILE_WORLD_INVALIDATED:{n9_bundle.n9_ref}")
    cut = dict(n9_rec["cut"])
    scope = dict(n9_rec["scope"])
    _require_valid(cut["as_of"] <= expiry_cut, "BOUNDARY_TABLE_ALREADY_EXPIRED_AT_COMPILE")
    use_code = n9_rec["evidence"][0]["use_code"]
    consumer_id = n9_rec["evidence"][0]["consumer_id"]

    g0b_registry.validate_use(
        recipient_id=n9_bundle.recipient_id,
        consumer_id=consumer_id,
        operation=use_code,
        data_ref=cut["world_root"],
        query_time=cut["as_of"],
        expected_plan_sha256=n9_bundle.plan_sha256,
        requested_epoch=g0b_registry.current_epoch,
    )

    _require_valid(
        not isinstance(extra_position_keys, (str, bytes)) and isinstance(extra_position_keys, Sequence),
        "EXTRA_POSITION_KEYS_SEQUENCE_REQUIRED",
    )
    pos_keys = tuple(require_token(p, "position_key") for p in extra_position_keys)
    _require_valid(len(pos_keys) >= 1 and len(set(pos_keys)) == len(pos_keys), "UNIQUE_POSITION_KEYS_REQUIRED")

    entries: list[dict[str, Any]] = []
    entry_hashes: list[str] = []
    place_time_key = f"SITE_MAIN_T{cut['as_of']}"
    for idx, psr1_id in enumerate(PSR1_ELEVEN_DEMAND_IDS, 1):
        for p_idx, pos_k in enumerate(pos_keys, 1):
            opt_id = f"OPT_{psr1_id.replace(':', '_')}_{pos_k}"
            status = "FACILITATED" if ((idx + p_idx) % 2 == 0) else "INHIBITED"
            _, off = export_public_seam_offer_from_n9_and_alternative(
                wire_store=wire_store,
                n9_bundle=n9_bundle,
                public_alternative_option_id=opt_id,
                public_alternative_status=status,
                domain="D3",
            )
            verify_no_inline_or_transitive_private_leakage(wire_store, off, custodian_authorized=custodian_authorized)
            oref = compute_record_ref("Offer", off)
            lk = f"{psr1_id}|{pos_k}|{place_time_key}|{use_code}"
            ent = {
                "lookup_key": lk,
                "psr1_demand_id": psr1_id,
                "position_key": pos_k,
                "place_time_key": place_time_key,
                "use_code": use_code,
                "offer_ref": oref,
                "offer": off,
            }
            entries.append(ent)
            entry_hashes.append(compute_record_ref("BoundaryIntegralEntry", ent))

    entries_merkle = hashlib.sha256("|".join(entry_hashes).encode("utf-8")).hexdigest()
    schema_pins = {
        "contract0_schema_pin": CONTRACT0_SCHEMA_PIN,
        "contract1_schema_pin": CONTRACT1_SCHEMA_PIN,
        "wire_schema": PROPOSED_WIRE_SCHEMA,
        "wp3_root_lock_pin": compute_record_ref("RootLock", dict(WP3_SEALED_ROOT_LOCK)),
    }
    instance_digests = {
        "n9_instance_ref": n9_bundle.n9_ref,
        "world_root_instance_digest": cut["world_root"],
        "entries_merkle_digest": entries_merkle,
    }
    root_body = {
        "table_version_label": table_version_label,
        "valid_from_cut": cut["as_of"],
        "expiry_cut": expiry_cut,
        "schema_pins": schema_pins,
        "instance_digests": instance_digests,
    }
    vroot = compute_record_ref("BoundaryIntegralTableRoot", root_body)
    table_doc = {
        "schema": "PYAT_T59_BOUNDARY_INTEGRAL_OFFER_TABLE@v1",
        "table_version_label": table_version_label,
        "table_version_root": vroot,
        "valid_from_cut": cut["as_of"],
        "expiry_cut": expiry_cut,
        "schema_pins": schema_pins,
        "instance_digests": instance_digests,
        "psr1_demands_covered": list(PSR1_ELEVEN_DEMAND_IDS),
        "entries": entries,
        "dry_run_only": True,
        "actor_credit_earned": 0,
    }
    validated = validate_boundary_integral_offer_table_doc(
        table_doc,
        wire_store=wire_store,
        custodian_authorized=custodian_authorized,
    )
    raw_bytes = canonical_wire_bytes(validated)
    bt_dir = _check_no_symlink_chain(decision_store.store_dir, "boundary_tables")
    bt_dir.mkdir(parents=True, exist_ok=True)
    dst_root = _check_no_symlink_chain(bt_dir, f"{vroot}.json")
    dst_lbl = _check_no_symlink_chain(bt_dir, f"by_label__{table_version_label}.json")
    with _store_transaction(decision_store):
        if dst_lbl.is_file():
            _require_valid(_read_store_bytes(dst_lbl) == raw_bytes, f"BOUNDARY_TABLE_LABEL_REWRITE_FORBIDDEN:{table_version_label}")
        if dst_root.is_file():
            _require_valid(_read_store_bytes(dst_root) == raw_bytes, f"BOUNDARY_TABLE_ROOT_BYTES_DRIFT:{vroot}")
        _atomic_write(dst_root, raw_bytes)
        _atomic_write(dst_lbl, raw_bytes)
    return {
        "table_version_root": vroot,
        "table_version_label": table_version_label,
        "table_bytes": len(raw_bytes),
        "fan_out": len(entries),
        "schema_pins": dict(schema_pins),
        "instance_digests": dict(instance_digests),
        "table_doc": validated,
    }


def load_compiled_boundary_integral_table(
    decision_store: VersionedPYATDecisionStore,
    table_version_root: str,
    *,
    current_cut: int,
    wire_store: TypedWireStore | None = None,
    g0b_registry: G0bAuthorityRegistry | None = None,
    recipient_id: str | None = None,
    expected_plan_sha256: str | None = None,
) -> dict[str, Any]:
    """T59: Cold-load a compiled BoundaryIntegralOffer table from disk, enforcing version root, expiry, G0b revocation, and world recalls."""
    import time as _t59_time
    from PYAT_SEAM_PROPOSED_WIRE_V1 import validate_boundary_integral_offer_table_doc

    _require_valid(isinstance(decision_store, VersionedPYATDecisionStore), "DECISION_STORE_REQUIRED")
    require_hex64(table_version_root, "table_version_root")
    _require_valid(is_strict_int(current_cut), "CURRENT_CUT_INT_REQUIRED")

    t0 = _t59_time.perf_counter_ns()
    bt_dir = _check_no_symlink_chain(decision_store.store_dir, "boundary_tables")
    p = _check_no_symlink_chain(bt_dir, f"{table_version_root}.json")
    _require_held(p.is_file(), f"BOUNDARY_TABLE_NOT_FOUND:{table_version_root}")
    raw = _read_store_bytes(p)
    doc = parse_canonical_wire_bytes(raw)
    validated = validate_boundary_integral_offer_table_doc(doc)
    _require_valid(validated["table_version_root"] == table_version_root, "BOUNDARY_TABLE_ROOT_DRIFT")
    _require_held(
        validated["valid_from_cut"] <= current_cut <= validated["expiry_cut"],
        f"BOUNDARY_TABLE_STALE_OR_EXPIRED:{current_cut}",
    )

    lbl_p = _check_no_symlink_chain(bt_dir, f"by_label__{validated['table_version_label']}.json")
    _require_valid(lbl_p.is_file() and _read_store_bytes(lbl_p) == raw, "BOUNDARY_TABLE_LABEL_INDEX_DRIFT")

    first_off = validated["entries"][0]["offer"]
    inv_refs = decision_store._load_invalidated_set()
    all_constituents = {
        validated["instance_digests"]["n9_instance_ref"],
        validated["instance_digests"]["world_root_instance_digest"],
        table_version_root,
    }
    for ent in validated["entries"]:
        off = ent["offer"]
        if isinstance(off, Mapping):
            for ev in off.get("evidence", ()):
                if isinstance(ev, Mapping):
                    for ev_k in ("release_ref", "source_ref", "grant_ref", "supersession_ref"):
                        ev_v = ev.get(ev_k)
                        if type(ev_v) is str:
                            all_constituents.add(ev_v)
            for dep in off.get("dependencies", ()):
                if isinstance(dep, Mapping):
                    dep_v = dep.get("ref")
                    if type(dep_v) is str:
                        all_constituents.add(dep_v)
    _require_held(inv_refs.isdisjoint(all_constituents), f"BOUNDARY_TABLE_WORLD_INVALIDATED:{table_version_root}")
    if wire_store is not None:
        _require_valid(isinstance(wire_store, TypedWireStore), "WIRE_STORE_REQUIRED")
        n9_inst = validated["instance_digests"]["n9_instance_ref"]
        n9_g = wire_store._world_read_guards.get(n9_inst)
        if n9_g is not None:
            n9_g()
        _require_held(
            n9_inst not in wire_store._withdrawn_n9_refs
            and wire_store._withdrawn_sources.isdisjoint(wire_store._n9_claim_sources.get(n9_inst, ())),
            f"BOUNDARY_TABLE_WIRE_N9_WITHDRAWN:{n9_inst}",
        )

    active_reg = decision_store.load_g0b_registry() if g0b_registry is None else g0b_registry
    saved_reg = decision_store.load_g0b_registry()
    _require_allowed(active_reg.extends(saved_reg), "STALE_READER_REGISTRY_ON_BOUNDARY_TABLE")
    ev0 = first_off["evidence"][0]
    rec_id = recipient_id if recipient_id is not None else "recipient-caller"
    if recipient_id is not None:
        active_reg.validate_use(
            recipient_id=rec_id,
            consumer_id=ev0["consumer_id"],
            operation=ev0["use_code"],
            data_ref=validated["instance_digests"]["world_root_instance_digest"],
            query_time=current_cut,
            expected_plan_sha256=expected_plan_sha256,
            requested_epoch=active_reg.current_epoch,
        )

    index_map = {ent["lookup_key"]: ent for ent in validated["entries"]}
    cold_load_ns = _t59_time.perf_counter_ns() - t0
    return {
        "table_version_root": table_version_root,
        "cold_load_ns": cold_load_ns,
        "table_bytes": len(raw),
        "fan_out": len(index_map),
        "index_map": index_map,
        "table_doc": validated,
    }


def exercise_psr1_eleven_demands_and_benchmark_50us(
    *,
    decision_store: VersionedPYATDecisionStore,
    wire_store: TypedWireStore,
    g0b_registry: G0bAuthorityRegistry,
    table_version_root: str,
    current_cut: int,
    recipient_id: str,
    expected_plan_sha256: str,
    schedule_ticks: int = 365_000,
    max_p99_ns: int = 50_000,
) -> dict[str, Any]:
    """T59: Exercise all 11 PSR1 demands against direct boundary evaluation and benchmark >=365,000 synthetic ticks under <=50,000ns (50us) with 0 I/O or solver calls."""
    import time as _t59_time

    _require_valid(is_strict_int(schedule_ticks) and schedule_ticks >= 365_000, "SCHEDULE_TICKS_AT_LEAST_365000_REQUIRED")
    _require_valid(is_strict_int(max_p99_ns) and max_p99_ns > 0, "MAX_P99_NS_POSITIVE_INT_REQUIRED")

    loaded = load_compiled_boundary_integral_table(
        decision_store,
        table_version_root,
        current_cut=current_cut,
        wire_store=wire_store,
        g0b_registry=g0b_registry,
        recipient_id=recipient_id,
        expected_plan_sha256=expected_plan_sha256,
    )
    idx_map: dict[str, dict[str, Any]] = loaded["index_map"]
    table_doc = loaded["table_doc"]

    # 1. Compare precomputed lookup semantics to direct Offer validation/computation across all 11 PSR1 demands
    psr1_parity: dict[str, bool] = {}
    all_keys = sorted(idx_map.keys())
    for psr1_id in PSR1_ELEVEN_DEMAND_IDS:
        matching_keys = [k for k in all_keys if k.startswith(psr1_id + "|")]
        _require_valid(len(matching_keys) > 0, f"MISSING_PSR1_KEY:{psr1_id}")
        k0 = matching_keys[0]
        pre_ent = idx_map[k0]
        direct_validated = validate_offer(dict(pre_ent["offer"]), store=wire_store, custodian_authorized=False)
        direct_ref = compute_record_ref("Offer", direct_validated)
        _require_valid(direct_ref == pre_ent["offer_ref"] and direct_validated == pre_ent["offer"], f"LOOKUP_SEMANTIC_DRIFT:{psr1_id}")
        psr1_parity[psr1_id] = True

    # 2. Build declared 365,000+ synthetic tick schedule (including deterministic intentional miss probes)
    miss_key = "PSR1:SEAM:01|UNDECLARED_POS|SITE_NONE|UNISSUED_USE"
    ring: list[str] = list(all_keys) + [miss_key]
    ring_len = len(ring)
    schedule: list[str] = [ring[i % ring_len] for i in range(schedule_ticks)]

    # 3. Execute O(1) precomputed tick loop with audit-hook guard forbidding per-tick disk/DB/Parquet/solver opens
    _ensure_t59_tick_audit_hook()
    per_tick_violations: list[str] = []
    latencies_ns: list[int] = [0] * schedule_ticks
    hits = 0
    misses = 0
    perf_ns = _t59_time.perf_counter_ns
    get_fn = idx_map.get
    cv_tok = _T59_TICK_VIOLATIONS_CV.set(per_tick_violations)
    try:
        for i in range(schedule_ticks):
            t_start = perf_ns()
            found = get_fn(schedule[i])
            t_end = perf_ns()
            latencies_ns[i] = t_end - t_start
            if found is not None:
                hits += 1
            else:
                misses += 1
    finally:
        _T59_TICK_VIOLATIONS_CV.reset(cv_tok)

    _require_valid(not per_tick_violations, f"PER_TICK_IO_OR_DB_READ_FORBIDDEN:{per_tick_violations[:3]}")
    _require_valid(hits > 0 and misses > 0 and (hits + misses) == schedule_ticks, "SCHEDULE_HIT_MISS_ACCOUNTING_MISMATCH")

    sorted_ns = sorted(latencies_ns)
    p50_ns = sorted_ns[(schedule_ticks * 50) // 100]
    p95_ns = sorted_ns[(schedule_ticks * 95) // 100]
    p99_ns = sorted_ns[(schedule_ticks * 99) // 100]
    max_ns = sorted_ns[-1]
    _require_valid(p99_ns <= max_p99_ns, f"BOUNDARY_50US_TARGET_EXCEEDED:p99_ns={p99_ns}>{max_p99_ns}")

    return {
        "table_version_root": table_version_root,
        "schema_pins": dict(table_doc["schema_pins"]),
        "instance_digests": dict(table_doc["instance_digests"]),
        "psr1_demands_exercised_11": list(PSR1_ELEVEN_DEMAND_IDS),
        "lookup_matches_precomputation_all_11": all(psr1_parity.values()) and len(psr1_parity) == 11,
        "cold_load_ns": loaded["cold_load_ns"],
        "table_bytes": loaded["table_bytes"],
        "fan_out": loaded["fan_out"],
        "schedule_ticks": schedule_ticks,
        "hit_count": hits,
        "miss_count": misses,
        "p50_ns": p50_ns,
        "p95_ns": p95_ns,
        "p99_ns": p99_ns,
        "max_ns": max_ns,
        "within_50us_p99_target": p99_ns <= 50_000,
        "per_tick_io_or_solver_calls": len(per_tick_violations),
        "dry_run_only": True,
        "actor_credit_earned": 0,
    }


# ============================================================================
# Order 12 (R24) T61 — Declared Joint-Sensitive N9/N10E/N10W Twin Experiment
# Strict Order-5 AST Purity: 0 ast.Assert, 0 ast.Div, 0 float literals
# ============================================================================
def _t61_joint_read(arm_dir, members):
    """Read a declared source-free contrast through the existing empirical owners.

    No observed outcome or empirical release is input. All legs use the same
    finite binary design. Only its aggregate value can reach this local probe.
    """
    from PYAT_OPERATOR_COLD_FF01_WELD import (
        build_synthetic_binary_estate_and_workload, extract_external_root_pin_for_custodian,
        receive_ff01_from_cold_country_product, _synthetic_authority, _mk_synthetic_ref,
    )
    from rawlsing_next.pre553_saved_durable_delivery import execute_publish_saved, open_saved_product
    from rawlsing_next.pre553_s04_observed_research import derive_e0_f1_typed_incidence
    from rawlsing_next.pre553_s04_first_consumer import F03DirectionalAtomSeal, publish_v551_direct_signed_atoms
    from rawlsing_next.field_forge_observed_research import publish_v552_structural_pressure
    from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
    from rawlsing_next.pre553_s04_i05_reception import V551JComponentCertification, issue_v551j_joint_packet
    from rawlsing_next.pre553_s04_field_forge_v3_bridge import join_v552j_independent_legs
    from rawlsing_next.pre553_analytical_composition import read_v552j_at_v553_first_consumer
    from rawlsing_next.pre553_s04_ff01_consumer import receive_v551j_at_ff01
    from UNIVERSAL_EVIDENCE_INTERFACE import Source, Entity, EvidenceFabric, Bundle, observe
    from UNIVERSAL_INQUIRY_ENGINE import inquiry_record
    import json

    tag = "T61_SOURCEFREE"
    data = [{"X": int(x), "Y": int(y), "Z": 1} for _, (x, y) in sorted(members.items())]
    n = len(data)
    fx = build_synthetic_binary_estate_and_workload(
        tag=tag, rows=data, variables=("X", "Y", "Z"), estate_root=arm_dir.joinpath("estate"),
        joint_targets=("X", "Y"), conditional_target="X", conditional_filters={"Z": 1})
    pub = execute_publish_saved(fx["workload"], fx["resolver"], host=fx["host"], purpose=fx["purpose"],
                                saved_admission_factory=fx["make_admission"], root_dir=arm_dir.joinpath("product"))
    cold = open_saved_product(pub.receipt.root_path, expected_root=pub.receipt.root_identity,
                              expected_release_ref=fx["estate_receipt"].reconstructed_v1_release_ref,
                              expected_saved_manifest_sha256=fx["estate_receipt"].manifest_sha256,
                              workload=fx["workload"], resolver=fx["resolver"], host=fx["host"], purpose=fx["purpose"])
    pin = extract_external_root_pin_for_custodian(cold, fx["joint_query"].ref)
    first = receive_ff01_from_cold_country_product(cold, external_root=pin, conditioner_index=0)
    _require_valid(not first.native_milestone_credit and first.i03_calls_during_reception == 0,
                   "T61_SOURCEFREE_FF01_SCOPE_REQUIRED")
    unary = fx["cond_query"]
    e0 = derive_e0_f1_typed_incidence(query=unary, execution=cold._queries[unary.ref.key],
                                     declared_substantive_menu=("0", "1"), scope_grain="POOLED_WAVE")
    counts = {str(c["menu_value"]): c["raw_count"] for c in e0.material()["substantive_cells"]}
    seals = tuple(F03DirectionalAtomSeal(value, (tag, "edition", "X", value, "contrast", "binary"),
                                         direction, _mk_synthetic_ref("F03", tag + value))
                  for value, direction in (("0", "NEGATIVE_OPPOSED"), ("1", "POSITIVE_ALIGNED")))
    atoms = publish_v551_direct_signed_atoms(e0_incidence_receipt=e0, f03_directional_seals=seals,
                                             cell_support_counts=counts, excluded_audit_reasons={})
    scope = {"source_id": tag, "edition_sha256": fx["record"].source_sha256, "partition_id": "LOCAL",
             "authority_epoch": "E1", "risk_set_id": "BINARY_DESIGN"}
    pressure = publish_v552_structural_pressure(v551_packet=atoms, scope_binding=scope,
        denominator_vector=dict.fromkeys(("raw_universe_n", "eligible_frame_n", "asked_n", "answered_complete_case_n",
                                          "conditioned_stratum_n"), n))
    auth = tuple(_synthetic_authority(tag + name, "TARGET_USE_PERMISSION",
                                      families=("EmpiricalFact@1.0.0",), tag=tag) for name in ("X", "Y"))
    components = tuple(V551JComponentCertification(name, i, auth[i].authority_ref, n)
                       for i, name in enumerate(("X", "Y")))
    joint = issue_v551j_joint_packet(
        ordered_components=components, outside_family_conditioners=("Z",), e0_parent_ref=e0.ref,
        e2_parent_ref=first.s04_knowledge_ref, respondent_joint_membership=members, scope_binding=scope,
        authority_registry=AuthorityRegistry(auth), five_risk_columns=dict.fromkeys((
            "raw_universe_n", "eligible_frame_n", "co_asked_n", "co_answered_joint_n", "outside_conditioned_n"), n))
    joined = join_v552j_independent_legs(pressure_leg=pressure, joint_leg=joint)
    read = read_v552j_at_v553_first_consumer(v552j_packet=joined, expected_pressure_leg_ref=pressure.ref,
                                            expected_joint_leg_ref=joint.ref)
    _require_valid(bool(read.material()["receiving_value_digest"]), "T61_MISSING_JOINT_READ")
    ingress = receive_v551j_at_ff01(v551j_packet=joint, original_root_pin=first.s04_knowledge_ref)
    cells = ingress.semantic_projection()["supported_cells"]
    cold_cells = {tuple(map(str, row["cell"])): row["raw_support"]
                  for row in first.ff01.semantic_projection()["complete_cells"] if row["raw_support"]}
    _require_valid(cells == joined.material()["attached_v551j_aggregate_cell_counts"]
                   and {tuple(json.loads(k)): v for k, v in cells.items()} == cold_cells,
                   "T61_COLD_JOINT_AND_FF_DISAGREE")

    # Inquire on the bounded FF cell multiset, not respondent identifiers.
    src = Source("GENERATED", tag, "FF01", ingress.content_hash, "TEST_ONLY_SOURCEFREE")
    obs = []
    for cell, count in sorted(cells.items()):
        x, y = json.loads(cell)
        for idx in range(count):
            obj = Entity("trial", cell + "-" + str(idx))
            obs.extend((observe("X", obj, x, src, "X"), observe("Y", obj, y, src, "Y")))
    fabric = EvidenceFabric.empty().admit(Bundle(tag, src, tuple(obs)))
    report = inquiry_record(fabric, "trial", conditions_per_law=1, min_support=1)
    by_x = {law.conditions[0][1]: dict(law.values) for law in report.laws
            if law.target == "Y" and law.conditions[0][0] == "X"}
    total = sum(sum(row.values()) for row in by_x.values())
    concordant = sum(row.get(x, 0) for x, row in by_x.items())
    _require_valid(total == n and sum(counts.values()) == n, "T61_INQUIRY_COVERAGE_MISMATCH")
    return concordant, total, {"sourcefree_manifest": fx["estate_receipt"].manifest_sha256,
        "cold_ff01": first.ff01.content_hash, "pressure": pressure.content_hash, "v552j": joined.content_hash,
        "first_read": read.material()["receiving_value_digest"], "joint_ff01": ingress.content_hash,
        "inquiry": report.snapshot_digest, "agreement": concordant, "denominator": total}


def execute_joint_sensitive_n9_n10w_twin_experiment(
    *,
    work_dir: Path,
    external_archive_root: Path,
    query_as_of_clock: int = 2006,
    query_known_at_clock: int = 2008,
    used_matched_survey_outcomes_as_input: bool = False,
) -> dict[str, Any]:
    """T61: Run declared joint-parity twin experiment through N9, N10E, N10W, local Offer, dual clocks, cold disk reopen, and dependency-removal refusal."""
    from PYAT_SEAM_PROPOSED_WIRE_V1 import verify_end_to_end_reader_offer_value_isolation

    _require_valid(isinstance(work_dir, Path) and isinstance(external_archive_root, Path), "PATH_ARGS_REQUIRED")
    _require_valid(is_strict_bool(used_matched_survey_outcomes_as_input), "STRICT_BOOL_REQUIRED")
    _require_valid(not used_matched_survey_outcomes_as_input, "MATCHED_SURVEY_OUTCOMES_AS_INPUT_FORBIDDEN")
    _require_valid(
        is_strict_int(query_as_of_clock) and is_strict_int(query_known_at_clock) and query_as_of_clock <= query_known_at_clock,
        "VALID_DUAL_CLOCKS_REQUIRED",
    )

    _require_valid(2002 <= query_as_of_clock <= query_known_at_clock <= 2022, "T61_EXPIRED_OR_FUTURE_SCOPE")
    _check_no_symlink_chain(work_dir, "arm_baseline")
    work_dir.mkdir(parents=True, exist_ok=True)
    world_root = _sha256_json({"world": "T61_DECLARED_EXPERIMENT_WORLD"})
    rel_hash = _sha256_json({"release": "T61_DECLARED_RELEASE_SRC03"})
    plan_sha = _sha256_json({"plan": "T61_DECLARED_EXPERIMENT_PLAN"})
    recipient_id = "T61_READER"
    consumer_id = "T61_CONSUMER"
    use_code = "T61_JOINT_EXPERIMENT"

    def _run_arm(arm_tag: str, members, extra_unrelated_note: str | None = None) -> dict[str, Any]:
        arm_dir = _check_no_symlink_chain(work_dir, arm_tag)
        for child in ("estate", "product", "store"):
            _check_no_symlink_chain(arm_dir, child)
        majority_count, denom, evidence = _t61_joint_read(arm_dir, members)
        arm_dir.mkdir(parents=True, exist_ok=True)
        reg = G0bAuthorityRegistry(frozenset({"ISSUER_T61"}))
        grant = G0bAuthorityRecord(
            "GRANT_T61_MAIN",
            "ISSUER_T61",
            recipient_id,
            consumer_id,
            (use_code,),
            (world_root, rel_hash),
            2002,
            2022,
            plan_sha,
            1,
            "ALLOW",
        )
        reg.add_record(grant)
        editions = {(world_root, "spring"): _sha256_json(["edition", "spring"])}
        wire = TypedWireStore()
        if extra_unrelated_note is not None:
            # Write an unrelated public Axis in wire_store proving unrelated state does not perturb N9/N10W/Offer!
            wire.put(
                "Axis",
                {
                    "axis_id": "UNRELATED_AXIS",
                    "state": "PRESENT",
                    "owner_ref": _sha256_json({"unrel_own": extra_unrelated_note}),
                    "value_ref": _sha256_json({"unrel_val": extra_unrelated_note}),
                },
            )
        svc = N9WorldService(
            external_archive_root=external_archive_root,
            wire_store=wire,
            g0b_registry=reg,
            registered_editions=editions,
        )
        pos = build_bhr_household_earner_position_input(jurisdiction_iso3="BHR", release_hash=rel_hash)
        fact = svc.register_issued_position(pos)
        rules = (
            N9WorldRuleSpec(
                rule_id="clinic_rule",
                domain="D3",
                jurisdiction="BHR",
                effective_from=2002,
                effective_to=2022,
                known_from=2002,
                modality="MATERIAL_OPPORTUNITY",
                effect_kind="FACILITATE_OPTION",
                target_option_id="OPT_PUBLIC_CLINIC_RELIEF",
            ),
            N9WorldRuleSpec(
                rule_id="credit_rule",
                domain="D3",
                jurisdiction="BHR",
                effective_from=2002,
                effective_to=2022,
                known_from=2002,
                modality="MATERIAL_OPPORTUNITY",
                effect_kind="FACILITATE_OPTION",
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
                "duration": 70,
                "refusal_consequence_ref": _sha256_json("hold_t61"),
                "warrant_ref": _sha256_json("warrant_t61"),
            }
        }
        rights["credit_line"] = dict(rights["public_clinic"], object_id="credit_line",
                                     warrant_ref=_sha256_json("local_credit_warrant"))
        store = VersionedPYATDecisionStore(arm_dir.joinpath("store"))
        store.save_g0b_registry(reg)
        asm = DataDrivenN9WorldAssembler(svc, store)
        man = GeneralWorldAssemblyManifest(
            world_id="t61_island",
            world_root=world_root,
            edition_id="spring",
            edition_epoch=1,
            jurisdiction_iso3="BHR",
            as_of=query_as_of_clock,
            known_at=query_known_at_clock,
            recipient_id=recipient_id,
            consumer_id=consumer_id,
            use_code=use_code,
            plan_sha256=plan_sha,
            selected_release_windows={"source-7": (2002, 2022)},
            material_inputs={"service": "open", "weights": {"first": [1, 3]}},
            selected_parent_digests={"F5": _sha256_json("load_t61")},
            constituent_source_ids=("slice-alpha", "slice-beta"),
        )
        n9_b = asm.assemble_and_serve_general_world(
            man,
            position_candidate=fact,
            position_input_for_replay=pos,
            rules=rules,
            rights_by_object=rights,
        )["served_bundle"]

        contra_count = denom - majority_count
        prefix = ("day", "zone")
        pred_h = _sha256_json({"prefix": list(prefix)})
        q_h = _sha256_json(["t61_joint_req", list(prefix), evidence["inquiry"]])
        prod_bytes = canonical_wire_bytes({"scope": list(prefix), "balance": [majority_count, contra_count]})
        risk_spec = {"n": denom, "conds": list(prefix)}
        adm = QualifiedN10EAdmissionRecord(
            admission_id="slice-" + q_h[:12],
            wave_id="SRC03",
            query_hash=q_h,
            risk_set_digest=_sha256_json(risk_spec),
            release_hash=rel_hash,
            use_code=use_code,
            grant_id=grant.grant_id,
            target_ids=("q103",),
            conditioner_ids=prefix,
            modifier_ids=("scale_a",),
            condition_predicate_hash=pred_h,
            consumer_id=consumer_id,
            recipient_id=recipient_id,
            product_digest=_sha256_bytes(prod_bytes),
            active_family_ids=("F4", "F8"),
            ballot_id="edition-7-ballot",
            branch_id="visited",
        )
        maj_q = make_q(majority_count, denom)
        con_q = make_q(contra_count, denom)
        n10e_b = serve_qualified_noncanary_n10e_slice(
            admission_record=adm,
            slice_cells={"1": majority_count, "4": contra_count},
            slice_denominator=denom,
            negative_partition={"DK_98": 0},
            minority_branches={
                "MAJORITY_GOOD_NATION_GOOD_FAMILY": {"count": majority_count, "denominator": denom, "mass_q": maj_q},
                "CONTRADICTORY_GOOD_NATION_BAD_FAMILY": {"count": contra_count, "denominator": denom, "mass_q": con_q},
            },
            product_bytes_or_digest=prod_bytes,
            risk_set_spec=risk_spec,
            wire_store=wire,
            g0b_registry=reg,
            plan_sha256=plan_sha,
            recipient_id=recipient_id,
            consumer_id=consumer_id,
            use_code=use_code,
            query_hash=q_h,
            release_hash=rel_hash,
            expected_target_ids=adm.target_ids,
            expected_conditioner_ids=prefix,
            expected_modifier_ids=adm.modifier_ids,
            expected_condition_predicate_hash=pred_h,
            expected_ballot_id=adm.ballot_id,
            expected_branch_id=adm.branch_id,
            query_time=query_as_of_clock,
        )
        ax_reg = LazyAxisOwnerRegistry({"bearer": AxisOwnerStateSpec("bearer", "PRESENT", "HOUSEHOLD_PRIMARY_EARNER")})
        joined = join_and_persist_n10w_service_decision(
            decision_store=store,
            wire_store=wire,
            n9_service=svc,
            g0b_registry=reg,
            version_label="v_t61",
            n9_bundle=n9_b,
            n10e_bundle=n10e_b,
            subject_ref=_sha256_json("seat_t61"),
            expected_roster_ref=_sha256_json("roster_t61"),
            actual_roster_ref=_sha256_json("roster_t61"),
            requested_axes=("bearer",),
            axis_owner_registry=ax_reg,
            recipient_id=recipient_id,
            consumer_id=consumer_id,
            use_code=use_code,
            plan_sha256=plan_sha,
            policy_ref=_sha256_json("policy_t61"),
            authority_epoch=1,
            n10e_query_time=query_as_of_clock,
            request_nonce="nonce_t61",
        )
        # Cold disk reopen via fresh store instance (prefer_warm_cache=False)
        cold_store = VersionedPYATDecisionStore(store.store_dir)
        cold_env = reopen_and_audit_17_key_decision_envelope(
            cold_store,
            joined["decision_ref"],
            g0b_registry=reg,
            expected_plan_sha256=plan_sha,
            prefer_warm_cache=False,
        )
        # Read the alternative actually selected by the existing N10W
        # threshold rule. No direct count-to-Offer shortcut is permitted.
        _require_valid(cold_env["read_source"] == "COLD_DISK" and cold_env["envelope_key_count"] == 17
                       and cold_env["decision_ref"] == joined["decision_ref"], "T61_COLD_REPLAY_REQUIRED")
        envelope = cold_env["envelope"]
        option = "OPT_FORMAL_CREDIT_BUFFER"
        derived_status = envelope["reader_outcome"]["option_statuses"][option]
        _require_valid(derived_status == ("FACILITATED" if 2 * majority_count >= denom else "COSTLY"),
                       "T61_REPLAYED_DECISION_DISAGREES_WITH_PREDICTED_ALTERNATIVE")
        offer_ref, offer_doc = export_public_seam_offer_from_n9_and_alternative(
            wire_store=wire,
            n9_bundle=n9_b,
            public_alternative_option_id=option,
            public_alternative_status=derived_status,
            domain="D3",
        )
        return {
            "wire": wire,
            "store": store,
            "reg": reg,
            "n9_bundle": n9_b,
            "n10e_bundle": n10e_b,
            "joined": joined,
            "cold_env": cold_env,
            "offer_ref": offer_ref,
            "offer_doc": offer_doc,
            "joint_evidence": evidence,
        }

    # Hold both one-dimensional margins at 12/11. Exchange pairings only.
    left = "0" * 12 + "1" * 11
    design = {str(i): pair for i, pair in enumerate(zip(left, "0"*10 + "1"*2 + "0"*2 + "1"*9))}
    alternate = {str(i): pair for i, pair in enumerate(zip(left, "0"*3 + "1"*9 + "0"*9 + "1"*2))}
    base_arm = _run_arm("arm_baseline", design)
    twin_arm = _run_arm("arm_parity_twin", alternate)
    equiv_arm = _run_arm("arm_equivalent", dict(reversed(tuple(design.items()))))
    unrel_arm = _run_arm("arm_unrelated", design, "UNRELATED_EXTRA_AXIS")
    arms = (base_arm, twin_arm, equiv_arm, unrel_arm)
    decisions = tuple(arm["cold_env"]["decision_ref"] for arm in arms)
    _require_valid(decisions[0] == decisions[2] == decisions[3] and decisions[0] != decisions[1],
                   "T61_DECISION_INVARIANCE_VIOLATION")
    _require_valid(len({arm["n9_bundle"].n9_ref for arm in arms}) == 1,
                   "T61_FIXED_N9_PARENT_DRIFT")

    iso_proof = verify_end_to_end_reader_offer_value_isolation(
        base_arm["wire"],
        baseline_offer=base_arm["offer_doc"],
        parity_twin_offer=twin_arm["offer_doc"],
        equivalent_input_offer=equiv_arm["offer_doc"],
        unrelated_input_offer=unrel_arm["offer_doc"],
        query_as_of_clock=query_as_of_clock,
        query_known_at_clock=query_known_at_clock,
        used_matched_survey_outcomes_as_input=used_matched_survey_outcomes_as_input,
    )

    # Remove/invalidate one dependency on baseline store and verify cold reopen refuses!
    base_arm["store"].invalidate_dependency_and_descendants(base_arm["n9_bundle"].n9_ref)
    dependency_removal_refused = False
    try:
        fresh_after_inv = VersionedPYATDecisionStore(base_arm["store"].store_dir)
        reopen_and_audit_17_key_decision_envelope(
            fresh_after_inv,
            base_arm["joined"]["decision_ref"],
            g0b_registry=base_arm["reg"],
            expected_plan_sha256=plan_sha,
            prefer_warm_cache=False,
        )
    except N9N10WHoldError:
        dependency_removal_refused = True
    _require_valid(dependency_removal_refused, "DEPENDENCY_REMOVAL_DID_NOT_REFUSE")

    return {
        "schema": "PYAT_T61_JOINT_SENSITIVE_TWIN_EXPERIMENT@v1",
        "query_as_of_clock": query_as_of_clock,
        "query_known_at_clock": query_known_at_clock,
        "cold_envelope_key_counts": [arm["cold_env"]["envelope_key_count"] for arm in arms],
        "baseline_decision_ref": base_arm["joined"]["decision_ref"],
        "parity_twin_decision_ref": twin_arm["joined"]["decision_ref"],
        "equivalent_decision_ref": equiv_arm["joined"]["decision_ref"],
        "unrelated_decision_ref": unrel_arm["joined"]["decision_ref"],
        "cold_replay_verified": all(arm["cold_env"]["read_source"] == "COLD_DISK" and
                                    arm["cold_env"]["envelope_key_count"] == 17 for arm in arms),
        "dependency_removal_refused": True,
        "offer_value_isolation": iso_proof,
        "sourcefree_joint_evidence": [arm["joint_evidence"] for arm in arms],
    }

if __name__ == "__main__":
    raise SystemExit(_cli_main())
