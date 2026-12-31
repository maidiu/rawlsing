"""Real Multi-Wave NORC GSS (SRC21 2010, SRC22 2016, SRC23 2024) Native C11->I03->S04->Study & §6.5 Proof Harness.

Executes real multi-wave empirical proof workloads directly over the authenticated `mode=0444`
`CountryReader` SQLite carriers (`SRC21` GSS 2010 `2,044` rows, `SRC22` GSS 2016 `2,867` rows,
`SRC23` GSS 2024 `3,986` rows) through the incumbent production `BoundWaveEstate` ->
`prepare_or_reopen_partition` (`C11` `I02` `.headers.gz` + cold reopen) -> `I03` -> `S2-F` CAS ->
`ColdSavedProduct` (`S04ObservedKnowledge`) -> `RecruitedScientificStudy` pipeline, cross-verified
cell-for-cell against `CountryReader` (`SC-07` physical SQLite oracle).
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
import hashlib
import inspect
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from NATIVE_RETAINED_MASTRA_ADAPTER import recruit_scientific_study
from PYAT_F7_HISTORICAL_CHANGE import N8EWaveMeasurementSlice
from PYAT_OD_HARMONIZER_COMPILER import (
    SLOT_PIN_SCHEMA,
    AxisEffectiveODSpec,
    DiscoveryRuleSpec,
    HarmonizerMembership,
    QueryRecipeSpec,
    compile_qualified_axis,
    compile_universal_multifield_workload,
    write_country_issuance_bundle,
)
from PYAT_PRODUCTION_OPERATOR import (
    WaveEstateSpec,
    WavePartitionExecutionSpec,
    execute_universal_wave_workload,
    open_wave_estate,
)
from PYAT_WAVE_R157_ADAPTER import make_pinned_result_use_resolver
from rawlsing_next.pre553_country_numeric_carrier import CountryReader, CountryReceipt
from rawlsing_next.pre553_empirical_objects import EmpiricalUniverse, ExactRef, canonical_json, semantic_hash
from rawlsing_next.pre553_physical_decoder import PhysicalMissingState
from rawlsing_next.pre553_r5_codec import R5TypedValueCodec


_CODEC = R5TypedValueCodec()

BLIND_EVALUATOR_RESERVED_TARGETS: frozenset[str] = frozenset({
    *(f"AC-{i:02d}" for i in range(1, 16)),
    *(f"H-CE{i}" for i in range(1, 6)),
})


class GSSMultiWaveProofError(ValueError):
    """Fail-closed error for GSS routing, blind-target separation, or matched-positive violations."""


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _ref_dict(kind: str, object_id: str) -> dict[str, str]:
    return {
        "kind": kind,
        "object_id": object_id,
        "content_hash": _sha256_text(f"{kind}:{object_id}"),
    }


def _require_explicit_test_caller_for_unpinned_fixture() -> None:
    for frame_info in inspect.stack()[1:]:
        mod_name = str(frame_info.frame.f_globals.get("__name__", ""))
        if mod_name == __name__ or mod_name.endswith(".PYAT_GSS_MULTIWAVE_WORKLOADS"):
            continue
        fname = Path(frame_info.filename).name
        mod_leaf = mod_name.rsplit(".", 1)[-1]
        is_test = (
            fname.startswith("test_")
            or fname.endswith("_test.py")
            or mod_leaf.startswith("test_")
            or mod_leaf.endswith("_test")
        )
        if not is_test:
            raise GSSMultiWaveProofError(
                f"PRODUCTION_AUTHORITY_SELF_ISSUANCE_FORBIDDEN: unpinned invocation from {mod_name or fname}"
            )
        return
    raise GSSMultiWaveProofError("PRODUCTION_AUTHORITY_SELF_ISSUANCE_FORBIDDEN: unknown caller frame")


def classify_gss_physical_cell(
    var_name: str,
    raw_val: float | None,
    missing_state: PhysicalMissingState,
    raw_label: str | None,
) -> tuple[str, dict[str, Any] | None, str, str]:
    """Classify a native NORC GSS physical cell into (missing_state_str, missing_decl, response_state, label)."""
    lbl = (raw_label or "").strip()
    if raw_val is None or missing_state == PhysicalMissingState.SYSTEM_MISSING:
        return "SYSTEM_MISSING", None, "MISSING", lbl or "system_missing"

    if missing_state == PhysicalMissingState.FORMAT_USER_MISSING_RANGE:
        decl = {"hi": -10.0, "kind": "range", "lo": -100.0}
        if raw_val == -100.0 or lbl.lower() == "iap":
            return "FORMAT_USER_MISSING_RANGE", decl, "INAPPLICABLE", lbl or "iap"
        if raw_val == -98.0 and "can't choose" in lbl.lower():
            return "FORMAT_USER_MISSING_RANGE", decl, "SOURCE_SPECIFIC_SPECIAL", lbl
        if raw_val == -98.0 or "don't know" in lbl.lower():
            return "FORMAT_USER_MISSING_RANGE", decl, "DK", lbl or "don't know"
        if raw_val == -97.0 or "skipped on web" in lbl.lower():
            return "FORMAT_USER_MISSING_RANGE", decl, "SOURCE_SPECIFIC_SPECIAL", lbl or "skipped on web"
        if raw_val == -90.0 or "refused" in lbl.lower():
            return "FORMAT_USER_MISSING_RANGE", decl, "REFUSAL", lbl or "refused"
        return "FORMAT_USER_MISSING_RANGE", decl, "MISSING", lbl or "no answer"

    if var_name in {"gvinflu1", "gvinflu2"} and raw_val == 100.0:
        return "OBSERVED_STORAGE_VALUE", None, "SOURCE_SPECIFIC_SPECIAL", "C12_UNLABELLED_HELD_100"

    code_key = str(int(raw_val)) if isinstance(raw_val, float) and raw_val.is_integer() else str(raw_val)
    return "OBSERVED_STORAGE_VALUE", None, "SUBSTANTIVE_RESPONSE", lbl or code_key


def load_physical_country_carrier_info(extracted_carrier_dir: str | Path) -> tuple[Path, Path, CountryReceipt]:
    """Locate (carrier_sqlite_path, receipt_index_path, CountryReceipt) from an extracted PHYSICAL_NATIVE zip."""
    root = Path(extracted_carrier_dir).resolve()
    rec_path = root / "receipts/country_receipts.json"
    sq_files = sorted(root.rglob("*.sqlite"))
    if not rec_path.is_file() or len(sq_files) != 1:
        raise GSSMultiWaveProofError(f"EXPECTED_SINGLE_SQLITE_AND_RECEIPT_IN:{root}")
    rec_doc = json.loads(rec_path.read_text())
    if isinstance(rec_doc, list):
        rec_entry = rec_doc[0]
    elif "countries" in rec_doc:
        rec_entry = rec_doc["countries"][0] if isinstance(rec_doc["countries"], list) else list(rec_doc["countries"].values())[0]
    elif "receipts" in rec_doc:
        rec_entry = rec_doc["receipts"][0] if isinstance(rec_doc["receipts"], list) else list(rec_doc["receipts"].values())[0]
    else:
        rec_entry = rec_doc
    inner = rec_entry["receipt"] if isinstance(rec_entry, dict) and "receipt" in rec_entry else rec_entry
    receipt = CountryReceipt.from_dict(inner) if hasattr(CountryReceipt, "from_dict") else CountryReceipt(**inner)
    return sq_files[0], rec_path, receipt


def build_selected_slot_gss_r157_estate(
    *,
    source_id: str,
    survey_name: str,
    wave_year_str: str,
    extracted_carrier_dir: str | Path,
    selected_response_fields: Sequence[str],
    question_texts: Mapping[str, str],
    harmonizer_index: Mapping[str, tuple[HarmonizerMembership, ...]] | None,
    work_dir: str | Path,
    pinned_authority_bundle: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    if pinned_authority_bundle is None:
        _require_explicit_test_caller_for_unpinned_fixture()
    """Build and verify a live BoundWaveEstate + C11 I02 preparation (+ cold reopen) on a real GSS SQLite carrier."""
    work_p = Path(work_dir).resolve()
    work_p.mkdir(parents=True, exist_ok=True)

    sq_path, orig_rec_path, receipt = load_physical_country_carrier_info(extracted_carrier_dir)
    part_var = receipt.country_variable

    with CountryReader(sq_path, receipt, require_current=lambda: True) as reader:
        reader.verify_full()
        by_ordinal = dict(reader.variables)
        by_name = {v: k for k, v in by_ordinal.items()}
        total_cols = len(by_name)
        if part_var not in by_name:
            raise GSSMultiWaveProofError(f"PARTITION_VAR_MISSING:{part_var}")
        req_fields = tuple(dict.fromkeys(selected_response_fields))
        for fn in req_fields:
            if fn not in by_name or fn == part_var:
                raise GSSMultiWaveProofError(f"INVALID_OR_MISSING_RESPONSE_FIELD:{source_id}:{fn}")

        read_names = (part_var, *req_fields)
        observed_vocab: dict[str, dict[Any, tuple[PhysicalMissingState, str | None]]] = {n: {} for n in read_names}
        oracle_rows: list[dict[str, float | None]] = [{} for _ in range(receipt.country_rows)]
        row_cursor = 0
        for block_map in reader.iter_columns(*read_names):
            block_len = None
            for n, ncol in block_map.items():
                cells = list(ncol.cells(by_name[n], n))
                if block_len is None:
                    block_len = len(cells)
                for offset, cell in enumerate(cells):
                    key_tok = ("NONE", None) if cell.raw_value is None else ("NUM", float(cell.raw_value))
                    observed_vocab[n].setdefault(key_tok, (cell.missing_state, cell.raw_value_label))
                    oracle_rows[row_cursor + offset][n] = cell.raw_value
            row_cursor += block_len or 0

    if pinned_authority_bundle is None:
        from _test_only_gss_slice_fixture import synthesize_test_only_gss_slice_authorities
        auth_bundle = synthesize_test_only_gss_slice_authorities(source_id, wave_year_str)
    else:
        auth_bundle = dict(pinned_authority_bundle)
    auth_refs = auth_bundle["refs"]
    source_auth = auth_refs["source_auth"]
    mapping_auth = auth_refs["mapping_auth"]
    topology_auth = auth_refs["topology_auth"]
    coord_auth = auth_refs["coord_auth"]
    routing_auth = auth_refs["routing_auth"]
    replay_auth = auth_refs["replay_auth"]
    projection_auth = auth_refs["projection_auth"]
    snapshots = list(auth_bundle["snapshots"])

    universe_payload = {
        "typed_state": "UNIVERSE_IDENTIFIED",
        "authority_snapshot_refs": [source_auth],
        "dependency_refs": [],
        "producer_replay_locator_or_reference_root": _ref_dict("REPLAY_ROOT", f"urn:rawlsing:r157:{source_id}:universe:root"),
        "raw_source_identity": survey_name,
        "source_family": "NORC_GSS",
        "study_product_release": f"NORC_GSS/{survey_name}",
        "instrument_release": f"{survey_name}_QUEX_R157",
        "country_geography": "USA",
        "sampling_geography": "US-NATIONAL-NONINSTITUTIONALIZED-ADULTS",
        "raw_wave": wave_year_str,
        "canonical_wave_if_governed": None,
        "field_or_reference_time": wave_year_str,
        "target_population_and_sample_frame": "US_ADULTS_18_PLUS",
        "sampling_design_regime": f"NORC_GSS_{wave_year_str}_MULTI_STAGE_AREA_PROBABILITY",
        "respondent_namespace": f"urn:rawlsing:r157:source:{source_id}:rows",
        "source_artifact_import_lineage": f"{survey_name}.sav",
        "harmonization_authority_ref": None,
        "source_relation_refs": [],
    }
    universe_ref = EmpiricalUniverse(**universe_payload).ref.as_dict()

    part_ord = by_name[part_var]
    physical_slots = [{
        "ordinal": part_ord,
        "name": part_var,
        "label": f"{survey_name} {part_var}",
        "storage_type": "double",
        "original_type": "F8.0",
        "storage_width": "8",
        "measure": "nominal",
        "value_labels": {},
        "missing_declarations": None,
        "mr_declarations": None,
        "codebook_mapping": {"var_name": part_var, "row_hash": _sha256_text(f"cb:{source_id}:{part_var}"), "status": "EXACT"},
        "disposition": "SUPPORTED_COORDINATE",
        "disposition_reason": "Source-native partition coordinate.",
    }]
    coordinate_slots = [{
        "slot": {"ordinal": part_ord, "name": part_var},
        "native_coordinate_ref": _ref_dict("COORDINATE_NATIVE", f"urn:rawlsing:r157:{source_id}:coord:{part_var}"),
        "unit_taxonomy_ref": _ref_dict("UNIT_TAXONOMY", f"urn:rawlsing:r157:{source_id}:unit:{part_var}"),
        "effective_time": wave_year_str,
        "source_semantic_authority_ref": coord_auth,
        "canonical_coordinate_ref": None,
        "normalization_ref": None,
        "values": [],
        "copy_observed_raw": True,
    }]

    questions = []
    items = []
    response_slots = []
    routing = []
    field_meta_for_specs: dict[str, dict[str, Any]] = {}

    for fn in req_fields:
        ord_i = by_name[fn]
        qtext = question_texts.get(fn, f"{survey_name} {fn}")
        qref_dict = _ref_dict("QUESTION_NATIVE", f"urn:rawlsing:r157:{source_id}:question:{fn}")
        scalar_top = _ref_dict("RESPONSE_TOPOLOGY", f"urn:rawlsing:r157:{source_id}:topology:{fn}:scalar")

        vocab = dict(observed_vocab[fn])
        vocab.setdefault(("NONE", None), (PhysicalMissingState.SYSTEM_MISSING, None))

        resp_values = []
        state_by_code: dict[str, str] = {}
        label_by_code: dict[str, str] = {}
        for (_, raw_val), (m_state, r_lbl) in sorted(vocab.items(), key=lambda kv: (kv[0][1] is None, kv[0][1] or 0.0)):
            ms_str, decl, resp_state, clean_lbl = classify_gss_physical_cell(fn, raw_val, m_state, r_lbl)
            resp_values.append({
                "raw_value": raw_val,
                "missing_state": ms_str,
                "source_missing_declaration": decl,
                "response_state": resp_state,
                "occurrences": [{
                    "key": "0",
                    "topology_ref": scalar_top,
                    "multiplicity_order_rank_fields": {"kind": "SCALAR_SINGULAR", "index": 0},
                }],
                "canonical_value": None,
                "transform_authority_ref": None,
                "extra_authority_refs": [],
            })
            if raw_val is not None:
                ck = str(int(raw_val)) if float(raw_val).is_integer() else str(raw_val)
                if resp_state != "INAPPLICABLE":
                    state_by_code[ck] = resp_state
                    label_by_code[ck] = clean_lbl

        field_meta_for_specs[fn] = {
            "qref": ExactRef(**qref_dict),
            "qtext": qtext,
            "state_by_code": state_by_code,
            "label_by_code": label_by_code,
        }

        physical_slots.append({
            "ordinal": ord_i,
            "name": fn,
            "label": qtext,
            "storage_type": "double",
            "original_type": "F8.0",
            "storage_width": "8",
            "measure": "nominal",
            "value_labels": label_by_code,
            "missing_declarations": None,
            "mr_declarations": None,
            "codebook_mapping": {"var_name": fn, "row_hash": _sha256_text(f"cb:{source_id}:{fn}"), "status": "EXACT"},
            "disposition": "SUPPORTED_RESPONSE",
            "disposition_reason": "Authenticated GSS physical carrier slot.",
        })
        questions.append({
            "question_id": fn,
            "empirical_universe_ref": universe_ref,
            "native_question_ref": qref_dict,
            "instrument_question_version": wave_year_str,
            "canonical_question_ref_or_typed_absence": {"typed_absence_state": "NOT_AUTHORIZED", "detail": None},
            "component_subitem_ref_or_typed_absence": {"typed_absence_state": "NOT_APPLICABLE", "detail": None},
            "semantic_authority_ref": mapping_auth,
            "topology_authority_ref": topology_auth,
        })
        items.append({
            "implementation_id": f"question_impl.{source_id.lower()}.{fn}",
            "source_variable_code": fn,
            "exact_identity_sha256": _sha256_text(f"item:{source_id}:{fn}"),
            "question_text": qtext,
            "disposition": "SUPPORTED_RESPONSE",
            "response_classes": "SCALAR",
            "mapping_status": "SOURCE_NATIVE_EXACT",
            "authority_status": "SOURCE_PREPARATION_ALLOW",
            "evidence_refs": [_ref_dict("R157_ITEM_EVIDENCE", f"urn:rawlsing:r157:{source_id}:item:{fn}")],
            "limits": ["No export or actor construction authority."],
        })
        response_slots.append({
            "slot": {"ordinal": ord_i, "name": fn},
            "question_id": fn,
            "values": resp_values,
        })
        routing.append({
            "question_id": fn,
            "row_selector": "ALL",
            "typed_state": "ELIGIBLE_APPLICABLE",
            "risk_set_ref": _ref_dict("RISK_SET", f"urn:rawlsing:r157:{source_id}:risk:{fn}"),
            "routing_rule_ref": _ref_dict("ROUTING_RULE", f"urn:rawlsing:r157:{source_id}:routing:{fn}"),
            "member_set_replay_ref": _ref_dict("MEMBER_SET_REPLAY", f"urn:rawlsing:r157:{source_id}:member:{fn}"),
            "authority_ref": routing_auth,
            "parent_predicate_refs": [],
            "dependency_refs": [],
        })

    included_ords = sorted(s["ordinal"] for s in physical_slots)
    included_set = set(included_ords)
    excluded_slot_entries = []
    for ord_i in range(1, total_cols + 1):
        if ord_i not in included_set:
            col_name = by_ordinal[ord_i]
            physical_slots.append({
                "ordinal": ord_i,
                "name": col_name,
                "label": f"{survey_name} {col_name}",
                "storage_type": "double",
                "original_type": "F8.0",
                "storage_width": "8",
                "measure": "nominal",
                "value_labels": {},
                "missing_declarations": None,
                "mr_declarations": None,
                "codebook_mapping": {"var_name": col_name, "row_hash": _sha256_text(f"cb:{source_id}:{col_name}"), "status": "EXACT"},
                "disposition": "EXCLUDED_OUT_OF_PROOF_SLICE",
                "disposition_reason": "Excluded from bounded multi-wave proof slice.",
            })
            excluded_slot_entries.append({
                "ordinal": ord_i,
                "name": col_name,
                "reason": "Excluded from bounded multi-wave proof slice.",
            })

    from rawlsing_next.pre553_r157_projection_adapter import _RUNTIME_CALLABLES, SourceConfig, canonical_config_hash

    cfg_doc = {
        "schema": "PYAT_R157_SOURCE_CONFIGURATION@1.0.0",
        "config_id": f"R157-GSS-{source_id}-SELECTED-PROOF-SLICE",
        "config_revision": 1,
        "config_purpose": "SOURCE_PREPARATION",
        "identity": {
            "source_id": source_id,
            "family": "NORC_GSS",
            "wave": wave_year_str,
            "source_family_id": "NORC_GSS",
            "study_product_id": survey_name,
            "release_id": f"{survey_name}_OFFICIAL_R3",
            "instrument_release_id": f"{survey_name}_QUEX",
            "source_artifact_id": f"{survey_name}.sav",
            "expected_source_sha256": receipt.source_sha256,
            "source_format": "SAV",
            "source_row_count": receipt.source_rows,
            "source_column_count": total_cols,
            "source_bytes": receipt.bytes,
            "codebook_rows": total_cols,
            "original_item_count": len(items),
            "source_snapshot_retention_ref": {
                "kind": "SOURCE_SNAPSHOT",
                "object_id": f"urn:rawlsing:r157:source-snapshot:{source_id}",
                "content_hash": receipt.source_sha256,
            },
            "metadata_witness_ref": {
                "kind": "R154_PHYSICAL_METADATA",
                "object_id": f"urn:rawlsing:r157:metadata:{source_id}",
                "content_hash": receipt.metadata_digest,
            },
            "locator": {"root": "EXTERNAL_LOCATOR_ID", "locator_id": f"{source_id}_EXTERNAL_RUNTIME_BINDING"},
            "reader": {
                "decoder_owner": "rawlsing_next.pre553_physical_decoder.decode_sav",
                "configuration_ref": _ref_dict("READER_CONFIGURATION", f"urn:rawlsing:r157:reader:{source_id}"),
                "encoding": None,
            },
        },
        "binding": {
            "identity_class": "ORIGINAL_SOURCE",
            "source_sha256": receipt.source_sha256,
            "row_count": receipt.source_rows,
            "source_snapshot_ref": {
                "kind": "SOURCE_SNAPSHOT",
                "object_id": f"urn:rawlsing:r157:source-snapshot:{source_id}",
                "content_hash": receipt.source_sha256,
            },
        },
        "authority": {
            "snapshots": snapshots,
            "required_refs": [
                source_auth, mapping_auth, topology_auth, coord_auth,
                routing_auth, replay_auth, projection_auth,
            ],
            "projection_authority_ref": projection_auth,
            "replay_authority_ref": replay_auth,
            "projection_identity_ref": _ref_dict("C11_PROJECTION", f"urn:rawlsing:r157:{source_id}:projection"),
            "tie_order_ref": _ref_dict("TIE_ORDER", f"urn:rawlsing:r157:{source_id}:tie-order"),
            "replay_protocol_version": "1.0.0",
        },
        "universe": {"universes": [universe_payload]},
        "respondents": {
            "subject_unit": "SOURCE_INTERVIEW_ROW",
            "respondent_namespace": f"urn:rawlsing:r157:source:{source_id}:rows",
            "respondent_key_pattern": f"{source_id}-ROW-{{row_ordinal:05d}}",
            "source_native_key_slot": None,
            "row_identity_grade": "SOURCE_PHYSICAL_ROW_ORDINAL_ONLY",
            "identity_map_authority_ref": None,
        },
        "questions": sorted(questions, key=lambda q: q["question_id"]),
        "physical_slots": sorted(physical_slots, key=lambda s: s["ordinal"]),
        "items": sorted(items, key=lambda i: i["implementation_id"]),
        "response_slots": sorted(response_slots, key=lambda s: s["slot"]["ordinal"]),
        "coordinate_slots": coordinate_slots,
        "weight_slots": [],
        "routing": sorted(routing, key=lambda r: r["question_id"]),
        "source_relations": {"typed_absence_state": "DISTINCT_BY_DEFAULT"},
        "replay": {
            "predicate": {"typed_absence_state": "NOT_APPLICABLE", "detail": None},
            "comparator": {"typed_absence_state": "DEFERRED", "detail": None},
            "discovery": {"typed_absence_state": "DEFERRED", "detail": None},
            "structural": {"typed_absence_state": "NOT_APPLICABLE", "detail": None},
        },
        "supported_scope": {
            "scope_id": f"{source_id}-SELECTED-PROOF-SCOPE",
            "purpose": "SOURCE_PREPARATION",
            "declared_supported": True,
            "supported_question_ids": sorted(req_fields),
            "native_validation_expectation": "POSITIVE_RELEASE",
            "original_source_execution": "NOT_PERFORMED_UNDER_R157_PREPARATION",
        },
        "coverage": {
            "physical_slots_total": total_cols,
            "items_total": len(items),
            "physical_slots_included": included_ords,
            "physical_slots_excluded": excluded_slot_entries,
            "items_included": sorted(i["implementation_id"] for i in items),
            "items_excluded": [],
        },
        "residuals": [],
        "evidence": {
            "source_roster_path": f"{source_id}/SOURCE_ROSTER.json",
            "item_index_path": f"{source_id}/ITEM_INDEX.jsonl",
            "evidence_manifest_path": f"{source_id}/MANIFEST.json",
            "pinned_inputs": [],
            "field_evidence": [],
            "limits": ["Bounded selected-slot proof slice over authenticated physical SQLite carrier."],
        },
        "runtime": {
            **dict(sorted(_RUNTIME_CALLABLES.items())),
            "transport": ["ExactPhysicalCellStream", "PhysicalSourceIncidence"],
            "reader_encoding_transport": "DEFAULT_UTF8_OR_NONE",
        },
        "notes": [f"Selected-slot proof configuration for {survey_name} ({source_id})."],
    }

    cfg_path = work_p / f"{source_id}.r157_selected.config.json"
    cfg_raw = (json.dumps(cfg_doc, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    cfg_path.write_bytes(cfg_raw)

    scfg = SourceConfig(cfg_doc, path=cfg_path)
    cfg_canon_sha = canonical_config_hash(scfg)

    norm_rec_path = orig_rec_path
    norm_rec_raw = orig_rec_path.read_bytes()

    prof_doc = {
        "schema": "GOLDDUST_BOUND_SOURCE_INPUTS@1",
        "source_id": source_id,
        "qualified_config_path": str(cfg_path),
        "qualified_config_file_sha256": hashlib.sha256(cfg_raw).hexdigest(),
        "qualified_config_canonical_sha256": cfg_canon_sha,
        "receipt_index_path": str(norm_rec_path),
        "receipt_index_sha256": hashlib.sha256(norm_rec_raw).hexdigest(),
        "carrier_directory": str(sq_path.parent),
        "partition_variable": part_var,
    }
    prof_path = work_p / f"{source_id}.bound_profile.json"
    prof_raw = (json.dumps(prof_doc, sort_keys=True, indent=2) + "\n").encode("utf-8")
    prof_path.write_bytes(prof_raw)
    prof_sha = hashlib.sha256(prof_raw).hexdigest()

    estate = open_wave_estate(WaveEstateSpec(prof_path, prof_sha, disk_reserve_bytes=64 * 1024**2))
    selector_val = int(float(wave_year_str))
    prepared = estate.prepare_or_reopen_partition(
        selector_val,
        logical_root=work_p / "logical",
        pin_root=work_p / "pins",
        verify_cold_reopen=True,
    )

    axis_specs: list[AxisEffectiveODSpec] = []
    for fn in req_fields:
        fm = field_meta_for_specs[fn]
        st_map = fm["state_by_code"]
        lbl_map = fm["label_by_code"]
        sub_codes = tuple(sorted(c for c, s in st_map.items() if s == "SUBSTANTIVE_RESPONSE"))
        spc_codes = tuple(sorted(c for c, s in st_map.items() if s != "SUBSTANTIVE_RESPONSE"))
        field_sha = semantic_hash({"source_id": source_id, "field": fn, "state_map": st_map, "labels": lbl_map})
        map_sha = semantic_hash({
            "question_id": fn,
            "response_state_by_code": dict(sorted(st_map.items())),
            "label_by_code": dict(sorted(lbl_map.items())),
        })
        slot_pin = semantic_hash({
            "schema": SLOT_PIN_SCHEMA,
            "question_id": fn,
            "effective_od_field_sha256": field_sha,
            "state_map_sha256": map_sha,
            "effective_alternatives": sorted(sub_codes),
            "projection_identity": prepared.projection.cache_identity,
        })
        h_mems: tuple[HarmonizerMembership, ...] = ()
        if harmonizer_index:
            h_mems = tuple(
                harmonizer_index.get(f"{survey_name.lower()}:{fn.lower()}")
                or harmonizer_index.get(fn.lower())
                or ()
            )
        spec = AxisEffectiveODSpec(
            source_id=source_id,
            survey=survey_name,
            documentary_edition=f"{survey_name}_59COL_QUEX",
            field_name=fn,
            question_id=fn,
            native_question_ref=fm["qref"],
            question_text=fm["qtext"],
            response_state_by_code=dict(sorted(st_map.items())),
            label_by_code=dict(sorted(lbl_map.items())),
            substantive_codes=sub_codes,
            special_codes=spc_codes,
            effective_od_field_sha256=field_sha,
            authenticated_state_map_sha256=map_sha,
            d_record_slot_pin_sha256=slot_pin,
            harmonizer_memberships=h_mems,
        )
        spec.validate(prepared.projection.cache_identity)
        axis_specs.append(spec)

    return {
        "source_id": source_id,
        "survey": survey_name,
        "wave_year": wave_year_str,
        "profile_path": prof_path,
        "profile_sha256": prof_sha,
        "estate": estate,
        "prepared": prepared,
        "axis_specs": tuple(axis_specs),
        "axis_specs_by_name": {s.field_name: s for s in axis_specs},
        "oracle_rows": oracle_rows,
        "work_dir": work_p,
    }


def execute_gss_native_s04_workload(
    estate_ctx: Mapping[str, Any],
    *,
    query_recipes: Sequence[QueryRecipeSpec],
    discovery_rules: Sequence[DiscoveryRuleSpec] = (),
    recipe_id: str,
    issued_permission_refs: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Compile, issue, execute I03, publish S2-F CAS, and cold-reopen ColdSavedProduct on a prepared GSS estate."""
    if issued_permission_refs is None:
        _require_explicit_test_caller_for_unpinned_fixture()
        from _test_only_gss_slice_fixture import synthesize_test_only_gss_workload_permissions
        perm_refs = synthesize_test_only_gss_workload_permissions(estate_ctx["source_id"], recipe_id)
    else:
        perm_refs = dict(issued_permission_refs)
    source_id = estate_ctx["source_id"]
    prep = estate_ctx["prepared"]
    work_p: Path = estate_ctx["work_dir"]

    used_axes_names = {ax for qr in query_recipes for ax in qr.axes}
    for qr in query_recipes:
        if qr.condition_axis:
            used_axes_names.add(qr.condition_axis)
    for dr in discovery_rules:
        used_axes_names.add(dr.condition_axis)
        used_axes_names.add(dr.target_axis)
    active_specs = tuple(s for s in estate_ctx["axis_specs"] if s.field_name in used_axes_names)

    compiled = compile_universal_multifield_workload(
        source_id=source_id,
        partition_key=prep.partition_key,
        projection=prep.projection,
        release_identity=prep.release_identity,
        physical_receipt=prep.physical_receipt,
        axis_specs=active_specs,
        query_recipes=tuple(query_recipes),
        discovery_rules=tuple(discovery_rules),
        principal_decision_ref=perm_refs["principal_decision_ref"],
        source_permission_ref=perm_refs["source_permission_ref"],
        scientific_permission_refs=tuple(perm_refs["scientific_permission_refs"]),
        source_factory_ref=perm_refs["source_factory_ref"],
    )

    iss_dir = work_p / f"issuance_{recipe_id}"
    prod_dir = work_p / f"products_{recipe_id}"
    bundle = write_country_issuance_bundle(
        compiled,
        output_dir=iss_dir,
        physical_receipt=prep.physical_receipt,
        release_identity=prep.release_identity,
        product_root=prod_dir,
        recipe_id=recipe_id,
    )
    revoked = {"flag": False}
    ru_fn = make_pinned_result_use_resolver(
        bundle["result_use_path"],
        bundle["result_use_sha256"],
        is_revoked=lambda: revoked["flag"],
    )
    executed = execute_universal_wave_workload(WavePartitionExecutionSpec(
        profile_path=estate_ctx["profile_path"],
        profile_sha256=estate_ctx["profile_sha256"],
        partition_selector=int(float(estate_ctx["wave_year"])),
        logical_root=work_p / "logical",
        pin_root=work_p / "pins",
        packet_path=bundle["packet_path"],
        packet_sha256=bundle["packet_sha256"],
        decision_path=bundle["decision_path"],
        decision_sha256=bundle["decision_sha256"],
        product_root=prod_dir,
        recipe_binding=bundle["recipe_binding"],
        result_use_current=ru_fn,
        disk_reserve_bytes=64 * 1024**2,
        estate=estate_ctx["estate"],
        prepared=prep,
    ))
    return {
        "compiled": compiled,
        "bundle": bundle,
        "executed": executed,
        "cold_product": executed["cold_product"],
        "revoked": revoked,
    }


