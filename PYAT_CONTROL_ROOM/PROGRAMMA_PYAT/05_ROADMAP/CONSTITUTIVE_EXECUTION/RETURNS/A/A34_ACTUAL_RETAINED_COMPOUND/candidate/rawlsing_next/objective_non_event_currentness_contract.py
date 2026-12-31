from __future__ import annotations

from dataclasses import dataclass

from rawlsing_next.m4_v557_v558_publication_repository import AuthorityRef, ExactRef, semantic_hash

CONTRACT_ID = "PREV3_D05_NON_EVENT_CURRENTNESS_COMPATIBILITY@1.0.0"
CONTRACT_HASH = "80d361179530d84e08b48094a6cc68d0864365dc396d8740e4dffd20d80bb6c0"
CONTRACT_REF = ExactRef(
    "PREV3_D05_NON_EVENT_CURRENTNESS_COMPATIBILITY_CONTRACT",
    f"D05CURCOMPAT:{CONTRACT_HASH}",
    CONTRACT_HASH,
)
RECEIPT_SCHEMA = "PREV3_OBJECTIVE_NON_EVENT_CURRENTNESS_RECEIPT@1.0.0"
RECEIPT_KIND = "PREV3_OBJECTIVE_NON_EVENT_CURRENTNESS_RECEIPT"
STATES = frozenset({"CURRENT", "STALE", "REFRESH_REQUIRED", "INVALID"})


@dataclass(frozen=True)
class ObjectiveNonEventCurrentnessReceipt:
    receipt_id: str
    receipt_hash: str
    schema: str
    compatibility_contract_ref: ExactRef
    state: str
    authority_ref: AuthorityRef
    structural_currentness_basis_ref: ExactRef
    decision_effective_time_ref: ExactRef
    non_event_resolution_receipt_ref: ExactRef
    selection_record_ref: ExactRef
    producer_object_ref: ExactRef
    world_or_release_root_ref: ExactRef

    @property
    def ref(self) -> ExactRef:
        return ExactRef(RECEIPT_KIND, self.receipt_id, self.receipt_hash)


def receipt_material(receipt: ObjectiveNonEventCurrentnessReceipt):
    return {
        "schema": RECEIPT_SCHEMA,
        "compatibility_contract_ref": receipt.compatibility_contract_ref.as_dict(),
        "state": receipt.state,
        "authority_ref": receipt.authority_ref.as_dict(),
        "structural_currentness_basis_ref": receipt.structural_currentness_basis_ref.as_dict(),
        "decision_effective_time_ref": receipt.decision_effective_time_ref.as_dict(),
        "non_event_resolution_receipt_ref": receipt.non_event_resolution_receipt_ref.as_dict(),
        "selection_record_ref": receipt.selection_record_ref.as_dict(),
        "producer_object_ref": receipt.producer_object_ref.as_dict(),
        "world_or_release_root_ref": receipt.world_or_release_root_ref.as_dict(),
    }


def seal_receipt(draft: ObjectiveNonEventCurrentnessReceipt):
    h = semantic_hash(receipt_material(draft))
    return ObjectiveNonEventCurrentnessReceipt(
        f"D05CUR:{h}", h, draft.schema, draft.compatibility_contract_ref, draft.state,
        draft.authority_ref, draft.structural_currentness_basis_ref,
        draft.decision_effective_time_ref, draft.non_event_resolution_receipt_ref,
        draft.selection_record_ref, draft.producer_object_ref, draft.world_or_release_root_ref,
    )

# ---------------------------------------------------------------------------
# Order 10 (R20) T51 — Dual-Clock Non-Event & Availability Interval Revalidation
# ---------------------------------------------------------------------------
from types import MappingProxyType as _D05MappingProxy
from typing import Any, Mapping, Sequence


class NonEventCurrentnessError(ValueError):
    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}" if detail else code)


def _d05_strict_int(v: Any, name: str) -> int:
    if isinstance(v, bool) or not isinstance(v, int):
        raise NonEventCurrentnessError("NON_EVENT_CLOCK_TYPE_INVALID", f"{name} must be strict int")
    return v


def _d05_clean_str(v: Any, name: str) -> str:
    if not isinstance(v, str) or not v.strip() or v != v.strip():
        raise NonEventCurrentnessError("NON_EVENT_FIELD_INVALID", f"{name} must be non-empty trimmed str")
    return v


