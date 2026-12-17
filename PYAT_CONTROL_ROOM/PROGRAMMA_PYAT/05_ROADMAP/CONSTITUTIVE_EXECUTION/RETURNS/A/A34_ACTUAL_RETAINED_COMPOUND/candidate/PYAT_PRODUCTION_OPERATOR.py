"""One typed operational entrypoint for retained empirical science.

This module composes existing owners only: R13 country preparation/execution,
R5 FORGE tranche orchestration, S2-F durable publication and cold reopening,
the native-to-MASTRA Study adapter and recipient operations. It is not a
replacement engine and does not mint source, actor, result-use or export
authority.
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
        record["r13"] = {
            "worktree": str(r13._paths()[0]),
            "project": str(r13._paths()[1]),
            "production_root": str(r13._paths()[2]),
            "country_keys": sorted(r13.COUNTRY_KEYS),
        }
    except Exception as exc:
        record["r13"]["error"] = str(exc)
    return record


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("dependencies", help="show exact external dependency bindings")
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
    args = ap.parse_args(argv)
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


if __name__ == "__main__":
    raise SystemExit(main())
