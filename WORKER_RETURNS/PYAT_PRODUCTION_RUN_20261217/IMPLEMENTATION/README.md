# SRC04 R13 production implementation

Shareable implementation committed from the principal-authorized production run.
No original source bytes, respondent values, cell counts or restricted durable
outputs are included in this branch; those remain in the private estate.

## Files

- `src04_r13_issue_q103.py`: mechanical principal-decision issuance for SRC04 R13 Q103 recorded-response workloads across the seven authorized countries (1,2,3,4,6,7,8); country-specific default paths; writes issued record and `PYAT_COUNTRY_EXISTING_ISSUED_ENVELOPE@1` packet.
- `src04_r13_investigate.py`: R13 bound-profile adapter using actual `CountryWorkloadSession`/U43/I03; applies the recorded-response read-time plan from the issued query grain.
- `src04_r13_persist_q103.py`: executes across the seven authorized countries, calls R5 `publish_executed_original_country`, reopens S2-F closure without source, and runs real S04 consumer with `PYAT_ORIGINAL_COUNTRY_RESULT_USE@1`; writes fresh root/recipe-specific result-use records per country.
- `src04_r13_issuance_request.py`: request-only R5→R13 issuance dossier constructor.
- `src04_reopen_verify.py`: exact-function read-only country reopen verifier.
- `operator/recorded_response_q103.py`: narrow recorded-response plan/query helpers and read-time index injection; never edits release or sidecar.
- `operator/pyat_saved_durable_delivery_r5.py` and `operator/pyat_durable_empirical_closure_r5.py`: R5 original-country publication implementation extracted from `eac0b1a123a0a197c4ba7be6f12b32210f6bc412` with no semantic change.
- `operator/pyat_country_issued_packet_r5.py`, `operator/pyat_forge_tranche_r5_compat.py`: previously committed R5 compatibility layer.
- `tests/test_recorded_response_plan.py`: fixture-only regression tests (no source data).
- `tests/test_r13_country_parameterization.py`: fixture-only country-path and default-layout regression tests (no source data).

## Provenance

- CEI-A A123 bank `4d22439147f3c85643f0145e8132935a3f7330be`, code `232fefe6540fea96cd12f3b17c176ce6c8a87394` (unchanged).
- R13 worktree pinned at `eded4c7d038b1474e7c8994ecfa70aa043b038a8`.
- R5 source commit `eac0b1a123a0a197c4ba7be6f12b32210f6bc412`.
- Principal decision return commit `dfc2446f3576817adbb173852e640bd981e13a34`.

Run tests with `PYAT_R13_WORKTREE=<r13-worktree> pytest -q tests`.
