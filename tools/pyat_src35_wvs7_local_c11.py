"""Bounded local WVS7 (SRC35) C11 construction runner.

This runner is deliberately narrow.  It reuses the existing R157 decoder,
country numeric carrier, governed projection, source-backed C11 facade and
country preparation owners.  It does not add a second data engine, an
investigative workload, a query executor or a verification SQLite database.

The only source-use permission accepted here is the exact private local
construction decision supplied with the commission.  It authorizes local
source decoding, compact country carriers, a source-local R157 C11 release,
private local retention and a fresh-process reopen.  It is not scientific,
semantic, routing, weight or query authority.  Every configured authority
snapshot is carried unchanged, including every held/unknown state.
"""
from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import fcntl
import hashlib
import json
import os
import pathlib
import resource
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from rawlsing_next.pre553_country_numeric_carrier import (  # noqa: E402
    CountryReceipt,
    CountryReader,
    build_country_set,
    country_census,
    prepare_country_release,
)
from rawlsing_next.pre553_physical_decoder import PhysicalMissingState  # noqa: E402
from rawlsing_next.pre553_r157_projection_adapter import (  # noqa: E402
    CURRENT_GRANTED,
    SOURCE_RESPONSE_DECODE,
    ExactRef,
    IssuedSourceReadDecision,
    SourceReadAdmissionRefusal,
    build_governed_c11_projection,
    canonical_config_hash,
    decode_config_with_source_read_permission,
    load_source_config,
    row_native_keys_from_transport,
    source_read_request_from_config,
)
from rawlsing_next.pre553_r5_codec import R5TypedValueCodec  # noqa: E402
from rawlsing_next.pre553_source_backed_c11_facade import ExactPhysicalCellStream  # noqa: E402

RECEIPTS_SCHEMA = "PYAT_SRC35_WVS7_COUNTRY_RECEIPTS@1"
RELEASE_SCHEMA = "PYAT_SRC35_WVS7_LOCAL_C11_RELEASE@1"
PREPARE_SCHEMA = "PYAT_SRC35_WVS7_LOCAL_C11_PREPARATION@1"
REOPEN_SCHEMA = "PYAT_SRC35_WVS7_LOCAL_C11_REOPEN@1"
STATUS_SCHEMA = "PYAT_SRC35_WVS7_RUNNER_STATUS@1"

LOCAL_CONSTRUCTION_PURPOSE = "LOCAL_WVS7_C11_SOURCE_CONSTRUCTION"
LOCAL_CONSUMER_USE = "LOCAL_PRIVATE_SOURCE_BACKED_C11"
LOCAL_SEMANTIC_SCOPE = (
    "WVS7_SOURCE_NATIVE_RESPONSE_INCIDENCE",
    "NO_SEMANTIC_ADOPTION",
    "LOCAL_CONSTRUCTION_ONLY",
)
REQUIRED_OPERATIONS = (
    "decode exact SAV source",
    "construct compact per-country SQLite physical carriers",
    "construct source-local R157 C11 release with all R157 DEFER/UNKNOWN states preserved",
    "private local retention",
    "fresh-process reopen/replay verification",
)
RETENTION_LIMITS = {
    "GitHub_upload": "DENY",
    "redistribution": "DENY",
    "respondent_data": "LOCAL_PRIVATE_ONLY",
    "retention": "PERSISTENT_LOCAL_C11",
}
RSS_CAP = 6 * 1024**3
DISK_RESERVE = 8 * 1024**3
_CODEC = R5TypedValueCodec()


@dataclass(frozen=True)
class RunnerPolicy:
    source_id: str
    source_sha256: str
    source_bytes: int
    source_rows: int
    source_columns: int
    source_path: str
    config_path: str
    config_file_sha256: str
    config_canonical_sha256: str
    config_blob_sha: str | None
    codebook_path: str
    codebook_sha256: str
    decision_path: str
    country_variable: str
    default_private_output: str
    decision_schema: str = "LOCAL_SOURCE_CONSTRUCTION_DECISION@1"
    decision_issuer: str = "USER_DIRECT_DELEGATION_TO_CODEX_OPERATOR"
    decision_value: str = "CURRENT_GRANTED_LOCAL_CONSTRUCTION_ONLY"
    decision_currentness: str = "CURRENT_GRANTED"
    required_operations: tuple[str, ...] = REQUIRED_OPERATIONS
    retention_limits: Mapping[str, str] = dataclasses.field(
        default_factory=lambda: dict(RETENTION_LIMITS))
    purpose: str = LOCAL_CONSTRUCTION_PURPOSE
    consumer_use: str = LOCAL_CONSUMER_USE
    semantic_use_scope: tuple[str, ...] = LOCAL_SEMANTIC_SCOPE
    expected_head: str | None = None
    countries: tuple[int, ...] = ()

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "RunnerPolicy":
        payload = dict(value)
        payload["countries"] = tuple(payload.get("countries", ()))
        payload["required_operations"] = tuple(payload.get("required_operations", ()))
        payload["semantic_use_scope"] = tuple(payload.get("semantic_use_scope", ()))
        payload["retention_limits"] = dict(payload.get("retention_limits", {}))
        return cls(**payload)


WVS7_POLICY = RunnerPolicy(
    source_id="SRC35",
    source_sha256="2bd2a20fc565e7e7b4b2030fd8457db4d0d88160c5ee5186e9ea6c267209af7d",
    source_bytes=185_163_494,
    source_rows=97_220,
    source_columns=613,
    source_path="/Users/matthewsmith/Desktop/Rawlsing/data/Data/WVS Wave 7.sav",
    config_path=str(REPO / "WVS7_LOCAL_PRIVATE/WVS7.source.config.json"),
    config_file_sha256="00ad786a351a0a2987b442489e1ca91154a8be32954cddd6f1eeb69e2196dbf9",
    config_canonical_sha256="0f072f5706364ef5063c1e60572585d953ca31ec3a0a0709ced60ec99725b539",
    config_blob_sha="6bd1cc470941969d060eaff98bedea4bcc6259fe",
    codebook_path=(
        "/Users/matthewsmith/Desktop/Rawlsing/data/FINAL CODEBOOKS/"
        "FINAL FINAL CODEBOOKS/World Values Survey Wave 7 codebook.csv"
    ),
    codebook_sha256="5f32106205d3114ecab9db41d70e66e5f6a4fef41671fa0af96a1f92c81724a1",
    decision_path=str(REPO / "WVS7_LOCAL_PRIVATE/LOCAL_SOURCE_CONSTRUCTION_DECISION.json"),
    country_variable="B_COUNTRY",
    default_private_output="/Users/matthewsmith/Desktop/ANVIL_WVS7_C11_PRIVATE_20261129/estate",
)


class RunnerError(RuntimeError):
    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        self.detail = detail
        super().__init__(code + ((": " + detail) if detail else ""))


