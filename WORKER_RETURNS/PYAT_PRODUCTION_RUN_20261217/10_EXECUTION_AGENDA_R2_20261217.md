# PYAT production execution agenda R2 — 2026-12-17

**Binding working agenda for all remaining commissioned work.** This document does not mint
authority, qualification, permission or result-use rights. It binds the worker's procedure only.
It was written because procedural intent alone is not a technical guarantee: every rule below
must be backed by a checkable artifact, exit status or independent comparison.

## 0. Resumption rule

On every resumption, before acting:

1. Read this file in full and verify its SHA-256 against `production_status.json`.
2. Read the latest `production_status.json` and the highest-numbered status document; treat an
   older document as historical only when a newer one explicitly supersedes it.
3. Refresh git/worktree identities, PR #1451 and the relevant #1002/#1097 channels.
4. Inspect existing partial outputs or unverified receipts before starting anything new.
5. If any required authority, qualification, owner currentness or pinned input is missing or
   stale, record the exact blocker and stop that workstream. Do not substitute an inference,
   an old authorization, an author candidate, or a neighboring host/country/recipe.

Current baseline at authoring: SRC04 Q103 recorded-response unary and substantive-subset
workloads are persisted, cold-reopened, S04-consumed and oracle-matched for all seven
authorized countries (country 8 earlier; countries 1,2,3,4,6,7 in the continuation). All
counts and respondent-derived details remain private. The branch is
`agent/pyat-production-report-20261217-r1`; latest recorded implementation commit is
`5d2da51756`. The owner host repair was applied and pinned inputs verified, but that repair
authorizes only the existing scope. Nothing below widens it.

## 1. Model self-audit used to design these controls

Strengths to use: fast code/contract tracing, broad pattern recognition, exact hash and
receipt bookkeeping, test construction, discrepancy spotting and careful summarization.

Risks that must be countered structurally:

| Risk | How it could corrupt work | Required countermeasure |
|---|---|---|
| Completion/agreement bias | Calling code or a summary "done" without actual native execution, persistence and consumer evidence | Evidence ladder §2; completion only at required level with artifact hashes |
| Confabulation / pattern completion | Filling missing semantic fields, paths or identities from plausibility | Missing pinned input or semantic field is a hard STOP; no guessed field/path/value |
| Authority conflation | Treating a request, author candidate, old tranche or own plan as qualification/current permission | Separate authority object required for every stage; mechanical translation expressly not scientific qualification |
| Circular verification | Oracle or summary merely repeats the production adapter's assumptions | Independent original-source oracle via a distinct path; exact comparison of every cell/denominator |
| Convenience mutation | Editing a pinned provider, owner input, retained release or safety check to make a gate pass | Read-only pinned estate; explicit owner/principal repair artifact and recorded hash only |
| Over-parallelism / timeout | Killed jobs leave partial records or stale receipts (observed in this run: partial country-7 issue dirs) | Bounded concurrency (max 2–3 heavy jobs); per-job timeout; inspect exit code and artifacts; cleanup only one's own partials |
| Metadata shortcut | Leaving a field pointing to a nonexistent file or reusing an old result-use binding | Every metadata field must be true or absent; fresh binding per country/root/recipe |
| Stale-state / context drift | Acting on an old handoff, PR snapshot, status doc or chat summary after compaction | Resumption rule §0; recompute hashes/identities from current files, never from memory |
| Scope overgeneralization | Copying Q103's recorded-response plan to other fields, discovery, q612 or q217 | Qualification gate per operation; held-scope audit; no inferred or canonical mapping |
| Private-data leakage | Counts, respondent values, private paths or restricted derivatives reaching GitHub/Drive | Private modes 0600/0700; diff/report scan; public artifacts contain hashes/status only |
| False rigor | Many checks on irrelevant mechanics while missing semantic/statistical correctness | Mandatory semantic red-team checklist §4; exact source/denominator/missingness comparisons |
| Communication inflation | "Verified/completed" without naming the verification or omitting remaining holds | Fixed vocabulary and evidence levels; every claim linked to a receipt; holds always explicit |

A standing limitation: the same model cannot be its own independent scientific reviewer or
issuer. Self-verification is labelled as self-verification; source/science qualification must
come from the competent current owner.

## 2. Evidence acceptance ladder

A task may only be described at the highest level it actually reached:

- **L0 — PLAN_ONLY**: a request, design or assertion; no execution claim.
- **L1 — CODE_AND_FIXTURES**: implementation plus fixture-only tests pass; no claim about
  native empirical behavior.
- **L2 — REAL_EXECUTION_RECEIPT**: actual machine path executed, exit success, exact input
  and output identities logged.
