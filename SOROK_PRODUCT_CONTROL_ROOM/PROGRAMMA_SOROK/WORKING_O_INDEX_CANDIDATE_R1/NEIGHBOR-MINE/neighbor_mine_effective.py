#!/usr/bin/env python3
"""NEIGHBOR terminal source replay, exact predecessor guards, versioned native claims.

This adapter extends the existing organization projection; the source master remains
the exact native HOMESPEC roots and ordered overlays. No new semantic adjudication.
"""
import copy, collections, json
from neighbor_mine import require, read, dump
A="NEIGHBOR-A";B="NEIGHBOR-B"
GRADE="ORDERED_NEIGHBOR_NATIVE_REPLAY_AUTHOR_SCOPE"
def clone(v):return copy.deepcopy(v)
def append_unique(xs,v):
    if v not in xs:xs.append(clone(v))
def by_id(rows,field="id"):
    out={}
    for ref,x in rows:
        ident=x[field];require(ident not in out,"NEI_DUPLICATE_NATIVE_ID:"+ident);out[ident]=(ref,clone(x))
    return out
def at(x,k):
    ks=k.split(".")
    for v in ks[:-1]:x=x[int(v) if isinstance(x,list) else v]
    return x,int(ks[-1]) if isinstance(x,list) else ks[-1]
def field_replace(r,k,prior,new,ident):
    obj,f=at(r,k)
    require(obj[f]==prior,"NEI_EXPECTED_BEFORE:"+ident+":"+k)
    obj[f]=clone(new)
def manifest(c,ns,raw_records):
    rows=raw_records(c,ns,["TERMINAL_ROOT"],["SOURCE_MANIFEST"]);require(len(rows)==1,"NEI_ROOT_MANIFEST")
    return rows[0]
def ordered(c,bundle,ns,raw_records):
    rootref,root=manifest(c,ns,raw_records)
    descriptors=root["active_review_partitions"] if ns==A else root["duel"]["active_review_partitions"]
    lock=read(bundle/"r2_source_locks.json")
    require([x["path"] for x in descriptors]==lock["ordered_amendments"][ns],"NEI_OVERLAY_ORDER")
    allrows=raw_records(c,ns,["ORDERED_AMENDMENT"],[])
    result=[]
    for desc in descriptors:
        selected=[(ref,x) for ref,x in allrows if ref["path"]==desc["path"]]
        require(selected and all(ref["blob"]==desc["blob"] for ref,x in selected),"NEI_OVERLAY_BLOB")
        if "record_count" in desc:require(len(selected)==desc["record_count"],"NEI_OVERLAY_COUNT")
        result+=selected
    require(len(result)==len(allrows),"NEI_OVERLAY_UNACCOUNTED")
    return rootref,root,result
