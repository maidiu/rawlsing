"""First Commission (T01-T23) portable observation harness, prospective lowering, and cold S04->FF01 weld.

Composes existing immutable owners without modifying any of the 16 byte-locked
runtime owner modules or minting source, scientific, currentness, or SOROK
architecture authority:
- T04: PortableObservationHarness tracking physical opens, decodes, session
  builds, I03 calls, S2-F publications, bytes, elapsed time, and peak RSS, plus
  portable 2-operation synthetic packet execution across moved scratch roots
  with checkpoint interruption and idempotent retry.
- T05/T06/T08: Edition/roster reconciliation (Original35 vs SRC36, 334 active
  across 336 slots including zero-row ET/KH) and independent TREISAR six-coordinate
  F03 + F08 override + QRA/QUC semantic parity check decoupled from I02.
- T13/T14: Durable 13-family S2-C Parquet C11 estate + S2-D SavedC11Admission
  cold-process reopen and S2-F durable publication.
- T18/T19: Prospective universal_grammar (enumerate_frontier -> lower_frontier)
  compilation for non-SRC04 (and SRC04) forms without hand-written recipes,
  reconciling 100% of proposed operation IDs to runtime units or typed refusals.
- T20/T23: Cold CountrySavedProduct / S04ColdBundle -> S04ExternalRootPin ->
  fresh-process FF01ObservedJoint weld with zero extra I03 executions and
  strict dual-grade FF01_DESCRIPTIVE_SOURCEFREE vs
  FF01_DESCRIPTIVE_ORIGINAL_SOURCE_GRANTED permission ceiling.

Standing locks preserved:
- PYAT -> SOROK ARCHITECTURE_ADMISSION = "CLOSED"
- A124_UPSTREAM_ADMISSION = "NONE_PROVEN"
- receiving_status = "HQ_CURRENTNESS_HOLD"
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from contextlib import ExitStack
from dataclasses import dataclass, replace
import hashlib
import json
import os
from pathlib import Path
import resource
import sys
import time
from types import MappingProxyType
from typing import Any
from functools import wraps

from PYAT_COUNTRY_ISSUED_PACKET import load_packet
from PYAT_OD_HARMONIZER_COMPILER import (
    AxisEffectiveODSpec,
    DiscoveryRuleSpec,
    QueryRecipeSpec,
    compile_axis_spec_from_od,
    compile_universal_multifield_workload,
    parse_code_scalar,
)
from PYAT_WAVE_R157_ADAPTER import (
    BoundWaveEstate,
    make_pinned_result_use_resolver,
)
from rawlsing_next._pre553_direct_i02_sourcefree import direct_sections_from_candidate
from rawlsing_next.field_forge_generic_empirical_ingress import (
    FF01ObservedJoint,
)
from rawlsing_next.pre553_asked_eligible_raw_distribution import (
    POLICY as ASKED_ELIGIBLE_POLICY,
    PROFILE_FIELD as ASKED_ELIGIBLE_PROFILE_FIELD,
    include_asked_eligible_states,
)
from rawlsing_next.pre553_c11_ingest import (
    C11SourceReleaseCandidate,
    INGEST_CONTRACT_VERSION,
    SourceReleaseManifest,
    build_candidate_replay_manifest,
    ingest_c11_source_release,
)
from rawlsing_next.pre553_c11_integrity import (
    QuestionVariableBinding,
    RespondentIdentity,
    TypedAbsence,
)
from rawlsing_next.pre553_c11_repository import C11Repository
from rawlsing_next.pre553_carrier_execution import RuntimeObjectCatalog
from rawlsing_next.pre553_empirical_objects import (
    AuthoritySnapshot,
    EmpiricalCoordinateFact,
    EmpiricalPredicate,
    EmpiricalQuerySpec,
    EmpiricalUniverse,
    ExactRef,
    RespondentEvent,
    RoutingEligibilityFact,
    canonical_json,
    exact_ref,
    make_empirical_predicate,
    semantic_hash,
)
from rawlsing_next.pre553_issued_workload import (
    IssuedWorkloadRecord,
    NativeWorkload,
    operation_jobs,
)
from rawlsing_next.pre553_native_workload_binding import (
    TestOnlyDecisionResolver,
)
from rawlsing_next.pre553_route_b_production import I03ExecutionRequest
from rawlsing_next.pre553_s04_cold_custody import (
    SOURCEFREE_ASSERTION,
    S04ColdCustodyError,
    S04ExternalRootPin,
    freeze_s04_i03_sourcefree,
    write_s04_sourcefree_private,
)
from rawlsing_next.pre553_s04_ff01_consumer import (
    receive_ff01_from_s04,
)
from rawlsing_next.pre553_s04_observed_research import receive_s04_i03_research
from rawlsing_next.pre553_saved_c11_admission import SavedC11Admission
from rawlsing_next.pre553_saved_durable_delivery import (
    ColdSavedProduct,
    open_country_product,
)
from rawlsing_next.pre553_physical_decoder import (
    PhysicalCell,
    PhysicalMissingState,
)
from rawlsing_next.pre553_source_backed_c11_facade import (
    ExactPhysicalCellStream,
    GovernedC11Projection,
    project_c11_candidate_from_physical_cells,
)
from rawlsing_next.pre553_source_native_preimage_adapter import (
    NativeSourceIdentity,
    NativeSourcePackage,
    NativeSourceRule,
    materialize_native_preimages,
)
from rawlsing_next.pre553_source_direct_parquet_estate import (
    EstateReceipt,
    write_direct_estate,
)
from rawlsing_next.universal_grammar.enumerate import (
    conservation_report,
    enumerate_frontier,
)
from rawlsing_next.universal_grammar.native_map import (
    SUPPORTED,
    LoweringPlan,
    NativeCatalog,
    lower_frontier,
)
from rawlsing_next.universal_grammar.types import (
    ADMINISTERED,
    ELIGIBLE,
    NOT_ADMINISTERED,
    SCALAR_TOPOLOGY,
    DirectionGrant,
    GrammarPolicy,
    HeldRecord,
    MeasurePlan,
    Occurrence,
    OccurrenceKey,
    ScientificFrontier,
    SourceInventory,
    typed_value_key,
)

ARCHITECTURE_ADMISSION = "CLOSED"
A124_UPSTREAM_ADMISSION = "NONE_PROVEN"
RECEIVING_STATUS = "HQ_CURRENTNESS_HOLD"

PERMISSION_SOURCEFREE = ("FF01_DESCRIPTIVE_SOURCEFREE",)
PERMISSION_ORIGINAL_GRANTED = ("FF01_DESCRIPTIVE_ORIGINAL_SOURCE_GRANTED",)

SCHEMA_OBSERVATION = "PYAT_T04_PORTABLE_OBSERVATION_RECEIPT@1"
SCHEMA_COLD_FF01 = "PYAT_T23_COLD_FF01_RECEPTION_RECEIPT@1"
SCHEMA_EXTERNAL_PIN = "PYAT_T23_EXTERNAL_ROOT_PIN@1"
SCHEMA_TREISAR_PARITY = "PYAT_T08_TREISAR_SEMANTIC_PARITY@1"
SCHEMA_PROSPECTIVE_LOWERING = "PYAT_T18_T19_PROSPECTIVE_WAVE_LOWERING@1"


class ColdFF01WeldError(ValueError):
    """Typed fail-closed error for First Commission (T01-T23) operations."""


def _require(ok: bool, code: str) -> None:
    if not ok:
        raise ColdFF01WeldError(code)


def _peak_rss_bytes() -> int:
    self_rss = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    child_rss = int(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    scale = 1 if sys.platform == "darwin" else 1024
    return (self_rss + child_rss) * scale


def _dir_bytes(path: Path) -> int:
    if not path.exists():
        return 0
    if path.is_file():
        return path.stat().st_size
    total = 0
    for item in path.rglob("*"):
        if item.is_file() and not item.is_symlink():
            total += item.stat().st_size
    return total


# ---------------------------------------------------------------------------
# T04: Portable runtime observation harness (counts actual runtime calls)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ObservationSnapshot:
    schema: str
    label: str
    physical_opens: int
    physical_cell_decodes: int
    session_builds: int
    saved_admissions_opened: int
    i03_calls: int
    publications: int
    cold_reopens: int
    ff01_receptions: int
    elapsed_seconds: float
    retained_bytes: int
    peak_tree_rss_bytes: int
    value_reads: int
    output_digest: str

    def deterministic_projection(self) -> dict[str, Any]:
        """Deterministic behavioral projection excluding wall-clock timing & RSS."""
        return {
            "schema": self.schema,
            "label": self.label,
            "physical_opens": self.physical_opens,
            "physical_cell_decodes": self.physical_cell_decodes,
            "session_builds": self.session_builds,
            "saved_admissions_opened": self.saved_admissions_opened,
            "i03_calls": self.i03_calls,
            "publications": self.publications,
            "cold_reopens": self.cold_reopens,
            "ff01_receptions": self.ff01_receptions,
            "value_reads": self.value_reads,
            "output_digest": self.output_digest,
        }


class PortableObservationHarness:
    """Runtime execution counter wrapping incumbent C11, I03, S2-F, and FF01 owners."""

    def __init__(self, label: str, *, watched_root: str | Path | None = None) -> None:
        _require(type(label) is str and bool(label.strip()), "OBSERVATION_LABEL_REQUIRED")
        self.label = label.strip()
        self.watched_root = Path(watched_root) if watched_root is not None else None
        self.physical_opens = 0
        self.physical_cell_decodes = 0
        self.session_builds = 0
        self.saved_admissions_opened = 0
        self.i03_calls = 0
        self.publications = 0
        self.cold_reopens = 0
        self.ff01_receptions = 0
        self.value_digests: list[str] = []
        self._started = 0.0
        self._elapsed = 0.0
        self._stack: ExitStack | None = None

    def record_value_read(self, material_obj: Any) -> str:
        digest = semantic_hash(material_obj)
        self.value_digests.append(digest)
        return digest

    def __enter__(self) -> "PortableObservationHarness":
        _require(self._stack is None, "OBSERVATION_HARNESS_ALREADY_ACTIVE")
        import rawlsing_next.pre553_carrier_execution as ce_mod
        import rawlsing_next.pre553_country_numeric_carrier as cnc_mod
        import rawlsing_next.pre553_durable_empirical_closure as dec_mod
        import rawlsing_next.pre553_physical_decoder as pd_mod
        import rawlsing_next.pre553_prepared_saved_i03 as psi_mod
        import rawlsing_next.pre553_s04_ff01_consumer as ff_mod
        import rawlsing_next.pre553_s04_first_consumer as sfc_mod
        import rawlsing_next.pre553_saved_c11_admission as sca_mod
        import rawlsing_next.pre553_saved_durable_delivery as sdd_mod
        import rawlsing_next.pre553_source_backed_c11_facade as sbcf_mod
        import sqlite3

        def _bind_attr(stk: ExitStack, target: Any, attr_name: str, replacement: Any) -> None:
            t_dict = getattr(target, "__dict__", {})
            had_own = attr_name in t_dict
            raw_prev = t_dict[attr_name] if had_own else getattr(target, attr_name)
            setattr(target, attr_name, replacement)

            def _restore() -> None:
                if had_own or not isinstance(target, type):
                    setattr(target, attr_name, raw_prev)
                else:
                    delattr(target, attr_name)

            stk.callback(_restore)

        self._started = time.monotonic()
        stack = ExitStack()
        try:
            orig_connect = sqlite3.connect

            @wraps(orig_connect)
            def traced_connect(database, *args, **kwargs):
                db_str = str(database)
                if ".sqlite" in db_str and ".i02-proof.sqlite" not in db_str:
                    self.physical_opens += 1
                return orig_connect(database, *args, **kwargs)

            _bind_attr(stack, sqlite3, "connect", traced_connect)

            orig_nc_cell_at = cnc_mod.NumericColumn.cell_at

            @wraps(orig_nc_cell_at)
            def traced_nc_cell_at(col_self, *args, **kwargs):
                self.physical_cell_decodes += 1
                return orig_nc_cell_at(col_self, *args, **kwargs)

            _bind_attr(stack, cnc_mod.NumericColumn, "cell_at", traced_nc_cell_at)

            orig_epcs_iter = sbcf_mod.ExactPhysicalCellStream.iter_cells

            @wraps(orig_epcs_iter)
            def traced_epcs_iter(stream_self, *args, **kwargs):
                for cell in orig_epcs_iter(stream_self, *args, **kwargs):
                    self.physical_cell_decodes += 1
                    yield cell

            _bind_attr(stack, sbcf_mod.ExactPhysicalCellStream, "iter_cells", traced_epcs_iter)

            if hasattr(pd_mod, "PhysicalSourceIncidence"):
                orig_psi_batches = pd_mod.PhysicalSourceIncidence._iter_batches

                @wraps(orig_psi_batches)
                def traced_psi_batches(inc_self, *args, **kwargs):
                    for batch in orig_psi_batches(inc_self, *args, **kwargs):
                        self.physical_cell_decodes += len(batch)
                        yield batch

                _bind_attr(stack, pd_mod.PhysicalSourceIncidence, "_iter_batches", traced_psi_batches)

            orig_cws_init = cnc_mod.CountryWorkloadSession.__init__

            @wraps(orig_cws_init)
            def traced_cws_init(sess_self, *args, **kwargs):
                self.session_builds += 1
                return orig_cws_init(sess_self, *args, **kwargs)

            _bind_attr(stack, cnc_mod.CountryWorkloadSession, "__init__", traced_cws_init)

            orig_sca_open = sca_mod.SavedC11Admission.open

            def traced_sca_open_cm(_cls, *args, **kwargs):
                self.saved_admissions_opened += 1
                return orig_sca_open(*args, **kwargs)

            _bind_attr(stack, sca_mod.SavedC11Admission, "open", classmethod(traced_sca_open_cm))

            orig_cn_exec = ce_mod.CarrierNeutralResearchExecutor.execute_i03

            @wraps(orig_cn_exec)
            def traced_cn_exec(exec_self, *args, **kwargs):
                self.i03_calls += 1
                return orig_cn_exec(exec_self, *args, **kwargs)

            _bind_attr(stack, ce_mod.CarrierNeutralResearchExecutor, "execute_i03", traced_cn_exec)

            orig_psi_exec = psi_mod.PreparedI03Session.execute_i03

            @wraps(orig_psi_exec)
            def traced_psi_exec(sess_self, *args, **kwargs):
                self.i03_calls += 1
                return orig_psi_exec(sess_self, *args, **kwargs)

            _bind_attr(stack, psi_mod.PreparedI03Session, "execute_i03", traced_psi_exec)

            orig_pub = dec_mod.publish_empirical_closure

            @wraps(orig_pub)
            def traced_pub(*args, **kwargs):
                self.publications += 1
                return orig_pub(*args, **kwargs)

            _bind_attr(stack, dec_mod, "publish_empirical_closure", traced_pub)
            _bind_attr(stack, sdd_mod, "publish_empirical_closure", traced_pub)

            orig_open_cl = dec_mod.open_empirical_closure

            @wraps(orig_open_cl)
            def traced_open_cl(*args, **kwargs):
                self.cold_reopens += 1
                return orig_open_cl(*args, **kwargs)

            _bind_attr(stack, dec_mod, "open_empirical_closure", traced_open_cl)
            _bind_attr(stack, sdd_mod, "open_empirical_closure", traced_open_cl)

            orig_ff01 = ff_mod.receive_ff01_from_s04

            @wraps(orig_ff01)
            def traced_ff01(*args, **kwargs):
                self.ff01_receptions += 1
                res = orig_ff01(*args, **kwargs)
                self.record_value_read(res.semantic_projection())
                return res

            _bind_attr(stack, ff_mod, "receive_ff01_from_s04", traced_ff01)
            _bind_attr(stack, sfc_mod, "receive_ff01_from_s04", traced_ff01)
            _bind_attr(stack, sys.modules[__name__], "receive_ff01_from_s04", traced_ff01)
        except BaseException:
            stack.close()
            raise

        self._stack = stack
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self._elapsed = time.monotonic() - self._started
        if self._stack is not None:
            self._stack.__exit__(exc_type, exc, tb)
            self._stack = None

    def snapshot(self, *, require_value_read: bool = False) -> ObservationSnapshot:
        if require_value_read:
            _require(bool(self.value_digests), "NO_ACTUAL_VALUE_CONSUMED_IMPORT_OR_LOG_REPLAY_REJECTED")
        retained = _dir_bytes(self.watched_root) if self.watched_root is not None else 0
        out_digest = semantic_hash(self.value_digests)
        return ObservationSnapshot(
            schema=SCHEMA_OBSERVATION,
            label=self.label,
            physical_opens=self.physical_opens,
            physical_cell_decodes=self.physical_cell_decodes,
            session_builds=self.session_builds,
            saved_admissions_opened=self.saved_admissions_opened,
            i03_calls=self.i03_calls,
            publications=self.publications,
            cold_reopens=self.cold_reopens,
            ff01_receptions=self.ff01_receptions,
            elapsed_seconds=round(self._elapsed, 6),
            retained_bytes=retained,
            peak_tree_rss_bytes=_peak_rss_bytes(),
            value_reads=len(self.value_digests),
            output_digest=out_digest,
        )


# ---------------------------------------------------------------------------
# T05 & T08: Edition/roster reconciliation & TREISAR F03/F08 semantic parity
# ---------------------------------------------------------------------------


def reconcile_estate_edition_roster(
    waves_table: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Verify the 36-wave roster invariant (Original35 vs SRC36, 334 active / 336 slots)."""
    _require(len(waves_table) == 36, f"EXPECTED_36_WAVES_GOT:{len(waves_table)}")
    ids = [str(w["id"]) for w in waves_table]
    _require(len(set(ids)) == 36, "DUPLICATE_WAVE_ID_IN_ROSTER")
    orig35 = [w for w in waves_table if w.get("roster") == "Original35"]
    ext = [w for w in waves_table if w.get("roster") != "Original35"]
    _require(len(orig35) == 35 and len(ext) == 1 and ext[0]["id"] == "SRC36", "ORIGINAL35_VS_SRC36_SPLIT_DRIFT")
    active_partitions = 0
    empty_slots: list[str] = []
    for w in waves_table:
        wid = str(w["id"])
        ar = w.get("active_reported")
        _require(ar is None or ar == "" or (type(ar) is int and ar >= 0), f"INVALID_ACTIVE_REPORTED:{wid}:{ar!r}")
        active_partitions += ar if type(ar) is int else 0
        es = w.get("empty_slot")
        _require(es is None or es == "" or (type(es) is str and bool(es.strip())), f"INVALID_EMPTY_SLOT:{wid}:{es!r}")
        if es:
            empty_slots.append(f"{wid}:{es.strip()}")
    total_slots = active_partitions + len(empty_slots)
    _require(active_partitions == 334 and len(empty_slots) == 2 and total_slots == 336, "PARTITION_SLOT_CENSUS_DRIFT")
    return {
        "total_waves": 36,
        "original35_count": 35,
        "extension_waves": ("SRC36",),
        "active_partitions": active_partitions,
        "empty_zero_row_slots": tuple(empty_slots),
        "total_slots": total_slots,
    }


