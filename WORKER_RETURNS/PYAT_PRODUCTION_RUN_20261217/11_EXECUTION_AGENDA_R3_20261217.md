# PYAT production execution agenda R3 — 2026-12-17

> **POST-REVIEW STATUS UPDATE (2026-12-18):** The prerequisite inventory in §1–§2 is a
> point-in-time record from R3 authoring. CEI-A A124 and the exact SOROK commit worktree were
> restored, the `pyat-workbench` venv was restored with `z3-solver 5.5.0.0`, and the WVS7
> source/mapping was verified on Drive and in pre-existing local copies — see
> `14_A124_SOROK_REVERIFY_20261218.md`, `15_WVS7_DRIVE_LAYOUT_MAP_20261218.md`, and
> `production_status.json`. The execution rules below remain in force.

**Binding working agenda for all remaining commissioned work.** Supersedes R2
(`10_EXECUTION_AGENDA_R2_20261217.md`, SHA-256
`668af09883aad42789b3f233a9d4b4189ef19d1e82d1507788ad712a9ded0f27`). This document mints no
authority, qualification, permission or result-use right. It binds worker procedure only.

R3 keeps every R2 rule and adds controls for gaps found on a second review: missing execution
prerequisites on this restored machine, tool-output/exit/truncation integrity, shell and
timeout portability, duplicate-copy drift, skipped/failed-test hiding, dynamic currentness,
edge-case semantics, and conflict precedence. Where R3 and R2 differ, R3 controls.

## 0. Resumption and recitation protocol

Before doing any work in a new session:

1. Read this entire file. Record a private acknowledgment entry with this file's SHA-256 and
   the timestamp in `logs/AGENDA_R3_ACK_<attempt>.json` before the first action.
2. Verify the SHA-256 of this file against `production_status.json`; if mismatched, stop and
   report a `HQ_CURRENTNESS_HOLD`/version conflict rather than proceeding on a stale copy.
3. Read `production_status.json` and the latest status document; older docs are historical
   unless the newest explicitly supersedes them. R2 is superseded by this file.
4. Refresh the live branch, worktree identities, PR #1451 and the relevant #1002/#1097 channels.
5. Inspect the current estate for partial artifacts, interrupted jobs, missing prerequisite
   software/checkouts, and revoked or superseded authority before starting anything new.
6. If any required authority, qualification, owner currentness, prerequisite input or typed
   software environment is missing, record the exact blocker and stop that workstream.

## 1. Current baseline and verified prerequisites

Completed and banked before this agenda revision:

- SRC04 Q103 recorded-response unary and substantive-subset workloads for all seven
  authorized countries (`1,2,3,4,6,7,8`) are persisted, cold-reopened, S04-consumed and
  matched to independent original-SAV oracles. Counts remain private.
- Report branch `agent/pyat-production-report-20261217-r1`; R2 bank commit
  `3511ee54e1b0bc9bb31e69c289b43d321b811f62`; later R3 commit is recorded in status.
- Principal-provided host repair applied: provider SHA-256
  `5090e37e9a1715cb9d1316e9152d57565a96d438118d7a54ebde83bfacacd50f`; owner inputs allow
  `["mainMac.lan","oldMac.lan"]` for `USER_LOCAL_MAC` only. Pinned config/codebook/grant/trust
  inputs restored with exact matching SHA-256; no scope widened.

Missing execution prerequisites found on this host when R3 was written (do not pretend they
are present):

- `~/Desktop/Rawlsing/cei_a_wt` (CEI-A A123 candidate checkout) is absent locally.
- `~/Desktop/Rawlsing/m2_wt_20261215/SEAM/ORACLE/UM_SOROK_ORGANISM_R3` (SOROK checkout) is
  absent locally.
- At R3 authoring `<PYAT_WORKBENCH_VENV>/bin/python` was absent; system Python 3.11 had
  pytest/pyreadstat/pyarrow/pandas but not `z3`. Downstream/SOROK tests that require `z3`
  or the documented environment are not valid until the exact environment is restored.
