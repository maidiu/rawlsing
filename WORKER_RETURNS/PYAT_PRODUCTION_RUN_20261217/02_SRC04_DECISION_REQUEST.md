# SRC04 Arab Barometer Wave 1 — consolidated investigative decision request

**Status: REQUEST ONLY. No authority has been granted or minted. This file is not a decision record.**

## 1. Exact source and releases

Source SRC04 (`Arab Barometer Wave 1.sav`), SHA-256 `2a48ba4b2f23d022a2dfe4b8a0cc685febbd82579b5434f9ecd96ed4c1243d18`, 7,337 rows, 181 physical slots. Machine host `mainMac.lan` (semantic host label `USER_LOCAL_MAC`).

All seven R13 country preparations were reverified cold on 2026-12-17 by `src04_reopen_verify.py` (release/replay identities match retained receipts; no retained file changed; receipt SHA-256 `86462267abba5dd9fc8072d08207c0b39e1189c3c0ae13b9ca3a102c06560e6d`).

| Country | Rows | Country key SHA-256 | C11 release content hash | Replay content hash |
|---:|---:|---|---|---|
| 1 | 1143 | `0edd37e98d0016d30cb6b82dbadf6bcafb23df5429f9f95b33e1c2040de269f6` | `0e4ec3221aa723451431b89de4ca16768c297913a569a327a0696596ca0e26b6` | `de4e36db0b7412fe91f019ac8ac55e585d624796d617f050738801069b3ef4cb` |
| 2 | 1270 | `4ceb8286e5a14f2c4d72378d130044057de6c3c68e581e17901ee1b21af49fa8` | `bf29b14cd5e24e245fc53b22834cbcea58836786642d5a684dbd73bfc9c2a0d0` | `90725685fbe933c5c5ff4410198cc0aba80e40764d736ffae0c54a7422555801` |
| 3 | 1300 | `8dd551777b500a50af093daff2bfedd27661f2679b7ed143db58ee4afe635654` | `36d2b6eba184538a50be4aac4dfea311df65d770c4617b7488cce42dea6e1fec` | `6334f56935a5d665890840d4da0c6874749c2921c8f49eb86622f57a695ef783` |
| 4 | 1277 | `8ae8cb59cc8cb00b6bd4c73047b6a9759553fabd76ca8adfa081f2b4ad1cb424` | `2041df8ac72287505b558714622a2797181cc8865e5047604dca6a9c6e17edb8` | `ef9af35a86cb849b189b68b67c07d41cd04262276e6407930a7cd62a38a1a269` |
| 6 | 1195 | `52790eb0922e14199ce5946dabc7b0912767eabdab000413e11ea3077fe0a3f2` | `79d84c70f51941dda5cac2216c7ceafa06b50e2d064824f332da8664608304db` | `ee1dd96f0fc0d8a632e18e3355dc535ef5f23df9319da8a94f98a1f2ede81329` |
| 7 | 717 | `2535e6faed7a2081bc47deafe0e36b557ff16f6968744527be440b98787973a7` | `3994ae26114e2df7c746855ffc80f9804301c145ea6233860ae8533de52147fb` | `720f352150b04d67fcf287294b1f05453c8f61cac9d967ec24b596486b71c7c5` |
| 8 | 435 | `bba5342bb153cd5486cc3579cebfbf1f10192a9d4ca752adc061c8cc8bb939d7` | `1a114a274724992dc6c80f94b91630a4eaa97da57acfcea06c10954a010595b9` | `b8fa439c35dd1c62eeb6ed91a430e97e9ac54a8d022ccf9246cf102d747a5894` |

Country 8 physical carrier `c5eb97da7790f9a1354e9b649001aa535f760c40f189aff83205e58ba2ae1d8e`; preparation sidecar `2ce5628aa6c3757ec6db5e3d73050e0a48bf11488b429bbf8f8577290ce7e895`; pin `a6c2729e8457985028477d58508cf0e8ec43f45e4342128a9c5760841a3e86dc`; release `1a114a274724992dc6c80f94b91630a4eaa97da57acfcea06c10954a010595b9`; replay `b8fa439c35dd1c62eeb6ed91a430e97e9ac54a8d022ccf9246cf102d747a5894`.

## 2. Proposed bounded scientific operations (country 8 first)

The machine-readable dossier is `requests/SRC04_c8_forge_issuance_request.json` (SHA-256 `54b500828d3b27530e2c1a14b14b2b5fb9fb3c40a2beb8e6f61e1a4d5f40914a`), built by `src04_r13_issuance_request.py` from the current R13 projection with R5 `issuance_request` logic.

| Proposed recipe | Axes (source fields) | Operation | Request status |
|---|---|---|---|
| `SRC04_C8_RAW_Q103` | q103 | unary_observed_distribution | REQUEST_ONLY__INDEPENDENT_ISSUER_AND_RISK_REQUIRED |
| `SRC04_C8_RAW_Q101_Q103_JOINT_CONDITIONAL` | q101, q103 | exact_same_respondent_joint_and_bidirectional_conditional | REQUEST_ONLY__INDEPENDENT_ISSUER_AND_RISK_REQUIRED |
| `SRC04_C8_RAW_Q703_Q704_JOINT_CONDITIONAL` | q703, q704 | exact_same_respondent_joint_and_bidirectional_conditional | REQUEST_ONLY__INDEPENDENT_ISSUER_AND_RISK_REQUIRED |
| `SRC04_C8_RAW_Q2474_Q5071_Q5072_Q5073_JOINT` | q2474, q5071, q5072, q5073 | exact_same_respondent_joint_and_bidirectional_conditional | REQUEST_ONLY__INDEPENDENT_ISSUER_AND_RISK_REQUIRED |
| `SRC04_C8_RAW_Q2133_Q2474_Q611_JOINT` | q2133, q2474, q611 | exact_same_respondent_joint_and_bidirectional_conditional | REQUEST_ONLY__INDEPENDENT_ISSUER_AND_RISK_REQUIRED |
| `SRC04_C8_BOUNDED_DISCOVERY_Q704_Q703_Q103_Q101_Q102` | q704, q703, q103, q101, q102 | bounded_recursive_discovery | REQUEST_ONLY__INDEPENDENT_ISSUER_AND_RISK_REQUIRED |
| `SRC04_C8_HELD_Q612_ATTRIBUTION` | q612 | held_candidate | HELD_SOURCE_STATIC_RECIPE |