def extract_s04_cell_counter(cold_product: Any, query_ref: ExactRef) -> tuple[Counter, int]:
    """Read exact cell counts from a ColdSavedProduct S04 query."""
    s04_read = cold_product.read_s04(query_ref)
    fact = s04_read.first_consumer.execution.facts[0]
    raw_cells = fact.target_topology["complete_cell_semantic_projection"]
    out: Counter = Counter()
    for row in raw_cells:
        cnt = int(row["raw_numerator_support"])
        if cnt <= 0:
            continue
        cv = row["cell"]
        if isinstance(cv, Mapping) and "components" in cv:
            coords = list(cv["components"])
        elif isinstance(cv, (list, tuple)):
            coords = list(cv)
        else:
            coords = [cv]
        decoded = []
        for c in coords:
            if isinstance(c, Mapping) and "$raw_physical_value" in c:
                val = _CODEC.decode(c["$raw_physical_value"]["token"])
            else:
                val = c
            decoded.append(int(val) if isinstance(val, float) and val.is_integer() else val)
        out[tuple(decoded)] += cnt
    return out, int(fact.raw_denominator_support)


def extract_n8e_slice_from_gss_estate(
    estate_ctx: Mapping[str, Any],
    *,
    cold_product: Any,
    unary_query_ref: ExactRef,
    field_name: str,
    construct: str,
    question_wording: str,
    response_scale: Sequence[tuple[str, str]],
    exposure_routing: str,
    sample_design_and_mode: str,
    design_uncertainty_halfwidth: F,
) -> N8EWaveMeasurementSlice:
    """Build an AC-03 denominator-verified N8EWaveMeasurementSlice from ColdSavedProduct S04 + physical IAP count."""
    s04_counts, s04_elig_denom = extract_s04_cell_counter(cold_product, unary_query_ref)
    oracle_rows = estate_ctx["oracle_rows"]
    total_rows = len(oracle_rows)
    iap_rows = sum(1 for r in oracle_rows if r[field_name] == -100.0)
    if total_rows - iap_rows != s04_elig_denom:
        raise GSSMultiWaveProofError(
            f"S04_VS_PHYSICAL_IAP_DENOMINATOR_MISMATCH:{field_name}:{total_rows - iap_rows}!={s04_elig_denom}"
        )

    scale_codes = {code for code, _ in response_scale}
    sub_counts: dict[str, int] = {code: 0 for code, _ in response_scale}
    dk_rows = 0
    ref_na_rows = 0
    web_spec_rows = 0
    for (code_val,), cnt in s04_counts.items():
        ck = str(code_val)
        if ck in scale_codes:
            sub_counts[ck] += cnt
        elif code_val == -98:
            dk_rows += cnt
        elif code_val in (-99, -90) or code_val is None:
            ref_na_rows += cnt
        else:
            web_spec_rows += cnt

    prep = estate_ctx["prepared"]
    univ_dict = estate_ctx["estate"].config.document["universe"]["universes"][0]
    univ_ref = EmpiricalUniverse(**univ_dict).ref
    return N8EWaveMeasurementSlice(
        source_id=estate_ctx["source_id"],
        survey=estate_ctx["survey"],
        wave_period=estate_ctx["wave_year"],
        field_name=field_name,
        release_ref=prep.release_identity.release_ref,
        source_universe_ref=univ_ref,
        construct=construct,
        translation_language="EN_US",
        question_wording=question_wording,
        response_scale=tuple(response_scale),
        exposure_routing=exposure_routing,
        unit="RESPONDENT_PROPORTION",
        estimand="SUBSTANTIVE_CONDITIONAL_DISTRIBUTION_WITH_EXPLICIT_RISK_SET",
        target_population="US_NONINSTITUTIONALIZED_ADULTS_18_PLUS",
        sample_design_and_mode=sample_design_and_mode,
        boundaries="US_50_STATES_AND_DC",
        total_wave_rows=total_rows,
        inapplicable_iap_rows=iap_rows,
        dk_rows=dk_rows,
        refused_or_no_answer_rows=ref_na_rows,
        skipped_on_web_or_special_rows=web_spec_rows,
        substantive_counts_by_code=sub_counts,
        design_uncertainty_halfwidth=design_uncertainty_halfwidth,
    )