- At R3 authoring the restored production tree contained no WVS7 source/sidecars. The source
  SAV was later verified on Drive and in pre-existing local copies; sidecars remain Drive-only.
  66 physical carriers and pins are in the local estate.
- Free disk was ~23 GiB at this check; recheck before every operation. Historical readings
  (e.g. 1.8 GiB) are not current state.

## 2. Model self-audit and residual risks

**Useful strengths:** rapid code/contract tracing, pattern recognition, exact hashing and
receipt bookkeeping, test design, discrepancy spotting, structured summaries.

**Risks to counter structurally (R2 risks remain in force; new risks marked NEW):**

| Risk | How it corrupts work | Binding countermeasure |
|---|---|---|
| Completion/agreement bias | Calling a code path or fixture test "done" | Evidence ladder §3; completion only at required level with artifacts |
| Confabulation / pattern completion | Supplying plausible missing paths/semantics/IDs | Missing input or semantic is a hard stop; no guessed values |
| Authority conflation | Treating a request, old tranche, author candidate or own plan as qualification | Exact authority object per stage; mechanical issuance != scientific qualification |
| Circular verification | Oracle/summary repeats production assumptions | Original-source oracle via a distinct path; exact cell comparison |
| Convenience mutation | Editing provider/owner/release/safety to pass a gate | Read-only pinned estate; only recorded owner repair artifacts alter hashes |
| Over-parallelism / timeout | Killed jobs leave partial records | Max 2–3 heavy jobs; explicit process-group timeout wrapper; inspect exit + artifacts; own partials only |
| Metadata shortcut | Field pointing to nonexistent file or reused result-use | True-or-absent metadata; fresh binding per country/root/recipe |
| Stale-state / context drift | Acting from chat memory or old status after compaction | Resumption rule §0; recompute state from files |
| Scope overgeneralization | Reusing Q103 plan for other fields/discovery/q612/q217 | Qualification gate per operation; held-scope audit |
| Private-data leakage | Counts/values/private paths on GitHub/Drive | 0600/0700; diff scan; reports contain only hashes/status/scope |
| False rigor | Checking irrelevant mechanics, missing semantic correctness | Red-team checklist §4; exact semantic/source/denominator checks |
| Communication inflation | "Verified/completed" without evidence or hides holds | Evidence levels + claim ledger; holds always explicit |
| **NEW — Truncated tool output** | Tool caps/truncated stdout hid a failure or middle of log; empty output is read as success | Redirect to private log; inspect exit code; verify expected files/hashes; scan for Traceback/ERROR; never rely on truncated stdout |
| **NEW — Duplicate-copy drift** | Editing `PYAT_HANDOFF_...` rather than working `~/Desktop/PYAT_PRODUCTION_RUN...` or vice versa | Resolve canonical absolute paths; verify copies by SHA before using; work only in canonical production path |
| **NEW — Shell portability** | `timeout` is absent on macOS; zsh does not word-split `$spec` like bash; silent no-op loops | Use explicit `bash -c`/Python wrappers; check platform; never assume POSIX tools exist |
| **NEW — Test-result hiding** | Reporting only "N passed" while skipping/xfail/one failure exists | Always report passed/failed/skipped/xfail separately with log hashes; B08 13 pass/1 fail remains visible |
| **NEW — Static currentness** | Treating file hash as currentness instead of invoking owner currentness callback | Call provider/currentness callback before and after action; check revocation |
| **NEW — Conflict without hierarchy** | User urgency or old doc pressures bypass of missing owner qualification/gate | Precedence rule §3; safety/custody/current owner gate wins; record conflict and stop |
| **NEW — Pretending prerequisites** | Running downstream tests on partial env and calling result evidence | Restore exact checkouts/envs/hashes first, or label as unrun/blocked, never substitute |