@dataclass(frozen=True)
class TreisarF03Coordinate:
    field_name: str
    proposition: str
    role: str
    direction_polarity: str
    source_language: str
    category_domain: tuple[int | str, ...]
    modality: str
    evidence_anchor: str
    dissent_note: str | None = None

    def __post_init__(self) -> None:
        for attr in (
            "field_name",
            "proposition",
            "role",
            "direction_polarity",
            "source_language",
            "modality",
            "evidence_anchor",
        ):
            val = getattr(self, attr)
            _require(type(val) is str and bool(val.strip()), f"TREISAR_F03_MISSING:{attr}")
        _require(
            self.direction_polarity in ("ASCENDING", "DESCENDING", "NOMINAL_UNORDERED", "BIPOLAR_SYMMETRIC"),
            f"INVALID_TREISAR_POLARITY:{self.direction_polarity}",
        )
        _require(
            self.modality in (
                "OBSERVED_ACTION_PRACTICE",
                "DECLARED_ATTITUDE_INTENT",
                "OBJECTIVE_BIOGRAPHICAL_CONDITION",
                "INSTITUTIONAL_EXPOSURE",
            ),
            f"INVALID_TREISAR_MODALITY:{self.modality}",
        )
        _require(type(self.category_domain) is tuple and len(self.category_domain) >= 2, "TREISAR_DOMAIN_REQUIRED")
        _require(
            all((type(x) is int) or (type(x) is str and bool(x.strip())) for x in self.category_domain),
            "TREISAR_INVALID_DOMAIN_CODE_TYPE",
        )
        _require(
            len({str(x).strip() for x in self.category_domain}) == len(self.category_domain),
            "TREISAR_DUPLICATE_DOMAIN_CODE",
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "field_name": self.field_name,
            "proposition": self.proposition,
            "role": self.role,
            "direction_polarity": self.direction_polarity,
            "source_language": self.source_language,
            "category_domain": [str(x) for x in self.category_domain],
            "modality": self.modality,
            "evidence_anchor": self.evidence_anchor,
            "dissent_note": self.dissent_note,
        }


@dataclass(frozen=True)
class TreisarF08Override:
    override_id: str
    target_field_name: str
    authority_ref: ExactRef
    override_kind: str
    replacement_polarity: str | None = None
    replacement_modality: str | None = None
    supersedes_ref: str | None = None
    dissent_retained: str | None = None

    def __post_init__(self) -> None:
        _require(type(self.override_id) is str and bool(self.override_id.strip()), "F08_OVERRIDE_ID_REQUIRED")
        _require(type(self.target_field_name) is str and bool(self.target_field_name.strip()), "F08_TARGET_REQUIRED")
        _require(type(self.authority_ref) is ExactRef, "F08_EXACT_AUTHORITY_REF_REQUIRED")
        _require(
            self.override_kind in ("F08_DIRECTION_OVERRIDE", "F08_MODALITY_OVERRIDE", "QRA_EXCEPTION", "QUC_EXCEPTION"),
            f"F08_UNKNOWN_OVERRIDE_KIND:{self.override_kind}",
        )
        _require(
            self.replacement_polarity is not None or self.replacement_modality is not None
            or self.override_kind in ("QRA_EXCEPTION", "QUC_EXCEPTION"),
            "F08_EMPTY_OVERRIDE_EFFECT",
        )
        if self.replacement_polarity is not None:
            _require(
                type(self.replacement_polarity) is str
                and self.replacement_polarity in ("ASCENDING", "DESCENDING", "NOMINAL_UNORDERED", "BIPOLAR_SYMMETRIC"),
                f"INVALID_F08_REPLACEMENT_POLARITY:{self.replacement_polarity!r}",
            )
        if self.replacement_modality is not None:
            _require(
                type(self.replacement_modality) is str
                and self.replacement_modality in (
                    "OBSERVED_ACTION_PRACTICE",
                    "DECLARED_ATTITUDE_INTENT",
                    "OBJECTIVE_BIOGRAPHICAL_CONDITION",
                    "INSTITUTIONAL_EXPOSURE",
                ),
                f"INVALID_F08_REPLACEMENT_MODALITY:{self.replacement_modality!r}",
            )
        if self.supersedes_ref is not None:
            _require(
                type(self.supersedes_ref) is str
                and bool(self.supersedes_ref.strip())
                and self.supersedes_ref != self.override_id,
                f"INVALID_F08_SUPERSEDES_REF:{self.supersedes_ref!r}",
            )


def _extract_od_field_codes(od_rec: Mapping[str, Any]) -> set[str]:
    od_codes: set[str] = set()
    for map_key in ("response_states", "value_labels", "categories", "codes", "state_map"):
        raw_map = od_rec.get(map_key)
        if isinstance(raw_map, Mapping):
            for k in raw_map:
                od_codes.add(str(parse_code_scalar(k)))
        elif isinstance(raw_map, Sequence) and not isinstance(raw_map, (str, bytes)):
            for row in raw_map:
                if isinstance(row, Mapping) and "code" in row:
                    od_codes.add(str(parse_code_scalar(row["code"])))
    ans = od_rec.get("answer_space")
    if isinstance(ans, Mapping):
        for k in ("substantive_codes", "special_codes", "codes", "menu_codes"):
            seq = ans.get(k)
            if isinstance(seq, Sequence) and not isinstance(seq, (str, bytes)):
                for item in seq:
                    if isinstance(item, Mapping) and "code" in item:
                        od_codes.add(str(parse_code_scalar(item["code"])))
                    elif item is not None:
                        od_codes.add(str(parse_code_scalar(item)))
    row_obj = od_rec.get("row")
    if isinstance(row_obj, Mapping):
        nvl_raw = row_obj.get("native_value_labels_json")
        if isinstance(nvl_raw, str) and nvl_raw.strip():
            try:
                parsed = json.loads(nvl_raw)
                if isinstance(parsed, Mapping):
                    for k in parsed:
                        od_codes.add(str(parse_code_scalar(k)))
            except ValueError:
                pass
    return od_codes