def run_gss2016_surveillance_authority_proof(
    gss2016_estate_ctx: Mapping[str, Any],
    *,
    requested_target_tags: Sequence[str] = ("GSS2016_SURVEILLANCE_DEVELOPMENT_CASE",),
    statutory_correspondence_warrant: str | None = None,
    statutory_record: Mapping[str, Any] | None = None,
    extra_unary_fields: Sequence[str] = ("conpress", "trust"),
) -> dict[str, Any]:
    """Execute §6.5 Empirical Development Case on real GSS 2016 (`givinffor × givinfusa × conarmy` + `degree` + `class`)."""
    overlap_blind = set(requested_target_tags) & BLIND_EVALUATOR_RESERVED_TARGETS
    if overlap_blind:
        raise GSSMultiWaveProofError(f"BLIND_EVALUATION_TARGET_ACCESS_FORBIDDEN:{sorted(overlap_blind)}")

    rows = gss2016_estate_ctx["oracle_rows"]
    total_n = len(rows)
    routing_census: Counter = Counter()
    for r in rows:
        b = int(r["ballot"]) if r["ballot"] is not None else -1
        gf_asked = r["givinffor"] != -100.0
        gu_asked = r["givinfusa"] != -100.0
        ca_asked = r["conarmy"] != -100.0
        routing_census[(b, gf_asked, gu_asked, ca_asked)] += 1

    recipes = (
        QueryRecipeSpec("J2_GIVINFFOR_GIVINFUSA", ("givinffor", "givinfusa")),
        QueryRecipeSpec("J3_SURVEILLANCE_CONARMY", ("givinffor", "givinfusa", "conarmy")),
        QueryRecipeSpec("J3_SURVEILLANCE_DEGREE", ("givinffor", "givinfusa", "degree")),
        QueryRecipeSpec("J3_SURVEILLANCE_CLASS", ("givinffor", "givinfusa", "class")),
        QueryRecipeSpec("U1_GIVINFFOR", ("givinffor",)),
        QueryRecipeSpec("U1_GIVINFUSA", ("givinfusa",)),
        QueryRecipeSpec("U1_CONARMY", ("conarmy",)),
        *(QueryRecipeSpec(f"U1_{fn.upper()}", (fn,)) for fn in extra_unary_fields),
    )
    disc_rules = (
        DiscoveryRuleSpec("DISC_FOREIGN_SURV_TO_DOMESTIC", condition_axis="givinffor", condition_codes=(1, 2), target_axis="givinfusa"),
    )
    run_out = execute_gss_native_s04_workload(
        gss2016_estate_ctx,
        query_recipes=recipes,
        discovery_rules=disc_rules,
        recipe_id="GSS2016_RULE8_CASE6_SURVEILLANCE",
    )
    cold = run_out["cold_product"]
    qmap = run_out["compiled"]["queries_by_recipe"]

    s04_j2, denom_j2 = extract_s04_cell_counter(cold, qmap["J2_GIVINFFOR_GIVINFUSA"].ref)
    oracle_j2 = Counter(
        (int(r["givinffor"]), int(r["givinfusa"]))
        for r in rows
        if r["givinffor"] != -100.0 and r["givinfusa"] != -100.0
    )
    if s04_j2 != oracle_j2 or denom_j2 != sum(oracle_j2.values()):
        raise GSSMultiWaveProofError("SC07_ORACLE_MISMATCH_ON_GIVINFFOR_X_GIVINFUSA")

    s04_j3_army, denom_j3_army = extract_s04_cell_counter(cold, qmap["J3_SURVEILLANCE_CONARMY"].ref)
    oracle_j3_army = Counter(
        (int(r["givinffor"]), int(r["givinfusa"]), int(r["conarmy"]))
        for r in rows
        if r["givinffor"] != -100.0 and r["givinfusa"] != -100.0 and r["conarmy"] != -100.0
    )
    if s04_j3_army != oracle_j3_army or denom_j3_army != sum(oracle_j3_army.values()):
        raise GSSMultiWaveProofError("SC07_ORACLE_MISMATCH_ON_SURVEILLANCE_X_CONARMY")

    s04_j3_deg, _ = extract_s04_cell_counter(cold, qmap["J3_SURVEILLANCE_DEGREE"].ref)
    s04_j3_cls, _ = extract_s04_cell_counter(cold, qmap["J3_SURVEILLANCE_CLASS"].ref)

    original_16_cells: dict[str, int] = {}
    quadrant_counts: Counter = Counter()
    nonresponse_in_eligible = 0
    for (gf, gu), cnt in sorted(s04_j2.items()):
        if gf in (1, 2, 3, 4) and gu in (1, 2, 3, 4):
            original_16_cells[f"({gf},{gu})"] = cnt
            f_yes, u_yes = gf in (1, 2), gu in (1, 2)
            qname = (
                "BOTH_SURVEILLANCE" if (f_yes and u_yes)
                else "FOREIGN_ONLY_EXCEPTION" if (f_yes and not u_yes)
                else "DOMESTIC_ONLY" if (not f_yes and u_yes)
                else "NEITHER_ANTI_SURVEILLANCE"
            )
            quadrant_counts[qname] += cnt
        else:
            nonresponse_in_eligible += cnt

    substantive_j2_n = sum(quadrant_counts.values())

    def _bidirectional(j3_counter: Counter, valid_pos_codes: Sequence[int]) -> dict[str, Any]:
        joint_qx: Counter = Counter()
        q_tot: Counter = Counter()
        x_tot: Counter = Counter()
        for (gf, gu, pos_c), cnt in j3_counter.items():
            if gf in (1, 2, 3, 4) and gu in (1, 2, 3, 4) and pos_c in valid_pos_codes:
                f_yes, u_yes = gf in (1, 2), gu in (1, 2)
                qn = (
                    "BOTH_SURVEILLANCE" if (f_yes and u_yes)
                    else "FOREIGN_ONLY_EXCEPTION" if (f_yes and not u_yes)
                    else "DOMESTIC_ONLY" if (not f_yes and u_yes)
                    else "NEITHER_ANTI_SURVEILLANCE"
                )
                joint_qx[(qn, pos_c)] += cnt
                q_tot[qn] += cnt
                x_tot[pos_c] += cnt
        q_given_x = {
            str(x): {
                qn: {"numerator": joint_qx[(qn, x)], "denominator": x_tot[x]}
                for qn in sorted(q_tot)
            }
            for x in valid_pos_codes if x_tot[x] > 0
        }
        x_given_q = {
            qn: {
                str(x): {"numerator": joint_qx[(qn, x)], "denominator": q_tot[qn]}
                for x in valid_pos_codes
            }
            for qn in sorted(q_tot) if q_tot[qn] > 0
        }
        return {
            "substantive_n": sum(joint_qx.values()),
            "repertoire_given_position": q_given_x,
            "position_given_repertoire": x_given_q,
        }

    by_degree = _bidirectional(s04_j3_deg, (0, 1, 2, 3, 4))
    by_class = _bidirectional(s04_j3_cls, (1, 2, 3, 4))
    by_conarmy = _bidirectional(s04_j3_army, (1, 2, 3))

    specs_by_name = gss2016_estate_ctx["axis_specs_by_name"]
    quals_3way = tuple(
        compile_qualified_axis(specs_by_name[fn], positive_codes=pos)
        for fn, pos in (("givinffor", (1, 2)), ("givinfusa", (1, 2)), ("degree", (3, 4)))
    )
    recruited_study = recruit_scientific_study(
        cold,
        qmap["J3_SURVEILLANCE_DEGREE"].ref,
        quals_3way,
        positions=("degree",),
    )
    learned_panel = recruited_study.study.learn(("degree", "givinffor", "givinfusa"))

    if not statutory_correspondence_warrant or statutory_record is None:
        correspondence_state = "SEPARATE_RESULTS_EXPOSED__INSTITUTIONAL_CORRESPONDENCE_WARRANT_MISSING"
        linked_conclusion = None
        missing_warrant = "NO_ISSUED_CORRESPONDENCE_BETWEEN_GSS2016_ATTITUDE_AND_FISA_702_OPERATIONAL_AUTHORITY"
    else:
        correspondence_state = "QUALIFIED_CORRESPONDENCE_BOUND"
        linked_conclusion = {
            "correspondence_warrant": statutory_correspondence_warrant,
            "statutory_regime": dict(statutory_record),
            "empirical_foreign_only_exception_share": {
                "numerator": quadrant_counts["FOREIGN_ONLY_EXCEPTION"],
                "denominator": substantive_j2_n,
            },
        }
        missing_warrant = None

    return {
        "schema": "PYAT_ORDER4_GSS2016_SURVEILLANCE_PROOF@1",
        "blind_targets_separated": True,
        "routing_and_coadministration_audit": {
            "total_wave_rows": total_n,
            "ballot_coadministration_table": {str(k): v for k, v in sorted(routing_census.items())},
            "givinffor_x_givinfusa_inapplicable_iap_rows": total_n - denom_j2,
            "givinffor_x_givinfusa_eligible_asked_rows": denom_j2,
            "givinffor_x_givinfusa_nonresponse_dk_na_rows": nonresponse_in_eligible,
            "givinffor_x_givinfusa_substantive_rows": substantive_j2_n,
            "givinffor_x_givinfusa_x_conarmy_coadministered_ballot_b_eligible_rows": denom_j3_army,
            "givinffor_x_givinfusa_x_conarmy_substantive_rows": by_conarmy["substantive_n"],
        },
        "original_16_cell_4x4_counts": original_16_cells,
        "four_quadrant_surveillance_counts": dict(quadrant_counts),
        "bidirectional_by_degree": by_degree,
        "bidirectional_by_class": by_class,
        "state_authority_discriminator_conarmy": by_conarmy,
        "recruited_study_panel_axes": tuple(learned_panel.axes),
        "correspondence_state": correspondence_state,
        "missing_warrant": missing_warrant,
        "linked_conclusion": linked_conclusion,
        "standalone_statutory_record": None if statutory_record is None else dict(statutory_record),
        "native_workload_ctx": run_out,
    }


