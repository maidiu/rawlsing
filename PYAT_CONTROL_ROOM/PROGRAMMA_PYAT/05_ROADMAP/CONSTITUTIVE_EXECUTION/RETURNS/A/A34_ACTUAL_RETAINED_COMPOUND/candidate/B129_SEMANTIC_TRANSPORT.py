"""B129 — frozen semantic rival transport and separate revision evaluation.

A semantic correspondence is an externally supplied premise, not discovered
authority. Never merge people, denominators, frame IDs or empirical warrants.
"""
from collections import defaultdict
from fractions import Fraction as F
from mastra.families import Held
from mastra.custody import LocalState
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence, Request, align
from B125_SEMANTIC_ORIGINATION import (
    read_cut, compile_rivals, decode_proposal, digest, freeze, encode)
from B126_SEMANTIC_CONTINUATION import (
    _validate_history, _reopen, _prepare, _concrete, _LABELS)


def _roles_used(rivals):
    return {a for r in rivals for c in r["claims"]
            for a in c["event"]["axes"]+c["given"]["axes"]}


def _read_request(source, source_pin, q, roles, domains):
    from mastra.inquiry import Study
    if type(q) is not Request or type(q.study) is not Study or q.study is source:
        raise Held("distinct incumbent comparison Study required")
    read=q.study._scientific_panel(q.panel)
    x=q.correspondence
    if type(x) is not Correspondence or x.source_pin!=source_pin or x.target_pin!=read[0]:
        raise Held("changed semantic correspondence pins")
    # B85 preserves counts, rejects aliased axes and nonbijective state maps.
    aligned,n=align(read[1],q.panel,roles,domains,x)
    return read,dict(aligned),n


def _assess(table, rivals, roles, n):
    prepared,groups=_prepare(rivals,roles)
    indiv,joint,counts=_concrete(table,prepared,groups)
    return dict(observed_n=n,grade="OBSERVED_COMPLETE_CASE_DESCRIPTIVE_ONLY",
        rivals=[dict(id=r["id"],name=r["name"],status=_LABELS[joint[i]],
            claims=[dict(status=_LABELS[indiv[k]],denominator=counts[k][0],
                 numerator=counts[k][1],
                 rate=None if not counts[k][0] else str(F(counts[k][1],counts[k][0])))
                for k in g]) for i,(r,g) in enumerate(zip(rivals,groups))])


def _comparison(source, target, source_pin, target_pin, x, roles):
    if [r["id"] for r in source["rivals"]]!=[r["id"] for r in target["rivals"]]:
        raise Held("changed operational rivals during transport")
    def disposition(a,b):
        if a=="PREDICTION_SURVIVES" and b=="PREDICTION_CONTRADICTED":
            return "OBSERVED_TRANSPORT_FAILURE"
        if a=="PREDICTION_CONTRADICTED" and b=="PREDICTION_SURVIVES":
            return "OBSERVED_CONTEXTUAL_REVERSAL"
        if "INSUFFICIENT_SUPPORT" in (a,b):
            return "COMPARABILITY_HELD_SUPPORT"
        if a==b=="PREDICTION_SURVIVES":
            return "OBSERVED_TRANSPORT_COMPATIBLE"
        return "PREDICTION_CONTRADICTED_IN_BOTH_FRAMES"
    a=source["rivals"];b=target["rivals"]
    return dict(kind="CROSS_CONTEXT_SEMANTIC_COMPARISON",scope=list(roles),
        source_pin=digest(source_pin),target_pin=digest(target_pin),
        correspondence_digest=digest(x),correspondence_premise=x.warrant,
        source=source,target=target,
        dispositions=[dict(id=u["id"],name=u["name"],
            disposition=disposition(u["status"],v["status"]),
            claims=[dict(source=l,target=r,
                  disposition=disposition(l["status"],r["status"]))
                for l,r in zip(u["claims"],v["claims"])])
            for u,v in zip(a,b)],
        grade="EXPLICIT_CORRESPONDENCE_PREMISE_NOT_CAUSAL_OR_INDEPENDENT_SAMPLING")


def _callback(studies, proposer, value):
    # Validation Study local custody is protected without providing its
    # observations to the proposer. Not a Python sandbox or blinding claim.
    snapshots=tuple(LocalState(s) for s in studies)
    try:
        answer=proposer(encode(value))
        if not all(s.unchanged() for s in snapshots):
            raise Held("semantic transport proposer changed Study custody")
        return answer
    except BaseException:
        for s in reversed(snapshots):
            s.restore()
        raise


