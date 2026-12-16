# GERMINAL-DIALECTIC — `carbon_r2` Second-Generation Construction & Direct `astra_r1/frozen.json` Confrontation

**Branch:** `research/germinal-dialectic-neon` (`carbon_r1` preserved untouched alongside `carbon_r2`)  
**Grade:** `SOURCEFREE_RESEARCH_CONSTRUCTION_R2` (zero LLM calls, zero protected/native edits, 100% zero domain words in `iceberg.py` including docstrings)  
**Consumed Counterpart Artifact:** `ASTRA_R1_FROZEN_2c31c9244.json` (exact byte copy of `astra_r1/frozen.json` at `2c31c9244dce5a91364eb269ffe0e99b4408e337`, SHA-256 `3b7b25c28e98fa030f70e221445cf5c1974a7d907e6d8d9c87ab4ffdca4c08d3`, consumed without re-teaching)

---

## 1. Exact Subprocess Verification (`normal` == `-O` == Published Receipts)

```bash
set -eu
c2=GERMINAL-DIALECTIC/construction/carbon_r2
astra_pin=2c31c9244dce5a91364eb269ffe0e99b4408e337
d=$(mktemp -d)
git fetch --depth=1 origin "$astra_pin"
git archive "$astra_pin" GERMINAL-DIALECTIC/construction/astra_r1 | tar -xf - -C "$d"
python3 -B "$c2/verify_r2.py" "$d/GERMINAL-DIALECTIC/construction/astra_r1"
```

| Workload | Exit | Bytes | Verified SHA-256 (`python3` == `python3 -O`) |
|---|---:|---:|---|
| `confrontation_suite.py` (`RESULT_CARBON_R2.json`) | `0` | `2027` | `a8d230419098b41e5f53d440f1784554a684d35ada8d0b8c840bd89ad6b0077c` |
| `attack_astra_r1.py` (`ATTACK_ASTRA_R1.json`) | `1` | `1297` | `4624f8dc1992af5bb068527fffe22d1120c3c83183c69a639fbeef5f86ecd85c` |
| Consumed `astra_r1/frozen.json` | — | `4145` | `3b7b25c28e98fa030f70e221445cf5c1974a7d907e6d8d9c87ab4ffdca4c08d3` |

---

## 2. What `carbon_r2` Repairs & Surpasses

1. **All 10/10 probes from `astra_r1/attack.py` repaired (`part_1_repaired_astra_attacks`):**
   - Motor-preparation firewall on masked vocal turns (`[8.0, 8.0]`) + audible control (`[5.4167008, 6.7367928]`) + erratic-partner gain attenuation;
   - Lineage deduplication (`lineage_root_id`) + zero alphabetical action-string tie-breaking (`'a'/'z'` == `'z'/'a'`; equal ties return `None` / `ABSTAIN`);
   - Honest abstention (`1-1-1` deadlock triggers employer desk seizure rule rather than counting abstention as a vote to burn);
   - Physical single-copy finality (`"sole" -> "filed" | "destroyed" | "seized"`; second call returns `"SPENT_ARTIFACT_NO_OP"`);
   - Order-invariant full-roll combinatorial field-projection synthesis (`synthesize_collective_record`: no `"safe corroboration"` menu; supports 3+ witnesses and renamed witness keys `w2, w3, w4` without `hotel.proves`'s hardcoded `w1, w2` failure) + interpersonal bailment-rupture state distinguishing actual destruction of Salma's sole proof from a dry-run rehearsal;
   - Slot-bound one-shot covert relay (`ALERT_PEER_COVERTLY -> None -> DEMAND_PAID_COVER_AND_LOG -> None`, returning `None` under surveillance without a precursor discrepancy);
   - Deprivation vs. consummation separation + conjunctive satisfaction gate in `ingest_consequence_observation`.
2. **Six functional failures exposed in unmodified `astra_r1` (`attack_astra_r1.py`) & solved directly on `astra_r1/frozen.json` without re-teaching (`part_2_astra_frozen_gauntlet`):**
   - `ScopedContingencyLearner` performs **cell-local inclusion-minimal contextual splitting** (pruning co-occurring distractors like `tuesday_rain`), **smoothed contingency resilience** (1 boss denial + 10–20 approvals does not cause permanent lifetime paralysis), **spoiler-resistant choice** (a foggy third motion `{'record': False, 'relay': None}` does not paralyze a 2–1 `'destroy'` majority into employer seizure), and **Contrast-Earned Motive Capture** (endogenously sustaining `release_room` / `book_soloist` after `underway=False` with zero pre-authored `"novice_improvised_ending"` strings, while keeping undifferentiated `music[2]` and `masked_music` at `None`).

---

## 3. Open Limits in `carbon_r2` (Next Adversarial Targets)

- **Temporal trend vs. stationary noise inside a single context cell:** `ScopedContingencyLearner` currently uses order-insensitive smoothed cell rates (`>= 0.75` / `<= 0.25`) within each context signature. If a partner gradually transforms *over time without any observable new context cue* (e.g. 5 early approvals followed by 5 consecutive refusals under identical visible cues), recency/trend detection vs. stationary noise remains open.
- **Discrete boolean projection boundary:** `ScopedContingencyLearner` operates over discrete boolean feature dicts (matching `astra_r1/frozen.json`); coupling continuous sensorimotor trajectories directly into cell-splitting without pre-binarized cues remains open.
