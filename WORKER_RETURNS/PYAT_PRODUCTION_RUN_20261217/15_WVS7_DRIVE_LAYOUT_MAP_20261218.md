# WVS7 Drive layout mapping verification — 2026-12-18

Observed read-only check; no permission or investigative authority claimed.

- Historical Drive estate: `RAWLSING-SHARED/GOLDDUST/WVS7 (SRC35) — Historical R13 MainMac estate`.
- Actual layout: 66 **country-named** folders; each holds `carrier.sqlite`,
  `preparation.headers.gz`, `preparation.pin.json`, `prepare.receipt.json`, and 19 include
  `reopen.receipt.json`.
- `COUNTRY_INDEX.csv` path fields use `countries/country-NNN/...` numeric names and do not
  match the current country-named Drive folders. Mapping resolved by matching each
  `prepare.receipt.json` `country` hash to `COUNTRY_INDEX.csv` `country_key_sha256`.
- Result: **66/66** folders have all required files; **19** reopen receipts present, matching
  the 19 reopen rows in the index.
- Source file `RAWLSING-SHARED/Sources/Source savs & dtas/WVS Wave 7.sav` is present; computed
  SHA-256 `2bd2a20fc565e7e7b4b2030fd8457db4d0d88160c5ee5186e9ea6c267209af7d` matches.
- Private mapping receipt: `receipts/WVS7_DRIVE_LAYOUT_MAP_20261218.json` (SHA-256
  `8c1cc032d2e5eada4dab7dc033eeddd5644a4fe410a40f5d2770a08cd97f1706`).
- No file was copied or modified. Current source/retention/selection/investigative decisions
  remain required before any reopen or investigation; the 47 canceled reopens stay canceled.