@dataclass(frozen=True)
class NonEventAvailabilityInterval:
    interval_id: str
    non_event_kind: str
    valid_from_clock: int
    valid_to_clock: int
    published_at_clock: int
    revoked_at_clock_or_null: int | None
    issuer_authority_ref: AuthorityRef
    evidence_basis_ref: ExactRef
    content_hash: str

    def __post_init__(self) -> None:
        iid = _d05_clean_str(self.interval_id, "interval_id")
        nkind = _d05_clean_str(self.non_event_kind, "non_event_kind")
        vf = _d05_strict_int(self.valid_from_clock, "valid_from_clock")
        vt = _d05_strict_int(self.valid_to_clock, "valid_to_clock")
        pub = _d05_strict_int(self.published_at_clock, "published_at_clock")
        if vt < vf:
            raise NonEventCurrentnessError("NON_EVENT_INTERVAL_INVERTED", f"{vt} < {vf}")
        rev = self.revoked_at_clock_or_null
        if rev is not None:
            rev = _d05_strict_int(rev, "revoked_at_clock_or_null")
            if rev < pub:
                raise NonEventCurrentnessError("NON_EVENT_REVOCATION_BEFORE_PUBLICATION", f"{rev} < {pub}")
        if not isinstance(self.issuer_authority_ref, AuthorityRef):
            raise NonEventCurrentnessError("NON_EVENT_ISSUER_INVALID", "issuer_authority_ref must be AuthorityRef")
        if not isinstance(self.evidence_basis_ref, ExactRef):
            raise NonEventCurrentnessError("NON_EVENT_BASIS_INVALID", "evidence_basis_ref must be ExactRef")
        low_issuer = self.issuer_authority_ref.authority_id.casefold().replace("-", "_").replace(" ", "_")
        if any(bad in low_issuer for bad in ("fabricated", "self_issued", "test_only", "mock", "proposer", "untrusted")):
            raise NonEventCurrentnessError("FABRICATED_OR_UNAUTHORIZED_NON_EVENT", self.issuer_authority_ref.authority_id)
        expected_h = semantic_hash({
            "interval_id": iid,
            "non_event_kind": nkind,
            "valid_from_clock": vf,
            "valid_to_clock": vt,
            "published_at_clock": pub,
            "revoked_at_clock_or_null": rev,
            "issuer_authority_ref": self.issuer_authority_ref.as_dict(),
            "evidence_basis_ref": self.evidence_basis_ref.as_dict(),
        })
        if self.content_hash != expected_h:
            raise NonEventCurrentnessError("NON_EVENT_INTERVAL_HASH_TAMPERED", "content_hash mismatch")


def make_non_event_availability_interval(
    *,
    interval_id: str,
    non_event_kind: str,
    valid_from_clock: int,
    valid_to_clock: int,
    published_at_clock: int,
    issuer_authority_ref: AuthorityRef,
    evidence_basis_ref: ExactRef,
    revoked_at_clock_or_null: int | None = None,
) -> NonEventAvailabilityInterval:
    iid = _d05_clean_str(interval_id, "interval_id")
    nkind = _d05_clean_str(non_event_kind, "non_event_kind")
    vf = _d05_strict_int(valid_from_clock, "valid_from_clock")
    vt = _d05_strict_int(valid_to_clock, "valid_to_clock")
    pub = _d05_strict_int(published_at_clock, "published_at_clock")
    rev = None if revoked_at_clock_or_null is None else _d05_strict_int(revoked_at_clock_or_null, "revoked_at_clock_or_null")
    if not isinstance(issuer_authority_ref, AuthorityRef) or not isinstance(evidence_basis_ref, ExactRef):
        raise NonEventCurrentnessError("NON_EVENT_REF_TYPE_INVALID", "AuthorityRef and ExactRef required")
    h = semantic_hash({
        "interval_id": iid,
        "non_event_kind": nkind,
        "valid_from_clock": vf,
        "valid_to_clock": vt,
        "published_at_clock": pub,
        "revoked_at_clock_or_null": rev,
        "issuer_authority_ref": issuer_authority_ref.as_dict(),
        "evidence_basis_ref": evidence_basis_ref.as_dict(),
    })
    return NonEventAvailabilityInterval(
        interval_id=iid,
        non_event_kind=nkind,
        valid_from_clock=vf,
        valid_to_clock=vt,
        published_at_clock=pub,
        revoked_at_clock_or_null=rev,
        issuer_authority_ref=issuer_authority_ref,
        evidence_basis_ref=evidence_basis_ref,
        content_hash=h,
    )


