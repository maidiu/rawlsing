#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "=== Dual-Wing G4 Drive <-> GitHub Parity Check (maidiu/rawlsing) ==="
cd "$REPO_ROOT"
python3 "$REPO_ROOT/tools/g4_drive_github_parity.py" --repo-dir "$REPO_ROOT" --print-promotion-commands
