"""Adapter from native retained empirical products to MASTRA scientific inquiry.

The adapter does not fabricate meanings, widen source scope, or replace the
retained product reader. It binds one complete native retained product to a
real retained EmpiricalQuerySpec basis and caller-supplied qualified axis
readings, then recruits the actual mastra.inquiry.Study and recipient owners.
Aggregate displays and recorded-only summaries are rejected as preimages.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from mastra import recipient as recipient_engine
from mastra.families import Held
from mastra.inquiry import Finding, Reading, Study
from rawlsing_next.pre553_empirical_objects import ExactRef, exact_ref
from rawlsing_next.pre553_saved_durable_delivery import (
    ColdSavedProduct, _OriginalCountryDeliveryScope,
)


class NativeRetainedAdapterError(ValueError):
    pass


def _require(ok, message):
    if not ok:
        raise NativeRetainedAdapterError(message)


@dataclass(frozen=True)
class QualifiedAxis:
    name: str
    ref: ExactRef
    reading: Reading
    qualification_ref: str
    warrant: str

    def __post_init__(self):
        _require(type(self.name) is str and bool(self.name.strip()), "axis name required")
        _require(type(self.ref) is ExactRef, "axis ref must be ExactRef")
        _require(type(self.reading) is Reading, "axis reading must be mastra Reading")
        _require(type(self.qualification_ref) is str and bool(self.qualification_ref.strip()),
                 "qualified axis requires source qualification ref")
        _require(type(self.warrant) is str and bool(self.warrant.strip()),
                 "qualified axis requires semantic warrant")
        r = self.reading
        _require(type(r.meaning) is str and bool(r.meaning.strip()), "reading meaning required")
        _require(type(r.ancestry) is tuple and bool(r.ancestry), "reading ancestry required")
        _require(type(r.edition) is str and bool(r.edition.strip()), "reading edition required")
        _require(type(r.positive) is frozenset and type(r.negative) is frozenset,
                 "reading positive/negative sets required")
        _require(type(r.contrast) is str, "reading contrast text required")


@dataclass(frozen=True)
class RecruitedScientificStudy:
    product: ColdSavedProduct
    basis_query_ref: ExactRef
    basis_read: object
    study: Study
    qualifications: tuple
    positions: tuple
    source_scope: str
    result_use_action: str | None = None

    def audit_record(self):
        return {
            "schema": "PYAT_NATIVE_TO_MASTRA_STUDY_BINDING@1",
            "product_root": self.product._question_root(),
            "basis_query_ref": self.basis_query_ref.as_dict(),
            "basis_observation_ref": self.basis_read.observation_scope.ref.as_dict()
                if hasattr(self.basis_read, "observation_scope") else None,
            "source_scope": self.source_scope,
            "result_use_action": self.result_use_action,
            "positions": self.positions,
            "axes": [
                {"name": q.name, "ref": q.ref.as_dict(),
                 "meaning": q.reading.meaning, "ancestry": q.reading.ancestry,
                 "edition": q.reading.edition,
                 "qualification_ref": q.qualification_ref, "warrant": q.warrant}
                for q in self.qualifications
            ],
            "limits": ["NO_AGGREGATE_DISPLAY_PREIMAGE", "NO_FABRICATED_MEANING",
                       "NO_EXPORT_AUTHORITY", "NO_SOURCE_ACCESS_AUTHORITY"],
        }


def _retained_component_refs(product):
    _require(type(product) is ColdSavedProduct and product.complete,
             "complete ColdSavedProduct required")
    product._live()
    refs = set()
    for _, query in product._question_catalog():
        topology = query.target_arity_and_topology
        for component in topology["components"]:
            refs.add(exact_ref(component["target_ref"]).key)
    return refs


def recruit_scientific_study(product, basis_query_ref, qualifications, positions=()):
    """Bind a retained native product and qualified roles into a real Study.

    basis_query_ref must name a retained native query with a real S04 basis,
    never an aggregate display or recorded-only summary. Every axis must bind
    an exact target ref present in retained queries and a caller-supplied
    qualified Reading. No meaning is synthesized by this adapter.
    """
    basis_ref = exact_ref(basis_query_ref)
    _require(type(product) is ColdSavedProduct and product.complete,
             "complete native retained product required")
    scope = product._record.scope
    if scope == "ORIGINAL_SOURCE_GRANTED":
        _require(type(product._country_scope) is _OriginalCountryDeliveryScope
                 and product._country_scope.action == "LOCAL_RESULT_SERVE",
                 "original scientific recruitment requires current LOCAL_RESULT_SERVE scope")
        action = product._country_scope.action
    elif scope == "TEST_ONLY_SOURCEFREE":
        action = None
    else:
        _require(False, "unsupported retained product scope")
    # Reading the exact native S04 basis proves this is a real retained
    # EmpiricalQuerySpec query, and checks current custody/result-use.
    basis_read = product.read_s04(basis_ref)
    _require(basis_read is not None and basis_read.first_consumer is not None,
             "retained native S04 basis required")
    _require(type(qualifications) in (tuple, list) and bool(qualifications),
             "nonempty qualified axis tuple required")
    available = _retained_component_refs(product)
    names, refs, meanings, rows = set(), set(), {}, []
    for row in qualifications:
        _require(type(row) is QualifiedAxis, "typed QualifiedAxis required")
        _require(row.name not in names, "duplicate axis name")
        _require(row.ref.key not in refs, "duplicate axis ref")
        _require(row.ref.key in available,
                 "qualified axis ref is not present in this retained product's native queries")
        names.add(row.name)
        refs.add(row.ref.key)
        meanings[row.name] = row.reading
        rows.append(row)
    positions = tuple(positions)
    _require(type(positions) is tuple and len(set(positions)) == len(positions)
             and set(positions) <= names,
             "positions must be distinct declared axis names")
    study = Study(product, basis_ref, {row.name: row.ref for row in rows}, meanings, positions)
    return RecruitedScientificStudy(
        product=product, basis_query_ref=basis_ref, basis_read=basis_read, study=study,
        qualifications=tuple(rows), positions=positions, source_scope=scope,
        result_use_action=action,
    )


def resolve_recipient_owner(recruited, finding):
    """Resolve the actual owner/query through mastra.recipient, preserving
    the retained product identity and its current scope guards."""
    _require(type(recruited) is RecruitedScientificStudy,
             "RecruitedScientificStudy required")
    _require(type(finding) is Finding and any(f is finding for f in recruited.study.findings),
             "finding must be produced by this recruited Study")
    recruited.product._live()
    owner, query = recipient_engine._resolve(recruited.study, finding)
    _require(owner._question_root() == recruited.product._question_root()
             or owner in recruited.study.acquired,
             "recipient owner is not this recruited retained product or acquisition")
    if recruited.source_scope == "ORIGINAL_SOURCE_GRANTED":
        _require(type(owner._country_scope) is _OriginalCountryDeliveryScope
                 and owner._country_scope.action == "LOCAL_RESULT_SERVE",
                 "recipient owner lacks current original serving scope")
    return owner, query


@dataclass(frozen=True)
class ServedQualifiedIntelligence:
    product_root: str
    basis_query_ref: ExactRef
    finding_receipt_ref: ExactRef
    source_scope: str
    method: str
    payload: object
    limits: tuple = (
        "QUALIFIED_RETAINED_NATIVE_PRODUCT_ONLY",
        "NO_AGGREGATE_DISPLAY_AS_PREIMAGE",
        "NO_EXPORT_AUTHORITY",
        "NO_SOURCE_ACCESS_AUTHORITY",
        "NO_SINGLE_POINT_FROM_UNCERTAIN_SUPPORT",
    )

    def audit_record(self):
        return {
            "schema": "PYAT_QUALIFIED_INTELLIGENCE_SERVED@1",
            "product_root": self.product_root,
            "basis_query_ref": self.basis_query_ref.as_dict(),
            "finding_receipt_ref": self.finding_receipt_ref.as_dict(),
            "source_scope": self.source_scope,
            "method": self.method,
            "limits": list(self.limits),
            "export": "DENY",
            "source_access": "DENY",
        }


def serve_qualified_intelligence(recruited, finding, *, method, operation: Callable, **kwargs):
    """Serve qualified intelligence via an existing mastra.recipient operation.

    The supplied operation is invoked on the actual recruited Study and its
    in-session finding after resolution and current scope checks. No aggregate
    display is substituted for the native retained empirical preimage.
    """
    _require(type(recruited) is RecruitedScientificStudy,
             "RecruitedScientificStudy required")
    _require(type(method) is str and bool(method.strip()), "serving method required")
    _require(callable(operation), "downstream serving operation required")
    owner, _ = resolve_recipient_owner(recruited, finding)
    owner._live()
    payload = operation(recruited.study, finding, **kwargs)
    owner._live()
    return ServedQualifiedIntelligence(
        product_root=recruited.product._question_root(),
        basis_query_ref=recruited.basis_query_ref,
        finding_receipt_ref=exact_ref(finding.receipt.ref),
        source_scope=recruited.source_scope,
        method=method,
        payload=payload,
    )
