class _FrozenSemanticList(tuple):
    """Attribute-free immutable marker for canonical material that originated as a list."""

    __slots__ = ()

    def __new__(cls, values: Iterable[Any]):
        return tuple.__new__(cls, tuple(values))

    def __repr__(self) -> str:
        return repr(list(self))

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Sequence) and not isinstance(other, (str, bytes, bytearray)):
            return list(self) == list(other)
        return False

    __hash__ = tuple.__hash__


def _freeze_semantic_descendants(value: Any) -> Any:
    """Recursively freeze already-canonical semantic descendants without byte drift."""
    typ = type(value)
    if value is None or typ in (str, bool, int):
        return value
    if typ is list:
        return _FrozenSemanticList(_freeze_semantic_descendants(item) for item in value)
    if typ is tuple or typ is _FrozenSemanticList:
        return tuple(_freeze_semantic_descendants(item) for item in value)
    if typ is dict or typ is MappingProxyType or isinstance(value, Mapping):
        # The backing dict is created here and never exported. MappingProxyType
        # therefore cannot be bypassed through dict.__setitem__ on the public value.
        return MappingProxyType(
            {key: _freeze_semantic_descendants(value[key]) for key in sorted(value)}
        )
    if isinstance(value, list):
        return _FrozenSemanticList(_freeze_semantic_descendants(item) for item in value)
    if isinstance(value, tuple):
        return tuple(_freeze_semantic_descendants(item) for item in value)
    return value
