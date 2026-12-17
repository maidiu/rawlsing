# A124 — Production connections: SOROK binding, B08 repair, R13/R5 operator, original publication and native→MASTRA

**Status: A124_PRODUCTION_CONNECTIONS__SOROK_C174_C175_C189_3_PASS__B08_REPAIRED__R13_R5_OPERATOR_AND_PLAN_SEAM__ORIGINAL_PUBLICATION_REOPEN_STUDY__FULL_1795_PASS_2_SKIP__ALL_238_INSTALLED_856_PASS.**

## Exact cut

Code **`06fae4c46a6bff27429b016ea7f8211417ce981c`** (candidate tree `9db3608009aae742f2d39ee228e56cd3ab3c785f`, manifest `53f584e42cc5ec5aa2c4f7a7fcafb570640b1b4d`, **809 pins**, version **0.0.123**, **238 installed court registrations**). Native base `f66d102f…`, protected observed `a75b49ea…`. No native/protected/source/actor/paid/C11/FORGE-FF grant; mirrors HELD. Private production counts/values/durable bytes were not copied into common.

## A. SOROK dependency resolved

- Added `SOROK_OWNER_DEPENDENCY.py`: exact tested commit `460f61c7013341f69d5a9e834fc3ed7d2cf3528a`, branch `agent/soracle-m2-fare-succession-20261215-r1`, default owner checkout `~/Desktop/Rawlsing/m2_wt_20261215/SEAM/ORACLE/UM_SOROK_ORGANISM_R3`, env override `PYAT_SOROK_OWNER_ROOT`, fail-closed on missing/wrong-commit owner, package import record.
- `conftest.py` bootstraps the owner path before collection; source and neutral installed tests resolve the same pinned external package; no replacement engine or package fork.
- Reproduced with actual SOROK package: **C174/C175/C189 3 passed in 10.62s** (C175/C189 no longer skip). `test_SOROK_OWNER_DEPENDENCY.py` verifies commit identity and runtime imports; dependency_validation recorded in operator `dependencies`.

## B. B08 repaired

- `B08_ECONOMY_COURT.py::test_retained_fresh_joint_reaches_actual_c6_entrances` replaced its stale local `Catalog`/`SimpleNamespace` stub with the real `SelectedWorldCatalog` and selected `SelectedSnapshot` contract (same pattern as `test_B46_live_world_prefix.py` and preff C6 seam tests). The production `selected_world_read_guard` was **not** weakened.
- Reproduced neighbors: B08 full + B46 + preff C6 + C174/C175/C189: **31 passed in 27.48s**. C110 + actual retained compound + C127 actual carried recipient: **5 passed in 967.22s**.

## C. Original-country durable publication, reopen, S04/I05, and operator entrypoint

- Received production worker implementation commit `7b061db3d433c1aa35805613094143b3d9cf5f21` and continuation commits `06f1fe0c2830770ffcb2fd741d1f5d209878c26d` / `316bdfa8bfe0e828c7b96ed2c801eb22edd327a6`. Ported the read-time recorded-response plan seam into `PYAT_RECORDED_RESPONSE_PLAN.py` (plan/query/predicate builders, exact raw wrapper/topology handling, read-time index injection, `plan_from_workload`) and `PYAT_R13_COUNTRY_ADAPTER.py` (plan injection into the actual `CountryWorkloadSession` path). `test_RECORDED_RESPONSE_PLAN.py`: **6 passed in 0.65s**.
- Added `PYAT_PRODUCTION_OPERATOR.py` as the single typed/CLI entrypoint: `dependencies`, `r13-issuance-request`, `r13-investigate`, `r13-forge`; typed APIs `open_qualified_estate`, `issue_scientific_workload_request`, `execute_scientific_workload`, `retain_original_empirical_product`, `reopen_retained_empirical_product`, `recruit_scientific_machinery`, `serve_intelligence`, `dependency_status`. It composes incumbent owners and never mints authority.
- Added `PYAT_COUNTRY_ISSUED_PACKET.py` and `PYAT_FORGE_TRANCHE.py` from the R5 lineage `eac0b1a123a0a197c4ba7be6f12b32210f6bc412` compatible layer, with candidate `publish_executed_original_country`.
- Reproduced the R13 country-8 request-only dossier through the operator: **12 fields bound, 7 recipes, 0 missing native fields, authority_issued=false, query_executed=false**. No-packet invocation refuses exactly `HOLD_EXACT_INDEPENDENT_ISSUED_PACKET_AND_CURRENT_DECISION_REQUIRED`.
- Extended original-scope cold reopening and question routing: `open_country_product` now accepts explicit `original_delivery_current` + `recipe_binding` using `_OriginalCountryDeliveryScope`/`LOCAL_RESULT_SERVE`, validates original evidence grade/recipe binding, and `ColdSavedProduct.project_retained_questions` + `SelectedCountryQuestionSource` permit original scope only under current result-use and matching recipe binding. TEST_ONLY paths remain unchanged.
- Exercised actual production country-8 unary Q103 product (`records/c8_q103_001`, persistence receipt `SRC04_c8_q103_persistence_001.json`) through operator reopen: `ORIGINAL_SOURCE_GRANTED` + `LOCAL_RESULT_SERVE`, real S04 read, and native→MASTRA Study recruitment/learn/evidence succeeded; no counts/respondent values emitted. (The production worker later removed the private directory; the retained evidence log records boolean checks only.) The production worker's current host gate (`oldMac.lan` vs owner-pinned `mainMac.lan`) blocks other-country actual execution and was not bypassed.
- Generated original-shaped fixture court `test_ORIGINAL_COUNTRY_OPERATOR_BRIDGE.py`: **1 passed** covering R13 execution, candidate R5 S2E/S2F publication, cold reopen, selected S04, selected question routing, and real `Study` over original scope with result-use refusal when serving permission is withdrawn.