Standing limitation: the same model cannot be its own independent scientific reviewer or
issuer. Self-verification is labelled self-verification; qualification must come from the
competent current owner.

## 3. Precedence, evidence ladder, standing controls

### 3.1 Conflict precedence (highest first)

1. Source/custody safety, read-only pinned estate, no-overwrite, host/disk/safety gates.
2. Current competent-owner qualification/retention/selection/result-use currentness.
3. Exact principal authorization scope (until revoked; check revocation each run).
4. This agenda's evidence and stop rules.
5. The immediate user request or a stale report.
If two higher items conflict, stop and report the exact conflicting artifacts; never resolve
by choosing the convenient one.

### 3.2 Evidence acceptance ladder

- **L0 PLAN_ONLY:** request/design/assertion; no execution claim.
- **L1 CODE_AND_FIXTURES:** implementation + fixture-only tests pass; no native scientific claim.
- **L2 REAL_EXECUTION_RECEIPT:** actual machine path executed; exit zero; exact identities logged.
- **L3 DURABLE_PERSISTENCE:** S2-F/closure published to a fresh authorized root.
- **L4 COLD_REOPEN_AND_REAL_CONSUMER:** cold reopen without source + actual downstream consumer
  with fresh current result-use record.
- **L5 INDEPENDENT_ORACLE_MATCH:** distinct-source oracle; every cell/denominator/missingness/
  applicable total matched exactly.
- **L6 OPERATIVE_QUALIFICATION/OWNER_ACCEPTANCE:** current owner qualification/decision covers
  exact operation; never self-granted.

A task may be described only at its highest achieved level. Scientific cross-field acceptance
requires L6 before starting and L5 before acceptance.

### 3.3 Standing controls

- **SC-01 Reconstruction from files.** Rebuild state from current receipts and hashes; chat
  memory is not evidence.
- **SC-02 Authority matrix.** Name and verify the exact current governing record for each
  stage, including revocation check.
- **SC-03 Mechanical ≠ qualification.** Issuance translation only within existing principal
  authority; never upgrades a recipe.
- **SC-04 Read-only pinned estate.** No edits to retained release/preparation/pin/source/owner/
  provider files except recorded owner repair with verified hashes. Treat the handoff zip/bundle
  as immutable; work only in the canonical extracted production path.
- **SC-05 Fresh identity, no overwrite.** New directory/root/recipe binding for every new
  country/workload. Check existence; never overwrite or edit accepted receipts.
- **SC-06 Fail closed.** Any missing file, hash mismatch, gate refusal, unexpected state,
  test failure, ambiguity or conflict: stop, capture exact log, state unblock condition.
- **SC-07 Independent oracle.** Separate path (SRC04: direct `pyreadstat` read of original SAV
  by exact physical country; no sidecar, no production adapter). Exact integer comparison;
  mismatch blocks persistence and rollout.
- **SC-08 Fresh result-use.** New root/recipe gets its own exact `PYAT_ORIGINAL_COUNTRY_RESULT_USE@1`
  record; invoke pinned currentness callback; local retain/serve only; export/source-access DENY.
- **SC-09 Operational bounds and honest execution.** No hostname/provider/safety spoofing;
  no disk-guard disabling/deleting material; max 2–3 heavy jobs; explicit timeout/process-group
  wrapper; log exact cwd/env/command; check exit code and artifacts; recheck disk/memory;
  confirm no orphan processes remain.
- **SC-10 Partial-output recovery.** Identify only outputs made by the interrupted job; verify
  they are incomplete/non-accepted; remove only those owned partials or leave them quarantined
  with a recorded reason; never delete pre-existing/other products; rerun to fresh directory.
- **SC-11 Test reporting integrity.** Record pass/fail/skip/xfail counts separately; keep
  B08's known failure visible until actually fixed; no green summary may omit it.
- **SC-12 Prerequisite restoration.** Restore exact CEI-A candidate/SOROK checkouts/venv and
  WVS7 source/sidecar access from verified exact commits/hashes before running their tests;
  if unavailable, mark the downstream task blocked, not passed.
