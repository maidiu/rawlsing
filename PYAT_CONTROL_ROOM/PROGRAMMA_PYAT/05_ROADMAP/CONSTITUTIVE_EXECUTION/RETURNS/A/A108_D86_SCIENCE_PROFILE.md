# A108 — D86 actual science workload profile (A108 source)

Exact candidate `10a317dd8d29b8e4b5231c485f9a3fa9d2e8743c`; manifest `4f24de3c665ce48e34f10d19e05dca5de87033af`, 552 pins, verified by `run_candidate.py` before profiling. Official-dependency Python 3.11.3 environment; D86 detached `profile_workloads.py` (blob 4f29f183…); no production parent imports; separate subprocesses, plugin overrides removed, cache disabled.

Command:

```
python D86/profile_workloads.py --candidate .../candidate \
  --manifest-blob 4f24de3c665ce48e34f10d19e05dca5de87033af \
  --source-ref 10a317dd8d29b8e4b5231c485f9a3fa9d2e8743c \
  --out A108_D86_PROFILE --workload science --repeat 1 --mode both --timeout 900
```

Actual result: plain run rc0, wall **24.066s**; profiled run rc0, wall **60.309s** (profile overhead is not a speed benchmark). All four B124 actual retained Study method tests passed in both runs. Plain call phases: refinement 7.280s, calibration 5.235s, hybrid reception 4.881s, retrospective inquiry 3.534s. Profiled call phases: 24.542s, 14.478s, 9.142s, 8.755s.

Dominant cProfile self/cumulative hotspots in the profiled science workload: `rawlsing_next/pre553_empirical_objects.py:181(canonicalize)` 8,567,624 calls, 5.786s self / 15.404s cumulative; `json.encoder.iterencode` 4.589s self; `posix.mkdir` 4.075s self; `pre553_empirical_objects.py:195(<dictcomp>)` 3.124s self / 12.691s cumulative; `canonicalize` nested generator 2.570s self; `pre553_empirical_objects.py:284(_detach_semantic_descendants)` 1.731s self / 3.134s cumulative. These are source-record/profile facts from this generated workload, not native/original source or universal speedup evidence. Full phase reports, raw call-edge reports, process receipt and pstats are in [A108_D86_PROFILE](A108_D86_PROFILE/receipt.json).

Remaining D86 workloads `joint_revision`, `continuation`, `recipient`, `compound` are NOT_RUN at this exact A108 cut; no timing claim is made for them. A-Browser/D receiving can use the measured hotspot report; source rights, native receiving and owner decisions unchanged.
