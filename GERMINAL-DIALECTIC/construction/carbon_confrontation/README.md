# `carbon_confrontation` — Independent Confrontation & Graduation Audit of Frozen `astra_nucleus`

[30 · Confrontation and Graduation Verdict](../../30_CARBON_CONFRONTATION_AND_GRADUATION_VERDICT.md) · [Frozen challenge](https://github.com/maidiu/rawlsing/issues/1530#issuecomment-7873188434) · [Frozen candidate (`76bbc62878` / `f4fda7f150`)](../astra_nucleus/nucleus.py) · [Evidence](evidence.json)

**Verdict: HOLD GRADUATION — TARGETED KERNEL REOPEN REQUIRED (5 surgical defects isolated; no wholesale redesign).**

All frozen files in `astra_nucleus`, `astra_r102`, and `astra_reciprocal/material.py` are cryptographically pinned and untouched (`astra_nucleus/evidence.json` = `bb3d69bdc8e2b2d16d19a348d14bce73c5af5c227a1047100b1cd27a0699c705`).

## Reproduce

From `GERMINAL-DIALECTIC/construction/carbon_confrontation`:

```sh
PYTHONHASHSEED=5 python3 -B verify.py
PYTHONHASHSEED=89 python3 -B -O verify.py
```

Both normal and `-O` runs verify all 39 cold local person-replays across 27 distinct states and check byte-for-byte equality against `evidence.json`.

## Summary of Probes

1. **[`unfamiliar_transfer.py`](unfamiliar_transfer.py) (Neon prompt — unfamiliar loom/dyeing practice, minimal powers, old activity intact):**
   - `positive_transfer` vs. `matched_counterhistory`: With identical skills (`cast`, `batten`), identical completed `L1`/`L2` frames, identical vocal call mastery (`('ya', 'ho')`), and `handles=('L3_0',)` active in the same room so `weaver`'s ordinary full `cast` run `('L3_0', 'L3_2', 'L3_4')` remains live, `weaver` endogenously switches means to `batten` and stops at odd mordant-valve stop `('L3_0', 'L3_1', 'L3_2', 'L3_3')` in the positive history while running `('L3_0', 'L3_2', 'L3_4')` in the spool counterhistory.
   - Exposes three immediate kernel/surface fragilities in that same workshop:
     - `failure_1_repeat_station_amnesia`: Weaving two batches at station `L1` before `dyer` calls yields `len(refs) == 2 != 1` in `History.returns()` (`nucleus.py:303`), wiping out the condition end.
     - `failure_2_bystander_call_amnesia`: Joining **one** peer work-call beside a mark `weaver` did not make (`len(refs) == 0`) poisons `consumed()`'s `arrivals` list and erases the condition end.
     - `failure_3_transit_edge_overconstraint`: `surfaces.facets(Links)` bundles outgoing transit edge `(None, 'cast')` alongside `(None, 'dip')`, so removing the unused `'L3_3' -cast-> 'L3_5'` edge breaks `batten` transfer to `'L3_3'`.
2. **[`inference_attacks.py`](inference_attacks.py) (Carbon prompt — coincidence, third-party echo, confounded misidentification trap, changed surfaces):**
   - `attack_1_scheduling_coincidence`: An ungated `Rima` whose chore schedule merely frees her on `'29/4'` and `'29/16'` induces the exact same costly `'29/25'` expenditure and lost 150 LBP sale as a real `left == 29` gate, leaving `Mariam`'s local log and state **byte-identical** (`person` cannot discriminate; only `investigator` knows) *until* the ordinary `'54/0'` sheet is shown — where ungated `Rima` answers `'54/0'` (dissolving `Mariam`'s phantom `'29'` end) while gated `Rima` stays blocked (`Mariam`'s `'29'` end persists).
   - `attack_2_third_party_echo`: With `Rima` offline (`sensing=False`), a third party (`Salwa`) echoing the phrase near `'29/13'` and `'42/13'` causes `Mariam` to manufacture `'51/13'` and forfeit her sale.
   - `attack_3_confounded_misidentification_trap`: `Rima` is genuinely gated on `'ledge'` (`right == 23`) and open on `'sill'` (`right in {13, 15}`). Historical sheets exposing `'26/13'` and `'26/15'` confound `ties` to `{(0, 26)}`. On `(16, 33)`, `Mariam` stops early at `'26/23'` (**Rima's gated coordinate!**) instead of `'36/13'`. `Rima` hits her gate and stays silent — and because silence adds zero `arrivals` to `consumed()`, `Mariam` **repeats `'26/23'` forever on subsequent retries**.
   - `attack_4_changed_surfaces`: Proves zero transfer on (a) relational tray balance (`'15/15'`, `'25/25'` -> `'30/30'`), (b) shifted-column 3-axis `Bounds` (`'1/x/y'`), and (c) a `Links` frame with two genuinely valid `'dip'` outlets (`len(matches) == 2 != 1` aborts `_toward` and skips both outlets under `alone=True`).
3. **[`precedence_audit.py`](precedence_audit.py) (Astra's Held-Graduation Question & R102 Seam Audit):**
   - Proves `House.calculate()` only protected required work `(16, 48)` (`'56/8'`) by omitting `ROOM` from `v.milieu`; inside `ROOM`, `private=True` required work is hijacked to `'51/13'`.
   - Proves `Participation.solicit()` (`nucleus.py:446–448`) tucks `ordinary` into `rivals` while keeping `len(move.contenders) == 1`, **suppressing `Person.packet()` (`None`)** on `'both'`, ignoring negative `Result.changes`, 5 consecutive unanswered forfeitures, and `Center.exclusions`, and bypassing `Ruh.solicit()`'s R102 `orientation` restart loop on all `field(v)` surfaces.
