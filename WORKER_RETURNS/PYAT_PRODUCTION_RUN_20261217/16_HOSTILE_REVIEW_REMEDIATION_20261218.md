# Hostile review remediation — 2026-12-18

**Target review:** `REVIEWS/HOSTILE_REVIEW_SRC04_R13_20261218.md` (private)  
**Remediation base:** branch `agent/pyat-production-report-20261217-r1` at
`ec6db70bc9fcbbb39fbf28ec5188aae28df7d748`; remediation commit:
`d33d4bd402a41c51b679294ebedf61e7ff64f1e0` (plus this report commit and any later
status-only updates).

## Disposition

- **D-01 (MEDIUM) — stale status artifact hashes:** fixed `production_status.json` artifact
  ledger for the two request artifacts from actual bytes; full ledger re-hashed.
- **D-02 (MEDIUM) — stale/contradictory status entries:** current status ledger split into
  current observations, resolved baseline, and historical notes; CEI-A head updated to the
  observed A124 commit; result-use status now distinguishes local result-use granted from
  original S2F serving/export authority held; A124 test and venv-resolution facts updated.
- **D-03 (LOW) — supersession banners:** `08_CONTINUATION_STATUS_20261217.md`,
  `13_EXTERNAL_AVAILABILITY_RECON_20261217.md`, and R3 agenda prerequisites now marked
  point-in-time/superseded with pointers to superseding documents; WVS7 local-source wording
  corrected; legacies remain readable as provenance.
- **D-04 (MEDIUM) — public/branch privacy boundary:** current branch tree sanitized:
  source-derived aggregate counts/byte totals, private local paths, personal email address,
  and concrete private durable-layout templates removed from reports and requests.
  Shareable implementation now takes roots and output paths from environment/explicit
  arguments and no longer contains hard-coded local user paths or default durable layout
  templates. Existing accepted private receipts remain intact locally (private only).
  **Residual:** earlier commits in branch history still contain the pre-sanitization report
  content; rewriting/deleting that history or changing branch access requires a separate
  principal decision. Current branch HEAD tree scan for the flagged token classes is clean.
- **D-05 (LOW) — restrictive modes:** private logs and durable files/directories under the
  production estate set to owner-only modes; stray `.DS_Store` files removed from the private
  production tree.
- **D-06 (LOW) — partial-output cleanup ledger:** private ledger recorded with observed
  removed paths, contents before removal, timing evidence, limitations (exact deleted-file
  SHA-256 not captured before deletion), and future staging/atomic-publication procedure.
- **D-07 (LOW) — repair-bundle manifest:** private verification receipt records actual
  manifest/zip hashes, verifies all 11 non-self entries, documents the impossible self-entry,
  and records that the bundle's script snapshot is point-in-time and superseded by branch
  commits; original bundle left unchanged.
- **D-08 (LOW) — legacy c8 plan provenance:** private compatibility receipt records the
  reconstructed legacy plan body (receipt `plan` minus `plan_ref`/`plan_sha256`) hashes
  exactly to the recorded c8 plan SHA-256; documents omitted legacy keys, current-helper
  mismatch, and that c8 artifacts were not altered. `7b061db3…` is treated as a nominal
  implementation commit, not proof of the generator.
- **D-09 (INFO) — untracked bytecode caches:** R13 worktree cleaned; tracked files restored
  after cache cleanup; `git status --porcelain -uall` is empty at `eded4c7d…`.

## Verification

- Fixture test suite: **9 passed** (run with `PYTHONDONTWRITEBYTECODE=1`, no pytest cache).
- Production implementation files match branch IMPLEMENTATION files byte-for-byte.
- Full status artifact ledger recomputed and validated against actual files after remediation.
- No source/respondent values, counts, or private roots were added to the branch during
  remediation; historical-commit residual is disclosed above.
