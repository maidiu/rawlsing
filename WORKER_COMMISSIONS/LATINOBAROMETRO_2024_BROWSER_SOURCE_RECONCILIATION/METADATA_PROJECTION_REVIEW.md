# Independent review — Latinobarometro 2024 metadata-only schema enrichment

## Verdict

**PASS_SCOPED**

The staged candidate is correct for the verified exact-identity scope and for all structural/global checks. The 157 unmatched rows are correctly fail-closed holds; they remain unenriched and are not accepted. This is not integration and not a broader acceptance claim.

## Exact hashes (SHA-256)

- `candidate_projection.csv` — `e562b9590b5122d4795328872825cfe343e9f4d006e07d11ba31462e2fb5fda2`
- `source_dictionary_readstat.json` — `91f0d9d8c95df82070a26385f2931a1f8808b8e5ec1df4d1d8f78110129b97c6`
- `author_candidate_projection_enriched.csv` — `2b093845690d05fd89f60542a30468a70d1ca27dd92704aaae004da829f54b40`
- `INPUT_MANIFEST.json` — `f9ccea715c48342f4147e0c1e95a819e0c7c28ccb14b024ebd26978daef2ac54`
- `REVIEW_INPUT_MANIFEST.json` — `ee167dd9261fa31bb811d85e2d984c19fdcbe339c8c0ac02c39a7b54337d18b9` (actual; not self-listed)
- `SCHEMA_CONTRACT.md` — `ae11596368b86cc2356b1b02d77f683a3598ec9c683a0351d40db3806077bb61`
- `TASK.md` — `55677dd88fd90fbd816deeb91c6738d6ce8a1fb79110fd1e4a430f3044eb0e72`
- `REVIEW_TASK.md` — `bb1c6ad47af3f7bf358dfb4811321313c6e33504cfea1911fe00b1faca103678`
- `author_build_enriched.py` — `7af24af9c6ad0e4bdd9c3ba0ecc22d4bc49356aa7c6b3e4eaaa8e1b76bf3c7b9`
- `author_test_build_enriched.py` — `d6a2ff4ed7e29987d03378435633f9c66f59b0599bf0b166631622cc839e930b`
- `author_HANDOFF.md` — `a88fd102eed7fba28bd35d6741d7db9a90b7d4d651211cec0c8cdfc6ae9e3aaf`
- `author_validation_report.json` — `1fa9cb39232c0780b2b877ef49cf9912829cf8a9ea555c60c3c73cba3edd7a4f`
- `author_SHA256SUMS` — `e5a084a78092ec693ddf8ac984d86bfd2ea2070105300fb84d27848d14e58731`
- Declared native `.sav` (not staged) — `ff5cef18c87969026e7f993d09f10c38a547bf81d5d398784fb59b960b7b0a40`
- Declared accepted candidate (not staged; not reviewed here) — `59b38a10a7b2cc40190060bf1650b9045fd713f0e18dee6a4204bcccfeef0183`

All staged input and author-artifact hashes match `INPUT_MANIFEST.json`, `REVIEW_INPUT_MANIFEST.json`, and `author_SHA256SUMS`, including the hash-preserving rename of the enriched CSV to `author_candidate_projection_enriched.csv`.

## Findings

1. **Format.** The output has exactly the 14 sanitized projection fields followed by the 43 canonical fields in contract order (57 columns). No `question_text` or `question_text_full` column is present.
2. **Rows.** There are 195 data rows. Row identity, row order, and all 14 projected-field values are cell-for-cell identical to `candidate_projection.csv`; `var_name` is unique and nonblank.
3. **Exact native assignments (38 rows).** For every case-sensitive exact `var_name` match, the independently reconstructed dictionary identity/file/hash, zero-based index, slot availability, name, label presence/source, label-set binding, typed label array/count, storage type, format/source, missing declarations, legacy copies, repair fields, and provenance all match the sidecar. 254 label items in 38 label sets were verified: every `code` is a JSON string exactly equal to the sidecar code key (including `.0` spelling), and array order equals the sidecar serialized label-set order.
4. **Fail-closed holds (157 rows).** Rows without an exact sidecar name have all variable-level native fields blank with explicit unavailable status; no sidecar value, positional binding, alias, or fuzzy match was assigned. Global dictionary identity and the file-level explicit-empty missing declarations remain populated, and provenance marks each row as held. Near matches remain held: 49 `Q*`/`P*` prefix cases, plus `S1.A`/`S1A`, `S18A`/`S18.A`, and `S18B`/`S18.B`. No case-insensitive or other fuzzy join occurred.
5. **Unsupported properties.** `native_variable_slot`, `native_storage_width`, `native_display_width`, `native_print_format`, `native_write_format`, `native_measure`, and `native_alignment` are blank for all rows. Sidecar absence and their unavailable status are explicitly documented in the author handoff and validation report. `native_storage_type` comes from `readstat_variable_types`; `native_format` comes from `original_variable_types`.
6. **Missing declarations.** The sidecar supplies top-level `missing_ranges` and `missing_user_values`, both empty. Output uses `explicit_empty` and lossless empty-map JSON. No per-variable missing declarations were supplied.
7. **Excluded and prohibited inputs.** No `.sav`, `.dta`, `.por`, `.sas7bdat`, or `.xpt` file exists anywhere in the review workspace. No respondent record or omitted question-text value was supplied, opened, or used. `question_text_source` contains only a fixed exclusion marker, not question text.
8. **Supporting reproduction.** The staged author builder reproduces the candidate byte-for-byte in memory (`2b0938…`, deterministic across two runs). The handoff commands target `output/tools` and `output/tests`, which are not staged in this review workspace; they were not run as written.

## Scope limits

- 157 of 195 rows remain unenriched holds; they are not accepted or complete.
- Label-array order was verified against the sidecar `value_labels` serialized object order. The sidecar is globally key-sorted metadata, so native `.sav` storage order cannot be independently verified without prohibited native access.
- Missing declarations are file-level empty maps, not per-variable declarations.
- No scientific, semantic, source-edition, fleet, protected, or production acceptance is claimed.

Machine-readable evidence: `output/audit_evidence.json`; independent audit code: `output/audit_enrichment.py`.
