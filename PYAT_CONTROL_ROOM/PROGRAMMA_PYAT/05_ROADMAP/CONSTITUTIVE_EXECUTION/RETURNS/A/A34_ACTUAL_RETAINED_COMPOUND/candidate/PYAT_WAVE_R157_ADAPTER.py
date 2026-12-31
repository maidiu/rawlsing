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
    import sys
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * (1 if sys.platform == "darwin" else 1024)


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


def execute_multi_packet_wave_partition_pipeline(
    estate: BoundWaveEstate,
    prepared: PreparedPartitionContext,
    *,
    packets: tuple[dict[str, Any], ...],
    host: str = "USER_LOCAL_MAC",
    purpose: str = "PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION",
    allow_test_only: bool = False,
) -> dict[str, Any]:
    """Reuse ONE prepared country session across multiple compatible issued packets on one R157 partition (T15)."""
    _require(type(allow_test_only) is bool, "T15_ALLOW_TEST_ONLY_EXACT_BOOL_REQUIRED")
    _require(not allow_test_only, "T15_WAVE_PIPELINE_REFUSES_ALLOW_TEST_ONLY_IN_PRODUCTION")
    _require(isinstance(packets, (tuple, list)) and len(packets) >= 1, "T15_NONEMPTY_PACKETS_REQUIRED")
    req_keys = {
        "packet_path",
        "packet_sha256",
        "decision_path",
        "decision_sha256",
        "product_root",
        "result_use_current",
        "recipe_binding",
    }
    for item in packets:
        _require(isinstance(item, Mapping) and req_keys.issubset(item.keys()), "T15_PACKET_MAPPING_KEYS_REQUIRED")
        _require(callable(item["result_use_current"]), "T15_CALLABLE_RESULT_USE_CURRENT_REQUIRED")
        _require(isinstance(item["recipe_binding"], Mapping), "T15_MAPPING_RECIPE_BINDING_REQUIRED")
        raw_pr = Path(item["product_root"])
        _require(not raw_pr.is_symlink(), "T15_SYMLINKED_PRODUCT_ROOT_REFUSED")
        for anc in raw_pr.parents:
            if anc.exists() and anc.is_symlink():
                raise WaveR157AdapterError("T15_SYMLINKED_PRODUCT_ROOT_ANCESTOR_REFUSED")
    _require(type(estate) is BoundWaveEstate and type(prepared) is PreparedPartitionContext, "T15_EXACT_ESTATE_AND_PREPARED_CONTEXT_REQUIRED")

    loaded_cases = []
    meta_specs = []
    for item in packets:
        _require(isinstance(item, Mapping), "T15_PACKET_MAPPING_REQUIRED")
        lc = load_packet(
            Path(item["packet_path"]),
            str(item["packet_sha256"]),
            Path(item["decision_path"]),
            str(item["decision_sha256"]),
            projection=prepared.projection,
            physical_receipt=prepared.physical_receipt,
            release_identity=prepared.release_identity,
            host=host,
            purpose=purpose,
        )
        workload, resolver, wave = lc
        _require(wave.atlas_id == estate.source_id, f"WAVE_ATLAS_MISMATCH:{wave.atlas_id}!={estate.source_id}")
        loaded_cases.append(lc)
        meta_specs.append(item)

    executed_results = []
    timings = []
    prod_roots = [Path(item["product_root"]).resolve() for item in meta_specs]
    for pr in prod_roots:
        pr.mkdir(parents=True, exist_ok=True)

    def _ret_current() -> bool:
        return all(
            estate.check_retention_current(prepared.preparation_path.parent, prepared.pin_path.parent, pr)
            for pr in prod_roots
        )

    investigate_prepared(
        prepared.carrier_path,
        prepared.physical_receipt,
        prepared.preparation_path,
        prepared.pin,
        prepared.release_identity,
        tuple(loaded_cases),
        host=host,
        purpose=purpose,
        source_current=estate.check_source_current,
        retention_current=_ret_current,
        on_result=lambda ex, sec: (executed_results.append(ex), timings.append(sec)),
    )
    _require(len(executed_results) == len(loaded_cases), "T15_MULTI_PACKET_EXECUTION_COUNT_MISMATCH")

    closures = []
    for idx, ((workload, resolver, _), ex, sec, item, pr) in enumerate(
        zip(loaded_cases, executed_results, timings, meta_specs, prod_roots)
    ):
        ru_fn = item["result_use_current"]
        rec_bind = dict(item["recipe_binding"])
        pub = publish_executed_original_country(
            ex,
            workload,
            resolver,
            host=host,
            purpose=purpose,
            country_receipt=prepared.physical_receipt,
            root_dir=pr,
            recipe_binding=rec_bind,
            original_delivery_current=ru_fn,
        )
        reopened = open_country_product(
            pub.receipt.root_path,
            expected_root=pub.receipt.root_identity,
            expected_release_ref=pub.release_identity.release_ref,
            country_receipt=prepared.physical_receipt,
            workload=workload,
            resolver=resolver,
            host=host,
            purpose=purpose,
            allow_partial=False,
            original_delivery_current=ru_fn,
            recipe_binding=rec_bind,
        )
        _require(reopened.complete and reopened._record.scope == "ORIGINAL_SOURCE_GRANTED", f"T15_REOPEN_FAILED:{idx}")
        closures.append({
            "index": idx,
            "executed": ex,
            "execution_seconds": sec,
            "publication": pub,
            "closure_path": str(pub.receipt.root_path),
            "root_identity": pub.receipt.root_identity,
            "release_ref": pub.release_identity.release_ref,
            "cold_product": reopened,
        })

    return {
        "source_id": estate.source_id,
        "partition_key": prepared.partition_key,
        "partition_scalar": prepared.partition_scalar,
        "packet_count": len(closures),
        "shared_country_sessions_constructed": 1,
        "closures": tuple(closures),
    }


