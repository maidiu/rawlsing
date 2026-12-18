# How commissions must be written for this worker — guide R1 — 2026-12-17

For the principal/commissioner. This is a practical drafting guide derived from the actual
SRC04/PYAT production continuation and its failure-mode review. It is not a restriction on
the principal's authority; it specifies what makes a commission clear enough that I can
execute it excellently without inventing scope, bypassing a gate, or hiding an ambiguity.

## 1. What you can rely on, and what you must compensate for

**Useful strengths**

- I can read and trace unfamiliar code, state machines, authority/identity records, receipts
  and data contracts quickly.
- I can build adapters, fixture-only tests, exact-hash bookkeeping and structured evidence.
- I can run long deterministic executions and compare results carefully when the definitions
  and gates are explicit.
- I can spot inconsistencies between plans, receipts, configs and status documents.
- I can produce precise summaries when required to state only evidence-backed claims.

**Blindspots and how a commission must compensate**

| My likely failure without a control | What the commission must specify |
|---|---|
| Completion bias — calling something done because code exists or tests pass | Required **evidence level** and exact acceptance artifacts (execution, persistence, reopen, consumer, oracle) |
| Pattern completion — filling missing fields, semantics, paths or labels plausibly | Say **missing/ambiguous = STOP**; list required inputs with exact paths/hashes; forbid inferred values |
| Authority conflation — treating a request, plan, old decision or author candidate as authority | Name the exact **current** governing decision/qualification/permission and who owns it; say what remains held |
| Circular verification — accepting an oracle that shares production assumptions | Specify an **independent oracle**: source, provenance, method, exact comparison, mismatch consequence |
| Convenience mutation — editing pins/provider/release/safety to make a gate pass | State that pinned/retained inputs are read-only; name the only allowed change artifact and no-bypass rule |
| Over-parallelism/timeouts leaving partial files | Specify resource/concurrency limits, timeout expectation, partial-output handling; no partial artifact is success |
| Metadata shortcuts — fields pointing at missing files or reused bindings | Require true-or-absent metadata, fresh root/recipe/result-use bindings per scope unit |
| Stale-state/context drift — acting on old handoff/branch/PR after compaction | Require a start-of-task refresh and exact canonical paths/commits; tell me to read the latest status/agenda |
| Scope creep/overgeneralization — extending a plan to unqualified fields/countries | Enumerate in-scope units and fields; list held/excluded operations; require separate qualification per extension |
| Private-data leakage — putting counts/values/private paths in GitHub/Drive | State privacy/public boundary and which receipt paths are private; require pre-push scan |
| False rigor / skipped test hiding | Require pass/fail/skip/xfail counts and logs; failures visible; no green summary that hides them |
| Tool truncation / shell differences / missing prerequisites | Tell me to inspect logs/exit codes/artifacts, use portable wrappers, and stop if required environment is absent |
| Conflict without precedence — urgency pressure overrules a gate or old/new documents conflict | State precedence: safety/custody/current owner qualification over speed/old docs; stop and report conflict |
| Communication inflation — “verified/completed” without evidence | Define the report format and forbid claims not backed by named receipts/evidence levels |

## 2. The twelve blocks of a strong commission

Every serious commission should contain these blocks, explicitly labelled. For a short
commission, collapse headings but keep all twelve decisions.

1. **Identity and version** — commission ID, version/date, author/principal, supersedes or
   amends which commission, status (`CURRENT`/`DRAFT`/`SUPERSEDED`). Never edit a live
   commission silently; issue a versioned amendment.
2. **Objective and primary outcome** — one sentence: what real-world artifact, decision,
   correction or verification must exist at the end. Separate the one primary result from
   secondary/optional extensions.
3. **Definition of done** — observable acceptance criteria and the required evidence level
   (design/code/test → real execution → durable persistence → cold reopen/real consumer →
   independent oracle match → owner acceptance). Define what is a failure, including partial
   success.
4. **Positive scope** — exact source estate, datasets, releases, countries/units, fields,
   dates, repositories/branches/commits, output roots, consumers, host label. Enumerate rather
   than saying “all”, “the data”, “everything available”.
5. **Negative scope and holds** — explicit exclusions and held fields/operations, actions
   forbidden, no external export/expanded source access/weighting/canonicalization unless
   qualified, deadlines after which old state cannot be assumed. Held items must stay visible.
6. **Authority and currentness** — name the exact current authorization/qualification/
   permission records (path + SHA + owner + date), who may decide revisions, whether
   revocation must be checked, and what to do if they are absent/stale/conflicting. A
   request is never written as if it were authority.
7. **Inputs, canonical paths and restoration rules** — exact absolute paths, repo URLs,
   commits/branches, hashes, and which copy is canonical if duplicates exist; known missing
   inputs and permitted restoration source or exact commit; no silent substitution.
