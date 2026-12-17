# CEI A94 / LOCAL-ENGINEERING-02 — native PYAT convergence (detached scratch until owner authorization)

**Terminal verdict: OPERATING_SCOPED.** The A94 custody/lexical defects are repaired with
red/green adverse replay, and a full-native-checkout scratch union graft builds, installs,
verifies, and executes both detached/candidate courts and native incumbent consumers. Native
receiving, replacement approval, metadata name/version/entrypoints, package-data incorporation
and binding-pin reconciliation remain an explicit incumbent G4 owner decision at #1446. No
native ref write, protected merge, original-source/actor/world/issuer issuance, paid call or
independent review is claimed.

## Custody

- Common live successor: `c35230e8b6c54d35c32c9bc525bd52a9a087c074`; starting candidate code
  `983c283f3a2f37ff8a35ba208463c2b97f53366f`; external evidence `d80aa1f3f741281e2267d71199de4b48b31ac33a`.
- Native base / live #1446 head observed: `f66d102ff09d76b6a125307e775669222b363b1a`
  (unchanged during work); observed protected: `a75b49ea80fbcd4c50654b982efce18009090687`.
- Lane: `agent/pyat-cei-local-engineering-02-20261216-r1`; draft PR https://github.com/maidiu/rawlsing/pull/1529
  to common only. A94 code commit `54e4965c5`; package `0.0.93`; manifest blob
  `66977d01bff58aa0df929356b29037c0530b66ab`; 438 pinned candidate files.
- No native refs/commits, protected refs, original-source, actor/world or issuer promotion.

## Increment 1 — A94 custody and lexical alignment repairs

1. **C102 forged-prior replay — red then green.**
   `C102_COHORT_DISTRIBUTION._same_inquiry` compared current `selected`/`probability` to None
   but omitted expected. Red: admitted forged prior with `selected` only, `probability` only
   and both bypassed replay and invoked the forbidden issuer (AssertionError evidence).
   Repair requires both current and expected `selected`/`probability` to be None. Green:
   forged each/both refuse with `changed cohort distribution inquiry` before any issuer call;
   valid before/after and retained no-job tests preserved. Added partial-failure and
   issuer-mutation custody tests for C102 and C80; both refuse changed custody without
   claiming external issuance rollback (C102 owner calls==1, meanings mutation retained;
   partial issuer exception leaves calls/panels/products unchanged). `C80` existing D45
   mutation/forged/retained behavior preserved.
2. **Pandas lexical alignment — red then green.**
   Red: a shifted parser row control was silently accepted and only linkage columns were
   overwritten. Repair in `native_priority_readers._read_native_csv` adds an independent
   no-NA lexical pandas parse of every raw record and requires cell-for-cell equality with
   strict `csv.reader` rows before any key conversion; misaligned rows are refused, never
   overwritten. Adversarial court `test_A94_LEXICAL_ALIGNMENT_ADVERSARIES.py` covers
   ragged/shifted rows, multiline quoted blanks, literal NA, whitespace tokens, huge exact
   integer, BOM, CRLF, duplicate header, NUL and misaligned parser rows. C65 captured-path
   byte protection is retained with its call-count invariant generalized for the
   independent lexical read (both reads use the same verified captured operand).
3. Targeted red/green and regression: red logs retained (`red_c102_forged_prior.log` shows
   forged selected/probability reaching forbidden issuer; `red_pandas_misaligned_parser.log`
   shows shifted parser DID NOT RAISE), green 19 passed across A94 lexical, C102 retained/C102,
   C65/C66/A62/D27/D45. C83 owner-excerpt unavailable skip retained, not fabricated.

## Increment 2 — full native checkout, union inventory and scratch convergence

- Extracted **complete** native tree `f66d102` (9,736 files, 557 MB) to scratch
  `/private/tmp/native_full_le02` (not just rawlsing_next archive). A93 overlay witness:
  437/437 `expected_native` match, 437/437 after match A93 manifest, 0 missing/unexpected;
  constructed prospective tree via temporary Git index = `5e39a704d95dda36e3c5ca07ed405516f0b208dc`
  exactly. Native remote head unchanged, so no changed native successor conflict on rows.
- Scratch union graft (full native + current A94 candidate overlay, scratch only, no native
  ref/commit): 362 add / 30 replace / 46 identical; 10,098 union files; **568 shipped Python
  files = 257 detached exact + 311 preserved native extras**, plus **27 preserved native
  package-data files** (26 JSON + 1 TXT), and full-root non-package surfaces: 168 candidate
  root test/fixture py files, 8 native root `tests/` py, 1 `tools/` py; no native files
  deleted. Exact lock/inventory: `union_source_lock.json`, `union_inventory.json`.
