# A122 — Universal relational composition and cross-ontology alignment

**Status: A122_UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION_ADDED__725_PINS__U01_U07_32_SOURCE_INSTALLED__UNION_718.**

## Exact cut

Code **`13e30487f3325ff9dcf9c06d053955c9259f8f91`** (candidate tree `fa3e2d02d16dc6fc103c6c27e8eedb0668c98f46`, manifest `24ab78635c25e622e08957a36e343dc72883986e`, **725 pins**, version **0.0.121**, installed registrations **196**). Native base `f66d102f…`, protected observed `a75b49ea…`; no native/protected/source/actor/paid/C11/FORGE-FF grant; mirrors HELD.

## Universal capability

`UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION.py` adds a domain-independent layer:
- `RelationSchema`/`RelationalFact`: named roles over arbitrary `Entity` kinds, with optional role-kind constraints and content-addressed fact IDs.
- `RelationalRule`: explicit left/right inner-join roles and explicit projections into a declared result schema; no implicit equality or join from shared labels.
- `compose_relations`: finite saturation of explicit rules with provenance derivations, deterministic deduplication, bounded-search completeness flag, and held derivations when result kind constraints fail.
- `Ontology`/`OntologyMapping`/`compose_ontologies`: only declared `EXACT` correspondences merge terms; `NARROWER`/`BROADER` add directed subsumption; `RELATED` is retained without taxonomic force; same labels across unaligned ontologies are not merged; cycles and disjointness merges/subsumptions are reported as conflicts.

Generated court `test_U07_UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION.py` covers closing finite parent/ancestor joins with dedupe, employee/place projection with explicit organization join, no implicit joins, kind-constraint held output, bounded closure incompleteness, exact/partial ontology alignment, unaligned same-label terms, related mappings, disjoint merge and cycle conflict detection, validation, and no fixed domain vocabulary. **U01–U07: 32 passed source (0.99s) and 32 passed installed (1.44s)** against the clean installed union wheel.

## Native packet

- [Overlay](A122_NATIVE_UNION_OVERLAY_PROPOSAL.json): **725 rows = 649 additions / 30 replacements / 46 identical**; overlay tree **`f8e496fd03cb1932d036b83a9d41292e2db10ba3`**; prospective union tree **`965b9a9bfbfe7b59d7ce45c7928f4bc992fe2506`**; metadata `61d2b34d9d9d46251bbcfa39b12cbb299fb2be53`.
- [Lock](A122_NATIVE_UNION_SOURCE_LOCK.json): **691 Python (380 detached + 311 preserved) + 27 package data = 718 payloads**; binding re-evaluated **7 native / 8 union / 1 new graft**, no blind repin.
- Scratch wheel `rawlsing_pyat_cei_candidate-0.0.121-py3-none-any.whl`: **3,519,106 bytes**, sha256 **`beaa9123b0f885d6aa8701c8c89d8771061283bed531ea166ea47f40ac3af142`**, **722 entries**. [Verifier](A122_NATIVE_UNION_VERIFY.log) positive/negative PASS; [verification record](A122_NATIVE_UNION_VERIFICATION.json); [paired proposal](A122_PAIRED_RECEIVING_PROPOSAL.json). Evidence logs in [A122_EXECUTION](A122_EXECUTION/).

## Remaining and next

- A122 did **not** rerun full detached source or all-196 installed execution; A121's clean **1,719 passed/2 skipped** full source and **780 passed** all-195 installed evidence applies to the predecessor cut. Full A122 execution and D86 re-profile remain pending before treating A122 as fully regression-swept.
- This is detached-source/scratch-union architecture evidence only; no real qualified source adapter, original-source/actor right, owner receiving, or downstream SOROK/SEAM operation is claimed. Fetch fresh peer heads before next receive; preserve independent A-Browser review and G4 owner decision.
