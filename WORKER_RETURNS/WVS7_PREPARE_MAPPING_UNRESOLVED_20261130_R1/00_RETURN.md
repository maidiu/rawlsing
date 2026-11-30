# WVS7 mapping semantics and unresolved-response prepare/reopen — R1 return

Terminal: `WVS7_MAPPING_SEMANTICS_REPAIRED__UNRESOLVED_PREPARE_REOPEN_WIRED__READY_FOR_INDEPENDENT_REVIEW_AND_CODEX_LOCAL_RUN`

Code/test HEAD: `04b5f6c29e42d812eda820877916aaf80daf4bf7`
Branch: `codex/wvs7-prepare-up-to-speed`

This cut implements and sourcefree-tests both required repairs. It does not open
the SAV, any country carrier, or any external private path, and it does not run
`construct`, `prepare`, or `reopen` against the existing estate.

## Independent review disposition

The independent return was `REVISE_EXACT_DEFECT`:

- held `SOURCE_LITERAL_DEFECT__EXACT_MEANING_HELD` and
  `NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD` states were copied from
  the parent instead of being withheld;
- observed numeric-convention DK/MISSING/NOT_ASKED states (Y003 and peers) were
  retained without exact label support;
- `native_source_issues_json` was never consumed;
- physical-slot `missing_declarations` stayed null;
- the C11 first consumer still raised `unbound response value/state`.

All five are repaired here. No successor was used against a real carrier, so the
review gate did not need to be bypassed or re-declared.

## Changed symbols

- `rawlsing_next/pre553_source_mapping_metadata.py`
  - new `_codebook_source_issues`, `_semantic_state_from_exact_label`;
  - `_compile_response_slot` now withholds held/unsupported semantic states,
    retains exact label-supported INAPPLICABLE, clears canonical/transform,
    records `semantic_state_holds`, and writes validated native declarations
    into physical slots.
- `rawlsing_next/pre553_source_backed_c11_facade.py`
  - new `unresolved_response_state`, `_unresolved_occurrence_rules`,
    `unresolved_response_value_rule`; unbound response cells now preserve exact
    raw + physical key + typed `INVALID_UNRESOLVED` (observed) or exact
    `MISSING` (source-declared missing), with unambiguous occurrence topology.
- `rawlsing_next/pre553_country_numeric_carrier.py`
  - country event cold materialization uses the same unresolved rule instead of
    failing on an unbound physical value.
- `tools/pyat_src35_wvs7_local_c11.py`
  - `RunnerPolicy` successor/derivation pins; `_resolve_config_chain`,
    `_successor_note`, `_successor_physical_slots_preserved`,
    `_successor_evidence_preserved`, `_verify_mapping_derivation`,
    `_config_identity`, `_record_config_chain`;
  - receipts/summary/CLI now prove and record parent->successor identity.
- Tests:
  - `rawlsing_next/tests/test_pre553_source_mapping_metadata.py`
  - `rawlsing_next/tests/test_pre553_source_backed_c11_facade.py`
  - `rawlsing_next/tests/test_pre553_unresolved_response_country.py`
  - `rawlsing_next/tests/test_pyat_src35_wvs7_local_c11.py`

## Private config chain (not committed)

- Parent file: `00ad786a351a0a2987b442489e1ca91154a8be32954cddd6f1eeb69e2196dbf9`
- Parent canonical: `0f072f5706364ef5063c1e60572585d953ca31ec3a0a0709ced60ec99725b539`
- Successor v3 file: `11992bce52be87a8433391a7085a38dab6ba1eb1a858dc08cd507e8daca9d608`
- Successor v3 canonical: `cf5295c7f2dde5dd4752581df09e0567d11b2990048dd349814c3c9203569b9a`
- Derivation v3: `d9154c7a0031fc42f58e0194486caa81f102ad6094a61827ad86cbdd3fe1b597`
- Compiler: `PYAT_R157_NATIVE_MAPPING_METADATA_COMPILER@1.0.0`
- Mapping compilation: `fe5d74830e567e3747966bde133656306b908a312c662c07742881eb0af968ba`
- Codebook: `5f32106205d3114ecab9db41d70e66e5f6a4fef41671fa0af96a1f92c81724a1`
- Source: `SRC35` / `2bd2a20fc565e7e7b4b2030fd8457db4d0d88160c5ee5186e9ea6c267209af7d`, 97,220 rows x 613 physical slots
- v3 totals: 1,460 physical corrections, 1,989 declared values added,
  390 response slots, 12 semantic states withheld, 9 source issues consumed.