def _require(ok: bool, code: str, detail: str = "") -> None:
    if not ok:
        raise RunnerError(code, detail)


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024**2), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _stat_signature(path: Path) -> tuple[int, int, int, int, int]:
    info = path.stat()
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _json_bytes(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def _private_dir(path: Path) -> Path:
    path = Path(path)
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = path.stat()
    _require(not path.is_symlink() and stat.S_ISDIR(info.st_mode)
             and info.st_uid == os.getuid() and not info.st_mode & 0o077,
             "PRIVATE_OPERATOR_DIRECTORY_REQUIRED", str(path))
    return path


def _save_new(path: Path, value: Any) -> str:
    path = Path(path)
    _private_dir(path.parent)
    data = _json_bytes(value)
    fd, name = tempfile.mkstemp(prefix=".src35-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(name, 0o600)
        os.link(name, path)
    finally:
        Path(name).unlink(missing_ok=True)
    return _sha256_bytes(data)


def _atomic_replace(path: Path, value: Any) -> str:
    path = Path(path)
    _private_dir(path.parent)
    data = _json_bytes(value)
    fd, name = tempfile.mkstemp(prefix=".src35-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(name, 0o600)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)
    return _sha256_bytes(data)


def _append_jsonl(path: Path, value: Mapping[str, Any]) -> None:
    path = Path(path)
    _private_dir(path.parent)
    data = (json.dumps(value, sort_keys=True, default=str) + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)
    try:
        info = os.fstat(fd)
        _require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid()
                 and not stat.S_IMODE(info.st_mode) & 0o077,
                 "PRIVATE_PROGRESS_FILE_REQUIRED", str(path))
        os.write(fd, data)
        os.fsync(fd)
    finally:
        os.close(fd)


def _private_bytes(path: Path) -> bytes:
    path = Path(path)
    _require(not path.is_symlink(), "PRIVATE_REGULAR_FILE_REQUIRED", str(path))
    data = path.read_bytes()
    info = path.stat()
    _require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid()
             and not stat.S_IMODE(info.st_mode) & 0o077,
             "PRIVATE_REGULAR_FILE_REQUIRED", str(path))
    return data


def _private_json(path: Path) -> tuple[Any, bytes]:
    data = _private_bytes(path)
    try:
        return json.loads(data), data
    except Exception as exc:
        raise RunnerError("INVALID_PRIVATE_JSON", str(path)) from exc


def _within(path: Path, root: Path) -> bool:
    try:
        Path(path).resolve().relative_to(Path(root).resolve())
        return True
    except ValueError:
        return False


@dataclass(frozen=True)
class RunnerPaths:
    root: Path

    @classmethod
    def from_root(cls, root: str | Path) -> "RunnerPaths":
        return cls(Path(root).expanduser().resolve())

    @property
    def progress(self) -> Path:
        return self.root / "progress.jsonl"

    @property
    def status(self) -> Path:
        return self.root / "status.json"

    @property
    def lock(self) -> Path:
        return self.root / "run.lock"

    @property
    def run(self) -> Path:
        return self.root / "run"

    @property
    def countries(self) -> Path:
        return self.root / "countries"

    @property
    def receipts(self) -> Path:
        return self.root / "country_receipts.json"

    @property
    def preparations(self) -> Path:
        return self.root / "preparations"

    @property
    def pins(self) -> Path:
        return self.root / "pins"

    @property
    def releases(self) -> Path:
        return self.root / "releases"

    @property
    def prepare_receipts(self) -> Path:
        return self.root / "prepare_receipts"

    @property
    def reopen_summary(self) -> Path:
        return self.root / "reopen_summary.json"

    def directories(self) -> tuple[Path, ...]:
        return (self.root, self.run, self.countries, self.preparations,
                self.pins, self.releases, self.prepare_receipts)

    def filename(self, country_key: str) -> str:
        return hashlib.sha256(country_key.encode("ascii")).hexdigest()

    def carrier_path(self, country_key: str) -> Path:
        return self.countries / ("country-" + self.filename(country_key) + ".sqlite")

    def preparation_path(self, country_key: str) -> Path:
        return self.preparations / (self.filename(country_key) + ".headers.gz")

    def pin_path(self, country_key: str) -> Path:
        return self.pins / (self.filename(country_key) + ".pin.json")

    def release_path(self, country_key: str) -> Path:
        return self.releases / (self.filename(country_key) + ".release.json")

    def prepare_receipt_path(self, country_key: str) -> Path:
        return self.prepare_receipts / (self.filename(country_key) + ".prepare.json")


def _prepare_directories(paths: RunnerPaths) -> None:
    root = paths.root
    _require(not _within(root, REPO),
             "PRIVATE_OUTPUT_MUST_BE_OUTSIDE_THE_REPOSITORY", str(root))
    for directory in paths.directories():
        _private_dir(directory)


def _git_head() -> str | None:
    try:
        return subprocess.check_output(
            ["git", "-C", str(REPO), "rev-parse", "HEAD"],
            text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


class LocalDecisionResolver:
    """Narrow source-read resolver for the one private local decision.

    The decision is re-read on every currentness check.  It cannot promote a
    source snapshot, routing state or coordinate state, and it does not issue
    scientific, semantic or query permission.
    """

    def __init__(self, policy: RunnerPolicy, config: Any,
                 request: Any, *, initial_config_signature: tuple[int, ...],
                 initial_source_signature: tuple[int, ...],
                 initial_codebook_signature: tuple[int, ...]) -> None:
        self.policy = policy
        self.config = config
        self.request = request
        self._config_signature = initial_config_signature
        self._source_signature = initial_source_signature
        self._codebook_signature = initial_codebook_signature
        self._last_decision_sha: str | None = None

    @property
    def decision_sha256(self) -> str | None:
        return self._last_decision_sha

    def _load_decision(self) -> tuple[dict[str, Any], bytes, str]:
        path = Path(self.policy.decision_path)
        decision, data = _private_json(path)
        _require(type(decision) is dict, "LOCAL_DECISION_MAPPING_REQUIRED")
        digest = _sha256_bytes(data)
        source = decision.get("source")
        configuration = decision.get("configuration")
        codebook = decision.get("codebook")
        _require(type(source) is dict and type(configuration) is dict
                 and type(codebook) is dict,
                 "LOCAL_DECISION_IDENTITY_SECTIONS_REQUIRED")
        _require(decision.get("schema") == self.policy.decision_schema
                 and decision.get("issuer") == self.policy.decision_issuer
                 and decision.get("decision") == self.policy.decision_value,
                 "LOCAL_DECISION_IDENTITY_MISMATCH")
        _require(decision.get("currentness") == self.policy.decision_currentness,
                 "LOCAL_SOURCE_DECISION_NOT_CURRENT",
                 str(decision.get("currentness")))
        _require(decision.get("revoked") is not True
                 and decision.get("revoked_at") in (None, "")
                 and decision.get("revocation_state") not in ("REVOKED", "STOPPED"),
                 "LOCAL_SOURCE_DECISION_REVOKED")
        _require(source.get("source_id") == self.policy.source_id
                 and source.get("sha256") == self.policy.source_sha256
                 and source.get("bytes") == self.policy.source_bytes
                 and source.get("rows") == self.policy.source_rows
                 and source.get("columns") == self.policy.source_columns
                 and source.get("path") == self.policy.source_path,
                 "LOCAL_DECISION_SOURCE_IDENTITY_MISMATCH")
        _require(configuration.get("file_sha256") == self.policy.config_file_sha256
                 and configuration.get("canonical_sha256") == self.policy.config_canonical_sha256
                 and (self.policy.config_blob_sha is None
                      or configuration.get("blob_sha") == self.policy.config_blob_sha),
                 "LOCAL_DECISION_CONFIG_IDENTITY_MISMATCH")
        _require(codebook.get("path") == self.policy.codebook_path
                 and codebook.get("sha256") == self.policy.codebook_sha256,
                 "LOCAL_DECISION_CODEBOOK_IDENTITY_MISMATCH")
        operations = decision.get("authorized_operations")
        _require(type(operations) is list
                 and set(operations) == set(self.policy.required_operations),
                 "LOCAL_DECISION_OPERATION_SCOPE_MISMATCH")
        _require(decision.get("retention_export_limits") == dict(self.policy.retention_limits),
                 "LOCAL_DECISION_RETENTION_SCOPE_MISMATCH")
        self._last_decision_sha = digest
        return decision, data, digest

    def _check_signatures(self) -> None:
        _require(_stat_signature(Path(self.policy.config_path)) == self._config_signature,
                 "LOCAL_CONFIG_CHANGED_DURING_RUN")
        _require(_stat_signature(Path(self.policy.source_path)) == self._source_signature,
                 "LOCAL_SOURCE_CHANGED_DURING_RUN")
        _require(_stat_signature(Path(self.policy.codebook_path)) == self._codebook_signature,
                 "LOCAL_CODEBOOK_CHANGED_DURING_RUN")

    def _issued(self, decision: Mapping[str, Any], digest: str) -> IssuedSourceReadDecision:
        return IssuedSourceReadDecision(
            decision_ref=ExactRef(
                "LOCAL_SOURCE_CONSTRUCTION_DECISION",
                "urn:rawlsing:local:src35:construction-decision",
                digest,
            ),
            source_permission_refs=(
                ExactRef(
                    "LOCAL_SOURCE_CONSTRUCTION_DECISION",
                    "urn:rawlsing:local:src35:construction-decision",
                    digest,
                ),
                ExactRef(
                    "LOCAL_SOURCE_CONFIGURATION",
                    "urn:rawlsing:local:src35:source-configuration",
                    self.policy.config_file_sha256,
                ),
            ),
            source_id=self.request.source_id,
            source_sha256=self.request.source_sha256,
            source_format=self.request.source_format,
            custody_locator_binding=self.request.custody_locator_binding,
            host=self.request.host,
            purpose=self.request.purpose,
            consumer_use=self.request.consumer_use,
            read_operation=self.request.read_operation,
            physical_read_extent=self.request.physical_read_extent,
            metadata_freeze_refs=self.request.metadata_freeze_refs,
            semantic_use_scope=self.request.semantic_use_scope,
            effective_interval=str(decision.get("issued_at") or self.policy.decision_currentness),
            currentness=CURRENT_GRANTED,
            revocation_ref=None,
            retention_export_limits=dict(decision["retention_export_limits"]),
        )

    def resolve_current(self, incoming: Any) -> IssuedSourceReadDecision:
        if incoming != self.request:
            raise SourceReadAdmissionRefusal("LOCAL_SOURCE_REQUEST_DRIFT")
        self._check_signatures()
        decision, _, digest = self._load_decision()
        return self._issued(decision, digest)

    def require_current(self) -> bool:
        self.resolve_current(self.request)
        return True

    def require_preparation_current(self) -> bool:
        self.require_current()
        _require(self.policy.retention_limits.get("retention") == "PERSISTENT_LOCAL_C11"
                 and self.policy.retention_limits.get("respondent_data") == "LOCAL_PRIVATE_ONLY",
                 "LOCAL_DECISION_PERSISTENT_RETENTION_NOT_GRANTED")
        return True

    def assert_static(self, *, full_source: bool = True) -> None:
        config_path = Path(self.policy.config_path)
        config_data = config_path.read_bytes()
        _require(_sha256_bytes(config_data) == self.policy.config_file_sha256,
                 "LOCAL_CONFIG_FILE_SHA256_MISMATCH")
        config = load_source_config(config_path)
        _require(canonical_config_hash(config) == self.policy.config_canonical_sha256,
                 "LOCAL_CONFIG_CANONICAL_SHA256_MISMATCH")
        _require(config.source_id == self.policy.source_id
                 and config.identity_class == "ORIGINAL_SOURCE"
                 and config.active_source_sha256 == self.policy.source_sha256
                 and config.active_row_count == self.policy.source_rows,
                 "LOCAL_CONFIG_SOURCE_IDENTITY_MISMATCH")
        _require(len(config.document["physical_slots"]) == self.policy.source_columns,
                 "LOCAL_CONFIG_PHYSICAL_WIDTH_MISMATCH")
        coordinate_names = {
            item["slot"]["name"] for item in config.document["coordinate_slots"]
        }
        _require(self.policy.country_variable in coordinate_names,
                 "LOCAL_COUNTRY_COORDINATE_NOT_CONFIGURED",
                 self.policy.country_variable)
        codebook_path = Path(self.policy.codebook_path)
        _require(_sha256_file(codebook_path) == self.policy.codebook_sha256,
                 "LOCAL_CODEBOOK_SHA256_MISMATCH")
        source_path = Path(self.policy.source_path)
        _require(source_path.is_file() and not source_path.is_symlink(),
                 "LOCAL_SOURCE_MISSING")
        info = source_path.stat()
        _require(info.st_size == self.policy.source_bytes,
                 "LOCAL_SOURCE_BYTES_MISMATCH", str(info.st_size))
        if full_source:
            _require(_sha256_file(source_path) == self.policy.source_sha256,
                     "LOCAL_SOURCE_SHA256_MISMATCH")
        self._config_signature = _stat_signature(config_path)
        self._source_signature = _stat_signature(source_path)
        self._codebook_signature = _stat_signature(codebook_path)
        self._load_decision()


@dataclass(frozen=True)
class RunnerContext:
    policy: RunnerPolicy
    paths: RunnerPaths
    config: Any
    resolver: LocalDecisionResolver
    request: Any
    head: str | None


def _load_context(policy: RunnerPolicy, paths: RunnerPaths) -> RunnerContext:
    if policy.expected_head:
        actual = _git_head()
        _require(actual == policy.expected_head, "EXACT_CODE_HEAD_REQUIRED",
                 f"{actual} != {policy.expected_head}")
    config_path = Path(policy.config_path)
    source_path = Path(policy.source_path)
    codebook_path = Path(policy.codebook_path)
    _require(config_path.is_file() and source_path.is_file()
             and codebook_path.is_file() and Path(policy.decision_path).is_file(),
             "LOCAL_SOURCE_INPUTS_INCOMPLETE")
    _require(_sha256_bytes(config_path.read_bytes()) == policy.config_file_sha256,
             "LOCAL_CONFIG_FILE_SHA256_MISMATCH")
    config = load_source_config(config_path)
    _require(canonical_config_hash(config) == policy.config_canonical_sha256,
             "LOCAL_CONFIG_CANONICAL_SHA256_MISMATCH")
    _require(config.source_id == policy.source_id
             and config.identity_class == "ORIGINAL_SOURCE"
             and config.active_source_sha256 == policy.source_sha256
             and config.active_row_count == policy.source_rows,
             "LOCAL_CONFIG_SOURCE_IDENTITY_MISMATCH")
    _require(len(config.document["physical_slots"]) == policy.source_columns,
             "LOCAL_CONFIG_PHYSICAL_WIDTH_MISMATCH")
    if policy.config_blob_sha is not None:
        blob = hashlib.sha1(
            b"blob " + str(len(config_path.read_bytes())).encode()
            + b"\0" + config_path.read_bytes()).hexdigest()
        _require(blob == policy.config_blob_sha, "LOCAL_CONFIG_BLOB_SHA_MISMATCH")
    coordinate_names = {
        item["slot"]["name"] for item in config.document["coordinate_slots"]
    }
    _require(policy.country_variable in coordinate_names,
             "LOCAL_COUNTRY_COORDINATE_NOT_CONFIGURED", policy.country_variable)
    _require(_sha256_file(codebook_path) == policy.codebook_sha256,
             "LOCAL_CODEBOOK_SHA256_MISMATCH")
    source_info = source_path.stat()
    _require(not source_path.is_symlink() and source_info.st_size == policy.source_bytes,
             "LOCAL_SOURCE_BYTES_MISMATCH", str(source_info.st_size))
    # Do not read the source in this shared loader: prepare/reopen operate on
    # the receipted carriers.  Preflight hashes the source, and construct's
    # admitted decoder authenticates it before decoding.
    decision_path = Path(policy.decision_path)
    decision, _decision_bytes = _private_json(decision_path)
    host = decision.get("host")
    _require(type(host) is str and bool(host.strip()), "LOCAL_DECISION_HOST_REQUIRED")
    request = source_read_request_from_config(
        config,
        host=host,
        purpose=policy.purpose,
        consumer_use=policy.consumer_use,
        semantic_use_scope=policy.semantic_use_scope,
    )
    resolver = LocalDecisionResolver(
        policy, config, request,
        initial_config_signature=_stat_signature(config_path),
        initial_source_signature=_stat_signature(source_path),
        initial_codebook_signature=_stat_signature(codebook_path),
    )
    resolver.assert_static(full_source=False)
    return RunnerContext(policy, paths, config, resolver, request, _git_head())


def _receipt_entries(paths: RunnerPaths, policy: RunnerPolicy) -> dict[str, dict[str, Any]]:
    if not paths.receipts.exists():
        return {}
    document, _ = _private_json(paths.receipts)
    _require(type(document) is dict and set(document) == {"schema", "receipts"}
             and document["schema"] == RECEIPTS_SCHEMA
             and type(document["receipts"]) is list,
             "COUNTRY_RECEIPTS_SCHEMA_MISMATCH")
    fields = {field.name for field in dataclasses.fields(CountryReceipt)}
    result: dict[str, dict[str, Any]] = {}
    names: set[str] = set()
    for entry in document["receipts"]:
        _require(type(entry) is dict and set(entry) == {"path", "receipt"}
                 and type(entry["receipt"]) is dict,
                 "COUNTRY_RECEIPT_ENTRY_SCHEMA_MISMATCH")
        raw = entry["receipt"]
        _require(set(raw) == fields, "COUNTRY_RECEIPT_FIELDS_MISMATCH")
        receipt = CountryReceipt(**raw)
        _require(receipt.source_sha256 == policy.source_sha256
                 and receipt.source_rows == policy.source_rows
                 and receipt.country_variable == policy.country_variable
                 and receipt.country_rows > 0,
                 "COUNTRY_RECEIPT_SCOPE_MISMATCH")
        path = Path(entry["path"])
        expected_name = "country-" + paths.filename(receipt.country_key) + ".sqlite"
        _require(path.as_posix() == "countries/" + expected_name,
                 "COUNTRY_RECEIPT_PATH_MISMATCH", path.as_posix())
        full = paths.root / path
        _require(_within(full, paths.countries) and full.name == expected_name,
                 "COUNTRY_RECEIPT_PATH_ESCAPE")
        _require(full.is_file() and not full.is_symlink()
                 and full.stat().st_size == receipt.bytes,
                 "COUNTRY_CARRIER_MISSING_OR_CHANGED", str(full))
        _require(receipt.country_key not in result and full.name not in names,
                 "DUPLICATE_COUNTRY_RECEIPT")
        result[receipt.country_key] = {"path": path.as_posix(), "receipt": receipt}
        names.add(full.name)
    return result


def _assert_no_unreceipted_artifacts(paths: RunnerPaths,
                                     entries: Mapping[str, Any]) -> None:
    countries = paths.countries
    expected = {
        Path(entry["path"]).name for entry in entries.values()
    }
    finals = {item.name for item in countries.iterdir()
              if item.name.startswith("country-") or item.name.startswith(".country-")}
    _require(not (finals - expected), "UNRECEIPTED_COUNTRY_CARRIER_PRESENT",
             ",".join(sorted(finals - expected)))
    _require(not {name for name in finals if name.startswith(".country-")},
             "UNCOMMITTED_COUNTRY_STAGE_PRESENT")
    _require(expected <= finals, "RECEIPTED_COUNTRY_CARRIER_MISSING",
             ",".join(sorted(expected - finals)))
    for item in paths.root.rglob("*.sqlite"):
        _require(_within(item, countries), "FOREIGN_SQLITE_ARTIFACT_PRESENT", str(item))


def _write_receipts(paths: RunnerPaths,
                    entries: Mapping[str, Mapping[str, Any]]) -> None:
    document = {
        "schema": RECEIPTS_SCHEMA,
        "receipts": [
            {"path": entries[key]["path"], "receipt": dataclasses.asdict(entries[key]["receipt"])}
            for key in sorted(entries)
        ],
    }
    data = _json_bytes(document)
    if paths.receipts.exists():
        current = _private_bytes(paths.receipts)
        if current == data:
            return
    _atomic_replace(paths.receipts, document)


def _country_code(key: str) -> int | None:
    try:
        raw = _CODEC.decode(json.loads(key))
    except Exception:
        return None
    if isinstance(raw, float) and raw.is_integer():
        return int(raw)
    if isinstance(raw, int) and not isinstance(raw, bool):
        return raw
    return None


def _selected_keys(context: RunnerContext,
                   entries: Mapping[str, Mapping[str, Any]]) -> tuple[str, ...]:
    requested = context.policy.countries
    if not requested:
        _require(bool(entries), "NO_RECEIPTED_COUNTRIES")
        return tuple(sorted(entries))
    by_code: dict[int, str] = {}
    for key in entries:
        code = _country_code(key)
        if code is not None:
            by_code[code] = key
    missing = [code for code in requested if code not in by_code]
    _require(not missing, "REQUESTED_COUNTRY_NOT_RECEIPTED",
             ",".join(str(code) for code in missing))
    return tuple(by_code[code] for code in requested)


def _emit(context: RunnerContext, events: Path, **payload: Any) -> None:
    item = {"at": _now(), "stage": context.policy.source_id, **payload}
    _append_jsonl(events, item)


def _load_native_keys(context: RunnerContext,
                      entries: Mapping[str, Mapping[str, Any]]) -> Mapping[int, Any] | None:
    slot = context.config.document["respondents"].get("source_native_key_slot")
    if slot is None:
        return None
    ordinal, name = slot["ordinal"], slot["name"]
    _require(any(item["ordinal"] == ordinal and item["name"] == name
                 for item in context.config.document["physical_slots"]),
             "CONFIGURED_NATIVE_KEY_SLOT_ABSENT")
    # Country carriers are ordered by country for efficient preparation, while
    # the R157 key resolver consumes the original whole-source row sequence.
    # Reassemble that sequence by authenticated source row ordinal; concatenating
    # country files would silently assign the wrong respondent keys.
    cells_by_row: dict[int, Any] = {}
    for key in sorted(entries):
        entry = entries[key]
        receipt = entry["receipt"]
        path = context.paths.root / entry["path"]
        with CountryReader(path, receipt,
                           require_current=context.resolver.require_current) as reader:
            _require(reader.variables.get(ordinal) == name,
                     "NATIVE_KEY_SLOT_MISMATCH", key)
            for block in reader.iter_columns(name):
                column = block[name]
                for cell in column.cells(ordinal, name):
                    _require(cell.row_ordinal not in cells_by_row,
                             "DUPLICATE_SOURCE_ROW_IN_COUNTRY_CARRIERS",
                             str(cell.row_ordinal))
                    cells_by_row[cell.row_ordinal] = cell
    _require(len(cells_by_row) == context.policy.source_rows
             and set(cells_by_row) == set(range(1, context.policy.source_rows + 1)),
             "COUNTRY_CARRIER_SOURCE_ROW_COVERAGE_MISMATCH")
    cells = [cells_by_row[row] for row in range(1, context.policy.source_rows + 1)]
    del cells_by_row
    stream = ExactPhysicalCellStream(
        context.policy.source_sha256, context.policy.source_rows,
        lambda: iter(cells),
        transport_identity="SRC35_WVS7_LOCAL_CARRIER_KEYS@1",
    )
    try:
        keys = row_native_keys_from_transport(context.config, stream=stream)
    except Exception as exc:
        raise RunnerError(
            "NATIVE_KEYS_REQUIRE_ALL_RECEIPTED_COUNTRIES", str(exc)) from exc
    finally:
        del cells
    _require(keys is not None and len(keys) == context.policy.source_rows,
             "NATIVE_KEY_CENSUS_MISMATCH")
    return keys


def _projection_for_country(context: RunnerContext, key: str,
                            entry: Mapping[str, Any],
                            keys: Mapping[int, Any] | None) -> Any:
    path = context.paths.root / entry["path"]
    receipt = entry["receipt"]
    with CountryReader(path, receipt,
                       require_current=context.resolver.require_current) as reader:
        ordinals = tuple(reader.row_ordinals())
        _require(len(ordinals) == receipt.country_rows
                 and ordinals == tuple(sorted(set(ordinals))),
                 "COUNTRY_ROW_ORDINAL_CENSUS_MISMATCH", key)
        projection = build_governed_c11_projection(
            context.config,
            source_sha256=context.policy.source_sha256,
            row_count=context.policy.source_rows,
            row_native_keys=keys,
            packed_routing=True,
            country_row_ordinals=ordinals,
        )
        _require(tuple(binding.row_ordinal for binding in projection.row_bindings) == ordinals
                 and len(projection.respondents) == len(ordinals),
                 "COUNTRY_PROJECTION_ROW_BINDING_MISMATCH", key)
        _require(projection.expected_source_sha256 == context.policy.source_sha256,
                 "COUNTRY_PROJECTION_SOURCE_DRIFT")
        configured_states = {
            item["authority_id"]: item["decision_state"]
            for item in context.config.document["authority"]["snapshots"]
        }
        actual_states = {
            item.authority_id: item.decision_state
            for item in projection.authority_snapshots
        }
        _require(actual_states == configured_states,
                 "AUTHORITY_SNAPSHOT_STATE_NOT_PRESERVED", key)
        return projection


def _authority_states(config: Any) -> dict[str, str]:
    return {
        item["authority_id"]: item["decision_state"]
        for item in config.document["authority"]["snapshots"]
    }


def _carrier_entry(context: RunnerContext, key: str) -> Mapping[str, Any]:
    entries = _receipt_entries(context.paths, context.policy)
    _assert_no_unreceipted_artifacts(context.paths, entries)
    _require(key in entries, "COUNTRY_NOT_RECEIPTED", key)
    return entries[key]


def _existing_preparation_state(context: RunnerContext, key: str) -> dict[str, Any]:
    paths = context.paths
    release_path = paths.release_path(key)
    preparation_path = paths.preparation_path(key)
    pin_path = paths.pin_path(key)
    receipt_path = paths.prepare_receipt_path(key)
    present = [path.exists() for path in
               (release_path, preparation_path, pin_path, receipt_path)]
    if not any(present):
        return {"state": "BUILD"}
    _require(all(present), "UNRECEIPTED_OR_PARTIAL_LOCAL_PREPARATION", key)
    release, _ = _private_json(release_path)
    receipt, _ = _private_json(receipt_path)
    pin_data, pin_bytes = _private_json(pin_path)
    preparation_bytes = _private_bytes(preparation_path)
    _require(type(release) is dict and release.get("schema") == RELEASE_SCHEMA
             and release.get("country_key") == key,
             "RELEASE_RECEIPT_SCHEMA_MISMATCH", key)
    _require(type(receipt) is dict and receipt.get("schema") == PREPARE_SCHEMA
             and receipt.get("country_key") == key,
             "PREPARATION_RECEIPT_SCHEMA_MISMATCH", key)
    _require(type(pin_data) is dict, "PREPARATION_PIN_SCHEMA_MISMATCH", key)
    pin = dataclasses.asdict(preparation_pin(pin_data))
    _require(pin_data == pin, "PREPARATION_PIN_FIELDS_MISMATCH", key)
    _require(_sha256_bytes(pin_bytes) == receipt.get("pin_sha256")
             and len(pin_bytes) == receipt.get("pin_bytes"),
             "PREPARATION_PIN_CUSTODY_MISMATCH", key)
    _require(_sha256_bytes(preparation_bytes) == receipt.get("preparation_sha256")
             and len(preparation_bytes) == receipt.get("preparation_bytes")
             and pin["artifact_sha256"] == receipt.get("preparation_sha256")
             and pin["artifact_bytes"] == receipt.get("preparation_bytes"),
             "PREPARATION_CUSTODY_MISMATCH", key)
    _require(receipt.get("release_identity") == release.get("release_identity")
             and release.get("authority_states") == receipt.get("authority_states"),
             "PREPARATION_RELEASE_RECEIPT_DRIFT", key)
    for field in ("source_id", "source_sha256", "config_file_sha256",
                  "config_canonical_sha256", "codebook_sha256", "country_rows",
                  "physical_sha256"):
        _require(release.get(field) == receipt.get(field),
                 "PREPARATION_STATIC_FIELD_DRIFT", f"{key}:{field}")
    carrier = _carrier_entry(context, key)["receipt"]
    _require(release.get("source_id") == context.policy.source_id
             and release.get("source_sha256") == context.policy.source_sha256
             and release.get("config_file_sha256") == context.policy.config_file_sha256
             and release.get("config_canonical_sha256") == context.policy.config_canonical_sha256
             and release.get("codebook_sha256") == context.policy.codebook_sha256
             and release.get("country_rows") == carrier.country_rows
             and release.get("physical_sha256") == carrier.sha256,
             "PREPARATION_BINDS_DIFFERENT_SOURCE_OR_CARRIER", key)
    pin_object = preparation_pin(pin_data)
    return {
        "state": "REUSE",
        "release": release,
        "receipt": receipt,
        "pin": pin_object,
        "preparation_path": preparation_path,
        "preparation_bytes": len(preparation_bytes),
    }


def preparation_pin(value: Mapping[str, Any]):
    from rawlsing_next._pre553_country_preparation import CountryPreparationPin
    return CountryPreparationPin(**value)


def _write_preparation_receipts(context: RunnerContext, key: str,
                                projection: Any, carrier: CountryReceipt,
                                identity: Any, pin: Any) -> dict[str, Any]:
    paths = context.paths
    preparation_path = paths.preparation_path(key)
    preparation_bytes = _private_bytes(preparation_path)
    release = {
        "schema": RELEASE_SCHEMA,
        "at": _now(),
        "stage": "prepare",
        "source_id": context.policy.source_id,
        "source_sha256": context.policy.source_sha256,
        "config_file_sha256": context.policy.config_file_sha256,
        "config_canonical_sha256": context.policy.config_canonical_sha256,
        "codebook_sha256": context.policy.codebook_sha256,
        "decision_sha256": context.resolver.decision_sha256,
        "country_key": key,
        "country_rows": carrier.country_rows,
        "physical_sha256": carrier.sha256,
        "projection_identity": projection.cache_identity,
        "release_identity": identity.as_dict(),
        "authority_states": _authority_states(context.config),
        "analysis_authority_issued": False,
        "query_executed": False,
    }
    pin_document = dataclasses.asdict(pin)
    receipt = {
        "schema": PREPARE_SCHEMA,
        "at": _now(),
        "stage": "prepare",
        "source_id": release["source_id"],
        "source_sha256": release["source_sha256"],
        "config_file_sha256": release["config_file_sha256"],
        "config_canonical_sha256": release["config_canonical_sha256"],
        "codebook_sha256": release["codebook_sha256"],
        "decision_sha256": release["decision_sha256"],
        "country_key": key,
        "country_rows": carrier.country_rows,
        "physical_sha256": carrier.sha256,
        "projection_identity": projection.cache_identity,
        "release_identity": identity.as_dict(),
        "preparation_sha256": _sha256_bytes(preparation_bytes),
        "preparation_bytes": len(preparation_bytes),
        "pin_sha256": None,
        "pin_bytes": None,
        "authority_states": release["authority_states"],
        "analysis_authority_issued": False,
        "query_executed": False,
    }
    release_sha = _save_new(paths.release_path(key), release)
    pin_sha = _save_new(paths.pin_path(key), pin_document)
    receipt["pin_sha256"] = pin_sha
    receipt["pin_bytes"] = paths.pin_path(key).stat().st_size
    receipt_sha = _save_new(paths.prepare_receipt_path(key), receipt)
    return {
        "release_sha256": release_sha,
        "pin_sha256": pin_sha,
        "prepare_receipt_sha256": receipt_sha,
        "preparation_sha256": receipt["preparation_sha256"],
    }


def _validate_country_carrier(context: RunnerContext,
                              entry: Mapping[str, Any]) -> None:
    receipt = entry["receipt"]
    path = context.paths.root / entry["path"]
    with CountryReader(path, receipt,
                       require_current=context.resolver.require_current) as reader:
        _require(len(reader.variables) == context.policy.source_columns,
                 "COUNTRY_CARRIER_WIDTH_MISMATCH")
        _require(sum(1 for _ in reader.row_ordinals()) == receipt.country_rows,
                 "COUNTRY_CARRIER_ROW_CENSUS_MISMATCH")


def stage_preflight(context: RunnerContext, events: Path) -> None:
    _prepare_directories(context.paths)
    entries = _receipt_entries(context.paths, context.policy)
    _assert_no_unreceipted_artifacts(context.paths, entries)
    context.resolver.assert_static(full_source=True)
    _emit(context, events, phase="PREFLIGHT_COMPLETE",
          source_id=context.policy.source_id,
          source_sha256=context.policy.source_sha256,
          config_file_sha256=context.policy.config_file_sha256,
          config_canonical_sha256=context.policy.config_canonical_sha256,
          codebook_sha256=context.policy.codebook_sha256,
          decision_sha256=context.resolver.decision_sha256,
          source_rows_expected=context.policy.source_rows,
          receipted_countries=len(entries),
          completed_countries=sorted(entries),
          code_head=context.head,
          analysis_authority_issued=False,
          query_executed=False,
    )


def stage_construct(context: RunnerContext, events: Path) -> None:
    _prepare_directories(context.paths)
    entries = _receipt_entries(context.paths, context.policy)
    _assert_no_unreceipted_artifacts(context.paths, entries)
    context.resolver.assert_static(full_source=False)
    _emit(context, events, phase="SOURCE_DECODE_START",
          source_sha256=context.policy.source_sha256,
          source_rows_expected=context.policy.source_rows,
          receipted_countries=len(entries),
    )
    started = time.monotonic()
    with decode_config_with_source_read_permission(
        context.config,
        source_path=context.policy.source_path,
        resolver=context.resolver,
        host=context.request.host,
        purpose=context.request.purpose,
        consumer_use=context.request.consumer_use,
        semantic_use_scope=context.request.semantic_use_scope,
    ) as incidence:
        _require(incidence.source_sha256 == context.policy.source_sha256
                 and incidence.row_count == context.policy.source_rows
                 and len(incidence.variables) == context.policy.source_columns,
                 "DECODED_SOURCE_IDENTITY_MISMATCH")
        _emit(context, events, phase="SOURCE_DECODE_COMPLETE",
              source_rows=incidence.row_count,
              source_columns=len(incidence.variables),
              wall_seconds=time.monotonic() - started,
              source_sha256=incidence.source_sha256)
        selected_keys = None
        if context.policy.countries:
            census = country_census(
                incidence,
                country_variable=context.policy.country_variable,
                require_current=context.resolver.require_current,
            )
            by_code: dict[int, str] = {}
            for key in census["observed"]:
                code = _country_code(key)
                if code is not None:
                    by_code[code] = key
            missing = [code for code in context.policy.countries if code not in by_code]
            _require(not missing, "REQUESTED_COUNTRY_NOT_OBSERVED",
                     ",".join(str(code) for code in missing))
            selected_keys = tuple(by_code[code] for code in context.policy.countries)
        retained = tuple(entry["receipt"] for entry in entries.values())
        current = entries
        for path, receipt in build_country_set(
            incidence,
            country_variable=context.policy.country_variable,
            root=context.paths.countries,
            require_current=context.resolver.require_current,
            country_keys=selected_keys,
            retained_receipts=retained,
            # WVS7 has many country partitions. Keep the established carrier
            # builder, but batch up to its supported 64 countries per source
            # pass instead of replaying the full SAV once per country.
            max_open_countries=64,
            pending_bytes=64 * 1024 * 1024,
            min_free_bytes=DISK_RESERVE,
            on_progress=lambda state: _emit(context, events, **state),
        ):
            relative = path.resolve().relative_to(context.paths.root).as_posix()
            _require(_within(path, context.paths.countries),
                     "COUNTRY_DESTINATION_ESCAPE", str(path))
            item = {"path": relative, "receipt": receipt}
            old = current.get(receipt.country_key)
            if old is not None:
                _require(old["receipt"] == receipt and old["path"] == relative,
                         "RETAINED_COUNTRY_RECEIPT_CHANGED", receipt.country_key)
            else:
                current = {**current, receipt.country_key: item}
                _write_receipts(context.paths, current)
            _emit(context, events,
                  phase=("COUNTRY_REUSED" if old is not None else "COUNTRY_COMPLETE"),
                  country_key=receipt.country_key,
                  country_rows=receipt.country_rows,
                  apparent_bytes=receipt.bytes,
                  country_sha256=receipt.sha256,
                  completed_countries=len(current),
                  source_rows_processed=sum(
                      entry["receipt"].country_rows for entry in current.values()),
                  source_rows_expected=context.policy.source_rows)
        covered_rows = sum(entry["receipt"].country_rows for entry in current.values())
        _require(covered_rows == context.policy.source_rows,
                 "COUNTRY_RECEIPTS_DO_NOT_COVER_SOURCE",
                 f"{covered_rows}/{context.policy.source_rows}")
    context.resolver.assert_static(full_source=False)
    _emit(context, events, phase="CONSTRUCT_COMPLETE",
          completed_countries=len(current),
          source_rows_processed=sum(
              entry["receipt"].country_rows for entry in current.values()),
          source_rows_expected=context.policy.source_rows,
          wall_seconds=time.monotonic() - started,
          analysis_authority_issued=False,
          query_executed=False)


def stage_prepare(context: RunnerContext, events: Path) -> None:
    _prepare_directories(context.paths)
    entries = _receipt_entries(context.paths, context.policy)
    _assert_no_unreceipted_artifacts(context.paths, entries)
    context.resolver.assert_static(full_source=False)
    selected = _selected_keys(context, entries)
    _emit(context, events, phase="PREPARE_START",
          selected_countries=list(selected),
          source_rows_expected=context.policy.source_rows,
          completed_countries=sorted(entries))
    states: dict[str, dict[str, Any]] = {}
    to_build: list[str] = []
    for key in selected:
        state = _existing_preparation_state(context, key)
        states[key] = state
        if state["state"] == "REUSE":
            _validate_country_carrier(context, entries[key])
            _emit(context, events, phase="PREPARATION_REUSED",
                  country_key=key,
                  country_rows=entries[key]["receipt"].country_rows,
                  release_identity=state["release"]["release_identity"],
                  completed_countries=len(entries),
                  source_rows_expected=context.policy.source_rows)
        else:
            to_build.append(key)
    if to_build:
        keys = _load_native_keys(context, entries)
        for key in to_build:
            entry = entries[key]
            carrier = entry["receipt"]
            _emit(context, events, phase="COUNTRY_PREPARE_START",
                  country_key=key, country_rows=carrier.country_rows,
                  source_rows_expected=context.policy.source_rows)
            projection = _projection_for_country(context, key, entry, keys)
            identity, pin = prepare_country_release(
                context.paths.root / entry["path"],
                carrier,
                projection,
                require_source_current=context.resolver.require_current,
                require_preparation_current=context.resolver.require_preparation_current,
                preparation_path=context.paths.preparation_path(key),
            )
            context.resolver.require_preparation_current()
            custody = _write_preparation_receipts(context, key, projection, carrier,
                                                 identity, pin)
            _emit(context, events, phase="COUNTRY_PREPARE_COMPLETE",
                  country_key=key,
                  country_rows=carrier.country_rows,
                  projection_identity=projection.cache_identity,
                  release_identity=identity.as_dict(),
                  preparation_sha256=custody["preparation_sha256"],
                  pin_sha256=custody["pin_sha256"],
                  authority_states=_authority_states(context.config),
                  completed_countries=len(entries),
                  source_rows_expected=context.policy.source_rows)
        del keys
    context.resolver.assert_static(full_source=False)
    _emit(context, events, phase="PREPARE_COMPLETE",
          prepared_countries=list(selected),
          built_countries=to_build,
          reused_countries=sorted(set(selected) - set(to_build)),
          authority_states=_authority_states(context.config),
          analysis_authority_issued=False,
          query_executed=False)


def stage_reopen(context: RunnerContext, events: Path) -> None:
    _prepare_directories(context.paths)
    entries = _receipt_entries(context.paths, context.policy)
    _assert_no_unreceipted_artifacts(context.paths, entries)
    context.resolver.assert_static(full_source=False)
    selected = _selected_keys(context, entries)
    keys = _load_native_keys(context, entries)
    countries: list[dict[str, Any]] = []
    for key in selected:
        entry = entries[key]
        carrier = entry["receipt"]
        state = _existing_preparation_state(context, key)
        _require(state["state"] == "REUSE", "PREPARATION_RECEIPT_REQUIRED", key)
        projection = _projection_for_country(context, key, entry, keys)
        _require(state["release"].get("projection_identity") == projection.cache_identity,
                 "REOPEN_PROJECTION_IDENTITY_DRIFT", key)
        identity, produced = prepare_country_release(
            context.paths.root / entry["path"],
            carrier,
            projection,
            require_source_current=context.resolver.require_current,
            require_preparation_current=context.resolver.require_preparation_current,
            preparation_path=context.paths.preparation_path(key),
            preparation_pin=state["pin"],
        )
        context.resolver.require_preparation_current()
        _require(identity.as_dict() == state["release"]["release_identity"],
                 "REOPEN_RELEASE_IDENTITY_PARITY_FAILURE", key)
        _require(produced == state["pin"], "REOPEN_PREPARATION_PIN_PARITY_FAILURE", key)
        preparation_bytes = _private_bytes(context.paths.preparation_path(key))
        _require(_sha256_bytes(preparation_bytes) == state["receipt"]["preparation_sha256"]
                 and len(preparation_bytes) == state["receipt"]["preparation_bytes"],
                 "REOPEN_PREPARATION_BYTES_PARITY_FAILURE", key)
        _require(state["release"]["authority_states"] == _authority_states(context.config),
                 "REOPEN_AUTHORITY_STATE_DRIFT", key)
        result = {
            "country_key": key,
            "country_rows": carrier.country_rows,
            "physical_sha256": carrier.sha256,
            "projection_identity": projection.cache_identity,
            "release_identity": identity.as_dict(),
            "release_parity": True,
            "preparation_pin_parity": True,
            "preparation_sha256": state["receipt"]["preparation_sha256"],
            "authority_states": _authority_states(context.config),
        }
        countries.append(result)
        _emit(context, events, phase="COUNTRY_REOPEN_COMPLETE",
              **result)
    summary = {
        "schema": REOPEN_SCHEMA,
        "at": _now(),
        "stage": "reopen",
        "source_id": context.policy.source_id,
        "source_sha256": context.policy.source_sha256,
        "config_file_sha256": context.policy.config_file_sha256,
        "config_canonical_sha256": context.policy.config_canonical_sha256,
        "codebook_sha256": context.policy.codebook_sha256,
        "decision_sha256": context.resolver.decision_sha256,
        "code_head": context.head,
        "country_count": len(countries),
        "source_rows": sum(item["country_rows"] for item in countries),
        "countries": countries,
        "all_release_identity_parity": True,
        "all_preparation_pin_parity": True,
        "authority_states": _authority_states(context.config),
        "analysis_authority_issued": False,
        "query_executed": False,
        "original_sav_reopened_by_reopener": False,
    }
    _atomic_replace(context.paths.reopen_summary, summary)
    _emit(context, events, phase="REOPEN_COMPLETE",
          country_count=len(countries),
          source_rows=summary["source_rows"],
          source_rows_expected=context.policy.source_rows,
          authority_states=summary["authority_states"],
          analysis_authority_issued=False,
          query_executed=False)


STAGES = {
    "preflight": stage_preflight,
    "construct": stage_construct,
    "prepare": stage_prepare,
    "reopen": stage_reopen,
}


def _process_tree_rss(pid: int) -> tuple[int, tuple[int, ...]]:
    raw = subprocess.check_output(["ps", "-axo", "pid=,ppid=,rss="], text=True)
    rows: dict[int, tuple[int, int]] = {}
    for line in raw.splitlines():
        parts = line.split()
        if len(parts) != 3:
            continue
        try:
            process, parent, rss_kb = map(int, parts)
        except ValueError:
            continue
        rows[process] = (parent, rss_kb * 1024)
    selected = {pid}
    changed = True
    while changed:
        changed = False
        for process, (parent, _rss) in rows.items():
            if parent in selected and process not in selected:
                selected.add(process)
                changed = True
    return sum(rows[process][1] for process in selected if process in rows), tuple(sorted(selected))


def _status_document(context: RunnerContext, *, phase: str,
                     source_rows_processed: int, source_rows_expected: int,
                     country_group: Iterable[str], completed: Iterable[str],
                     started: float, rss: int, peak_rss: int, free: int,
                     min_free: int, pid: int | None,
                     terminal: Mapping[str, Any] | None = None) -> dict[str, Any]:
    document = {
        "schema": STATUS_SCHEMA,
        "at": _now(),
        "stage": context.policy.source_id,
        "phase": phase,
        "pid": pid,
        "source_id": context.policy.source_id,
        "source_rows_processed": source_rows_processed,
        "source_rows_expected": source_rows_expected,
        "country_group": list(country_group),
        "completed_countries": list(completed),
        "completed_country_count": len(list(completed)),
        "elapsed_seconds": time.monotonic() - started,
        "process_tree_rss_bytes": rss,
        "peak_sampled_process_tree_rss_bytes": peak_rss,
        "disk_free_bytes": free,
        "min_disk_free_bytes": min_free,
        "reserve_bytes": DISK_RESERVE,
        "rss_cap_bytes": RSS_CAP,
        "no_wall_clock_timeout": True,
    }
    if terminal is not None:
        document.update(terminal)
    return document


def _read_events(path: Path, position: int) -> tuple[list[dict[str, Any]], int]:
    if not path.exists():
        return [], position
    with path.open("rb") as handle:
        handle.seek(position)
        chunk = handle.read()
        position = handle.tell()
    result = []
    for line in chunk.splitlines():
        try:
            item = json.loads(line)
        except Exception:
            continue
        if type(item) is dict:
            result.append(item)
    return result, position


def supervise(stage: str, policy: RunnerPolicy, paths: RunnerPaths, *,
              sample_seconds: float = 1.0) -> dict[str, Any]:
    _require(stage in STAGES, "UNKNOWN_RUNNER_STAGE", stage)
    _require(type(sample_seconds) in (int, float) and sample_seconds > 0,
             "INVALID_TELEMETRY_INTERVAL")
    _prepare_directories(paths)
    started = time.monotonic()
    disk0 = shutil.disk_usage(paths.root).free
    _require(disk0 >= DISK_RESERVE, "INSUFFICIENT_STARTUP_DISK_RESERVE", str(disk0))
    stamp = f"{os.getpid()}-{time.time_ns()}"
    events = paths.run / f"events-{stage}-{stamp}.jsonl"
    policy_path = paths.run / f"policy-{stage}-{stamp}.json"
    _save_new(policy_path, dataclasses.asdict(policy))
    _append_jsonl(paths.progress, {
        "at": _now(), "stage": policy.source_id, "phase": "RUN_STARTED",
        "runner_stage": stage, "code_head": policy.expected_head,
        "source_rows_expected": policy.source_rows,
        "disk_free_initial_bytes": disk0,
        "reserve_bytes": DISK_RESERVE,
        "rss_cap_bytes": RSS_CAP,
        "no_wall_clock_timeout": True,
    })
    process = subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve()), "_worker",
         stage, str(policy_path), str(events)],
        cwd=str(REPO),
        start_new_session=True,
    )
    last_stage = "STARTING"
    last_group: tuple[str, ...] = ()
    completed: list[str] = []
    completed_rows = 0
    batch_processed = 0
    source_expected = policy.source_rows
    max_rss = 0
    min_free = disk0
    event_pos = 0
    last_emit = 0.0
    aborted = None
    error_code = None
    error_detail = None
    status_context = None
    try:
        status_context = _load_context(policy, paths)
    except Exception:
        status_context = None
    while process.poll() is None:
        found, event_pos = _read_events(events, event_pos)
        for event in found:
            if event.get("phase") == "WORKER_ERROR":
                error_code = event.get("error_code")
                error_detail = event.get("error_detail")
            _append_jsonl(paths.progress, event)
            phase = str(event.get("phase") or "")
            if phase:
                last_stage = phase
            if event.get("source_rows") is not None:
                source_expected = int(event["source_rows"])
            group = event.get("country_keys")
            if type(group) in (list, tuple):
                last_group = tuple(str(item) for item in group)
            if event.get("country_key") is not None:
                key = str(event["country_key"])
                if key not in completed:
                    completed.append(key)
            if phase in ("COUNTRY_COMPLETE", "COUNTRY_REUSED",
                         "COUNTRY_PREPARE_COMPLETE", "PREPARATION_REUSED",
                         "COUNTRY_REOPEN_COMPLETE"):
                completed_rows += int(event.get("country_rows") or 0)
                batch_processed = 0
            if phase == "SOURCE_SCAN_PROGRESS":
                batch_processed = int(event.get("rows_processed") or 0)
            if phase == "CENSUS":
                source_expected = int(event.get("source_rows") or source_expected)
        rss, _pids = _process_tree_rss(process.pid)
        max_rss = max(max_rss, rss)
        free = shutil.disk_usage(paths.root).free
        min_free = min(min_free, free)
        processed = min(source_expected, completed_rows + batch_processed)
        telemetry = {
            "at": _now(), "stage": policy.source_id, "phase": "RESOURCE_SAMPLE",
            "runner_stage": stage, "current_phase": last_stage,
            "root_pid": process.pid,
            "source_rows_processed": processed,
            "source_rows_expected": source_expected,
            "country_group": list(last_group),
            "completed_countries": list(completed),
            "elapsed_seconds": time.monotonic() - started,
            "process_tree_rss_bytes": rss,
            "peak_sampled_process_tree_rss_bytes": max_rss,
            "disk_free_bytes": free,
            "min_disk_free_bytes": min_free,
            "reserve_bytes": DISK_RESERVE,
        }
        _append_jsonl(paths.progress, telemetry)
        if status_context is not None:
            _atomic_replace(paths.status, _status_document(
                status_context, phase=last_stage,
                source_rows_processed=processed,
                source_rows_expected=source_expected,
                country_group=last_group, completed=completed,
                started=started, rss=rss, peak_rss=max_rss,
                free=free, min_free=min_free, pid=process.pid))
        if rss > RSS_CAP:
            aborted = "PROCESS_TREE_RSS_6GIB"
        elif free < DISK_RESERVE:
            aborted = "SAFE_DISK_RESERVE_8GIB"
        if aborted:
            _append_jsonl(paths.progress, {
                "at": _now(), "stage": policy.source_id,
                "phase": "ORDERLY_STOP", "runner_stage": stage,
                "reason": aborted, "process_tree_rss_bytes": rss,
                "disk_free_bytes": free,
            })
            os.killpg(process.pid, signal.SIGTERM)
            break
        if time.monotonic() - last_emit >= 30:
            print(
                f"SRC35 {stage} phase={last_stage} "
                f"rows={processed}/{source_expected} "
                f"RSS={rss / 1024**2:.0f}MiB peak={max_rss / 1024**2:.0f}MiB "
                f"free={free / 1024**3:.2f}GiB",
                flush=True)
            last_emit = time.monotonic()
        time.sleep(sample_seconds)
    if aborted:
        try:
            code = process.wait(timeout=45)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            code = process.wait()
            aborted = aborted + "+WORKER_DID_NOT_STOP"
    else:
        code = process.wait()
    found, event_pos = _read_events(events, event_pos)
    for event in found:
        if event.get("phase") == "WORKER_ERROR":
            error_code = event.get("error_code")
            error_detail = event.get("error_detail")
        _append_jsonl(paths.progress, event)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    terminal = {
        "at": _now(), "stage": policy.source_id, "phase": "RUN_TERMINAL",
        "runner_stage": stage, "exit_code": code, "aborted": aborted,
        "error_code": error_code,
        "error_detail": error_detail,
        "peak_sampled_process_tree_rss_bytes": max_rss,
        "minimum_observed_disk_free_bytes": min_free,
        "cpu_user_seconds_children": usage.ru_utime,
        "cpu_system_seconds_children": usage.ru_stime,
        "wall_seconds": time.monotonic() - started,
        "source_rows_processed": min(source_expected, completed_rows + batch_processed),
        "source_rows_expected": source_expected,
        "completed_countries": list(completed),
        "completed_country_count": len(completed),
        "no_wall_clock_timeout": True,
    }
    _append_jsonl(paths.progress, terminal)
    if status_context is not None:
        _atomic_replace(paths.status, _status_document(
            status_context, phase="RUN_TERMINAL",
            source_rows_processed=min(source_expected, completed_rows + batch_processed),
            source_rows_expected=source_expected,
            country_group=last_group, completed=completed,
            started=started, rss=max_rss, peak_rss=max_rss,
            free=min_free, min_free=min_free, pid=None,
            terminal={"exit_code": code, "aborted": aborted,
                      "error_code": error_code}))
    try:
        events.unlink(missing_ok=True)
        policy_path.unlink(missing_ok=True)
    except OSError:
        pass
    return terminal


