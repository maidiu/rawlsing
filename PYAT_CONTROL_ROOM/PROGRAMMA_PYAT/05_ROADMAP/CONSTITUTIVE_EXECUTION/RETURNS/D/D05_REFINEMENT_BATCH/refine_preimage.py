def refine(s, finding, field, request, *, slice_ref, prefix=(), proposed=None, withdrawn=()):
    """Test a downstream proposal without sampling or stitching marginals.

    A prefix names already proposed repertoire states in the original order.
    The remaining joint is always projected from the same live workspace.
    """
    owner, q = _resolve(s,finding)
    axes = finding.question.axes
    if (request.history_scope!=field.scope or request.source_query!=q.ref or
            not request.role or not request.crosswalk or len(request.position)!=len(s.positions)):
        raise Held("changed material or position scope")
    workspace=owner.joint_workspace(q.ref)
    targets=tuple(map(exact_ref,q.target_refs))
    k=len(s.positions)
    given=dict(zip(targets[:k],request.position))
    baseline=workspace.query_by_refs(targets[k:],given)
    if baseline.ref!=slice_ref:
        raise Held("changed empirical slice")
    if not isinstance(prefix,tuple) or len(prefix)>len(axes)-k:
        raise ValueError("invalid prefix")
    given.update(zip(targets[k:],prefix))
    out=targets[k+len(prefix):]
    answer=workspace.query_by_refs(out,given)
    m=answer.material()
    courses=field.options(request.activities,withdrawn=withdrawn)
    status="NO_OBSERVED_PREFIX"
    law=()
    if m["state"]=="OBSERVED_FULL_CASE_SUPPORT":
        law=tuple((tuple(c["output_states"]),F(c["raw_count"],m["raw_selected_full_case_n"]))
                  for c in m["complete_output_cells"] if c["raw_count"])
        status="CONDITIONAL_SOURCE_SUPPORT"
        if proposed is not None:
            if not isinstance(proposed,tuple) or len(proposed)!=len(out):
                raise ValueError("expected full remaining configuration")
            cell=next((c for c in m["complete_output_cells"]
                       if canonical_json(c["output_states"])==canonical_json(proposed)),None)
            status=("OUTSIDE_RESPONSE_DOMAIN" if cell is None else
                    "OBSERVED" if cell["raw_count"] else "OBSERVED_ZERO")
    _resolve(s,finding)
    return dict(source=answer.ref,base=baseline.ref,prefix=prefix,request=request,
                empirical_state=status,source_full_case_law=law,material=courses,
                usable_in_model=courses.state=="FEASIBLE" and status in
                    ("OBSERVED","CONDITIONAL_SOURCE_SUPPORT"),
                selection=None,route_probability=None)