- **L3 — DURABLE_PERSISTENCE**: S2-F/closure published to a fresh authorized root.
- **L4 — COLD_REOPEN_AND_REAL_CONSUMER**: closure reopened without source and consumed by
  the actual downstream consumer with a fresh current result-use record.
- **L5 — INDEPENDENT_ORACLE_MATCH**: distinct-path source oracle computed and every cell,
  denominator, missingness and applicable sub-total matched exactly.
- **L6 — OPERATIVE_QUALIFICATION/OWNER_ACCEPTANCE**: competent owner qualification or
  decision explicitly covers the operation; this is not self-granted.

Different tasks require different levels: cross-field scientific products require L6 before
start and L5 before acceptance; WVS7 reopens require L2/L4-level receipts plus current
permissions; SOROK continuing activity requires actual retained products plus independently
grounded inputs, not merely fixture tests.

## 3. Standing controls (apply to every task)

- **SC-01 Reconstruction from files.** On resumption reconstruct state from current files and
  receipts first; chat memory is not evidence.
- **SC-02 Authority matrix.** Name the exact governing record before each stage: principal
  decision, qualification, source/retention permission, owner currentness, result-use record.
  If absent/stale, stop that stage.
- **SC-03 Mechanical ≠ qualification.** An issuance translation may be performed only within
  existing principal authority and never upgrades a recipe/mapping into scientific validity.
- **SC-04 Pinned/read-only estate.** Never alter retained release bytes, preparation pins,
  source files, owner inputs or provider files except by applying a recorded owner/principal
  repair artifact whose affected hashes are then verified.
- **SC-05 Fresh identity and no overwrite.** Use a new directory/root/recipe binding for every
  new country or workload. Check existence first; never overwrite existing private receipts.
- **SC-06 Fail-closed stop.** On any missing file, hash mismatch, gate refusal, unexpected
  state, failing new test or ambiguity: stop, preserve the exact log, state the unblock
  condition, and do not route around it.
- **SC-07 Independent oracle.** The oracle uses a separate path (for SRC04: direct
  `pyreadstat` read of original SAV by exact physical country; no preparation sidecar and
  no production adapter). Compare exact integer values; any mismatch blocks persistence and
  rollout.
- **SC-08 Fresh result-use.** Each new root/recipe receives its own exact
  `PYAT_ORIGINAL_COUNTRY_RESULT_USE@1` record; never copy or reuse another root/recipe's
  record. Local retain/serve only; export DENY and source-access DENY remain explicit.
- **SC-09 Operational bounds.** No hostname/provider/safety spoofing; no disk-guard disabling
  or deletion of retained/project material; max 2–3 heavy native jobs; explicit timeout and
  exit-code capture; no assumed success for timed-out or background jobs.
- **SC-10 Partial-output discipline.** Before retrying, identify partial outputs created by
  the interrupted job; remove only those verified incomplete own outputs after claiming no
  completed receipt exists; never delete pre-existing material.
- **SC-11 Private/public boundary.** Anything with restricted counts, respondent values,
  source derivatives or durable roots stays in the private estate. Before any commit/push,
  inspect the diff for private values; GitHub reports contain only non-sensitive status,
  identities, hashes and scope.
- **SC-12 Truthful ledger.** Update `production_status.json` after every stage with artifact
  path/size/hash, command/exit, evidence level and remaining blockers. Mark older status
  docs superseded; do not leave stale blocker text as current.
- **SC-13 Coordination without encroachment.** Shareable code changes go to the isolated
  production branch, are fixture-tested, committed with full SHA, pushed, and reported to
  CEI-A. Do not modify CEI-A/SOROK owner branches or checkouts.
- **SC-14 Adversarial red-team pass.** Before any positive claim, perform the checklist in
  §4 and record which checks were run. Verification is a separate pass from production.
- **SC-15 No self-qualification.** Never call an operation qualified, canonical or scientifically
  approved on the basis of own reasoning, a request, an author candidate or a historical
  document not current for the exact scope.
- **SC-16 Recusal on ambiguity.** If scope/meaning/identity is unclear, stop and request the
  exact missing item rather than choosing a plausible interpretation.

## 4. Mandatory red-team checklist before any completion claim

1. Is this result produced by the actual approved machine path, or only asserted/derived in a
   helper/summary?
2. Did I re-read the current authority/qualification files and verify their hashes, or rely on
   chat memory/stale status?
3. Did the oracle use a genuinely distinct path and exact definitions, not the production
   adapter, sidecar or fixture?
4. Did I match denominator, per-cell counts, zero cells, missingness (system vs physical vs
   absent event), multiplicity/occurrence and routing state exactly?