def _worker(stage: str, policy_path: Path, events_path: Path) -> int:
    os.umask(0o077)
    policy = RunnerPolicy.from_dict(json.loads(policy_path.read_text()))
    paths = RunnerPaths.from_root(policy.default_private_output)
    _prepare_directories(paths)
    lock_fd = os.open(paths.lock, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        os.close(lock_fd)
        _append_jsonl(events_path, {
            "at": _now(), "stage": policy.source_id, "phase": "WORKER_ERROR",
            "error_code": "ANOTHER_RUNNER_PROCESS_HOLDS_THE_LOCK",
        })
        return 1
    try:
        context = _load_context(policy, paths)
        STAGES[stage](context, events_path)
        return 0
    except Exception as exc:
        code = exc.code if isinstance(exc, RunnerError) else type(exc).__name__
        detail = (exc.detail if isinstance(exc, RunnerError) else str(exc))
        detail += "\n" + traceback.format_exc()
        _append_jsonl(events_path, {
            "at": _now(), "stage": policy.source_id,
            "phase": "WORKER_ERROR", "error_code": code,
            "error_detail": detail[:2000],
        })
        return 1
    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "_worker":
        if len(argv) != 4:
            raise SystemExit("usage: _worker STAGE POLICY_JSON EVENTS_JSONL")
        return _worker(argv[1], Path(argv[2]), Path(argv[3]))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=tuple(STAGES))
    parser.add_argument("--private-output", default=WVS7_POLICY.default_private_output)
    parser.add_argument("--config", default=WVS7_POLICY.config_path)
    parser.add_argument("--decision", default=WVS7_POLICY.decision_path)
    parser.add_argument("--codebook", default=WVS7_POLICY.codebook_path)
    parser.add_argument("--source", default=WVS7_POLICY.source_path)
    parser.add_argument("--expected-head", default=None)
    parser.add_argument("--country", type=int, action="append", default=None,
                        help="optional observed B_COUNTRY code; repeat to select a subset")
    parser.add_argument("--sample-seconds", type=float, default=1.0)
    args = parser.parse_args(argv)
    policy = dataclasses.replace(
        WVS7_POLICY,
        source_path=args.source,
        config_path=args.config,
        decision_path=args.decision,
        codebook_path=args.codebook,
        default_private_output=args.private_output,
        expected_head=args.expected_head,
        countries=tuple(args.country or ()),
    )
    paths = RunnerPaths.from_root(policy.default_private_output)
    try:
        terminal = supervise(args.stage, policy, paths,
                             sample_seconds=args.sample_seconds)
    except RunnerError as exc:
        print(json.dumps({"status": "REFUSED", "code": exc.code,
                          "detail": exc.detail}, sort_keys=True), flush=True)
        return 2
    print(json.dumps(terminal, sort_keys=True), flush=True)
    return 0 if terminal["exit_code"] == 0 and not terminal["aborted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
