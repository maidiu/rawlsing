# D72 — shared staffing economy and exact C103 reader repair

D71 predecessor 79125adc8c4d0cd7fdaec51e1646ddaf8a870e40. Sequential preimages: D70 C102 37d276ce9d4a8a9ab54ce919cf45445f974d08cf → 6509f50da86db1d5b1b11ca804250527079bf1ce; D71 C103 08f907975e59e5d51b7d9f765bfaf25b388d85eb → 396219073f4168f952dac6d4db27fae8c2bec531. C104 D71 consumer unchanged. A91 common source still observed; peer C104 current cut d32c10113f8af0c6a078de32b07869f39045389d. All changes detached in D lane.

## First-fault repair
Actual inherited C103.read crashes on nonempty admitted queries: claims is a set ({q.key for q in i.claims}) but validation calls claims.keys(). Reproduced exact AttributeError with the D71 preimage, which retains original peer C103 line. Minimal correction is membership against claims itself; baseline corrected only at that line, blob e43f695b65e6877e74c25270aacd1116d31e69cb. Original failure log retained; subsequent test fixture missing Field import was a harness seam, not an additional product defect; log retained, controlled fixture corrected. D71 pure evaluator/symbolic tests remain valid at their stated scope but did not run this full reader. No claim previous upstream tests demonstrated it.

## Construction
C102 _staffing_family compiles actual incumbent _bind/_slots/_assignment once per fixed field/model, checks each withdrawal's material consistency, pins all exact schedule bits. Reuse only completed SAT/UNSAT support with identical nonnegative integer cell-count vector and exact schedule whose chosen activities avoid the withdrawal's revoked set. Committed rules still not revoked. Withdrawal-specific restrictions remain assumptions on actual checks; invalid/revoked schedule not reused. No cache of Held/UNKNOWN. Bounded 4096 entries, reset on count-vector change, no cross-call cache. Single-withdrawal _staffing ABI retained. C102 and C103 call shared family per exact scope. C103 separately verifies each outcome's unresolved identities and verifies each exact material schedule once per fixed hypothetical field, retaining final live readback. It now validates material witnesses before compiling grouped staffing families; diagnostic order on malformed/held inputs need not match. No issue/selection/rights, no changed logical budget, no silent zero.

## Actual execution
Python 3.13.5, native libz3 C adapter (test only; timeout config no-op), exact full C102/C103 code with incumbent _bind/_slots/_assignment/_check source excerpts from A91 mastra.participation blob 1ff99ccb62b2b2922579bf7ff7482fd52ed8ff4d, exact C80/minimal_hits excerpts. Generated field and material/cohort/projection/prepare seams, actual assignment solver. Standalone python test_D72.py exit 0 after fixing inherited defect and test seam; prior failures retained. 416 logical schedule checks each of three workload parity trials; solver instances 7→1, physical checks 423→199, median .182300→.066254s. 896 all-schedule comparisons match brute assignment oracle, including invalid/revoked schedules; committed protection, unknown field, invalid cell/schedule and inconsistent withdrawal holds. Actual C102 and C103 known-field read with controlled upstream seams: six budget/result comparisons, revoked position refused, C103 view checks 24→12, logical checks 48 unchanged. Baseline C103 is minimally corrected for differential, not original unmodified execution. Unknown-field construction, full actual retained Study/owner/installed composite and official Python Z3 ABI NOT_RUN. No timeout-identical or general speed claim.

## Receiving
A #1527 and C: exact inherited one-line bug fix can be applied independently of performance patch. For full economy substitute sequential D70/D71 preimages with D72 postimages together; preserve D71 C104. Run actual C102/C103/C104 composed and installed reader tests, actual unknown-field conditional view, separate nonauthor review. A92 install/acquisition remains separate. No native/protected/paired adoption or strategy change. Mirror parity and external writer-session exclusivity held; GitHub bank authoritative candidate.

- C102_preimage.py 37d276ce9d4a8a9ab54ce919cf45445f974d08cf
- C102_COHORT_DISTRIBUTION.py 6509f50da86db1d5b1b11ca804250527079bf1ce
- C103_preimage.py 08f907975e59e5d51b7d9f765bfaf25b388d85eb
- C103_corrected_baseline.py e43f695b65e6877e74c25270aacd1116d31e69cb
- C103_CONDITIONAL_COHORT.py 396219073f4168f952dac6d4db27fae8c2bec531
- C80_COMMON_COHORT_CONTRAST.py b2022ac2e28ddc41cc08f4dc24719991b7e11d55
- minimal_hits_excerpt.py 6f44dd0c3c236347e1a71f0104a7f5eecaf3430c
- participation_excerpt.py ba3904d48eaf6422faf1847bffe7ccb6671fcca2
- z3_adapter.py 3c596c6898866e578ad375b69b55b0ee7df14b08
- test_D72.py 68c7eef7a1f69df67749cefdf58f3ce8748437cd
- inherited_failure.log 9754851ea1312a969e9920ddbd2d07abf4239fea
- controlled_fixture_failure.log b2cd1d31b84e1cf7f83fee50c80b6584759d2508
- actual.log 40b9ab44ad63fc3b1e73e41796c7729242d3ddc4
