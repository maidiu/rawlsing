"""Subprocess byte-parity verifier for `carbon_r2` (`normal` == `-O` == published receipts)."""
from __future__ import annotations

import sys
from hashlib import sha256
from pathlib import Path
from subprocess import run

HERE = Path(__file__).resolve().parent


def check(label: str, script: Path, expected_file: Path, args: tuple[str, ...] = (), status: int = 0) -> None:
    expected_bytes = expected_file.read_bytes()
    for flags in ([], ["-O"]):
        proc = run(
            [sys.executable, "-B", *flags, str(script), *args],
            capture_output=True,
        )
        if proc.returncode != status or proc.stdout != expected_bytes or proc.stderr:
            sys.stderr.buffer.write(proc.stderr)
            raise SystemExit(
                f"{label} {flags} mismatch: exit={proc.returncode} "
                f"sha256={sha256(proc.stdout).hexdigest()}"
            )
    print(
        f"{label} normal = -O = published   exit {status}   "
        f"{len(expected_bytes)} bytes   {sha256(expected_bytes).hexdigest()}"
    )


if __name__ == "__main__":
    check(
        "CarbonR2_Confrontation",
        HERE / "confrontation_suite.py",
        HERE / "RESULT_CARBON_R2.json",
    )
    if len(sys.argv) == 2:
        astra_path = str(Path(sys.argv[1]).resolve())
        check(
            "Attack_AstraR1",
            HERE / "attack_astra_r1.py",
            HERE / "ATTACK_ASTRA_R1.json",
            (astra_path,),
            status=1,
        )
