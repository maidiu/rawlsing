# C — generic source-mapping metadata repair return

## Result

Product commit: `0e969186ee9a06a4a769d94433ee32c820db4771`
Branch: `codex/wvs7-r157-state-binding-repair`
Parent: `fb1aea04205b799d63680c956a292501cef55b9d`
Receipt commit: the commit containing this file.

The parent WVS7 config was not modified. The successor is a derived private,
ignored artifact. No WVS7 runner, builder, C11 facade/evaluator/reader,
PROGRAMMA file, carrier, SAV, or respondent row was changed or read.

## Root cause

The historical WVS lane producer `source_pre553_validation/SRC33/build_wvs_lane.py`
at `fbc395ff4` (the exact source of the parent SRC35 config) emits every labelled
raw value in `_response_values()` as `missing_state=OBSERVED_STORAGE_VALUE` with
`source_missing_declaration=None`. It never derives physical state from native
missing declarations. Its `_physical_payload()` attempted to copy
`missing_user_values`/`missing_ranges`, but the R154 metadata snapshot stored
those fields as null for SRC35; the portable codebook evidence also omitted the
native missing declarations.

The later native codebook does declare them (for example Q100 is an
`inclusive_range` from -5.0 through -1.0). At C11 prepare the physical decoder
reads the SAV with `user_missing=True`, so Q100 raw -2 classifies as
`FORMAT_USER_MISSING_RANGE` with declaration
`{"kind":"range","lo":-5.0,"hi":-1.0}`. The parent response rule instead keys
the cell as `OBSERVED_STORAGE_VALUE` with no declaration. The binding key in
`rawlsing_next/pre553_source_backed_c11_facade.py:1295` therefore misses and
the facade raises `unbound response value/state; no label/frequency/missingness
inference`.

Parent identity confirmed:

- file SHA-256 `00ad786a351a0a2987b442489e1ca91154a8be32954cddd6f1eeb69e2196dbf9`
- canonical SHA-256 `0f072f5706364ef5063c1e60572585d953ca31ec3a0a0709ced60ec99725b539`
- blob `6bd1cc470941969d060eaff98bedea4bcc6259fe`
- codebook SHA-256 `5f32106205d3114ecab9db41d70e66e5f6a4fef41671fa0af96a1f92c81724a1`

## Repair

`rawlsing_next/pre553_source_mapping_metadata.py` adds a reusable,
source-metadata-only compiler:

- `compile_source_mapping_successor()` matches each configured response slot to
  its exact physical slot and native codebook row, validates the parent pins,
  codebook identity, labels, missing declarations, special-state dispositions,
  CSV-only held labels, and any existing physical declarations.
- `_codebook_declarations()` accepts the exact native shapes `none`, `discrete`,
  `inclusive_range`, and `inclusive_range_plus_discrete`.
- `_compile_response_slot()` rewrites each physical binding from the declared
  metadata, enumerates finite integral range points, adds declared missing
  values absent from the parent, preserves existing labels, zero, system
  missing, and observed values, and refuses substantive/declaration conflicts.
- A declared missing value gets the decoder's exact state and declaration:
  `FORMAT_USER_MISSING_RANGE` plus `{"kind":"range","lo":...,"hi":...}` or
  `FORMAT_USER_MISSING_VALUE` plus `{"kind":"discrete","value":...}`.
- Undeclared observed values are not inferred. Q274 raw 7, unlabelled Type_*
  `-999`, and `NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD` values remain
  observed/unbound for the existing raw lane. `Type_Values` `-999` is bound
  only because its codebook row declares an exact discrete native missing value.
- The successor increments `config_revision`, preserves `identity` and
  `binding`, appends a derivation note, adds the codebook pinned input, and is
  deterministic for the same parent/config/codebook.

`tools/compile_source_mapping_successor.py` is the reproducible emitter. It
validates the parent and successor with the incumbent R157 schema loader and
refuses to overwrite the parent.

Source-free tests are in
`rawlsing_next/tests/test_pre553_source_mapping_metadata.py`; they use only tiny
synthetic mapping fixtures and no SAV, carrier, respondent row, or original
source.

## Successor artifact identity

Private, ignored paths (not committed):

- `WVS7_LOCAL_PRIVATE/WVS7.source.config.mapping-successor.v2.json`
  - revision `2`, config id `R157-WVS-SRC35-ORIGINAL-SOURCE`
  - file SHA-256 `e46055f6d5ab1499e51e0d7f0eac2efecb19327a38adae4b5221b8213e5280de`
  - canonical SHA-256 `9121e2f041d5ba1ca49ce0f43363c253f302eefb30118f09d3d548748c5ee9b3`
