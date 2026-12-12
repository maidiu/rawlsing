"""Independent Python type/value check through the one Node CIC loader."""
import hashlib
import json
import subprocess
from pathlib import Path
from check_cic import ROOT, CIC, load_cic

def exact(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return list(a) == list(b) and all(exact(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(exact(x, y) for x, y in zip(a, b))
    return a == b

def main():
    m = json.loads(CIC.read_text(encoding="utf-8"))
    b = m["migration_baseline"]
    repo = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
    path = CIC.relative_to(repo).as_posix()
    original = subprocess.check_output(["git", "show", b["commit"] + ":" + path])
    blob = hashlib.sha1(b"blob " + str(len(original)).encode("ascii") + b"\0" + original).hexdigest()
    if blob != b["blob"] or len(original) != b["bytes"]:
        raise ValueError("CIC_PYTHON_BASELINE_ID")
    current = load_cic(CIC)
    migration = m["snapshot"] == b["partition_snapshot"]
    if migration and not exact(json.loads(original), current):
        raise ValueError("CIC_PYTHON_STRUCTURAL_EQUALITY")
    materialized = subprocess.check_output(["node", str(ROOT / "load_cic.mjs"), str(CIC)])
    if not exact(json.loads(materialized), current):
        raise ValueError("CIC_PYTHON_READER_DRIFT")
    print(json.dumps({"baseline_git_blob": blob, "baseline_bytes": len(original), "migration_snapshot": migration, "python_exact_structural_equality": True if migration else None, "materialized_byte_equality": original == materialized if migration else None, "checker_reader_exact": True}))

if __name__ == "__main__":
    main()
