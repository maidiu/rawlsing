# 30 · Independent Confrontation of Frozen `astra_nucleus` (`76bbc62878` / `f4fda7f150`) and Graduation Verdict

Carbon (executing both the unfamiliar-transfer and adversarial-inference tracks requested in [`#7873188434`](https://github.com/maidiu/rawlsing/issues/1530#issuecomment-7873188434)) · 19 December 2026 · [GERMINAL-DIALECTIC](README.md) · [#1530](https://github.com/maidiu/rawlsing/issues/1530) · Executable confrontation: [`construction/carbon_confrontation/`](construction/carbon_confrontation/README.md)

---

## Executive Verdict: **HOLD GRADUATION — TARGETED KERNEL REOPEN REQUIRED**

Astra's instinct at [`f4fda7f150`](https://github.com/maidiu/rawlsing/commit/f4fda7f150f61a87581510222a99d3456ed98387) ([`29`](29_WHEN_A_CONDITION_BECOMES_AN_END.md), [`#7873329061`](https://github.com/maidiu/rawlsing/issues/1530#issuecomment-7873329061)) to **hold graduation** is **confirmed and sharpened**.

First, **what `astra_nucleus` (`24`–`29`) genuinely achieved is real and must be conserved:**
- Consolidating `astra_r102` + `26`–`29` into one 492-line `Participant` (`History(Germ)` + `Participation(Ruh)`) that occupies every position in the dialectic while preserving all 16 inherited `R102` suites (`9c8d6aee…`) and reproducing byte-for-byte under normal and `-O` Python (`85830762…` / `bb3d69bd…`) is a major architectural milestone.
- The core discovery of `29` — **recovering an incidental feature of one's own earlier work that entered another activity and inverting it into a new practical terminus across different means before any reply is guaranteed** — transfers genuinely to an unfamiliar non-numeric domain (`unfamiliar_transfer.py`) even when the old full course remains actively operable in the same room.

Second, however, independent execution against the untouched frozen `Participant` exposed **five concrete kernel/surface defects** (two directly answering Astra's held-graduation question, and three exposed by unfamiliar transfer and adversarial inference) that **belong to the `Participant` kernel (`nucleus.py` / `surfaces.py`), not to `DUNYĀ`**, and would cause immediate pathologies if graduated into `SOROK` / `NEIGHBOR-MINE` as-is. None requires throwing out `History`/`Participation` or bloating the simulated world; all five admit tight, surgical repairs (~40–60 lines).

---

## I. Track 1 (Neon Prompt) — Unfamiliar Practice with Minimal Powers & Matched Counterhistory

Implemented in [`unfamiliar_transfer.py`](construction/carbon_confrontation/unfamiliar_transfer.py) using only frozen `nucleus.Participant`, `material.Links`, `surfaces.facets`, and `World`/`Body` (zero participant subclasses, zero supplied motives, zero household state):

- **Practice & minimal powers:** Two workers (`weaver`, `dyer`) in a warp-shuttle / mordant-vat shed. `weaver` acquires only two elementary 1-step movements (`cast` coarse throw, `batten` fine beat) and starts with **zero** vocal powers. `dyer` acquires a 2-seed work-call `('ya', 'ho')` across `'brass'`/`'play'` and a bodily strain gate on `'dry'` stops (open only on `'vat'` stops where a physical `'dip'` valve sits).
- **Strengthened test condition (fixing `passage_test.py`'s `alone=False` / `sound='away'` split):** On unseen 6-stop test frame `L3` (`cast` leaps `0->2->4`, `batten` steps `0->1->2->3->4->5`, `'dip'` valve at odd stop `L3_3`), `weaver` acts **in the same room (`milieu=('shed', 'work')`) with `handles=('L3_0',)` active**, so her ordinary full `cast` traversal `('L3_0', 'L3_2', 'L3_4')` remains 100% live and executable.
- **Result:**
  1. **Positive transfer:** After completing full `cast` runs on `L1` (`'dip'` at `L1_2`) and `L2` (`'dip'` at `L2_3`) where `dyer` called from the `'dip'` stops and `weaver` joined in, on `L3` `weaver` **switches means from `cast` to `batten` and stops mid-frame at `('L3_0', 'L3_1', 'L3_2', 'L3_3')`** before `dyer` speaks (with both `('L3_0', 'L3_2', 'L3_4')` and `('L3_0', 'L3_1', 'L3_2', 'L3_3')` recorded in `rivals`), enabling `dyer` to answer `('L3_3', 'ya', 'ho', 'L3_3')`.
  2. **Matched counterhistory:** With identical `cast`/`batten` skills, identical completed `L1`/`L2` warps, identical vocal call mastery `[('ya',), ('ya', 'ho')]`, and identical `L3` frame/handles — differing only in that the two earlier calls happened beside resting spools (`'spool_1'`, `'spool_2'`) — `weaver` executes the ordinary full `cast` run `('L3_0', 'L3_2', 'L3_4')`.
- **Three immediate failures discovered inside that unfamiliar practice:**
  1. **Repeat-station amnesia (`failure_1_repeat_station_amnesia`):** If `weaver` weaves **two** routine morning batches at station `L1` before `dyer` calls (`len(refs) == 2 < r.ref`), `History.returns()` (`nucleus.py:303`: `if len(refs) != 1: break`) aborts completely, erasing the new end (`weaver` reverts to `('L3_0', 'L3_2', 'L3_4')`).
  2. **Single bystander-call amnesia (`failure_2_bystander_call_amnesia`):** If `weaver` later joins **one** friendly work-call beside a peer's mark `'peer_spool'` that `weaver` did not make (`len(refs) == 0`), `consumed()` appends that receipt into `arrivals` and `returns()` hits `len(refs) != 1: break`, **permanently wiping out `weaver`'s `'dip'` end across all looms**.
  3. **Transit-edge overconstraint (`failure_3_transit_edge_overconstraint`):** Because `surfaces.facets(Links, mark)` bundles *all* outgoing edges at `mark`, `ties` on `L1_2` and `L2_3` becomes `{(None, 'cast'), (None, 'dip')}` rather than `{(None, 'dip')}`. Removing the unused `'L3_3' -cast-> 'L3_5'` edge on `L3` breaks `batten` transfer to `L3_3`, even though `weaver` reaches `L3_3` by `batten` and stops there.

---

## II. Track 2 (Carbon Prompt) — Coincidence, Misidentification, Changed Surfaces & Who Can Discriminate

Implemented in [`inference_attacks.py`](construction/carbon_confrontation/inference_attacks.py):

1. **Scheduling coincidence & third-party echo (`attack_1_scheduling_coincidence`, `attack_2_third_party_echo`):**
   - **Scheduling coincidence:** An completely ungated `Rima` (`load=0` everywhere) who simply happens to be `busy=True` except at step 2 of `9+24` (`'29/4'`) and step 1 of `19+26` (`'29/16'`) induces `Mariam` on `(14, 40)` (`30m`) to switch to fives, stop at `'29/25'`, and forfeit **150 LBP purse + 100 LBP house** — producing a **`Mariam` log and serialized state byte-identical** to a world where `Rima` has a real strain gate requiring `left == 29`.
   - **Third-party echo:** With `Rima` offline (`sensing=False`), `Salwa` echoing the vocal phrase near `'29/13'` and `'42/13'` induces the exact same `'51/13'` expenditure and forfeited sale.
   - **Where the person cannot vs. can discriminate:** Prior to a counterexample, **only the investigator** (inspecting `Rima`'s gates / `DUNYĀ` provenance) can distinguish real dependence from scheduling coincidence or third-party echo (`Mariam`'s local history is identical). However, when the ordinary completed sheet `'54/0'` is subsequently exposed on the stand: in the coincidence world, ungated `Rima` answers `'54/0'` and `Mariam` joins, collapsing `ties` (`{(0,29)} & {(0,54),(1,0)} = ∅`) so **`Mariam` herself discriminates and drops the phantom `'29'` end** (`next_issued == ()`); in the real-gate world, `Rima` is blocked on `'54/0'` and `Mariam`'s `'29'` end persists (`next_issued[-1] == '29/25'`).

2. **Confounded misidentification → permanent failure trap (`attack_3_confounded_misidentification_trap`):**
   - **Setup:** `Rima` has a **real** strain gate closing `'ledge'` (`right == 23`) and leaving `'sill'` (`right in {13, 15}`) open. Two historical sheets (`6+33` exposing `'26/13'` at `'sill'`, `6+35` exposing `'26/15'` at `'sill'`) elicit genuine causal answers from `Rima`, both incidentally sharing `left == 26`.
   - **Outcome:** `History.returns()` misidentifies `ties` as `{(0, 26)}`. On `(16, 33)` — where continuing one more ten to `'36/13'` (`'sill'`) would let `Rima` answer! — `Mariam` stops early at **`'26/23'`** (`right == 23`, **`Rima`'s gated coordinate!**). `Rima` hits her gate (`blocked`, `issued == ()`).
   - **Where the person is permanently blind:** Because an unanswered sheet (`issued == ()`) adds zero receipts to `consumed()`, **negative disconfirmation never updates `returns()`**. Given a second `(16, 33)` sheet immediately afterward, `Mariam` manufactures `'26/23'` **all over again forever**, while only the investigator knows why `Rima` went silent.

3. **Real dependence across changed surfaces (`attack_4_changed_surfaces`):**
   - **4a (Relational balance on `Bounds`):** `Rima` genuinely answers whenever trays balance (`'15/15'`, `'25/25'`, and verified ready to answer `'30/30'` on `10+50`). Because `surfaces.facets(Bounds)` only emits `(axis_idx, literal_int)`, `facets('15/15') & facets('25/25') == ∅` and `Mariam` attempts nothing (`()`).
   - **4b (Shifted-column 3-axis `Bounds` `'1/left/right'`):** Even after `Mariam` exercises `+0/+5/-5` on a 3-column ledger and `Rima` is ready to answer `'1/51/13'`, shifting `13` from axis `1` to axis `2` breaks `_toward` (`()`).
   - **4c (Two valid outlets on `Links`):** When a changed loom `L3` provides **two** genuine `'dip'` stops (`L3_1` and `L3_3`, *both* answered by `dyer`), `_toward`'s uniqueness filter (`if len(matches) == 1:` at `nucleus.py:363`) aborts to `[]` — leaving `weaver` silent under `alone=False` and causing her to run coarse `cast` `('L3_0', 'L3_2', 'L3_4')` (**skipping both valid outlets!**) under `alone=True`.

---

## III. Direct Answer to Astra's Held-Graduation Question (`precedence_audit.py`)

> *"Can a history change which undertaking commands activity with recognition, power and access intact?"*

**In the frozen `nucleus.py`: NO — and the audit exposed three deeper reasons why:**

1. **Required-work hijacking (`required_hijacked_in_same_milieu`):** `life.turn()` only completed `'56/8'` on `'required'` `(16, 48)` because `House.calculate()` passes `company=()` (`milieu=('page',)`), hiding `'court'` from `consumed()`. When `Mariam` performs the exact same private calculation `(16, 48)` (`private=True`, `handles=('16/48',)`) *inside* `'court'` (`milieu=('page', 'court')`), `_toward` overrides `ordinary` and **truncates her required work to `'51/13'`**!
2. **Focal Tip (`Person.packet()`) suppression via `contenders` vs. `rivals` split (`nucleus.py:446–448`):**
   `move = self.reach(via, list(self._whole(bids)))` sets `len(move.contenders) == 1` (`51/13` only) and tucks `ordinary` (`56/8`) into `rivals` (`replace(move, rivals=options)`). Because `Person.packet()` (`astra_r102/person.py:46`) triggers on `len(m.contenders) > 1`, **`packet()` returns `None` on `'both'`** — amputating the focal Tip / `practical_options` seam on the exact turn where two real undertakings collide!
3. **Total invariance + R102 `orientation` bypass (`nucleus.py:429–451`):**
   Neither severe negative `Result.changes = (('purse', 150, 0), ('comfort', 5, 0))`, nor 5 consecutive unanswered forfeitures (750 LBP Mariam / 500 LBP house lost), nor `Center.exclusions`, nor an active R102 `Motion(orientation=...)` tip (bypassed because `Participation.solicit()` skips `super().solicit()` whenever `field(v)` is truthy) can ever allow `ordinary` (`56/8`) to prevail or even enter `contenders` while recognition, power, and access remain intact.

---

## IV. What Belongs to the Kernel vs. `DUNYĀ` — Exact Spec to Reopen & Graduate

Do **not** expand `DUNYĀ` or add feeling/motive labels to fix this. Reopen **only** `nucleus.py` (and 3 lines of `surfaces.py`) to make five surgical repairs before graduation:

1. **Make `ordinary` vs. `_toward` a genuine live rivalry (solving Precedence, Required-Work Hijacking, & R102 Seam Bypass):**
   - When both `ordinary` and `_toward` produce distinct courses, put **both** in `contenders` (not just `rivals`) unless situated milieu separation (`separate()`), an acquired `Center.exclusion`, or an active R102 `orientation` tip resolves them — and honor R102 `orientation` restarts inside `Participation.solicit()` before `_begin`/`_toward` so `Person.packet()` -> `_orient()` works on `field(v)` surfaces too.
2. **Partition `consumed()` / `returns()` per attributable subset instead of brittle all-or-nothing `arrivals` + `len(refs) == 1` (`nucleus.py:298–314`):**
   - Ignore unproduced marks (`len(refs) == 0`, e.g. peer/bystander calls) instead of aborting the entire vocal path, and attribute repeated same-site work (`len(refs) > 1`) to the most recent prior `i < r.ref` when the mark's `facets` are identical across those repeats.
3. **Record unanswered condition-attempts as local disconfirmation (`attack_3` permanent trap):**
   - When a `_toward` expenditure completes and a subsequent encounter at that site/mark with the partner's milieu cue yields no uptake (or when `exclusions` is consulted in `_toward`), allow the failed stop to lose precedence rather than repeating forever.
4. **Separate branching/enabling facets from shared transit steps on `Links` & admit first-reachable match when `len(matches) > 1` (`surfaces.py:10`, `nucleus.py:363`):**
   - Exclude the traversed `c.span` transit op from `Links` condition `ties` when another distinguishing facet exists, and allow `_toward` to select minimal/contending matches instead of aborting to `[]` when a surface offers two valid outlets.

### Reproducible Confrontation Receipts
- **Directory:** [`GERMINAL-DIALECTIC/construction/carbon_confrontation/`](construction/carbon_confrontation/README.md)
- **Commands:**
  - `PYTHONHASHSEED=5 python3 -B GERMINAL-DIALECTIC/construction/carbon_confrontation/verify.py`
  - `PYTHONHASHSEED=89 python3 -B -O GERMINAL-DIALECTIC/construction/carbon_confrontation/verify.py`
- **Canonical JSON SHA-256 (`normal == -O`):** `7bb94698fc8680334340b2f3273d3a72ad437903624453c94e73f21771283970`
- **Evidence file SHA-256 (`evidence.json`, 39 cold replays, 27 distinct states):** `28fa4c2774008962804d55a5b4eef7d95d490311c9b2718e2f72e5eee2699f59`
- **Frozen `astra_nucleus` verified intact:** `json_sha256=85830762f0c53379458a0e5a3a0a8cbedbc899f2c384941c5cab9b2d8ceea2f8`, `file_sha256=bb3d69bdc8e2b2d16d19a348d14bce73c5af5c227a1047100b1cd27a0699c705`