def verify_treisar_f03_f08_semantic_parity(
    *,
    source_id: str,
    od_document: Mapping[str, Any],
    f03: TreisarF03Coordinate,
    f08_overrides: Sequence[TreisarF08Override] = (),
    expected_consumer_modality: str | None = None,
    expected_consumer_polarity: str | None = None,
) -> dict[str, Any]:
    """Bind six-coordinate TREISAR F03 + F08/QRA/QUC rules independently of I02 (T08)."""
    _require(type(f03) is TreisarF03Coordinate, "EXACT_TREISAR_F03_REQUIRED")
    records = (
        od_document.get("fields")
        or od_document.get("d_records")
        or od_document.get("records")
        or od_document.get("variables")
    )
    rec_by_lower: dict[str, Mapping[str, Any]] = {}
    if isinstance(records, Mapping):
        for k, v in records.items():
            if isinstance(v, Mapping):
                lk = str(k).strip().lower()
                _require(lk not in rec_by_lower, f"TREISAR_AMBIGUOUS_DUPLICATE_OD_FIELD:{k}")
                rec_by_lower[lk] = v
    elif isinstance(records, Sequence) and not isinstance(records, (str, bytes)):
        for item in records:
            if isinstance(item, Mapping):
                nm = item.get("variable") or item.get("field_name") or item.get("source_variable_code") or item.get("name")
                if nm:
                    lk = str(nm).strip().lower()
                    _require(lk not in rec_by_lower, f"TREISAR_AMBIGUOUS_DUPLICATE_OD_FIELD:{nm}")
                    rec_by_lower[lk] = item

    _require(f03.field_name.lower() in rec_by_lower, f"TREISAR_UNISSUED_FIELD_SELECTOR:{source_id}:{f03.field_name}")
    od_rec = rec_by_lower[f03.field_name.lower()]
    status_str = str(od_rec.get("adjudication_status") or od_rec.get("status") or "")
    _require("AMBIGUOUS" not in status_str.upper() and "W6_CONFLICT" not in status_str.upper(),
             f"TREISAR_AMBIGUOUS_W6_REJECTED:{f03.field_name}")

    od_codes = _extract_od_field_codes(od_rec)
    if od_codes:
        declared = {str(parse_code_scalar(c)) for c in f03.category_domain}
        _require(declared <= od_codes, f"TREISAR_DOMAIN_UNSUPPORTED_BY_OD:{f03.field_name}")

    _require(all(type(ov) is TreisarF08Override for ov in f08_overrides), "EXACT_TREISAR_F08_OVERRIDE_REQUIRED")
    applicable = [ov for ov in f08_overrides if ov.target_field_name.lower() == f03.field_name.lower()]
    foreign = [ov for ov in f08_overrides if ov.target_field_name.lower() != f03.field_name.lower()]
    _require(not foreign, "TREISAR_F08_FOREIGN_FIELD_SELECTOR_REJECTED")
    ov_by_id: dict[str, TreisarF08Override] = {}
    for ov in applicable:
        _require(ov.override_id not in ov_by_id, f"TREISAR_DUPLICATE_F08_OVERRIDE_ID:{ov.override_id}")
        ov_by_id[ov.override_id] = ov
    for ov in applicable:
        if ov.supersedes_ref is not None:
            _require(ov.supersedes_ref in ov_by_id, f"TREISAR_DANGLING_F08_SUPERSEDES_REF:{ov.supersedes_ref}")
    for ov in applicable:
        seen_ids: set[str] = set()
        cur_id: str | None = ov.override_id
        while cur_id is not None:
            _require(cur_id not in seen_ids, f"TREISAR_CYCLIC_F08_SUPERSEDES_CHAIN:{cur_id}")
            seen_ids.add(cur_id)
            cur_id = ov_by_id[cur_id].supersedes_ref
    if applicable:
        superseded = {ov.supersedes_ref for ov in applicable if ov.supersedes_ref is not None}
        active = [ov for ov in applicable if ov.override_id not in superseded]
        _require(len(active) == 1, f"TREISAR_AMBIGUOUS_CONCURRENT_F08_OVERRIDES:{f03.field_name}")
        chosen_ov = active[0]
    else:
        chosen_ov = None

    eff_polarity = f03.direction_polarity
    eff_modality = f03.modality
    exceptions: list[str] = []
    if chosen_ov is not None:
        if chosen_ov.replacement_polarity is not None:
            eff_polarity = chosen_ov.replacement_polarity
        if chosen_ov.replacement_modality is not None:
            eff_modality = chosen_ov.replacement_modality
        if chosen_ov.override_kind in ("QRA_EXCEPTION", "QUC_EXCEPTION"):
            exceptions.append(chosen_ov.override_kind)

    if expected_consumer_polarity is not None:
        _require(
            eff_polarity == expected_consumer_polarity,
            f"TREISAR_CONSUMER_POLARITY_MISMATCH:{eff_polarity}!={expected_consumer_polarity}",
        )
    if expected_consumer_modality is not None:
        _require(
            eff_modality == expected_consumer_modality,
            f"TREISAR_CONSUMER_ACTION_VS_INTENT_MISMATCH:{eff_modality}!={expected_consumer_modality}",
        )

    material_doc = {
        "schema": SCHEMA_TREISAR_PARITY,
        "source_id": source_id,
        "f03": f03.as_dict(),
        "effective_polarity": eff_polarity,
        "effective_modality": eff_modality,
        "active_override": None if chosen_ov is None else {
            "override_id": chosen_ov.override_id,
            "override_kind": chosen_ov.override_kind,
            "authority_ref": chosen_ov.authority_ref.as_dict(),
            "supersedes_ref": chosen_ov.supersedes_ref,
            "dissent_retained": chosen_ov.dissent_retained,
        },
        "exceptions": sorted(exceptions),
        "authority_minted": False,
    }
    digest = semantic_hash(material_doc)
    return {**material_doc, "semantic_parity_sha256": digest}


# ---------------------------------------------------------------------------
# T18 & T19: Prospective universal_grammar -> Runtime lowering (zero hand recipes)
# ---------------------------------------------------------------------------


def _mk_synthetic_ref(kind: str, tag: str, extra: Any = None) -> ExactRef:
    h = semantic_hash({"kind": kind, "tag": tag, "extra": extra})
    return ExactRef(kind, f"urn:rawlsing:first-commission:{kind.lower()}:{tag}:{h[:16]}", h)


def _target_key_json(targets: Sequence[OccurrenceKey]) -> str:
    return json.dumps([t.key for t in targets], sort_keys=False, separators=(",", ":"))


def _build_native_catalog_for_projection(
    *,
    source_id: str,
    edition_sha256: str,
    projection: GovernedC11Projection,
    inventory: SourceInventory,
    policy: GrammarPolicy,
    frontier: ScientificFrontier,
    qref_by_lower: Mapping[str, ExactRef],
    risk_tag: str,
) -> NativeCatalog:
    """Build exact NativeCatalog over a wave partition GovernedC11Projection for lower_frontier (T19)."""
    universe = projection.universes[0]
    projection_auth = next(
        a for a in projection.authority_snapshots
        if a.authority_kind == "SOURCE_SEMANTICS_TOPOLOGY"
        and "RespondentEvent@1.0.0" in a.governed_object_families
    )
    qa_digest = semantic_hash({"tag": "prospective-lower", "src": edition_sha256, "inv": inventory.content_hash})
    query_auth = AuthoritySnapshot(
        typed_state="ALLOW",
        authority_snapshot_refs=(),
        dependency_refs=(),
        producer_replay_locator_or_reference_root=_mk_synthetic_ref("REPLAY_ROOT", f"{source_id}-lower-qa"),
        authority_id=f"{source_id}-PROSPECTIVE-LOWERING-QA",
        authority_version="1.0.0",
        authority_content_hash=qa_digest,
        authority_kind="PREDICATE_GRAMMAR",
        decision_state="ALLOW",
        governed_operations=("R61-PROSPECTIVE-LOWER",),
        governed_object_families=(
            "EmpiricalPredicate@1.0.0", "EmpiricalQuerySpec@1.0.0", "EmpiricalFact@1.0.0",
        ),
        scope_envelope={
            "source_universe_refs": "EXPLICIT_UNRESTRICTED",
            "target_use_refs": "EXPLICIT_UNRESTRICTED",
            "predicate_or_risk_set_refs": "EXPLICIT_UNRESTRICTED",
            "source_sha256": edition_sha256,
        },
        effective_time_or_interval="2026-12-28T00:00:00Z",
        parent_authority_refs=(),
        negative_limit_refs=(),
        supersession_refs=(),
        interpretation_semantics_fingerprint=qa_digest,
        replay_protocol_ref=_mk_synthetic_ref("REPLAY_PROTOCOL", f"{source_id}-lower-rp"),
    )

    members = tuple(sorted((r.ref for r in projection.respondents), key=lambda r: r.key))
    baseline = make_empirical_predicate(
        predicate_ast={
            "op": "LEAF",
            "leaf_type": "DERIVED_BRANCH_COHORT",
            "branch_definition_id": f"BRANCH-{source_id}-all",
            "resolved_predicate_hash_or_exact_membership_ref": _mk_synthetic_ref(
                "BRANCH_MEMBERSHIP", f"{source_id}-all", [m.key for m in members[:8]] + [len(members)]
            ),
            "parent_ancestry_ref": _mk_synthetic_ref("BRANCH_PARENT", f"{source_id}-all"),
            "branch_algorithm_authority_ref": query_auth.authority_ref,
            "branch_membership_replay_ref": _mk_synthetic_ref("BRANCH_REPLAY", f"{source_id}-all"),
            "branch_source_scope_ref": universe.ref,
            "exact_member_respondent_refs": members,
        },
        typed_state="PREDICATE_RESOLVED_AUTHORIZED",
        authority_snapshot_refs=(query_auth.authority_ref,),
        dependency_refs=(),
        producer_replay_locator_or_reference_root=_mk_synthetic_ref("REPLAY_ROOT", f"{source_id}-base"),
        grammar_authority_ref=query_auth.authority_ref,
        coordinate_question_value_refs=(),
        risk_set_refs=(),
        scope_refs=(universe.ref,),
        same_respondent_binding_semantics="EXACT_SCOPED_RESPONDENT",
        operator_semantics_refs=(_mk_synthetic_ref("OPERATOR_SEMANTICS", "BOOLEAN-AND-OR-NOT"),),
    )

    occ_by_key = inventory.by_key()
    predicate_refs: dict[str, ExactRef] = {}
    predicate_objects: dict[str, Any] = {baseline.ref.key: baseline}
    cell_codec: dict[str, Any] = {}

    for occ in inventory.occurrences:
        qref = qref_by_lower.get(occ.key.item_id.lower())
        if qref is None:
            continue
        for val in occ.domain:
            vkey = typed_value_key(val)
            cell_codec.setdefault(vkey, str(val))
            pred = make_empirical_predicate(
                predicate_ast={
                    "op": "LEAF",
                    "leaf_type": "SURVEY_RESPONSE_EVENT",
                    "question_semantic_ref": qref,
                    "component_or_event_selector_ref": _mk_synthetic_ref(
                        "EVENT_SELECTOR", f"{occ.key.item_id}-ANY"
                    ),
                    "response_value_or_state_ref": _mk_synthetic_ref(
                        "VALUE_REF", f"{occ.key.item_id}-{val}"
                    ),
                    "response_topology_authority_ref": projection_auth.authority_ref,
                    "response_semantic_authority_ref": projection_auth.authority_ref,
                    "operator": "EQ",
                    "exact_value": str(val),
                },
                typed_state="PREDICATE_RESOLVED_AUTHORIZED",
                authority_snapshot_refs=(query_auth.authority_ref,),
                dependency_refs=(),
                producer_replay_locator_or_reference_root=_mk_synthetic_ref(
                    "REPLAY_ROOT", f"{source_id}-pred-{occ.key.item_id}-{val}"
                ),
                grammar_authority_ref=query_auth.authority_ref,
                coordinate_question_value_refs=(),
                risk_set_refs=(),
                scope_refs=(universe.ref,),
                same_respondent_binding_semantics="EXACT_SCOPED_RESPONDENT",
                operator_semantics_refs=(_mk_synthetic_ref("OPERATOR_SEMANTICS", "BOOLEAN-AND-OR-NOT"),),
            )
            predicate_refs[occ.key.key + "|" + vkey] = pred.ref
            predicate_objects[pred.ref.key] = pred

    target_tuples: set[tuple[OccurrenceKey, ...]] = set()
    for op in frontier.operations:
        target_tuples.add(tuple(op.targets))
        for t in op.targets:
            target_tuples.add((t,))

    risk_ref = ExactRef("RISK_SET", risk_tag, semantic_hash(risk_tag))
    query_refs: dict[str, ExactRef] = {}
    joint_query_refs: dict[str, ExactRef] = {}
    marginal_query_refs: dict[str, ExactRef] = {}
    query_objects: dict[str, EmpiricalQuerySpec] = {}

    for targets in sorted(target_tuples, key=lambda items: tuple(t.key for t in items)):
        if not targets or len(targets) > int(policy.bounds["J"]):
            continue
        if any(t not in occ_by_key for t in targets):
            continue
        if any(qref_by_lower.get(t.item_id.lower()) is None for t in targets):
            continue
        components = []
        t_refs = []
        for t in targets:
            occ = occ_by_key[t]
            qref = qref_by_lower[t.item_id.lower()]
            t_refs.append(qref)
            comp = {
                "target_ref": qref,
                "topology": occ.topology,
                "domain": [str(v) for v in occ.domain],
                "target_domain_replay_ref": _mk_synthetic_ref("TARGET_DOMAIN", t.key, [str(v) for v in occ.domain]),
                "topology_authority_refs": [projection_auth.authority_ref],
                "response_semantic_authority_refs": [projection_auth.authority_ref],
                "included_states": ["SUBSTANTIVE_RESPONSE"],
            }
            components.append(include_asked_eligible_states(comp))
        grain = {
            "source_scope_mode": "SINGLE_UNIVERSE",
            "measure_kind": "RAW",
            "risk_set_type": "WHOLE_QUESTION_RISK_SET",
            ASKED_ELIGIBLE_PROFILE_FIELD: ASKED_ELIGIBLE_POLICY,
            "response_state_semantics_ref": _mk_synthetic_ref(
                "RESPONSE_STATE_SEMANTICS", "ASKED_ELIGIBLE_RAW_DISTRIBUTION_V1"
            ),
            "uncertainty_method_or_typed_state": "UNCERTAINTY_UNQUANTIFIED",
        }
        q_spec = EmpiricalQuerySpec(
            typed_state="QUERY_AUTHORIZED_RESOLVABLE",
            authority_snapshot_refs=(query_auth.authority_ref,),
            dependency_refs=(baseline.ref,),
            producer_replay_locator_or_reference_root=_mk_synthetic_ref(
                "REPLAY_ROOT", f"q-{source_id}-{'-'.join(t.item_id for t in targets)}"
            ),
            target_refs=tuple(t_refs),
            target_arity_and_topology={
                "arity": len(targets),
                "joint_order_semantics": "SEMANTIC_ORDERED",
                "components": components,
            },
            condition_predicate_ref=baseline.ref,
            risk_set_ref=risk_ref,
            empirical_universe_refs=(universe.ref,),
            scope_refs=(universe.ref,),
            measure_basis_ref=_mk_synthetic_ref("MEASURE_BASIS", "RAW"),
            requested_output_grain=grain,
            query_authority_refs=(query_auth.authority_ref,),
        )
        tkey = _target_key_json(targets)
        query_refs[tkey + "|SAMPLE"] = q_spec.ref
        query_objects[q_spec.ref.key] = q_spec
        if len(targets) == 1:
            marginal_query_refs[targets[0].key] = q_spec.ref
        else:
            joint_query_refs[tkey] = q_spec.ref

    return NativeCatalog(
        catalog_ref=f"urn:rawlsing:prospective-catalog:{source_id}",
        baseline_predicate_ref=baseline.ref,
        predicate_refs=predicate_refs,
        query_refs=query_refs,
        joint_query_refs=joint_query_refs,
        marginal_query_refs=marginal_query_refs,
        supported_claims=("DIST", "CONDITIONAL", "FORK", "INTERACTION", "JOINT", "CO_TRAVEL"),
        supported_topologies=(SCALAR_TOPOLOGY,),
        supported_condition_modes=("AND", "XOR_EXACTLY_ONE"),
        maximum_target_arity=int(policy.bounds["J"]),
        maximum_conditioner_arity=int(policy.bounds["K"]),
        supported_measures=("SAMPLE",),
        cell_codec=cell_codec,
        predicate_objects=predicate_objects,
        query_objects=query_objects,
    )