def evaluate_dual_clock_non_event_currentness(
    *,
    interval: NonEventAvailabilityInterval,
    valid_clock: int,
    knowledge_clock: int,
    trusted_issuer_ids: Sequence[str],
    non_event_resolution_receipt_ref: ExactRef,
    selection_record_ref: ExactRef,
    producer_object_ref: ExactRef,
    world_or_release_root_ref: ExactRef,
) -> ObjectiveNonEventCurrentnessReceipt:
    """Evaluate non-event availability at both valid_clock and knowledge_clock and seal an authentic D05 receipt."""
    if not isinstance(interval, NonEventAvailabilityInterval):
        raise NonEventCurrentnessError("NON_EVENT_INTERVAL_REQUIRED", "NonEventAvailabilityInterval required")
    vc = _d05_strict_int(valid_clock, "valid_clock")
    kc = _d05_strict_int(knowledge_clock, "knowledge_clock")
    if kc < vc:
        raise NonEventCurrentnessError("DUAL_CLOCK_RETROSPECTIVE_LEAKAGE", f"knowledge_clock {kc} < valid_clock {vc}")
    if isinstance(trusted_issuer_ids, (str, bytes)) or not isinstance(trusted_issuer_ids, Sequence) or not trusted_issuer_ids:
        raise NonEventCurrentnessError("TRUSTED_ISSUERS_REQUIRED", "non-empty sequence of trusted_issuer_ids required")
    trusted = {_d05_clean_str(x, "trusted_issuer_id") for x in trusted_issuer_ids}
    if interval.issuer_authority_ref.authority_id not in trusted:
        raise NonEventCurrentnessError("FABRICATED_OR_UNTRUSTED_NON_EVENT_ISSUER", interval.issuer_authority_ref.authority_id)
    for r_name, r_obj in (
        ("non_event_resolution_receipt_ref", non_event_resolution_receipt_ref),
        ("selection_record_ref", selection_record_ref),
        ("producer_object_ref", producer_object_ref),
        ("world_or_release_root_ref", world_or_release_root_ref),
    ):
        if not isinstance(r_obj, ExactRef):
            raise NonEventCurrentnessError("NON_EVENT_REF_TYPE_INVALID", r_name)

    if interval.published_at_clock > kc:
        raise NonEventCurrentnessError("NON_EVENT_POST_KNOWLEDGE_CUTOFF", f"published_at {interval.published_at_clock} > knowledge_clock {kc}")

    if interval.revoked_at_clock_or_null is not None and interval.revoked_at_clock_or_null <= kc:
        computed_state = "INVALID"
    elif vc < interval.valid_from_clock:
        computed_state = "REFRESH_REQUIRED"
    elif vc > interval.valid_to_clock:
        computed_state = "STALE"
    else:
        computed_state = "CURRENT"

    time_hash = semantic_hash({"valid_clock": vc, "knowledge_clock": kc, "interval_hash": interval.content_hash})
    time_ref = ExactRef("DUAL_CLOCK_EFFECTIVE_TIME", f"DUALCLOCK:{time_hash}", time_hash)
    draft = ObjectiveNonEventCurrentnessReceipt(
        receipt_id="DRAFT",
        receipt_hash="0" * 64,
        schema=RECEIPT_SCHEMA,
        compatibility_contract_ref=CONTRACT_REF,
        state=computed_state,
        authority_ref=interval.issuer_authority_ref,
        structural_currentness_basis_ref=interval.evidence_basis_ref,
        decision_effective_time_ref=time_ref,
        non_event_resolution_receipt_ref=non_event_resolution_receipt_ref,
        selection_record_ref=selection_record_ref,
        producer_object_ref=producer_object_ref,
        world_or_release_root_ref=world_or_release_root_ref,
    )
    return seal_receipt(draft)
