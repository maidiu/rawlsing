"""Test-only GSS selected-slot slice authority & permission fixture helper.

Isolated from production `PYAT_GSS_MULTIWAVE_WORKLOADS` and registered in
`PYAT_F7_HISTORICAL_CHANGE.FORBIDDEN_TEST_HELPER_MODULES` so test-slice
scaffolding can never supply production authority.
"""
from __future__ import annotations

import hashlib
from typing import Any, Sequence

from rawlsing_next.pre553_empirical_objects import ExactRef, semantic_hash


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _ref_dict(kind: str, object_id: str) -> dict[str, str]:
    return {
        "kind": kind,
        "object_id": object_id,
        "content_hash": _sha256_text(f"{kind}:{object_id}"),
    }


def _test_auth_ref_dict(authority_id: str) -> dict[str, str]:
    return {
        "authority_id": authority_id,
        "authority_version": "1.0.0",
        "authority_content_hash": _sha256_text(f"authority:{authority_id}"),
    }


def _test_auth_snapshot_dict(
    authority_id: str,
    families: Sequence[str],
    *,
    source_id: str,
    wave_label: str,
    kind: str = "SOURCE_SEMANTICS_TOPOLOGY",
) -> dict[str, Any]:
    return {
        "typed_state": "ALLOW",
        "authority_snapshot_refs": [],
        "dependency_refs": [],
        "producer_replay_locator_or_reference_root": _ref_dict(
            "REPLAY_ROOT", f"urn:rawlsing:r157:{source_id}:{authority_id}:root"
        ),
        "authority_id": authority_id,
        "authority_version": "1.0.0",
        "authority_content_hash": _sha256_text(f"authority:{authority_id}"),
        "authority_kind": kind,
        "decision_state": "ALLOW",
        "governed_operations": [f"{authority_id}-OP"],
        "governed_object_families": list(families),
        "scope_envelope": {
            "fixture_only": False,
            "grade": "SOURCE_PREPARATION_ALLOW",
            "source_id": source_id,
            "wave": wave_label,
        },
        "effective_time_or_interval": wave_label,
        "parent_authority_refs": [],
        "negative_limit_refs": [],
        "supersession_refs": [],
        "interpretation_semantics_fingerprint": _sha256_text(f"fp:{authority_id}"),
        "replay_protocol_ref": _ref_dict(
            "REPLAY_PROTOCOL", f"urn:rawlsing:r157:{source_id}:{authority_id}:replay"
        ),
    }


def synthesize_test_only_gss_slice_authorities(source_id: str, wave_year_str: str) -> dict[str, Any]:
    refs = {
        "source_auth": _test_auth_ref_dict(f"{source_id}-SOURCE-AUTH"),
        "mapping_auth": _test_auth_ref_dict(f"{source_id}-MAPPING-AUTH"),
        "topology_auth": _test_auth_ref_dict(f"{source_id}-TOPOLOGY-AUTH"),
        "coord_auth": _test_auth_ref_dict(f"{source_id}-COORD-AUTH"),
        "routing_auth": _test_auth_ref_dict(f"{source_id}-ROUTING-AUTH"),
        "replay_auth": _test_auth_ref_dict(f"{source_id}-REPLAY-AUTH"),
        "projection_auth": _test_auth_ref_dict(f"{source_id}-PROJECTION-AUTH"),
    }
    snapshots = [
        _test_auth_snapshot_dict(f"{source_id}-SOURCE-AUTH", ("EmpiricalUniverse@1.0.0", "RespondentEvent@1.0.0"), source_id=source_id, wave_label=wave_year_str),
        _test_auth_snapshot_dict(f"{source_id}-MAPPING-AUTH", ("RespondentEvent@1.0.0",), source_id=source_id, wave_label=wave_year_str, kind="NATIVE_CANONICAL_MAPPING_HARMONIZATION"),
        _test_auth_snapshot_dict(f"{source_id}-TOPOLOGY-AUTH", ("RespondentEvent@1.0.0",), source_id=source_id, wave_label=wave_year_str),
        _test_auth_snapshot_dict(f"{source_id}-COORD-AUTH", ("EmpiricalCoordinateFact@1.0.0",), source_id=source_id, wave_label=wave_year_str),
        _test_auth_snapshot_dict(f"{source_id}-ROUTING-AUTH", ("RoutingEligibilityFact@1.0.0",), source_id=source_id, wave_label=wave_year_str),
        _test_auth_snapshot_dict(f"{source_id}-REPLAY-AUTH", ("ReplayReceipt@1.0.0",), source_id=source_id, wave_label=wave_year_str, kind="REPLAY_PROTOCOL"),
        _test_auth_snapshot_dict(f"{source_id}-PROJECTION-AUTH", ("RespondentEvent@1.0.0", "EmpiricalCoordinateFact@1.0.0"), source_id=source_id, wave_label=wave_year_str),
    ]
    return {"refs": refs, "snapshots": snapshots}


def synthesize_test_only_gss_workload_permissions(source_id: str, recipe_id: str) -> dict[str, Any]:
    def _mk_ref(kind: str, tag: str) -> ExactRef:
        h = semantic_hash({"kind": kind, "source_id": source_id, "tag": tag})
        return ExactRef(kind, f"urn:rawlsing:gss-order4:{source_id.lower()}:{tag}:{h}", h)

    return {
        "principal_decision_ref": _mk_ref("PRINCIPAL_DECISION", recipe_id),
        "source_permission_ref": _mk_ref("SOURCE_PERMISSION", recipe_id),
        "scientific_permission_refs": (_mk_ref("SCIENTIFIC_PERMISSION", recipe_id),),
        "source_factory_ref": _mk_ref("SOURCE_FACTORY", recipe_id),
    }
