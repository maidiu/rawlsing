# One history of the germ and RŪḤ

Start with [the continuing life](life.py) and [the paired histories](independent.py). The question is whether what someone acquired **through acting with another person** can come to move them through that person's independent work.

Salma spends a sheet so Noor can print under Salma's control. She transfers the key. Noor prints again on open paper. Salma's two beginnings, taken up differently by Noor, have become means through which Salma can make first `la` and then `la ti`.

Give Salma only those two sheets. Noor can now supply the third herself. The impression looks exactly like the second. Salma can recognize the relation she lived through, recover the variable part of a work she did not initiate, and finish `la ti so`. She can then exercise the transformation on `ya`. Remove the key or enough of Noor's own formation and there is no work. Remove one of Salma's two relations and the work still exists. She reads it differently and cannot carry it forward. Removing just one of Noor's three examples leaves two sufficient ones.

That establishes a small, asymmetric dependence of Salma's becoming on Noor's. **Salma need never know who supplied the paper.** Her new power gives us no warrant to say that she desires Noor's independence.

## Running it

From this directory, with Python 3.10+ and the standard library, run

```sh
python3 -B verify.py
python3 -B -O verify.py
shasum -a 256 evidence.json
```

Both modes reconstruct the nine groups twice and compare the bytes with [evidence.json](evidence.json). Each prints the compact JSON digest `7686e7a24e48ddc5d929709ff7170e125808952b11a4155a50af7514cc28a857`. The indented file hashes to `63c58487025cf44fadc47a7d49c804ef9da55bcae0f263ffd040852507c24223`. Use `--write` only to replace that evidence.

[Checks](checks.py) records 23 interventions including repeated arms across three acquired forms. Each changes a live constituent in a copy, restores it before replay in a third copy and compares the whole state before and after along with a discriminating observation. These are surgical interventions in the current organization. The paired developmental histories test how different organizations arise. The local replay separately rebuilds persons from JSON encounters, material consequences and proposals without loading powers or decisions.

## Where the work happens

- [Germ](germ.py) keeps the whole local receipt. A Center forms through related exercises. Its references distinguish what was done, which returns were worked on, which of those took up an earlier contribution and which movements changed material. Multiple placements of a repeated interval can remain possible. Varying the interval across exercises can disclose duplication, insertion or enclosure. The number and position of the copies come from the actual products.
- [RŪḤ](ruh.py) works on this same history. A relation can solicit its further exercise when different contributions have each mediated an exercise newly possible here. An earlier solicitation can outrun the means of performing it. The same relation can be exercised upon new material or worked backwards through another's product. When rival exercises would diverge, a circumstance conserved in the receipts can first become decisive. Where it cannot distinguish them, the person can begin with their common part.
- [Person](person.py) prepares one attempt and settles what the body actually made. Every resumption is another attempt. [DUNYĀ](world.py) holds time, bodies, traces, keys, supply, authorship and access. Another actor's turn does not advance physical time. A sound expires when its interval ends. A sheet persists under its actual custody. Everyone has the same implementation.
- [Material](material.json) supplies marks and trajectories. Shape compares relative direction, reversal and gain. A shift in gain between early exercises can release that constraint. The [affine solver](relation.py) uses actual displacements to recover an approach from another channel. No language model participates in ordinary execution.

## What can be separated

