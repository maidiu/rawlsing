def refine_many(s, finding, cases, *, slice_ref, prefix=(), proposed=None, withdrawn=()):
    """One exact source configuration; multiple independently supplied material fields.

    Every request must match except for its explicitly bound history scope.
    Reuse the existing refine for empirical interpretation; material options
    are calculated separately. This is a bounded in-process read, not a
    durable admission or an atomic multi-owner transaction.
    """
    from dataclasses import replace
    cases, withdrawn = tuple(cases), tuple(withdrawn)
    if not cases:
        return ()
    reference = cases[0][1]
    if any(type(request) is not Situated or request.history_scope != field.scope
           or replace(request, history_scope=reference.history_scope) != reference
           for field, request in cases):
        raise Held("different empirical or activity request in shared read")
    field, request = cases[0]
    first = refine(s, finding, field, request, slice_ref=slice_ref,
                   prefix=prefix, proposed=proposed, withdrawn=withdrawn)
    if (first["request"] != request or first["material"].scope != field.scope
            or first["selection"] is not None or first["route_probability"] is not None):
        raise Held("invalid first recipient result")
    out = [first]
    supported = first["empirical_state"] in ("OBSERVED", "CONDITIONAL_SOURCE_SUPPORT")
    for field, request in cases[1:]:
        courses = field.options(request.activities, withdrawn=withdrawn)
        if courses.scope != field.scope:
            raise Held("changed material scope")
        out.append(dict(first, request=request, material=courses,
                        usable_in_model=supported and courses.state == "FEASIBLE"))
    _resolve(s, finding)
    return tuple(out)
