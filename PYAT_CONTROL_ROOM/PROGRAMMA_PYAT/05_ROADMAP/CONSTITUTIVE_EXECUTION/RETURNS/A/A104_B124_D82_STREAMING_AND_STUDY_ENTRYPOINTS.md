# A104 — B124 incumbent Study entrypoints and D82 streaming correlated bounds

**Status: EXECUTED_AT_COMMON_A104_SOURCE__B124_D82_INTEGRATED__PEER_AND_ACTUAL_COURTS_PASS__A101_FULL_BATCHES_1117_PASS__541_PINS.**

A103 base `0afa890ead9d113ddf37cdd958b8fd11b7287790`. Candidate version `0.0.103`; `CEI_EFFECTIVE_SOURCE.json` pins **541 files**, all verified and syntax-compiled by `run_candidate.py`.

## Source reception

- **B124** (`29dc5aa29c1ffee3d432f45caf581b7d981e942a`): exact `mastra/inquiry.py` preimage `38a28ac2374390e8976399489382d7c01b75e847` -> postimage `3376f31649fe5c9314b5c3f6bb95c2f0b4067d68`. Adds four Study methods forwarding exact arguments to existing B94/B104/B120/B121 engines (`receive_refinement_cycle`, `receive_quantitative_calibration`, `receive_retained_hybrid`, `retrospective_quantitative_inquiry`); no new store, issuer, denominator override or source grant.
- **D82** (`5eea2c31136f80c19e55e30ab126029c13beac62`): exact `C105_CORRELATED_ACCESS.py` D80 preimage `40818dfe62c002de52a07200d65a8e3f2520fc81` -> D82 postimage `191564d861f6a51d1392aca4c73306fdbdd7b5a9`. Streams monotone bounds with shared requirement/outcome masks; preserves per-world disjunctions before universal aggregation; no altered join, source, receipt, question or budget contract.
- Added actual forwarding guard `test_B124_ACTUAL_STUDY_ENTRYPOINTS.py` (blob `8a3ad2e3c3f54bcfb97cc10dd72d852fc077838d`) and registered it in `run_candidate.INSTALLED_COURTS`. `pyproject.toml` advances to `0.0.103`.

## Actual execution at A104 candidate source

Official-dependency Python 3.11.3 environment, inherited overrides removed, cache disabled:

- `run_candidate.py`: **541 pinned files verified and Python syntax compiled**.
- D82 peer harness `test_D82.py`: 600 exact differential/exhaustive completion comparisons, explicit disjunctive-certainty case preserved; 512 cubes/576 outcomes/128 groups, 3-trial median `0.240427 -> 0.024154s` on this host (host-load dependent; author reported `0.235192 -> 0.025897s`).
- D81 full reader/batch harness re-executed against D80/D82 modules: 384 reader-to-batch comparisons, 384 exhaustive oracles, 1,152 exact budget-result comparisons, eight malformed/admission/origin refusals and incomplete-material hold.
- B124 controlled seam test (exact fragment + B94/B104/B120/B121 engines in scratch): **2 passed in 0.31s**. Actual Study forwarding guard: **1 passed in 0.38s**.
- Actual retained B94/B104/B120/B121 module courts plus C105/C108/C109/C110 unit/forwarding courts: **18 passed in 36.43s**.
- Actual retained C110 staged court at D82/B124 (`test_C110_ACTUAL_RETAINED_COURT.py`, real B08 retained I03/S04 + material/access/additive-empirical and receipt/revocation controls): **1 passed in 231.22s**, preserving the exact complete audit and refusal states recorded in A103.

## A101 full collected source batches

The A101 full-source audit across all 17 planned batches completed with **1,117 passed, 1 skipped, 0 failed** after correcting the invocation environment for the archived scratch copy:

- Batches 0–13 and 15–16 returned rc 0 on the archived A101 source. The sole skip remains the known unavailable exact owner-excerpt fixture in `test_C83_RETAINED_CONTINUATION.py`.
- The `raw_world` batch initially reported 14 passed/4 errors solely because the archived no-`.git` scratch copy had no historical commit and `PYAT_R42_GIT_REPO` was not set. Re-running the same archived A101 source with `PYAT_R42_GIT_REPO=/Users/matthewsmith/Desktop/Rawlsing/cei_a_wt` produced **18 passed in 259.80s**, rc 0. No code change was made to turn this green and no test failure is hidden.

## Remaining

- A103 installed neutral court (fresh isolated `0.0.102` wheel) was still in progress while this receipt was banked; its result is not claimed here.
- Full collected-suite rerun at A104/A103+ is NOT_RUN; A101 full-batch evidence and A104 focused/retained executions remain separate scopes.
- Native union/consumer, G4/#1446 owner adjudication, independent nonauthor review, paired/protected receiving, source/actor rights, C11 allocation and FORGE/FF pause remain unchanged/pending.