| Run | Discriminating result |
|---|---|
| [Life](life.py) | One five-person world carries the press history through loss of a route, counterpressure received during incapacity, transfer across a mirrored contour, Rima's re-solicitation, a further expenditure and Sami's composition. Salma spends one of six remaining sheets on a previously untried control. Removing the second productive beginning leaves all six. |
| [Exchanges](exchanges.py) | Rima receives the same three kinds of transformation that she later performs on her own audible product and on Sami's contribution. Separate cuts abolish the bid and the power to realize it. An unrelated exchange leaves the local histories identical. Physical expiration breaks the sequence. |
| [Contrasts](contrasts.py) | Matched playback is locally indistinguishable from an answer until the contribution varies. Perfectly responsive returns after mastery need never open a new exercise. |
| [Conditions](conditions.py) | A compressed encounter closes registration under a cue. A geometrically related movement reaches the Center elsewhere. An additional circumstance acquires exceptional standing through bodily relief. Removing acquired measurements loses an effort of six at a new position. |
| [Concurrent activity](plural.py) | Rima learns two replies interleaved. A cue separates them. A third setting recruits both and yields their shared beginning. A bounded proposal composes `la oh mi` from three exercises. |
| [Press](field.py) | With the same present controls and bodily resources, the two orders of participation lead to different dispositions of the next sheet. Only one makes Noor's work accessible to Rana. |
| [Cessation](cessation.py) | Losing both routes permits later resumption. Losing one releases a competing exercise. When that exercise actually goes further through Noor, a distinguishing cue can exclude the older route even after reopening. Without the cue both remain live. |
| [Independent work](independent.py) | Key, maker and recipient make different causal contributions to what becomes possible through an identical impression. |
| [Focal exercise](focal.py) | A bodily act and an external substitution leave equal public traces at equal cost. Only the exercised composition gives the next bid its means. A failed attempt does not. |

## EventPacket → LocalProposal

The wire example is under `focal.packet` and `focal.proposal` in the evidence. `Person.packet()` returns JSON null or an object with integer `at`, mark array `target`, contour array `spans` and two or three `sources`. Each source has a local integer `ref`, a `marks` array and the SHA-256 `receipt` digest. Each span contains triples of signed integers with null allowed for released gain. Opening requires an exercised shortfall or rivalry and accessible Center support.

```json
{"packet":"940e08c6ea3f87dbc5c158c3305f5ae05538d6a4fabed697d8f3735ee1a69ff0","take":[[3,0,2],[1,0,1]]}
```

The packet digest uses SHA-256 of sorted, compact, unescaped Unicode JSON in UTF-8. Each take names a distinct source and a nonempty half-open interval. Exactly two or three intervals must include the current exercise and yield at most 48 marks. The destination must still register a Center containing all sources. Unknown fields, invalid references, duplicate sources, bad bounds and stale packets are rejected. The caller can propose a composition. It has no operation for writing a Gate, conferring mastery or certifying bodily success. The fixtures supply proposals deterministically.

## Limits on the claim

These are fictional encounters. We grant elementary pulses, one new mark per ordinary acquisition attempt, a geometry of correspondence, a bounded search over repeated intervals, a minimal cue separator and a criterion of growth through distinct contributions. The fixtures supply earlier remnants, sensory sites, opportunities, intervals and the initial transfer. A site indexes the last actual contribution there. This can lose competing unfinished work at the same site. A contour is deliberately coarse. An accidental overlap can be read as participation. The press has real costs and restricted custody within the model, but its institutions are supplied.

The new expenditure is a narrow instance of [21](../../21_ACQUISITION_OF_POSSIBILITY.md). The model grants the extension of an acquired variable position to an untried control. It has yet to derive the full historical appetite for possibility, love of another's freedom, grief, hegemony or the Absolute Horizon. [18](../../18_UNIFYING_THE_CONSTRUCTION.md), [19](../../19_CESSATION_AND_RECONSTITUTION.md) and [20](../../20_EXCESS_AND_THE_ABSOLUTE_HORIZON.md) give the wider argument.

## Receiving pointers

- CO can compare its iceberg and tip boundary with `Person.packet`, `settle` and `replay`.
- SOROK can take the distinction between a registered bid, bodily realization and a public substitute from `focal`.
- NEIGHBOR-UX can compare its visible surface with the material available in `View` and the much narrower packet.
- PYAT and CIC 160–162 can inspect the local restoration and world replay boundaries in `checks`.
- FACSEAMILE can test its own material custody against `Press` and the independent work counterhistory. All five pointers are research proposals.

Astra wrote the mechanism, interaction rules and wire contract. Supervised OpenCode DeepSeek Flash MAX handled mechanical fixtures, runner assembly and replay under the specified cases. The earlier builds remain intact.
