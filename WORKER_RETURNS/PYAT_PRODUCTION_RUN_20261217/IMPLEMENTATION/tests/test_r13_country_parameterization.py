"""Pure regression tests for SRC04 R13 country parameterization.

Fixture-only: no original source bytes, respondent values or private outputs.
"""
from __future__ import annotations

import importlib.util
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
R13 = pathlib.Path(os.environ.get(
    "PYAT_R13_WORKTREE",
    "/var/folders/78/60jhm3cd26vfr4mp4kvwk2840000gn/T/opencode/pyat_r13_wt"))
for p in (str(R13), str(ROOT / "operator")):
    if p not in sys.path:
        sys.path.insert(0, p)


def _load(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


issue = _load("src04_r13_issue_q103_testmod", ROOT / "src04_r13_issue_q103.py")
persist = _load("src04_r13_persist_q103_testmod", ROOT / "src04_r13_persist_q103.py")


def test_all_authorized_countries_have_distinct_issue_records():
    root = pathlib.Path("/fixture/production")
    seen = set()
    for country in (1, 2, 3, 4, 6, 7, 8):
        unary = issue.default_record_dir(root, country, False)
        subset = issue.default_record_dir(root, country, True)
        assert unary == root / f"records/c{country}_q103_001"
        assert subset == root / f"records/c{country}_q103_subset_001"
        seen.add(unary)
        seen.add(subset)
    assert len(seen) == 14


def test_country_8_defaults_preserve_existing_layout():
    root = pathlib.Path("/fixture/production")
    assert issue.default_record_dir(root, 8, False) == root / "records/c8_q103_001"
    assert issue.default_record_dir(root, 8, True) == root / "records/c8_q103_subset_001"
    assert persist.default_paths(root, 8, False) == {
        "record_dir": root / "records/c8_q103_001",
        "root_dir": root / "durable/SRC04_c8_q103_001",
        "out_receipt": root / "receipts/SRC04_c8_q103_persistence_001.json",
    }
    assert persist.default_paths(root, 8, True) == {
        "record_dir": root / "records/c8_q103_subset_001",
        "root_dir": root / "durable/SRC04_c8_q103_001",
        "out_receipt": root / "receipts/SRC04_c8_q103_subset_persistence_001.json",
    }


def test_other_country_defaults_are_country_specific():
    root = pathlib.Path("/fixture/production")
    for country in (1, 2, 3, 4, 6, 7):
        unary = persist.default_paths(root, country, False)
        subset = persist.default_paths(root, country, True)
        assert unary["record_dir"] == root / f"records/c{country}_q103_001"
        assert subset["record_dir"] == root / f"records/c{country}_q103_subset_001"
        assert unary["root_dir"] == subset["root_dir"] == root / f"durable/SRC04_c{country}_q103_001"
        assert unary["out_receipt"] == root / f"receipts/SRC04_c{country}_q103_persistence_001.json"
        assert subset["out_receipt"] == root / f"receipts/SRC04_c{country}_q103_subset_persistence_001.json"
