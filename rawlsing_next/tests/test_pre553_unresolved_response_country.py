"""Sourcefree held/unresolved response preservation through country prepare/reopen.

The fixture writes a real SAV from generated values (no original respondent),
builds the existing compact country carrier, compiles a mapping successor with
one declared missing range and one genuinely unlabelled observed value, then
uses the incumbent country preparation and cold reopen owners.  The unlabelled
value must stay raw + INVALID_UNRESOLVED with no canonical/transform authority.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pyreadstat
import pytest

from rawlsing_next._pre553_country_preparation import _CountryPreparation
from rawlsing_next.pre553_c11_integrity import TypedAbsence
from rawlsing_next.pre553_country_numeric_carrier import (
    CountryReader,
    build_country,
    prepare_country_release,
)
from rawlsing_next.pre553_physical_decoder import (
    PhysicalCell,
    PhysicalMissingState,
    decode_sav,
)
from rawlsing_next.pre553_r157_projection_adapter import (
    SourceConfig,
    build_governed_c11_projection,
)
from rawlsing_next.pre553_source_backed_c11_facade import (
    OccurrenceRule,
    ResponseSlotRule,
    ResponseValueRule,
    SourceBackedC11FacadeError,
    _build_source_backed_c11_repository,
    raw_physical_value_witness,
    unresolved_response_state,
    unresolved_response_value_rule,
)
from rawlsing_next.pre553_source_mapping_metadata import (
    compile_source_mapping_successor,
)
from rawlsing_next.tests.test_pyat940_s1b_support import make_config


LABELS = {-5.0: "Missing", -1.0: "Don't know", 0.0: "No", 1.0: "Yes"}
# 7.0 exists in the physical source but is deliberately absent from the
# response-value map, matching a genuinely unlabelled observed WVS7 value.
SOURCE_VALUES = (7.0, 0.0, 1.0, -5.0, -1.0, None)
CONFIG_VALUES = (0.0, 1.0, -5.0, -1.0, None)


def _codebook_row() -> dict[str, str]:
    return {
        "source": "World Values Survey",
        "wave": "Wave 7",
        "var_name": "q101",
        "native_value_labels_json": json.dumps(
            {str(raw): label for raw, label in LABELS.items()}
        ),
        "native_missing_kind": "inclusive_range",
        "native_missing_values_json": json.dumps([-5.0, -1.0]),
        "native_missing_declarations_json": json.dumps({
            "raw_type": -2,
            "kind": "inclusive_range",
            "values": [-5.0, -1.0],
        }),
        "special_state_dispositions_json": json.dumps({
            "-5.0": "NATIVE_USER_MISSING",
            "-1.0": "NATIVE_USER_MISSING",
        }),
        "csv_only_labels_json": "[]",
        "native_source_issues_json": "[]",
    }


def test_unlabelled_observed_value_survives_country_prepare_and_cold_reopen(
    tmp_path: Path,
):
    source = tmp_path / "fixture.sav"
    pyreadstat.write_sav(
        pd.DataFrame({"q101": list(SOURCE_VALUES), "country": [1.0] * len(SOURCE_VALUES)}),
        str(source),
        variable_value_labels={"q101": {
            -5: "Missing", -1: "Don't know", 0: "No", 1: "Yes",
        }},
        missing_ranges={"q101": [{"lo": -5, "hi": -1}]},
    )
    with decode_sav(source) as incidence:
        parent = make_config(
            source_format="SAV",
            active_source_sha256=incidence.source_sha256,
            row_count=len(SOURCE_VALUES),
            keyed=True,
            values=CONFIG_VALUES,
            response_state_overrides={"-5.0": "MISSING", "-1.0": "DK"},
            original=True,
        )
    parent["physical_slots"][0]["value_labels"] = {
        str(raw): label for raw, label in LABELS.items()
    }
    successor = compile_source_mapping_successor(
        parent,
        [_codebook_row()],
        codebook_sha256="c" * 64,
        expected_source_id=parent["identity"]["source_id"],
        expected_source_sha256=parent["binding"]["source_sha256"],
    )
    by_raw = {
        float(value["raw_value"]): value
        for value in successor.document["response_slots"][0]["values"]
        if value["raw_value"] is not None
    }
    assert by_raw[-5.0]["missing_state"] == "FORMAT_USER_MISSING_RANGE"
    assert by_raw[-5.0]["source_missing_declaration"] == {
        "kind": "range", "lo": -5.0, "hi": -1.0,
    }
    assert by_raw[-1.0]["response_state"] == "DK"
    assert 7.0 not in by_raw

    config = SourceConfig(successor.document)
    carrier_path = tmp_path / "country.sqlite"
    with decode_sav(source) as incidence:
        receipt = build_country(
            incidence,
            country_variable="country",
            country_value=1.0,
            output=carrier_path,
            require_current=lambda: True,
        )

    def projection_for() -> object:
        with CountryReader(carrier_path, receipt, require_current=lambda: True) as reader:
            ordinals = tuple(reader.row_ordinals())
        keys = {
            row: TypedAbsence("UNKNOWN", "sourcefree country fixture key")
            for row in ordinals
        }
        return build_governed_c11_projection(
            config,
            source_sha256=receipt.source_sha256,
            row_count=receipt.country_rows,
            row_native_keys=keys,
            packed_routing=True,
            country_row_ordinals=ordinals,
        )

    projection = projection_for()
    preparation_dir = tmp_path / "private"
    preparation_dir.mkdir(mode=0o700)
    preparation_path = preparation_dir / "country.headers.gz"
    identity, pin = prepare_country_release(
        carrier_path,
        receipt,
        projection,
        require_source_current=lambda: True,
        require_preparation_current=lambda: True,
        preparation_path=preparation_path,
    )
    pinned_release = json.loads(pin.release_identity)
    assert pinned_release["release"] == identity.release_ref.as_dict()
    assert pinned_release["replay"] == identity.replay_ref.as_dict()
    assert pinned_release["source"] == identity.source_artifact_ref.as_dict()
    assert pinned_release["source_manifest"] == identity.source_release_manifest_hash
    assert pinned_release["semantic_release"] == identity.semantic_release_hash

    reopened_projection = projection_for()
    assert reopened_projection.cache_identity == projection.cache_identity
    with CountryReader(carrier_path, receipt, require_current=lambda: True) as reader:
        repo, release = _build_source_backed_c11_repository(
            reader._native_stream(reopened_projection),
            reopened_projection,
            current_authorities=reopened_projection.authority_snapshots,
            _country_preparation=_CountryPreparation(preparation_path, pin),
        )
        selectors = release.public_objects.lane.selectors
        unresolved = [
            selector for selector in selectors
            if selector.typed_state == "INVALID_UNRESOLVED"
        ]
        assert len(unresolved) == 1
        event = repo.resolve_object_exact(unresolved[0].ref)
        assert event.typed_state == "INVALID_UNRESOLVED"
        assert event.canonical_response_value_if_authorized is None
        assert event.value_transform_authority_ref is None
        assert event.raw_response_value == raw_physical_value_witness(7.0)
        assert any(selector.typed_state == "DK" for selector in selectors)


def test_unresolved_fallback_refuses_ambiguous_occurrence_topology():
    from rawlsing_next.pre553_source_backed_c11_facade import (
        PhysicalSlot,
    )
    from rawlsing_next.tests.test_pre553_source_backed_c11_facade import _fixture

    fixture = _fixture("unresolved-ambiguity")
    question = fixture["projection"].questions[0]
    slot = ResponseSlotRule(
        PhysicalSlot(1, "X"),
        question,
        (
            ResponseValueRule(
                "first", "SUBSTANTIVE_RESPONSE",
                (OccurrenceRule(
                    "0", fixture["universe"].ref,
                    {"kind": "SCALAR_SINGULAR", "index": 0},
                ),),
            ),
            ResponseValueRule(
                "second", "SUBSTANTIVE_RESPONSE",
                (OccurrenceRule(
                    "1", fixture["universe"].ref,
                    {"kind": "SCALAR_SINGULAR", "index": 1},
                ),),
            ),
        ),
    )
    cell = PhysicalCell(
        1, 1, "X", 7, PhysicalMissingState.OBSERVED_STORAGE_VALUE, None,
    )
    with pytest.raises(
        SourceBackedC11FacadeError,
        match="occurrence topology ambiguous",
    ):
        unresolved_response_value_rule(cell, slot)


def test_declared_missing_fallback_keeps_exact_physical_key_and_state():
    from rawlsing_next.pre553_source_backed_c11_facade import (
        PhysicalSlot,
        physical_value_binding_key,
    )
    from rawlsing_next.tests.test_pre553_source_backed_c11_facade import _fixture

    fixture = _fixture("unresolved-declared")
    question = fixture["projection"].questions[0]
    occurrence = OccurrenceRule(
        "0", fixture["universe"].ref, {"kind": "SCALAR_SINGULAR", "index": 0},
    )
    slot = ResponseSlotRule(
        PhysicalSlot(1, "X"),
        question,
        (ResponseValueRule("known", "SUBSTANTIVE_RESPONSE", (occurrence,)),),
    )
    declaration = {"kind": "range", "lo": -5.0, "hi": -1.0}
    cell = PhysicalCell(
        1, 1, "X", -3, PhysicalMissingState.FORMAT_USER_MISSING_RANGE,
        declaration,
    )
    assert unresolved_response_state(cell) == "MISSING"
    rule = unresolved_response_value_rule(cell, slot)
    assert rule.response_state == "MISSING"
    assert rule.canonical_value is None
    assert rule.transform_authority_ref is None
    assert rule.physical_key == physical_value_binding_key(
        -3, PhysicalMissingState.FORMAT_USER_MISSING_RANGE, declaration,
    )
