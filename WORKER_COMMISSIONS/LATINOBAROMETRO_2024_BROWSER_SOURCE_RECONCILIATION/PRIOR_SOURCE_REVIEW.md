# Independent review - Latinobarometro 2024 frozen HOLD_NO_CHANGE return

**Verdict: PASS (bounded).** The frozen `HOLD_NO_CHANGE` decision is supported. No source-backed exact-identity repair was missed and no unsafe edit was made. This is not source, scientific, production, or fleet acceptance, and it covers only Latinobarometro 2024.

## Scope and constraints

- Reviewed only the frozen review workspace and the 36 files in `inputs/REVIEW_TARGET_MANIFEST.json`.
- Used only the supplied codebook CSV and metadata-only ReadStat dictionary JSON.
- Did not read, seek, stage, or transmit `.sav`, `.dta`, `.zsav`, `.por`, or respondent records.
- Did not compare, assess, or report `question_text` content. The column was dropped before all recomputation. No evidence CSV written by the return exposes a `question_text` header.
- No source lookup, network use, other wave, or other survey.

## Target manifest and package hashes

- `inputs/REVIEW_TARGET_MANIFEST.json`: declared file count 36; 36/36 listed files match declared bytes and SHA256. Receipt: `output/receipts/target_manifest_verification.json`.
- Candidate `MANIFEST.json`: all 30 declared output files match their declared bytes and SHA256.
- Candidate `SHA256SUMS`: all 30 entries verify against the frozen files.
- Input CSV and released copy both have SHA256 `59b38a10a7b2cc40190060bf1650b9045fd713f0e18dee6a4204bcccfeef0183`; the release is byte-identical.
- The frozen review set does **not** contain `inputs/FLEET_COMMISSION.md`, `inputs/SOURCE_IDENTITY.md`, `inputs/preliminary_triage_lbm2024.json`, or the original `INPUT_MANIFEST.json`. Consequently the return's original six-input hash verification and the 17 checks that depend on those absent files cannot be literally re-executed from the frozen set. They are attested by the frozen candidate manifest/evidence, not independently recomputable here.

## Independent recomputation

A clean, source-free recomputation from the CSV and dictionary reproduces every headline finding exactly (`output/receipts/independent_recompute.json`; script `output/receipts/independent_recompute.py`).

| Check | Result |
|---|---|
| CSV rows / columns / unique `var_name` | 195 / 15 / 195 |
| CSV label sets / index range / gaps | 190 / 0-189 / none |
| CSV internal count, option-set, duplicate-code mismatches | none / none / none |
| Native variables / label sets | 332 / 316 |
| Native admin prefix / dot-suffixed variables / dot roots / derived | 28 / 209 / 38 / 7 |
| Exact-name matches / CSV-only / native-only | 38 / 157 / 294 |
| Non-empty exact full-label-map matches (all CSV rows vs all native sets) | 0 |
| Exact-name pairs with identical full label maps | 0 of 38 |
| Code-level totals across exact-name pairs | 67 same/same, 45 same-code/different-label, 40 CSV-only, 142 native-only |
| Shared `labelsN` names / identical content / different content | 190 / 0 / 190 |
| Hypothesis-H1 matches / CSV-only / native-only / ambiguous targets | 164 / 31 / 168 / none |

The frozen evidence files also match independent recomputation:

- `anti_join_exact.csv`: exact side-set equality (157 CSV-only, 294 native-only; no missing or extra identifiers).
- `anti_join_h1.csv`: exact side-set equality (31 CSV-only under H1, 168 native-only under H1).
- `exact_name_label_comparison.csv`: the full 294-row multiset equals the independently generated rows.
- `h1_matched_pairs.csv`: the 164 matched pairs equal the independent H1 result.
- `label_set_collision.json`, `csv_internal_consistency.json`, `native_dictionary_summary.json`, `variable_inventory.csv`, `native_variable_table.csv`, and both value-label inventories agree with recomputation.

## Validation reproduction

The frozen `validation_report.json` contains 51 checks, 51 passed, 0 failed, `all_checks_ok: true`, status `PASS_WITH_HOLDS`.