All 12 referenced source fields are bound in the current R13 source-local projection (177 response slots, 3 coordinates, 0 weights; q217 remains held, canonical material withheld). Field bindings include exact native question refs, question binding refs, source value rules and routing census. All 435 country-8 routing rows are `ROUTING_UNKNOWN`; UNKNOWN is preserved and is not eligibility.

## 3. Permissions requested

- **Investigation:** a current independent original-country investigative authorization and `IssuedWorkloadRecord`/`NativeWorkload` packets for the listed releases, host, purpose, fields and methods. The existing R13 construction/retention decisions permit only `LOCAL_I02_PREPARE`/`LOCAL_I02_REOPEN` and explicitly set `new_investigation: DENY`. The historical Q103 owner decision is bound to the old full-wave stream release roots and is not transferable.
- **Current semantic qualification:** a current qualified FIELD-AUTHORITY recipe/tranche resource aligned to the current HARMONIZER issue/definition schema. The 2026-11-29 ArabBar1 FORGE tranche is `REFERENCE_ONLY / INVALID_FOR_CURRENT_FORGE_INPUT`; 2026-12-14/15 HARMONIZER ArabBar1 author candidates are not received/operative. q612 attribution remains held; bounded discovery requires a current discovery grammar.
- **Local result retention and downstream scientific consumption:** `PYAT_ORIGINAL_COUNTRY_RESULT_USE@1`, operations `LOCAL_RESULT_RETAIN` and `LOCAL_RESULT_SERVE`, issuer `HUMAN_USER_VIA_EXISTING_PYAT_HQ`, limits `{"export":"DENY","source_access":"DENY"}`, result store root `/Users/matthewsmith/Desktop/PYAT_PRODUCTION_RUN_20261217/products/SRC04`.
- **Continuing bounded authorization proposed:** one authorization covering all seven exact listed country releases and a bounded field/method envelope, with programmatic mechanical issuance of per-workload packets (no per-query human approval), subject to the same exclusions. The full proposed scope text is in `requests/SRC04_investigative_decision_request.json` under `proposed_continuing_authorization`.

Current FIELD-AUTHORITY/HARMONIZER recipe qualification request: `/Users/matthewsmith/Desktop/PYAT_PRODUCTION_RUN_20261217/requests/FIELD_AUTHORITY_HARMONIZER_CURRENT_RECIPE_REQUEST.json` (SHA-256 `82042353ec35ff0e912a7b943dfd8d673b634743b2fdd74bdc43d859091ca768`).

## 4. Required machine-readable outcomes

- IssuedWorkloadRecord with exact decision_ref, source_permission_ref, scientific_permission_refs, original_wave_identity, native_universe_refs, expected_jobs, scope=ORIGINAL_SOURCE_GRANTED, currentness=CURRENT_GRANTED
- NativeWorkload envelope exported through existing owner export_owner_packet machinery
- PYAT_COUNTRY_EXISTING_ISSUED_ENVELOPE@1 packet per recipe/issued workload
- independent current decision record readable by PinnedCurrentRecordReader
- PYAT_ORIGINAL_COUNTRY_RESULT_USE@1 for LOCAL_RESULT_RETAIN/LOCAL_RESULT_SERVE
- current qualified FIELD-AUTHORITY/HARMONIZER recipe/tranche resource for the proposed axes

## 5. Competent owners

- principal / HUMAN_USER_VIA_EXISTING_PYAT_HQ for bounded investigative and result-use grant
- FIELD-AUTHORITY / HARMONIZER custodian for current qualified recipe/semantic resource
- independent S01/S02 owner for current IssuedWorkloadRecord and exported packet
- G4/paired progress owner for exact scoped receiving

## 6. Exact consuming commands

```sh
python3 ~/Desktop/PYAT_PRODUCTION_RUN_20261217/src04_r13_investigate.py \
  --country 8 --workload-purpose SRC04_R13_ORIGINAL_FORGE_EMPIRICAL_INVESTIGATION \
  --issued-packet <PACKET_JSON> --issued-packet-sha256 <PACKET_SHA256> \
  --issued-decision <ISSUED_WORKLOAD_RECORD_JSON> --issued-decision-sha256 <RECORD_SHA256> \
  --output ~/Desktop/PYAT_PRODUCTION_RUN_20261217/receipts/SRC04_c8_investigation_001.json
```

Without issued packets the same command currently refuses at `HOLD_EXACT_INDEPENDENT_ISSUED_PACKET_AND_CURRENT_DECISION_REQUIRED` (verified; log `logs/14_SRC04_investigate_without_issuance.log`). The adapter is a narrow R5→R13 bound-profile port and mints no authority. Result-archive publication (`forge`/S2F) additionally requires the R5 `publish_executed_original_country` helper, absent from R13, and a current result-use decision.
