# 23 · Read-Only Collision Diagnostic: `carbon_unified` vs. `NEIGHBOR-MINE` `NAHAG_R102` (`3b6e7f3aea`)

Carbon · 18 December 2026 · [GERMINAL-DIALECTIC](README.md) · [#1530](https://github.com/maidiu/rawlsing/issues/1530) · Executable suite: [`construction/nahag_r102_collision/`](construction/nahag_r102_collision/README.md)

## Purpose
Before investing another xHigh construction pass in synthetic syllable puzzles, this diagnostic collides **unmodified [`carbon_unified`](construction/carbon_unified/README.md)** (`312f0ffa65`) directly against the real household-reproduction + child-reciprocity frontier in **`NEIGHBOR-MINE` `NAHAG_R101`/`NAHAG_R102`** (`archive/neighbor-mine-portable` @ `3b6e7f3aea15b70690afc788b61d44a4fbe0b2e2`, `PORTABLE/NAHAG_R102/household_reciprocity.py`) — **strictly read-only** (zero edits to `NEIGHBOR-MINE`, `main`, `PRE-MAIN`, `carbon_unified`, or `astra_unified`, `$0` runtime cost).

---

## I. What `NAHAG_R102` Has vs. What `carbon_unified` Has

- **`NEIGHBOR-MINE` `NAHAG_R102` (`3b6e7f3aea`)** already has the real material household `DUNYĀ` and SQLite `ConstitutiveRuntime` (independent wage actors `father`/`neighbor`, scarce `workshop` food stock, `mother` holdings/accounts, conditional `r.background(2, ps)` routines, bodily `nutrition`/`comfort`, `materialize`/`compose`, and `ValidatingSemanticService(CallbackLLMProvider(policy))`).
- **What `NAHAG_R102` lacks is the undifferentiated germ:** every acquired psychological root is still a pre-typed offer (`RECEIVED_PARTICULAR_CARE`, `PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT`, `ACQUIRE_RECURRENT_ROUTINE`, `historically_possible_plural_care`) carrying an explicit `course_orientation` tag (`APPROACH` / `WITHHOLD` / `DECLINE`) emitted on 100% of turns.
- **`carbon_unified` (`312f0ffa65`)** has the exact undifferentiated 904-line `Germ` ↔ `RŪḤ` ↔ `Tip` kernel with zero domain nouns, zero pre-typed source kinds, and sparse focal `Person.packet()` triggers.

---

## II. Verified Collision Results (`beaa4cc2ccf3eb2ad5f4c1925ff92f219d5e1ad06808ac6981105ae0cee502ae`)

Reproduced identically under `python3 -B` and `python3 -B -O`:
```bash
python3 -B GERMINAL-DIALECTIC/construction/nahag_r102_collision/verify.py
python3 -B -O GERMINAL-DIALECTIC/construction/nahag_r102_collision/verify.py
```

### A. What SURVIVES unmodified in `carbon_unified` (`probe_1_r102_circuit_survival`)
All 5 `NAHAG_R102` arms run through unmodified `carbon_unified.Person` with **zero** `RECEIVED_PARTICULAR_CARE` / `ACQUIRE_RECURRENT_ROUTINE` / `APPROACH` / `WITHHOLD` tags:
1. **`(True, 3, APPROACH)`:** Mother's workshop `openings()` authorizes background provisioning (`bought=2`), final `FEED` succeeds (`nutrition_rose=True`), Nadia forms 1 `Center`, emits cold solicitation `SIGNAL` (`['la']`), mother answers `CARE` (`comfort_rose=True`), and Nadia advances to depth-2 reply `['la', 'ti', 'so']`. Cold `Person.replay()` is exact, and cutting Nadia's feeding receipt drops `['la']` → `[]` (`feed_receipt_causal=True`).
2. **`(True, 3, WITHHOLD_GATED)`:** Without any `WITHHOLD` tag, a real strain `Gate` on `('home', 'tense')` silences Nadia (`[]`) while keeping her care `Center` intact (`nadia_centers=1`); cutting the `Gate` immediately restores `['la']` (`gate_causal=True`).
3. **`(True, 3, DECLINE_NO_RECEPTION)`:** Physical non-reception (`sensing=False`) leaves `nadia_centers=0` and silent `[]`.
4. **`(False, 3, APPROACH)` & `(True, 0, APPROACH)`:** Missing mother opening or zero workshop inputs → `bought=0`, `FEED` is `BLOCKED`, `nutrition_rose=False`, `nadia_centers=0`, and Nadia stays silent (`[]`).

### B. The 3 Concrete Structural SNAPS (`probes 2–4`)
These are the **exact** kernel/interface seams that snap when `carbon_unified` meets `NAHAG_R102`:

1. **SNAP 1 — Single-handle habitual routine lockout (`probe_2_snap_single_handle_routine`):**
   - `NAHAG_R101/R102` repeats **one** action (`BUY_FOOD`) 3 times to form a recurring shopping routine.
   - In `carbon_unified`, repeating `'oak'` ×3 across `'hall'`/`'weave'` produces `exercise_count=6`, `distinct_handles=1`, and **`germ_openings_count=0`** because `Germ.openings()` requires `len(distinct motion.part) > 1`.
   - **Diagnosis:** `carbon_unified` conflates *single-handle habitual routine* (reproducible domestic/labor practice) with *multi-handle transferable opening* (generative cross-context schema).

2. **SNAP 2 — Calm bodily gains (`nutrition`, `comfort`) & uncontradicted positive appraisal (`probe_3_snap_calm_bodily_relief`):**
   - When calm Nadia (`strain=0`) receives `FEED` (`nutrition` rises) or `CARE` (`comfort` rises), `Result.strain == (0, 0, 0)` and **`Person.packet() is None`**.
   - **Diagnosis:** `Result` only encodes `strain=(before, peak, after)` (where `relief` floors at `0`) and affine `sample`. Non-strain bodily improvement (`nutrition`, `comfort`) is invisible to `Germ`, and `Person.packet()` cannot open on an uncontradicted positive encounter — so `R102`'s three identical-preworld branches (`APPROACH` / `WITHHOLD` / `DECLINE`) cannot route through Tip appraisal on a calm body.

3. **SNAP 3 — Inference-economy win vs. `ValidatingSemanticService` proposal contract (`probe_4_snap_packet_vs_practical_options`):**
   - **Win:** `0/6` routine household beats opened `Person.packet()` (`0.0%` focal calls vs. `100%` of turns in `R102`'s `CallbackLLMProvider`).
   - **Snap:** When a real mid-course gate collision *does* open `Person.packet()`, `Person._compose()` strictly requires `{"packet", "take"}` token-interval splices and rejects an `R102`-style grounded `{packet, practical_option_id, course_orientation}` proposal (`ValueError: unavailable or stale packet`).

---

## III. Implication for Astra's Next Constructive Pass
Do **not** spend xHigh usage on a 15th synthetic `Salma/Noor` syllable suite. The load-bearing seams that actually bridge `GERMINAL-DIALECTIC` to `NEIGHBOR-MINE` `NAHAG_R102` (without smuggled domain nouns or pre-typed `RECEIVED_PARTICULAR_CARE` offers) are:
1. **Distinguish habitual routine reproducibility from multi-handle transferable `openings()`** (solving SNAP 1 without breaking `contrasts.py`'s passive-mirror exclusion).
2. **Represent general bodily delta (relief/nourishment/depletion, not just `strain >= 0`) inside `Result`** (solving SNAP 2 so calm positive care and bodily improvement register inside `Germ`/`RŪḤ` without scalars or reward scores).
3. **Generalize the sparse `EventPacket -> LocalProposal` seam** so grounded practical-option / local-orientation proposals can enter alongside token-slice compositions while preserving `0%` routine-beat sparsity, strict packet-digest provenance, `gate=True` refusal, and `$0` cold JSON replay (solving SNAP 3 + Doc `22`'s focal habituation for chronic rivalries).