@dataclass(frozen=True)
class ProspectiveWaveLoweringResult:
    source_id: str
    partition_key: str
    projection_cache_identity: str
    inventory: SourceInventory
    policy: GrammarPolicy
    frontier: ScientificFrontier
    lowering_plan: LoweringPlan
    query_recipes: tuple[QueryRecipeSpec, ...]
    discovery_rules: tuple[DiscoveryRuleSpec, ...]
    operation_reconciliation: Mapping[str, Mapping[str, Any]]
    compiled_bundle: Mapping[str, Any]
    pending_query_recipes: tuple[QueryRecipeSpec, ...] = ()
    pending_discovery_rules: tuple[DiscoveryRuleSpec, ...] = ()
    pending_operation_ids: tuple[str, ...] = ()

    def summary_dict(self) -> dict[str, Any]:
        return {
            "schema": SCHEMA_PROSPECTIVE_LOWERING,
            "source_id": self.source_id,
            "partition_key": self.partition_key,
            "projection_cache_identity": self.projection_cache_identity,
            "u_item_root": self.frontier.u_item_root,
            "u_unit_root": self.frontier.u_unit_root,
            "u_app_root": self.frontier.u_app_root,
            "e_pre_root": self.frontier.e_pre_root,
            "e_pre_count": self.frontier.e_pre_count,
            "total_frontier_operations": len(self.frontier.operations),
            "compiled_query_recipe_count": len(self.query_recipes),
            "compiled_discovery_rule_count": len(self.discovery_rules),
            "pending_query_recipe_count": len(self.pending_query_recipes),
            "pending_discovery_rule_count": len(self.pending_discovery_rules),
            "pending_resumable_operation_count": len(self.pending_operation_ids),
            "disposition_counts": dict(self.frontier.disposition_counts),
        }


def default_prospective_wave_policy(
    *,
    policy_id: str = "R61-PROSPECTIVE-WAVE-FORM-POLICY-V1",
    max_target_arity_j: int = 2,
    max_conditioner_arity_k: int = 1,
    max_recursion_d: int = 1,
    grade: str = "PROPOSED_TEST_ONLY",
) -> GrammarPolicy:
    """Construct a typed GrammarPolicy authorizing F1 (DIST), F2 (CONDITIONAL), F3 (FORK/INTERACTION), and F4 (JOINT/CO_TRAVEL)."""
    grants: list[DirectionGrant] = []
    for arity in range(1, max_target_arity_j + 1):
        t_roles = tuple(["SUBSTANTIVE_FIELD"] * arity)
        if arity == 1:
            grants.append(DirectionGrant(t_roles, (), "DIST", "DIR-F1-UNARY"))
            grants.append(DirectionGrant(t_roles, (), "STATE_ROBUSTNESS", "DIR-F1-STATE"))
        else:
            grants.append(DirectionGrant(t_roles, (), "JOINT", f"DIR-F4-JOINT-{arity}"))
            grants.append(DirectionGrant(t_roles, (), "CO_TRAVEL", f"DIR-F4-COTRAVEL-{arity}"))
        for depth in range(1, max_conditioner_arity_k + 1):
            c_roles = tuple(["SUBSTANTIVE_FIELD"] * depth)
            if arity == 1:
                grants.append(DirectionGrant(t_roles, c_roles, "CONDITIONAL", f"DIR-F2-COND-{depth}"))
                if depth >= 2:
                    grants.append(DirectionGrant(t_roles, c_roles, "FORK", f"DIR-F3-FORK-{depth}"))
                    grants.append(DirectionGrant(t_roles, c_roles, "INTERACTION", f"DIR-F3-INT-{depth}"))
            else:
                grants.append(DirectionGrant(t_roles, c_roles, "JOINT", f"DIR-F4-CJOINT-{arity}-{depth}"))
                grants.append(DirectionGrant(t_roles, c_roles, "CO_TRAVEL", f"DIR-F4-CCOTRAVEL-{arity}-{depth}"))
                if depth >= 2:
                    grants.append(DirectionGrant(t_roles, c_roles, "INTERACTION", f"DIR-F3-JINT-{arity}-{depth}"))

    return GrammarPolicy(
        policy_id=policy_id,
        grade=grade,
        allowed_classes=("DIST", "CONDITIONAL", "FORK", "INTERACTION", "JOINT", "CO_TRAVEL"),
        separate_classes=("TEMPORAL_TRAJECTORY",),
        target_roles=("SUBSTANTIVE_FIELD",),
        conditioner_roles=("SUBSTANTIVE_FIELD",),
        administrative_roles=("ADMINISTRATIVE_ID",),
        direction_grants=tuple(grants),
        bounds={"J": max_target_arity_j, "K": max_conditioner_arity_k, "D": max_recursion_d},
        population_requires_weight=True,
        validation_policy="EXACT_RAW_SAMPLE_DESCRIPTIVE",
        exploration_policy="DETERMINISTIC_COMPLETE_FRONTIER",
        stop_policy="BOUNDED_J_K_D",
        owner_refs=("urn:rawlsing:owner:prospective-grammar",),
        authority_refs=("urn:rawlsing:authority:prospective-grammar",),
        recursion_relation_ref="urn:rawlsing:recursion:subgroup-fork",
        baseline_policy_ref="urn:rawlsing:baseline:unconditioned-risk",
        risk_set_policy="UNKNOWN",
    )


