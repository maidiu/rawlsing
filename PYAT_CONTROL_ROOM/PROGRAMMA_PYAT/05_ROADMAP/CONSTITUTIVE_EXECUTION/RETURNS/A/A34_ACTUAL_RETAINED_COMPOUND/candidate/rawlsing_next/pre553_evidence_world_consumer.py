"""L01 sourcefree R08 -> reviewed world-conditioned N10W first reader.

The host supplies already admitted readers. This adapter issues no admission,
source permission, model rule, or original-source/scientific authority.
"""
from dataclasses import dataclass, replace
from typing import Any

from rawlsing_next.pre553_empirical_objects import ExactRef, canonicalize, semantic_hash
from rawlsing_next.pre553_universal_evidence_binding import EvidenceConsumerReader, TypedValue
from rawlsing_next.pre553_universal_empirical_extension import provide_empirical_possibility_slice_ext


@dataclass(frozen=True)
class EvidenceProviderProjection:
    """R08 provider ABI projection of the actual E41 result, with exact receipt."""
    provider_state: str
    composition_result: Any
    generated_evidence_or_null: Any
    consumer_result_or_null: Any
    receipt_ref: ExactRef


def provide_evidence_world_slice(**kwargs):
    result = provide_empirical_possibility_slice_ext(**kwargs)
    digest = result.extension_receipt.receipt_hash
    return EvidenceProviderProjection(
        result.provider_state, result.composition_result,
        result.generated_evidence_or_null, result.consumer_result_or_null,
        ExactRef("N10E_EMPIRICAL_SLICE_PROVIDER_RECEIPT@1.1",
                 "urn:rawlsing:e41:receipt:sha256:" + digest, digest),
    )


def read_prefix_evidence(prefix):
    """Replay the signed R08 evidence and match every actual consumer determinant."""
    from rawlsing_next.pre553_universal_world_binding import WorldBindingError
    reader = prefix.evidence_reader
    if type(reader) is not EvidenceConsumerReader:
        raise WorldBindingError("R08_ADMITTED_READER_REQUIRED")
    values = reader.read()
    request = reader.request
    bindings = prefix.consumer_query.conditioner_bindings
    if (request.source_universe_ref != prefix.consumer_query.source_universe_ref
            or request.release_ref != prefix.release_ref
            or request.target_ref != prefix.target_ref
            or request.consumer_query_ref != prefix.consumer_query.ref
            or request.producer_query_ref != prefix.query.ref
            or request.predicate_ref != prefix.predicate.ref
            or request.predicate_hash != prefix.predicate.predicate_hash
            or canonicalize(request.risk_set_ref) != canonicalize(prefix.query.risk_set_ref)
            or request.model_rule_hash != prefix.model_rule.rule_hash
            or request.ordered_target_refs != (prefix.target_ref,)
            or len(bindings) != len(prefix.conditions)
            or len(request.ordered_conditions) != len(prefix.conditions)):
        raise WorldBindingError("R08_PREFIX_OWNER_MISMATCH")
    for (ref, value), binding, condition in zip(
            prefix.conditions, bindings, request.ordered_conditions):
        if (ref != binding.empirical_coordinate_ref
                or condition.conditioner_binding_id != binding.binding_id
                or condition.value.material() != TypedValue.build(value).material()):
            raise WorldBindingError("R08_PREFIX_CONDITION_VALUE_MISMATCH")
    return values


def configure_evidence_world_context(*, evidence_readers, prefixes, **kwargs):
    """Current first-consumer entrypoint; every prefix requires a signed R08 read."""
    from rawlsing_next.pre553_universal_world_binding import (
        WorldBindingError, configure_progressive_world_context,
    )
    if not prefixes or len(evidence_readers) != len(prefixes):
        raise WorldBindingError("R08_PREFIX_READER_COUNT_MISMATCH")
    bound = tuple(replace(prefix, evidence_reader=reader)
                  for prefix, reader in zip(prefixes, evidence_readers))
    # A single chain cannot silently change permissions, design or native source
    # labels/clocks while keeping only its model/source universe labels constant.
    identities = []
    for prefix in bound:
        read_prefix_evidence(prefix)
        request = prefix.evidence_reader.request
        identities.append({key: canonicalize(getattr(request, key)) for key in (
            "source_id", "dataset_id", "wave_id", "edition", "byte_digest",
            "instrument_version", "sampled_unit", "reporting_unit", "link_refs",
            "estimand", "weight_method", "design_ref", "uncertainty_method",
            "direction", "role", "consumer_use", "grammar_version",
            "custody_ref", "observation_clock", "reference_clock", "as_of_clock",
            "publication_clock", "permission_ref", "model_rule_hash",
        )})
    if any(identity != identities[0] for identity in identities[1:]):
        raise WorldBindingError("R08_PREFIX_SOURCE_PERMISSION_DESIGN_MISMATCH")
    return configure_progressive_world_context(prefixes=bound, **kwargs)