- **SC-13 Private/public boundary.** Restricted counts/values/source derivatives/durable roots
  stay private; pre-push diff scan; GitHub reports only non-sensitive status/identities/hashes/
  scope.
- **SC-14 Truthful ledger and claims.** Update status after each stage with artifact path/size/
  SHA-256, command/exit, evidence level and blockers. Generate final claims from ledger entries
  only. Mark older docs SUPERSEDED.
- **SC-15 Coordination without encroachment.** Shareable code changes only on isolated
  production branch, fixture-tested, committed full SHA, pushed, reported to CEI-A; never
  modify CEI-A/SOROK owner branches/worktrees.
- **SC-16 Adversarial red-team pass.** Separate verification pass; record checks; see §4.
- **SC-17 No self-qualification.** Never call operation qualified/canonical/scientific on
  basis of own reasoning, request, author candidate or non-current historical document.
- **SC-18 Recusal on ambiguity.** Stop and request exact missing item; do not choose a
  plausible interpretation.

## 4. Mandatory red-team checklist before any completion claim

1. Actual approved machine path produced this, or only a helper/assertion/summary?
2. Did I re-read current authority/qualification files and verify hashes, not chat memory?
3. Did oracle use genuinely distinct path/definitions, not production adapter/sidecar/fixture?
4. Did I match denominator, every cell, zero cells, system/physical/absent missingness,
   multiplicity/occurrence, and routing state exactly?
5. For conditional/joint: exact respondent alignment, conditioning direction, joint order,
   conditional vs subset vs marginal distinction, and zero denominators handled?
6. Did I preserve UNKNOWN routing as not established eligibility, and avoid weights/population
   inference unless explicitly qualified?
7. Fresh root/recipe/result-use binding, with no reuse from another country/workload/root?
8. Any pinned/retained file changed, or any gate bypassed/rationalized?
9. All failures/refusals/skips/xfails/stale fixtures visible in logs/status?
10. Did private counts/values/paths enter a GitHub diff/report?
11. Did I run negative/refusal tests for the gate that should refuse?
12. Did tool output truncation, exit-code ambiguity, shell behavior or background-job timeout
    hide a partial failure? Did I inspect actual artifacts/logs?
13. Did I rely on a credential/authority/currentness file copied from an old handoff without
    checking it still matches current status?
14. Is every word within exact scope and evidence level?

## 5. Remaining task agenda

### Workstream E — Restore/verify downstream execution prerequisites (do first for B/C)

- **E1 — CEI-A candidate.** Restore exact A123 candidate/branch at the banked commit or
  current authorized commit from GitHub/authorized source; record full SHA and code identity;
  do not modify branch/worktree. Verify candidate path and code hash against current status.
- **E2 — SOROK checkout and runtime.** Restore exact checkout at commit
  `460f61c7013341f69d5a9e834fc3ed7d2cf3528a` (or current authorized successor) and required
  Python environment (`pyat-workbench` venv/z3/pytest/pandas/pyarrow); record interpreter path,
  package versions and environment hashes. Do not run downstream tests with incomplete env.
- **E3 — WVS7 source/sidecar access.** Confirm local carriers/pins/Drive access, source SAV
  availability for oracle and sidecar materialization path; record exact hashes and whether
  read-only Drive or local copy is authorized.
- **E4 — Private authorizations/requests/semantic inputs.** Verify all required private files
  exist in canonical `~/Desktop/PYAT_PRODUCTION_RUN_20261217/`; if restored from handoff,
  verify hashes and permissions. Never edit private authority files.
- **E5 — Baseline checks.** Run fixture-only tests (`tests/test_recorded_response_plan.py`,
  `tests/test_r13_country_parameterization.py`) and separately record downstream availability
  status. Missing prerequisites are blockers, not test passes.

### Workstream A — SRC04 qualified cross-field empirical work