def compile_prospective_wave_form_workload(
    *,
    source_id: str,
    wave_label: str,
    edition_sha256: str,
    partition_key: str,
    projection: GovernedC11Projection,
    release_identity: Any,
    physical_receipt: Any,
    od_document: Mapping[str, Any],
    candidate_fields: Sequence[str],
    harmonizer_index: Mapping[tuple[str, str], Any] | None = None,
    axis_specs_override: Mapping[str, AxisEffectiveODSpec] | None = None,
    forms_by_field: Mapping[str, Sequence[str]] | None = None,
    not_administered_fields: Sequence[str] = (),
    held_fields: Mapping[str, str] | None = None,
    administrative_fields: Sequence[str] = (),
    policy: GrammarPolicy | None = None,
    principal_decision_ref: ExactRef,
    source_permission_ref: ExactRef,
    scientific_permission_refs: tuple[ExactRef, ...],
    source_factory_ref: ExactRef,
    expected_projection_cache_identity: str | None = None,
    execution_budget: int | None = None,
    host: str = "USER_LOCAL_MAC",
    purpose: str = "PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION",
) -> ProspectiveWaveLoweringResult:
    """Prospective non-SRC04/universal form enumeration & runtime lowering without hand-written recipes (T18, T19)."""
    _require(bool(candidate_fields), "PROSPECTIVE_CANDIDATE_FIELDS_REQUIRED")
    _require(
        all(type(f) is str and bool(f.strip()) for f in candidate_fields),
        "INVALID_PROSPECTIVE_CANDIDATE_FIELD",
    )
    _lower_cands = [f.strip().lower() for f in candidate_fields]
    _require(len(set(_lower_cands)) == len(_lower_cands), "DUPLICATE_PROSPECTIVE_CANDIDATE_FIELD")
    if expected_projection_cache_identity is not None:
        _require(
            projection.cache_identity == expected_projection_cache_identity,
            "STALE_PROJECTION_CACHE_IDENTITY_REFUSED",
        )
    _require(
        physical_receipt.source_sha256 == edition_sha256,
        "EDITION_SOURCE_SHA256_MISMATCH",
    )

    active_policy = default_prospective_wave_policy() if policy is None else policy
    not_admin_lower = {str(x).strip().lower() for x in not_administered_fields}
    held_lower: dict[str, str] = {}
    for hk, hv in (held_fields or {}).items():
        hlk = str(hk).strip().lower()
        _require(hlk not in held_lower, f"DUPLICATE_HELD_FIELD_KEY:{hk}")
        held_lower[hlk] = hv
    admin_lower = {str(x).strip().lower() for x in administrative_fields}
    forms_lower: dict[str, tuple[str, ...]] = {}
    for fk, fv in (forms_by_field or {}).items():
        flk = str(fk).strip().lower()
        _require(flk not in forms_lower, f"DUPLICATE_FORMS_BY_FIELD_KEY:{fk}")
        forms_lower[flk] = tuple(fv)
    if any(not v for v in forms_lower.values()):
        raise ColdFF01WeldError("EMPTY_BALLOT_FORM_SCOPE_REFUSED")

    axis_specs_by_field: dict[str, AxisEffectiveODSpec] = {}
    canonical_candidates: list[str] = []
    occurrences: list[Occurrence] = []
    held_records: list[HeldRecord] = []
    risk_tag = f"urn:rawlsing:risk:{source_id}:{hashlib.sha256(partition_key.encode()).hexdigest()[:16]}"

    qref_by_lower: dict[str, ExactRef] = {
        s.slot.name.lower(): exact_ref(s.question_binding.native_question_ref)
        for s in projection.response_slots
    }
    slot_name_by_lower: dict[str, str] = {
        s.slot.name.lower(): s.slot.name
        for s in projection.response_slots
    }
    override_map: dict[str, AxisEffectiveODSpec] = {}
    for ok_key, ok_val in (axis_specs_override or {}).items():
        olk = str(ok_key).strip().lower()
        _require(olk not in override_map, f"DUPLICATE_AXIS_SPEC_OVERRIDE_KEY:{ok_key}")
        override_map[olk] = ok_val

    for raw_fname in candidate_fields:
        fl = raw_fname.strip().lower()
        fname = slot_name_by_lower.get(fl, raw_fname.strip())
        canonical_candidates.append(fname)
        forms = forms_lower.get(fl, ("FORM_ALL",))
        key = OccurrenceKey(item_id=fname)
        if fl in admin_lower:
            occurrences.append(Occurrence(
                key=key,
                label=fname,
                unit="RESPONDENT",
                topology=SCALAR_TOPOLOGY,
                forms=forms,
                domain=(0, 1),
                administrative_role="ADMINISTRATIVE_ID",
                administration=ADMINISTERED,
                route_state="KNOWN",
                semantic_state="NONSEMANTIC_ADMIN",
                scope=f"{source_id}:{partition_key}",
                risk_set_refs=(risk_tag,),
            ))
            continue

        if fl in not_admin_lower:
            occurrences.append(Occurrence(
                key=key,
                label=fname,
                unit="RESPONDENT",
                topology=SCALAR_TOPOLOGY,
                forms=forms,
                domain=(0, 1),
                target_role="SUBSTANTIVE_FIELD",
                conditioner_role="SUBSTANTIVE_FIELD",
                administration=NOT_ADMINISTERED,
                route_state="KNOWN",
                semantic_state="QUALIFIED_NOT_ADMINISTERED_IN_PARTITION",
                scope=f"{source_id}:{partition_key}",
                risk_set_refs=(risk_tag,),
            ))
            continue

        if fl in held_lower:
            held_records.append(HeldRecord(
                occurrence_id=key.key,
                reason=held_lower[fl],
                authority_ref=f"urn:rawlsing:hold:{source_id}:{fname}",
                structured=True,
            ))
            occurrences.append(Occurrence(
                key=key,
                label=fname,
                unit="RESPONDENT",
                topology=SCALAR_TOPOLOGY,
                forms=forms,
                domain=(0, 1),
                target_role="SUBSTANTIVE_FIELD",
                conditioner_role="SUBSTANTIVE_FIELD",
                administration=ADMINISTERED,
                route_state="KNOWN",
                semantic_state="HELD_BY_OWNER",
                scope=f"{source_id}:{partition_key}",
                risk_set_refs=(risk_tag,),
            ))
            continue

        _require(
            fl in qref_by_lower,
            f"FORGED_OR_UNPROJECTED_FIELD_SELECTOR:{source_id}:{raw_fname}",
        )
        if fl in override_map:
            spec = override_map[fl]
            if spec.field_name != fname:
                spec = replace(spec, field_name=fname)
        else:
            spec = compile_axis_spec_from_od(
                source_id=source_id,
                od_document=od_document,
                projection=projection,
                field_name=fname,
                harmonizer_index=harmonizer_index or {},
            )
        axis_specs_by_field[fname] = spec
        dom_codes = tuple(spec.substantive_codes) + tuple(spec.special_codes)
        _require(bool(dom_codes), f"EMPTY_QUALIFIED_DOMAIN:{fname}")
        occurrences.append(Occurrence(
            key=key,
            label=fname,
            unit="RESPONDENT",
            topology=SCALAR_TOPOLOGY,
            forms=forms,
            domain=dom_codes,
            target_role="SUBSTANTIVE_FIELD",
            conditioner_role="SUBSTANTIVE_FIELD",
            administration=ADMINISTERED,
            route_state="KNOWN",
            semantic_state="QUALIFIED_EFFECTIVE_OD",
            scope=f"{source_id}:{partition_key}",
            risk_set_refs=(risk_tag,),
        ))

    measures = (
        MeasurePlan(
            measure_id="RAW_SAMPLE",
            kind="SAMPLE",
            weight_ref=None,
            design_ref=None,
            estimand="ASKED_ELIGIBLE_RAW_SAMPLE_DISTRIBUTION",
            variance_policy="EXACT_FINITE_SAMPLE_COUNTS",
        ),
    )
    inventory = SourceInventory(
        inventory_id=f"INV-{source_id}-{hashlib.sha256(partition_key.encode()).hexdigest()[:12]}",
        source_id=source_id,
        wave=wave_label,
        edition=edition_sha256[:16],
        source_sha256=edition_sha256,
        scope=f"{source_id}:{partition_key}",
        occurrences=tuple(occurrences),
        measure_plans=measures,
        risk_set_refs=(risk_tag,),
        unit_transforms=("IDENTITY_RESPONDENT",),
        state_map={"SUBSTANTIVE": "RECORDED_OUTCOME", "NONANSWER": "DISTINCT_RECORDED_NONANSWER"},
        authority_refs=("urn:rawlsing:authority:effective-od",),
        current_selection=None,
        inventory_complete=True,
        held=tuple(held_records),
        dataset_id=source_id,
        instrument_ref=projection.instrument_release_id,
    )

    frontier = enumerate_frontier(inventory, active_policy)
    _require(frontier.e_pre_root is not None, "E_PRE_ROOT_NOT_SEALED")

    native_catalog = _build_native_catalog_for_projection(
        source_id=source_id,
        edition_sha256=edition_sha256,
        projection=projection,
        inventory=inventory,
        policy=active_policy,
        frontier=frontier,
        qref_by_lower=qref_by_lower,
        risk_tag=risk_tag,
    )
    lowering_plan = lower_frontier(inventory, active_policy, frontier, native_catalog)
    cov = lowering_plan.coverage_report()
    _require(cov["disjoint_partition"] and cov["no_drop_ok"], "LOWERING_PLAN_PARTITION_DROP")

    query_recipes_by_sig: dict[tuple[Any, ...], QueryRecipeSpec] = {}
    discovery_rules_by_sig: dict[tuple[Any, ...], DiscoveryRuleSpec] = {}
    reconciliation: dict[str, dict[str, Any]] = {}

    rec_by_op = {r.operation_id: r for r in lowering_plan.records}
    for op in frontier.operations:
        lrec = rec_by_op[op.op_id]
        if op.disposition != ELIGIBLE:
            reconciliation[op.op_id] = {
                "status": "NOT_ELIGIBLE_HELD_OR_EXCLUDED",
                "frontier_disposition": op.disposition,
                "reasons": list(op.reasons),
                "runtime_unit_id": None,
            }
            continue
        if lrec.status != SUPPORTED:
            reconciliation[op.op_id] = {
                "status": "TYPED_RUNTIME_REFUSAL",
                "frontier_disposition": op.disposition,
                "reasons": [lrec.reason or "UNSUPPORTED_RUNTIME"],
                "typed_refusal": lrec.typed_refusal,
                "runtime_unit_id": None,
            }
            continue

        t_axes = tuple(t.item_id for t in op.targets)
        if len(op.conditions) == 0:
            q_sig = ("UNCOND", t_axes)
            if q_sig not in query_recipes_by_sig:
                rid = f"AUTO_Q_{'F1' if len(t_axes) == 1 else 'F4'}_{'_'.join(t_axes)}_{semantic_hash(q_sig)[:8]}"
                query_recipes_by_sig[q_sig] = QueryRecipeSpec(rid, t_axes)
            reconciliation[op.op_id] = {
                "status": "BOUND_RUNTIME_QUERY_UNIT",
                "claim_class": op.claim_class,
                "runtime_unit_id": query_recipes_by_sig[q_sig].recipe_id,
                "target_axes": list(t_axes),
            }
        elif len(op.conditions) == 1 and len(t_axes) == 1:
            c_axis = op.conditions[0][0].item_id
            c_val = op.conditions[0][1]
            q_sig = ("COND1", t_axes, c_axis, (c_val,))
            if q_sig not in query_recipes_by_sig:
                rid = f"AUTO_Q_F2_{t_axes[0]}_GIVEN_{c_axis}_{c_val}_{semantic_hash(q_sig)[:8]}"
                query_recipes_by_sig[q_sig] = QueryRecipeSpec(
                    rid, t_axes, condition_axis=c_axis, condition_codes=(c_val,)
                )
            d_sig = (c_axis, (c_val,), t_axes[0])
            if d_sig not in discovery_rules_by_sig:
                did = f"AUTO_D_COTRAVEL_{c_axis}_{c_val}_TO_{t_axes[0]}_{semantic_hash(d_sig)[:8]}"
                discovery_rules_by_sig[d_sig] = DiscoveryRuleSpec(
                    did, condition_axis=c_axis, condition_codes=(c_val,), target_axis=t_axes[0]
                )
            reconciliation[op.op_id] = {
                "status": "BOUND_RUNTIME_QUERY_AND_DISCOVERY_UNIT",
                "claim_class": op.claim_class,
                "runtime_unit_id": query_recipes_by_sig[q_sig].recipe_id,
                "discovery_rule_id": discovery_rules_by_sig[d_sig].rule_id,
            }
        elif len(op.conditions) == 1 and len(t_axes) >= 2:
            c_axis = op.conditions[0][0].item_id
            c_val = op.conditions[0][1]
            q_sig = ("COND1_JOINT", t_axes, c_axis, (c_val,))
            if q_sig not in query_recipes_by_sig:
                rid = f"AUTO_Q_CF4_{'_'.join(t_axes)}_GIVEN_{c_axis}_{c_val}_{semantic_hash(q_sig)[:8]}"
                query_recipes_by_sig[q_sig] = QueryRecipeSpec(
                    rid, t_axes, condition_axis=c_axis, condition_codes=(c_val,)
                )
            reconciliation[op.op_id] = {
                "status": "BOUND_RUNTIME_QUERY_UNIT",
                "claim_class": op.claim_class,
                "runtime_unit_id": query_recipes_by_sig[q_sig].recipe_id,
                "target_axes": list(t_axes),
            }
        else:
            reconciliation[op.op_id] = {
                "status": "LOWERED_IN_R61_I05_GRAMMAR_HELD_MULTI_CONDITION_COUNTRY_RECIPE",
                "claim_class": op.claim_class,
                "lowering_rule_id": lrec.rule_id,
                "expected_candidates": list(lrec.expected_candidate_keys),
                "runtime_unit_id": lrec.rule_id,
            }

    if execution_budget is not None:
        _require(type(execution_budget) is int and execution_budget >= 1, "POSITIVE_EXECUTION_BUDGET_REQUIRED")

    all_q_recipes = tuple(
        sorted(
            query_recipes_by_sig.values(),
            key=lambda r: (
                0 if (r.condition_axis is None and len(r.axes) >= 2)
                else (1 if r.condition_axis is None else 2),
                r.axes,
                r.condition_axis or "",
                tuple(str(c) for c in (r.condition_codes or ())),
                r.recipe_id,
            ),
        )
    )
    all_d_rules = tuple(discovery_rules_by_sig[k] for k in sorted(discovery_rules_by_sig, key=str))
    _require(bool(all_q_recipes), "NO_ELIGIBLE_OPERATIONS_LOWERED_FROM_FORM")

    if execution_budget is not None and len(all_q_recipes) > execution_budget:
        q_recipes = all_q_recipes[:execution_budget]
        pending_q_recipes = all_q_recipes[execution_budget:]
        pending_rids = {r.recipe_id for r in pending_q_recipes}
        pending_op_ids: list[str] = []
        for op_id, rec_entry in reconciliation.items():
            if rec_entry.get("runtime_unit_id") in pending_rids:
                rec_entry["deferred_runtime_unit_id"] = rec_entry["runtime_unit_id"]
                rec_entry["status"] = "PENDING_RESUMABLE_REMAINDER"
                pending_op_ids.append(op_id)
        pending_operation_ids = tuple(sorted(pending_op_ids))
    else:
        q_recipes = all_q_recipes
        pending_q_recipes = ()
        pending_operation_ids = ()

    active_unary_targets = {
        r.axes[0]
        for r in q_recipes
        if r.condition_axis is None and len(r.axes) == 1
    }
    active_cond_sigs = {
        (r.condition_axis, r.condition_codes, r.axes[0])
        for r in q_recipes
        if r.condition_axis is not None and len(r.axes) == 1 and r.axes[0] in active_unary_targets
    }
    d_rules = tuple(
        dr for dr in all_d_rules
        if (dr.condition_axis, dr.condition_codes, dr.target_axis) in active_cond_sigs
    )
    pending_d_rules = tuple(
        dr for dr in all_d_rules
        if (dr.condition_axis, dr.condition_codes, dr.target_axis) not in active_cond_sigs
    )
    if pending_d_rules:
        deferred_d_ids = {dr.rule_id for dr in pending_d_rules}
        for rec_entry in reconciliation.values():
            did = rec_entry.get("discovery_rule_id")
            if did in deferred_d_ids and rec_entry.get("status") == "BOUND_RUNTIME_QUERY_AND_DISCOVERY_UNIT":
                rec_entry["deferred_discovery_rule_id"] = rec_entry.pop("discovery_rule_id")
                rec_entry["status"] = "BOUND_RUNTIME_QUERY_UNIT_DISCOVERY_DEFERRED_NO_BASELINE_UNARY"

    cons = conservation_report(frontier, reconciliation.keys())
    _require(cons["no_drop_ok"], "FRONTIER_RECONCILIATION_CONSERVATION_DRIFT")

    compiled = compile_universal_multifield_workload(
        source_id=source_id,
        partition_key=partition_key,
        projection=projection,
        release_identity=release_identity,
        physical_receipt=physical_receipt,
        axis_specs=tuple(axis_specs_by_field[f] for f in canonical_candidates if f in axis_specs_by_field),
        query_recipes=q_recipes,
        discovery_rules=d_rules,
        principal_decision_ref=principal_decision_ref,
        source_permission_ref=source_permission_ref,
        scientific_permission_refs=scientific_permission_refs,
        source_factory_ref=source_factory_ref,
        host=host,
        purpose=purpose,
    )

    return ProspectiveWaveLoweringResult(
        source_id=source_id,
        partition_key=partition_key,
        projection_cache_identity=projection.cache_identity,
        inventory=inventory,
        policy=active_policy,
        frontier=frontier,
        lowering_plan=lowering_plan,
        query_recipes=q_recipes,
        discovery_rules=d_rules,
        operation_reconciliation=MappingProxyType(reconciliation),
        compiled_bundle=compiled,
        pending_query_recipes=pending_q_recipes,
        pending_discovery_rules=pending_d_rules,
        pending_operation_ids=pending_operation_ids,
    )


