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


# ============================================================================
# Order 9 (R18) T46 & T47 — Qualified Comparable-Wave Change & N8S Pressure
# ============================================================================

import json as _f7_json
from types import MappingProxyType as _F7MappingProxyType
from rawlsing_next.pre553_source_relations import guard_f7_wave_pair_comparability


@dataclass(frozen=True)
class F7DecomposedWaveChangeReceipt:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.payload_json) is not str or not self.payload_json:
            raise F7HistoricalChangeError("F7_RECEIPT_PAYLOAD_REQUIRED")
        if type(self.content_hash) is not str or len(self.content_hash) != 64:
            raise F7HistoricalChangeError("F7_RECEIPT_HASH_REQUIRED")
        parsed = _f7_json.loads(self.payload_json)
        if canonical_json(parsed) != self.payload_json or semantic_hash(parsed) != self.content_hash:
            raise F7HistoricalChangeError("F7_DECOMPOSED_WAVE_RECEIPT_HASH_MISMATCH")

    def material(self) -> Mapping[str, Any]:
        return _F7MappingProxyType(_f7_json.loads(self.payload_json))


def qualify_f7_comparable_wave_change(
    earlier: N8EWaveMeasurementSlice,
    later: N8EWaveMeasurementSlice,
    *,
    decision: N8ESourceComparabilityDecision,
    focus_code: str,
    publication_cutoff: str,
    earlier_published_at: str,
    later_published_at: str,
    measurement_invariance_grade: str = "METRIC_AND_SCALAR_INVARIANT",
    earlier_composition_shares: Mapping[str, F] | None = None,
    later_composition_shares: Mapping[str, F] | None = None,
    earlier_regime_tag: str = "REGIME_BASELINE",
    later_regime_tag: str = "REGIME_BASELINE",
    attempt_nearest_anchor_substitution: bool = False,
    attempt_pooled_pseudo_panel: bool = False,
    claim_individual_trajectory: bool = False,
    source_relation_resolver: Any | None = None,
) -> F7DecomposedWaveChangeReceipt:
    """Adjudicate comparable-wave N8E change while keeping attitude, composition & regime change distinct (T46)."""
    verify_no_test_helper_authority(earlier, later, decision, source_relation_resolver)
    if type(attempt_nearest_anchor_substitution) is not bool or attempt_nearest_anchor_substitution:
        raise F7HistoricalChangeError("T46_NEAREST_ANCHOR_SUBSTITUTION_FORBIDDEN")
    if type(attempt_pooled_pseudo_panel) is not bool or attempt_pooled_pseudo_panel:
        raise F7HistoricalChangeError("T46_POOLED_WAVE_PSEUDO_PANEL_FORBIDDEN")
    if type(claim_individual_trajectory) is not bool:
        raise F7HistoricalChangeError("claim_individual_trajectory must be bool")
    for lbl, val in (
        ("publication_cutoff", publication_cutoff),
        ("earlier_published_at", earlier_published_at),
        ("later_published_at", later_published_at),
        ("measurement_invariance_grade", measurement_invariance_grade),
        ("earlier_regime_tag", earlier_regime_tag),
        ("later_regime_tag", later_regime_tag),
    ):
        if type(val) is not str or not val.strip():
            raise F7HistoricalChangeError(f"{lbl} must be non-empty str")

    if source_relation_resolver is not None:
        try:
            guard_f7_wave_pair_comparability(
                source_relation_resolver,
                earlier.source_universe_ref,
                later.source_universe_ref,
                attempt_nearest_anchor_substitution=False,
                attempt_pooled_pseudo_panel=False,
            )
        except SourceRelationError as exc:
            doc_den = {
                "schema": "PYAT_F7_DECOMPOSED_COMPARABLE_WAVE_CHANGE@1.0.0",
                "outcome": "NONCOMPARABLE",
                "noncomparability_reasons": [f"SOURCE_RELATION_GUARD_DENIED:{exc}"],
                "attitude_change_track": None,
                "composition_change_track": None,
                "regime_change_track": None,
            }
            return F7DecomposedWaveChangeReceipt(canonical_json(doc_den), semantic_hash(doc_den))

    # Publication cutoff guard
    if earlier_published_at.strip() > publication_cutoff.strip() or later_published_at.strip() > publication_cutoff.strip():
        withheld = []
        if earlier_published_at.strip() > publication_cutoff.strip():
            withheld.append(earlier.source_id)
        if later_published_at.strip() > publication_cutoff.strip():
            withheld.append(later.source_id)
        doc_cut = {
            "schema": "PYAT_F7_DECOMPOSED_COMPARABLE_WAVE_CHANGE@1.0.0",
            "outcome": "WITHHELD_AFTER_PUBLICATION_CUTOFF",
            "publication_cutoff": publication_cutoff.strip(),
            "withheld_source_ids": withheld,
            "noncomparability_reasons": ["WAVE_PUBLISHED_AFTER_CUTOFF"],
            "attitude_change_track": None,
            "composition_change_track": None,
            "regime_change_track": None,
        }
        return F7DecomposedWaveChangeReceipt(canonical_json(doc_cut), semantic_hash(doc_cut))

    if measurement_invariance_grade.strip() not in {"METRIC_AND_SCALAR_INVARIANT", "EXACT_INSTRUMENT_INVARIANT"}:
        doc_inv = {
            "schema": "PYAT_F7_DECOMPOSED_COMPARABLE_WAVE_CHANGE@1.0.0",
            "outcome": "NONCOMPARABLE",
            "measurement_invariance_grade": measurement_invariance_grade.strip(),
            "noncomparability_reasons": [f"MEASUREMENT_INVARIANCE_FAILED:{measurement_invariance_grade.strip()}"],
            "earlier_denominators": earlier.denominator_ledger(),
            "later_denominators": later.denominator_ledger(),
            "attitude_change_track": None,
            "composition_change_track": None,
            "regime_change_track": None,
        }
        return F7DecomposedWaveChangeReceipt(canonical_json(doc_inv), semantic_hash(doc_inv))

    n8e = adjudicate_n8e_measured_change(
        earlier,
        later,
        decision=decision,
        focus_code=focus_code,
        claim_individual_trajectory=claim_individual_trajectory,
        source_relation_resolver=None,
    )

    comp_track: dict[str, Any] = {"status": "UNSPECIFIED_STRATA", "stratum_deltas": {}}
    if (earlier_composition_shares is None) != (later_composition_shares is None):
        raise F7HistoricalChangeError("Both earlier_composition_shares and later_composition_shares must be provided together")
    if earlier_composition_shares is not None and later_composition_shares is not None:
        if not isinstance(earlier_composition_shares, Mapping) or not isinstance(later_composition_shares, Mapping):
            raise F7HistoricalChangeError("Composition shares must be Mappings")
        if set(earlier_composition_shares.keys()) != set(later_composition_shares.keys()) or not earlier_composition_shares:
            raise F7HistoricalChangeError("Composition stratum keys must match and be non-empty")
        for lbl, shares_map in (("earlier", earlier_composition_shares), ("later", later_composition_shares)):
            for sk, sv in shares_map.items():
                if type(sk) is not str or not sk.strip():
                    raise F7HistoricalChangeError(f"Composition stratum key in {lbl} must be non-empty str")
                if not isinstance(sv, F) or sv < F(0, 1) or sv > F(1, 1):
                    raise F7HistoricalChangeError(f"Composition share {lbl}[{sk!r}] must be an exact Fraction in [0, 1]")
        if sum(earlier_composition_shares.values(), F(0, 1)) != F(1, 1) or sum(later_composition_shares.values(), F(0, 1)) != F(1, 1):
            raise F7HistoricalChangeError("Composition stratum shares must sum to 1")
        s_deltas = {
            k: _frac_dict(later_composition_shares[k] - earlier_composition_shares[k])
            for k in sorted(earlier_composition_shares)
        }
        shifted = any(later_composition_shares[k] != earlier_composition_shares[k] for k in earlier_composition_shares)
        comp_track = {
            "status": "COMPOSITION_SHIFT_OBSERVED" if shifted else "COMPOSITION_STABLE",
            "stratum_deltas": s_deltas,
        }

    regime_shifted = earlier_regime_tag.strip() != later_regime_tag.strip()
    regime_track = {
        "earlier_regime_tag": earlier_regime_tag.strip(),
        "later_regime_tag": later_regime_tag.strip(),
        "regime_tag_changed": regime_shifted,
        "institutional_authority_status": (
            "SEPARATE_N8S_PRIMARY_RECORD_REQUIRED_NOT_INFERRED_FROM_N8E"
            if regime_shifted
            else "NO_REGIME_TRANSITION_TAGGED"
        ),
    }

    att_track = (
        None
        if n8e["outcome"] == "NONCOMPARABLE"
        else {
            "outcome": n8e["outcome"],
            "delta_substantive_share": n8e["delta_substantive_share"],
            "uncertainty_interval_on_delta": n8e["uncertainty_interval_on_delta"],
            "earlier_period": earlier.wave_period,
            "later_period": later.wave_period,
        }
    )

    doc = {
        "schema": "PYAT_F7_DECOMPOSED_COMPARABLE_WAVE_CHANGE@1.0.0",
        "outcome": n8e["outcome"],
        "publication_cutoff": publication_cutoff.strip(),
        "measurement_invariance_grade": measurement_invariance_grade.strip(),
        "attitude_change_track": att_track,
        "composition_change_track": comp_track,
        "regime_change_track": regime_track,
        "tracks_kept_distinct": True,
        "pooled_pseudo_panel_used": False,
        "nearest_anchor_substituted": False,
        "individual_history_inferred": False,
        "noncomparability_reasons": list(n8e.get("noncomparability_reasons", [])),
        "n8e_core": n8e,
    }
    return F7DecomposedWaveChangeReceipt(canonical_json(doc), semantic_hash(doc))


