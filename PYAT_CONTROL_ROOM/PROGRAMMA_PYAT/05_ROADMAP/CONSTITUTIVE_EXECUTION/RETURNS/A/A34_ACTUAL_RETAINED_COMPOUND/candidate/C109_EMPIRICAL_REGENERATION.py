"""Additive empirical revision over an unchanged constituted material world.
Old and revised live studies must both be available. No source/receipt issuance.
"""
from dataclasses import dataclass, replace


class EmpiricalHold(RuntimeError):
    pass


@dataclass(frozen=True)
class Plan:
    inquiry: object
    snapshot: object
    receipts: tuple
    warrant: str


@dataclass(frozen=True)
class Step:
    plan: Plan
    state: str
    pending: tuple = ()
    inquiry: object = None
    carried: tuple = ()  # (original independently admitted receipt, proposed successor)
    audit: tuple = ()
    result: object = None


def _addition(old, new):
    if old.basis != new.basis or old.axes != new.axes or not old.basis.frame:
        raise EmpiricalHold('changed frame, clock, or axis meaning')
    # Consume exact multiplicities in new-source order. The owner's immutable
    # Bound records are hashable; retain equality-only behavior for other
    # compatible records (including unhashable evidence).
    from collections import Counter
    try:
        owed = Counter(old.bounds)
        remaining = len(old.bounds)
        residual = []
        for bound in new.bounds:
            if owed.get(bound, 0):
                owed[bound] -= 1
                remaining -= 1
            else:
                residual.append(bound)
        if remaining:
            raise EmpiricalHold('nonadditive evidence revision requires separate inquiry')
    except TypeError:
        residual = list(new.bounds)
        for bound in old.bounds:
            if bound not in residual:
                raise EmpiricalHold('nonadditive evidence revision requires separate inquiry')
            residual.remove(bound)
    if not residual or any(b.basis != new.basis or not b.source for b in residual):
        raise EmpiricalHold('no qualified additive evidence')
    return tuple(residual)


def _index(reading):
    rows = {}; labels = []
    for c in reading.material.cases:
        for o in c.outcomes:
            keys = {}
            for s in o.schedules:
                k = (c.scope, c.withdrawn, s)
                if k in rows:
                    raise EmpiricalHold('duplicate material witness')
                rows[k] = (o.attained, o.gross, o.burdens, o.controllers, o.unresolved)
                keys[s] = k
            labels.append(keys)
    laws = {}
    for law in reading.laws:
        key = (frozenset(law.focus_counts), tuple(frozenset(r) for r in law.offer_counts))
        if key in laws or len(law.schedules) != len(labels):
            raise EmpiricalHold('aliased or incomplete projected law')
        keep = set()
        for ids, schedules in zip(labels, law.schedules):
            try:
                keep.update(ids[s] for s in schedules)
            except KeyError:
                raise EmpiricalHold('unbound scientific witness') from None
        laws[key] = frozenset(keep)
    return rows, laws


def _audit(before, after):
    a, al = _index(before); b, bl = _index(after)
    if a != b or before.views != after.views:
        raise EmpiricalHold('empirical evidence changed material constitution')
    if not bl or not bl.keys() <= al.keys() or any(al[k] != bl[k] for k in bl):
        raise EmpiricalHold('new law or changed same-law staffing under additive evidence')
    return len(a), len(al), len(bl), sum(map(len, al.values())), sum(map(len, bl.values()))


def _carry(old, new, receipts, admitted):
    from C104_JOINT_INQUIRY import Receipt
    if new.questions != old.questions:
        raise EmpiricalHold('changed question identity during empirical revision')
    seen = set(); out = []
    for r in receipts:
        if (type(r) is not Receipt or r not in admitted or r.inquiry != old
                or r.question not in old.questions or r.question.key in seen or not r.source or not r.warrant):
            raise EmpiricalHold('unadmitted or duplicate prior receipt')
        seen.add(r.question.key)
        out.append((r, replace(r, inquiry=new)))
    return tuple(out)


def _cube_keys(result):
    laws = result.conditional.laws
    law_keys = {}; out = set()
    for j, items in result.cubes:
        # Normalize each referenced law once, not once per grant cube.
        if j not in law_keys:
            law = laws[j]
            law_keys[j] = (frozenset(law.focus_counts), tuple(frozenset(v) for v in law.offer_counts))
        out.add((*law_keys[j], frozenset(items)))
    return out


def _cube_audit(before, after):
    allowed = {(frozenset(l.focus_counts), tuple(frozenset(v) for v in l.offer_counts))
               for l in after.conditional.laws}
    expected = {k for k in _cube_keys(before) if k[:2] in allowed}
    if _cube_keys(after) != expected:
        raise EmpiricalHold('changed receipt-conditioned grant support')

