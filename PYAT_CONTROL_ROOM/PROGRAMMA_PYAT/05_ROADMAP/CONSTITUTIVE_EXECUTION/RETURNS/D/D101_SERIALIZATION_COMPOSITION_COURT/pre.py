def _cache_projection_preimage(value: Any) -> Any:
    """Lossless cache identity for the governed input (not a new authority).

    Semantic objects supply their content-addressed full preimages via refs or
    as_dict; dataclass rule carriers are recursively expanded so a changed
    source/row/response/occurrence/routing/weight rule cannot alias its old
    value under the same nominal projection ref.
    """
    if type(value) is _PackedRoutingFacts:
        return [json.loads(row) for row in value.canonical_rows()]
    if isinstance(value, (ExactRef, AuthorityRef, TypedAbsence)):
        return value.as_dict()
    if is_dataclass(value):
        return {
            field.name: _cache_projection_preimage(getattr(value, field.name))
            for field in fields(value)
        }
    if isinstance(value, Mapping):
        return {key: _cache_projection_preimage(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_cache_projection_preimage(item) for item in value]
    if hasattr(value, "as_dict"):
        return value.as_dict()
    return value
