def _interval(v):
    return type(v) is tuple and len(v) == 2 and all(_nat(x) for x in v) and v[0] <= v[1]


def _validate(p, rows, admitted, *, contains=None):
    if contains is None:contains=lambda x:x in admitted
    if (type(p) is not Premise or not contains(p) or not all((p.site, p.regime, p.warrant))
            or type(p.as_of) is not int or not p.resources or not p.domains):
        raise DiscoveryHold('unadmitted material discovery premise')
    rs = {r.key: r for r in p.resources}
    if len(rs) != len(p.resources) or any(type(r) is not Resource or not contains(r)
            or not all((r.key, r.unit, r.account)) for r in p.resources):
        raise DiscoveryHold('unadmitted or duplicate resource identity')
    ds = {(d.practice, d.resource): d for d in p.domains}
    practices = {d.practice for d in p.domains}
    if (len(ds) != len(p.domains) or set(ds) != set(product(practices, rs))
            or any(type(d) is not RecipeDomain or not contains(d) or not d.practice or not d.warrant
                   or not _interval(d.uses) or not _interval(d.yields) for d in p.domains)):
        raise DiscoveryHold('incomplete or unadmitted recipe domain; no inferred zero')
    seen = set()
    for row in rows:
        if (type(row) is not Ledger or not contains(row) or row.key in seen or not row.key
                or row.regime != p.regime or type(row.tick) is not int or row.tick > p.as_of
                or row.resource not in rs or not row.receipt or not row.coverage
                or not _interval(row.external_debit) or not _interval(row.external_credit)
                or any(v is not None and not _nat(v) for v in (row.opening, row.after_debit, row.closing))
                or all(v is None for v in (row.opening, row.after_debit, row.closing))
                or len(dict(row.occurrences)) != len(row.occurrences)
                or any(k not in practices or not _nat(n) for k, n in row.occurrences)):
            raise DiscoveryHold('unadmitted, duplicate, incomplete or out-of-regime ledger')
        seen.add(row.key)
    return ds


def _possible(row, u0, u1, y0, y1):
    """Exact for a completed recipe; safe interval relaxation for a partial one.
    External debit and credit are independent bounded nuisance quantities.
    If opening is missing, solve existence of a nonnegative opening stock.
    """
    debit = (u0 + row.external_debit[0], u1 + row.external_debit[1])
    gain = (y0 + row.external_credit[0], y1 + row.external_credit[1])
    lo, hi = 0, None
    if row.opening is not None:
        lo, hi = max(lo, row.opening - debit[1]), row.opening - debit[0]
    if row.after_debit is not None:
        lo = max(lo, row.after_debit)
        hi = row.after_debit if hi is None else min(hi, row.after_debit)
    if row.closing is not None:
        lo = max(lo, row.closing - gain[1])
        bound = row.closing - gain[0]
        hi = bound if hi is None else min(hi, bound)
    return hi is None or lo <= hi


def discover(p, evidence, *, admitted, budget=100000, alternative_budget=4096):
    """Enumerate all bounded compatible gross recipes with sound pruning.
    Budgets count search nodes and completed joint recipes, not data rows.
    Incomplete search returns witnesses, never identified rules or absence.
    """
    rows = tuple(evidence)
    ds = _validate(p, rows, admitted)
    if not _nat(budget) or not budget or not _nat(alternative_budget) or not alternative_budget:
        raise DiscoveryHold('positive finite search budgets required')
    keys = tuple(sorted(ds, key=lambda k: ((ds[k].uses[1]-ds[k].uses[0]+1)*
                                         (ds[k].yields[1]-ds[k].yields[0]+1), k)))
    # Sparse exact ledger incidence, with reversible interval contributions.
    # At a compatible prefix, assigning one coefficient pair can change only
    # the rows that actually observe that practice and resource. Unaffected
    # rows retain their previous exact relaxation. No authority or result
    # survives this one independently validated discovery invocation.
    incidence = {key: [] for key in keys}
    totals = []
    for j, row in enumerate(rows):
        total = [0, 0, 0, 0]
        for k, n in row.occurrences:
            if not n:
                continue
            key = (k, row.resource)
            dom = ds[key]
            values = (n*dom.uses[0], n*dom.uses[1], n*dom.yields[0], n*dom.yields[1])
            for a, v in enumerate(values):
                total[a] += v
            incidence[key].append((j, n, values))
        totals.append(tuple(total))
    assigned, out = {}, []
    visited = 0
    truncated = False
    ordered = tuple(sorted(keys))

    def visit(i, compatible):
        nonlocal visited, truncated
        if visited >= budget:
            truncated = True
            return
        visited += 1
        if not compatible:
            return
        if i == len(keys):
            if len(out) >= alternative_budget:
                truncated = True
                return
            out.append(tuple(Recipe(*k, *assigned[k]) for k in ordered))
            return
        key = keys[i]; dom = ds[key]
        affected = tuple((j, n, base, totals[j]) for j, n, base in incidence[key])
        for u in range(dom.uses[0], dom.uses[1]+1):
            for y in range(dom.yields[0], dom.yields[1]+1):
                assigned[key] = (u, y)
                if visited >= budget:
                    truncated = True
                    break
                # Compute each child's relaxed interval from the parent's
                # exact total. Restore after recursion, including cutoffs.
                # A failed row needs no further changed-row tests.
                ok = True
                for j, n, base, old in affected:
                    a,b,c,d = old
                    t = (a-base[0]+n*u,b-base[1]+n*u,c-base[2]+n*y,d-base[3]+n*y)
                    totals[j] = t
                    if not _possible(rows[j], *t):
                        ok = False
                        break
                visit(i+1, ok)
                for j, _, _, old in affected:
                    totals[j] = old
                if truncated:
                    break
            if truncated:
                break
        del assigned[key]

    visit(0, all(_possible(row, *total) for row, total in zip(rows, totals)))
    state = ('UNSEARCHED' if truncated else 'INCONSISTENT_WITHIN_BOUNDS' if not out
             else 'IDENTIFIED_WITHIN_BOUNDS' if len(out) == 1 else 'PLURAL_WITHIN_BOUNDS')
    return Discovery(p, rows, tuple(out), state, visited)
