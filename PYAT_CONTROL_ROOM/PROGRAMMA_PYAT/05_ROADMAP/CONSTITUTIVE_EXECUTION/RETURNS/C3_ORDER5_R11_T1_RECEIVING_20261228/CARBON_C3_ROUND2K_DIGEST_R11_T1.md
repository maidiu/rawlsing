# Carbon C3 Round-2k · Independent Verdict on Immutable Order 5 R11 + T1

**Verdict: `PASS_INDEPENDENT_C3_CERTIFIED_AT_PINNED_R11_SHA_WITH_T1_APPROVED` (`EXECUTED_AT_SHA`, `0` candidate edits, no `R12` repair needed).**
Receiving remains `HQ_CURRENTNESS_HOLD`. All standing hard gates and `WP3_SEALED_ROOT_LOCK` remain unchanged.

Codex authored `R11` (`882` files, `97` Python overlays, Merkle `6afc7417326044d420e687ad1c88e0c08d5c64bc73e973af8a3d1a1c42d83e3d`) after sealing its Round-2j review of `R10`, and issued `T1` (`test_REVIEWER_B_C3_ROUND2C_ORDER5_R1.py`, `f328f3f70ebaa30f474d5180a05632ef39625072492d69109216783c37e24d6f`) as an external test-only revision while preserving `R11` and original `test_REVIEWER_B_C3_ROUND2C_ORDER5.py` (`1d3be0439d325e0bcab52e547bfd04256096c39be7cf39fa5fcb59ec27df2f24`) byte-identical. Carbon independently reconstructed `R11`, audited `T1` and `K01`–`K05`, executed all `17` live external-carrier tests against the mounted estate under both required Python modes, and ran `44` new tenth-order hostile probes outside `R11`.

## Dual-Seed Execution Matrix (`0` Failures, `0` Errors, `0` Skips)

| Gate | Seed 5 · `-B` | Seed 89 · `-B -O` |
| --- | ---: | ---: |
| Round-2c R1 (`T1`, `124` unchanged witnesses + `2` repaired `OfferScope` paths) | **`126/126`** | **`126/126`** |
| Other `18` inherited + Round-2j (`59/59`) + `R11` (`27/27`) local suites | **`725/725`** | **`725/725`** |
| **Author local matrix (`19` suites)** | **`851/851`** | **`851/851`** |
| **Live external carriers (`external17`) on mounted estate** | **`17/17`** (`562.74s`) | **`17/17`** (`554.39s`) |
| **Target `R11-T1` replay matrix** | **`868/868`** | **`868/868`** |
| **Carbon Round-2k tenth-order probes (`test_REVIEWER_CARBON_C3_ROUND2K_ORDER5_R11.py`)** | **`44/44`** (`16.76s`) | **`44/44`** (`22.07s`) |
| **Grand total executed on untouched `R11`** | **`912/912`** | **`912/912`** |
| 5-module AST / arithmetic / `296`-callable type-hint / isolated import purity | `PASS` | `PASS` |
| Historical original 2-case `OfferScope` comparison (`original`, separate diagnostic) | `1/2` (`OFFER_REQUEST_SCOPE_OR_CUT_MISMATCH`) | `1/2` (`OFFER_REQUEST_SCOPE_OR_CUT_MISMATCH`) |
| Historical Round-2j on untouched `R10` (`retro10`, separate diagnostic) | `24/59` | `24/59` |

## Independent Adjudication & Defect Separation