5. For conditional/joint work: did I preserve respondent alignment, exact conditioning
   direction, joint ordering and whether the operation is conditional vs subset vs marginal?
6. Did I preserve `ROUTING_UNKNOWN` as not established eligibility, and avoid weights or
   population inference unless explicitly qualified?
7. Is every new result bound to a fresh root/recipe/result-use record, with no reuse from
   another country or earlier workload?
8. Did any pinned/retained file change, or did a gate get bypassed/rationalized?
9. Are all failures, refusals, skipped tests, stale fixtures and blockers visible in the
   report rather than hidden by a pass count?
10. Did any private count/value/path enter a GitHub diff/report?
11. Did I run negative tests for the gate that should refuse (missing qualification, wrong
    country, stale input, unauthorized code, mismatch)?
12. Is every word of the claim within exact scope and evidence level?

## 5. Remaining task agenda

### Workstream A — SRC04 qualified cross-field empirical work

Entry gate: current operative FIELD-AUTHORITY/HARMONIZER qualification for exact operations
and fields. The existing request covers candidate axes including `q101×q103`,
`q703×q704`, `q2474×q5071×q5072×q5073`, `q2133×q2474×q611` and bounded discovery over
`q704,q703,q103,q101,q102`; `q612` and `q217` remain held. None is authorized merely by the
request or by author candidates. Old tranche `ff7dbaab...` / archive `bf90c143...` stays
invalid for current input.

- **A0 — Intake/currentness check.** Refresh PR #1451, record any claimed qualification with
  owner, date, path, SHA-256 and explicit scope. Reject anything not operative/current for the
  exact release, projection, country, fields and operation. **Stop if absent.**
- **A1 — Qualification audit.** Verify explicit semantics for every axis: source question
  ref, allowed raw codes, state mapping, canonical mapping authorization, topology/multiplicity,
  denominator unit, physical/system/absent missing handling, routing/asked-eligibility policy,
  risk set, weights/population statement, exact joint and both conditional directions,
  ordering, and permitted grammar/discovery scope. Any missing element is a stop.
- **A2 — Frozen plan.** Compile a versioned plan with exact refs and semantic hash; add
  fixture tests for plan stability and refusal of unqualified mappings, disallowed codes,
  unknown country, missing field and missing risk/grammar policy. Record qualification SHA.
  Do not include held fields. Red-team: no inference of source meaning, no unknown-routing
  eligibility, no marginal-to-joint fabrication.
- **A3 — Issuance request.** Use the current R5/R13 issuance-request machinery to build an
  exact request for each qualified operation/field set; fail on any missing native field.
  Label request-only; do not execute from it.
- **A4 — Mechanical issuance.** When a current owner decision/issuance support exists, create
  fresh `NativeWorkload`, `IssuedWorkloadRecord`, permission refs and
  `PYAT_COUNTRY_EXISTING_ISSUED_ENVELOPE@1` packets per country/operation. Verify country,
  release, projection, plan hash, decision ref and currentness. No record reuse/overwrite.
- **A5 — Adapter/query implementation.** Implement the qualified predicate/query/grain or
  read-time transform through the native owner seam/adapters only; preserve retained releases.
  Verify same-respondent binding, exact conditional direction/joint order, response states,
  denominator and translation. Run refusal tests before the positive path.
- **A6 — Country-8 pilot and oracle.** Execute through `CountryWorkloadSession → U43 → I03`;
  capture exact receipt. Compute independent original-SAV oracle for every exact cell and
  denominator; compare exact; any mismatch freezes the operation. Red-team every 0/blank cell
  and missingness distinction.
- **A7 — Persist/reopen/consume pilot.** Publish via the real R5 original-country path, cold
  reopen without source, execute the real S04 first consumer with a fresh result-use record.
  Verify evidence level L4 and L5 before continuing.
- **A8 — Rollout.** After pilot passes, repeat per authorized country with bounded concurrency,
  fresh identities/result-use records, every country oracle-matched; one failure halts all.
- **A9 — Wider/discovery/q612/q217.** Require separate explicit qualification; keep `q612`
  and `q217` absent from active descriptors/plans/catalogs; audit before every run. Never
  bundle wider scope into the pilot.

### Workstream B — SRC35 / WVS7 continuation

Current preserved state: 66 local carriers verified, 66 pins; historical Drive estate has 19
completed reopen receipts and 47 user-canceled reopens. The 47 stay canceled until explicit
reauthorization. No physical construction repeat.

- **B0 — Re-verify preservation.** Recompute local carrier hashes/sizes against receipts,
  pin ZIP hash, source hash where present, and exact Drive archive identities; record no
  changes. Do not read private source values for public reports.
