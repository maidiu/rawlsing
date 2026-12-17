"""Reproducible binding for the external SOROK owner package.

The SOROK organism package remains an independent owner checkout. This module
resolves an explicit path or PYAT_SOROK_OWNER_ROOT, validates the exact tested
Git commit, and appends the owner root to sys.path without replacing any
integrated engine. Missing optional owners are reported clearly; a present but
wrong-commit owner is refused.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import subprocess
import sys

EXPECTED_SOROK_COMMIT = "460f61c7013341f69d5a9e834fc3ed7d2cf3528a"
EXPECTED_SOROK_BRANCH = "agent/soracle-m2-fare-succession-20261215-r1"
ENV_SOROK_ROOT = "PYAT_SOROK_OWNER_ROOT"
DEFAULT_RELATIVE_ROOT = Path("Desktop/Rawlsing/m2_wt_20261215/SEAM/ORACLE/UM_SOROK_ORGANISM_R3")


class SOROKDependencyError(RuntimeError):
    pass


@dataclass(frozen=True)
class SOROKOwnerBinding:
    root: str
    expected_commit: str
    actual_commit: str | None
    package_present: bool
    source: str

    def as_record(self):
        return {
            "schema": "PYAT_SOROK_OWNER_DEPENDENCY_BINDING@1",
            "root": self.root,
            "expected_commit": self.expected_commit,
            "actual_commit": self.actual_commit,
            "package_present": self.package_present,
            "source": self.source,
            "branch_expected": EXPECTED_SOROK_BRANCH,
        }


def _git_head(root: Path):
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            stderr=subprocess.DEVNULL, text=True,
        ).strip()
        return out
    except Exception:
        return None


def resolve_sorok_owner_root(root=None, *, required=True):
    if root is None:
        raw = os.environ.get(ENV_SOROK_ROOT)
        if raw:
            candidate = Path(raw).expanduser()
            source = "env:" + ENV_SOROK_ROOT
        else:
            candidate = Path.home() / DEFAULT_RELATIVE_ROOT
            source = "default_home_binding"
    else:
        candidate = Path(root).expanduser()
        source = "explicit_argument"
    if not candidate.exists():
        if required:
            raise SOROKDependencyError(
                "SOROK owner checkout missing at %s; set %s or pass root" % (candidate, ENV_SOROK_ROOT)
            )
        return None, source
    actual = _git_head(candidate)
    if actual is not None and actual != EXPECTED_SOROK_COMMIT:
        raise SOROKDependencyError(
            "SOROK owner commit mismatch: expected %s, got %s at %s"
            % (EXPECTED_SOROK_COMMIT, actual, candidate)
        )
    package_present = (candidate / "um_sorok_organism" / "__init__.py").is_file()
    if not package_present:
        if required:
            raise SOROKDependencyError("um_sorok_organism package not present at %s" % candidate)
        return None, source
    return candidate, source


def bind_sorok_owner(root=None, *, required=False):
    candidate, source = resolve_sorok_owner_root(root, required=required)
    if candidate is None:
        return None
    text = str(candidate.resolve())
    if text not in sys.path:
        sys.path.append(text)
    return SOROKOwnerBinding(
        root=text,
        expected_commit=EXPECTED_SOROK_COMMIT,
        actual_commit=_git_head(candidate),
        package_present=True,
        source=source,
    )


def require_sorok_owner(root=None):
    binding = bind_sorok_owner(root, required=True)
    return binding
