# A100 — local activation, composed provenance repair and direct A97 custody execution

**Status: EXECUTED_AT_COMMON_A100_SOURCE__79_TARGETED_PASS__118_MASTRA_PASS__FULL_SUITE_AND_OFFICIAL_INSTALL_NOT_RUN.**

Accession base `67fdd5f6b218e3a8accd8e33a783c09b92da252f` on `agent/pyat-cei-common-20261213-r1`; same CEI-A OpenCode successor office. Exact source in `RETURNS/A/A34_ACTUAL_RETAINED_COMPOUND/candidate/`; package version `0.0.99`; `CEI_EFFECTIVE_SOURCE.json` now pins 456 files, all verified and syntax-compiled by `run_candidate.py`.

## Host and environment

- macOS 13.7.8 x86_64; Git 2.43.0; authenticated `gh` account `maidiu`.
- Python 3.11.3 in the existing isolated official-dependency environment: `z3-solver 5.5.0` (`z3.get_version_string() = 5.5.0`), `numpy 2.4.6`, `pandas 3.1.2`, `cryptography 51.0.1`, `pytest 9.2.0`, `pyarrow 26.0.1`, `pyreadstat 1.3.8`, `openpyxl 3.1.5`, `pyreadr 0.5.9`, `setuptools 84.2.1`, `wheel 0.48.0`.
- Source execution used that environment with `PYTHONNOUSERSITE=1`, `PYTHONPATH` and inherited test overrides removed, pytest cache disabled.

## Actual first execution exposed two composed failures

Command, exact A98 source before repair:

```
python -m pytest -q -rs -p no:cacheprovider \
  test_A94_LEXICAL_ALIGNMENT_ADVERSARIES.py \
  test_C65_NATIVE_PRIORITY_BYTES.py test_C66_NATIVE_IDENTITY.py test_A62_NATIVE_LINKAGE.py \
  test_C102_COHORT_DISTRIBUTION.py test_C102_RETAINED_ACQUISITION.py \
  test_C80_COMMON_COHORT_CONTRAST.py test_D45_CONSEQUENCE_ACQUISITION.py \
  test_C103_CONDITIONAL_COHORT.py test_C104_JOINT_INQUIRY.py \
  test_C105_CORRELATED_ACCESS.py test_C106_ROLE_ACCESS_RELATIONS.py \
  test_C107_JOINED_ACCESS.py test_C108_RECONSTRUCTION.py \
  test_C109_EMPIRICAL_REGENERATION.py test_C110_JOINT_REGENERATION.py \
  test_C74_INTERPENETRATION.py
```

Observed result: **2 failed, 68 passed in 88.10s**. Both failures were in the newly exercised composed C106/C107 paths:

- `test_C106_ROLE_ACCESS_RELATIONS.py::test_composed_c95_revision_rebuilds_actual_situated_root`
- `test_C107_JOINED_ACCESS.py::test_composed_joined_access_revision_preserves_historical_support`

Both raised `TypeError: asdict() should be called on dataclass instances` from `C67_MATERIAL_DISCOVERY.digest`, called as `digest((root,batch))` or `digest((root,batches))`. Those exact composed paths had not been executed at their original author cuts.

## Repair and positive/adverse controls

- `C67_MATERIAL_DISCOVERY.py` now canonicalizes dataclass, tuple/list and dict inputs recursively in `_digest_value` before JSON hashing. A single dataclass still produces the same JSON shape as before; tuple provenance tuples no longer fail, and order/content changes alter the digest.
- `test_C106_ROLE_ACCESS_RELATIONS.py` adds a direct provenance control for `(Item(1), None)` versus `(Item(1), Item(2))`, `(Item(2), None)` and reversed order.
- `test_A97_LOCAL_SCIENTIFIC_CUSTODY.py` adds eight actual-Study controls: fresh/retained/no-job acquisition, issuer mutation refusal with returned-call charging, issuer exception with unknown call not charged and external mutation preserved, failed learn restoration, nested alias/record/counter restoration, node-cap refusal before issuer, `Study.investigate` post-adoption failure restoration, and direct `Study.investigate` no-job/fresh/retained paths.
- `pyproject.toml` version advances from `0.0.98` to `0.0.99`; `run_candidate.py` registers the new A97 court for neutral installed runs; exact source manifest regenerated with Git blob hashes for every changed/new pinned file.

## Post-repair execution at exact A100 source

1. `run_candidate.py`: **456 pinned files verified and Python syntax compiled**.
2. The same targeted matrix plus `test_A97_LOCAL_SCIENTIFIC_CUSTODY.py`: **79 passed in 144.55s**, zero failed/skipped. This includes A96/A94 lexical concern controls, A97 C102/C80/D45 custody controls, and C103–C110 source courts.
3. `mastra/test_*.py` (all 27 inherited mastra test modules): **118 passed in 188.81s**. This covers real Study/Field/rivals/predict/participation callers with the new optional `custody_hold` signature and `_receive` contracts.
4. `test_A97_LOCAL_SCIENTIFIC_CUSTODY.py` alone: **8 passed in 8.72s**, after a test-side correction that stopped requiring `state.unchanged()` for the deliberately incremented `calls` counter after `restore(returned=2)`.

## Limits and remains

- Full candidate source suite (all collected tests) and official isolated wheel install/neutral courts were **NOT_RUN** in this increment; native union build/verification also NOT_RUN.
- B78–B123, C111 and D79–D81 remain to be received/integrated against live common; no native/protected/source/actor/paid/C11/FORGE/FF grant or mirror write is claimed.
- This receipt records actual executed tests and code changes only; distinct nonauthor review and G4 owner receiving remain outstanding.