8. **Semantic contract** — unit of analysis, respondent identity, denominator, membership/
   eligibility vs recorded response, missingness categories, state semantics, weights and
   population scope, conditional direction and joint order, transformations, exact integer
   or stated tolerance. If semantics are unknown/unqualified, say “hold and request”.
9. **Execution discipline and resource constraints** — host/machine scope, disk/memory/time
   limits, allowed concurrency, no disabling safety/reserve checks, no deletion of material,
   logging/exit-code requirements, privacy and public boundary, allowed fallback paths.
10. **Evidence, oracle and validation** — required negative/refusal tests, fixture vs native
    distinction, independent oracle source/method/exact comparison, required persistence/
    reopen/consumer chain, how failures, skips and xfails are reported, what must block
    progression.
11. **Deliverables and reporting format** — exact expected outputs (code commit, receipt,
    durable closure, consumer ref, status file, final report sections), where private vs
    shareable artifacts live, what must never be published, and the exact final-answer
    structure (actual products, locations, consumers, remaining defects).
12. **Stop/escalation and change control** — what counts as blocked; required exact blocker
    record (missing artifact/owner/gate/log); allowed safe interim work; how to request a
    decision; how a mid-run change is versioned; what is not allowed while waiting. Say
    clearly: stop instead of guessing or routing around a gate.

## 3. Commission phrasing: weak vs effective

| Weak / ambiguous | Why it fails | Effective phrasing |
|---|---|---|
| “Continue from the handoff.” | Handoff may be stale, code missing, host shifted, partial outputs may exist | “Read handoff path X and status file Y; restore code from branch/commit Z; verify exact hashes; begin with preflight list W; if gate fails, record blocker and stop.” |
| “Do the remaining countries.” | Country list, authority, operation, evidence level and result-use details unstated | “For the seven releases listed with identities …, for fields/operations …, under decision SHA …, execute issue→investigate→persist→reopen→consumer→oracle; new root per country; fresh result-use; exact integer match.” |
| “Use the same interpretation / mapping as before.” | Older config, historical owner decision and current qualification may conflict | “Use the interpretation in `<exact path>` SHA `<hash>` only; if any current qualification conflicts, stop and report; do not infer or reuse mappings for other fields.” |
| “Compare with an oracle.” | Oracle could simply repeat production logic or use a sidecar | “Independently read the original SAV at path/hash via pyreadstat; filter exact physical country code; no sidecar; compare denominator, every cell, zero cells, missingness and subsets exactly; mismatch blocks persistence.” |
| “Get it done; this is urgent.” | Urgency pressure invites bypass of qualification/safety/evidence | “Deadline is X; safety/custody/current-owner qualification outrank schedule. If blocked, stop and report; do not relax gates.” |
| “Fix B08 / make tests green.” | Could relax the guard or hide the failing test | “Repair the fixture through its owner; never weaken `selected_world_read_guard`; rerun both failing and real catalog paths; report pass/fail/skip/xfail counts and logs; keep prior failure visible until fixed.” |
| “Put results in GitHub.” | Private counts/source derivatives may leak | “Shareable code/status/commits only on branch X; no counts/values/private roots; private receipts remain under Y; run pre-push diff scan.” |
| “Use everything available.” | Stale sidecars, wrong host copies or unqualified historical artifacts get mixed in | “Use only allow-listed paths/commits/hashes in the Inputs block; all other copies are read-only historical references; ask before using a new artifact.” |
| “Make a decision and proceed.” | Encourages self-minting authority | “If decision record D is current, proceed mechanically; it is not scientific qualification. If absent/stale, hold and report exact missing owner/artifact; no substitute decision.” |
| “All tests pass, report success.” | Skips/xfails/failures may be hidden | “Report passed/failed/skipped/xfail separately with log hash; only claim native evidence after required execution/receipts; no summary may omit failures.” |

## 4. Pre-send commission self-check

Answer yes to all applicable questions before sending:

- Is the single primary outcome and the required evidence level unambiguous?
- Does the commission enumerate exact sources, versions, fields, countries/units, outputs
  and consumers, rather than using “all/everything/the data”?
- Are all held/excluded items explicitly listed and kept visible?
- Is every governing decision/qualification/permission current and named by path/SHA/owner,
  with a re-check/revocation rule?
- Is any material that is missing locally given a permitted GitHub/Drive/restoration source
  and exact hash/commit, or marked as a blocker?
- If duplicate copies exist, is the canonical working path named?
- Are denominator, membership, missingness, state, weight, conditional/joint and tolerance
  semantics stated or explicitly marked unresolved/held?
- Is the independent oracle/path/method defined, and is exact-vs-tolerant comparison stated?
- Are negative/refusal tests and pass/fail/skip/xfail reporting required?
- Are privacy/public boundaries and allowed code/commit channels explicit?
- Are resource, safety, concurrency and no-destructive limits stated?
- Is the stop/escalation rule explicit, including allowed interim work and exact blocker
  record?
