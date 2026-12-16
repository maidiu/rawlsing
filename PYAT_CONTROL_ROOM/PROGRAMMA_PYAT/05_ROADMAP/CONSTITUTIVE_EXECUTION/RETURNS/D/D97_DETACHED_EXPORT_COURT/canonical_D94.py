def canonicalize(value: Any) -> Any:
    """Return deterministic JSON-safe semantic material.

    Binary floats (including NaN/Infinity) are forbidden. Exact numerics may be
    represented as integers, Decimal, Fraction, or exact strings.
    """
    # Fast paths for the common already-materialized JSON containers. Keep
    # key order, recursive validation and the existing canonical byte contract.
    typ = type(value)
    if value is None or typ in (str, bool, int):
        return value
    if typ is dict or typ is MappingProxyType:
        # Validate all keys before examining descendants, as before.
        for k in value:
            if type(k) is not str and not isinstance(k, str):
                raise Pre553IntegrityError("semantic mapping keys must be strings")
        result = {}
        for k in sorted(value):
            v = value[k]
            result[k] = v if v is None or type(v) in (str, bool, int) else canonicalize(v)
        return result
    if typ is list or typ is tuple or typ is _FrozenSemanticList:
        return [v if v is None or type(v) in (str, bool, int) else canonicalize(v) for v in value]
    if isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        raise Pre553IntegrityError("float/NaN/Infinity forbidden in semantic identity")
    if isinstance(value, Decimal):
        return {"$exact_decimal": _decimal_text(value)}
    if isinstance(value, Fraction):
        return {"$exact_fraction": [value.numerator, value.denominator]}
    if isinstance(value, Enum):
        return canonicalize(value.value)
    if isinstance(value, ExactRef):
        return value.as_dict()
    if isinstance(value, AuthorityRef):
        return value.as_dict()
    if isinstance(value, CanonicalSemanticObject):
        return value.ref.as_dict()
    if isinstance(value, Mapping):
        if any(not isinstance(k, str) for k in value):
            raise Pre553IntegrityError("semantic mapping keys must be strings")
        return {k: canonicalize(value[k]) for k in sorted(value)}
    if isinstance(value, (set, frozenset)):
        items = [canonicalize(v) for v in value]
        return sorted(items, key=canonical_json)
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [canonicalize(v) for v in value]
    raise Pre553IntegrityError(f"unsupported semantic identity type: {type(value).__name__}")


def canonical_json(value: Any) -> str:
    return json.dumps(canonicalize(value), sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def semantic_hash(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def canonical_set(values: Iterable[Any]) -> tuple[Any, ...]:
    by_json: dict[str, Any] = {}
    for value in values:
        material = canonicalize(value)
        by_json[canonical_json(material)] = material
    return tuple(by_json[key] for key in sorted(by_json))