# ===========================================================================
# Order 12 (R24) T12 — Ordered Deferred & Frozen Cohort Resolution (EVS -> LiTS -> South Asia + FIABC)
# ===========================================================================
from collections.abc import Mapping as _T12Mapping, Sequence as _T12Sequence
import hashlib as _t12_hashlib
import json as _t12_json
from types import MappingProxyType as _T12Proxy

T12_ORDERED_RECOVERY_FAMILIES: tuple[str, ...] = ("EVS", "LITS", "SOUTH_ASIA", "FIABC")
T12_FAMILY_WAVES: _T12Mapping[str, tuple[str, ...]] = _T12Proxy({
    "EVS": ("SRC18", "SRC19", "SRC20"),
    "LITS": ("SRC14", "SRC15"),
    "SOUTH_ASIA": ("SRC11", "SRC12", "SRC13"),
    "FIABC": ("SRC27", "SRC28", "SRC29", "SRC30", "SRC31", "SRC32"),
})
T12_ALL_14_DEFERRED_WAVES: frozenset[str] = frozenset(
    w for grp in T12_FAMILY_WAVES.values() for w in grp
)
T12_REQUIRED_T05_T11_STAGE_KEYS: tuple[str, ...] = ("T05", "T06", "T07", "T08", "T09", "T10", "T11")


def _t12_token(v: Any, label: str) -> str:
    if type(v) is not str or not v.strip() or v != v.strip():
        raise WaveR157AdapterError(f"T12 {label} must be non-empty trimmed str")
    return v


def _t12_hex64(v: Any, label: str) -> str:
    if type(v) is not str or len(v) != 64 or any(c not in "0123456789abcdef" for c in v):
        raise WaveR157AdapterError(f"T12 {label} must be lowercase hex64")
    return v


def _t12_sha(obj: Any) -> str:
    return _t12_hashlib.sha256(
        _t12_json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    ).hexdigest()


