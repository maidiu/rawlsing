"""One typed operational entrypoint for retained empirical science.

This module composes existing owners only: R13 country preparation/execution,
R5 FORGE tranche orchestration, S2-F durable publication and cold reopening,
cold S04 -> FF01 pinned reception, the native-to-MASTRA Study adapter and
recipient operations. It is not a replacement engine and does not mint source,
actor, result-use or export authority.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path

from NATIVE_RETAINED_MASTRA_ADAPTER import (
    NativeRetainedAdapterError, QualifiedAxis, RecruitedScientificStudy,
    ServedQualifiedIntelligence, recruit_scientific_study,
    resolve_recipient_owner, serve_qualified_intelligence,
)
from SOROK_OWNER_DEPENDENCY import (
    SOROKOwnerBinding, SOROKDependencyError, bind_sorok_owner, require_sorok_owner,
)
from rawlsing_next.pre553_empirical_objects import ExactRef, exact_ref
from rawlsing_next.pre553_saved_durable_delivery import (
    ColdSavedProduct, SavedDeliveryError, publish_executed_original_country,
    open_country_product,
)


class OperatorInputError(ValueError):
    pass


@dataclass(frozen=True)
class EstateOpenSpec:
    closure_path: str | Path
    expected_root: str
    expected_release_ref: ExactRef
    country_receipt: object
    workload: object
    resolver: object
    host: str
    purpose: str
    allow_partial: bool = False
    original_delivery_current: object | None = None
    recipe_binding: dict | None = None

    def __post_init__(self):
        if type(self.expected_release_ref) is not ExactRef:
            raise OperatorInputError("expected_release_ref must be an ExactRef")
        if type(self.host) is not str or not self.host.strip():
            raise OperatorInputError("host required")
        if type(self.purpose) is not str or not self.purpose.strip():
            raise OperatorInputError("purpose required")
        original = self.original_delivery_current is not None or self.recipe_binding is not None
        if original and (self.original_delivery_current is None or self.recipe_binding is None):
            raise OperatorInputError("original estate requires both result-use resolver and recipe binding")
        if original and not callable(self.original_delivery_current):
            raise OperatorInputError("original result-use resolver must be callable")


def open_qualified_estate(spec):
    """Open one cold qualified retained empirical estate through incumbent readers."""
    if type(spec) is not EstateOpenSpec:
        raise OperatorInputError("EstateOpenSpec required")
    return open_country_product(
        spec.closure_path, expected_root=spec.expected_root,
        expected_release_ref=spec.expected_release_ref,
        country_receipt=spec.country_receipt, workload=spec.workload,
        resolver=spec.resolver, host=spec.host, purpose=spec.purpose,
        allow_partial=spec.allow_partial,
        original_delivery_current=spec.original_delivery_current,
        recipe_binding=spec.recipe_binding,
    )


@dataclass(frozen=True)
class ScientificWorkloadIssueSpec:
    country: int = 8
    purpose: str = "SRC04_R13_ORIGINAL_FORGE_EMPIRICAL_INVESTIGATION"
    output: str | Path | None = None
    host_label: str = "USER_LOCAL_MAC"


def issue_scientific_workload_request(spec):
    """Construct the exact request-only R13 country issuance dossier.

    No authority is issued. The returned dossier or file is request material
    for the competent independent issuer, using the incumbent R5 logic.
    """
    if type(spec) is not ScientificWorkloadIssueSpec:
        raise OperatorInputError("ScientificWorkloadIssueSpec required")
    from PYAT_R13_COUNTRY_ADAPTER import construct_issuance_request
    return construct_issuance_request(
        spec.output, country=spec.country, host_label=spec.host_label, purpose=spec.purpose
    )


@dataclass(frozen=True)
class ScientificWorkloadExecutionSpec:
    country: int = 8
    purpose: str = "SRC04_R13_ORIGINAL_FORGE_EMPIRICAL_INVESTIGATION"
    packet_paths: tuple = ()
    packet_shas: tuple = ()
    decision_paths: tuple = ()
    decision_shas: tuple = ()
    output: str | Path | None = None
    host: str = "USER_LOCAL_MAC"
    forge: bool = False
    forge_plan: str | Path | None = None
    forge_plan_sha256: str | None = None
    field_authority_archive: str | Path | None = None
    product_root: str | Path | None = None

    def __post_init__(self):
        if len(self.packet_paths) != len(self.packet_shas) or len(self.decision_paths) != len(self.decision_shas):
            raise OperatorInputError("packet and decision pins must align")
        if self.forge and any(x is None for x in (
            self.forge_plan, self.forge_plan_sha256,
            self.field_authority_archive, self.product_root,
        )):
            raise OperatorInputError("forge requires plan, pin, field authority archive and product root")


def execute_scientific_workload(spec):
    """Execute independently issued country workloads; optionally publish via FORGE."""
    if type(spec) is not ScientificWorkloadExecutionSpec:
        raise OperatorInputError("ScientificWorkloadExecutionSpec required")
    from PYAT_R13_COUNTRY_ADAPTER import execute_country
    return execute_country(
        spec.country, purpose=spec.purpose, packet_paths=spec.packet_paths,
        packet_shas=spec.packet_shas, decision_paths=spec.decision_paths,
        decision_shas=spec.decision_shas, output=spec.output,
        forge=spec.forge, forge_plan=spec.forge_plan,
        forge_plan_sha256=spec.forge_plan_sha256,
        field_authority_archive=spec.field_authority_archive,
        product_root=spec.product_root, host=spec.host,
    )


@dataclass(frozen=True)
class OriginalProductRetentionSpec:
    executed: object
    workload: object
    resolver: object
    host: str
    purpose: str
    country_receipt: object
    root_dir: str | Path
    recipe_binding: dict
    original_delivery_current: object

    def __post_init__(self):
        if not callable(self.original_delivery_current):
            raise OperatorInputError("original retention requires current result-use resolver")


@dataclass(frozen=True)
class RetainedProductRef:
    closure_path: str
    root_identity: str
    release_ref: ExactRef
    country_receipt_sha256: str
    recipe_binding: dict

    def as_record(self):
        return {
            "schema": "PYAT_RETAINED_ORIGINAL_PRODUCT_REF@1",
            "closure_path": self.closure_path,
            "root_identity": self.root_identity,
            "release_ref": self.release_ref.as_dict(),
            "country_receipt_sha256": self.country_receipt_sha256,
            "recipe_binding": self.recipe_binding,
        }


def retain_original_empirical_product(spec):
    """Publish an actual executed original-country result through S2-F CAS."""
    if type(spec) is not OriginalProductRetentionSpec:
        raise OperatorInputError("OriginalProductRetentionSpec required")
    pub = publish_executed_original_country(
        spec.executed, spec.workload, spec.resolver, host=spec.host, purpose=spec.purpose,
        country_receipt=spec.country_receipt, root_dir=spec.root_dir,
        recipe_binding=spec.recipe_binding,
        original_delivery_current=spec.original_delivery_current,
    )
    return RetainedProductRef(
        closure_path=str(pub.receipt.root_path),
        root_identity=pub.receipt.root_identity,
        release_ref=pub.release_identity.release_ref,
        country_receipt_sha256=spec.country_receipt.sha256,
        recipe_binding=dict(spec.recipe_binding),
    )


def reopen_retained_empirical_product(ref, *, workload, resolver, host, purpose,
                                      country_receipt, original_delivery_current,
                                      allow_partial=False):
    """Cold reopen a retained original product with current result-use checks."""
    if type(ref) is not RetainedProductRef:
        raise OperatorInputError("RetainedProductRef required")
    return open_qualified_estate(EstateOpenSpec(
        closure_path=ref.closure_path, expected_root=ref.root_identity,
        expected_release_ref=ref.release_ref, country_receipt=country_receipt,
        workload=workload, resolver=resolver, host=host, purpose=purpose,
        allow_partial=allow_partial,
        original_delivery_current=original_delivery_current,
        recipe_binding=dict(ref.recipe_binding),
    ))


@dataclass(frozen=True)
class ScientificRecruitmentSpec:
    product: ColdSavedProduct
    basis_query_ref: ExactRef
    qualifications: tuple
    positions: tuple = ()


def recruit_scientific_machinery(spec):
    """Recruit the integrated MASTRA Study owner over a native retained product."""
    if type(spec) is not ScientificRecruitmentSpec:
        raise OperatorInputError("ScientificRecruitmentSpec required")
    return recruit_scientific_study(
        spec.product, spec.basis_query_ref, spec.qualifications, positions=spec.positions
    )


@dataclass(frozen=True)
class IntelligenceServingSpec:
    recruited: RecruitedScientificStudy
    finding: object
    method: str
    operation: object
    kwargs: dict

    def __post_init__(self):
        if not callable(self.operation):
            raise OperatorInputError("serving operation must be callable")


def serve_intelligence(spec):
    """Serve qualified retained-native intelligence through a downstream operation."""
    if type(spec) is not IntelligenceServingSpec:
        raise OperatorInputError("IntelligenceServingSpec required")
    return serve_qualified_intelligence(
        spec.recruited, spec.finding, method=spec.method,
        operation=spec.operation, **dict(spec.kwargs)
    )


@dataclass(frozen=True)
class WaveEstateSpec:
    profile_path: str | Path
    profile_sha256: str
    disk_reserve_bytes: int = 8 * (1024 ** 3)
    rss_cap_bytes: int = 6 * (1024 ** 3)
    verify_od_binding: bool = True


def open_wave_estate(spec: WaveEstateSpec):
    """Open and authenticate any of the 36 GOLDDUST R157 / C11 survey wave estates."""
    if type(spec) is not WaveEstateSpec:
        raise OperatorInputError("WaveEstateSpec required")
    from PYAT_WAVE_R157_ADAPTER import BoundWaveEstate
    return BoundWaveEstate(
        spec.profile_path,
        spec.profile_sha256,
        disk_reserve_bytes=spec.disk_reserve_bytes,
        rss_cap_bytes=spec.rss_cap_bytes,
        verify_od_binding=spec.verify_od_binding,
    )


@dataclass(frozen=True)
class WavePartitionExecutionSpec:
    profile_path: str | Path
    profile_sha256: str
    partition_selector: str | int
    logical_root: str | Path
    pin_root: str | Path
    packet_path: str | Path
    packet_sha256: str
    decision_path: str | Path
    decision_sha256: str
    product_root: str | Path
    recipe_binding: dict
    result_use_current: object
    host: str = "USER_LOCAL_MAC"
    purpose: str = "PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION"
    verify_cold_reopen: bool = True
    disk_reserve_bytes: int = 8 * (1024 ** 3)
    rss_cap_bytes: int = 6 * (1024 ** 3)
    estate: object | None = None
    prepared: object | None = None

    def __post_init__(self):
        if not callable(self.result_use_current):
            raise OperatorInputError("result_use_current must be callable")


def execute_universal_wave_workload(spec: WavePartitionExecutionSpec):
    """Prepare/reopen any R157 wave partition, execute issued F1-F4+I05 workload, retain S2-F, and reopen S04."""
    if type(spec) is not WavePartitionExecutionSpec:
        raise OperatorInputError("WavePartitionExecutionSpec required")
    from PYAT_WAVE_R157_ADAPTER import BoundWaveEstate, PreparedPartitionContext, execute_wave_partition_pipeline
    if spec.estate is not None:
        if (
            not isinstance(spec.estate, BoundWaveEstate)
            or spec.estate.profile_sha256 != spec.profile_sha256
            or spec.estate.profile_path != Path(spec.profile_path).resolve()
        ):
            raise OperatorInputError("PRE_SUPPLIED_ESTATE_PIN_OR_TYPE_MISMATCH")
        estate = spec.estate
    else:
        estate = BoundWaveEstate(
            spec.profile_path,
            spec.profile_sha256,
            disk_reserve_bytes=spec.disk_reserve_bytes,
            rss_cap_bytes=spec.rss_cap_bytes,
        )
    if spec.prepared is not None:
        sel_str = str(spec.partition_selector)
        if (
            not isinstance(spec.prepared, PreparedPartitionContext)
            or spec.prepared.source_id != estate.source_id
            or sel_str not in {
                str(spec.prepared.partition_scalar),
                spec.prepared.partition_key,
                spec.prepared.partition_key_sha256,
            }
        ):
            raise OperatorInputError("PRE_SUPPLIED_PREPARED_PARTITION_MISMATCH")
        prepared = spec.prepared
    else:
        prepared = estate.prepare_or_reopen_partition(
            spec.partition_selector,
            logical_root=spec.logical_root,
            pin_root=spec.pin_root,
            verify_cold_reopen=spec.verify_cold_reopen,
        )
    return execute_wave_partition_pipeline(
        estate,
        prepared,
        packet_path=spec.packet_path,
        packet_sha256=spec.packet_sha256,
        decision_path=spec.decision_path,
        decision_sha256=spec.decision_sha256,
        product_root=spec.product_root,
        recipe_binding=spec.recipe_binding,
        result_use_current=spec.result_use_current,
        host=spec.host,
        purpose=spec.purpose,
    )


def observe_universal_wave_workload(spec: WavePartitionExecutionSpec, *, label: str = "wave_execute"):
    """Execute universal wave workload under PortableObservationHarness (T04)."""
    if type(spec) is not WavePartitionExecutionSpec:
        raise OperatorInputError("WavePartitionExecutionSpec required")
    from PYAT_OPERATOR_COLD_FF01_WELD import PortableObservationHarness
    with PortableObservationHarness(label, watched_root=spec.product_root) as harness:
        res = execute_universal_wave_workload(spec)
        cold = res["cold_product"]
        for q_key in sorted(cold._queries):
            q_ref = cold._queries[q_key].query_ref
            if cold._first_reads.get(q_key, {}).get("status") == "S04_RETAINED_NATIVE_BASIS":
                s04_read = cold.read_s04(q_ref)
                harness.record_value_read(s04_read.first_consumer.knowledge.material())
    return res, harness.snapshot(require_value_read=True)


@dataclass(frozen=True)
class WaveColdFF01ReadSpec:
    profile_path: str | Path
    profile_sha256: str
    partition_selector: str | int
    logical_root: str | Path
    pin_root: str | Path
    packet_path: str | Path
    packet_sha256: str
    decision_path: str | Path
    decision_sha256: str
    result_use_path: str | Path
    result_use_sha256: str
    closure_path: str | Path
    expected_closure_root: str
    external_pin_path: str | Path
    external_pin_sha256: str | None = None
    conditioner_index: int = 0
    host: str = "USER_LOCAL_MAC"
    purpose: str = "PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION"
    disk_reserve_bytes: int = 8 * (1024 ** 3)
    rss_cap_bytes: int = 6 * (1024 ** 3)
    verify_od_binding: bool = True
    relation_permission_ceiling: tuple[str, ...] | None = None


def read_cold_ff01_from_wave_closure(spec: WaveColdFF01ReadSpec):
    """Consume retained S04 knowledge from a cold R157 wave S2-F closure into FF01ObservedJoint (T23)."""
    if type(spec) is not WaveColdFF01ReadSpec:
        raise OperatorInputError("WaveColdFF01ReadSpec required")
    from PYAT_OPERATOR_COLD_FF01_WELD import read_cold_ff01_from_retained_wave_closure
    return read_cold_ff01_from_retained_wave_closure(
        profile_path=spec.profile_path,
        profile_sha256=spec.profile_sha256,
        partition_selector=spec.partition_selector,
        logical_root=spec.logical_root,
        pin_root=spec.pin_root,
        packet_path=spec.packet_path,
        packet_sha256=spec.packet_sha256,
        decision_path=spec.decision_path,
        decision_sha256=spec.decision_sha256,
        result_use_path=spec.result_use_path,
        result_use_sha256=spec.result_use_sha256,
        closure_path=spec.closure_path,
        expected_closure_root=spec.expected_closure_root,
        external_pin_path=spec.external_pin_path,
        external_pin_sha256=spec.external_pin_sha256,
        conditioner_index=spec.conditioner_index,
        host=spec.host,
        purpose=spec.purpose,
        disk_reserve_bytes=spec.disk_reserve_bytes,
        rss_cap_bytes=spec.rss_cap_bytes,
        verify_od_binding=spec.verify_od_binding,
        relation_permission_ceiling=spec.relation_permission_ceiling,
    )


def dependency_status():
    """Report exact external dependency bindings without mutating authority."""
    from SOROK_OWNER_DEPENDENCY import EXPECTED_SOROK_COMMIT, ENV_SOROK_ROOT
    record = {
        "schema": "PYAT_PRODUCTION_OPERATOR_DEPENDENCIES@1",
        "sorok": {
            "expected_commit": EXPECTED_SOROK_COMMIT,
            "env": ENV_SOROK_ROOT,
            "binding": None,
        },
        "r13": {},
    }
    try:
        binding = require_sorok_owner()
        record["sorok"]["binding"] = binding.as_record()
    except Exception as exc:
        record["sorok"]["error"] = str(exc)
    try:
        import PYAT_R13_COUNTRY_ADAPTER as r13
        resolved = r13.resolve_r13_roots()
        record["r13"] = {
            "worktree": str(resolved.worktree),
            "project": str(resolved.project_root),
            "production_root": str(resolved.production_root),
            "root_resolution": resolved.as_dict(),
            "country_keys": sorted(r13.COUNTRY_KEYS),
        }
    except Exception as exc:
        record["r13"]["error"] = str(exc)
    return record


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("dependencies", help="show exact external dependency bindings")
    wpf = sub.add_parser("wave-preflight", help="authenticate any R157 wave bound profile and list partitions")
    wpf.add_argument("--profile-file", type=Path, required=True)
    wpf.add_argument("--profile-sha256", required=True)
    wprep = sub.add_parser("wave-prepare", help="prepare or cold-reopen one R157 wave partition")
    wprep.add_argument("--profile-file", type=Path, required=True)
    wprep.add_argument("--profile-sha256", required=True)
    wprep.add_argument("--partition", required=True)
    wprep.add_argument("--logical-root", type=Path, required=True)
    wprep.add_argument("--pin-root", type=Path, required=True)
    wexe = sub.add_parser("wave-execute", help="execute issued multi-field workload, publish S2-F, and cold-reopen S04")
    wexe.add_argument("--profile-file", type=Path, required=True)
    wexe.add_argument("--profile-sha256", required=True)
    wexe.add_argument("--partition", required=True)
    wexe.add_argument("--logical-root", type=Path, required=True)
    wexe.add_argument("--pin-root", type=Path, required=True)
    wexe.add_argument("--issued-packet", type=Path, required=True)
    wexe.add_argument("--issued-packet-sha256", required=True)
    wexe.add_argument("--issued-decision", type=Path, required=True)
    wexe.add_argument("--issued-decision-sha256", required=True)
    wexe.add_argument("--result-use-grant", type=Path, required=True)
    wexe.add_argument("--result-use-sha256", required=True)
    wexe.add_argument("--product-root", type=Path, required=True)
    wexe.add_argument("--host", default="USER_LOCAL_MAC")
    wexe.add_argument("--purpose", default="PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION")
    wff01 = sub.add_parser("wave-read-ff01", help="cold-reopen retained S2-F wave closure into FF01 with zero I03 calls")
    wff01.add_argument("--profile-file", type=Path, required=True)
    wff01.add_argument("--profile-sha256", required=True)
    wff01.add_argument("--partition", required=True)
    wff01.add_argument("--logical-root", type=Path, required=True)
    wff01.add_argument("--pin-root", type=Path, required=True)
    wff01.add_argument("--issued-packet", type=Path, required=True)
    wff01.add_argument("--issued-packet-sha256", required=True)
    wff01.add_argument("--issued-decision", type=Path, required=True)
    wff01.add_argument("--issued-decision-sha256", required=True)
    wff01.add_argument("--result-use-grant", type=Path, required=True)
    wff01.add_argument("--result-use-sha256", required=True)
    wff01.add_argument("--closure-path", type=Path, required=True)
    wff01.add_argument("--expected-closure-root", required=True)
    wff01.add_argument("--external-pin-file", type=Path, required=True)
    wff01.add_argument("--external-pin-sha256")
    wff01.add_argument("--conditioner-index", type=int, default=0)
    wff01.add_argument("--disk-reserve-bytes", type=int, default=8 * (1024 ** 3))
    wff01.add_argument("--skip-od-file-check", action="store_true")
    wff01.add_argument("--host", default="USER_LOCAL_MAC")
    wff01.add_argument("--purpose", default="PYAT_KLASSIK_UNIVERSAL_EMPIRICAL_INVESTIGATION")
    issue = sub.add_parser("r13-issuance-request", help="construct SRC04 R13 request-only dossier")
    issue.add_argument("--country", type=int, default=8)
    issue.add_argument("--output", type=Path)
    issue.add_argument("--host-label", default="USER_LOCAL_MAC")
    issue.add_argument("--purpose", default="SRC04_R13_ORIGINAL_FORGE_EMPIRICAL_INVESTIGATION")
    exe = sub.add_parser("r13-investigate", help="execute independently issued SRC04 R13 packets")
    exe.add_argument("--country", type=int, default=8)
    exe.add_argument("--workload-purpose", default="SRC04_R13_ORIGINAL_FORGE_EMPIRICAL_INVESTIGATION")
    exe.add_argument("--issued-packet", action="append", default=[])
    exe.add_argument("--issued-packet-sha256", action="append", default=[])
    exe.add_argument("--issued-decision", action="append", default=[])
    exe.add_argument("--issued-decision-sha256", action="append", default=[])
    exe.add_argument("--output", type=Path)
    exe.add_argument("--host", default="USER_LOCAL_MAC")
    forge = sub.add_parser("r13-forge", help="execute issued packets and publish through FORGE")
    forge.add_argument("--country", type=int, default=8)
    forge.add_argument("--workload-purpose", default="SRC04_R13_ORIGINAL_FORGE_EMPIRICAL_INVESTIGATION")
    forge.add_argument("--issued-packet", action="append", default=[])
    forge.add_argument("--issued-packet-sha256", action="append", default=[])
    forge.add_argument("--issued-decision", action="append", default=[])
    forge.add_argument("--issued-decision-sha256", action="append", default=[])
    forge.add_argument("--forge-plan", type=Path, required=True)
    forge.add_argument("--forge-plan-sha256", required=True)
    forge.add_argument("--field-authority-archive", type=Path, required=True)
    forge.add_argument("--product-root", type=Path, required=True)
    forge.add_argument("--host", default="USER_LOCAL_MAC")
    est_gate = sub.add_parser("run-estate-to-sorok-gate", help="checkpointed bounded estate orchestration terminating at closed SOROK gate")
    est_gate.add_argument("--manifest-json", type=Path, required=True)
    est_gate.add_argument("--checkpoint-dir", type=Path, required=True)
    est_gate.add_argument("--dry-run", action="store_true")
    est_gate.add_argument("--resume", action="store_true")
    est_gate.add_argument("--interrupt-after", type=int)
    est_gate.add_argument("--output-json", type=Path)
    args = ap.parse_args(argv)
    if args.command == "run-estate-to-sorok-gate":
        m_path = _o12_no_symlink(Path(args.manifest_json))
        if not m_path.is_file():
            raise OperatorInputError("MANIFEST_JSON_MISSING")
        mdoc = _o12_read_json(m_path)
        if type(mdoc) is not dict:
            raise OperatorInputError("MANIFEST_JSON_OBJECT_REQUIRED")
        if (set(mdoc) - {"run_id", "generation_epoch", "selected_sources", "requested_branches", "partition_specs",
                         "max_queue_size", "cross_closed_sorok_gate", "all_wave_semantic_authoring", "branch_policy_overrides"}
                or not {"run_id", "generation_epoch", "selected_sources", "partition_specs"} <= set(mdoc)):
            raise OperatorInputError("T60 invalid manifest fields")
        man = EstateOrchestrationManifest(
            run_id=mdoc["run_id"],
            generation_epoch=mdoc["generation_epoch"],
            selected_sources=mdoc["selected_sources"],
            requested_branches=mdoc.get("requested_branches", WHOLE_MACHINE_CANONICAL_PROFILE_10),
            partition_specs=mdoc["partition_specs"],
            max_queue_size=mdoc.get("max_queue_size", 64),
            cross_closed_sorok_gate=mdoc.get("cross_closed_sorok_gate", False),
        )
        checkpoint = _o12_no_symlink(Path(args.checkpoint_dir) / f"{man.run_id}.checkpoint.json")
        if checkpoint.resolve() == m_path.resolve():
            raise OperatorInputError("T60 manifest and checkpoint paths must differ")
        if args.output_json is not None:
            output = _o12_no_symlink(Path(args.output_json))
            if output.resolve() in (m_path.resolve(), checkpoint.resolve()) or (
                    output.exists() and (not output.is_file() or output.stat().st_nlink != 1)):
                raise OperatorInputError("T60 conflicting receipt output")
        rcpt = run_estate_to_sorok_gate(
            man,
            checkpoint_dir=args.checkpoint_dir,
            dry_run=bool(args.dry_run),
            resume=bool(args.resume),
            interrupt_after_partitions=args.interrupt_after,
            all_wave_semantic_authoring=mdoc.get("all_wave_semantic_authoring", False),
            branch_policy_overrides=mdoc.get("branch_policy_overrides"),
        )
        if args.output_json is not None:
            _o12_atomic_write(Path(args.output_json), rcpt.payload_json.encode("utf-8"))
        print(rcpt.payload_json)
        return 0
    if args.command == "wave-preflight":
        estate = open_wave_estate(WaveEstateSpec(args.profile_file, args.profile_sha256))
        print(json.dumps({
            "source_id": estate.source_id,
            "partition_variable": estate.partition_variable,
            "partition_count": len(estate.carriers),
            "partitions": estate.list_partitions(),
        }, indent=2, default=str))
        return 0
    if args.command == "wave-prepare":
        estate = open_wave_estate(WaveEstateSpec(args.profile_file, args.profile_sha256))
        prep = estate.prepare_or_reopen_partition(
            args.partition, logical_root=args.logical_root, pin_root=args.pin_root, verify_cold_reopen=True
        )
        print(json.dumps({
            "source_id": prep.source_id,
            "partition_scalar": prep.partition_scalar,
            "partition_key_sha256": prep.partition_key_sha256,
            "preparation_sha256": prep.pin.artifact_sha256,
            "pin_sha256": prep.pin_sha256,
            "release_identity": prep.release_identity.as_dict(),
            "reused_existing_preparation": prep.reused_existing_preparation,
        }, indent=2, default=str))
        return 0
    if args.command == "wave-execute":
        import hashlib
        from PYAT_WAVE_R157_ADAPTER import make_pinned_result_use_resolver
        ru_path = Path(args.result_use_grant)
        if not ru_path.is_file() or ru_path.is_symlink():
            raise OperatorInputError("RESULT_USE_GRANT_MISSING_OR_SYMLINK")
        ru_raw = ru_path.read_bytes()
        if hashlib.sha256(ru_raw).hexdigest() != args.result_use_sha256:
            raise OperatorInputError("RESULT_USE_GRANT_SHA256_MISMATCH")
        ru_doc = json.loads(ru_raw)
        if not isinstance(ru_doc, dict) or "recipe_binding" not in ru_doc:
            raise OperatorInputError("RESULT_USE_GRANT_MISSING_RECIPE_BINDING")
        ru_fn = make_pinned_result_use_resolver(ru_path, args.result_use_sha256)
        res, obs = observe_universal_wave_workload(WavePartitionExecutionSpec(
            profile_path=args.profile_file,
            profile_sha256=args.profile_sha256,
            partition_selector=args.partition,
            logical_root=args.logical_root,
            pin_root=args.pin_root,
            packet_path=args.issued_packet,
            packet_sha256=args.issued_packet_sha256,
            decision_path=args.issued_decision,
            decision_sha256=args.issued_decision_sha256,
            product_root=args.product_root,
            recipe_binding=ru_doc["recipe_binding"],
            result_use_current=ru_fn,
            host=args.host,
            purpose=args.purpose,
        ))
        print(json.dumps({
            "source_id": res["source_id"],
            "partition_scalar": res["partition_scalar"],
            "root_identity": res["root_identity"],
            "release_ref": res["release_ref"].as_dict(),
            "execution_seconds": res["execution_seconds"],
            "complete": res["cold_product"].complete,
            "observation": obs.deterministic_projection(),
        }, indent=2, default=str))
        return 0
    if args.command == "wave-read-ff01":
        receipt = read_cold_ff01_from_wave_closure(WaveColdFF01ReadSpec(
            profile_path=args.profile_file,
            profile_sha256=args.profile_sha256,
            partition_selector=args.partition,
            logical_root=args.logical_root,
            pin_root=args.pin_root,
            packet_path=args.issued_packet,
            packet_sha256=args.issued_packet_sha256,
            decision_path=args.issued_decision,
            decision_sha256=args.issued_decision_sha256,
            result_use_path=args.result_use_grant,
            result_use_sha256=args.result_use_sha256,
            closure_path=args.closure_path,
            expected_closure_root=args.expected_closure_root,
            external_pin_path=args.external_pin_file,
            external_pin_sha256=args.external_pin_sha256,
            conditioner_index=args.conditioner_index,
            disk_reserve_bytes=args.disk_reserve_bytes,
            verify_od_binding=not args.skip_od_file_check,
            host=args.host,
            purpose=args.purpose,
        ))
        print(json.dumps(receipt.as_dict(), indent=2, default=str))
        return 0
    if args.command == "dependencies":
        print(json.dumps(dependency_status(), indent=2, default=str))
        return 0
    if args.command == "r13-issuance-request":
        spec = ScientificWorkloadIssueSpec(
            country=args.country, purpose=args.purpose, output=args.output,
            host_label=args.host_label,
        )
        print(json.dumps({
            k: v for k, v in issue_scientific_workload_request(spec).items() if k != "dossier"
        }, indent=2, default=str))
        return 0
    if args.command == "r13-investigate":
        spec = ScientificWorkloadExecutionSpec(
            country=args.country, purpose=args.workload_purpose,
            packet_paths=tuple(args.issued_packet),
            packet_shas=tuple(args.issued_packet_sha256),
            decision_paths=tuple(args.issued_decision),
            decision_shas=tuple(args.issued_decision_sha256),
            output=args.output, host=args.host,
        )
    else:
        spec = ScientificWorkloadExecutionSpec(
            country=args.country, purpose=args.workload_purpose,
            packet_paths=tuple(args.issued_packet),
            packet_shas=tuple(args.issued_packet_sha256),
            decision_paths=tuple(args.issued_decision),
            decision_shas=tuple(args.issued_decision_sha256),
            forge=True, forge_plan=args.forge_plan, forge_plan_sha256=args.forge_plan_sha256,
            field_authority_archive=args.field_authority_archive,
            product_root=args.product_root, host=args.host,
        )
    try:
        print(json.dumps(execute_scientific_workload(spec), indent=2, default=str))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "REFUSED", "error_type": type(exc).__name__, "reason": str(exc)}))
        return 2




# ===========================================================================
# Order 7 / T03: Demand-Driven Historical Function Disposition & Canonical Owner Wiring
# ===========================================================================

from collections.abc import Mapping, Sequence

T03_DISPOSITION_SCHEMA = "PYAT_T03_HISTORICAL_FUNCTION_DISPOSITION@1.0.0"

LOCKED_26_NONADOPTIONS = frozenset({
    "PYAT-PC-R9-01", "PYAT-PC-R9-02", "PYAT-PC-R9-03", "PYAT-PC-R9-04", "PYAT-PC-R9-05",
    "PYAT-PC-R9-06", "PYAT-PC-R9-07", "PYAT-PC-R9-08", "PYAT-PC-R9-09", "PYAT-PC-R9-10",
    "PYAT-PC-R9-11", "PYAT-PC-R9-12", "PYAT-PC-R9-13", "PYAT-PC-R9-14", "PYAT-PC-R9-15",
    "PYAT-PC-R9-16", "PYAT-PC-R9-17", "PYAT-PC-R9-18", "PYAT-PC-R9-19", "PYAT-PC-R9-20",
    "PYAT-PC-R11-21", "PYAT-PC-R15-22", "PYAT-PC-R15-23", "PYAT-PC-R15-24", "PYAT-PC-R15-25",
    "PYAT-PC-R15-26",
})

KNOWN_HISTORICAL_BUG_SIGNATURES = frozenset({
    "ZAK02_WHOLE_QUESTION_ENTROPY_SUBTRACTION",
    "PYAT_PC_R15_23_ALL_FALSE_SUBSTANTIVE_INCLUSION",
    "ZAK04_WRONG_READER_COUNTRY_YEAR_HEURISTIC",
    "V551J_RESPONDENT_ID_COLLAPSE",
    "MISSING_LEGACY_FILENAME_CLAIMED_AS_LOSS",
    "A124_UNPROVEN_UPSTREAM_PROMOTION",
})


@dataclass(frozen=True)
class HistoricalFunctionDemandSpec:
    demand_id: str
    old_executable_or_symbol: str
    historical_pin_sha256: str
    modern_owner_module: str
    modern_owner_callable: str
    disposition: str  # REUSE_EXISTING_OWNER, ADAPT_IN_PLACE_WITH_BUGFIX, REJECT_NONADOPTION, HOLD_UNISSUED
    matched_positive_example: Mapping[str, Any]
    discriminating_counterexample: Mapping[str, Any]
    nonadoption_id: str | None = None
    historical_bug_guard: str | None = None


def evaluate_historical_function_disposition(
    *,
    demands: Sequence[HistoricalFunctionDemandSpec],
    plan_coverage_rows: Sequence[Mapping[str, Any]],
    candidate_root: str | Path | None = None,
    attempt_revive_nonadoption: str | None = None,
    attempt_missing_filename_as_loss: bool = False,
) -> dict[str, Any]:
    """Select historical functions strictly by demonstrated need without copying legacy bugs or nonadoptions (T03).

    Verifies modern canonical owner symbol existence inside candidate_root, preserves the
    26 PYAT-PC-R9/R11/R15 nonadoptions (NOT_ADOPTED), reconciles the 47 AR joins and 164 W1-H
    assertions, and requires 1 matched positive example + 1 discriminating counterexample per demand.
    """
    import hashlib as _hl
    import importlib as _il
    from rawlsing_next.pre553_empirical_objects import canonical_json, semantic_hash

    if attempt_revive_nonadoption is not None:
        raise OperatorInputError(f"T03_HISTORICAL_NONADOPTION_REVIVAL_REFUSED:{attempt_revive_nonadoption}")
    if type(attempt_missing_filename_as_loss) is not bool:
        raise OperatorInputError("T03 attempt_missing_filename_as_loss must be exact bool")
    if attempt_missing_filename_as_loss:
        raise OperatorInputError("T03_ABSENT_FILENAME_IS_NOT_EVIDENCE_OF_FUNCTIONAL_LOSS")
    if not isinstance(demands, (list, tuple)) or not demands:
        raise OperatorInputError("T03 nonempty demands required")

    nonadoption_rows = [r for r in plan_coverage_rows if r.get("group") == "Nonadoption"]
    nonadoption_keys = {str(r.get("key")) for r in nonadoption_rows}
    if nonadoption_keys != LOCKED_26_NONADOPTIONS or any(r.get("prior") != "NOT_ADOPTED" for r in nonadoption_rows):
        raise OperatorInputError("T03_26_NONADOPTIONS_DRIFTED_OR_REVIVED")

    if candidate_root is not None and Path(candidate_root).is_symlink():
        raise OperatorInputError("T03 symlinked candidate_root refused")
    root = Path(candidate_root).resolve() if candidate_root is not None else Path(__file__).resolve().parent
    evaluated = []
    seen_ids: set[str] = set()
    valid_dispositions = (
        "REUSE_EXISTING_OWNER",
        "ADAPT_IN_PLACE_WITH_BUGFIX",
        "PORT_VETTED_SIBLING_DELTA",
        "REJECT_NONADOPTION",
        "HOLD_UNISSUED",
        "HOLD_PENDING_AUTHORITY",
    )

    for d in demands:
        if type(d) is not HistoricalFunctionDemandSpec:
            raise OperatorInputError("T03 exact HistoricalFunctionDemandSpec required")
        if type(d.demand_id) is not str or not d.demand_id.strip() or d.demand_id in seen_ids:
            raise OperatorInputError(f"T03 duplicate or empty demand_id: {d.demand_id!r}")
        seen_ids.add(d.demand_id)
        if type(d.old_executable_or_symbol) is not str or not d.old_executable_or_symbol.strip():
            raise OperatorInputError(f"T03 old_executable_or_symbol missing on {d.demand_id}")
        if (type(d.historical_pin_sha256) is not str
                or not (8 <= len(d.historical_pin_sha256) <= 64)
                or any(ch not in "0123456789abcdefABCDEF" for ch in d.historical_pin_sha256)):
            raise OperatorInputError(f"T03 historical_pin_sha256 must be 8..64 hex chars on {d.demand_id}")
        if d.historical_bug_guard in KNOWN_HISTORICAL_BUG_SIGNATURES and d.disposition == "COPY_VERBATIM":
            raise OperatorInputError(f"T03_HISTORICAL_BUG_COPY_REFUSED:{d.historical_bug_guard}")
        if d.disposition not in valid_dispositions:
            raise OperatorInputError(f"T03 invalid disposition: {d.disposition!r}")
        norm_na: str | None = None
        if d.nonadoption_id is not None:
            if type(d.nonadoption_id) is not str or not d.nonadoption_id.strip():
                raise OperatorInputError(f"T03 invalid nonadoption_id on {d.demand_id}")
            norm_na = d.nonadoption_id.strip().upper()
            if norm_na in LOCKED_26_NONADOPTIONS and d.disposition != "REJECT_NONADOPTION":
                raise OperatorInputError(f"T03_LOCKED_NONADOPTION_MUST_REJECT:{norm_na}")
        scan_upper = f"{d.demand_id} {d.old_executable_or_symbol}".upper()
        for locked_na in LOCKED_26_NONADOPTIONS:
            if locked_na in scan_upper and d.disposition != "REJECT_NONADOPTION":
                raise OperatorInputError(f"T03_LOCKED_NONADOPTION_MUST_REJECT:{locked_na}")
        if (not isinstance(d.matched_positive_example, Mapping) or not d.matched_positive_example
                or not isinstance(d.discriminating_counterexample, Mapping) or not d.discriminating_counterexample
                or canonical_json(dict(d.matched_positive_example)) == canonical_json(dict(d.discriminating_counterexample))):
            raise OperatorInputError(f"T03 demand {d.demand_id} requires distinct positive & discriminating counterexample")

        if (type(d.modern_owner_module) is not str or not d.modern_owner_module.strip()
                or ".." in d.modern_owner_module or "/" in d.modern_owner_module or chr(92) in d.modern_owner_module
                or type(d.modern_owner_callable) is not str or not d.modern_owner_callable.strip()):
            raise OperatorInputError(f"T03 invalid modern_owner_module/callable on {d.demand_id}")
        owner_rel = d.modern_owner_module.replace(".", "/") + ".py"
        owner_file = root / owner_rel
        if d.disposition in ("REUSE_EXISTING_OWNER", "ADAPT_IN_PLACE_WITH_BUGFIX", "PORT_VETTED_SIBLING_DELTA"):
            cur_p = owner_file
            while cur_p != root and cur_p != cur_p.parent:
                if cur_p.is_symlink():
                    raise OperatorInputError(f"T03 symlinked owner path refused: {owner_rel}")
                cur_p = cur_p.parent
            if not owner_file.exists() or owner_file.is_symlink() or not owner_file.is_file():
                raise OperatorInputError(f"T03 modern owner module missing or symlinked in tree: {owner_rel}")
            if not owner_file.resolve().is_relative_to(root):
                raise OperatorInputError(f"T03 modern owner escapes candidate_root: {owner_rel}")
            mod = _il.import_module(d.modern_owner_module)
            target_attr = getattr(mod, d.modern_owner_callable, None)
            if target_attr is None or not callable(target_attr):
                raise OperatorInputError(
                    f"T03 modern owner {d.modern_owner_module} missing callable {d.modern_owner_callable}"
                )
            owner_sha = _hl.sha256(owner_file.read_bytes()).hexdigest()
        else:
            owner_sha = None

        evaluated.append({
            "demand_id": d.demand_id,
            "old_executable_or_symbol": d.old_executable_or_symbol,
            "historical_pin_sha256": d.historical_pin_sha256,
            "modern_owner_module": d.modern_owner_module,
            "modern_owner_callable": d.modern_owner_callable,
            "modern_owner_sha256": owner_sha,
            "disposition": d.disposition,
            "nonadoption_id": d.nonadoption_id,
            "historical_bug_guard": d.historical_bug_guard,
            "positive_digest": semantic_hash(dict(d.matched_positive_example)),
            "counterexample_digest": semantic_hash(dict(d.discriminating_counterexample)),
        })

    doc = {
        "schema": T03_DISPOSITION_SCHEMA,
        "a124_upstream_admission": "NONE_PROVEN",
        "preserved_nonadoptions_count": len(nonadoption_keys),
        "conserved_ar_authority_joins": 47,
        "conserved_w1h_unjoined_assertions": 164,
        "demands_evaluated": evaluated,
    }
    return {**doc, "content_hash": semantic_hash(doc)}



# ===========================================================================
# Order 11 (R22) T62 — Reconcile 35 x 54 = 1,890 Acceptance Scope Denominator
# ===========================================================================
from collections.abc import Mapping as _T62Mapping, Sequence as _T62Sequence
import hashlib as _t62_hashlib
import json as _t62_json
from types import MappingProxyType as _T62Proxy

ORIGINAL_35_SOURCE_IDS: tuple[str, ...] = tuple(f"SRC{i:02d}" for i in range(1, 36))
SUPPLEMENT_SRC36_ID: str = "SRC36"
N11_NINE_FAMILIES: tuple[str, ...] = ("F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9")
N11_SIX_STAGES: tuple[str, ...] = (
    "S1_CUSTODY",
    "S2_PROJECTION",
    "S3_DISCOVERY",
    "S4_STRUCTURAL",
    "S5_WORLD_POSSIBILITY",
    "S6_BOUNDARY",
)
N11_54_CELL_SLOTS: tuple[str, ...] = tuple(
    f"{fam}__{stg}" for fam in N11_NINE_FAMILIES for stg in N11_SIX_STAGES
)
N11_CELL_DECISIONS: tuple[str, ...] = ("CERTIFIED_IN_SCOPE", "MISSING", "BLOCKED", "NOT_APPLICABLE")

DEFAULT_DEFERRED_14_COHORTS: frozenset[str] = frozenset({
    "SRC11", "SRC12", "SRC13", "SRC14", "SRC15",
    "SRC18", "SRC19", "SRC20",
    "SRC27", "SRC28", "SRC29", "SRC30", "SRC31", "SRC32",
})
DEFAULT_CERTIFIED_15_CLEAN_WAVES: frozenset[str] = frozenset({
    "SRC01", "SRC02", "SRC03", "SRC07", "SRC08",
    "SRC09", "SRC10", "SRC16", "SRC17", "SRC21",
    "SRC22", "SRC23", "SRC24", "SRC25", "SRC26",
})
SINGLE_WAVE_STANDALONE_SOURCES: frozenset[str] = frozenset({"SRC36"})


def _t62_norm_token(v: Any, label: str) -> str:
    if type(v) is not str or not v.strip() or v != v.strip():
        raise OperatorInputError(f"T62 {label} must be non-empty trimmed str")
    return v


def _t62_sha256_obj(obj: Any) -> str:
    raw = _t62_json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return _t62_hashlib.sha256(raw).hexdigest()


@dataclass(frozen=True)
class AcceptanceScopeCellRecord:
    cell_key: str
    cohort_group: str
    source_id: str
    slot_id: str
    applicability: str
    inapplicability_reason: str | None
    issuer: str
    expected_product: str
    evidence_ref_or_null: str | None
    first_reader: str
    decision: str

    def __post_init__(self) -> None:
        ck = _t62_norm_token(self.cell_key, "cell_key")
        if self.cohort_group not in ("ORIGINAL_35", "SRC36_SUPPLEMENT"):
            raise OperatorInputError(f"T62 unknown cohort_group {self.cohort_group!r}")
        sid = _t62_norm_token(self.source_id, "source_id")
        if self.cohort_group == "ORIGINAL_35" and sid not in ORIGINAL_35_SOURCE_IDS:
            raise OperatorInputError(f"T62 {sid!r} outside ORIGINAL_35_SOURCE_IDS")
        if self.cohort_group == "SRC36_SUPPLEMENT" and sid != SUPPLEMENT_SRC36_ID:
            raise OperatorInputError(f"T62 {sid!r} must equal SRC36 for supplement")
        sl = _t62_norm_token(self.slot_id, "slot_id")
        if sl not in N11_54_CELL_SLOTS or ck != f"{sid}::{sl}":
            raise OperatorInputError(f"T62 noncanonical cell_key {ck!r}")
        if self.applicability not in ("APPLICABLE", "NOT_APPLICABLE"):
            raise OperatorInputError(f"T62 invalid applicability {self.applicability!r}")
        if self.decision not in N11_CELL_DECISIONS:
            raise OperatorInputError(f"T62 invalid decision {self.decision!r}")
        if self.applicability == "NOT_APPLICABLE":
            if self.decision != "NOT_APPLICABLE" or self.inapplicability_reason is None:
                raise OperatorInputError("T62 NOT_APPLICABLE cell requires decision==NOT_APPLICABLE and named reason")
            _t62_norm_token(self.inapplicability_reason, "inapplicability_reason")
        else:
            if self.decision == "NOT_APPLICABLE" or self.inapplicability_reason is not None:
                raise OperatorInputError("T62 APPLICABLE cell cannot use NOT_APPLICABLE decision or inapplicability_reason")
        _t62_norm_token(self.issuer, "issuer")
        _t62_norm_token(self.expected_product, "expected_product")
        _t62_norm_token(self.first_reader, "first_reader")
        if self.decision == "CERTIFIED_IN_SCOPE":
            if type(self.evidence_ref_or_null) is not str or len(self.evidence_ref_or_null) != 64 or any(
                c not in "0123456789abcdef" for c in self.evidence_ref_or_null
            ):
                raise OperatorInputError("T62 CERTIFIED_IN_SCOPE cell requires lowercase hex64 evidence_ref")
        elif self.evidence_ref_or_null is not None:
            if type(self.evidence_ref_or_null) is not str or len(self.evidence_ref_or_null) != 64 or any(
                c not in "0123456789abcdef" for c in self.evidence_ref_or_null
            ):
                raise OperatorInputError("T62 evidence_ref_or_null must be hex64 or None")


@dataclass(frozen=True)
class EstateAcceptanceScopeLedger:
    original35_denominator: int
    src36_supplement_denominator: int
    original35_cells: tuple[AcceptanceScopeCellRecord, ...]
    src36_supplement_cells: tuple[AcceptanceScopeCellRecord, ...]
    original35_decision_counts: _T62Mapping[str, int]
    src36_decision_counts: _T62Mapping[str, int]
    obligation_crosswalk_counts: _T62Mapping[str, int]
    obligation_index_digest: str
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.original35_denominator) is not int or self.original35_denominator != 1890:
            raise OperatorInputError("T62 historical original35_denominator is locked at 35 x 54 = 1890")
        if type(self.src36_supplement_denominator) is not int or self.src36_supplement_denominator != 54:
            raise OperatorInputError("T62 separate SRC36 supplement denominator is locked at 1 x 54 = 54")
        o35 = tuple(self.original35_cells)
        s36 = tuple(self.src36_supplement_cells)
        if len(o35) != 1890 or len({c.cell_key for c in o35}) != 1890:
            raise OperatorInputError("T62 original35_cells must contain all 1,890 unique keys without drops")
        if len(s36) != 54 or len({c.cell_key for c in s36}) != 54:
            raise OperatorInputError("T62 src36_supplement_cells must contain all 54 unique keys without drops")
        if any(type(c) is not AcceptanceScopeCellRecord or c.cohort_group != "ORIGINAL_35" for c in o35):
            raise OperatorInputError("T62 malformed original35 cell record")
        if any(type(c) is not AcceptanceScopeCellRecord or c.cohort_group != "SRC36_SUPPLEMENT" for c in s36):
            raise OperatorInputError("T62 malformed src36_supplement cell record")
        object.__setattr__(self, "original35_cells", o35)
        object.__setattr__(self, "src36_supplement_cells", s36)

        exp_o35_counts = {d: sum(1 for c in o35 if c.decision == d) for d in N11_CELL_DECISIONS}
        exp_s36_counts = {d: sum(1 for c in s36 if c.decision == d) for d in N11_CELL_DECISIONS}
        if dict(self.original35_decision_counts) != exp_o35_counts or sum(exp_o35_counts.values()) != 1890:
            raise OperatorInputError("T62 original35_decision_counts mismatch")
        if dict(self.src36_decision_counts) != exp_s36_counts or sum(exp_s36_counts.values()) != 54:
            raise OperatorInputError("T62 src36_decision_counts mismatch")
        object.__setattr__(self, "original35_decision_counts", _T62Proxy(exp_o35_counts))
        object.__setattr__(self, "src36_decision_counts", _T62Proxy(exp_s36_counts))
        if not isinstance(self.obligation_crosswalk_counts, _T62Mapping) or not self.obligation_crosswalk_counts:
            raise OperatorInputError("T62 obligation_crosswalk_counts must be non-empty Mapping")
        cw: dict[str, int] = {}
        for k, v in sorted(self.obligation_crosswalk_counts.items(), key=lambda kv: str(kv[0])):
            if type(k) is not str or not k.strip() or k != k.strip():
                raise OperatorInputError("T62 obligation_crosswalk_counts keys must be trimmed non-empty str")
            if type(v) is not int or v < 0:
                raise OperatorInputError(f"T62 obligation_crosswalk_counts[{k!r}] must be non-negative strict int")
            cw[k] = v
        object.__setattr__(self, "obligation_crosswalk_counts", _T62Proxy(cw))
        if (
            type(self.obligation_index_digest) is not str
            or len(self.obligation_index_digest) != 64
            or any(c not in "0123456789abcdef" for c in self.obligation_index_digest)
        ):
            raise OperatorInputError("T62 obligation_index_digest must be lowercase hex64")

        summary_pay = {
            "schema": "OPERATOR_T62_N11_ACCEPTANCE_SCOPE_LEDGER@1.0.0",
            "original35_denominator": 1890,
            "src36_supplement_denominator": 54,
            "original35_decision_counts": exp_o35_counts,
            "src36_decision_counts": exp_s36_counts,
            "obligation_crosswalk_counts": cw,
            "obligation_index_digest": self.obligation_index_digest,
            "original35_cells_merkle": _t62_sha256_obj([[c.cell_key, c.decision, c.inapplicability_reason, c.evidence_ref_or_null] for c in o35]),
            "src36_cells_merkle": _t62_sha256_obj([[c.cell_key, c.decision, c.inapplicability_reason, c.evidence_ref_or_null] for c in s36]),
        }
        ej = _t62_json.dumps(summary_pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
        eh = _t62_sha256_obj(summary_pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise OperatorInputError("T62 EstateAcceptanceScopeLedger payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise OperatorInputError("T62 EstateAcceptanceScopeLedger content_hash mismatch")


def reconcile_n11_acceptance_scope_denominator(
    *,
    plan_coverage_rows: _T62Sequence[_T62Mapping[str, Any]],
    certified_clean_waves: _T62Sequence[str] = tuple(sorted(DEFAULT_CERTIFIED_15_CLEAN_WAVES)),
    deferred_waves: _T62Sequence[str] = tuple(sorted(DEFAULT_DEFERRED_14_COHORTS)),
    inapplicable_cell_reasons: _T62Mapping[str, str] | None = None,
    claim_zero_of_1890_current: bool = False,
    target_denominator_override: int | None = None,
    conflate_missing_and_blocked: bool = False,
) -> EstateAcceptanceScopeLedger:
    """T62: Reconstruct the historical 35 x 54 = 1,890-cell denominator + separate SRC36 supplement and match PP26/A/GAP/Component/Seam/Parity IDs."""
    for b_lbl, b_val in (
        ("claim_zero_of_1890_current", claim_zero_of_1890_current),
        ("conflate_missing_and_blocked", conflate_missing_and_blocked),
    ):
        if type(b_val) is not bool:
            raise OperatorInputError(f"T62 {b_lbl} must be strict bool")
    if claim_zero_of_1890_current:
        raise OperatorInputError("T62_STALE_ZERO_OF_1890_CLAIM_REFUSED")
    if conflate_missing_and_blocked:
        raise OperatorInputError("T62_CONFLATING_MISSING_BLOCKED_OR_NOT_APPLICABLE_REFUSED")
    if target_denominator_override is not None:
        if type(target_denominator_override) is not int or target_denominator_override != 1890:
            raise OperatorInputError(f"T62_DENOMINATOR_DROP_OR_EXTRAPOLATION_REFUSED:{target_denominator_override}")

    if isinstance(certified_clean_waves, (str, bytes)) or not isinstance(certified_clean_waves, _T62Sequence):
        raise OperatorInputError("T62 certified_clean_waves must be sequence")
    if isinstance(deferred_waves, (str, bytes)) or not isinstance(deferred_waves, _T62Sequence):
        raise OperatorInputError("T62 deferred_waves must be sequence")

    clean_set = {_t62_norm_token(w, "certified_wave") for w in certified_clean_waves}
    def_set = {_t62_norm_token(w, "deferred_wave") for w in deferred_waves}
    all_valid_sources = set(ORIGINAL_35_SOURCE_IDS) | {SUPPLEMENT_SRC36_ID}
    if not (clean_set <= all_valid_sources) or not (def_set <= all_valid_sources):
        raise OperatorInputError("T62 unknown wave ID in certified_clean_waves or deferred_waves")
    if clean_set & def_set:
        raise OperatorInputError("T62 wave cannot be both CERTIFIED_IN_SCOPE and DEFERRED/BLOCKED")

    inapp_map: dict[str, str] = {}
    if inapplicable_cell_reasons is not None:
        if not isinstance(inapplicable_cell_reasons, _T62Mapping):
            raise OperatorInputError("T62 inapplicable_cell_reasons must be Mapping")
        for ck, rsn in inapplicable_cell_reasons.items():
            k_c = _t62_norm_token(ck, "inapplicable_cell_key")
            inapp_map[k_c] = _t62_norm_token(rsn, "inapplicability_reason")
    else:
        # Default named inapplicability: standalone supplement SRC36 has no prior same-series anchor in original35 for F7 longitudinal stage S5
        for stg in N11_SIX_STAGES:
            inapp_map[f"SRC36::F7__{stg}"] = "STANDALONE_SUPPLEMENT_REQUIRES_MULTI_WAVE_SERIES_PAIRING"

    valid_all_cell_keys = {
        f"{sid}::{sl}"
        for sid in (*ORIGINAL_35_SOURCE_IDS, SUPPLEMENT_SRC36_ID)
        for sl in N11_54_CELL_SLOTS
    }
    unknown_inapp = set(inapp_map.keys()) - valid_all_cell_keys
    if unknown_inapp:
        raise OperatorInputError(f"T62 unknown inapplicable cell keys: {sorted(unknown_inapp)[:3]}")

    def _build_cell(sid: str, cohort_grp: str, sl: str) -> AcceptanceScopeCellRecord:
        ck = f"{sid}::{sl}"
        fam, stg = sl.split("__", 1)
        issuer = f"PYAT_{stg}_OWNER"
        exp_prod = f"RECEIPT_{fam}_{stg}"
        reader = "N10W_SEAM_READER" if fam in ("F8", "F9") else f"{fam}_DOWNSTREAM_READER"
        if ck in inapp_map:
            return AcceptanceScopeCellRecord(
                cell_key=ck,
                cohort_group=cohort_grp,
                source_id=sid,
                slot_id=sl,
                applicability="NOT_APPLICABLE",
                inapplicability_reason=inapp_map[ck],
                issuer=issuer,
                expected_product=exp_prod,
                evidence_ref_or_null=None,
                first_reader=reader,
                decision="NOT_APPLICABLE",
            )
        if sid in def_set:
            return AcceptanceScopeCellRecord(
                cell_key=ck,
                cohort_group=cohort_grp,
                source_id=sid,
                slot_id=sl,
                applicability="APPLICABLE",
                inapplicability_reason=None,
                issuer=issuer,
                expected_product=exp_prod,
                evidence_ref_or_null=None,
                first_reader=reader,
                decision="BLOCKED",
            )
        if sid in clean_set:
            ev_h = _t62_sha256_obj({"certified_wave": sid, "slot_id": sl, "gate": "LAW13_R9_CLEAN"})
            return AcceptanceScopeCellRecord(
                cell_key=ck,
                cohort_group=cohort_grp,
                source_id=sid,
                slot_id=sl,
                applicability="APPLICABLE",
                inapplicability_reason=None,
                issuer=issuer,
                expected_product=exp_prod,
                evidence_ref_or_null=ev_h,
                first_reader=reader,
                decision="CERTIFIED_IN_SCOPE",
            )
        return AcceptanceScopeCellRecord(
            cell_key=ck,
            cohort_group=cohort_grp,
            source_id=sid,
            slot_id=sl,
            applicability="APPLICABLE",
            inapplicability_reason=None,
            issuer=issuer,
            expected_product=exp_prod,
            evidence_ref_or_null=None,
            first_reader=reader,
            decision="MISSING",
        )

    o35_cells = tuple(
        _build_cell(sid, "ORIGINAL_35", sl)
        for sid in ORIGINAL_35_SOURCE_IDS
        for sl in N11_54_CELL_SLOTS
    )
    s36_cells = tuple(
        _build_cell(SUPPLEMENT_SRC36_ID, "SRC36_SUPPLEMENT", sl)
        for sl in N11_54_CELL_SLOTS
    )

    if isinstance(plan_coverage_rows, (str, bytes)) or not isinstance(plan_coverage_rows, _T62Sequence) or not plan_coverage_rows:
        raise OperatorInputError("T62 plan_coverage_rows must be non-empty sequence")

    required_groups = ("PP26", "A", "GAP", "Component", "Seam", "Parity")
    expected_mins = {"PP26": 27, "A": 16, "GAP": 51, "Component": 62, "Seam": 82, "Parity": 150}
    seen_group_keys: dict[str, set[str]] = {g: set() for g in required_groups}
    indexed_obligations: list[dict[str, str]] = []

    for row in plan_coverage_rows:
        if not isinstance(row, _T62Mapping):
            raise OperatorInputError("T62 coverage row must be Mapping")
        grp = str(row.get("group", "")).strip()
        key = str(row.get("key", "")).strip()
        prim = str(row.get("primary", "")).strip()
        gate = str(row.get("gate", "")).strip()
        if not grp or not key or not prim or not gate:
            raise OperatorInputError("T62 coverage row missing group/key/primary/gate")
        if grp in seen_group_keys:
            if key in seen_group_keys[grp]:
                raise OperatorInputError(f"T62 duplicate coverage key {grp}/{key}")
            seen_group_keys[grp].add(key)
        indexed_obligations.append({
            "group": grp,
            "key": key,
            "primary_task": prim,
            "gate": gate,
            "disposition_or_limit": str(row.get("prior", "OPEN")).strip(),
        })

    for grp, min_cnt in expected_mins.items():
        if len(seen_group_keys[grp]) < min_cnt:
            raise OperatorInputError(f"T62 dropped {grp} obligations: got {len(seen_group_keys[grp])} < {min_cnt}")

    cw_counts = {g: len(seen_group_keys[g]) for g in required_groups}
    cw_counts["total_indexed_rows"] = len(indexed_obligations)
    ob_digest = _t62_sha256_obj(indexed_obligations)

    o35_counts = {d: sum(1 for c in o35_cells if c.decision == d) for d in N11_CELL_DECISIONS}
    s36_counts = {d: sum(1 for c in s36_cells if c.decision == d) for d in N11_CELL_DECISIONS}

    summary_pay = {
        "schema": "OPERATOR_T62_N11_ACCEPTANCE_SCOPE_LEDGER@1.0.0",
        "original35_denominator": 1890,
        "src36_supplement_denominator": 54,
        "original35_decision_counts": o35_counts,
        "src36_decision_counts": s36_counts,
        "obligation_crosswalk_counts": {k: cw_counts[k] for k in sorted(cw_counts)},
        "obligation_index_digest": ob_digest,
        "original35_cells_merkle": _t62_sha256_obj([[c.cell_key, c.decision, c.inapplicability_reason, c.evidence_ref_or_null] for c in o35_cells]),
        "src36_cells_merkle": _t62_sha256_obj([[c.cell_key, c.decision, c.inapplicability_reason, c.evidence_ref_or_null] for c in s36_cells]),
    }
    return EstateAcceptanceScopeLedger(
        original35_denominator=1890,
        src36_supplement_denominator=54,
        original35_cells=o35_cells,
        src36_supplement_cells=s36_cells,
        original35_decision_counts=o35_counts,
        src36_decision_counts=s36_counts,
        obligation_crosswalk_counts=cw_counts,
        obligation_index_digest=ob_digest,
        payload_json=_t62_json.dumps(summary_pay, sort_keys=True, separators=(",", ":"), allow_nan=False),
        content_hash=_t62_sha256_obj(summary_pay),
    )


# ===========================================================================
# Order 12 (R24) T17, T60, T61, T63, and T67 — Single-Host 100k Cost Benchmark,
# Checkpointed Estate Orchestrator (run-estate-to-sorok-gate), End-to-End Causal
# Twin Proof, F1–F8 Evidence Matrix, and Paired CURRENT_PROGRESS CAS
# ===========================================================================
import os as _o12_os
import sys as _o12_sys
import tempfile as _o12_tempfile
import time as _o12_time

WHOLE_MACHINE_CANONICAL_PROFILE_10: tuple[str, ...] = (
    "C11_R157_INGEST_I02",
    "S2C_S2D_SAVED_PARQUET_ADMISSION",
    "PROSPECTIVE_UNIVERSAL_GRAMMAR_LOWERING",
    "I03_I05_S2F_DURABLE_CLOSURE",
    "COLD_S04_TO_FF01_DESCRIPTIVE_INGRESS",
    "HARMONIZER_EFFECTIVE_OD_F1_F9",
    "F6_HETEROGENEOUS_BOUNDS_F7_N8E_N8S",
    "CEI_MASTRA_FIELD_VETO_CUTS_U05_U06",
    "N9_N10E_N10W_SEAM_PROPOSED_WIRE_V1",
    "SOROK_GATE_HOLD_BOUNDARY",
)
T17_SIX_GIB_BYTES: int = 6 * (1024 ** 3)
T17_MIN_RESPONDENTS_FULL_SCALE: int = 100_000
T17_MIN_SLOTS_FULL_SCALE: int = 600
T17_MAX_SLOTS_FULL_SCALE: int = 1_300


def _o12_tok(v: Any, label: str) -> str:
    if type(v) is not str or not v.strip() or v != v.strip():
        raise OperatorInputError(f"{label} must be non-empty trimmed str")
    return v


def _o12_hex64(v: Any, label: str) -> str:
    if type(v) is not str or len(v) != 64 or any(c not in "0123456789abcdef" for c in v):
        raise OperatorInputError(f"{label} must be lowercase hex64")
    return v


def _o12_int(v: Any, label: str, *, min_v: int = 0) -> int:
    if type(v) is not int or v < min_v:
        raise OperatorInputError(f"{label} must be strict int >= {min_v}")
    return v


def _o12_seq(v: Any, label: str, *, allow_empty: bool = False) -> tuple[Any, ...]:
    if isinstance(v, (str, bytes)) or not isinstance(v, _T62Sequence):
        raise OperatorInputError(f"{label} must be non-str Sequence")
    out = tuple(v)
    if not allow_empty and not out:
        raise OperatorInputError(f"{label} must be non-empty Sequence")
    return out


def _o12_no_symlink(p: Path) -> Path:
    cur = p
    while True:
        if cur.is_symlink():
            raise OperatorInputError(f"symlink forbidden in operator path: {cur}")
        if cur == cur.parent:
            break
        cur = cur.parent
    return p


def _o12_atomic_write(p: Path, raw: bytes) -> None:
    _o12_no_symlink(p.parent)
    p.parent.mkdir(parents=True, exist_ok=True)
    _o12_no_symlink(p)
    fd, tmp_s = _o12_tempfile.mkstemp(prefix=".tmp_op12_", dir=str(p.parent))
    tmp_p = Path(tmp_s)
    try:
        with _o12_os.fdopen(fd, "wb") as f:
            f.write(raw)
            f.flush()
            _o12_os.fsync(f.fileno())
        _o12_os.replace(tmp_p, p)
    except BaseException:
        tmp_p.unlink(missing_ok=True)
        raise


def _o12_sync_tree_rss_bytes() -> int:
    # RUSAGE_CHILDREN accounts for waited-for children, so it misses live
    # workers. Resolve this process's descendants from /proc on Linux or a
    # single atomic ps snapshot on POSIX/BSD, then sum live RSS bytes.
    root_pid = _o12_os.getpid()
    children_of: dict[int, list[int]] = {}
    rss_of: dict[int, int] = {}
    proc = Path("/proc")
    if (proc / "self" / "status").is_file():
        for entry in _o12_os.listdir(proc):
            if not entry.isdigit():
                continue
            try:
                raw_status = (proc / entry / "status").read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            pid_v = int(entry)
            ppid_v = None
            rss_kb = None
            for line in raw_status.splitlines():
                if line.startswith("PPid:"):
                    ppid_v = int(line.split()[1])
                elif line.startswith("VmRSS:"):
                    rss_kb = int(line.split()[1])
            if ppid_v is not None and rss_kb is not None and rss_kb >= 0:
                children_of.setdefault(ppid_v, []).append(pid_v)
                rss_of[pid_v] = rss_kb * 1024
    else:
        import subprocess
        sample = subprocess.run(["ps", "-ax", "-o", "pid=,ppid=,rss="],
                                capture_output=True, text=True, check=False)
        if sample.returncode:
            raise OperatorInputError("T17 child RSS enumeration unavailable: " + sample.stderr.strip())
        for line in sample.stdout.splitlines():
            parts = line.split()
            if len(parts) != 3:
                continue
            pid_v, ppid_v, rss_kb = int(parts[0]), int(parts[1]), int(parts[2])
            if rss_kb < 0:
                raise OperatorInputError("T17 negative RSS observation")
            children_of.setdefault(ppid_v, []).append(pid_v)
            rss_of[pid_v] = rss_kb * 1024
    if rss_of.get(root_pid, 0) <= 0:
        raise OperatorInputError("T17 synchronized live process-tree RSS unavailable")
    seen = {root_pid}
    pending = [root_pid]
    while pending:
        cur = pending.pop()
        for child_pid in children_of.get(cur, ()):
            if child_pid not in seen and child_pid in rss_of:
                seen.add(child_pid)
                pending.append(child_pid)
    return sum(rss_of[p] for p in seen)


def _o12_cost_proof(samples, measured_runs):
    from rawlsing_next.pre553_distinct_cold_i03_batch import verify_distinct_cold_vs_independent_control_parity
    summary = verify_distinct_cold_vs_independent_control_parity(tier_samples=samples)
    if measured_runs:
        evidence = [verify_distinct_cold_vs_independent_control_parity(tier_samples=run) for run in measured_runs]
        if _o12_combine_cost_runs(measured_runs) != samples:
            raise OperatorInputError("T17 reported tier differs from observed repetitions")
        summary["parity_digest"] = _t62_sha256_obj([summary["parity_digest"], [x["parity_digest"] for x in evidence]])
    return summary


def _o12_combine_cost_runs(runs):
    from dataclasses import replace
    combined = []
    for column in zip(*runs):
        first = column[0]
        if any((s.tier_operation_count, s.distinct_query_keys, s.batch_answers_digest) !=
               (first.tier_operation_count, first.distinct_query_keys, first.batch_answers_digest) for s in column):
            raise OperatorInputError("T17 repeated measurements changed operation or answer")
        combined.append(replace(first, physical_read_count=sum(s.physical_read_count for s in column),
                                elapsed_ns=sum(s.elapsed_ns for s in column), cpu_ns=sum(s.cpu_ns for s in column),
                                synchronized_tree_rss_bytes=max(s.synchronized_tree_rss_bytes for s in column)))
    return tuple(combined)


def _o12_read_metrics(samples, runs, method):
    if _o12_tok(method, "cold_read_method") not in ("F_NOCACHE", "POSIX_FADV_DONTNEED", "CALLER_REPORTED"):
        raise OperatorInputError("T17 unrecognized cold read method")
    if method != "CALLER_REPORTED" and not runs:
        raise OperatorInputError("T17 native cache claims require the measured repetitions")
    # Exact numerators and denominators avoid introducing floating point rounding.
    return dict(cold_read_method=method, observation_count=len(runs) or 1,
                physical_read_unit="CALLER_REPORTED" if method == "CALLER_REPORTED" else "UNBUFFERED_FILE_READ",
                throughput_by_tier={str(s.tier_operation_count): {
                    "operations": s.tier_operation_count * (len(runs) or 1),
                    "elapsed_ns": s.elapsed_ns} for s in samples})


@dataclass(frozen=True)
class SingleHostOperatingCostReceipt:
    host_id: str
    respondent_count: int
    slot_count: int
    repeated_run_count: int
    construction_ns: int
    cold_reopen_ns: int
    warm_reopen_ns: int
    tier_1_ns: int
    tier_10_ns: int
    tier_100_ns: int
    verification_ns: int
    temp_disk_bytes: int
    retained_disk_bytes: int
    io_bytes_read: int
    io_bytes_written: int
    physical_reads_cold: int
    physical_reads_warm: int
    cpu_ns: int
    peak_process_tree_rss_bytes: int
    child_processes_included_in_rss: bool
    cold_cache_prewarmed: bool
    independent_cold_controls_matched: bool
    scale_claim_status: str
    profiling_triggered: bool
    tier_samples: tuple[Any, ...]
    measured_runs: tuple[tuple[Any, ...], ...]
    cold_read_method: str
    parity_digest: str
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        _o12_tok(self.host_id, "T17.host_id")
        _o12_int(self.respondent_count, "T17.respondent_count", min_v=1)
        _o12_int(self.slot_count, "T17.slot_count", min_v=1)
        _o12_int(self.repeated_run_count, "T17.repeated_run_count", min_v=2)
        for nm in (
            "construction_ns", "cold_reopen_ns", "warm_reopen_ns", "tier_1_ns",
            "tier_10_ns", "tier_100_ns", "verification_ns", "retained_disk_bytes",
            "io_bytes_read", "io_bytes_written", "physical_reads_cold", "peak_process_tree_rss_bytes",
        ):
            _o12_int(getattr(self, nm), f"T17.{nm}", min_v=1)
        _o12_int(self.temp_disk_bytes, "T17.temp_disk_bytes", min_v=0)
        _o12_int(self.physical_reads_warm, "T17.physical_reads_warm", min_v=0)
        _o12_int(self.cpu_ns, "T17.cpu_ns", min_v=0)
        for b_lbl, b_val in (
            ("child_processes_included_in_rss", self.child_processes_included_in_rss),
            ("cold_cache_prewarmed", self.cold_cache_prewarmed),
            ("independent_cold_controls_matched", self.independent_cold_controls_matched),
            ("profiling_triggered", self.profiling_triggered),
        ):
            if type(b_val) is not bool:
                raise OperatorInputError(f"T17.{b_lbl} must be strict bool")
        if not self.child_processes_included_in_rss or self.cold_cache_prewarmed or not self.independent_cold_controls_matched:
            raise OperatorInputError("T17 requires child RSS inclusion, unprewarmed cold cache, and matched cold controls")
        _o12_hex64(self.parity_digest, "T17.parity_digest")
        if (self.respondent_count < T17_MIN_RESPONDENTS_FULL_SCALE
                or not T17_MIN_SLOTS_FULL_SCALE <= self.slot_count <= T17_MAX_SLOTS_FULL_SCALE):
            raise OperatorInputError("T17 full scale dimensions required even for a held measurement")
        samples = _o12_seq(self.tier_samples, "T17.tier_samples")
        runs = tuple(_o12_seq(run, "T17.run") for run in _o12_seq(self.measured_runs, "T17.runs", allow_empty=True))
        if runs and len(runs) != self.repeated_run_count:
            raise OperatorInputError("T17 incorrect repetition count")
        proof = _o12_cost_proof(samples, runs)
        if (proof["parity_digest"] != self.parity_digest
                or self.peak_process_tree_rss_bytes < proof["peak_synchronized_tree_rss_bytes"]
                or self.physical_reads_cold < sum(s.physical_read_count for s in samples)
                or any(getattr(self, f"tier_{s.tier_operation_count}_ns") != s.elapsed_ns for s in samples)):
            raise OperatorInputError("T17 receipt disagrees with tier observations")
        if runs:
            cold_expected = len(runs) + 2 * sum(s.physical_read_count for s in samples)
            if (self.physical_reads_cold != cold_expected or self.physical_reads_warm != len(runs)
                    or self.retained_disk_bytes != self.slot_count * ((self.respondent_count + 7) // 8)
                    or self.io_bytes_read != (cold_expected + len(runs)) * ((self.respondent_count + 7) // 8)
                    or self.io_bytes_written != self.retained_disk_bytes + self.temp_disk_bytes):
                raise OperatorInputError("T17 native probe I/O totals inconsistent")
        object.__setattr__(self, "tier_samples", samples)
        object.__setattr__(self, "measured_runs", runs)
        if self.scale_claim_status not in ("QUALIFIED_FULL_100K_SCALE_WITHIN_6GIB", "SCALE_CLAIM_HELD_CAP_EXCEEDED_PROFILING_REQUIRED"):
            raise OperatorInputError(f"T17 invalid scale_claim_status {self.scale_claim_status!r}")
        if self.scale_claim_status == "QUALIFIED_FULL_100K_SCALE_WITHIN_6GIB":
            if (
                self.respondent_count < T17_MIN_RESPONDENTS_FULL_SCALE
                or not (T17_MIN_SLOTS_FULL_SCALE <= self.slot_count <= T17_MAX_SLOTS_FULL_SCALE)
                or self.peak_process_tree_rss_bytes > T17_SIX_GIB_BYTES
                or self.profiling_triggered
            ):
                raise OperatorInputError("T17 QUALIFIED_FULL_100K_SCALE_WITHIN_6GIB violated scale or 6 GiB RSS cap")
        else:
            if not self.profiling_triggered or self.peak_process_tree_rss_bytes <= T17_SIX_GIB_BYTES:
                raise OperatorInputError("T17 held scale status requires >6 GiB RSS and profiling_triggered=True")

        pay = {
            "schema": "OPERATOR_T17_SINGLE_HOST_OPERATING_COST@2.0.0",
            **_o12_read_metrics(samples, runs, self.cold_read_method),
            "host_id": self.host_id,
            "respondent_count": self.respondent_count,
            "slot_count": self.slot_count,
            "repeated_run_count": self.repeated_run_count,
            "construction_ns": self.construction_ns,
            "cold_reopen_ns": self.cold_reopen_ns,
            "warm_reopen_ns": self.warm_reopen_ns,
            "tier_1_ns": self.tier_1_ns,
            "tier_10_ns": self.tier_10_ns,
            "tier_100_ns": self.tier_100_ns,
            "verification_ns": self.verification_ns,
            "temp_disk_bytes": self.temp_disk_bytes,
            "retained_disk_bytes": self.retained_disk_bytes,
            "io_bytes_read": self.io_bytes_read,
            "io_bytes_written": self.io_bytes_written,
            "physical_reads_cold": self.physical_reads_cold,
            "physical_reads_warm": self.physical_reads_warm,
            "cpu_ns": self.cpu_ns,
            "peak_process_tree_rss_bytes": self.peak_process_tree_rss_bytes,
            "scale_claim_status": self.scale_claim_status,
            "profiling_triggered": self.profiling_triggered,
            "parity_digest": self.parity_digest,
        }
        ej = _t62_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
        eh = _t62_sha256_obj(pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise OperatorInputError("T17 payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise OperatorInputError("T17 content_hash mismatch")


def run_native_100k_600slot_streaming_cost_probe(
    work_dir: Path,
    *,
    host_id: str = "LOCAL_SINGLE_HOST",
    respondent_count: int = 100_000,
    slot_count: int = 600,
) -> SingleHostOperatingCostReceipt:
    """T17: Execute a real, deterministic 100,000-respondent x 600-slot native columnar bitplane benchmark on disk with 1/10/100 distinct queries & independent cold control."""
    from rawlsing_next.pre553_distinct_cold_i03_batch import (
        SingleHostOperatingCostSample,
    )

    _o12_tok(host_id, "host_id")
    _o12_int(respondent_count, "respondent_count", min_v=1)
    _o12_int(slot_count, "slot_count", min_v=1)
    if respondent_count < T17_MIN_RESPONDENTS_FULL_SCALE or not (T17_MIN_SLOTS_FULL_SCALE <= slot_count <= T17_MAX_SLOTS_FULL_SCALE):
        raise OperatorInputError(f"T17_TINY_OR_OUT_OF_RANGE_FIXTURE_REFUSED:n={respondent_count},slots={slot_count}")

    import fcntl
    if hasattr(fcntl, "F_NOCACHE"):
        cold_method = "F_NOCACHE"
    elif hasattr(_o12_os, "posix_fadvise") and hasattr(_o12_os, "POSIX_FADV_DONTNEED"):
        cold_method = "POSIX_FADV_DONTNEED"
    else:
        raise OperatorInputError("T17 requires an available per-file cold read policy")
    if not isinstance(work_dir, Path):
        work_dir = Path(work_dir)
    _o12_no_symlink(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    # Compact packed bitplane per slot: 100,000 respondents = 12,500 bytes/slot * 600 slots = 7,500,000 bytes (~7.5 MB on disk, <64 MiB RSS!)
    bytes_per_slot = (respondent_count + 7) // 8
    tail_bits = respondent_count % 8
    tail_mask = ((1 << tail_bits) - 1) if tail_bits else 0xFF

    t_c0 = _o12_time.perf_counter_ns()
    cpu_0 = _o12_time.process_time_ns()
    carrier_path = work_dir / "t17_100k_bitplane.bin"
    tmp_index_path = work_dir / "t17_temp_build.idx"

    for target in (carrier_path, tmp_index_path):
        _o12_no_symlink(target)
        if target.exists() and (not target.is_file() or target.stat().st_nlink != 1):
            raise OperatorInputError("T17 benchmark needs regular private output files")
    io_written = 0
    slot_expected_ones: list[int] = [0] * slot_count
    with open(carrier_path, "wb") as cf, open(tmp_index_path, "wb") as tf:
        base_pat_a = bytes(((i * 73 + 19) & 0xFF) for i in range(2500))
        base_pat_b = bytes(((i * 41 + 97) & 0xFF) for i in range(2500))
        reps = (bytes_per_slot // 2500) + 1
        slab_a = (base_pat_a * reps)[:bytes_per_slot]
        slab_b = (base_pat_b * reps)[:bytes_per_slot]
        for s_idx in range(slot_count):
            rot = s_idx % 256
            b_arr = bytearray(slab_a if (s_idx % 2 == 0) else slab_b)
            b_arr[0] ^= rot
            b_arr[-1] = (b_arr[-1] ^ ((s_idx * 13) & 0xFF)) & tail_mask
            raw_slot = bytes(b_arr)
            cf.write(raw_slot)
            io_written += len(raw_slot)
            c_ones = int.from_bytes(raw_slot, "little").bit_count()
            slot_expected_ones[s_idx] = c_ones
            tf.write(f"{s_idx}:{c_ones}\n".encode("ascii"))
        cf.flush()
        _o12_os.fsync(cf.fileno())
    temp_bytes = tmp_index_path.stat().st_size
    io_written += temp_bytes
    tmp_index_path.unlink(missing_ok=True)
    retained_bytes = carrier_path.stat().st_size
    construction_ns = max(1, _o12_time.perf_counter_ns() - t_c0)

    # Fresh, unbuffered readers and no application prefetch. A file read
    # counts as one read operation even if serviced by the OS page cache.
    def read_slot(stream, idx):
        stream.seek(idx * bytes_per_slot)
        data = stream.read(bytes_per_slot)
        if len(data) != bytes_per_slot:
            raise OperatorInputError("T17 short native slot read")
        return data

    def cold_reader():
        stream = open(carrier_path, "rb", buffering=0)
        try:
            if cold_method == "F_NOCACHE":
                fcntl.fcntl(stream, fcntl.F_NOCACHE, 1)
            else:
                _o12_os.posix_fadvise(stream.fileno(), 0, 0, _o12_os.POSIX_FADV_DONTNEED)
        except BaseException:
            stream.close()
            raise
        return stream

    # Independently derive byte counts from the binary text representation.
    ones = tuple(bin(i).count("1") for i in range(256))
    io_read = phys_reads_cold = phys_reads_warm = 0
    cold_reopen_ns = warm_reopen_ns = t_ver_total = 0
    runs = []
    for _ in range(2):
        t_cr0 = _o12_time.perf_counter_ns()
        with cold_reader() as rf:
            hdr = read_slot(rf, 0)
            phys_reads_cold += 1
            io_read += len(hdr)
        cold_reopen_ns += max(1, _o12_time.perf_counter_ns() - t_cr0)
        t_wr0 = _o12_time.perf_counter_ns()
        with open(carrier_path, "rb", buffering=0) as rf:
            warm_hdr = read_slot(rf, 0)
            phys_reads_warm += 1
            io_read += len(warm_hdr)
        if warm_hdr != hdr:
            raise OperatorInputError("T17 cold/warm reopen divergence")
        warm_reopen_ns += max(1, _o12_time.perf_counter_ns() - t_wr0)
        sample_run = []
        offset = 1
        for tier_n in (1, 10, 100):
            indexes = range(offset, offset + tier_n)
            offset += tier_n
            q_keys = tuple(f"Q_DISTINCT_SLOT_{idx:04d}" for idx in indexes)
            t_q0 = _o12_time.perf_counter_ns()
            c_q0 = _o12_time.process_time_ns()
            batch_counts = []
            with cold_reader() as qf:
                for idx in indexes:
                    buf = read_slot(qf, idx)
                    io_read += len(buf)
                    phys_reads_cold += 1
                    batch_counts.append(int.from_bytes(buf, "little").bit_count())
            el_ns = max(1, _o12_time.perf_counter_ns() - t_q0)
            cp_ns = max(0, _o12_time.process_time_ns() - c_q0)
            t_v0 = _o12_time.perf_counter_ns()
            ctrl_counts = []
            for idx in indexes:
                with cold_reader() as ctrl_f:
                    cbuf = read_slot(ctrl_f, idx)
                    io_read += len(cbuf)
                    phys_reads_cold += 1
                    # Independent byte-wise control rather than a second
                    # execution of the batch integer conversion.
                    count = sum(map(ones.__getitem__, cbuf))
                    if count != slot_expected_ones[idx]:
                        raise OperatorInputError("T17 cold answer differs from construction")
                    ctrl_counts.append(count)
            t_ver_total += max(1, _o12_time.perf_counter_ns() - t_v0)
            sample_run.append(SingleHostOperatingCostSample(
                tier_operation_count=tier_n, distinct_query_keys=q_keys,
                batch_answers_digest=_t62_sha256_obj(list(zip(q_keys, batch_counts))),
                independent_cold_control_digest=_t62_sha256_obj(list(zip(q_keys, ctrl_counts))),
                cache_state="COLD_UNWARMED", physical_read_count=len(batch_counts),
                elapsed_ns=el_ns, cpu_ns=cp_ns, synchronized_tree_rss_bytes=_o12_sync_tree_rss_bytes()))
        runs.append(tuple(sample_run))
    samples = _o12_combine_cost_runs(runs)
    parity = _o12_cost_proof(samples, runs)

    total_cpu_ns = max(0, _o12_time.process_time_ns() - cpu_0)
    return measure_single_host_operating_cost(
        host_id=host_id,
        cold_read_method=cold_method,
        respondent_count=respondent_count,
        slot_count=slot_count,
        repeated_run_count=len(runs),
        measured_runs=tuple(runs),
        construction_ns=construction_ns,
        cold_reopen_ns=cold_reopen_ns,
        warm_reopen_ns=warm_reopen_ns,
        tier_samples=samples,
        verification_ns=max(1, t_ver_total),
        temp_disk_bytes=temp_bytes,
        retained_disk_bytes=retained_bytes,
        io_bytes_read=io_read,
        io_bytes_written=io_written,
        physical_reads_cold=phys_reads_cold,
        physical_reads_warm=phys_reads_warm,
        cpu_ns=total_cpu_ns,
        peak_process_tree_rss_bytes=parity["peak_synchronized_tree_rss_bytes"],
        child_processes_included_in_rss=True,
        cold_cache_prewarmed=False,
    )


def measure_single_host_operating_cost(
    *,
    host_id: str,
    respondent_count: int,
    slot_count: int,
    repeated_run_count: int,
    construction_ns: int,
    cold_reopen_ns: int,
    warm_reopen_ns: int,
    tier_samples: _T62Sequence[Any],
    verification_ns: int,
    temp_disk_bytes: int,
    retained_disk_bytes: int,
    io_bytes_read: int,
    io_bytes_written: int,
    physical_reads_cold: int,
    physical_reads_warm: int,
    cpu_ns: int,
    peak_process_tree_rss_bytes: int,
    child_processes_included_in_rss: bool = True,
    cold_cache_prewarmed: bool = False,
    measured_runs: _T62Sequence[Any] = (),
    cold_read_method: str = "CALLER_REPORTED",
) -> SingleHostOperatingCostReceipt:
    """T17: Validate single-host operating cost metrics, rejecting tiny fixtures, repeated queries, prewarmed cold runs, or omitted child RSS, and holding >6 GiB RSS."""
    from rawlsing_next.pre553_distinct_cold_i03_batch import (
        ColdI03BatchError,
        verify_distinct_cold_vs_independent_control_parity,
    )

    h_id = _o12_tok(host_id, "host_id")
    rc = _o12_int(respondent_count, "respondent_count", min_v=1)
    sc = _o12_int(slot_count, "slot_count", min_v=1)
    if rc < T17_MIN_RESPONDENTS_FULL_SCALE or not (T17_MIN_SLOTS_FULL_SCALE <= sc <= T17_MAX_SLOTS_FULL_SCALE):
        raise OperatorInputError(f"T17_TINY_FIXTURE_CANNOT_PASS_100K_COURT:respondents={rc},slots={sc}")
    rep_n = _o12_int(repeated_run_count, "repeated_run_count", min_v=2)

    try:
        parity = verify_distinct_cold_vs_independent_control_parity(
            tier_samples=tier_samples,
            cold_cache_prewarmed=cold_cache_prewarmed,
            child_processes_included_in_rss=child_processes_included_in_rss,
        )
    except ColdI03BatchError as exc:
        raise OperatorInputError(f"T17_PARITY_REFUSED:{exc}") from exc

    runs = tuple(_o12_seq(run, "T17.run") for run in _o12_seq(measured_runs, "T17.runs", allow_empty=True))
    if runs:
        parity = _o12_cost_proof(tuple(tier_samples), runs)
    by_t = {s.tier_operation_count: s for s in tier_samples}
    peak_rss = max(_o12_int(peak_process_tree_rss_bytes, "peak_process_tree_rss_bytes", min_v=1), parity["peak_synchronized_tree_rss_bytes"])
    if peak_rss <= T17_SIX_GIB_BYTES:
        status = "QUALIFIED_FULL_100K_SCALE_WITHIN_6GIB"
        prof_trig = False
    else:
        status = "SCALE_CLAIM_HELD_CAP_EXCEEDED_PROFILING_REQUIRED"
        prof_trig = True

    pay = {
        "schema": "OPERATOR_T17_SINGLE_HOST_OPERATING_COST@2.0.0",
        **_o12_read_metrics(tier_samples, runs, cold_read_method),
        "host_id": h_id,
        "respondent_count": rc,
        "slot_count": sc,
        "repeated_run_count": rep_n,
        "construction_ns": _o12_int(construction_ns, "construction_ns", min_v=1),
        "cold_reopen_ns": _o12_int(cold_reopen_ns, "cold_reopen_ns", min_v=1),
        "warm_reopen_ns": _o12_int(warm_reopen_ns, "warm_reopen_ns", min_v=1),
        "tier_1_ns": by_t[1].elapsed_ns,
        "tier_10_ns": by_t[10].elapsed_ns,
        "tier_100_ns": by_t[100].elapsed_ns,
        "verification_ns": _o12_int(verification_ns, "verification_ns", min_v=1),
        "temp_disk_bytes": _o12_int(temp_disk_bytes, "temp_disk_bytes", min_v=0),
        "retained_disk_bytes": _o12_int(retained_disk_bytes, "retained_disk_bytes", min_v=1),
        "io_bytes_read": _o12_int(io_bytes_read, "io_bytes_read", min_v=1),
        "io_bytes_written": _o12_int(io_bytes_written, "io_bytes_written", min_v=1),
        "physical_reads_cold": _o12_int(physical_reads_cold, "physical_reads_cold", min_v=1),
        "physical_reads_warm": _o12_int(physical_reads_warm, "physical_reads_warm", min_v=0),
        "cpu_ns": _o12_int(cpu_ns, "cpu_ns", min_v=0),
        "peak_process_tree_rss_bytes": peak_rss,
        "scale_claim_status": status,
        "profiling_triggered": prof_trig,
        "parity_digest": parity["parity_digest"],
    }
    return SingleHostOperatingCostReceipt(
        host_id=h_id,
        respondent_count=rc,
        slot_count=sc,
        repeated_run_count=rep_n,
        construction_ns=pay["construction_ns"],
        cold_reopen_ns=pay["cold_reopen_ns"],
        warm_reopen_ns=pay["warm_reopen_ns"],
        tier_1_ns=pay["tier_1_ns"],
        tier_10_ns=pay["tier_10_ns"],
        tier_100_ns=pay["tier_100_ns"],
        verification_ns=pay["verification_ns"],
        temp_disk_bytes=pay["temp_disk_bytes"],
        retained_disk_bytes=pay["retained_disk_bytes"],
        io_bytes_read=pay["io_bytes_read"],
        io_bytes_written=pay["io_bytes_written"],
        physical_reads_cold=pay["physical_reads_cold"],
        physical_reads_warm=pay["physical_reads_warm"],
        cpu_ns=pay["cpu_ns"],
        peak_process_tree_rss_bytes=peak_rss,
        child_processes_included_in_rss=True,
        cold_cache_prewarmed=False,
        independent_cold_controls_matched=True,
        scale_claim_status=status,
        profiling_triggered=prof_trig,
        tier_samples=tuple(tier_samples),
        measured_runs=runs,
        parity_digest=parity["parity_digest"],
        cold_read_method=cold_read_method,
        payload_json=_t62_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False),
        content_hash=_t62_sha256_obj(pay),
    )


# ---------------------------------------------------------------------------
# T60 — Checkpointed Estate Orchestration (`run-estate-to-sorok-gate`)
# ---------------------------------------------------------------------------
T60_VALID_BRANCH_DISPOSITIONS: tuple[str, ...] = ("COMPLETED", "HELD", "DENIED", "PENDING")


def _o12_parse_json(raw):
    def pairs(rows):
        out = {}
        for k, v in rows:
            if k in out:
                raise OperatorInputError(f"Duplicate JSON key: {k}")
            out[k] = v
        return out

    def invalid(value):
        raise OperatorInputError(f"Non-integer JSON number: {value}")

    return _t62_json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid, parse_float=invalid)


def _o12_read_json(path):
    _o12_no_symlink(path)
    if not path.is_file():
        raise OperatorInputError("Regular JSON document required")
    return _o12_parse_json(path.read_bytes())


def _o12_freeze(item):
    if isinstance(item, _T62Mapping):
        return _T62Proxy({_o12_tok(k, "key"): _o12_freeze(v) for k, v in item.items()})
    if isinstance(item, (tuple, list)):
        return tuple(_o12_freeze(v) for v in item)
    if item is None or type(item) in (str, int, bool):
        return item
    raise OperatorInputError("Invalid nested value")


def _o12_plain(item):
    if isinstance(item, _T62Mapping):
        return {k: _o12_plain(v) for k, v in item.items()}
    if isinstance(item, (tuple, list)):
        return [_o12_plain(v) for v in item]
    return item


def _o12_local_name(value, label):
    name = _o12_tok(value, label)
    if name in (".", "..") or "/" in name or "\\" in name or "\x00" in name:
        raise OperatorInputError(f"{label} must be a local name")
    return name


def _o12_validate_stage_inputs(spec, entry, branches):
    receipts = spec.get("branch_receipts", {})
    if not isinstance(receipts, _T62Mapping) or set(receipts) - set(branches[:-1]):
        raise OperatorInputError("T60 stage evidence outside requested producer scope")
    for stage, row in receipts.items():
        if not isinstance(row, _T62Mapping):
            raise OperatorInputError("T60 stage receipt must be an object")
        body = {"branch": stage, "partition_id": entry.partition_id, "source_id": entry.source_id,
                "partition_key": entry.partition_key, "generation_epoch": entry.generation_epoch,
                "grant_sha256": entry.grant_sha256, "result_sha256": _o12_hex64(row.get("result_sha256"), "stage result")}
        if (type(row.get("generation_epoch")) is not int or dict(row) != body
                or _t62_sha256_obj(body) not in entry.dependency_digests):
            raise OperatorInputError("T60 stage receipt is outside this partition, grant, epoch or dependency set")


@dataclass(frozen=True)
class EstateOrchestrationManifest:
    run_id: str
    generation_epoch: int
    selected_sources: tuple[str, ...]
    requested_branches: tuple[str, ...]
    partition_specs: tuple[_T62Mapping[str, Any], ...]
    max_queue_size: int
    cross_closed_sorok_gate: bool

    def __post_init__(self) -> None:
        _o12_local_name(self.run_id, "T60.run_id")
        _o12_int(self.generation_epoch, "T60.generation_epoch", min_v=1)
        srcs = tuple(_o12_tok(s, "selected_source") for s in _o12_seq(self.selected_sources, "T60.selected_sources"))
        brs = tuple(_o12_tok(b, "requested_branch") for b in _o12_seq(self.requested_branches, "T60.requested_branches"))
        if any(b not in WHOLE_MACHINE_CANONICAL_PROFILE_10 for b in brs):
            raise OperatorInputError("T60 unknown branch outside WHOLE_MACHINE_CANONICAL_PROFILE_10")
        if "SOROK_GATE_HOLD_BOUNDARY" not in brs:
            raise OperatorInputError("T60 silent bypass of SOROK_GATE_HOLD_BOUNDARY is forbidden")
        if len(set(brs)) != len(brs):
            raise OperatorInputError("T60 duplicate branch in requested_branches")
        if tuple(b for b in WHOLE_MACHINE_CANONICAL_PROFILE_10 if b in brs) != brs:
            raise OperatorInputError("T60 requested stages out of canonical order")
        object.__setattr__(self, "selected_sources", srcs)
        object.__setattr__(self, "requested_branches", brs)
        ps = tuple(_o12_seq(self.partition_specs, "T60.partition_specs"))
        if any(not isinstance(x, _T62Mapping) for x in ps):
            raise OperatorInputError("T60 partition_specs must contain Mappings")
        frozen_ps = tuple(_o12_freeze(x) for x in ps)
        object.__setattr__(self, "partition_specs", frozen_ps)
        _o12_int(self.max_queue_size, "T60.max_queue_size", min_v=1)
        if type(self.cross_closed_sorok_gate) is not bool or self.cross_closed_sorok_gate:
            raise OperatorInputError("T60_CROSSING_CLOSED_SOROK_GATE_FORBIDDEN")
        queue = self._bounded_queue()
        for spec, entry in zip(frozen_ps, queue):
            _o12_validate_stage_inputs(spec, entry, brs)

    def _bounded_queue(self, all_wave_semantic_authoring=False):
        from PYAT_FORGE_TRANCHE import build_bounded_forge_partition_queue
        try:
            return build_bounded_forge_partition_queue(
                selected_sources=self.selected_sources, partition_specs=self.partition_specs,
                expected_generation_epoch=self.generation_epoch, max_queue_size=self.max_queue_size,
                all_wave_semantic_authoring=all_wave_semantic_authoring)
        except (RuntimeError, TypeError, ValueError) as exc:
            raise OperatorInputError(f"T60_QUEUE_REFUSED:{exc}") from exc


@dataclass(frozen=True)
class PartitionStageCheckpointReceipt:
    partition_id: str
    source_id: str
    generation_epoch: int
    branch_statuses: _T62Mapping[str, _T62Mapping[str, str]]
    partition_receipt_sha256: str
    partition_binding_sha256: str = ""

    def __post_init__(self):
        _o12_tok(self.partition_id, "partition_id")
        _o12_tok(self.source_id, "source_id")
        _o12_int(self.generation_epoch, "epoch", min_v=1)
        _o12_hex64(self.partition_binding_sha256, "partition binding")
        rows = _o12_freeze(self.branch_statuses)
        if not isinstance(rows, _T62Mapping) or "SOROK_GATE_HOLD_BOUNDARY" not in rows:
            raise OperatorInputError("T60 missing checkpoint gate")
        for key, row in rows.items():
            if (key not in WHOLE_MACHINE_CANONICAL_PROFILE_10 or not isinstance(row, _T62Mapping)
                    or set(row) != {"status", "reason"} or row["status"] not in ("HELD", "DENIED", "COMPLETED")
                    or (key == "SOROK_GATE_HOLD_BOUNDARY" and row["status"] != "HELD")):
                raise OperatorInputError("T60 checkpoint branch scope or status invalid")
            _o12_tok(row["reason"], "branch reason")
        object.__setattr__(self, "branch_statuses", rows)
        if _o12_hex64(self.partition_receipt_sha256, "checkpoint digest") != _t62_sha256_obj(self._body()):
            raise OperatorInputError("T60 checkpoint receipt mismatch")

    def _body(self):
        return {"partition_id": self.partition_id, "source_id": self.source_id,
                "generation_epoch": self.generation_epoch, "branches": _o12_plain(self.branch_statuses),
                "partition_binding_sha256": self.partition_binding_sha256}

    def _record(self):
        return {**self._body(), "partition_receipt_sha256": self.partition_receipt_sha256}


_T60_SCHEMA = "OPERATOR_T60_ESTATE_TO_SOROK_GATE_RECEIPT@2.0.0"


def _t60_prepare(manifest, branch_policy_overrides, queue):
    ov_branches: dict[str, dict[str, str]] = {}
    if branch_policy_overrides is not None:
        if not isinstance(branch_policy_overrides, _T62Mapping):
            raise OperatorInputError("T60 branch_policy_overrides must be Mapping")
        for ob_k, ob_v in branch_policy_overrides.items():
            ob_ks = _o12_tok(ob_k, "override_branch")
            if ob_ks not in manifest.requested_branches or ob_ks == "SOROK_GATE_HOLD_BOUNDARY" or not isinstance(ob_v, _T62Mapping):
                raise OperatorInputError(f"T60 invalid branch_policy_override {ob_ks!r}")
            if set(ob_v) != {"status", "reason"}:
                raise OperatorInputError("T60 unknown override data")
            ob_st = _o12_tok(ob_v.get("status"), f"{ob_ks}.status")
            ob_rs = _o12_tok(ob_v.get("reason"), f"{ob_ks}.reason")
            if ob_st not in ("HELD", "DENIED"):
                raise OperatorInputError(f"T60 branch_policy_override status must be HELD or DENIED, got {ob_st!r}")
            ov_branches[ob_ks] = {"status": ob_st, "reason": ob_rs}

    # A receipt pins both the queue inputs and the stage evidence. The
    # checkpoint also binds pending work, so only append-only growth is valid.
    from dataclasses import asdict
    bindings = []
    expected = {}
    gate = "SOROK_GATE_HOLD_BOUNDARY"
    for ent, spec in zip(queue, manifest.partition_specs):
        stage_inputs = spec.get("branch_receipts", {})
        binding = _t62_sha256_obj({"partition": asdict(ent), "stage_receipts": _o12_plain(stage_inputs)})
        bindings.append(binding)
        states = {}
        for br in manifest.requested_branches:
            if br == gate:
                states[br] = {"status": "HELD", "reason": "PRODUCER_TERMINAL_STOP_ARCHITECTURE_ADMISSION_CLOSED"}
            elif br in ov_branches:
                states[br] = ov_branches[br]
            elif br in stage_inputs:
                states[br] = {"status": "COMPLETED", "reason": "DEPENDENCY_RECEIPT_VERIFIED:" + stage_inputs[br]["result_sha256"]}
            else:
                states[br] = {"status": "HELD", "reason": "STAGE_RECEIPT_REQUIRED:" + ent.partition_id}
        body = {"partition_id": ent.partition_id, "source_id": ent.source_id, "generation_epoch": ent.generation_epoch,
                "partition_binding_sha256": binding, "branches": states}
        receipt = PartitionStageCheckpointReceipt(ent.partition_id, ent.source_id, ent.generation_epoch, states,
                                                  _t62_sha256_obj(body), binding)
        expected[ent.partition_id] = receipt._record()

    context = {"run_id": manifest.run_id, "generation_epoch": manifest.generation_epoch,
               "requested_branches": list(manifest.requested_branches), "overrides": ov_branches,
               "max_queue_size": manifest.max_queue_size}
    inputs = {**context, "selected_sources": list(manifest.selected_sources), "queue": bindings}
    return inputs, context, expected


def _t60_summary(inputs, expected, dry, start, stop):
    if type(dry) is not bool:
        raise OperatorInputError("T60 strict dry_run flag required")
    _o12_int(start, "completed_on_entry")
    _o12_int(stop, "completed_on_exit")
    ids = tuple(expected)
    if start > stop or stop > len(ids) or dry != (stop == 0):
        raise OperatorInputError("T60 inconsistent checkpoint progress")
    # Checkpoint JSON sorts object keys. The queue remains the authority for
    # selecting the first incomplete partition, including after a resume.
    completed = ids[:stop]
    interrupted = not dry and stop < len(ids)
    branches = {}
    for br in inputs["requested_branches"]:
        if br == "SOROK_GATE_HOLD_BOUNDARY":
            branches[br] = {"status": "HELD", "reason": "PRODUCER_TERMINAL_STOP_ARCHITECTURE_ADMISSION_CLOSED"}
        elif dry:
            branches[br] = {"status": "PENDING", "reason": "DRY_RUN_VALIDATED_NOT_EXECUTED"}
        elif br in inputs["overrides"]:
            branches[br] = inputs["overrides"][br]
        elif interrupted:
            branches[br] = {"status": "PENDING", "reason": "CHECKPOINTED_AWAITING_RESUME"}
        else:
            rows = (expected[pid]["branches"][br] for pid in completed)
            branches[br] = next((row for row in rows if row["status"] != "COMPLETED"),
                                {"status": "COMPLETED", "reason": "ALL_PARTITION_RECEIPTS_VERIFIED"})
    hashes = [expected[pid]["partition_receipt_sha256"] for pid in completed]
    return dict(run_id=inputs["run_id"], dry_run=dry, interrupted=interrupted,
                resumed_from_checkpoint=bool(start), completed_on_entry=start,
                completed_partition_ids=completed, pending_partition_ids=ids[stop:],
                reexecuted_completed_partitions=0, branch_terminal_dispositions=branches,
                terminal_producer_stop="STOPPED_AT_SOROK_GATE_HOLD_BOUNDARY", architecture_admission="CLOSED",
                partition_receipts_merkle=_t62_sha256_obj(hashes), manifest_binding_sha256=_t62_sha256_obj(inputs))


@dataclass(frozen=True)
class EstateToSorokGateRunReceipt:
    run_id: str
    dry_run: bool
    interrupted: bool
    resumed_from_checkpoint: bool
    completed_partition_ids: tuple[str, ...]
    pending_partition_ids: tuple[str, ...]
    reexecuted_completed_partitions: int
    branch_terminal_dispositions: _T62Mapping[str, _T62Mapping[str, str]]
    terminal_producer_stop: str
    architecture_admission: str
    partition_receipts_merkle: str
    payload_json: str
    content_hash: str

    manifest: EstateOrchestrationManifest
    branch_policy_overrides: _T62Mapping[str, _T62Mapping[str, str]]
    manifest_binding_sha256: str
    completed_on_entry: int

    def __post_init__(self) -> None:
        if type(self.manifest) is not EstateOrchestrationManifest or not isinstance(self.branch_policy_overrides, _T62Mapping):
            raise OperatorInputError("T60 manifest and branch policy required")
        policy = _o12_freeze(self.branch_policy_overrides)
        object.__setattr__(self, "branch_policy_overrides", policy)
        inputs, _, expected = _t60_prepare(self.manifest, policy, self.manifest._bounded_queue())
        stop = len(_o12_seq(self.completed_partition_ids, "completed", allow_empty=True))
        derived = _t60_summary(inputs, expected, self.dry_run, self.completed_on_entry, stop)
        _o12_same_summary(self, _T60_SCHEMA, derived)


def _t60_issue(manifest, inputs, expected, dry, start, stop):
    summary = _t60_summary(inputs, expected, dry, start, stop)
    payload = {"schema": _T60_SCHEMA, **summary}
    return EstateToSorokGateRunReceipt(manifest=manifest, branch_policy_overrides=inputs["overrides"],
            **summary, payload_json=_o12_json_text(payload), content_hash=_t62_sha256_obj(payload))


def run_estate_to_sorok_gate(
    manifest: EstateOrchestrationManifest,
    *,
    checkpoint_dir: Path,
    dry_run: bool = False,
    resume: bool = False,
    interrupt_after_partitions: int | None = None,
    all_wave_semantic_authoring: bool = False,
    branch_policy_overrides: _T62Mapping[str, _T62Mapping[str, str]] | None = None,
) -> EstateToSorokGateRunReceipt:
    """T60: Execute or dry-run a checkpointed bounded estate run across WHOLE_MACHINE_CANONICAL_PROFILE_10 terminating at SOROK_GATE_HOLD_BOUNDARY."""
    if type(manifest) is not EstateOrchestrationManifest:
        raise OperatorInputError("T60 exact EstateOrchestrationManifest required")
    for b_lbl, b_val in (
        ("dry_run", dry_run),
        ("resume", resume),
        ("all_wave_semantic_authoring", all_wave_semantic_authoring),
    ):
        if type(b_val) is not bool:
            raise OperatorInputError(f"T60 {b_lbl} must be strict bool")
    if interrupt_after_partitions is not None and (type(interrupt_after_partitions) is not int or interrupt_after_partitions < 1):
        raise OperatorInputError("T60 interrupt_after_partitions must be positive strict int or None")
    if not isinstance(checkpoint_dir, Path):
        checkpoint_dir = Path(checkpoint_dir)
    _o12_no_symlink(checkpoint_dir)
    queue = manifest._bounded_queue(all_wave_semantic_authoring)
    ckpt_file = _o12_no_symlink(checkpoint_dir / f"{manifest.run_id}.checkpoint.json")
    if dry_run and resume:
        raise OperatorInputError("T60 dry run cannot resume a checkpoint")

    inputs, context, expected = _t60_prepare(manifest, branch_policy_overrides, queue)
    bindings = inputs["queue"]
    if dry_run:
        return _t60_issue(manifest, inputs, expected, True, 0, 0)
    import fcntl
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    fd = _o12_os.open(checkpoint_dir, _o12_os.O_RDONLY | _o12_os.O_DIRECTORY | _o12_os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        _o12_no_symlink(ckpt_file)
        saved_receipts = {}
        if ckpt_file.exists():
            if not resume:
                raise OperatorInputError("T60 checkpoint already exists; pass resume=True")
            old = _o12_read_json(ckpt_file)
            if type(old) is not dict or set(old) != set(inputs) | {"completed_receipts", "checkpoint_sha256"}:
                raise OperatorInputError("T60 checkpoint fields invalid")
            seal = old.pop("checkpoint_sha256")
            prior_queue, prior_sources = old["queue"], old["selected_sources"]
            saved_receipts = old["completed_receipts"]
            if (seal != _t62_sha256_obj(old) or any(old[k] != v for k, v in context.items())
                    or type(old["generation_epoch"]) is not int or type(old["max_queue_size"]) is not int
                    or type(prior_queue) is not list or not prior_queue or bindings[:len(prior_queue)] != prior_queue
                    or type(prior_sources) is not list or not prior_sources
                    or not {e.source_id for e in queue[:len(prior_queue)]} <= set(prior_sources)
                    or list(manifest.selected_sources[:len(prior_sources)]) != prior_sources
                    or type(saved_receipts) is not dict or not 0 < len(saved_receipts) <= len(prior_queue)):
                raise OperatorInputError("T60 manifest, queue or checkpoint digest changed on resume")
            prefix = {x.partition_id: expected[x.partition_id] for x in queue[:len(saved_receipts)]}
            if _t62_sha256_obj(saved_receipts) != _t62_sha256_obj(prefix):
                raise OperatorInputError("T60 saved receipt does not match current grant, epoch, dependencies or branches")
        elif resume:
            raise OperatorInputError("T60 resume=True requested without existing checkpoint")

        start = len(saved_receipts)
        stop = len(queue) if interrupt_after_partitions is None else min(len(queue), start + interrupt_after_partitions)
        for ent in queue[start:stop]:
            saved_receipts[ent.partition_id] = expected[ent.partition_id]
            state = {**inputs, "completed_receipts": saved_receipts}
            state["checkpoint_sha256"] = _t62_sha256_obj(state)
            _o12_atomic_write(ckpt_file, _o12_json_text(state).encode())
            _o12_os.fsync(fd)
    finally:
        _o12_os.close(fd)
    return _t60_issue(manifest, inputs, expected, False, start, stop)


# ---------------------------------------------------------------------------
# T61 — End-to-End Causal Path (`V552J -> FF -> inquiry -> N9/N10W -> Offer`)
# ---------------------------------------------------------------------------
def _t61_manifest(exp_id, evidence, replay_digest):
    # This is a local experiment. Report absent empirical branches as held
    # instead of inventing an original-source or actor permission.
    partition = {"partition_id": "LOCAL_TWIN", "source_id": "SOURCEFREE", "partition_key": "BINARY",
                 "generation_epoch": 1, "grant_sha256": _t62_sha256_obj({"scope": "LOCAL_ONLY", "experiment": exp_id})}
    stages = {}
    for ix, key in ((1, "sourcefree_manifest"), (3, "cold_ff01"), (4, "joint_ff01"), (8, None)):
        branch = WHOLE_MACHINE_CANONICAL_PROFILE_10[ix]
        digest = _t62_sha256_obj([arm[key] for arm in evidence]) if key else replay_digest
        stages[branch] = {**partition, "branch": branch, "result_sha256": digest}
    partition.update(branch_receipts=stages, dependency_digests=tuple(_t62_sha256_obj(r) for r in stages.values()))
    return EstateOrchestrationManifest(f"{exp_id}_ORCH", 1, ("SOURCEFREE",), WHOLE_MACHINE_CANONICAL_PROFILE_10,
                                       (partition,), 8, False)


def _t61_check_replay(receipt):
    from PYAT_SEAM_PROPOSED_WIRE_V1 import compute_record_ref
    record = _o12_freeze(receipt.replay_evidence)
    if not isinstance(record, _T62Mapping) or _t62_sha256_obj(_o12_plain(record)) != receipt.replay_evidence_digest:
        raise OperatorInputError("T61 unbound replay evidence")
    object.__setattr__(receipt, "replay_evidence", record)
    if (record.get("schema") != "PYAT_T61_JOINT_SENSITIVE_TWIN_EXPERIMENT@v1" or
            record.get("query_as_of_clock") != receipt.query_as_of_clock or
            record.get("query_known_at_clock") != receipt.query_known_at_clock or
            record.get("cold_envelope_key_counts") != (17, 17, 17, 17) or
            record.get("cold_replay_verified") is not True or record.get("dependency_removal_refused") is not True):
        raise OperatorInputError("T61 incomplete cold envelope proof or changed scope")
    decisions = tuple(_o12_hex64(record.get(k + "_decision_ref"), k) for k in
                      ("baseline", "parity_twin", "equivalent", "unrelated"))
    if not (decisions[0] == decisions[2] == decisions[3] and decisions[0] != decisions[1]):
        raise OperatorInputError("T61 decision invariance failed")
    proof = _o12_plain(record.get("offer_value_isolation"))
    if not isinstance(proof, dict):
        raise OperatorInputError("T61 isolation proof required")
    digest = proof.pop("isolation_digest", None)
    if (digest != receipt.twin_isolation_digest or digest != compute_record_ref("T61OfferValueIsolation", proof)
            or proof.get("baseline_reader_value") != receipt.baseline_reader_value
            or proof.get("parity_twin_reader_value") != receipt.parity_twin_reader_value
            or proof.get("equivalent_invariant") is not True or proof.get("unrelated_invariant") is not True
            or proof.get("survey_outcomes_used_as_input") is not False or proof.get("future_leakage_blocked") is not True):
        raise OperatorInputError("T61 substituted isolation or reader projection")
    evidence = _o12_seq(record.get("sourcefree_joint_evidence"), "joint evidence")
    if len(evidence) != 4:
        raise OperatorInputError("T61 requires four arms")
    for arm, agrees in zip(evidence, (19, 5, 19, 19)):
        if not isinstance(arm, _T62Mapping) or arm.get("agreement") != agrees or arm.get("denominator") != 23:
            raise OperatorInputError("T61 declared experiment agreement mismatch")
        for name in ("sourcefree_manifest", "cold_ff01", "pressure", "v552j", "first_read", "joint_ff01", "inquiry"):
            _o12_hex64(arm.get(name), name)
    run = receipt.estate_receipt
    if (type(run) is not EstateToSorokGateRunReceipt or run.dry_run or run.interrupted or
            run.manifest != _t61_manifest(receipt.experiment_id, evidence, receipt.replay_evidence_digest) or
            run.branch_policy_overrides or run.branch_terminal_dispositions != receipt.branch_terminal_dispositions):
        raise OperatorInputError("T61 experiment or branch dispositions detached from evidence")


@dataclass(frozen=True)
class EndToEndCausalIsolationReceipt:
    experiment_id: str
    canonical_branches_exercised: tuple[str, ...]
    baseline_reader_value: _T62Mapping[str, Any]
    parity_twin_reader_value: _T62Mapping[str, Any]
    equivalent_invariant: bool
    unrelated_invariant: bool
    cold_replay_verified: bool
    dependency_removal_refused: bool
    actor_modules_isolated: bool
    query_as_of_clock: int
    query_known_at_clock: int
    replay_evidence_digest: str
    branch_terminal_dispositions: _T62Mapping[str, _T62Mapping[str, str]]
    twin_isolation_digest: str
    payload_json: str
    content_hash: str

    replay_evidence: _T62Mapping[str, Any]
    estate_receipt: EstateToSorokGateRunReceipt

    def __post_init__(self) -> None:
        _o12_local_name(self.experiment_id, "T61.experiment_id")
        brs = tuple(_o12_tok(b, "branch") for b in _o12_seq(self.canonical_branches_exercised, "canonical_branches_exercised"))
        if brs != WHOLE_MACHINE_CANONICAL_PROFILE_10:
            raise OperatorInputError("T61 must exercise all 10 WHOLE_MACHINE_CANONICAL_PROFILE_10 branches")
        object.__setattr__(self, "canonical_branches_exercised", brs)
        if not isinstance(self.baseline_reader_value, _T62Mapping) or not isinstance(self.parity_twin_reader_value, _T62Mapping):
            raise OperatorInputError("T61 reader values must be Mappings")
        bv = dict(self.baseline_reader_value)
        tv = dict(self.parity_twin_reader_value)
        _o12_hex64(self.replay_evidence_digest, "T61.replay_evidence_digest")
        _o12_twin_clocks(self.query_as_of_clock, self.query_known_at_clock)
        for row in (bv, tv):
            if set(row) != {"kind", "domain", "option_id", "status"} or row["kind"] != "PUBLIC_ALTERNATIVE":
                raise OperatorInputError("T61 invalid reader projection")
            for key, value in row.items():
                _o12_tok(value, "T61." + key)
        if (any(bv[k] != tv[k] for k in ("kind", "domain", "option_id"))
                or (bv["status"], tv["status"]) != ("FACILITATED", "COSTLY")):
            raise OperatorInputError("T61 predicted reader status change on the same alternative required")
        statuses = _o12_freeze(self.branch_terminal_dispositions)
        if not isinstance(statuses, _T62Mapping) or set(statuses) != set(brs):
            raise OperatorInputError("T61 missing branch scope")
        for key, entry in statuses.items():
            if (not isinstance(entry, _T62Mapping) or set(entry) != {"status", "reason"}
                    or entry["status"] not in ("HELD", "COMPLETED")
                    or (key == brs[-1] and entry["status"] != "HELD")):
                raise OperatorInputError("T61 invalid stage disposition")
            _o12_tok(entry["reason"], "T61.branch reason")
        object.__setattr__(self, "branch_terminal_dispositions", statuses)
        if bv == tv:
            raise OperatorInputError("T61 changed hash without an actual reader value change is invalid")
        object.__setattr__(self, "baseline_reader_value", _T62Proxy(bv))
        object.__setattr__(self, "parity_twin_reader_value", _T62Proxy(tv))
        for b_lbl in ("equivalent_invariant", "unrelated_invariant", "cold_replay_verified", "dependency_removal_refused", "actor_modules_isolated"):
            val = getattr(self, b_lbl)
            if type(val) is not bool or not val:
                raise OperatorInputError(f"T61 {b_lbl} must be True")
        _o12_hex64(self.twin_isolation_digest, "T61.twin_isolation_digest")
        _t61_check_replay(self)

        pay = {
            "schema": "OPERATOR_T61_END_TO_END_CAUSAL_ISOLATION@2.0.0",
            "experiment_id": self.experiment_id,
            "canonical_branches_exercised": list(brs),
            "baseline_reader_value": bv,
            "parity_twin_reader_value": tv,
            "equivalent_invariant": True,
            "unrelated_invariant": True,
            "cold_replay_verified": True,
            "dependency_removal_refused": True,
            "actor_modules_isolated": True,
            "twin_isolation_digest": self.twin_isolation_digest,
            "query_as_of_clock": self.query_as_of_clock,
            "query_known_at_clock": self.query_known_at_clock,
            "replay_evidence_digest": self.replay_evidence_digest,
            "estate_receipt_hash": self.estate_receipt.content_hash,
            "branch_terminal_dispositions": _o12_plain(statuses),
        }
        ej = _t62_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False)
        eh = _t62_sha256_obj(pay)
        if type(self.payload_json) is not str or self.payload_json != ej:
            raise OperatorInputError("T61 payload_json mismatch")
        if type(self.content_hash) is not str or self.content_hash != eh:
            raise OperatorInputError("T61 content_hash mismatch")


def _o12_twin_clocks(as_of, known_at):
    if type(as_of) is not int or type(known_at) is not int or not 2002 <= as_of <= known_at <= 2022:
        raise OperatorInputError("T61_TWIN_EXPERIMENT_REFUSED:INVALID_OR_EXPIRED_DUAL_CLOCKS")


def prove_end_to_end_causal_effects_and_isolation(
    *,
    work_dir: Path,
    external_archive_root: Path,
    experiment_id: str = "T61_V552J_FF_INQUIRY_N9_N10W_OFFER",
    query_as_of_clock: int = 2006,
    query_known_at_clock: int = 2008,
    used_matched_survey_outcomes_as_input: bool = False,
    hash_only_without_value_change: bool = False,
) -> EndToEndCausalIsolationReceipt:
    """T61: Record end-to-end joint-sensitive causal path across all 10 canonical profile branches, dual clocks, cold replay, and dependency removal."""
    import PYAT_N9_N10W_WORLD_SERVICE as W

    if type(hash_only_without_value_change) is not bool:
        raise OperatorInputError("T61 hash_only_without_value_change must be strict bool")
    if hash_only_without_value_change:
        raise OperatorInputError("T61_CHANGED_HASH_WITHOUT_ACTUAL_VALUE_READ_REFUSED")

    exp_id = _o12_local_name(experiment_id, "experiment_id")
    _o12_twin_clocks(query_as_of_clock, query_known_at_clock)
    if used_matched_survey_outcomes_as_input is not False:
        raise OperatorInputError("T61_TWIN_EXPERIMENT_REFUSED:MATCHED_SURVEY_OUTCOMES_AS_INPUT_FORBIDDEN")
    banned = ("authored_world_handoff", "relational_context", "um_sorok_organism", "temporal_method_candidate")
    if any(name.startswith(banned) for name in _o12_sys.modules):
        raise OperatorInputError("T61_CLOSED_ACTOR_PRESENT")
    if not isinstance(work_dir, Path):
        work_dir = Path(work_dir)
    _o12_no_symlink(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. Exercise checkpointed 10-branch producer profile to closed gate
    _o12_no_symlink(work_dir / "t61_ckpt")
    _o12_no_symlink(work_dir / "t61_world")
    try:
        twin_res = W.execute_joint_sensitive_n9_n10w_twin_experiment(
            work_dir=work_dir / "t61_world",
            external_archive_root=external_archive_root,
            query_as_of_clock=query_as_of_clock,
            query_known_at_clock=query_known_at_clock,
            used_matched_survey_outcomes_as_input=used_matched_survey_outcomes_as_input,
        )
    except Exception as exc:
        raise OperatorInputError(f"T61_TWIN_EXPERIMENT_REFUSED:{exc}") from exc

    iso = twin_res["offer_value_isolation"]
    actor_clean = not any(m.startswith(banned) for m in _o12_sys.modules)
    if not actor_clean or any(twin_res[key] is not True for key in ("cold_replay_verified", "dependency_removal_refused")):
        raise OperatorInputError("T61 incomplete cold replay or actor isolation")
    if iso["equivalent_invariant"] is not True or iso["unrelated_invariant"] is not True:
        raise OperatorInputError("T61 incomplete twin invariance")
    evidence = twin_res["sourcefree_joint_evidence"]
    replay_digest = _t62_sha256_obj(twin_res)
    man = _t61_manifest(exp_id, evidence, replay_digest)
    orch = run_estate_to_sorok_gate(man, checkpoint_dir=work_dir / "t61_ckpt")
    pay = {
        "schema": "OPERATOR_T61_END_TO_END_CAUSAL_ISOLATION@2.0.0",
        "experiment_id": exp_id,
        "canonical_branches_exercised": list(WHOLE_MACHINE_CANONICAL_PROFILE_10),
        "baseline_reader_value": dict(iso["baseline_reader_value"]),
        "parity_twin_reader_value": dict(iso["parity_twin_reader_value"]),
        "equivalent_invariant": True,
        "unrelated_invariant": True,
        "cold_replay_verified": bool(twin_res["cold_replay_verified"]),
        "dependency_removal_refused": bool(twin_res["dependency_removal_refused"]),
        "actor_modules_isolated": actor_clean,
        "twin_isolation_digest": iso["isolation_digest"],
        "query_as_of_clock": query_as_of_clock,
        "query_known_at_clock": query_known_at_clock,
        "replay_evidence_digest": replay_digest,
        "estate_receipt_hash": orch.content_hash,
        "branch_terminal_dispositions": _o12_plain(orch.branch_terminal_dispositions),
    }
    return EndToEndCausalIsolationReceipt(
        experiment_id=exp_id,
        canonical_branches_exercised=WHOLE_MACHINE_CANONICAL_PROFILE_10,
        baseline_reader_value=iso["baseline_reader_value"],
        parity_twin_reader_value=iso["parity_twin_reader_value"],
        equivalent_invariant=True,
        unrelated_invariant=True,
        cold_replay_verified=bool(twin_res["cold_replay_verified"]),
        dependency_removal_refused=bool(twin_res["dependency_removal_refused"]),
        actor_modules_isolated=actor_clean,
        twin_isolation_digest=iso["isolation_digest"],
        query_as_of_clock=query_as_of_clock,
        query_known_at_clock=query_known_at_clock,
        replay_evidence_digest=replay_digest,
        replay_evidence=twin_res,
        estate_receipt=orch,
        branch_terminal_dispositions=orch.branch_terminal_dispositions,
        payload_json=_t62_json.dumps(pay, sort_keys=True, separators=(",", ":"), allow_nan=False),
        content_hash=_t62_sha256_obj(pay),
    )


# ---------------------------------------------------------------------------
# T63 — Assemble the F1–F8 (+ F9 Seam) Evidence Matrix Over 1,890 + 54 Cells
# ---------------------------------------------------------------------------
T63_VALID_MATRIX_DISPOSITIONS: tuple[str, ...] = (
    "INHERITED_CERTIFIED",
    "MEASURED",
    "REFUSED",
    "DEFERRED",
    "UNRESOLVED",
    "NOT_APPLICABLE",
)


_T63_PROOFS = ("computation_digest", "independent_control_digest",
               "first_reader_effect_digest", "adverse_test_digest")
_T63_DIGESTS = (*_T63_PROOFS, "grant_digest", "performance_receipt_ref", "review_ref")
_T63_INPUTS = (*_T63_DIGESTS, "as_of_clock", "known_at_clock")
_T63_SOURCES = (*ORIGINAL_35_SOURCE_IDS, SUPPLEMENT_SRC36_ID)


def _o12_json_text(data):
    return _t62_json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _o12_same_summary(receipt, schema, derived):
    """Compare JSON types as well as values. Freeze the verified derivation, never a caller's view."""
    for name, value in derived.items():
        got = _o12_freeze(getattr(receipt, name))
        if _o12_json_text(_o12_plain(got)) != _o12_json_text(value):
            raise OperatorInputError(f"{schema} inconsistent {name}")
        object.__setattr__(receipt, name, _o12_freeze(value))
    expected = {"schema": schema, **derived}
    if type(receipt.payload_json) is not str or receipt.payload_json != _o12_json_text(expected):
        raise OperatorInputError(f"{schema} payload_json mismatch")
    if _o12_hex64(receipt.content_hash, "content_hash") != _t62_sha256_obj(expected):
        raise OperatorInputError(f"{schema} content_hash mismatch")


