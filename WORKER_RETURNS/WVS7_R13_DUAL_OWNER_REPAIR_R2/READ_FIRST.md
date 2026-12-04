# WVS7 R13 MainMac — dual-owner first-fault repair R2

**Executed source-static constructor repair, awaiting competent exact owner adjudication and actual MainMac retry. Not a new source grant or native result.**

First fault: [MainMac #1448/7401415371](https://github.com/maidiu/rawlsing/pull/1448#issuecomment-7401415371). R1's native `request-retention` reached the real `GovernedC11Projection` then refused `positive authority required; exact snapshot state is DEFER`. This is a defect in the previous preparation input, not a flaw in the R13 positive-authority guard. No retention requests, prepare or I03 ran. R1's metadata-only preflight was insufficient.

## Exact correction

The existing historical Lane A ownership bridge (`a06f2bced8677453cf77fec5e622cb334a9810a5`, blob `7213e0f7aa430b6faee609cdb26751101e15330f`) expressly identifies the same 42 fields; its response family and exact dual-coordinate membership were directly re-read. HB01 certification report blob `172ff4bee2f66ee8ea8b086d7d226f778116bf64` and owner-family closure blob `8cf803d577c8f5ce14cea8fda65d61f0057ece60` require independent positive authority for each owner family. The historical executable certification court `9017177458b7e12cb26dd068ce0606395b071738` creates **generated** positive authorities, not production grants. These are exact evidence for scoped owner adjudication, not transferable live ALLOW snapshots.

`OWNER_FAMILY_REQUEST.json` is an exact unissued request for the two existing `AuthorityCandidate` proposals. Its SHA256 is `d16b4ab8057fe8ce7abb72e613859d1493419e2eec88d7dcd09e957026912d44`. The scope is only representation of the existing 42 overlapping fields for local retained construction, 84 family bindings, no expansion in semantic meaning. Do not flip any existing DEFER, remove a dual role, relabel original source semantics as broadly ALLOW, or bypass the R3 effective-OD guard.

`family_repair.py` uses the incumbent `AuthorityMaintenanceExecutor` candidate/adjudication/seal functions. After actual independently received approval, it appends two exact same-family authority snapshots, rebinds the 84 owner references and explicitly required refs, selects the new parent, invokes the existing `compile_received_od`, checks the actual guard and actual `GovernedC11Projection`, and assembles a new matching profile/plan/provider package. All original 59 consolidated payloads remain preserved in the original nested archive. The new selected authority checkpoint and exact owner approval are retained in the successor archive. All 21 unrelated top-level config sections, the complete compiled O/D plan and all five original authority snapshots remain identical; 613 fields, 379 responses, 259 coordinates, 42 duals, 379 unknown routing declarations, zero operative weights, all 16 residual families. New producer identity and pins mean old source/retention approvals must not be silently transferred.

## MainMac Codex — one bounded owner receiving action, then retry

Use the exact successful R13 checkout and existing local custody. R1 archive SHA256 `f513fef430a8fa0f385d9bd6d042d9a107d0e2519766c86867be9aa0cb0d7cf4`. This repair is a small overlay; no need to reacquire the R1 archive or native source. The original failed root remains untouched.

1. Receive the exact two proposed authority candidates through the existing competent source/science owner. `OWNER_APPROVAL.UNISSUED_TEMPLATE.json` specifies the actual independent decision binding. Only the competent owner can issue the actual approved file: status `COMPETENT_OWNER_APPROVED_EXACT_REQUEST`, currentness `CURRENT_GRANTED`, revoked false, actual `user_decision_ref` and `issued_at`, the two exact candidate hashes, actual `adjudicator_ref`, `adjudication_authority_ref` and `seal_attestation_ref` (each existing ExactRef: kind/object_id/content_hash). Obtain the independent exact approval-file SHA256. Do not fill those fields from guesswork; use the actual competent decision and attestation. The request itself is not a grant.
2. Materialize the newly selected parent, configuration, profile/plan and provider pins with the supplied script. The same R13 engine is used; no code patch required. The output root must be new and private.

```sh
export REPAIR=/actual/private/extracted/repair
export R1ZIP=/actual/private/WVS7_R13_MAINMAC_EXECUTION_KIT_R1.zip
export RT=/actual/existing/clean/R13-checkout
export RES="$GOLDDUST_RESOLVER_ROOT"
export KIT="$HOME/Desktop/WVS7-R13-MAINMAC-KIT-R2"
export RUN="$HOME/Desktop/WVS7-GOLDDUST-R13-RUN2"
export PYTHONDONTWRITEBYTECODE=1
umask 077
# Independently received owner approval and digest, not a self-issued decision:
python3 "$REPAIR/family_repair.py" --runtime "$RT" --r1-kit "$R1ZIP" \
  materialize --request "$REPAIR/OWNER_FAMILY_REQUEST.json" \
  --approval "$ACTUAL_OWNER_APPROVAL_FILE" --approval-sha256 "$INDEPENDENT_OWNER_APPROVAL_SHA" \
  --output "$KIT"
# New source/retention decisions must bind the changed config/profile/plan.
python3 "$KIT/host.py" stage --runtime "$RT" --resolver "$RES" --root "$RUN"
```

Use the R2 kit's existing R1 host instructions for `owner_pack.py source`, `host.py request-retention`, owner retention, seal, preflight, selection-request, G4 receipt, and `./GOLDDUST WVS7`. All actual source/retention decisions and selection markers derive from the new exact inputs. Do not reuse R1's source decision or generate future custody pins. Preserve existing ArabBar1 selection and all historical data. I03 remains separately held.

## Actual tests and ceilings

Seven relevant runtime Git blobs independently match R13 `eded4c7d038b1474e7c8994ecfa70aa043b038a8` in reconstructed dependency subset (not full checkout). `COURT.log` and `COURT_RESULT.json`: old exact config reproduces DEFER failure; two TEST_ONLY owner approvals through actual maintenance + actual compiler, actual constructor passes with one generated row and all 42 dual owner sets; maintenance checkpoint roundtrip; stale DEFER, reciprocal family, missing required ref, omitted dual and unreceived parent refuse. `STAGING_COURT.log`: actual repaired single-row cache identity deterministic, 66 plan entries, 613 effective OD fields, actual `GOLDDUST --check-inputs` exit 0 against relocated retained carriers, provider and config pins match, R1 archive intact. Temporary test-only assembled kit destroyed; no positive source authority exported. Five approval negatives in `APPROVAL_COURT.log` refused. A 1004-generated-row cache-identity court hit the environment timeout before result; recorded in `COUNTRY_SIZE_COURT_TIMEOUT.log`. Native projection identity time/retention and actual I02 prepare/reopen are not proved. No original respondent bodies opened, no source files or source grants modified or emitted. Actual owner adjudication, exact current source decision on new config, host resource-supervised projection/retention calculation and competent G4/paired receiving remain. No new architecture or self-acceptance.
