def _recurrence_at_receipt(actor,event,experience_ref,clock,location,*,require_latest=False):
    """Same native bounded sample at its actual historical receiving cut.

    No replayed or invented experience. The original path and own episode
    are still necessary; later paths cannot join its earlier sample.
    """
    from .historical_formation import historical_form_standing_reader
    from .expectation_afterlife import _lived_receipt
    paths = actor.get('evidence_paths', [])
    positions = [i for i,p in enumerate(paths) if p.get('event') == event]
    if len(positions) != 1 or (require_latest and positions[0] != len(paths)-1):
        return []
    current = paths[positions[0]]
    if current.get('experience_ref') != experience_ref or not any(k in current for k in
            ('historical_pressure_context_analytic_only','situated_coactivation_analytic_only')):
        return []
    # Cheap necessary-condition filter: do not read all source histories on
    # a new or isolated course. This is a sample boundary, not forgetting.
    candidates = [p for p in paths[max(0, positions[0]-63):positions[0]]
                  if p.get('own_action') == current.get('own_action') and any(
                      isinstance(p.get(k),dict) and p[k].get('location') == location
                      for k in ('historical_pressure_context_analytic_only','situated_coactivation_analytic_only'))]
    if len(candidates) < 3:
        return []
    # Count ambiguous event identities across retained history. Candidate read
    # remains bounded; indexes below are ordinary in-memory read helpers.
    counts = Counter(p.get('event') for p in paths)
    by_origin = {}
    for ep in actor.get('lived_genesis_episodes', []):
        if ep.get('actor') == actor['id'] and type(ep.get('event_ref')) is str:
            by_origin.setdefault(ep['event_ref'], []).append(ep)
    origin_clocks = {}
    for ref, eps in by_origin.items():
        if len(eps) != 1 or counts[ref] != 1 or type(eps[0].get('clock')) is not int:
            continue
        origin_clocks[ref] = eps[0]['clock']
    # Exact origin receipt validation is lazy and only requested for a form
    # participating in the small candidate sample.
    standing = historical_form_standing_reader(actor)
    origin_standing = {}
    def form_stands(f):
        for ref in f['origin']:
            if ref not in origin_standing:
                ep = by_origin[ref][0]
                r = _lived_receipt(actor, ref, ep.get('experience_ref'))
                origin_standing[ref] = bool(r and r[1] == ep)
            if not origin_standing[ref]:
                return False
        return standing(f)
    now = _receipt(actor, current, form_stands, origin_clocks)
    if not now or now['clock'] != clock or now['location'] != location:
        return []
    rows = [now]
    for p in candidates:
        if counts[p.get('event')] != 1 or p.get('own_action') != now['operation']:
            continue
        # Avoid full owner qualification for evidently unrelated scopes.
        raw = p.get('historical_pressure_context_analytic_only') or p.get('situated_coactivation_analytic_only')
        if not isinstance(raw, dict) or raw.get('location') != now['location']:
            continue
        q = _receipt(actor, p, form_stands, origin_clocks)
        if q and q['clock'] < now['clock'] and q['perceived_company'] == now['perceived_company']:
            rows.append(q)
    out = recurrent_context(rows, actor['id'], event, now['clock'])
    # Refuse whole over-budget hypotheses, never cut receipt ancestry or
    # silently truncate a configuration. No additional provider call.
    kept = []
    for hypothesis in out:
        if len(canonical(kept+[hypothesis]).encode('utf-8')) <= 24576:
            kept.append(hypothesis)
    return kept
