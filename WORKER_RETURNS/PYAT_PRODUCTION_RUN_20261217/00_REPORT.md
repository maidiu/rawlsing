# PYAT production run report — 2026-12-17

**HQ-readable return. No authority minted; no raw respondent data included.**

CEI-A frontier refreshed: branch `agent/pyat-cei-common-20261213-r1`, A123 bank `4d22439147f3c85643f0145e8132935a3f7330be`, code `232fefe6540fea96cd12f3b17c176ce6c8a87394`, unchanged. No CEI-A files or branches modified.

Machine-readable companion: `HQ_STATUS.json` (SHA-256 `9c87a01662ce23ad22292cdbafa6354f620af51f508e0779ee6a9574b7dbb3e1`). Full local run tree: `PYAT_PRODUCTION_RUN_20261217/`.

## 1. Executed real operations

- **SRC04 seven countries reopened.** Standard R13 guarded CLI passed preflight (all seven countries; row counts withheld to private receipts) then refused at `INSUFFICIENT_DISK_RESERVE` (8 GiB write reserve, ~1.8 GiB free). The read-only reopen driver `src04_reopen_verify.py` used the exact incumbent R13 provider, profile/plan, carriers, sidecars and pins; all 7 release/replay identities matched retained receipts and no retained file changed. Receipt `receipts/SRC04_country_reopen_verify.json` SHA-256 `86462267abba5dd9fc8072d08207c0b39e1189c3c0ae13b9ca3a102c06560e6d`.
- **SRC04 Q103 historical actual result delivered privately** through `pre553_recorded_result_delivery.py` using exact result/owner/operation pins. Scope remains unweighted recorded outcomes, asked eligibility not established, historical only. Files are private (0600) under `private/`; counts are not included in this report.
- **SRC35 WVS7 recovery verified.** Local 66 physical carriers match receipts (carrier sizes/row totals withheld to private receipts; source SHA-256 `2bd2a20fc565e7e7b4b2030fd8457db4d0d88160c5ee5186e9ea6c267209af7d`). Drive archive identities and the Andorra sidecar/carrier/pin/prepare/reopen hashes match the local pin and archive manifest. Historical Drive estate contains 66 retained preparations, 66 pins and **19 completed reopen receipts**; **47 canceled reopens were not resumed**. Receipts `receipts/SRC35_*`.
- **SRC04 country-8 issuance request constructed** by `src04_r13_issuance_request.py` using the R5 `issuance_request` logic on the current R13 projection: 12 field bindings, 7 proposed recipes, 0 missing native fields. Output `requests/SRC04_c8_forge_issuance_request.json` SHA-256 `54b500828d3b27530e2c1a14b14b2b5fb9fb3c40a2beb8e6f61e1a4d5f40914a`. **Request only, not a decision.**
- **R13 investigation adapter built and refusal verified.** `src04_r13_investigate.py` refuses without packets at `HOLD_EXACT_INDEPENDENT_ISSUED_PACKET_AND_CURRENT_DECISION_REQUIRED` (log `logs/14_SRC04_investigate_without_issuance.log`).

## 2. Exact missing scientific input and decision requested

Historical 2026-11-29 ArabBar1 FORGE tranche is `REFERENCE_ONLY / INVALID_FOR_CURRENT_FORGE_INPUT`. 2026-12-14/15 HARMONIZER ArabBar1 author candidates are not received/operative. `q612` attribution remains held; bounded discovery lacks a current qualified grammar. Request filed in `requests/FIELD_AUTHORITY_HARMONIZER_CURRENT_RECIPE_REQUEST.json` (SHA-256 `82042353ec35ff0e912a7b943dfd8d673b634743b2fdd74bdc43d859091ca768`).