## D. Native retained products → MASTRA scientific machinery

- Added `NATIVE_RETAINED_MASTRA_ADAPTER.py`: `QualifiedAxis` requires exact `ExactRef`, caller-supplied `Reading` meaning/ancestry/edition/positive/negative, source qualification ref and warrant; `recruit_scientific_study` binds a complete retained product (TEST_ONLY or original `LOCAL_RESULT_SERVE`) to a real retained native S04 basis and exact query target refs; `resolve_recipient_owner` uses actual `mastra.recipient._resolve`; `serve_qualified_intelligence` serves through a supplied incumbent recipient operation and returns a scoped audit record with export/source-access denies. Aggregate/recorded-only refs and unqualified axes are refused; no fabricated semantics.
- `test_NATIVE_RETAINED_MASTRA_ADAPTER.py`: **2 passed in 4.28s** on real generated retained products (Study recruitment, recipient resolution, serving, negative guards).

## E. Operational simplicity

- One typed/CLI operator surface above; no replacement engine; no survey-specific narrowing; all three retained regimes (original scope, qualified current permission, and generated TEST_ONLY evidence) keep explicit scope labels and result-use controls. Durable product refs, closure roots, release refs, recipe bindings and result-use checks remain explicit.

## Execution and union packet

- **Full detached source at `06fae4c46a`**: **1,795 passed, 2 skipped, 0 failed/error**, **1,797 unique nodes**, 13 batches, wall **1,108.901s**; raw-world file isolated as batch 0 (**18 passed**). Skips only historical C83 bounded excerpts and B133 detached provider; C175/C189 ran. Evidence [A124_EXECUTION/full_source](A124_EXECUTION/full_source/full_source_execution.json).
- **All 238 installed courts** in fresh official Python 3.11 env with installed union wheel: **856 passed, 0 skipped, 0 failed/error**, 856 unique nodes, 12 batches, wall **1,038.333s**. Evidence [A124_EXECUTION/installed_union](A124_EXECUTION/installed_union/installed_execution.json); inherited runner metadata label corrected to final code cut.
- [Overlay](A124_NATIVE_UNION_OVERLAY_PROPOSAL.json): **809 rows = 733 additions / 31 replacements / 45 identical**; overlay tree `903d0b1ed59ccbe7b7046cf7d965c0237529641b`; prospective union tree **`8c7491ed38f7a7947b93b55a356fba3ae1721c57`**; metadata `f877cd618d0fc2a92abfe4a3b397c7d20d259124`.
- [Lock](A124_NATIVE_UNION_SOURCE_LOCK.json): **732 Python (421 detached + 311 preserved) + 27 data = 759 payloads**; binding re-evaluated **7 native / 8 union / 1 new graft**, no blind repin.
- Final scratch wheel `rawlsing_pyat_cei_candidate-0.0.123-py3-none-any.whl`: **3,691,403 bytes**, sha256 **`13cb67cd167f657b00c216bea2f29ddfb5002f345491c8ab2c96df7eba993d17`**, **763 entries** (732 Python + 27 data + 4 dist-info). [Verifier](A124_NATIVE_UNION_VERIFY.log) positive/negative PASS; [verification record](A124_NATIVE_UNION_VERIFICATION.json); [paired proposal](A124_PAIRED_RECEIVING_PROPOSAL.json).
- Owned R13 owner files were merged conservatively: newer R13 carrier/facade from `eded4c7d` retained, current authority/objects retained, and an explicit legacy R13 owner ABI (`855509410f…`) allowlist added in `_pre553_country_preparation.py` while new pins bind the current ABI; exact legacy hash acceptance is explicit and documented. Rawlsing namespace behavior preserved (no package `__init__.py`).

## Remaining and next

- Actual remaining-country execution waits on competent-owner host currentness for `mainMac.lan`; current FIELD-AUTHORITY/HARMONIZER qualified recipe/tranche and discovery grammar, `q612`/`q217` holds, cross-field recipes and current original S2F serving decisions remain outstanding.
- `B197–B203` (including B202 delta 98 paths/22 additions) remain outstanding common intake; `C`/`D` successor returns if any should be fetched fresh. Independent A-Browser receiving and G4 incumbent owner decision remain required. No original-source, actor, native, paid or export authority is claimed.