# ---------------------------------------------------------------------------
# T13, T14, T20, T23 (Part A): Portable synthetic 13-family S2-C/S2-D -> S2-F -> cold FF01
# ---------------------------------------------------------------------------


def _synthetic_authority(
    authority_id: str,
    authority_kind: str,
    *,
    families: tuple[str, ...],
    operations: tuple[str, ...] = ("I01-SOURCE-INGEST", "I02-RELEASE-VALIDATE", "I03-EMPIRICAL-QUERY"),
    tag: str,
) -> AuthoritySnapshot:
    digest = semantic_hash({"authority_id": authority_id, "kind": authority_kind, "tag": tag})
    return AuthoritySnapshot(
        typed_state="ALLOW",
        authority_snapshot_refs=(),
        dependency_refs=(),
        producer_replay_locator_or_reference_root=_mk_synthetic_ref("REPLAY_ROOT", f"{tag}-{authority_id}"),
        authority_id=authority_id,
        authority_version="1.0.0",
        authority_content_hash=digest,
        authority_kind=authority_kind,
        decision_state="ALLOW",
        governed_operations=operations,
        governed_object_families=families,
        scope_envelope={
            "source_universe_refs": "EXPLICIT_UNRESTRICTED",
            "target_use_refs": "EXPLICIT_UNRESTRICTED",
            "predicate_or_risk_set_refs": "EXPLICIT_UNRESTRICTED",
        },
        effective_time_or_interval="2026-01/2026-12",
        parent_authority_refs=(),
        negative_limit_refs=(),
        supersession_refs=(),
        interpretation_semantics_fingerprint=digest,
        replay_protocol_ref=_mk_synthetic_ref("REPLAY_PROTOCOL", f"{tag}-rp"),
    )