- **B1 — Permission intake.** Obtain current source/retention/selection/investigative/
  result-use decisions from competent owners, including explicit disposition of the 47
  canceled reopens. Historical construction decisions are not current scientific permission.
  Stop if missing.
- **B2 — Resource/path decision.** Verify disk free space against large historical sidecar sets plus
  safety reserve; use a qualified read-only Drive path or authorized local materialization.
  Never disable the 8 GiB guard or delete retained material. Confirm exact sidecar/pin hashes
  before use.
- **B3 — First Andorra read-only reopen.** Use exact R13 functions on the completed Andorra
  preparation; verify release/replay/pin identity and unchanged retained mtimes. No sidecar
  regeneration; stop on any mismatch.
- **B4 — Extend only authorized completed countries.** Reopen only countries whose current
  status is completed and permission is explicit; never resume canceled reopens; record each.
- **B5 — Qualified WVS7 investigation.** Once permissions and qualified recipe exist, use
  the same R13 issue/investigate/persist/oracle path as SRC04, with fresh identity/result-use
  bindings; if original source is unavailable for an independent oracle, record that gap
  rather than substituting a self-generated reference.

### Workstream C — SOROK actual continuing consumption

Current state: actual SOROK checkout at commit `460f61c7...`; author-test evidence exists
(C174/C175/C189, C110/C102, C127, B46/preff C6); B08 has 13 passed/1 failed on a stale
test-local Catalog stub. This is not yet an actual continuing SOROK organism run.

- **C0 — Restore/refresh exact SOROK state.** Verify checkout/commit or fetch it if absent;
  rerun exact evidence tests; record logs/hashes. Do not modify owner checkout.
- **C1 — Resolve B08 fixture defect properly.** Route to SOROK/CEI-A owner; fix fixture to
  provide the real catalog contract, never weaken `selected_world_read_guard`. Rerun both
  B08 and real SelectedWorldCatalog tests. Record before/after.
- **C2 — Map actual retained native products.** Use the existing downstream typed-input map:
  retained S04/Study/C102/C110/C127/C174/C175/C189 inputs, actual `EmpiricalQuerySpec`
  query_ref basis, source-qualified Reading meanings/ancestry/edition/positions. No aggregate
  recorded result as substitute basis; no new consumer/fabricated fixtures.
- **C3 — Obtain independently grounded material-world/historical inputs.** Identify exact
  required institutional/material/historical cases/rules; only authorized sources; stop and
  report missing inputs; never derive objective relations from survey distributions alone.
- **C4 — Execute actual continuing seam.** Use real `um_sorok_organism` runtime owners and
  actual retained products + inputs; record outputs and silences; no substitute SOROK.
- **C5 — Progress destination only within scope.** F1–F8/N9/N10/SEAM advancement requires
  current agenda authority and actual upstream artifacts; coordinate with CEI-A; do not
  self-issue or claim independent acceptance.

### Workstream D — Cross-cutting engineering, evidence and status

- **D1 — Code hygiene.** Modify only isolated production branch/implementation; fixture tests
  with no private data; commit exact full SHAs; push; notify CEI-A. Never alter CEI-A/SOROK
  worktrees or protected branches.
- **D2 — Consistency audit.** After every stage run a read-only check across receipts:
  paths, hashes, country/workload/recipe binding, closure/reopen/S04 chain, oracle match,
  no missing/partial artifacts, no stale blocker presented as current.
- **D3 — Status banking.** Update `production_status.json` and latest status doc with
  artifacts, evidence levels, remaining holds and superseded markers. Reference this agenda
  and its hash. Keep worktree clean after push.
- **D4 — Pre-change/private-boundary check.** Before any push, inspect diff for counts,
  respondent values, private source derivatives or durable roots; verify private permissions.

## 6. Hard stop triggers (never work around)

- No current operative qualification or owner decision for the exact operation/country/field.
- Host/owner provider, retention currentness, disk reserve, no-overwrite or safety gate refuses.
- Missing or hash-mismatched pinned input; unexpected file/field/identity.
- New test failure, child-process timeout/partial output, or failed oracle comparison.
- Conflicts between status docs or between current and historical interpretations.
- Any request to publish private counts/values or to mutate protected/pinned material.
- Any temptation to substitute an inference, another host/country/recipe, an old tranche, an
  author candidate, a fixture, or own self-review for the missing required item.

When stopped, append the exact blocker and unblock owner/artifact to status, keep the relevant
task held, and perform only genuinely independent safe work explicitly covered by scope.

## 7. Completion definition

No task is done unless it is at the required evidence level and its receipt is linked in
status. Workstream completion requires all required tasks at their required level, no hidden
failures, all holds explicit, private boundary intact, exact commits pushed/notified, and a
consistent current status document.
