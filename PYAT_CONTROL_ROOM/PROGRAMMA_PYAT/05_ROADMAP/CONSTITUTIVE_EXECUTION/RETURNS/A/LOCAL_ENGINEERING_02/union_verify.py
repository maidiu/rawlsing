#!/usr/bin/env python
"""Exact native-union wheel source-lock/RECORD verifier (separate from detached verify_distribution).

Verifies every shipped Python and native package-data blob against the separate
union source lock, exact raw RECORD membership (Python + package data + dist-info),
version/name, source/install equality, and negative missing/extra/changed cases.
The detached candidate manifest/verify_distribution is not modified or weakened.
"""
import argparse
import csv
import hashlib
import importlib.metadata as md
import importlib.util
import io
import json
import shutil
import tempfile
import zipfile
from pathlib import Path, PurePosixPath


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def verify_distribution(lock, distribution, source_root=None):
    if distribution.version != lock["expected_version"]:
        raise ValueError("installed version mismatch: " + str(distribution.version))
    name = distribution.metadata.get("Name")
    if name is not None and name.lower().replace("_", "-") != lock["expected_distribution_name"].lower():
        raise ValueError("installed distribution name mismatch: " + str(name))
    record = distribution.read_text("RECORD")
    if record is None:
        raise ValueError("installed distribution has no RECORD inventory")
    rows = list(csv.reader(io.StringIO(record)))
    if any(len(row) != 3 for row in rows):
        raise ValueError("malformed installed RECORD")
    installed = [row[0] for row in rows]
    if len(installed) != len(set(installed)):
        raise ValueError("duplicate installed RECORD path")
    python_files = lock["python_files"]
    data_files = lock["package_data_files"]
    expected_python = set(python_files)
    expected_payload = expected_python | set(data_files)
    installed_python = {p for p in installed if PurePosixPath(p).suffix == ".py"}
    missing_py = sorted(expected_python - installed_python)
    extra_py = sorted(installed_python - expected_python)
    if missing_py or extra_py:
        raise ValueError("union Python inventory mismatch: missing=" + repr(missing_py) +
                         " extra=" + repr(extra_py))
    dist_rows = [p for p in installed if ".dist-info/" in p]
    dist_names = {PurePosixPath(p).name for p in dist_rows}
    required_dist = {"METADATA", "WHEEL", "top_level.txt", "RECORD"}
    allowed_dist = required_dist | {"INSTALLER", "REQUESTED", "direct_url.json"}
    if not required_dist <= dist_names or not dist_names <= allowed_dist:
        raise ValueError("unexpected dist-info inventory: " + repr(sorted(dist_rows)))
    install_root = Path(distribution.locate_file("")).resolve()
    expected_pyc = {
        Path(importlib.util.cache_from_source(str(install_root / rel))).relative_to(install_root).as_posix()
        for rel in expected_python
    }
    pyc_rows = []
    for p in installed:
        if PurePosixPath(p).suffix == ".pyc":
            if p not in expected_pyc:
                raise ValueError("unexpected installed bytecode for unknown module: " + p)
            pyc_rows.append(p)
    non_dist = set(p for p in installed if p not in set(dist_rows) and p not in set(pyc_rows))
    missing_payload = sorted(expected_payload - non_dist)
    extra_payload = sorted(non_dist - expected_payload)
    if missing_payload or extra_payload:
        raise ValueError("union payload inventory mismatch: missing=" + repr(missing_payload) +
                         " extra=" + repr(extra_payload))
    source_root = None if source_root is None else Path(source_root).resolve()
    for group_name, group in (("python", python_files), ("package_data", data_files)):
        for rel, expected in sorted(group.items()):
            path = Path(distribution.locate_file(rel))
            if path.is_symlink() or not path.resolve().is_relative_to(install_root):
                raise ValueError("unsafe installed path: " + rel)
            if not path.is_file():
                raise ValueError("missing installed file: " + rel)
            raw = path.read_bytes()
            if len(raw) != expected["bytes"] or sha256(raw) != expected["sha256"]:
                raise ValueError("installed source mismatch: " + rel)
            if source_root is not None:
                source_path = source_root / rel
                if source_path.is_symlink() or not source_path.resolve().is_relative_to(source_root):
                    raise ValueError("unsafe source path: " + rel)
                source_raw = source_path.read_bytes()
                if source_raw != raw:
                    raise ValueError("source/installed byte mismatch: " + rel)
                if git_blob(source_raw) != expected["git_blob"]:
                    raise ValueError("source lock blob mismatch: " + rel)
    return dict(
        installed_python=len(python_files),
        installed_package_data=len(data_files),
        payload_files=len(expected_payload),
        dist_info_files=len(dist_rows),
        installed_bytecode_entries=len(pyc_rows),
        install_root=str(install_root),
        detached_exact_python=lock["counts"]["python_detached_exact"],
        preserved_native_python=lock["counts"]["python_preserved_native_extra"],
    )