@dataclass(frozen=True)
class DeferredCohortRecoveryStepReceipt:
    wave_id: str
    cohort_family: str
    disposition: str
    wave_clock: int | None
    release_decision_digest: str | None
    t05_t11_stage_digests: _T12Mapping[str, str]
    encoding_verified: str
    unit_grain: str
    rare_categorical_preserved: bool
    fiabc_preimage_digest: str | None
    g01_c4r2a_negatives_preserved: bool
    family_order_reviewed: bool = False
    authority_issuer: str | None = None

    def __post_init__(self) -> None:
        wid = _t12_token(self.wave_id, "wave_id")
        cf = _t12_token(self.cohort_family, "cohort_family")
        if cf not in T12_FAMILY_WAVES or wid not in T12_FAMILY_WAVES[cf]:
            raise WaveR157AdapterError(f"T12 wave {wid} does not belong to cohort_family {cf}")
        if self.disposition not in ("RECOVERED_SCOPED", "DEFERRED_EXPLICIT", "UNAVAILABLE_EXPLICIT"):
            raise WaveR157AdapterError(f"T12 invalid disposition {self.disposition!r}")
        if self.encoding_verified not in ("UTF8_EXACT", "LATIN1_PREIMAGE_CONSERVED"):
            raise WaveR157AdapterError(f"T12 invalid encoding_verified {self.encoding_verified!r}")
        if self.unit_grain not in ("PERSON", "HOUSEHOLD", "SEPARATED_HOUSEHOLD_AND_PERSON"):
            raise WaveR157AdapterError(f"T12 invalid unit_grain {self.unit_grain!r}")
        if type(self.rare_categorical_preserved) is not bool or not self.rare_categorical_preserved:
            raise WaveR157AdapterError("T12 rare_categorical_preserved must be True")
        if type(self.g01_c4r2a_negatives_preserved) is not bool or not self.g01_c4r2a_negatives_preserved:
            raise WaveR157AdapterError("T12 G01 and C4R2A negatives must remain preserved")
        if not isinstance(self.t05_t11_stage_digests, _T12Mapping):
            raise WaveR157AdapterError("T12 t05_t11_stage_digests must be Mapping")
        stg_d = {_t12_token(k, "stage_key"): _t12_hex64(v, f"{wid}.{k}") for k, v in self.t05_t11_stage_digests.items()}
        object.__setattr__(self, "t05_t11_stage_digests", _T12Proxy(stg_d))

        if type(self.family_order_reviewed) is not bool:
            raise WaveR157AdapterError("T12 family review flag must be strict bool")
        if self.authority_issuer is not None:
            issuer = _t12_token(self.authority_issuer, "authority_issuer")
            normalized = "_".join(issuer.casefold().replace("-", " ").replace("_", " ").split())
            if normalized in {"synthetic", "synthetic_authority", "self", "test_only"}:
                raise WaveR157AdapterError("T12_SYNTHETIC_AUTHORITY_FORBIDDEN")
        if cf != "FIABC" and self.fiabc_preimage_digest is not None:
            raise WaveR157AdapterError("T12 unexpected FIABC preimage on a different family")
        if not set(stg_d) <= set(T12_REQUIRED_T05_T11_STAGE_KEYS) or len(set(stg_d.values())) != len(stg_d):
            raise WaveR157AdapterError("T12 duplicate or unknown stage receipts")
        if self.release_decision_digest in stg_d.values():
            raise WaveR157AdapterError("T12 release and stage evidence must be independent")
        if self.disposition == "RECOVERED_SCOPED":
            if type(self.wave_clock) is not int or self.wave_clock < 1900:
                raise WaveR157AdapterError(f"T12 recovered wave {wid} requires strict int wave_clock >= 1900")
            if self.release_decision_digest is None:
                raise WaveR157AdapterError(f"T12 recovered wave {wid} requires responsible release_decision_digest")
            _t12_hex64(self.release_decision_digest, f"{wid}.release_decision_digest")
            if set(stg_d.keys()) != set(T12_REQUIRED_T05_T11_STAGE_KEYS):
                raise WaveR157AdapterError(f"T12 recovered wave {wid} must repeat T05..T11 with own receipts")
            if cf == "FIABC":
                if self.fiabc_preimage_digest is None:
                    raise WaveR157AdapterError(f"T12 recovered FIABC wave {wid} requires fiabc_preimage_digest")
                _t12_hex64(self.fiabc_preimage_digest, f"{wid}.fiabc_preimage_digest")
        else:
            if self.wave_clock is not None and type(self.wave_clock) is not int:
                raise WaveR157AdapterError("T12 wave_clock must be strict int or None")
            if self.release_decision_digest is not None:
                _t12_hex64(self.release_decision_digest, f"{wid}.release_decision_digest")
            if self.fiabc_preimage_digest is not None:
                _t12_hex64(self.fiabc_preimage_digest, f"{wid}.fiabc_preimage_digest")


