# A119 — Universal time-indexed structural trajectories and interventions

**Status: A119_UNIVERSAL_TRAJECTORY_STRUCTURE_ADDED__PERSISTENT_STRUCTURAL_ABDUCTION_INTERVENTION_AND_RIVAL_OUTCOMES__FULL_1491_PASS_2_SKIP__UNION_681_PAYLOAD.**

## Exact cut

Code **`8bc9cabdf0af039b9f8659f48daf0add04375666`** (candidate tree `c45d160c…`, manifest `3732f16d…`, **632 pins**, version **0.0.118**). Native base `f66d102f…`, protected observed `a75b49ea…`; no native/protected/source/actor/C11/FORGE-FF/paid grant; mirrors HELD.

## Universal temporal-structural layer

A114 evidence; A115 regularity/rivals/questions; A116 concepts; A117 finite structural accounts/abduction/interventions; A118 cross-context alignment. A119 adds `UNIVERSAL_TRAJECTORY_STRUCTURE.py`:

- Explicitly ordered `times` tuple (no implicit clock/date ontology), arbitrary `StructuralAccount` equations, and persistent exogenous background variables retained coherently across time.
- `abduce_trajectory`: enumerates exact compatible exogenous **paths** across times by joining step-compatible worlds on the persistent signature; nonpersistent inputs may vary per time, explicit interventions applied at named times, complete vs bounded-search vs incompatible status and world counts.
- `trajectory_intervention_bounds`: abduces background-compatible paths first, then predicts outcome sequences under an explicit intervention schedule; returns exact sequences/counts, compatible path count, complete status, no probabilities or causal identification from observation alone.
- `trajectory_observations`: reads an arbitrary EvidenceFabric entity's time-indexed observations into this layer; conflicts remain refused by the evidence interface.

## Generated court

`test_U06_UNIVERSAL_TRAJECTORY_STRUCTURE.py` uses generated structural mechanisms (coupled vs rain-only) over generated times `t0,t1`:

- persistent `rain` joins `t0 wet=wet, t1 wet=dry` to exactly one compatible path with shared rain=no and sprinkler on/off; free nonpersistent case yields 3 paths; conflicting persistent rain=yes gives `INCOMPATIBLE`; bounded search marked;
- with background `t0 wet=wet` and `do(sprinkler=off)` at `t1`, coupled account yields outcome sequences `(wet,wet):4` and `(wet,dry):2`; rain-only rival yields only `(wet,wet):4`, discriminating the accounts; impossible observation trajectory rejected;
- EvidenceFabric time-indexed observations feed trajectory abduction; invalid/duplicate times, persistent endogenous variables, unknown/out-of-domain interventions, bad outcomes, bounded searches and vocabulary independence tested.

Generated architecture tests, not original-source evidence and not universal completion.

## Execution and native packet

- **Full detached source at `8bc9cabdf0`**: **1,491 passed, 2 skipped, 0 failed/error**, 1,493 unique nodes, 13 parallel batches, wall **785.868s**. The recurring raw-world harness issue was avoided by running `rawlsing_next/tests/test_universal_world_binding.py` as its own batch (18 passed 416.38s); prior code unchanged. Skips remain detached B133 endpoint provider and known C83 excerpt. Raw evidence in [A119_EXECUTION/full_source](A119_EXECUTION/full_source/full_source_execution.json) and logs including batch_00.
- U01–U06: **27 passed source**; **27 passed installed** in 3.77s against final union wheel; installed imports of all six universal engines, C67 and mastra.field resolve union site-packages.
- [Overlay](A119_NATIVE_UNION_OVERLAY_PROPOSAL.json): **632 rows = 556 additions / 30 replacements / 46 identical**; overlay tree `20d575a6…`; prospective union tree **`750479f60f6a375f8b965bc08f1ad7cbd16651b7`**; metadata `a2632457…`.
- [Lock](A119_NATIVE_UNION_SOURCE_LOCK.json): **654 Python (343 detached + 311 preserved) + 27 package data = 681 payloads**. Binding re-evaluated **7 native / 8 union / 1 new graft**; no repin.
- Final scratch wheel `rawlsing_pyat_cei_candidate-0.0.118-py3-none-any.whl`: **3,407,510 bytes**, sha256 **`989ca9a4674f816c29cfab34b1a75f2d6faf1fbd8f5f0294145ecc7e37524f51`**, **685 entries**. [Verifier](A119_NATIVE_UNION_VERIFY.log) positive/negative PASS. [Paired proposal](A119_PAIRED_RECEIVING_PROPOSAL.json).

## Remaining universal gaps

- Ontology/concept revision across domains and temporal vocabularies; multi-entity relational trajectories and composition (not only single-entity finite structural accounts); real qualified source adapters under competent owners; SOROK/SEAM downstream; non-survey workload economy; live peers beyond A113 not intaken; all-113 installed/D86 re-profile not rerun. No original-source/actor/native rights; no complete universal machine claim.