@dataclass(frozen=True)
class StructuralTemporalPressureReceipt:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.payload_json) is not str or not self.payload_json:
            raise F7HistoricalChangeError("STRUCTURAL_PRESSURE_PAYLOAD_REQUIRED")
        if type(self.content_hash) is not str or len(self.content_hash) != 64:
            raise F7HistoricalChangeError("STRUCTURAL_PRESSURE_HASH_REQUIRED")
        parsed = _f7_json.loads(self.payload_json)
        if canonical_json(parsed) != self.payload_json or semantic_hash(parsed) != self.content_hash:
            raise F7HistoricalChangeError("STRUCTURAL_TEMPORAL_PRESSURE_HASH_MISMATCH")

    def material(self) -> Mapping[str, Any]:
        return _F7MappingProxyType(_f7_json.loads(self.payload_json))


def bind_n8s_structural_temporal_pressure(
    *,
    institutional_events: Sequence[N8SDatedInstitutionalEvent],
    comparable_anchors: Sequence[Mapping[str, Any]],
    sparse_v553_keys: Sequence[str],
    typed_gaps: Sequence[Mapping[str, str]],
    country_year_covariates: Mapping[str, Any],
    query_event_time: str,
    knowledge_cutoff_time: str,
    require_comparable_anchors: bool = True,
    allow_heuristic_pressure: bool = False,
    allow_undocumented_interpolation: bool = False,
    allow_future_knowledge_leakage: bool = False,
    deduce_institutional_change_from_attitude_shift_only: bool = False,
) -> StructuralTemporalPressureReceipt:
    """Bind dated N8S institutional events, authorized comparable anchors, sparse V553 keys & bitemporal windows (T47)."""
    verify_no_test_helper_authority(institutional_events, comparable_anchors)
    if type(allow_heuristic_pressure) is not bool or allow_heuristic_pressure:
        raise F7HistoricalChangeError("T47_HEURISTIC_TEMPORAL_PRESSURE_FORBIDDEN")
    if type(allow_undocumented_interpolation) is not bool or allow_undocumented_interpolation:
        raise F7HistoricalChangeError("T47_UNDOCUMENTED_INTERPOLATION_FORBIDDEN")
    if type(allow_future_knowledge_leakage) is not bool or allow_future_knowledge_leakage:
        raise F7HistoricalChangeError("T47_FUTURE_KNOWLEDGE_LEAKAGE_FORBIDDEN")
    if type(deduce_institutional_change_from_attitude_shift_only) is not bool or deduce_institutional_change_from_attitude_shift_only:
        raise F7HistoricalChangeError("T47_ATTITUDE_SHIFT_ALONE_CANNOT_CREATE_INSTITUTIONAL_CHANGE")
    if type(require_comparable_anchors) is not bool:
        raise F7HistoricalChangeError("require_comparable_anchors must be bool")
    if type(query_event_time) is not str or not query_event_time.strip():
        raise F7HistoricalChangeError("query_event_time must be non-empty str")
    if type(knowledge_cutoff_time) is not str or not knowledge_cutoff_time.strip():
        raise F7HistoricalChangeError("knowledge_cutoff_time must be non-empty str")

    ev_time = query_event_time.strip()
    kn_cut = knowledge_cutoff_time.strip()

    if isinstance(institutional_events, (str, bytes)) or not isinstance(institutional_events, Sequence) or not institutional_events:
        raise F7HistoricalChangeError("At least one dated N8SDatedInstitutionalEvent is required")
    for ev in institutional_events:
        if type(ev) is not N8SDatedInstitutionalEvent:
            raise F7HistoricalChangeError("institutional_events must contain exact N8SDatedInstitutionalEvent objects")

    if isinstance(sparse_v553_keys, (str, bytes)) or not isinstance(sparse_v553_keys, Sequence) or not sparse_v553_keys:
        raise F7HistoricalChangeError("Non-empty sparse_v553_keys required")
    v553_keys_clean = []
    for k in sparse_v553_keys:
        if type(k) is not str or not k.strip():
            raise F7HistoricalChangeError("sparse_v553_keys entries must be non-empty str")
        v553_keys_clean.append(k.strip())

    # Validate typed gaps (never interpolate across sparse gaps!)
    clean_gaps: list[dict[str, str]] = []
    if isinstance(typed_gaps, (str, bytes)) or not isinstance(typed_gaps, Sequence):
        raise F7HistoricalChangeError("typed_gaps must be a Sequence of Mappings, not str/bytes")
    for g in typed_gaps:
        if not isinstance(g, Mapping):
            raise F7HistoricalChangeError("typed_gap entry must be a Mapping")
        interp_flag = g.get("interpolated", False)
        if type(interp_flag) is not bool or interp_flag:
            raise F7HistoricalChangeError("T47_UNDOCUMENTED_INTERPOLATION_IN_GAP_FORBIDDEN")
        gs = str(g.get("gap_start") or "").strip()
        ge = str(g.get("gap_end") or "").strip()
        gk = str(g.get("gap_type") or "").strip()
        if not gs or not ge or gs >= ge or gk not in {"SPARSE_UNOBSERVED_WINDOW", "WITHHELD_ARCHIVE_GAP", "INSTITUTIONAL_SUSPENSION_GAP"}:
            raise F7HistoricalChangeError(f"Invalid typed gap specification: {g!r}")
        clean_gaps.append({"gap_start": gs, "gap_end": ge, "gap_type": gk})

    # Separate event time from knowledge time: withhold events known only AFTER knowledge_cutoff_time
    known_events = [e for e in institutional_events if e.known_at_time <= kn_cut]
    withheld_future_event_ids = sorted(e.event_id for e in institutional_events if e.known_at_time > kn_cut)
    active_events = [
        e for e in known_events
        if e.effective_time <= ev_time and (e.expiry_time is None or ev_time < e.expiry_time)
    ]

    # Validate separately authorized comparable anchors
    admitted_anchors: list[dict[str, Any]] = []
    for anc in comparable_anchors:
        if not isinstance(anc, Mapping):
            raise F7HistoricalChangeError("comparable_anchor must be a Mapping")
        if anc.get("comparability_authorized") is not True:
            raise F7HistoricalChangeError("Comparable anchor lacks separate comparability authorization (T47)")
        aid = str(anc.get("anchor_id") or "").strip()
        auth_ref = str(anc.get("comparability_authority_ref") or "").strip()
        prov_ref = str(anc.get("provenance_ref") or "").strip()
        win_start = str(anc.get("window_start") or "").strip()
        win_end = str(anc.get("window_end") or "").strip()
        anc_known = str(anc.get("known_at_time") or "").strip()
        p_val = anc.get("anchor_pressure")
        if not aid or not auth_ref or not prov_ref or not win_start or not win_end or not anc_known or win_start >= win_end:
            raise F7HistoricalChangeError(f"Incomplete comparable anchor fields on {aid!r}")
        if not isinstance(p_val, F):
            raise F7HistoricalChangeError(f"Anchor {aid} anchor_pressure must be exact Fraction")
        if anc_known > kn_cut:
            # Future-known anchor cannot leak across knowledge_cutoff_time!
            continue
        admitted_anchors.append({
            "anchor_id": aid,
            "comparability_authority_ref": auth_ref,
            "provenance_ref": prov_ref,
            "window_start": win_start,
            "window_end": win_end,
            "known_at_time": anc_known,
            "anchor_pressure": p_val,
        })

    if require_comparable_anchors and not admitted_anchors:
        raise F7HistoricalChangeError("T47_MISSING_REQUIRED_AUTHORIZED_COMPARABLE_ANCHORS")

    applicable_anchors = [
        a for a in admitted_anchors
        if a["window_start"] <= ev_time < a["window_end"]
    ]

    # Net structural temporal pressure depends ONLY on active N8S events + applicable in-window authorized anchors
    # (never on country-year covariates, which are recorded strictly as non-issuing audit metadata)
    total_anchor_pressure = sum((a["anchor_pressure"] for a in applicable_anchors), F(0, 1))
    event_count_factor = F(len(active_events), 1)
    applicable_pressure = total_anchor_pressure if active_events else F(0, 1)

    in_gap = [g for g in clean_gaps if g["gap_start"] <= ev_time < g["gap_end"]]
    doc = {
        "schema": "PYAT_F7_N8S_STRUCTURAL_TEMPORAL_PRESSURE@1.0.0",
        "query_event_time": ev_time,
        "knowledge_cutoff_time": kn_cut,
        "event_time_separated_from_knowledge_time": True,
        "sparse_v553_keys": sorted(set(v553_keys_clean)),
        "active_n8s_event_ids": sorted(e.event_id for e in active_events),
        "active_n8s_event_provenance": sorted({r for e in active_events for r in e.evidence_records}),
        "withheld_future_known_event_ids": withheld_future_event_ids,
        "applicable_anchor_ids": [a["anchor_id"] for a in sorted(applicable_anchors, key=lambda x: x["anchor_id"])],
        "applicable_anchors": [
            {
                "anchor_id": a["anchor_id"],
                "comparability_authority_ref": a["comparability_authority_ref"],
                "provenance_ref": a["provenance_ref"],
                "window_start": a["window_start"],
                "window_end": a["window_end"],
                "anchor_pressure": _frac_dict(a["anchor_pressure"]),
            }
            for a in sorted(applicable_anchors, key=lambda x: x["anchor_id"])
        ],
        "active_event_count": int(event_count_factor.numerator),
        "applicable_structural_pressure": _frac_dict(applicable_pressure),
        "active_typed_gaps": in_gap,
        "all_typed_gaps": clean_gaps,
        "country_year_covariates_ignored_by_pressure_law": True,
        "retained_country_year_covariate_keys": sorted(str(k) for k in (country_year_covariates or {}).keys()),
    }
    return StructuralTemporalPressureReceipt(canonical_json(doc), semantic_hash(doc))
