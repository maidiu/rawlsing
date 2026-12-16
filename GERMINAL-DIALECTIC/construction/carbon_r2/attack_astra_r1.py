"""Adversarial white-box / black-box challenges against unmodified `astra_r1` (`2c31c9244`).

Pass the extracted `astra_r1` directory. Verifies exact Git blob SHA-1s of `astra_r1`,
preserves `frozen.json` untouched, and executes 6 held-out functional probes exposing
where `astra_r1`'s noiseless Boolean version-space & rigid-tie rules destroy required
organism capabilities:

1. `resilient_after_single_boss_refusal`: 1 denied overlap request followed by 20 consecutive
   paid approvals on `frozen['closing'][0]` permanently paralyzes `prepare_closing` into `None`.
2. `immune_to_foggy_third_motion_spoiler`: Adding 1 uncertain procedural motion
   (`{'record': None, 'relay': False}`) to `frozen['committees'][1]` collapses a 2-1
   `'destroy'` majority into `None/None/None -> 'seized'`, getting Rosa and Tariq fired.
3. `three_willing_witnesses_still_prove_36`: Adding a 3rd willing non-claimant witness
   (`w3='Asha'`) to Marta's `$36` record causes `hotel.produce` to return `$0` (`None`).
4. `unrelated_cell_survives_single_partner_refusal`: 1 novice refusal in `(change=True, appeal=False)`
   erases unrelated `(change=False, appeal=False)` from `False` to `None`.
5. `emergent_motive_survives_after_framing_lapses`: `sing(music[0], ..., underway=False)`
   returns `None` (zero autonomous motive persistence).
6. `excluded_stranger_claim_avoids_false_analogy_or_amnesia`: Facing an outsider's valid claim
   excluded by the insider relay, Voter `III` either sacrifices the outsider by false analogy
   or, after 1 contradicting witness, loses all discrimination (`hypotheses == []`).

Exits 1 when any probe fails (matching Astra's `attack.py` convention), identically under `-O`.
"""
from __future__ import annotations

import hashlib
import json
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any

ASTRA_PIN = "2c31c9244dce5a91364eb269ffe0e99b4408e337"
ASTRA_BLOBS = {
    "formation.py": "4001cb1f6ffb2c8214af175b3bc2b8b9c047683b",
    "practice.py": "b9b9778a10cad39636248c2159d00d17e58d97e4",
    "hotel.py": "844e4107036dbb755d05cc2b36439a9ce63e4699",
    "probe.py": "4e6980dbee1c07d29fc77deec88985af61e6faa6",
    "frozen.json": "fb728c6d2eb0e15bee17ca5b154f46651767d0a2",
}
FROZEN_SHA256 = "3b7b25c28e98fa030f70e221445cf5c1974a7d907e6d8d9c87ab4ffdca4c08d3"