**Entry gate:** current operative FIELD-AUTHORITY/HARMONIZER qualification for exact
operations/fields. Existing request axes include `q101×q103`, `q703×q704`,
`q2474×q5071×q5072×q5073`, `q2133×q2474×q611`, bounded discovery over
`q704,q703,q103,q101,q102`; `q612` and `q217` remain held. Old tranche `ff7dbaab...` /
archive `bf90c143...` stays invalid for current input. Requests/author candidates are not
qualification.

- **A0 — Intake/currentness.** Refresh PR #1451; record claimed qualification owner/date/path/
  SHA/scope. Reject non-operative/non-current/out-of-scope material. Stop if absent.
- **A1 — Qualification audit.** Verify explicit source question refs, allowed raw codes,
  state mapping/canonical authorization, topology/multiplicity, denominator unit, missingness
  (system/physical/absent), routing and asked-eligibility policy, risk set, weights/population
  statement, exact joint + both conditional directions, ordering, permitted grammar/discovery.
  Any missing/conflicting element = stop.
- **A2 — Frozen plan and refusal tests.** Compile versioned plan with exact refs + semantic
  hash; fixture tests for stability, unqualified mapping refusal, disallowed code, wrong
  country, missing field/risk/grammar; record qualification SHA. No held fields included.
  Red-team: no inferred source meaning, no UNKNOWN routing as eligibility, no marginal-to-joint
  fabrication.
- **A3 — Exact issuance request.** Use R5/R13 issuance-request machinery; fail on missing native
  field; label request-only; never execute from request alone.
- **A4 — Mechanical issuance.** With current owner decision/issuance support, create fresh
  `NativeWorkload`, `IssuedWorkloadRecord`, permission refs and
  `PYAT_COUNTRY_EXISTING_ISSUED_ENVELOPE@1` packages per country/operation. Verify country,
  release, projection, plan hash, decision ref, currentness. No reuse/overwrite.
- **A5 — Adapter/query implementation.** Implement qualified predicate/query/grain or read-time
  transform through native owner seam/adapters only; retained release untouched. Verify
  same-respondent binding, exact conditional directions/joint order, response states,
  denominator and eligible routing. Add negative/refusal tests before positive path.
- **A6 — Country-8 pilot + oracle.** Execute actual `CountryWorkloadSession → U43 → I03`;
  capture receipt. Compute independent original-source oracle for exact cells/denominators;
  compare exact (including zeros/missing/conditioning edge cases). Mismatch freezes operation.
- **A7 — Persist/reopen/consume pilot.** Publish via real R5 original-country path; cold reopen
  without source; real S04 consumer; fresh result-use binding. Require L4+L5 before rollout.
- **A8 — Rollout.** Repeat each authorized country with bound concurrency, fresh
  identities/result-use, per-country oracle; one failure halts all.
- **A9 — Held/wider scope.** Wider recipes/recursive discovery/q612/q217 require separate
  explicit qualification; audit active descriptors/plans/catalogs for held fields; keep absent.

### Workstream B — SRC35 / WVS7 continuation

Current preserved state: 66 local carriers verified, 66 pins; historical Drive estate has 19
completed reopen receipts and 47 user-canceled reopens. The 47 stay canceled until explicit
reauthorization; do not repeat physical construction.

- **B0 — Re-verify preservation.** Recompute local carrier hashes/sizes vs receipts, pin ZIP
  hash, source hash if present, exact Drive archive identities; record evidence.
- **B1 — Permission intake.** Obtain current source/retention/selection/investigative/result-use
  decisions, including explicit disposition of 47 canceled reopens; historical construction is
  not current permission. Stop if missing.
- **B2 — Resource/path.** Verify free space vs large historical sidecar sets + reserve; use qualified
  read-only Drive path or authorized local copy; never disable 8 GiB guard/delete material;
  verify sidecar/pin hashes before use.
- **B3 — Andorra read-only reopen.** Exact R13 functions; verify release/replay/pin identity and
  unchanged mtimes; stop on mismatch; no regeneration.