def build_synthetic_binary_estate_and_workload(
    *,
    tag: str,
    rows: Sequence[Mapping[str, int]],
    variables: Sequence[str],
    estate_root: str | Path,
    joint_targets: Sequence[str],
    conditional_target: str,
    conditional_filters: Mapping[str, int],
    host: str = "PORTABLE_TEST_HOST",
    purpose: str = "FIRST_COMMISSION_SYNTHETIC_CONTROL",
    authorizer: Callable[[Any], bool] | None = None,
) -> dict[str, Any]:
    """Publish a real 13-family Parquet C11 estate (T13/T14) + 2-operation workload (joint + conditional)."""
    _require(bool(rows) and len(variables) >= 1, "NONEMPTY_SYNTHETIC_ROWS_AND_VARS_REQUIRED")
    _require(all(type(v) is str and bool(v.strip()) for v in variables), "INVALID_SYNTHETIC_VARIABLE_NAME")
    var_tuple = tuple(sorted(set(variables)))
    _require(len(var_tuple) == len(variables), "DUPLICATE_SYNTHETIC_VARIABLE")
    _require(bool(joint_targets) and set(joint_targets) <= set(var_tuple), "JOINT_TARGETS_OUTSIDE_VARIABLES")
    _require(
        isinstance(conditional_filters, Mapping)
        and len(conditional_filters) >= 1
        and conditional_target in var_tuple
        and set(conditional_filters) <= set(var_tuple),
        "CONDITIONAL_AXES_OUTSIDE_VARIABLES",
    )
    for f_var, f_val in conditional_filters.items():
        _require(type(f_val) is int and f_val in (0, 1), f"SYNTHETIC_BINARY_FILTER_VALUE_REQUIRED:{f_var}:{f_val!r}")
    var_key_set = set(var_tuple)
    for row_idx, rmap in enumerate(rows, start=1):
        _require(isinstance(rmap, Mapping), f"SYNTHETIC_ROW_MAPPING_REQUIRED:{row_idx}")
        _require(set(rmap.keys()) == var_key_set, f"SYNTHETIC_ROW_KEYS_MISMATCH:{row_idx}")
        for q in var_tuple:
            cell_v = rmap[q]
            _require(type(cell_v) is int and cell_v in (0, 1), f"SYNTHETIC_BINARY_CELL_VALUE_REQUIRED:{row_idx}:{q}:{cell_v!r}")

    root_path = Path(estate_root).resolve()
    root_path.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(root_path, 0o700)

    source_sha = semantic_hash({"tag": tag, "rows": [dict(r) for r in rows]})
    coord_col = "__SYNTH_COORD__"
    _require(coord_col not in var_tuple, "RESERVED_SYNTHETIC_COORDINATE_NAME")

    phys_cells: list[PhysicalCell] = []
    for row_idx, rmap in enumerate(rows, start=1):
        phys_cells.append(
            PhysicalCell(
                row_ordinal=row_idx,
                variable_ordinal=1,
                variable_name=coord_col,
                raw_value=1,
                missing_state=PhysicalMissingState.OBSERVED_STORAGE_VALUE,
                source_missing_declaration=None,
                raw_value_label=None,
            )
        )
        for v_ord, q in enumerate(var_tuple, start=2):
            phys_cells.append(
                PhysicalCell(
                    row_ordinal=row_idx,
                    variable_ordinal=v_ord,
                    variable_name=q,
                    raw_value=rmap[q],
                    missing_state=PhysicalMissingState.OBSERVED_STORAGE_VALUE,
                    source_missing_declaration=None,
                    raw_value_label=None,
                )
            )
    frozen_cells = tuple(phys_cells)
    incidence = ExactPhysicalCellStream(
        source_sha256=source_sha,
        row_count=len(rows),
        cell_iter_factory=lambda: frozen_cells,
        decoder_metadata_digest=semantic_hash({"tag": tag, "vars": list(var_tuple), "n": len(rows)}),
    )
    src_ident = NativeSourceIdentity(
        source_id=f"SYNTH-{tag}",
        family="SYNTHETIC",
        wave="W1",
        canonical_filename=f"{tag.lower()}.synthetic",
        declared_sha256=source_sha,
        source_format="SYNTHETIC_STREAM",
        expected_rows=len(rows),
    )
    pkg = NativeSourcePackage(
        source=src_ident,
        selected=tuple(NativeSourceRule(f"impl.{q.lower()}", q) for q in var_tuple),
        coordinate_variable=coord_col,
    )
    bundle = materialize_native_preimages(package=pkg, incidence=incidence)
    projection = bundle.projection
    candidate = project_c11_candidate_from_physical_cells(
        source_sha256=source_sha,
        row_count=len(rows),
        cells=frozen_cells,
        projection=projection,
    )
    sections = direct_sections_from_candidate(
        candidate,
        replay_protocol_authority_ref=projection.replay_authority_ref,
        replay_protocol_version=projection.replay_protocol_version,
        deterministic_tie_order_rules_ref=projection.tie_order_ref,
    )
    universe = projection.universes[0]
    estate_receipt: EstateReceipt = write_direct_estate(sections, universe.ref, root_path)

    projection_auth = next(
        a for a in projection.authority_snapshots
        if a.authority_kind == "SOURCE_SEMANTICS_TOPOLOGY"
        and "RespondentEvent@1.0.0" in a.governed_object_families
    )
    query_auth = _synthetic_authority(
        f"query-{tag}",
        "PREDICATE_GRAMMAR",
        families=("EmpiricalPredicate@1.0.0", "EmpiricalQuerySpec@1.0.0", "EmpiricalFact@1.0.0"),
        operations=("I03-EMPIRICAL-QUERY",),
        tag=tag,
    )

    qrefs = {q: bundle.question_refs[q] for q in var_tuple}
    risk_ref = bundle.risk_set_ref
    members = tuple(sorted((r.ref for r in projection.respondents), key=lambda r: r.key))
    op_sem_ref = _mk_synthetic_ref("OPERATOR_SEMANTICS", "BOOLEAN-AND-OR-NOT")
    base_pred = make_empirical_predicate(
        predicate_ast={
            "op": "LEAF",
            "leaf_type": "DERIVED_BRANCH_COHORT",
            "branch_definition_id": f"BRANCH-{tag}-all",
            "resolved_predicate_hash_or_exact_membership_ref": _mk_synthetic_ref("BRANCH_MEMBERSHIP", f"{tag}-all"),
            "parent_ancestry_ref": _mk_synthetic_ref("BRANCH_PARENT", f"{tag}-all"),
            "branch_algorithm_authority_ref": query_auth.authority_ref,
            "branch_membership_replay_ref": _mk_synthetic_ref("BRANCH_REPLAY", f"{tag}-all"),
            "branch_source_scope_ref": universe.ref,
            "exact_member_respondent_refs": members,
        },
        typed_state="PREDICATE_RESOLVED_AUTHORIZED",
        authority_snapshot_refs=(query_auth.authority_ref,),
        dependency_refs=(),
        producer_replay_locator_or_reference_root=_mk_synthetic_ref("REPLAY_ROOT", f"{tag}-pred-all"),
        grammar_authority_ref=query_auth.authority_ref,
        coordinate_question_value_refs=(),
        risk_set_refs=(),
        scope_refs=(universe.ref,),
        same_respondent_binding_semantics="EXACT_SCOPED_RESPONDENT",
        operator_semantics_refs=(op_sem_ref,),
    )

    filter_preds: list[EmpiricalPredicate] = []
    for f_var, f_val in sorted(conditional_filters.items()):
        leaf_ast = {
            "op": "LEAF",
            "leaf_type": "SURVEY_RESPONSE_EVENT",
            "question_semantic_ref": qrefs[f_var],
            "component_or_event_selector_ref": _mk_synthetic_ref("EVENT_SELECTOR", f"{tag}-{f_var}-ANY"),
            "response_value_or_state_ref": _mk_synthetic_ref("VALUE_REF", f"{tag}-{f_var}-{f_val}"),
            "response_topology_authority_ref": projection_auth.authority_ref,
            "response_semantic_authority_ref": projection_auth.authority_ref,
            "operator": "EQ",
            "exact_value": str(int(f_val)),
        }
        filter_preds.append(
            make_empirical_predicate(
                predicate_ast=leaf_ast,
                typed_state="PREDICATE_RESOLVED_AUTHORIZED",
                authority_snapshot_refs=(query_auth.authority_ref,),
                dependency_refs=(),
                producer_replay_locator_or_reference_root=_mk_synthetic_ref(
                    "REPLAY_ROOT", f"{tag}-pred-{f_var}-{f_val}"
                ),
                grammar_authority_ref=query_auth.authority_ref,
                coordinate_question_value_refs=(),
                risk_set_refs=(),
                scope_refs=(universe.ref,),
                same_respondent_binding_semantics="EXACT_SCOPED_RESPONDENT",
                operator_semantics_refs=(op_sem_ref,),
            )
        )
    if len(filter_preds) == 1:
        cond_pred = filter_preds[0]
    else:
        cond_pred = make_empirical_predicate(
            predicate_ast={"op": "AND", "children": [p.predicate_ast for p in filter_preds]},
            typed_state="PREDICATE_RESOLVED_AUTHORIZED",
            authority_snapshot_refs=(query_auth.authority_ref,),
            dependency_refs=tuple(p.ref for p in filter_preds),
            producer_replay_locator_or_reference_root=_mk_synthetic_ref("REPLAY_ROOT", f"{tag}-pred-and"),
            grammar_authority_ref=query_auth.authority_ref,
            coordinate_question_value_refs=(),
            risk_set_refs=(),
            scope_refs=(universe.ref,),
            same_respondent_binding_semantics="EXACT_SCOPED_RESPONDENT",
            operator_semantics_refs=(op_sem_ref,),
        )

    def _build_query(targets_seq: Sequence[str], cond_p: EmpiricalPredicate, qtag: str) -> EmpiricalQuerySpec:
        comps = []
        for tv in targets_seq:
            dom_vals = sorted(
                {
                    str(rule.canonical_value)
                    for slot in projection.response_slots
                    if slot.question_binding.native_question_ref == qrefs[tv]
                    for rule in slot.values
                    if rule.response_state == "SUBSTANTIVE_RESPONSE" and rule.canonical_value is not None
                }
                | {"0", "1"}
            )
            comps.append({
                "target_ref": qrefs[tv],
                "topology": "SCALAR_SINGULAR",
                "domain": dom_vals,
                "target_domain_replay_ref": _mk_synthetic_ref("TARGET_DOMAIN", f"{tag}-{tv}-dom"),
                "topology_authority_refs": [projection_auth.authority_ref],
                "response_semantic_authority_refs": [projection_auth.authority_ref],
                "included_states": ["SUBSTANTIVE_RESPONSE"],
            })
        return EmpiricalQuerySpec(
            typed_state="QUERY_AUTHORIZED_RESOLVABLE",
            authority_snapshot_refs=(query_auth.authority_ref,),
            dependency_refs=(cond_p.ref,),
            producer_replay_locator_or_reference_root=_mk_synthetic_ref("REPLAY_ROOT", f"{tag}-q-{qtag}"),
            target_refs=tuple(qrefs[tv] for tv in targets_seq),
            target_arity_and_topology={
                "arity": len(targets_seq),
                "joint_order_semantics": "SEMANTIC_ORDERED",
                "components": comps,
            },
            condition_predicate_ref=cond_p.ref,
            risk_set_ref=risk_ref,
            empirical_universe_refs=(universe.ref,),
            scope_refs=(universe.ref,),
            measure_basis_ref=_mk_synthetic_ref("MEASURE_BASIS", "RAW"),
            requested_output_grain={
                "source_scope_mode": "SINGLE_UNIVERSE",
                "measure_kind": "RAW",
                "risk_set_type": "WHOLE_QUESTION_RISK_SET",
                "response_state_semantics_ref": _mk_synthetic_ref("RESPONSE_STATE_SEMANTICS", "SUBSTANTIVE"),
                "uncertainty_method_or_typed_state": "UNCERTAINTY_UNQUANTIFIED",
            },
            query_authority_refs=(query_auth.authority_ref,),
        )

    joint_query = _build_query(tuple(joint_targets), base_pred, "joint")
    cond_query = _build_query((conditional_target,), cond_pred, "cond")

    pred_map = {p.ref.key: p for p in (base_pred, *filter_preds, cond_pred)}
    query_map = {q.ref.key: q for q in (joint_query, cond_query)}
    catalog = RuntimeObjectCatalog(
        authorities=(*projection.authority_snapshots, query_auth),
        predicates=tuple(pred_map[k] for k in sorted(pred_map)),
        queries=tuple(query_map[k] for k in sorted(query_map)),
        discovery_authorities=(),
    )

    requests = (
        I03ExecutionRequest(joint_query.ref, base_pred.ref),
        I03ExecutionRequest(cond_query.ref, cond_pred.ref),
    )
    jobs = operation_jobs(requests, ())
    u_root = semantic_hash({"tag": tag, "universe": universe.ref.key, "vars": list(var_tuple)})
    f_root = semantic_hash({"u_root": u_root, "jobs": jobs})
    decision_ref = _mk_synthetic_ref("TEST_ONLY_DECISION", tag)

    descriptor = {
        "source_edition": source_sha,
        "native_item_ids": list(var_tuple),
        "release_tag": projection.release_id,
        "routing_and_risk": {"tag": tag},
        "carrier": {"schema": "PYAT_S2C_DIRECT_PARQUET_SOURCEFREE@1"},
        "country_and_population": {"universe": universe.object_id},
        "weight_design_estimand": {"measure": "RAW"},
        "missing_and_occurrence_policy": {"topology": "SCALAR_SINGULAR"},
        "target_conditioner_roles": {
            "joint": list(joint_targets),
            "conditional_target": conditional_target,
            "conditional_filters": dict(conditional_filters),
        },
    }
    workload = NativeWorkload(
        decision_ref=decision_ref,
        source_factory_ref=_mk_synthetic_ref("SOURCE_FACTORY", tag),
        descriptor=canonical_json(descriptor).encode("utf-8"),
        projection=projection,
        catalog=catalog,
        requests=requests,
        discoveries=(),
        original_u_root=u_root,
        expected_frontier_root=f_root,
    )
    record = IssuedWorkloadRecord(
        decision_ref=decision_ref,
        source_permission_ref=_mk_synthetic_ref("TEST_ONLY_SOURCE_PERMISSION", tag),
        scientific_permission_refs=(_mk_synthetic_ref("TEST_ONLY_SCIENCE_PERMISSION", tag),),
        host=host,
        purpose=purpose,
        source_sha256=source_sha,
        envelope_sha256=semantic_hash(workload.envelope()),
        original_u_root=u_root,
        expected_frontier_root=f_root,
        expected_jobs=jobs,
        currentness="CURRENT_GRANTED",
        scope="TEST_ONLY_SOURCEFREE",
        original_wave_identity=None,
        native_universe_refs=(universe.ref,),
    )
    resolver = TestOnlyDecisionResolver(record)
    live_auth = (lambda _i02: True) if authorizer is None else authorizer

    def make_admission() -> SavedC11Admission:
        return SavedC11Admission.open(
            root=root_path,
            exact_path=estate_receipt.path,
            independently_held_manifest_sha256=estate_receipt.manifest_sha256,
            independently_held_i02=estate_receipt.i02,
            release_ref=estate_receipt.reconstructed_v1_release_ref,
            runtime_catalog=catalog,
            current_authorizer=live_auth,
        )

    return {
        "tag": tag,
        "estate_root": root_path,
        "estate_receipt": estate_receipt,
        "workload": workload,
        "record": record,
        "resolver": resolver,
        "joint_query": joint_query,
        "cond_query": cond_query,
        "catalog": catalog,
        "host": host,
        "purpose": purpose,
        "make_admission": make_admission,
    }


def freeze_sourcefree_cold_ff01_sidecar_and_pin(
    *,
    cold_product: ColdSavedProduct,
    query_ref: ExactRef,
    sidecar_dir: str | Path,
    external_pin_path: str | Path,
) -> tuple[Path, Path, S04ExternalRootPin]:
    """Export an already-executed sourcefree S04 query from ColdSavedProduct into a private sidecar + separate pin file."""
    _require(cold_product._record.scope == "TEST_ONLY_SOURCEFREE",
             "PRIVATE_SOURCEFREE_SIDECAR_FORBIDS_ORIGINAL_SOURCE_SCOPE")
    read = cold_product.read_s04(query_ref)
    query = cold_product._closure.query_by_ref(query_ref)
    execution = read.first_consumer.execution
    knowledge = read.first_consumer.knowledge
    bundle = freeze_s04_i03_sourcefree(
        query=query,
        execution=execution,
        knowledge=knowledge,
        sourcefree_origin_assertion=SOURCEFREE_ASSERTION,
    )
    sidecar_path = write_s04_sourcefree_private(sidecar_dir, bundle)
    ext_pin = S04ExternalRootPin(
        query_ref=query.ref,
        fact_ref=execution.facts[0].ref,
        release_ref=execution.release_refs[0],
    )
    pin_file = Path(external_pin_path)
    pin_file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(pin_file.parent, 0o700)
    pin_doc = {
        "schema": SCHEMA_EXTERNAL_PIN,
        "query_ref": ext_pin.query_ref.as_dict(),
        "fact_ref": ext_pin.fact_ref.as_dict(),
        "release_ref": ext_pin.release_ref.as_dict(),
    }
    pin_file.write_bytes((canonical_json(pin_doc) + "\n").encode("utf-8"))
    os.chmod(pin_file, 0o600)
    return sidecar_path, pin_file, ext_pin


def load_external_root_pin(pin_path: str | Path, *, expected_sha256: str | None = None) -> S04ExternalRootPin:
    p = Path(pin_path)
    _require(p.is_file() and not p.is_symlink(), "EXTERNAL_ROOT_PIN_FILE_MISSING_OR_SYMLINK")
    raw = p.read_bytes()
    if expected_sha256 is not None:
        _require(hashlib.sha256(raw).hexdigest() == expected_sha256, "EXTERNAL_ROOT_PIN_SHA256_MISMATCH")
    doc = json.loads(raw)
    _require(isinstance(doc, Mapping) and doc.get("schema") == SCHEMA_EXTERNAL_PIN, "EXTERNAL_ROOT_PIN_SCHEMA_MISMATCH")
    return S04ExternalRootPin(
        query_ref=exact_ref(doc["query_ref"]),
        fact_ref=exact_ref(doc["fact_ref"]),
        release_ref=exact_ref(doc["release_ref"]),
    )


# ---------------------------------------------------------------------------
# T23 (Part B): Cold Country Closure -> S04ExternalRootPin -> FF01ObservedJoint Weld
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ColdFF01ReceptionReceipt:
    schema: str
    ff01: FF01ObservedJoint
    s04_knowledge_ref: ExactRef
    external_root_pin: S04ExternalRootPin
    closure_root_identity: str
    product_scope: str
    producer_permission_ceiling: tuple[str, ...]
    evidence_grade: str
    native_milestone_credit: bool
    i03_calls_during_reception: int
    physical_opens_during_reception: int
    receiving_status: str
    architecture_admission: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "ff01_ref": self.ff01.ref.as_dict(),
            "ff01_projection": self.ff01.semantic_projection(),
            "s04_knowledge_ref": self.s04_knowledge_ref.as_dict(),
            "external_root_pin": {
                "query_ref": self.external_root_pin.query_ref.as_dict(),
                "fact_ref": self.external_root_pin.fact_ref.as_dict(),
                "release_ref": self.external_root_pin.release_ref.as_dict(),
            },
            "closure_root_identity": self.closure_root_identity,
            "product_scope": self.product_scope,
            "producer_permission_ceiling": list(self.producer_permission_ceiling),
            "evidence_grade": self.evidence_grade,
            "native_milestone_credit": self.native_milestone_credit,
            "i03_calls_during_reception": self.i03_calls_during_reception,
            "physical_opens_during_reception": self.physical_opens_during_reception,
            "receiving_status": self.receiving_status,
            "architecture_admission": self.architecture_admission,
        }