# ---------------------------------------------------------------------------
# Order 10 (R20) T52 — General N9 World Material Value Reader (Zero Direct Actor Side Effects)
# ---------------------------------------------------------------------------
import json as _ewc_json
from types import MappingProxyType as _EWCMappingProxy
from typing import Any, Mapping, Sequence


@dataclass(frozen=True)
class GeneralWorldMaterialReadReceipt:
    world_view_hash: str
    edition_id: str
    material_key: str
    material_value: Any
    as_of_cut: int
    actor_side_effects: int
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        from rawlsing_next.pre553_universal_world_binding import WorldBindingError, _UWB_HEX64, _uwb_freeze
        if not isinstance(self.world_view_hash, str) or not _UWB_HEX64.fullmatch(self.world_view_hash):
            raise WorldBindingError("EWC_READ_RECEIPT_INVALID", "world_view_hash must be lowercase hex64")
        if not isinstance(self.edition_id, str) or not self.edition_id.strip() or self.edition_id != self.edition_id.strip():
            raise WorldBindingError("EWC_READ_RECEIPT_INVALID", "edition_id must be non-empty trimmed str")
        if not isinstance(self.material_key, str) or not self.material_key.strip() or self.material_key != self.material_key.strip():
            raise WorldBindingError("EWC_READ_RECEIPT_INVALID", "material_key must be non-empty trimmed str")
        if isinstance(self.actor_side_effects, bool) or self.actor_side_effects != 0:
            raise WorldBindingError("EWC_ACTOR_SIDE_EFFECT_FORBIDDEN", "actor_side_effects must be 0")
        if isinstance(self.as_of_cut, bool) or not isinstance(self.as_of_cut, int):
            raise WorldBindingError("EWC_READ_RECEIPT_INVALID", "as_of_cut must be strict int")
        val_norm = canonicalize(self.material_value)
        object.__setattr__(self, "material_value", _uwb_freeze(val_norm))
        expected_payload = {
            "schema": "EWC_T52_GENERAL_WORLD_MATERIAL_READ@1.0.0",
            "world_view_hash": self.world_view_hash,
            "edition_id": self.edition_id,
            "material_key": self.material_key,
            "material_value": val_norm,
            "as_of_cut": self.as_of_cut,
            "actor_side_effects": 0,
        }
        expected_json = _ewc_json.dumps(expected_payload, sort_keys=True, separators=(",", ":"))
        if self.payload_json != expected_json or self.content_hash != semantic_hash(expected_payload):
            raise WorldBindingError("EWC_READ_RECEIPT_TAMPERED", "payload_json or content_hash mismatch")


def read_general_world_material_value(world_view: Any, material_key: str) -> GeneralWorldMaterialReadReceipt:
    """Read one exact material value from a GeneralN9WorldMaterialView with zero actor side effects."""
    from rawlsing_next.pre553_universal_world_binding import GeneralN9WorldMaterialView, WorldBindingError
    if not isinstance(world_view, GeneralN9WorldMaterialView):
        raise WorldBindingError("EWC_GENERAL_WORLD_VIEW_REQUIRED", "GeneralN9WorldMaterialView required")
    if not isinstance(material_key, str) or not material_key.strip() or material_key != material_key.strip():
        raise WorldBindingError("EWC_MATERIAL_KEY_INVALID", "material_key must be non-empty trimmed string")
    if material_key not in world_view.material_values:
        raise WorldBindingError("EWC_MATERIAL_KEY_NOT_FOUND", material_key)
    val = canonicalize(world_view.material_values[material_key])
    payload_obj = {
        "schema": "EWC_T52_GENERAL_WORLD_MATERIAL_READ@1.0.0",
        "world_view_hash": world_view.content_hash,
        "edition_id": world_view.edition_id,
        "material_key": material_key,
        "material_value": val,
        "as_of_cut": world_view.as_of_cut,
        "actor_side_effects": 0,
    }
    pj = _ewc_json.dumps(payload_obj, sort_keys=True, separators=(",", ":"))
    return GeneralWorldMaterialReadReceipt(
        world_view_hash=world_view.content_hash,
        edition_id=world_view.edition_id,
        material_key=material_key,
        material_value=val,
        as_of_cut=world_view.as_of_cut,
        actor_side_effects=0,
        payload_json=pj,
        content_hash=semantic_hash(payload_obj),
    )