def apply_requirement(ns,r,m,coverage,stats):
    a=ns==A;ident=m["id"];rid=r["id"]
    require(rid==m["requirement_id"],"NEI_TARGET")
    if not a:require(set(m["prior_fields"])==set(m["replace_fields"]),"NEI_PRIOR_FIELD_DOMAIN:"+ident)
    for k,v in m["replace_fields"].items():
        field_replace(r,k,v["predecessor"] if a else m["prior_fields"][k],v["replacement"] if a else v,ident);stats["field_replacements"]+=1
    cs={x["id"]:x for x in r["constituent_conditions"]}
    require(len(cs)==len(r["constituent_conditions"]),"NEI_DUPLICATE_CONSTITUENT")
    statement="proposition" if a else "statement"
    for x in m["replace_constituent_statements"]:
        y=cs[x["id"]];prior=x.get("predecessor_statement",x.get("prior_statement"))
        require(y[statement]==prior,"NEI_CONSTITUENT_BEFORE:"+ident+":"+x["id"])
        if "replacement_statement" in x:require(x["replacement_statement"]==x[statement],"NEI_CONSTITUENT_REPLACEMENT_CONFLICT")
        for k in (statement,"source_basis","derivation"):y[k]=clone(x[k])
        for k in ("direct_user_source","direct_user_source_anchor"):
            if k in x:y[k]=clone(x[k])
        for anchor in x.get("additional_source_anchors",x.get("additional_anchors",[])):
            append_unique(y["source_anchors"],anchor)
        stats["statement_replacements"]+=1
    for x in m["append_constituent_conditions"]:
        require(x["id"] not in cs,"NEI_CONSTITUENT_APPEND_DUPLICATE:"+ident+":"+x["id"])
        v=clone(x);r["constituent_conditions"].append(v);cs[v["id"]]=v;stats["appended_constituents"]+=1
    ids=m["effective_required_condition_ids"] if a else m["effective_full_constituent_ids"]
    require(len(ids)==len(set(ids)) and set(ids)<=set(cs),"NEI_CLOSURE_REFERENCE:"+ident)
    if a:
        full=r["full_specified_realization"]
        full["required_condition_ids"]=clone(ids)
        for v in m["append_variation_dimensions"]:append_unique(full["variation_dimensions"],v)
        require(set(ids)=={i for i,x in cs.items() if x["obligation"]=="REQUIRED"},"NEI_A_REQUIRED_SCOPE:"+ident)
    else:
        r["full_specified_realization_constituent_ids"]=clone(ids)
        r["minimum_constituent_scope"]=clone(m["minimum_constituent_scope"])
        # The aggregate-only set is retained across the ordered sequence, not replaced by the next patch's local list.
        agg=r.setdefault("aggregate_only_constituent_ids",[])
        for i in m["aggregate_only_constituent_ids"]:
            require(i in cs,"NEI_B_AGGREGATE_UNKNOWN");append_unique(agg,i)
        require(not set(agg)&set(ids),"NEI_B_AGGREGATE_IN_CLOSURE:"+ident)
        require(set(ids)==set(cs)-set(agg),"NEI_B_FULL_SCOPE:"+ident)
        for k in ("essential_local_core_or_alternative_paths","binding_boundaries_where_applicable","full_scope_additional_or_deepening_conditions"):
            require(set(m["minimum_constituent_scope"][k])<=set(ids),"NEI_B_MINIMUM_SCOPE:"+ident+":"+k)
        if "guarded_positive_junctions" in m:r["guarded_positive_junctions"]=clone(m["guarded_positive_junctions"])
    changed={}
    for addition in m.get("append_reciprocal_source_claims",m.get("source_coverage_additions",[])):
        sid=addition["source_block_id"];anchor=addition["source_anchor"];z=coverage[sid]
        if a:
            claim={k:clone(v) for k,v in addition.items() if k not in ("claim_id","source_block_id")}
            claim["id"]=addition["claim_id"];claim_ids=addition["condition_ids"];reqids=addition["requirement_ids"];field="claim_dispositions"
        else:
            claim=clone(addition["claim"]);claim_ids=claim["constituent_condition_ids"];reqids=[addition["requirement_id"]];field="claims"
        require(reqids==[rid] and set(claim_ids)<=set(cs),"NEI_SOURCE_CLAIM_TARGET:"+ident)
        require(anchor["source_block_id"]==sid and not any(v["id"]==claim["id"] for v in z[field]),"NEI_SOURCE_CLAIM_COLLISION:"+claim["id"])
        z[field].append(claim)
        append_unique(z["linked_requirement_ids"],rid)
        if a:
            for i in claim_ids:append_unique(z["linked_constituent_condition_ids"],i)
        if a or addition["append_parent_anchor_if_absent"]:append_unique(r["source_anchors"],anchor)
        for i in claim_ids:append_unique(cs[i]["source_anchors"],anchor)
        changed.setdefault(sid,[]).append(clone(addition));stats["source_claim_additions"]+=1
    return changed
