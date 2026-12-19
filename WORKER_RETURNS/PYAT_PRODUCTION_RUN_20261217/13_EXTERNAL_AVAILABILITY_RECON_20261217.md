# External availability refresh — 2026-12-17

> **POINT-IN-TIME OBSERVATION (2026-12-17); partially SUPERSEDED.** The restored environment and
> A124/SOROK verification are recorded in `14_A124_SOROK_REVERIFY_20261218.md`; Drive layout
> mapping is in `15_WVS7_DRIVE_LAYOUT_MAP_20261218.md`; current state is `production_status.json`.
> Historical observations below are retained as provenance.

**Observation record, not authority or acceptance.** Read-only checks performed while
writing commission-writing guide R1. No CEI-A/SOROK/Drive provider files were modified.

## GitHub (`maidiu/rawlsing`)

- `agent/pyat-cei-common-20261213-r1` exists and its fetched head is now
  `eae63b44e04b643fd833f7056a6b8bdebfda1594` (2026-12-17 15:58:10 -0500), titled
  `CEI A124 bank production connections: SOROK binding, B08 repair, R13/R5 operator,
  original publication/reopen/Study, full 1795/2-skip and 238 installed 856-pass`.
  This is ahead of the previously recorded A123 snapshot `4d22439147f3c85643f0145e8132935a3f7330be`.
  The A34 candidate tree exists on the fetched branch. Specific claims in its title (B08
  repair, SOROK binding, etc.) still require live verification/independent acceptance; record
  only as committed source state.
- SOROK commit `460f61c7013341f69d5a9e834fc3ed7d2cf3528a` exists in the repository object
  history, and branch `agent/soracle-m2-fare-succession-20261215-r1` currently contains it
  while advancing beyond it. Local checkouts exposing
  `SEAM/ORACLE/UM_SOROK_ORGANISM_R3` exist (for example
  a private alternate checkout path);
  their worktree head is `64b9e3e3a8...`, not the older exact commit. Use an exact-commit
  worktree/identity for the required scope or a current owner decision.
- At this observation `pyat-workbench` venv was not a local directory here and no matching
  GitHub repository/branch was found. The venv was subsequently restored (see `14`); system
  Python 3.11 lacked `z3`, while the restored venv has `z3-solver 5.5.0.0`.

## Google Drive (`RAWLSING-SHARED`)

- WVS7 historical R13 estate exists at
  `<PRIVATE_DRIVE_SHARED>/GOLDDUST/WVS7 (SRC35) — Historical R13 MainMac estate`.
- Source SAV exists at `<PRIVATE_DRIVE_SHARED>/Sources/Source savs & dtas/WVS Wave 7.sav`;
  computed SHA-256 is `2bd2a20fc565e7e7b4b2030fd8457db4d0d88160c5ee5186e9ea6c267209af7d`
  matching the expected source hash; source byte/row totals withheld to private receipts.
- The estate has 66 country-named folders (not numeric `country-xxx` folders), 66
  `carrier.sqlite`, 66 `preparation.headers.gz`, and 19 `reopen.receipt.json` files;
  `HISTORICAL_FILE_MANIFEST.json` reports `countries=66`, `retained_preparations=66`,
  `prepare_receipts=66`, `pins=66`, `reopen_receipts=19`; respondent count withheld to private receipts.
- **Layout discrepancy to resolve:** `COUNTRY_INDEX.csv` paths such as
  `countries/country-020/...sqlite` do not match the observed Drive folders
  (`countries/Andorra/carrier.sqlite`, etc.). The Andorra folder's actual file hashes match
  the exact handoff pins: carrier `a37bf6cb3b6efcdae5469c0538cd06f0656aa502cd3651b27de6b1f47c5d14ad`,
  headers `40ec128a6212c4f2deb39c19518d93232f126b01e9f9d14b7e82265fd00d6ba5`, pin
  `580ff42ac483a93e6e0d10dccb7ac332c5ccb431f5e445866abcfeba41abc6be`, prepare receipt
  `6cfa803ae14462e1bb7ac80d9efdfbf1030c07fbce3655d5e371ace136d431e5`, reopen receipt
  `b41566cd8bed76afea83b74644811fb4cea2c13b90136b7a7b6ac72291c44fc0`.
  Do not assume index-path membership; verify by content/hash and receipts.
- No file was copied from Drive during this refresh.