Consolidated principal/owner request: `requests/SRC04_investigative_decision_request.md` (SHA-256 `9a90b2d6f36c7241ac37fb29997e41d4c45a3b4ab72f789daab6ab374d3ce41f`) and `.json` (SHA-256 `edaea8d32f3db2e33cb8f44e6896b22a29bc33e2643cf653b16f74d78bfec451`). It requests:
- continuing bounded original-country investigative authorization over all seven exact R13 SRC04 releases (country 8 first; release `1a114a274724992dc6c80f94b91630a4eaa97da57acfcea06c10954a010595b9`; replay `b8fa439c35dd1c62eeb6ed91a430e97e9ac54a8d022ccf9246cf102d747a5894`; projection `ba6b626ea0b68d44f86feb3e9fb11f562b4bffdfb828e226226382faab48f040`);
- current FIELD-AUTHORITY/HARMONIZER qualified recipe/tranche and discovery grammar for `q101,q102,q103,q2133,q2474,q5071,q5072,q5073,q611,q612,q703,q704`;
- `PYAT_ORIGINAL_COUNTRY_RESULT_USE@1` for `LOCAL_RESULT_RETAIN` / `LOCAL_RESULT_SERVE` (`{"export":"DENY","source_access":"DENY"}`);
- resulting current `IssuedWorkloadRecord`, `NativeWorkload` envelope and `PYAT_COUNTRY_EXISTING_ISSUED_ENVELOPE@1` packets.

All existing R13 construction/retention decisions have `new_investigation: DENY`; the historical Q103 decision is bound to old full-wave stream release roots and is not transferable.

## 3. Exact first investigation command after issuance

```sh
python3 src04_r13_investigate.py \
  --country 8 --workload-purpose SRC04_R13_ORIGINAL_FORGE_EMPIRICAL_INVESTIGATION \
  --issued-packet <PACKET_JSON> --issued-packet-sha256 <PACKET_SHA256> \
  --issued-decision <ISSUED_WORKLOAD_RECORD_JSON> --issued-decision-sha256 <RECORD_SHA256> \
  --output receipts/SRC04_c8_investigation_001.json
```

Result-archive publication (`forge`/S2F) still requires the A34/R5 `publish_executed_original_country` helper (absent from R13) and the result-use decision.

## 4. SOROK integration evidence

Actual SOROK checkout: `SEAM/ORACLE/UM_SOROK_ORGANISM_R3`, commit `460f61c7013341f69d5a9e834fc3ed7d2cf3528a`, branch `agent/soracle-m2-fare-succession-20261215-r1` (2026-12-15, CI: exact open shared circulation and cross-setting consequence court). With that checkout on PYTHONPATH against the A34 candidate:
- C174/C175/C189: **3 passed in 33.10s** (C175/C189 no longer skipped)
- C110 + actual retained compound: **4 passed**
- B46 + preff C6 seam: **20 passed**
- C127 actual carried recipient: **1 passed**
- B08_ECONOMY_COURT: **13 passed, 1 failed** only because the test-local `Catalog` stub lacks `verify()/catalog_hash/revocations/revoked` required by `selected_world_read_guard`; the real `SelectedWorldCatalog` path passes.

Handoff: `SOROK_INTEGRATION_HANDOFF_FOR_CEI_A.md`; receipt `receipts/SOROK_integration_receipt.json` SHA-256 `000068cbf6a5ed4f627d109d1a59e65ff8c7c5da5e5deb66c11889badf7eaa4a`. Downstream typed-input mapping: `receipts/PYAT_downstream_integration_mapping.json` SHA-256 `640eaef0fc854cfd74dcc5d4f12c0b6d9610d6a85759c5fcec9ab19226985221`.

## 5. Repairs completed / proposed

- `src04_r13_issuance_request.py`, `src04_r13_investigate.py`: narrow R5→R13 bound-profile adapter ports; no new scientific engine, no authority minted.
- `src04_reopen_verify.py`: exact-function read-only reopen verification. The standard runner's resource refusal is preserved; proposed narrow read-only resource policy in `proposals/RESOURCE_POLICY_READ_ONLY_REOPEN_REPAIR_R1.md` (SHA-256 `2579d8629fd0d923d73926dbae0837609147dd5f69d3a92256cfff0f059ad8b1`).
- `operator/pyat_forge_tranche_r5_compat.py`: R5 `issuance_request` preserved, import guarded for R13 (later publication helper not required by request path).

## 6. Remaining blockers

- Current independent original-country `IssuedWorkloadRecord` / exported packet for the R13 release identities.
- Current qualified FIELD-AUTHORITY/HARMONIZER recipe/tranche and discovery grammar.
- Result-use and original S2F serving authority; A34 publication helper port.
- WVS7 continuation permissions and local sidecar materialization; 47 canceled reopens stay canceled.
- Actual continuing SOROK organism activity awaiting native retained products and independently grounded material-world inputs.
