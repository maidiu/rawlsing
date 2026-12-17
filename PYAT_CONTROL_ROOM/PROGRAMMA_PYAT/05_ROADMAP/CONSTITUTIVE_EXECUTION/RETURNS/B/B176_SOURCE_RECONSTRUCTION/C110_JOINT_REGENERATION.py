"""Compose C108 access and C109 additive empirical revision without auto-admission.
Role-derived relations only; old receipts constrain the model, never issue access.
"""
from dataclasses import dataclass, replace


class JointHold(RuntimeError):
    pass


@dataclass(frozen=True)
class Plan:
    access: object  # exact C108 Plan
    snapshot: object  # successor live C35 snapshot
    receipts: tuple  # original inquiry's independently admitted receipts
    warrant: str


@dataclass(frozen=True)
class Step:
    plan: Plan
    state: str
    pending: tuple = ()
    access_step: object = None
    empirical_step: object = None
    carried: tuple = ()
    discharged: tuple = ()
    conflicts: tuple = ()
    audit: tuple = ()


def _transport(old, new, receipts, retired, mapping, admitted, receipt_type):
    """Conserve the entire question inventory; distinguish carry/discharge/conflict."""
    targets = {}; settled = {}
    if len({v[0] for v in mapping.values()}) != len(mapping):
        raise JointHold('aliased successor scope')
    for q in old.questions:
        if q.key in targets or q.key in settled:
            raise JointHold('duplicate original question')
        if q.kind == 'empirical':
            targets[q.key] = q
        elif q.kind == 'access':
            scope, k = q.target
            if scope not in mapping: raise JointHold('unmapped original question')
            successor, decisions = mapping[scope]
            if k in decisions:
                if type(decisions[k]) is not bool: raise JointHold('invalid settled access')
                settled[q.key] = (q, decisions[k])
            else:
                targets[q.key] = replace(q, target=(successor, k))
        else: raise JointHold('unknown question kind')
    if (new.questions != tuple(targets.values()) or tuple(retired) != tuple(settled.values())):
        raise JointHold('changed successor question inventory')
    carried = []; discharged = []; conflicts = []; seen = set()
    for r in receipts:
        if (type(r) is not receipt_type or r not in admitted or r.inquiry != old
                or r.question not in old.questions or not r.source or not r.warrant or r.question.key in seen):
            raise JointHold('unadmitted, unbound or duplicate prior receipt')
        key = r.question.key; seen.add(key)
        if r.question.kind == 'access' and type(r.value) is not bool:
            raise JointHold('invalid access receipt')
        if key in settled:
            pair = (r, settled[key][1])
            (discharged if r.value is pair[1] else conflicts).append(pair)
        else:
            carried.append((r, replace(r, inquiry=new, question=targets[key])))
    return tuple(carried), tuple(discharged), tuple(conflicts)


def _law(law):
    return (frozenset(law.focus_counts), tuple(frozenset(v) for v in law.offer_counts))


def _unknown(reading):
    rows = tuple((scope, k) for scope, _, keys in reading.views for k in keys)
    if len(set(rows)) != len(rows): raise JointHold('duplicate unresolved activity')
    return set(rows)