- **Frozen-set audit:** 34 of the 51 checks were independently re-executed from staged files; all 34 pass and none disagree with the frozen report. The other 17 are marked `ATTESTED_ONLY`: nine file checks for the three absent task inputs, four original `INPUT_MANIFEST` checks, and four consistency checks that read `SOURCE_IDENTITY.md` or the triage file. Receipt: `output/receipts/frozen_validation_audit.json`.
- **Pipeline rerun:** a relocated sandbox (`output/repro/workspace`) with reviewer-owned minimal stand-ins for the absent task inputs regenerates **51/51 checks, 0 failed**, with the same 51 check names and the same all-pass outcomes. 27 of the 30 candidate output files are byte-identical to the frozen return; the three analytical differences are expected (`input_verification.json` and `validation_report.json` carry stand-in input hashes, and `REPRODUCTION_COMMANDS.md` is path-relocated). Receipt: `output/receipts/reproduction_summary.json`.

This confirms the validation logic and every substantive check. It does not turn the absent original inputs or their hash attestations into fresh source evidence.

## Test reproduction

The test file contains exactly 22 test methods.

- **Unmodified relocated run:** 21 pass, 1 fails. The only failure is `test_reproduction_commands_are_exact`, because `REPRODUCTION_COMMANDS.md` hardcodes the authoring absolute path, while `ROOT` is the relocated sandbox root. Log: `output/receipts/sandbox_unittest_unmodified.log`.
- **Relocation-normalized run:** 22/22 pass after replacing only that hardcoded path in the generated `REPRODUCTION_COMMANDS.md` and refreshing its self-referential `MANIFEST.json`/`SHA256SUMS` entries. Tests and scripts were not modified. Log: `output/receipts/sandbox_unittest_relocated.log`.

The analytical and hash-integrity tests pass. The single unmodified failure is a packaging portability defect (absolute-path assertion), not a source-identity defect and not a reason to change the CSV. A literal 22/22 run in the frozen review workspace cannot succeed unless that path reference is relocated or the test is relaxed.

## Anti-joins and label-set findings

- **Exact names are not semantic identity.** All 38 exact-name pairs have different full label maps. The closest withheld cases are the five exact-name rows with empty CSV label maps: `S11`, `S12`, `S17`, `S20A`, `S21B`. Native declares labels for the same names, but no CSV code frame is present to match, the native/CSV missing-special code conventions differ, and same-name pairing is expressly not proof of parity in the task scope. Filling these would create a new code frame from a cross-product source, not apply an exact identity. The return records this in HOLD-012.
- **Partial and translated label differences are not transport errors.** The 45 same-code/different-label cases are spelling, spacing, punctuation, translation, or deliberate normalized wording (for example `S15A` `Portugese` vs `Portuguese`; `S2` capitalization; `S5` apostrophe/contraction variants; `S22A` "GO TO" annotations; `S24` Spanish vs English). They occur inside non-identical code frames and cannot be safely replaced wholesale.
- **Label-set names are not join keys.** All 190 shared `labelsN` names have different content (`labels0` is life satisfaction in the CSV and study year in native; `labels1` is country codes in native). No label set may be joined by name.
- **Naming near-misses are not exact identity.** `P6NIOJ` vs native `P6NOIJ` and `S1.A` vs `S1A` have suggestive names and identical substantive labels for common codes, but different special-code frames; `Q56N12` vs `P56ST.12` has a different encoded 0-10 scale. Renaming any of them would change row identity and requires an authorized crosswalk; the return holds them in HOLD-011.
- **Grain differences are real.** Native is variable-level (administrative/sample variables, dot-suffixed battery expansions, derived variables); the CSV is a question-level normalized product with collapsed batteries. The `P14` trust battery (CSV missing item F), the `P28ST`/`Q28STA-E` one-letter offset, `P52N`/`Q52N`, and collapsed multi-response batteries cannot be reconciled by exact label equality. HOLD-002, HOLD-008, HOLD-009, and HOLD-010 record the required crosswalk.
- **No exact-identity repair exists in the frozen data.** A dedicated scan found zero full-label-map matches between any CSV row and any native label set, zero full-map matches between H1 CSV-only and native-only candidates, and zero nonempty exact subsets among exact-name pairs. The five empty-map rows are the only additive candidates; they lack a CSV code frame and exact source-edition proof. Receipt: `output/receipts/missed_repair_scan.json`.
- **No unsafe edit.** `correction_decision.json` shows no safe corrections, no corrected CSV, and no field/label differences classified as defects. The released CSV hash equals the input hash. A scan of the review workspace finds no native binary or respondent data.

## Decision

`HOLD_NO_CHANGE` is correct. The evidence supports a genuine source-version/grain and code-frame mismatch, not a missed exact-identity repair. The candidate's 15-item HOLD queue is itemized, all items remain `HOLD`, and each states closure evidence. No source-backed change to names, labels, fields, or rows is justified from the staged evidence.
