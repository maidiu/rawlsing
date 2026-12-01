# Validation report - Latinobarometro 2024

Status: **PASS_WITH_HOLDS**

Checks: 51 total, 51 passed, 0 failed.

## Key evidence

- Manifest files verified: 6/6
- CSV SHA256: `59b38a10a7b2cc40190060bf1650b9045fd713f0e18dee6a4204bcccfeef0183`
- Released CSV SHA256: `59b38a10a7b2cc40190060bf1650b9045fd713f0e18dee6a4204bcccfeef0183`
- Native SAV SHA256 (attested): `ff5cef18c87969026e7f993d09f10c38a547bf81d5d398784fb59b960b7b0a40`
- Archive SHA256 (attested): `0746159f66d5c808e331f85b6d80a1cd9fd1119f49e9ad7a1ddfa8646dde5b68`
- CSV rows/columns: 195/15
- Native variables/label sets: 332/316
- Exact name matches / CSV-only / native-only: 38 / 157 / 294
- Non-empty exact full-label-map matches: 0
- Label-set name collisions with different content: 190/190
- Hypothesis-H1 matches / CSV-only / native-only: 164 / 31 / 168
- Exception queue: 15 HOLDs

## Decision

No correction was applied. The CSV is byte-identical to the input. The full check list is in `validation_report.json`.

## Excluded

`question_text` is excluded from all comparisons and findings. The output CSV preserves it byte-for-byte as part of the whole-file copy.

No `.sav`/`.dta` or respondent record was sought, read, staged, transmitted or written.
