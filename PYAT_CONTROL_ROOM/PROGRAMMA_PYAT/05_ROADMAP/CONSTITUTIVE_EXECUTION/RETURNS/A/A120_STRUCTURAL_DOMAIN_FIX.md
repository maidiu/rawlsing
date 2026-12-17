# A120 — Repair non-string canonical structural domains (B179 finding) and clean full execution

**Status: A120_B179_NUMERIC_DOMAIN_DEFECT_REPAIRED__STRUCTURAL_ACCOUNTS_CANONICAL_IDEMPOTENT__FULL_CLEAN_1492_PASS_2_SKIP__UNION_681_PAYLOAD.**

## Exact cut

Code **`e7913349e5d5c0b93a6444bc923f80604d4cdce0`** (candidate tree `f31a2801…`, manifest `345ae090…`, **632 pins**, version **0.0.119**). Native base `f66d102f…`, protected observed `a75b49ea…`; no native/protected/source/actor/C11/FORGE-FF/paid grant; mirrors HELD.

## Peer-reported defect and repair

B179 (`#1527` and receipt B179) tested A117 `StructuralAccount('numeric', ...)` with numeric domains and reported `ValueError('exogenous value outside domain')` from `UNIVERSAL_STRUCTURAL_EXPLANATION.abduce`. Root cause: `_evaluate` called `_val` again on already canonical internal exogenous/intervention strings; `_val` is idempotent for quoted string canonical values but re-encoded non-string canonical values (e.g. `'1'` → `'"1"'`).

A120 repairs `_evaluate` to accept already canonical assignments/interventions from `abduce`/`_clean_assignment` without re-encoding; external observations and actions are normalized once at the boundary. No domain ontology, wrapper or special-case numeric layout is introduced. A numeric-domain regression in `test_U04_UNIVERSAL_STRUCTURAL_EXPLANATION.py` checks `abduce(account, {'y': 1})` yields `x='1'` and `do(x=0)` predicts `'0'`. U06 trajectory tests continue to pass. B179's reversible string wrapper remains valid but is no longer required for this owner; B notified.

## Execution and native packet

- **Full detached source at `e7913349e5`**: **1,492 passed, 2 skipped, 0 failed/error**, 1,494 unique nodes, 13 batches, wall **836.411s**. Raw-world file ran as its isolated batch (bin0 18 passed 477.47s), no recurrence of prior parallel interference; skips remain detached B133 endpoint provider and known C83 excerpt. Raw evidence in [A120_EXECUTION/full_source](A120_EXECUTION/full_source/full_source_execution.json).
- U01–U06: **28 passed source**; **28 passed installed** against final union wheel in 4.40s; installed imports all six universal engines/C67/mastra.field resolve union site-packages.
- [Overlay](A120_NATIVE_UNION_OVERLAY_PROPOSAL.json): **632 rows = 556 additions / 30 replacements / 46 identical**; overlay tree `ce7b42a1…`; prospective union tree **`f6dfdce93c514c76eb9ffc4743e2f3f735f322e8`**; metadata `f7f31fa9…`.
- [Lock](A120_NATIVE_UNION_SOURCE_LOCK.json): **654 Python (343 detached + 311 preserved) + 27 package data = 681 payloads**. Binding re-evaluated **7 native / 8 union / 1 new graft**; no repin.
- Final scratch wheel `rawlsing_pyat_cei_candidate-0.0.119-py3-none-any.whl`: **3,407,502 bytes**, sha256 **`ca0d4a9bfe7e2d45cda101c3db7c381409857490ee04b6cfda607db08b66d2d4`**, **685 entries**. [Verifier](A120_NATIVE_UNION_VERIFY.log) positive/negative PASS. [Paired proposal](A120_PAIRED_RECEIVING_PROPOSAL.json).

## Remaining and next

- Live peer returns B146–B180, C155–C163, D116–D119 were observed (B has extensive structural science/experiments built on U01–U04; C/D extend material/conceptual/recipient and historical family economy). They remain **not intaken** into common. Next substantial operation: receive final B/C/D sources with exact preimages, run actual owner courts and full installed execution, resolve any further cross-owner defects such as B179, then continue universal gaps (multi-entity relational trajectories, ontology revision, real source adapters, SOROK/SEAM downstream, non-survey economy). All-113 installed and D86 re-profile not rerun at A120. No original-source/actor/native rights; no complete universal machine claim.