def advance(old_study, new_study, plan, *, admitted, join_limits=None,
            conditional_limits=None, relation_budget=4096, **budgets):
    from C35_TARGET_FAMILY import Snapshot, capture
    from C97_SITUATED_PARTICIPATION import prepare as science, dependencies, receive
    from C75_PARTICIPATION_BRIDGE import _prepare
    from C74_INTERPENETRATION import JoinIntent
    from C102_COHORT_DISTRIBUTION import Request as Distribution
    from C103_CONDITIONAL_COHORT import Request as Conditional, read as conditional_read
    from C104_JOINT_INQUIRY import Inquiry
    from C105_CORRELATED_ACCESS import read as correlated
    from C106_ROLE_ACCESS_RELATIONS import prepare as local_prepare
    from C107_JOINED_ACCESS import prepare as joined_prepare
    from mastra.families import Inconsistent
    if (type(plan) is not Plan or plan not in admitted or not plan.warrant
            or type(plan.inquiry) is not Inquiry or plan.inquiry not in admitted
            or type(plan.snapshot) is not Snapshot or plan.snapshot not in admitted):
        raise EmpiricalHold('unadmitted empirical revision plan')
    old = plan.inquiry; oldbase = old.base.base; c = oldbase.comparison; p = c.prepared
    limits = join_limits or {}; i = p.intent
    def live():
        if (capture(old_study) != i.snapshot or capture(new_study) != plan.snapshot
                or any(x not in admitted for x in (plan, old, old.base, oldbase, c, p, oldbase.position,
                                                    i.snapshot, plan.snapshot, *c.queries, *old.questions, *plan.receipts))):
            raise EmpiricalHold('changed snapshot or original admission')
        return _addition(i.snapshot, plan.snapshot)
    live()
    actual, oldpairs = _prepare(old_study, i, admitted, limits)
    if actual != p or any(m not in admitted for _, m in oldpairs):
        raise EmpiricalHold('changed prior scientific correspondence')
    def need(state, *objects):
        missing = []
        for obj in objects:
            if obj not in admitted and obj not in missing:
                missing.append(obj)
        live()
        return Step(plan, state, tuple(missing)) if missing else None
    s = replace(i.derivation.search, snapshot=plan.snapshot)
    if (hold := need('AWAIT_REVISED_PROFILE_SEARCH', s)): return hold
    q = science(new_study, s, admitted=admitted, link_budget=i.derivation.link_budget, **limits)
    if q.state != 'COMPLETE_BOUNDED_SITUATED_PROFILE_CORRESPONDENCE':
        return Step(plan, 'UNSEARCHED_PROFILE')
    if q.links != i.links:
        raise EmpiricalHold('additive evidence changed profile meanings')
    if (hold := need('AWAIT_REVISED_PROFILE_LINKS', *dependencies(q))): return hold
    intent = receive(new_study, q, admitted=admitted, warrant=plan.warrant, **limits)
    if (hold := need('AWAIT_REVISED_PARTICIPATION', intent)): return hold
    bridge, pairs = _prepare(new_study, intent, admitted, limits)
    if tuple((x.field.scope, x.origins) for x, _ in pairs) != tuple((x.field.scope, x.origins) for x, _ in oldpairs):
        raise EmpiricalHold('changed material case correspondence')
    if (hold := need('AWAIT_REVISED_BRIDGE', bridge, *(m for _, m in pairs))): return hold
    comp = replace(c, prepared=bridge)
    base = Conditional(Distribution(comp, oldbase.position, plan.warrant), plan.warrant)
    inquiry = Inquiry(base, old.questions, plan.warrant)
    carried = _carry(old, inquiry, plan.receipts, admitted)
    if (hold := need('AWAIT_REVISED_INQUIRY', comp, base.base, base, inquiry, *(b for _, b in carried))): return hold
    prep = joined_prepare if type(i.joined) is JoinIntent else local_prepare
    before_rel = prep(old_study, old, admitted=admitted, join_limits=limits, budget=relation_budget)
    after_rel = prep(new_study, inquiry, admitted=admitted, join_limits=limits, budget=relation_budget)
    if any(not r.state.startswith('COMPLETE_BOUNDED_') for r in (before_rel, after_rel)):
        return Step(plan, 'UNSEARCHED_ROLE_RELATIONS', inquiry=inquiry, carried=carried)
    if tuple((r.axes, r.grants, r.rows) for r in before_rel.relations) != tuple((r.axes, r.grants, r.rows) for r in after_rel.relations):
        raise EmpiricalHold('changed institutional grant relations')
    if (hold := need('AWAIT_ROLE_RELATIONS', before_rel, after_rel, *before_rel.relations, *after_rel.relations)): return hold
    cl = {'pair_budget': 1, 'package_budget': 1, **(conditional_limits or {})}
    before = correlated(old_study, old, admitted=admitted, relations=before_rel.relations, receipts=plan.receipts,
                        join_limits=limits, conditional_limits=cl, **budgets)
    try:
        after = correlated(new_study, inquiry, admitted=admitted, relations=after_rel.relations,
                           receipts=tuple(b for _, b in carried), join_limits=limits, conditional_limits=cl, **budgets)
    except Inconsistent:
        live()
        return Step(plan, 'INCONSISTENT_ADDITIVE_EMPIRICAL_EVIDENCE', inquiry=inquiry, carried=carried)
    complete = ('COMPLETE_BOUNDED_CONDITIONAL_COHORT','COMPLETE_NO_SUFFICIENT_OFFER','UNSEARCHED_INQUIRY_BUDGET')
    if before.conditional.state not in complete or after.conditional.state not in complete:
        return Step(plan, 'UNSEARCHED_CONDITIONAL_REPLAY', inquiry=inquiry, carried=carried, result=after)
    audit = _audit(before.conditional, after.conditional)
    if any(r.state in ('UNSEARCHED_RELATIONAL_JOIN', 'UNSEARCHED_CONDITIONAL_SUPPORT') for r in (before, after)):
        return Step(plan, 'UNSEARCHED_RECEIPT_CONTRACTION', inquiry=inquiry, carried=carried, audit=audit, result=after)
    _cube_audit(before, after)
    live()
    if any(x not in admitted for x in (inquiry, bridge, before_rel, after_rel, *before_rel.relations, *after_rel.relations, *(b for _, b in carried))):
        raise EmpiricalHold('revision admission changed')
    return Step(plan, after.state, inquiry=inquiry, carried=carried, audit=audit, result=after)
