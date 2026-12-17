# B176 — reproducible source-level integration input

Parent 17cc5f8a8bf13e18978896a96957854e7bf2bfe8; A116 db47cb2067aa899e46e3ca59e2839fdc5ca9247f; tree 875857be9c12b48430656e4c8f14ec4496d54408. Every file is an exact existing Git blob from A116 overlay, its preserved-native source lock, or latest CEI-B final postimage. Exact complete tree equality verified: 1,020 files (964 A inputs, 56 B runtime/test paths), no A/B path conflicts. The subtree is a reproducible **test reconstruction, not a second runtime owner or adopted package**. A116's detached pyproject remains unchanged; does not include new B modules in an installed wheel. The native union metadata override blob 7a71d5bf2d44df953748a154a83334eb84788903 is not present in the accessible Git object store, so no native prospective tree reproduction is claimed. No common/native/protected branch changes.

Extract from a local clone with the bank ref fetched:

```sh
mkdir /tmp/cei-b176-source
 git archive <B176-bank-commit>:PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/CONSTITUTIVE_EXECUTION/RETURNS/B/B176_SOURCE_RECONSTRUCTION | tar -x -C /tmp/cei-b176-source
cd /tmp/cei-b176-source
python -m pytest -q test_B149* test_B150* test_B151* test_B152* test_B153* test_B154* test_B155* test_B156* test_B157* test_B158* test_B159* test_B160* test_B161* test_B162* test_B163* test_B164* test_B165* test_B166* test_B167* test_B169* test_B170* test_B171* test_B172* test_B173* test_B174* test_B175* test_U02* test_U03*
```

Requires the declared A116 dependencies already available; no paid provider. Replace placeholder with actual bank HEAD containing the subtree. Local reconstructed subset 89 passed; **full tree NOT_RUN** in this environment. C91/C92 dependency traversal exceeded connector per-call limits, and there is no authenticated local repository checkout. Do not confuse tree equality with runtime execution. Independent receiving remains pending. See manifest for exact pin map and explicit test command.