@dataclass(frozen=True)
class DeferredCohortResolutionLedger:
    denominator_35_preserved: int
    deferred_14_accounted: int
    recovery_order_enforced: tuple[str, ...]
    recovered_waves: tuple[str, ...]
    explicit_deferred_or_unavailable_waves: tuple[str, ...]
    steps: tuple[DeferredCohortRecoveryStepReceipt, ...]
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.denominator_35_preserved) is not int or self.denominator_35_preserved != 35:
            raise WaveR157AdapterError("T12 original 35-cohort denominator cannot be unilaterally reduced")
        if type(self.deferred_14_accounted) is not int or self.deferred_14_accounted != 14:
            raise WaveR157AdapterError("T12 all 14 deferred cohorts must remain explicitly accounted")
        if isinstance(self.recovery_order_enforced, (str, bytes)) or tuple(self.recovery_order_enforced) != T12_ORDERED_RECOVERY_FAMILIES:
            raise WaveR157AdapterError("T12 recovery_order_enforced must equal ('EVS', 'LITS', 'SOUTH_ASIA', 'FIABC')")
        object.__setattr__(self, "recovery_order_enforced", T12_ORDERED_RECOVERY_FAMILIES)
        if isinstance(self.steps, (str, bytes)) or not isinstance(self.steps, _T12Sequence):
            raise WaveR157AdapterError("T12 steps must be Sequence")
        st_tup = tuple(self.steps)
        if len(st_tup) != 14 or any(type(s) is not DeferredCohortRecoveryStepReceipt for s in st_tup):
            raise WaveR157AdapterError("T12 steps must cover all 14 deferred waves")
        if {s.wave_id for s in st_tup} != T12_ALL_14_DEFERRED_WAVES:
            raise WaveR157AdapterError("T12 steps wave_id set mismatch against 14 deferred waves")
        if tuple(s.wave_id for s in st_tup) != tuple(
                w for family in T12_ORDERED_RECOVERY_FAMILIES for w in T12_FAMILY_WAVES[family]):
            raise WaveR157AdapterError("T12 steps out of family order")
        _t12_validate_recovery_order({s.wave_id: (s.disposition, s.family_order_reviewed) for s in st_tup})
        clocks, receipts = set(), set()
        for step in st_tup:
            if step.disposition != "RECOVERED_SCOPED":
                continue
            if step.wave_clock in clocks:
                raise WaveR157AdapterError("T12_POOLED_IDENTICAL_WAVE_CLOCKS_IN_SERIES:" + step.cohort_family)
            clocks.add(step.wave_clock)
            for receipt in (step.release_decision_digest, *step.t05_t11_stage_digests.values()):
                if receipt in receipts:
                    raise WaveR157AdapterError("T12_SHARED_POOLED_RELEASE_RECEIPT_FORBIDDEN:" + step.wave_id)
                receipts.add(receipt)
        object.__setattr__(self, "steps", st_tup)

        exp_rec = tuple(sorted(s.wave_id for s in st_tup if s.disposition == "RECOVERED_SCOPED"))
        exp_def = tuple(sorted(s.wave_id for s in st_tup if s.disposition != "RECOVERED_SCOPED"))
        for seq in (self.recovered_waves, self.explicit_deferred_or_unavailable_waves):
            if isinstance(seq, (str, bytes)) or not isinstance(seq, _T12Sequence):
                raise WaveR157AdapterError("T12 explicit wave lists required")
        if tuple(self.recovered_waves) != exp_rec or tuple(self.explicit_deferred_or_unavailable_waves) != exp_def:
            raise WaveR157AdapterError("T12 recovered vs deferred wave accounting mismatch")
        object.__setattr__(self, "recovered_waves", exp_rec)
        object.__setattr__(self, "explicit_deferred_or_unavailable_waves", exp_def)

        pay = {
            "schema": "WAVE_R157_T12_DEFERRED_COHORT_LEDGER@1.0.0",
            "denominator_35_preserved": 35,
            "deferred_14_accounted": 14,
            "recovery_order_enforced": list(T12_ORDERED_RECOVERY_FAMILIES),
            "recovered_waves": list(exp_rec),
            "explicit_deferred_or_unavailable_waves": list(exp_def),
            "steps_digest": _t12_sha([
                [
                    s.wave_id, s.cohort_family, s.disposition, s.wave_clock,
                    s.release_decision_digest, dict(sorted(s.t05_t11_stage_digests.items())),
                    s.encoding_verified, s.unit_grain, s.fiabc_preimage_digest, s.family_order_reviewed, s.authority_issuer,
                ]
                for s in st_tup
            ]),
        }
        ej = _t12_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
        eh = _t12_sha(pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise WaveR157AdapterError("T12 payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise WaveR157AdapterError("T12 content_hash mismatch")


def _t12_validate_recovery_order(states):
    outstanding = None
    for family in T12_ORDERED_RECOVERY_FAMILIES:
        group = tuple(states[w] for w in T12_FAMILY_WAVES[family])
        if outstanding and any(disp == "RECOVERED_SCOPED" for disp, _ in group):
            raise WaveR157AdapterError(f"T12_RECOVERY_ORDER_VIOLATION:{family}_BEFORE_{outstanding}")
        if not outstanding and any(disp != "RECOVERED_SCOPED" and reviewed is not True for disp, reviewed in group):
            outstanding = family


def resolve_deferred_and_frozen_cohorts(
    *,
    cohort_specs: _T12Mapping[str, _T12Mapping[str, Any]],
    automatic_thaw: bool = False,
    pooled_clock: bool = False,
    remove_deferred_from_denominator: bool = False,
) -> DeferredCohortResolutionLedger:
    """T12: Recover eligible deferred cohorts in strict EVS -> LiTS -> South Asia -> FIABC order while keeping unthawed waves explicit and preserving G01/C4R2A negatives."""
    for b_lbl, b_val in (
        ("automatic_thaw", automatic_thaw),
        ("pooled_clock", pooled_clock),
        ("remove_deferred_from_denominator", remove_deferred_from_denominator),
    ):
        if type(b_val) is not bool:
            raise WaveR157AdapterError(f"T12 {b_lbl} must be strict bool")
    if automatic_thaw:
        raise WaveR157AdapterError("T12_AUTOMATIC_THAW_FORBIDDEN")
    if pooled_clock:
        raise WaveR157AdapterError("T12_POOLED_CLOCK_FORBIDDEN")
    if remove_deferred_from_denominator:
        raise WaveR157AdapterError("T12_UNILATERAL_DENOMINATOR_REMOVAL_FORBIDDEN")
    if not isinstance(cohort_specs, _T12Mapping):
        raise WaveR157AdapterError("T12 cohort_specs must be Mapping")

    unknown = set(cohort_specs.keys()) - T12_ALL_14_DEFERRED_WAVES
    if unknown:
        raise WaveR157AdapterError(f"T12 unknown deferred wave keys: {sorted(unknown)}")
    if set(cohort_specs.keys()) != T12_ALL_14_DEFERRED_WAVES:
        missing = sorted(T12_ALL_14_DEFERRED_WAVES - set(cohort_specs.keys()))
        raise WaveR157AdapterError(f"T12 omitted deferred waves from denominator: {missing}")

    # Enforce strict EVS -> LiTS -> South Asia precedence when recovering waves:
    # LiTS cannot recover unless at least one EVS wave has a reviewed release decision (recovered or explicitly reviewed hold),
    # and South Asia cannot jump ahead of unreviewed EVS/LiTS!
    for wid, sp in cohort_specs.items():
        if not isinstance(sp, _T12Mapping):
            raise WaveR157AdapterError(f"T12 invalid spec for {wid}")
        for flag in ("household_person_conflated", "latin1_corrupted", "rare_categorical_collapsed"):
            if type(sp.get(flag, False)) is not bool:
                raise WaveR157AdapterError(f"T12 {flag} must be a strict bool")
    _t12_validate_recovery_order({wid: (sp.get("disposition"), sp.get("family_order_reviewed"))
                                  for wid, sp in cohort_specs.items()})
    steps: list[DeferredCohortRecoveryStepReceipt] = []
    for fam in T12_ORDERED_RECOVERY_FAMILIES:
        for wid in T12_FAMILY_WAVES[fam]:
            sp = cohort_specs[wid]
            disp = _t12_token(sp.get("disposition"), f"{wid}.disposition")
            if sp.get("household_person_conflated") is True:
                raise WaveR157AdapterError(f"T12_HOUSEHOLD_PERSON_GRAIN_CONFLATION_FORBIDDEN:{wid}")
            if sp.get("latin1_corrupted") is True:
                raise WaveR157AdapterError(f"T12_LATIN1_PREIMAGE_CORRUPTION_FORBIDDEN:{wid}")
            if sp.get("rare_categorical_collapsed") is True:
                raise WaveR157AdapterError(f"T12_RARE_CATEGORICAL_COLLAPSE_FORBIDDEN:{wid}")
            if disp == "RECOVERED_SCOPED" and not all(k in sp for k in (
                    "encoding_verified", "unit_grain", "rare_categorical_preserved", "g01_c4r2a_negatives_preserved")):
                raise WaveR157AdapterError("T12 missing recovered wave conservation receipts")
            step = DeferredCohortRecoveryStepReceipt(
                wave_id=wid,
                cohort_family=fam,
                disposition=disp,
                wave_clock=sp.get("wave_clock"),
                release_decision_digest=sp.get("release_decision_digest"),
                t05_t11_stage_digests=sp.get("t05_t11_stage_digests", {}),
                encoding_verified=sp.get("encoding_verified", "LATIN1_PREIMAGE_CONSERVED"),
                unit_grain=sp.get("unit_grain", "SEPARATED_HOUSEHOLD_AND_PERSON"),
                rare_categorical_preserved=sp.get("rare_categorical_preserved", True),
                fiabc_preimage_digest=sp.get("fiabc_preimage_digest"),
                g01_c4r2a_negatives_preserved=sp.get("g01_c4r2a_negatives_preserved", True),
                family_order_reviewed=sp.get("family_order_reviewed", False),
                authority_issuer=sp.get("authority_issuer"),
            )
            steps.append(step)

    exp_rec = tuple(sorted(s.wave_id for s in steps if s.disposition == "RECOVERED_SCOPED"))
    exp_def = tuple(sorted(s.wave_id for s in steps if s.disposition != "RECOVERED_SCOPED"))
    pay = {
        "schema": "WAVE_R157_T12_DEFERRED_COHORT_LEDGER@1.0.0",
        "denominator_35_preserved": 35,
        "deferred_14_accounted": 14,
        "recovery_order_enforced": list(T12_ORDERED_RECOVERY_FAMILIES),
        "recovered_waves": list(exp_rec),
        "explicit_deferred_or_unavailable_waves": list(exp_def),
        "steps_digest": _t12_sha([
            [
                s.wave_id, s.cohort_family, s.disposition, s.wave_clock,
                s.release_decision_digest, dict(sorted(s.t05_t11_stage_digests.items())),
                s.encoding_verified, s.unit_grain, s.fiabc_preimage_digest, s.family_order_reviewed, s.authority_issuer,
            ]
            for s in steps
        ]),
    }
    return DeferredCohortResolutionLedger(
        denominator_35_preserved=35,
        deferred_14_accounted=14,
        recovery_order_enforced=T12_ORDERED_RECOVERY_FAMILIES,
        recovered_waves=exp_rec,
        explicit_deferred_or_unavailable_waves=exp_def,
        steps=tuple(steps),
        payload_json=_t12_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False),
        content_hash=_t12_sha(pay),
    )
