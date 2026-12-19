#!/usr/bin/env python3
import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

EXPECTED_INHERITED = "9c8d6aeef16b5aaf35858f317712e6675dd03c4febf4dc3cfb11b2e057887923"
HEX64_RE = re.compile(r"[0-9a-f]{64}")
CUT_HASH_FIELDS = (
    "before",
    "restored",
    "removed",
    "finish",
    "restored_finish",
    "cut_start",
    "start",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def require_hash64(value, label):
    require(
        isinstance(value, str) and HEX64_RE.fullmatch(value) is not None,
        f"{label} must be 64 lowercase hexadecimal characters",
    )


def validate_json_safe(value, path="value", active=None):
    if active is None:
        active = set()
    if value is None or isinstance(value, (bool, str)):
        return
    if isinstance(value, int):
        return
    if isinstance(value, float):
        require(math.isfinite(value), f"{path} contains a non-finite float")
        return
    if isinstance(value, (list, tuple)):
        ident = id(value)
        require(ident not in active, f"{path} contains a circular reference")
        active.add(ident)
        try:
            for index, item in enumerate(value):
                validate_json_safe(item, f"{path}[{index}]", active)
        finally:
            active.remove(ident)
        return
    if isinstance(value, dict):
        ident = id(value)
        require(ident not in active, f"{path} contains a circular reference")
        active.add(ident)
        try:
            for key, item in value.items():
                require(isinstance(key, str), f"{path} contains a non-string key")
                validate_json_safe(item, f"{path}[{key!r}]", active)
        finally:
            active.remove(ident)
        return
    raise ValueError(f"{path} is not JSON-safe: {type(value).__name__}")


def canonical_json_bytes(value):
    validate_json_safe(value)
    try:
        text = json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError, RecursionError) as exc:
        raise ValueError(f"value is not JSON-serializable: {exc}") from exc
    return text.encode("utf-8")


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def pin_sources(directory):
    paths = list(directory.glob("*.py"))
    paths.extend((directory / "scene.json", directory / "unseen" / "object.json"))
    for name in ("germ", "person", "ruh", "relation", "world"):
        paths.append(directory.parent / "astra_r102" / (name + ".py"))
    paths.append(directory.parent / "astra_reciprocal" / "material.py")
    return {str(path.relative_to(directory.parent)): sha256_file(path)
            for path in sorted(paths)}


def validate_proof(proof_data):
    require(isinstance(proof_data, dict), "proof.run() must return a dict")
    for key in ("cases", "cuts", "replays"):
        require(key in proof_data, f"proof is missing {key!r}")
    cases = proof_data["cases"]
    cuts = proof_data["cuts"]
    replays = proof_data["replays"]
    require(isinstance(cases, dict), "proof['cases'] must be a dict")
    require(isinstance(cuts, dict), "proof['cuts'] must be a dict")
    require(isinstance(replays, list), "proof['replays'] must be a list")
    require(len(cases) > 0, "proof['cases'] must be nonempty")
    require(len(cuts) > 0, "proof['cuts'] must be nonempty")
    require(len(replays) > 0, "proof['replays'] must be nonempty")
    for cut_key, record in cuts.items():
        require(isinstance(record, dict), f"cut {cut_key!r} must be a dict")
        for field in CUT_HASH_FIELDS:
            require(field in record, f"cut {cut_key!r} is missing {field!r}")
            require_hash64(record[field], f"cut {cut_key!r}.{field}")
        require(
            record["before"] == record["restored"],
            f"cut {cut_key!r}: before must equal restored",
        )
        require(
            record["restored"] != record["removed"],
            f"cut {cut_key!r}: restored must differ from removed",
        )
        require(
            record["finish"] == record["restored_finish"],
            f"cut {cut_key!r}: finish must equal restored_finish",
        )
        require(
            record["cut_start"] != record["start"],
            f"cut {cut_key!r}: cut_start must differ from start",
        )
    for index, replay in enumerate(replays):
        require(
            isinstance(replay, (list, tuple)) and len(replay) == 2,
            f"replay {index} must be a two-element pair",
        )
        left, right = replay
        require_hash64(left, f"replay {index}[0]")
        require_hash64(right, f"replay {index}[1]")
        require(left == right, f"replay {index} digests must be equal")


def collect_proof(proof_module):
    first = proof_module.run()
    second = proof_module.run()
    require(isinstance(first, dict), "proof.run() first result must be a dict")
    require(isinstance(second, dict), "proof.run() second result must be a dict")
    first_bytes = canonical_json_bytes(first)
    second_bytes = canonical_json_bytes(second)
    require(
        first_bytes == second_bytes,
        "proof.run() canonical bytes differ between two calls",
    )
    validate_proof(first)
    return first


def main(argv=None):
    sys.dont_write_bytecode = True
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    here = Path(__file__).resolve().parent
    sources = pin_sources(here)
    if str(here) not in sys.path:
        sys.path.insert(0, str(here))
    import inherit_all
    import proof

    inherited = inherit_all.run()
    require(isinstance(inherited, str), "inherit_all.run() must return str")
    require(
        inherited == EXPECTED_INHERITED,
        "inherit_all.run() returned unexpected digest",
    )
    proof_data = collect_proof(proof)
    require(
        pin_sources(here) == sources,
        "pinned source files changed during verification",
    )
    evidence = {
        "sources": sources,
        "inherited": inherited,
        "proof": proof_data,
    }
    canonical_sha256 = hashlib.sha256(canonical_json_bytes(evidence)).hexdigest()
    pretty_text = (
        json.dumps(
            evidence,
            sort_keys=True,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n"
    )
    file_bytes = pretty_text.encode("utf-8")
    file_sha256 = hashlib.sha256(file_bytes).hexdigest()
    evidence_path = here / "evidence.json"
    if args.write:
        evidence_path.write_bytes(file_bytes)
    else:
        require(
            evidence_path.is_file(),
            "evidence.json is missing; run with --write",
        )
        require(
            evidence_path.read_bytes() == file_bytes,
            "evidence.json does not match current evidence",
        )
    cases = proof_data["cases"]
    cuts = proof_data["cuts"]
    replays = proof_data["replays"]
    print(f"cases={len(cases)} cuts={len(cuts)} replays={len(replays)}")
    print(f"json_sha256={canonical_sha256}")
    print(f"file_sha256={file_sha256}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