def compare(study, panel, history, requests, *, roles, proposer=None,
            validation=None, max_targets=8, continue_on_validation=False):
    """Reopen active hypotheses, observe transport, optionally revise and test.

    Validation observations are never passed to the proposer. Its explicitly
    supplied correspondence and the actual read are still revalidated. This
    is phase separation within this call, not a claim of independent samples,
    sealed operator knowledge or a preregistered social-scientific experiment.
    With explicit continue_on_validation, return the comparison plus a new
    target-local inquiry root, after fresh target validation; default unchanged.
    """
    if (type(continue_on_validation) is not bool or (continue_on_validation and validation is None)
            or type(requests) is not tuple or not requests or type(max_targets) is not int
            or not 1<=len(requests)<=max_targets<=32
            or (proposer is None)!=(validation is None)):
        raise ValueError("bounded comparison targets; separate revision/validation pair")
    if not history:
        raise Held("active source scientific inquiry checkpoint required")
    _validate_history(history)
    cut=read_cut(study)
    rivals,signals=_reopen(study,history[-1],cut)
    if not rivals:
        raise Held("no active semantic rivals to transport")
    roles=tuple(roles);panel=tuple(panel)
    if (len(set(roles))!=len(roles) or not roles or not set(roles)<=set(panel)
            or not _roles_used(rivals)<=set(roles)):
        raise ValueError("explicit source and correspondence roles required")
    study._roles(roles)
    d={a:cut["domains"][a] for a in roles}
    initial=study._scientific_panel(panel)
    aligned,n=align(initial[1],panel,roles,d)
    base=dict(aligned)
    source=_assess(base,rivals,roles,n)
    seen={study.basis_ref};readings=[];comparisons=[]
    all_requests=(*requests,validation) if validation is not None else requests
    for q in all_requests:
        from mastra.inquiry import Study
        if type(q) is not Request or type(q.study) is not Study or q.study.basis_ref in seen:
            raise Held("distinct declared retained bases across comparison and validation")
        seen.add(q.study.basis_ref)
    calls=tuple(s.calls for s in (study,*(q.study for q in all_requests))) if continue_on_validation else ()
    for q in requests:
        read,table,m=_read_request(study,initial[0],q,roles,d)
        readings.append((q,read,table,m))
        v=_comparison(source,_assess(table,rivals,roles,m),
            initial[0],read[0],q.correspondence,roles)
        v["id"]=digest(v)
        comparisons.append(v)
    from B144_CONCEPTUAL_ABSTRACTION import prior_definitions,CONTRACT
    from B145_CONCEPTUAL_TRANSPORT import aligned_diagnostics
    prior_concepts=prior_definitions(history,rivals)
    def diagnostics(definitions,frames):
        return dict(source=aligned_diagnostics(definitions,d,roles,base,initial[0]),
            targets=[dict(target_pin=digest(read[0]),diagnostics=aligned_diagnostics(definitions,d,roles,table,read[0]))
                for _,read,table,_ in frames])
    conceptual_comparisons=diagnostics(prior_concepts,readings) if prior_concepts else None
    response=None
    if proposer is not None:
        payload=dict(task="Revise relational or conceptual explanations in response "
            "to the separately observed transport successes and failures. "
            "No causal identification or independently warranted material relation "
            "is implied. New observable conditions may use any explicitly "
            "corresponded role. Propose at least two distinct operational rivals "
            "or none; validation outcomes are not provided.",
            roles={a:dict(meaning=study.meanings[a].meaning,
                states=list(d[a]),edition=study.meanings[a].edition) for a in roles},
            prior_rivals=rivals,configurations=comparisons,
            conceptual_construction_contract=CONTRACT,
            output_contract={"reason":"revision rationale","rivals":[
                {"name":"name","account":"mechanism conjecture",
                 "grounds":["comparison id"],"unmeasured":["missing mechanism"],
                 "claims":[{"event":{"axes":["role"],"cells":[["state"]]},
                   "given":{"axes":[],"cells":[[]]},"lo":"1/2","hi":"1","min_n":1}]}]})
        if conceptual_comparisons is not None:
            payload["prior_conceptual_definitions"]=prior_concepts
            payload["prior_conceptual_comparisons"]=conceptual_comparisons
        raw=_callback((study,*(q.study for q in all_requests)),proposer,payload)
        from B133_SEMANTIC_MODEL_PROPOSER import receipt_for
        model_receipt=receipt_for(proposer,encode(payload),raw)
        revised=compile_rivals(decode_proposal(raw),d,comparisons)
        # Freeze before the separate validation read; don't fit its counts.
        frozen=digest(revised)
        vr,vt,vn=_read_request(study,initial[0],validation,roles,d)
        readings.append((validation,vr,vt,vn))
        response=dict(proposal=revised,proposal_digest=frozen,model_receipt=model_receipt,
            changed_operation=sorted(r["operational_signature"] for r in revised["rivals"])
                !=sorted(r["operational_signature"] for r in rivals),
            source=_assess(base,revised["rivals"],roles,n),
            revision_frames=[_assess(table,revised["rivals"],roles,m)
                             for _,_,table,m in readings[:-1]],
            validation=_assess(vt,revised["rivals"],roles,vn),
            validation_pin=freeze(vr[0]),validation_correspondence=freeze(validation.correspondence),
            grade="REVISION_FROZEN_BEFORE_VALIDATION_READ_NOT_INDEPENDENT_SAMPLING")
        if revised.get("concepts"):
            response["conceptual_comparisons"]=diagnostics(revised["concepts"],readings)
    if (study._scientific_panel(panel)!=initial or read_cut(study)["cut"]!=cut["cut"]
            or any(q.study._scientific_panel(q.panel)!=r for q,r,_,_ in readings)):
        raise Held("changed cross-context scientific grounds")
    result=dict(parent=history[-1]["id"],source_cut=cut["cut"],source_pin=freeze(initial[0]),
        roles=list(roles),source=source,prior_rivals=rivals,comparisons=comparisons,
        revision=response,grade="QUALIFIED_RETAINED_COMPARATIVE_SCIENCE_NOT_CAUSAL_AUTHORITY")
    if conceptual_comparisons is not None:result['conceptual_comparisons']=conceptual_comparisons
    result=dict(result,id=digest(result))
    if not continue_on_validation:
        return result
    from B140_CONTEXTUAL_CONTINUATION import _seed_local
    local_history=_seed_local(validation,roles,d,result,readings[-1][1])
    if (study._scientific_panel(panel)!=initial or read_cut(study)["cut"]!=cut["cut"]
            or any(q.study._scientific_panel(q.panel)!=r for q,r,_,_ in readings)
            or tuple(s.calls for s in (study,*(q.study for q in all_requests)))!=calls):
        raise Held("changed comparative grounds during target-local continuation")
    return dict(comparison=result,history=local_history,
        grade="DISTINCT_TARGET_LOCAL_INQUIRY_ROOT_NOT_FOREIGN_SOURCE_ADMISSION")
