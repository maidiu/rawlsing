class JointHold(RuntimeError):
    pass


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