def _copy_payload(distribution, destination):
    record = distribution.read_text("RECORD")
    rows = list(csv.reader(io.StringIO(record)))
    source_root = Path(distribution.locate_file("")).resolve()
    for row in rows:
        rel = row[0]
        src = Path(distribution.locate_file(rel))
        dst = destination / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    dist_info = next(destination.glob("rawlsing_pyat_cei_candidate-*.dist-info"))
    return destination, dist_info



def verify_wheel(lock, wheel_path):
    expected_python = set(lock["python_files"])
    expected_data = set(lock["package_data_files"])
    with zipfile.ZipFile(wheel_path) as archive:
        record_names = [n for n in archive.namelist() if n.endswith(".dist-info/RECORD")]
        if len(record_names) != 1:
            raise ValueError("wheel lacks unique RECORD")
        rows = list(csv.reader(io.StringIO(archive.read(record_names[0]).decode("utf-8"))))
        if any(len(row) != 3 for row in rows):
            raise ValueError("malformed wheel RECORD")
        names = [row[0] for row in rows]
        if len(names) != len(set(names)):
            raise ValueError("duplicate wheel RECORD path")
        python = {p for p in names if PurePosixPath(p).suffix == ".py"}
        if python != expected_python:
            raise ValueError("wheel Python inventory mismatch: missing=" +
                             repr(sorted(expected_python - python)) + " extra=" +
                             repr(sorted(python - expected_python)))
        dist_rows = [p for p in names if ".dist-info/" in p]
        if {PurePosixPath(p).name for p in dist_rows} != {"METADATA", "WHEEL", "top_level.txt", "RECORD"}:
            raise ValueError("unexpected wheel dist-info inventory: " + repr(sorted(dist_rows)))
        payload = set(p for p in names if p not in set(dist_rows))
        if payload != expected_python | expected_data:
            raise ValueError("wheel payload inventory mismatch: missing=" +
                             repr(sorted((expected_python | expected_data) - payload)) + " extra=" +
                             repr(sorted(payload - (expected_python | expected_data))))
        for group in (lock["python_files"], lock["package_data_files"]):
            for rel, expected in sorted(group.items()):
                raw = archive.read(rel)
                if len(raw) != expected["bytes"] or sha256(raw) != expected["sha256"]:
                    raise ValueError("wheel source mismatch: " + rel)
        return dict(wheel=str(wheel_path), python=len(expected_python), package_data=len(expected_data),
                    dist_info=len(dist_rows), total_entries=len(names))

def self_test(lock, distribution, source_root):
    results = {}
    with tempfile.TemporaryDirectory(prefix="union-verify-") as temp:
        site, dist_info = _copy_payload(distribution, Path(temp) / "site")
        positive = verify_distribution(lock, md.Distribution.at(dist_info), source_root)
        results["positive"] = "PASS"
        victim = next(iter(sorted(lock["python_files"])))
        original = (site / victim).read_bytes()
        record_path = dist_info / "RECORD"
        original_record = record_path.read_text()

        def restore():
            (site / victim).write_bytes(original)
            record_path.write_text(original_record)
            forged = site / "rawlsing_next" / "_forged_extra.py"
            if forged.exists():
                forged.unlink()

        (site / victim).unlink()
        try:
            verify_distribution(lock, md.Distribution.at(dist_info), source_root)
        except ValueError as exc:
            results["missing_file_refused"] = str(exc)
        else:
            raise AssertionError("missing installed file not refused")
        restore()

        rows = list(csv.reader(io.StringIO(original_record)))
        trimmed = "\n".join(",".join(row) for row in rows if row[0] != victim) + "\n"
        record_path.write_text(trimmed)
        try:
            verify_distribution(lock, md.Distribution.at(dist_info), source_root)
        except ValueError as exc:
            results["missing_record_refused"] = str(exc)
        else:
            raise AssertionError("missing RECORD row not refused")
        restore()

        forged = site / "rawlsing_next" / "_forged_extra.py"
        forged.write_text("forged = True\n")
        with record_path.open("a") as handle:
            handle.write("rawlsing_next/_forged_extra.py,,\n")
        try:
            verify_distribution(lock, md.Distribution.at(dist_info), source_root)
        except ValueError as exc:
            results["extra_record_refused"] = str(exc)
        else:
            raise AssertionError("extra Python RECORD row not refused")
        restore()

        (site / victim).write_bytes(original + b"\n# changed\n")
        try:
            verify_distribution(lock, md.Distribution.at(dist_info), source_root)
        except ValueError as exc:
            results["changed_blob_refused"] = str(exc)
        else:
            raise AssertionError("changed installed blob not refused")
        restore()
        results["restored_positive"] = "PASS" if verify_distribution(
            lock, md.Distribution.at(dist_info), source_root) == positive else "FAIL"
        return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", required=True)
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--wheel")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    lock = json.loads(Path(args.lock).read_text())
    distribution = md.distribution(lock["expected_distribution_name"])
    result = verify_distribution(lock, distribution, args.source_root)
    print(json.dumps({"positive": result}, indent=2, sort_keys=True))
    if args.wheel:
        print(json.dumps({"wheel_positive": verify_wheel(lock, args.wheel)}, indent=2, sort_keys=True))
    if args.self_test:
        print(json.dumps({"self_test": self_test(lock, distribution, args.source_root)},
                         indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
