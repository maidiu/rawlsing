# CEI A124 / SOROK integration re-verification — 2026-12-18

**Observed verification only; no CEI-A or SOROK branch was modified. No private survey counts or values are included.**

## Restored exact inputs

- CEI-A candidate worktree at `eae63b44e04b643fd833f7056a6b8bdebfda1594` (A124), detached.
- SOROK owner worktree at `460f61c7013341f69d5a9e834fc3ed7d2cf3528a`, detached.
- Restored documented Python 3.11 environment `/Users/matthewsmith/pyat-workbench/.venv` with
  existing system-site packages and installed cached `z3-solver 5.5.0.0`; pytest 9.1.1.

## Results (actual owner package; guards not weakened)

| Suite | Result | Private log |
|---|---|---|
| C174 + C175 + C189 actual SOROK | 3 passed in 12.96s | `logs/40_A124_C174_C175_C189.log` |
| C102 retained acquisition + C110 actual retained court | 5 passed in 236.69s | `logs/41_A124_C102_C110.log` |
| C127 actual carried recipient | 1 passed in 497.10s | `logs/42_A124_C127.log` |
| B46 + preff C6 seam + C110 joint regeneration | 23 passed in 3.58s | `logs/43_A124_B46_preff_C6_joint.log` |
| B08 economy court | 8 passed in 10.15s | `logs/44_A124_B08.log` |

Total: **40 passed, 0 failed, 0 skipped**.

B08's previous stale test-local Catalog stub failure is not present in A124: the test now uses the
real `SelectedWorldCatalog` contract and `selected_world_read_guard` remains intact. These are
integration test results, not new empirical counts or independent scientific qualification.

Private receipt: `receipts/CEI_A_A124_SOROK_REVERIFY_20261218.json` (SHA-256
`09bc22d5919fc4bc6a2c5bad142dff9e1d2cfef5571444252a88c0fbe9389892`).

## Remaining holds unchanged

Cross-field qualified SRC04 recipes await PR #1451 qualification; actual continuing SOROK
organism activity awaits independently grounded material-world inputs; WVS7 awaits current
permissions and verified Drive/local sidecar path.