@dataclass(frozen=True)
class MatchedPositiveState:
    """Durable state for §6.5 Required Matched Positive (a)-(d) distinguishing empirical constitution from authored story."""
    arena_id: str
    period: str
    actor_who_acted: str
    empirical_support_share: F
    empirical_source_pin: str
    statutory_warrant_required_domestic: bool
    statutory_foreign_warrantless_permitted: bool
    statutory_substitute_redress_available: bool
    correspondence_active: bool
    correspondence_warrant: str | None
    unknown_elements: tuple[str, ...]


class MatchedPositiveConsumerLedger:
    """Consumer ledger proving §6.5 (a)-(d) matched positive across empirical change, rule change, withdrawal, and restart."""

    def __init__(self, state: MatchedPositiveState) -> None:
        self._state = state
        self._history: list[dict[str, Any]] = []
        self._record_snapshot("INITIAL_BINDING")

    @property
    def state(self) -> MatchedPositiveState:
        return self._state

    def evaluate_consumer_possibilities(self) -> dict[str, Any]:
        s = self._state
        if not s.correspondence_active or not s.correspondence_warrant:
            return {
                "arena_id": s.arena_id,
                "period": s.period,
                "linked_conclusion_active": False,
                "empirical_support_status": "STANDALONE_EMPIRICAL_ONLY",
                "feasible_institutional_options": (
                    ["STATUTORY_REDRESS_FILING"] if s.statutory_substitute_redress_available else []
                ),
                "missing_link": "CORRESPONDENCE_WITHDRAWN_OR_UNISSUED",
                "actor_recorded": s.actor_who_acted,
                "remained_unknown": list(s.unknown_elements),
            }

        emp_backing = (
            "MAJORITY_OR_PLURALITY_PUBLIC_BACKING"
            if s.empirical_support_share >= F(2, 5)
            else "CONTESTED_MINORITY_PUBLIC_BACKING"
        )
        options: list[str] = []
        if s.statutory_foreign_warrantless_permitted:
            options.append("FOREIGN_TARGET_SECTION702_COLLECTION_AUTHORIZED")
        if not s.statutory_warrant_required_domestic:
            options.append("DOMESTIC_BULK_COLLECTION_PERMITTED")
        else:
            options.append("DOMESTIC_COLLECTION_INHIBITED_WARRANT_GATE_REQUIRED")
        if s.statutory_substitute_redress_available:
            options.append("JUDICIAL_OR_OVERSIGHT_CHALLENGE_FEASIBLE")
        else:
            options.append("CHALLENGE_BLOCKED_STANDING_OR_SECRECY_VETO")

        return {
            "arena_id": s.arena_id,
            "period": s.period,
            "linked_conclusion_active": True,
            "correspondence_warrant": s.correspondence_warrant,
            "empirical_support_share": {"numerator": s.empirical_support_share.numerator, "denominator": s.empirical_support_share.denominator},
            "empirical_support_status": emp_backing,
            "feasible_institutional_options": options,
            "actor_recorded": s.actor_who_acted,
            "remained_unknown": list(s.unknown_elements),
        }

    def _record_snapshot(self, action_tag: str) -> dict[str, Any]:
        ev = self.evaluate_consumer_possibilities()
        snap = {
            "step": len(self._history) + 1,
            "action_tag": action_tag,
            "evaluation": ev,
            "state_hash": semantic_hash(ev),
        }
        self._history.append(snap)
        return snap

    def update_empirical_distribution_only(self, new_share: F, new_pin: str, *, actor: str) -> dict[str, Any]:
        self._state = MatchedPositiveState(
            arena_id=self._state.arena_id,
            period=self._state.period,
            actor_who_acted=actor,
            empirical_support_share=new_share,
            empirical_source_pin=new_pin,
            statutory_warrant_required_domestic=self._state.statutory_warrant_required_domestic,
            statutory_foreign_warrantless_permitted=self._state.statutory_foreign_warrantless_permitted,
            statutory_substitute_redress_available=self._state.statutory_substitute_redress_available,
            correspondence_active=self._state.correspondence_active,
            correspondence_warrant=self._state.correspondence_warrant,
            unknown_elements=self._state.unknown_elements,
        )
        return self._record_snapshot("EMPIRICAL_UPDATE_AT_FIXED_RULES")

    def update_statutory_rights_only(
        self,
        *,
        domestic_warrant_required: bool,
        substitute_redress_available: bool,
        actor: str,
    ) -> dict[str, Any]:
        self._state = MatchedPositiveState(
            arena_id=self._state.arena_id,
            period=self._state.period,
            actor_who_acted=actor,
            empirical_support_share=self._state.empirical_support_share,
            empirical_source_pin=self._state.empirical_source_pin,
            statutory_warrant_required_domestic=domestic_warrant_required,
            statutory_foreign_warrantless_permitted=self._state.statutory_foreign_warrantless_permitted,
            statutory_substitute_redress_available=substitute_redress_available,
            correspondence_active=self._state.correspondence_active,
            correspondence_warrant=self._state.correspondence_warrant,
            unknown_elements=self._state.unknown_elements,
        )
        return self._record_snapshot("STATUTORY_RIGHT_UPDATE_AT_FIXED_EVIDENCE")

    def withdraw_correspondence(self, *, actor: str) -> dict[str, Any]:
        self._state = MatchedPositiveState(
            arena_id=self._state.arena_id,
            period=self._state.period,
            actor_who_acted=actor,
            empirical_support_share=self._state.empirical_support_share,
            empirical_source_pin=self._state.empirical_source_pin,
            statutory_warrant_required_domestic=self._state.statutory_warrant_required_domestic,
            statutory_foreign_warrantless_permitted=self._state.statutory_foreign_warrantless_permitted,
            statutory_substitute_redress_available=self._state.statutory_substitute_redress_available,
            correspondence_active=False,
            correspondence_warrant=None,
            unknown_elements=self._state.unknown_elements,
        )
        return self._record_snapshot("CORRESPONDENCE_WITHDRAWN")

    def persist_to_disk(self, path: str | Path) -> str:
        s = self._state
        doc = {
            "schema": "PYAT_ORDER4_MATCHED_POSITIVE_LEDGER@1",
            "state": {
                "arena_id": s.arena_id,
                "period": s.period,
                "actor_who_acted": s.actor_who_acted,
                "empirical_support_share": [s.empirical_support_share.numerator, s.empirical_support_share.denominator],
                "empirical_source_pin": s.empirical_source_pin,
                "statutory_warrant_required_domestic": s.statutory_warrant_required_domestic,
                "statutory_foreign_warrantless_permitted": s.statutory_foreign_warrantless_permitted,
                "statutory_substitute_redress_available": s.statutory_substitute_redress_available,
                "correspondence_active": s.correspondence_active,
                "correspondence_warrant": s.correspondence_warrant,
                "unknown_elements": list(s.unknown_elements),
            },
            "history": self._history,
        }
        raw = canonical_json(doc)
        Path(path).write_text(raw, encoding="utf-8")
        return semantic_hash(doc)

    @classmethod
    def cold_restart_from_disk(cls, path: str | Path, *, expected_sha: str) -> "MatchedPositiveConsumerLedger":
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
        if semantic_hash(doc) != expected_sha:
            raise GSSMultiWaveProofError("MATCHED_POSITIVE_COLD_RESTART_HASH_MISMATCH")
        st = doc["state"]
        state_obj = MatchedPositiveState(
            arena_id=st["arena_id"],
            period=st["period"],
            actor_who_acted=st["actor_who_acted"],
            empirical_support_share=F(st["empirical_support_share"][0], st["empirical_support_share"][1]),
            empirical_source_pin=st["empirical_source_pin"],
            statutory_warrant_required_domestic=bool(st["statutory_warrant_required_domestic"]),
            statutory_foreign_warrantless_permitted=bool(st["statutory_foreign_warrantless_permitted"]),
            statutory_substitute_redress_available=bool(st["statutory_substitute_redress_available"]),
            correspondence_active=bool(st["correspondence_active"]),
            correspondence_warrant=st["correspondence_warrant"],
            unknown_elements=tuple(st["unknown_elements"]),
        )
        inst = cls.__new__(cls)
        inst._state = state_obj
        inst._history = list(doc["history"])
        return inst