def _projected_cubes(before, after, mapping, *, allow_law_contraction=False):
    """Project batch-conditioned old role worlds onto the new unresolved identities.
    Every role-derived grant vector is total over its old unknown activities.
    Refuse rather than guess at an unrelated partial grant relation.
    """
    old = before.conditional; new = after.conditional
    u = _unknown(old); v = _unknown(new)
    if len({x[0] for x in mapping.values()}) != len(mapping):
        raise JointHold('aliased successor scope')
    if not {s for s, _ in u} <= mapping.keys(): raise JointHold('missing scope map')
    resolved = {(s, k): b for s, (_, d) in mapping.items() for k, b in d.items()}
    if not resolved.keys() <= u or any(type(b) is not bool for b in resolved.values()):
        raise JointHold('unbound settled access')
    renaming = {(s, k): (mapping[s][0], k) for s, k in u if (s, k) not in resolved}
    if set(renaming.values()) != v: raise JointHold('changed unresolved grant vocabulary')
    a = tuple(_law(l) for l in old.laws); b = tuple(_law(l) for l in new.laws)
    # Intern exact semantic law keys once, preserving separate old/new order.
    a_index = {key: j for j, key in enumerate(a)}
    b_keys = set(b)
    if len(a_index) != len(a) or len(b_keys) != len(b): raise JointHold('aliased projected law')
    if (not b_keys <= a_index.keys() or (not allow_law_contraction and a_index.keys() != b_keys)):
        raise JointHold('changed empirical law family during access revision')
    successor_ids = tuple(a_index[key] for key in b)
    allowed = set(successor_ids)
    # Old and successor coordinates share the exact same bit for each
    # conserved scoped grant identity. No dependence on incoming row order.
    flags = {k: 1 << j for j, k in enumerate(u)}
    successor_flags = {target: flags[k] for k, target in renaming.items()}
    residual_mask = sum(successor_flags.values())
    settled_mask = sum(flags[k] for k in resolved)
    settled_true = sum(flags[k] for k, value in resolved.items() if value)
    def cubes(result, keys, variables, bits):
        rows = set()
        for j, items in result.cubes:
            d = dict(items)
            if (type(j) is not int or not 0 <= j < len(keys) or len(d) != len(items)
                    or d.keys() != variables or any(type(x) is not bool for x in d.values())):
                raise JointHold('incomplete or invalid role-derived grant world')
            mask = sum(bits[k] for k, value in d.items() if value)
            rows.add((keys[j], mask))
        return rows
    original = cubes(before, range(len(a)), u, flags)
    actual = cubes(after, successor_ids, v, successor_flags)
    expected = set()
    for law, mask in original:
        # Validate all original worlds, even laws removed by new evidence.
        if mask & settled_mask != settled_true:
            raise JointHold('batch-conditioned grant world contradicts received access')
        if law in allowed:
            expected.add((law, mask & residual_mask))
    if actual != expected: raise JointHold('lost or invented receipt-conditioned role world')
    return len(original), len(expected), len(actual)


