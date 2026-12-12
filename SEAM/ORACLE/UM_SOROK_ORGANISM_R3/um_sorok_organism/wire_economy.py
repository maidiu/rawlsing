"""Content-free exact canonical request accounting; not tokens or billing."""
import json
from .types import canonical

TOP=frozenset(("context","previous","principal_packet","peer_tips","actor_source_packet",
    "checkpoint_context_references","checkpoint_situated_references","principal_exact_aliases","principal_reconstructed_fields",
    "same_call_exact_aliases","reconstructed_fields","principal_situated_rosters","same_call_situated_rosters",
    "peer_situated_rosters","development_current_rosters","same_call_issued_options","principal_issued_options"))
CONTEXT=frozenset(("actor_contexts","selected_exact_analytic_reads","conditional_family_sources_analyst_only",
    "qualified_routine_windows","prior_generation_and_live_ancestry","period_refs"))
ACTOR=frozenset(("current_situated","accessible_memories","projects","analyst_only_historical_orientations",
    "exact_analytic_domain_index","possible_ends","recent_lived_source_refs","accessible_memory_projection",
    "body","location","role","age_days","situated_wire_values"))
PREVIOUS=frozenset(("events","batch_id","history_hash","event_ids"))
TIP=frozenset(("situated","accessible","options","private_rehearsal_options","private_comparison_options","possible_end_trials",
    "focal_encounter_options","undertaking_attention_options","correspondence_attention_options",
    "practical_options","addressed_lexical_options","ensemble_options","nondeclarative_representation_options","mature_nondeclarative_companion_options",
    "historical_psychodynamic_context","selected_constitution","actor","current_situated"))
PEER=frozenset(("actor","accessible","candidate_actions","recruited","currents","inhibited",
    "antagonisms","not_principal_access_or_coactor_consent"))
PEER_BANK=frozenset(("bank","roster_digest"))
NESTED={"peer_tips":PEER,"peer_situated_rosters":PEER_BANK,"context":CONTEXT,"context.actor_contexts":ACTOR,"previous":PREVIOUS,
        "principal_packet":TIP,"actor_source_packet":TIP}
FIELDS=("instruction_utf8_bytes","user_utf8_bytes","instruction_json_escape_bytes",
        "user_json_escape_bytes","protocol_envelope_bytes")
TASKS=frozenset(("actor_attempt","development","adult_constructor","blind_adult_interview",
    "expression","family_pathway_selection","prospective_course_election","developmental_checkpoint","live_conditional_turn"))
def n(x):return len(canonical(x).encode("utf-8"))
def add(target,source):
    for k,v in source.items():target[k]=target.get(k,0)+v
def partition(obj,allowed):
    if type(obj) is not dict:return {"other_fields":n(obj)}
    d={"object_structure":2+max(0,len(obj)-1)}
    for k,v in obj.items():
        label=k if k in allowed else "other_fields"
        d[label]=d.get(label,0)+n(k)+1+n(v)
    if sum(d.values())!=n(obj):raise ValueError("WIRE_SECTION_ACCOUNTING")
    return d
def actors_partition(actors,allowed=ACTOR):
    if type(actors) is not dict:return {"other_fields":n(actors)}
    d={"roster_structure":2+max(0,len(actors)-1)}
    for k,v in actors.items():
        d["roster_structure"]+=n(k)+1
        add(d,partition(v,allowed))
    if sum(d.values())!=n(actors):raise ValueError("WIRE_ACTOR_ACCOUNTING")
    return d