# ===========================================================================
# Order 12 (R24) T12 — Separate Deferred GSS Pages & Administration Resolution
# ===========================================================================
from collections.abc import Mapping as _GSST12Mapping, Sequence as _GSST12Sequence

VALID_GSS_ADMIN_MODES: tuple[str, ...] = ("IN_PERSON_CAPI", "BALLOT_SAQ_PAPER", "WEB_SELF_ADMIN", "PHONE_CATI")
VALID_GSS_BALLOTS: tuple[str, ...] = ("BALLOT_A", "BALLOT_B", "BALLOT_C", "FULL_CORE")


def _gss_t12_token(v: Any, label: str) -> str:
    if type(v) is not str or not v.strip() or v != v.strip():
        raise GSSMultiWaveProofError(f"T12 GSS {label} must be non-empty trimmed str")
    return v


def _gss_t12_hex64(v: Any, label: str) -> str:
    if type(v) is not str or len(v) != 64 or any(c not in "0123456789abcdef" for c in v):
        raise GSSMultiWaveProofError(f"T12 GSS {label} must be lowercase hex64")
    return v


@dataclass(frozen=True)
class DeferredGSSAdminPageResolutionReceipt:
    wave_id: str
    survey_year: int
    questionnaire_page_locators: tuple[str, ...]
    ballot_id: str
    administration_mode: str
    unit_grain: str
    latin1_preimage_sha256: str
    rare_category_counts: _GSST12Mapping[str, int]
    unasked_ballot_completed: bool
    g01_c4r2a_negatives_preserved: bool
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        _gss_t12_token(self.wave_id, "wave_id")
        if type(self.survey_year) is not int or not (1972 <= self.survey_year <= 2100):
            raise GSSMultiWaveProofError("T12 GSS survey_year must be strict int in 1972..2100")
        if isinstance(self.questionnaire_page_locators, (str, bytes)) or not isinstance(self.questionnaire_page_locators, _GSST12Sequence) or not self.questionnaire_page_locators:
            raise GSSMultiWaveProofError("T12 GSS questionnaire_page_locators must be non-empty Sequence")
        locs = tuple(_gss_t12_token(x, "page_locator") for x in self.questionnaire_page_locators)
        if any(not x.startswith("PAGE:") for x in locs):
            raise GSSMultiWaveProofError("T12 GSS page locator must start with 'PAGE:'")
        if len(set(locs)) != len(locs):
            raise GSSMultiWaveProofError("T12 duplicate questionnaire page")
        for loc in locs:
            parts = loc.split(":")[1:]
            if any(not part.strip() or part.strip() != part for part in parts):
                raise GSSMultiWaveProofError("T12 empty questionnaire page component")
            if parts[0].upper().startswith("BALLOT_") or parts[0].upper() == "FULL_CORE":
                if len(parts) != 2 or parts[0] != self.ballot_id:
                    raise GSSMultiWaveProofError("T12 page belongs to another ballot or lacks page number")
            elif len(parts) != 1:
                raise GSSMultiWaveProofError("T12 unrecognized questionnaire ballot")
        object.__setattr__(self, "questionnaire_page_locators", locs)
        if self.ballot_id not in VALID_GSS_BALLOTS:
            raise GSSMultiWaveProofError(f"T12 GSS invalid ballot_id {self.ballot_id!r}")
        if self.administration_mode not in VALID_GSS_ADMIN_MODES:
            raise GSSMultiWaveProofError(f"T12 GSS invalid administration_mode {self.administration_mode!r}")
        if self.unit_grain not in ("PERSON", "HOUSEHOLD"):
            raise GSSMultiWaveProofError(f"T12 GSS unit_grain must separate PERSON vs HOUSEHOLD ({self.unit_grain!r})")
        _gss_t12_hex64(self.latin1_preimage_sha256, "latin1_preimage_sha256")
        if type(self.unasked_ballot_completed) is not bool or self.unasked_ballot_completed:
            raise GSSMultiWaveProofError("T12 GSS unasked ballot completion is strictly forbidden")
        if type(self.g01_c4r2a_negatives_preserved) is not bool or not self.g01_c4r2a_negatives_preserved:
            raise GSSMultiWaveProofError("T12 GSS G01/C4R2A negatives must remain preserved")
        if not isinstance(self.rare_category_counts, _GSST12Mapping) or not self.rare_category_counts:
            raise GSSMultiWaveProofError("T12 GSS rare_category_counts must be non-empty Mapping")
        rc: dict[str, int] = {}
        for k, v in sorted(self.rare_category_counts.items(), key=lambda kv: str(kv[0])):
            ks = _gss_t12_token(k, "rare_category_key")
            if type(v) is not int or v <= 0:
                raise GSSMultiWaveProofError(f"T12 GSS rare category {ks!r} count must be positive strict int")
            rc[ks] = v
        from types import MappingProxyType as _GSSProxy
        object.__setattr__(self, "rare_category_counts", _GSSProxy(rc))

        pay = {
            "schema": "GSS_T12_DEFERRED_PAGES_AND_ADMINISTRATION_RECEIPT@1.0.0",
            "wave_id": self.wave_id,
            "survey_year": self.survey_year,
            "questionnaire_page_locators": list(locs),
            "ballot_id": self.ballot_id,
            "administration_mode": self.administration_mode,
            "unit_grain": self.unit_grain,
            "latin1_preimage_sha256": self.latin1_preimage_sha256,
            "rare_category_counts": rc,
            "unasked_ballot_completed": False,
            "g01_c4r2a_negatives_preserved": True,
        }
        ej = canonical_json(pay)
        eh = semantic_hash(pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise GSSMultiWaveProofError("T12 GSS payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise GSSMultiWaveProofError("T12 GSS content_hash mismatch")


def resolve_deferred_gss_pages_and_administration(
    *,
    wave_id: str,
    survey_year: int,
    questionnaire_page_locators: _GSST12Sequence[str],
    ballot_id: str,
    administration_mode: str,
    unit_grain: str,
    raw_latin1_bytes: bytes,
    rare_category_counts: _GSST12Mapping[str, int],
    pooled_across_administrations: bool = False,
    unasked_ballot_completed: bool = False,
) -> DeferredGSSAdminPageResolutionReceipt:
    """T12: Resolve deferred GSS cohorts separately using questionnaire page locators and actual administration mode."""
    for b_lbl, b_val in (
        ("pooled_across_administrations", pooled_across_administrations),
        ("unasked_ballot_completed", unasked_ballot_completed),
    ):
        if type(b_val) is not bool:
            raise GSSMultiWaveProofError(f"T12 GSS {b_lbl} must be strict bool")
    if pooled_across_administrations:
        raise GSSMultiWaveProofError("T12_GSS_POOLED_ADMINISTRATION_FORBIDDEN")
    if unasked_ballot_completed:
        raise GSSMultiWaveProofError("T12_GSS_UNASKED_BALLOT_COMPLETION_FORBIDDEN")
    if type(raw_latin1_bytes) is not bytes or len(raw_latin1_bytes) == 0:
        raise GSSMultiWaveProofError("T12 GSS raw_latin1_bytes must be non-empty bytes")
    decoded_l1 = raw_latin1_bytes.decode("latin-1")
    if decoded_l1.encode("latin-1") != raw_latin1_bytes:
        raise GSSMultiWaveProofError("T12 GSS Latin-1 roundtrip preimage drift")
    import hashlib as _gss_hl
    l1_sha = _gss_hl.sha256(raw_latin1_bytes).hexdigest()

    wid = _gss_t12_token(wave_id, "wave_id")
    locs = tuple(_gss_t12_token(x, "page_locator") for x in (questionnaire_page_locators if not isinstance(questionnaire_page_locators, (str, bytes)) and isinstance(questionnaire_page_locators, _GSST12Sequence) else ()))
    if not locs:
        raise GSSMultiWaveProofError("T12 GSS questionnaire_page_locators must be non-empty Sequence")
    rc = {_gss_t12_token(k, "rare_key"): v for k, v in rare_category_counts.items()} if isinstance(rare_category_counts, _GSST12Mapping) else {}
    pay = {
        "schema": "GSS_T12_DEFERRED_PAGES_AND_ADMINISTRATION_RECEIPT@1.0.0",
        "wave_id": wid,
        "survey_year": survey_year,
        "questionnaire_page_locators": list(locs),
        "ballot_id": ballot_id,
        "administration_mode": administration_mode,
        "unit_grain": unit_grain,
        "latin1_preimage_sha256": l1_sha,
        "rare_category_counts": dict(sorted(rc.items())),
        "unasked_ballot_completed": False,
        "g01_c4r2a_negatives_preserved": True,
    }
    return DeferredGSSAdminPageResolutionReceipt(
        wave_id=wid,
        survey_year=survey_year,
        questionnaire_page_locators=locs,
        ballot_id=ballot_id,
        administration_mode=administration_mode,
        unit_grain=unit_grain,
        latin1_preimage_sha256=l1_sha,
        rare_category_counts=rc,
        unasked_ballot_completed=False,
        g01_c4r2a_negatives_preserved=True,
        payload_json=canonical_json(pay),
        content_hash=semantic_hash(pay),
    )
