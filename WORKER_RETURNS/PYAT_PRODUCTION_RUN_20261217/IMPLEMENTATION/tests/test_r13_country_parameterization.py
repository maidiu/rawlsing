"""Pure regression tests for SRC04 R13 country parameterization.

Fixture-only: no original source bytes, respondent values or private outputs.
"""
from __future__ import annotations

import importlib.util
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
R13 = pathlib.Path(os.environ.get("PYAT_R13_WORKTREE", ""))
if not str(R13):
    raise RuntimeError("PYAT_R13_WORKTREE_REQUIRED")
os.environ.setdefault("PYAT_R13_PROJECT_ROOT", str(ROOT / "fixture-project"))
os.environ.setdefault("PYAT_PRODUCTION_RUN_ROOT", str(ROOT / "fixture-production"))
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


def test_all_authorized_countries_are_known_to_scripts():
    assert set(issue.COUNTRY_KEYS) == {1, 2, 3, 4, 6, 7, 8}


def test_env_path_resolution_requires_configuration():
    with tempfile.TemporaryDirectory() as td:
        expected = pathlib.Path(td) / "configured"
        assert issue.explicit_or_env_path(expected, "PYAT_Q103_ISSUE_OUTPUT_DIR") == expected
        old = os.environ.pop("PYAT_Q103_ISSUE_OUTPUT_DIR", None)
        try:
            try:
                issue.explicit_or_env_path(None, "PYAT_Q103_ISSUE_OUTPUT_DIR")
                raise AssertionError("missing env accepted")
            except SystemExit:
                pass
            os.environ["PYAT_Q103_ISSUE_OUTPUT_DIR"] = str(expected)
            assert issue.explicit_or_env_path(None, "PYAT_Q103_ISSUE_OUTPUT_DIR") == expected
        finally:
            if old is None: os.environ.pop("PYAT_Q103_ISSUE_OUTPUT_DIR", None)
            else: os.environ["PYAT_Q103_ISSUE_OUTPUT_DIR"] = old


def test_persist_env_paths_and_prior_receipt_argument_exist():
    assert callable(persist.explicit_or_env_path)
    assert "--prior-receipt" in (persist.__file__ and pathlib.Path(persist.__file__).read_text())