def wire_attribution(wire):
    total=n(wire);unknown={"grade":"UNCLASSIFIED","request_body_bytes":total}
    if type(wire) is not dict:return unknown
    m=wire.get("messages")
    if type(m) is not list or any(type(x) is not dict for x in m):return unknown
    if "system" in wire and len(m)==1 and m[0].get("role")=="user":
        system,user=wire["system"],m[0].get("content")
    elif "system" not in wire and len(m)==2 and [x.get("role") for x in m]==["system","user"]:
        system,user=(x.get("content") for x in m)
    else:return unknown
    if type(system) is not str or type(user) is not str:return unknown
    s,u=len(system.encode("utf-8")),len(user.encode("utf-8"))
    se,ue=n(system)-2-s,n(user)-2-u
    envelope=total-s-u-se-ue
    if min(se,ue,envelope)<0:raise ValueError("WIRE_ATTRIBUTION_NEGATIVE")
    r={"grade":"EXACT_CANONICAL_HTTP_BODY","request_body_bytes":total,
       "instruction_utf8_bytes":s,"user_utf8_bytes":u,"instruction_json_escape_bytes":se,
       "user_json_escape_bytes":ue,"protocol_envelope_bytes":envelope}
    try:
        packet=json.loads(user)
        if canonical(packet)!=user:return r
    except (ValueError,RecursionError):return r
    r["user_packet_sections"]=partition(packet,TOP)
    detail={}
    if type(packet) is dict:
        for field in ("context","previous","principal_packet","actor_source_packet"):
            if field in packet:detail[field]=partition(packet[field],NESTED[field])
        for field in ("peer_tips","peer_situated_rosters"):
            if field in packet:detail[field]=actors_partition(packet[field],NESTED[field])
        ctx=packet.get("context")
        if type(ctx) is dict and "actor_contexts" in ctx:
            detail["context.actor_contexts"]=actors_partition(ctx["actor_contexts"])
    r["nested_value_sections"]=detail
    return r

def _valid_sections(d,allowed):
    return (type(d) is dict and not set(d)-(allowed|{"other_fields","object_structure","roster_structure"})
            and all(type(v) is int and v>=0 for v in d.values()))
def summarize_wire_receipts(receipts):
    """Group actual final-compiler receipts; nested totals overlap parents.
    Attempted bytes are not evidence of received requests or charges.
    """
    groups={}
    for r in receipts:
        if type(r) is not dict:raise ValueError("WIRE_RECEIPT_OBJECT")
        task=r.get("task")
        task=task if type(task) is str and task in TASKS else "UNCLASSIFIED"
        mode=r.get("checkpoint_mode")
        mode=mode if mode in ("BOOTSTRAP","ORDINARY","TERMINAL") else "NOT_APPLICABLE"
        transport=r.get("transport")
        transport=transport if transport in ("MOCK","HTTPS") else "UNKNOWN"
        key=task+"/"+mode+"/"+transport
        t=groups.setdefault(key,{"receipts":0,"attempts":0,"preflight_refused":0,
            "unknown_attempts":0,"unattributed":0,"unknown_packet_sections":0,
            "compiled_body_bytes":0,"attempted_body_bytes":0,
            "body_components":{k:0 for k in FIELDS},"packet_sections":{},"nested_value_sections":{}})
        t["receipts"]+=1
        attempts=r.get("attempts")
        if type(attempts) is not int or attempts not in (0,1):
            t["unknown_attempts"]+=1;attempts=None
        else:t["attempts"]+=attempts
        if attempts==0 and r.get("budget_disposition") in ("PREFLIGHT_REFUSED","CONCURRENT_REFUSED"):
            t["preflight_refused"]+=1
        a=r.get("wire_attribution")
        if type(a) is not dict or a.get("grade")!="EXACT_CANONICAL_HTTP_BODY":
            t["unattributed"]+=1;continue
        total=a.get("request_body_bytes")
        if (type(total) is not int or total<0 or total!=r.get("request_bytes")
                or any(type(a.get(k)) is not int or a[k]<0 for k in FIELDS)
                or sum(a[k] for k in FIELDS)!=total):raise ValueError("WIRE_RECEIPT_ACCOUNTING")
        t["compiled_body_bytes"]+=total
        if attempts==1:t["attempted_body_bytes"]+=total
        add(t["body_components"],{k:a[k] for k in FIELDS})
        sections=a.get("user_packet_sections")
        if sections is None:t["unknown_packet_sections"]+=1;continue
        if not _valid_sections(sections,TOP) or sum(sections.values())!=a["user_utf8_bytes"]:
            raise ValueError("WIRE_RECEIPT_PACKET_SECTIONS")
        add(t["packet_sections"],sections)
        detail=a.get("nested_value_sections",{})
        if type(detail) is not dict:raise ValueError("WIRE_RECEIPT_NESTED_SECTIONS")
        for path,values in detail.items():
            if path not in NESTED or not _valid_sections(values,NESTED[path]):
                raise ValueError("WIRE_RECEIPT_NESTED_SECTIONS")
            add(t["nested_value_sections"].setdefault(path,{}),values)
    return {"grade":"COMPILED_REQUEST_BODY_BYTES_NOT_TOKENS_OR_BILLING","groups":groups}