- Baseline union wheel (candidate pyproject only): 568 Python + 0 package data + 4 dist-info;
  every extra native module imports (112/112 representative top-level extra modules), but
  native consumer `load_governing_profile()` fails FileNotFoundError because package data
  are absent. This is an actual metadata reconciliation gap, not a hidden pass.
- Scratch reconciled metadata proposal adds `[tool.setuptools.package-data]` for
  `rawlsing_next` (`fiabc_succession_*.json`, `runtime/ee_p2x/*.json`, `tests/*.proof.json`,
  `tests/fixtures/*.json`, `tests/historical/*.txt`). Reconciled wheel:
  `sha256 46b93f798bc24829f9f3920aeb8c3c21f1fccd8e436bed72c4c343f89cff732d`;
  568 Python + 27 package data + 4 dist-info = 599 entries. Exact baseline/proposed pyproject
  hashes and G4 owner decisions in `native_package_reconciliation.json`.
- Separate union verifier `union_verify.py` (does not modify/weaken detached
  `verify_distribution`): verifies exact wheel RECORD 599 entries, every shipped Python and
  package-data blob against union source lock, source/install byte equality, exact installed
  payload inventory (allowing only installer-generated dist-info/bytecode for expected
  modules), and negative self-tests. Result: positive installed 568 Python + 27 data verified;
  wheel positive 599 entries; missing file, missing record, extra record and changed blob all
  refused; restored positive PASS. Evidence `union_verify_positive_selftest.log`.
- Witnessed execution (distinguish scopes):
  - full union **source** core courts (A94/A91/C102/C101R/C100/C99/C94/physical/retained):
    **58 passed** in 96.14s;
  - full union source native consumers: succession preflight/lifecycle/gt12 **72 passed,
    30 subtests** in 7.58s; full root `tests/` **116 passed, 31 subtests** in 3.59s; second
    native batch **39 passed, 1 failed** (pre-existing native binding pin mismatch, below);
  - installed reconciled union wheel **neutral candidate courts 132 passed**, rc 0, 145.32s,
    production modules verified from union site-packages and no neutral source-shadow imports;
  - installed native preflight **9 passed, 28 subtests** in 7.29s; installed lifecycle
    **13 passed, 2 subtests**; installed consumer script profile/e03(58 rows)/lifecycle;
  - all **112/112** non-test extra native modules import from installed union wheel.
- **Native compatibility conflict recorded (pre-existing at f66d102):**
  `rawlsing_next/tests/test_fiabc_w3_i04_runtime_packaging_rebind.py::...test_lits_authority_overlay_v2_pins_integrated_normalized_sourcebacked_scope`
  fails identically on pristine native base and union because 8 of 18
  `source_free_successor_components` pins in `03_LITS_RUNTIME_AUTHORITY_OVERLAY_BINDING.json`
  differ from native base/union bytes (6 are A93-replaced files; 2 are preserved native files
  already drifted from the binding). Exact old/new blobs in `native_binding_pin_conflicts.json`.
  No native file was changed to conceal it; G4 owner must reconcile binding pins or reject
  replacements. No other failure observed in 116 root tests + 111 native consumer tests.

## Holds / first consumer

- **G4 owner decision #1446**: receive or reject 30 replacement rows and 362 additions; accept
  explicit union metadata/package-data reconciliation (name/version/description/extras and
  no-console-entrypoint policy remain owner choices); resolve the 8 pre-existing binding pin
  conflicts and 27 package-data files; preserve 311 incumbent Python modules and 438 native
  outside overlay files. No native write by this contributor.
- Production native metadata currently does not exist on #1446 base; candidate pyproject is
  a proposed wrapper. Root `tests/` and `tools/` and `WORKER_RETURNS` remain source checkout
  surfaces, not wheel payload; `rawlsing_next/tests` 199 extra test files + support fixtures
  ship as Python/package data when reconciled.
- C83 authentic `_owner` excerpt skip remains exact, no fabricated fixture.
- No FORGE/FF unpause, C11 change, original-source/actor/world issuance, paid call, protected
  merge, independent review or mirror claim. First consumer: CEI-A common receiving #1527
  and G4 owner #1446; PR #1529.
