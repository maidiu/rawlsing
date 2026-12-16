from dataclasses import fields, is_dataclass
from fractions import Fraction as F
from hashlib import sha256
import json


def freeze(x):
    """Canonical JSON-compatible encoding; refuse unknown opaque objects."""
    if x is None or type(x) in (str, int, bool):
        return x
    if type(x) is F:
        return {"$fraction": [x.numerator, x.denominator]}
    if is_dataclass(x) and not isinstance(x, type):
        return {"$record": type(x).__module__ + "." + type(x).__qualname__,
                "fields": [[f.name, freeze(getattr(x, f.name))] for f in fields(x)]}
    if type(x) is dict:
        return {"$map": sorted([[freeze(k), freeze(v)] for k, v in x.items()],
                               key=lambda p: encode(p[0]))}
    if type(x) in (tuple, list):
        return {"$tuple" if type(x) is tuple else "$list": [freeze(v) for v in x]}
    if type(x) in (set, frozenset):
        return {"$set": sorted((freeze(v) for v in x), key=encode)}
    raise TypeError("unserializable evidence identity: " + type(x).__name__)


def encode(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False)


def digest(x):
    return sha256(encode(freeze(x)).encode("utf-8")).hexdigest()