def extract_external_root_pin_for_custodian(
    cold_product: ColdSavedProduct,
    query_ref: ExactRef,
) -> S04ExternalRootPin:
    """Extract an S04ExternalRootPin at publication time so the custodian holds it outside the archive."""
    _require(type(cold_product) is ColdSavedProduct, "EXACT_COLD_SAVED_PRODUCT_REQUIRED")
    cold_product._live()
    ref = exact_ref(query_ref)
    execution = cold_product._queries.get(ref.key)
    _require(execution is not None, "QUERY_NOT_IN_RETAINED_DIRECT_WORKLOAD")
    _require(len(execution.facts) == 1 and len(execution.release_refs) == 1,
             "SINGLE_UNIVERSE_SINGLE_FACT_REQUIRED_FOR_S04_PIN")
    return S04ExternalRootPin(
        query_ref=ref,
        fact_ref=execution.facts[0].ref,
        release_ref=execution.release_refs[0],
    )


def receive_ff01_from_cold_country_product(
    cold_product: ColdSavedProduct,
    *,
    external_root: S04ExternalRootPin,
    conditioner_index: int,
    relation_permission_ceiling: Sequence[str] | None = None,
) -> ColdFF01ReceptionReceipt:
    """Consume retained S04 knowledge from a reopened ColdSavedProduct into FF01ObservedJoint (T23)."""
    _require(type(cold_product) is ColdSavedProduct, "EXACT_COLD_SAVED_PRODUCT_REQUIRED")
    _require(cold_product.complete, "COMPLETE_COLD_SAVED_PRODUCT_REQUIRED")
    if type(external_root) is not S04ExternalRootPin:
        raise S04ColdCustodyError("independently supplied S04ExternalRootPin required; never bundle-sourced")

    with PortableObservationHarness("cold_ff01_reception") as harness:
        cold_product._live()

        scope = cold_product._record.scope
        if scope == "TEST_ONLY_SOURCEFREE":
            ceiling = PERMISSION_SOURCEFREE
            grade = "SOURCEFREE_SYNTHETIC_CONTROL_ONLY__NATIVE_MILESTONE_HELD"
            native_credit = False
        elif scope == "ORIGINAL_SOURCE_GRANTED":
            cscope = cold_product._country_scope
            _require(
                cscope is not None and getattr(cscope, "action", None) == "LOCAL_RESULT_SERVE",
                "ORIGINAL_COLD_FF01_REQUIRES_LIVE_LOCAL_RESULT_SERVE_SCOPE",
            )
            cscope.current_only()
            ceiling = PERMISSION_ORIGINAL_GRANTED
            grade = "ORIGINAL_SOURCE_DESCRIPTIVE_FF01_COLD_VERIFIED__HQ_CURRENTNESS_HOLD"
            native_credit = True
        else:
            raise ColdFF01WeldError(f"UNSUPPORTED_PRODUCT_SCOPE:{scope}")

        qkey = external_root.query_ref.key
        execution = cold_product._queries.get(qkey)
        if execution is None:
            raise S04ColdCustodyError("EXTERNAL_ROOT_MISMATCH: pinned query_ref not in retained product")
        if (len(execution.facts) != 1 or len(execution.release_refs) != 1
                or execution.facts[0].ref != external_root.fact_ref
                or execution.release_refs[0] != external_root.release_ref):
            raise S04ColdCustodyError("EXTERNAL_ROOT_MISMATCH: retained fact or release differs from pinned root")

        first_meta = cold_product._first_reads.get(qkey)
        _require(
            isinstance(first_meta, Mapping) and first_meta.get("status") == "S04_RETAINED_NATIVE_BASIS",
            "S04_SCOPE_NOT_APPLICABLE_FOR_FF01",
        )

        query = cold_product._closure.query_by_ref(external_root.query_ref)
        if query.ref != external_root.query_ref:
            raise S04ColdCustodyError("EXTERNAL_ROOT_MISMATCH: archived query preimage differs from pin")

        knowledge = receive_s04_i03_research(query=query, execution=execution)
        _require(
            canonical_json(knowledge.ref.as_dict()) == canonical_json(first_meta["knowledge_ref"]),
            "COLD_S04_KNOWLEDGE_REF_DRIFT",
        )

        ff01 = receive_ff01_from_s04(
            knowledge=knowledge,
            query=query,
            execution=execution,
            conditioner_index=conditioner_index,
            producer_permission_ceiling=ceiling,
            relation_permission_ceiling=relation_permission_ceiling,
        )

        cold_product._live()
        if scope == "ORIGINAL_SOURCE_GRANTED":
            cold_product._country_scope.current_only()

    snap = harness.snapshot(require_value_read=True)
    _require(snap.i03_calls == 0, f"UNEXPECTED_I03_EXECUTION_DURING_COLD_FF01:{snap.i03_calls}")
    _require(snap.physical_opens == 0, f"UNEXPECTED_PHYSICAL_OPEN_DURING_COLD_FF01:{snap.physical_opens}")

    return ColdFF01ReceptionReceipt(
        schema=SCHEMA_COLD_FF01,
        ff01=ff01,
        s04_knowledge_ref=knowledge.ref,
        external_root_pin=external_root,
        closure_root_identity=cold_product._closure.root_identity,
        product_scope=scope,
        producer_permission_ceiling=ceiling,
        evidence_grade=grade,
        native_milestone_credit=native_credit,
        i03_calls_during_reception=snap.i03_calls,
        physical_opens_during_reception=snap.physical_opens,
        receiving_status=RECEIVING_STATUS,
        architecture_admission=ARCHITECTURE_ADMISSION,
    )


def read_cold_ff01_from_retained_wave_closure(
    *,
    profile_path: str | Path,
    profile_sha256: str,
    partition_selector: str | int,
    logical_root: str | Path,
    pin_root: str | Path,
    packet_path: str | Path,
    packet_sha256: str,
    decision_path: str | Path,
    decision_sha256: str,
    result_use_path: str | Path,
    result_use_sha256: str,
    closure_path: str | Path,
    expected_closure_root: str,
    external_pin_path: str | Path,
    external_pin_sha256: str | None,
    conditioner_index: int,
    host: str = "USER_LOCAL_MAC",
    purpose: str = "PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION",
    disk_reserve_bytes: int = 8 * (1024 ** 3),
    rss_cap_bytes: int = 6 * (1024 ** 3),
    verify_od_binding: bool = True,
    relation_permission_ceiling: Sequence[str] | None = None,
    is_revoked: Callable[[], bool] | None = None,
) -> ColdFF01ReceptionReceipt:
    """Fresh-process cold reopen of a retained R157 wave S2-F closure into FF01ObservedJoint (T23)."""
    from PYAT_R13_COUNTRY_ADAPTER import held_preparation_identity
    from rawlsing_next._pre553_country_preparation import CountryPreparationPin
    from tools.pyat_src04_original_preparation import checked_json

    # Fail closed on missing/tampered/revoked result-use grant or custodian pin BEFORE opening wave partition!
    ru_file = Path(result_use_path)
    _require(ru_file.is_file() and not ru_file.is_symlink(), "RESULT_USE_GRANT_MISSING_OR_SYMLINK")
    ru_raw = ru_file.read_bytes()
    _require(hashlib.sha256(ru_raw).hexdigest() == result_use_sha256, "RESULT_USE_GRANT_SHA256_MISMATCH")
    ru_doc = json.loads(ru_raw)
    _require(isinstance(ru_doc, Mapping) and "recipe_binding" in ru_doc, "RESULT_USE_GRANT_MISSING_RECIPE_BINDING")
    ru_fn = make_pinned_result_use_resolver(ru_file, result_use_sha256, is_revoked=is_revoked)
    _require(
        ru_fn(
            {
                "result_store_root": ru_doc.get("result_store_root"),
                "recipe_binding": ru_doc["recipe_binding"],
            },
            "LOCAL_RESULT_SERVE",
        ),
        "RESULT_USE_GRANT_NOT_CURRENT_OR_REVOKED",
    )

    ext_pin = load_external_root_pin(external_pin_path, expected_sha256=external_pin_sha256)
    _require(
        not Path(profile_path).is_symlink()
        and not Path(packet_path).is_symlink()
        and not Path(decision_path).is_symlink(),
        "COLD_WAVE_INPUT_FILE_SYMLINK_REFUSED",
    )

    estate = BoundWaveEstate(
        profile_path,
        profile_sha256,
        disk_reserve_bytes=disk_reserve_bytes,
        rss_cap_bytes=rss_cap_bytes,
        verify_od_binding=verify_od_binding,
    )
    ckey, _carrier_path, physical_receipt, projection = estate.project_partition(partition_selector)
    csha = hashlib.sha256(ckey.encode("utf-8")).hexdigest()
    out_dir = Path(logical_root).resolve() / csha
    p_dir = Path(pin_root).resolve() / csha
    pin_file = p_dir / "pin.json"
    rec_file = out_dir / "prepare.receipt.json"
    _require(
        not pin_file.is_symlink() and not rec_file.is_symlink(),
        "HELD_PREPARATION_PIN_OR_RECEIPT_SYMLINK_REFUSED",
    )
    _require(pin_file.is_file() and rec_file.is_file(), "HELD_PREPARATION_PIN_OR_RECEIPT_MISSING")

    pin_sha = hashlib.sha256(pin_file.read_bytes()).hexdigest()
    rec_sha = hashlib.sha256(rec_file.read_bytes()).hexdigest()
    pin_obj = CountryPreparationPin(**checked_json(pin_file, pin_sha))
    rec_doc = checked_json(rec_file, rec_sha)
    release_identity = held_preparation_identity(
        rec_doc, pin_obj, country=rec_doc["country"], receipt=physical_receipt, pin_sha=pin_sha
    )

    with PortableObservationHarness("fresh_process_wave_cold_ff01") as cold_harness:
        workload, resolver, wave = load_packet(
            Path(packet_path),
            packet_sha256,
            Path(decision_path),
            decision_sha256,
            projection=projection,
            physical_receipt=physical_receipt,
            release_identity=release_identity,
            host=host,
            purpose=purpose,
        )
        _require(wave.atlas_id == estate.source_id, "COLD_PACKET_WAVE_ATLAS_MISMATCH")

        cold_product = open_country_product(
            closure_path,
            expected_root=expected_closure_root,
            expected_release_ref=release_identity.release_ref,
            country_receipt=physical_receipt,
            workload=workload,
            resolver=resolver,
            host=host,
            purpose=purpose,
            allow_partial=False,
            original_delivery_current=ru_fn,
            recipe_binding=dict(ru_doc["recipe_binding"]),
        )
        receipt = receive_ff01_from_cold_country_product(
            cold_product,
            external_root=ext_pin,
            conditioner_index=conditioner_index,
            relation_permission_ceiling=relation_permission_ceiling,
        )

    outer_snap = cold_harness.snapshot(require_value_read=True)
    _require(
        outer_snap.i03_calls == 0 and outer_snap.session_builds == 0 and outer_snap.physical_opens == 0,
        "COLD_WAVE_FF01_READ_EXECUTED_I03_OR_OPENED_CARRIER_SESSION",
    )
    return receipt


__all__ = [
    "A124_UPSTREAM_ADMISSION",
    "ARCHITECTURE_ADMISSION",
    "ColdFF01ReceptionReceipt",
    "ColdFF01WeldError",
    "ObservationSnapshot",
    "PERMISSION_ORIGINAL_GRANTED",
    "PERMISSION_SOURCEFREE",
    "PortableObservationHarness",
    "ProspectiveWaveLoweringResult",
    "RECEIVING_STATUS",
    "SCHEMA_COLD_FF01",
    "SCHEMA_EXTERNAL_PIN",
    "SCHEMA_OBSERVATION",
    "SCHEMA_PROSPECTIVE_LOWERING",
    "SCHEMA_TREISAR_PARITY",
    "TreisarF03Coordinate",
    "TreisarF08Override",
    "build_synthetic_binary_estate_and_workload",
    "compile_prospective_wave_form_workload",
    "default_prospective_wave_policy",
    "extract_external_root_pin_for_custodian",
    "freeze_sourcefree_cold_ff01_sidecar_and_pin",
    "load_external_root_pin",
    "read_cold_ff01_from_retained_wave_closure",
    "receive_ff01_from_cold_country_product",
    "reconcile_estate_edition_roster",
    "verify_treisar_f03_f08_semantic_parity",
]
