"""RT05 conformance tests for 512 MiB compressed country-preparation ceiling and pre-RT05 <=128 MiB pin cold-reopen compatibility."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pandas as pd
import pyreadstat
import pytest

from rawlsing_next import _pre553_country_preparation as prep
from rawlsing_next.pre553_c11_integrity import TypedAbsence
from rawlsing_next.pre553_country_numeric_carrier import (
    CountryCarrierError,
    CountryReader,
    build_country,
    prepare_country_release,
)
from rawlsing_next.pre553_physical_decoder import decode_sav
from rawlsing_next.pre553_r157_projection_adapter import (
    SourceConfig,
    build_governed_c11_projection,
)
from rawlsing_next.tests.test_pyat940_s1b_support import make_config


PRE_RT05_ABI = "855509410f9b20bdcc9d0b1f621086426e1671dc6fadb996649e485d0522ad85"


def test_rt05_caps_and_abi_derivation():
    assert prep.LEGACY_MAX_COMPRESSED == 128 * 1024**2
    assert prep.MAX_COMPRESSED == 512 * 1024**2
    assert prep.MAX_EXPANDED == 1024 * 1024**2
    cur_abi = prep._abi()
    assert len(cur_abi) == 64 and cur_abi != PRE_RT05_ABI
    assert prep._abi(_override_self_sha256=prep._PRE_RT05_PREPARATION_FILE_SHA256) == PRE_RT05_ABI


def test_rt05_pin_validation_above_128mib_and_legacy_peer_integrity():
    cur_abi = prep._abi()
    large_pin = prep.CountryPreparationPin(
        artifact_sha256="a" * 64,
        artifact_bytes=165 * 1024**2,
        facade_key="fk",
        release_identity="ri",
        owner_abi=cur_abi,
        routing_proof="b" * 64,
    )
    assert prep._pin_abi_valid(large_pin) is True

    # >128 MiB artifact MUST NOT accept pre-RT05 legacy ABI
    large_legacy = replace(large_pin, owner_abi=PRE_RT05_ABI)
    assert prep._pin_abi_valid(large_legacy) is False

    # <=128 MiB artifact accepts pre-RT05 legacy ABI iff all 11 peer _OWNERS are unchanged
    small_legacy = replace(large_pin, artifact_bytes=56_983_247, owner_abi=PRE_RT05_ABI)
    assert prep._pin_abi_valid(small_legacy) is True

    # Forged ABI always refuses
    assert prep._pin_abi_valid(replace(small_legacy, owner_abi="0" * 64)) is False

    # >512 MiB always refuses at CountryPreparationPin construction
    with pytest.raises(CountryCarrierError, match="invalid pinned artifact extent"):
        prep.CountryPreparationPin(
            artifact_sha256="a" * 64,
            artifact_bytes=512 * 1024**2 + 1,
            facade_key="fk",
            release_identity="ri",
            owner_abi=cur_abi,
        )


def test_rt05_cold_reopen_accepts_pre_rt05_pin_and_stamps_new_abi(tmp_path: Path):
    tmp_path.chmod(0o700)
    vals = [0.0, 1.0, 0.0, 1.0]
    source = tmp_path / "fixture.sav"
    pyreadstat.write_sav(
        pd.DataFrame({"q101": vals, "country": [1.0] * len(vals)}),
        str(source),
        variable_value_labels={"q101": {0: "No", 1: "Yes"}},
    )
    with decode_sav(source) as incidence:
        cfg_doc = make_config(
            source_format="SAV",
            active_source_sha256=incidence.source_sha256,
            row_count=len(vals),
            keyed=True,
            values=(0.0, 1.0, None),
            original=True,
        )
        carrier_path = tmp_path / "country.sqlite"
        receipt = build_country(
            incidence,
            country_variable="country",
            country_value=1.0,
            output=carrier_path,
            require_current=lambda: True,
        )
    config = SourceConfig(cfg_doc)
    with CountryReader(carrier_path, receipt, require_current=lambda: True) as reader:
        ordinals = tuple(reader.row_ordinals())
    keys = {row: TypedAbsence("UNKNOWN", "rt05 fixture key") for row in ordinals}
    proj = build_governed_c11_projection(
        config,
        source_sha256=receipt.source_sha256,
        row_count=receipt.country_rows,
        row_native_keys=keys,
        packed_routing=True,
    )
    gz_path = tmp_path / "deferred.headers.gz"
    saved_id, new_pin = prepare_country_release(
        carrier_path,
        receipt,
        proj,
        require_source_current=lambda: True,
        require_preparation_current=lambda: True,
        preparation_path=gz_path,
        preparation_pin=None,
        omit_groups=True,
        omit_occurrences=True,
    )
    assert new_pin.owner_abi == prep._abi()

    # Reopen with new RT05 pin succeeds
    reopened_new_id, returned_new = prepare_country_release(
        carrier_path,
        receipt,
        proj,
        require_source_current=lambda: True,
        require_preparation_current=lambda: True,
        preparation_path=gz_path,
        preparation_pin=new_pin,
        omit_groups=True,
        omit_occurrences=True,
    )
    assert reopened_new_id == saved_id
    assert returned_new == new_pin

    # Reopen with pre-RT05 pin (simulating the 123 already-closed <=128 MiB partitions) ALSO succeeds with exact release parity
    legacy_pin = replace(new_pin, owner_abi=PRE_RT05_ABI)
    reopened_legacy_id, returned_legacy = prepare_country_release(
        carrier_path,
        receipt,
        proj,
        require_source_current=lambda: True,
        require_preparation_current=lambda: True,
        preparation_path=gz_path,
        preparation_pin=legacy_pin,
        omit_groups=True,
        omit_occurrences=True,
    )
    assert reopened_legacy_id == saved_id
    assert returned_legacy == legacy_pin

    # Reopen with forged ABI refuses immediately before parsing
    bad_pin = replace(new_pin, owner_abi="f" * 64)
    with pytest.raises(CountryCarrierError, match="producer binding drift"):
        prepare_country_release(
            carrier_path,
            receipt,
            proj,
            require_source_current=lambda: True,
            require_preparation_current=lambda: True,
            preparation_path=gz_path,
            preparation_pin=bad_pin,
            omit_groups=True,
            omit_occurrences=True,
        )