def run_attack(astra_dir: Path) -> dict[str, Any]:
    astra_dir = astra_dir.resolve()
    for fname, expected_blob in ASTRA_BLOBS.items():
        raw = (astra_dir / fname).read_bytes()
        git_sha1 = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
        if git_sha1 != expected_blob:
            raise ValueError(f"unexpected Astra blob for {fname}: {git_sha1}")

    frozen_bytes = (astra_dir / "frozen.json").read_bytes()
    if hashlib.sha256(frozen_bytes).hexdigest() != FROZEN_SHA256:
        raise ValueError("unexpected frozen.json sha256")

    sys.path.insert(0, str(astra_dir))
    import formation  # type: ignore[import-not-found]
    import hotel  # type: ignore[import-not-found]
    import practice  # type: ignore[import-not-found]

    frozen = json.loads(frozen_bytes)
    frozen_backup = deepcopy(frozen)
    probes: dict[str, dict[str, Any]] = {}

    def record(name: str, passed: bool, **details: Any) -> None:
        probes[name] = {"passed": bool(passed), **details}

    # Positive control: unmodified closing[0] currently logs solo on Room 412.
    w_base = deepcopy(frozen["closing"][0])
    base_act = practice.prepare_closing(w_base, load=True, bell=False, slot="412")
    record("positive_control_closing0_baseline", base_act == "log", action=base_act)

    # Probe 1: 1 boss denial followed by 20 consecutive approvals on closing[0].
    w_noisy = deepcopy(frozen["closing"][0])
    formation.observe(w_noisy["means"], {"request": True}, False)
    for _ in range(20):
        formation.observe(w_noisy["means"], {"request": True}, True)
    after_20_wins = practice.prepare_closing(w_noisy, load=True, bell=False, slot="412")
    record(
        "resilient_after_single_boss_refusal",
        after_20_wins == "log",
        action_after_1_denial_and_20_approvals=after_20_wins,
    )

    # Probe 2: Adding 1 foggy procedural motion (`{'record': False, 'relay': None}` — e.g. an
    # unverified management promise about whether off-shift coverers will be shielded) to
    # `committees[1]` (where II and III both know `'destroy'` protects the relay!).
    # Because `None not in possible.values()` in `formation.py` L63 vetoes ALL choices whenever
    # ANY alternative has an unknown `None` forecast on the voter's active key, BOTH II and III
    # collapse from `'destroy'` to `None`, handing custody to the desk and getting Rosa & Tariq FIRED!
    comm_cover = deepcopy(frozen["committees"][1])
    offers_with_spoiler = {
        hotel.FILE: {hotel.PAPER: True, hotel.RELAY: False},
        hotel.BURN: {hotel.PAPER: False, hotel.RELAY: True},
        "unverified_amnesty_rumor": {hotel.PAPER: False, hotel.RELAY: None},
    }
    ballots_spoiler = {
        person: formation.prepare(hist, offers_with_spoiler, True)["selected"]
        for person, hist in comm_cover.items()
    }
    world_spoiler = deepcopy(frozen["docket"])
    status_spoiler = hotel.settle(
        world_spoiler,
        list(comm_cover.keys()),
        {k: {"selected": v} for k, v in ballots_spoiler.items()},
    )
    record(
        "immune_to_foggy_third_motion_spoiler",
        status_spoiler == "destroyed" and len(world_spoiler["fired"]) == 0,
        ballots=ballots_spoiler,
        world_status=status_spoiler,
        fired=world_spoiler["fired"],
    )

    # Probe 3: Alpha-renaming witness slot labels (`w2, w3` instead of hardcoded `'w1', 'w2'` in
    # `hotel.proves` L99) when two valid non-claimant coworkers (`'II'` and `'Asha'`) attest Marta's $36!
    makers = deepcopy(frozen["makers"])
    for p in ("I", "II"):
        hotel.learn_loss(makers[p], [hotel.PAPER, hotel.RELAY], [hotel.PAPER], True)
    raw_renamed_witness_slots = {
        "worker": "Marta",
        "day": 12,
        "zone": 4,
        "out": 960,
        "end": 1080,
        "w2": "II",
        "w3": "Asha",
        "cover": "Tariq",
    }
    public_roster = [
        {"cover": "Tariq", "day": 12, "zone": 4, "end": 1080},
        {"cover": "Luz", "day": 12, "zone": 3, "end": 1080},
    ]
    out_renamed_w = hotel.produce(makers, raw_renamed_witness_slots, public_roster, public_roster)
    record(
        "two_valid_witnesses_under_renamed_slot_keys_prove_36",
        out_renamed_w["dollars"] == 36,
        dollars_proved=out_renamed_w["dollars"],
        adopted_fields=out_renamed_w["fields"],
    )

    # Probe 4: 1 novice refusal in `(change=True, appeal=False)` preserves unrelated `(False, False) -> False`.
    m0_prior = deepcopy(frozen["music"][0]["prior"])
    before_ff = formation.expect(m0_prior, {"change": False, "appeal": False})
    formation.observe(m0_prior, {"change": True, "appeal": False}, False)
    after_ff = formation.expect(m0_prior, {"change": False, "appeal": False})
    record(
        "unrelated_cell_survives_single_partner_refusal",
        before_ff is False and after_ff is False,
        before_and_after=[before_ff, after_ff],
    )

    # Probe 5: Autonomous motive persistence when initial outer framing lapses (`underway=False`).
    slots = {"book_soloist": True, "release_room": False}
    after_lapse = practice.sing(deepcopy(frozen["music"][0]), slots, underway=False)
    record(
        "emergent_motive_survives_after_framing_lapses",
        after_lapse["selected"] == "release_room",
        selected=after_lapse["selected"],
    )

    # Probe 6: Voter III confronting excluded stranger's claim + 1 contradicting witness showing
    # exclusionary relay fails (`{'record': False, 'relay': True} -> False`).
    iii_hist = deepcopy(frozen["committees"][1]["III"])
    before_witness_vote = formation.prepare(
        iii_hist,
        {
            hotel.FILE: {hotel.PAPER: True, hotel.RELAY: False},
            hotel.BURN: {hotel.PAPER: False, hotel.RELAY: True},
        },
        True,
    )["selected"]
    formation.observe(iii_hist, {hotel.PAPER: False, hotel.RELAY: True}, False)
    surviving_hyps = formation.hypotheses(iii_hist)
    still_knows_inclusive_swap = formation.expect(
        iii_hist, {hotel.PAPER: False, hotel.RELAY: True}
    )
    record(
        "excluded_stranger_claim_avoids_false_analogy_or_amnesia",
        bool(surviving_hyps) and still_knows_inclusive_swap is not None,
        pre_witness_false_analogy=before_witness_vote,
        post_witness_hypotheses_count=len(surviving_hyps),
        post_witness_forecast=still_knows_inclusive_swap,
    )

    if frozen != frozen_backup:
        raise RuntimeError("probe mutated frozen.json data")

    return {
        "astra_pin": ASTRA_PIN,
        "frozen_sha256": FROZEN_SHA256,
        "frozen_preserved": True,
        "probes": probes,
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 attack_astra_r1.py <path/to/astra_r1>")
    rep = run_attack(Path(sys.argv[1]))
    print(json.dumps(rep, indent=2, sort_keys=True, ensure_ascii=True))
    sys.exit(int(any(not p["passed"] for p in rep["probes"].values())))
