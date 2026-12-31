"""Governed source-backed positioned-subject possibility + specificity walkback.

Separate learned-world service: PRE553 exact queries are never broadened.
A broader slice can appear only in an explicit PROXY lane with authority,
specificity loss, provenance, and deterministic replay.

PROXY != EXACT FACT != ACTOR BELIEF.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Iterable, Mapping

from rawlsing_next.pre553_empirical_objects import (
    AuthorityRef, ExactRef, Pre553IntegrityError, canonicalize, semantic_hash,
)

CONTRACT_ID = "SOURCE_BACKED_POSITIONED_SUBJECT_POSSIBILITY@1.0.0"
QUERY_CONTRACT_ID = "POSITIONED_SUBJECT_EMPIRICAL_POSSIBILITY_QUERY@1"
FIELD_CONTRACT_ID = "POSITIONED_SUBJECT_EMPIRICAL_POSSIBILITY_FIELD@1"
MODEL_RULE_ID = "POSITIONED_SUBJECT_EXACT_CONDITIONAL_WITH_GOVERNED_WALKBACK@1.0.0"
MODEL_ALGORITHM_ID = "EXACT_CONDITIONAL_LOOKUP__NO_SMOOTHING_INTERPOLATION_OR_EXTRAPOLATION"
EVIDENCE_STATES = frozenset({"SUPPORTED", "UNDERPOWERED", "VALID_EMPTY", "UNRESOLVED", "NONCOMPARABLE", "UNAVAILABLE"})
RESULT_STATES = frozenset({"EXACT_SUPPORTED", "EXACT_UNRESOLVED_PROXY_AVAILABLE", "UNRESOLVED", "VALID_EMPTY", "NONCOMPARABLE", "FAIL_CLOSED"})
EPISTEMIC_CEILING = (
    "PROXY != EXACT FACT != ACTOR BELIEF",
    "EMPIRICAL_POSSIBILITY != INDIVIDUAL_PREDICTION",
    "EMPIRICAL_POSSIBILITY != NORMATIVE_RECOMMENDATION",
    "GENERATED_SUBJECT_FACT_IS_QUERY_CRITERION_NOT_UPSTREAM_OWNED_FACT",
)


class PositionedSubjectPossibilityError(Pre553IntegrityError):
    pass


def _text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise PositionedSubjectPossibilityError(f"{name} must be non-empty string")
    out = value.strip()
    if out.lower() in {"latest", "default", "nearest", "fuzzy", "*"}:
        raise PositionedSubjectPossibilityError(f"{name} may not be mutable/fuzzy")
    return out


def _ids(values: Iterable[str], name: str, *, allow_empty: bool = False) -> tuple[str, ...]:
    out = tuple(sorted({_text(v, name) for v in values}))
    if not out and not allow_empty:
        raise PositionedSubjectPossibilityError(f"{name} may not be empty")
    return out


def _refs(values: Iterable[ExactRef]) -> tuple[ExactRef, ...]:
    values = tuple(values)
    if any(not isinstance(v, ExactRef) for v in values):
        raise PositionedSubjectPossibilityError("expected ExactRef")
    return tuple(sorted(set(values), key=lambda v: v.key))


def _auths(values: Iterable[AuthorityRef]) -> tuple[AuthorityRef, ...]:
    values = tuple(values)
    if any(not isinstance(v, AuthorityRef) for v in values):
        raise PositionedSubjectPossibilityError("expected AuthorityRef")
    return tuple(sorted(set(values), key=lambda v: v.key))


def _mat(value: Any) -> Any:
    return canonicalize(value)


@dataclass(frozen=True)
class ConditionerBinding:
    binding_id: str
    subject_fact_ref: ExactRef
    empirical_coordinate_ref: ExactRef
    comparability_authority_ref: AuthorityRef
    source_universe_ref: ExactRef
    release_ref: ExactRef
    effective_time_or_interval: Any

    def __post_init__(self) -> None:
        object.__setattr__(self, "binding_id", _text(self.binding_id, "binding_id"))
        if not all(isinstance(v, ExactRef) for v in (self.subject_fact_ref, self.empirical_coordinate_ref, self.source_universe_ref, self.release_ref)):
            raise PositionedSubjectPossibilityError("conditioner exact refs required")
        if not isinstance(self.comparability_authority_ref, AuthorityRef):
            raise PositionedSubjectPossibilityError("positive comparability authority ref required")
        _mat(self.effective_time_or_interval)

    def material(self) -> Mapping[str, Any]:
        return {
            "binding_id": self.binding_id,
            "subject_fact_ref": self.subject_fact_ref.as_dict(),
            "empirical_coordinate_ref": self.empirical_coordinate_ref.as_dict(),
            "comparability_authority_ref": self.comparability_authority_ref.as_dict(),
            "source_universe_ref": self.source_universe_ref.as_dict(),
            "release_ref": self.release_ref.as_dict(),
            "effective_time_or_interval": _mat(self.effective_time_or_interval),
        }


@dataclass(frozen=True)
class PositionedSubjectPossibilityQuery:
    query_id: str
    subject_ref: ExactRef
    target_ref: ExactRef
    source_universe_ref: ExactRef
    release_ref: ExactRef
    conditioner_bindings: tuple[ConditionerBinding, ...]
    requested_projection: Mapping[str, Any]
    purpose: str = "EMPIRICAL_POSSIBILITY_ONLY"

    def __post_init__(self) -> None:
        object.__setattr__(self, "query_id", _text(self.query_id, "query_id"))
        object.__setattr__(self, "purpose", _text(self.purpose, "purpose"))
        if self.purpose != "EMPIRICAL_POSSIBILITY_ONLY":
            raise PositionedSubjectPossibilityError("actor/prediction jurisdiction forbidden")
        if not all(isinstance(v, ExactRef) for v in (self.subject_ref, self.target_ref, self.source_universe_ref, self.release_ref)):
            raise PositionedSubjectPossibilityError("query exact refs required")
        if not self.conditioner_bindings:
            raise PositionedSubjectPossibilityError("at least one exact conditioner required")
        ids = [x.binding_id for x in self.conditioner_bindings]
        if len(ids) != len(set(ids)):
            raise PositionedSubjectPossibilityError("duplicate conditioner binding")
        if any(x.source_universe_ref != self.source_universe_ref or x.release_ref != self.release_ref for x in self.conditioner_bindings):
            raise PositionedSubjectPossibilityError("conditioner source/release mismatch; no implicit bridge")
        _mat(self.requested_projection)

    @property
    def conditioner_ids(self) -> tuple[str, ...]:
        return tuple(sorted(x.binding_id for x in self.conditioner_bindings))

    def material(self) -> Mapping[str, Any]:
        return {
            "contract": QUERY_CONTRACT_ID,
            "query_id": self.query_id,
            "purpose": self.purpose,
            "subject_ref": self.subject_ref.as_dict(),
            "target_ref": self.target_ref.as_dict(),
            "source_universe_ref": self.source_universe_ref.as_dict(),
            "release_ref": self.release_ref.as_dict(),
            "conditioner_bindings": [x.material() for x in sorted(self.conditioner_bindings, key=lambda x: x.binding_id)],
            "requested_projection": _mat(self.requested_projection),
        }

    @property
    def ref(self) -> ExactRef:
        h = semantic_hash(self.material())
        return ExactRef(QUERY_CONTRACT_ID, f"urn:rawlsing:learned-world:positioned-subject-query:sha256:{h}", h)


@dataclass(frozen=True)
class PossibilitySliceEvidence:
    evidence_ref: ExactRef
    source_universe_ref: ExactRef
    release_ref: ExactRef
    target_ref: ExactRef
    retained_conditioner_ids: tuple[str, ...]
    evidence_state: str
    geometry: Mapping[str, Any] | None
    raw_support: int | None
    uncertainty_state: str
    provenance_refs: tuple[ExactRef, ...] = ()
    authority_refs: tuple[AuthorityRef, ...] = ()

    def __post_init__(self) -> None:
        if not all(isinstance(v, ExactRef) for v in (self.evidence_ref, self.source_universe_ref, self.release_ref, self.target_ref)):
            raise PositionedSubjectPossibilityError("slice exact refs required")
        object.__setattr__(self, "retained_conditioner_ids", _ids(self.retained_conditioner_ids, "retained_conditioner_ids", allow_empty=True))
        state = _text(self.evidence_state, "evidence_state")
        if state not in EVIDENCE_STATES:
            raise PositionedSubjectPossibilityError("unsupported evidence state")
        object.__setattr__(self, "evidence_state", state)
        if self.raw_support is not None and (not isinstance(self.raw_support, int) or isinstance(self.raw_support, bool) or self.raw_support < 0):
            raise PositionedSubjectPossibilityError("raw_support must be nonnegative integer or None")
        object.__setattr__(self, "uncertainty_state", _text(self.uncertainty_state, "uncertainty_state"))
        if state == "SUPPORTED" and self.geometry is None:
            raise PositionedSubjectPossibilityError("SUPPORTED evidence requires geometry")
        if self.geometry is not None:
            _mat(self.geometry)
        object.__setattr__(self, "provenance_refs", _refs(self.provenance_refs))
        object.__setattr__(self, "authority_refs", _auths(self.authority_refs))


@dataclass(frozen=True)
class SpecificityWalkbackStep:
    step_id: str
    retained_conditioner_ids: tuple[str, ...]
    proxy_authority_ref: AuthorityRef
    source_universe_ref: ExactRef
    release_ref: ExactRef
    rationale: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "step_id", _text(self.step_id, "step_id"))
        object.__setattr__(self, "retained_conditioner_ids", _ids(self.retained_conditioner_ids, "retained_conditioner_ids", allow_empty=True))
        if not isinstance(self.proxy_authority_ref, AuthorityRef):
            raise PositionedSubjectPossibilityError("proxy authority ref required")
        if not isinstance(self.source_universe_ref, ExactRef) or not isinstance(self.release_ref, ExactRef):
            raise PositionedSubjectPossibilityError("walkback source/release exact refs required")
        object.__setattr__(self, "rationale", _text(self.rationale, "rationale"))

    def material(self) -> Mapping[str, Any]:
        return {
            "step_id": self.step_id,
            "retained_conditioner_ids": list(self.retained_conditioner_ids),
            "proxy_authority_ref": self.proxy_authority_ref.as_dict(),
            "source_universe_ref": self.source_universe_ref.as_dict(),
            "release_ref": self.release_ref.as_dict(),
            "rationale": self.rationale,
        }


@dataclass(frozen=True)
class PositionedSubjectPossibilityModelRule:
    model_authority_ref: AuthorityRef
    walkback_authority_ref: AuthorityRef
    source_universe_refs: tuple[ExactRef, ...]
    walkback_steps: tuple[SpecificityWalkbackStep, ...]
    positive_proxy_authority_refs: tuple[AuthorityRef, ...]
    model_rule_id: str = MODEL_RULE_ID
    algorithm_id: str = MODEL_ALGORITHM_ID

    def __post_init__(self) -> None:
        if not isinstance(self.model_authority_ref, AuthorityRef) or not isinstance(self.walkback_authority_ref, AuthorityRef):
            raise PositionedSubjectPossibilityError("model/walkback authority refs required")
        refs = _refs(self.source_universe_refs)
        if not refs:
            raise PositionedSubjectPossibilityError("governed source universe required")
        object.__setattr__(self, "source_universe_refs", refs)
        if _text(self.model_rule_id, "model_rule_id") != MODEL_RULE_ID or _text(self.algorithm_id, "algorithm_id") != MODEL_ALGORITHM_ID:
            raise PositionedSubjectPossibilityError("unrecognized or smoothing/interpolation model rule")
        step_ids = [x.step_id for x in self.walkback_steps]
        if len(step_ids) != len(set(step_ids)):
            raise PositionedSubjectPossibilityError("duplicate walkback step")
        positive = _auths(self.positive_proxy_authority_refs)
        object.__setattr__(self, "positive_proxy_authority_refs", positive)
        if {x.proxy_authority_ref for x in self.walkback_steps} - set(positive):
            raise PositionedSubjectPossibilityError("every walkback step needs positively listed proxy authority")

    def material(self) -> Mapping[str, Any]:
        return {
            "contract": CONTRACT_ID,
            "model_rule_id": self.model_rule_id,
            "algorithm_id": self.algorithm_id,
            "model_authority_ref": self.model_authority_ref.as_dict(),
            "walkback_authority_ref": self.walkback_authority_ref.as_dict(),
            "source_universe_refs": [x.as_dict() for x in self.source_universe_refs],
            "walkback_steps": [x.material() for x in self.walkback_steps],
            "positive_proxy_authority_refs": [x.as_dict() for x in self.positive_proxy_authority_refs],
            "cross_source_proxy": "FORBIDDEN_IN_V1",
            "proxy_can_satisfy_exact_request": False,
            "actor_inference_allowed": False,
        }

    @property
    def rule_hash(self) -> str:
        return semantic_hash(self.material())


@dataclass(frozen=True)
class SpecificityLoss:
    requested_conditioner_ids: tuple[str, ...]
    retained_conditioner_ids: tuple[str, ...]
    dropped_conditioner_ids: tuple[str, ...]
    loss_count: int
    loss_fraction: Fraction

    @classmethod
    def build(cls, requested: Iterable[str], retained: Iterable[str]) -> "SpecificityLoss":
        req = _ids(requested, "requested_conditioner_ids")
        keep = _ids(retained, "retained_conditioner_ids", allow_empty=True)
        if not set(keep) < set(req):
            raise PositionedSubjectPossibilityError("proxy must strictly lose specificity")
        dropped = tuple(sorted(set(req) - set(keep)))
        return cls(req, keep, dropped, len(dropped), Fraction(len(dropped), len(req)))

    def material(self) -> Mapping[str, Any]:
        return {
            "requested_conditioner_ids": list(self.requested_conditioner_ids),
            "retained_conditioner_ids": list(self.retained_conditioner_ids),
            "dropped_conditioner_ids": list(self.dropped_conditioner_ids),
            "loss_count": self.loss_count,
            "loss_fraction": self.loss_fraction,
        }


@dataclass(frozen=True)
class WalkbackAttempt:
    step_id: str
    state: str
    specificity_loss: SpecificityLoss
    proxy_authority_ref: AuthorityRef
    evidence_ref: ExactRef | None
    detail: str

    def material(self) -> Mapping[str, Any]:
        return {
            "step_id": self.step_id,
            "state": self.state,
            "specificity_loss": self.specificity_loss.material(),
            "proxy_authority_ref": self.proxy_authority_ref.as_dict(),
            "evidence_ref": None if self.evidence_ref is None else self.evidence_ref.as_dict(),
            "detail": self.detail,
        }


@dataclass(frozen=True)
class ProxyPossibilityProjection:
    evidence_ref: ExactRef
    geometry: Mapping[str, Any]
    uncertainty_state: str
    raw_support: int | None
    specificity_loss: SpecificityLoss
    proxy_authority_ref: AuthorityRef
    source_universe_ref: ExactRef
    release_ref: ExactRef

    def material(self) -> Mapping[str, Any]:
        return {
            "projection_kind": "EXPLICIT_LOWER_SPECIFICITY_PROXY",
            "evidence_ref": self.evidence_ref.as_dict(),
            "geometry": _mat(self.geometry),
            "uncertainty_state": self.uncertainty_state,
            "raw_support": self.raw_support,
            "specificity_loss": self.specificity_loss.material(),
            "proxy_authority_ref": self.proxy_authority_ref.as_dict(),
            "source_universe_ref": self.source_universe_ref.as_dict(),
            "release_ref": self.release_ref.as_dict(),
            "is_exact_fact": False,
            "is_actor_belief": False,
        }


@dataclass(frozen=True)
class PositionedSubjectPossibilityResult:
    query_ref: ExactRef
    result_state: str
    exact_disposition: str
    exact_reason: str
    exact_evidence_ref: ExactRef | None
    exact_geometry: Mapping[str, Any] | None
    proxy: ProxyPossibilityProjection | None
    fallback_path: tuple[WalkbackAttempt, ...]
    model_authority_ref: AuthorityRef
    walkback_authority_ref: AuthorityRef
    source_universe_ref: ExactRef
    release_ref: ExactRef
    target_ref: ExactRef
    replay_determinants: tuple[ExactRef, ...]
    model_rule_hash: str

    def __post_init__(self) -> None:
        if self.result_state not in RESULT_STATES:
            raise PositionedSubjectPossibilityError("invalid result state")
        _text(self.exact_disposition, "exact_disposition"); _text(self.exact_reason, "exact_reason")
        if self.exact_geometry is not None: _mat(self.exact_geometry)
        object.__setattr__(self, "replay_determinants", _refs(self.replay_determinants))
        if not isinstance(self.model_rule_hash, str) or len(self.model_rule_hash) != 64:
            raise PositionedSubjectPossibilityError("model_rule_hash must be sha256")

    def material(self) -> Mapping[str, Any]:
        return {
            "contract": FIELD_CONTRACT_ID,
            "query_ref": self.query_ref.as_dict(),
            "result_state": self.result_state,
            "exact_lane": {
                "disposition": self.exact_disposition,
                "reason": self.exact_reason,
                "evidence_ref": None if self.exact_evidence_ref is None else self.exact_evidence_ref.as_dict(),
                "geometry": _mat(self.exact_geometry),
            },
            "proxy_lane": None if self.proxy is None else self.proxy.material(),
            "fallback_path": [x.material() for x in self.fallback_path],
            "model_authority_ref": self.model_authority_ref.as_dict(),
            "walkback_authority_ref": self.walkback_authority_ref.as_dict(),
            "source_universe_ref": self.source_universe_ref.as_dict(),
            "release_ref": self.release_ref.as_dict(),
            "target_ref": self.target_ref.as_dict(),
            "replay_determinants": [x.as_dict() for x in self.replay_determinants],
            "model_rule_hash": self.model_rule_hash,
            "epistemic_ceiling": list(EPISTEMIC_CEILING),
        }

    @property
    def result_hash(self) -> str:
        return semantic_hash(self.material())

    @property
    def ref(self) -> ExactRef:
        h = self.result_hash
        return ExactRef(FIELD_CONTRACT_ID, f"urn:rawlsing:learned-world:positioned-subject-field:sha256:{h}", h)

    @property
    def replay_identity(self) -> str:
        return f"urn:rawlsing:learned-world:positioned-subject-replay:sha256:{self.result_hash}"


def _find(evidence: tuple[PossibilitySliceEvidence, ...], query: PositionedSubjectPossibilityQuery, ids: tuple[str, ...]) -> PossibilitySliceEvidence | None:
    matches = [x for x in evidence if x.source_universe_ref == query.source_universe_ref and x.release_ref == query.release_ref and x.target_ref == query.target_ref and x.retained_conditioner_ids == ids]
    if len(matches) > 1:
        raise PositionedSubjectPossibilityError("duplicate evidence at exact source/release/target/specificity grain")
    return matches[0] if matches else None


def _result(query, rule, state, disposition, reason, exact, proxy, path, used_refs=()) -> PositionedSubjectPossibilityResult:
    return PositionedSubjectPossibilityResult(
        query.ref, state, disposition, reason,
        None if exact is None else exact.evidence_ref,
        exact.geometry if exact is not None and exact.evidence_state == "SUPPORTED" else None,
        proxy, tuple(path), rule.model_authority_ref, rule.walkback_authority_ref,
        query.source_universe_ref, query.release_ref, query.target_ref,
        (query.ref, *tuple(used_refs)), rule.rule_hash,
    )


def evaluate_positioned_subject_possibility(*, query: PositionedSubjectPossibilityQuery, rule: PositionedSubjectPossibilityModelRule, evidence: Iterable[PossibilitySliceEvidence]) -> PositionedSubjectPossibilityResult:
    evidence = tuple(sorted(evidence, key=lambda x: x.evidence_ref.key))
    if query.source_universe_ref not in set(rule.source_universe_refs):
        return _result(query, rule, "FAIL_CLOSED", "UNRESOLVED", "MODEL_SOURCE_UNIVERSE_OUT_OF_SCOPE", None, None, ())

    exact = _find(evidence, query, query.conditioner_ids)
    if exact is not None:
        if exact.evidence_state == "SUPPORTED":
            # The native C1 geometry can be exact for a producer stratum
            # without establishing coverage of the entire requested subject
            # condition. Preserve useful evidence, but not the broader label.
            scope = (exact.geometry or {}).get("condition_scope", {})
            reason = ("EXACT_PRODUCER_STRATUM_SUPPORTED__SUBJECT_CONDITION_COVERAGE_NOT_ESTABLISHED"
                      if scope.get("state") == "ADDITIONAL_OR_UNPROVED_RESTRICTIONS"
                      else "EXACT_POSITIONED_STRATUM_SUPPORTED")
            return _result(query, rule, "EXACT_SUPPORTED", "SUPPORTED", reason, exact, None, (), (exact.evidence_ref,))
        if exact.evidence_state == "VALID_EMPTY":
            return _result(query, rule, "VALID_EMPTY", "VALID_EMPTY", "EXACT_POSITIONED_STRATUM_VALID_EMPTY", exact, None, (), (exact.evidence_ref,))
        if exact.evidence_state == "NONCOMPARABLE":
            return _result(query, rule, "NONCOMPARABLE", "NONCOMPARABLE", "EXACT_POSITIONED_STRATUM_NONCOMPARABLE", exact, None, (), (exact.evidence_ref,))
        exact_reason = f"EXACT_{exact.evidence_state}"
    else:
        exact_reason = "EXACT_POSITIONED_STRATUM_ABSENT"

    requested = set(query.conditioner_ids); previous = requested
    path: list[WalkbackAttempt] = []; used: list[ExactRef] = []
    if exact is not None: used.append(exact.evidence_ref)
    for step in rule.walkback_steps:
        retained = set(step.retained_conditioner_ids)
        if not retained < requested or not retained < previous:
            raise PositionedSubjectPossibilityError("walkback ladder must strictly decrease specificity")
        previous = retained
        loss = SpecificityLoss.build(query.conditioner_ids, step.retained_conditioner_ids)
        if step.source_universe_ref != query.source_universe_ref or step.release_ref != query.release_ref:
            path.append(WalkbackAttempt(step.step_id, "FAIL_CLOSED_UNAUTHORIZED_PROXY_SOURCE", loss, step.proxy_authority_ref, None, "V1 proxies may not cross source universe or release"))
            return _result(query, rule, "FAIL_CLOSED", "UNRESOLVED", exact_reason, exact, None, path, used)
        candidate = _find(evidence, query, step.retained_conditioner_ids)
        if candidate is None:
            path.append(WalkbackAttempt(step.step_id, "NO_EVIDENCE_AT_AUTHORIZED_PROXY_GRAIN", loss, step.proxy_authority_ref, None, "authorized proxy grain has no source-backed slice")); continue
        used.append(candidate.evidence_ref)
        if candidate.evidence_state != "SUPPORTED":
            path.append(WalkbackAttempt(step.step_id, f"PROXY_EVIDENCE_{candidate.evidence_state}", loss, step.proxy_authority_ref, candidate.evidence_ref, "typed proxy evidence cannot satisfy proxy support")); continue
        proxy = ProxyPossibilityProjection(candidate.evidence_ref, candidate.geometry or {}, candidate.uncertainty_state, candidate.raw_support, loss, step.proxy_authority_ref, candidate.source_universe_ref, candidate.release_ref)
        path.append(WalkbackAttempt(step.step_id, "AUTHORIZED_PROXY_SELECTED", loss, step.proxy_authority_ref, candidate.evidence_ref, "broader support selected only as explicit proxy; exact lane remains unresolved"))
        return _result(query, rule, "EXACT_UNRESOLVED_PROXY_AVAILABLE", "UNRESOLVED", exact_reason, exact, proxy, path, used)
    return _result(query, rule, "UNRESOLVED", "UNRESOLVED", exact_reason, exact, None, path, used)


def verify_positioned_subject_possibility_replay(expected: PositionedSubjectPossibilityResult, *, query: PositionedSubjectPossibilityQuery, rule: PositionedSubjectPossibilityModelRule, evidence: Iterable[PossibilitySliceEvidence]) -> PositionedSubjectPossibilityResult:
    replayed = evaluate_positioned_subject_possibility(query=query, rule=rule, evidence=evidence)
    if replayed.result_hash != expected.result_hash or replayed.material() != expected.material():
        raise PositionedSubjectPossibilityError("positioned-subject possibility replay mismatch")
    return replayed

# ---------------------------------------------------------------------------
# Order 10 (R20) T55 — Exact Walkback Step Losses, Bounded Alternatives, Uncertainty & Disagreement Ledger
# ---------------------------------------------------------------------------
from collections.abc import Sequence as Sequence
from fractions import Fraction as _F8Fraction
import json as _f8p_json
from types import MappingProxyType as _F8PMappingProxy


from dataclasses import fields as _f8p_fields, is_dataclass as _f8p_is_dc, replace as _f8p_replace


def _f8p_freeze(obj: Any) -> Any:
    if _f8p_is_dc(obj) and not isinstance(obj, type):
        return _f8p_replace(obj, **{f.name: _f8p_freeze(getattr(obj, f.name)) for f in _f8p_fields(obj)})
    if isinstance(obj, Mapping):
        return _F8PMappingProxy({str(k): _f8p_freeze(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))})
    if isinstance(obj, (list, tuple)):
        return tuple(_f8p_freeze(x) for x in obj)
    return obj


def _f8p_unfreeze(obj: Any) -> Any:
    if isinstance(obj, Mapping):
        return {str(k): _f8p_unfreeze(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, (list, tuple)):
        return [_f8p_unfreeze(x) for x in obj]
    return obj


@dataclass(frozen=True)
class F8WalkbackLossAndDisagreementLedger:
    result_state: str
    requested_conditioner_ids: tuple[str, ...]
    walkback_step_losses: tuple[Mapping[str, Any], ...]
    bounded_alternatives: tuple[Mapping[str, Any], ...]
    uncovered_mass_q: tuple[int, int]
    uncertainty_state: str
    disagreement_branches: tuple[Mapping[str, Any], ...]
    base_result: PositionedSubjectPossibilityResult
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if not isinstance(self.base_result, PositionedSubjectPossibilityResult):
            raise PositionedSubjectPossibilityError("base_result must be PositionedSubjectPossibilityResult")
        if self.result_state != self.base_result.result_state:
            raise PositionedSubjectPossibilityError("result_state mismatch with base_result")
        if not isinstance(self.requested_conditioner_ids, tuple) or any(not isinstance(c, str) or not c.strip() for c in self.requested_conditioner_ids):
            raise PositionedSubjectPossibilityError("requested_conditioner_ids must be tuple of non-empty strings")
        if not isinstance(self.walkback_step_losses, tuple) or len(self.walkback_step_losses) != len(self.base_result.fallback_path):
            raise PositionedSubjectPossibilityError("walkback_step_losses length must match base_result.fallback_path")
        for step, att in zip(self.walkback_step_losses, self.base_result.fallback_path):
            if not isinstance(step, Mapping) or step.get("step_id") != att.step_id or tuple(step.get("cumulative_lost_conditioner_ids", ())) != tuple(att.specificity_loss.dropped_conditioner_ids):
                raise PositionedSubjectPossibilityError("walkback_step_losses contradicts base_result.fallback_path")
        if not isinstance(self.disagreement_branches, tuple):
            raise PositionedSubjectPossibilityError("disagreement_branches must be tuple")
        seen_b: set[str] = set()
        for br in self.disagreement_branches:
            if not isinstance(br, Mapping):
                raise PositionedSubjectPossibilityError("disagreement branch must be mapping")
            bid = _text(br.get("branch_id"), "branch_id")
            _text(br.get("stance"), "stance")
            sn = br.get("support_n")
            if isinstance(sn, bool) or not isinstance(sn, int) or sn < 0:
                raise PositionedSubjectPossibilityError("disagreement support_n must be non-negative strict int")
            if bid in seen_b:
                raise PositionedSubjectPossibilityError(f"duplicate disagreement branch_id {bid!r}")
            seen_b.add(bid)
        if not isinstance(self.uncovered_mass_q, tuple) or len(self.uncovered_mass_q) != 2:
            raise PositionedSubjectPossibilityError("uncovered_mass_q must be 2-int tuple")
        n, d = self.uncovered_mass_q
        if isinstance(n, bool) or isinstance(d, bool) or not isinstance(n, int) or not isinstance(d, int) or d <= 0:
            raise PositionedSubjectPossibilityError("uncovered_mass_q must be strict ints with positive denominator")
        fr_u = _F8Fraction(n, d)
        if fr_u < 0 or fr_u > 1:
            raise PositionedSubjectPossibilityError("uncovered_mass_q outside [0, 1]")
        frozen_steps = tuple(_f8p_freeze(s) for s in self.walkback_step_losses)
        frozen_alts = tuple(_f8p_freeze(a) for a in self.bounded_alternatives)
        frozen_dis = tuple(_f8p_freeze(x) for x in self.disagreement_branches)
        object.__setattr__(self, "walkback_step_losses", frozen_steps)
        object.__setattr__(self, "bounded_alternatives", frozen_alts)
        object.__setattr__(self, "disagreement_branches", frozen_dis)
        object.__setattr__(self, "base_result", _f8p_freeze(self.base_result))
        expected_payload = {
            "schema": "F8_T55_WALKBACK_LOSS_AND_DISAGREEMENT_LEDGER@1.0.0",
            "result_state": self.result_state,
            "base_result_hash": self.base_result.result_hash,
            "requested_conditioner_ids": list(self.requested_conditioner_ids),
            "walkback_step_losses": [_f8p_unfreeze(s) for s in frozen_steps],
            "bounded_alternatives": [_f8p_unfreeze(a) for a in frozen_alts],
            "uncovered_mass_q": [fr_u.numerator, fr_u.denominator],
            "uncertainty_state": self.uncertainty_state,
            "disagreement_branches": [_f8p_unfreeze(x) for x in frozen_dis],
        }
        expected_json = _f8p_json.dumps(expected_payload, sort_keys=True, separators=(",", ":"))
        if self.payload_json != expected_json or self.content_hash != semantic_hash(expected_payload):
            raise PositionedSubjectPossibilityError("F8WalkbackLossAndDisagreementLedger tampered")


def evaluate_f8_walkback_losses_and_disagreement(
    *,
    query: PositionedSubjectPossibilityQuery,
    rule: PositionedSubjectPossibilityModelRule,
    evidence: Sequence[PossibilitySliceEvidence],
    disagreement_branches: Sequence[Mapping[str, Any]] = (),
) -> F8WalkbackLossAndDisagreementLedger:
    """Evaluate F8 possibility and compile exact per-step lost conditioners, bounded alternatives, uncertainty & disagreement."""
    if isinstance(disagreement_branches, (str, bytes)) or not isinstance(disagreement_branches, Sequence):
        raise PositionedSubjectPossibilityError("disagreement_branches must be sequence of mappings")
    norm_dis = []
    seen_bids: set[str] = set()
    for idx, br in enumerate(disagreement_branches):
        if not isinstance(br, Mapping):
            raise PositionedSubjectPossibilityError(f"disagreement_branches[{idx}] must be mapping")
        bid = _text(br.get("branch_id"), f"disagreement[{idx}].branch_id")
        if bid in seen_bids:
            raise PositionedSubjectPossibilityError(f"duplicate disagreement branch_id {bid!r}")
        seen_bids.add(bid)
        stance = _text(br.get("stance"), f"disagreement[{idx}].stance")
        cnt = br.get("support_n")
        if isinstance(cnt, bool) or not isinstance(cnt, int) or cnt < 0:
            raise PositionedSubjectPossibilityError(f"disagreement[{idx}].support_n must be non-negative strict int")
        norm_dis.append({"branch_id": bid, "stance": stance, "support_n": cnt})

    res = evaluate_positioned_subject_possibility(query=query, rule=rule, evidence=evidence)
    req_ids = query.conditioner_ids
    req_count = len(req_ids)

    step_rows = []
    prev_retained = set(req_ids)
    for idx, att in enumerate(res.fallback_path, 1):
        lost_total = tuple(att.specificity_loss.dropped_conditioner_ids)
        retained_now = tuple(att.specificity_loss.retained_conditioner_ids)
        incremental_lost = tuple(sorted(prev_retained - set(retained_now)))
        prev_retained = set(retained_now)
        loss_fr = _F8Fraction(len(lost_total), req_count) if req_count > 0 else _F8Fraction(0, 1)
        step_rows.append({
            "step_ordinal": idx,
            "step_id": att.step_id,
            "state": att.state,
            "retained_conditioner_ids": list(retained_now),
            "incremental_lost_conditioner_ids": list(incremental_lost),
            "cumulative_lost_conditioner_ids": list(lost_total),
            "specificity_loss_fraction_q": [loss_fr.numerator, loss_fr.denominator],
            "proxy_authority_id": att.proxy_authority_ref.authority_id,
        })

    active_geom = res.exact_geometry if res.exact_geometry is not None else (res.proxy.geometry if res.proxy is not None else None)
    unc_state = (
        "EXACT_SUPPORTED_UNCERTAINTY_BOUNDED"
        if res.result_state == "EXACT_SUPPORTED"
        else (res.proxy.uncertainty_state if res.proxy is not None else "UNRESOLVED_EPISTEMIC_UNCERTAINTY")
    )

    bounded_alts = []
    covered_sum = _F8Fraction(0, 1)
    if isinstance(active_geom, Mapping) and isinstance(active_geom.get("cells"), Mapping) and isinstance(active_geom.get("denominator"), int) and not isinstance(active_geom.get("denominator"), bool) and active_geom["denominator"] > 0:
        den = active_geom["denominator"]
        for cell_k, num_v in sorted(active_geom["cells"].items()):
            if isinstance(num_v, bool) or not isinstance(num_v, int) or num_v < 0:
                raise PositionedSubjectPossibilityError("geometry cell count must be non-negative strict int")
            cell_fr = _F8Fraction(num_v, den)
            covered_sum += cell_fr
            bounded_alts.append({
                "cell_id": str(cell_k),
                "raw_support": num_v,
                "denominator": den,
                "mass_q": [cell_fr.numerator, cell_fr.denominator],
            })
        if covered_sum > 1:
            raise PositionedSubjectPossibilityError("geometry covered cell mass exceeds 1")
    uncovered_fr = _F8Fraction(1, 1) - covered_sum if bounded_alts else _F8Fraction(1, 1)

    payload_obj = {
        "schema": "F8_T55_WALKBACK_LOSS_AND_DISAGREEMENT_LEDGER@1.0.0",
        "result_state": res.result_state,
        "base_result_hash": res.result_hash,
        "requested_conditioner_ids": list(req_ids),
        "walkback_step_losses": step_rows,
        "bounded_alternatives": bounded_alts,
        "uncovered_mass_q": [uncovered_fr.numerator, uncovered_fr.denominator],
        "uncertainty_state": unc_state,
        "disagreement_branches": norm_dis,
    }
    pj = _f8p_json.dumps(payload_obj, sort_keys=True, separators=(",", ":"))
    return F8WalkbackLossAndDisagreementLedger(
        result_state=res.result_state,
        requested_conditioner_ids=req_ids,
        walkback_step_losses=tuple(_f8p_freeze(s) for s in step_rows),
        bounded_alternatives=tuple(_f8p_freeze(a) for a in bounded_alts),
        uncovered_mass_q=(uncovered_fr.numerator, uncovered_fr.denominator),
        uncertainty_state=unc_state,
        disagreement_branches=tuple(_f8p_freeze(x) for x in norm_dis),
        base_result=res,
        payload_json=pj,
        content_hash=semantic_hash(payload_obj),
    )
