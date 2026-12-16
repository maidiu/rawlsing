class EmpiricalHold(RuntimeError):
    pass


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