def summarize_owner_wire_receipts(historical, live):
    """Read durable owner custody; do not infer billing, quality or savings.
    Canonical semantic/native response lengths describe lowering expansion,
    not a second provider response or counterfactual token cost.
    """
    groups={}
    for mode,rows in (("checkpoint",historical),("live",live)):
        for row in rows:
            if type(row) is not dict:raise ValueError("WIRE_OWNER_ROW")
            completed=(row.get("cycle_disposition")=="CYCLE_RETURNED" if mode=="checkpoint"
                       else row.get("outcome")=="ACTUAL_TURN_COMMITTED")
            key=mode+("/OWNER_RETURNED" if completed else "/HELD_OR_OTHER")
            g=groups.setdefault(key,{"owner_rows":0,"missing_transport":0,"receipts":[],"response_lowering":{}})
            g["owner_rows"]+=1
            receipt=row.get("transport_receipt")
            if receipt is None:g["missing_transport"]+=1;continue
            if type(receipt) is not dict:raise ValueError("WIRE_OWNER_TRANSPORT")
            g["receipts"].append(receipt)
            abi=receipt.get(mode+"_response_abi")
            if abi is None:continue
            if abi not in ("CURRENT_PRINCIPAL_SELECTION_V1","PRINCIPAL_POLICY_V2","SEMANTIC_DECISIONS_V1"):
                abi="UNCLASSIFIED"
            a=g["response_lowering"].setdefault(abi,{"receipts":0,"paired_lengths":0,"unpaired_lengths":0,
                "semantic_canonical_bytes":0,"native_canonical_bytes":0})
            a["receipts"]+=1
            s=receipt.get(mode+"_semantic_response_bytes");n=receipt.get(mode+"_native_response_bytes")
            if any(v is not None and (type(v) is not int or v<0) for v in (s,n)):
                raise ValueError("WIRE_RESPONSE_LENGTH")
            if s is None or n is None:a["unpaired_lengths"]+=1;continue
            a["paired_lengths"]+=1;a["semantic_canonical_bytes"]+=s;a["native_canonical_bytes"]+=n
    for g in groups.values():g["wire"]=summarize_wire_receipts(g.pop("receipts"))
    return {"grade":"DURABLE_OWNER_WIRE_AND_LOWERING_NOT_TOKEN_COST_OR_ADEQUACY","groups":groups}


