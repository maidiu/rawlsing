"""Production F7 engine: N8E measured comparable-wave change, N8S structural change, & as-of N9 serving (§8, PP26-23, GAP-034..037).

Strictly excludes `temporal_method_candidate.py` (which is TEST-ONLY and supplies zero production authority).
Reuses production owners:
- `rawlsing_next.pre553_empirical_authority` (`AuthorityRegistry`)
- `rawlsing_next.pre553_source_relations` (`SourceRelationResolver`, `guard_backfill`)
- `UNIVERSAL_TRAJECTORY_STRUCTURE` (`U06` time-indexed trajectories & epoch interventions)
- `B149_HISTORICAL_SCIENCE`, `B173_EPOCH_MECHANISMS`, `B200_RELATIONAL_TIMELINE`, `B203_RELATIONAL_ACTION_DESIGN`
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction as F
from typing import Any, Mapping, Sequence

from rawlsing_next.pre553_empirical_objects import ExactRef, canonical_json, semantic_hash
from rawlsing_next.pre553_source_relations import SourceRelationError, guard_backfill


FORBIDDEN_TEST_HELPER_MODULES: frozenset[str] = frozenset({
    "temporal_method_candidate",
    "test_temporal_method_candidate",
    "_test_only_gss_slice_fixture",
})


class F7HistoricalChangeError(ValueError):
    """Fail-closed error for invalid F7 temporal comparisons, retroactive leakage, or trend-to-mechanism leaps."""


class F7TestHelperAuthorityForbiddenError(F7HistoricalChangeError):
    """Raised if any object or decision from test-only temporal_method_candidate is passed for production authority."""


def _check_forbidden_mod_name(mod_name: str, type_label: str) -> None:
    for bad in FORBIDDEN_TEST_HELPER_MODULES:
        if mod_name == bad or mod_name.startswith(bad + "."):
            raise F7TestHelperAuthorityForbiddenError(
                f"TEST_HELPER_CANNOT_SUPPLY_PRODUCTION_AUTHORITY:{mod_name}:{type_label}"
            )


def verify_no_test_helper_authority(*objects: Any) -> None:
    """Enforce §8 Exit: recursively confirm no test helper supplies production authority."""
    seen_ids: set[int] = set()

    def _walk(obj: Any) -> None:
        if obj is None or isinstance(obj, (str, bytes, int, float, F)):
            return
        oid = id(obj)
        if oid in seen_ids:
            return
        seen_ids.add(oid)

        cls_obj = obj if isinstance(obj, type) else type(obj)
        obj_mod = getattr(obj, "__module__", None)
        if isinstance(obj_mod, str) and obj_mod:
            _check_forbidden_mod_name(obj_mod, cls_obj.__name__)
        for base_cls in getattr(cls_obj, "__mro__", ()):
            b_mod = getattr(base_cls, "__module__", "")
            if isinstance(b_mod, str) and b_mod:
                _check_forbidden_mod_name(b_mod, base_cls.__name__)

        if isinstance(obj, Mapping):
            issuer = str(obj.get("issuer_module") or obj.get("authority_owner") or "")
            if any(bad in issuer for bad in FORBIDDEN_TEST_HELPER_MODULES):
                raise F7TestHelperAuthorityForbiddenError(
                    f"TEST_HELPER_DICT_CANNOT_SUPPLY_PRODUCTION_AUTHORITY:{issuer}"
                )
            for k, v in obj.items():
                _walk(k)
                _walk(v)
            return

        if isinstance(obj, (tuple, list, set, frozenset)):
            for item in obj:
                _walk(item)
            return

        closure = getattr(obj, "__closure__", None)
        if closure:
            for cell in closure:
                try:
                    contents = cell.cell_contents
                except ValueError:
                    continue
                _walk(contents)

        obj_dict = getattr(obj, "__dict__", None)
        if isinstance(obj_dict, Mapping):
            for v in obj_dict.values():
                _walk(v)

    for root_obj in objects:
        _walk(root_obj)


def _frac_dict(val: F) -> dict[str, int]:
    return {"numerator": val.numerator, "denominator": val.denominator}


@dataclass(frozen=True)
class N8EWaveMeasurementSlice:
    """Single-wave empirical distribution preserving AC-03 substantive and non-substantive denominators."""
    source_id: str
    survey: str
    wave_period: str
    field_name: str
    release_ref: ExactRef
    source_universe_ref: ExactRef
    construct: str
    translation_language: str
    question_wording: str
    response_scale: tuple[tuple[str, str], ...]
    exposure_routing: str
    unit: str
    estimand: str
    target_population: str
    sample_design_and_mode: str
    boundaries: str
    total_wave_rows: int
    inapplicable_iap_rows: int
    dk_rows: int
    refused_or_no_answer_rows: int
    skipped_on_web_or_special_rows: int
    substantive_counts_by_code: Mapping[str, int]
    design_uncertainty_halfwidth: F

    def __post_init__(self) -> None:
        verify_no_test_helper_authority(self.release_ref, self.source_universe_ref)
        for bucket_name, val in (
            ("total_wave_rows", self.total_wave_rows),
            ("inapplicable_iap_rows", self.inapplicable_iap_rows),
            ("dk_rows", self.dk_rows),
            ("refused_or_no_answer_rows", self.refused_or_no_answer_rows),
            ("skipped_on_web_or_special_rows", self.skipped_on_web_or_special_rows),
        ):
            if type(val) is not int or val < 0:
                raise F7HistoricalChangeError(f"INVALID_NONNEGATIVE_INT_DENOMINATOR:{bucket_name}:{val!r}")
        if not isinstance(self.substantive_counts_by_code, Mapping):
            raise F7HistoricalChangeError("SUBSTANTIVE_COUNTS_MAPPING_REQUIRED")
        for code_k, cnt_v in self.substantive_counts_by_code.items():
            if type(code_k) is not str or not code_k or type(cnt_v) is not int or cnt_v < 0:
                raise F7HistoricalChangeError(f"INVALID_SUBSTANTIVE_CATEGORY_COUNT:{code_k!r}:{cnt_v!r}")
        sub_sum = sum(self.substantive_counts_by_code.values())
        accounted = (
            self.inapplicable_iap_rows
            + self.dk_rows
            + self.refused_or_no_answer_rows
            + self.skipped_on_web_or_special_rows
            + sub_sum
        )
        if accounted != self.total_wave_rows:
            raise F7HistoricalChangeError(
                f"AC03_DENOMINATOR_CONSERVATION_VIOLATION:{self.source_id}:{self.field_name}:"
                f"accounted={accounted}!=total={self.total_wave_rows}"
            )
        if sub_sum <= 0:
            raise F7HistoricalChangeError(f"EMPTY_SUBSTANTIVE_DENOMINATOR:{self.source_id}:{self.field_name}")
        if isinstance(self.design_uncertainty_halfwidth, bool) or self.design_uncertainty_halfwidth < F(0):
            raise F7HistoricalChangeError("NEGATIVE_DESIGN_UNCERTAINTY")

    @property
    def eligible_asked_rows(self) -> int:
        return self.total_wave_rows - self.inapplicable_iap_rows

    @property
    def substantive_rows(self) -> int:
        return sum(int(v) for v in self.substantive_counts_by_code.values())

    def denominator_ledger(self) -> dict[str, Any]:
        return {
            "total_wave_rows": self.total_wave_rows,
            "inapplicable_iap_rows": self.inapplicable_iap_rows,
            "eligible_asked_rows": self.eligible_asked_rows,
            "dk_rows": self.dk_rows,
            "refused_or_no_answer_rows": self.refused_or_no_answer_rows,
            "skipped_on_web_or_special_rows": self.skipped_on_web_or_special_rows,
            "substantive_rows": self.substantive_rows,
        }


@dataclass(frozen=True)
class N8ESourceComparabilityDecision:
    """Source-issued comparability decision across two independently released waves (never from a test helper)."""
    decision_id: str
    issuer: str
    left_source_id: str
    right_source_id: str
    left_field_name: str
    right_field_name: str
    approved: bool
    observation_structure: str = "REPEATED_CROSS_SECTION"
    mode_bridge_authorized: bool = False
    stability_no_change_band: F = F(1, 50)
    warrant: str = ""

    def __post_init__(self) -> None:
        verify_no_test_helper_authority(self)
        if any(bad in self.issuer for bad in FORBIDDEN_TEST_HELPER_MODULES):
            raise F7TestHelperAuthorityForbiddenError(f"FORBIDDEN_TEST_ISSUER:{self.issuer}")
        if self.observation_structure not in {"REPEATED_CROSS_SECTION", "SAME_PERSON_LONGITUDINAL_PANEL"}:
            raise F7HistoricalChangeError(f"INVALID_OBSERVATION_STRUCTURE:{self.observation_structure}")
        if not self.decision_id.strip() or not self.warrant.strip():
            raise F7HistoricalChangeError("COMPARABILITY_DECISION_ID_AND_WARRANT_REQUIRED")


def adjudicate_n8e_measured_change(
    earlier: N8EWaveMeasurementSlice,
    later: N8EWaveMeasurementSlice,
    *,
    decision: N8ESourceComparabilityDecision,
    focus_code: str,
    claim_individual_trajectory: bool = False,
    source_relation_resolver: Any | None = None,
) -> dict[str, Any]:
    """Adjudicate N8E measured change across two independently released waves (§8, GAP-034, GAP-035)."""
    verify_no_test_helper_authority(earlier, later, decision, source_relation_resolver)

    if earlier.release_ref == later.release_ref:
        raise F7HistoricalChangeError("N8E_REQUIRES_TWO_INDEPENDENTLY_RELEASED_WAVES")

    if claim_individual_trajectory and decision.observation_structure == "REPEATED_CROSS_SECTION":
        raise F7HistoricalChangeError(
            "REPEATED_CROSS_SECTION_CANNOT_IDENTIFY_SAME_PERSON_INDIVIDUAL_CHANGE"
        )

    if (
        decision.left_source_id != earlier.source_id
        or decision.right_source_id != later.source_id
        or decision.left_field_name != earlier.field_name
        or decision.right_field_name != later.field_name
    ):
        raise F7HistoricalChangeError("COMPARABILITY_DECISION_TARGET_MISMATCH")

    if source_relation_resolver is not None:
        try:
            guard_backfill(
                source_relation_resolver,
                earlier.source_universe_ref,
                later.source_universe_ref,
            )
        except SourceRelationError as exc:
            return {
                "schema": "PYAT_F7_N8E_MEASURED_CHANGE@1",
                "outcome": "NONCOMPARABLE",
                "noncomparability_reasons": [f"SOURCE_RELATION_BACKFILL_DENIED:{exc}"],
                "earlier_denominators": earlier.denominator_ledger(),
                "later_denominators": later.denominator_ledger(),
            }

    mismatches: list[str] = []
    if not decision.approved:
        mismatches.append(f"SOURCE_DECISION_REJECTED:{decision.warrant}")
    if earlier.construct != later.construct:
        mismatches.append(f"CONSTRUCT_DRIFT:{earlier.construct}!={later.construct}")
    if earlier.translation_language != later.translation_language:
        mismatches.append(f"TRANSLATION_DRIFT:{earlier.translation_language}!={later.translation_language}")
    if earlier.question_wording != later.question_wording:
        mismatches.append("QUESTION_WORDING_OR_VARIANT_STIMULUS_CHANGED")
    if earlier.response_scale != later.response_scale:
        mismatches.append("RESPONSE_SCALE_OR_VOLUNTEERED_CODING_CHANGED")
    if earlier.exposure_routing != later.exposure_routing:
        mismatches.append(f"EXPOSURE_ROUTING_CHANGED:{earlier.exposure_routing}!={later.exposure_routing}")
    if earlier.unit != later.unit:
        mismatches.append(f"UNIT_CHANGED:{earlier.unit}!={later.unit}")
    if earlier.estimand != later.estimand:
        mismatches.append(f"ESTIMAND_CHANGED:{earlier.estimand}!={later.estimand}")
    if earlier.target_population != later.target_population:
        mismatches.append(f"POPULATION_CHANGED:{earlier.target_population}!={later.target_population}")
    if earlier.boundaries != later.boundaries:
        mismatches.append(f"BOUNDARIES_CHANGED:{earlier.boundaries}!={later.boundaries}")
    if earlier.sample_design_and_mode != later.sample_design_and_mode and not decision.mode_bridge_authorized:
        mismatches.append(
            f"UNBRIDGED_SAMPLE_DESIGN_OR_MODE_SHIFT:{earlier.sample_design_and_mode}->{later.sample_design_and_mode}"
        )

    if mismatches:
        return {
            "schema": "PYAT_F7_N8E_MEASURED_CHANGE@1",
            "outcome": "NONCOMPARABLE",
            "observation_structure": decision.observation_structure,
            "noncomparability_reasons": mismatches,
            "earlier_wave": {"source_id": earlier.source_id, "survey": earlier.survey, "period": earlier.wave_period, "field": earlier.field_name},
            "later_wave": {"source_id": later.source_id, "survey": later.survey, "period": later.wave_period, "field": later.field_name},
            "earlier_denominators": earlier.denominator_ledger(),
            "later_denominators": later.denominator_ledger(),
            "delta_substantive_share": None,
        }

    if focus_code not in earlier.substantive_counts_by_code or focus_code not in later.substantive_counts_by_code:
        raise F7HistoricalChangeError(f"FOCUS_CODE_NOT_IN_SUBSTANTIVE_SCALE:{focus_code}")

    p0 = F(earlier.substantive_counts_by_code[focus_code], earlier.substantive_rows)
    p1 = F(later.substantive_counts_by_code[focus_code], later.substantive_rows)
    delta = p1 - p0
    abs_delta = abs(delta)

    combined_uncertainty = earlier.design_uncertainty_halfwidth + later.design_uncertainty_halfwidth
    delta_lo = delta - combined_uncertainty
    delta_hi = delta + combined_uncertainty

    if isinstance(decision.stability_no_change_band, bool) or decision.stability_no_change_band < F(0):
        raise F7HistoricalChangeError("INVALID_STABILITY_NO_CHANGE_BAND")
    if delta_lo > F(0) or delta_hi < F(0):
        outcome = "MEASURED_CHANGE"
    elif abs(delta_lo) <= decision.stability_no_change_band and abs(delta_hi) <= decision.stability_no_change_band:
        outcome = "SUPPORTED_NO_CHANGE"
    else:
        outcome = "INCONCLUSIVE_EVIDENCE"

    per_code_deltas: dict[str, Any] = {}
    for code, lbl in earlier.response_scale:
        c0 = F(earlier.substantive_counts_by_code.get(code, 0), earlier.substantive_rows)
        c1 = F(later.substantive_counts_by_code.get(code, 0), later.substantive_rows)
        per_code_deltas[code] = {
            "label": lbl,
            "earlier_share": _frac_dict(c0),
            "later_share": _frac_dict(c1),
            "delta": _frac_dict(c1 - c0),
        }

    body = {
        "schema": "PYAT_F7_N8E_MEASURED_CHANGE@1",
        "outcome": outcome,
        "observation_structure": decision.observation_structure,
        "individual_level_change_inferred": False,
        "structural_mechanism_deduced_from_trend": False,
        "comparability_decision_id": decision.decision_id,
        "comparability_issuer": decision.issuer,
        "focus_code": focus_code,
        "earlier_wave": {
            "source_id": earlier.source_id,
            "survey": earlier.survey,
            "period": earlier.wave_period,
            "field": earlier.field_name,
            "focus_share": _frac_dict(p0),
            "denominators": earlier.denominator_ledger(),
        },
        "later_wave": {
            "source_id": later.source_id,
            "survey": later.survey,
            "period": later.wave_period,
            "field": later.field_name,
            "focus_share": _frac_dict(p1),
            "denominators": later.denominator_ledger(),
        },
        "delta_substantive_share": _frac_dict(delta),
        "uncertainty_interval_on_delta": {
            "lower": _frac_dict(delta_lo),
            "upper": _frac_dict(delta_hi),
        },
        "per_category_accounting": per_code_deltas,
        "noncomparability_reasons": [],
    }
    return {**body, "n8e_receipt_hash": semantic_hash(body)}


@dataclass(frozen=True)
class N8SDatedInstitutionalEvent:
    """Dated structural/institutional change record from independent primary archives (§8 N8S)."""
    event_id: str
    relation_domain: str
    territory_iso3: str
    controller: str
    affected_bearers: str
    event_order: int
    effective_time: str
    known_at_time: str
    expiry_time: str | None
    persistence_state: str
    institutional_morphology: str
    exogenous_background: str
    practical_alternatives_before: tuple[str, ...]
    practical_alternatives_after: tuple[str, ...]
    evidence_records: tuple[str, ...]
    measurement_only_rival_account: str
    warrant: str

    def __post_init__(self) -> None:
        verify_no_test_helper_authority(self)
        if self.relation_domain not in {"control", "availability", "recognition", "burden"}:
            raise F7HistoricalChangeError(f"INVALID_N8S_RELATION_DOMAIN:{self.relation_domain}")
        if self.persistence_state not in {"PERSISTENT", "EXPIRED", "REVERSED", "SUPERSEDED"}:
            raise F7HistoricalChangeError(f"INVALID_N8S_PERSISTENCE_STATE:{self.persistence_state}")
        if self.institutional_morphology not in {
            "CONTINUING_CONTROLLER",
            "SPLIT",
            "MERGER",
            "DISAPPEARANCE",
            "NEW_INSTITUTIONAL_POWER",
        }:
            raise F7HistoricalChangeError(f"INVALID_INSTITUTIONAL_MORPHOLOGY:{self.institutional_morphology}")
        if self.persistence_state in {"EXPIRED", "REVERSED"} and (
            self.expiry_time is None or not self.expiry_time.strip()
        ):
            raise F7HistoricalChangeError(f"N8S_EXPIRED_OR_REVERSED_REQUIRES_EXPIRY_TIME:{self.event_id}")
        if self.expiry_time is not None and self.expiry_time < self.effective_time:
            raise F7HistoricalChangeError(f"N8S_EXPIRY_BEFORE_EFFECTIVE_TIME:{self.event_id}")
        if not self.evidence_records:
            raise F7HistoricalChangeError("N8S_REQUIRES_INDEPENDENT_PRIMARY_RECORDS")
        if not self.measurement_only_rival_account.strip():
            raise F7HistoricalChangeError("N8S_MUST_RETAIN_MEASUREMENT_ONLY_RIVAL_HISTORY")


def reconstruct_n8s_structural_change(
    events: Sequence[N8SDatedInstitutionalEvent],
    *,
    deduce_from_survey_trend_only: bool = False,
    claim_uses_n8e: bool = False,
    paired_n8e_receipt: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Reconstruct N8S structural historical change with mandatory rival retention (§8, GAP-036)."""
    verify_no_test_helper_authority(*events, paired_n8e_receipt)
    if deduce_from_survey_trend_only:
        raise F7HistoricalChangeError("N8S_CANNOT_DEDUCE_STRUCTURAL_MECHANISM_FROM_SURVEY_TREND_ALONE")
    if not events:
        raise F7HistoricalChangeError("N8S_REQUIRES_AT_LEAST_ONE_DATED_INSTITUTIONAL_RECORD")
    if claim_uses_n8e:
        if paired_n8e_receipt is None or paired_n8e_receipt.get("outcome") not in {
            "MEASURED_CHANGE",
            "SUPPORTED_NO_CHANGE",
        }:
            raise F7HistoricalChangeError("CLAIM_USING_N8E_REQUIRES_COMPARABLE_ADMITTED_N8E_RECEIPT")

    ordered = tuple(sorted(events, key=lambda e: (e.effective_time, e.event_order, e.event_id)))
    if len({e.event_order for e in ordered}) != len(ordered):
        raise F7HistoricalChangeError("N8S_EVENT_ORDER_MUST_BE_STRICTLY_DISTINCT")

    timeline_entries = []
    for ev in ordered:
        timeline_entries.append({
            "event_id": ev.event_id,
            "event_order": ev.event_order,
            "relation_domain": ev.relation_domain,
            "territory_iso3": ev.territory_iso3,
            "controller": ev.controller,
            "affected_bearers": ev.affected_bearers,
            "effective_time": ev.effective_time,
            "known_at_time": ev.known_at_time,
            "expiry_time": ev.expiry_time if ev.expiry_time is not None else "UNKNOWN_OPEN_END_DATE",
            "persistence_state": ev.persistence_state,
            "institutional_morphology": ev.institutional_morphology,
            "exogenous_background": ev.exogenous_background,
            "practical_alternatives_before": list(ev.practical_alternatives_before),
            "practical_alternatives_after": list(ev.practical_alternatives_after),
            "evidence_records": list(ev.evidence_records),
            "retained_rival_measurement_only_history": ev.measurement_only_rival_account,
            "warrant": ev.warrant,
        })

    body = {
        "schema": "PYAT_F7_N8S_STRUCTURAL_CHANGE@1",
        "event_count": len(timeline_entries),
        "events": timeline_entries,
        "measurement_only_rivals_retained": True,
        "requires_n8e": claim_uses_n8e,
        "paired_n8e_receipt_hash": None if paired_n8e_receipt is None else paired_n8e_receipt.get("n8e_receipt_hash"),
        "grade": "INDEPENDENT_ARCHIVAL_STRUCTURAL_TIMELINE__RIVAL_MEASUREMENT_HISTORY_CONSERVED",
    }
    return {**body, "n8s_reconstruction_hash": semantic_hash(body)}


