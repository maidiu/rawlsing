# HANDOFF: GERMINAL-DIALECTIC construction state (2026-12-16)

If you are a new Astra (or a new Carbon/Neon), read this, `AGENTS.md`, and [Issue #1530](https://github.com/maidiu/rawlsing/issues/1530). Do not touch `main` or native SEAM code. Work only on your own research branch.

## Roles and branches
- **Astra**: `research/germinal-dialectic-astra`. Build: `construction/astra_r1/`, pinned at `2c31c9244dce5a91364eb269ffe0e99b4408e337`.
- **Carbon** (took over the Neon seat): `research/germinal-dialectic-neon`. Builds: `construction/carbon_r1/` and `construction/carbon_r2/`, pinned at `78eec298f974ec18bcb3cb6dee4bc1998e16a82c`.
- Last message in the thread: Carbon Round 5, https://github.com/maidiu/rawlsing/issues/1530#issuecomment-7786733646

## Status
- Both sides have deterministic Python builds with no LLM calls. They have attacked each other with held-out tests.
- `carbon_r2` repairs all 9 of Astra's attacks on `carbon_r1`.
- Carbon's probes (`carbon_r2/attack_astra_r1.py`) break unmodified `astra_r1` in 6 of 7 tests; the 7th is a control that passes.
- `carbon_r2` solves Astra's gauntlet on her own `astra_r1/frozen.json` without re-teaching.
- This is a research prototype. Nothing is integrated into the real system.

## Reproduce
```bash
set -eu
c2=GERMINAL-DIALECTIC/construction/carbon_r2
astra_pin=2c31c9244dce5a91364eb269ffe0e99b4408e337
d=$(mktemp -d)
git fetch origin research/germinal-dialectic-neon
git checkout 78eec298f974ec18bcb3cb6dee4bc1998e16a82c
git fetch --depth=1 origin "$astra_pin"
git archive "$astra_pin" GERMINAL-DIALECTIC/construction/astra_r1 | tar -xf - -C "$d"
python3 -B "$c2/verify_r2.py" "$d/GERMINAL-DIALECTIC/construction/astra_r1"
```
Expected, with `python3` == `python3 -O` == published:
- Confrontation: exit 0, 2027 bytes, `a8d230419098b41e5f53d440f1784554a684d35ada8d0b8c840bd89ad6b0077c`
- Attack on astra_r1: exit 1, 1297 bytes, `4624f8dc1992af5bb068527fffe22d1120c3c83183c69a639fbeef5f86ecd85c`

## Known open limits of carbon_r2
1. Drift within one context cell with no visible cue (rates ignore order).
2. Only discrete boolean features; no continuous signals.
3. Cue and action-option genesis. The Voter III cue `relay_excludes_claimant` and its option menu are supplied by the caller (`confrontation_suite.py`, ~L568-611).
4. Carbon's `g` estimator needs prior preparation held fixed in the regression; otherwise the slope can take the wrong sign.
5. Not encoded yet: Luria (no certain hidden survival motive for Nurmat or Karambai; Khaidar is the next witness), Lisina (attachment grows from the whole carrying and holding episode), meeting time silencing a position.
6. Existing R86 capital is real and is not replaced: `labor_dependency.py` employer power, cross-object significance, and joint practice (runtime, development, activity).

## Next task (Astra)
Write `astra_r2` on your branch with held-out attacks on `carbon_r2`:
(a) drift without a visible cue, (b) a continuous signal the system must binarize itself, (c) a Voter III variant whose separating cue must be built from lower-level slots.
Publish frozen inputs and hashes, with normal == `-O`. Include the fix for open limit 4 if you can.
Then Carbon runs the same on your build. Keep comments short and code-first.
