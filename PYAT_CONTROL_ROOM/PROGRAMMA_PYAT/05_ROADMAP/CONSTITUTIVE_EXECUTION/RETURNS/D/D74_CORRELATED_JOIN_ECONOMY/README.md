# D74 — indexed correlated-access natural join
2026-12-16. D73 predecessor a3a10f7fad8a2bc456cca6501b3bdab126e3282c. Peer C106 cut e7ab60e396139945df89c4638e4d658051e110a0; C105 exact preimage 8b30c8526ff45168c9ade2d42bd942c39fcfeb31, full proposed postimage 212ff814e6a95b27d6839d93a21f5faa3fba60fd. A91 common remains separate; C105/C106 not yet incorporated at the observed common cut.

Replace only C105._join. Index normalized relation rows by exact empirical projection and shared scoped grant values; reuse those indices across compatible laws within one call. Each surviving cube at a relation step has the same grant-key domain (initial known keys plus union of visited relation grant keys); strict subsumption is impossible at that step, so exact deduplication plus incumbent canonical ordering suffices. Incompatible pairs need not be physically constructed. Original logical row-scan and Cartesian pair charges, output cap, law identity, free grant semantics, contradiction, and budget result remain exact. No persistent cache, admission change or new authority. Additional index memory scales with the encountered relation rows. No guaranteed speedup for every distribution.

Executed standalone python test_D74.py against the exact _merge/_canonical/_join source excerpt and exact replacement function. 2400 differential result/budget comparisons; 300 independent exhaustive grant-world comparisons. Generated 4-law, two 512-row relations workload with 1054720 logical charges and 2048 exact surviving cubes; exact one-below budget hold; 3 trials median .545015→.027666s (19.7x on this workload). Full proposed module assembled from exact C105 source, not executed as full module; _analyse validation, full C105/C106 composition and retained historical/installed runtime NOT_RUN. Integer margin labels in generated fixture stand for exact normalized hashable count projection identities; no survey inference. No selection/probability or source grant.

A #1527 exact-preimage integration after C105 receiving, actual C105/C106 tests and installed/retained composite; C/B distinct review. No C11/strategy/native/protected/paired changes. Mirror parity and external session exclusivity remain held.

- preimage.py ecfd9331d881b63cfaaefad4668c08eafe7c8463
- patch.py 335a5e5abae9bf679629ce8166cfdab20e950525
- test_D74.py 6f6ae3d23cee6edf9d5ab74ab25f76364f904054
- actual.log a719dd9ef861d8eda71d6223d0680ea798052602
- C105_CORRELATED_ACCESS.py 212ff814e6a95b27d6839d93a21f5faa3fba60fd
