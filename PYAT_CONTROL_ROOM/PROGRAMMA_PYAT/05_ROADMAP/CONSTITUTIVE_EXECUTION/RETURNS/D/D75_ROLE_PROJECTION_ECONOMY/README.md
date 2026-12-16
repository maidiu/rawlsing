# D75 — exact projection of shared dated role-cell relations
2026-12-16. D74 predecessor bd90636495b4e76550c61ad7406e65403fbb5bcc. Peer C106 exact source e7ab60e396139945df89c4638e4d658051e110a0, preimage d9a9fc7d414f179841f374df1ea515d5bd41551e -> full proposed postimage f029dcb7b65f24978d4a5eee2b82eb7a8e044433.

C106._project retains its original connected components, cell validation and grant ordering. Charge exactly the original 2^free assignments per component; if insufficient budget, preserve original incomplete result (None,budget). Compute exact grant vectors directly: known false cells contribute a fixed mask; each unresolved cell contributes the denial mask of precisely its incident grants; the set of attainable unions is exactly the image of all original cell assignments. Deduplicate equal masks and intermediate denial vectors. No independence across grant identities assumed, no cross-date merging, no change to role requirements, source or receipt authority. Worst-case distinct state count remains exponential and bounded by the admitted logical budget; no universal complexity improvement claimed.

Executed python test_D75.py on exact C106 projection excerpts and D74 C105 join excerpts. 2700 exact projection/budget comparisons, 300 joined projection-to-relational-join comparisons against exhaustive grant-world oracle, four invalid input cases rejected by both. Stress workload 17 shared unresolved role cells across 12 activities, 131072 original logical assignments, two exact joint grant rows; one-below cap returns exact hold. Three trials median .592993 -> .000138s (~4297x on this intentionally redundant stress workload, not general scaling). Full proposed module assembled from exact peer source with tested function change; full C106.prepare/read/reconstruct and live C95/C93/Study integration NOT_RUN. D74 and D75 are joined core evidence, not full historical execution.

A #1527 exact-preimage integration and inherited/full installed C105/C106 tests, C/B nonauthor review. No protected/native/paired/strategy/C11 changes. Cross-surface parity and external session exclusivity remain held; GitHub bank authoritative candidate.

- preimage.py dcbc33e8e9e34f5503c6efa18e7e539e111f1df4
- candidate.py b43b8e6f50ab719b25c9de1ae32bb2b9a1589a66
- join_preimage.py ecfd9331d881b63cfaaefad4668c08eafe7c8463
- join_candidate.py 335a5e5abae9bf679629ce8166cfdab20e950525
- test_D75.py 576d5b7442336e3ad54e7b0811003070e1962189
- actual.log bb0170da3379fc6d246036e832c4dd13187fec2f
- C106_ROLE_ACCESS_RELATIONS.py f029dcb7b65f24978d4a5eee2b82eb7a8e044433
