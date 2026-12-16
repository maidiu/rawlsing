def _detach_semantic_descendants(value: Any) -> Any:
    """Return a detached ordinary export preserving the pre-repair public shape."""
    typ = type(value)
    if value is None or typ in (str, bool, int):
        return value
    if typ is tuple:
        return tuple(item if item is None or type(item) in (str, bool, int)
                     else _detach_semantic_descendants(item) for item in value)
    if typ is list or typ is _FrozenSemanticList:
        return [item if item is None or type(item) in (str, bool, int)
                else _detach_semantic_descendants(item) for item in value]
    if typ is dict or typ is MappingProxyType:
        return {key: item if item is None or type(item) in (str, bool, int)
                else _detach_semantic_descendants(item) for key, item in value.items()}
    if isinstance(value, Mapping):
        return {key: _detach_semantic_descendants(value[key]) for key in value}
    if isinstance(value, _FrozenSemanticList):
        return [_detach_semantic_descendants(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_detach_semantic_descendants(item) for item in value)
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [_detach_semantic_descendants(item) for item in value]
    return value
