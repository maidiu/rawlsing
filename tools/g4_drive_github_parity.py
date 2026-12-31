#!/usr/bin/env python3
"""
Repeatable, expected-HEAD-guarded Drive <-> GitHub Dual-Wing G4 Parity Verifier
and Guarded Publisher for maidiu/rawlsing.

Constitutional rules enforced:
- Zero rival inventory: reads existing Drive LATEST.json / MINE_LATEST.json /
  05_APPROVED_FOR_LOCAL_GIT_* receipts and live GitHub origin/* HEADs +
  PR #1302 LIVE_RECEIVING_LEDGER.json directly.
- Refuses force-pushes (--force / --force-with-lease) and protected branches
  (main, integration/pre-main-reconciliation-r1) unconditionally.
- Enforces expected-HEAD checks before every push to authorized G4/producer branches.
- Prints principal-only review/merge commands for paired PROGRAMMA / CURRENT_PROGRESS
  proposals targeting integration/pre-main-reconciliation-r1.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_SLUG = "maidiu/rawlsing"
DEFAULT_MACOS_DRIVE_ROOT = Path(
    "/Users/matthewsmith/Library/CloudStorage/GoogleDrive-bayleyasher@gmail.com/My Drive/RAWLSING-SHARED"
)

PROTECTED_BRANCHES = frozenset(
    {
        "main",
        "master",
        "integration/pre-main-reconciliation-r1",
    }
)

DRIVE_IDS = {
    "g4_hq_latest": "1UQdiL4VSc48JOXxSzpsgFxY0GfprWclh",
    "pyat_g4_hq_latest": "1oiyCa-rwuRGOyfbtSbuTKhiJv3FviUy-",
    "mine_latest_a": "1JMXIfrmZ9iFu9u-8Qy8Ag1Q8P5WVxtjq",
    "mine_latest_b": "16rw75nG0sG4qKbQCOuOZkldzbynbxX4X",
    "approved_c11_folder": "1o-px2X5TaacD9mE0OGSpCL_DSyBEDz_8",
}

TRACKED_BRANCHES = {
    "pre_main": "integration/pre-main-reconciliation-r1",
    "sorok_g4_a_pr1302": "agent/sorok-o-index-functional-receiving-reconciliation-20261123-r2",
    "sorok_g4_b_pr1449": "agent/sorok-g4-b-adversarial-constitutive-receiving-20261130-r1",
    "co_home_pr1331": "receiving/sorok-upstream-elastic-co-20261124-r1",
    "neighbor_home_pr1332": "receiving/sorok-upstream-elastic-ux-20261124-r1",
    "programma_sorok_pr1333": "receiving/sorok-upstream-elastic-programma-20261124-r1",
    "pyat_g4_pr1446": "agent/pyat-g4-operational-currentness-receiving-r1",
    "mine_field_pr1451": "agent/mine-field-cross-account-20261201-r2",
    "pyat_order12_r25": "agent/pyat-cei-order12-r25-c3-certified-20261231-r1",
    "pyat_rt08_17of22_receipts": "agent/pyat-rt08-17of22-wave-receipts-20261231-r1",
    "sorok_wp6_comparator": "agent/sorok-wp6-frozen-comparator-20261231-r1",
    "sorok_dunya_ii_3_3_1": "agent/sorok-dunya-ii-pass3-3-1-hardened-20261231-r1",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_cmd(args: List[str], cwd: Optional[Path] = None) -> str:
    proc = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(args)}\n{proc.stderr.strip()}")
    return proc.stdout


def fetch_github_branch_head(branch: str, repo_dir: Path) -> str:
    out = run_cmd(["git", "ls-remote", "--heads", "origin", f"refs/heads/{branch}"], cwd=repo_dir).strip()
    if not out:
        return "MISSING_ON_ORIGIN"
    return out.split()[0]


def fetch_github_file_bytes(path_in_repo: str, ref: str) -> bytes:
    raw = run_cmd(["gh", "api", f"repos/{REPO_SLUG}/contents/{path_in_repo}?ref={ref}"])
    obj = json.loads(raw)
    if obj.get("content"):
        return base64.b64decode(obj["content"])
    blob = json.loads(run_cmd(["gh", "api", f"repos/{REPO_SLUG}/git/blobs/{obj['sha']}"]))
    return base64.b64decode(blob["content"])


def read_drive_bytes(
    local_rel_candidates: List[str],
    drive_id: str,
    drive_root: Optional[Path],
    use_gdrive_cli: bool,
) -> Tuple[bytes, str]:
    if not use_gdrive_cli and drive_root and drive_root.exists():
        for rel in local_rel_candidates:
            p = drive_root / rel
            if p.exists():
                return p.read_bytes(), f"local:{p}"
    with tempfile.NamedTemporaryFile(delete=False) as tf:
        tmp_path = Path(tf.name)
    try:
        run_cmd(["gdrive", "readonly", "download", drive_id, "--out", str(tmp_path)])
        return tmp_path.read_bytes(), f"gdrive:{drive_id}"
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def check_parity(repo_dir: Path, drive_root: Optional[Path], use_gdrive_cli: bool) -> Tuple[List[Dict[str, str]], int]:
    rows: List[Dict[str, str]] = []
    drift_count = 0

    def record(surface: str, drive_val: str, github_val: str, ok: bool, note: str = "") -> None:
        nonlocal drift_count
        if not ok:
            drift_count += 1
        rows.append(
            {
                "surface": surface,
                "drive": drive_val,
                "github": github_val,
                "status": "OK" if ok else "DRIFT",
                "note": note,
            }
        )

    live_heads = {k: fetch_github_branch_head(br, repo_dir) for k, br in TRACKED_BRANCHES.items()}

    # 1. G4 HQ/LATEST.json vs live GitHub heads
    g4_bytes, g4_src = read_drive_bytes(["G4 HQ/LATEST.json"], DRIVE_IDS["g4_hq_latest"], drive_root, use_gdrive_cli)
    g4 = json.loads(g4_bytes)
    gm = g4.get("github_receiving_mirror", {})
    for key in [
        "sorok_g4_a_pr1302",
        "sorok_g4_b_pr1449",
        "co_home_pr1331",
        "neighbor_home_pr1332",
        "programma_sorok_pr1333",
        "pyat_g4_pr1446",
        "mine_field_pr1451",
    ]:
        drv = str(gm.get(key, "MISSING"))[:12]
        gh = live_heads[key][:12]
        record(f"G4 HQ/LATEST -> {key}", drv, gh, drv == gh and drv != "MISSING", g4_src)

    # 2. PYAT-G4-HQ/LATEST.json vs live PR #1446
    pyat_bytes, pyat_src = read_drive_bytes(
        ["PYAT-G4-HQ/LATEST.json"], DRIVE_IDS["pyat_g4_hq_latest"], drive_root, use_gdrive_cli
    )
    pyat = json.loads(pyat_bytes)
    pyat_head = str(pyat.get("github_receiving_mirror", {}).get("head_sha", "MISSING"))[:12]
    record(
        "PYAT-G4-HQ/LATEST -> PR #1446",
        pyat_head,
        live_heads["pyat_g4_pr1446"][:12],
        pyat_head == live_heads["pyat_g4_pr1446"][:12],
        pyat_src,
    )

    # 3. MINE_LATEST.json parity (Drive Mirror A & B vs PR #1451)
    mine_a_bytes, _ = read_drive_bytes(
        ["MINE_LATEST.json"], DRIVE_IDS["mine_latest_a"], drive_root, use_gdrive_cli
    )
    mine_b_bytes, _ = read_drive_bytes(
        ["FIELD-AUTHORITY/CODEBOOK_REHABILITATION/HARMONIZATION/MINE_LATEST.json"],
        DRIVE_IDS["mine_latest_b"],
        drive_root,
        use_gdrive_cli,
    )
    mine_gh_bytes = fetch_github_file_bytes(
        "FIELD_AUTHORITY/CODEBOOK_REHABILITATION/HARMONIZATION/MINE_LATEST.json",
        live_heads["mine_field_pr1451"],
    )
    ha, hb, hgh = sha256_bytes(mine_a_bytes)[:12], sha256_bytes(mine_b_bytes)[:12], sha256_bytes(mine_gh_bytes)[:12]
    record("MINE_LATEST.json (Drive A/B vs PR #1451)", f"{ha}/{hb}", hgh, ha == hb == hgh, "byte-identical")

    # 4. PR #1302 LIVE_RECEIVING_LEDGER.json producer SHAs vs live producer branches
    led_bytes = fetch_github_file_bytes(
        "SOROK_PRODUCT_CONTROL_ROOM/PROGRAMMA_SOROK/WORKING_O_INDEX_CANDIDATE_R1/LIVE_RECEIVING_LEDGER.json",
        live_heads["sorok_g4_a_pr1302"],
    )
    led = json.loads(led_bytes)
    ev_by_id = {e.get("id"): e.get("immutable_sha", "") for e in led.get("event_history", [])}
    for ev_id, br_key in [
        ("HQ-20261231-WP6-FROZEN-COMPARATOR", "sorok_wp6_comparator"),
        ("HQ-20261231-DUNYA-II-PASS3-3-1", "sorok_dunya_ii_3_3_1"),
    ]:
        led_sha = str(ev_by_id.get(ev_id, "MISSING"))[:12]
        gh_sha = live_heads[br_key][:12]
        record(f"PR #1302 Ledger -> {br_key}", led_sha, gh_sha, led_sha == gh_sha, ev_id)

    # 5. Order 12 / R25 Drive receipt vs landed PYAT producer carrier
    rcpt_bytes = fetch_github_file_bytes(
        "PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/CONSTITUTIVE_EXECUTION/RETURNS/B/ORDER12_R25_C3_RECEIPT/DRIVE_CARRIER_RECEIPT.json",
        live_heads["pyat_order12_r25"],
    )
    rcpt = json.loads(rcpt_bytes)
    rcpt_sha = str(rcpt.get("drive_sha256", ""))[:12]
    expected_r25 = "a27430305def"
    record(
        "05_APPROVED_FOR_LOCAL_GIT_C11 R25 zip",
        expected_r25,
        rcpt_sha,
        rcpt_sha == expected_r25 and rcpt.get("sha256sums_mismatched") == 0,
        f"branch@{live_heads['pyat_order12_r25'][:12]}",
    )

    return rows, drift_count


def print_table(rows: List[Dict[str, str]]) -> None:
    print(f"{'SURFACE':42s} | {'DRIVE/LEDGER':14s} | {'GITHUB':14s} | {'STATUS':6s} | NOTE")
    print("-" * 105)
    for r in rows:
        print(f"{r['surface'][:42]:42s} | {r['drive'][:14]:14s} | {r['github'][:14]:14s} | {r['status']:6s} | {r['note'][:24]}")


def guarded_push(repo_dir: Path, branch: str, expected_head: str, extra_args: List[str]) -> None:
    if branch in PROTECTED_BRANCHES:
        raise SystemExit(f"REFUSED: '{branch}' is a protected branch. Direct pushes are forbidden.")
    for arg in extra_args:
        if "--force" in arg or arg == "-f":
            raise SystemExit(f"REFUSED: force push flag '{arg}' is constitutionally prohibited.")
    run_cmd(["git", "fetch", "origin", f"{branch}:refs/remotes/origin/{branch}"], cwd=repo_dir)
    live = run_cmd(["git", "rev-parse", f"refs/remotes/origin/{branch}"], cwd=repo_dir).strip()
    if not live.startswith(expected_head):
        raise SystemExit(f"REFUSED: expected-HEAD mismatch on '{branch}': expected {expected_head}, got {live}")
    run_cmd(["git", "push", "origin", branch], cwd=repo_dir)
    print(f"GUARDED PUSH OK: {branch} (verified prior remote HEAD {live[:12]})")


def print_promotion_commands(pre_main_sha: str) -> None:
    print("\n=== Principal-Only Protected Promotion Commands (integration/pre-main-reconciliation-r1) ===")
    print(f"# Verified pre-main base pin: {pre_main_sha}")
    print("# Prerequisite holds to verify before principal promotion:")
    print("#   - PYAT: 5/22 empirical waves (SRC04, SRC36, SRC33, SRC34, SRC35), REM-01, REM-06, WP-3B/S4, MINE R14 F11")
    print("#   - SOROK: G4-B 7-dimension review (PR #1449), NEIGHBOR R4 Phases I-IV / Ontogeny V1-V4 upload, S4-S6")
    for pr, desc in [
        (1451, "MINE-FIELD MINE_LATEST.json R14 parity (after Reviewer B F11 court)"),
        (1446, "PYAT-G4 Rev 25 CURRENT_PROGRESS.{md,json} & REMAINING_REAL_PYAT_WORK.md"),
        (1302, "SOROK-G4-A O-Index + CIC Round 162"),
        (1449, "SOROK-G4-B Adversarial Review Coverage B07"),
        (1331, "SOROK CO HOME Reciprocal Receiving"),
        (1332, "SOROK NEIGHBOR HOME Reciprocal Receiving"),
        (1333, "SOROK 00_PROGRAMMA_SOROK.md + paired CURRENT_PROGRESS.{md,json}"),
    ]:
        print(f"gh pr view {pr} -R {REPO_SLUG} --json state,headRefOid,statusCheckRollup  # {desc}")
        print(f"# Principal merge (only after holds clear): gh pr merge {pr} -R {REPO_SLUG} --merge")


def self_test() -> int:
    # Verify protected branch refusal and force-push refusal
    for bad in ("main", "integration/pre-main-reconciliation-r1"):
        try:
            guarded_push(Path("."), bad, "deadbeef", [])
            raise AssertionError(f"Failed to refuse protected branch {bad}")
        except SystemExit as exc:
            assert "REFUSED" in str(exc)
    try:
        guarded_push(Path("."), "agent/test-branch", "deadbeef", ["--force-with-lease"])
        raise AssertionError("Failed to refuse force push")
    except SystemExit as exc:
        assert "REFUSED" in str(exc)
    print("SELF_TEST PASS: protected-branch refusal and force-push refusal verified.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Dual-Wing G4 Drive <-> GitHub Parity Verifier & Guarded Publisher")
    parser.add_argument("--repo-dir", type=Path, default=Path.cwd(), help="Local maidiu/rawlsing git checkout")
    parser.add_argument("--drive-root", type=Path, default=DEFAULT_MACOS_DRIVE_ROOT, help="Local Drive Desktop RAWLSING-SHARED path")
    parser.add_argument("--use-gdrive-cli", action="store_true", help="Force gdrive CLI instead of local Drive Desktop mount")
    parser.add_argument("--guarded-push", action="store_true", help="Run expected-HEAD-guarded push")
    parser.add_argument("--branch", type=str, help="Branch name for --guarded-push")
    parser.add_argument("--expected-head", type=str, help="Expected remote HEAD SHA prefix for --guarded-push")
    parser.add_argument("--print-promotion-commands", action="store_true", help="Print principal-only pre-main promotion commands")
    parser.add_argument("--self-test", action="store_true", help="Run guardrail self-test")
    args, unknown = parser.parse_known_args()

    if args.self_test:
        return self_test()

    if args.guarded_push:
        if not args.branch or not args.expected_head:
            raise SystemExit("ERROR: --guarded-push requires --branch and --expected-head")
        guarded_push(args.repo_dir, args.branch, args.expected_head, unknown)
        return 0

    rows, drift_count = check_parity(args.repo_dir, args.drive_root, args.use_gdrive_cli)
    print_table(rows)
    print(f"\nSUMMARY: {len(rows) - drift_count}/{len(rows)} surfaces IN SYNC | drift_count={drift_count}")
    if args.print_promotion_commands:
        pre_main_sha = fetch_github_branch_head("integration/pre-main-reconciliation-r1", args.repo_dir)
        print_promotion_commands(pre_main_sha)
    return 0 if drift_count == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