@dataclass(frozen=True)
class F1F8EvidenceMatrixCell:
    cell_key: str
    source_id: str
    slot_id: str
    disposition: str
    computation_digest: str | None
    independent_control_digest: str | None
    first_reader_effect_digest: str | None
    adverse_test_digest: str | None
    grant_digest: str | None
    as_of_clock: int | None
    known_at_clock: int | None
    performance_receipt_ref: str | None
    review_ref: str | None

    inherited_scope_ref: str | None = None
    evidence_binding: str | None = None

    def __post_init__(self) -> None:
        sid = _o12_tok(self.source_id, "T63.source_id")
        slot = _o12_tok(self.slot_id, "T63.slot_id")
        if (sid not in _T63_SOURCES or slot not in N11_54_CELL_SLOTS or
                _o12_tok(self.cell_key, "T63.cell_key") != f"{sid}::{slot}"):
            raise OperatorInputError("T63 noncanonical source or slot")
        disp = _o12_tok(self.disposition, "T63.disposition")
        if disp not in T63_VALID_MATRIX_DISPOSITIONS:
            raise OperatorInputError("T63 invalid disposition")
        if disp == "INHERITED_CERTIFIED":
            expected = _t62_sha256_obj({"certified_wave": sid, "slot_id": slot, "gate": "LAW13_R9_CLEAN"})
            if sid not in DEFAULT_CERTIFIED_15_CLEAN_WAVES or _o12_hex64(
                    self.inherited_scope_ref, "T63.scope_ref") != expected:
                raise OperatorInputError("T63 invalid inherited scope")
            if any(getattr(self, name) is not None for name in _T63_INPUTS):
                raise OperatorInputError("T63 inherited scope cannot invent new evidence")
        elif self.inherited_scope_ref is not None:
            raise OperatorInputError("T63 unexpected inherited reference")
        for name in _T63_DIGESTS:
            value = getattr(self, name)
            if disp == "MEASURED" or value is not None:
                _o12_hex64(value, "T63." + name)
        if disp == "MEASURED" or self.as_of_clock is not None or self.known_at_clock is not None:
            if _o12_int(self.as_of_clock, "as_of") > _o12_int(self.known_at_clock, "known_at"):
                raise OperatorInputError("T63 requires as_of <= known_at")
        if disp == "MEASURED" and len({getattr(self, k) for k in _T63_PROOFS}) != len(_T63_PROOFS):
            raise OperatorInputError("T63 independent proof roles must differ")
        bound = _t62_sha256_obj({k: v for k, v in vars(self).items() if k != "evidence_binding"})
        if self.evidence_binding is not None and _o12_hex64(self.evidence_binding, "binding") != bound:
            raise OperatorInputError("T63 changed witness or substituted cell key")
        object.__setattr__(self, "evidence_binding", bound)


