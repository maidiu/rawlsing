"""Compatibility helper for multi-source authority checks across owner revisions.

The retained R13 owner snapshot predates this helper; newer source-relation
callers still need the same exact containment semantics. The owner files stay
byte-identical for preparation ABI verification.
"""
from types import MappingProxyType

from rawlsing_next.pre553_empirical_objects import canonicalize


def require_positive_authority_for_sources(
    snapshot,
    *,
    source_universe_refs,
    authority_kind=None,
    operation=None,
    object_family=None,
    target_use_ref=None,
    predicate_or_risk_set_ref=None,
):
    from rawlsing_next.pre553_empirical_authority import (
        AuthoritySnapshot, Pre553AuthorityError, _material_key, _scope_contains,
        require_positive_authority,
    )
    refs = tuple(source_universe_refs)
    if not refs or any(ref is None for ref in refs):
        raise Pre553AuthorityError("a nonempty exact source set is required")
    kwargs = dict(authority_kind=authority_kind, operation=operation,
                  object_family=object_family, target_use_ref=target_use_ref,
                  predicate_or_risk_set_ref=predicate_or_risk_set_ref)
    if (len(refs) == 1 or type(snapshot) is not AuthoritySnapshot
            or type(snapshot.scope_envelope) is not MappingProxyType):
        for ref in refs:
            require_positive_authority(snapshot, source_universe_ref=ref, **kwargs)
        return snapshot
    snapshot = require_positive_authority(
        snapshot, authority_kind=authority_kind, operation=operation,
        object_family=object_family,
    )
    scope = snapshot.scope_envelope
    source_scope = scope.get("source_universe_refs")
    first = canonicalize(refs[0])
    if type(source_scope) in (tuple, list):
        needle = _material_key(first)
        index = {_material_key(item) for item in source_scope}
        first_present = needle in index

        def source_contains(ref):
            return _material_key(canonicalize(ref)) in index
    else:
        first_present = _scope_contains(source_scope, first)

        def source_contains(ref):
            return _scope_contains(source_scope, canonicalize(ref))
    if not first_present:
        raise Pre553AuthorityError("exact authority scope does not include source_universe_refs")
    for key, required in (("target_use_refs", target_use_ref),
                          ("predicate_or_risk_set_refs", predicate_or_risk_set_ref)):
        if required is not None and not _scope_contains(scope.get(key), canonicalize(required)):
            raise Pre553AuthorityError(f"exact authority scope does not include {key}")
    for ref in refs[1:]:
        if not source_contains(ref):
            raise Pre553AuthorityError("exact authority scope does not include source_universe_refs")
    return snapshot