- **B4 — Extend only authorized completed countries.** Verify per-country completed status/
  permission; never resume canceled reopens; record each.
- **B5 — Qualified WVS7 investigation.** Same R13 issue/investigate/persist/oracle discipline;
  if original source unavailable for independent oracle, record gap, do not substitute
  self-generated reference.

### Workstream C — SOROK actual continuing consumption

Current state: actual SOROK checkout commit `460f61c7...`; author-test evidence exists
(C174/C175/C189, C110/C102, C127, B46/preff C6); B08 has 13 passed/1 failed on stale test-local
Catalog stub. Not yet actual continuing SOROK operation.

- **C0 — Refresh exact checkout/tests.** First satisfy E2; rerun exact tests; record logs/
  hashes; never modify owner checkout.
- **C1 — Fix B08 fixture properly.** Route to SOROK/CEI-A owner; provide real catalog contract;
  never weaken `selected_world_read_guard`; rerun B08 and real SelectedWorldCatalog tests;
  record before/after and keep 13/1 visible until fixed.
- **C2 — Map actual retained native products.** Use downstream typed-input map: real retained
  S04/Study/C102/C110/C127/C174/C175/C189 inputs, actual `EmpiricalQuerySpec` query_ref basis,
  source-qualified Reading meanings/ancestry/edition/positions. No aggregate Q103 substitute
  basis; no new consumer/fabricated fixtures.
- **C3 — Material-world inputs.** Identify exact independently grounded institutional/material/
  historical cases/rules from authorized sources; missing = stop/report; never derive objective
  relations from survey distributions alone.
- **C4 — Actual continuing seam.** Use real `um_sorok_organism` runtime owners + actual products/
  inputs; record outputs/silences; no substitute SOROK consumer.
- **C5 — Destination progression.** F1–F8/N9/N10/SEAM advancement only within current agenda
  authority; coordinate with CEI-A; no self-issued authority or independent acceptance claims.

### Workstream D — Engineering, evidence and status hygiene

- **D1 — Code hygiene.** Only isolated branch/implementation; fixture tests with no private
  data; exact full-SHA commits; push; notify CEI-A; never touch CEI-A/SOROK branches/worktrees.
- **D2 — Consistency audit.** After every stage run read-only audit over receipts: paths,
  hashes, country/workload/recipe bindings, closure/reopen/S04 chain, oracle match, no missing/
  partial artifacts, no stale blocker presented as current.
- **D3 — Status banking.** Update `production_status.json` + latest status doc; reference this
  agenda and hash; include evidence levels, artifact hashes, holds, superseded markers.
- **D4 — Push boundary check.** Before push inspect diff for counts/values/source derivatives/
  durable roots; verify private modes 0600/0700; record push hash/commit.

## 6. Hard stop triggers

- No current operative qualification/owner decision for exact operation/country/field.
- Host/owner currentness, retention, disk reserve, no-overwrite or safety gate refuses.
- Missing/hash-mismatched pinned input or unexpected field/path/identity.
- New test failure, timeout/partial output, truncated/ambiguous tool log, or oracle mismatch.
- Conflict between status docs/currentness files/interpretations; revocation discovered.
- Missing prerequisite checkout/venv/source/sidecar for a downstream test.
- Request to publish private counts/values or mutate protected/pinned material.
- Temptation to substitute inference, another host/country/recipe, old tranche, author
  candidate, fixture, or self-review for the missing required item.

On stop: append exact blocker + unblock owner/artifact to status, keep task held, and only do
independently safe work explicitly in scope.

## 7. Definition of done

No task is done unless at required evidence level with receipt linked in status. Workstream
completion requires all required tasks at required level, no hidden failure/skip/omission,
all holds explicit, private boundary intact, exact commits pushed/notified, and consistent
current status. A later revision may supersede this agenda only via a new versioned banked
file with recorded hashes and supersession note; no silent edits.