class N9AsOfTemporalCatalog:
    """As-of N9 serving and historical revision ledger (§8 Serve and revise, GAP-037)."""

    def __init__(self, *, c11_observed_evidence_pin: str, baseline_alternatives: Sequence[str]) -> None:
        if not c11_observed_evidence_pin.strip():
            raise F7HistoricalChangeError("C11_OBSERVED_EVIDENCE_PIN_REQUIRED")
        self._c11_pin = c11_observed_evidence_pin
        self._baseline_alternatives = tuple(baseline_alternatives)
        self._events: list[N8SDatedInstitutionalEvent] = []
        self._revisions: list[dict[str, Any]] = []
        self._modeled_mechanism_tag: str = "BASELINE_MECHANISM_V1"

    @property
    def c11_observed_evidence_pin(self) -> str:
        return self._c11_pin

    @property
    def revision_history(self) -> tuple[dict[str, Any], ...]:
        return tuple(self._revisions)

    def admit_event(
        self,
        event: N8SDatedInstitutionalEvent,
        *,
        revision_reason: str = "INITIAL_HISTORICAL_ADMISSION",
    ) -> dict[str, Any]:
        verify_no_test_helper_authority(event)
        prev_hash = self._revisions[-1]["edition_hash"] if self._revisions else None
        self._events.append(event)
        rec = reconstruct_n8s_structural_change(self._events)
        edition = {
            "edition_number": len(self._revisions) + 1,
            "previous_edition_hash": prev_hash,
            "admitted_event_id": event.event_id,
            "admitted_effective_time": event.effective_time,
            "admitted_known_at_time": event.known_at_time,
            "revision_reason": revision_reason,
            "c11_observed_evidence_pin": self._c11_pin,
            "modeled_mechanism_tag": self._modeled_mechanism_tag,
            "n8s_reconstruction_hash": rec["n8s_reconstruction_hash"],
            "event_dependencies": [e.event_id for e in self._events],
        }
        edition["edition_hash"] = semantic_hash(edition)
        self._revisions.append(edition)
        return dict(edition)

    def revise_modeled_mechanism_only(self, new_mechanism_tag: str, *, reason: str) -> dict[str, Any]:
        if not new_mechanism_tag.strip() or not reason.strip():
            raise F7HistoricalChangeError("MECHANISM_TAG_AND_REASON_REQUIRED")
        prev_hash = self._revisions[-1]["edition_hash"] if self._revisions else None
        self._modeled_mechanism_tag = new_mechanism_tag.strip()
        edition = {
            "edition_number": len(self._revisions) + 1,
            "previous_edition_hash": prev_hash,
            "admitted_event_id": None,
            "admitted_effective_time": None,
            "admitted_known_at_time": None,
            "revision_reason": f"MODELED_MECHANISM_CHANGE_ONLY:{reason}",
            "c11_observed_evidence_pin": self._c11_pin,
            "modeled_mechanism_tag": self._modeled_mechanism_tag,
            "n8s_reconstruction_hash": (
                reconstruct_n8s_structural_change(self._events)["n8s_reconstruction_hash"]
                if self._events else None
            ),
            "event_dependencies": [e.event_id for e in self._events],
        }
        edition["edition_hash"] = semantic_hash(edition)
        self._revisions.append(edition)
        return dict(edition)

    def audit_withheld_after_cut(self, known_at_cut: str) -> tuple[str, ...]:
        """Audit-only inspection of admitted events whose `known_at_time` exceeds `known_at_cut`."""
        if not known_at_cut.strip():
            raise F7HistoricalChangeError("KNOWN_AT_CUT_REQUIRED")
        return tuple(e.event_id for e in self._events if e.known_at_time > known_at_cut)

    def query_as_of(
        self,
        *,
        world_time: str,
        known_at_cut: str,
        territory_iso3: str | None = None,
    ) -> dict[str, Any]:
        """Serve active N9 institutional regime at `world_time` strictly under `known_at_cut` (zero post-cut leakage)."""
        if not world_time.strip() or not known_at_cut.strip():
            raise F7HistoricalChangeError("WORLD_TIME_AND_KNOWN_AT_CUT_REQUIRED")

        norm_iso3: str | None = None
        if territory_iso3 is not None:
            norm_iso3 = territory_iso3.strip().upper()
            if len(norm_iso3) != 3 or not norm_iso3.isalpha():
                raise F7HistoricalChangeError(f"INVALID_TERRITORY_ISO3_FILTER:{territory_iso3!r}")

        visible_known = [
            e for e in self._events
            if e.known_at_time <= known_at_cut
            and (norm_iso3 is None or e.territory_iso3.strip().upper() == norm_iso3)
        ]

        # Resolve active institutional event per (territory_iso3, relation_domain):
        # a later effective event in the same (territory, domain) supersedes an earlier event in that slot,
        # whereas events in distinct territories or distinct relation_domains never clobber one another.
        active_by_domain_slot: dict[tuple[str, str], N8SDatedInstitutionalEvent] = {}
        for ev in sorted(visible_known, key=lambda x: (x.effective_time, x.event_order, x.event_id)):
            if ev.effective_time > world_time:
                continue
            slot = (ev.territory_iso3.strip().upper(), ev.relation_domain)
            if ev.expiry_time is not None and world_time >= ev.expiry_time:
                active_by_domain_slot.pop(slot, None)
                continue
            active_by_domain_slot[slot] = ev

        active_at_world_time = sorted(
            active_by_domain_slot.values(),
            key=lambda x: (x.effective_time, x.event_order, x.event_id),
        )
        controllers_by_territory_and_domain: dict[str, str] = {
            f"{iso}:{dom}": ev.controller
            for (iso, dom), ev in sorted(active_by_domain_slot.items())
        }

        if not active_at_world_time:
            current_alts = list(self._baseline_alternatives)
            active_controller = "BASELINE_PRE_CHANGE_REGIME"
            controllers_by_domain: dict[str, str] = {}
            open_end_date = False
            rival_histories: list[str] = []
        else:
            current_alts = []
            grouped_by_domain: dict[str, list[N8SDatedInstitutionalEvent]] = {}
            for ev in active_at_world_time:
                grouped_by_domain.setdefault(ev.relation_domain, []).append(ev)
                for alt in ev.practical_alternatives_after:
                    if alt not in current_alts:
                        current_alts.append(alt)
            controllers_by_domain = {}
            for dom, dom_evs in sorted(grouped_by_domain.items()):
                if len(dom_evs) == 1:
                    controllers_by_domain[dom] = dom_evs[0].controller
                else:
                    controllers_by_domain[dom] = ";".join(
                        f"{e.territory_iso3.strip().upper()}:{e.controller}" for e in dom_evs
                    )
            active_controller = (
                active_at_world_time[-1].controller
                if len(active_at_world_time) == 1
                else ";".join(f"{ev.relation_domain}:{ev.controller}" for ev in active_at_world_time)
            )
            open_end_date = any(e.expiry_time is None for e in active_at_world_time)
            rival_histories = [e.measurement_only_rival_account for e in active_at_world_time]

        result: dict[str, Any] = {
            "schema": "PYAT_N9_AS_OF_TEMPORAL_VIEW@1",
            "world_time": world_time,
            "known_at_cut": known_at_cut,
            "c11_observed_evidence_pin": self._c11_pin,
            "modeled_mechanism_tag": self._modeled_mechanism_tag,
            "active_event_ids": [e.event_id for e in active_at_world_time],
            "active_controller": active_controller,
            "active_controllers_by_domain": controllers_by_domain,
            "active_controllers_by_territory_and_domain": controllers_by_territory_and_domain,
            "available_practical_alternatives": current_alts,
            "has_unknown_open_end_date": open_end_date,
            "retained_measurement_only_rivals": rival_histories,
        }
        if norm_iso3 is not None:
            result["queried_territory_iso3"] = norm_iso3
        return {**result, "as_of_view_hash": semantic_hash(result)}