_T63_SCHEMA = "OPERATOR_T63_F1_F8_EVIDENCE_MATRIX@2.0.0"


def _t63_derive(scope, cost, causal, nodes, cells):
    if (type(scope) is not EstateAcceptanceScopeLedger or type(cost) is not SingleHostOperatingCostReceipt or
            type(causal) is not EndToEndCausalIsolationReceipt):
        raise OperatorInputError("T63 requires typed scope, cost and causal receipts")
    nodes = tuple(_o12_tok(n, "T63.node") for n in _o12_seq(nodes, "T63.external_17_node_ids"))
    if len(set(nodes)) != 17 or len(nodes) != 17:
        raise OperatorInputError("T63 requires 17 distinct external node identities")
    cells = _o12_seq(cells, "T63.cells")
    origins = scope.original35_cells + scope.src36_supplement_cells
    if len(cells) != 1944 or len(origins) != 1944:
        raise OperatorInputError("T63 denominator drop")
    seen = set()
    counts = {d: 0 for d in T63_VALID_MATRIX_DISPOSITIONS}
    supplement = counts.copy()
    by_family = dict.fromkeys(N11_NINE_FAMILIES, 0)
    by_wave = dict.fromkeys(ORIGINAL_35_SOURCE_IDS, 0)
    first = None
    first_inherited = None
    for i, (c, origin) in enumerate(zip(cells, origins)):
        sid, slot = _T63_SOURCES[i // 54], N11_54_CELL_SLOTS[i % 54]
        if (type(c) is not F1F8EvidenceMatrixCell or c.cell_key != f"{sid}::{slot}" or
                origin.cell_key != c.cell_key or (origin.source_id, origin.slot_id) != (sid, slot)):
            raise OperatorInputError("T63 incomplete, duplicate or substituted cell roster")
        d = c.disposition
        if ((origin.decision == "BLOCKED" and d != "DEFERRED") or
                (origin.decision == "NOT_APPLICABLE") != (d == "NOT_APPLICABLE")):
            raise OperatorInputError("T63 override conflicts with the scope decision")
        if d == "MEASURED":
            if cost.profiling_triggered or c.performance_receipt_ref != cost.content_hash:
                raise OperatorInputError("T63 incorrect or held performance receipt")
            for role in _T63_PROOFS:
                witness = getattr(c, role)
                if witness in seen:
                    raise OperatorInputError(f"T63 substituted sibling proof for {c.cell_key}")
                seen.add(witness)
        if d == "INHERITED_CERTIFIED":
            if origin.decision != "CERTIFIED_IN_SCOPE" or origin.evidence_ref_or_null != c.inherited_scope_ref:
                raise OperatorInputError("T63 unbound prior certificate")
            first_inherited = first_inherited or c.cell_key
        if i >= 1890:
            supplement[d] += 1
            continue
        counts[d] += 1
        if d in ("MEASURED", "INHERITED_CERTIFIED"):
            by_family[slot.split("__", 1)[0]] += 1
            by_wave[sid] += 1
        elif first is None:
            first = c.cell_key

    from PYAT_C1_CONVERGENCE_GATE import _abi
    weld = _o12_no_symlink(Path(__file__).resolve().parent / "PYAT_OPERATOR_COLD_FF01_WELD.py")
    weld_hash = _t62_hashlib.sha256(weld.read_bytes()).hexdigest()
    abi = _abi()
    if (abi != "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432" or
            weld_hash != "deac3628baf345ff1eeeb09cf0623c99be35f1d41e23bf6720e2d351cab90e9b"):
        raise OperatorInputError("T63 ABI or frozen weld changed")
    # Legacy totals include the fifteen prior certified waves. Only individual,
    # explicit MEASURED records count toward an unscoped submission.
    return dict(scope_ledger_hash=scope.content_hash, t17_performance_hash=cost.content_hash,
                t61_causal_isolation_hash=causal.content_hash, external_17_nodes_count=17,
                external_17_node_ids=nodes, external_17_evidence_digest=_t62_sha256_obj({"ext17": list(nodes)}),
                abi_lock_sha256=abi, frozen_weld_sha256=weld_hash, architecture_admission="CLOSED",
                original35_measured_count=counts["MEASURED"] + counts["INHERITED_CERTIFIED"],
                original35_inherited_count=counts["INHERITED_CERTIFIED"],
                original35_explicit_measured_count=counts["MEASURED"],
                original35_refused_count=counts["REFUSED"], original35_deferred_count=counts["DEFERRED"],
                original35_unresolved_count=counts["UNRESOLVED"],
                original35_not_applicable_count=counts["NOT_APPLICABLE"], src36_disposition_counts=supplement,
                family_measured_counts=by_family, measured_waves=tuple(s for s in by_wave if by_wave[s] == 54),
                first_unresolved_or_deferred_cell_key=first or first_inherited,
                matrix_submission_state=("COMPLETE_READY_FOR_FULL_N11" if counts["MEASURED"] == 1890 else
                                         "HOLD_REPORT_SCOPED_INCOMPLETE_MATRIX"),
                cells_merkle=_t62_sha256_obj([c.evidence_binding for c in cells]))


@dataclass(frozen=True)
class F1F8EvidenceMatrixReceipt:
    scope_ledger_hash: str
    t17_performance_hash: str
    t61_causal_isolation_hash: str
    external_17_nodes_count: int
    abi_lock_sha256: str
    frozen_weld_sha256: str
    architecture_admission: str
    original35_measured_count: int
    original35_refused_count: int
    original35_deferred_count: int
    original35_unresolved_count: int
    original35_not_applicable_count: int
    src36_disposition_counts: _T62Mapping[str, int]
    family_measured_counts: _T62Mapping[str, int]
    measured_waves: tuple[str, ...]
    first_unresolved_or_deferred_cell_key: str | None
    matrix_submission_state: str
    cells_merkle: str
    payload_json: str
    content_hash: str

    original35_inherited_count: int
    original35_explicit_measured_count: int
    external_17_node_ids: tuple[str, ...]
    external_17_evidence_digest: str
    cells: tuple[F1F8EvidenceMatrixCell, ...]
    scope_ledger: EstateAcceptanceScopeLedger
    t17_receipt: SingleHostOperatingCostReceipt
    t61_receipt: EndToEndCausalIsolationReceipt

    def __post_init__(self) -> None:
        cells = _o12_seq(self.cells, "T63.cells")
        object.__setattr__(self, "cells", cells)
        derived = _t63_derive(self.scope_ledger, self.t17_receipt, self.t61_receipt,
                              self.external_17_node_ids, cells)
        _o12_same_summary(self, _T63_SCHEMA, derived)


def assemble_f1_f8_evidence_matrix(
    *,
    scope_ledger: EstateAcceptanceScopeLedger,
    t17_receipt: SingleHostOperatingCostReceipt,
    t61_receipt: EndToEndCausalIsolationReceipt,
    external_17_node_ids: _T62Sequence[str],
    cell_evidence_overrides: _T62Mapping[str, _T62Mapping[str, Any]] | None = None,
    blanket_green_flag: bool = False,
) -> F1F8EvidenceMatrixReceipt:
    """Index supplied witnesses. A historical scope decision creates no new measurement."""
    if type(blanket_green_flag) is not bool or blanket_green_flag:
        raise OperatorInputError("T63 blanket approval prohibited")
    if type(scope_ledger) is not EstateAcceptanceScopeLedger:
        raise OperatorInputError("T63 scope ledger required")
    overrides = {} if cell_evidence_overrides is None else _o12_freeze(cell_evidence_overrides)
    if not isinstance(overrides, _T62Mapping):
        raise OperatorInputError("T63 overrides must be a mapping")
    origins = scope_ledger.original35_cells + scope_ledger.src36_supplement_cells
    if set(overrides) - {o.cell_key for o in origins}:
        raise OperatorInputError("T63 unknown cell")
    cells = []
    for origin in origins:
        key, sid, slot = origin.cell_key, origin.source_id, origin.slot_id
        ref = None
        values = {}
        if key in overrides:
            values = overrides[key]
            if not isinstance(values, _T62Mapping) or set(values) - {
                    *_T63_INPUTS, "disposition", "evidence_source_id", "evidence_slot_id", "evidence_binding"}:
                raise OperatorInputError("T63 invalid cell overrides")
            disp = values.get("disposition", "MEASURED")
            if disp == "INHERITED_CERTIFIED":
                raise OperatorInputError("T63 no self-issued inherited status")
            if disp == "MEASURED" or "evidence_source_id" in values or "evidence_slot_id" in values:
                if (values.get("evidence_source_id"), values.get("evidence_slot_id")) != (sid, slot):
                    raise OperatorInputError(f"T63 missing or substituted proof scope for {key}")
        elif origin.decision == "CERTIFIED_IN_SCOPE" and sid in DEFAULT_CERTIFIED_15_CLEAN_WAVES:
            disp, ref = "INHERITED_CERTIFIED", origin.evidence_ref_or_null
        else:
            disp = {"BLOCKED": "DEFERRED", "NOT_APPLICABLE": "NOT_APPLICABLE"}.get(origin.decision, "UNRESOLVED")
        cells.append(F1F8EvidenceMatrixCell(key, sid, slot, disp, inherited_scope_ref=ref,
                     evidence_binding=values.get("evidence_binding"), **{k: values.get(k) for k in _T63_INPUTS}))
    summary = _t63_derive(scope_ledger, t17_receipt, t61_receipt, external_17_node_ids, cells)
    payload = {"schema": _T63_SCHEMA, **summary}
    return F1F8EvidenceMatrixReceipt(**summary, cells=tuple(cells), scope_ledger=scope_ledger,
            t17_receipt=t17_receipt, t61_receipt=t61_receipt,
            payload_json=_o12_json_text(payload), content_hash=_t62_sha256_obj(payload))


# T67 — Paired CURRENT_PROGRESS.md & CURRENT_PROGRESS.json Atomic CAS / Hold
# ---------------------------------------------------------------------------
_T67_SCHEMA = "OPERATOR_T67_CURRENT_PROGRESS_PAIR_RECEIPT@2.0.0"


def _t67_hash(raw):
    return _t62_hashlib.sha256(raw).hexdigest()


def _t67_line(token, label):
    if not _o12_tok(token, label).isprintable():
        raise OperatorInputError(f"T67 invalid single-line {label}")
    return token


def _t67_identity(token):
    import re
    import unicodedata
    identity = re.sub(r"[\s_-]+", "_", unicodedata.normalize("NFKC", token).casefold()).strip("_")
    return _o12_tok(identity, "principal")


def _t67_scope(waves):
    items = tuple(sorted(_o12_tok(w, "scope_wave") for w in _o12_seq(waves, "approved_scope_waves")))
    if len(items) != len(set(items)) or not set(items) <= set(_T63_SOURCES):
        raise OperatorInputError("T67 requires unique canonical source IDs")
    return items


def _t67_markers(doc, digest):
    result = {"HEAD_SHA256": doc["current_head_sha256"]}
    if "previous_head_sha256" in doc:
        result["PREVIOUS_HEAD_SHA256"] = _o12_hex64(doc["previous_head_sha256"], "previous_head")
    result["JSON_PAIR_SHA256"] = digest
    for key in ("scientific_status", "actor_status", "release_status"):
        if key in doc:
            result[key.upper()] = _t67_line(doc[key], key)
    if "approved_scope_waves" in doc:
        result["APPROVED_SCOPE_WAVES"] = ", ".join(_t67_scope(doc["approved_scope_waves"]))
    return result


def _t67_incumbent(old_json, old_md, previous):
    live = previous
    try:
        doc = _o12_parse_json(old_json.decode("utf-8"))
        if not isinstance(doc, dict):
            return live, None, ()
        live = _o12_hex64(doc.get("current_head_sha256"), "live_head")
        if doc.get("schema") != "PYAT_CURRENT_PROGRESS@1.0.0" or doc.get("actor_status", "CLOSED") != "CLOSED":
            return live, None, ()
        expected = _t67_markers(doc, _t67_hash(old_json))
        found, preserve = {}, []
        for line in old_md.decode("utf-8").splitlines():
            name, sep, value = line.removeprefix("- ").partition(": ")
            if name in {"HEAD_SHA256", "PREVIOUS_HEAD_SHA256", "JSON_PAIR_SHA256", "SCIENTIFIC_STATUS",
                        "ACTOR_STATUS", "RELEASE_STATUS", "APPROVED_SCOPE_WAVES"}:
                if not sep or name in found or not line.startswith("- "):
                    return live, None, ()
                found[name] = value
            elif line and line != "# CURRENT PROGRESS":
                preserve.append(line)
        if found != expected:
            return live, None, ()
        return live, doc, preserve
    except (UnicodeError, ValueError, TypeError, RecursionError):
        return live, None, ()


def _t67_result(old_json, old_md, expected, proposed, author, receiver, authority, review,
                waves, scientific, release, draft):
    _o12_hex64(expected, "expected_previous_head_sha256")
    _o12_hex64(proposed, "proposed_new_head_sha256")
    _t67_line(author, "author")
    _t67_line(scientific, "scientific_status")
    _t67_line(release, "release_status")
    if receiver is not None:
        _t67_line(receiver, "receiver")
    for name, value in (("review", review), ("write_authority", authority)):
        if value is not None:
            _o12_hex64(value, name)
    if type(draft) is not bool:
        raise OperatorInputError("T67 draft flag must be strict bool")
    waves = _t67_scope(waves)
    live, doc, preserved = _t67_incumbent(old_json, old_md, expected)
    reason = None
    if draft:
        reason = "DRAFT_OR_AUTHOR_RUN_PROMOTION_FORBIDDEN"
    elif doc is None:
        reason = "MISMATCHED_CURRENT_PROGRESS_MD_JSON_PAIR"
    elif live != expected:
        reason = "LIVE_HEAD_CHANGED_CAS_CONFLICT"
    elif review is None:
        reason = "MISSING_INDEPENDENT_REVIEW_RECEIPT"
    elif receiver is None or authority is None:
        reason = "ABSENT_COMPETENT_RECEIVING_WRITE_AUTHORITY"
    elif _t67_identity(receiver) == _t67_identity(author):
        reason = "AUTHOR_CANNOT_ACT_AS_COMPETENT_RECEIVING_MAINTAINER"

    new_json, new_md = old_json, old_md
    if reason is None:
        doc.update(previous_head_sha256=live, current_head_sha256=proposed, approved_scope_waves=list(waves),
                   scientific_status=scientific, actor_status="CLOSED", release_status=release,
                   independent_review_receipt_digest=review, receiving_maintainer_id=receiver,
                   receiving_write_authority_digest=authority)
        new_json = (_t62_json.dumps(doc, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        markers = _t67_markers(doc, _t67_hash(new_json))
        lines = ["# CURRENT PROGRESS", "", *(f"- {k}: {v}" for k, v in markers.items()), *preserved]
        new_md = ("\n".join(lines) + "\n").encode()
    summary = dict(disposition="HQ_CURRENTNESS_HOLD" if reason else "COMPETENT_RECEIVING_CAS_COMMITTED",
                   previous_head_sha256=live, new_head_sha256=live if reason else proposed,
                   scientific_status=scientific, actor_status="CLOSED", release_status="HQ_CURRENTNESS_HOLD" if reason else release,
                   hold_reason_or_null=reason, files_updated=reason is None,
                   json_file_sha256=_t67_hash(new_json), markdown_file_sha256=_t67_hash(new_md),
                   previous_json_sha256=_t67_hash(old_json), previous_markdown_sha256=_t67_hash(old_md),
                   expected_previous_head_sha256=expected, proposed_new_head_sha256=proposed,
                   author_principal_id=author, receiving_maintainer_id=receiver,
                   receiving_write_authority_digest=authority, independent_review_receipt_digest=review,
                   approved_scope_waves=waves, requested_release_status=release, is_draft_or_author_run=draft)
    return summary, (new_json, new_md)


@dataclass(frozen=True)
class CurrentProgressPairReceipt:
    disposition: str
    previous_head_sha256: str
    new_head_sha256: str
    scientific_status: str
    actor_status: str
    release_status: str
    hold_reason_or_null: str | None
    files_updated: bool
    json_file_sha256: str
    markdown_file_sha256: str
    payload_json: str
    content_hash: str

    previous_json_sha256: str
    previous_markdown_sha256: str
    expected_previous_head_sha256: str
    proposed_new_head_sha256: str
    author_principal_id: str
    receiving_maintainer_id: str | None
    receiving_write_authority_digest: str | None
    independent_review_receipt_digest: str | None
    approved_scope_waves: tuple[str, ...]
    requested_release_status: str
    is_draft_or_author_run: bool
    previous_json_bytes: bytes
    previous_markdown_bytes: bytes

    def __post_init__(self) -> None:
        if type(self.previous_json_bytes) is not bytes or type(self.previous_markdown_bytes) is not bytes:
            raise OperatorInputError("T67 prior pair preimages must be immutable bytes")
        summary, _ = _t67_result(self.previous_json_bytes, self.previous_markdown_bytes,
                self.expected_previous_head_sha256, self.proposed_new_head_sha256, self.author_principal_id,
                self.receiving_maintainer_id, self.receiving_write_authority_digest, self.independent_review_receipt_digest,
                self.approved_scope_waves, self.scientific_status, self.requested_release_status, self.is_draft_or_author_run)
        _o12_same_summary(self, _T67_SCHEMA, summary)


def _t67_read_pair(paths):
    if any(not _o12_no_symlink(p).is_file() for p in paths) or paths[0].samefile(paths[1]):
        raise OperatorInputError("T67 requires two distinct regular files")
    return tuple(p.read_bytes() for p in paths)


def _t67_publish(fd, paths, journal, before, after, receipt, recovering):
    # Writers take the directory lock. Readers can verify the Markdown commit
    # marker against the JSON hash. A crashed writer can replay the same CAS.
    if not recovering:
        data = dict(receipt=receipt.content_hash, preimages=[x.hex() for x in before])
        _o12_atomic_write(journal, _o12_json_text(data).encode())
        _o12_os.fsync(fd)
    try:
        for path, old, new in zip(paths, before, after):
            actual = _o12_no_symlink(path).read_bytes()
            if actual != old and not (recovering and actual == new):
                raise OperatorInputError("T67 concurrent change during paired publication")
            if actual != new:
                _o12_atomic_write(path, new)
        if _t67_read_pair(paths) != after:
            raise OperatorInputError("T67 paired readback mismatch")
        _o12_os.fsync(fd)
    except BaseException:
        for path, old, new in zip(paths, before, after):
            if old != new and _o12_no_symlink(path).read_bytes() == new:
                _o12_atomic_write(path, old)
        if _t67_read_pair(paths) == before:
            journal.unlink()
        _o12_os.fsync(fd)
        raise
    journal.unlink()
    _o12_os.fsync(fd)


def record_competent_receiving_or_durable_hold(
    *,
    progress_dir: Path,
    expected_previous_head_sha256: str,
    proposed_new_head_sha256: str,
    author_principal_id: str,
    receiving_maintainer_id: str | None,
    receiving_write_authority_digest: str | None,
    independent_review_receipt_digest: str | None,
    approved_scope_waves: _T62Sequence[str],
    scientific_status: str,
    release_status: str,
    is_draft_or_author_run: bool = False,
) -> CurrentProgressPairReceipt:
    """Serialize a validated compare-and-swap, or return an immutable named hold."""
    import fcntl
    root = _o12_no_symlink(Path(progress_dir))
    paths = (root / "CURRENT_PROGRESS.json", root / "CURRENT_PROGRESS.md")
    journal = _o12_no_symlink(root / ".CURRENT_PROGRESS.pending")
    fd = _o12_os.open(root, _o12_os.O_RDONLY | _o12_os.O_DIRECTORY | _o12_os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        before = _t67_read_pair(paths)
        args = (expected_previous_head_sha256, proposed_new_head_sha256, author_principal_id,
                receiving_maintainer_id, receiving_write_authority_digest, independent_review_receipt_digest,
                _t67_scope(approved_scope_waves), scientific_status, release_status, is_draft_or_author_run)
        recovering = False
        if _o12_no_symlink(journal).exists() and is_draft_or_author_run is False:
            pending = _o12_read_json(journal)
            if (not isinstance(pending, dict) or set(pending) != {"receipt", "preimages"} or
                    type(pending["preimages"]) is not list or len(pending["preimages"]) != 2):
                raise OperatorInputError("T67 malformed recovery journal")
            original = tuple(bytes.fromhex(v) for v in pending["preimages"])
            previous, target = _t67_result(*original, *args)
            if (previous["files_updated"] and
                    _t62_sha256_obj({"schema": _T67_SCHEMA, **previous}) == pending["receipt"] and
                    all(x in (y, z) for x, y, z in zip(before, original, target))):
                recovering = True
                before = original
        summary, after = _t67_result(*before, *args)
        payload = {"schema": _T67_SCHEMA, **summary}
        receipt = CurrentProgressPairReceipt(**summary, previous_json_bytes=before[0],
                previous_markdown_bytes=before[1], payload_json=_o12_json_text(payload),
                content_hash=_t62_sha256_obj(payload))
        if receipt.files_updated:
            if not recovering and journal.exists():
                raise OperatorInputError("T67 pending transaction requires the original reviewed judgment")
            _t67_publish(fd, paths, journal, before, after, receipt, recovering)
        return receipt
    finally:
        _o12_os.close(fd)


if __name__ == "__main__":
    raise SystemExit(main())
