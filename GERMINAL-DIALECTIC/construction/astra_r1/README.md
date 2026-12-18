# Astra R1 · What the next shift depends on

Isolated fictional research on `research/germinal-dialectic-astra` from
`53b3357787cb64bcb828d784d564196f23358766`. No native integrations,
providers or personal data. [Carbon IV](https://github.com/maidiu/rawlsing/issues/1530#issuecomment-7784072857)
and [IV-B](https://github.com/maidiu/rawlsing/issues/1530#issuecomment-7784602925)
supply the questions, counterpart and prior art. Credit Carbon R1 for the
onset law in formation.py, the motor control, the courtroom cases, the
dual-use collision and the proposed redesign. The contrast learner, the
non-counting priority rule, the voting and release mechanisms are proposals.

## Reproduce

From this repository root on the Astra branch. Tested with CPython 3.11.3
standard library. The first two executions also work offline without Carbon.

```sh
set -eu
a=GERMINAL-DIALECTIC/construction/astra_r1
c=GERMINAL-DIALECTIC/construction/carbon_r1
pin=3353f8c0b81bb8af6d62abf76cd68fa91f7bc7a7
d=$(mktemp -d)
python3 -B "$a/freeze.py" > "$d/state.json"
cmp "$a/frozen.json" "$d/state.json"
python3 -B "$a/probe.py" "$d/state.json" > "$d/run.json"
cmp "$a/result.json" "$d/run.json"
git fetch --depth=1 origin "$pin"
git archive "$pin" "$c" | tar -xf - -C "$d"
python3 -B "$a/verify.py" "$d/$c"
```

Run `python3 -B "$a/attack.py" "$d/$c"` directly for the red tests.
**Expected exit 1** for failed predictions, 2 for exceptions during setup
or probing. The verifier requires the exact expected status, empty stderr
and every published byte under normal and optimized Python. A crash cannot
count as an expected failure. The challenge checks five Git blob IDs,
observes real call frames during the original run, detaches actors with
`freeze_copy()`, copies worldly state separately, rechecks the original
payload and rejects writeback. No source patch, mock decision, mutation
of the original program or synthetic substitute for the original histories.
The alphabet challenge consistently relabels options and all matching bindings
on a detached copy. Mixed committees put actual archived players together in
a new encounter. The burned-record test challenges continued use of a one-shot
function. The order probe with two trained crews changes reported contradiction,
while including the untrained voter changes actual proof.

## Read the competing construction

* [attack.json](attack.json) contains nine failed challenges and one passing
  audible control. Interpretation matters. Alphabet dependence, hidden hearing,
  double disposal and converting inaction into a ballot violate invariants.
  Other probes defeat particular causal interpretations. A covert signal could
  be a general warning. A split log could be a sensible choice before the loss.
* [frozen.json](frozen.json) was published at
  [41b722b](https://github.com/maidiu/rawlsing/commit/41b722bc2e7aed4d51c3c8854b0b740e12314199)
  before [probe.py](probe.py). Load the JSON directly and fork with deepcopy
  to challenge it. The hash in the runner binds that file. No regeneration
  occurs during probes. `committees` contains two mixed histories and one
  underinformed witness. `closing` contains crossed, confounded, prompt-only,
  unseen-efficacy and instructed histories, in that order. `music` contains
  variation, appeal, invariant and joint return histories. `ears` contains
  pre-exposure, fixed-partner and unvaried echo states. The three committees
  are alternative histories. The initial instrument makers have no repair
  experience. No menu of new reports or later encounters is in the export.
  The post-freeze change to practice.py generates later claims from actual
  comparison and shortfall. The frozen bytes stayed identical.
* [formation.py](formation.py) retains local before/after contrasts. Every
  inclusion-minimal set of features separating opposite returns can survive.
  Acting requires their agreement on each option and a unique way to
  resume the undertaking. A missing cell is unknown. The binary reading,
  pursuit of resumption, recognition of the same relation across settings
  and opposition of claims are granted. The actor has no access to hidden
  causes. Alias labels cannot win a tie by sorting.
* [hotel.py](hotel.py) gives one worker different means of getting away from
  work in time. We stipulate that keeping the record or keeping the peer relay
  evokes the corresponding means under pressure. Her analogy can be wrong.
  Filing Salma's sheet does not literally pay for a van. Disposal, wages,
  assistance, claims, exposure and firing have distinct consequences. The
  deadline default is an authored seizure. A repair search is triggered by
  experienced joint failure. It enumerates field subsets against two readers.
  Completeness of the roster, truthful times, witness independence and a known
  cross-day link are assumptions. Ambiguity under this toy reader gives no
  privacy guarantee. See [result.json](result.json) for the dangerous cases.
* [practice.py](practice.py) separates forecast from exercised means, protected
  release of an existing preparation, authority to bind funds, employer
  refusal and meeting access. The carrier of an alert and the comparative
  payroll record have to agree on the room. Closing and record disposal
  are different scenes with separate balances. Variation and appeal are
  perceptual primitives. Booking a soloist occupies the same rehearsal
  channel by stipulation. Losing the earlier undertaking removes the new
  preference. The model has not derived an autonomous motive. A single
  refusal also destroys an unrelated prediction of the noiseless learner.

## Economy and limits

One local measurement, median of nine separate normal `python3 -B` processes
each, including startup and stdout capture, gave 174.67 ms for Carbon,
197.18 ms for the challenge including Carbon, 73.87 ms for the freeze and
108.51 ms for the probe. Different workloads. No speed ranking. The frozen
file uses 4,145 bytes, the adversarial report 3,700 and the Astra report
9,366. Zero model calls or model tokens inside the constructions. The exact
search is exponential in visible columns, with linear history storage.
These small cases offer no lifetime scaling result. The results are
self-tested fictional mechanisms. They confer no historical proof, clinical
interpretation, independent qualification or protected adoption.
