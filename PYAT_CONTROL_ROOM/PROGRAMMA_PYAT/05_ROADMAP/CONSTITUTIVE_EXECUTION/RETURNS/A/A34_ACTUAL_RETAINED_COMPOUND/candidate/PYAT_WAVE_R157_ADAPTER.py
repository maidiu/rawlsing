"""Universal 36-wave GOLDDUST R157 / C11 country adapter for PYAT-KLASSIK (PK-1).

Replaces 1-wave SRC04 R5 hardcoding with a wave-agnostic bound-profile loader,
read-only (0444) carrier roster authenticator, partition selector, on-demand or
retained C11 logical preparation/cold-reopen runner, multi-field F1-F4 + I05
investigator, S2-F CAS publisher, and cold S04 reopener across all 36 waves.

Invariants enforced:
- Zero wave, country, variable, path, or SHA hardcoding.
- Read-only physical SQLite carrier conservation (0444 mode + stat immutability).
- >= 8 GiB free-disk reserve & <= 6 GiB worker RSS guards.
- Mints no source, retention, or result-use authority on its own; requires
  caller-supplied currentness guards and independently pinned packets/records.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
from typing import Any, Callable, Mapping, Sequence

from PYAT_COUNTRY_ISSUED_PACKET import PACKET_SCHEMA, load_packet
from PYAT_OD_HARMONIZER_COMPILER import (
    AxisEffectiveODSpec,
    DiscoveryRuleSpec,
    QueryRecipeSpec,
    RESULT_USE_SCHEMA,
    compile_axis_spec_from_od,
    compile_qualified_axis,
    compile_universal_multifield_workload,
    load_harmonizer_memberships,
    parse_code_scalar,
    write_country_issuance_bundle,
)
from PYAT_R13_COUNTRY_ADAPTER import held_preparation_identity, investigate_prepared
from rawlsing_next._pre553_country_preparation import CountryPreparationPin
from rawlsing_next.pre553_country_numeric_carrier import CountryReceipt, prepare_country_release
from rawlsing_next.pre553_durable_empirical_closure import ReleaseIdentity
from rawlsing_next.pre553_empirical_objects import ExactRef
from rawlsing_next.pre553_r5_codec import R5TypedValueCodec
from rawlsing_next.pre553_saved_durable_delivery import (
    ColdSavedProduct,
    open_country_product,
    publish_executed_original_country,
)
from tools.pyat_src04_original_preparation import (
    _project_retained_country_with_keys,
    _retained_native_keys,
    authenticate_carrier_roster,
    checked_json,
    digest,
    load_bound_profile,
    verify_bound_effective_od,
)

CODEC = R5TypedValueCodec()
DEFAULT_DISK_RESERVE_BYTES = 8 * (1024 ** 3)
DEFAULT_RSS_CAP_BYTES = 6 * (1024 ** 3)


class WaveR157AdapterError(RuntimeError):
    """Fail-closed error for universal R157 wave preparation and execution."""


def _require(ok: bool, code: str) -> None:
    if not ok:
        raise WaveR157AdapterError(code)


def _rss_bytes() -> int:
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024


def _file_sig(p: Path) -> tuple[int, int, int, int]:
    st = p.stat()
    return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns)


def decode_partition_key_scalar(country_key: str) -> int | float | str:
    """Decode an R5 canonical country_key JSON token to its scalar country code."""
    try:
        tok = json.loads(country_key)
        if isinstance(tok, Mapping) and "t" in tok:
            val = CODEC.decode(dict(tok))
            if isinstance(val, float) and val.is_integer():
                return int(val)
            return val
    except Exception:
        pass
    return country_key


@dataclass(frozen=True)
class PreparedPartitionContext:
    source_id: str
    partition_variable: str
    partition_key: str
    partition_scalar: int | float | str
    partition_key_sha256: str
    carrier_path: Path
    physical_receipt: CountryReceipt
    projection: Any
    preparation_path: Path
    pin_path: Path
    pin: CountryPreparationPin
    pin_sha256: str
    prepare_receipt_path: Path
    prepare_receipt_sha256: str
    release_identity: ReleaseIdentity
    reused_existing_preparation: bool


class BoundWaveEstate:
    """Authenticated universal 36-wave GOLDDUST R157 / C11 estate handle."""

    def __init__(
        self,
        profile_path: str | Path,
        profile_sha256: str,
        *,
        disk_reserve_bytes: int = DEFAULT_DISK_RESERVE_BYTES,
        rss_cap_bytes: int = DEFAULT_RSS_CAP_BYTES,
        verify_od_binding: bool = True,
    ) -> None:
        self.profile_path = Path(profile_path).resolve()
        self.profile_sha256 = profile_sha256
        self.disk_reserve_bytes = disk_reserve_bytes
        self.rss_cap_bytes = rss_cap_bytes

        self.profile, self.config, self.pairs = load_bound_profile(self.profile_path, self.profile_sha256)
        self.source_id: str = self.config.source_id
        self.partition_variable: str = self.profile["partition_variable"]

        self._carrier_sigs: dict[Path, tuple[int, int, int, int]] = {}
        for p, _ in self.pairs:
            _require(not p.is_symlink() and (p.stat().st_mode & 0o222) == 0, f"CARRIER_NOT_READONLY_0444:{p}")
            self._carrier_sigs[p] = _file_sig(p)

        if verify_od_binding:
            verify_bound_effective_od(self.profile, self.config)

        self.carriers, _cells = authenticate_carrier_roster(
            self.config,
            self.pairs,
            partition_variable=self.partition_variable,
            source_current=self.check_source_current,
            collect_native_keys=True,
        )
        self._retained_keys = _retained_native_keys(self.config, _cells, source_current=self.check_source_current)

        self._key_by_scalar: dict[str, str] = {}
        self._key_by_sha: dict[str, str] = {}
        for ckey in self.carriers:
            csha = hashlib.sha256(ckey.encode("utf-8")).hexdigest()
            self._key_by_sha[csha] = ckey
            scalar = decode_partition_key_scalar(ckey)
            self._key_by_scalar[str(scalar)] = ckey

        self._od_cache: dict[str, Any] | None = None

    def check_source_current(self) -> bool:
        _require(_rss_bytes() <= self.rss_cap_bytes, "WORKER_RSS_CEILING_EXCEEDED")
        cdir = Path(self.profile["carrier_directory"]).resolve()
        _require(shutil.disk_usage(cdir).free >= self.disk_reserve_bytes, "FREE_DISK_RESERVE_BREACHED")
        for sq, expected_sig in self._carrier_sigs.items():
            _require((sq.stat().st_mode & 0o222) == 0 and _file_sig(sq) == expected_sig, f"PHYSICAL_CARRIER_MUTATED:{sq}")
        return True

    def check_retention_current(self, *paths: Path) -> bool:
        self.check_source_current()
        for target in paths:
            cur = target.resolve()
            while not cur.exists():
                cur = cur.parent
            _require(shutil.disk_usage(cur).free >= self.disk_reserve_bytes, "RETENTION_FREE_DISK_RESERVE_BREACHED")
        return True

    def load_effective_od(self) -> dict[str, Any]:
        if self._od_cache is None:
            _require("effective_od_path" in self.profile and "effective_od_file_sha256" in self.profile,
                     f"BOUND_PROFILE_MISSING_EFFECTIVE_OD:{self.source_id}")
            self._od_cache = checked_json(
                Path(self.profile["effective_od_path"]),
                self.profile["effective_od_file_sha256"],
            )
        return self._od_cache

    def list_partitions(self) -> list[dict[str, Any]]:
        rows = []
        for ckey, (path, rec, _) in sorted(self.carriers.items(), key=lambda kv: str(decode_partition_key_scalar(kv[0]))):
            csha = hashlib.sha256(ckey.encode("utf-8")).hexdigest()
            rows.append({
                "source_id": self.source_id,
                "partition_variable": self.partition_variable,
                "partition_key": ckey,
                "partition_scalar": decode_partition_key_scalar(ckey),
                "partition_key_sha256": csha,
                "carrier_filename": path.name,
                "physical_sha256": rec.sha256,
                "physical_bytes": rec.bytes,
                "country_rows": rec.country_rows,
            })
        return rows

    def resolve_partition_key(self, selector: str | int) -> str:
        if isinstance(selector, str) and selector in self.carriers:
            return selector
        s_str = str(selector).strip()
        if s_str in self._key_by_scalar:
            return self._key_by_scalar[s_str]
        if s_str in self._key_by_sha:
            return self._key_by_sha[s_str]
        matches = [sha for sha in self._key_by_sha if len(s_str) >= 8 and sha.startswith(s_str)]
        if len(matches) == 1:
            return self._key_by_sha[matches[0]]
        raise WaveR157AdapterError(f"UNKNOWN_PARTITION_SELECTOR:{self.source_id}:{selector!r}")

    def project_partition(self, selector: str | int) -> tuple[str, Path, CountryReceipt, Any]:
        ckey = self.resolve_partition_key(selector)
        selected = self.carriers[ckey]
        path, receipt, _ = selected
        projection = _project_retained_country_with_keys(
            self.config,
            selected,
            self._retained_keys,
            source_current=self.check_source_current,
        )
        return ckey, path, receipt, projection

    def prepare_or_reopen_partition(
        self,
        selector: str | int,
        *,
        logical_root: str | Path,
        pin_root: str | Path,
        verify_cold_reopen: bool = True,
    ) -> PreparedPartitionContext:
        """Prepare a C11 logical partition (or cold-verify & reuse if already receipted)."""
        ckey, carrier_path, receipt, projection = self.project_partition(selector)
        csha = hashlib.sha256(ckey.encode("utf-8")).hexdigest()

        out_dir = (Path(logical_root).resolve() / csha)
        p_dir = (Path(pin_root).resolve() / csha)
        _require(
            out_dir != p_dir
            and not out_dir.is_relative_to(p_dir)
            and not p_dir.is_relative_to(out_dir),
            "INDEPENDENT_LOGICAL_AND_PIN_ROOTS_REQUIRED",
        )
        out_dir.mkdir(parents=True, exist_ok=True)
        p_dir.mkdir(parents=True, exist_ok=True)
        os.chmod(out_dir, 0o700)
        os.chmod(p_dir, 0o700)

        prep_path = out_dir / f"{self.source_id}-country-{csha}.headers.gz"
        pin_path = p_dir / "pin.json"
        rec_path = out_dir / "prepare.receipt.json"

        def _ret_current() -> bool:
            return self.check_retention_current(out_dir, p_dir)

        reused = False
        if prep_path.is_file() and pin_path.is_file() and rec_path.is_file():
            pin_sha = digest(pin_path)
            rec_sha = digest(rec_path)
            pin_obj = CountryPreparationPin(**checked_json(pin_path, pin_sha))
            rec_doc = checked_json(rec_path, rec_sha)
            identity = held_preparation_identity(
                rec_doc,
                pin_obj,
                country=rec_doc["country"],
                receipt=receipt,
                pin_sha=pin_sha,
            )
            if verify_cold_reopen:
                reopened_id, reopened_pin = prepare_country_release(
                    carrier_path,
                    receipt,
                    projection,
                    require_source_current=self.check_source_current,
                    require_preparation_current=_ret_current,
                    preparation_path=prep_path,
                    preparation_pin=pin_obj,
                )
                _require(reopened_id == identity and reopened_pin == pin_obj, "COLD_REOPEN_IDENTITY_PARITY_FAILURE")
            reused = True
        else:
            _require(
                not any(x.exists() for x in (prep_path, pin_path, rec_path)),
                f"PARTIAL_UNRECEIPTED_PREPARATION_STATE:{out_dir}",
            )
            identity, pin_obj = prepare_country_release(
                carrier_path,
                receipt,
                projection,
                require_source_current=self.check_source_current,
                require_preparation_current=_ret_current,
                preparation_path=prep_path,
            )
            pin_raw = (json.dumps(asdict(pin_obj), sort_keys=True, indent=2) + "\n").encode("utf-8")
            pin_path.write_bytes(pin_raw)
            os.chmod(pin_path, 0o600)
            pin_sha = hashlib.sha256(pin_raw).hexdigest()

            prep_summary = {
                "phase": "I02_PREPARE_EXECUTED__NO_INVESTIGATION",
                "country": csha,
                "source_id": self.source_id,
                "partition_key": ckey,
                "physical_sha256": receipt.sha256,
                "physical_bytes": receipt.bytes,
                "preparation_sha256": pin_obj.artifact_sha256,
                "preparation_bytes": pin_obj.artifact_bytes,
                "pin_sha256": pin_sha,
                "pin_bytes": len(pin_raw),
                "routing_proof_present": pin_obj.routing_proof is not None,
                "release_identity": identity.as_dict(),
                "investigation_executed": False,
            }
            rec_raw = (json.dumps(prep_summary, sort_keys=True, indent=2) + "\n").encode("utf-8")
            rec_path.write_bytes(rec_raw)
            os.chmod(rec_path, 0o600)
            rec_sha = hashlib.sha256(rec_raw).hexdigest()

            if verify_cold_reopen:
                reopened_id, reopened_pin = prepare_country_release(
                    carrier_path,
                    receipt,
                    projection,
                    require_source_current=self.check_source_current,
                    require_preparation_current=_ret_current,
                    preparation_path=prep_path,
                    preparation_pin=pin_obj,
                )
                _require(reopened_id == identity and reopened_pin == pin_obj, "FRESH_COLD_REOPEN_PARITY_FAILURE")
                reopen_doc = {
                    **prep_summary,
                    "phase": "I02_REOPEN_EXECUTED__NO_INVESTIGATION",
                }
                reop_path = out_dir / "reopen.receipt.json"
                reop_path.write_bytes((json.dumps(reopen_doc, sort_keys=True, indent=2) + "\n").encode("utf-8"))
                os.chmod(reop_path, 0o600)

        return PreparedPartitionContext(
            source_id=self.source_id,
            partition_variable=self.partition_variable,
            partition_key=ckey,
            partition_scalar=decode_partition_key_scalar(ckey),
            partition_key_sha256=csha,
            carrier_path=carrier_path,
            physical_receipt=receipt,
            projection=projection,
            preparation_path=prep_path,
            pin_path=pin_path,
            pin=pin_obj,
            pin_sha256=pin_sha,
            prepare_receipt_path=rec_path,
            prepare_receipt_sha256=rec_sha,
            release_identity=identity,
            reused_existing_preparation=reused,
        )


def make_pinned_result_use_resolver(
    result_use_path: str | Path,
    expected_sha256: str,
    *,
    is_revoked: Callable[[], bool] | None = None,
) -> Callable[[Mapping[str, Any], str], bool]:
    """Build a fail-closed LOCAL_RESULT_RETAIN / LOCAL_RESULT_SERVE resolver from a pinned grant file."""
    p = Path(result_use_path).resolve()

    def _resolve(binding: Mapping[str, Any], action: str) -> bool:
        if is_revoked is not None and is_revoked():
            return False
        if not p.is_file() or p.is_symlink():
            return False
        raw = p.read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected_sha256:
            return False
        doc = json.loads(raw)
        ops = doc.get("operations") if isinstance(doc, Mapping) else None
        return (
            isinstance(doc, Mapping)
            and doc.get("schema") == RESULT_USE_SCHEMA
            and doc.get("currentness") == "CURRENT_GRANTED"
            and doc.get("export") == "DENY"
            and isinstance(ops, (list, tuple))
            and all(type(x) is str for x in ops)
            and action in ops
            and doc.get("result_store_root") == binding.get("result_store_root")
            and doc.get("recipe_binding") == (binding.get("recipe") or binding.get("recipe_binding"))
        )

    return _resolve


def execute_wave_partition_pipeline(
    estate: BoundWaveEstate,
    prepared: PreparedPartitionContext,
    *,
    packet_path: str | Path,
    packet_sha256: str,
    decision_path: str | Path,
    decision_sha256: str,
    product_root: str | Path,
    recipe_binding: Mapping[str, Any],
    result_use_current: Callable[[Mapping[str, Any], str], bool],
    host: str = "USER_LOCAL_MAC",
    purpose: str = "PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION",
) -> dict[str, Any]:
    """Execute an issued multi-field workload on any prepared R157 partition, publish S2-F, and cold reopen S04."""
    loaded_case = load_packet(
        Path(packet_path),
        packet_sha256,
        Path(decision_path),
        decision_sha256,
        projection=prepared.projection,
        physical_receipt=prepared.physical_receipt,
        release_identity=prepared.release_identity,
        host=host,
        purpose=purpose,
    )
    workload, resolver, wave = loaded_case
    _require(wave.atlas_id == estate.source_id, f"WAVE_ATLAS_MISMATCH:{wave.atlas_id}!={estate.source_id}")

    executed_results = []
    timings = []

    def _ret_current() -> bool:
        return estate.check_retention_current(prepared.preparation_path.parent, prepared.pin_path.parent, Path(product_root))

    investigate_prepared(
        prepared.carrier_path,
        prepared.physical_receipt,
        prepared.preparation_path,
        prepared.pin,
        prepared.release_identity,
        (loaded_case,),
        host=host,
        purpose=purpose,
        source_current=estate.check_source_current,
        retention_current=_ret_current,
        on_result=lambda ex, sec: (executed_results.append(ex), timings.append(sec)),
    )
    _require(len(executed_results) == 1, "EXPECTED_SINGLE_EXECUTED_WORKLOAD_RESULT")
    executed = executed_results[0]

    prod_root_path = Path(product_root).resolve()
    prod_root_path.mkdir(parents=True, exist_ok=True)

    publication = publish_executed_original_country(
        executed,
        workload,
        resolver,
        host=host,
        purpose=purpose,
        country_receipt=prepared.physical_receipt,
        root_dir=prod_root_path,
        recipe_binding=dict(recipe_binding),
        original_delivery_current=result_use_current,
    )

    reopened: ColdSavedProduct = open_country_product(
        publication.receipt.root_path,
        expected_root=publication.receipt.root_identity,
        expected_release_ref=publication.release_identity.release_ref,
        country_receipt=prepared.physical_receipt,
        workload=workload,
        resolver=resolver,
        host=host,
        purpose=purpose,
        allow_partial=False,
        original_delivery_current=result_use_current,
        recipe_binding=dict(recipe_binding),
    )
    _require(reopened.complete and reopened._record.scope == "ORIGINAL_SOURCE_GRANTED", "REOPENED_PRODUCT_INCOMPLETE_OR_WRONG_SCOPE")

    return {
        "source_id": estate.source_id,
        "partition_key": prepared.partition_key,
        "partition_scalar": prepared.partition_scalar,
        "executed": executed,
        "execution_seconds": timings[0],
        "workload": workload,
        "resolver": resolver,
        "publication": publication,
        "closure_path": str(publication.receipt.root_path),
        "root_identity": publication.receipt.root_identity,
        "release_ref": publication.release_identity.release_ref,
        "cold_product": reopened,
    }
