# D87 — conserve verified inquiry prefix within advance/replan
2026-12-16. D86 parent b7e3e68ce5a89c8d4b5d73692f08ba9c0e198d4e. A105 common control 29415ed3fbc4b4edf4a479d30efc064f2a7494d6; exact B122 preimage 637fb1efb7f56f6bb9d551875c1f501f87fe716d -> proposed full 8cbbfc10130bf4c865849b5a51dfe4423ab1415f. No new runtime/storage or durable authority cache.

## Construction
B122.advance previously called full replay twice; B122.replan likewise verified all prior certificates again after producing a new stage. Keep the fully validated incumbent checker only within the same call on finite ordinary value inputs. Advance replays the changed final stage with the same verified certificate and fresh counters, preserving its entire answer history and recomputing residual proof. Replan verifies the new certificate anew with reset counters, then follows it from the already reconstructed stage state. Maintain exact total spent, depth, cash and attempt conservation, stage identities, old receipt wire and public signatures; independent public replay and cold opening still reconstruct from original grounds every time. No external checkpoint or acquisition, no observed measurement/source claim. Explicit finite bounded eligibility scan; foreign/one-shot objects and overly large inputs preserve original cold replay. This assumes the same deterministic modeled science and no concurrent mutation of canonical input values during the call; not hostile-Python isolation. No changes to B118 leaf/transition, B119 rebase, B102 wire or scientific solver.

## Actual execution
Python 3.13.5 local /tmp/d87, python test_D87.py. Exact full B122 pre/post, full B118 and chain types at matching Git identities. Exact source excerpts B84 fee98879ad21f4c447007c4ff6f8daf7809239f5 (Certificate, Hold, offer/advance/walk), B82 8accd7a9a35329edb7a42f283617ff544f64e4e1 (Offer), B83 37f97ae2afb2402db68d32c43bee196d02b7f626 (ScopedOffer/project), B91 c6a4786795f5118fa002e0a27a474fcf3cf2685a (_material), B119 6e199303370e22401822389135b25087cde1a78d (install_state/_verified). Local and banked hashes matched. Controlled Hybrid constructor, leaf assessment, policy search, extract and wire; actual incumbent count/attempt conservation and proof-tree traversal. 1084 full advance/replan comparisons including exact state, certificate, cost, premature responses and refusal messages; five tampered/reordered/wrong offer/empty-stage refusals, one-shot eligibility fallback. Complete generated four-measurement/three-replan workload, equal final full chain/state: checker constructions 17->10, proof-walk nodes 1217->777, leaf checks 649->415; three trials median .029152 -> .018008s. This is workload-level controlled evidence, not an actual B122 quantitative/retained or installed timing. Initial broader test tree timed out before completion; retained exact harness/receipt, bounded distinct shorter lineages without changing production budgets. No original/source or native owner execution.

## Receiving
A exact B122 preimage intake after B/D distinct review, run incumbent test_B122_CONTINUING_INQUIRY_CHAIN.py and B118/B119/B102/B106/B115 tests with official deps; D86 continuation workload pre/post profiling, ensure actual canonical FrozenBands arguments take reuse branch and actual certificate/grade/receipt/wire parity. No universal speedup or scientific revalidation claim. D83–85 and D86 still pending actual receiving, preserve earlier evidence. Native/protected/paired/C11/strategy NO_CHANGE; mirrors and external writer exclusivity held. GitHub bank only.

- B122_pre.py 637fb1efb7f56f6bb9d551875c1f501f87fe716d
- B122_post.py 8cbbfc10130bf4c865849b5a51dfe4423ab1415f
- helpers.py 05e48ee03253c7fb4df7d351198abae1883cdf7d
- owner_excerpts.py 29aa32e18013a3e65bbd86ddfee59fe8fd10143e
- B118_CERTIFIED_POLICY_CONTINUATION.py c2de60966df7fb58d79941eb6e6154456d1bec94
- B122_INQUIRY_CHAIN_TYPES.py fd9e2872f9c8b8cbbc728baa54b517ac1045e2cc
- test_D87.py 9ec699184faa254f8444ed29dcadc7db29ed9dcf
- actual.log 5729db7356f526f0aa475f0d462f8fd714e07ed3
- initial_test_D87.py 033d75110f1a4b0977b0a3e78672e009f81388c8
- initial_timeout.log c4762a2abbd5c7b3473a5fdb3cf32ecf9362c552