def summarize_actor_wire_inspections(receipts):
    """Aggregate local exact inspection receipts, without source or prompt text.

    Keep original raw-bound refusal, envelope fit, complete local carrier,
    and compiled request bytes separate. No context/token/spend conclusion.
    Counts describe inspections, not necessarily distinct native events.
    """
    groups={}
    for r in receipts:
        if (type(r) is not dict or r.get("grade")!="LOCAL_EXACT_WIRE_INSPECTION_NOT_DISPATCH_AUTHORIZATION"
                or type(r.get("transport_attempts")) is not int or r["transport_attempts"]!=0
                or r.get("provider_token_or_budget_qualification")!="NOT_EVALUATED"
                or type(r.get("task")) is not str or r["task"] not in TASKS):
            raise ValueError("WIRE_LOCAL_INSPECTION_SHAPE")
        source=r.get("source_packet_bytes");bound=r.get("diagnostic_source_limit_bytes")
        limit=r.get("raw_operational_limit_bytes");body=r.get("exact_user_body_bytes")
        a=r.get("wire_attribution")
        if (any(type(x) is not int or x<0 for x in (source,bound,limit,body)) or limit!=128000
                or not 1<=bound<=512*1024 or source>bound
                or r.get("raw_operational_guard")!=("REFUSED" if source>limit else "WITHIN_RAW_BOUND_ONLY")
                or type(a) is not dict or a.get("grade")!="EXACT_CANONICAL_HTTP_BODY"
                or type(a.get("request_body_bytes")) is not int
                or any(type(a.get(k)) is not int or a[k]<0 for k in FIELDS)
                or sum(a[k] for k in FIELDS)!=a["request_body_bytes"]):
            raise ValueError("WIRE_LOCAL_INSPECTION_ACCOUNTING")
        g=groups.setdefault(r["task"],{"inspections":0,"raw_bound_refused":0,
             "expanded_source_total_bytes":0,"expanded_source_max_bytes":0,
             "compiled_user_body_total_bytes":0,"compiled_http_body_total_bytes":0,
             "compiled_http_body_max_bytes":0,"envelopes_measured":0,"envelopes_within_bound":0,
             "envelope_total_bytes":0,"envelope_max_bytes":0,"complete_carriers_measured":0,
             "complete_carriers_refused":0,"complete_carriers_not_evaluated":0,
             "complete_carrier_max_bytes":0})
        g["inspections"]+=1;g["raw_bound_refused"]+=source>limit
        for prefix,value in (("expanded_source",source),("compiled_http_body",a["request_body_bytes"])):
            g[prefix+"_total_bytes"]+=value;g[prefix+"_max_bytes"]=max(g[prefix+"_max_bytes"],value)
        g["compiled_user_body_total_bytes"]+=body
        c=r.get("source_abi_candidate")
        if c is None:
            g["complete_carriers_not_evaluated"]+=1;continue
        if (type(c) is not dict or r["task"] not in ("actor_attempt","development")
                or c.get("grade")!="LOCAL_SOURCE_ABI_CANDIDATE_NOT_ADMISSIBLE"
                or c.get("expanded_source_bytes")!=source or c.get("operational_guard_applies_to_expanded_source") is not True
                or type(c.get("canonical_envelope_bytes")) is not int or c["canonical_envelope_bytes"]<=0
                or c.get("candidate_within_128000_bytes") is not (c["canonical_envelope_bytes"]<=limit)):
            raise ValueError("WIRE_LOCAL_ENVELOPE_ACCOUNTING")
        n=c["canonical_envelope_bytes"]
        g["envelopes_measured"]+=1;g["envelopes_within_bound"]+=n<=limit
        g["envelope_total_bytes"]+=n;g["envelope_max_bytes"]=max(g["envelope_max_bytes"],n)
        qualification=c.get("complete_relay_carrier_qualification","NOT_EVALUATED")
        if qualification=="WITHIN_LOCAL_CARRIER_BOUND_ONLY":
            m=c.get("complete_relay_carrier_bytes")
            if type(m) is not int or not n<=m<=limit:
                raise ValueError("WIRE_LOCAL_CARRIER_ACCOUNTING")
            g["complete_carriers_measured"]+=1;g["complete_carrier_max_bytes"]=max(g["complete_carrier_max_bytes"],m)
        elif qualification in ("ACTOR_RELAY_CARRIER_LIMIT","ACTOR_RELAY_COMPLETE_CARRIER_LIMIT"):
            if "complete_relay_carrier_bytes" in c:raise ValueError("WIRE_LOCAL_CARRIER_ACCOUNTING")
            g["complete_carriers_refused"]+=1
        elif qualification=="NOT_EVALUATED":
            if "complete_relay_carrier_bytes" in c:raise ValueError("WIRE_LOCAL_CARRIER_ACCOUNTING")
            g["complete_carriers_not_evaluated"]+=1
        else:raise ValueError("WIRE_LOCAL_CARRIER_ACCOUNTING")
    return {"grade":"LOCAL_ACTOR_WIRE_INSPECTIONS_NOT_CONTEXT_OR_BILLING","transport_attempts":0,"groups":groups}
