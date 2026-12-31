# WP-4 synthetic coupled reference

Use Python 3.11 with its standard library. From this directory run the following commands. Use new output directories when preserving the supplied trials.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=5 python3 -B verify.py --out /tmp/wp4-local-F5 --expect ../trials/F5/SEMANTICS.json
PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=89 python3 -B -O verify.py --out /tmp/wp4-local-F89 --expect ../trials/F5/SEMANTICS.json
```

The test process creates its own temporary SQLite files. The two crash subprocesses deliberately exit with codes 71 and 72. Their parent checks the recovery cut before retrying the same request. A replay mismatch raises an exception under either optimization setting.

## Where to look

| Question | Implementation | Evidence in SEMANTICS.json |
| --- | --- | --- |
| Did a later attempt depend on acquired practice? | astra_wp4/history.py, action.py, contention.py | seams, contingency, readings and courts |
| Did private attention become anyone else’s public action? | astra_wp4/chronicle.py and dunya_wp4/world.py | seams.recursion, seams.seam and policies.projection |
| Were elapsed time, effort and silent exposure kept separate? | astra_wp4/bounds.py | seams.energy, courts.C01 and courts.ADV-CHAPMAN |
| Did movements survive denial of payment and process death? | dunya_wp4/writer.py, ledger.py | courts.C-W1 and courts.C20 |
| Can a third party silently acquire ownership? | dunya_wp4/metabolism.py and continuity.py | policies.succession, courts.C-W2.visible.rights and conservation |
| Are local forecasts correct merely because they agree? | astra_wp4/linking.py | seams.bridge |
| Did selection alone explain change? | proofs/social.py | courts.C25.panel |
| Did cache eviction alter an attempt? | proofs/ledger_wp4.py | parity and the compressed event file |
| How were the historical controls used? | proofs/frozen.py | courts.C-D1-13 and ../authority/frozen.json |

The public encounter interface uses Room.act, Room.see and Room.encounter. A direct Room is an in-memory experimental fixture. Writer.commit durably settles sets of claims. The two share the same Chronicle and issuance path. Ledger and schedule fixtures outside Writer have no independent durability guarantee. Evaluation remains in proofs. The compressed stream holds the complete 5,000-event parity workload. Other tests retain measurements and selected ancestry in SEMANTICS.json and regenerate their histories from code.

The trials are deterministic authored opportunities with disclosed interventions. The nine room vectors vary access, enforcement, reserve, shelter and circulation. Their measured coordinates are exposure, surface mismatch, settled strain and wake. Do not infer a demographic classification. Gate closure, an unavailable attempt, failed execution and an undecided tie are distinct. The frozen comparison uses synthetic successor analogues and never loads legacy engines, survey responses or the WP-3 package.

The morphology section separately reports counts of interval-bearing acts, responses, citation and frame changes, settlement by place and private versus explicit reuse. It retains equal and contrary readings. The room-vector exercise tests structural variation and access. It supplies no independent identification of the nine named historical forms.

The synthesis limits and calibrated choices are also recorded in the authority protocol. The archive root is WP4. The receipt and full evidence file travel alongside it to avoid self-referential hashes.
