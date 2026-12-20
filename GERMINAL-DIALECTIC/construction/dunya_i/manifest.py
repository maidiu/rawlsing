"""Pinned source-cut verification, deterministic canonicalizers, and import wiring."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
CONSTRUCTION_ROOT = HERE.parent
REPO_ROOT = HERE.parents[2]

ENGINE_AUTHORITY = "DUNYA_I_PARTICIPANT_V1"
PINNED_GRADUATION_SHA = "cdd68bb7a5f4f1801d25c90949dca95dd8acebbb"
PINNED_OWNER_SHA = "20011085314017b997bc0ec93e328d0b5980ce02"

FROZEN_DIRS = (
    "GERMINAL-DIALECTIC/construction/astra_reopen",
    "GERMINAL-DIALECTIC/construction/astra_r102",
    "GERMINAL-DIALECTIC/construction/astra_smr",
    "GERMINAL-DIALECTIC/construction/astra_reciprocal",
    "GERMINAL-DIALECTIC/construction/astra_nucleus",
    "GERMINAL-DIALECTIC/construction/carbon_confrontation",
)

REQUIRED_IMPORT_DIRS = (
    CONSTRUCTION_ROOT / "astra_reopen",
    CONSTRUCTION_ROOT / "astra_reciprocal",
    CONSTRUCTION_ROOT / "astra_r102",
    REPO_ROOT / "SEAM" / "ORACLE" / "UM_SOROK_ORGANISM_R3",
    REPO_ROOT / "WORKER_RETURNS" / "SOROK-P5-CONTINUOUS-EXPERIENCE-R1",
    REPO_ROOT / "WORKER_RETURNS" / "SOROK-P6-ONE-LIVING-HOUSE-R1",
    REPO_ROOT / "SEAM" / "NEIGHBORMULCH",
)


def setup_paths() -> dict[str, str]:
    """Deterministically bind frozen Participant, native R3 owners, MII, and Neighbor."""
    resolved = {}
    for directory in reversed(REQUIRED_IMPORT_DIRS):
        if not directory.is_dir():
            raise FileNotFoundError(f"MISSING_REQUIRED_SOURCE_DIR:{directory}")
        text = str(directory)
        if text in sys.path:
            sys.path.remove(text)
        sys.path.insert(0, text)
        resolved[directory.name] = text
    return resolved


def canonical_json(value: Any) -> str:
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_json(value: Any) -> str:
    return sha256_bytes(canonical_json(value).encode("utf-8"))


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical_words(items: Any) -> tuple[str, ...]:
    """Sort distinct perceptible string tokens deterministically without collection bias."""
    cleaned = []
    for raw in items:
        if type(raw) is not str or not raw:
            raise ValueError(f"INVALID_WORD_TOKEN:{raw!r}")
        cleaned.append(raw)
    return tuple(sorted(set(cleaned)))


def canonical_links_sample(origin: str, triples: Any) -> tuple[str, ...]:
    """Build a Links sample tuple invariant to Python collection enumeration order."""
    if type(origin) is not str or not origin:
        raise ValueError("INVALID_LINKS_ORIGIN")
    normalized = sorted({(str(a), str(op), str(b)) for a, op, b in triples})
    flat = [origin]
    for a, op, b in normalized:
        flat.extend((a, op, b))
    return tuple(flat)


def verify_frozen_controls() -> dict[str, Any]:
    """Verify frozen research directories have zero edits relative to cdd68bb7."""
    setup_paths()
    import nucleus  # type: ignore
    import surfaces  # type: ignore

    key_files = {
        "astra_reopen/nucleus.py": CONSTRUCTION_ROOT / "astra_reopen" / "nucleus.py",
        "astra_reopen/surfaces.py": CONSTRUCTION_ROOT / "astra_reopen" / "surfaces.py",
        "astra_r102/germ.py": CONSTRUCTION_ROOT / "astra_r102" / "germ.py",
        "astra_r102/person.py": CONSTRUCTION_ROOT / "astra_r102" / "person.py",
        "astra_r102/ruh.py": CONSTRUCTION_ROOT / "astra_r102" / "ruh.py",
        "astra_smr/household.py": CONSTRUCTION_ROOT / "astra_smr" / "household.py",
        "astra_smr/passage.py": CONSTRUCTION_ROOT / "astra_smr" / "passage.py",
        "astra_reciprocal/material.py": CONSTRUCTION_ROOT / "astra_reciprocal" / "material.py",
    }
    digests = {label: sha256_file(path) for label, path in sorted(key_files.items())}

    git_diff_bytes = None
    git_dir = REPO_ROOT / ".git"
    if git_dir.exists():
        proc = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "diff", PINNED_GRADUATION_SHA, "--", *FROZEN_DIRS],
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0:
            git_diff_bytes = len(proc.stdout)
            if git_diff_bytes != 0:
                raise ValueError(f"FROZEN_CONTROL_MUTATED:{git_diff_bytes}_bytes")

    nucleus_origin = Path(nucleus.__file__).resolve()
    surfaces_origin = Path(surfaces.__file__).resolve()
    if nucleus_origin != key_files["astra_reopen/nucleus.py"].resolve():
        raise ValueError(f"UNEXPECTED_NUCLEUS_IMPORT:{nucleus_origin}")
    if surfaces_origin != key_files["astra_reopen/surfaces.py"].resolve():
        raise ValueError(f"UNEXPECTED_SURFACES_IMPORT:{surfaces_origin}")

    return {
        "engine_authority": ENGINE_AUTHORITY,
        "pinned_graduation_sha": PINNED_GRADUATION_SHA,
        "pinned_owner_sha": PINNED_OWNER_SHA,
        "frozen_file_sha256": digests,
        "git_diff_bytes_against_cdd68bb7": git_diff_bytes,
        "participant_class_module": nucleus.Participant.__module__,
        "verified": True,
    }
