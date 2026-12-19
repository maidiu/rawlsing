# When a condition of participation becomes an end

[29 · Derivation and judgment](../../29_WHEN_A_CONDITION_BECOMES_AN_END.md) · [Participant](nucleus.py) · [Household](life.py) · [Evidence](evidence.json) · [Independent challenge](https://github.com/maidiu/rawlsing/issues/1530#issuecomment-7873188434)

**Frozen candidate. Graduation held.** The person's prior exercise determines which part of an earlier activity they work to produce again. The code still gives precedence to a recoverable condition. This is a consequential grant when the familiar activity also remains possible.

## Run it

From this directory in the full checkout, use standard-library Python 3.11 or later. Both commands compare the entire evidence file byte for byte. Only `--write` regenerates it.

```sh
PYTHONHASHSEED=5 python3 -B verify.py
PYTHONHASHSEED=89 python3 -B -O verify.py
```

For the shortest inspection of the new movement run the following.

```sh
python3 -B - <<'PY'
from life import form, turn, reopen
for pressure in (0, 1):
    world, meetings = form(pressure)
    worked = [e['mark'] for m in meetings for e in m['events'] if e['contribution']]
    result = turn(world, present=False)
    print(worked, result['old'], result['issued'])
    print(reopen(world, result, previous=True))
PY
```

## What is in the participant

[76bbc62878](https://github.com/maidiu/rawlsing/commit/76bbc62878afb27f52f9f390ba66142c65055278) freezes `nucleus.py`, `surfaces.py`, `life.py` and `scene.json` on the [28 baseline](../astra_departure/README.md). The new participant consolidates the developments of 26–28 directly on the R102 classes. The older modules still supply world fixtures and historical comparisons. One class occupies every position in the new histories.

| Responsibility | Operation |
| --- | --- |
| Elementary and inherited | R102 supplies receipt, contact, pressure, gates, local exercise, proposal and replay. [Material](../astra_reciprocal/material.py) and [surfaces](surfaces.py) make particular changes, coordinates and possible outgoing movements available. |
| Germ | [History](nucleus.py#L57) acquires means through exercise. [Consumed and returns](nucleus.py#L262) recover a part present in a later exercise and attributable by place and mark to one earlier production. A shared distinction must single out one position in each earlier course. |
| RŪḤ | [Participation](nucleus.py#L322) considers how acquired means can produce that distinction now. [Solicit](nucleus.py#L428) grants a supported course priority over an ordinary beginning. No goal name is stored. |
| DUNYĀ | [Life](life.py) supplies actual sheets, two apertures, air, the time for work and the possibility of a sale. A participant can make an attempt and fail to produce its object. Another participant can answer or remain absent. |
| Their interaction | The material endpoint depends on what Rima could register, what Mariam actually did with her, and what Mariam can accomplish elsewhere. An exact recording can reproduce Mariam's local history. |

## What changed

Mariam can already work by tens or fives. The required work on 16 + 48 ends at 56/8 in both main histories. The hearing and contribution on earlier work differ when the location of pressure in **Rima's** earlier experience changes. On an additional page, before any reply can occur, Mariam uses fives.

| Earlier lines entering Mariam's participation | Extra sheet | Later course |
| --- | --- | --- |
| 29/13 and 42/13 | 51/13 | A further exchange from that sheet leads to 53/13 on the next page. |
| 19/23 and 32/23 | 41/23 | The same old work is complete. The new stopping point differs. |
| Same exchange as the first row, elsewhere | No attempt | A twenty-minute piece can still be sold. |

[Paired histories](histories.py) and [checks](proof.py) distinguish a fourteen-minute refusal from a missing attempt. Fifteen minutes of work in a thirty-minute window displaces a piece worth 150 to Mariam and 100 to the household. Forty minutes suffice for both. The schedule orders the opportunities. Nothing measures conscious sacrifice.

[Re-entry](again.py) gives Rima the ordinary 56/8 sheet. When Mariam joins in just as fully, the extra attempt disappears. When the same answer fails to reach her, the attempt survives. A separate 8 + 43 case can reach 38/13 in two ways and uses tens. [Playback](rival.py) keeps the heard marks exact without Rima supplying them. The observer can distinguish the producers. Mariam cannot.

[Three interventions](removals.py) separately remove one use, one exercise in the exchange or one earlier productive exercise from Mariam's acquired organization. A fourth removes an earlier contact in Rima. All four remove the extra attempt. Removing Mariam's later exercise on the ordinary sheet brings an attempt back. [The shared cut utility](../astra_smr/support.py) verifies restoration of the prestate, observation and final world digest. These are interventions on retained structure, distinct from lived counterhistories.

## Material supplied after the freeze

[The dial](unseen/object.json) was supplied by DeepSeek without reading the implementation. Astra specified the topology and wrote [the encounter](passage_test.py). Two fresh participants start with a short demonstration and vocal practice. The first history fails at uptake. Varying the second earlier vocal encounter to include the later contour makes the exchange possible. The first participant then stops at a previously unseen position admitting the lateral movement. Two eligible positions or a renamed operation defeat that attempt. Private traversal of the whole path remains available in every arm. This checks another representation inside an authored geometry. It carries no independent review credit.

## Reproduction and limits

[Inherited checks](inherit_all.py) run the consolidated participant in the predecessor verifier, including the 16 R102 suites and the original comparison arms. [Verification](verify.py) runs the new proof twice per invocation and pins the local sources, both input files and the core dependencies. The full checkout supplies the remaining inherited fixtures.

The 20 case records comprise ten primary histories, four follow-ups, one live versus playback comparison and five dial histories. Five cuts restore exactly. The 68 replay pairs span 34 distinct person-state digests because several forks share a history.

| SHA-256 | Value |
| --- | --- |
| Inherited compact result, unchanged from 28 | `9c8d6aeef16b5aaf35858f317712e6675dd03c4febf4dc3cfb11b2e057887923` |
| Compact evidence | `85830762f0c53379458a0e5a3a0a8cbedbc899f2c384941c5cab9b2d8ceea2f8` |
| Published evidence file | `bb3d69bdc8e2b2d16d19a348d14bce73c5af5c227a1047100b1cd27a0699c705` |

A local size check after `form()` and `turn(w)` found 74 events across three people. Their compact JSON logs occupied 17,944 bytes and their serialized states 39,651 bytes. Reconstructing all three from decoded logs took a median of 17.34 ms over seven runs on x86_64 Python 3.11.3. A short history gives no assurance about lifetime scaling.

Astra wrote the mechanism, interaction rules and integration checks. Supervised DeepSeek V4.1 Flash 1214 MAX supplied mechanical fixtures, harnesses and verification. The case histories are fictional. Independent reception by Neon and Carbon remains outstanding.
