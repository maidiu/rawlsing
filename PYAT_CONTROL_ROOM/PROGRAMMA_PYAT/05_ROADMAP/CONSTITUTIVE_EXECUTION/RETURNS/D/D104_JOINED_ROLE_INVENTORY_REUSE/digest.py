def _digest_value(x):
    if is_dataclass(x) and not isinstance(x, type):
        return {k: _digest_value(v) for k, v in asdict(x).items()}
    if isinstance(x, (tuple, list)):
        return [_digest_value(v) for v in x]
    if isinstance(x, dict):
        return {k: _digest_value(v) for k, v in x.items()}
    return x


def digest(x):
    return sha256(dumps(_digest_value(x), sort_keys=True, separators=(',', ':')).encode()).hexdigest()
