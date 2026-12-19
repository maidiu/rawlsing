# What changes when the other person can carry the work alone?

[Doc 26](../../26_WHAT_REMAINS_FOR_ME_TO_DO.md) · [Histories](HISTORIES.md) · [Entrances](entrances.json) · [Reciprocal kernel](reciprocal.py) · [Material](material.py) · [Instrument](instrument.py) · [Studio](studio.py) · [Cases](cases.py) · [Playback](playback.py) · [Verify](verify.py) · [Evidence](evidence.json)

The same participant continues [Mariam's household](return_to_work.py) and takes each position in two fictional histories of music and authority. [Acquisition](reciprocal.py) retains both a person's contribution and the earlier exercises that made it possible. A later performance covering what the two once did together can bring those earlier exercises back into play.

## Replication

Use Python 3.11 or later in this directory. The first pair rebuilds each result twice and checks the committed evidence bytes. The second installs the new participant in the untouched [R102 runner](../astra_r102/README.md) for all 16 suites. The Carbon diagnostic remains a separate subprocess. Regenerate deliberately with `PYTHONHASHSEED=5 python3 -B verify.py --write`.

```sh
python3 -B verify.py
PYTHONHASHSEED=89 python3 -B -O verify.py
python3 -B inherit.py
python3 -B -O inherit.py
```

Observed digests

- Verify compact result `769b8b16c13fc03cbfedc3f4636a2fb94a53a32d50e3a24b469874195d480745`
- Formatted `evidence.json` SHA-256 `fe07700488b87bd72c7b84f79f8b0c9ec56538980be7fa2a0e00576e0b8f7713`
- Inherited R102 result via `inherit.py` `4a5f77e25683bfb4b20219c1f8c160066e6f21cf68e7637959b82258a9ccfe73`

## Observed counts and behavior

| Section | Reversible cuts | Local JSON replays |
|---|---:|---:|
| [Inherited SMR observations](crosscheck.py) | 10 | 51 |
| [Rima's later work and the sale](house_checks.py) | 3 | 15 |
| [Music histories and material controls](cases.py) | 4 | 70 |
| [Playback](playback.py) | 0 | 12 |
| [Conflict and rehearsal](playback.py) | 2 | 13 |
| Total | 19 | 161 |

All 161 live states match their local replays. Participants recur across checks. The [SMR comparison](../astra_smr/README.md) reproduces the observations of 11 cases, three probes and both arms of ten cuts without loading the old interval implementation. Internal state hashes can change across implementations.

Rima reaches 51 in eight minutes. Seeing how she does it can reopen Mariam's earlier work on cloth and displace a sale. In Rina's collective history, removing one acquired contact leads to surrendering the key. Removing the other leads to retaining and using it. An extra rehearsal preserves the earlier acquisition.

## Scope and limits

These are fictional, author-verified histories. The survey supplies coarse circumstances only. The model grants the material operations, public cues, repeating patterns and occasions to act. It matches a bounded skill. Exact playback leaves the older record and decision identical even as the younger player's history differs. Reversing the strokes leaves both choices live. Personal recognition and historical formation of enduring desire remain open. Simulation uses standard-library Python and costs $0.

Astra wrote the kernel and theoretical construction. OpenCode Go DeepSeek V4.1 Flash 1214 MAX supplied mechanical fixtures, rehearsal cases, checks, replay and packaging. No model calls occur in the construction.