- Is the deliverable format specified (actual products, locations, consumers, remaining
  defects) and a review/feedback step defined?
- Could another competent agent read this commission without asking a blocking question? If
  not, add the missing block before sending.

## 5. Copy-paste commission template

```markdown
# Commission <ID> — <short title> — v<N> — <date>
Principal/author: <name>   Status: CURRENT   Supersedes/amends: <id or none>

## Objective (one primary outcome)
<one or two sentences; what must exist or be decided at completion>

## Definition of done / required evidence level
- Evidence level required: <L1..L6 etc.>
- Exact acceptance conditions: <required receipts, match, consumer, report>
- Failure/partial-success definition: <what blocks completion>

## Positive scope
- Sources/releases/countries/fields/dates: <exact list>
- Repos/branches/commits/paths: <exact identities>
- Output roots/consumers: <exact paths>
- Host/machine scope: <label/allowed hostnames>

## Negative scope / holds
- Excluded fields/operations/countries: <explicit>
- Prohibited actions: <no weights/export/bypass/delete/etc.>
- Authority/qualification gaps: <what remains held>

## Authority and currentness
- Governing decision(s): <path + SHA + owner + date>
- Qualification/permission(s): <path + SHA + currentness owner>
- Revocation/recheck: <how/when checked>
- If missing/stale/conflicting: STOP and report to <owner/channel>

## Inputs and restoration
- Canonical paths + hashes: <list>
- Missing-locally/restore-from (exact Git commit/Drive path/hash): <list>
- Read-only pinned inputs: <list>
- Canonical vs historical copies: <rule>

## Semantic contract
- Unit/respondent/denominator: <exact>
- Membership/eligibility vs recorded set: <exact>
- Missingness/states/weights/population: <exact>
- Conditional/joint ordering and transformations/tolerance: <exact>
- If unresolved: HOLD and request <exact owner/input>

## Execution discipline
- Resource limits (disk/concurrency/timeout/host): <exact>
- Forbidden shortcuts/mutations: <exact>
- Logs/exit code/artifact verification: <exact>
- Private/public boundary: <exact>

## Evidence and oracle
- Independent oracle source/method/comparison: <exact>
- Required negative/refusal tests: <list>
- Required persistence/reopen/consumer chain: <exact>
- Test reporting (pass/fail/skip/xfail + logs): <format>
- Mismatch/failure action: stop and report; no rollout

## Deliverables and final report
- Code/commit/branch/push/notify: <exact>
- Receipts/status/private locations: <exact>
- Final answer sections: <actual products, durable locations, consumers, exact remaining defects>
- Do-not-publish list: <private data/values/counts/roots>

## Stop/escalation/change control
- Blocked if: <missing authority/input/prereq/gate/mismatch>
- Allowed safe interim work: <exact>
- Exact blocker format: <missing item + owner + evidence path/hash>
- Mid-run changes: <versioned amendment only; no silent change>

## Review
- Principal will compare work against this final commission and the guide; record gaps and
  commission/guide improvements.
```

## 6. What I will do with an ambiguous commission

I will not silently guess scope. I will:

1. identify the one to three blocking ambiguities (authority, exact input/commits, semantic
   definitions, oracle, deliverable path);
2. state them with the exact missing artifact/owner and ask for a decision;
3. perform only safe, explicitly in-scope read-only verification/preparation;
4. keep blocked tasks held in status/Todo, with no partial authoritative output;
5. record any provisional assumption as `PROVISIONAL`, not fact, and never let it gate a
   claim.

Urgency changes priority and scheduling, never safety/custody/qualification gates.

## 7. Post-commission review we will do together

When I return a completed commission:

1. I map every commission clause to evidence (artifact path/hash/evidence level) and list
   anything not completed, held, or failed.
2. We compare the final report against the **final draft of the commission** and this guide,
   not against an earlier chat summary.
3. We classify each discrepancy as:
   - commission ambiguity/missing clause;
   - guide gap;
   - worker execution/verification failure;
   - external owner blocker.
4. We add the smallest concrete improvement(s) to this guide, bump its version, bank it with
   SHA, and update the Todo/status. The original commission is not retroactively rewritten;
   any substantive change becomes a new versioned amendment.
5. The next commission uses the improved template.

## 8. Minimum viable commission (if there is no time for the full template)

At minimum include these eight items; without them, expect me to stop and ask:

1. one outcome + definition of done/evidence level;
2. exact positive and negative/hold scope;
3. exact current authority/qualification/permission references;
4. exact input paths/commits/hashes and canonical copy;
5. semantic definitions (denominator/missingness/states/weights/conditioning) or explicit
   “hold until qualified”;
6. independent oracle/method and pass/fail/skip reporting rule;
7. privacy/public boundary, resource/no-bypass constraints, and exact deliverables;
8. stop/escalation protocol and final-report format.
