# When a participant learns from a departure

[28 · Interpretation and limits](../../28_WHEN_THE_LEARNER_CHANGES_THE_METHOD.md) · [Participant](departure.py) · [Household](encounters.py) · [Evidence](evidence.json)

The parent is [27 at 0e018039](../astra_return/README.md). The same participant class occupies every position from the start of the household. The [direct comparison](controls.py) starts each version from its own enactment of the same prehistory. The world digests match before the first new joint exchange, including Rima's outside practice. With the 27 participant she transfers ten. With the new participant she transfers five.

## What changes

- `History.portions` recovers a division of a familiar movement through varied beginnings in active contact. Holding the smaller movement as a technical means alone does not supply that relation.
- `History.departures` recovers how someone went on from my own act across changed beginnings. `Participation.solicit` can try the continuation when repeating the ordinary course has run out. `History.resumed` requires actual exercise before the part becomes usable on its own. A part acquired in this way can itself be divided later.
- The world provides opportunities, material routes, moving or still examples, time and payment. The participant sees no actor names, answers, roles, future earnings or recording flags. The [finite track](apparatus.py) changes one edge of a public route while preserving the observed marks and the remaining path of taps.

### Inspect the decisive comparison

Run in this directory with standard-library Python 3.11 or later.

```sh
python3 -B - <<'PY'
from copy import deepcopy
from encounters import prepare, exchange, alone, follow
for watch in (True, False):
    w = prepare(watch=watch)
    print(exchange(w, 'first'))
    print(exchange(w, 'second'))
    print(alone(deepcopy(w)), follow(w))
PY
```

| What Rima encountered away from Mariam | First reply | Mariam's last mark on the second page | Mariam on 16 + 9 alone | Mariam starts 14 + 10 |
| --- | --- | --- | --- | --- |
| Movement and marks | 33/9 | 39/3 | 16/9 → 21/4 | 14/10 → 19/5 |
| The same marks, still | 38/4 | 39/3 | No movement | 14/10 |

Both reach 24/0 on the short page. The private and shared tests fork from the same world. [Interventions](surgeries.py) remove one contact, one witnessed continuation and one exercise, the last tested separately on the private and shared forks. The inherited cut utility checks exact restoration before and after each intervention. [Histories](trials.py) include hidden movement, time refusal, repeated beginnings, changed materials and playback. [Further division](recursion.py) uses recorded single steps and keeps the time refusal visible.

**Adverse cases.** Exactly adapted playback leaves Mariam with the same local history through the exchanges. On 9 + 33 she performs a final five within a longer repeatable sequence and still cannot use it alone. This is a limit of the rule giving the existing course precedence. Recognition through a common endpoint remains supplied. No historical genesis of what makes that endpoint desirable has been established.

## Reproduction

```sh
python3 -B verify.py
python3 -B -O verify.py
```

The [runner](verify.py) loads the previous verifier with the new participant, checks the complete 27 result against `23a602e164f535f4195bf8f73762cdfec2a616b1f4a287cfe177c9260f649635` and runs the 16 R102 suites with this participant as well. It repeats the new comparisons, verifies each restoration and cold replay, and checks the frozen JSON bytes including hashes of the local Python files and [scene](scene.json). The earlier construction directories are unchanged.

[Integrated checks](claims.py) compare the intact arm of each intervention against the live history. The kernel comparison must reproduce that same live exchange. The 14 new case records include 10 household histories, a track comparison, a kernel comparison, further division and the longer course. Four reversible interventions and 74 local replay checks pass. Those checks span 36 distinct state digests because people and portions of their histories recur across forks.

| SHA-256 | Value |
| --- | --- |
| Shared world immediately before the first new exchange | `a68bf6e38aa5db8d74df018904063aba0522548ff39a22a40501bd7d2407fe8e` |
| Compact result | `9c8d6aeef16b5aaf35858f317712e6675dd03c4febf4dc3cfb11b2e057887923` |
| Evidence file | `a17fcc9d2b82e7dd21d0aeaebc66b917d4c729053bff2faa05bfd5114e2f0a17` |

Astra wrote the mechanism, material interactions, interpretation and the longer-course counterexample. OpenCode Go DeepSeek V4.1 Flash 1214 MAX supplied the frozen inputs, comparison and intervention harnesses and verification work. This is a conditional research construction. All new opportunities, durations and examples are fictional. The [household source](../astra_smr/source.json) supplies settlement terms. No model service is used during replay.

### Supervised returns

Jobs 51 and 52 supplied the verifier and frozen scene. Job 53 exercised the household histories. Jobs 54 and 55 supplied the reversible cuts and the previous-participant and finite-track comparisons. Job 56 followed the acquired part into further division. Job 57 ran the combined verification. The integrated checks use one source set, with exact local replays on unmodified participants and separate reversible interventions on copies. No credentials, worker sessions or local controller files are needed to reproduce them.
