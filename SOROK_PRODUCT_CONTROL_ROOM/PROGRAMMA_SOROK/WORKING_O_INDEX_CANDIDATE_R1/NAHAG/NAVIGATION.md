# NAHAG R2 — navigation and source standing

The executable view is read-only. It is incrementally reproducible from R1's pinned inputs, not a second native database. No network or runtime model is required for these navigation commands. Use Python 3, the exact extracted SQLite DB and H48 owner archive. Set `DB` and `OWNER` to actual local files. The R2 archive contains the complete `COMPOSITION.json`, so agents may read its qualified records without running the scripts; executable verification is required before claiming exact reconstruction. Never silently rebase stale input.

- Native R20: `4c291f1b2f532a769e343a7ffbbde8d09ebdb436`, [archive](https://drive.google.com/file/d/1T344zTLvReS0muW2GX4o9c7ePGnzT618/view), SHA-256 `6c88e9a4c56cc3a5f3c19b79f87b61e78d92dcf16d77ee32d89da4b73227e1ed`; extracted `neighbor_mine.sqlite` SHA-256 `49a3a8e6fcba8194e00f1a35a16887df46fd3c25aa5245f9e18d260efb980da4`.
- H48 M1: `37657fae8fef09c5c80bf657d355e903960e634e`, [archive](https://drive.google.com/file/d/1mMFudHmpFt6wd54bNfFxFB_aBdarBm0U/view), SHA-256 `c393be1173db7d3c91fada675b328cf22a4bf65d51901774bffac8602d3be1b6`. This projection includes historical material/psychological source surfaces, not the contemporary complete M2 or converged tree. Do not pretend H48 definitions prove present owner reachability. Native record grades and actual cuts are retained.

```sh
# Default balanced whole-life overview (investigations available on explicit request)
python -B nahag.py COMPOSITION.json "$DB" "$OWNER"
# Descend from a higher-order phenomenon
python -B nahag.py COMPOSITION.json "$DB" "$OWNER" EMERGING_MOTIVES --direction both --depth 2
# Reverse from an exact source symbol: use its ID found in the JSON/query
python -B nahag.py COMPOSITION.json "$DB" "$OWNER" 'OWNER:H48:SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/prospective_horizon.py::project_trial_horizons' --depth 2
# Trace where a weak new-interest manifestation could be constituted elsewhere
python -B nahag.py COMPOSITION.json "$DB" "$OWNER" OPEN_ENDS --mode sculpt --depth 3
# Explicitly retrieve the particular inquiry, without altering the general accession
python -B nahag.py COMPOSITION.json "$DB" "$OWNER" WISDOM_CLOSURE --direction up --depth 2
# Distinguish required joins from existing bounded references
python -B nahag.py COMPOSITION.json "$DB" "$OWNER" REFLEXIVE --qualification REQUIRED_JOIN --depth 2
# Full exact records rather than the economical projected summaries
python -B nahag.py COMPOSITION.json "$DB" "$OWNER" SENSORY_LIFE --full --depth 1
# Reproduce and check the organizational instrument only
python -B build_r2.py "$DB" "$OWNER" reproduced.json
python -B test_nahag.py "$DB" "$OWNER"
python -B -O test_nahag.py "$DB" "$OWNER"
```

`query` retains original R1 navigation semantics; reverse means reverse recorded edge traversal, not reverse causation. `sculpt` walks only typed cross-complex relationships backward to candidate contributing regions and forward to other possible affected regions. It shows representative shortest routes within the chosen depth, exact anchors where supplied, and source/native surfaces. It does not diagnose an organismic defect or infer causal leverage from shared membership. Alternative paths and cycles remain in the underlying graph. The four illustrative design routes are neither assignments nor proven interventions. General/particular access groups are presentation order, not weights. Explicit inquiry remains available in both directions. Missing edges mean unrecorded in this view, not absent in SOROK.

Inspect native `functional_adequacy`, `demonstrated_local_scope`, `remaining`, `receiving`, original `grade` and exact `participants`. Compact summaries expose these boundaries; `--full` supplies complete original payload and provenance. The focal reception tail adverse and organized-life cessation residual are retained as examples of distinct failure and missing-power boundaries, not newly tested claims. Use exact source inspection and competent owner evidence to determine whether a local change, cross-owner join or theory correction is warranted. No native identities are rebound or superseded; the R1 view and all its earlier metadata are retained in `history/R1/` and the exact original archive. The R2 builder imports the conserved R1 construction and adds the view; the copy of its helper closes read-only database/archive handles. The original code is preserved losslessly.

**Publication scope:** organizational design and navigation tests only; no research court, owner code change, paid call, fleet dispatch, native mutation, empirical qualification or protected adoption. R2 is a starting instrument for the user to direct the incumbent agents. Do not mistake test success of the navigator for organism success.