def advance(old_study, new_study, plan, *, admitted, join_limits=None,
            conditional_limits=None, relation_budget=4096, **budgets):
    from C108_RECONSTRUCTION import Plan as AccessPlan, advance as access_advance, _map_fields
    from C109_EMPIRICAL_REGENERATION import Plan as EmpiricalPlan, advance as empirical_advance, _addition
    from C35_TARGET_FAMILY import Snapshot, capture
    from C104_JOINT_INQUIRY import Receipt
    from C106_ROLE_ACCESS_RELATIONS import Prepared as Local, prepare as local_prepare
    from C107_JOINED_ACCESS import Prepared as Joined, prepare as joined_prepare
    from C75_PARTICIPATION_BRIDGE import _prepare
    from C105_CORRELATED_ACCESS import read as correlated
    if (type(plan) is not Plan or plan not in admitted or not plan.warrant
            or type(plan.access) is not AccessPlan or plan.access not in admitted
            or type(plan.snapshot) is not Snapshot or plan.snapshot not in admitted
            or type(plan.access.access) not in (Local, Joined)):
        raise JointHold('unadmitted joint revision plan')
    source = plan.access.access; old = source.inquiry
    op = old.base.base.comparison.prepared
    limits = join_limits or {}
    def live():
        if (capture(old_study) != op.intent.snapshot or capture(new_study) != plan.snapshot
                or any(x not in admitted for x in (plan, plan.access, source, old, plan.snapshot, *plan.receipts))):
            raise JointHold('changed joint revision source or admission')
        _addition(op.intent.snapshot, plan.snapshot)
    live()
    # Fail before expensive replay if an original receipt is unbound.
    if any(type(r) is not Receipt or r.inquiry != old or r.question not in old.questions
           or not r.source or not r.warrant for r in plan.receipts):
        raise JointHold('unbound original receipt')
    if len({r.question.key for r in plan.receipts}) != len(plan.receipts):
        raise JointHold('duplicate original receipt')
    opts = dict(join_limits=limits, conditional_limits=conditional_limits, relation_budget=relation_budget, **budgets)
    a = access_advance(old_study, plan.access, admitted=admitted, **opts)
    def finish(state, *, pending=(), empirical=None, carried=(), discharged=(), conflicts=(), audit=()):
        live()
        return Step(plan,state,pending,a,empirical,carried,discharged,conflicts,audit)
    if a.pending: return finish('ACCESS:'+a.state,pending=a.pending)
    complete = ('COMPLETE_BOUNDED_CORRELATED_INQUIRY','COMPLETE_NO_SUFFICIENT_CORRELATED_OFFER')
    if a.state not in complete or a.result is None or not a.audit:
        return finish('ACCESS:'+a.state)
    mid = a.inquiry; mp = mid.base.base.comparison.prepared
    actual, oldpairs = _prepare(old_study, op.intent, admitted, limits)
    current, newpairs = _prepare(old_study, mp.intent, admitted, limits)
    if actual != op or current != mp or any(m not in admitted for _,m in (*oldpairs,*newpairs)):
        raise JointHold('changed material correspondence before receipt transport')
    mapping = _map_fields(op.intent.joined, mp.intent.joined, oldpairs, newpairs, admitted, limits)
    carried, discharged, conflicts = _transport(old, mid, plan.receipts, a.retired, mapping, admitted, Receipt)
    if conflicts: return finish('INCONSISTENT_ACCESS_RECEIPT',carried=carried,discharged=discharged,conflicts=conflicts)
    fresh = tuple(r for _,r in carried)
    prep = local_prepare if type(source) is Local else joined_prepare
    rel = prep(old_study, mid, admitted=admitted, join_limits=limits, budget=relation_budget)
    if not rel.state.startswith('COMPLETE_BOUNDED_'):
        return finish('ACCESS:'+rel.state,carried=carried,discharged=discharged)
    missing=[]
    for x in (*fresh,rel,*rel.relations,*source.relations):
        if x not in admitted and x not in missing:missing.append(x)
    if missing: return finish('AWAIT_TRANSPORTED_RECEIPTS_AND_RELATIONS',pending=tuple(missing),carried=carried,discharged=discharged)
    cl={'pair_budget':1,'package_budget':1,**(conditional_limits or {})}
    # source.relations already condition the original grant vectors on the admitted C95 batch.
    before=correlated(old_study,old,admitted=admitted,relations=source.relations,receipts=plan.receipts,
                      join_limits=limits,conditional_limits=cl,**budgets)
    after=correlated(old_study,mid,admitted=admitted,relations=rel.relations,receipts=fresh,
                     join_limits=limits,conditional_limits=cl,**budgets)
    if any(r.state.startswith('UNSEARCHED') for r in (before,after)):
        return finish('UNSEARCHED_RECEIPT_TRANSPORT',carried=carried,discharged=discharged)
    audit=_projected_cubes(before,after,mapping)
    if before.state.startswith('INCONSISTENT') or after.state.startswith('INCONSISTENT'):
        return finish('INCONSISTENT_PRIOR_EVIDENCE_AFTER_ACCESS',carried=carried,discharged=discharged,audit=audit)
    eplan=EmpiricalPlan(mid,plan.snapshot,fresh,plan.warrant)
    if eplan not in admitted:
        return finish('AWAIT_EMPIRICAL_REVISION_PLAN',pending=(eplan,),carried=carried,discharged=discharged,audit=audit)
    e=empirical_advance(old_study,new_study,eplan,admitted=admitted,**opts)
    if e.pending:return finish('EMPIRICAL:'+e.state,pending=e.pending,empirical=e,carried=carried,discharged=discharged,audit=audit)
    if e.state not in complete or e.result is None or not e.audit:
        return finish('EMPIRICAL:'+e.state,empirical=e,carried=carried,discharged=discharged,audit=audit)
    direct=_projected_cubes(before,e.result,mapping,allow_law_contraction=True)
    if any(x not in admitted for x in (*fresh,rel,*rel.relations,*source.relations,eplan,e.inquiry)):
        raise JointHold('changed joint revision admission')
    return finish(e.state,empirical=e,carried=carried,discharged=discharged,audit=(a.audit,audit,e.audit,direct))
