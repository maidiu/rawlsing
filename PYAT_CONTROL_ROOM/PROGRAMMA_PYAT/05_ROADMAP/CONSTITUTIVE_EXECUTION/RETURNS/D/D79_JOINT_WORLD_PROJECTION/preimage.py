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
    if len(set(a)) != len(a) or len(set(b)) != len(b): raise JointHold('aliased projected law')
    if (not set(b) <= set(a) or (not allow_law_contraction and set(a) != set(b))):
        raise JointHold('changed empirical law family during access revision')
    def cubes(result, keys, variables):
        rows = set()
        for j, items in result.cubes:
            d = dict(items)
            if (type(j) is not int or not 0 <= j < len(keys) or len(d) != len(items)
                    or d.keys() != variables or any(type(x) is not bool for x in d.values())):
                raise JointHold('incomplete or invalid role-derived grant world')
            rows.add((keys[j], frozenset(d.items())))
        return rows
    original = cubes(before, a, u); actual = cubes(after, b, v)
    expected = set()
    for law, items in original:
        d = dict(items)
        if any(d[k] is not value for k, value in resolved.items()):
            raise JointHold('batch-conditioned grant world contradicts received access')
        if law in b:
            expected.add((law, frozenset((renaming[k], d[k]) for k in renaming)))
    if actual != expected: raise JointHold('lost or invented receipt-conditioned role world')
    return len(original), len(expected), len(actual)