The v3 semantic holds are Q107 -1, V002 -3, Y001 -4, Y003 -2/-1,
I_AUTHORITY -99, I_NATIONALISM -99, I_INDEP -99, I_VOICE1 -99, I_VOICE2 -99,
Q283 -3, and Q289CS9 -4. All exact declared-missing physical keys and
declarations remain bound; only unsupported/held semantic claims are withheld.

## Tests executed

At `04b5f6c29e42d812eda820877916aaf80daf4bf7`:

- `python3 -m pytest rawlsing_next/tests/test_pre553_source_mapping_metadata.py -q`
  -> 15 passed
- `python3 -m pytest rawlsing_next/tests/test_pre553_unresolved_response_country.py -q`
  -> 3 passed
- `python3 -m pytest rawlsing_next/tests/test_pre553_source_backed_c11_facade.py -q`
  -> 10 passed
- `python3 -m pytest rawlsing_next/tests/test_pyat_src35_wvs7_local_c11.py -q`
  -> 3 passed
- Shared regression batch: the four files above plus
  `test_pre553_country_numeric_carrier.py`,
  `test_pre553_country_numeric_economics.py`,
  `test_pre553_country_numeric_hostile.py`,
  `test_pyat960_s1e_source_i02.py`,
  `test_pre553_r157_rule_grain_bridge.py`,
  `test_preff_c0_raw_preservation.py`
  -> 89 passed, 2 skipped, 23 subtests passed
- C11/consumer batch:
  `test_pre553_c11_execution_view.py`, `test_pre553_c11_repository_ingest.py`,
  `test_pre553_prepared_saved_i03.py`, `test_pre553_source_relations.py`,
  `test_pre553_source_country_registry_adapter.py`,
  `test_pyat_commission_b_saved_delivery.py`
  -> 64 passed

No ArabBar1-named test exists in this checkout. The source-relations and shared
C11/prepare suites listed above are the relevant regressions; all pass.

## Runnable local commands

Recompile the pinned successor only if it is absent (deterministic; include
`--parent-commit` so the derivation hash matches the pinned value):

```bash
python3 tools/compile_source_mapping_successor.py \
  --config WVS7_LOCAL_PRIVATE/WVS7.source.config.json \
  --codebook "WVS7_LOCAL_PRIVATE/World Values Survey Wave 7 codebook.csv" \
  --out WVS7_LOCAL_PRIVATE/WVS7.source.config.mapping-successor.v3.json \
  --derivation-out WVS7_LOCAL_PRIVATE/WVS7.mapping-successor.v3.derivation.json \
  --expected-config-file-sha256 00ad786a351a0a2987b442489e1ca91154a8be32954cddd6f1eeb69e2196dbf9 \
  --expected-config-canonical-sha256 0f072f5706364ef5063c1e60572585d953ca31ec3a0a0709ced60ec99725b539 \
  --expected-source-id SRC35 \
  --expected-source-sha256 2bd2a20fc565e7e7b4b2030fd8457db4d0d88160c5ee5186e9ea6c267209af7d \
  --expected-codebook-sha256 5f32106205d3114ecab9db41d70e66e5f6a4fef41671fa0af96a1f92c81724a1 \
  --parent-commit 0e969186ee9a06a4a769d94433ee32c820db4771
```

Pilot (existing B_COUNTRY=20 carrier; no SAV decode):

```bash
python3 tools/pyat_src35_wvs7_local_c11.py prepare --country 20
python3 tools/pyat_src35_wvs7_local_c11.py reopen --country 20
```

Remaining 65 carriers, resumable:

```bash
python3 tools/pyat_src35_wvs7_local_c11.py prepare
python3 tools/pyat_src35_wvs7_local_c11.py reopen
```

The runner writes `config_chain.json`, per-country release/pin/prepare receipts,
and `reopen_summary.json` under the existing private output root. Release and
prepare receipts carry both parent and successor hashes, the compiler id, the
mapping compilation id, the codebook SHA, source identity, authority states, and
a chain digest. Prepare/reopen stat the source and hash the codebook but do not
open or decode the SAV and do not recreate carriers.

## Remaining gates

- Independent review of this exact cut.
- Codex local pilot and all-66 execution against the existing carriers.
- No protected adoption, external acceptance, all-35 completion, or empirical
  conclusion is claimed here.