- **Production defects (`0`):** `K01`–`K05` are closed across both `F6VersionedN9FieldCatalog` and `N9WorldService` with zero regressions across all `912` cases per seed.
- **Test defects (`0`):** `T1` is independently approved as a valid, non-weakening test-only fix. It preserves all `124` other Round-2c AST nodes and witness lines byte-for-byte, explicitly verifies zero-write rejection of mismatched root Offer populations, and tests both pre-save (`CANNOT_PERSIST_DECISION_WITH_INVALIDATED_DEPENDENCY`) and post-save (`ANCESTOR_DEPENDENCY_INVALIDATED` across warm, cold-disk, and fresh subprocess reads, isolated from `Decision`) invalidation on the identical isolated `Scope` digest (`ed677ce45b5c364d50cab769a8254f6c4b7565ccd3dbb13780051e7975ed5699`). Carbon's `R2K_T1` probes additionally confirmed rejection with internally consistent foreign-Offer evidence across persistence and SEAM boundary gates (`effect_count == 0`) and verified that co-resident unrelated `Decision` + `Offer` records in the same store remain readable across all three readers.
- **Packaging defects (`0`):** Overlay reconstruction, `R10 <-> R11` 3-path patch roundtrip, `R11 -> C` control reversal, and direct `base + ORDERS_0_TO_5_UNIFIED_DIFF_FROM_A124.patch` (including empty `tools/__init__.py`) all reproduce the exact `882`-file `R11` Merkle root.
- **Disclosures:** Isolated 5-module imports (`static` and `19/20` pytest suites including `round2k`) load `coupled_loaded = []` even with `um_sorok_organism` present on `PYTHONPATH`; only the legacy `local` suite (`test_C175`, `test_C189`, and `test_ORDER4` negative helper-authority guard tests) loads those test-exercised modules (`{'prior': ['SOROK_OWNER_DEPENDENCY'], 'priorB': ['SOROK_OWNER_DEPENDENCY'], 'repair': ['SOROK_OWNER_DEPENDENCY'], 'carbon': ['SOROK_OWNER_DEPENDENCY'], 'local': ['C175_MATERIAL_WORLD_PREVIEW', 'SOROK_OWNER_DEPENDENCY', 'authored_world_handoff', 'temporal_method_candidate', 'um_sorok_organism', 'um_sorok_organism.institutional_lifecycle', 'um_sorok_organism.material_conjunction', 'um_sorok_organism.organism', 'um_sorok_organism.types'], 'corrected': ['SOROK_OWNER_DEPENDENCY'], 'round2f': ['SOROK_OWNER_DEPENDENCY'], 'round2g': ['SOROK_OWNER_DEPENDENCY'], 'h': ['SOROK_OWNER_DEPENDENCY'], 'crosscheck': ['SOROK_OWNER_DEPENDENCY'], 'round2i': ['SOROK_OWNER_DEPENDENCY'], 'challenge': ['SOROK_OWNER_DEPENDENCY']}`). Under `pytest 9.2.0` vs `9.0.2`, two long-token parameters in `test_REVIEWER_CODEX_C3_ROUND2J_ORDER5_R10.py::test_control_token_parity` abbreviate to `sid1` (index `1`, `'x'*128`) and `sid2` (index `2`, `'x'*129`), disclosed alongside the `4` existing `carbon_pytest_ids.json` aliases.

## Pins

| Artifact | SHA-256 |
| --- | --- |
| Immutable `R11` tree (`882` files, `97` overlays, untouched) | `6afc7417326044d420e687ad1c88e0c08d5c64bc73e973af8a3d1a1c42d83e3d` |
| Inbound `ORDER5_R11_T1_CARBON_HANDOFF.zip` | `c968cc9a9720d850dc198e0a7d19b6981cc6d50b93ea3ad0fc4f1213e907f1bb` |
| Unchanged `ORDERS_0_TO_5_CONVERGED_RT07_R13_CANDIDATE_R11.zip` | `ca59018140079ab5db7cfeb4e6bf6f7c2c4089c7cad0d36c7a5c6abf20ce15bb` |
| Revised `test_REVIEWER_B_C3_ROUND2C_ORDER5_R1.py` (`T1`) | `f328f3f70ebaa30f474d5180a05632ef39625072492d69109216783c37e24d6f` |
| New `test_REVIEWER_CARBON_C3_ROUND2K_ORDER5_R11.py` (`44` cases) | `068771efdcb4b5aa92ecbbfb2ad3b18c8b70c4a611b5dbc73a28cd769a434661` |
| `CARBON_ORDERS_0_TO_5_C3_ROUND2K_VERDICT_R11_T1.json` | `9786b2edcc6dbfc0ede7732f585a76f8deb85d175270942fee7f9c6b477d8cc4` |
