# Private estate, boundaries and known residuals

**Not authority or acceptance.** This file explains what is and is not in the shared handoff.

## Private production estate (local only; not copied here)

Path: `~/Desktop/PYAT_PRODUCTION_RUN_20261217/`

This holds the restricted empirical artifacts and exact receipts:

- `production_status.json` (private run status; SHA-256
  `9c01f20ac1860c23903ae51e3d993b6b9d658016422518c38eecbaff81d3b7c8`);
- `records/`, `durable/`, `receipts/`, `logs/`, `authorizations/`, `semantic_inputs/`,
  `private/`, `requests/`, `REVIEWS/`;
- `REVIEWS/HOSTILE_REVIEW_SRC04_R13_20261218.md` (private hostile review report; SHA-256
  `0862aa7da3b7613230d72513389021ad32665dfdbd479e7d785e13e81520c531`);
- `receipts/HOSTILE_REVIEW_REMEDIATION_VERIFY_20261218.json` (remediation verification;
  SHA-256 `7bf38ff1b6c4ec4eac5e24c32807c58f53965b98f8cffe57b9659548457ab217`);
- `receipts/SRC04_ALL_COUNTRIES_Q103_EXECUTION_SUMMARY_20261217.json` (private Q103 execution
  summary; contains restricted counts; do not publish);
- other private receipts listed in `01_ARTIFACT_INDEX.json`.

Do **not** copy raw respondent values, restricted cell counts, source derivatives or durable
closure/root identities into GitHub or shared Drive. The shareable branch tree currently contains
only sanitized reports/code; the private estate stays local until the principal/owner explicitly
authorizes another custody arrangement.

Other local private/estate inputs referenced by the handoff:

- `~/Desktop/ANVIL_C11_R13_OPERATION_20261128_DATA/SRC04/GOLDDUST-SRC04-R8-candidate-20261201/`
  (SRC04 candidate/profile/provider inputs; owner inputs now include `oldMac.lan` per supplied
  repair).
- `~/Desktop/ANVIL_WVS7_C11_PRIVATE_20261129/` and `~/Desktop/WVS7/` (WVS7 local carriers/pins).
- `/var/folders/78/60jhm3cd26vfr4mp4kvwk2840000gn/T/opencode/pyat_r13_wt` (pinned R13 worktree
  at `eded4c7d038b1474e7c8994ecfa70aa043b038a8`; clean after remediation).
- `~/Desktop/Rawlsing/cei_a_wt` (detached CEI-A A124 worktree) and `~/Desktop/Rawlsing/m2_wt_20261215`
  (detached exact SOROK worktree); do not modify either.
- `~/Desktop/pyat_carbon_handoff_wt` — worktree for this additive handoff branch.

## Privacy boundaries

- No private source SAV bytes or respondent values are in the GitHub branch/handoff.
- Historical Git commits before `d33d4bd402` on the report branch still contain pre-sanitization
  report text (aggregate source-derived totals/private paths/email) that was removed from the
  current HEAD tree. This residual requires a principal decision on history rewrite or access
  restriction; do not assume the historical objects are sanitized.
- No Drive files were copied into private production here; the Drive handoff contains copies of
  the two principal commission files (under `commission/`) and a shareable payload copy plus
  this documentation. Verify `MANIFEST.sha256` before relying on copies.

## Known residuals to keep visible

1. Cross-field SRC04 joint/conditional, wider recipes, recursive discovery, `q612`, `q217` held
   pending current FIELD-AUTHORITY/HARMONIZER qualification (PR #1451).
2. WVS7 continuation awaits current source/retention/selection/investigative permissions and
   sidecar path; 47 canceled reopens remain canceled.
3. Actual continuing SOROK organism operation needs grounded material-world/historical inputs and
   native retained products in required typed form; A124 integration tests are not that operation.
4. The hostile review's D-04 history residual remains as above; D-06/D-07/D-08 limitations are
   documented in their private receipts.
5. The original owner input paths in WVS1/WVS7/other upstream workspaces must be treated as
   point-in-time; reconcile live via current owner records, not via Drive/local mtimes alone.
