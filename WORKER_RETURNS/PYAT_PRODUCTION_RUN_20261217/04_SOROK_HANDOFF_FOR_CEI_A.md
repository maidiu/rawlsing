# SOROK owner checkout — integration handoff for CEI-A

> **HISTORICAL HANDOFF.** Later A124 reverification is in `14_A124_SOROK_REVERIFY_20261218.md`; the old B08 failure recorded below was repaired upstream in A124. Local paths are replaced by private placeholders.

Exact SOROK checkout used to unskip C175/C189 and exercise C174/C127/C110/B46:

- Path: `<PRIVATE_SOROK_WORKTREE>/SEAM/ORACLE/UM_SOROK_ORGANISM_R3`
- Package: `<PRIVATE_SOROK_WORKTREE>/SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism`
- Commit: `460f61c7013341f69d5a9e834fc3ed7d2cf3528a`
- Branch: `agent/soracle-m2-fare-succession-20261215-r1`
- Commit: 2026-12-15 15:35:00 -0500 — CI: exact open shared circulation and cross-setting consequence court
- Integrated candidate: `<PRIVATE_CEI_A_WORKTREE>/PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/CONSTITUTIVE_EXECUTION/RETURNS/A/A34_ACTUAL_RETAINED_COMPOUND/candidate` (code `232fefe6540fea96cd12f3b17c176ce6c8a87394`; bank `4d22439147f3c85643f0145e8132935a3f7330be`)

## Reproduce

```sh
C=<PRIVATE_CEI_A_WORKTREE>/PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/CONSTITUTIVE_EXECUTION/RETURNS/A/A34_ACTUAL_RETAINED_COMPOUND/candidate
S=<PRIVATE_SOROK_WORKTREE>/SEAM/ORACLE/UM_SOROK_ORGANISM_R3
cd "$C" && env PYTHONPATH="$C:$S" PYTHONDONTWRITEBYTECODE=1 <PYAT_WORKBENCH_VENV>/bin/python -m pytest -q \
  test_C174_ACTUAL_SITUATED_MATERIAL_RECIPIENT.py test_C175_ACTUAL_MATERIAL_WORLD_PREVIEW.py test_C189_ACTUAL_MATERIAL_CONDITIONED_WORLD_PREVIEW.py
```

Result: 3 passed in 33.10s; C175/C189 no longer skipped. C110+C102 actual retained 4 passed (199.15s); C127 actual carried recipient 1 passed (510.37s); B46+preff C6 seam 20 passed (3.73s).

## B08 finding

`B08_ECONOMY_COURT.py` 13 passed / 1 failed: `test_retained_fresh_joint_reaches_actual_c6_entrances` uses a stale test-local `Catalog` stub and `SimpleNamespace` snapshot without `verify()/catalog_hash/revocations/revoked` required by `pre553_world_conditioned_progressive_service.selected_world_read_guard`. The real `SelectedWorldCatalog` path passes in `test_B46_live_world_prefix.py` and `rawlsing_next/tests/test_preff_c6_seam_contextual_entrances.py`. This is a test-fixture defect, not an engine failure.

Machine-readable receipt: `receipts/SOROK_integration_receipt.json` (SHA-256 `000068cbf6a5ed4f627d109d1a59e65ff8c7c5da5e5deb66c11889badf7eaa4a`).
