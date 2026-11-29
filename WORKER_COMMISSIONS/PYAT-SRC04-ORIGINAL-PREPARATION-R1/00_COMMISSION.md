# MainMac — SRC04 retained-country C11 operational trial

**Candidate runner, not permission or original-source qualification.** User selected construction and no guesswork. This is the next stage after the actual successful physical carrier return, NOT another physical build. Base R13 df8759163b5c51441b2829ddc7c916b95b9a40a3 (#1440, run 46126744526 8/8 sourcefree). See #1007 comments 7247879156 and 7247932968; corrected physical-only status. Source 2a48ba4b2f23d022a2dfe4b8a0cc685febbd82579b5434f9ecd96ed4c1243d18. Existing seven DBs, 7337 rows, 181 variables, 1269760 bytes. No source rebuild. No WVS7 until its exact grant is operative. No all35 sweep.

## Exact current inputs

Use existing MainMac folders (under $HOME/Desktop), not new fixtures:
* existing checkout ANVIL_C11_R13_OPERATION_20261128; never reset it
* ANVIL_C11_R13_OPERATION_20261128_METADATA/SRC04_source.config.repaired.v2.json (selected repaired v2, exact file/canonical hash embedded in runner; not Q217 v3 or old R157)
* Rawlsing/data/FINAL CODEBOOKS/FINAL FINAL CODEBOOKS/Arab Barometer Wave 1 codebook.csv
* ANVIL_ENGINEERING_EXECUTION_20261117/MEASUREMENT_PREP/WORKER_RETURNS/ANVIL_ALL35_EXISTING_GRANT_ADMISSION_20261118 (actual existing_grant_binding.py, TRUST_POLICY and grant/binding files)
* ANVIL_C11_R13_OPERATION_20261128_DATA/SRC04/attempt-03 (existing receipt and seven files, receipt SHA 25167e0bc8943ea758090b68ea2b669b441e1ef77809e95ded142d9ad77cefed). Do not modify any of these.

## Execution

Fetch this exact branch and use a separate worktree. Set HEAD to the commission's pinned commit after verifying it against the PR, not a moving branch. Use the existing Python 3.11 environment with R13 dependencies. In zsh/bash:

```sh
BASE="$HOME/Desktop"
REPO="$BASE/ANVIL_C11_R13_OPERATION_20261128"
git -C "$REPO" fetch --no-tags origin refs/heads/agent/pyat-src04-original-preparation-runner
HEAD=$(git -C "$REPO" rev-parse FETCH_HEAD)
# Compare HEAD with the immutable commission SHA before proceeding.
git -C "$REPO" worktree add --detach "$BASE/ANVIL_SRC04_C11_PREPARATION_R1" "$HEAD"
cd "$BASE/ANVIL_SRC04_C11_PREPARATION_R1"
args=(--expected-head "$HEAD"
  --config "$BASE/ANVIL_C11_R13_OPERATION_20261128_METADATA/SRC04_source.config.repaired.v2.json"
  --codebook "$BASE/Rawlsing/data/FINAL CODEBOOKS/FINAL FINAL CODEBOOKS/Arab Barometer Wave 1 codebook.csv"
  --binding-dir "$BASE/ANVIL_ENGINEERING_EXECUTION_20261117/MEASUREMENT_PREP/WORKER_RETURNS/ANVIL_ALL35_EXISTING_GRANT_ADMISSION_20261118"
  --physical-root "$BASE/ANVIL_C11_R13_OPERATION_20261128_DATA/SRC04/attempt-03"
  --country 8)
python -m tools.pyat_src04_original_preparation preflight "${args[@]}"
```

Preflight must return 7 countries, 7337 rows and exact retained physical bytes. It is NOT completed C11. The next command deliberately refuses absent independent original workload/retention authority. **No worker-authored ORIGINAL_SOURCE_GRANTED or TEST_ONLY substitution.** Existing source decode grant and Nov20 saved-release analytical decision are distinct. Recover actual direct user decision if issued; competent source/science owners must bind exact original country workload via U43. The pasted Browser proposed ruling is not itself a user decision. Do not request the same existing grant again. Preserve all DEFER/UNKNOWN, no routing inference from recorded response. A user permission does not adjudicate scientific premises.

### Exact provider seam (owner handoff; not supplied by this runner)

Existing source/science issuer and local retention owner deliver a private Python module (independent SHA256 pinned outside worker artifacts) with function:
```python
def bind_country(*, config, projection, receipt, source_read_request,
                 source_read_resolver, workload_host, workload_purpose,
                 preparation_dir, pin_path):
    # Retrieve actual independently issued NativeWorkload and CurrentDecisionResolver.
    # Return exact OriginalWaveIdentity, and a current retention check for this
    # host/purpose/receipt/projection/sidecar/pin path; check revocation each call.
    return workload, resolver, wave, retention_current
```
This is an interface, NOT an implementation of the issuer. Do not fill it by guessing. Independent issuance must pin the exact projection, catalog, U/E_pre roots, operation multiset, scientific permission, source permission, host and purpose. Use actual original operation supported by the qualified config and issuer. Prefer previously qualified Q103 recorded-code I03 if its exact country scope can be reissued; do not transplant saved full-wave decision. If the owner cannot provide the binding, report HOLD_MISSING_INDEPENDENT_ORIGINAL_WORKLOAD_RETENTION_PROVIDER; do not return physical construction as success.

Once competent owner supplies provider path/hash and exact original purpose, run:
```sh
umask 077
PREP="$BASE/ANVIL_SRC04_C11_PREPARATION_PRIVATE/country-8"
PIN="$BASE/ANVIL_SRC04_C11_PREPARATION_CUSTODY/country-8.json"
# Set PROVIDER, PROVIDER_SHA, PURPOSE to actual independently issued values.
auth=(--provider "$PROVIDER" --provider-sha256 "$PROVIDER_SHA" --workload-purpose "$PURPOSE"
      --private-output "$PREP" --pin-file "$PIN")
python -m tools.pyat_src04_original_preparation save "${args[@]}" "${auth[@]}"
# Custody owner independently receives pin + save receipt and verifies them.
# Set PIN_SHA and SAVE_RECEIPT_SHA from that custody, not by self-trusting discovered files.
python -m tools.pyat_src04_original_preparation restore "${args[@]}" "${auth[@]}" \
  --pin-sha256 "$PIN_SHA" --save-receipt-sha256 "$SAVE_RECEIPT_SHA"
```

Separate fresh processes mandatory. Start country 8 (435 rows), then the remaining countries only after exact original parity and measured resource costs; separate dirs/pins each. Maintain >=8GiB disk reserve and existing MainMac supervisor's <=6GiB sampled tree RSS cap; use existing supervisor, not unbounded process. Capture cold construction/restore wall/CPU/peak RSS, physical bytes, sidecar bytes, pin bytes, routing proof presence, exact release/replay + output census; separately compare independent direct physical counts under actual approved query semantics. No original respondent data, private grant, result preimages, pin preimages or DBs to GitHub. Keep raw SAV unavailable to this runner; no expanded archive or duplicated physical matrix. Do not claim all 13 families qualified merely from one query. S2-F publication, original grouped/constituent reuse, broader science and 35-wave adoption remain held.

## Source path / exact integration delta

R157 build_governed_c11_projection accepts exact country_row_ordinals with packed_routing; original ordinals retained and rules filtered before emitting incidence. No relabelled full wave. Original CountryWorkloadSession explicitly requires exact original wave and independent retention callback; U43 original admission unchanged and ordinary full envelope checks retained; no sourcefree fast admission or query cache promoted. Existing CountryReader, _CountryPreparation, I02 collector and native I03/I05/Batch reused. Original publish still refuses. All retained sidecar pins authenticate actual producer bytes and ABI.

Required negative controls: absent/denied/revoked/wrong-host/wrong-country decision, wrong source or receipt, wrong pin, changed config/projection, changed sidecar bytes, TEST_ONLY substitution, missing retention, original publish denial. Existing focused/fixture tests and exact subset comparison run in CI; original positive/negative proof and resource measurements must come from MainMac. The bridge itself is unqualified until executed at exact SHA. Do not remove guards to make a trial green. Return exact first refusal with owner and fix only that seam.
