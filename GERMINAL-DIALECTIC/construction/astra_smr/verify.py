import hashlib
import json
import re
import sys
from pathlib import Path

from checks import run

BASE = Path(__file__).resolve().parent
HEX = re.compile(r"[0-9a-f]{64}").fullmatch
FILES = ("archives.json", "source.json", "scene.json")

def fail(message):
    raise ValueError(message)

def digest(value, where):
    if not isinstance(value, str) or HEX(value) is None: fail(f"{where}: invalid sha256 digest")
    return value

def dump(value, **kwargs):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, **kwargs)

def validate(result):
    if not isinstance(result, dict): fail("result must be a dict")
    cuts = result.get("cuts")
    if not isinstance(cuts, dict) or not cuts: fail("cuts must be a non-empty dict")
    for name, cut in cuts.items():
        if not isinstance(name, str) or not isinstance(cut, dict): fail(f"cut {name!r}: invalid shape")
        keys = ("before", "removed", "restored")
        if any(key not in cut for key in keys): fail(f"cut {name!r}: missing digest")
        before, removed, restored = [digest(cut[key], f"cut {name!r}.{key}") for key in keys]
        if before != restored or before == removed: fail(f"cut {name!r}: digest invariant failed")
    replays = result.get("replays")
    if not isinstance(replays, list) or not replays: fail("replays must be a non-empty list")
    for index, pair in enumerate(replays):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2: fail(f"replay {index}: must be a pair")
        left = digest(pair[0], f"replay {index}[0]")
        right = digest(pair[1], f"replay {index}[1]")
        if left != right: fail(f"replay {index}: hashes differ")
    return result

def main():
    args = sys.argv[1:]
    if args not in ([], ["--write"]): raise SystemExit("usage: verify.py [--write]")
    inputs = {name: hashlib.sha256((BASE / name).read_bytes()).hexdigest() for name in FILES}
    first = run()
    second = run()
    validate(first)
    validate(second)
    compact_first = dump(first, sort_keys=True, separators=(",", ":")).encode("utf-8")
    compact_second = dump(second, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if first != second or compact_first != compact_second: fail("run() is not deterministic")
    evidence = {"inputs": inputs, "result": first}
    encoded = (dump(evidence, sort_keys=True, indent=2) + "\n").encode("utf-8")
    target = BASE / "evidence.json"
    if args == ["--write"]:
        target.write_bytes(encoded)
    elif not target.is_file() or target.read_bytes() != encoded:
        fail("evidence.json mismatch")
    print(
        f"cuts={len(first['cuts'])} replays={len(first['replays'])} "
        f"evidence_sha256={hashlib.sha256(encoded).hexdigest()} "
        f"result_sha256={hashlib.sha256(compact_first).hexdigest()}"
    )

if __name__ == "__main__":
    main()
