# WVS7 mapping R2 defect closure — return

Terminal: `WVS7_MAPPING_R2_THREE_EXACT_DEFECTS_CLOSED__POSITIVE_PARITY_PRESERVED__READY_FOR_R3_REVIEW`

Code/test HEAD: `8de304ce875327f981e95f8363b8340017c94616`
Previous author HEAD: `6e3e9663845dc311b478ede7be7fea0ac9b346cb`
Branch: `codex/wvs7-prepare-up-to-speed`

Only the three exact R2 findings were implemented. No SAV, existing carrier,
external private path, native pilot, reviewer file, or new semantic/routing/
weight activation was touched.

## Finding 1 — unsupported observed substantive preserved

`pre553_source_mapping_metadata.py` no longer preserves an observed
`SUBSTANTIVE_RESPONSE` merely because the parent said substantive. It preserves
that state only when the exact native label independently derives
`SUBSTANTIVE_RESPONSE`. An unlabelled observed value, or an observed value whose
exact label derives DK/MISSING/NOT_ASKED/another special state, is withheld to
`INVALID_UNRESOLVED`, canonical/transform/extra authority are cleared, and the
hold is recorded in `semantic_state_holds`.

Covered for the prior-substantive parent by five parameter cases: unlabelled,
`Don't know`, `Missing`, `Not asked`, and a normal substantive label. The last
case preserves `SUBSTANTIVE_RESPONSE` with its canonical/transform fields.

## Finding 2 — physical-slot declarations only partially repaired

The compiler now runs one exact census over every physical slot with an EXACT
codebook row, validates the codebook declaration against any existing physical
declaration, and writes `physical_slots[].missing_declarations` when absent.
This includes non-response coordinate, weight, routing, timing, geography, and
unowned physical slots. No coordinate/weight/routing section or value was
changed or activated.

Regenerated v4 census:

- 613 physical slots total
- 613 declarations populated (586 with native declarations + 27 exact-empty)
- 586 physical slots with non-empty native declarations
- 0 unaccounted physical slots
- 223 v3 nulls repaired (203 with declarations, 20 exact-empty)

The derivation now records this census, and the incumbent runner proves the
census against the active successor and refuses a nonempty unaccounted list.

## Finding 3 — held declared-missing substantive parent refused before hold

For a declared-missing value, `SUBSTANTIVE_RESPONSE_CONTRADICTS_DECLARED_MISSING`
is now raised only when no semantic-hold source issue applies. A held value takes
the hold branch first, becomes exact physical missing + `INVALID_UNRESOLVED`,
and clears canonical/transform. A held declared-missing value with a substantive
parent now compiles and records the hold instead of failing.

## Positive mapped parity

v3 and v4 are byte-identical in:

- all 390 `response_slots`
- all derivation `slots` (including 12 semantic holds, 1,460 physical
  corrections, 1,989 declared additions, 9 consumed source issues)
- `identity`, `binding`, `authority`, `universe`, `respondents`, `questions`,
  `items`, `coordinate_slots`, `weight_slots`, `routing`, `source_relations`,
  `replay`, `supported_scope`, `coverage`, `residuals`, and `runtime`

The only successor change is `physical_slots[].missing_declarations` (plus the
resulting config/derivation hashes and physical census). Mapping compilation ID
is unchanged because response mapping is unchanged.

## Regenerated pinned private mapping (not committed)

- Parent file `00ad786a351a0a2987b442489e1ca91154a8be32954cddd6f1eeb69e2196dbf9`
- Parent canonical `0f072f5706364ef5063c1e60572585d953ca31ec3a0a0709ced60ec99725b539`
- Source `SRC35` / `2bd2a20fc565e7e7b4b2030fd8457db4d0d88160c5ee5186e9ea6c267209af7d`, 97,220 rows x 613 slots
- Codebook `5f32106205d3114ecab9db41d70e66e5f6a4fef41671fa0af96a1f92c81724a1`
- Compiler `PYAT_R157_NATIVE_MAPPING_METADATA_COMPILER@1.0.0`
- Mapping compilation `fe5d74830e567e3747966bde133656306b908a312c662c07742881eb0af968ba`
- Successor v4 file `91f03d21b3107395056fc3b9a79479e9343b551e067b2d8c69f409c5556d04cd`
- Successor v4 canonical `dcbb5d685f5f893dec7e67a860c0c6dcab3d83bc49a2e3ca9cd7fe6c9ef03e94`
- Derivation v4 file `9635b00212d2f7c6b1170b34054f640ba258ee6e1b118bde464e5982877f22ab`

Recompilation with the pinned parent/codebook and
`--parent-commit 0e969186ee9a06a4a769d94433ee32c820db4771` reproduced both v4
files byte-for-byte. `tools.pyat_src35_wvs7_local_c11._resolve_config_chain`
resolves the v4 chain and its physical census. The incumbent runner defaults now
pin v4 file/canonical/derivation and reject v3-era pins.

## Tests executed at 8de304ce8

- `rawlsing_next/tests/test_pre553_source_mapping_metadata.py` — 22 passed
- `rawlsing_next/tests/test_pyat_src35_wvs7_local_c11.py` — 3 passed
- `rawlsing_next/tests/test_pre553_unresolved_response_country.py` — 3 passed
- `rawlsing_next/tests/test_pre553_source_backed_c11_facade.py` — 10 passed
- Focused C11/country regression batch (those four plus country carriers,
  country economics/hostile, source I02, R157 bridge, raw preservation,
  runner) — **96 passed, 2 skipped, 23 subtests passed**

No ArabBar1-named test exists in this checkout. The unchanged C11/country
suites above are the relevant regression surface and pass.

## Remaining gates

Independent R3 review of `8de304ce8` and v4; then Codex local pilot/all-66
prepare/reopen against the existing carriers. No protected adoption, external
acceptance, all-66 completion, or empirical claim is made here.
