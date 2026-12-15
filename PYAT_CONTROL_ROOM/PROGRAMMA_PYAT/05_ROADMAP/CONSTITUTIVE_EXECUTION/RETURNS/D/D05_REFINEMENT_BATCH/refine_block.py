def _validate_refinement(s, q, field, request):
    if (request.history_scope!=field.scope or request.source_query!=q.ref or
            not request.role or not request.crosswalk or len(request.position)!=len(s.positions)):
        raise Held("changed material or position scope")


def _refinement_evidence(s, finding, owner, q, position, slice_ref, prefix, proposed):
    axes = finding.question.axes
    workspace=owner.joint_workspace(q.ref)
    targets=tuple(map(exact_ref,q.target_refs))
    k=len(s.positions)
    given=dict(zip(targets[:k],position))
    baseline=workspace.query_by_refs(targets[k:],given)
    if baseline.ref!=slice_ref:
        raise Held("changed empirical slice")
    if not isinstance(prefix,tuple) or len(prefix)>len(axes)-k:
        raise ValueError("invalid prefix")
    given.update(zip(targets[k:],prefix))
    out=targets[k+len(prefix):]
    answer=workspace.query_by_refs(out,given)
    m=answer.material()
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
    return answer.ref, baseline.ref, status, law


def refine_many(s, finding, cases, *, slice_ref, prefix=(), proposed=None, withdrawn=()):
    """Reuse one source projection per exact position, never merge material histories.

    A case is (independently supplied field, Situated request). One explicit
    slice/prefix/proposal applies to this call. No cache survives the call.
    Source resolution brackets the complete material evaluation. The caller
    retains any stronger cross-family and historical custody checks.
    """
    from copy import deepcopy
    cases=tuple(cases)
    if not cases:
        return ()
    owner,q=_resolve(s,finding)
    withdrawn=tuple(withdrawn)
    for field,request in cases:
        _validate_refinement(s,q,field,request)
    # Only immutable source results may be reused, not Field.options results.
    # Canonical typed codes prevent Python equality (e.g. True == 1) aliasing.
    empirical={}
    for field,request in cases:
        key=canonical_json(request.position)
        if key not in empirical:
            empirical[key]=_refinement_evidence(s,finding,owner,q,request.position,
                                                slice_ref,prefix,proposed)
    result=[]
    for field,request in cases:
        _validate_refinement(s,q,field,request)
        source,base,status,law=empirical[canonical_json(request.position)]
        courses=field.options(request.activities,withdrawn=withdrawn)
        _validate_refinement(s,q,field,request)
        if courses.scope!=field.scope:
            raise Held("material result changed scope")
        result.append(dict(source=source,base=base,prefix=prefix,request=request,
                    empirical_state=status,source_full_case_law=deepcopy(law),material=courses,
                    usable_in_model=courses.state=="FEASIBLE" and status in
                        ("OBSERVED","CONDITIONAL_SOURCE_SUPPORT"),
                    selection=None,route_probability=None))
    _resolve(s,finding)
    return tuple(result)


def refine(s, finding, field, request, *, slice_ref, prefix=(), proposed=None, withdrawn=()):
    """Test a downstream proposal without sampling or stitching marginals."""
    return refine_many(s,finding,((field,request),),slice_ref=slice_ref,
                       prefix=prefix,proposed=proposed,withdrawn=withdrawn)[0]