- `WVS7_LOCAL_PRIVATE/WVS7.mapping-successor.v2.derivation.json`
  - file SHA-256 `86e7e8b6d9dd5e6f56e9ab3a8af0e4dc613683b1ba5efa79dfd051bfbe9a5c0d`
- `mapping_compilation_id`
  `a40140c8c48d4e95ff6bcdbbc98fb4a6292d9b48fd7d9fb1314ce3eb2c457ddf`

Counts: 390 response slots compiled; 1,460 existing bindings corrected; 1,989
declared missing values added; 383/390 slots have declared native missing
metadata. Successor response-value states: 12,566 observed, 3,427
`FORMAT_USER_MISSING_RANGE`, 22 `FORMAT_USER_MISSING_VALUE`, and 390 system
missing.

## Verification

Production emission command (pins from the commission):

```text
python3 tools/compile_source_mapping_successor.py \
  --config WVS7_LOCAL_PRIVATE/WVS7.source.config.json \
  --codebook "LOCAL_MAPPING_INPUT/codebooks/World Values Survey Wave 7 codebook.csv" \
  --out WVS7_LOCAL_PRIVATE/WVS7.source.config.mapping-successor.v2.json \
  --derivation-out WVS7_LOCAL_PRIVATE/WVS7.mapping-successor.v2.derivation.json \
  --expected-config-file-sha256 00ad786a351a0a2987b442489e1ca91154a8be32954cddd6f1eeb69e2196dbf9 \
  --expected-config-canonical-sha256 0f072f5706364ef5063c1e60572585d953ca31ec3a0a0709ced60ec99725b539 \
  --expected-source-id SRC35 \
  --expected-source-sha256 2bd2a20fc565e7e7b4b2030fd8457db4d0d88160c5ee5186e9ea6c267209af7d \
  --expected-codebook-sha256 5f32106205d3114ecab9db41d70e66e5f6a4fef41671fa0af96a1f92c81724a1 \
  --expected-codebook-source "World Values Survey" \
  --expected-codebook-wave "Wave 7" \
  --parent-commit fb1aea04205b799d63680c956a292501cef55b9d
```

Re-emission with `--replace` produced the same successor file, canonical, and
compilation identities. A metadata-only audit of the successor found zero
physical-state/declaration mismatches against the declared codebook metadata and
zero added values outside declared missing sets. The parent file hash remained
`00ad786a...`.

Tests:

```text
python3 -m pytest -q \
  rawlsing_next/tests/test_pre553_source_mapping_metadata.py \
  rawlsing_next/tests/test_pre553_source_backed_c11_facade.py \
  rawlsing_next/tests/test_pyat_src35_wvs7_local_c11.py \
  rawlsing_next/tests/test_r35_i01_physical_metadata.py \
  rawlsing_next/tests/test_pre553_r157_rule_grain_bridge.py
```

Result: `29 passed, 3 subtests passed`.

`git diff --check` and staged-file inspection were clean; no private config,
codebook, carrier, result, SAV, respondent data, or credential was staged.

## Limitations

- These tests do not establish that actual WVS7 C11 preparation now passes; the
  commission prohibited source construction and preparation, so that stage was
  not run. Actual preparation must be exercised separately with the successor
  config (and the runner's pinned config identity updated by its ordinary owner
  flow).
- Genuinely unlabelled observed values remain unbound by design, including Q274
  raw 7 if present. The existing I02 raw lane may hold them as unresolved, but
  this mapping repair does not change or claim that consumer boundary.
- Declared ranges are compiled exactly for labelled/endpoint points and finite
  integral lattice points. Non-integral interior values would require an exact
  observed-value witness outside this metadata compiler.
- R157 authority snapshots remain DEFER/UNKNOWN; no analytical, scientific,
  query, source-read, or ownership permission was created.
- An opportunistic run of the unrelated stale frozen-fixture module
  `rawlsing_next/tests/test_fiabc_lm2_r1e_bounded_mapping_recovery.py` still
  shows its pre-existing materializer/LOCK2 drift at unmodified HEAD; it is not
  acceptance evidence for this repair.

## Changed files committed

- `rawlsing_next/pre553_source_mapping_metadata.py`
- `rawlsing_next/tests/test_pre553_source_mapping_metadata.py`
- `tools/compile_source_mapping_successor.py`
- `RETURN.md`
- `WORKER_RETURNS/WVS7_SOURCE_MAPPING_METADATA_REPAIR_20261130_R1/receipt.json`
