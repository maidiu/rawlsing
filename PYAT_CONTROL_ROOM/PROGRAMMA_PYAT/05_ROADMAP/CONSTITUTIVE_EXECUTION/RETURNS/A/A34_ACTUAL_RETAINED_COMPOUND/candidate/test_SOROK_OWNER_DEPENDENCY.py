"""Pinned SOROK owner dependency binding court."""
import importlib

import pytest

from SOROK_OWNER_DEPENDENCY import (
    EXPECTED_SOROK_COMMIT, ENV_SOROK_ROOT, SOROKDependencyError,
    resolve_sorok_owner_root, require_sorok_owner,
)


def test_pinned_sorok_owner_commit_and_runtime_imports_are_reproducible():
    binding = require_sorok_owner()
    assert binding.expected_commit == EXPECTED_SOROK_COMMIT
    assert binding.actual_commit == EXPECTED_SOROK_COMMIT
    assert binding.package_present is True
    for name in ("um_sorok_organism.types", "um_sorok_organism.runtime",
                 "um_sorok_organism.storage", "um_sorok_organism.material_conjunction"):
        module = importlib.import_module(name)
        assert module.__file__ is not None and binding.root in str(module.__file__)
    record = binding.as_record()
    assert record["expected_commit"] == EXPECTED_SOROK_COMMIT
    assert record["actual_commit"] == EXPECTED_SOROK_COMMIT


def test_missing_or_wrong_owner_binding_fails_closed(tmp_path, monkeypatch):
    monkeypatch.setenv(ENV_SOROK_ROOT, str(tmp_path / "missing-owner"))
    with pytest.raises(SOROKDependencyError):
        require_sorok_owner()
    assert resolve_sorok_owner_root(required=False)[0] is None
    wrong = tmp_path / "wrong-owner"
    (wrong / "um_sorok_organism").mkdir(parents=True)
    (wrong / "um_sorok_organism" / "__init__.py").write_text("")
    monkeypatch.delenv(ENV_SOROK_ROOT)
    grid = tmp_path / "owner"
    (grid / "um_sorok_organism").mkdir(parents=True)
    (grid / "um_sorok_organism" / "__init__.py").write_text("")
    import subprocess
    subprocess.run(["git", "init", "-q", str(grid)], check=True)
    subprocess.run(["git", "-C", str(grid), "-c", "user.email=a@b", "-c", "user.name=t",
                    "commit", "--allow-empty", "-qm", "wrong"], check=True)
    with pytest.raises(SOROKDependencyError):
        require_sorok_owner(grid)