def extend(bundle,c,g,raw_records):
    result={}
    for ns in (A,B):
        a=ns==A;rootref,root,overlays=ordered(c,bundle,ns,raw_records)
        rr=by_id(raw_records(c,ns,["TERMINAL_ROOT","BASE_PARTITION"],["REQUIREMENT"]))
        cr=by_id(raw_records(c,ns,["TERMINAL_ROOT","BASE_PARTITION"],["SOURCE_COVERAGE"]),"source_block_id" if a else "id")
        caps=by_id(raw_records(c,ns,["TERMINAL_ROOT","BASE_PARTITION"],["CAPABILITY"]))
        req={k:v for k,(_,v) in rr.items()};cov={k:v for k,(_,v) in cr.items()}
        reqrefs={k:[ref] for k,(ref,_) in rr.items()};covrefs={k:[ref] for k,(ref,_) in cr.items()}
        stats=collections.Counter();seen=set();grades={}
        for sid,(ref,x) in cr.items():g.add(ns+":"+sid,"source_coverage",clone(x),"NATIVE_BASE_COVERAGE",[ref])
        for ref,m in overlays:
            if m["record_type"]!="REQUIREMENT_AMENDMENT":continue
            ident=m["id"];rid=m["requirement_id"];require(ident not in seen,"NEI_AMENDMENT_DUPLICATE:"+ident);seen.add(ident)
            r=req[rid];oid=ns+":"+rid;before=g.head[oid]
            changed=apply_requirement(ns,r,m,cov,stats);reqrefs[rid].append(ref)
            after=g.add(oid,"source_requirement",clone(r),GRADE,list(reqrefs[rid]))
            g.add("JUDGMENT:"+ns+":"+ident,"judgment",{"native_amendment":m,"before_version":before,"after_version":after},"NATIVE_ORDERED_AMENDMENT_RECORD",[ref],"native_requirement_amendment",[(oid,"amended_source_identity",False)])
            for sid,additions in changed.items():
                covrefs[sid].append(ref)
                g.add(ns+":"+sid,"source_coverage",clone(cov[sid]),GRADE,list(covrefs[sid]))
            stats["requirement_amendments"]+=1
        # Effective root identities stay distinct, even for unchanged parents.
        for rid,r in req.items():
            oid=ns+":"+rid
            if len(reqrefs[rid])==1:g.add(oid,"source_requirement",clone(r),GRADE,reqrefs[rid])
            for x in r["constituent_conditions"]:
                # Source-native condition identities can now be addressed independently. No new source or judgment.
                cid=x["id"];g.add(ns+":"+cid,"source_constituent",clone(x),GRADE,[{"projected_version":g.head[oid],"selector":"constituent_conditions/"+cid}])
            ids=r["full_specified_realization"]["required_condition_ids"] if a else r["full_specified_realization_constituent_ids"]
            g.add("REL:"+oid+":full_scope","relation",{"native_full_scope_ids":ids,"actual_realization":None,"aggregate_only_ancestors":r.get("aggregate_only_constituent_ids",[]),"qualification":"Native closure scope; applicable alternatives, not simultaneous required enactment."},"NATIVE_FULL_SCOPE_ACTUAL_UNASSESSED",[{"projected_version":g.head[oid]}],"native_constituent_scope",[(oid,"requirement",True)]+[(ns+":"+i,"full_scope_constituent",True) for i in ids])
        # Preserve the native capability text; A's contract explicitly requires recomputation using effective children.
        for capid,(ref,x) in caps.items():
            v=clone(x);members=v["constituent_requirement_ids"];require(all(i in req for i in members),"NEI_CAPABILITY_MEMBER")
            if a:
                full=v["full_specified_realization"]
                require(full["requirement_ids"]==members,"NEI_A_CAPABILITY_FULL_SCOPE")
                for k in ("required_condition_ids","unresolved_condition_ids"):
                    full[k]=list(dict.fromkeys(i for rid in members for i in req[rid]["full_specified_realization"][k]))
            oid=ns+":"+capid
            g.add(oid,"source_capability",v,GRADE,[ref]+[{"projected_version":g.head[ns+":"+i],"role":"effective_child"} for i in members])
            g.add("REL:"+oid+":members","relation",{"native_constituent_requirement_ids":members,"actual_realization":None},"NATIVE_SPEC_MEMBERSHIP_NOT_REALIZATION",[{"projected_version":g.head[oid]}],"native_capability_membership",[(oid,"capability",True)]+[(ns+":"+i,"requirement",True) for i in members])
        full_count=sum(len(x["full_specified_realization"]["required_condition_ids"] if a else x["full_specified_realization_constituent_ids"]) for x in req.values())
        conditions=[y for x in req.values() for y in x["constituent_conditions"]]
        aggregate={i for x in req.values() for i in x.get("aggregate_only_constituent_ids",[])}
        unique=len({y["adjudication_identity"] for y in conditions if y["id"] not in aggregate}) if not a else None
        checkpoint=raw_records(c,ns,["TERMINAL_ROOT"],["CHECKPOINT"])[0][1]
        if a:require(len(conditions)==checkpoint["duel_progress"]["effective_constituent_count"],"NEI_A_TERMINAL_DENOMINATOR")
        else:
            t=checkpoint["effective_duel_counts"]
            require(len(conditions)==t["base_plus_added_constituent_records"] and unique==t["effective_independently_adjudicable_identity_count"] and stats["source_claim_additions"]==t["source_claim_additions"],"NEI_B_TERMINAL_DENOMINATOR")
        result[ns]={**dict(stats),"requirements":len(req),"capabilities":len(caps),"constituent_records":len(conditions),"full_scope_references":full_count,"unique_adjudicable_identities":unique,"aggregate_only_ancestors":sorted(aggregate),"active_coverage_records":len(cov),"root_blob":rootref["blob"],"active_revision":root["active_revision"] if a else root["revision"],"scope":"All native requirement amendments and reciprocal additions at terminal cut; source review/authority unchanged; historical coverage and review records retained raw; no actual implementation correspondence."}
    # Retain original B03 membership versions while exposing newer effective endpoint versions.
    # A changed member source is a trigger for MULCH, not a new substantive membership judgment.
    for row in list(g.versions):
        version,ident,prior,typ,grade,payload,refs=row
        if not ident.startswith("MEM:B03:NEIGHBOR-") or g.head[ident]!=version:continue
        parts=[x for x in g.members if x[0]==version];member=next(x for x in parts if x[5]=="member")
        endpoint=member[2];require(endpoint and g.head[endpoint]!=member[3],"NEI_B03_REENTRY_VERSION")
        group=next(x for x in parts if x[5]=="group")[2]
        g.add(ident,"membership",{**json.loads(payload),"prior_membership_version":version,"enrichment":"Effective source replay; proposed membership not substantively readjudicated."},grade,json.loads(refs)+[{"projected_version":g.head[endpoint],"trigger":"effective reconstruction"}],typ,[(group,"group",True),(endpoint,"member",True)])
    return result
